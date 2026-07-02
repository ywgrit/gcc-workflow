#!/usr/bin/env python3
"""Unit tests for GCCWiki real Codex-session trace validation."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "skills" / "gccwiki" / "eval" / "real-session-tasks.yaml"
VALIDATOR = ROOT / "scripts" / "validate-gccwiki-real-task-trace.py"


def event(command: str, output: str) -> str:
    return json.dumps(
        {
            "type": "item.completed",
            "item": {
                "type": "command_execution",
                "command": command,
                "aggregated_output": output,
                "exit_code": 0,
            },
        }
    )


class GCCWikiRealTaskTraceTests(unittest.TestCase):
    def run_validator(self, trace: str, case: str = "ssa-update-draft") -> subprocess.CompletedProcess[str]:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".jsonl") as tmp:
            tmp.write(trace)
            tmp.flush()
            return subprocess.run(
                [sys.executable, str(VALIDATOR), tmp.name, "--case", case],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

    def test_real_session_cases_have_required_schema(self) -> None:
        data = yaml.safe_load(CASES.read_text(encoding="utf-8"))
        ids = set()
        for case in data["cases"]:
            ids.add(case["id"])
            self.assertIn("prompt", case)
            self.assertNotIn("gccwiki", case["prompt"].lower())
            self.assertNotIn("gcc-skill", case["prompt"].lower())
            self.assertTrue(case["expected_pages"], case["id"])
            self.assertIn("index.md", case["expected_navigation"]["required"], case["id"])
            self.assertTrue(case["expected_navigation"]["any"], case["id"])
            self.assertIn("required", case["expected_scripts"], case["id"])
            self.assertIn("any", case["expected_scripts"], case["id"])
            self.assertTrue(case["expected_outputs"], case["id"])

        self.assertEqual(len(ids), len(data["cases"]))
        self.assertGreaterEqual(len(ids), 8)

    def test_validator_accepts_complete_real_task_trace(self) -> None:
        trace = "\n".join(
            [
                event("sed -n '1,220p' /home/wx/.codex/skills/gccwiki/SKILL.md", "# GCCWiki"),
                event("sed -n '1,220p' /home/wx/.codex/skills/gcc-skill/SKILL.md", "# GCC skill"),
                event("sed -n '1,220p' $GCCWIKI/index.md", "queries/by-technique.md"),
                event("sed -n '1,220p' $GCCWIKI/queries/by-technique.md", "technique-ssa-update"),
                event(
                    'python3 "$GCCWIKI/scripts/query.py" "gsi_replace SSA update" --compact --limit 10',
                    "[technique-ssa-update] SSA Form Update After Transformations",
                ),
                event(
                    'python3 "$GCCWIKI/scripts/get_page.py" technique-ssa-update technique-gsi-iteration component-ssa',
                    "file: wiki/techniques/ssa-update.md\n"
                    "id: technique-ssa-update\n"
                    "file: wiki/techniques/gsi-iteration.md\n"
                    "id: technique-gsi-iteration\n"
                    "file: wiki/components/ssa.md\n"
                    "id: component-ssa",
                ),
                event("test -s docs/draft.md && sed -n '1,80p' docs/draft.md", "docs/draft.md\ntechnique-ssa-update"),
            ]
        )

        result = self.run_validator(trace)

        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn("PASS gccwiki real task trace", result.stdout)

    def test_validator_rejects_final_answer_claim_without_commands(self) -> None:
        trace = json.dumps(
            {
                "type": "item.completed",
                "item": {
                    "type": "agent_message",
                    "text": "I read gccwiki/SKILL.md and get_page.py technique-ssa-update.",
                },
            }
        )

        result = self.run_validator(trace)

        self.assertNotEqual(0, result.returncode)
        self.assertIn("no completed command_execution", result.stdout)

    def test_validator_rejects_missing_page_body_read(self) -> None:
        trace = "\n".join(
            [
                event("sed -n '1,220p' /home/wx/.codex/skills/gccwiki/SKILL.md", "# GCCWiki"),
                event("sed -n '1,220p' /home/wx/.codex/skills/gcc-skill/SKILL.md", "# GCC skill"),
                event("sed -n '1,220p' $GCCWIKI/index.md", "queries/by-technique.md"),
                event("sed -n '1,220p' $GCCWIKI/queries/by-technique.md", "technique-ssa-update"),
                event(
                    'python3 "$GCCWIKI/scripts/query.py" "gsi_replace SSA update" --compact --limit 10',
                    "[technique-ssa-update] SSA Form Update After Transformations",
                ),
                event("test -s docs/draft.md", "docs/draft.md"),
            ]
        )

        result = self.run_validator(trace)

        self.assertNotEqual(0, result.returncode)
        self.assertIn("missing required script invocation: get_page.py", result.stdout)

    def test_validator_rejects_output_artifact_mentioned_only_in_reference_text(self) -> None:
        trace = "\n".join(
            [
                event("sed -n '1,220p' /home/wx/.codex/skills/gccwiki/SKILL.md", "# GCCWiki"),
                event("sed -n '1,220p' /home/wx/.codex/skills/gcc-skill/SKILL.md", "Write docs/triage.md for bug fixing."),
                event("sed -n '1,220p' $GCCWIKI/index.md", "queries/by-problem.md"),
                event("sed -n '1,220p' $GCCWIKI/queries/by-problem.md", "pattern-wrong-code-narrowing"),
                event(
                    'python3 "$GCCWIKI/scripts/query.py" "wrong code -O2" --compact --limit 10',
                    "[pattern-wrong-code-narrowing] Wrong-Code Bug Narrowing",
                ),
                event(
                    'python3 "$GCCWIKI/scripts/get_page.py" pattern-wrong-code-narrowing pattern-pass-bisection technique-debug-counter',
                    "id: pattern-wrong-code-narrowing\nfile: wiki/patterns/wrong-code-narrowing.md\n"
                    "id: pattern-pass-bisection\nfile: wiki/patterns/pass-bisection.md\n"
                    "id: technique-debug-counter\nfile: wiki/techniques/debug-counter.md",
                ),
            ]
        )

        result = self.run_validator(trace, case="wrong-code-diagnosis-draft")

        self.assertNotEqual(0, result.returncode)
        self.assertIn("missing expected output artifact command: docs/triage.md", result.stdout)

    def test_validator_accepts_navigation_alternative(self) -> None:
        trace = "\n".join(
            [
                event("sed -n '1,220p' /home/wx/.codex/skills/gccwiki/SKILL.md", "# GCCWiki"),
                event("sed -n '1,220p' /home/wx/.codex/skills/gcc-skill/SKILL.md", "# GCC skill"),
                event("sed -n '1,220p' $GCCWIKI/index.md", "queries/by-technique.md"),
                event("sed -n '1,220p' $GCCWIKI/queries/by-technique.md", "component-passes"),
                event(
                    'python3 "$GCCWIKI/scripts/query.py" "where register GIMPLE pass" --compact --limit 10',
                    "[component-passes] Pass Manager Architecture",
                ),
                event(
                    'python3 "$GCCWIKI/scripts/get_page.py" component-passes technique-pass-gating',
                    "id: component-passes\nfile: wiki/components/passes.md\n"
                    "id: technique-pass-gating\nfile: wiki/techniques/pass-gating.md",
                ),
                event("test -s docs/draft.md && sed -n '1,80p' docs/draft.md", "docs/draft.md\ncomponent-passes"),
            ]
        )

        result = self.run_validator(trace, case="pass-registration-draft")

        self.assertEqual(0, result.returncode, result.stdout)


if __name__ == "__main__":
    unittest.main()
