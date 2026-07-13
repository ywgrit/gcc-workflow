from __future__ import annotations

import json
import unittest


def source(
    change: int,
    root: str,
    updated: str,
    *,
    last_updated: str | None = None,
    category: str = "correctness_legality",
) -> dict[str, object]:
    source_id = f"hgcc:{change}:{root}"
    return {
        "schema_version": 1,
        "source_id": source_id,
        "source_digest": f"{change:064x}",
        "project": "hgcc",
        "change_number": change,
        "root_id": root,
        "file": "gcc/example.cc",
        "line": change,
        "updated": updated,
        "last_updated": last_updated or updated,
        "outcome": "accepted_acknowledged",
        "categories": [category],
        "comments": [{"message": f"PRIVATE COMMENT {change}"}],
    }


class HistoricalReplayTests(unittest.TestCase):
    def test_tasks_are_chronological_change_exclusive_and_text_free(self) -> None:
        from scripts.build_review_replay import (
            build_replay_tasks,
            resolve_replay_history,
        )

        sources = [
            source(10, "root-10", "2026-01-01 00:00:00.000000000"),
            source(
                11,
                "root-11",
                "2026-02-01 00:00:00.000000000",
                last_updated="2026-02-03 00:00:00.000000000",
                category="style_consistency",
            ),
            source(12, "root-12", "2026-03-01 00:00:00.000000000"),
        ]

        first = build_replay_tasks(sources, holdout_fraction=1 / 3)
        second = build_replay_tasks(list(reversed(sources)), holdout_fraction=1 / 3)

        self.assertEqual(first, second)
        task = next(item for item in first if item["change_number"] == 11)
        self.assertEqual(
            ["control", "structured_only", "raw_only", "hybrid"],
            [arm["name"] for arm in task["arms"]],
        )
        self.assertEqual(1, task["history_snapshot"]["source_count"])
        self.assertNotIn("source_refs", task["history_snapshot"])
        self.assertEqual(
            ["hgcc:10:root-10"],
            [
                item["source_id"]
                for item in resolve_replay_history(task, sources)
            ],
        )
        self.assertEqual(
            "2026-02-01 00:00:00.000000000",
            task["history_snapshot"]["cutoff_exclusive"],
        )
        self.assertTrue(task["history_snapshot"]["target_change_excluded"])
        self.assertFalse(task["contaminated"])
        rendered = json.dumps(first, sort_keys=True)
        self.assertNotIn("PRIVATE COMMENT", rendered)
        self.assertNotIn("comments", rendered)
        self.assertRegex(task["labels"][0]["label_id"], r"^LABEL-[0-9A-F]{16}$")
        self.assertEqual("holdout", first[-1]["split"])

    def test_full_corpus_diagnostic_is_explicitly_contaminated(self) -> None:
        from scripts.build_review_replay import build_replay_tasks

        tasks = build_replay_tasks(
            [
                source(10, "root-10", "2026-01-01 00:00:00.000000000"),
                source(11, "root-11", "2026-02-01 00:00:00.000000000"),
            ],
            holdout_fraction=0.5,
            knowledge_mode="full_corpus_diagnostic",
        )

        self.assertTrue(all(task["contaminated"] for task in tasks))
        self.assertTrue(
            all("full corpus" in task["contamination_reason"] for task in tasks)
        )

    def test_scoring_reports_recall_precision_actionability_and_context(self) -> None:
        from scripts.build_review_replay import build_replay_tasks
        from scripts.score_review_replay import score_replay

        tasks = build_replay_tasks(
            [
                source(10, "root-10", "2026-01-01 00:00:00.000000000"),
                source(
                    11,
                    "root-11",
                    "2026-02-01 00:00:00.000000000",
                    category="style_consistency",
                ),
            ],
            holdout_fraction=0.5,
        )
        task = tasks[1]
        label = task["labels"][0]["label_id"]
        runs = [
            {
                "task_id": task["task_id"],
                "arm": "hybrid",
                "context_bytes": 1200,
                "findings": [
                    {
                        "finding_id": "F-1",
                        "category": "style_consistency",
                        "behavior": "style",
                        "actionable": True,
                        "supported": True,
                        "matched_label_id": label,
                    },
                    {
                        "finding_id": "F-2",
                        "category": "correctness_legality",
                        "behavior": "behavioral",
                        "actionable": True,
                        "supported": False,
                        "matched_label_id": None,
                    },
                    {
                        "finding_id": "F-3",
                        "category": "maintainability_clarity",
                        "behavior": "behavioral",
                        "actionable": False,
                        "supported": True,
                        "matched_label_id": None,
                    },
                ],
            }
        ]

        report = score_replay(tasks, runs)
        hybrid = report["arms"]["hybrid"]
        self.assertEqual(1.0, hybrid["recall"])
        self.assertEqual(0.5, hybrid["supported_precision"])
        self.assertEqual(1.0, hybrid["unsupported_findings_per_change"])
        self.assertEqual(2.0, hybrid["actionable_findings_per_change"])
        self.assertEqual(1200.0, hybrid["average_context_bytes"])
        self.assertEqual(
            1.0, hybrid["categories"]["style_consistency"]["recall"]
        )
        self.assertEqual(1, hybrid["behavior"]["style"]["matched_labels"])
        self.assertEqual(0, hybrid["behavior"]["behavioral"]["matched_labels"])

    def test_scoring_rejects_unknown_or_multiply_matched_labels(self) -> None:
        from scripts.build_review_replay import build_replay_tasks
        from scripts.score_review_replay import ReplayScoreError, score_replay

        tasks = build_replay_tasks(
            [
                source(10, "root-10", "2026-01-01 00:00:00.000000000"),
                source(11, "root-11", "2026-02-01 00:00:00.000000000"),
            ],
            holdout_fraction=0.5,
        )
        task = tasks[1]
        label = task["labels"][0]["label_id"]

        def run(matches: list[str]) -> list[dict[str, object]]:
            return [
                {
                    "task_id": task["task_id"],
                    "arm": "hybrid",
                    "context_bytes": 1,
                    "findings": [
                        {
                            "finding_id": f"F-{index}",
                            "category": "correctness_legality",
                            "behavior": "behavioral",
                            "actionable": True,
                            "supported": True,
                            "matched_label_id": match,
                        }
                        for index, match in enumerate(matches, 1)
                    ],
                }
            ]

        with self.assertRaisesRegex(ReplayScoreError, "unknown label"):
            score_replay(tasks, run(["LABEL-0000000000000000"]))
        with self.assertRaisesRegex(ReplayScoreError, "matched more than once"):
            score_replay(tasks, run([label, label]))


if __name__ == "__main__":
    unittest.main()
