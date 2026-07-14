#!/usr/bin/env python3
"""Build deterministic, leakage-resistant Gerrit review source inputs."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tarfile
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Iterator, Sequence

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.review_knowledge import (
    GENERALITIES,
    KnowledgeValidationError,
    SPECIAL_REVIEW_PATHS,
    validate_experience_batch,
    validate_intent_batch,
    validate_snapshot,
)


SCHEMA_VERSION = 1
ALLOWED_PROJECTS = frozenset({"hgcc", "hgcc-plugin"})
ALLOWED_SOURCE_KINDS = frozenset(
    {"inline_root", "commit_message_root", "patch_set_root"}
)
PARTITIONS = ("evaluation-train", "blind-pool")
DEFAULT_CUTOFF = "2026-05-01T00:00:00Z"
CONTEXT_RADIUS = 50
MAX_PATCHSET_FILES = 200
MAX_DIFF_HEADER_LINES = 100
MAX_RELATED_REVIEW_ROOTS = 6
MAX_RELATED_REVIEW_COMMENTS = 8
MAX_RELATED_MESSAGE_CHARS = 2_000
MAX_REVIEW_EVENT_ROOTS = 12
MAX_REVIEW_EVENT_COMMENTS = 4

_INTENT_SOURCE_BINDING_FIELDS = (
    "source_kind",
    "project",
    "change_number",
    "root_id",
    "patch_set",
    "file",
    "line",
    "context_ref",
)

_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_TIMESTAMP_RE = re.compile(
    r"^(?P<date>\d{4}-\d{2}-\d{2})[ T]"
    r"(?P<time>\d{2}:\d{2}:\d{2})"
    r"(?:\.(?P<fraction>\d{1,9}))?"
    r"(?P<zone>Z|[+-]\d{2}:\d{2})?$"
)
_COMMENT_FIELDS = (
    "id",
    "in_reply_to",
    "message",
    "message_digest",
    "patch_set",
    "file",
    "line",
    "range",
    "side",
    "commit_id",
    "unresolved",
    "updated",
)
_CHANGE_CONTEXT_FIELDS = (
    "commit",
    "comparison_base",
    "parent_commits",
    "patch_set_description",
    "subject",
)
_SOURCE_DIGEST_FIELDS = (
    "schema_version",
    "source_id",
    "source_kind",
    "project",
    "change_number",
    "root_id",
    "patch_set",
    "file",
    "line",
    "range",
    "side",
    "commit_id",
    "updated",
    "last_updated",
    "last_patch_set",
    "resolved",
    "outcome",
    "comments",
    "context_ref",
    "context_digest",
    "context_source_digest",
    "context_kind",
)

_CANDIDATE_SEMANTIC_FIELDS = (
    "concern",
    "reviewer_intent",
    "desired_quality",
    "rationale",
    "applicability",
)
_CANDIDATE_STOP_WORDS = frozenset(
    {
        "about",
        "after",
        "against",
        "already",
        "also",
        "before",
        "being",
        "between",
        "change",
        "changes",
        "code",
        "could",
        "does",
        "every",
        "from",
        "have",
        "implementation",
        "into",
        "more",
        "must",
        "only",
        "other",
        "rather",
        "review",
        "should",
        "that",
        "their",
        "there",
        "these",
        "this",
        "through",
        "when",
        "where",
        "which",
        "while",
        "with",
        "without",
    }
)
_CATEGORY_TERMS = {
    "build_configuration": (
        "build",
        "cmake",
        "configure",
        "configuration",
        "option",
        "script",
    ),
    "correctness_legality": (
        "correct",
        "crash",
        "downcast",
        "invariant",
        "invalid",
        "legality",
        "miscompile",
        "precondition",
        "semantic",
        "unsafe",
    ),
    "diagnostics_ux": (
        "diagnostic",
        "error message",
        "warning",
        "user visible",
    ),
    "interface_api": (
        "api",
        "caller",
        "contract",
        "interface",
        "parameter",
    ),
    "maintainability_clarity": (
        "clarity",
        "document",
        "maintain",
        "readable",
        "understand",
    ),
    "patch_scope_history": (
        "commit",
        "migration",
        "patch",
        "repository",
        "subject",
        "trailer",
    ),
    "performance_cost": (
        "benchmark",
        "compile time",
        "cost",
        "memory",
        "performance",
    ),
    "reuse_architecture": (
        "duplicate",
        "existing",
        "helper",
        "ownership",
        "reuse",
    ),
    "style_consistency": (
        "format",
        "indent",
        "local style",
        "naming",
        "whitespace",
    ),
    "tests_validation": (
        "assert",
        "coverage",
        "expect",
        "oracle",
        "test",
        "verify",
    ),
}
_GCC_DOMAIN_TERMS = {
    "build": ("build", "cmake", "configure", "makefile"),
    "cfg": ("cfg", "basic block", "edge"),
    "diagnostics": ("diagnostic", "warning", "error message"),
    "gimple": ("gimple", "gassign", "gcall"),
    "ipa": ("ipa", "interprocedural"),
    "loop": ("loop", "ivopts", "vectoriz"),
    "lto": ("lto", "ltrans", "wpa"),
    "plugin": ("plugin", "hcc1"),
    "rtl": ("rtl", "rtx", "insn"),
    "ssa": ("ssa", "ssa_name", "phi"),
    "target": ("backend", "machine description", "target"),
    "testsuite": ("dejagnu", "dg-", "testsuite"),
}
_TASTE_TERMS = {
    "complete_migrations": ("companion", "migration", "repository split"),
    "deterministic_configuration": (
        "configuration",
        "deterministic",
        "supported value",
    ),
    "diagnostic_precision": ("diagnostic", "error message", "warning"),
    "evidence_for_cost_decisions": (
        "benchmark",
        "compile time",
        "cost",
        "measure",
        "performance",
    ),
    "explicit_invariants": (
        "explicit",
        "invariant",
        "precondition",
        "prove",
        "validate",
    ),
    "focused_patches": ("focused", "patch scope", "unrelated"),
    "local_consistency": (
        "consistent",
        "indent",
        "local style",
        "nearby",
        "whitespace",
    ),
    "ownership_clarity": ("authoritative", "ownership", "repository boundary"),
    "reuse_existing_abstractions": (
        "duplicate",
        "existing",
        "helper",
        "reuse",
    ),
    "test_oracle_quality": ("assert", "expected", "oracle", "test"),
}
_TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z0-9_]{2,}")
_TOKEN_BYTES_RE = re.compile(rb"[A-Za-z][A-Za-z0-9_]{2,}")
_API_RE = re.compile(
    r"\b(?:[A-Z][A-Z0-9_]{2,}|[A-Za-z][A-Za-z0-9]*_[A-Za-z0-9_]+)\b"
)
_NON_API_TOKENS = frozenset(
    {
        "abi",
        "api",
        "case_specific",
        "cfg",
        "cross_cutting",
        "default",
        "gcc",
        "gcc_domain",
        "gimple",
        "hgcc",
        "ipa",
        "isa",
        "lhs",
        "lto",
        "phi",
        "raii",
        "rhs",
        "rtl",
        "simd",
        "ssa",
        "subsystem",
        "todo",
    }
)
_MAX_CANDIDATE_CLUSTER_SIZE = 12
_EXPERIENCE_JUDGMENT_FIELDS = frozenset(
    {
        "reviewer_intent",
        "desired_quality",
        "statement",
        "rationale",
        "applicability",
        "checks",
        "counterexamples",
        "taste_dimensions",
        "examples",
        "verification",
    }
)
_DRAFT_CARD_ID_RE = re.compile(
    r"^DRAFT-CARD:(?P<candidate>CAND-[0-9A-F]{16}):(?P<ordinal>[1-9][0-9]*)$"
)
_RECONCILIATION_DECISIONS = frozenset(
    {
        "canonicalized",
        "merged_semantic_duplicate",
        "split_distinct_lessons",
        "preserved_conflict",
        "retired_obsolete",
    }
)
_UPSTREAM_GCC_REMOTE_RE = re.compile(
    r"(?:gcc\.gnu\.org/.*/gcc(?:\.git)?|github\.com[:/]gcc-mirror/gcc(?:\.git)?)$"
)
_MAX_VERIFICATION_EXCERPT_CHARS = 12_000
_MAX_UPSTREAM_SOURCE_BYTES = 16 * 1024 * 1024
_UPSTREAM_TEXT_SUFFIXES = frozenset(
    {
        ".ada",
        ".awk",
        ".c",
        ".cc",
        ".cp",
        ".cxx",
        ".def",
        ".f",
        ".f90",
        ".go",
        ".h",
        ".hh",
        ".hpp",
        ".in",
        ".inc",
        ".m",
        ".md",
        ".mm",
        ".opt",
        ".pd",
        ".py",
        ".rs",
        ".rst",
        ".sh",
        ".texi",
    }
)


class ReviewSourceError(ValueError):
    """A review source, split, or curation batch violates its contract."""


def _canonical_bytes(value: object) -> bytes:
    try:
        rendered = json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
    except (TypeError, ValueError) as exc:
        raise ReviewSourceError(f"value is not canonical JSON: {exc}") from exc
    return rendered.encode("utf-8")


def _digest_value(value: object) -> str:
    return hashlib.sha256(_canonical_bytes(value)).hexdigest()


def _digest_file(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
    except OSError as exc:
        raise ReviewSourceError(f"cannot read {path}: {exc}") from exc
    return digest.hexdigest()


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ReviewSourceError(f"JSON contains duplicate key {key!r}")
        result[key] = value
    return result


def _load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=_reject_duplicate_keys,
            parse_constant=lambda token: (_ for _ in ()).throw(
                ReviewSourceError(f"JSON contains non-finite number {token}")
            ),
        )
    except ReviewSourceError:
        raise
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ReviewSourceError(f"cannot read JSON from {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ReviewSourceError(f"{path} must contain a JSON object")
    return value


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    try:
        with path.open("r", encoding="utf-8") as stream:
            for line_number, raw_line in enumerate(stream, 1):
                if not raw_line.strip():
                    raise ReviewSourceError(
                        f"{path}:{line_number}: blank JSONL line is not allowed"
                    )
                try:
                    value = json.loads(
                        raw_line,
                        object_pairs_hook=_reject_duplicate_keys,
                        parse_constant=lambda token: (_ for _ in ()).throw(
                            ReviewSourceError(
                                f"JSON contains non-finite number {token}"
                            )
                        ),
                    )
                except (json.JSONDecodeError, ReviewSourceError) as exc:
                    raise ReviewSourceError(
                        f"{path}:{line_number}: invalid JSON: {exc}"
                    ) from exc
                if not isinstance(value, dict):
                    raise ReviewSourceError(
                        f"{path}:{line_number}: record must be an object"
                    )
                records.append(value)
    except (OSError, UnicodeError) as exc:
        raise ReviewSourceError(f"cannot read {path}: {exc}") from exc
    return records


def _atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        with temporary.open("xb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.replace(path)
    except OSError as exc:
        raise ReviewSourceError(f"cannot write {path}: {exc}") from exc
    finally:
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass


def write_json(path: Path, value: object) -> None:
    data = json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        indent=2,
        allow_nan=False,
    ).encode("utf-8") + b"\n"
    _atomic_write(path, data)


def write_jsonl(path: Path, records: Iterable[dict[str, Any]]) -> None:
    chunks = [
        json.dumps(
            record,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
        for record in records
    ]
    data = ("\n".join(chunks) + ("\n" if chunks else "")).encode("utf-8")
    _atomic_write(path, data)


def _require_string(value: object, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ReviewSourceError(f"{label} must be a nonblank string")
    return value


def _require_integer(value: object, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ReviewSourceError(f"{label} must be a positive integer")
    return value


def _copy_comment(comment: object, *, label: str) -> dict[str, Any]:
    if not isinstance(comment, dict):
        raise ReviewSourceError(f"{label} must be an object")
    copied = {field: deepcopy(comment[field]) for field in _COMMENT_FIELDS if field in comment}
    for field in ("id", "message", "message_digest", "file", "updated"):
        _require_string(copied.get(field), f"{label}.{field}")
    _require_integer(copied.get("patch_set"), f"{label}.patch_set")
    if not isinstance(copied.get("unresolved"), bool):
        raise ReviewSourceError(f"{label}.unresolved must be boolean")
    expected_digest = hashlib.sha256(
        copied["message"].encode("utf-8")
    ).hexdigest()
    if copied["message_digest"] != expected_digest:
        raise ReviewSourceError(f"{label} message digest does not match its text")
    return copied


def _context_ref(corpus: Path, artifact_path: Path) -> str:
    try:
        relative = artifact_path.relative_to(corpus)
    except ValueError as exc:
        raise ReviewSourceError(
            f"context artifact {artifact_path} is outside corpus {corpus}"
        ) from exc
    return (Path(corpus.name) / relative).as_posix()


def _source_digest_payload(source: dict[str, Any]) -> dict[str, Any]:
    missing = [field for field in _SOURCE_DIGEST_FIELDS if field not in source]
    if missing:
        raise ReviewSourceError(
            f"source {source.get('source_id')!r} is missing digest field(s): "
            + ", ".join(missing)
        )
    return {field: source[field] for field in _SOURCE_DIGEST_FIELDS}


def _source_record(
    artifact: dict[str, Any],
    source: object,
    *,
    corpus: Path,
    artifact_path: Path,
    context_digest: str,
) -> dict[str, Any]:
    if not isinstance(source, dict):
        raise ReviewSourceError(f"{artifact_path}: source must be an object")
    project = _require_string(artifact.get("project"), f"{artifact_path}.project")
    if project not in ALLOWED_PROJECTS:
        raise ReviewSourceError(f"{artifact_path}: unsupported project {project!r}")
    change_number = _require_integer(
        artifact.get("change_number"), f"{artifact_path}.change_number"
    )
    patch_set = _require_integer(source.get("patch_set"), f"{artifact_path}.patch_set")
    file_name = _require_string(source.get("file"), f"{artifact_path}.file")
    if file_name == "/CHANGE_MESSAGE" or artifact.get("file") == "/CHANGE_MESSAGE":
        raise ReviewSourceError(
            f"{artifact_path}: /CHANGE_MESSAGE is not an eligible review source"
        )
    if source.get("change_status") != "MERGED":
        raise ReviewSourceError(
            f"{artifact_path}: source is not from a MERGED change"
        )
    if source.get("resolved") is not True:
        raise ReviewSourceError(f"{artifact_path}: source thread is not resolved")
    source_kind = _require_string(
        source.get("source_kind"), f"{artifact_path}.source_kind"
    )
    if source_kind not in ALLOWED_SOURCE_KINDS:
        raise ReviewSourceError(
            f"{artifact_path}: unsupported source kind {source_kind!r}"
        )
    expected_kind = (
        "commit_message_root"
        if file_name == "/COMMIT_MSG"
        else "patch_set_root"
        if file_name == "/PATCHSET_LEVEL"
        else "inline_root"
    )
    if source_kind != expected_kind:
        raise ReviewSourceError(
            f"{artifact_path}: source kind {source_kind!r} does not match {file_name!r}"
        )
    root_id = _require_string(source.get("root_id"), f"{artifact_path}.root_id")
    comments_value = source.get("comments")
    if not isinstance(comments_value, list) or not comments_value:
        raise ReviewSourceError(f"{artifact_path}: source has no comments")
    comments = [
        _copy_comment(comment, label=f"{artifact_path}.comments[{index}]")
        for index, comment in enumerate(comments_value)
    ]
    if comments[0]["id"] != root_id:
        raise ReviewSourceError(
            f"{artifact_path}: first comment is not source root {root_id!r}"
        )
    comment_ids = [comment["id"] for comment in comments]
    if len(comment_ids) != len(set(comment_ids)):
        raise ReviewSourceError(f"{artifact_path}: source repeats a comment ID")
    if source.get("comment_ids") != comment_ids:
        raise ReviewSourceError(f"{artifact_path}: source comment IDs do not match")
    source_id = f"{project}:{change_number}:{root_id}"
    record: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "source_id": source_id,
        "source_kind": source_kind,
        "project": project,
        "change_number": change_number,
        "root_id": root_id,
        "patch_set": patch_set,
        "file": file_name,
        "line": deepcopy(source.get("line")),
        "range": deepcopy(source.get("range")),
        "side": deepcopy(source.get("side")),
        "commit_id": deepcopy(source.get("commit_id")),
        "updated": _require_string(
            source.get("updated"), f"{artifact_path}.updated"
        ),
        "last_updated": _require_string(
            source.get("last_updated"), f"{artifact_path}.last_updated"
        ),
        "last_patch_set": _require_integer(
            source.get("last_patch_set"), f"{artifact_path}.last_patch_set"
        ),
        "resolved": True,
        "outcome": _require_string(
            source.get("outcome"), f"{artifact_path}.outcome"
        ),
        "comments": comments,
        "context_ref": _context_ref(corpus, artifact_path),
        "context_digest": context_digest,
        "context_source_digest": _require_string(
            artifact.get("source_digest"), f"{artifact_path}.source_digest"
        ),
        "context_kind": _require_string(
            artifact.get("kind"), f"{artifact_path}.kind"
        ),
    }
    record["source_digest"] = _digest_value(_source_digest_payload(record))
    return record


def _context_artifact_paths(corpus: Path) -> Iterator[Path]:
    context_root = corpus / "context"
    if not context_root.is_dir():
        raise ReviewSourceError(f"context directory does not exist: {context_root}")
    for path in sorted(context_root.rglob("*.json")):
        if path.name.startswith("!!proof-") or path.name.endswith(".failure.json"):
            continue
        yield path


def _validate_permanent_failures(corpus: Path) -> int:
    count = 0
    for path in sorted((corpus / "context").rglob("*.failure.json")):
        evidence = _load_json(path)
        if (
            not isinstance(evidence.get("endpoint"), str)
            or not evidence["endpoint"]
            or isinstance(evidence.get("attempts"), bool)
            or not isinstance(evidence.get("attempts"), int)
            or evidence["attempts"] < 1
            or evidence.get("reason") != "permanent_unavailable"
            or not isinstance(evidence.get("source_root_ids"), list)
            or not evidence["source_root_ids"]
        ):
            raise ReviewSourceError(
                f"{path}: permanent failure lacks endpoint/attempt evidence"
            )
        count += 1
    return count


def build_sources(corpus: Path) -> list[dict[str, Any]]:
    """Build one identity-free record for every eligible Gerrit thread."""
    corpus = corpus.resolve()
    records: list[dict[str, Any]] = []
    for artifact_path in _context_artifact_paths(corpus):
        artifact = _load_json(artifact_path)
        if artifact.get("file") == "/CHANGE_MESSAGE":
            raise ReviewSourceError(
                f"{artifact_path}: /CHANGE_MESSAGE is not an eligible review source"
            )
        sources = artifact.get("sources")
        if not isinstance(sources, list) or not sources:
            raise ReviewSourceError(f"{artifact_path}: context has no source threads")
        context_digest = _digest_file(artifact_path)
        for source in sources:
            records.append(
                _source_record(
                    artifact,
                    source,
                    corpus=corpus,
                    artifact_path=artifact_path,
                    context_digest=context_digest,
                )
            )
    records.sort(key=lambda source: source["source_id"])
    source_ids = [source["source_id"] for source in records]
    if len(source_ids) != len(set(source_ids)):
        duplicates = sorted(
            source_id for source_id in set(source_ids) if source_ids.count(source_id) > 1
        )
        raise ReviewSourceError(f"duplicate review source ID(s): {duplicates!r}")
    _validate_permanent_failures(corpus)
    return records


def _resolve_context_ref(corpus: Path, reference: object) -> Path:
    value = _require_string(reference, "context_ref")
    relative = Path(value)
    if relative.is_absolute() or ".." in relative.parts:
        raise ReviewSourceError(f"unsafe context reference {value!r}")
    if relative.parts and relative.parts[0] == corpus.name:
        path = corpus.parent / relative
    else:
        path = corpus / relative
    resolved = path.resolve()
    try:
        resolved.relative_to(corpus.resolve())
    except ValueError as exc:
        raise ReviewSourceError(f"context reference escapes corpus: {value!r}") from exc
    return resolved


def _validate_source_digest(source: dict[str, Any]) -> None:
    source_id = _require_string(source.get("source_id"), "source_id")
    digest = source.get("source_digest")
    if not isinstance(digest, str) or _SHA256_RE.fullmatch(digest) is None:
        raise ReviewSourceError(f"source {source_id!r} has an invalid source digest")
    expected = _digest_value(_source_digest_payload(source))
    if digest != expected:
        raise ReviewSourceError(f"source {source_id!r} source digest mismatch")


def validate_sources(
    sources: Sequence[dict[str, Any]], corpus: Path
) -> dict[str, int]:
    """Validate source digests, exact context joins, and total coverage."""
    corpus = corpus.resolve()
    seen: set[str] = set()
    context_refs: set[str] = set()
    changes: set[tuple[str, int]] = set()
    for source in sources:
        if not isinstance(source, dict):
            raise ReviewSourceError("source record must be an object")
        _validate_source_digest(source)
        source_id = source["source_id"]
        if source_id in seen:
            raise ReviewSourceError(f"duplicate review source ID {source_id!r}")
        seen.add(source_id)
        context_path = _resolve_context_ref(corpus, source.get("context_ref"))
        actual_digest = _digest_file(context_path)
        if source.get("context_digest") != actual_digest:
            raise ReviewSourceError(
                f"source {source_id!r} context digest mismatch for {context_path}"
            )
        context_refs.add(source["context_ref"])
        changes.add((source["project"], source["change_number"]))

    expected = build_sources(corpus)
    expected_by_id = {source["source_id"]: source for source in expected}
    actual_by_id = {source["source_id"]: source for source in sources}
    missing = sorted(expected_by_id.keys() - actual_by_id.keys())
    unexpected = sorted(actual_by_id.keys() - expected_by_id.keys())
    changed = sorted(
        source_id
        for source_id in expected_by_id.keys() & actual_by_id.keys()
        if expected_by_id[source_id] != actual_by_id[source_id]
    )
    if missing or unexpected or changed:
        raise ReviewSourceError(
            "source index does not exactly cover current context artifacts: "
            f"missing={missing!r}, unexpected={unexpected!r}, changed={changed!r}"
        )
    return {
        "source_count": len(sources),
        "context_count": len(context_refs),
        "change_count": len(changes),
    }


def _parse_timestamp(value: object, label: str) -> tuple[int, str]:
    timestamp = _require_string(value, label)
    match = _TIMESTAMP_RE.fullmatch(timestamp)
    if match is None:
        raise ReviewSourceError(f"{label} has invalid timestamp {timestamp!r}")
    fraction = (match.group("fraction") or "").ljust(9, "0")
    nanoseconds = int(fraction or "0")
    zone_text = match.group("zone")
    normalized_zone = "+00:00" if zone_text in {None, "Z"} else zone_text
    try:
        parsed = datetime.fromisoformat(
            f"{match.group('date')}T{match.group('time')}{normalized_zone}"
        )
    except ValueError as exc:
        raise ReviewSourceError(f"{label} has invalid timestamp {timestamp!r}") from exc
    seconds = int(parsed.timestamp())
    key = seconds * 1_000_000_000 + nanoseconds
    utc = parsed.astimezone(timezone.utc)
    canonical = utc.strftime("%Y-%m-%dT%H:%M:%S")
    if nanoseconds:
        canonical += "." + f"{nanoseconds:09d}".rstrip("0")
    canonical += "Z"
    return key, canonical


def _source_change_id(source: dict[str, Any]) -> str:
    project = _require_string(source.get("project"), "source.project")
    change_number = _require_integer(
        source.get("change_number"), "source.change_number"
    )
    return f"{project}:{change_number}"


def _source_timestamp_values(source: dict[str, Any]) -> Iterator[tuple[str, object]]:
    for field in ("updated", "last_updated"):
        yield f"source {source.get('source_id')}.{field}", source.get(field)
    comments = source.get("comments")
    if not isinstance(comments, list):
        raise ReviewSourceError(
            f"source {source.get('source_id')!r} comments must be an array"
        )
    for index, comment in enumerate(comments):
        if not isinstance(comment, dict):
            raise ReviewSourceError(
                f"source {source.get('source_id')!r} comment {index} is malformed"
            )
        yield (
            f"source {source.get('source_id')}.comments[{index}].updated",
            comment.get("updated"),
        )


def _raw_evidence_timestamps(bundle: dict[str, Any]) -> Iterator[tuple[str, object]]:
    change = bundle.get("change")
    if isinstance(change, dict):
        for field in ("created", "updated"):
            if change.get(field) is not None:
                yield f"change.{field}", change[field]
    for group_name in ("comments", "robot_comments"):
        group = bundle.get(group_name)
        if not isinstance(group, dict):
            continue
        for file_name, comments in group.items():
            if not isinstance(comments, list):
                continue
            for index, comment in enumerate(comments):
                if isinstance(comment, dict) and comment.get("updated") is not None:
                    yield f"{group_name}.{file_name}[{index}].updated", comment["updated"]
    detail = bundle.get("detail")
    if not isinstance(detail, dict):
        return
    messages = detail.get("messages")
    if isinstance(messages, list):
        for index, message in enumerate(messages):
            if isinstance(message, dict) and message.get("date") is not None:
                yield f"detail.messages[{index}].date", message["date"]
    revisions = detail.get("revisions")
    if isinstance(revisions, dict):
        for revision_id, revision in revisions.items():
            if isinstance(revision, dict) and revision.get("created") is not None:
                yield f"detail.revisions[{revision_id}].created", revision["created"]
    reviewer_updates = detail.get("reviewer_updates")
    if isinstance(reviewer_updates, list):
        for index, update in enumerate(reviewer_updates):
            if isinstance(update, dict) and update.get("updated") is not None:
                yield f"detail.reviewer_updates[{index}].updated", update["updated"]


def _source_refs(sources: Iterable[dict[str, Any]]) -> list[dict[str, str]]:
    refs = [
        {
            "source_id": _require_string(source.get("source_id"), "source_id"),
            "source_digest": _require_string(
                source.get("source_digest"), "source_digest"
            ),
        }
        for source in sources
    ]
    refs.sort(key=lambda item: item["source_id"])
    return refs


def _partition_record(
    change_ids: Iterable[str], sources: Iterable[dict[str, Any]]
) -> dict[str, Any]:
    ids = sorted(set(change_ids))
    refs = _source_refs(sources)
    return {
        "change_count": len(ids),
        "source_count": len(refs),
        "change_ids": ids,
        "sources": refs,
        "source_set_digest": _digest_value(refs),
    }


def _manifest_digest(manifest: dict[str, Any]) -> str:
    return _digest_value(
        {key: value for key, value in manifest.items() if key != "manifest_digest"}
    )


def split_corpus(
    sources: Sequence[dict[str, Any]],
    corpus: Path,
    *,
    cutoff: str,
) -> dict[str, Any]:
    """Partition complete Gerrit changes by their latest published evidence."""
    cutoff_key, canonical_cutoff = _parse_timestamp(cutoff, "cutoff")
    corpus = corpus.resolve()
    validate_sources(sources, corpus)
    by_change: dict[str, list[dict[str, Any]]] = {}
    for source in sources:
        _validate_source_digest(source)
        by_change.setdefault(_source_change_id(source), []).append(source)
    if len(by_change) < 2:
        raise ReviewSourceError("at least two eligible changes are required for a split")

    assignments: dict[str, str] = {}
    for change_id, change_sources in sorted(by_change.items()):
        evidence: list[int] = []
        for source in change_sources:
            for label, value in _source_timestamp_values(source):
                evidence.append(_parse_timestamp(value, label)[0])
        project, change_text = change_id.rsplit(":", 1)
        raw_path = corpus / "raw" / project / f"{int(change_text)}.json"
        if not raw_path.is_file():
            raise ReviewSourceError(
                f"change {change_id} has no raw bundle for cutoff evidence"
            )
        raw_bundle = _load_json(raw_path)
        for label, value in _raw_evidence_timestamps(raw_bundle):
            evidence.append(_parse_timestamp(value, f"{change_id}.{label}")[0])
        if not evidence:
            raise ReviewSourceError(f"change {change_id} has no timestamped evidence")
        assignments[change_id] = (
            "evaluation-train" if max(evidence) <= cutoff_key else "blind-pool"
        )

    partitions: dict[str, dict[str, Any]] = {}
    for partition in PARTITIONS:
        change_ids = [
            change_id
            for change_id, assignment in assignments.items()
            if assignment == partition
        ]
        partition_sources = [
            source
            for change_id in change_ids
            for source in by_change[change_id]
        ]
        partitions[partition] = _partition_record(change_ids, partition_sources)
    if any(partitions[name]["change_count"] == 0 for name in PARTITIONS):
        raise ReviewSourceError("chronological cutoff must leave both partitions nonempty")

    all_refs = _source_refs(sources)
    manifest: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "cutoff": canonical_cutoff,
        "cutoff_semantics": "inclusive_utc_whole_change_latest_evidence",
        "source_index_digest": _digest_value(all_refs),
        "partitions": partitions,
    }
    manifest["manifest_digest"] = _manifest_digest(manifest)
    return manifest


def _partition_source_refs(
    split: dict[str, Any], partition: str
) -> list[dict[str, str]]:
    partitions = split.get("partitions")
    if not isinstance(partitions, dict) or partition not in partitions:
        raise ReviewSourceError(f"split has no {partition!r} partition")
    value = partitions[partition]
    if not isinstance(value, dict) or not isinstance(value.get("sources"), list):
        raise ReviewSourceError(f"split partition {partition!r} is malformed")
    refs: list[dict[str, str]] = []
    for item in value["sources"]:
        if not isinstance(item, dict) or set(item) != {"source_id", "source_digest"}:
            raise ReviewSourceError(f"split partition {partition!r} source is malformed")
        source_id = _require_string(item.get("source_id"), "split source_id")
        source_digest = _require_string(
            item.get("source_digest"), "split source_digest"
        )
        if _SHA256_RE.fullmatch(source_digest) is None:
            raise ReviewSourceError(
                f"split source {source_id!r} has an invalid source digest"
            )
        refs.append({"source_id": source_id, "source_digest": source_digest})
    return refs


def _partition_source_ids(split: dict[str, Any], partition: str) -> list[str]:
    ids = [item["source_id"] for item in _partition_source_refs(split, partition)]
    if len(ids) != len(set(ids)):
        raise ReviewSourceError(f"split partition {partition!r} repeats a source")
    return ids


def _validate_split_shape(split: dict[str, Any]) -> None:
    if split.get("manifest_digest") != _manifest_digest(split):
        raise ReviewSourceError("split manifest digest mismatch")
    partition_refs: dict[str, list[dict[str, str]]] = {}
    partition_changes: dict[str, set[str]] = {}
    for partition in PARTITIONS:
        record = split["partitions"][partition]
        refs = _partition_source_refs(split, partition)
        ids = [item["source_id"] for item in refs]
        if ids != sorted(ids) or len(ids) != len(set(ids)):
            raise ReviewSourceError(
                f"split partition {partition!r} sources are not unique and sorted"
            )
        if record.get("source_count") != len(refs):
            raise ReviewSourceError(
                f"split partition {partition!r} source count mismatch"
            )
        if record.get("source_set_digest") != _digest_value(refs):
            raise ReviewSourceError(
                f"split partition {partition!r} source-set digest mismatch"
            )
        change_ids = record.get("change_ids")
        if (
            not isinstance(change_ids, list)
            or not all(isinstance(item, str) and item for item in change_ids)
            or change_ids != sorted(set(change_ids))
            or record.get("change_count") != len(change_ids)
        ):
            raise ReviewSourceError(
                f"split partition {partition!r} change IDs are malformed"
            )
        change_set = set(change_ids)
        for source_id in ids:
            pieces = source_id.split(":", 2)
            if len(pieces) != 3 or f"{pieces[0]}:{pieces[1]}" not in change_set:
                raise ReviewSourceError(
                    f"split source {source_id!r} is not attached to its partition change"
                )
        partition_refs[partition] = refs
        partition_changes[partition] = change_set

    train_ids = {item["source_id"] for item in partition_refs["evaluation-train"]}
    blind_ids = {item["source_id"] for item in partition_refs["blind-pool"]}
    if train_ids & blind_ids:
        raise ReviewSourceError("split partitions overlap by source ID")
    train_changes = partition_changes["evaluation-train"]
    blind_changes = partition_changes["blind-pool"]
    if train_changes & blind_changes:
        raise ReviewSourceError("split partitions overlap by change ID")
    all_refs = sorted(
        [*partition_refs["evaluation-train"], *partition_refs["blind-pool"]],
        key=lambda item: item["source_id"],
    )
    if split.get("source_index_digest") != _digest_value(all_refs):
        raise ReviewSourceError("split source-index digest mismatch")


def _without_present_status(value: object) -> object:
    if isinstance(value, dict):
        return {
            key: _without_present_status(item)
            for key, item in value.items()
            if key not in {"change_status", "status"}
        }
    if isinstance(value, list):
        return [_without_present_status(item) for item in value]
    return deepcopy(value)


def build_evaluation_view(
    sources: Sequence[dict[str, Any]], split: dict[str, Any]
) -> list[dict[str, Any]]:
    """Select only pre-cutoff sources and reject any timestamp leakage."""
    cutoff_key, _ = _parse_timestamp(split.get("cutoff"), "split.cutoff")
    by_id: dict[str, dict[str, Any]] = {}
    for source in sources:
        _validate_source_digest(source)
        source_id = source["source_id"]
        if source_id in by_id:
            raise ReviewSourceError(f"duplicate review source ID {source_id!r}")
        by_id[source_id] = source

    train_ids = _partition_source_ids(split, "evaluation-train")
    train_refs = {
        item["source_id"]: item["source_digest"]
        for item in _partition_source_refs(split, "evaluation-train")
    }
    selected: list[dict[str, Any]] = []
    for source_id in sorted(train_ids):
        source = by_id.get(source_id)
        if source is None:
            raise ReviewSourceError(
                f"evaluation-train references missing source {source_id!r}"
            )
        if source["source_digest"] != train_refs[source_id]:
            raise ReviewSourceError(
                f"evaluation source {source_id!r} source digest differs from split"
            )
        for label, value in _source_timestamp_values(source):
            timestamp, _ = _parse_timestamp(value, label)
            if timestamp > cutoff_key:
                raise ReviewSourceError(
                    f"evaluation source {source_id!r} contains evidence after cutoff"
                )
        sanitized = _without_present_status(source)
        assert isinstance(sanitized, dict)
        selected.append(sanitized)

    _validate_split_shape(split)
    all_refs = {
        item["source_id"]: item["source_digest"]
        for partition in PARTITIONS
        for item in _partition_source_refs(split, partition)
    }
    if set(by_id) != set(all_refs):
        raise ReviewSourceError(
            "evaluation view requires the complete source index named by the split"
        )
    changed = sorted(
        source_id
        for source_id, digest in all_refs.items()
        if by_id[source_id]["source_digest"] != digest
    )
    if changed:
        raise ReviewSourceError(
            f"source digest differs from split for source(s): {changed!r}"
        )
    train_changes = set(split["partitions"]["evaluation-train"]["change_ids"])
    for source in selected:
        if _source_change_id(source) not in train_changes:
            raise ReviewSourceError(
                f"evaluation source {source['source_id']!r} is assigned to another change"
            )
    return selected


def _diff_lines(payload: object) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    if not isinstance(payload, dict):
        raise ReviewSourceError("diff payload must be an object")
    content = payload.get("content")
    if not isinstance(content, list):
        return [], []
    parent: list[dict[str, Any]] = []
    revision: list[dict[str, Any]] = []
    parent_line = 1
    revision_line = 1
    for chunk_index, chunk in enumerate(content):
        if not isinstance(chunk, dict):
            raise ReviewSourceError(
                f"diff payload content chunk {chunk_index} must be an object"
            )
        skip = chunk.get("skip", 0)
        if isinstance(skip, bool) or not isinstance(skip, int) or skip < 0:
            raise ReviewSourceError(
                f"diff payload content chunk {chunk_index} has invalid skip"
            )
        parent_line += skip
        revision_line += skip
        common = chunk.get("ab", [])
        removed = chunk.get("a", [])
        added = chunk.get("b", [])
        for name, lines in (("ab", common), ("a", removed), ("b", added)):
            if not isinstance(lines, list) or not all(
                isinstance(line, str) for line in lines
            ):
                raise ReviewSourceError(
                    f"diff payload content chunk {chunk_index}.{name} must be text lines"
                )
        for text in common:
            parent.append({"line": parent_line, "kind": "context", "text": text})
            revision.append(
                {"line": revision_line, "kind": "context", "text": text}
            )
            parent_line += 1
            revision_line += 1
        for text in removed:
            parent.append({"line": parent_line, "kind": "removed", "text": text})
            parent_line += 1
        for text in added:
            revision.append({"line": revision_line, "kind": "added", "text": text})
            revision_line += 1
    return parent, revision


def _source_anchor(source: dict[str, Any]) -> int | None:
    line = source.get("line")
    if isinstance(line, int) and not isinstance(line, bool) and line > 0:
        return line
    source_range = source.get("range")
    if isinstance(source_range, dict):
        for field in ("end_line", "start_line"):
            value = source_range.get(field)
            if isinstance(value, int) and not isinstance(value, bool) and value > 0:
                return value
    return None


def _window(
    lines: list[dict[str, Any]], anchor: int | None
) -> list[dict[str, Any]]:
    if anchor is not None:
        lower = max(1, anchor - CONTEXT_RADIUS)
        upper = anchor + CONTEXT_RADIUS
        return [line for line in lines if lower <= line["line"] <= upper]
    changed_indexes = [
        index for index, line in enumerate(lines) if line["kind"] != "context"
    ]
    if not changed_indexes:
        return lines[: 2 * CONTEXT_RADIUS + 1]
    first = max(0, changed_indexes[0] - CONTEXT_RADIUS)
    last = min(len(lines), first + 2 * CONTEXT_RADIUS + 1)
    return lines[first:last]


def _matching_source_windows(
    artifact: dict[str, Any], source: dict[str, Any]
) -> list[dict[str, Any]]:
    source_contexts = artifact.get("source_contexts")
    if not isinstance(source_contexts, list):
        return []
    return [
        item
        for item in source_contexts
        if isinstance(item, dict) and item.get("root_id") == source["root_id"]
    ]


def _apply_source_window(
    code_context: dict[str, Any], window: dict[str, Any]
) -> None:
    lines = window.get("lines")
    start_line = window.get("start_line")
    if (
        not isinstance(lines, list)
        or not all(isinstance(line, str) for line in lines)
        or isinstance(start_line, bool)
        or not isinstance(start_line, int)
        or start_line < 1
    ):
        raise ReviewSourceError("stored source context window is malformed")
    side = "parent" if window.get("side") == "PARENT" else "revision"
    code_context[side] = [
        {"line": start_line + index, "kind": "source", "text": text}
        for index, text in enumerate(lines)
    ]
    code_context["source_window_digest"] = window.get("content_digest")


def _bounded_payload_context(
    artifact: dict[str, Any], source: dict[str, Any]
) -> dict[str, Any]:
    payload = artifact.get("payload")
    payload_digest = _digest_value(payload)
    if artifact.get("kind") == "patchset":
        if not isinstance(payload, dict):
            raise ReviewSourceError("patch-set payload must be an object")
        file_names = sorted(payload)
        selected = file_names[:MAX_PATCHSET_FILES]
        return {
            "payload_digest": payload_digest,
            "code_context": {
                "kind": "patch_set_files",
                "files": [
                    {"file": file_name, "metadata": deepcopy(payload[file_name])}
                    for file_name in selected
                ],
                "total_files": len(file_names),
                "omitted_files": len(file_names) - len(selected),
            },
        }

    parent, revision = _diff_lines(payload)
    anchor = _source_anchor(source)
    target_side = "PARENT" if source.get("side") == "PARENT" else "REVISION"
    code_context: dict[str, Any] = {
        "kind": "diff_line_window",
        "target_side": target_side,
        "target_line": anchor,
        "target_range": deepcopy(source.get("range")),
        "radius": CONTEXT_RADIUS,
        "parent": _window(parent, anchor),
        "revision": _window(revision, anchor),
        "parent_total_lines": len(parent),
        "revision_total_lines": len(revision),
    }
    matching_windows = _matching_source_windows(artifact, source)
    if len(matching_windows) > 1:
        raise ReviewSourceError(
            f"source {source['source_id']!r} repeats a stored source context window"
        )
    if matching_windows:
        _apply_source_window(code_context, matching_windows[0])
    target_key = "parent" if target_side == "PARENT" else "revision"
    if anchor is not None and not any(
        line["line"] == anchor for line in code_context[target_key]
    ):
        raise ReviewSourceError(
            f"source {source['source_id']!r} target line is absent from bounded context"
        )
    result: dict[str, Any] = {
        "payload_digest": payload_digest,
        "code_context": code_context,
    }
    if isinstance(payload, dict):
        result["change_type"] = deepcopy(payload.get("change_type"))
        diff_header = payload.get("diff_header")
        if isinstance(diff_header, list):
            result["diff_header"] = deepcopy(
                diff_header[:MAX_DIFF_HEADER_LINES]
            )
            result["diff_header_omitted"] = max(
                0, len(diff_header) - MAX_DIFF_HEADER_LINES
            )
    return result


def _safe_related_comment(comment: dict[str, Any]) -> dict[str, Any]:
    safe = {
        field: deepcopy(comment[field])
        for field in _COMMENT_FIELDS
        if field in comment
    }
    message = safe.get("message")
    if isinstance(message, str) and len(message) > MAX_RELATED_MESSAGE_CHARS:
        safe["message"] = message[:MAX_RELATED_MESSAGE_CHARS]
        safe["message_truncated_chars"] = len(message) - MAX_RELATED_MESSAGE_CHARS
    return safe


def _safe_related_root(
    source: dict[str, Any], *, max_comments: int
) -> dict[str, Any]:
    comments = [
        _safe_related_comment(comment)
        for comment in source["comments"][:max_comments]
    ]
    return {
        "source_id": source["source_id"],
        "source_digest": source["source_digest"],
        "source_kind": source["source_kind"],
        "root_id": source["root_id"],
        "file": source["file"],
        "line": source["line"],
        "patch_set": source["patch_set"],
        "updated": source["updated"],
        "outcome": source["outcome"],
        "comments": comments,
        "comments_omitted": max(0, len(source["comments"]) - len(comments)),
    }


_SHORTHAND_REVIEW_RE = re.compile(
    r"(?:\b(?:ditto|same|similarly)\b|同上|同理|同样|相同|也是)",
    re.IGNORECASE,
)


def _needs_related_review_context(source: dict[str, Any]) -> bool:
    message = source["comments"][0].get("message", "")
    if not isinstance(message, str):
        return False
    stripped = message.strip()
    return bool(
        _SHORTHAND_REVIEW_RE.search(stripped)
        or (
            source["source_kind"] == "patch_set_root"
            and len(stripped) <= 120
        )
    )


def _related_review_roots(
    artifact_sources: Sequence[dict[str, Any]],
    source: dict[str, Any],
    approved_sources: dict[tuple[str, int, str], dict[str, Any]],
) -> list[dict[str, Any]]:
    if not _needs_related_review_context(source):
        return []
    target_indexes = [
        index
        for index, item in enumerate(artifact_sources)
        if isinstance(item, dict) and item.get("root_id") == source["root_id"]
    ]
    if len(target_indexes) != 1:
        raise ReviewSourceError(
            f"source {source['source_id']!r} does not have one artifact-order anchor"
        )
    target_index = target_indexes[0]
    candidates: list[tuple[int, int, dict[str, Any]]] = []
    for index, artifact_source in enumerate(artifact_sources):
        if not isinstance(artifact_source, dict):
            continue
        root_id = artifact_source.get("root_id")
        if not isinstance(root_id, str) or root_id == source["root_id"]:
            continue
        approved = approved_sources.get(
            (source["project"], int(source["change_number"]), root_id)
        )
        if approved is None or approved.get("context_ref") != source["context_ref"]:
            continue
        distance = abs(index - target_index)
        candidates.append((distance, index, approved))

    selected = sorted(
        candidates,
        key=lambda item: (
            item[0],
            0 if item[1] < target_index else 1,
            item[1],
            item[2]["source_id"],
        ),
    )[:MAX_RELATED_REVIEW_ROOTS]
    related: list[dict[str, Any]] = []
    for distance, index, approved in selected:
        item = _safe_related_root(
            approved, max_comments=MAX_RELATED_REVIEW_COMMENTS
        )
        item.update(
            {
                "relation": "preceding" if index < target_index else "following",
                "artifact_order_distance": distance,
            }
        )
        related.append(item)
    return related


def _review_event_index(
    corpus: Path,
    approved_sources: dict[tuple[str, int, str], dict[str, Any]],
) -> dict[str, tuple[str, int]]:
    """Map approved roots to their private Gerrit review event in memory only."""
    changes = sorted(
        {(project, change_number) for project, change_number, _ in approved_sources}
    )
    indexed: dict[str, tuple[str, int]] = {}
    for project, change_number in changes:
        raw_path = corpus / "raw" / project / f"{change_number}.json"
        if raw_path.is_symlink() or not raw_path.is_file():
            continue
        raw = _load_json(raw_path)
        comments_by_file = raw.get("comments")
        if not isinstance(comments_by_file, dict):
            continue
        order = 0
        for comments in comments_by_file.values():
            if not isinstance(comments, list):
                continue
            for comment in comments:
                if not isinstance(comment, dict) or comment.get("in_reply_to"):
                    continue
                root_id = comment.get("id")
                event_id = comment.get("change_message_id")
                if not isinstance(root_id, str) or not isinstance(event_id, str):
                    continue
                source = approved_sources.get((project, change_number, root_id))
                if source is None or not event_id.strip():
                    continue
                raw_patch_set = comment.get("patch_set")
                if (
                    isinstance(raw_patch_set, bool)
                    or not isinstance(raw_patch_set, int)
                    or raw_patch_set != int(source["patch_set"])
                ):
                    continue
                if source["source_id"] in indexed:
                    raise ReviewSourceError(
                        f"raw review event repeats source {source['source_id']!r}"
                    )
                indexed[source["source_id"]] = (event_id, order)
                order += 1
    return indexed


def _review_event_roots(
    source: dict[str, Any],
    approved_sources: dict[tuple[str, int, str], dict[str, Any]],
    review_events: dict[str, tuple[str, int]],
) -> list[dict[str, Any]]:
    if not _needs_related_review_context(source):
        return []
    target = review_events.get(source["source_id"])
    if target is None:
        return []
    event_id, target_order = target
    candidates: list[tuple[bool, int, int, dict[str, Any]]] = []
    for approved in approved_sources.values():
        if (
            approved["source_id"] == source["source_id"]
            or approved["context_ref"] == source["context_ref"]
            or int(approved["patch_set"]) != int(source["patch_set"])
        ):
            continue
        event = review_events.get(approved["source_id"])
        if event is None or event[0] != event_id:
            continue
        root_message = approved["comments"][0].get("message", "")
        shorthand = bool(
            isinstance(root_message, str)
            and _SHORTHAND_REVIEW_RE.search(root_message)
        )
        candidates.append(
            (shorthand, abs(event[1] - target_order), event[1], approved)
        )
    selected = sorted(
        candidates,
        key=lambda item: (
            item[0],
            item[1],
            0 if item[2] < target_order else 1,
            item[2],
            item[3]["source_id"],
        ),
    )[:MAX_REVIEW_EVENT_ROOTS]
    related: list[dict[str, Any]] = []
    for _, distance, order, approved in selected:
        item = _safe_related_root(
            approved, max_comments=MAX_REVIEW_EVENT_COMMENTS
        )
        item.update(
            {
                "relation": "same_review_event",
                "review_event_order_distance": distance,
                "review_event_relative_order": (
                    "preceding" if order < target_order else "following"
                ),
            }
        )
        related.append(item)
    return related


def _safe_context_for_source(
    source: dict[str, Any],
    corpus: Path,
    approved_sources: dict[tuple[str, int, str], dict[str, Any]],
    review_events: dict[str, tuple[str, int]],
) -> dict[str, Any]:
    artifact_path = _resolve_context_ref(corpus, source.get("context_ref"))
    actual_digest = _digest_file(artifact_path)
    if actual_digest != source.get("context_digest"):
        raise ReviewSourceError(
            f"source {source['source_id']!r} context digest mismatch"
        )
    artifact = _load_json(artifact_path)
    artifact_sources = artifact.get("sources")
    if not isinstance(artifact_sources, list):
        raise ReviewSourceError(f"{artifact_path}: context sources are malformed")
    matching = [
        item
        for item in artifact_sources
        if isinstance(item, dict) and item.get("root_id") == source["root_id"]
    ]
    if len(matching) != 1:
        raise ReviewSourceError(
            f"source {source['source_id']!r} does not have one exact context thread"
        )
    change_context = artifact.get("change_context")
    if not isinstance(change_context, dict):
        raise ReviewSourceError(f"{artifact_path}: change context is malformed")
    safe_change_context = {
        field: deepcopy(change_context.get(field)) for field in _CHANGE_CONTEXT_FIELDS
    }
    context: dict[str, Any] = {
        "context_ref": source["context_ref"],
        "context_digest": source["context_digest"],
        "kind": artifact.get("kind"),
        "file": artifact.get("file"),
        "patch_set": artifact.get("patch_set"),
        "change_context": safe_change_context,
        "related_review_roots": _related_review_roots(
            artifact_sources, source, approved_sources
        ),
        "review_event_roots": _review_event_roots(
            source, approved_sources, review_events
        ),
        **_bounded_payload_context(artifact, source),
    }
    if "diff_context" in artifact:
        context["diff_context"] = deepcopy(artifact["diff_context"])
    return context


def prepare_intent_batches(
    sources: Sequence[dict[str, Any]],
    split: dict[str, Any],
    corpus: Path,
    *,
    partition: str = "evaluation-train",
    max_sources: int = 8,
) -> list[dict[str, Any]]:
    """Build bounded JSON batches from exactly one approved source partition."""
    if partition not in PARTITIONS:
        raise ReviewSourceError(f"unknown source partition {partition!r}")
    if isinstance(max_sources, bool) or not isinstance(max_sources, int) or max_sources < 1:
        raise ReviewSourceError("max_sources must be a positive integer")
    _validate_split_shape(split)
    allowed_refs = {
        item["source_id"]: item["source_digest"]
        for item in _partition_source_refs(split, partition)
    }
    allowed_ids = set(allowed_refs)
    blind_ids = set(_partition_source_ids(split, "blind-pool"))
    by_id: dict[str, dict[str, Any]] = {}
    for source in sources:
        _validate_source_digest(source)
        source_id = source["source_id"]
        if source_id in by_id:
            raise ReviewSourceError(f"source input repeats {source_id!r}")
        by_id[source_id] = source
    supplied_ids = set(by_id)
    if partition == "evaluation-train" and supplied_ids & blind_ids:
        offending = sorted(supplied_ids & blind_ids)
        raise ReviewSourceError(
            f"evaluation-train input references blind-pool source(s): {offending!r}"
        )
    missing = sorted(allowed_ids - supplied_ids)
    if missing:
        raise ReviewSourceError(f"missing allowed source(s): {missing!r}")
    unexpected = sorted(supplied_ids - allowed_ids)
    if unexpected:
        raise ReviewSourceError(
            f"source input contains source(s) outside {partition}: {unexpected!r}"
        )
    changed = sorted(
        source_id
        for source_id, source in by_id.items()
        if source["source_digest"] != allowed_refs[source_id]
    )
    if changed:
        raise ReviewSourceError(
            f"source digest differs from split for source(s): {changed!r}"
        )

    partition_record = split["partitions"][partition]
    source_set_digest = partition_record["source_set_digest"]
    approved_sources = {
        (source["project"], int(source["change_number"]), source["root_id"]): source
        for source in by_id.values()
    }
    review_events = _review_event_index(corpus.resolve(), approved_sources)
    ordered = [by_id[source_id] for source_id in sorted(allowed_ids)]
    batches: list[dict[str, Any]] = []
    for start in range(0, len(ordered), max_sources):
        chunk = ordered[start : start + max_sources]
        batch_number = len(batches) + 1
        evidence: list[dict[str, Any]] = []
        for source in chunk:
            item = deepcopy(source)
            item["context"] = _safe_context_for_source(
                source, corpus.resolve(), approved_sources, review_events
            )
            evidence.append(item)
        chunk_refs = _source_refs(chunk)
        chunk_digest = _digest_value(chunk_refs)
        batches.append(
            {
                "schema_version": SCHEMA_VERSION,
                "batch_id": (
                    f"intent-{partition}-{batch_number:04d}-{chunk_digest[:12]}"
                ),
                "partition": partition,
                "allowed_source_set_digest": source_set_digest,
                "source_ids": [source["source_id"] for source in chunk],
                "sources": evidence,
            }
        )
    batched_ids = [source_id for batch in batches for source_id in batch["source_ids"]]
    if len(batched_ids) != len(set(batched_ids)) or set(batched_ids) != allowed_ids:
        raise ReviewSourceError("prepared batches split, duplicate, or omit a source")
    return batches


def _batch_source_refs(batch: dict[str, Any]) -> list[dict[str, str]]:
    required_fields = {
        "schema_version",
        "batch_id",
        "partition",
        "allowed_source_set_digest",
        "source_ids",
        "sources",
    }
    if set(batch) != required_fields:
        missing = sorted(required_fields - set(batch))
        extra = sorted(set(batch) - required_fields)
        raise ReviewSourceError(
            f"intent batch fields differ from contract; missing={missing!r}, "
            f"extra={extra!r}"
        )
    _require_string(batch.get("batch_id"), "batch_id")
    partition = _require_string(batch.get("partition"), "batch.partition")
    if partition not in PARTITIONS:
        raise ReviewSourceError(f"unknown batch partition {partition!r}")
    source_set_digest = _require_string(
        batch.get("allowed_source_set_digest"),
        "batch.allowed_source_set_digest",
    )
    if _SHA256_RE.fullmatch(source_set_digest) is None:
        raise ReviewSourceError("batch source-set digest is invalid")
    source_ids = batch.get("source_ids")
    sources = batch.get("sources")
    if (
        not isinstance(source_ids, list)
        or not source_ids
        or not all(isinstance(item, str) and item for item in source_ids)
    ):
        raise ReviewSourceError("batch source_ids must be a nonempty string array")
    if len(source_ids) != len(set(source_ids)):
        raise ReviewSourceError("batch source_ids repeat a source")
    if not isinstance(sources, list) or not sources:
        raise ReviewSourceError("batch sources must be a nonempty array")

    refs: list[dict[str, str]] = []
    actual_ids: list[str] = []
    for index, source in enumerate(sources, 1):
        if not isinstance(source, dict):
            raise ReviewSourceError(f"batch source {index} must be an object")
        _validate_source_digest(source)
        source_id = _require_string(
            source.get("source_id"), f"batch source {index}.source_id"
        )
        source_digest = _require_string(
            source.get("source_digest"), f"batch source {source_id}.source_digest"
        )
        if _SHA256_RE.fullmatch(source_digest) is None:
            raise ReviewSourceError(
                f"batch source {source_id!r} has an invalid source digest"
            )
        for field in _INTENT_SOURCE_BINDING_FIELDS:
            if field not in source:
                raise ReviewSourceError(
                    f"batch source {source_id!r} is missing {field!r}"
                )
        actual_ids.append(source_id)
        refs.append({"source_id": source_id, "source_digest": source_digest})
    if actual_ids != source_ids:
        raise ReviewSourceError("batch source_ids do not match ordered sources")
    if source_ids != sorted(source_ids):
        raise ReviewSourceError("batch sources must be sorted by source ID")
    return refs


def load_partition_source_set(
    path: Path, partition: str
) -> dict[str, Any]:
    """Load one immutable partition from the text-free chronological split."""
    if partition not in PARTITIONS:
        raise ReviewSourceError(f"unknown source partition {partition!r}")
    split = _load_json(path)
    _validate_split_shape(split)
    refs = _partition_source_refs(split, partition)
    return {
        "manifest_digest": split["manifest_digest"],
        "file_digest": _digest_file(path),
        "source_set_digest": split["partitions"][partition]["source_set_digest"],
        "source_refs": refs,
    }


def validate_intent_output_for_batch(
    batch: dict[str, Any],
    output: dict[str, Any],
    allowed_refs: Sequence[dict[str, str]],
) -> list[dict[str, Any]]:
    """Bind schema-valid intent output to every source in exactly one batch."""
    batch_refs = _batch_source_refs(batch)
    allowed = {
        item["source_id"]: item["source_digest"] for item in allowed_refs
    }
    if len(allowed) != len(allowed_refs):
        raise ReviewSourceError("source-set manifest repeats a source")
    if batch["allowed_source_set_digest"] != _digest_value(
        sorted(allowed_refs, key=lambda item: item["source_id"])
    ):
        raise ReviewSourceError("batch source-set digest mismatch")
    for item in batch_refs:
        if allowed.get(item["source_id"]) != item["source_digest"]:
            raise ReviewSourceError(
                f"batch source digest differs from source set for "
                f"{item['source_id']!r}"
            )
    try:
        validate_intent_batch(output)
    except KnowledgeValidationError as exc:
        raise ReviewSourceError(f"intent output is invalid: {exc}") from exc

    intents = output["intents"]
    expected_ids = [item["source_id"] for item in batch_refs]
    actual_ids = [intent["intent_id"] for intent in intents]
    duplicate_ids = sorted(
        {intent_id for intent_id in actual_ids if actual_ids.count(intent_id) > 1}
    )
    if duplicate_ids:
        raise ReviewSourceError(
            f"intent output contains duplicate dispositions: {duplicate_ids!r}"
        )
    missing = sorted(set(expected_ids) - set(actual_ids))
    extra = sorted(set(actual_ids) - set(expected_ids))
    if missing or extra:
        raise ReviewSourceError(
            f"intent output source coverage mismatch; missing={missing!r}, "
            f"extra={extra!r}"
        )

    sources_by_id = {
        source["source_id"]: source for source in batch["sources"]
    }
    for intent in intents:
        source = sources_by_id[intent["intent_id"]]
        for field in _INTENT_SOURCE_BINDING_FIELDS:
            if intent[field] != source[field]:
                raise ReviewSourceError(
                    f"intent {intent['intent_id']!r} changes source field {field!r}"
                )
        if intent["disposition"] == "mapped":
            normalized_strength = re.sub(
                r"[-\s]+", "_", intent["strength"].strip().lower()
            )
            if normalized_strength in GENERALITIES:
                raise ReviewSourceError(
                    f"intent {intent['intent_id']!r} strength must describe "
                    "enforcement or review priority, not generality"
                )
            expected_draft_ids = [
                f"DRAFT:{intent['intent_id']}:{ordinal}"
                for ordinal in range(1, len(intent["experience_ids"]) + 1)
            ]
            if intent["experience_ids"] != expected_draft_ids:
                raise ReviewSourceError(
                    f"draft intent {intent['intent_id']!r} must use ordered "
                    "temporary experience IDs"
                )
    return intents


def import_intent_batch(
    *,
    batch_path: Path,
    output_path: Path,
    source_set_path: Path,
    partition: str,
    ledger_path: Path,
    expected_batch_digest: str,
) -> dict[str, Any]:
    """Atomically merge one exact, validated Codex output into a draft ledger."""
    if _SHA256_RE.fullmatch(expected_batch_digest) is None:
        raise ReviewSourceError("expected batch digest is invalid")
    if _digest_file(batch_path) != expected_batch_digest:
        raise ReviewSourceError("batch digest mismatch before intent import")
    source_set = load_partition_source_set(source_set_path, partition)
    source_set_file_digest = source_set["file_digest"]
    batch = _load_json(batch_path)
    if batch.get("partition") != partition:
        raise ReviewSourceError("batch partition differs from requested partition")
    output = _load_json(output_path)
    intents = validate_intent_output_for_batch(
        batch, output, source_set["source_refs"]
    )

    existing = read_jsonl(ledger_path) if ledger_path.exists() else []
    if existing:
        try:
            validate_intent_batch({"intents": existing})
        except KnowledgeValidationError as exc:
            raise ReviewSourceError(
                f"existing intent ledger is invalid: {exc}"
            ) from exc
    merged = {intent["intent_id"]: intent for intent in existing}
    if len(merged) != len(existing):
        raise ReviewSourceError("existing intent ledger repeats an intent ID")
    existing_sources = {
        (
            intent["source_kind"],
            intent["project"],
            int(intent["change_number"]),
            intent["root_id"],
        ): intent["intent_id"]
        for intent in existing
    }
    if len(existing_sources) != len(existing):
        raise ReviewSourceError("existing intent ledger repeats a source disposition")
    imported = 0
    for intent in intents:
        locator = (
            intent["source_kind"],
            intent["project"],
            int(intent["change_number"]),
            intent["root_id"],
        )
        prior_source_id = existing_sources.get(locator)
        if prior_source_id is not None and prior_source_id != intent["intent_id"]:
            raise ReviewSourceError(
                f"source disposition already exists as {prior_source_id!r}"
            )
        prior = merged.get(intent["intent_id"])
        if prior is not None and prior != intent:
            raise ReviewSourceError(
                f"intent {intent['intent_id']!r} differs from existing ledger record"
            )
        if prior is None:
            merged[intent["intent_id"]] = intent
            existing_sources[locator] = intent["intent_id"]
            imported += 1

    if _digest_file(batch_path) != expected_batch_digest:
        raise ReviewSourceError("batch digest mismatch before atomic ledger write")
    if _digest_file(source_set_path) != source_set_file_digest:
        raise ReviewSourceError(
            "source-set manifest changed before atomic ledger write"
        )
    write_jsonl(
        ledger_path,
        [merged[intent_id] for intent_id in sorted(merged)],
    )
    return {
        "batch_id": batch["batch_id"],
        "imported": imported,
        "intent_count": len(intents),
        "output_digest": _digest_file(output_path),
        "source_set_digest": source_set["source_set_digest"],
    }


def replace_intent_batch(
    *,
    batch_path: Path,
    output_path: Path,
    source_set_path: Path,
    partition: str,
    ledger_path: Path,
    expected_batch_digest: str,
    expected_ledger_digest: str,
) -> dict[str, Any]:
    """Atomically replace every existing disposition from one validated batch."""
    if _SHA256_RE.fullmatch(expected_batch_digest) is None:
        raise ReviewSourceError("expected batch digest is invalid")
    if _SHA256_RE.fullmatch(expected_ledger_digest) is None:
        raise ReviewSourceError("expected ledger digest is invalid")
    if not ledger_path.is_file():
        raise ReviewSourceError("intent ledger does not exist for replacement")
    if _digest_file(batch_path) != expected_batch_digest:
        raise ReviewSourceError("batch digest mismatch before intent replacement")
    if _digest_file(ledger_path) != expected_ledger_digest:
        raise ReviewSourceError("ledger digest mismatch before intent replacement")

    source_set = load_partition_source_set(source_set_path, partition)
    source_set_file_digest = source_set["file_digest"]
    batch = _load_json(batch_path)
    if batch.get("partition") != partition:
        raise ReviewSourceError("batch partition differs from requested partition")
    output = _load_json(output_path)
    intents = validate_intent_output_for_batch(
        batch, output, source_set["source_refs"]
    )

    existing = read_jsonl(ledger_path)
    try:
        validate_intent_batch({"intents": existing})
    except KnowledgeValidationError as exc:
        raise ReviewSourceError(
            f"existing intent ledger is invalid: {exc}"
        ) from exc
    merged = {intent["intent_id"]: intent for intent in existing}
    if len(merged) != len(existing):
        raise ReviewSourceError("existing intent ledger repeats an intent ID")
    existing_sources = {
        (
            intent["source_kind"],
            intent["project"],
            int(intent["change_number"]),
            intent["root_id"],
        ): intent["intent_id"]
        for intent in existing
    }
    if len(existing_sources) != len(existing):
        raise ReviewSourceError("existing intent ledger repeats a source disposition")

    replaced = 0
    prior_records: list[dict[str, Any]] = []
    for intent in intents:
        prior = merged.get(intent["intent_id"])
        if prior is None:
            raise ReviewSourceError(
                f"whole-batch replacement is missing existing intent "
                f"{intent['intent_id']!r}"
            )
        locator = (
            intent["source_kind"],
            intent["project"],
            int(intent["change_number"]),
            intent["root_id"],
        )
        if existing_sources.get(locator) != intent["intent_id"]:
            raise ReviewSourceError(
                f"replacement changes the source identity for "
                f"{intent['intent_id']!r}"
            )
        prior_records.append(prior)
        if prior != intent:
            replaced += 1
        merged[intent["intent_id"]] = intent

    if _digest_file(batch_path) != expected_batch_digest:
        raise ReviewSourceError("batch digest mismatch before atomic ledger write")
    if _digest_file(source_set_path) != source_set_file_digest:
        raise ReviewSourceError(
            "source-set manifest changed before atomic ledger write"
        )
    if _digest_file(ledger_path) != expected_ledger_digest:
        raise ReviewSourceError("ledger digest mismatch before atomic ledger write")
    write_jsonl(
        ledger_path,
        [merged[intent_id] for intent_id in sorted(merged)],
    )
    return {
        "batch_id": batch["batch_id"],
        "intent_count": len(intents),
        "replaced": replaced,
        "previous_ledger_digest": expected_ledger_digest,
        "ledger_digest": _digest_file(ledger_path),
        "previous_records_digest": _digest_value(prior_records),
        "replacement_records_digest": _digest_value(intents),
        "output_digest": _digest_file(output_path),
        "source_set_digest": source_set["source_set_digest"],
    }


def _load_intent_runtime_batches(
    batches_dir: Path,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    manifest_path = batches_dir / "manifest.json"
    if manifest_path.is_symlink() or not manifest_path.is_file():
        raise ReviewSourceError("runtime batch manifest is missing or is a symlink")
    manifest = _load_json(manifest_path)
    required = {
        "schema_version",
        "partition",
        "source_count",
        "source_set_digest",
        "max_sources_per_batch",
        "batch_count",
        "batches",
        "batch_set_digest",
        "manifest_digest",
    }
    if set(manifest) != required:
        raise ReviewSourceError("runtime batch manifest fields differ from contract")
    if manifest.get("manifest_digest") != _manifest_digest(manifest):
        raise ReviewSourceError("runtime batch manifest digest mismatch")
    if manifest.get("schema_version") != SCHEMA_VERSION:
        raise ReviewSourceError("runtime batch manifest schema version is unsupported")
    if manifest.get("partition") not in PARTITIONS:
        raise ReviewSourceError("runtime batch manifest partition is invalid")
    if _SHA256_RE.fullmatch(str(manifest.get("source_set_digest"))) is None:
        raise ReviewSourceError("runtime batch manifest source-set digest is invalid")
    entries = manifest.get("batches")
    if not isinstance(entries, list) or not entries:
        raise ReviewSourceError("runtime batch manifest has no batches")
    if manifest.get("batch_count") != len(entries):
        raise ReviewSourceError("runtime batch manifest count mismatch")
    if manifest.get("batch_set_digest") != _digest_value(entries):
        raise ReviewSourceError("runtime batch-set digest mismatch")

    batches: list[dict[str, Any]] = []
    all_refs: list[dict[str, str]] = []
    seen_batch_ids: set[str] = set()
    seen_paths: set[str] = set()
    for entry in entries:
        entry_fields = {
            "batch_id",
            "path",
            "digest",
            "source_refs",
            "source_refs_digest",
        }
        if not isinstance(entry, dict) or set(entry) != entry_fields:
            raise ReviewSourceError("runtime batch entry fields differ from contract")
        batch_id = entry.get("batch_id")
        if not isinstance(batch_id, str) or not batch_id:
            raise ReviewSourceError("runtime batch ID is invalid")
        relative = entry.get("path")
        if (
            not isinstance(relative, str)
            or not relative
            or Path(relative).name != relative
        ):
            raise ReviewSourceError("runtime batch path is not a plain filename")
        if batch_id in seen_batch_ids or relative in seen_paths:
            raise ReviewSourceError("runtime batch manifest repeats a batch or path")
        seen_batch_ids.add(batch_id)
        seen_paths.add(relative)
        path = batches_dir / relative
        if path.is_symlink() or not path.is_file():
            raise ReviewSourceError(f"runtime batch {relative!r} is missing")
        if _digest_file(path) != entry.get("digest"):
            raise ReviewSourceError(f"runtime batch {relative!r} digest mismatch")
        batch = _load_json(path)
        refs = _batch_source_refs(batch)
        if batch["batch_id"] != entry.get("batch_id"):
            raise ReviewSourceError(f"runtime batch {relative!r} ID mismatch")
        if batch["partition"] != manifest["partition"]:
            raise ReviewSourceError(f"runtime batch {relative!r} partition mismatch")
        if batch["allowed_source_set_digest"] != manifest["source_set_digest"]:
            raise ReviewSourceError(
                f"runtime batch {relative!r} source-set digest mismatch"
            )
        if refs != entry.get("source_refs"):
            raise ReviewSourceError(f"runtime batch {relative!r} source refs mismatch")
        if _digest_value(refs) != entry.get("source_refs_digest"):
            raise ReviewSourceError(
                f"runtime batch {relative!r} source-ref digest mismatch"
            )
        batches.append(batch)
        all_refs.extend(refs)

    if len(all_refs) != len({item["source_id"] for item in all_refs}):
        raise ReviewSourceError("runtime batches repeat a source")
    ordered_refs = sorted(all_refs, key=lambda item: item["source_id"])
    if manifest.get("source_count") != len(ordered_refs):
        raise ReviewSourceError("runtime manifest source count mismatch")
    if manifest.get("source_set_digest") != _digest_value(ordered_refs):
        raise ReviewSourceError("runtime manifest source-set digest mismatch")
    if manifest.get("max_sources_per_batch") != max(
        len(batch["source_ids"]) for batch in batches
    ):
        raise ReviewSourceError("runtime manifest batch-size limit mismatch")
    return manifest, batches


def prepare_intent_recuration_runtime(
    *,
    batches_dir: Path,
    ledger_path: Path,
    output_dir: Path,
    requested_source_ids: Sequence[str],
    failed_batch_ids: Sequence[str] = (),
) -> dict[str, Any]:
    """Put whole problem batches first while retaining the frozen full inventory."""
    manifest, batches = _load_intent_runtime_batches(batches_dir)
    intents = read_jsonl(ledger_path)
    try:
        validate_intent_batch({"intents": intents})
    except KnowledgeValidationError as exc:
        raise ReviewSourceError(f"intent ledger is invalid: {exc}") from exc
    intents_by_id = {intent["intent_id"]: intent for intent in intents}
    if len(intents_by_id) != len(intents):
        raise ReviewSourceError("intent ledger repeats an intent ID")
    sources_by_id = {
        source["source_id"]: source
        for batch in batches
        for source in batch["sources"]
    }
    batch_ids = [batch["batch_id"] for batch in batches]
    failed = set(failed_batch_ids)
    if len(failed) != len(failed_batch_ids):
        raise ReviewSourceError("failed recuration batch IDs repeat a batch")
    unknown_failed = sorted(failed - set(batch_ids))
    if unknown_failed:
        raise ReviewSourceError(
            f"failed recuration batches are unknown: {unknown_failed!r}"
        )
    ordered_failed = [batch_id for batch_id in batch_ids if batch_id in failed]
    failed_source_ids = {
        source_id
        for batch in batches
        if batch["batch_id"] in failed
        for source_id in batch["source_ids"]
    }
    present_failed = sorted(failed_source_ids & set(intents_by_id))
    if present_failed:
        raise ReviewSourceError(
            "a declared failed batch must be wholly absent from the intent ledger; "
            f"present={present_failed!r}"
        )
    missing = sorted(set(sources_by_id) - set(intents_by_id))
    extra = sorted(set(intents_by_id) - set(sources_by_id))
    if extra or set(missing) != failed_source_ids:
        raise ReviewSourceError(
            "intent recuration requires a complete intent ledger; "
            f"missing={missing!r}, extra={extra!r}"
        )
    for intent_id, intent in intents_by_id.items():
        source = sources_by_id[intent_id]
        for field in _INTENT_SOURCE_BINDING_FIELDS:
            if intent[field] != source[field]:
                raise ReviewSourceError(
                    f"intent {intent_id!r} changes source field {field!r}"
                )

    requested = set(requested_source_ids)
    if len(requested) != len(requested_source_ids):
        raise ReviewSourceError("requested recuration source IDs repeat a source")
    unknown_requested = sorted(requested - set(sources_by_id))
    if unknown_requested:
        raise ReviewSourceError(
            f"requested recuration sources are unknown: {unknown_requested!r}"
        )
    source_reasons: dict[str, list[str]] = {}
    for intent_id, intent in intents_by_id.items():
        reasons: list[str] = []
        if intent["disposition"] == "ambiguous_pending_context":
            reasons.append("ambiguous_pending_context")
        if intent["disposition"] == "mapped":
            normalized_strength = re.sub(
                r"[-\s]+", "_", intent["strength"].strip().lower()
            )
            if normalized_strength in GENERALITIES:
                reasons.append("invalid_strength_generality")
        if intent_id in requested:
            reasons.append("requested_audit")
        if reasons:
            source_reasons[intent_id] = reasons
    for source_id in sorted(failed_source_ids):
        reasons = ["missing_failed_batch"]
        if source_id in requested:
            reasons.append("requested_audit")
        source_reasons[source_id] = reasons
    if not source_reasons:
        raise ReviewSourceError("intent recuration selection is empty")

    selected_batch_ids = {
        batch["batch_id"]
        for batch in batches
        if set(batch["source_ids"]) & set(source_reasons)
    }
    ordered_batches = [
        batch for batch in batches if batch["batch_id"] in selected_batch_ids
    ] + [batch for batch in batches if batch["batch_id"] not in selected_batch_ids]
    _write_runtime_batches(output_dir, ordered_batches)
    output_manifest = _load_json(output_dir / "manifest.json")
    selection: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "input_batch_manifest_digest": manifest["manifest_digest"],
        "input_ledger_digest": _digest_file(ledger_path),
        "output_batch_manifest_digest": output_manifest["manifest_digest"],
        "failed_batch_ids": ordered_failed,
        "selected_batch_count": len(selected_batch_ids),
        "selected_batch_ids": [
            batch["batch_id"] for batch in ordered_batches[: len(selected_batch_ids)]
        ],
        "selected_source_count": len(source_reasons),
        "source_reasons": {
            source_id: source_reasons[source_id] for source_id in sorted(source_reasons)
        },
    }
    selection["selection_digest"] = _manifest_digest(selection)
    write_json(output_dir / "selection.json", selection)
    return selection


def _load_intent_recuration_projection(
    *,
    batches_dir: Path,
    selection_path: Path,
    canonical_ledger_path: Path,
    repair_ledger_path: Path,
) -> dict[str, Any]:
    """Validate and project a whole-batch repair without changing the ledger."""

    manifest, batches = _load_intent_runtime_batches(batches_dir)
    selection = _load_json(selection_path)
    required_selection = {
        "schema_version",
        "input_batch_manifest_digest",
        "input_ledger_digest",
        "output_batch_manifest_digest",
        "failed_batch_ids",
        "selected_batch_count",
        "selected_batch_ids",
        "selected_source_count",
        "source_reasons",
        "selection_digest",
    }
    if set(selection) != required_selection:
        raise ReviewSourceError("intent recuration selection fields differ from contract")
    if selection.get("selection_digest") != _digest_value(
        {key: value for key, value in selection.items() if key != "selection_digest"}
    ):
        raise ReviewSourceError("intent recuration selection digest mismatch")
    if selection.get("output_batch_manifest_digest") != manifest["manifest_digest"]:
        raise ReviewSourceError("intent recuration batch manifest digest mismatch")

    selected_count = selection.get("selected_batch_count")
    selected_ids = selection.get("selected_batch_ids")
    failed_ids = selection.get("failed_batch_ids")
    reasons = selection.get("source_reasons")
    if (
        isinstance(selected_count, bool)
        or not isinstance(selected_count, int)
        or selected_count < 1
        or not isinstance(selected_ids, list)
        or len(selected_ids) != selected_count
        or len(selected_ids) != len(set(selected_ids))
        or not all(isinstance(item, str) and item for item in selected_ids)
        or not isinstance(failed_ids, list)
        or len(failed_ids) != len(set(failed_ids))
        or not set(failed_ids).issubset(selected_ids)
        or not isinstance(reasons, dict)
    ):
        raise ReviewSourceError("intent recuration selection is malformed")
    selected_batches = batches[:selected_count]
    if [batch["batch_id"] for batch in selected_batches] != selected_ids:
        raise ReviewSourceError("intent recuration selected batch order mismatch")
    selected_source_ids = {
        source_id for batch in selected_batches for source_id in batch["source_ids"]
    }
    if (
        selection.get("selected_source_count") != len(reasons)
        or not set(reasons).issubset(selected_source_ids)
    ):
        raise ReviewSourceError("intent recuration source reasons are malformed")
    derived_selected_ids = [
        batch["batch_id"]
        for batch in batches
        if set(batch["source_ids"]) & set(reasons)
    ]
    if derived_selected_ids != selected_ids:
        raise ReviewSourceError("intent recuration reasons do not select frozen batches")

    if not canonical_ledger_path.is_file() or not repair_ledger_path.is_file():
        raise ReviewSourceError("canonical and repair intent ledgers must exist")
    if selection.get("input_ledger_digest") != _digest_file(canonical_ledger_path):
        raise ReviewSourceError("intent recuration input ledger digest mismatch")
    existing = read_jsonl(canonical_ledger_path)
    repair = read_jsonl(repair_ledger_path)
    try:
        validate_intent_batch({"intents": existing})
        validate_intent_batch({"intents": repair})
    except KnowledgeValidationError as exc:
        raise ReviewSourceError(f"intent recuration ledger is invalid: {exc}") from exc
    existing_by_id = {intent["intent_id"]: intent for intent in existing}
    repair_by_id = {intent["intent_id"]: intent for intent in repair}
    if len(existing_by_id) != len(existing) or len(repair_by_id) != len(repair):
        raise ReviewSourceError("intent recuration ledger repeats an intent ID")

    sources_by_id = {
        source["source_id"]: source for batch in batches for source in batch["sources"]
    }
    failed_source_ids = {
        source_id
        for batch in selected_batches
        if batch["batch_id"] in failed_ids
        for source_id in batch["source_ids"]
    }
    if set(existing_by_id) != set(sources_by_id) - failed_source_ids:
        raise ReviewSourceError("canonical ledger coverage differs from frozen repair")
    if set(repair_by_id) != selected_source_ids:
        raise ReviewSourceError("repair ledger does not exactly cover selected batches")

    allowed_refs = sorted(
        (
            {"source_id": source_id, "source_digest": source["source_digest"]}
            for source_id, source in sources_by_id.items()
        ),
        key=lambda item: item["source_id"],
    )
    for batch in selected_batches:
        batch_intents = [repair_by_id[source_id] for source_id in batch["source_ids"]]
        validate_intent_output_for_batch(
            batch, {"intents": batch_intents}, allowed_refs
        )
    for intent_id, intent in existing_by_id.items():
        source = sources_by_id[intent_id]
        for field in _INTENT_SOURCE_BINDING_FIELDS:
            if intent[field] != source[field]:
                raise ReviewSourceError(
                    f"intent {intent_id!r} changes source field {field!r}"
                )

    projected = dict(existing_by_id)
    projected.update(repair_by_id)
    if set(projected) != set(sources_by_id):
        raise ReviewSourceError("projected intent repair does not cover every source")
    return {
        "manifest": manifest,
        "batches": batches,
        "selection": selection,
        "selected_batches": selected_batches,
        "sources_by_id": sources_by_id,
        "existing_by_id": existing_by_id,
        "repair_by_id": repair_by_id,
        "projected": projected,
        "allowed_refs": allowed_refs,
    }


def _raw_review_root(comment_id: str, comments_by_id: dict[str, dict[str, Any]]) -> str:
    seen: set[str] = set()
    current = comment_id
    while True:
        if current in seen:
            raise ReviewSourceError("raw Gerrit comment reply chain contains a cycle")
        seen.add(current)
        comment = comments_by_id.get(current)
        if comment is None:
            raise ReviewSourceError("raw Gerrit comment reply chain is incomplete")
        parent = comment.get("in_reply_to")
        if parent is None:
            return current
        if not isinstance(parent, str) or not parent:
            raise ReviewSourceError("raw Gerrit comment has an invalid reply locator")
        current = parent


def _safe_exhaustive_change_roots(
    raw: dict[str, Any], *, target_root_id: str
) -> list[dict[str, Any]]:
    comments_by_file = raw.get("comments")
    if not isinstance(comments_by_file, dict):
        raise ReviewSourceError("raw Gerrit change has malformed human comments")
    located: list[tuple[str, dict[str, Any]]] = []
    comments_by_id: dict[str, dict[str, Any]] = {}
    files_by_id: dict[str, str] = {}
    for file_name, comments in comments_by_file.items():
        if not isinstance(file_name, str) or not isinstance(comments, list):
            raise ReviewSourceError("raw Gerrit comments use a malformed file entry")
        for comment in comments:
            if not isinstance(comment, dict):
                raise ReviewSourceError("raw Gerrit comment must be an object")
            comment_id = comment.get("id")
            message = comment.get("message")
            if (
                not isinstance(comment_id, str)
                or not comment_id
                or not isinstance(message, str)
                or not message.strip()
            ):
                raise ReviewSourceError("raw Gerrit comment lacks an ID or message")
            if comment_id in comments_by_id:
                raise ReviewSourceError("raw Gerrit change repeats a comment ID")
            comments_by_id[comment_id] = comment
            files_by_id[comment_id] = file_name
            located.append((file_name, comment))

    grouped: dict[str, list[tuple[str, dict[str, Any]]]] = {}
    for file_name, comment in located:
        root_id = _raw_review_root(comment["id"], comments_by_id)
        grouped.setdefault(root_id, []).append((file_name, comment))
    if target_root_id not in grouped:
        raise ReviewSourceError("pending intent root is absent from raw Gerrit export")

    roots: list[dict[str, Any]] = []
    for root_id, comments in grouped.items():
        if root_id == target_root_id:
            continue
        root_comment = comments_by_id[root_id]
        root_file = files_by_id[root_id]
        safe_comments: list[dict[str, Any]] = []
        for file_name, comment in sorted(
            comments,
            key=lambda item: (
                str(item[1].get("updated", "")),
                item[1]["id"],
            ),
        ):
            safe = {
                field: deepcopy(comment[field])
                for field in _COMMENT_FIELDS
                if field in comment
            }
            safe["file"] = file_name
            safe["message_digest"] = hashlib.sha256(
                comment["message"].encode("utf-8")
            ).hexdigest()
            safe_comments.append(safe)
        roots.append(
            {
                "relation": "same_change_export",
                "root_id": root_id,
                "file": root_file,
                "line": deepcopy(root_comment.get("line")),
                "patch_set": deepcopy(root_comment.get("patch_set")),
                "updated": deepcopy(root_comment.get("updated")),
                "comments": safe_comments,
            }
        )
    roots.sort(
        key=lambda item: (
            str(item.get("updated", "")),
            str(item.get("file", "")),
            str(item.get("root_id", "")),
        )
    )
    return roots


def _exhaustive_resolution_search(
    *,
    source: dict[str, Any],
    corpus_dir: Path,
    context_manifest: dict[str, Any],
    context_manifest_path: Path,
) -> dict[str, Any]:
    expected = context_manifest.get("expected_requests")
    completed = context_manifest.get("completed_requests")
    failed = context_manifest.get("failed_requests")
    requests = context_manifest.get("requests")
    if (
        isinstance(expected, bool)
        or not isinstance(expected, int)
        or expected < 1
        or completed != expected
        or failed != []
        or not isinstance(requests, list)
        or len(requests) != expected
    ):
        raise ReviewSourceError("context export is not proven complete")

    artifact_path = _resolve_context_ref(corpus_dir, source["context_ref"])
    if artifact_path.is_symlink() or not artifact_path.is_file():
        raise ReviewSourceError("pending intent context artifact is unavailable")
    if _digest_file(artifact_path) != source["context_digest"]:
        raise ReviewSourceError("pending intent context artifact digest mismatch")
    artifact = _load_json(artifact_path)
    endpoint = _require_string(artifact.get("endpoint"), "context endpoint")
    expected_artifact = source["context_ref"]
    if expected_artifact.startswith(f"{corpus_dir.name}/"):
        expected_artifact = expected_artifact[len(corpus_dir.name) + 1 :]
    matches = [
        request
        for request in requests
        if isinstance(request, dict)
        and request.get("project") == source["project"]
        and request.get("change_number") == source["change_number"]
        and request.get("patch_set") == source["patch_set"]
        and request.get("file") == source["file"]
        and request.get("artifact") == expected_artifact
        and request.get("artifact_digest") == source["context_digest"]
        and isinstance(request.get("source_root_ids"), list)
        and source["root_id"] in request["source_root_ids"]
    ]
    if len(matches) != 1:
        raise ReviewSourceError("pending intent lacks one completed context request")
    request = matches[0]
    if request.get("status") not in {"completed", "resumed"}:
        raise ReviewSourceError("pending intent context request did not complete")

    raw_path = (
        corpus_dir
        / "raw"
        / source["project"]
        / f"{source['change_number']}.json"
    )
    if raw_path.is_symlink() or not raw_path.is_file():
        raise ReviewSourceError("pending intent raw Gerrit bundle is unavailable")
    raw = _load_json(raw_path)
    same_change_roots = _safe_exhaustive_change_roots(
        raw, target_root_id=source["root_id"]
    )
    return {
        "mode": "exhaustive",
        "endpoint": endpoint,
        "attempts": [
            "Read the exact resolved thread and its review-time context artifact.",
            "Read every available same-file and same-review-event antecedent.",
            "Read every other human review root and reply in the complete raw change export.",
        ],
        "context_ref": source["context_ref"],
        "context_digest": source["context_digest"],
        "context_manifest_ref": f"{corpus_dir.name}/{context_manifest_path.name}",
        "context_manifest_digest": _digest_file(context_manifest_path),
        "context_export": {
            "expected_requests": expected,
            "completed_requests": completed,
            "failed_requests": 0,
            "request_status": request["status"],
        },
        "raw_change_ref": (
            f"{corpus_dir.name}/raw/{source['project']}/"
            f"{source['change_number']}.json"
        ),
        "raw_change_digest": _digest_file(raw_path),
        "same_change_root_count": len(same_change_roots),
        "same_change_review_roots": same_change_roots,
    }


def prepare_intent_resolution_followup_runtime(
    *,
    batches_dir: Path,
    parent_selection_path: Path,
    canonical_ledger_path: Path,
    parent_repair_ledger_path: Path,
    corpus_dir: Path,
    context_manifest_path: Path,
    output_dir: Path,
) -> dict[str, Any]:
    """Reorder pending repair batches and attach exhaustive anonymous context."""

    projection = _load_intent_recuration_projection(
        batches_dir=batches_dir,
        selection_path=parent_selection_path,
        canonical_ledger_path=canonical_ledger_path,
        repair_ledger_path=parent_repair_ledger_path,
    )
    pending_ids = sorted(
        intent_id
        for intent_id, intent in projection["projected"].items()
        if intent["disposition"] == "ambiguous_pending_context"
    )
    if not pending_ids:
        raise ReviewSourceError("intent resolution follow-up has no pending sources")
    parent_selected_ids = {
        batch["batch_id"] for batch in projection["selected_batches"]
    }
    selected_ids = [
        batch["batch_id"]
        for batch in projection["batches"]
        if set(batch["source_ids"]) & set(pending_ids)
    ]
    if not set(selected_ids).issubset(parent_selected_ids):
        raise ReviewSourceError("pending follow-up escapes the parent repair batches")

    context_manifest = _load_json(context_manifest_path)
    rewritten: list[dict[str, Any]] = []
    resolution_evidence: dict[str, Any] = {}
    for original in projection["batches"]:
        batch = deepcopy(original)
        for source in batch["sources"]:
            if source["source_id"] not in pending_ids:
                continue
            context = source.get("context")
            if not isinstance(context, dict):
                raise ReviewSourceError("pending source lacks its bounded context")
            search = _exhaustive_resolution_search(
                source=source,
                corpus_dir=corpus_dir.resolve(),
                context_manifest=context_manifest,
                context_manifest_path=context_manifest_path.resolve(),
            )
            context["resolution_search"] = search
            resolution_evidence[source["source_id"]] = search
        rewritten.append(batch)
    selected_set = set(selected_ids)
    ordered = [batch for batch in rewritten if batch["batch_id"] in selected_set]
    ordered.extend(batch for batch in rewritten if batch["batch_id"] not in selected_set)
    _write_runtime_batches(output_dir, ordered)
    output_manifest = _load_json(output_dir / "manifest.json")
    selected_source_ids = [
        source_id
        for batch in ordered[: len(selected_ids)]
        for source_id in batch["source_ids"]
    ]
    selection: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "kind": "intent_resolution_followup",
        "input_batch_manifest_digest": projection["manifest"]["manifest_digest"],
        "output_batch_manifest_digest": output_manifest["manifest_digest"],
        "parent_selection_digest": projection["selection"]["selection_digest"],
        "parent_selection_file_digest": _digest_file(parent_selection_path),
        "canonical_ledger_digest": _digest_file(canonical_ledger_path),
        "parent_repair_ledger_digest": _digest_file(parent_repair_ledger_path),
        "context_manifest_digest": _digest_file(context_manifest_path),
        "selected_batch_count": len(selected_ids),
        "selected_batch_ids": selected_ids,
        "selected_source_count": len(selected_source_ids),
        "pending_source_ids": pending_ids,
        "resolution_evidence_digest": _digest_value(resolution_evidence),
    }
    selection["selection_digest"] = _manifest_digest(selection)
    write_json(output_dir / "selection.json", selection)
    return selection


def validate_followup_resolution_disposition(
    source: dict[str, Any], intent: dict[str, Any]
) -> None:
    """Bind permanent failure evidence to the exhaustive search actually run."""

    search = source.get("context", {}).get("resolution_search")
    if not isinstance(search, dict) or search.get("mode") != "exhaustive":
        raise ReviewSourceError("follow-up source lacks exhaustive search evidence")
    if intent.get("disposition") != "unresolvable_context":
        return
    evidence = intent.get("unresolvable_evidence")
    if not isinstance(evidence, dict):
        raise ReviewSourceError("unresolvable follow-up lacks failure evidence")
    if evidence.get("endpoint") != search.get("endpoint"):
        raise ReviewSourceError("unresolvable follow-up endpoint differs from search")
    expected_attempts = search.get("attempts")
    actual_attempts = evidence.get("attempts")
    if (
        not isinstance(expected_attempts, list)
        or not expected_attempts
        or not isinstance(actual_attempts, list)
        or len(actual_attempts) < len(expected_attempts)
    ):
        raise ReviewSourceError("unresolvable follow-up attempts differ from search")
    normalized_attempts = [
        re.sub(r"[-\s]+", "_", attempt.casefold())
        for attempt in actual_attempts
        if isinstance(attempt, str)
    ]
    required_concepts = (
        ("exact", "thread", "context"),
        ("same_file", "same_review_event"),
        ("human", "review", "root", "complete"),
    )
    if any(
        not any(all(token in attempt for token in concept) for attempt in normalized_attempts)
        for concept in required_concepts
    ):
        raise ReviewSourceError("unresolvable follow-up attempts omit a search stage")


def merge_intent_recuration_repairs(
    *,
    parent_batches_dir: Path,
    parent_selection_path: Path,
    parent_repair_ledger_path: Path,
    followup_batches_dir: Path,
    followup_selection_path: Path,
    followup_repair_ledger_path: Path,
    output_ledger_path: Path,
    audit_path: Path,
) -> dict[str, Any]:
    """Replace complete follow-up batches in a parent repair ledger."""

    if output_ledger_path.exists() or audit_path.exists():
        raise ReviewSourceError("merged repair ledger or audit already exists")
    followup_manifest, followup_batches = _load_intent_runtime_batches(
        followup_batches_dir
    )
    followup_selection = _load_json(followup_selection_path)
    required_followup = {
        "schema_version",
        "kind",
        "input_batch_manifest_digest",
        "output_batch_manifest_digest",
        "parent_selection_digest",
        "parent_selection_file_digest",
        "canonical_ledger_digest",
        "parent_repair_ledger_digest",
        "context_manifest_digest",
        "selected_batch_count",
        "selected_batch_ids",
        "selected_source_count",
        "pending_source_ids",
        "resolution_evidence_digest",
        "selection_digest",
    }
    if set(followup_selection) != required_followup:
        raise ReviewSourceError("intent resolution selection fields differ from contract")
    if followup_selection.get("selection_digest") != _digest_value(
        {
            key: value
            for key, value in followup_selection.items()
            if key != "selection_digest"
        }
    ):
        raise ReviewSourceError("intent resolution selection digest mismatch")
    if followup_selection.get("kind") != "intent_resolution_followup":
        raise ReviewSourceError("intent resolution selection kind is invalid")
    if (
        followup_selection.get("output_batch_manifest_digest")
        != followup_manifest["manifest_digest"]
    ):
        raise ReviewSourceError("intent resolution runtime manifest mismatch")

    parent_selection_file_digest = _digest_file(parent_selection_path)
    parent_selection = _load_json(parent_selection_path)
    parent_input_digest = parent_selection.get("input_ledger_digest")
    if not isinstance(parent_input_digest, str):
        raise ReviewSourceError("parent intent selection lacks its ledger digest")
    parent_manifest, parent_batches = _load_intent_runtime_batches(
        parent_batches_dir
    )
    if followup_selection.get("input_batch_manifest_digest") != parent_manifest[
        "manifest_digest"
    ]:
        raise ReviewSourceError("follow-up input batch manifest changed")
    if followup_selection.get("parent_selection_digest") != parent_selection.get(
        "selection_digest"
    ):
        raise ReviewSourceError("follow-up parent selection changed")
    if (
        followup_selection.get("parent_selection_file_digest")
        != parent_selection_file_digest
    ):
        raise ReviewSourceError("follow-up parent selection file changed")
    if (
        followup_selection.get("parent_repair_ledger_digest")
        != _digest_file(parent_repair_ledger_path)
    ):
        raise ReviewSourceError("follow-up parent repair ledger changed")
    if followup_selection.get("canonical_ledger_digest") != parent_input_digest:
        raise ReviewSourceError("follow-up canonical ledger binding changed")

    selected_count = followup_selection.get("selected_batch_count")
    selected_ids = followup_selection.get("selected_batch_ids")
    pending_ids = followup_selection.get("pending_source_ids")
    if (
        isinstance(selected_count, bool)
        or not isinstance(selected_count, int)
        or selected_count < 1
        or not isinstance(selected_ids, list)
        or len(selected_ids) != selected_count
        or not isinstance(pending_ids, list)
        or not pending_ids
        or len(pending_ids) != len(set(pending_ids))
    ):
        raise ReviewSourceError("intent resolution selection is malformed")
    selected_followup = followup_batches[:selected_count]
    if [batch["batch_id"] for batch in selected_followup] != selected_ids:
        raise ReviewSourceError("intent resolution selected batch order mismatch")
    parent_by_batch = {batch["batch_id"]: batch for batch in parent_batches}
    for batch in selected_followup:
        parent = parent_by_batch.get(batch["batch_id"])
        if parent is None or _batch_source_refs(parent) != _batch_source_refs(batch):
            raise ReviewSourceError("follow-up batch source inventory changed")
    selected_source_ids = {
        source_id for batch in selected_followup for source_id in batch["source_ids"]
    }
    if followup_selection.get("selected_source_count") != len(selected_source_ids):
        raise ReviewSourceError("intent resolution selected source count mismatch")
    derived_ids = [
        batch["batch_id"]
        for batch in followup_batches
        if set(batch["source_ids"]) & set(pending_ids)
    ]
    if derived_ids != selected_ids or not set(pending_ids).issubset(selected_source_ids):
        raise ReviewSourceError("intent resolution pending sources changed")

    parent_repair = read_jsonl(parent_repair_ledger_path)
    followup_repair = read_jsonl(followup_repair_ledger_path)
    try:
        validate_intent_batch({"intents": parent_repair})
        validate_intent_batch({"intents": followup_repair})
    except KnowledgeValidationError as exc:
        raise ReviewSourceError(f"intent resolution repair is invalid: {exc}") from exc
    parent_repair_by_id = {intent["intent_id"]: intent for intent in parent_repair}
    followup_repair_by_id = {
        intent["intent_id"]: intent for intent in followup_repair
    }
    if len(parent_repair_by_id) != len(parent_repair) or len(
        followup_repair_by_id
    ) != len(followup_repair):
        raise ReviewSourceError("intent resolution repair repeats an intent ID")
    parent_selected_count = parent_selection.get("selected_batch_count")
    if isinstance(parent_selected_count, bool) or not isinstance(
        parent_selected_count, int
    ):
        raise ReviewSourceError("parent intent selection is malformed")
    parent_selected = parent_batches[:parent_selected_count]
    parent_source_ids = {
        source_id for batch in parent_selected for source_id in batch["source_ids"]
    }
    if set(parent_repair_by_id) != parent_source_ids:
        raise ReviewSourceError("parent repair coverage changed")
    if set(followup_repair_by_id) != selected_source_ids:
        raise ReviewSourceError("follow-up repair does not cover complete batches")
    if not set(selected_ids).issubset(
        {batch["batch_id"] for batch in parent_selected}
    ):
        raise ReviewSourceError("follow-up repair escapes parent repair selection")

    allowed_refs = sorted(
        (
            ref
            for batch in parent_batches
            for ref in _batch_source_refs(batch)
        ),
        key=lambda item: item["source_id"],
    )
    for batch in selected_followup:
        validate_intent_output_for_batch(
            batch,
            {
                "intents": [
                    followup_repair_by_id[source_id]
                    for source_id in batch["source_ids"]
                ]
            },
            allowed_refs,
        )
        sources_by_id = {
            source["source_id"]: source for source in batch["sources"]
        }
        for source_id in set(batch["source_ids"]) & set(pending_ids):
            validate_followup_resolution_disposition(
                sources_by_id[source_id], followup_repair_by_id[source_id]
            )

    merged = dict(parent_repair_by_id)
    merged.update(followup_repair_by_id)
    ordered = [
        merged[source_id]
        for batch in parent_selected
        for source_id in batch["source_ids"]
    ]
    for batch in parent_selected:
        validate_intent_output_for_batch(
            batch,
            {"intents": [merged[source_id] for source_id in batch["source_ids"]]},
            allowed_refs,
        )
    if any(
        intent["disposition"] == "ambiguous_pending_context" for intent in ordered
    ):
        raise ReviewSourceError("merged repair ledger retains pending context")

    parent_repair_digest = _digest_file(parent_repair_ledger_path)
    followup_repair_digest = _digest_file(followup_repair_ledger_path)
    followup_selection_digest = _digest_file(followup_selection_path)
    if _digest_file(parent_repair_ledger_path) != parent_repair_digest:
        raise ReviewSourceError("parent repair changed before merge write")
    if _digest_file(followup_repair_ledger_path) != followup_repair_digest:
        raise ReviewSourceError("follow-up repair changed before merge write")
    if _digest_file(followup_selection_path) != followup_selection_digest:
        raise ReviewSourceError("follow-up selection changed before merge write")
    write_jsonl(output_ledger_path, ordered)
    audit: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "kind": "intent_recuration_repair_merge",
        "parent_selection_digest": parent_selection["selection_digest"],
        "followup_selection_digest": followup_selection["selection_digest"],
        "parent_repair_digest": parent_repair_digest,
        "followup_repair_digest": followup_repair_digest,
        "merged_repair_digest": _digest_file(output_ledger_path),
        "selected_batch_count": selected_count,
        "selected_source_count": len(selected_source_ids),
        "resolved_pending_count": len(pending_ids),
        "record_count": len(ordered),
    }
    audit["audit_digest"] = _manifest_digest(audit)
    write_json(audit_path, audit)
    return audit


def apply_intent_recuration(
    *,
    batches_dir: Path,
    selection_path: Path,
    repair_ledger_path: Path,
    canonical_ledger_path: Path,
    source_set_path: Path,
    partition: str,
    audit_path: Path,
) -> dict[str, Any]:
    """Atomically apply a complete selected repair ledger and write its audit."""

    manifest, batches = _load_intent_runtime_batches(batches_dir)
    selection = _load_json(selection_path)
    required_selection = {
        "schema_version",
        "input_batch_manifest_digest",
        "input_ledger_digest",
        "output_batch_manifest_digest",
        "failed_batch_ids",
        "selected_batch_count",
        "selected_batch_ids",
        "selected_source_count",
        "source_reasons",
        "selection_digest",
    }
    if set(selection) != required_selection:
        raise ReviewSourceError("intent recuration selection fields differ from contract")
    if selection.get("selection_digest") != _digest_value(
        {key: value for key, value in selection.items() if key != "selection_digest"}
    ):
        raise ReviewSourceError("intent recuration selection digest mismatch")
    if selection.get("output_batch_manifest_digest") != manifest["manifest_digest"]:
        raise ReviewSourceError("intent recuration batch manifest digest mismatch")
    if manifest["partition"] != partition:
        raise ReviewSourceError("intent recuration partition mismatch")

    selected_count = selection.get("selected_batch_count")
    selected_ids = selection.get("selected_batch_ids")
    failed_ids = selection.get("failed_batch_ids")
    reasons = selection.get("source_reasons")
    if (
        isinstance(selected_count, bool)
        or not isinstance(selected_count, int)
        or selected_count < 1
        or not isinstance(selected_ids, list)
        or len(selected_ids) != selected_count
        or len(selected_ids) != len(set(selected_ids))
        or not all(isinstance(item, str) and item for item in selected_ids)
        or not isinstance(failed_ids, list)
        or len(failed_ids) != len(set(failed_ids))
        or not set(failed_ids).issubset(selected_ids)
        or not isinstance(reasons, dict)
    ):
        raise ReviewSourceError("intent recuration selection is malformed")
    selected_batches = batches[:selected_count]
    if [batch["batch_id"] for batch in selected_batches] != selected_ids:
        raise ReviewSourceError("intent recuration selected batch order mismatch")
    selected_source_ids = {
        source_id for batch in selected_batches for source_id in batch["source_ids"]
    }
    if (
        selection.get("selected_source_count") != len(reasons)
        or not set(reasons).issubset(selected_source_ids)
        or any(
            not isinstance(source_id, str)
            or not isinstance(source_reasons, list)
            or not source_reasons
            or any(not isinstance(reason, str) or not reason for reason in source_reasons)
            for source_id, source_reasons in reasons.items()
        )
    ):
        raise ReviewSourceError("intent recuration source reasons are malformed")
    derived_selected_ids = [
        batch["batch_id"]
        for batch in batches
        if set(batch["source_ids"]) & set(reasons)
    ]
    if derived_selected_ids != selected_ids:
        raise ReviewSourceError("intent recuration reasons do not select the frozen batches")

    if not canonical_ledger_path.is_file() or not repair_ledger_path.is_file():
        raise ReviewSourceError("canonical and repair intent ledgers must exist")
    if audit_path.exists():
        raise ReviewSourceError("intent recuration audit path already exists")
    previous_ledger_digest = _digest_file(canonical_ledger_path)
    if selection.get("input_ledger_digest") != previous_ledger_digest:
        raise ReviewSourceError("intent recuration input ledger digest mismatch")

    source_set = load_partition_source_set(source_set_path, partition)
    source_set_file_digest = source_set["file_digest"]
    if manifest["source_set_digest"] != source_set["source_set_digest"]:
        raise ReviewSourceError("intent recuration source-set digest mismatch")
    allowed_refs = source_set["source_refs"]
    sources_by_id = {
        source["source_id"]: source for batch in batches for source in batch["sources"]
    }
    if set(sources_by_id) != {item["source_id"] for item in allowed_refs}:
        raise ReviewSourceError("intent recuration runtime source coverage mismatch")

    existing = read_jsonl(canonical_ledger_path)
    repair = read_jsonl(repair_ledger_path)
    try:
        validate_intent_batch({"intents": existing})
        validate_intent_batch({"intents": repair})
    except KnowledgeValidationError as exc:
        raise ReviewSourceError(f"intent recuration ledger is invalid: {exc}") from exc
    existing_by_id = {intent["intent_id"]: intent for intent in existing}
    repair_by_id = {intent["intent_id"]: intent for intent in repair}
    if len(existing_by_id) != len(existing) or len(repair_by_id) != len(repair):
        raise ReviewSourceError("intent recuration ledger repeats an intent ID")
    failed_source_ids = {
        source_id
        for batch in selected_batches
        if batch["batch_id"] in failed_ids
        for source_id in batch["source_ids"]
    }
    expected_existing_ids = set(sources_by_id) - failed_source_ids
    if set(existing_by_id) != expected_existing_ids:
        raise ReviewSourceError("canonical ledger coverage differs from the frozen repair")
    if set(repair_by_id) != selected_source_ids:
        raise ReviewSourceError("repair ledger does not exactly cover selected batches")

    batch_audits: list[dict[str, Any]] = []
    entries_by_id = {entry["batch_id"]: entry for entry in manifest["batches"]}
    projected = dict(existing_by_id)
    replaced = 0
    imported = 0
    for batch in selected_batches:
        batch_intents = [repair_by_id[source_id] for source_id in batch["source_ids"]]
        validated = validate_intent_output_for_batch(
            batch, {"intents": batch_intents}, allowed_refs
        )
        previous = [
            existing_by_id[source_id]
            for source_id in batch["source_ids"]
            if source_id in existing_by_id
        ]
        previous_projection_digest = _digest_value(
            [projected[intent_id] for intent_id in sorted(projected)]
        )
        if batch["batch_id"] in failed_ids:
            if previous:
                raise ReviewSourceError("failed repair batch is not wholly absent")
            imported += len(validated)
            changed = len(validated)
        elif len(previous) != len(validated):
            raise ReviewSourceError("replacement repair batch is not wholly present")
        else:
            changed = sum(
                prior != replacement
                for prior, replacement in zip(previous, validated, strict=True)
            )
            replaced += changed
        projected.update({intent["intent_id"]: intent for intent in validated})
        projection_digest = _digest_value(
            [projected[intent_id] for intent_id in sorted(projected)]
        )
        batch_audits.append(
            {
                "batch_id": batch["batch_id"],
                "batch_digest": entries_by_id[batch["batch_id"]]["digest"],
                "changed_or_imported": changed,
                "previous_records_digest": _digest_value(previous),
                "replacement_records_digest": _digest_value(validated),
                "previous_ledger_projection_digest": previous_projection_digest,
                "ledger_projection_digest": projection_digest,
            }
        )

    merged = projected
    final = [merged[intent_id] for intent_id in sorted(merged)]
    if set(merged) != set(sources_by_id):
        raise ReviewSourceError("repaired intent ledger does not cover every source")
    try:
        validate_intent_batch({"intents": final})
    except KnowledgeValidationError as exc:
        raise ReviewSourceError(f"repaired intent ledger is invalid: {exc}") from exc
    for intent in final:
        source = sources_by_id[intent["intent_id"]]
        for field in _INTENT_SOURCE_BINDING_FIELDS:
            if intent[field] != source[field]:
                raise ReviewSourceError(
                    f"repaired intent {intent['intent_id']!r} changes source field {field!r}"
                )
        if intent["disposition"] == "ambiguous_pending_context":
            raise ReviewSourceError("repaired intent ledger retains pending context")
        if intent["disposition"] == "mapped":
            normalized_strength = re.sub(
                r"[-\s]+", "_", intent["strength"].strip().lower()
            )
            if normalized_strength in GENERALITIES:
                raise ReviewSourceError("repaired intent ledger retains invalid strength")

    selection_file_digest = _digest_file(selection_path)
    repair_ledger_digest = _digest_file(repair_ledger_path)
    runtime_manifest_digest = _digest_file(batches_dir / "manifest.json")
    if _digest_file(canonical_ledger_path) != previous_ledger_digest:
        raise ReviewSourceError("canonical intent ledger changed before repair write")
    if _digest_file(selection_path) != selection_file_digest:
        raise ReviewSourceError("intent recuration selection changed before repair write")
    if _digest_file(repair_ledger_path) != repair_ledger_digest:
        raise ReviewSourceError("repair intent ledger changed before repair write")
    if _digest_file(batches_dir / "manifest.json") != runtime_manifest_digest:
        raise ReviewSourceError("intent recuration runtime changed before repair write")
    if _digest_file(source_set_path) != source_set_file_digest:
        raise ReviewSourceError("source-set manifest changed before repair write")
    write_jsonl(canonical_ledger_path, final)

    audit: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "kind": "intent_recuration_application",
        "selection_digest": selection["selection_digest"],
        "selection_file_digest": selection_file_digest,
        "repair_ledger_digest": repair_ledger_digest,
        "previous_ledger_digest": previous_ledger_digest,
        "ledger_digest": _digest_file(canonical_ledger_path),
        "ledger_records_digest": _digest_value(final),
        "source_set_digest": source_set["source_set_digest"],
        "selected_batch_count": selected_count,
        "selected_source_count": len(selected_source_ids),
        "failed_batch_ids": failed_ids,
        "imported": imported,
        "replaced": replaced,
        "batches": batch_audits,
    }
    audit["audit_digest"] = _manifest_digest(audit)
    write_json(audit_path, audit)
    return audit


def validate_intent_ledger(
    *,
    ledger_path: Path,
    source_set_path: Path,
    partition: str,
    source_view_path: Path,
) -> dict[str, int | bool]:
    """Validate complete intent coverage and exact source provenance."""
    source_set = load_partition_source_set(source_set_path, partition)
    allowed_refs = source_set["source_refs"]
    allowed_by_id = {
        item["source_id"]: item["source_digest"] for item in allowed_refs
    }
    if len(allowed_by_id) != len(allowed_refs):
        raise ReviewSourceError("source-set manifest repeats a source")

    sources = read_jsonl(source_view_path)
    sources_by_id: dict[str, dict[str, Any]] = {}
    for source in sources:
        _validate_source_digest(source)
        source_id = source["source_id"]
        if source_id in sources_by_id:
            raise ReviewSourceError(
                f"source view repeats source {source_id!r}"
            )
        sources_by_id[source_id] = source
    view_refs = _source_refs(sources)
    if view_refs != allowed_refs:
        missing = sorted(set(allowed_by_id) - set(sources_by_id))
        extra = sorted(set(sources_by_id) - set(allowed_by_id))
        mismatched = sorted(
            source_id
            for source_id in set(allowed_by_id) & set(sources_by_id)
            if sources_by_id[source_id]["source_digest"]
            != allowed_by_id[source_id]
        )
        raise ReviewSourceError(
            "source view differs from immutable source set; "
            f"missing={missing!r}, extra={extra!r}, "
            f"digest_mismatch={mismatched!r}"
        )

    intents = read_jsonl(ledger_path)
    try:
        validate_intent_batch({"intents": intents})
    except KnowledgeValidationError as exc:
        raise ReviewSourceError(f"intent ledger is invalid: {exc}") from exc
    intents_by_id = {intent["intent_id"]: intent for intent in intents}
    actual_ids = set(intents_by_id)
    allowed_ids = set(allowed_by_id)
    if actual_ids != allowed_ids:
        missing = sorted(allowed_ids - actual_ids)
        extra = sorted(actual_ids - allowed_ids)
        raise ReviewSourceError(
            "intent ledger coverage mismatch; "
            f"missing={missing!r}, extra={extra!r}"
        )

    for intent_id, intent in intents_by_id.items():
        source = sources_by_id[intent_id]
        for field in _INTENT_SOURCE_BINDING_FIELDS:
            if intent[field] != source[field]:
                raise ReviewSourceError(
                    f"intent {intent_id!r} changes source field {field!r}"
                )
    pending = sorted(
        intent_id
        for intent_id, intent in intents_by_id.items()
        if intent["disposition"] == "ambiguous_pending_context"
    )
    if pending:
        raise ReviewSourceError(
            f"intent ledger has completion-blocking pending context: {pending!r}"
        )

    counts = {
        disposition: sum(
            intent["disposition"] == disposition for intent in intents
        )
        for disposition in (
            "mapped",
            "unresolvable_context",
            "ambiguous_pending_context",
        )
    }
    return {
        "source_count": len(sources),
        "intent_count": len(intents),
        **counts,
        "valid": True,
    }


def _candidate_tokens(text: str) -> set[str]:
    return {
        token.lower()
        for token in _TOKEN_RE.findall(text)
        if token.lower() not in _CANDIDATE_STOP_WORDS
    }


def _candidate_hints(
    text: str, vocabulary: dict[str, tuple[str, ...]]
) -> set[str]:
    lowered = text.lower()
    return {
        label
        for label, terms in vocabulary.items()
        if any(term in lowered for term in terms)
    }


def _candidate_features(intent: dict[str, Any]) -> dict[str, list[str]]:
    semantic_text = "\n".join(
        str(intent[field]) for field in _CANDIDATE_SEMANTIC_FIELDS
    )
    searchable_text = f"{intent['file']}\n{semantic_text}"
    return {
        "categories": sorted(_candidate_hints(searchable_text, _CATEGORY_TERMS)),
        "gcc_domains": sorted(_candidate_hints(searchable_text, _GCC_DOMAIN_TERMS)),
        "apis": sorted(
            {
                token
                for token in _API_RE.findall(semantic_text)
                if "_" in token and token.lower() not in _NON_API_TOKENS
            }
        ),
        "desired_quality_terms": sorted(
            _candidate_tokens(str(intent["desired_quality"]))
        ),
        "taste_dimensions": sorted(
            _candidate_hints(searchable_text, _TASTE_TERMS)
        ),
        "lexical_terms": sorted(_candidate_tokens(semantic_text)),
    }


def _jaccard(first: set[str], second: set[str]) -> float:
    union = first | second
    if not union:
        return 0.0
    return len(first & second) / len(union)


def _candidate_affinity(
    first: dict[str, list[str]], second: dict[str, list[str]]
) -> float | None:
    fields = {
        name: (set(first[name]), set(second[name]))
        for name in (
            "categories",
            "gcc_domains",
            "apis",
            "desired_quality_terms",
            "taste_dimensions",
            "lexical_terms",
        )
    }
    overlaps = {
        name: _jaccard(*values) for name, values in fields.items()
    }
    structural_overlap = sum(
        bool(left & right)
        for name, (left, right) in fields.items()
        if name not in {"desired_quality_terms", "lexical_terms"}
    )
    score = (
        0.15 * overlaps["categories"]
        + 0.15 * overlaps["gcc_domains"]
        + 0.15 * overlaps["apis"]
        + 0.15 * overlaps["desired_quality_terms"]
        + 0.10 * overlaps["taste_dimensions"]
        + 0.30 * overlaps["lexical_terms"]
    )
    exact_api_signal = bool(fields["apis"][0] & fields["apis"][1])
    compatible = (
        overlaps["lexical_terms"] >= 0.28
        and structural_overlap >= 2
        and score >= 0.48
    ) or (
        exact_api_signal
        and overlaps["lexical_terms"] >= 0.18
        and score >= 0.40
    )
    return round(score, 6) if compatible else None


def _combined_candidate_features(
    nodes: Sequence[dict[str, Any]], indexes: Sequence[int]
) -> dict[str, list[str]]:
    return {
        field: sorted(
            {
                value
                for index in indexes
                for value in nodes[index]["features"][field]
            }
        )
        for field in (
            "categories",
            "gcc_domains",
            "apis",
            "desired_quality_terms",
            "taste_dimensions",
            "lexical_terms",
        )
    }


def build_experience_candidates(
    intents: Sequence[dict[str, Any]],
    *,
    max_cluster_size: int = _MAX_CANDIDATE_CLUSTER_SIZE,
) -> dict[str, Any]:
    """Propose deterministic semantic review sets without activating cards."""
    if (
        isinstance(max_cluster_size, bool)
        or not isinstance(max_cluster_size, int)
        or max_cluster_size < 1
    ):
        raise ReviewSourceError("max_cluster_size must be a positive integer")
    try:
        validate_intent_batch({"intents": list(intents)})
    except KnowledgeValidationError as exc:
        raise ReviewSourceError(f"intent candidates are invalid: {exc}") from exc

    mapped = sorted(
        (intent for intent in intents if intent["disposition"] == "mapped"),
        key=lambda intent: intent["intent_id"],
    )
    mapped_by_id = {intent["intent_id"]: intent for intent in mapped}
    conflict_pairs: set[frozenset[str]] = set()
    for intent in mapped:
        for conflict_id in intent["conflicting_intent_ids"]:
            if conflict_id not in mapped_by_id:
                raise ReviewSourceError(
                    f"intent {intent['intent_id']!r} conflicts with missing or "
                    f"unmapped intent {conflict_id!r}"
                )
            conflict_pairs.add(frozenset({intent["intent_id"], conflict_id}))

    nodes: list[dict[str, Any]] = []
    for intent in mapped:
        expected_ids = [
            f"DRAFT:{intent['intent_id']}:{ordinal}"
            for ordinal in range(1, len(intent["experience_ids"]) + 1)
        ]
        if intent["experience_ids"] != expected_ids:
            raise ReviewSourceError(
                f"intent {intent['intent_id']!r} must use ordered temporary "
                "experience IDs before consolidation"
            )
        features = _candidate_features(intent)
        for draft_id in intent["experience_ids"]:
            nodes.append(
                {
                    "draft_experience_id": draft_id,
                    "intent_id": intent["intent_id"],
                    "features": features,
                }
            )
    nodes.sort(key=lambda node: node["draft_experience_id"])

    parents = list(range(len(nodes)))
    members: dict[int, set[int]] = {index: {index} for index in range(len(nodes))}

    def find(index: int) -> int:
        while parents[index] != index:
            parents[index] = parents[parents[index]]
            index = parents[index]
        return index

    def cluster_intents(root: int) -> set[str]:
        return {nodes[index]["intent_id"] for index in members[root]}

    edges: list[tuple[float, str, str, int, int]] = []
    for first_index, first in enumerate(nodes):
        for second_index in range(first_index + 1, len(nodes)):
            second = nodes[second_index]
            if first["intent_id"] == second["intent_id"]:
                continue
            if frozenset({first["intent_id"], second["intent_id"]}) in conflict_pairs:
                continue
            affinity = _candidate_affinity(first["features"], second["features"])
            if affinity is not None:
                edges.append(
                    (
                        -affinity,
                        first["draft_experience_id"],
                        second["draft_experience_id"],
                        first_index,
                        second_index,
                    )
                )

    for _, _, _, first_index, second_index in sorted(edges):
        first_root = find(first_index)
        second_root = find(second_index)
        if first_root == second_root:
            continue
        first_intents = cluster_intents(first_root)
        second_intents = cluster_intents(second_root)
        if first_intents & second_intents:
            continue
        if len(members[first_root]) + len(members[second_root]) > max_cluster_size:
            continue
        if any(
            frozenset({first_id, second_id}) in conflict_pairs
            for first_id in first_intents
            for second_id in second_intents
        ):
            continue
        keep, merge = sorted((first_root, second_root))
        parents[merge] = keep
        members[keep].update(members.pop(merge))

    grouped = [
        sorted(indexes, key=lambda index: nodes[index]["draft_experience_id"])
        for _, indexes in sorted(
            members.items(),
            key=lambda item: min(
                nodes[index]["draft_experience_id"] for index in item[1]
            ),
        )
    ]
    clusters: list[dict[str, Any]] = []
    for indexes in grouped:
        lesson_refs = [
            {
                "draft_experience_id": nodes[index]["draft_experience_id"],
                "intent_id": nodes[index]["intent_id"],
            }
            for index in indexes
        ]
        candidate_id = f"CAND-{_digest_value(lesson_refs)[:16].upper()}"
        clusters.append(
            {
                "candidate_id": candidate_id,
                "status": "candidate_only",
                "singleton": len(lesson_refs) == 1,
                "lesson_refs": lesson_refs,
                "intent_ids": sorted({item["intent_id"] for item in lesson_refs}),
                "features": _combined_candidate_features(nodes, indexes),
                "conflict_candidate_ids": [],
            }
        )

    candidate_ids_by_intent: dict[str, set[str]] = {}
    for cluster in clusters:
        for intent_id in cluster["intent_ids"]:
            candidate_ids_by_intent.setdefault(intent_id, set()).add(
                cluster["candidate_id"]
            )
    for cluster in clusters:
        linked: set[str] = set()
        for intent_id in cluster["intent_ids"]:
            for pair in conflict_pairs:
                if intent_id not in pair:
                    continue
                for conflict_id in pair - {intent_id}:
                    linked.update(candidate_ids_by_intent.get(conflict_id, set()))
        linked.discard(cluster["candidate_id"])
        cluster["conflict_candidate_ids"] = sorted(linked)

    payload: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "mapped_intent_count": len(mapped),
        "lesson_count": len(nodes),
        "cluster_count": len(clusters),
        "clusters": clusters,
    }
    payload["candidate_set_digest"] = _digest_value(payload)
    return payload


def _validate_candidate_set(
    candidates: dict[str, Any], intents_by_id: dict[str, dict[str, Any]]
) -> list[dict[str, Any]]:
    required = {
        "schema_version",
        "mapped_intent_count",
        "lesson_count",
        "cluster_count",
        "clusters",
        "candidate_set_digest",
    }
    if set(candidates) != required:
        raise ReviewSourceError("candidate set fields differ from contract")
    digest = candidates.get("candidate_set_digest")
    if not isinstance(digest, str) or _SHA256_RE.fullmatch(digest) is None:
        raise ReviewSourceError("candidate set digest is invalid")
    payload = {key: value for key, value in candidates.items() if key != "candidate_set_digest"}
    if _digest_value(payload) != digest:
        raise ReviewSourceError("candidate set digest mismatch")
    clusters = candidates.get("clusters")
    if not isinstance(clusters, list):
        raise ReviewSourceError("candidate set clusters must be an array")
    if candidates.get("cluster_count") != len(clusters):
        raise ReviewSourceError("candidate cluster count mismatch")
    expected_fields = {
        "candidate_id",
        "status",
        "singleton",
        "lesson_refs",
        "intent_ids",
        "features",
        "conflict_candidate_ids",
    }
    candidate_ids: list[str] = []
    lesson_ids: list[str] = []
    mapped_ids: set[str] = set()
    for index, cluster in enumerate(clusters, 1):
        if not isinstance(cluster, dict) or set(cluster) != expected_fields:
            raise ReviewSourceError(
                f"candidate cluster {index} fields differ from contract"
            )
        candidate_id = cluster.get("candidate_id")
        if (
            not isinstance(candidate_id, str)
            or re.fullmatch(r"CAND-[0-9A-F]{16}", candidate_id) is None
        ):
            raise ReviewSourceError(f"candidate cluster {index} has invalid ID")
        if cluster.get("status") != "candidate_only":
            raise ReviewSourceError(
                f"candidate cluster {candidate_id!r} is not proposal-only"
            )
        lessons = cluster.get("lesson_refs")
        intent_ids = cluster.get("intent_ids")
        if not isinstance(lessons, list) or not lessons:
            raise ReviewSourceError(
                f"candidate cluster {candidate_id!r} has no lesson refs"
            )
        if not isinstance(intent_ids, list) or intent_ids != sorted(set(intent_ids)):
            raise ReviewSourceError(
                f"candidate cluster {candidate_id!r} intent IDs are invalid"
            )
        actual_intent_ids: set[str] = set()
        for lesson in lessons:
            if not isinstance(lesson, dict) or set(lesson) != {
                "draft_experience_id",
                "intent_id",
            }:
                raise ReviewSourceError(
                    f"candidate cluster {candidate_id!r} has invalid lesson ref"
                )
            intent_id = lesson.get("intent_id")
            draft_id = lesson.get("draft_experience_id")
            intent = intents_by_id.get(intent_id) if isinstance(intent_id, str) else None
            if intent is None or intent.get("disposition") != "mapped":
                raise ReviewSourceError(
                    f"candidate cluster {candidate_id!r} references unmapped intent"
                )
            if draft_id not in intent["experience_ids"]:
                raise ReviewSourceError(
                    f"candidate cluster {candidate_id!r} references unknown lesson"
                )
            actual_intent_ids.add(intent_id)
            lesson_ids.append(draft_id)
        if intent_ids != sorted(actual_intent_ids):
            raise ReviewSourceError(
                f"candidate cluster {candidate_id!r} intent coverage mismatch"
            )
        if cluster.get("singleton") is not (len(lessons) == 1):
            raise ReviewSourceError(
                f"candidate cluster {candidate_id!r} singleton marker mismatch"
            )
        expected_id = f"CAND-{_digest_value(lessons)[:16].upper()}"
        if candidate_id != expected_id:
            raise ReviewSourceError(
                f"candidate cluster {candidate_id!r} identity mismatch"
            )
        candidate_ids.append(candidate_id)
        mapped_ids.update(actual_intent_ids)
    if len(candidate_ids) != len(set(candidate_ids)):
        raise ReviewSourceError("candidate set repeats a candidate ID")
    if len(lesson_ids) != len(set(lesson_ids)):
        raise ReviewSourceError("candidate set repeats a draft lesson")
    expected_lessons = {
        draft_id
        for intent in intents_by_id.values()
        if intent["disposition"] == "mapped"
        for draft_id in intent["experience_ids"]
    }
    if set(lesson_ids) != expected_lessons:
        raise ReviewSourceError("candidate set does not cover every draft lesson")
    expected_mapped = {
        intent_id
        for intent_id, intent in intents_by_id.items()
        if intent["disposition"] == "mapped"
    }
    if mapped_ids != expected_mapped:
        raise ReviewSourceError("candidate set does not cover every mapped intent")
    if candidates.get("lesson_count") != len(lesson_ids):
        raise ReviewSourceError("candidate lesson count mismatch")
    if candidates.get("mapped_intent_count") != len(mapped_ids):
        raise ReviewSourceError("candidate mapped-intent count mismatch")
    all_candidate_ids = set(candidate_ids)
    for cluster in clusters:
        conflicts = cluster.get("conflict_candidate_ids")
        if (
            not isinstance(conflicts, list)
            or conflicts != sorted(set(conflicts))
            or not set(conflicts) <= all_candidate_ids - {cluster["candidate_id"]}
        ):
            raise ReviewSourceError(
                f"candidate cluster {cluster['candidate_id']!r} conflict links are invalid"
            )
    return clusters


def _git_command(
    repo: Path,
    arguments: Sequence[str],
    *,
    allowed_statuses: frozenset[int] = frozenset({0}),
    binary: bool = False,
) -> bytes | str:
    try:
        completed = subprocess.run(
            ["git", "-C", str(repo), *arguments],
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    except OSError as exc:
        raise ReviewSourceError(f"cannot run Git for verification: {exc}") from exc
    if completed.returncode not in allowed_statuses:
        diagnostic = completed.stderr.decode("utf-8", "replace").strip()[:400]
        raise ReviewSourceError(
            f"Git verification command failed ({completed.returncode}): {diagnostic}"
        )
    if binary:
        return completed.stdout
    try:
        return completed.stdout.decode("utf-8").strip()
    except UnicodeDecodeError as exc:
        raise ReviewSourceError("Git verification output is not UTF-8") from exc


def _build_frozen_upstream_index(
    repo: Path,
    commit: str,
    terms: Iterable[str],
    *,
    per_term_limit: int,
) -> dict[str, list[dict[str, Any]]]:
    """Index bounded exact identifier hits from one frozen GCC tree scan."""
    wanted = frozenset(terms)
    index: dict[str, list[dict[str, Any]]] = {
        term: [] for term in sorted(wanted)
    }
    if not wanted:
        return index
    wanted_bytes = {term.encode("ascii"): term for term in wanted}
    command = [
        "git",
        "-C",
        str(repo),
        "archive",
        "--format=tar",
        commit,
        "gcc",
        ":(exclude)gcc/testsuite",
    ]
    try:
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    except OSError as exc:
        raise ReviewSourceError(
            f"cannot run Git archive for verification: {exc}"
        ) from exc
    assert process.stdout is not None
    assert process.stderr is not None
    archive_error: Exception | None = None
    try:
        with process.stdout:
            try:
                with tarfile.open(fileobj=process.stdout, mode="r|") as archive:
                    for member in archive:
                        if (
                            not member.isfile()
                            or member.size > _MAX_UPSTREAM_SOURCE_BYTES
                        ):
                            continue
                        path = member.name.removeprefix("./")
                        path_object = Path(path)
                        if (
                            not path.startswith("gcc/")
                            or path.startswith("gcc/testsuite/")
                            or "ChangeLog" in path_object.name
                            or path_object.suffix.lower() not in _UPSTREAM_TEXT_SUFFIXES
                            or any(ord(character) < 32 for character in path)
                            or ".." in path_object.parts
                        ):
                            continue
                        source = archive.extractfile(member)
                        if source is None:
                            continue
                        lines = source.read().splitlines()
                        for line_number, line in enumerate(lines, start=1):
                            matched = {
                                wanted_bytes[token]
                                for token in _TOKEN_BYTES_RE.findall(line)
                                if token in wanted_bytes
                            }
                            matched = {
                                term
                                for term in matched
                                if len(index[term]) < per_term_limit
                            }
                            if not matched:
                                continue
                            start = max(1, line_number - 3)
                            end = min(len(lines), line_number + 3)
                            excerpt = "\n".join(
                                f"{number}: "
                                f"{lines[number - 1].decode('utf-8', 'replace')}"
                                for number in range(start, end + 1)
                            )[:_MAX_VERIFICATION_EXCERPT_CHARS]
                            hit = {
                                "path": path,
                                "line": line_number,
                                "excerpt": excerpt,
                            }
                            for term in sorted(matched):
                                index[term].append(hit)
            except (OSError, tarfile.TarError) as exc:
                archive_error = exc
    finally:
        stderr = process.stderr.read()
        process.stderr.close()
        returncode = process.wait()
    if archive_error is not None:
        raise ReviewSourceError(
            f"cannot read frozen GCC archive: {archive_error}"
        ) from archive_error
    if returncode != 0:
        diagnostic = stderr.decode("utf-8", "replace").strip()[:400]
        raise ReviewSourceError(
            f"Git archive verification command failed ({returncode}): {diagnostic}"
        )
    return index


def _upstream_source_hits(
    repo: Path,
    commit: str,
    candidate: dict[str, Any],
    index: dict[str, list[dict[str, Any]]],
    blob_ids: dict[str, str],
    *,
    max_hits: int,
) -> list[dict[str, Any]]:
    matches: dict[tuple[str, int], dict[str, Any]] = {}
    for term in candidate["features"]["apis"][:12]:
        for record in index.get(term, []):
            key = (record["path"], record["line"])
            item = matches.setdefault(
                key,
                {
                    "path": record["path"],
                    "line": record["line"],
                    "excerpt": record["excerpt"],
                    "matched_terms": set(),
                },
            )
            item["matched_terms"].add(term)
    hits: list[dict[str, Any]] = []
    for (path, line), match in sorted(matches.items())[:max_hits]:
        if path not in blob_ids:
            blob_id = _git_command(repo, ["rev-parse", f"{commit}:{path}"])
            assert isinstance(blob_id, str)
            blob_ids[path] = blob_id
        hits.append(
            {
                "evidence_id": f"upstream-gcc:{commit[:12]}:{path}:{line}",
                "kind": "exact_api_hit",
                "commit": commit,
                "path": path,
                "line": line,
                "matched_terms": sorted(match["matched_terms"]),
                "blob_id": blob_ids[path],
                "excerpt": match["excerpt"],
            }
        )
    return hits


def _gccwiki_pages(gccwiki_root: Path) -> tuple[list[dict[str, Any]], str]:
    wiki_dir = gccwiki_root / "wiki"
    if not wiki_dir.is_dir():
        raise ReviewSourceError(f"GCCWiki wiki directory does not exist: {wiki_dir}")
    pages: list[dict[str, Any]] = []
    snapshot_refs: list[dict[str, str]] = []
    for path in sorted(wiki_dir.rglob("*.md")):
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            raise ReviewSourceError(f"cannot read GCCWiki page {path}: {exc}") from exc
        relative = path.relative_to(gccwiki_root).as_posix()
        digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
        pages.append(
            {
                "path": relative,
                "content": content,
                "digest": digest,
            }
        )
        snapshot_refs.append({"path": relative, "sha256": digest})
    if not pages:
        raise ReviewSourceError("GCCWiki contains no wiki pages")
    return pages, _digest_value(snapshot_refs)


def _logical_evidence_path(path: Path) -> str:
    if not path.is_absolute():
        return path.as_posix()
    resolved = path.resolve()
    try:
        return resolved.relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        return resolved.name or "external-evidence-root"


def _gccwiki_evidence(
    pages: Sequence[dict[str, Any]],
    candidate: dict[str, Any],
    *,
    max_pages: int,
) -> list[dict[str, Any]]:
    features = candidate["features"]
    weighted_signals: dict[str, int] = {}
    for value in features["apis"][:12]:
        weighted_signals[value.lower()] = max(weighted_signals.get(value.lower(), 0), 50)
    for value in features["gcc_domains"]:
        weighted_signals[value.lower()] = max(weighted_signals.get(value.lower(), 0), 15)
    for value in features["categories"]:
        for part in value.lower().split("_"):
            weighted_signals[part] = max(weighted_signals.get(part, 0), 8)
    for value in features["taste_dimensions"]:
        for part in value.lower().split("_"):
            weighted_signals[part] = max(weighted_signals.get(part, 0), 5)
    for value in features["desired_quality_terms"][:20]:
        if len(value) >= 4:
            weighted_signals[value.lower()] = max(weighted_signals.get(value.lower(), 0), 1)

    scored: list[tuple[int, str, dict[str, Any], list[str]]] = []
    for page in pages:
        searchable = f"{page['path']}\n{page['content']}".lower()
        matches = sorted(
            signal for signal in weighted_signals if signal and signal in searchable
        )
        score = sum(weighted_signals[signal] for signal in matches)
        if score:
            scored.append((-score, page["path"], page, matches))
    selected: list[dict[str, Any]] = []
    for _, _, page, matches in sorted(scored)[:max_pages]:
        content = page["content"]
        selected.append(
            {
                "evidence_id": f"gccwiki:{page['path']}:{page['digest'][:12]}",
                "kind": "gccwiki_page",
                "path": page["path"],
                "page_digest": page["digest"],
                "matched_signals": matches,
                "excerpt": content[:_MAX_VERIFICATION_EXCERPT_CHARS],
                "truncated": len(content) > _MAX_VERIFICATION_EXCERPT_CHARS,
            }
        )
    return selected


def build_experience_verification_evidence(
    intents: Sequence[dict[str, Any]],
    candidates: dict[str, Any],
    *,
    gcc_repo: Path,
    gcc_commit: str,
    gccwiki_root: Path,
    cutoff: str,
    verified_on: str,
    max_source_hits: int = 12,
    max_wiki_pages: int = 6,
) -> dict[str, Any]:
    """Freeze leakage-resistant upstream GCC and GCCWiki evidence per candidate."""
    for value, label in (
        (max_source_hits, "max_source_hits"),
        (max_wiki_pages, "max_wiki_pages"),
    ):
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ReviewSourceError(f"{label} must be a positive integer")
    try:
        validate_intent_batch({"intents": list(intents)})
    except KnowledgeValidationError as exc:
        raise ReviewSourceError(f"verification intents are invalid: {exc}") from exc
    intents_by_id = {intent["intent_id"]: intent for intent in intents}
    clusters = _validate_candidate_set(candidates, intents_by_id)

    gcc_repo = gcc_repo.resolve()
    if not (gcc_repo / ".git").exists():
        raise ReviewSourceError(f"upstream GCC repository is invalid: {gcc_repo}")
    remote = _git_command(gcc_repo, ["remote", "get-url", "origin"])
    assert isinstance(remote, str)
    if _UPSTREAM_GCC_REMOTE_RE.search(remote) is None:
        raise ReviewSourceError(
            "verification source must be the upstream GCC repository or gcc-mirror"
        )
    if re.fullmatch(r"[0-9a-f]{40}", gcc_commit) is None:
        raise ReviewSourceError("upstream GCC commit must be a full object ID")
    resolved_commit = _git_command(
        gcc_repo, ["rev-parse", "--verify", f"{gcc_commit}^{{commit}}"]
    )
    assert isinstance(resolved_commit, str)
    if resolved_commit != gcc_commit:
        raise ReviewSourceError("upstream GCC commit did not resolve exactly")
    commit_timestamp = _git_command(gcc_repo, ["show", "-s", "--format=%cI", gcc_commit])
    assert isinstance(commit_timestamp, str)
    commit_key, canonical_commit_timestamp = _parse_timestamp(
        commit_timestamp, "upstream GCC commit timestamp"
    )
    cutoff_key, canonical_cutoff = _parse_timestamp(cutoff, "verification cutoff")
    if commit_key > cutoff_key:
        raise ReviewSourceError("upstream GCC verification commit is after cutoff")
    try:
        verification_date = datetime.fromisoformat(verified_on).date()
    except ValueError as exc:
        raise ReviewSourceError("verified_on must use a real YYYY-MM-DD date") from exc
    if verification_date.isoformat() != verified_on:
        raise ReviewSourceError("verified_on must use YYYY-MM-DD")
    cutoff_date = datetime.fromtimestamp(
        cutoff_key / 1_000_000_000, timezone.utc
    ).date()
    if verification_date > cutoff_date:
        raise ReviewSourceError("verified_on is after the evidence cutoff")
    tree = _git_command(gcc_repo, ["rev-parse", f"{gcc_commit}^{{tree}}"])
    assert isinstance(tree, str)
    pages, wiki_snapshot_digest = _gccwiki_pages(gccwiki_root.resolve())
    upstream_index = _build_frozen_upstream_index(
        gcc_repo,
        gcc_commit,
        {
            term
            for candidate in clusters
            for term in candidate["features"]["apis"][:12]
        },
        per_term_limit=max_source_hits,
    )
    blob_ids: dict[str, str] = {}

    candidate_evidence: list[dict[str, Any]] = []
    for candidate in clusters:
        current = _upstream_source_hits(
            gcc_repo,
            gcc_commit,
            candidate,
            upstream_index,
            blob_ids,
            max_hits=max_source_hits,
        )
        limitations: list[str] = []
        if not current:
            current = [
                {
                    "evidence_id": (
                        f"upstream-gcc:no-exact-hit:{candidate['candidate_id']}"
                    ),
                    "kind": "no_exact_api_hit",
                    "commit": gcc_commit,
                    "path": None,
                    "line": None,
                    "matched_terms": [],
                    "blob_id": None,
                    "excerpt": (
                        "No exact candidate API was found in the frozen upstream "
                        "GCC commit; this does not prove the Hygon-specific claim."
                    ),
                }
            ]
            limitations.append("no_exact_upstream_gcc_api_hit")
        authoritative = _gccwiki_evidence(
            pages, candidate, max_pages=max_wiki_pages
        )
        if not authoritative:
            authoritative = [
                {
                    "evidence_id": f"gccwiki:no-match:{candidate['candidate_id']}",
                    "kind": "no_matching_page",
                    "path": None,
                    "page_digest": None,
                    "matched_signals": [],
                    "excerpt": (
                        "No task-relevant GCCWiki page matched the deterministic "
                        "candidate signals."
                    ),
                    "truncated": False,
                }
            ]
            limitations.append("no_matching_gccwiki_page")
        candidate_evidence.append(
            {
                "candidate_id": candidate["candidate_id"],
                "current_source": current,
                "authoritative_sources": authoritative,
                "limitations": limitations,
            }
        )
    payload: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "cutoff": canonical_cutoff,
        "verified_on": verified_on,
        "candidate_set_digest": candidates["candidate_set_digest"],
        "upstream_gcc": {
            "remote": remote,
            "commit": gcc_commit,
            "commit_timestamp": canonical_commit_timestamp,
            "tree": tree,
            "scope": "gcc implementation tree excluding gcc/testsuite",
        },
        "gccwiki": {
            "root": _logical_evidence_path(gccwiki_root),
            "page_count": len(pages),
            "snapshot_digest": wiki_snapshot_digest,
        },
        "candidate_evidence": candidate_evidence,
    }
    payload["evidence_digest"] = _digest_value(payload)
    return payload


def _verification_evidence_by_candidate(
    evidence: dict[str, Any], candidate_set_digest: str
) -> dict[str, dict[str, Any]]:
    required = {
        "schema_version",
        "cutoff",
        "verified_on",
        "candidate_set_digest",
        "upstream_gcc",
        "gccwiki",
        "candidate_evidence",
        "evidence_digest",
    }
    if not isinstance(evidence, dict) or set(evidence) != required:
        raise ReviewSourceError("verification evidence fields differ from contract")
    digest = evidence.get("evidence_digest")
    if not isinstance(digest, str) or _SHA256_RE.fullmatch(digest) is None:
        raise ReviewSourceError("verification evidence digest is invalid")
    if _digest_value(
        {key: value for key, value in evidence.items() if key != "evidence_digest"}
    ) != digest:
        raise ReviewSourceError("verification evidence digest mismatch")
    if evidence.get("candidate_set_digest") != candidate_set_digest:
        raise ReviewSourceError("verification evidence candidate-set mismatch")
    entries = evidence.get("candidate_evidence")
    if not isinstance(entries, list):
        raise ReviewSourceError("verification candidate evidence must be an array")
    by_candidate: dict[str, dict[str, Any]] = {}
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {
            "candidate_id",
            "current_source",
            "authoritative_sources",
            "limitations",
        }:
            raise ReviewSourceError("verification candidate evidence is malformed")
        candidate_id = entry.get("candidate_id")
        if not isinstance(candidate_id, str) or candidate_id in by_candidate:
            raise ReviewSourceError("verification candidate IDs are invalid")
        for field in ("current_source", "authoritative_sources"):
            records = entry.get(field)
            if not isinstance(records, list) or not records:
                raise ReviewSourceError(
                    f"verification evidence {candidate_id!r} has no {field}"
                )
            ids = [
                item.get("evidence_id") if isinstance(item, dict) else None
                for item in records
            ]
            if (
                not all(isinstance(item, str) and item for item in ids)
                or len(ids) != len(set(ids))
            ):
                raise ReviewSourceError(
                    f"verification evidence {candidate_id!r} has invalid IDs"
                )
        if not isinstance(entry.get("limitations"), list):
            raise ReviewSourceError(
                f"verification evidence {candidate_id!r} limitations are invalid"
            )
        by_candidate[candidate_id] = entry
    return by_candidate


def prepare_experience_batches(
    intents: Sequence[dict[str, Any]],
    candidates: dict[str, Any],
    *,
    max_candidates: int = 4,
) -> list[dict[str, Any]]:
    """Prepare bounded proposal-only batches for semantic experience curation."""
    if (
        isinstance(max_candidates, bool)
        or not isinstance(max_candidates, int)
        or max_candidates < 1
    ):
        raise ReviewSourceError("max_candidates must be a positive integer")
    try:
        validate_intent_batch({"intents": list(intents)})
    except KnowledgeValidationError as exc:
        raise ReviewSourceError(f"experience batch intents are invalid: {exc}") from exc
    ordered_intents = sorted(intents, key=lambda intent: intent["intent_id"])
    intents_by_id = {intent["intent_id"]: intent for intent in ordered_intents}
    if len(intents_by_id) != len(ordered_intents):
        raise ReviewSourceError("experience batch intents repeat an ID")
    clusters = _validate_candidate_set(candidates, intents_by_id)

    batches: list[dict[str, Any]] = []
    for start in range(0, len(clusters), max_candidates):
        chunk = deepcopy(clusters[start : start + max_candidates])
        candidate_ids = [cluster["candidate_id"] for cluster in chunk]
        intent_ids = sorted(
            {
                intent_id
                for cluster in chunk
                for intent_id in cluster["intent_ids"]
            }
        )
        batch_key = {
            "candidate_set_digest": candidates["candidate_set_digest"],
            "candidate_ids": candidate_ids,
        }
        batches.append(
            {
                "schema_version": SCHEMA_VERSION,
                "batch_id": f"experience-{len(batches) + 1:04d}-{_digest_value(batch_key)[:12]}",
                "candidate_set_digest": candidates["candidate_set_digest"],
                "candidate_ids": candidate_ids,
                "candidates": chunk,
                "intents": [deepcopy(intents_by_id[intent_id]) for intent_id in intent_ids],
            }
        )
    return batches


def _experience_batch_candidate_ids(batch: dict[str, Any]) -> list[str]:
    required = {
        "schema_version",
        "batch_id",
        "candidate_set_digest",
        "candidate_ids",
        "candidates",
        "intents",
    }
    if not isinstance(batch, dict) or set(batch) != required:
        raise ReviewSourceError("experience batch fields differ from contract")
    if batch.get("schema_version") != SCHEMA_VERSION:
        raise ReviewSourceError("experience batch schema version is unsupported")
    _require_string(batch.get("batch_id"), "experience batch ID")
    digest = batch.get("candidate_set_digest")
    if not isinstance(digest, str) or _SHA256_RE.fullmatch(digest) is None:
        raise ReviewSourceError("experience batch candidate-set digest is invalid")
    candidates = batch.get("candidates")
    candidate_ids = batch.get("candidate_ids")
    if not isinstance(candidates, list) or not candidates:
        raise ReviewSourceError("experience batch has no candidates")
    if (
        not isinstance(candidate_ids, list)
        or candidate_ids != [item.get("candidate_id") for item in candidates]
        or len(candidate_ids) != len(set(candidate_ids))
    ):
        raise ReviewSourceError("experience batch candidate IDs are invalid")
    intents = batch.get("intents")
    try:
        validate_intent_batch({"intents": intents})
    except KnowledgeValidationError as exc:
        raise ReviewSourceError(f"experience batch intents are invalid: {exc}") from exc
    assert isinstance(intents, list)
    intent_ids = {intent["intent_id"] for intent in intents}
    expected_intent_ids = {
        intent_id
        for candidate in candidates
        for intent_id in candidate["intent_ids"]
    }
    if intent_ids != expected_intent_ids:
        raise ReviewSourceError("experience batch intent coverage mismatch")
    return candidate_ids


def _subset_verification_evidence(
    evidence: dict[str, Any], candidate_ids: Sequence[str]
) -> dict[str, Any]:
    by_candidate = _verification_evidence_by_candidate(
        evidence, evidence.get("candidate_set_digest")
    )
    missing = sorted(set(candidate_ids) - set(by_candidate))
    if missing:
        raise ReviewSourceError(
            f"verification evidence is missing candidate(s): {missing!r}"
        )
    subset = {
        key: deepcopy(value)
        for key, value in evidence.items()
        if key not in {"candidate_evidence", "evidence_digest"}
    }
    subset["candidate_evidence"] = [
        deepcopy(by_candidate[candidate_id]) for candidate_id in candidate_ids
    ]
    subset["evidence_digest"] = _digest_value(subset)
    return subset


def _write_experience_runtime_batches(
    output_dir: Path,
    batches: Sequence[dict[str, Any]],
    verification_evidence: dict[str, Any],
    intents: Sequence[dict[str, Any]],
    candidates: dict[str, Any],
) -> dict[str, Any]:
    """Write immutable experience batches and their bounded evidence subsets."""
    if not batches:
        raise ReviewSourceError("experience runtime batch set is empty")
    try:
        validate_intent_batch({"intents": list(intents)})
    except KnowledgeValidationError as exc:
        raise ReviewSourceError(f"experience runtime intents are invalid: {exc}") from exc
    intents_by_id = {intent["intent_id"]: intent for intent in intents}
    clusters = _validate_candidate_set(candidates, intents_by_id)
    evidence_by_candidate = _verification_evidence_by_candidate(
        verification_evidence, candidates["candidate_set_digest"]
    )
    expected_candidate_ids = [cluster["candidate_id"] for cluster in clusters]
    if set(evidence_by_candidate) != set(expected_candidate_ids):
        raise ReviewSourceError(
            "verification evidence does not exactly cover the candidate set"
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    for pattern in ("experience-*.json", "evidence-*.json"):
        for stale in output_dir.glob(pattern):
            stale.unlink()
    entries: list[dict[str, Any]] = []
    covered: list[str] = []
    for batch in batches:
        candidate_ids = _experience_batch_candidate_ids(batch)
        if batch["candidate_set_digest"] != candidates["candidate_set_digest"]:
            raise ReviewSourceError("experience batch candidate-set digest mismatch")
        batch_id = batch["batch_id"]
        batch_path = output_dir / f"{batch_id}.json"
        evidence_path = output_dir / f"evidence-{batch_id}.json"
        subset = _subset_verification_evidence(
            verification_evidence, candidate_ids
        )
        write_json(batch_path, batch)
        write_json(evidence_path, subset)
        entries.append(
            {
                "batch_id": batch_id,
                "path": batch_path.name,
                "digest": _digest_file(batch_path),
                "evidence_path": evidence_path.name,
                "evidence_digest": _digest_file(evidence_path),
                "candidate_ids": candidate_ids,
                "candidate_ids_digest": _digest_value(candidate_ids),
            }
        )
        covered.extend(candidate_ids)
    if covered != expected_candidate_ids or len(covered) != len(set(covered)):
        raise ReviewSourceError(
            "experience runtime batches reorder, repeat, or omit candidates"
        )
    manifest: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "kind": "experience_curation",
        "intent_digest": _digest_value(
            sorted(intents, key=lambda intent: intent["intent_id"])
        ),
        "candidate_set_digest": candidates["candidate_set_digest"],
        "verification_evidence_digest": verification_evidence["evidence_digest"],
        "candidate_count": len(covered),
        "max_candidates_per_batch": max(
            len(entry["candidate_ids"]) for entry in entries
        ),
        "batch_count": len(entries),
        "batches": entries,
        "batch_set_digest": _digest_value(entries),
    }
    manifest["manifest_digest"] = _manifest_digest(manifest)
    write_json(output_dir / "manifest.json", manifest)
    return manifest


def prepare_experience_runtime(
    *,
    intent_ledger_path: Path,
    output_dir: Path,
    gcc_repo: Path,
    gcc_commit: str,
    gccwiki_root: Path,
    cutoff: str,
    verified_on: str,
    max_candidates: int = 4,
    max_source_hits: int = 12,
    max_wiki_pages: int = 6,
) -> dict[str, Any]:
    """Build and persist one complete, auditable experience-curation runtime."""
    if not _is_runtime_curation_path(output_dir):
        raise ReviewSourceError(
            "runtime experience batches must stay under "
            ".humanize/gerrit-review-curation"
        )
    intents = read_jsonl(intent_ledger_path)
    pending = sorted(
        intent["intent_id"]
        for intent in intents
        if intent.get("disposition") == "ambiguous_pending_context"
    )
    if pending:
        raise ReviewSourceError(
            f"experience preparation has pending context: {pending!r}"
        )
    candidates = build_experience_candidates(intents)
    evidence = build_experience_verification_evidence(
        intents,
        candidates,
        gcc_repo=gcc_repo,
        gcc_commit=gcc_commit,
        gccwiki_root=gccwiki_root,
        cutoff=cutoff,
        verified_on=verified_on,
        max_source_hits=max_source_hits,
        max_wiki_pages=max_wiki_pages,
    )
    batches = prepare_experience_batches(
        intents,
        candidates,
        max_candidates=max_candidates,
    )
    manifest = _write_experience_runtime_batches(
        output_dir,
        batches,
        evidence,
        intents,
        candidates,
    )
    write_json(output_dir / "candidates.json", candidates)
    write_json(output_dir / "verification-evidence.json", evidence)
    return {
        "intent_count": len(intents),
        "mapped_intent_count": candidates["mapped_intent_count"],
        "candidate_count": candidates["cluster_count"],
        "batch_count": manifest["batch_count"],
        "candidate_set_digest": candidates["candidate_set_digest"],
        "verification_evidence_digest": evidence["evidence_digest"],
        "output_dir": output_dir.as_posix(),
    }


def validate_experience_output_for_batch(
    batch: dict[str, Any],
    output: dict[str, Any],
    *,
    verification_evidence: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Bind full draft cards to every candidate in one experience batch."""
    required = {
        "schema_version",
        "batch_id",
        "candidate_set_digest",
        "candidate_ids",
        "candidates",
        "intents",
    }
    if set(batch) != required:
        raise ReviewSourceError("experience batch fields differ from contract")
    candidates = batch.get("candidates")
    candidate_ids = batch.get("candidate_ids")
    if not isinstance(candidates, list) or not candidates:
        raise ReviewSourceError("experience batch has no candidates")
    if (
        not isinstance(candidate_ids, list)
        or candidate_ids != [item.get("candidate_id") for item in candidates]
        or len(candidate_ids) != len(set(candidate_ids))
    ):
        raise ReviewSourceError("experience batch candidate IDs are invalid")
    intents = batch.get("intents")
    if not isinstance(intents, list):
        raise ReviewSourceError("experience batch intents are invalid")
    intents_by_id = {intent.get("intent_id"): intent for intent in intents}
    if None in intents_by_id or len(intents_by_id) != len(intents):
        raise ReviewSourceError("experience batch intent IDs are invalid")
    try:
        validate_experience_batch(output)
    except KnowledgeValidationError as exc:
        raise ReviewSourceError(f"experience output is invalid: {exc}") from exc
    cards = output["experiences"]
    candidates_by_id = {item["candidate_id"]: item for item in candidates}
    evidence_by_candidate = (
        _verification_evidence_by_candidate(
            verification_evidence, batch["candidate_set_digest"]
        )
        if verification_evidence is not None
        else None
    )
    if evidence_by_candidate is not None:
        missing_evidence = sorted(set(candidate_ids) - set(evidence_by_candidate))
        if missing_evidence:
            raise ReviewSourceError(
                "verification evidence is missing batch candidate(s): "
                f"{missing_evidence!r}"
            )
    cards_by_candidate: dict[str, list[dict[str, Any]]] = {
        candidate_id: [] for candidate_id in candidate_ids
    }
    parsed: list[tuple[dict[str, Any], str, int]] = []
    for card in cards:
        match = _DRAFT_CARD_ID_RE.fullmatch(card["id"])
        if match is None or match.group("candidate") not in candidates_by_id:
            raise ReviewSourceError(
                f"experience card {card['id']!r} is not bound to a batch candidate"
            )
        if card["status"] != "draft":
            raise ReviewSourceError(
                f"experience card {card['id']!r} must remain draft before reconciliation"
            )
        missing = sorted(_EXPERIENCE_JUDGMENT_FIELDS - card.keys())
        if missing:
            raise ReviewSourceError(
                f"experience card {card['id']!r} is not a full draft; missing={missing!r}"
            )
        candidate_id = match.group("candidate")
        candidate_intents = set(candidates_by_id[candidate_id]["intent_ids"])
        outside = sorted(set(card["source_intents"]) - candidate_intents)
        if outside:
            raise ReviewSourceError(
                f"experience card {card['id']!r} references intent outside candidate: "
                f"{outside!r}"
            )
        source_paths = {
            intents_by_id[intent_id]["file"]
            for intent_id in card["source_intents"]
            if intent_id in intents_by_id
            and isinstance(intents_by_id[intent_id].get("file"), str)
            and "/" in intents_by_id[intent_id]["file"]
            and intents_by_id[intent_id]["file"] not in SPECIAL_REVIEW_PATHS
        }
        for field in (
            "title",
            "reviewer_intent",
            "desired_quality",
            "statement",
            "rationale",
            "scope",
            "enforcement",
        ):
            if any(path in card[field] for path in source_paths):
                raise ReviewSourceError(
                    f"experience card {card['id']!r} embeds an exact source path "
                    f"inside reusable field {field!r}"
                )
        if evidence_by_candidate is not None:
            evidence = evidence_by_candidate[candidate_id]
            allowed_current = {
                item["evidence_id"] for item in evidence["current_source"]
            }
            allowed_authoritative = {
                item["evidence_id"]
                for item in evidence["authoritative_sources"]
            }
            verification = card["verification"]
            if (
                not set(verification["current_source"]) <= allowed_current
                or not set(verification["authoritative_sources"])
                <= allowed_authoritative
                or verification["last_verified"]
                != verification_evidence["verified_on"]
            ):
                raise ReviewSourceError(
                    f"experience card {card['id']!r} cites verification evidence "
                    "outside its frozen candidate evidence"
                )
        cards_by_candidate[candidate_id].append(card)
        parsed.append((card, candidate_id, int(match.group("ordinal"))))

    missing_candidates = sorted(
        candidate_id
        for candidate_id, candidate_cards in cards_by_candidate.items()
        if not candidate_cards
    )
    if missing_candidates:
        raise ReviewSourceError(
            f"experience output candidate coverage mismatch; missing={missing_candidates!r}"
        )
    all_card_ids = {card["id"] for card in cards}
    for candidate_id, candidate_cards in cards_by_candidate.items():
        ordinals = sorted(
            ordinal
            for _, parsed_candidate_id, ordinal in parsed
            if parsed_candidate_id == candidate_id
        )
        if ordinals != list(range(1, len(candidate_cards) + 1)):
            raise ReviewSourceError(
                f"experience output for {candidate_id!r} has noncanonical ordinals"
            )
        covered = {
            intent_id
            for card in candidate_cards
            for intent_id in card["source_intents"]
        }
        expected = set(candidates_by_id[candidate_id]["intent_ids"])
        if covered != expected:
            raise ReviewSourceError(
                f"experience output for {candidate_id!r} source coverage mismatch"
            )
        for card in candidate_cards:
            dangling = sorted(
                (set(card["related_ids"]) | set(card["conflicts"])) - all_card_ids
            )
            if dangling:
                raise ReviewSourceError(
                    f"experience card {card['id']!r} references non-batch draft cards: "
                    f"{dangling!r}"
                )
    return cards


