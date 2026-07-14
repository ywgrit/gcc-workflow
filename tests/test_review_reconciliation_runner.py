from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from tests.test_review_reconciliation import draft_card


ROOT = Path(__file__).resolve().parents[1]


class ReviewReconciliationRunnerTests(unittest.TestCase):
    MODEL = "gpt-5.6-sol"
    EFFORT = "max"

    @staticmethod
    def _inputs(root: Path) -> dict[str, Path]:
        from scripts.review_reconciliation import prepare_relation_runtime

        first = draft_card(
            "DRAFT-CARD:CAND-0000000000000001:1",
            title="Reuse existing loop edge queries",
            category="performance_cost",
            statement="Hoist invariant loop edge queries outside repeated traversal.",
            taste="cost_visibility",
            keyword="loop_latch_edge",
            intent_id="hgcc:1:root-a",
        )
        second = draft_card(
            "DRAFT-CARD:CAND-0000000000000002:1",
            title="Avoid repeated loop edge lookup",
            category="performance_cost",
            statement="Compute invariant loop latch and preheader edges once.",
            taste="cost_visibility",
            keyword="loop_latch_edge",
            intent_id="hgcc:2:root-b",
        )
        batches = root / "batches"
        prepare_relation_runtime(
            [first, second],
            batches,
            max_neighbors=1,
            minimum_score=0.35,
            max_cards=2,
            max_pairs=1,
        )
        return {
            "batches": batches,
            "ledger": root / "relations.jsonl",
            "manifest": root / "relation-curation-manifest.json",
            "runtime": root / "runtime",
            "log": root / "fake-codex.jsonl",
        }

    @staticmethod
    def _fake_codex(root: Path, log: Path, *, omit: bool = False) -> Path:
        script = root / ("fake-codex-omit" if omit else "fake-codex")
        body = f'''#!/usr/bin/env python3
import json
import pathlib
import sys

argv = sys.argv[1:]
prompt = sys.stdin.read()
cwd = pathlib.Path.cwd()
batch = json.loads((cwd / "batch.json").read_text(encoding="utf-8"))
relations = [] if {omit!r} else [{{
    "left_id": pair["left_id"],
    "right_id": pair["right_id"],
    "relation": "semantic_duplicate",
    "rationale": "Both cards protect the same loop-invariant query boundary.",
}} for pair in batch["pairs"]]
output = pathlib.Path(argv[argv.index("--output-last-message") + 1])
output.write_text(json.dumps({{"relations": relations}}, sort_keys=True), encoding="utf-8")
with pathlib.Path({str(log)!r}).open("a", encoding="utf-8") as stream:
    stream.write(json.dumps({{
        "argv": argv,
        "cwd": str(cwd),
        "files": sorted(path.name for path in cwd.iterdir()),
        "prompt": prompt,
    }}, sort_keys=True) + "\\n")
print(json.dumps({{"type": "fake.completed"}}, sort_keys=True))
'''
        script.write_text(body, encoding="utf-8")
        script.chmod(0o700)
        return script

    def test_runner_is_isolated_digest_bound_and_resumable(self) -> None:
        from scripts.run_review_reconciliation_agents import run_relation_curation

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            paths = self._inputs(root)
            codex = self._fake_codex(root, paths["log"])
            arguments = dict(
                batches_dir=paths["batches"],
                rubric=ROOT / "review-knowledge" / "reconciliation-rubric.md",
                schema=ROOT
                / "review-knowledge"
                / "schemas"
                / "relation-batch.schema.json",
                relations_ledger=paths["ledger"],
                manifest=paths["manifest"],
                runtime_dir=paths["runtime"],
                codex=codex,
                model=self.MODEL,
                effort=self.EFFORT,
                max_attempts=2,
                timeout_seconds=30,
                concurrency=1,
                external_sandbox=False,
            )

            first = run_relation_curation(**arguments)
            before_resume = paths["log"].read_bytes()
            resumed = run_relation_curation(**arguments)

            self.assertEqual({"accepted": 1, "failed": 0, "skipped": 0}, first)
            self.assertEqual({"accepted": 0, "failed": 0, "skipped": 1}, resumed)
            self.assertEqual(before_resume, paths["log"].read_bytes())
            records = paths["ledger"].read_text(encoding="utf-8").splitlines()
            self.assertEqual(1, len(records))
            invocation = json.loads(paths["log"].read_text(encoding="utf-8"))
            self.assertEqual(
                ["batch.json", "reconciliation-rubric.md"], invocation["files"]
            )
            self.assertIn("semantic_duplicate", invocation["prompt"])
            self.assertIn("--ephemeral", invocation["argv"])
            self.assertIn("--ignore-user-config", invocation["argv"])
            self.assertEqual(
                self.MODEL,
                invocation["argv"][invocation["argv"].index("--model") + 1],
            )
            self.assertIn('model_reasoning_effort="max"', invocation["argv"])
            manifest = json.loads(paths["manifest"].read_text(encoding="utf-8"))
            self.assertEqual("experience_relation_curation_run", manifest["kind"])
            self.assertRegex(manifest["runner_digest"], r"^[0-9a-f]{64}$")
            self.assertRegex(manifest["builder_digest"], r"^[0-9a-f]{64}$")

    def test_invalid_pair_coverage_retries_without_partial_import(self) -> None:
        from scripts.run_review_reconciliation_agents import run_relation_curation

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            paths = self._inputs(root)
            codex = self._fake_codex(root, paths["log"], omit=True)

            summary = run_relation_curation(
                batches_dir=paths["batches"],
                rubric=ROOT / "review-knowledge" / "reconciliation-rubric.md",
                schema=ROOT
                / "review-knowledge"
                / "schemas"
                / "relation-batch.schema.json",
                relations_ledger=paths["ledger"],
                manifest=paths["manifest"],
                runtime_dir=paths["runtime"],
                codex=codex,
                model=self.MODEL,
                effort=self.EFFORT,
                max_attempts=2,
                timeout_seconds=30,
                concurrency=1,
                external_sandbox=False,
            )

            self.assertEqual({"accepted": 0, "failed": 1, "skipped": 0}, summary)
            self.assertFalse(paths["ledger"].exists())
            self.assertEqual(2, len(paths["log"].read_text(encoding="utf-8").splitlines()))
            manifest = json.loads(paths["manifest"].read_text(encoding="utf-8"))
            self.assertEqual("failed", manifest["batches"][0]["status"])
            self.assertIn("coverage", manifest["batches"][0]["tool_failure"])


if __name__ == "__main__":
    unittest.main()
