#!/usr/bin/env python3
"""Validate benchmark.csv and patch-log.jsonl record files.

Usage:
  python3 verify-records.py --benchmark-csv PATH   validate benchmark.csv
  python3 verify-records.py --patch-log PATH       validate patch-log.jsonl
  python3 verify-records.py --help                 show this help
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED_BENCHMARK_COLUMNS = [
    "commit", "timestamp", "compile_time_s", "compile_time_pct",
    "benchmark_name", "benchmark_runtime_s", "speedup"
]

REQUIRED_PATCH_FIELDS = [
    "id", "parent", "phase", "description", "commit", "status"
]

COMMIT_HASH_RE = re.compile(r"^[0-9a-f]{7,40}$")


def validate_benchmark_csv(path: Path) -> tuple[int, int]:
    """Validate benchmark.csv format. Returns (pass_count, fail_count)."""
    passes = 0
    fails = 0

    if not path.exists():
        print(f"FAIL: {path} not found")
        return 0, 1

    with open(path) as f:
        lines = [line.strip() for line in f if line.strip()]

    if len(lines) < 1:
        print(f"FAIL: {path} is empty (needs at least a header row)")
        return 0, 1

    header = [col.strip() for col in lines[0].split(",")]
    missing = [c for c in REQUIRED_BENCHMARK_COLUMNS if c not in header]
    if missing:
        print(f"FAIL: {path} missing required columns: {missing}")
        fails += 1
    else:
        print(f"PASS: {path} has all required columns")
        passes += 1

    # Validate data rows
    for i, line in enumerate(lines[1:], start=2):
        cols = [c.strip() for c in line.split(",")]
        if len(cols) < len(header):
            print(f"FAIL: {path}:{i} has {len(cols)} columns, expected {len(header)}")
            fails += 1
            continue

        commit_idx = header.index("commit") if "commit" in header else -1
        if commit_idx >= 0 and commit_idx < len(cols):
            commit = cols[commit_idx]
            if not COMMIT_HASH_RE.match(commit):
                print(f"FAIL: {path}:{i} invalid commit hash: '{commit}'")
                fails += 1

    if fails == 0:
        print(f"PASS: {path} data rows look valid")

    return passes, fails


def validate_patch_log(path: Path) -> tuple[int, int]:
    """Validate patch-log.jsonl DAG. Returns (pass_count, fail_count)."""
    passes = 0
    fails = 0

    if not path.exists():
        print(f"FAIL: {path} not found")
        return 0, 1

    with open(path) as f:
        lines = [line.strip() for line in f if line.strip()]

    if len(lines) < 1:
        print(f"FAIL: {path} is empty (needs at least one patch record)")
        return 0, 1

    records = []
    ids_seen = set()

    for i, line in enumerate(lines, start=1):
        try:
            rec = json.loads(line)
        except json.JSONDecodeError as e:
            print(f"FAIL: {path}:{i} invalid JSON: {e}")
            fails += 1
            continue

        missing = [f for f in REQUIRED_PATCH_FIELDS if f not in rec]
        if missing:
            print(f"FAIL: {path}:{i} record '{rec.get('id', 'unknown')}' missing fields: {missing}")
            fails += 1
            continue

        rid = rec["id"]
        if rid in ids_seen:
            print(f"FAIL: {path}:{i} duplicate id: '{rid}'")
            fails += 1
        ids_seen.add(rid)

        commit = rec.get("commit", "")
        if commit and not COMMIT_HASH_RE.match(commit):
            print(f"FAIL: {path}:{i} invalid commit hash: '{commit}'")
            fails += 1

        records.append(rec)

    if fails > 0:
        return passes, fails

    print(f"PASS: {path} has {len(records)} valid records")
    passes += 1

    # DAG validation: missing parents
    all_ids = {r["id"] for r in records}
    for rec in records:
        parent = rec.get("parent")
        if parent is not None and parent != "" and parent not in all_ids:
            print(f"FAIL: {path} record '{rec['id']}' references missing parent '{parent}'")
            fails += 1

    if fails > 0:
        return passes, fails

    # DAG validation: cycle detection
    parent_map = {r["id"]: r.get("parent") for r in records}
    for rid in all_ids:
        visited = set()
        current = rid
        while current and current in parent_map:
            if current in visited:
                print(f"FAIL: {path} cycle detected involving '{current}'")
                fails += 1
                break
            visited.add(current)
            current = parent_map.get(current)
            if current == "" or current is None:
                break
        if fails > 0:
            break

    if fails == 0:
        print(f"PASS: {path} DAG has no missing parents or cycles")
        passes += 1

    return passes, fails


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate GCC Workflow record files")
    parser.add_argument("--benchmark-csv", type=Path, help="Path to benchmark.csv")
    parser.add_argument("--patch-log", type=Path, help="Path to patch-log.jsonl")
    args = parser.parse_args()

    if args.benchmark_csv is None and args.patch_log is None:
        parser.print_help()
        return 1

    total_pass = 0
    total_fail = 0

    if args.benchmark_csv:
        p, f = validate_benchmark_csv(args.benchmark_csv)
        total_pass += p
        total_fail += f

    if args.patch_log:
        p, f = validate_patch_log(args.patch_log)
        total_pass += p
        total_fail += f

    print(f"\n=== Record Validation Summary ===")
    print(f"Passed: {total_pass}")
    print(f"Failed: {total_fail}")

    return 1 if total_fail > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