def import_experience_batch(
    *,
    batch_path: Path,
    evidence_path: Path,
    output_path: Path,
    draft_ledger_path: Path,
    expected_batch_digest: str,
    expected_evidence_digest: str,
) -> dict[str, Any]:
    """Atomically import one exact experience-agent output into a draft ledger."""
    for digest, label in (
        (expected_batch_digest, "expected batch digest"),
        (expected_evidence_digest, "expected evidence digest"),
    ):
        if not isinstance(digest, str) or _SHA256_RE.fullmatch(digest) is None:
            raise ReviewSourceError(f"{label} is invalid")
    if _digest_file(batch_path) != expected_batch_digest:
        raise ReviewSourceError("experience batch digest mismatch before import")
    if _digest_file(evidence_path) != expected_evidence_digest:
        raise ReviewSourceError("experience evidence digest mismatch before import")
    batch = _load_json(batch_path)
    evidence = _load_json(evidence_path)
    output = _load_json(output_path)
    cards = validate_experience_output_for_batch(
        batch,
        output,
        verification_evidence=evidence,
    )

    existing = read_jsonl(draft_ledger_path) if draft_ledger_path.exists() else []
    if existing:
        try:
            validate_experience_batch({"experiences": existing})
        except KnowledgeValidationError as exc:
            raise ReviewSourceError(
                f"existing draft experience ledger is invalid: {exc}"
            ) from exc
        for card in existing:
            if card["status"] != "draft" or not _EXPERIENCE_JUDGMENT_FIELDS <= card.keys():
                raise ReviewSourceError(
                    "existing draft experience ledger contains a non-full draft"
                )
    merged = {card["id"]: card for card in existing}
    if len(merged) != len(existing):
        raise ReviewSourceError("existing draft experience ledger repeats a card ID")
    imported = 0
    for card in cards:
        prior = merged.get(card["id"])
        if prior is not None and prior != card:
            raise ReviewSourceError(
                f"draft experience {card['id']!r} differs from existing ledger record"
            )
        if prior is None:
            merged[card["id"]] = card
            imported += 1

    if _digest_file(batch_path) != expected_batch_digest:
        raise ReviewSourceError("experience batch digest changed before atomic write")
    if _digest_file(evidence_path) != expected_evidence_digest:
        raise ReviewSourceError("experience evidence changed before atomic write")
    write_jsonl(
        draft_ledger_path,
        [merged[card_id] for card_id in sorted(merged)],
    )
    return {
        "batch_id": batch["batch_id"],
        "imported": imported,
        "card_count": len(cards),
        "output_digest": _digest_file(output_path),
        "candidate_set_digest": batch["candidate_set_digest"],
        "verification_evidence_digest": evidence["evidence_digest"],
    }


