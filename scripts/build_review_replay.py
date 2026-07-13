#!/usr/bin/env python3
"""Build text-free, leakage-labelled historical review replay tasks."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Sequence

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
REPLAY_ARMS = (
    {"name": "control", "structured_experiences": False, "raw_threads": False},
    {
        "name": "structured_only",
        "structured_experiences": True,
        "raw_threads": False,
    },
    {"name": "raw_only", "structured_experiences": False, "raw_threads": True},
    {"name": "hybrid", "structured_experiences": True, "raw_threads": True},
)
KNOWLEDGE_MODES = frozenset({"chronological", "full_corpus_diagnostic"})
_TIMESTAMP_RE = re.compile(
    r"^[0-9]{4}-[0-9]{2}-[0-9]{2}[ T][0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"(?:\.[0-9]{1,9})?(?:Z|[+-][0-9]{2}:[0-9]{2})?$"
)


class ReplayBuildError(ValueError):
    """Replay inputs cannot produce a leakage-resistant task manifest."""


def _canonical_digest(value: object) -> str:
    return hashlib.sha256(
        json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    ).hexdigest()


def _required_string(record: dict[str, Any], field: str) -> str:
    value = record.get(field)
    if not isinstance(value, str) or not value:
        raise ReplayBuildError(f"replay source has invalid {field!r}")
    return value


def _source_change(record: dict[str, Any]) -> tuple[str, int]:
    project = _required_string(record, "project")
    number = record.get("change_number")
    if isinstance(number, bool) or not isinstance(number, int) or number < 1:
        raise ReplayBuildError("replay source has an invalid change_number")
    return project, number


def _source_timestamp(record: dict[str, Any], field: str) -> str:
    value = _required_string(record, field)
    if _TIMESTAMP_RE.fullmatch(value) is None:
        raise ReplayBuildError(f"replay source has an invalid {field!r}")
    return value


def _source_ref(record: dict[str, Any]) -> dict[str, str]:
    digest = _required_string(record, "source_digest")
    if re.fullmatch(r"[0-9a-f]{64}", digest) is None:
        raise ReplayBuildError("replay source digest is not SHA-256")
    return {
        "source_id": _required_string(record, "source_id"),
        "source_digest": digest,
    }


def _label(record: dict[str, Any]) -> dict[str, Any]:
    reference = _source_ref(record)
    categories = record.get("categories", ["uncategorized"])
    if (
        not isinstance(categories, list)
        or not categories
        or any(not isinstance(item, str) or not item for item in categories)
    ):
        raise ReplayBuildError("replay source categories are malformed")
    outcome = _required_string(record, "outcome")
    label_key = {
        "source_id": reference["source_id"],
        "source_digest": reference["source_digest"],
    }
    line = record.get("line")
    if line is not None and (
        isinstance(line, bool) or not isinstance(line, int) or line < 1
    ):
        raise ReplayBuildError("replay source line is malformed")
    return {
        "label_id": f"LABEL-{_canonical_digest(label_key)[:16].upper()}",
        "source_digest": reference["source_digest"],
        "file": _required_string(record, "file"),
        "line": line,
        "categories": sorted(set(categories)),
        "outcome": outcome,
        "label_strength": LABEL_STRENGTH.get(outcome, "unknown"),
    }


def build_replay_tasks(
    sources: Sequence[dict[str, Any]],
    *,
    holdout_fraction: float = 0.2,
    knowledge_mode: str = "chronological",
) -> list[dict[str, Any]]:
    """Build whole-change tasks with target exclusion and temporal source sets."""
    if not 0.0 < holdout_fraction < 1.0:
        raise ReplayBuildError(
            "holdout_fraction must be strictly between zero and one"
        )
    if knowledge_mode not in KNOWLEDGE_MODES:
        raise ReplayBuildError(f"unsupported replay knowledge mode {knowledge_mode!r}")
    if not sources:
        raise ReplayBuildError("at least two commented changes are required for replay")

    by_id: dict[str, dict[str, Any]] = {}
    by_change: dict[tuple[str, int], list[dict[str, Any]]] = {}
    for source in sources:
        if not isinstance(source, dict):
            raise ReplayBuildError("replay source must be an object")
        source_id = _required_string(source, "source_id")
        if source_id in by_id:
            raise ReplayBuildError(f"replay sources repeat {source_id!r}")
        _source_ref(source)
        _source_timestamp(source, "updated")
        _source_timestamp(source, "last_updated")
        by_id[source_id] = source
        by_change.setdefault(_source_change(source), []).append(source)
    if len(by_change) < 2:
        raise ReplayBuildError("at least two commented changes are required for replay")

    bounds = {
        change: {
            "start": min(_source_timestamp(item, "updated") for item in records),
            "end": max(_source_timestamp(item, "last_updated") for item in records),
        }
        for change, records in by_change.items()
    }
    ordered_changes = sorted(
        by_change,
        key=lambda change: (
            bounds[change]["start"],
            change[0],
            change[1],
        ),
    )
    holdout_count = max(1, math.ceil(len(ordered_changes) * holdout_fraction))
    holdout_count = min(holdout_count, len(ordered_changes) - 1)
    holdout = set(ordered_changes[-holdout_count:])

    tasks: list[dict[str, Any]] = []
    for change in ordered_changes:
        project, change_number = change
        cutoff = bounds[change]["start"]
        if knowledge_mode == "chronological":
            eligible_changes = {
                candidate
                for candidate in by_change
                if candidate != change and bounds[candidate]["end"] < cutoff
            }
        else:
            eligible_changes = set(by_change) - {change}
        source_refs = sorted(
            (
                _source_ref(record)
                for candidate in eligible_changes
                for record in by_change[candidate]
            ),
            key=lambda item: item["source_id"],
        )
        labels = sorted(
            (_label(record) for record in by_change[change]),
            key=lambda item: item["label_id"],
        )
        task_key = {
            "project": project,
            "change_number": change_number,
            "cutoff": cutoff,
            "labels": [item["label_id"] for item in labels],
        }
        contaminated = knowledge_mode == "full_corpus_diagnostic"
        tasks.append(
            {
                "schema_version": 2,
                "task_id": f"REPLAY-{_canonical_digest(task_key)[:16].upper()}",
                "project": project,
                "change_number": change_number,
                "split": "holdout" if change in holdout else "train",
                "labels": labels,
                "history_snapshot": {
                    "mode": knowledge_mode,
                    "cutoff_exclusive": cutoff,
                    "target_change_excluded": True,
                    "source_count": len(source_refs),
                    "source_set_digest": _canonical_digest(source_refs),
                },
                "arms": [dict(arm) for arm in REPLAY_ARMS],
                "contaminated": contaminated,
                "contamination_reason": (
                    "full corpus knowledge can encode holdout judgments"
                    if contaminated
                    else None
                ),
            }
        )
    return tasks


def resolve_replay_history(
    task: dict[str, Any], sources: Sequence[dict[str, Any]]
) -> list[dict[str, str]]:
    """Recompute and verify a task's private historical source inventory."""
    if not isinstance(task, dict):
        raise ReplayBuildError("replay task must be an object")
    project = _required_string(task, "project")
    number = task.get("change_number")
    if isinstance(number, bool) or not isinstance(number, int) or number < 1:
        raise ReplayBuildError("replay task has an invalid change_number")
    snapshot = task.get("history_snapshot")
    if not isinstance(snapshot, dict):
        raise ReplayBuildError("replay task has no history_snapshot")
    mode = snapshot.get("mode")
    if mode not in KNOWLEDGE_MODES:
        raise ReplayBuildError("replay task has an invalid history mode")
    cutoff = snapshot.get("cutoff_exclusive")
    if not isinstance(cutoff, str) or _TIMESTAMP_RE.fullmatch(cutoff) is None:
        raise ReplayBuildError("replay task has an invalid history cutoff")
    target = (project, number)
    by_change: dict[tuple[str, int], list[dict[str, Any]]] = {}
    seen: set[str] = set()
    for source in sources:
        if not isinstance(source, dict):
            raise ReplayBuildError("replay source must be an object")
        source_id = _required_string(source, "source_id")
        if source_id in seen:
            raise ReplayBuildError(f"replay sources repeat {source_id!r}")
        seen.add(source_id)
        _source_ref(source)
        _source_timestamp(source, "updated")
        _source_timestamp(source, "last_updated")
        by_change.setdefault(_source_change(source), []).append(source)
    if target not in by_change:
        raise ReplayBuildError("replay task target change is absent from sources")
    target_start = min(
        _source_timestamp(source, "updated") for source in by_change[target]
    )
    if target_start != cutoff:
        raise ReplayBuildError("replay task cutoff differs from its target change")
    if mode == "chronological":
        eligible = {
            change
            for change, records in by_change.items()
            if change != target
            and max(_source_timestamp(item, "last_updated") for item in records)
            < cutoff
        }
    else:
        eligible = set(by_change) - {target}
    refs = sorted(
        (
            _source_ref(source)
            for change in eligible
            for source in by_change[change]
        ),
        key=lambda item: item["source_id"],
    )
    if snapshot.get("target_change_excluded") is not True:
        raise ReplayBuildError("replay task does not assert target exclusion")
    if snapshot.get("source_count") != len(refs):
        raise ReplayBuildError("replay task history source count mismatch")
    if snapshot.get("source_set_digest") != _canonical_digest(refs):
        raise ReplayBuildError("replay task history source digest mismatch")
    return refs


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as exc:
        raise ReplayBuildError(f"cannot read replay source index: {exc}") from exc
    for line_number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ReplayBuildError(
                f"replay source JSONL line {line_number} is malformed: {exc}"
            ) from exc
        if not isinstance(record, dict):
            raise ReplayBuildError(
                f"replay source JSONL line {line_number} is not an object"
            )
        records.append(record)
    return records


