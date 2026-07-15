#!/usr/bin/env python3
"""Capture an exact Git review state and deterministic review signals."""

from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import subprocess
from pathlib import Path, PurePosixPath
from typing import Any, Iterable, Sequence


class ReviewDiffError(RuntimeError):
    """The requested review state is missing, unsafe, or ambiguous."""


_IDENTIFIER_RE = re.compile(r"\b[A-Za-z_][A-Za-z0-9_]*\b")
_LITERAL_BOUNDARY_CHARACTERS = "\"'`,;:(){}<>"
_CALL_RE = re.compile(r"\b([A-Za-z_][A-Za-z0-9_:]*)\s*\(")
_FUNCTION_DECL_RE = re.compile(
    r"^\s*(?:[A-Za-z_][A-Za-z0-9_:<>~,]*\s+|"
    r"[A-Za-z_][A-Za-z0-9_:<>~,]*\s*[*&]+\s*)+"
    r"([A-Za-z_][A-Za-z0-9_]*)\s*\("
)
_METHOD_DECL_RE = re.compile(
    r"^\s*(?:[A-Za-z_][A-Za-z0-9_:<>~,]*\s+|"
    r"[A-Za-z_][A-Za-z0-9_:<>~,]*\s*[*&]+\s*)+"
    r"([A-Za-z_][A-Za-z0-9_]*(?:::[A-Za-z_][A-Za-z0-9_]*)+)\s*\("
)
_CONTROL_CALLS = {
    "alignas",
    "catch",
    "decltype",
    "for",
    "if",
    "return",
    "sizeof",
    "static_assert",
    "switch",
    "while",
}
_NON_DECLARATION_LINE_RE = re.compile(
    r"^(?:case\b|co_return\b|else\b|for\b|goto\b|if\b|return\b|"
    r"switch\b|throw\b|while\b)"
)
_GCC_DOMAINS = {
    "GIMPLE": re.compile(r"\bgimple\b|tree-ssa", re.IGNORECASE),
    "RTL": re.compile(r"\brtl\b|\brtx\b", re.IGNORECASE),
    "SSA": re.compile(r"\bssa\b", re.IGNORECASE),
    "CFG": re.compile(r"\bcfg\b|basic_block", re.IGNORECASE),
    "PHI": re.compile(r"\bphi\b|gphi", re.IGNORECASE),
    "LOOP": re.compile(r"\bloop(?:s|ing)?\b", re.IGNORECASE),
    "IPA": re.compile(r"\bipa\b", re.IGNORECASE),
    "LTO": re.compile(r"\blto\b", re.IGNORECASE),
    "TARGET": re.compile(r"\btarget\b|TARGET_[A-Z0-9_]", re.IGNORECASE),
    "TESTSUITE": re.compile(r"testsuite|\bdg-(?:do|options|final)\b", re.IGNORECASE),
    "CONFIGURE": re.compile(r"configure|cmakelists|makefile", re.IGNORECASE),
    "DIAGNOSTICS": re.compile(r"diagnostic|warning_at|error_at", re.IGNORECASE),
}
_IMPLEMENTATION_SUFFIXES = frozenset(
    {".c", ".cc", ".cpp", ".cxx", ".h", ".hh", ".inc"}
)
_DOCUMENTATION_SUFFIXES = frozenset({".md", ".rst", ".texi"})
_FROZEN_DIFF_OPTIONS = (
    "--binary",
    "--full-index",
    "--no-color",
    "--no-ext-diff",
    "--no-textconv",
    "--src-prefix=a/",
    "--dst-prefix=b/",
    "--unified=3",
    "--diff-algorithm=myers",
    "--no-indent-heuristic",
    "--find-renames=50%",
    "-l0",
    "--ignore-submodules=none",
    "--submodule=short",
    "--output-indicator-new=+",
    "--output-indicator-old=-",
    "--output-indicator-context= ",
    "-O/dev/null",
)
_GIT_CONFIG_OVERRIDES = (
    "-c",
    "color.ui=false",
    "-c",
    "core.quotePath=false",
    "-c",
    "core.fileMode=true",
    "-c",
    "core.attributesFile=/dev/null",
    "-c",
    "core.excludesFile=/dev/null",
    "-c",
    "diff.noprefix=false",
    "-c",
    "diff.mnemonicPrefix=false",
    "-c",
    "diff.relative=false",
    "-c",
    "diff.context=3",
    "-c",
    "diff.algorithm=myers",
    "-c",
    "diff.renames=true",
    "-c",
    "diff.indentHeuristic=false",
)