def build_reconciliation_output_schema(
    experience_schema: dict[str, Any],
) -> dict[str, Any]:
    """Derive the strict global-reconciliation schema from the card schema."""
    definitions = experience_schema.get("$defs")
    if (
        not isinstance(experience_schema, dict)
        or not isinstance(definitions, dict)
        or "fullExperience" not in definitions
        or "nonEmptyString" not in definitions
        or "nonEmptyIdArray" not in definitions
    ):
        raise ReviewSourceError(
            "experience schema lacks definitions required for reconciliation"
        )
    schema_definitions = deepcopy(definitions)
    schema_definitions["reconciliationTarget"] = {
        "type": "object",
        "additionalProperties": False,
        "required": ["experience_id", "source_intents"],
        "properties": {
            "experience_id": {"$ref": "#/$defs/nonEmptyString"},
            "source_intents": {"$ref": "#/$defs/nonEmptyIdArray"},
        },
    }
    schema_definitions["draftResolution"] = {
        "type": "object",
        "additionalProperties": False,
        "required": [
            "draft_card_id",
            "decision",
            "targets",
            "rationale",
            "scope_justification",
        ],
        "properties": {
            "draft_card_id": {"$ref": "#/$defs/nonEmptyString"},
            "decision": {
                "type": "string",
                "enum": sorted(_RECONCILIATION_DECISIONS),
            },
            "targets": {
                "type": "array",
                "minItems": 1,
                "items": {"$ref": "#/$defs/reconciliationTarget"},
            },
            "rationale": {"$ref": "#/$defs/nonEmptyString"},
            "scope_justification": {"$ref": "#/$defs/nonEmptyString"},
        },
    }
    return {
        "$schema": experience_schema.get(
            "$schema", "https://json-schema.org/draft/2020-12/schema"
        ),
        "title": "Review Knowledge Global Reconciliation",
        "type": "object",
        "additionalProperties": False,
        "required": ["schema_version", "draft_resolutions", "experiences"],
        "properties": {
            "schema_version": {"type": "integer", "const": SCHEMA_VERSION},
            "draft_resolutions": {
                "type": "array",
                "minItems": 1,
                "items": {"$ref": "#/$defs/draftResolution"},
            },
            "experiences": {
                "type": "array",
                "minItems": 1,
                "items": {"$ref": "#/$defs/fullExperience"},
            },
        },
        "$defs": schema_definitions,
    }


