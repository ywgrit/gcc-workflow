#!/usr/bin/env python3
"""Audit derived review knowledge for historical account-identity leakage."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any, Iterable, Sequence

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.build_review_knowledge import (
    ReviewSourceError,
    _digest_file,
    _digest_value,
    _load_json,
    read_jsonl,
    write_json,
)


IDENTITY_FIELDS = ("name", "email", "username")


def _walk_identity_objects(value: object) -> Iterable[dict[str, Any]]:
    if isinstance(value, dict):
        if "_account_id" in value or "email" in value or "username" in value:
            yield value
        for child in value.values():
            yield from _walk_identity_objects(child)
    elif isinstance(value, list):
        for child in value:
            yield from _walk_identity_objects(child)


def _identity_values(raw_root: Path) -> tuple[set[str], list[dict[str, str]]]:
    if raw_root.is_symlink() or not raw_root.is_dir():
        raise ReviewSourceError("raw review root must be a real directory")
    identities: set[str] = set()
    files: list[dict[str, str]] = []
    for path in sorted(raw_root.glob("*/*.json")):
        if path.is_symlink() or not path.is_file():
            raise ReviewSourceError("raw review bundle must be a real file")
        files.append(
            {
                "path": path.relative_to(raw_root).as_posix(),
                "digest": _digest_file(path),
            }
        )
        raw = _load_json(path)
        for account in _walk_identity_objects(raw):
            for field in IDENTITY_FIELDS:
                value = account.get(field)
                if isinstance(value, str) and value.strip():
                    normalized = value.strip().casefold()
                    if len(normalized) >= 2:
                        identities.add(normalized)
    return identities, files


def _knowledge_records(path: Path) -> list[dict[str, Any]]:
    if path.is_symlink() or not path.is_file():
        raise ReviewSourceError(f"knowledge input is not a real file: {path}")
    if path.suffix == ".jsonl":
        return read_jsonl(path)
    value = _load_json(path)
    if isinstance(value, list) and all(isinstance(item, dict) for item in value):
        return value
    if isinstance(value, dict):
        return [value]
    raise ReviewSourceError(f"knowledge input is not an object inventory: {path}")


def _contains_identity(text: str, identity: str) -> bool:
    if identity.isascii():
        return (
            re.search(
                rf"(?<![a-z0-9_]){re.escape(identity)}(?![a-z0-9_])",
                text,
            )
            is not None
        )
    return identity in text


def _portable_path(path: Path) -> str:
    try:
        return path.resolve().relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        return path.name


def audit_identity_leakage(
    *, raw_root: Path, knowledge_paths: Sequence[Path]
) -> dict[str, Any]:
    """Return an identity-free, digest-bound leakage audit."""

    if not knowledge_paths:
        raise ReviewSourceError("identity audit requires a knowledge input")
    identities, raw_files = _identity_values(raw_root)
    leaked_records: set[str] = set()
    leak_count = 0
    input_files: list[dict[str, Any]] = []
    record_count = 0
    for path in knowledge_paths:
        records = _knowledge_records(path)
        input_files.append(
            {
                "path": _portable_path(path),
                "digest": _digest_file(path),
                "record_count": len(records),
            }
        )
        record_count += len(records)
        for record in records:
            rendered = json.dumps(
                record,
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
            )
            folded = rendered.casefold()
            matched = {
                identity
                for identity in identities
                if _contains_identity(folded, identity)
            }
            if matched:
                leak_count += len(matched)
                leaked_records.add(hashlib.sha256(rendered.encode("utf-8")).hexdigest())

    audit: dict[str, Any] = {
        "schema_version": 1,
        "kind": "review_knowledge_identity_audit",
        "raw_file_count": len(raw_files),
        "raw_snapshot_digest": _digest_value(raw_files),
        "identity_value_count": len(identities),
        "knowledge_files": input_files,
        "record_count": record_count,
        "leak_count": leak_count,
        "leaked_record_count": len(leaked_records),
        "leaked_record_digests": sorted(leaked_records),
    }
    audit["manifest_digest"] = _digest_value(audit)
    return audit


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Audit derived review knowledge for account identity leakage"
    )
    parser.add_argument("--raw-root", type=Path, required=True)
    parser.add_argument(
        "--knowledge", type=Path, action="append", required=True, dest="knowledge"
    )
    parser.add_argument("--output", type=Path, required=True)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        audit = audit_identity_leakage(
            raw_root=args.raw_root,
            knowledge_paths=args.knowledge,
        )
        write_json(args.output, audit)
    except ReviewSourceError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(audit, sort_keys=True))
    return 0 if audit["leak_count"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
