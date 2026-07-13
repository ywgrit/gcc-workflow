#!/usr/bin/env python3
"""Score adjudicated historical review replay runs without using comment text."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Sequence


class ReplayScoreError(ValueError):
    """Replay results do not satisfy the adjudication contract."""


def _ratio(numerator: int, denominator: int) -> float | None:
    return numerator / denominator if denominator else None


def _mean(total: int, count: int) -> float | None:
    return total / count if count else None


def _nonempty_string(value: object, label: str) -> str:
    if not isinstance(value, str) or not value:
        raise ReplayScoreError(f"{label} must be a nonempty string")
    return value


def _empty_metrics() -> dict[str, Any]:
    return {
        "task_ids": set(),
        "labels": set(),
        "matched_labels": set(),
        "actionable": 0,
        "supported_actionable": 0,
        "unsupported": 0,
        "context_bytes": 0,
        "categories": {},
        "behavior": {
            "style": {
                "findings": 0,
                "actionable": 0,
                "supported_actionable": 0,
                "unsupported": 0,
                "matched_labels": set(),
            },
            "behavioral": {
                "findings": 0,
                "actionable": 0,
                "supported_actionable": 0,
                "unsupported": 0,
                "matched_labels": set(),
            },
        },
    }


def _category_metrics(metrics: dict[str, Any], category: str) -> dict[str, Any]:
    return metrics["categories"].setdefault(
        category,
        {
            "labels": set(),
            "matched_labels": set(),
            "findings": 0,
            "actionable": 0,
            "supported_actionable": 0,
            "unsupported": 0,
        },
    )


def score_replay(
    tasks: Sequence[dict[str, Any]], runs: Sequence[dict[str, Any]]
) -> dict[str, Any]:
    """Compute arm/category metrics from already blind, semantic adjudication."""
    tasks_by_id: dict[str, dict[str, Any]] = {}
    labels_by_task: dict[str, dict[str, dict[str, Any]]] = {}
    for task in tasks:
        if not isinstance(task, dict):
            raise ReplayScoreError("replay task must be an object")
        task_id = _nonempty_string(task.get("task_id"), "task_id")
        if task_id in tasks_by_id:
            raise ReplayScoreError(f"replay tasks repeat {task_id!r}")
        labels = task.get("labels")
        arms = task.get("arms")
        if not isinstance(labels, list) or not isinstance(arms, list):
            raise ReplayScoreError(f"replay task {task_id!r} is malformed")
        by_label: dict[str, dict[str, Any]] = {}
        for label in labels:
            if not isinstance(label, dict):
                raise ReplayScoreError(f"replay task {task_id!r} has invalid labels")
            label_id = _nonempty_string(label.get("label_id"), "label_id")
            categories = label.get("categories")
            if (
                label_id in by_label
                or not isinstance(categories, list)
                or not categories
                or any(not isinstance(item, str) or not item for item in categories)
            ):
                raise ReplayScoreError(f"replay task {task_id!r} has invalid labels")
            by_label[label_id] = label
        arm_names = [arm.get("name") for arm in arms if isinstance(arm, dict)]
        if len(arm_names) != len(arms) or len(arm_names) != len(set(arm_names)):
            raise ReplayScoreError(f"replay task {task_id!r} has invalid arms")
        tasks_by_id[task_id] = task
        labels_by_task[task_id] = by_label

    metrics_by_arm: dict[str, dict[str, Any]] = {}
    seen_runs: set[tuple[str, str]] = set()
    for run in runs:
        required = {"task_id", "arm", "context_bytes", "findings"}
        if not isinstance(run, dict) or set(run) != required:
            raise ReplayScoreError("replay run fields differ from contract")
        task_id = _nonempty_string(run.get("task_id"), "run task_id")
        arm = _nonempty_string(run.get("arm"), "run arm")
        if task_id not in tasks_by_id:
            raise ReplayScoreError(f"replay run references unknown task {task_id!r}")
        allowed_arms = {
            item["name"] for item in tasks_by_id[task_id]["arms"]
        }
        if arm not in allowed_arms:
            raise ReplayScoreError(f"replay run references unknown arm {arm!r}")
        run_key = (task_id, arm)
        if run_key in seen_runs:
            raise ReplayScoreError(f"replay run repeats task/arm {run_key!r}")
        seen_runs.add(run_key)
        context_bytes = run.get("context_bytes")
        if (
            isinstance(context_bytes, bool)
            or not isinstance(context_bytes, int)
            or context_bytes < 0
        ):
            raise ReplayScoreError("replay context_bytes must be nonnegative")
        findings = run.get("findings")
        if not isinstance(findings, list):
            raise ReplayScoreError("replay findings must be an array")

        metrics = metrics_by_arm.setdefault(arm, _empty_metrics())
        metrics["task_ids"].add(task_id)
        metrics["context_bytes"] += context_bytes
        task_labels = labels_by_task[task_id]
        metrics["labels"].update(task_labels)
        for label_id, label in task_labels.items():
            for category in label["categories"]:
                _category_metrics(metrics, category)["labels"].add(label_id)

        seen_findings: set[str] = set()
        matched_in_run: set[str] = set()
        for finding in findings:
            required_finding = {
                "finding_id",
                "category",
                "behavior",
                "actionable",
                "supported",
                "matched_label_id",
            }
            if not isinstance(finding, dict) or set(finding) != required_finding:
                raise ReplayScoreError("replay finding fields differ from contract")
            finding_id = _nonempty_string(
                finding.get("finding_id"), "finding_id"
            )
            if finding_id in seen_findings:
                raise ReplayScoreError(f"replay findings repeat {finding_id!r}")
            seen_findings.add(finding_id)
            category = _nonempty_string(finding.get("category"), "finding category")
            behavior = finding.get("behavior")
            if behavior not in {"style", "behavioral"}:
                raise ReplayScoreError("finding behavior must be style or behavioral")
            actionable = finding.get("actionable")
            supported = finding.get("supported")
            if type(actionable) is not bool or type(supported) is not bool:
                raise ReplayScoreError(
                    "finding actionable and supported must be booleans"
                )
            matched_label = finding.get("matched_label_id")
            if matched_label is not None:
                if not isinstance(matched_label, str) or matched_label not in task_labels:
                    raise ReplayScoreError(
                        f"finding {finding_id!r} references an unknown label"
                    )
                if matched_label in matched_in_run:
                    raise ReplayScoreError(
                        f"label {matched_label!r} is matched more than once"
                    )
                if not actionable:
                    raise ReplayScoreError(
                        f"finding {finding_id!r} matches a label but is not actionable"
                    )
                matched_in_run.add(matched_label)
                metrics["matched_labels"].add(matched_label)
                metrics["behavior"][behavior]["matched_labels"].add(matched_label)
                for label_category in task_labels[matched_label]["categories"]:
                    _category_metrics(metrics, label_category)[
                        "matched_labels"
                    ].add(matched_label)

            category_metrics = _category_metrics(metrics, category)
            behavior_metrics = metrics["behavior"][behavior]
            category_metrics["findings"] += 1
            behavior_metrics["findings"] += 1
            if actionable:
                metrics["actionable"] += 1
                category_metrics["actionable"] += 1
                behavior_metrics["actionable"] += 1
                if supported:
                    metrics["supported_actionable"] += 1
                    category_metrics["supported_actionable"] += 1
                    behavior_metrics["supported_actionable"] += 1
            if not supported:
                metrics["unsupported"] += 1
                category_metrics["unsupported"] += 1
                behavior_metrics["unsupported"] += 1

    rendered_arms: dict[str, dict[str, Any]] = {}
    for arm, metrics in sorted(metrics_by_arm.items()):
        task_count = len(metrics["task_ids"])
        rendered_categories = {
            category: {
                "label_count": len(values["labels"]),
                "matched_labels": len(values["matched_labels"]),
                "recall": _ratio(
                    len(values["matched_labels"]), len(values["labels"])
                ),
                "findings": values["findings"],
                "supported_precision": _ratio(
                    values["supported_actionable"], values["actionable"]
                ),
                "unsupported_findings": values["unsupported"],
            }
            for category, values in sorted(metrics["categories"].items())
        }
        rendered_behavior = {
            behavior: {
                "findings": values["findings"],
                "actionable_findings": values["actionable"],
                "supported_precision": _ratio(
                    values["supported_actionable"], values["actionable"]
                ),
                "unsupported_findings": values["unsupported"],
                "matched_labels": len(values["matched_labels"]),
            }
            for behavior, values in sorted(metrics["behavior"].items())
        }
        rendered_arms[arm] = {
            "task_count": task_count,
            "label_count": len(metrics["labels"]),
            "matched_labels": len(metrics["matched_labels"]),
            "recall": _ratio(
                len(metrics["matched_labels"]), len(metrics["labels"])
            ),
            "actionable_findings": metrics["actionable"],
            "supported_precision": _ratio(
                metrics["supported_actionable"], metrics["actionable"]
            ),
            "unsupported_findings": metrics["unsupported"],
            "unsupported_findings_per_change": _mean(
                metrics["unsupported"], task_count
            ),
            "actionable_findings_per_change": _mean(
                metrics["actionable"], task_count
            ),
            "average_context_bytes": _mean(metrics["context_bytes"], task_count),
            "categories": rendered_categories,
            "behavior": rendered_behavior,
        }
    contaminated = any(bool(task.get("contaminated")) for task in tasks)
    return {
        "schema_version": 1,
        "contaminated": contaminated,
        "interpretation": (
            "diagnostic_only_full_corpus_knowledge"
            if contaminated
            else "chronological_target_excluded"
        ),
        "arms": rendered_arms,
    }


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as exc:
        raise ReplayScoreError(f"cannot read {path}: {exc}") from exc
    for line_number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ReplayScoreError(
                f"{path} line {line_number} is malformed: {exc}"
            ) from exc
        if not isinstance(item, dict):
            raise ReplayScoreError(f"{path} line {line_number} is not an object")
        records.append(item)
    return records


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Score adjudicated review replay runs")
    parser.add_argument("--tasks", type=Path, required=True)
    parser.add_argument("--runs", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        report = score_replay(_read_jsonl(args.tasks), _read_jsonl(args.runs))
    except ReplayScoreError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    rendered = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(rendered, end="")
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