def _validate_draft_card_set(
    intents: Sequence[dict[str, Any]],
    candidates: dict[str, Any],
    draft_cards: Sequence[dict[str, Any]],
) -> None:
    intents_by_id = {intent["intent_id"]: intent for intent in intents}
    clusters = _validate_candidate_set(candidates, intents_by_id)
    batch = {
        "schema_version": SCHEMA_VERSION,
        "batch_id": "experience-reconciliation-input",
        "candidate_set_digest": candidates["candidate_set_digest"],
        "candidate_ids": [cluster["candidate_id"] for cluster in clusters],
        "candidates": clusters,
        "intents": list(intents),
    }
    validate_experience_output_for_batch(
        batch, {"experiences": list(draft_cards)}
    )


def reconcile_experience_snapshot(
    intents: Sequence[dict[str, Any]],
    candidates: dict[str, Any],
    draft_cards: Sequence[dict[str, Any]],
    reconciliation: dict[str, Any],
) -> dict[str, Any]:
    """Apply explicit draft lineage and produce a complete canonical snapshot."""
    try:
        validate_intent_batch({"intents": list(intents)})
    except KnowledgeValidationError as exc:
        raise ReviewSourceError(f"reconciliation intents are invalid: {exc}") from exc
    ordered_intents = sorted(
        (deepcopy(intent) for intent in intents),
        key=lambda intent: intent["intent_id"],
    )
    if len({intent["intent_id"] for intent in ordered_intents}) != len(ordered_intents):
        raise ReviewSourceError("reconciliation intents repeat an ID")
    _validate_draft_card_set(ordered_intents, candidates, draft_cards)
    drafts_by_id = {card["id"]: card for card in draft_cards}
    if len(drafts_by_id) != len(draft_cards):
        raise ReviewSourceError("reconciliation draft cards repeat an ID")

    required = {"schema_version", "draft_resolutions", "experiences"}
    if not isinstance(reconciliation, dict) or set(reconciliation) != required:
        raise ReviewSourceError("reconciliation fields differ from contract")
    if reconciliation.get("schema_version") != SCHEMA_VERSION:
        raise ReviewSourceError("reconciliation schema version is unsupported")
    resolutions = reconciliation.get("draft_resolutions")
    experiences = reconciliation.get("experiences")
    if not isinstance(resolutions, list):
        raise ReviewSourceError("draft_resolutions must be an array")
    try:
        validate_experience_batch({"experiences": experiences})
    except KnowledgeValidationError as exc:
        raise ReviewSourceError(
            f"canonical reconciliation experiences are invalid: {exc}"
        ) from exc
    assert isinstance(experiences, list)
    canonical = [deepcopy(experience) for experience in experiences]
    experiences_by_id = {experience["id"]: experience for experience in canonical}
    if len(experiences_by_id) != len(canonical):
        raise ReviewSourceError("canonical reconciliation experiences repeat an ID")
    for experience in canonical:
        if experience["status"] == "draft":
            raise ReviewSourceError(
                f"canonical experience {experience['id']!r} must not remain draft"
            )
        if experience["id"].startswith(("DRAFT", "CAND-")):
            raise ReviewSourceError(
                f"canonical experience {experience['id']!r} uses a temporary ID"
            )

    resolution_fields = {
        "draft_card_id",
        "decision",
        "targets",
        "rationale",
        "scope_justification",
    }
    target_fields = {"experience_id", "source_intents"}
    seen_drafts: set[str] = set()
    lineage: list[dict[str, Any]] = []
    mapped_sources_by_experience: dict[str, set[str]] = {
        experience_id: set() for experience_id in experiences_by_id
    }
    verification_by_experience: dict[str, dict[str, set[str]]] = {
        experience_id: {
            "current_source": set(),
            "authoritative_sources": set(),
            "last_verified": set(),
        }
        for experience_id in experiences_by_id
    }
    for index, resolution in enumerate(resolutions, 1):
        if not isinstance(resolution, dict) or set(resolution) != resolution_fields:
            raise ReviewSourceError(
                f"draft resolution {index} fields differ from contract"
            )
        draft_id = resolution.get("draft_card_id")
        if not isinstance(draft_id, str) or draft_id not in drafts_by_id:
            raise ReviewSourceError(
                f"draft resolution {index} references an unknown draft card"
            )
        if draft_id in seen_drafts:
            raise ReviewSourceError(
                f"draft resolution repeats draft card {draft_id!r}"
            )
        seen_drafts.add(draft_id)
        decision = resolution.get("decision")
        if decision not in _RECONCILIATION_DECISIONS:
            raise ReviewSourceError(
                f"draft resolution {draft_id!r} has unsupported decision"
            )
        for field in ("rationale", "scope_justification"):
            value = resolution.get(field)
            if not isinstance(value, str) or not value.strip():
                raise ReviewSourceError(
                    f"draft resolution {draft_id!r} has blank {field}"
                )
        targets = resolution.get("targets")
        if not isinstance(targets, list) or not targets:
            raise ReviewSourceError(
                f"draft resolution {draft_id!r} has no canonical targets"
            )
        draft_sources = set(drafts_by_id[draft_id]["source_intents"])
        covered_sources: set[str] = set()
        seen_target_pairs: set[tuple[str, tuple[str, ...]]] = set()
        copied_targets: list[dict[str, Any]] = []
        for target_index, target in enumerate(targets, 1):
            if not isinstance(target, dict) or set(target) != target_fields:
                raise ReviewSourceError(
                    f"draft resolution {draft_id!r} target {target_index} is invalid"
                )
            experience_id = target.get("experience_id")
            source_intents = target.get("source_intents")
            if experience_id not in experiences_by_id:
                raise ReviewSourceError(
                    f"draft resolution {draft_id!r} references missing canonical "
                    f"experience {experience_id!r}"
                )
            if (
                not isinstance(source_intents, list)
                or not source_intents
                or not all(isinstance(item, str) and item for item in source_intents)
                or len(source_intents) != len(set(source_intents))
            ):
                raise ReviewSourceError(
                    f"draft resolution {draft_id!r} target source intents are invalid"
                )
            source_set = set(source_intents)
            outside = sorted(source_set - draft_sources)
            if outside:
                raise ReviewSourceError(
                    f"draft resolution {draft_id!r} maps source intent outside its "
                    f"draft card: {outside!r}"
                )
            pair = (experience_id, tuple(sorted(source_set)))
            if pair in seen_target_pairs:
                raise ReviewSourceError(
                    f"draft resolution {draft_id!r} repeats a canonical target"
                )
            seen_target_pairs.add(pair)
            covered_sources.update(source_set)
            mapped_sources_by_experience[experience_id].update(source_set)
            draft_verification = drafts_by_id[draft_id]["verification"]
            verification_by_experience[experience_id]["current_source"].update(
                draft_verification["current_source"]
            )
            verification_by_experience[experience_id][
                "authoritative_sources"
            ].update(draft_verification["authoritative_sources"])
            verification_by_experience[experience_id]["last_verified"].add(
                draft_verification["last_verified"]
            )
            copied_targets.append(
                {
                    "experience_id": experience_id,
                    "source_intents": sorted(source_set),
                }
            )
        if covered_sources != draft_sources:
            raise ReviewSourceError(
                f"draft resolution {draft_id!r} source coverage mismatch"
            )
        lineage.append(
            {
                "draft_card_id": draft_id,
                "decision": decision,
                "targets": sorted(
                    copied_targets,
                    key=lambda target: (
                        target["experience_id"], target["source_intents"]
                    ),
                ),
                "rationale": resolution["rationale"],
                "scope_justification": resolution["scope_justification"],
            }
        )

    missing_drafts = sorted(set(drafts_by_id) - seen_drafts)
    extra_drafts = sorted(seen_drafts - set(drafts_by_id))
    if missing_drafts or extra_drafts:
        raise ReviewSourceError(
            "reconciliation draft coverage mismatch; "
            f"missing={missing_drafts!r}, extra={extra_drafts!r}"
        )
    for experience in canonical:
        mapped_sources = mapped_sources_by_experience[experience["id"]]
        if not mapped_sources:
            raise ReviewSourceError(
                f"canonical experience {experience['id']!r} has no draft lineage"
            )
        if set(experience["source_intents"]) != mapped_sources:
            raise ReviewSourceError(
                f"canonical experience {experience['id']!r} source lineage mismatch"
            )
        allowed_verification = verification_by_experience[experience["id"]]
        verification = experience["verification"]
        if (
            not set(verification["current_source"])
            <= allowed_verification["current_source"]
            or not set(verification["authoritative_sources"])
            <= allowed_verification["authoritative_sources"]
            or verification["last_verified"]
            not in allowed_verification["last_verified"]
        ):
            raise ReviewSourceError(
                f"canonical experience {experience['id']!r} cites evidence outside "
                "its draft verification lineage"
            )

    experience_ids_by_intent: dict[str, list[str]] = {}
    for experience in canonical:
        for intent_id in experience["source_intents"]:
            experience_ids_by_intent.setdefault(intent_id, []).append(experience["id"])
    for intent in ordered_intents:
        if intent["disposition"] == "mapped":
            final_ids = sorted(set(experience_ids_by_intent.get(intent["intent_id"], [])))
            if not final_ids:
                raise ReviewSourceError(
                    f"mapped intent {intent['intent_id']!r} has no canonical experience"
                )
            intent["experience_ids"] = final_ids

    cards_by_intent = {
        intent_id: {
            experience["id"]
            for experience in canonical
            if intent_id in experience["source_intents"]
        }
        for intent_id in {intent["intent_id"] for intent in ordered_intents}
    }
    conflict_pairs = {
        frozenset({intent["intent_id"], conflict_id})
        for intent in ordered_intents
        if intent["disposition"] == "mapped"
        for conflict_id in intent["conflicting_intent_ids"]
    }
    for pair in conflict_pairs:
        if len(pair) != 2:
            continue
        first_intent, second_intent = sorted(pair)
        preserved = False
        for first_card_id in cards_by_intent.get(first_intent, set()):
            for second_card_id in cards_by_intent.get(second_intent, set()):
                if first_card_id == second_card_id:
                    continue
                first_card = experiences_by_id[first_card_id]
                second_card = experiences_by_id[second_card_id]
                if (
                    first_card["status"] == "conflicted"
                    and second_card["status"] == "conflicted"
                    and second_card_id in first_card["conflicts"]
                    and first_card_id in second_card["conflicts"]
                ):
                    preserved = True
                    break
            if preserved:
                break
        if not preserved:
            raise ReviewSourceError(
                "historical conflict is not preserved by mutually linked "
                f"conflicted cards for intents {sorted(pair)!r}"
            )

    canonical.sort(key=lambda experience: experience["id"])
    lineage.sort(key=lambda item: item["draft_card_id"])
    try:
        validate_snapshot(ordered_intents, canonical)
    except KnowledgeValidationError as exc:
        raise ReviewSourceError(f"reconciled snapshot is invalid: {exc}") from exc
    return {
        "intents": ordered_intents,
        "experiences": canonical,
        "lineage": lineage,
        "intent_digest": _digest_value(ordered_intents),
        "experience_digest": _digest_value(canonical),
        "lineage_digest": _digest_value(lineage),
    }


