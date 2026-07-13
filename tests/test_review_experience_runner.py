from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.test_review_knowledge import active_experience, mapped_intent


ROOT = Path(__file__).resolve().parents[1]


class ExperienceRunnerTests(unittest.TestCase):
    MODEL = "gpt-5.6-sol"
    EFFORT = "max"

    @staticmethod
    def _evidence(candidates: dict[str, object]) -> dict[str, object]:
        from scripts.build_review_knowledge import _digest_value

        evidence: dict[str, object] = {
            "schema_version": 1,
            "cutoff": "2026-05-01T00:00:00Z",
            "verified_on": "2026-05-01",
            "candidate_set_digest": candidates["candidate_set_digest"],
            "upstream_gcc": {
                "remote": "https://github.com/gcc-mirror/gcc.git",
                "commit": "a" * 40,
                "commit_timestamp": "2026-04-30T00:00:00Z",
                "tree": "b" * 40,
            },
            "gccwiki": {
                "root": "gccwiki",
                "page_count": 1,
                "snapshot_digest": "c" * 64,
            },
            "candidate_evidence": [
                {
                    "candidate_id": cluster["candidate_id"],
                    "current_source": [
                        {
                            "evidence_id": "upstream-gcc:frozen:ssa",
                            "kind": "fixture",
                        }
                    ],
                    "authoritative_sources": [
                        {
                            "evidence_id": "gccwiki:component-ssa",
                            "kind": "fixture",
                        }
                    ],
                    "limitations": [],
                }
                for cluster in candidates["clusters"]
            ],
        }
        evidence["evidence_digest"] = _digest_value(evidence)
        return evidence

    @classmethod
    def _inputs(cls, root: Path) -> dict[str, Path]:
        from scripts.build_review_knowledge import (
            _write_experience_runtime_batches,
            build_experience_candidates,
            prepare_experience_batches,
        )

        intent = mapped_intent(
            "hgcc:1201:ssa-runner-root",
            ["DRAFT:hgcc:1201:ssa-runner-root:1"],
            change_number=1201,
            root_id="ssa-runner-root",
        )
        intent["concern"] = (
            "SSA_NAME_DEF_STMT is downcast without proving the GIMPLE shape."
        )
        intent["reviewer_intent"] = "Require an explicit SSA definition invariant."
        intent["desired_quality"] = "Verified IR preconditions before downcasts."
        intent["applicability"] = "GIMPLE SSA definition inspection."
        candidates = build_experience_candidates([intent])
        evidence = cls._evidence(candidates)
        batches = prepare_experience_batches([intent], candidates)
        batches_dir = root / "batches"
        _write_experience_runtime_batches(
            batches_dir,
            batches,
            evidence,
            [intent],
            candidates,
        )
        return {
            "batches": batches_dir,
            "ledger": root / "draft-experiences.jsonl",
            "manifest": root / "experience-curation-manifest.json",
            "runtime": root / "runtime",
            "log": root / "fake-codex.jsonl",
        }

    @staticmethod
    def _fake_codex(root: Path, log: Path, *, fabricated: bool = False) -> Path:
        script = root / ("fake-codex-fabricated" if fabricated else "fake-codex")
        current_source = (
            "upstream-gcc:invented"
            if fabricated
            else "upstream-gcc:frozen:ssa"
        )
        body = f'''#!/usr/bin/env python3
import json
import pathlib
import sys

argv = sys.argv[1:]
prompt = sys.stdin.read()
cwd = pathlib.Path.cwd()
batch = json.loads((cwd / "batch.json").read_text(encoding="utf-8"))
evidence = json.loads((cwd / "verification.json").read_text(encoding="utf-8"))
candidate = batch["candidates"][0]
card = {{
    "id": f"DRAFT-CARD:{{candidate['candidate_id']}}:1",
    "title": "Validate the form of SSA definitions",
    "category": "correctness_legality",
    "kind": "case_lesson",
    "reviewer_intent": "Prevent unproved IR downcasts.",
    "desired_quality": "Explicit and verified SSA definition preconditions.",
    "statement": "Prove an SSA definition shape before downcasting it.",
    "rationale": "SSA definitions have multiple valid GIMPLE forms.",
    "applicability": {{
        "paths": ["gcc/**/*.cc"],
        "languages": ["c++"],
        "ir": ["gimple", "ssa"],
        "keywords": ["SSA_NAME_DEF_STMT"],
        "change_kinds": ["implementation"],
    }},
    "checks": ["Inspect each defining statement kind before a cast."],
    "counterexamples": ["A caller-proven invariant can make a duplicate check unnecessary."],
    "generality": "case_specific",
    "scope": "GIMPLE SSA code matching the evidenced downcast shape",
    "confidence": "limited",
    "enforcement": "must_check",
    "status": "draft",
    "taste_dimensions": ["explicit_invariants"],
    "examples": {{
        "positive": ["Validate before downcasting."],
        "negative_near_miss": ["Do not repeat a proven caller check."],
    }},
    "source_intents": candidate["intent_ids"],
    "related_ids": [],
    "verification": {{
        "current_source": ["{current_source}"],
        "authoritative_sources": ["gccwiki:component-ssa"],
        "last_verified": "2026-05-01",
    }},
    "conflicts": [],
}}
output = pathlib.Path(argv[argv.index("--output-last-message") + 1])
output.write_text(json.dumps({{"experiences": [card]}}, sort_keys=True), encoding="utf-8")
with pathlib.Path({str(log)!r}).open("a", encoding="utf-8") as stream:
    stream.write(json.dumps({{
        "argv": argv,
        "cwd": str(cwd),
        "files": sorted(path.name for path in cwd.iterdir()),
        "prompt": prompt,
        "evidence_digest": evidence["evidence_digest"],
    }}, sort_keys=True) + "\\n")
print(json.dumps({{"type": "fake.completed"}}, sort_keys=True))
'''
        script.write_text(body, encoding="utf-8")
        script.chmod(0o700)
        return script

    def test_runner_uses_frozen_model_isolation_evidence_and_resumes(self) -> None:
        from scripts.run_review_experience_agents import run_experience_curation

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = self._inputs(root)
            codex = self._fake_codex(root, paths["log"])
            arguments = dict(
                batches_dir=paths["batches"],
                rubric=ROOT / "review-knowledge" / "experience-rubric.md",
                schema=ROOT / "review-knowledge" / "schemas" / "experience-batch.schema.json",
                draft_ledger=paths["ledger"],
                manifest=paths["manifest"],
                runtime_dir=paths["runtime"],
                codex=codex,
                model=self.MODEL,
                effort=self.EFFORT,
                max_attempts=2,
                concurrency=1,
                external_sandbox=False,
            )

            first = run_experience_curation(**arguments)
            before_resume = paths["log"].read_bytes()
            resumed = run_experience_curation(**arguments)

            self.assertEqual({"accepted": 1, "failed": 0, "skipped": 0}, first)
            self.assertEqual({"accepted": 0, "failed": 0, "skipped": 1}, resumed)
            self.assertEqual(before_resume, paths["log"].read_bytes())
            records = paths["ledger"].read_text(encoding="utf-8").splitlines()
            self.assertEqual(1, len(records))
            invocation = json.loads(paths["log"].read_text(encoding="utf-8"))
            self.assertEqual(
                ["batch.json", "curation-rubric.md", "verification.json"],
                invocation["files"],
            )
            self.assertIn("verification.json", invocation["prompt"])
            self.assertIn("candidate_only", invocation["prompt"])
            self.assertIn("--ephemeral", invocation["argv"])
            self.assertIn("--ignore-user-config", invocation["argv"])
            self.assertEqual(
                self.MODEL,
                invocation["argv"][invocation["argv"].index("--model") + 1],
            )
            self.assertIn('model_reasoning_effort="max"', invocation["argv"])
            manifest = json.loads(paths["manifest"].read_text(encoding="utf-8"))
            self.assertEqual("experience_curation", manifest["kind"])
            self.assertRegex(manifest["runner_digest"], r"^[0-9a-f]{64}$")
            self.assertRegex(manifest["builder_digest"], r"^[0-9a-f]{64}$")
            self.assertRegex(manifest["validator_digest"], r"^[0-9a-f]{64}$")

    def test_fabricated_verification_retries_without_partial_import(self) -> None:
        from scripts.run_review_experience_agents import run_experience_curation

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = self._inputs(root)
            codex = self._fake_codex(root, paths["log"], fabricated=True)

            summary = run_experience_curation(
                batches_dir=paths["batches"],
                rubric=ROOT / "review-knowledge" / "experience-rubric.md",
                schema=ROOT / "review-knowledge" / "schemas" / "experience-batch.schema.json",
                draft_ledger=paths["ledger"],
                manifest=paths["manifest"],
                runtime_dir=paths["runtime"],
                codex=codex,
                model=self.MODEL,
                effort=self.EFFORT,
                max_attempts=2,
                concurrency=1,
                external_sandbox=False,
            )

            self.assertEqual({"accepted": 0, "failed": 1, "skipped": 0}, summary)
            self.assertFalse(paths["ledger"].exists())
            self.assertEqual(2, len(paths["log"].read_text(encoding="utf-8").splitlines()))
            manifest = json.loads(paths["manifest"].read_text(encoding="utf-8"))
            self.assertEqual("failed", manifest["batches"][0]["status"])
            self.assertIn(
                "verification evidence",
                manifest["batches"][0]["tool_failure"],
            )

    def test_read_command_policy_allows_queries_but_blocks_file_escape(self) -> None:
        from scripts.run_review_experience_agents import (
            _is_allowed_experience_read_command,
        )

        allowed = (
            "/usr/bin/zsh -lc \"sed -n '/strength/p' curation-rubric.md\"",
            "/usr/bin/zsh -lc \"sed -n '1,240p' batch.json\"",
            (
                "/usr/bin/zsh -lc \"jq --arg id 'CAND-1234' "
                "'.candidates[] | select(.candidate_id == $id)' batch.json\""
            ),
            "/usr/bin/zsh -lc \"jq '.candidate_evidence' verification.json\"",
        )
        blocked = (
            "/usr/bin/zsh -lc \"sed -n 'r /etc/passwd' batch.json\"",
            "/usr/bin/zsh -lc \"sed -n '1,20w /tmp/leak' batch.json\"",
            "/usr/bin/zsh -lc \"sed -i 's/a/b/' batch.json\"",
            (
                "/usr/bin/zsh -lc \"jq --rawfile secret /etc/passwd '.' "
                "batch.json\""
            ),
            "/usr/bin/zsh -lc \"jq -f /etc/passwd batch.json\"",
            "/usr/bin/zsh -lc \"jq 'include \\\"secrets\\\"; .' batch.json\"",
            "/usr/bin/zsh -lc \"jq '.' batch.json /etc/passwd\"",
            "/usr/bin/zsh -lc \"cat batch.json\"",
        )

        for command in allowed:
            with self.subTest(command=command):
                self.assertTrue(_is_allowed_experience_read_command(command))
        for command in blocked:
            with self.subTest(command=command):
                self.assertFalse(_is_allowed_experience_read_command(command))

    def test_resume_rejects_changed_imported_validation_code(self) -> None:
        import scripts.build_review_knowledge as builder
        import scripts.run_review_experience_agents as runner

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = self._inputs(root)
            codex = self._fake_codex(root, paths["log"])
            arguments = dict(
                batches_dir=paths["batches"],
                rubric=ROOT / "review-knowledge" / "experience-rubric.md",
                schema=ROOT / "review-knowledge" / "schemas" / "experience-batch.schema.json",
                draft_ledger=paths["ledger"],
                manifest=paths["manifest"],
                runtime_dir=paths["runtime"],
                codex=codex,
                model=self.MODEL,
                effort=self.EFFORT,
                max_attempts=2,
                concurrency=1,
                external_sandbox=False,
            )
            runner.run_experience_curation(**arguments)
            real_digest = runner._digest_file
            builder_path = Path(builder.__file__).resolve()

            def changed_builder_digest(path: Path) -> str:
                if Path(path).resolve() == builder_path:
                    return "f" * 64
                return real_digest(path)

            with mock.patch.object(
                runner, "_digest_file", side_effect=changed_builder_digest
            ):
                with self.assertRaisesRegex(
                    runner.ExperienceRunnerError, "frozen field 'builder_digest'"
                ):
                    runner.run_experience_curation(**arguments)


if __name__ == "__main__":
    unittest.main()