def _enriched_sources(corpus: Path) -> list[dict[str, Any]]:
    source_path = corpus / "derived" / "review-sources.jsonl"
    sources = _read_jsonl(source_path)
    categories = {
        (
            str(thread.get("project")),
            int(thread.get("change_number")),
            str(thread.get("root_id")),
        ): list(thread.get("categories") or ["uncategorized"])
        for thread in read_threads(corpus)
        if thread.get("is_substantive")
    }
    enriched: list[dict[str, Any]] = []
    for source in sources:
        current = dict(source)
        key = (
            str(source.get("project")),
            int(source.get("change_number")),
            str(source.get("root_id")),
        )
        current["categories"] = categories.get(key, ["uncategorized"])
        enriched.append(current)
    return enriched


def write_replay_manifest(path: Path, tasks: Sequence[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.tmp")
    with temporary.open("w", encoding="utf-8") as stream:
        for task in tasks:
            stream.write(json.dumps(task, ensure_ascii=False, sort_keys=True) + "\n")
    temporary.replace(path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build chronological, text-free Gerrit replay tasks"
    )
    parser.add_argument("--corpus", type=Path, default=Path("review-data"))
    parser.add_argument("--holdout-fraction", type=float, default=0.2)
    parser.add_argument(
        "--knowledge-mode", choices=sorted(KNOWLEDGE_MODES), default="chronological"
    )
    args = parser.parse_args(argv)
    try:
        tasks = build_replay_tasks(
            _enriched_sources(args.corpus),
            holdout_fraction=args.holdout_fraction,
            knowledge_mode=args.knowledge_mode,
        )
        output = args.corpus / "derived" / "replay.jsonl"
        write_replay_manifest(output, tasks)
    except ReplayBuildError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    counts = {
        "tasks": len(tasks),
        "labels": sum(len(task["labels"]) for task in tasks),
        "train": sum(task["split"] == "train" for task in tasks),
        "holdout": sum(task["split"] == "holdout" for task in tasks),
        "contaminated": sum(task["contaminated"] for task in tasks),
        "output": str(output),
    }
    print(json.dumps(counts, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