def _experience_judgment_strings(experience: dict[str, Any]) -> Iterator[str]:
    for field in (
        "title",
        "reviewer_intent",
        "desired_quality",
        "statement",
        "rationale",
        "scope",
    ):
        value = experience.get(field)
        if isinstance(value, str):
            yield value
    applicability = experience.get("applicability")
    if isinstance(applicability, dict):
        for values in applicability.values():
            if isinstance(values, list):
                yield from (value for value in values if isinstance(value, str))
    for field in ("checks", "counterexamples", "taste_dimensions"):
        values = experience.get(field)
        if isinstance(values, list):
            yield from (value for value in values if isinstance(value, str))
    examples = experience.get("examples")
    if isinstance(examples, dict):
        for values in examples.values():
            if isinstance(values, list):
                yield from (value for value in values if isinstance(value, str))


def validate_complete_experience_snapshot(
    intents: Sequence[dict[str, Any]], experiences: Sequence[dict[str, Any]]
) -> dict[str, int | bool]:
    """Validate canonical cross-links and prohibit source-specific judgments."""
    try:
        validate_snapshot(list(intents), list(experiences))
    except KnowledgeValidationError as exc:
        raise ReviewSourceError(f"complete experience snapshot is invalid: {exc}") from exc
    intents_by_id = {intent["intent_id"]: intent for intent in intents}
    experiences_by_id = {experience["id"]: experience for experience in experiences}

    source_identifiers: set[str] = set()
    for intent in intents:
        source_identifiers.add(intent["intent_id"])
        source_identifiers.add(f"{intent['project']}:{int(intent['change_number'])}")
        root_id = intent["root_id"]
        if len(root_id) >= 8:
            source_identifiers.add(root_id)
        source_identifiers.add(intent["context_ref"])
    temporary_markers = ("DRAFT:", "DRAFT-CARD:", "CAND-")
    for experience in experiences:
        for value in _experience_judgment_strings(experience):
            leaked = sorted(
                identifier for identifier in source_identifiers if identifier in value
            )
            if leaked or any(marker in value for marker in temporary_markers):
                raise ReviewSourceError(
                    f"experience {experience['id']!r} embeds a source identifier "
                    "inside judgment or applicability triggers"
                )
        for conflict_id in experience["conflicts"]:
            conflict = experiences_by_id[conflict_id]
            if (
                experience["status"] != "conflicted"
                or conflict["status"] != "conflicted"
                or experience["id"] not in conflict["conflicts"]
            ):
                raise ReviewSourceError(
                    f"experience conflict {experience['id']!r} -> {conflict_id!r} "
                    "must be symmetric between conflicted cards"
                )

    historical_pairs = {
        frozenset({intent["intent_id"], conflict_id})
        for intent in intents
        if intent["disposition"] == "mapped"
        for conflict_id in intent["conflicting_intent_ids"]
    }
    cards_by_intent = {
        intent_id: {
            experience["id"]
            for experience in experiences
            if intent_id in experience["source_intents"]
        }
        for intent_id in intents_by_id
    }
    for pair in historical_pairs:
        if len(pair) != 2:
            continue
        first_intent, second_intent = sorted(pair)
        if not any(
            second_card_id in experiences_by_id[first_card_id]["conflicts"]
            and first_card_id in experiences_by_id[second_card_id]["conflicts"]
            for first_card_id in cards_by_intent[first_intent]
            for second_card_id in cards_by_intent[second_intent]
            if first_card_id != second_card_id
        ):
            raise ReviewSourceError(
                f"historical conflict between {first_intent!r} and "
                f"{second_intent!r} is not represented in canonical cards"
            )
    return {
        "intent_count": len(intents),
        "experience_count": len(experiences),
        "mapped_intent_count": sum(
            intent["disposition"] == "mapped" for intent in intents
        ),
        "valid": True,
    }


