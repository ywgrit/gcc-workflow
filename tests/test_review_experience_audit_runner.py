from __future__ import annotations

import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]


class ReviewExperienceAuditRunnerTests(unittest.TestCase):
    MODEL = "gpt-5.6-sol"
    EFFORT = "max"

    @staticmethod
    def _inputs(root: Path) -> dict[str, Path]:
        from scripts.review_experience_audit import (
            _digest,
            _json_bytes,
            _manifest_digest,
        )

        batches = root / "batches"
        batches.mkdir()
        target = {
            "target_id": "experience:HG-EXP-ONE",
            "target_kind": "experience",
            "record_id": "HG-EXP-ONE",
            "reasons": ["seeded_stratified_sample"],
            "stratum": "hgcc|correctness|case_lesson|case_specific",
            "experience": {"id": "HG-EXP-ONE", "statement": "Check an invariant."},
            "source_intents": [{"intent_id": "hgcc:1:root"}],
            "contexts": [{"sources": [{"comments": [{"message": "check it"}]}]}],
            "lineage": {"draft_card_ids": ["DRAFT-CARD:CAND-ONE:1"]},
            "verification_evidence": [],
        }
        batch = {
            "schema_version": 1,
            "batch_id": "audit-0001-fixture",
            "session_id": "session-a",
            "selection_digest": "a" * 64,
            "targets": [target],
        }
        batch_path = batches / "audit-0001-fixture.json"
        content = _json_bytes(batch)
        batch_path.write_bytes(content)
        entries = [
            {
                "batch_id": batch["batch_id"],
                "path": batch_path.name,
                "digest": __import__("hashlib").sha256(content).hexdigest(),
                "target_count": 1,
                "target_ids_digest": _digest([target["target_id"]]),
            }
        ]
        manifest = {
            "schema_version": 1,
            "kind": "review_experience_audit",
            "session_id": "session-a",
            "session_seed": "seed-a",
            "selection_digest": "a" * 64,
            "intent_digest": "b" * 64,
            "experience_digest": "c" * 64,
            "group_digest": "d" * 64,
            "draft_card_digest": "e" * 64,
            "verification_evidence_digest": "f" * 64,
            "source_evidence_digest": "1" * 64,
            "target_count": 1,
            "max_targets_per_batch": 1,
            "batch_count": 1,
            "batches": entries,
            "batch_set_digest": _digest(entries),
        }
        manifest["manifest_digest"] = _manifest_digest(manifest)
        (batches / "manifest.json").write_bytes(_json_bytes(manifest))
        return {
            "batches": batches,
            "ledger": root / "audit.jsonl",
            "manifest": root / "audit-run-manifest.json",
            "runtime": root / "runtime",
            "log": root / "fake-codex.jsonl",
        }

    @staticmethod
    def _fake_codex(root: Path, log: Path, *, fabricated: bool = False) -> Path:
        script = root / ("fake-codex-fabricated" if fabricated else "fake-codex")
        body = f'''#!/usr/bin/env python3
import json
import pathlib
import sys

argv = sys.argv[1:]
prompt = sys.stdin.read()
cwd = pathlib.Path.cwd()
batch = json.loads((cwd / "batch.json").read_text(encoding="utf-8"))
audits = []
for target in batch["targets"]:
    audits.append({{
        "target_id": target["target_id"],
        "source_agreement": "pass",
        "intent_quality": "pass",
        "scope_quality": "pass",
        "fabricated_evidence": (["invented evidence"] if {fabricated!r} else []),
        "disposition": "accept",
        "issues": [],
        "rationale": "The source supports the bounded judgment.",
    }})
output = pathlib.Path(argv[argv.index("--output-last-message") + 1])
output.write_text(json.dumps({{"audits": audits}}, sort_keys=True), encoding="utf-8")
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

    def test_runner_is_isolated_and_resumable(self) -> None:
        from scripts.run_review_experience_audit_agents import run_audit_curation

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            paths = self._inputs(root)
            codex = self._fake_codex(root, paths["log"])
            arguments = dict(
                batches_dir=paths["batches"],
                rubric=ROOT / "review-knowledge" / "audit-rubric.md",
                schema=ROOT
                / "review-knowledge"
                / "schemas"
                / "audit-batch.schema.json",
                audit_ledger=paths["ledger"],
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

            first = run_audit_curation(**arguments)
            before_resume = paths["log"].read_bytes()
            resumed = run_audit_curation(**arguments)

            self.assertEqual({"accepted": 1, "failed": 0, "skipped": 0}, first)
            self.assertEqual({"accepted": 0, "failed": 0, "skipped": 1}, resumed)
            self.assertEqual(before_resume, paths["log"].read_bytes())
            invocation = json.loads(paths["log"].read_text(encoding="utf-8"))
            self.assertEqual(["audit-rubric.md", "batch.json"], invocation["files"])
            self.assertIn("independent", invocation["prompt"])
            self.assertEqual(
                self.MODEL,
                invocation["argv"][invocation["argv"].index("--model") + 1],
            )
            self.assertIn('model_reasoning_effort="max"', invocation["argv"])
            manifest = json.loads(paths["manifest"].read_text(encoding="utf-8"))
            self.assertEqual(
                hashlib.sha256(paths["ledger"].read_bytes()).hexdigest(),
                manifest["audit_ledger_digest"],
            )
            self.assertEqual(2, manifest["max_attempts"])
            self.assertEqual(30, manifest["timeout_seconds"])

            changed = dict(arguments)
            changed["timeout_seconds"] = 31
            with self.assertRaisesRegex(Exception, "frozen field"):
                run_audit_curation(**changed)

    def test_invalid_acceptance_retries_without_partial_import(self) -> None:
        from scripts.run_review_experience_audit_agents import run_audit_curation

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            paths = self._inputs(root)
            codex = self._fake_codex(root, paths["log"], fabricated=True)

            summary = run_audit_curation(
                batches_dir=paths["batches"],
                rubric=ROOT / "review-knowledge" / "audit-rubric.md",
                schema=ROOT
                / "review-knowledge"
                / "schemas"
                / "audit-batch.schema.json",
                audit_ledger=paths["ledger"],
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

    def test_malformed_successful_output_retries_without_aborting_session(self) -> None:
        from scripts.run_review_experience_audit_agents import run_audit_curation

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            paths = self._inputs(root)
            codex = root / "fake-codex-empty-output"
            codex.write_text(
                "#!/bin/sh\nprintf '%s\\n' '{\"type\":\"fake.completed\"}'\n",
                encoding="utf-8",
            )
            codex.chmod(0o700)

            summary = run_audit_curation(
                batches_dir=paths["batches"],
                rubric=ROOT / "review-knowledge" / "audit-rubric.md",
                schema=ROOT
                / "review-knowledge"
                / "schemas"
                / "audit-batch.schema.json",
                audit_ledger=paths["ledger"],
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
            state = json.loads(paths["manifest"].read_text(encoding="utf-8"))["batches"][0]
            self.assertEqual(2, state["attempt_count"])
            self.assertEqual("failed", state["status"])
            self.assertEqual(2, len(state["failures"]))
            self.assertTrue(
                all(
                    failure["failure"].startswith("invalid_output:")
                    for failure in state["failures"]
                )
            )
            self.assertFalse(paths["ledger"].exists())

    def test_corrupt_existing_ledger_aborts_instead_of_retrying_model(self) -> None:
        from scripts.run_review_experience_audit_agents import run_audit_curation
        from scripts.run_review_reconciliation_agents import ReconciliationRunnerError

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            paths = self._inputs(root)
            valid_codex = self._fake_codex(root, paths["log"])
            codex = root / "fake-codex-corrupt-ledger"
            codex.write_text(
                "#!/bin/sh\n"
                f"'{valid_codex}' \"$@\"\n"
                "status=$?\n"
                f"printf '%s' '{{bad-json' > '{paths['ledger']}'\n"
                "exit $status\n",
                encoding="utf-8",
            )
            codex.chmod(0o700)

            with self.assertRaises(ReconciliationRunnerError):
                run_audit_curation(
                    batches_dir=paths["batches"],
                    rubric=ROOT / "review-knowledge" / "audit-rubric.md",
                    schema=ROOT
                    / "review-knowledge"
                    / "schemas"
                    / "audit-batch.schema.json",
                    audit_ledger=paths["ledger"],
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

            self.assertEqual(1, len(paths["log"].read_text().splitlines()))

    def test_resume_discards_ledger_records_from_nonaccepted_batches(self) -> None:
        from scripts.review_experience_audit import _manifest_digest
        from scripts.run_review_experience_audit_agents import run_audit_curation

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            paths = self._inputs(root)
            codex = self._fake_codex(root, paths["log"])
            arguments = dict(
                batches_dir=paths["batches"],
                rubric=ROOT / "review-knowledge" / "audit-rubric.md",
                schema=ROOT
                / "review-knowledge"
                / "schemas"
                / "audit-batch.schema.json",
                audit_ledger=paths["ledger"],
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
            self.assertEqual(
                {"accepted": 1, "failed": 0, "skipped": 0},
                run_audit_curation(**arguments),
            )

            stale = json.loads(paths["ledger"].read_text(encoding="utf-8"))
            stale["verdict"]["rationale"] = "A stale interrupted import."
            paths["ledger"].write_text(json.dumps(stale) + "\n", encoding="utf-8")
            manifest = json.loads(paths["manifest"].read_text(encoding="utf-8"))
            state = manifest["batches"][0]
            state.update(
                {
                    "attempt_count": 0,
                    "failures": [],
                    "output_digest": None,
                    "status": "pending",
                    "tool_failure": None,
                }
            )
            manifest["audit_ledger_digest"] = hashlib.sha256(
                paths["ledger"].read_bytes()
            ).hexdigest()
            manifest["manifest_digest"] = _manifest_digest(manifest)
            paths["manifest"].write_text(
                json.dumps(manifest, sort_keys=True, indent=2) + "\n",
                encoding="utf-8",
            )

            summary = run_audit_curation(**arguments)

            self.assertEqual({"accepted": 1, "failed": 0, "skipped": 0}, summary)
            repaired = json.loads(paths["ledger"].read_text(encoding="utf-8"))
            self.assertEqual(
                "The source supports the bounded judgment.",
                repaired["verdict"]["rationale"],
            )

    def test_runner_detects_rubric_change_before_attempt(self) -> None:
        from scripts import run_review_experience_audit_agents as runner

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            paths = self._inputs(root)
            codex = self._fake_codex(root, paths["log"])
            rubric = (ROOT / "review-knowledge" / "audit-rubric.md").resolve()
            schema = (
                ROOT
                / "review-knowledge"
                / "schemas"
                / "audit-batch.schema.json"
            )
            real_digest_file = runner._digest_file
            rubric_reads = 0

            def changing_digest(path: Path) -> str:
                nonlocal rubric_reads
                if Path(path).resolve() == rubric:
                    rubric_reads += 1
                    return "a" * 64 if rubric_reads == 1 else "b" * 64
                return real_digest_file(path)

            with mock.patch.object(runner, "_digest_file", side_effect=changing_digest):
                with self.assertRaisesRegex(
                    runner.AuditRunnerError,
                    "changed before execution",
                ):
                    runner.run_audit_curation(
                        batches_dir=paths["batches"],
                        rubric=rubric,
                        schema=schema,
                        audit_ledger=paths["ledger"],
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

            self.assertFalse(paths["log"].exists())

    def test_runner_detects_codex_binary_change_during_attempt(self) -> None:
        from scripts.run_review_experience_audit_agents import (
            AuditRunnerError,
            run_audit_curation,
        )

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            paths = self._inputs(root)
            delegate = self._fake_codex(root, paths["log"])
            codex = root / "self-modifying-codex"
            codex.write_text(
                "#!/bin/sh\n"
                f"'{delegate}' \"$@\"\n"
                "status=$?\n"
                "printf '%s\\n' '# changed' >> \"$0\"\n"
                "exit $status\n",
                encoding="utf-8",
            )
            codex.chmod(0o700)

            with self.assertRaisesRegex(AuditRunnerError, "changed during execution"):
                run_audit_curation(
                    batches_dir=paths["batches"],
                    rubric=ROOT / "review-knowledge" / "audit-rubric.md",
                    schema=ROOT
                    / "review-knowledge"
                    / "schemas"
                    / "audit-batch.schema.json",
                    audit_ledger=paths["ledger"],
                    manifest=paths["manifest"],
                    runtime_dir=paths["runtime"],
                    codex=codex,
                    model=self.MODEL,
                    effort=self.EFFORT,
                    max_attempts=1,
                    timeout_seconds=30,
                    concurrency=1,
                    external_sandbox=False,
                )

            self.assertFalse(paths["ledger"].exists())

    def test_cli_sanitizes_shared_helper_failures(self) -> None:
        from scripts.build_review_knowledge import ReviewSourceError
        from scripts.run_review_experience_audit_agents import main
        from scripts.run_review_knowledge_agents import CurationRunnerError

        arguments = [
            "--batches-dir",
            "batches",
            "--audit-ledger",
            "audit.jsonl",
            "--manifest",
            "manifest.json",
            "--runtime-dir",
            "runtime",
        ]
        for error in (
            CurationRunnerError("private write failed"),
            ReviewSourceError("digest failed"),
        ):
            with self.subTest(error=type(error).__name__), mock.patch(
                "scripts.run_review_experience_audit_agents.run_audit_curation",
                side_effect=error,
            ), mock.patch("sys.stderr", new_callable=io.StringIO) as stderr:
                status = main(arguments)

            self.assertEqual(1, status)
            self.assertTrue(stderr.getvalue().startswith("error: "))


if __name__ == "__main__":
    unittest.main()
