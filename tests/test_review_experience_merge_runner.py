from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from tests.test_review_reconciliation import draft_card


ROOT = Path(__file__).resolve().parents[1]


class ReviewExperienceMergeRunnerTests(unittest.TestCase):
    MODEL = "gpt-5.6-sol"
    EFFORT = "max"

    @staticmethod
    def _inputs(root: Path) -> dict[str, Path]:
        from scripts.review_reconciliation import (
            build_canonical_groups,
            prepare_merge_runtime,
        )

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
        relation = {
            "left_id": first["id"],
            "right_id": second["id"],
            "relation": "semantic_duplicate",
            "rationale": "Both protect the same loop-invariant query boundary.",
        }
        groups = build_canonical_groups([first, second], [relation])
        batches = root / "batches"
        prepare_merge_runtime(
            [first, second],
            groups,
            [relation],
            batches,
            max_groups=1,
            max_cards=2,
        )
        return {
            "batches": batches,
            "ledger": root / "merged-experiences.jsonl",
            "manifest": root / "merge-curation-manifest.json",
            "runtime": root / "runtime",
            "log": root / "fake-codex.jsonl",
        }

    @staticmethod
    def _fake_codex(root: Path, log: Path, *, invented: bool = False) -> Path:
        script = root / ("fake-codex-invented" if invented else "fake-codex")
        body = f'''#!/usr/bin/env python3
import json
import pathlib
import sys

argv = sys.argv[1:]
prompt = sys.stdin.read()
cwd = pathlib.Path.cwd()
batch = json.loads((cwd / "batch.json").read_text(encoding="utf-8"))
experiences = []
for group in batch["groups"]:
    drafts = group["draft_cards"]
    card = dict(drafts[0])
    card["id"] = group["canonical_id"]
    card["status"] = "active"
    card["source_intents"] = sorted({{item for draft in drafts for item in draft["source_intents"]}})
    card["related_ids"] = []
    card["conflicts"] = []
    card["verification"] = {{
        "current_source": (["source:invented"] if {invented!r} else sorted({{item for draft in drafts for item in draft["verification"]["current_source"]}})),
        "authoritative_sources": sorted({{item for draft in drafts for item in draft["verification"]["authoritative_sources"]}}),
        "last_verified": drafts[0]["verification"]["last_verified"],
    }}
    experiences.append(card)
output = pathlib.Path(argv[argv.index("--output-last-message") + 1])
output.write_text(json.dumps({{"experiences": experiences}}, sort_keys=True), encoding="utf-8")
with pathlib.Path({str(log)!r}).open("a", encoding="utf-8") as stream:
    stream.write(json.dumps({{
        "argv": argv,
        "files": sorted(path.name for path in cwd.iterdir()),
        "prompt": prompt,
    }}, sort_keys=True) + "\\n")
print(json.dumps({{"type": "fake.completed"}}, sort_keys=True))
'''
        script.write_text(body, encoding="utf-8")
        script.chmod(0o700)
        return script

    def test_runner_validates_imports_and_resumes(self) -> None:
        from scripts.run_review_experience_merge_agents import run_merge_curation

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            paths = self._inputs(root)
            codex = self._fake_codex(root, paths["log"])
            arguments = dict(
                batches_dir=paths["batches"],
                merge_rubric=ROOT / "review-knowledge" / "merge-rubric.md",
                experience_rubric=ROOT / "review-knowledge" / "experience-rubric.md",
                schema=ROOT
                / "review-knowledge"
                / "schemas"
                / "experience-batch.schema.json",
                merged_ledger=paths["ledger"],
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

            first = run_merge_curation(**arguments)
            before_resume = paths["log"].read_bytes()
            resumed = run_merge_curation(**arguments)

            self.assertEqual({"accepted": 1, "failed": 0, "skipped": 0}, first)
            self.assertEqual({"accepted": 0, "failed": 0, "skipped": 1}, resumed)
            self.assertEqual(before_resume, paths["log"].read_bytes())
            self.assertEqual(1, len(paths["ledger"].read_text().splitlines()))
            invocation = json.loads(paths["log"].read_text(encoding="utf-8"))
            self.assertEqual(
                ["batch.json", "experience-rubric.md", "merge-rubric.md"],
                invocation["files"],
            )
            self.assertIn("lossless", invocation["prompt"])
            self.assertEqual(
                self.MODEL,
                invocation["argv"][invocation["argv"].index("--model") + 1],
            )
            self.assertIn('model_reasoning_effort="max"', invocation["argv"])

    def test_invented_verification_retries_without_import(self) -> None:
        from scripts.run_review_experience_merge_agents import run_merge_curation

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            paths = self._inputs(root)
            codex = self._fake_codex(root, paths["log"], invented=True)

            summary = run_merge_curation(
                batches_dir=paths["batches"],
                merge_rubric=ROOT / "review-knowledge" / "merge-rubric.md",
                experience_rubric=ROOT / "review-knowledge" / "experience-rubric.md",
                schema=ROOT
                / "review-knowledge"
                / "schemas"
                / "experience-batch.schema.json",
                merged_ledger=paths["ledger"],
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
            self.assertEqual(2, len(paths["log"].read_text().splitlines()))


if __name__ == "__main__":
    unittest.main()