def _markdown_text(value: object) -> str:
    text = " ".join(str(value).split())
    return re.sub(r"([\\`*[\]<>#])", r"\\\1", text)


def _markdown_code(value: object) -> str:
    return f"`{str(value).replace('`', '')}`"


def _render_topic(category: str, experiences: Sequence[dict[str, Any]]) -> str:
    lines = [
        f"# {_markdown_text(category)}",
        "",
        "Generated from the canonical experience JSON. Do not edit by hand.",
    ]
    for experience in sorted(experiences, key=lambda item: item["id"]):
        lines.extend(
            [
                "",
                f"## {_markdown_code(experience['id'])} - {_markdown_text(experience['title'])}",
                "",
                (
                    f"- Lifecycle: {_markdown_code(experience['status'])}; kind: "
                    f"{_markdown_code(experience['kind'])}; generality: "
                    f"{_markdown_code(experience['generality'])}; enforcement: "
                    f"{_markdown_code(experience['enforcement'])}."
                ),
                f"- Judgment: {_markdown_text(experience['statement'])}",
                f"- Reviewer intent: {_markdown_text(experience['reviewer_intent'])}",
                f"- Desired quality: {_markdown_text(experience['desired_quality'])}",
                f"- Rationale: {_markdown_text(experience['rationale'])}",
                f"- Scope: {_markdown_text(experience['scope'])}",
            ]
        )
        applicability = experience["applicability"]
        for field in ("paths", "languages", "ir", "keywords", "change_kinds"):
            rendered = ", ".join(
                _markdown_code(value) for value in applicability[field]
            )
            lines.append(f"- Applies by {field}: {rendered}")
        lines.append("- Checks:")
        lines.extend(
            f"  - {_markdown_text(check)}" for check in experience["checks"]
        )
        lines.append("- Counterexamples:")
        lines.extend(
            f"  - {_markdown_text(item)}"
            for item in experience["counterexamples"]
        )
        lines.append(
            "- Taste dimensions: "
            + ", ".join(
                _markdown_code(item) for item in experience["taste_dimensions"]
            )
        )
        lines.append(
            "- Source intents: "
            + ", ".join(
                _markdown_code(item) for item in experience["source_intents"]
            )
        )
        if experience["related_ids"]:
            lines.append(
                "- Related cards: "
                + ", ".join(
                    _markdown_code(item) for item in experience["related_ids"]
                )
            )
        if experience["conflicts"]:
            lines.append(
                "- Conflicting cards: "
                + ", ".join(
                    _markdown_code(item) for item in experience["conflicts"]
                )
            )
    return "\n".join(lines) + "\n"