def _canonical_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=True,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _digest_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _run_git(
    root: Path,
    arguments: Sequence[str],
    *,
    allowed_returncodes: frozenset[int] = frozenset({0}),
) -> bytes:
    environment = os.environ.copy()
    environment.update(
        {
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_OPTIONAL_LOCKS": "0",
            "LC_ALL": "C",
        }
    )
    try:
        result = subprocess.run(
            ["git", *_GIT_CONFIG_OVERRIDES, *arguments],
            cwd=root,
            env=environment,
            check=False,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    except OSError as exc:
        raise ReviewDiffError(f"cannot execute git: {exc}") from exc
    if result.returncode not in allowed_returncodes:
        failure = result.stderr.decode("utf-8", errors="replace").strip()
        raise ReviewDiffError(
            f"git {' '.join(arguments)} failed: {failure or result.returncode}"
        )
    return result.stdout


def _external_file_diff(root: Path, relative: str) -> bytes:
    return _run_git(
        root,
        [
            "diff",
            "--no-index",
            *_FROZEN_DIFF_OPTIONS,
            "--",
            "/dev/null",
            relative,
        ],
        allowed_returncodes=frozenset({0, 1}),
    )


def _decode_path(value: bytes) -> str:
    try:
        path = value.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ReviewDiffError("Git path is not valid UTF-8") from exc
    candidate = PurePosixPath(path)
    if (
        not path
        or path.startswith("/")
        or path.endswith("/")
        or candidate.is_absolute()
        or any(part in {"", ".", ".."} for part in candidate.parts)
        or any(ord(character) < 32 or ord(character) == 127 for character in path)
    ):
        raise ReviewDiffError(f"unsafe Git path: {path!r}")
    return path


def _normalize_allowed_paths(paths: Iterable[str]) -> set[str]:
    normalized: set[str] = set()
    for path in paths:
        if not isinstance(path, str):
            raise ReviewDiffError("allowed untracked paths must be strings")
        encoded = path.encode("utf-8")
        value = _decode_path(encoded)
        if value == ".git" or value.startswith(".git/"):
            raise ReviewDiffError("the Git administrative directory cannot be allowed")
        if value in normalized:
            raise ReviewDiffError(f"duplicate allowed untracked path: {value!r}")
        normalized.add(value)
    return normalized


def _normalize_ignored_roots(paths: Iterable[str]) -> set[str]:
    normalized: set[str] = set()
    for path in paths:
        if not isinstance(path, str) or not path.endswith("/"):
            raise ReviewDiffError("allowed ignored roots must end with '/'")
        value = _decode_path(path[:-1].encode("utf-8")) + "/"
        if value == ".git/" or value.startswith(".git/"):
            raise ReviewDiffError("the Git administrative directory cannot be allowed")
        if value in normalized:
            raise ReviewDiffError(f"duplicate allowed ignored root: {value!r}")
        normalized.add(value)
    return normalized


def _decode_status_path(value: bytes) -> str:
    if value.endswith(b"/"):
        return _decode_path(value[:-1]) + "/"
    return _decode_path(value)


def _resolve_root(project_root: Path) -> Path:
    try:
        root = project_root.resolve(strict=True)
    except OSError as exc:
        raise ReviewDiffError(f"project root cannot be resolved: {exc}") from exc
    if not root.is_dir():
        raise ReviewDiffError("project root is not a directory")
    top = _run_git(root, ["rev-parse", "--show-toplevel"]).rstrip(b"\n")
    try:
        top_path = Path(top.decode("utf-8")).resolve(strict=True)
    except (OSError, UnicodeDecodeError) as exc:
        raise ReviewDiffError("Git top-level path cannot be resolved") from exc
    if top_path != root:
        raise ReviewDiffError("project root must be the Git top-level directory")
    return root


def _resolve_commit(root: Path, revision: str) -> str:
    if (
        not isinstance(revision, str)
        or not revision.strip()
        or "\0" in revision
        or "\n" in revision
        or "\r" in revision
    ):
        raise ReviewDiffError("review base must be one explicit revision")
    output = _run_git(
        root,
        ["rev-parse", "--verify", "--end-of-options", f"{revision}^{{commit}}"],
    )
    commit = output.decode("ascii", errors="strict").strip()
    if not re.fullmatch(r"[0-9a-f]{40,64}", commit):
        raise ReviewDiffError("resolved review revision is not a commit ID")
    return commit


def _parse_status(output: bytes) -> tuple[list[dict[str, Any]], dict[str, str]]:
    fields = output.split(b"\0")
    if fields and not fields[-1]:
        fields.pop()
    status: list[dict[str, Any]] = []
    external: dict[str, str] = {}
    index = 0
    while index < len(fields):
        record = fields[index]
        index += 1
        if record.startswith(b"1 "):
            parts = record.split(b" ", 8)
            if len(parts) != 9:
                raise ReviewDiffError("malformed porcelain-v2 ordinary record")
            xy = parts[1].decode("ascii")
            status.append(
                {
                    "path": _decode_path(parts[8]),
                    "index": xy[0],
                    "worktree": xy[1],
                    "record": "tracked",
                }
            )
        elif record.startswith(b"2 "):
            parts = record.split(b" ", 9)
            if len(parts) != 10 or index >= len(fields):
                raise ReviewDiffError("malformed porcelain-v2 rename record")
            xy = parts[1].decode("ascii")
            score = parts[8].decode("ascii")
            old_path = _decode_path(fields[index])
            index += 1
            status.append(
                {
                    "path": _decode_path(parts[9]),
                    "old_path": old_path,
                    "index": xy[0],
                    "worktree": xy[1],
                    "record": "rename" if score.startswith("R") else "copy",
                }
            )
        elif record.startswith(b"u "):
            raise ReviewDiffError("unmerged Git entries cannot be reviewed")
        elif record.startswith(b"? "):
            path = _decode_status_path(record[2:])
            external[path] = "untracked"
            status.append(
                {
                    "path": path,
                    "index": "?",
                    "worktree": "?",
                    "record": "untracked",
                }
            )
        elif record.startswith(b"! "):
            path = _decode_status_path(record[2:])
            external[path] = "ignored"
            status.append(
                {
                    "path": path,
                    "index": "!",
                    "worktree": "!",
                    "record": "ignored",
                }
            )
        else:
            raise ReviewDiffError("unknown porcelain-v2 record")
    status.sort(key=lambda item: (item["path"], item["record"]))
    return status, external


def _parse_changes(output: bytes) -> list[dict[str, Any]]:
    fields = output.split(b"\0")
    if fields and not fields[-1]:
        fields.pop()
    changes: list[dict[str, Any]] = []
    index = 0
    while index < len(fields):
        raw_status = fields[index].decode("ascii", errors="strict")
        index += 1
        if index >= len(fields):
            raise ReviewDiffError("malformed name-status output")
        if raw_status.startswith(("R", "C")):
            old_path = _decode_path(fields[index])
            index += 1
            if index >= len(fields):
                raise ReviewDiffError("rename output is missing its destination")
            path = _decode_path(fields[index])
            index += 1
            changes.append(
                {
                    "status": raw_status[0],
                    "score": int(raw_status[1:]),
                    "old_path": old_path,
                    "path": path,
                }
            )
        else:
            path = _decode_path(fields[index])
            index += 1
            changes.append({"status": raw_status, "path": path})
    changes.sort(key=lambda item: (item["path"], item["status"], item.get("old_path", "")))
    return changes


def _read_regular_file(path: Path, expected: os.stat_result) -> bytes:
    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(path, flags)
    try:
        actual = os.fstat(descriptor)
        if (actual.st_dev, actual.st_ino) != (expected.st_dev, expected.st_ino):
            raise ReviewDiffError(f"path changed while being read: {path.name!r}")
        chunks: list[bytes] = []
        while True:
            chunk = os.read(descriptor, 1024 * 1024)
            if not chunk:
                break
            chunks.append(chunk)
        return b"".join(chunks)
    finally:
        os.close(descriptor)


def _snapshot_path(root: Path, relative: str, source: str) -> dict[str, Any]:
    path = root / relative
    try:
        metadata = path.lstat()
    except FileNotFoundError:
        return {
            "path": relative,
            "source": source,
            "kind": "missing",
            "mode": None,
            "size": 0,
            "sha256": None,
            "link_target": None,
        }
    if stat.S_ISLNK(metadata.st_mode):
        target = os.readlink(path)
        try:
            target_bytes = target.encode("utf-8")
        except UnicodeEncodeError as exc:
            raise ReviewDiffError(f"symlink target is not valid UTF-8: {relative!r}") from exc
        return {
            "path": relative,
            "source": source,
            "kind": "symlink",
            "mode": "120000",
            "size": len(target_bytes),
            "sha256": _digest_bytes(target_bytes),
            "link_target": target,
        }
    if not stat.S_ISREG(metadata.st_mode):
        raise ReviewDiffError(
            f"review-visible path is not a regular file or symlink: {relative!r}"
        )
    content = _read_regular_file(path, metadata)
    mode = "100755" if metadata.st_mode & 0o111 else "100644"
    return {
        "path": relative,
        "source": source,
        "kind": "file",
        "mode": mode,
        "size": len(content),
        "sha256": _digest_bytes(content),
        "link_target": None,
    }


def _diff_text(value: bytes) -> str:
    return value.decode("utf-8", errors="replace")


def _extract_literal_terms(text: str) -> set[str]:
    terms = set(_IDENTIFIER_RE.findall(text))
    for raw in re.findall(r"\S+", text):
        term = raw.strip(_LITERAL_BOUNDARY_CHARACTERS)
        if (
            term
            and len(term) <= 128
            and not any(character.isspace() for character in term)
        ):
            terms.add(term)
    return terms


def extract_diff_signals(diff: str) -> dict[str, Any]:
    """Extract deterministic GCC-oriented signals from one unified diff."""
    if not isinstance(diff, str):
        raise ReviewDiffError("diff signals require text")
    paths: set[str] = set()
    added: list[tuple[str | None, str]] = []
    removed: list[tuple[str | None, str]] = []
    current_path: str | None = None
    saw_new_file = False
    saw_deleted_file = False
    saw_mode_change = False
    saw_rename = False
    for line in diff.splitlines():
        if line.startswith("diff --git a/"):
            match = re.match(r"^diff --git a/(.+) b/(.+)$", line)
            if match:
                paths.add(match.group(2))
                current_path = match.group(2)
        elif line.startswith("new file mode "):
            saw_new_file = True
            saw_mode_change = True
        elif line.startswith("deleted file mode "):
            saw_deleted_file = True
            saw_mode_change = True
        elif line.startswith(("old mode ", "new mode ")):
            saw_mode_change = True
        elif line.startswith(("rename from ", "rename to ")):
            saw_rename = True
        elif line.startswith("+++ "):
            value = line[4:].rstrip("\t")
            if value == "/dev/null":
                current_path = None
            elif value.startswith("b/"):
                current_path = value[2:]
                paths.add(current_path)
        elif line.startswith("+") and not line.startswith("+++"):
            added.append((current_path, line[1:]))
        elif line.startswith("-") and not line.startswith("---"):
            removed.append((current_path, line[1:]))

    added_text = "\n".join(text for _, text in added)
    removed_text = "\n".join(text for _, text in removed)
    path_text: dict[str, list[str]] = {}
    for path, text in [*added, *removed]:
        if path is not None:
            path_text.setdefault(path, []).append(text)
    literal_terms = _extract_literal_terms(added_text + "\n" + removed_text)
    path_literal_terms = {
        path: _extract_literal_terms("\n".join(lines))
        for path, lines in sorted(path_text.items())
    }
    for path, text in added:
        if text.lstrip().startswith("#!"):
            literal_terms.add("shebang")
            if path is not None:
                path_literal_terms.setdefault(path, set()).add("shebang")
    all_text = "\n".join([*sorted(paths), added_text, removed_text])
    added_identifiers = set(_IDENTIFIER_RE.findall(added_text))
    removed_identifiers = set(_IDENTIFIER_RE.findall(removed_text))
    exact_apis = {
        name
        for name in _CALL_RE.findall(added_text)
        if name not in _CONTROL_CALLS
    }

    candidates: set[tuple[str, str, str | None]] = set()
    options: set[str] = set()
    for path, line in added:
        macro = re.match(r"^\s*#\s*define\s+([A-Za-z_][A-Za-z0-9_]*)", line)
        if macro:
            name = macro.group(1)
            candidates.add(("hook" if name.startswith("TARGET_") else "macro", name, path))
        for name in re.findall(r"\bclass\s+(pass_[A-Za-z0-9_]+)\b", line):
            candidates.add(("pass", name, path))
        for name in re.findall(r"\bNEXT_PASS\s*\(\s*(pass_[A-Za-z0-9_]+)", line):
            candidates.add(("pass", name, path))
        stripped = line.lstrip()
        declaration_context = not _NON_DECLARATION_LINE_RE.match(stripped)
        method = _METHOD_DECL_RE.match(line) if declaration_context else None
        if method:
            candidates.add(("method", method.group(1), path))
        function = _FUNCTION_DECL_RE.match(line)
        if (
            function
            and method is None
            and declaration_context
            and not stripped.startswith(("class ", "struct ", "#"))
        ):
            name = function.group(1)
            if name not in _CONTROL_CALLS:
                candidates.add(("function", name, path))
        for name in re.findall(
            r"--param(?:=|\s+)([A-Za-z0-9][A-Za-z0-9_-]*)",
            line,
        ):
            candidates.add(("parameter", name, path))
        if path and path.endswith(".opt"):
            option = line.strip()
            if re.fullmatch(r"[fmW][A-Za-z0-9][A-Za-z0-9_.=-]*", option):
                options.add(option)
                candidates.add(("option", option, path))

    test_paths = sorted(path for path in paths if "/testsuite/" in f"/{path}")
    domains = sorted(
        name for name, pattern in _GCC_DOMAINS.items() if pattern.search(all_text)
    )
    change_kinds: set[str] = set()
    if candidates:
        change_kinds.add("interface")
    if options:
        change_kinds.add("option")
    if test_paths:
        change_kinds.add("test")
    if any(
        path.endswith(
            (
                "CMakeLists.txt",
                "Makefile",
                "Makefile.in",
                "configure",
                "configure.ac",
                ".cmake",
            )
        )
        for path in paths
    ):
        change_kinds.add("build")
    if any(Path(path).suffix.lower() in _DOCUMENTATION_SUFFIXES for path in paths):
        change_kinds.add("documentation")
    if any(Path(path).suffix.lower() == ".sh" for path in paths) or any(
        text.lstrip().startswith("#!") for _, text in added
    ):
        change_kinds.add("script")
    if any(Path(path).suffix.lower() in _IMPLEMENTATION_SUFFIXES for path in paths):
        change_kinds.add("implementation")
    if saw_new_file:
        change_kinds.add("new_file")
    if saw_deleted_file:
        change_kinds.add("delete_file")
    if saw_mode_change:
        change_kinds.add("file_mode")
    if saw_rename:
        change_kinds.add("rename")

    interface_candidates = [
        {"kind": kind, "name": name, "path": path}
        for kind, name, path in sorted(
            candidates,
            key=lambda item: (item[0], item[1], item[2] or ""),
        )
    ]
    return {
        "paths": sorted(paths),
        "file_types": sorted({Path(path).suffix or "<none>" for path in paths}),
        "added_identifiers": sorted(added_identifiers),
        "removed_identifiers": sorted(removed_identifiers),
        "modified_identifiers": sorted(added_identifiers & removed_identifiers),
        "exact_apis": sorted(exact_apis),
        "interface_candidates": interface_candidates,
        "added_declarations": [dict(item) for item in interface_candidates],
        "gcc_domains": domains,
        "options": sorted(options),
        "test_paths": test_paths,
        "change_kinds": sorted(change_kinds),
        "literal_terms": sorted(literal_terms),
        "path_literal_terms": {
            path: sorted(terms) for path, terms in path_literal_terms.items()
        },
    }


def _add_commit_range_signals(
    root: Path,
    base: str,
    head: str,
    signals: dict[str, Any],
) -> None:
    if base == head:
        return
    raw_count = _run_git(root, ["rev-list", "--count", f"{base}..{head}"])
    try:
        count = int(raw_count.decode("ascii").strip())
    except (UnicodeDecodeError, ValueError) as exc:
        raise ReviewDiffError("Git returned an invalid commit-range count") from exc
    if count < 1:
        return
    signals["paths"] = sorted({*signals["paths"], "/COMMIT_MSG"})
    signals["change_kinds"] = sorted(
        {*signals["change_kinds"], "commit_message"}
    )
    messages = _diff_text(
        _run_git(root, ["log", "--format=%B", f"{base}..{head}"])
    )
    signals["literal_terms"] = sorted(
        {
            *signals.get("literal_terms", []),
            *_extract_literal_terms(messages),
        }
    )
    path_terms = dict(signals.get("path_literal_terms", {}))
    path_terms["/COMMIT_MSG"] = sorted(_extract_literal_terms(messages))
    signals["path_literal_terms"] = {
        path: list(terms) for path, terms in sorted(path_terms.items())
    }


def capture_review_state(
    project_root: Path,
    review_base: str,
    *,
    allowed_untracked: Iterable[str] = (),
    allowed_ignored_roots: Iterable[str] = (),
) -> dict[str, Any]:
    """Capture the exact base, index, worktree, paths, modes, and diff signals."""
    root = _resolve_root(Path(project_root))
    base = _resolve_commit(root, review_base)
    head = _resolve_commit(root, "HEAD")
    allowed = _normalize_allowed_paths(allowed_untracked)
    ignored_roots = _normalize_ignored_roots(allowed_ignored_roots)

    status_bytes = _run_git(
        root,
        [
            "status",
            "--porcelain=v2",
            "-z",
            "--untracked-files=all",
            "--ignored=matching",
            "--renames",
        ],
    )
    status_entries, external = _parse_status(status_bytes)
    unexpected_untracked = sorted(
        path for path, source in external.items() if source == "untracked" and path not in allowed
    )
    unexpected_ignored = sorted(
        path
        for path, source in external.items()
        if source == "ignored" and path not in allowed and path not in ignored_roots
    )
    if unexpected_untracked:
        raise ReviewDiffError(f"unexpected untracked paths: {unexpected_untracked!r}")
    if unexpected_ignored:
        raise ReviewDiffError(f"unexpected ignored paths: {unexpected_ignored!r}")

    index_diff_bytes = _run_git(
        root,
        [
            "diff",
            "--cached",
            *_FROZEN_DIFF_OPTIONS,
            base,
            "--",
        ],
    )
    worktree_diff_bytes = _run_git(
        root,
        [
            "diff",
            *_FROZEN_DIFF_OPTIONS,
            "--",
        ],
    )
    tracked_task_diff_bytes = _run_git(
        root,
        [
            "diff",
            *_FROZEN_DIFF_OPTIONS,
            base,
            "--",
        ],
    )
    changes = _parse_changes(
        _run_git(
            root,
            ["diff", "--name-status", "-z", "--find-renames=50%", base, "--"],
        )
    )

    sources = {path: source for path, source in external.items() if path in allowed}
    for entry in status_entries:
        if entry["record"] in {"tracked", "rename", "copy"}:
            sources.setdefault(entry["path"], "tracked")
    for change in changes:
        sources.setdefault(change["path"], "tracked")
    missing_allowed = sorted(allowed - set(external))
    if missing_allowed:
        raise ReviewDiffError(
            f"allowed untracked paths are not untracked or ignored: {missing_allowed!r}"
        )
    missing_ignored_roots = sorted(ignored_roots - set(external))
    if missing_ignored_roots:
        raise ReviewDiffError(
            "allowed ignored roots are not reported as ignored: "
            f"{missing_ignored_roots!r}"
        )
    for path in sorted(external):
        if path in allowed:
            changes.append({"status": "A", "path": path})
    changes.sort(key=lambda item: (item["path"], item["status"], item.get("old_path", "")))
    files = [
        _snapshot_path(root, path, source)
        for path, source in sorted(sources.items())
    ]
    external_diff_bytes = b"".join(
        _external_file_diff(root, path)
        for path in sorted(external)
        if path in allowed
    )
    task_diff_bytes = tracked_task_diff_bytes + external_diff_bytes

    signals = extract_diff_signals(_diff_text(task_diff_bytes))
    _add_commit_range_signals(root, base, head, signals)
    payload: dict[str, Any] = {
        "schema_version": 1,
        "review_base": base,
        "head": head,
        "index_digest": _digest_bytes(_run_git(root, ["ls-files", "--stage", "-z"])),
        "index_diff": _diff_text(index_diff_bytes),
        "index_diff_digest": _digest_bytes(index_diff_bytes),
        "worktree_diff": _diff_text(worktree_diff_bytes),
        "worktree_diff_digest": _digest_bytes(worktree_diff_bytes),
        "task_diff": _diff_text(task_diff_bytes),
        "task_diff_digest": _digest_bytes(task_diff_bytes),
        "status": status_entries,
        "changes": changes,
        "files": files,
        "signals": signals,
    }
    payload["state_digest"] = _digest_bytes(_canonical_bytes(payload))
    return payload


__all__ = [
    "ReviewDiffError",
    "capture_review_state",
    "extract_diff_signals",
]
