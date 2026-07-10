#!/usr/bin/env python3
"""Build a leakage-resistant private historical review replay manifest."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.query_gerrit_reviews import read_threads


LABEL_STRENGTH = {
    "accepted_acknowledged": "accepted",
    "resolved_after_update": "resolved",
    "resolved_after_discussion": "resolved",
    "resolved_without_reply": "weak",
    "unresolved": "unresolved",
}


def build_replay_manifest(
    corpus: Path,
    *,
    holdout_fraction: float = 0.2,
) -> list[dict[str, Any]]:
    if not 0.0 < holdout_fraction < 1.0:
        raise ValueError("holdout_fraction must be strictly between 0 and 1")

    threads = [
        thread
        for thread in read_threads(corpus)
        if thread.get("is_substantive") and thread.get("root_updated")
    ]
    change_dates: dict[tuple[str, int], str] = {}
    for thread in threads:
        key = (str(thread["project"]), int(thread["change_number"]))
        updated = str(thread["root_updated"])
        previous = change_dates.get(key)
        if previous is None or updated < previous:
            change_dates[key] = updated

    ordered_changes = sorted(
        change_dates,
        key=lambda key: (change_dates[key], key[0], key[1]),
    )
    if len(ordered_changes) < 2:
        raise ValueError("at least two commented changes are required for replay")
    holdout_count = max(1, math.ceil(len(ordered_changes) * holdout_fraction))
    holdout_count = min(holdout_count, len(ordered_changes) - 1)
    holdout = set(ordered_changes[-holdout_count:])

    rows: list[dict[str, Any]] = []
    for thread in threads:
        project = str(thread["project"])
        change_number = int(thread["change_number"])
        outcome = str(thread.get("outcome") or "unresolved")
        rows.append(
            {
                "schema_version": 1,
                "project": project,
                "change_number": change_number,
                "root_id": thread.get("root_id"),
                "comment_patch_set": thread.get("root_patch_set"),
                "comment_updated": thread.get("root_updated"),
                "file": thread.get("file"),
                "line": thread.get("line"),
                "categories": thread.get("categories", []),
                "outcome": outcome,
                "label_strength": LABEL_STRENGTH.get(outcome, "unknown"),
                "source_bundle": f"raw/{project}/{change_number}.json",
                "source_thread_id": thread.get("root_id"),
                "split": "holdout"
                if (project, change_number) in holdout
                else "train",
            }
        )
    rows.sort(
        key=lambda row: (
            str(row["comment_updated"]),
            str(row["project"]),
            int(row["change_number"]),
            str(row["root_id"]),
        )
    )
    return rows


def write_replay_manifest(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.tmp")
    with temporary.open("w", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    temporary.replace(path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build a chronological private Gerrit review replay manifest"
    )
    parser.add_argument("--corpus", type=Path, default=Path("review-data"))
    parser.add_argument("--holdout-fraction", type=float, default=0.2)
    args = parser.parse_args(argv)
    rows = build_replay_manifest(
        args.corpus, holdout_fraction=args.holdout_fraction
    )
    output = args.corpus / "derived" / "replay.jsonl"
    write_replay_manifest(output, rows)
    counts = {
        "rows": len(rows),
        "train": sum(row["split"] == "train" for row in rows),
        "holdout": sum(row["split"] == "holdout" for row in rows),
        "output": str(output),
    }
    print(json.dumps(counts, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