def _render_taste_profile(experiences: Sequence[dict[str, Any]]) -> str:
    by_dimension: dict[str, list[dict[str, Any]]] = {}
    for experience in experiences:
        for dimension in experience["taste_dimensions"]:
            by_dimension.setdefault(dimension, []).append(experience)
    lines = [
        "# Project Review Taste",
        "",
        "Generated from the canonical experience JSON. Do not edit by hand.",
    ]
    for dimension in sorted(by_dimension):
        lines.extend(["", f"## {_markdown_text(dimension)}", ""])
        for experience in sorted(
            by_dimension[dimension], key=lambda item: item["id"]
        ):
            sources = ", ".join(
                _markdown_code(item) for item in experience["source_intents"]
            )
            lines.append(
                f"- {_markdown_code(experience['id'])} "
                f"[{_markdown_code(experience['status'])}, "
                f"{_markdown_code(experience['generality'])}]: "
                f"{_markdown_text(experience['desired_quality'])} Sources: {sources}."
            )
    return "\n".join(lines) + "\n"


def _category_topic_paths(categories: Sequence[str]) -> dict[str, str]:
    result: dict[str, str] = {}
    used: set[str] = set()
    for category in sorted(categories):
        slug = re.sub(r"[^a-z0-9]+", "-", category.lower()).strip("-") or "topic"
        if slug in used:
            slug = f"{slug}-{_digest_value(category)[:8]}"
        used.add(slug)
        result[category] = f"topics/{slug}.md"
    return result


def _experience_documents(
    experiences: Sequence[dict[str, Any]],
) -> dict[str, tuple[str, list[str], list[str]]]:
    ordered = sorted(experiences, key=lambda item: item["id"])
    documents: dict[str, tuple[str, list[str], list[str]]] = {}
    all_ids = [experience["id"] for experience in ordered]
    all_dimensions = sorted(
        {
            dimension
            for experience in ordered
            for dimension in experience["taste_dimensions"]
        }
    )
    documents["taste-profile.md"] = (
        _render_taste_profile(ordered),
        all_ids,
        all_dimensions,
    )
    categories = sorted({experience["category"] for experience in ordered})
    paths = _category_topic_paths(categories)
    for category in categories:
        cards = [
            experience for experience in ordered if experience["category"] == category
        ]
        documents[paths[category]] = (
            _render_topic(category, cards),
            [experience["id"] for experience in cards],
            sorted(
                {
                    dimension
                    for experience in cards
                    for dimension in experience["taste_dimensions"]
                }
            ),
        )
    return documents


def _render_manifest(
    intents: Sequence[dict[str, Any]],
    experiences: Sequence[dict[str, Any]],
    documents: dict[str, tuple[str, list[str], list[str]]],
) -> dict[str, Any]:
    records = [
        {
            "path": path,
            "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            "experience_ids": experience_ids,
            "taste_dimensions": taste_dimensions,
        }
        for path, (text, experience_ids, taste_dimensions) in sorted(
            documents.items()
        )
    ]
    manifest: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "intent_digest": _digest_value(list(intents)),
        "experience_digest": _digest_value(list(experiences)),
        "experience_count": len(experiences),
        "taste_dimension_count": len(
            {
                dimension
                for experience in experiences
                for dimension in experience["taste_dimensions"]
            }
        ),
        "topic_count": sum(record["path"].startswith("topics/") for record in records),
        "documents": records,
    }
    manifest["manifest_digest"] = _manifest_digest(manifest)
    return manifest


def render_experience_knowledge(
    intents: Sequence[dict[str, Any]],
    experiences: Sequence[dict[str, Any]],
    output_dir: Path,
) -> dict[str, Any]:
    """Render deterministic sourced taste and topic pages from canonical JSON."""
    validate_complete_experience_snapshot(intents, experiences)
    ordered_intents = sorted(intents, key=lambda item: item["intent_id"])
    ordered_experiences = sorted(experiences, key=lambda item: item["id"])
    documents = _experience_documents(ordered_experiences)
    topic_dir = output_dir / "topics"
    topic_dir.mkdir(parents=True, exist_ok=True)
    expected_topics = {
        (output_dir / path).resolve()
        for path in documents
        if path.startswith("topics/")
    }
    for stale in topic_dir.glob("*.md"):
        if stale.resolve() not in expected_topics:
            stale.unlink()
    for path, (text, _, _) in documents.items():
        _atomic_write(output_dir / path, text.encode("utf-8"))
    manifest = _render_manifest(ordered_intents, ordered_experiences, documents)
    write_json(output_dir / "render-manifest.json", manifest)
    return manifest


def validate_rendered_experience_knowledge(
    intents: Sequence[dict[str, Any]],
    experiences: Sequence[dict[str, Any]],
    output_dir: Path,
) -> dict[str, int | bool]:
    """Require every generated Markdown byte to match the canonical JSON."""
    validate_complete_experience_snapshot(intents, experiences)
    ordered_intents = sorted(intents, key=lambda item: item["intent_id"])
    ordered_experiences = sorted(experiences, key=lambda item: item["id"])
    documents = _experience_documents(ordered_experiences)
    expected_manifest = _render_manifest(
        ordered_intents, ordered_experiences, documents
    )
    actual_manifest = _load_json(output_dir / "render-manifest.json")
    if actual_manifest != expected_manifest:
        raise ReviewSourceError("render manifest differs from canonical JSON")
    for path, (text, _, _) in documents.items():
        try:
            actual = (output_dir / path).read_bytes()
        except OSError as exc:
            raise ReviewSourceError(f"cannot read rendered document {path}: {exc}") from exc
        if actual != text.encode("utf-8"):
            raise ReviewSourceError(
                f"rendered document {path!r} differs from canonical JSON"
            )
    expected_topics = {
        Path(path).name for path in documents if path.startswith("topics/")
    }
    actual_topics = {
        path.name for path in (output_dir / "topics").glob("*.md")
    }
    if actual_topics != expected_topics:
        raise ReviewSourceError(
            "rendered topic inventory differs from canonical JSON"
        )
    return {
        "experience_count": len(experiences),
        "topic_count": expected_manifest["topic_count"],
        "taste_dimension_count": expected_manifest["taste_dimension_count"],
        "valid": True,
    }


def _source_manifest(
    output: Path,
    sources: Sequence[dict[str, Any]],
    summary: dict[str, int],
    *,
    cutoff: str | None = None,
) -> dict[str, Any]:
    manifest: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "path": output.as_posix(),
        "file_digest": _digest_file(output),
        "source_set_digest": _digest_value(_source_refs(sources)),
        **summary,
    }
    if cutoff is not None:
        manifest["cutoff"] = cutoff
    manifest["manifest_digest"] = _manifest_digest(manifest)
    return manifest


def _write_runtime_batches(
    output_dir: Path, batches: Sequence[dict[str, Any]]
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    for stale in output_dir.glob("intent-*.json"):
        stale.unlink()
    entries: list[dict[str, Any]] = []
    partitions = {batch.get("partition") for batch in batches}
    source_set_digests = {
        batch.get("allowed_source_set_digest") for batch in batches
    }
    if len(partitions) != 1 or len(source_set_digests) != 1:
        raise ReviewSourceError(
            "runtime batches must use one partition and one source-set digest"
        )
    partition = _require_string(next(iter(partitions)), "batch partition")
    source_set_digest = _require_string(
        next(iter(source_set_digests)), "batch source-set digest"
    )
    if (
        partition not in PARTITIONS
        or _SHA256_RE.fullmatch(source_set_digest) is None
    ):
        raise ReviewSourceError(
            "runtime batch partition or source-set digest is invalid"
        )
    all_refs: list[dict[str, str]] = []
    for batch in batches:
        refs = _batch_source_refs(batch)
        all_refs.extend(refs)
        path = output_dir / f"{batch['batch_id']}.json"
        write_json(path, batch)
        entries.append(
            {
                "batch_id": batch["batch_id"],
                "path": path.name,
                "digest": _digest_file(path),
                "source_refs": refs,
                "source_refs_digest": _digest_value(refs),
            }
        )
    if len(all_refs) != len({item["source_id"] for item in all_refs}):
        raise ReviewSourceError("runtime batches repeat a source")
    ordered_refs = sorted(all_refs, key=lambda item: item["source_id"])
    if _digest_value(ordered_refs) != source_set_digest:
        raise ReviewSourceError(
            "runtime batches do not exactly cover their declared source set"
        )
    manifest: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "partition": partition,
        "source_count": len(ordered_refs),
        "source_set_digest": source_set_digest,
        "max_sources_per_batch": max(len(item["source_refs"]) for item in entries),
        "batch_count": len(entries),
        "batches": entries,
        "batch_set_digest": _digest_value(entries),
    }
    manifest["manifest_digest"] = _manifest_digest(manifest)
    write_json(output_dir / "manifest.json", manifest)


def _default_paths(corpus: Path) -> dict[str, Path]:
    return {
        "sources": corpus / "derived" / "review-sources.jsonl",
        "source_manifest": corpus / "derived" / "review-sources.manifest.json",
        "split": corpus / "evaluation" / "corpus-split.json",
        "evaluation": corpus / "evaluation" / "evaluation-train-sources.jsonl",
        "evaluation_manifest": (
            corpus / "evaluation" / "evaluation-train-sources.manifest.json"
        ),
    }


def _is_runtime_curation_path(path: Path) -> bool:
    parts = path.resolve().parts
    return any(
        parts[index : index + 2] == (".humanize", "gerrit-review-curation")
        for index in range(len(parts) - 1)
    )


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Build validated Gerrit review knowledge source inputs"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    build = subparsers.add_parser("build-sources")
    build.add_argument("--corpus", type=Path, default=Path("review-data"))
    build.add_argument("--output", type=Path)
    build.add_argument("--manifest", type=Path)

    split = subparsers.add_parser("split-corpus")
    split.add_argument("--corpus", type=Path, default=Path("review-data"))
    split.add_argument("--sources", type=Path)
    split.add_argument("--output", type=Path)
    split.add_argument("--cutoff", default=DEFAULT_CUTOFF)

    view = subparsers.add_parser("build-evaluation-view")
    view.add_argument("--corpus", type=Path, default=Path("review-data"))
    view.add_argument("--sources", type=Path)
    view.add_argument("--split", type=Path)
    view.add_argument("--output", type=Path)
    view.add_argument("--manifest", type=Path)

    prepare = subparsers.add_parser("prepare-intent-batches")
    prepare.add_argument("--corpus", type=Path, default=Path("review-data"))
    prepare.add_argument("--sources", type=Path)
    prepare.add_argument("--split", type=Path)
    prepare.add_argument("--partition", choices=PARTITIONS, default="evaluation-train")
    prepare.add_argument("--max-sources", type=int, default=8)
    prepare.add_argument(
        "--output-dir",
        type=Path,
        default=Path(".humanize/gerrit-review-curation/intent-batches"),
    )

    validate = subparsers.add_parser("validate-sources")
    validate.add_argument("--corpus", type=Path, default=Path("review-data"))
    validate.add_argument("--sources", type=Path)
    validate.add_argument("--split", type=Path)
    validate.add_argument("--evaluation-view", type=Path)

    import_batch = subparsers.add_parser("import-intent-batch")
    import_batch.add_argument("--batch", type=Path, required=True)
    import_batch.add_argument("--batch-digest", required=True)
    import_batch.add_argument("--output", type=Path, required=True)
    import_batch.add_argument("--source-set", type=Path, required=True)
    import_batch.add_argument(
        "--partition", choices=PARTITIONS, default="evaluation-train"
    )
    import_batch.add_argument("--ledger", type=Path, required=True)

    replace_batch = subparsers.add_parser("replace-intent-batch")
    replace_batch.add_argument("--batch", type=Path, required=True)
    replace_batch.add_argument("--batch-digest", required=True)
    replace_batch.add_argument("--output", type=Path, required=True)
    replace_batch.add_argument("--source-set", type=Path, required=True)
    replace_batch.add_argument(
        "--partition", choices=PARTITIONS, default="evaluation-train"
    )
    replace_batch.add_argument("--ledger", type=Path, required=True)
    replace_batch.add_argument("--ledger-digest", required=True)

    prepare_recuration = subparsers.add_parser("prepare-intent-recuration")
    prepare_recuration.add_argument("--batches-dir", type=Path, required=True)
    prepare_recuration.add_argument("--ledger", type=Path, required=True)
    prepare_recuration.add_argument(
        "--source-id", action="append", default=[], dest="source_ids"
    )
    prepare_recuration.add_argument(
        "--failed-batch-id", action="append", default=[], dest="failed_batch_ids"
    )
    prepare_recuration.add_argument(
        "--output-dir",
        type=Path,
        default=Path(".humanize/gerrit-review-curation/intent-recuration"),
    )

    apply_recuration = subparsers.add_parser("apply-intent-recuration")
    apply_recuration.add_argument("--batches-dir", type=Path, required=True)
    apply_recuration.add_argument("--selection", type=Path, required=True)
    apply_recuration.add_argument("--repair-ledger", type=Path, required=True)
    apply_recuration.add_argument("--ledger", type=Path, required=True)
    apply_recuration.add_argument("--source-set", type=Path, required=True)
    apply_recuration.add_argument(
        "--partition", choices=PARTITIONS, default="evaluation-train"
    )
    apply_recuration.add_argument("--audit", type=Path, required=True)

    prepare_followup = subparsers.add_parser(
        "prepare-intent-resolution-followup"
    )
    prepare_followup.add_argument("--batches-dir", type=Path, required=True)
    prepare_followup.add_argument(
        "--parent-selection", type=Path, required=True
    )
    prepare_followup.add_argument("--ledger", type=Path, required=True)
    prepare_followup.add_argument(
        "--parent-repair-ledger", type=Path, required=True
    )
    prepare_followup.add_argument(
        "--corpus", type=Path, default=Path("review-data")
    )
    prepare_followup.add_argument(
        "--context-manifest", type=Path, required=True
    )
    prepare_followup.add_argument("--output-dir", type=Path, required=True)

    merge_repairs = subparsers.add_parser("merge-intent-recuration-repairs")
    merge_repairs.add_argument(
        "--parent-batches-dir", type=Path, required=True
    )
    merge_repairs.add_argument("--parent-selection", type=Path, required=True)
    merge_repairs.add_argument(
        "--parent-repair-ledger", type=Path, required=True
    )
    merge_repairs.add_argument(
        "--followup-batches-dir", type=Path, required=True
    )
    merge_repairs.add_argument("--followup-selection", type=Path, required=True)
    merge_repairs.add_argument(
        "--followup-repair-ledger", type=Path, required=True
    )
    merge_repairs.add_argument("--output-ledger", type=Path, required=True)
    merge_repairs.add_argument("--audit", type=Path, required=True)

    validate_intents = subparsers.add_parser("validate-intents")
    validate_intents.add_argument("--source-set", type=Path, required=True)
    validate_intents.add_argument(
        "--partition", choices=PARTITIONS, default="evaluation-train"
    )
    validate_intents.add_argument("--sources", type=Path, required=True)
    validate_intents.add_argument("--ledger", type=Path, required=True)

    prepare_experience = subparsers.add_parser("prepare-experience-batches")
    prepare_experience.add_argument("--intents", type=Path, required=True)
    prepare_experience.add_argument("--gcc-repo", type=Path, required=True)
    prepare_experience.add_argument("--gcc-commit", required=True)
    prepare_experience.add_argument("--gccwiki-root", type=Path, required=True)
    prepare_experience.add_argument("--cutoff", default=DEFAULT_CUTOFF)
    prepare_experience.add_argument("--verified-on", required=True)
    prepare_experience.add_argument("--max-candidates", type=int, default=4)
    prepare_experience.add_argument("--max-source-hits", type=int, default=12)
    prepare_experience.add_argument("--max-wiki-pages", type=int, default=6)
    prepare_experience.add_argument(
        "--output-dir",
        type=Path,
        default=Path(".humanize/gerrit-review-curation/experience-batches"),
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "merge-intent-recuration-repairs":
            result = merge_intent_recuration_repairs(
                parent_batches_dir=args.parent_batches_dir,
                parent_selection_path=args.parent_selection,
                parent_repair_ledger_path=args.parent_repair_ledger,
                followup_batches_dir=args.followup_batches_dir,
                followup_selection_path=args.followup_selection,
                followup_repair_ledger_path=args.followup_repair_ledger,
                output_ledger_path=args.output_ledger,
                audit_path=args.audit,
            )
            print(json.dumps(result, sort_keys=True))
            return 0

        if args.command == "prepare-intent-resolution-followup":
            if not _is_runtime_curation_path(args.output_dir):
                raise ReviewSourceError(
                    "runtime intent follow-up must stay under "
                    ".humanize/gerrit-review-curation"
                )
            result = prepare_intent_resolution_followup_runtime(
                batches_dir=args.batches_dir,
                parent_selection_path=args.parent_selection,
                canonical_ledger_path=args.ledger,
                parent_repair_ledger_path=args.parent_repair_ledger,
                corpus_dir=args.corpus,
                context_manifest_path=args.context_manifest,
                output_dir=args.output_dir,
            )
            print(json.dumps(result, sort_keys=True))
            return 0

        if args.command == "apply-intent-recuration":
            result = apply_intent_recuration(
                batches_dir=args.batches_dir,
                selection_path=args.selection,
                repair_ledger_path=args.repair_ledger,
                canonical_ledger_path=args.ledger,
                source_set_path=args.source_set,
                partition=args.partition,
                audit_path=args.audit,
            )
            print(json.dumps(result, sort_keys=True))
            return 0

        if args.command == "replace-intent-batch":
            result = replace_intent_batch(
                batch_path=args.batch,
                output_path=args.output,
                source_set_path=args.source_set,
                partition=args.partition,
                ledger_path=args.ledger,
                expected_batch_digest=args.batch_digest,
                expected_ledger_digest=args.ledger_digest,
            )
            print(json.dumps(result, sort_keys=True))
            return 0

        if args.command == "prepare-intent-recuration":
            if not _is_runtime_curation_path(args.output_dir):
                raise ReviewSourceError(
                    "runtime intent recuration must stay under "
                    ".humanize/gerrit-review-curation"
                )
            result = prepare_intent_recuration_runtime(
                batches_dir=args.batches_dir,
                ledger_path=args.ledger,
                output_dir=args.output_dir,
                requested_source_ids=args.source_ids,
                failed_batch_ids=args.failed_batch_ids,
            )
            print(json.dumps(result, sort_keys=True))
            return 0

        if args.command == "import-intent-batch":
            result = import_intent_batch(
                batch_path=args.batch,
                output_path=args.output,
                source_set_path=args.source_set,
                partition=args.partition,
                ledger_path=args.ledger,
                expected_batch_digest=args.batch_digest,
            )
            print(json.dumps(result, sort_keys=True))
            return 0

        if args.command == "validate-intents":
            result = validate_intent_ledger(
                ledger_path=args.ledger,
                source_set_path=args.source_set,
                partition=args.partition,
                source_view_path=args.sources,
            )
            print(json.dumps(result, sort_keys=True))
            return 0

        if args.command == "prepare-experience-batches":
            result = prepare_experience_runtime(
                intent_ledger_path=args.intents,
                output_dir=args.output_dir,
                gcc_repo=args.gcc_repo,
                gcc_commit=args.gcc_commit,
                gccwiki_root=args.gccwiki_root,
                cutoff=args.cutoff,
                verified_on=args.verified_on,
                max_candidates=args.max_candidates,
                max_source_hits=args.max_source_hits,
                max_wiki_pages=args.max_wiki_pages,
            )
            print(json.dumps(result, sort_keys=True))
            return 0

        corpus: Path = args.corpus
        paths = _default_paths(corpus)
        if args.command == "build-sources":
            output = args.output or paths["sources"]
            manifest_path = args.manifest or paths["source_manifest"]
            sources = build_sources(corpus)
            write_jsonl(output, sources)
            summary = validate_sources(sources, corpus)
            manifest = _source_manifest(output, sources, summary)
            write_json(manifest_path, manifest)
            print(json.dumps({**summary, "output": str(output)}, sort_keys=True))
            return 0

        if args.command == "split-corpus":
            source_path = args.sources or paths["sources"]
            output = args.output or paths["split"]
            sources = read_jsonl(source_path)
            manifest = split_corpus(sources, corpus, cutoff=args.cutoff)
            write_json(output, manifest)
            counts = {
                name: manifest["partitions"][name]["source_count"]
                for name in PARTITIONS
            }
            print(json.dumps({"output": str(output), **counts}, sort_keys=True))
            return 0

        if args.command == "build-evaluation-view":
            source_path = args.sources or paths["sources"]
            split_path = args.split or paths["split"]
            output = args.output or paths["evaluation"]
            manifest_path = args.manifest or paths["evaluation_manifest"]
            sources = read_jsonl(source_path)
            split = _load_json(split_path)
            evaluation = build_evaluation_view(sources, split)
            write_jsonl(output, evaluation)
            summary = {
                "source_count": len(evaluation),
                "context_count": len({item["context_ref"] for item in evaluation}),
                "change_count": len({_source_change_id(item) for item in evaluation}),
            }
            manifest = _source_manifest(
                output, evaluation, summary, cutoff=split["cutoff"]
            )
            write_json(manifest_path, manifest)
            print(json.dumps({**summary, "output": str(output)}, sort_keys=True))
            return 0

        if args.command == "prepare-intent-batches":
            source_path = args.sources or paths["evaluation"]
            split_path = args.split or paths["split"]
            if not _is_runtime_curation_path(args.output_dir):
                raise ReviewSourceError(
                    "runtime intent batches must stay under "
                    ".humanize/gerrit-review-curation"
                )
            if (
                args.partition == "evaluation-train"
                and source_path.resolve() == paths["sources"].resolve()
            ):
                raise ReviewSourceError(
                    "evaluation-train curation cannot open the full source index"
                )
            sources = read_jsonl(source_path)
            split = _load_json(split_path)
            batches = prepare_intent_batches(
                sources,
                split,
                corpus,
                partition=args.partition,
                max_sources=args.max_sources,
            )
            _write_runtime_batches(args.output_dir, batches)
            print(
                json.dumps(
                    {
                        "batch_count": len(batches),
                        "source_count": sum(len(batch["sources"]) for batch in batches),
                        "output_dir": str(args.output_dir),
                    },
                    sort_keys=True,
                )
            )
            return 0

        if args.command == "validate-sources":
            source_path = args.sources or paths["sources"]
            sources = read_jsonl(source_path)
            summary = validate_sources(sources, corpus)
            if args.split is not None:
                split = _load_json(args.split)
                build_evaluation_view(sources, split)
            if args.evaluation_view is not None:
                if args.split is None:
                    raise ReviewSourceError(
                        "--evaluation-view requires --split for cutoff validation"
                    )
                expected = build_evaluation_view(sources, _load_json(args.split))
                actual = read_jsonl(args.evaluation_view)
                if actual != expected:
                    raise ReviewSourceError(
                        "evaluation view does not match the cutoff-safe projection"
                    )
            print(json.dumps({**summary, "valid": True}, sort_keys=True))
            return 0
    except ReviewSourceError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    raise AssertionError(f"unhandled command {args.command!r}")


if __name__ == "__main__":
    raise SystemExit(main())
