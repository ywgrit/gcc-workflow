from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock


def git(root: Path, *arguments: str) -> str:
    result = subprocess.run(
        ["git", *arguments],
        cwd=root,
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    return result.stdout.strip()


class ReviewGateStateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.sandbox = Path(self.temporary.name)
        self.root = self.sandbox / "project"
        self.root.mkdir()
        git(self.root, "init", "-q")
        git(self.root, "config", "user.name", "Gate Test")
        git(self.root, "config", "user.email", "gate@example.invalid")
        (self.root / ".gitignore").write_text(".humanize/\n", encoding="utf-8")
        (self.root / "tracked.cc").write_text("int baseline;\n", encoding="utf-8")
        git(self.root, "add", ".gitignore", "tracked.cc")
        git(self.root, "commit", "-q", "-m", "baseline")
        self.base = git(self.root, "rev-parse", "HEAD")
        self.humanize = self.root / ".humanize"
        self.context = self.humanize / "gerrit-review"
        self.context.mkdir(parents=True)
        (self.context / "context.json").write_text('{"context_id":"demo"}\n')
        (self.context / "context.md").write_text("# Context\n")
        (self.context / "context.json").chmod(0o600)
        (self.context / "context.md").chmod(0o600)
        (self.humanize / "bitlesson.md").write_text("lesson\n")
        (self.humanize / "rlcr").mkdir()
        (self.humanize / "rlcr" / "state.json").write_text("{}\n")
        (self.humanize / "known.json").write_text("{}\n")
        self.digests = {
            "corpus_manifest": "1" * 64,
            "intent_ledger": "2" * 64,
            "experience_base": "3" * 64,
            "config": "4" * 64,
            "overlay": "5" * 64,
        }

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def capture(self) -> dict[str, object]:
        from scripts.review_gate import capture_external_state

        return capture_external_state(
            project_root=self.root,
            review_base="HEAD",
            context_directory=".humanize/gerrit-review",
            optional_runtime_paths=(".humanize/known.json",),
            input_digests=self.digests,
        )

    def bind_context(self, ids: tuple[str, ...] = ()) -> dict[str, object]:
        from scripts.build_review_context import (
            compose_review_context,
            write_review_context,
        )

        external = self.capture()
        review_state = dict(external["review_state"])
        review_state["state_digest"] = external["external_state_digest"]
        selected = []
        for experience_id in ids:
            selected.append(
                {
                    "id": experience_id,
                    "matched_triggers": [],
                    "experience": {
                        "id": experience_id,
                        "title": "Bound experience",
                        "statement": "Check the current implementation.",
                        "reviewer_intent": "Preserve the current contract.",
                        "desired_quality": "A supported current-tree finding.",
                        "checks": ["Inspect the current diff."],
                    },
                }
            )
        context = compose_review_context(
            review_state=review_state,
            selection={"selected": selected},
            retrieval={"threads": []},
            input_digests=self.digests,
            taste_profile={},
        )
        write_review_context(self.context, context)
        return context

    def test_external_state_includes_allowed_runtime_but_not_sealed_context(self) -> None:
        state = self.capture()

        paths = [entry["path"] for entry in state["runtime_entries"]]
        self.assertEqual(
            [
                ".humanize/bitlesson.md",
                ".humanize/known.json",
                ".humanize/rlcr/state.json",
            ],
            paths,
        )
        self.assertNotIn("context.json", "\n".join(paths))
        self.assertRegex(state["external_state_digest"], r"^[0-9a-f]{64}$")
        self.assertEqual(self.base, state["review_state"]["review_base"])

        first_digest = state["external_state_digest"]
        (self.humanize / "bitlesson.md").write_text("changed\n")
        self.assertNotEqual(first_digest, self.capture()["external_state_digest"])

    def test_external_state_can_be_captured_before_context_generation(self) -> None:
        (self.context / "context.json").unlink()
        (self.context / "context.md").unlink()
        self.context.rmdir()

        before = self.capture()["external_state_digest"]
        self.bind_context()
        after = self.capture()["external_state_digest"]

        self.assertEqual(before, after)

    def test_external_state_binds_runtime_modes_and_symlink_targets(self) -> None:
        first = self.capture()["external_state_digest"]
        lesson = self.humanize / "bitlesson.md"
        lesson.chmod(0o755)
        executable = self.capture()["external_state_digest"]
        self.assertNotEqual(first, executable)

        lesson.unlink()
        os.symlink("rlcr/state.json", lesson)
        linked = self.capture()
        entry = next(
            item
            for item in linked["runtime_entries"]
            if item["path"] == ".humanize/bitlesson.md"
        )
        self.assertEqual("symlink", entry["kind"])
        self.assertEqual("rlcr/state.json", entry["link_target"])
        self.assertNotEqual(executable, linked["external_state_digest"])

    def test_pending_session_signal_is_always_blocking(self) -> None:
        from scripts.review_gate import ReviewGateError

        (self.humanize / ".pending-session-id").write_text("pending\n")

        with self.assertRaisesRegex(ReviewGateError, "pending-session-id"):
            self.capture()

    def test_rejects_every_undeclared_humanize_runtime_path(self) -> None:
        from scripts.review_gate import ReviewGateError

        (self.humanize / "unexpected.txt").write_text("unexpected\n")

        with self.assertRaisesRegex(ReviewGateError, "unexpected.txt"):
            self.capture()

    def test_rejects_untracked_or_ignored_paths_outside_runtime_contract(self) -> None:
        from scripts.review_gate import ReviewGateError

        (self.root / "outside.tmp").write_text("unexpected\n")

        with self.assertRaisesRegex(ReviewGateError, "outside.tmp"):
            self.capture()

    def test_sealed_context_digest_changes_for_either_file_or_mode(self) -> None:
        from scripts.review_gate import capture_sealed_context

        first = capture_sealed_context(self.root, ".humanize/gerrit-review")
        (self.context / "context.md").write_text("# Changed\n")
        changed = capture_sealed_context(self.root, ".humanize/gerrit-review")
        self.assertNotEqual(first["sealed_digest"], changed["sealed_digest"])

        (self.context / "context.md").chmod(0o644)
        mode_changed = capture_sealed_context(
            self.root, ".humanize/gerrit-review"
        )
        self.assertNotEqual(changed["sealed_digest"], mode_changed["sealed_digest"])

    def test_audit_storage_must_be_outside_project_and_is_not_self_referential(self) -> None:
        from scripts.review_gate import ReviewGateError, validate_runtime_storage

        outside = self.sandbox / "runtime"
        validated = validate_runtime_storage(self.root, outside)
        before_external = self.capture()["external_state_digest"]
        from scripts.review_gate import capture_sealed_context

        before_sealed = capture_sealed_context(
            self.root, ".humanize/gerrit-review"
        )["sealed_digest"]
        (validated / "audit.json").write_text("{}\n")
        self.assertEqual(before_external, self.capture()["external_state_digest"])
        self.assertEqual(
            before_sealed,
            capture_sealed_context(
                self.root, ".humanize/gerrit-review"
            )["sealed_digest"],
        )

        with self.assertRaisesRegex(ReviewGateError, "outside"):
            validate_runtime_storage(self.root, self.root / ".humanize" / "audit")

    def test_runtime_lock_is_exclusive_private_and_cleans_transient_files(self) -> None:
        from scripts.review_gate import ReviewGateError, review_runtime

        xdg = self.sandbox / "xdg-runtime"
        xdg.mkdir(mode=0o700)
        with review_runtime(self.root, xdg_runtime_directory=xdg) as runtime:
            work = Path(runtime["work_directory"])
            audits = Path(runtime["audit_directory"])
            self.assertFalse(self.root == work or self.root in work.parents)
            self.assertEqual(0o700, stat.S_IMODE(work.stat().st_mode))
            self.assertEqual(0o700, stat.S_IMODE(audits.stat().st_mode))
            (work / "captured-output.txt").write_text("private\n")
            with self.assertRaisesRegex(ReviewGateError, "already active"):
                with review_runtime(self.root, xdg_runtime_directory=xdg):
                    pass
        self.assertFalse(work.exists())
        self.assertTrue(audits.is_dir())

    def test_snapshot_binds_context_contract_to_exact_external_state(self) -> None:
        from scripts.review_gate import capture_review_snapshot

        context = self.bind_context(("HG-CFG-002", "HG-SSA-001"))
        snapshot = capture_review_snapshot(
            project_root=self.root,
            review_base="HEAD",
            context_directory=".humanize/gerrit-review",
            optional_runtime_paths=(".humanize/known.json",),
            input_digests=self.digests,
        )

        self.assertEqual(context["context_id"], snapshot["context_id"])
        self.assertEqual(
            ["HG-CFG-002", "HG-SSA-001"], snapshot["required_experience_ids"]
        )
        self.assertEqual(
            snapshot["external_state_digest"],
            context["inputs"]["external_state_digest"],
        )

    def test_snapshot_rejects_a_malformed_canonical_context_cleanly(self) -> None:
        from scripts.review_gate import ReviewGateError, capture_review_snapshot

        context = self.bind_context()
        context["historical_retrieval"] = []
        payload = {key: value for key, value in context.items() if key != "context_id"}
        context["context_id"] = hashlib.sha256(
            json.dumps(
                payload,
                ensure_ascii=True,
                sort_keys=True,
                separators=(",", ":"),
            ).encode("utf-8")
        ).hexdigest()
        (self.context / "context.json").write_text(
            json.dumps(context, ensure_ascii=True, sort_keys=True, indent=2) + "\n"
        )
        (self.context / "context.json").chmod(0o600)

        with self.assertRaisesRegex(ReviewGateError, "contract is malformed"):
            capture_review_snapshot(
                project_root=self.root,
                review_base="HEAD",
                context_directory=".humanize/gerrit-review",
                optional_runtime_paths=(".humanize/known.json",),
                input_digests=self.digests,
            )

    def test_finalize_accepts_only_unchanged_state_and_writes_private_audit(self) -> None:
        from scripts.review_gate import capture_review_snapshot, finalize_review_gate

        context = self.bind_context(("HG-SSA-001",))
        snapshot = capture_review_snapshot(
            project_root=self.root,
            review_base="HEAD",
            context_directory=".humanize/gerrit-review",
            optional_runtime_paths=(".humanize/known.json",),
            input_digests=self.digests,
        )
        output = (
            "No findings.\n\n"
            f"GERRIT_REVIEW_CONTEXT: {context['context_id']}\n"
            "GERRIT_EXPERIENCES_CHECKED: HG-SSA-001\n"
        )
        audit_directory = self.sandbox / "audits"

        result = finalize_review_gate(
            snapshot,
            project_root=self.root,
            review_base="HEAD",
            context_directory=".humanize/gerrit-review",
            optional_runtime_paths=(".humanize/known.json",),
            input_digests=self.digests,
            output=output,
            exit_status=0,
            audit_directory=audit_directory,
        )

        self.assertTrue(result["accepted"])
        self.assertEqual(output, result["output"])
        self.assertEqual(0, result["exit_status"])
        audit_path = Path(result["audit_path"])
        self.assertEqual(0o600, stat.S_IMODE(audit_path.stat().st_mode))
        audit = json.loads(audit_path.read_text())
        self.assertEqual("accepted", audit["result"])
        self.assertEqual(
            audit["pre_external_state_digest"],
            audit["post_external_state_digest"],
        )
        self.assertNotIn("No findings", audit_path.read_text())

    def test_finalize_turns_state_context_or_footer_failure_into_p1(self) -> None:
        from scripts.review_gate import capture_review_snapshot, finalize_review_gate

        cases = ("state", "context", "footer")
        for case in cases:
            with self.subTest(case=case):
                self.bind_context()
                snapshot = capture_review_snapshot(
                    project_root=self.root,
                    review_base="HEAD",
                    context_directory=".humanize/gerrit-review",
                    optional_runtime_paths=(".humanize/known.json",),
                    input_digests=self.digests,
                )
                output = (
                    "No findings.\n\n"
                    f"GERRIT_REVIEW_CONTEXT: {snapshot['context_id']}\n"
                    "GERRIT_EXPERIENCES_CHECKED: none\n"
                )
                if case == "state":
                    (self.root / "tracked.cc").write_text("int changed;\n")
                elif case == "context":
                    (self.context / "context.md").write_text("changed\n")
                else:
                    output = "No findings.\n"

                result = finalize_review_gate(
                    snapshot,
                    project_root=self.root,
                    review_base="HEAD",
                    context_directory=".humanize/gerrit-review",
                    optional_runtime_paths=(".humanize/known.json",),
                    input_digests=self.digests,
                    output=output,
                    exit_status=0,
                    audit_directory=self.sandbox / f"audits-{case}",
                )

                self.assertFalse(result["accepted"])
                self.assertEqual(0, result["exit_status"])
                self.assertIn("- [P1]", result["output"])
                self.assertEqual(
                    "gate_finding",
                    json.loads(Path(result["audit_path"]).read_text())["result"],
                )
                git(self.root, "checkout", "-q", "--", "tracked.cc")

    def test_finalize_preserves_a_nonzero_codex_status_without_disguising_it(self) -> None:
        from scripts.review_gate import capture_review_snapshot, finalize_review_gate

        self.bind_context()
        snapshot = capture_review_snapshot(
            project_root=self.root,
            review_base="HEAD",
            context_directory=".humanize/gerrit-review",
            optional_runtime_paths=(".humanize/known.json",),
            input_digests=self.digests,
        )

        result = finalize_review_gate(
            snapshot,
            project_root=self.root,
            review_base="HEAD",
            context_directory=".humanize/gerrit-review",
            optional_runtime_paths=(".humanize/known.json",),
            input_digests=self.digests,
            output="transport failed\n",
            exit_status=7,
            audit_directory=self.sandbox / "audits-failed",
        )

        self.assertFalse(result["accepted"])
        self.assertEqual(7, result["exit_status"])
        self.assertEqual("transport failed\n", result["output"])
        self.assertEqual(
            "codex_failure",
            json.loads(Path(result["audit_path"]).read_text())["result"],
        )


class ReviewFooterTests(unittest.TestCase):
    CONTEXT_ID = "a" * 64
    CANDIDATE_DIGEST = "c" * 64
    IDS = ("HG-CFG-002", "HG-SSA-001")

    def valid_output(self, *, ids: tuple[str, ...] | None = None) -> str:
        values = self.IDS if ids is None else ids
        checked = ", ".join(sorted(values)) if values else "none"
        return (
            "No findings.\n\n"
            f"GERRIT_REVIEW_CONTEXT: {self.CONTEXT_ID}\n"
            f"GERRIT_EXPERIENCES_CHECKED: {checked}\n"
            "ORDINARY_REVIEW_CANDIDATES_CHECKED: "
            f"{self.CANDIDATE_DIGEST}\n"
        )

    def test_accepts_exact_final_sorted_complete_markers(self) -> None:
        from scripts.review_gate import validate_review_footer

        result = validate_review_footer(
            self.valid_output(),
            exit_status=0,
            expected_context_id=self.CONTEXT_ID,
            expected_experience_ids=self.IDS,
            expected_candidate_digest=self.CANDIDATE_DIGEST,
        )

        self.assertTrue(result["valid"])
        self.assertEqual(list(sorted(self.IDS)), result["checked_experience_ids"])
        self.assertEqual(self.CANDIDATE_DIGEST, result["candidate_digest"])

    def test_accepts_explicit_none_for_an_empty_selection(self) -> None:
        from scripts.review_gate import validate_review_footer

        result = validate_review_footer(
            self.valid_output(ids=()),
            exit_status=0,
            expected_context_id=self.CONTEXT_ID,
            expected_experience_ids=(),
            expected_candidate_digest=self.CANDIDATE_DIGEST,
        )
        self.assertTrue(result["valid"])
        self.assertEqual([], result["checked_experience_ids"])

    def test_accepts_acknowledgement_before_native_codex_review_comments(self) -> None:
        from scripts.review_gate import validate_review_footer

        output = (
            self.valid_output().rstrip("\n")
            + "\n\nFull review comments:\n\n"
            + "- [P1] Fix the current defect - /workspace/value.c:1-1\n"
        )

        result = validate_review_footer(
            output,
            exit_status=0,
            expected_context_id=self.CONTEXT_ID,
            expected_experience_ids=self.IDS,
            expected_candidate_digest=self.CANDIDATE_DIGEST,
        )

        self.assertTrue(result["valid"])
        self.assertEqual(list(sorted(self.IDS)), result["checked_experience_ids"])

    def test_accepts_acknowledgement_before_one_native_codex_review_comment(self) -> None:
        from scripts.review_gate import validate_review_footer

        output = (
            self.valid_output().rstrip("\n")
            + "\n\nReview comment:\n\n"
            + "- [P3] Simplify the current code - /workspace/value.c:1-1\n"
        )

        result = validate_review_footer(
            output,
            exit_status=0,
            expected_context_id=self.CONTEXT_ID,
            expected_experience_ids=self.IDS,
            expected_candidate_digest=self.CANDIDATE_DIGEST,
        )

        self.assertTrue(result["valid"])
        self.assertEqual(list(sorted(self.IDS)), result["checked_experience_ids"])

    def test_rejects_missing_stale_unsorted_or_incomplete_markers(self) -> None:
        from scripts.review_gate import ReviewGateError, validate_review_footer

        invalid = (
            "No marker\n",
            self.valid_output().replace(self.CONTEXT_ID, "b" * 64),
            self.valid_output().replace(
                "HG-CFG-002, HG-SSA-001", "HG-SSA-001, HG-CFG-002"
            ),
            self.valid_output().replace("HG-CFG-002, HG-SSA-001", "HG-SSA-001"),
            self.valid_output().replace(self.CANDIDATE_DIGEST, "d" * 64),
            self.valid_output().replace(
                f"ORDINARY_REVIEW_CANDIDATES_CHECKED: {self.CANDIDATE_DIGEST}\n",
                "",
            ),
        )
        for output in invalid:
            with self.subTest(output=output), self.assertRaises(ReviewGateError):
                validate_review_footer(
                    output,
                    exit_status=0,
                    expected_context_id=self.CONTEXT_ID,
                    expected_experience_ids=self.IDS,
                    expected_candidate_digest=self.CANDIDATE_DIGEST,
                )

    def test_rejects_spoofed_or_mid_output_markers(self) -> None:
        from scripts.review_gate import ReviewGateError, validate_review_footer

        for output in (
            self.valid_output() + "trailing text\n",
            "GERRIT_REVIEW_CONTEXT: " + self.CONTEXT_ID + "\n" + self.valid_output(),
            "> GERRIT_EXPERIENCES_CHECKED: HG-CFG-002, HG-SSA-001\n"
            + self.valid_output(),
            "> ORDINARY_REVIEW_CANDIDATES_CHECKED: "
            + self.CANDIDATE_DIGEST
            + "\n"
            + self.valid_output(),
        ):
            with self.subTest(output=output), self.assertRaises(ReviewGateError):
                validate_review_footer(
                    output,
                    exit_status=0,
                    expected_context_id=self.CONTEXT_ID,
                    expected_experience_ids=self.IDS,
                    expected_candidate_digest=self.CANDIDATE_DIGEST,
                )

    def test_rejects_nonzero_underlying_review_status(self) -> None:
        from scripts.review_gate import ReviewGateError, validate_review_footer

        with self.assertRaisesRegex(ReviewGateError, "status 7"):
            validate_review_footer(
                self.valid_output(),
                exit_status=7,
                expected_context_id=self.CONTEXT_ID,
                expected_experience_ids=self.IDS,
                expected_candidate_digest=self.CANDIDATE_DIGEST,
            )


class CodexShimTests(unittest.TestCase):
    ORDINARY_OUTPUT = "Ordinary candidate finding.\n"
    SHIM = (
        Path(__file__).resolve().parents[1]
        / "skills/gcc-skill/helpers/gcc-review-codex-shim"
    )
    WRAPPER = (
        Path(__file__).resolve().parents[1]
        / "skills/gcc-skill/helpers/gcc-rlcr-stop-gate.sh"
    )

    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.sandbox = Path(self.temporary.name)
        self.project = self.sandbox / "project"
        self.project.mkdir()
        git(self.project, "init", "-q")
        git(self.project, "config", "user.name", "Shim Test")
        git(self.project, "config", "user.email", "shim@example.invalid")
        (self.project / ".gitignore").write_text(".humanize/\n")
        (self.project / "tracked.cc").write_text("int baseline;\n")
        git(self.project, "add", ".gitignore", "tracked.cc")
        git(self.project, "commit", "-q", "-m", "baseline")
        (self.project / "tracked.cc").write_text("int changed;\n")
        humanize = self.project / ".humanize"
        (humanize / "rlcr").mkdir(parents=True)
        (humanize / "bitlesson.md").write_text("lesson\n")
        (humanize / "rlcr/state.json").write_text("{}\n")

        self.xdg = self.sandbox / "xdg"
        self.xdg.mkdir(mode=0o700)
        self.trace = self.sandbox / "trace.json"
        self.fake_codex = self.sandbox / "real-codex"
        self.fake_codex.write_text(
            """#!/usr/bin/env python3
import hashlib
import json
import os
import re
import sys
from pathlib import Path

payload = sys.stdin.buffer.read()
context_path = Path.cwd() / ".humanize/gerrit-review/context.json"
trace_path = Path(os.environ["FAKE_CODEX_TRACE"])
traces = json.loads(trace_path.read_text()) if trace_path.exists() else []
call_index = len(traces)
context_readable = os.access(context_path, os.R_OK)
context = (
    json.loads(context_path.read_text())
    if call_index > 0 and context_readable
    else None
)
trace = {
    "call_index": call_index,
    "context_readable": context_readable,
    "argv": sys.argv[1:],
    "stdin_hex": payload.hex(),
    "shim_environment": {
        key: value
        for key, value in os.environ.items()
        if key.startswith("GCC_REVIEW_")
    },
}
traces.append(trace)
trace_path.write_text(json.dumps(traces, sort_keys=True), encoding="utf-8")
mode = os.environ.get("FAKE_CODEX_OUTPUT", "auto")
output_sequence = json.loads(os.environ.get("FAKE_CODEX_OUTPUTS", "[]"))
requested_output_size = int(os.environ.get("FAKE_CODEX_OUTPUT_SIZE", "0"))
ordinary_output = os.environ.get(
    "FAKE_CODEX_ORDINARY_OUTPUT", "Ordinary candidate finding.\\n"
)
if requested_output_size:
    output = "x" * requested_output_size
elif output_sequence:
    output = output_sequence[min(trace["call_index"], len(output_sequence) - 1)]
elif mode == "auto" and trace["call_index"] == 0:
    output = ordinary_output
elif mode == "auto":
    ids = context["acknowledgement"]["required_experience_ids"]
    checked = ", ".join(ids) if ids else "none"
    overrides = [
        json.loads(sys.argv[index + 1].split("=", 1)[1])
        for index, value in enumerate(sys.argv[:-1])
        if value == "-c"
        and sys.argv[index + 1].startswith("developer_instructions=")
    ]
    candidate_match = re.search(
        r"ORDINARY_REVIEW_CANDIDATE_SHA256: ([0-9a-f]{64})",
        overrides[-1] if overrides else "",
    )
    candidate_digest = candidate_match.group(1) if candidate_match else "missing"
    output = (
        "Fake review output.\\n\\n"
        f"GERRIT_REVIEW_CONTEXT: {context['context_id']}\\n"
        f"GERRIT_EXPERIENCES_CHECKED: {checked}\\n"
        f"ORDINARY_REVIEW_CANDIDATES_CHECKED: {candidate_digest}\\n"
    )
else:
    output = mode
exit_sequence = json.loads(os.environ.get("FAKE_CODEX_EXITS", "[]"))
exit_status = (
    int(exit_sequence[min(trace["call_index"], len(exit_sequence) - 1)])
    if exit_sequence
    else int(os.environ.get("FAKE_CODEX_EXIT", "0"))
)
if os.environ.get("FAKE_CODEX_MUTATE_ON_CALL") == str(trace["call_index"]):
    (Path.cwd() / "tracked.cc").write_text("int mutated_by_review;\\n")
if os.environ.get("FAKE_CODEX_MUTATE_PATH_ON_CALL") == str(trace["call_index"]):
    Path(os.environ["FAKE_CODEX_MUTATE_PATH"]).write_text("mutated by review\\n")
if "--output-last-message" in sys.argv:
    output_index = sys.argv.index("--output-last-message") + 1
    output_path = Path(sys.argv[output_index])
    final_kind = os.environ.get("FAKE_CODEX_FINAL_KIND", "text")
    if final_kind == "symlink":
        output_path.symlink_to("/dev/null")
    elif final_kind == "invalid_utf8":
        output_path.write_bytes(b"\\xff")
    else:
        output_path.write_text(output, encoding="utf-8")
    sys.stdout.write(output if exit_status else output + output)
else:
    sys.stdout.write(output)
raise SystemExit(exit_status)
""",
            encoding="utf-8",
        )
        self.fake_codex.chmod(0o755)
        self.workflow = self.sandbox / "workflow"
        self.overlay = self.write_workflow_file(
            "skills/gcc-skill/reference/gerrit-review-agent-overlay.md",
            b"OVERLAY DUTIES\n",
        )
        corpus = self.write_workflow_file(
            "review-data/context-manifest.json", b'{"schema_version":1}\n'
        )
        sources = self.write_workflow_file("review-data/review-sources.jsonl", b"")
        intents = self.write_workflow_file(
            "review-knowledge/intent-ledger.jsonl", b""
        )
        experiences = self.write_workflow_file(
            "review-knowledge/experiences.json", b"[]\n"
        )
        intent_schema = self.write_workflow_file(
            "review-knowledge/schemas/intent-batch.schema.json", b"{}\n"
        )
        experience_schema = self.write_workflow_file(
            "review-knowledge/schemas/experience-batch.schema.json", b"{}\n"
        )
        config = {
            "schema_version": 1,
            "overlay": self.file_contract(self.overlay),
            "knowledge": {
                "corpus_manifest": self.file_contract(corpus),
                "sources": self.file_contract(sources),
                "intent_ledger": self.file_contract(intents),
                "experience_base": self.file_contract(experiences),
            },
            "schemas": {
                "intent_batch": self.file_contract(intent_schema),
                "experience_batch": self.file_contract(experience_schema),
            },
            "runtime": {
                "context_directory": ".humanize/gerrit-review",
                "optional_humanize_paths": [],
            },
            "retrieval": {
                "gerrit_base_url": "https://gerrit.example.invalid",
                "mandatory_experience_ids": [],
                "limits": {
                    "max_experiences": 8,
                    "max_experiences_per_category": 3,
                    "max_threads": 12,
                    "max_threads_per_experience": 3,
                    "max_threads_per_category": 4,
                    "max_excerpt_chars": 1200,
                },
            },
            "target": {"project": "external-gcc", "change_number": 0},
            "blocking": {
                "missing_evidence": True,
                "state_change": True,
                "acknowledgement": True,
            },
        }
        self.config = self.workflow / "review-config/gerrit-review-gate.json"
        self.config.parent.mkdir(parents=True)
        self.config.write_text(
            json.dumps(config, ensure_ascii=True, sort_keys=True, indent=2) + "\n"
        )

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def write_workflow_file(self, relative: str, content: bytes) -> Path:
        path = self.workflow / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return path

    def file_contract(self, path: Path) -> dict[str, str]:
        return {
            "path": path.relative_to(self.workflow).as_posix(),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }

    def install_mandatory_experience(self) -> str:
        from tests.test_review_knowledge import active_experience, mapped_intent

        experience_id = "HG-SSA-003"
        intent_path = self.workflow / "review-knowledge/intent-ledger.jsonl"
        experience_path = self.workflow / "review-knowledge/experiences.json"
        intent_path.write_text(
            json.dumps(mapped_intent(experience_ids=[experience_id])) + "\n"
        )
        experience_path.write_text(
            json.dumps(
                [active_experience(experience_id, generality="cross_cutting")]
            )
            + "\n"
        )
        config = json.loads(self.config.read_text())
        config["knowledge"]["intent_ledger"] = self.file_contract(intent_path)
        config["knowledge"]["experience_base"] = self.file_contract(
            experience_path
        )
        config["retrieval"]["mandatory_experience_ids"] = [experience_id]
        self.config.write_text(
            json.dumps(config, ensure_ascii=True, sort_keys=True, indent=2) + "\n"
        )
        return experience_id

    def prepare_wrapper_snapshot(self) -> tuple[Path, bytes]:
        repository = Path(__file__).resolve().parents[1]
        relative_files = (
            "scripts/review_gate.py",
            "scripts/review_diff.py",
            "scripts/build_review_context.py",
            "scripts/review_knowledge.py",
            "skills/gcc-skill/helpers/gcc-review-codex-shim",
            "skills/gcc-skill/helpers/gcc-rlcr-stop-gate.sh",
        )
        for relative in relative_files:
            source = repository / relative
            destination = self.workflow / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
        wrapper = self.workflow / "skills/gcc-skill/helpers/gcc-rlcr-stop-gate.sh"
        wrapper.chmod(0o755)
        (self.workflow / "skills/gcc-skill/helpers/gcc-review-codex-shim").chmod(
            0o755
        )

        self.home = self.sandbox / "home"
        humanize = (
            self.home
            / ".agents/skills/humanize/scripts/rlcr-stop-gate.sh"
        )
        humanize.parent.mkdir(parents=True)
        humanize.write_text(
            """#!/usr/bin/env bash
printf '%s\\0' "$@" > "$FAKE_HUMANIZE_ARGS"
command -v codex > "$FAKE_HUMANIZE_CODEX"
case "$FAKE_HUMANIZE_MODE" in
  review)
    codex review --base HEAD
    ;;
  exec)
    printf 'wrapped stdin' | codex exec --flag value
    ;;
  none)
    printf 'humanize passthrough\\n'
    ;;
  *)
    exit 91
    ;;
esac
""",
            encoding="utf-8",
        )
        humanize.chmod(0o755)
        self.humanize_args = self.sandbox / "humanize-args"
        self.humanize_codex = self.sandbox / "humanize-codex"
        self.bin_directory = self.sandbox / "bin"
        self.bin_directory.mkdir()
        os.symlink(self.fake_codex, self.bin_directory / "codex")
        return wrapper, humanize.read_bytes()

    def run_wrapper(
        self,
        wrapper: Path,
        arguments: tuple[str, ...],
        *,
        mode: str,
        output: str = "auto",
        exit_status: int = 0,
    ) -> subprocess.CompletedProcess[bytes]:
        self.trace.unlink(missing_ok=True)
        self.humanize_args.unlink(missing_ok=True)
        self.humanize_codex.unlink(missing_ok=True)
        environment = os.environ.copy()
        environment.update(
            {
                "HOME": str(self.home),
                "PATH": f"{self.bin_directory}:{environment['PATH']}",
                "XDG_RUNTIME_DIR": str(self.xdg),
                "FAKE_HUMANIZE_ARGS": str(self.humanize_args),
                "FAKE_HUMANIZE_CODEX": str(self.humanize_codex),
                "FAKE_HUMANIZE_MODE": mode,
                "FAKE_CODEX_TRACE": str(self.trace),
                "FAKE_CODEX_OUTPUT": output,
                "FAKE_CODEX_EXIT": str(exit_status),
            }
        )
        environment.pop("GCC_REVIEW_REAL_CODEX", None)
        environment.pop("GCC_REVIEW_GATE_CONFIG", None)
        return subprocess.run(
            [str(wrapper), *arguments],
            cwd=self.project,
            env=environment,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )

    def run_shim(
        self,
        arguments: tuple[str, ...],
        *,
        stdin: bytes = b"",
        output: str = "auto",
        exit_status: int = 0,
        outputs: tuple[str, ...] = (),
        exit_statuses: tuple[int, ...] = (),
        mutate_on_call: int | None = None,
        mutate_path: Path | None = None,
        output_size: int = 0,
        final_kind: str = "text",
    ) -> subprocess.CompletedProcess[bytes]:
        self.trace.unlink(missing_ok=True)
        environment = os.environ.copy()
        environment.update(
            {
                "GCC_REVIEW_REAL_CODEX": str(self.fake_codex),
                "GCC_REVIEW_GATE_CONFIG": str(self.config),
                "XDG_RUNTIME_DIR": str(self.xdg),
                "FAKE_CODEX_TRACE": str(self.trace),
                "FAKE_CODEX_OUTPUT": output,
                "FAKE_CODEX_EXIT": str(exit_status),
                "FAKE_CODEX_OUTPUTS": json.dumps(outputs),
                "FAKE_CODEX_EXITS": json.dumps(exit_statuses),
                "FAKE_CODEX_ORDINARY_OUTPUT": self.ORDINARY_OUTPUT,
                "FAKE_CODEX_OUTPUT_SIZE": str(output_size),
                "FAKE_CODEX_FINAL_KIND": final_kind,
            }
        )
        if mutate_on_call is not None:
            environment["FAKE_CODEX_MUTATE_ON_CALL"] = str(mutate_on_call)
        if mutate_path is not None:
            environment["FAKE_CODEX_MUTATE_PATH_ON_CALL"] = str(mutate_on_call)
            environment["FAKE_CODEX_MUTATE_PATH"] = str(mutate_path)
        return subprocess.run(
            [str(self.SHIM), *arguments],
            cwd=self.project,
            env=environment,
            input=stdin,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )

    def read_traces(self) -> list[dict[str, object]]:
        traces = json.loads(self.trace.read_text())
        self.assertIsInstance(traces, list)
        return traces

    def read_trace(self, index: int = -1) -> dict[str, object]:
        return self.read_traces()[index]

    def read_gate_audits(self) -> list[dict[str, object]]:
        audit_directory = self.xdg / "gcc-workflow-agents-review-gate/audits"
        return [
            json.loads(path.read_text())
            for path in sorted(audit_directory.glob("audit-*.json"))
        ]

    def developer_instructions_from_trace(
        self, trace: dict[str, object]
    ) -> bytes:
        arguments = trace["argv"]
        self.assertIsInstance(arguments, list)
        values = []
        for index, value in enumerate(arguments):
            if value == "-c" and index + 1 < len(arguments):
                override = arguments[index + 1]
                if override.startswith("developer_instructions="):
                    values.append(json.loads(override.split("=", 1)[1]))
        self.assertEqual(1, len(values))
        return values[0].encode("utf-8")

    def review_arguments_from_trace(self, trace: dict[str, object]) -> list[str]:
        arguments = list(trace["argv"])
        self.assertEqual(1, arguments.count("--output-last-message"))
        index = arguments.index("--output-last-message")
        output_path = Path(arguments[index + 1])
        self.assertTrue(output_path.is_absolute())
        return arguments[:index] + arguments[index + 2 :]

    def expected_review_output(self) -> bytes:
        context = json.loads(
            (self.project / ".humanize/gerrit-review/context.json").read_text()
        )
        ids = context["acknowledgement"]["required_experience_ids"]
        checked = ", ".join(ids) if ids else "none"
        candidate_digest = hashlib.sha256(
            self.ORDINARY_OUTPUT.encode("utf-8")
        ).hexdigest()
        return (
            "Fake review output.\n\n"
            f"GERRIT_REVIEW_CONTEXT: {context['context_id']}\n"
            f"GERRIT_EXPERIENCES_CHECKED: {checked}\n"
            f"ORDINARY_REVIEW_CANDIDATES_CHECKED: {candidate_digest}\n"
        ).encode("utf-8")

    def traced_developer_instructions(self) -> bytes:
        return self.developer_instructions_from_trace(self.read_trace())

    def traced_review_arguments(self) -> list[str]:
        return self.review_arguments_from_trace(self.read_trace())

    def test_non_review_command_execs_real_codex_with_exact_io_and_status(self) -> None:
        result = self.run_shim(
            ("exec", "--flag", "value"),
            stdin=b"caller stdin\x00bytes",
            output="passthrough output\n",
            exit_status=7,
        )

        self.assertEqual(7, result.returncode)
        self.assertEqual(b"passthrough output\n", result.stdout)
        self.assertEqual(b"", result.stderr)
        trace = self.read_trace()
        self.assertEqual(["exec", "--flag", "value"], trace["argv"])
        self.assertEqual(b"caller stdin\x00bytes".hex(), trace["stdin_hex"])

    def test_review_replaces_a_positional_prompt_and_preserves_option_order(self) -> None:
        result = self.run_shim(
            (
                "review",
                "-c",
                "model=test",
                "--base",
                "HEAD",
                "--title",
                "Demo",
                "caller positional instructions",
            )
        )

        self.assertEqual(0, result.returncode, result.stderr.decode())
        self.assertEqual(self.expected_review_output(), result.stdout)
        trace = self.read_trace()
        self.assertEqual(
            [
                "exec",
                "review",
                "-c",
                "model=test",
                "--base",
                "HEAD",
                "--title",
                "Demo",
                "-c",
                mock.ANY,
            ],
            self.traced_review_arguments(),
        )
        prompt = self.traced_developer_instructions()
        self.assertTrue(prompt.startswith(self.overlay.read_bytes()))
        self.assertIn(b"caller positional instructions", prompt)
        self.assertIn(b"ORDINARY_REVIEW_CANDIDATE_SHA256", prompt)
        self.assertEqual("", trace["stdin_hex"])

    def test_review_preserves_a_caller_stdin_prompt_after_the_overlay(self) -> None:
        caller = b"caller stdin instructions\nkeep exact trailing line\n"
        result = self.run_shim(("review", "--base=HEAD", "-"), stdin=caller)

        self.assertEqual(0, result.returncode, result.stderr.decode())
        trace = self.read_trace()
        self.assertEqual(
            ["exec", "review", "--base=HEAD", "-c", mock.ANY],
            self.traced_review_arguments(),
        )
        prompt = self.traced_developer_instructions()
        self.assertTrue(prompt.startswith(self.overlay.read_bytes()))
        self.assertIn(caller, prompt)
        self.assertIn(b"ORDINARY_REVIEW_CANDIDATE_SHA256", prompt)
        self.assertEqual("", trace["stdin_hex"])

    def test_review_without_a_caller_prompt_sends_only_the_overlay(self) -> None:
        result = self.run_shim(("review", "--base", "HEAD", "--strict-config"))

        self.assertEqual(0, result.returncode, result.stderr.decode())
        trace = self.read_trace()
        self.assertEqual(
            [
                "exec",
                "review",
                "--base",
                "HEAD",
                "--strict-config",
                "-c",
                mock.ANY,
            ],
            self.traced_review_arguments(),
        )
        prompt = self.traced_developer_instructions()
        self.assertTrue(prompt.startswith(self.overlay.read_bytes()))
        self.assertIn(b"ORDINARY_REVIEW_CANDIDATE_SHA256", prompt)
        self.assertEqual("", trace["stdin_hex"])

    def test_exec_review_is_intercepted_and_bound_to_context(self) -> None:
        result = self.run_shim(("exec", "review", "--base", "HEAD"))

        self.assertEqual(0, result.returncode, result.stderr.decode())
        self.assertEqual(self.expected_review_output(), result.stdout)
        trace = self.read_trace()
        self.assertEqual(
            [
                "exec",
                "review",
                "--base",
                "HEAD",
                "-c",
                mock.ANY,
            ],
            self.traced_review_arguments(),
        )
        prompt = self.traced_developer_instructions()
        self.assertTrue(prompt.startswith(self.overlay.read_bytes()))
        self.assertIn(b"ORDINARY_REVIEW_CANDIDATE_SHA256", prompt)

    def test_review_help_passes_through_but_help_after_separator_is_a_prompt(self) -> None:
        help_result = self.run_shim(
            ("review", "--help"),
            stdin=b"help stdin",
            output="real review help\n",
        )
        self.assertEqual(0, help_result.returncode)
        self.assertEqual(b"real review help\n", help_result.stdout)
        self.assertEqual(["review", "--help"], self.read_trace()["argv"])

        prompt_result = self.run_shim(
            ("review", "--base", "HEAD", "--", "--help")
        )
        self.assertEqual(0, prompt_result.returncode, prompt_result.stderr.decode())
        trace = self.read_trace()
        self.assertEqual(
            [
                "exec",
                "review",
                "--base",
                "HEAD",
                "-c",
                mock.ANY,
            ],
            self.traced_review_arguments(),
        )
        self.assertIn(b"--help", self.traced_developer_instructions())
        self.assertEqual("", trace["stdin_hex"])

    def test_review_validates_only_the_output_last_message(self) -> None:
        result = self.run_shim(("review", "--base", "HEAD"))

        self.assertEqual(0, result.returncode, result.stderr.decode())
        self.assertEqual(self.expected_review_output(), result.stdout)
        self.traced_review_arguments()

    def test_review_runs_ordinary_then_grounded_verification_and_returns_only_final(self) -> None:
        result = self.run_shim(("review", "--base", "HEAD"))

        self.assertEqual(0, result.returncode, result.stderr.decode())
        self.assertEqual(self.expected_review_output(), result.stdout)
        self.assertNotIn(self.ORDINARY_OUTPUT.encode("utf-8"), result.stdout)
        traces = self.read_traces()
        self.assertEqual(2, len(traces))
        self.assertFalse(traces[0]["context_readable"])
        self.assertTrue(traces[1]["context_readable"])
        ordinary_prompt = self.developer_instructions_from_trace(traces[0])
        verification_prompt = self.developer_instructions_from_trace(traces[1])
        self.assertIn(b"independent ordinary code review", ordinary_prompt)
        self.assertNotIn(self.overlay.read_bytes(), ordinary_prompt)
        self.assertTrue(verification_prompt.startswith(self.overlay.read_bytes()))
        self.assertIn(b"Ordinary candidate finding.", verification_prompt)
        digest = hashlib.sha256(self.ORDINARY_OUTPUT.encode("utf-8")).hexdigest()
        self.assertIn(f"ORDINARY_REVIEW_CANDIDATE_SHA256: {digest}".encode(), verification_prompt)
        payload_match = re.search(
            rb"ORDINARY_REVIEW_CANDIDATES_JSON: (\{.*\})\n$",
            verification_prompt,
        )
        self.assertIsNotNone(payload_match)
        candidate_payload = json.loads(payload_match.group(1))
        self.assertEqual(self.ORDINARY_OUTPUT, candidate_payload["review_output"])
        self.assertEqual(digest, candidate_payload["sha256"])

        audits = self.read_gate_audits()
        self.assertEqual(1, len(audits))
        audit = audits[0]
        self.assertEqual(2, audit["schema_version"])
        self.assertEqual("verification", audit["review_stage"])
        self.assertEqual(digest, audit["ordinary_candidate_digest"])
        self.assertEqual(digest, audit["ordinary_review"]["output_sha256"])
        self.assertEqual(0, audit["ordinary_review"]["exit_status"])
        self.assertEqual(0, audit["verification_review"]["exit_status"])
        serialized_audit = json.dumps(audit, sort_keys=True)
        self.assertNotIn("Ordinary candidate finding", serialized_audit)
        self.assertNotIn("Fake review output", serialized_audit)

        runs = self.xdg / "gcc-workflow-agents-review-gate/runs"
        self.assertEqual([], list(runs.iterdir()))

    def test_review_preserves_target_and_options_across_both_stages(self) -> None:
        result = self.run_shim(
            (
                "review",
                "-c",
                "model=gpt-5.6-sol",
                "-c",
                'model_reasoning_effort="max"',
                "--base",
                "HEAD",
                "--strict-config",
            )
        )

        self.assertEqual(0, result.returncode, result.stderr.decode())
        traces = self.read_traces()
        self.assertEqual(2, len(traces))
        for trace in traces:
            arguments = self.review_arguments_from_trace(trace)
            self.assertEqual(
                [
                    "exec",
                    "review",
                    "-c",
                    "model=gpt-5.6-sol",
                    "-c",
                    'model_reasoning_effort="max"',
                    "--base",
                    "HEAD",
                    "--strict-config",
                    "-c",
                    mock.ANY,
                ],
                arguments,
            )

    def test_ordinary_stage_failure_blocks_verification(self) -> None:
        result = self.run_shim(
            ("review", "--base", "HEAD"),
            outputs=("ordinary transport failed\n",),
            exit_statuses=(9,),
        )

        self.assertEqual(9, result.returncode)
        self.assertEqual(b"ordinary transport failed\n", result.stdout)
        self.assertEqual(1, len(self.read_traces()))

    def test_oversized_ordinary_output_is_rejected_before_verification(self) -> None:
        result = self.run_shim(
            ("review", "--base", "HEAD"), output_size=16 * 1024 + 1
        )

        self.assertEqual(2, result.returncode)
        self.assertIn(b"ordinary review final response is unsafe", result.stderr)
        self.assertEqual(1, len(self.read_traces()))

    def test_unsafe_ordinary_final_message_is_rejected(self) -> None:
        for final_kind, reason in (
            ("symlink", b"final response is unsafe"),
            ("invalid_utf8", b"output is not valid UTF-8"),
        ):
            with self.subTest(final_kind=final_kind):
                result = self.run_shim(
                    ("review", "--base", "HEAD"), final_kind=final_kind
                )
                self.assertEqual(2, result.returncode)
                self.assertIn(reason, result.stderr)
                self.assertEqual(1, len(self.read_traces()))

    def test_verification_stage_failure_is_returned_without_candidate_leak(self) -> None:
        result = self.run_shim(
            ("review", "--base", "HEAD"),
            outputs=(self.ORDINARY_OUTPUT, "verification transport failed\n"),
            exit_statuses=(0, 8),
        )

        self.assertEqual(8, result.returncode)
        self.assertEqual(b"verification transport failed\n", result.stdout)
        self.assertNotIn(self.ORDINARY_OUTPUT.encode(), result.stdout)
        self.assertEqual(2, len(self.read_traces()))

    def test_state_change_in_ordinary_stage_blocks_verification(self) -> None:
        result = self.run_shim(
            ("review", "--base", "HEAD"), mutate_on_call=0
        )

        self.assertEqual(0, result.returncode, result.stderr.decode())
        self.assertIn(b"- [P1]", result.stdout)
        self.assertEqual(1, len(self.read_traces()))

    def test_workflow_input_change_in_either_stage_is_rejected(self) -> None:
        for call_index, expected_calls in ((0, 1), (1, 2)):
            with self.subTest(call_index=call_index):
                result = self.run_shim(
                    ("review", "--base", "HEAD"),
                    mutate_on_call=call_index,
                    mutate_path=self.overlay,
                )
                self.assertEqual(0, result.returncode, result.stderr.decode())
                self.assertIn(b"- [P1]", result.stdout)
                self.assertEqual(expected_calls, len(self.read_traces()))
                self.overlay.write_bytes(b"OVERLAY DUTIES\n")

    def test_review_rejects_missing_duplicate_or_conflicting_targets(self) -> None:
        invalid = (
            ("review",),
            ("review", "--base", "HEAD", "--base", "HEAD~1"),
            ("review", "--base", "HEAD", "--commit", "deadbeef"),
            ("review", "--base", "HEAD", "--uncommitted"),
            ("review", "--base", "HEAD", "first", "second"),
        )
        for arguments in invalid:
            with self.subTest(arguments=arguments):
                result = self.run_shim(arguments)
                self.assertNotEqual(0, result.returncode)
                self.assertFalse(self.trace.exists())

    def test_review_replays_failed_codex_output_and_preserves_status(self) -> None:
        result = self.run_shim(
            ("review", "--base", "HEAD"),
            output="transport failed\n",
            exit_status=9,
        )

        self.assertEqual(9, result.returncode)
        self.assertEqual(b"transport failed\n", result.stdout)

    def test_review_appends_p1_when_the_footer_is_missing(self) -> None:
        result = self.run_shim(
            ("review", "--base", "HEAD"), output="No findings.\n"
        )

        self.assertEqual(0, result.returncode, result.stderr.decode())
        self.assertTrue(result.stdout.startswith(b"No findings.\n"))
        self.assertIn(b"- [P1]", result.stdout)

    def test_context_id_is_not_passed_in_argv_stdin_or_environment(self) -> None:
        result = self.run_shim(("review", "--base", "HEAD"))

        self.assertEqual(0, result.returncode, result.stderr.decode())
        context_id = json.loads(
            (self.project / ".humanize/gerrit-review/context.json").read_text()
        )["context_id"]
        trace = self.read_trace()
        exposed = json.dumps(trace, sort_keys=True)
        self.assertNotIn(context_id, exposed)
        self.assertEqual(
            {
                "GCC_REVIEW_GATE_CONFIG": str(self.config),
                "GCC_REVIEW_REAL_CODEX": str(self.fake_codex),
            },
            trace["shim_environment"],
        )

    def test_review_builds_and_acknowledges_a_mandatory_experience(self) -> None:
        experience_id = self.install_mandatory_experience()

        result = self.run_shim(("review", "--base", "HEAD"))

        self.assertEqual(0, result.returncode, result.stderr.decode())
        context = json.loads(
            (self.project / ".humanize/gerrit-review/context.json").read_text()
        )
        self.assertEqual(
            [experience_id], context["acknowledgement"]["required_experience_ids"]
        )
        self.assertIn(
            f"GERRIT_EXPERIENCES_CHECKED: {experience_id}".encode(), result.stdout
        )
        markdown = (self.project / ".humanize/gerrit-review/context.md").read_text()
        self.assertIn("## Project Taste", markdown)
        self.assertIn("explicit_invariants", markdown)

    def test_review_blocks_a_digest_mismatched_overlay_before_real_codex(self) -> None:
        self.overlay.write_text("tampered overlay\n")

        result = self.run_shim(("review", "--base", "HEAD"))

        self.assertEqual(2, result.returncode)
        self.assertIn(b"overlay digest does not match", result.stderr)
        self.assertFalse(self.trace.exists())

    def test_gcc_wrapper_consumes_config_and_preserves_humanize_arguments(self) -> None:
        wrapper, _ = self.prepare_wrapper_snapshot()
        arguments = (
            "--session-id",
            "session value",
            "--config",
            str(self.config),
            "--project-root",
            str(self.project),
            "--json",
        )

        result = self.run_wrapper(wrapper, arguments, mode="none")

        self.assertEqual(0, result.returncode, result.stderr.decode())
        self.assertEqual(b"humanize passthrough\n", result.stdout)
        self.assertEqual(
            [
                b"--session-id",
                b"session value",
                b"--project-root",
                os.fsencode(self.project),
                b"--json",
            ],
            self.humanize_args.read_bytes().rstrip(b"\0").split(b"\0"),
        )

    def test_gcc_wrapper_does_not_consume_config_spelling_as_an_option_value(self) -> None:
        wrapper, _ = self.prepare_wrapper_snapshot()

        result = self.run_wrapper(
            wrapper,
            (
                "--transcript-path",
                "--config",
                "--config",
                str(self.config),
            ),
            mode="none",
        )

        self.assertEqual(0, result.returncode, result.stderr.decode())
        self.assertEqual(
            [b"--transcript-path", b"--config"],
            self.humanize_args.read_bytes().rstrip(b"\0").split(b"\0"),
        )

    def test_gcc_wrapper_blocks_invalid_config_before_humanize(self) -> None:
        wrapper, _ = self.prepare_wrapper_snapshot()
        self.overlay.write_text("tampered overlay\n")

        result = self.run_wrapper(
            wrapper, ("--config", str(self.config)), mode="none"
        )

        self.assertEqual(20, result.returncode)
        self.assertFalse(self.humanize_args.exists())
        self.assertFalse(self.trace.exists())

    def test_gcc_wrapper_activates_shim_without_modifying_humanize(self) -> None:
        wrapper, humanize_before = self.prepare_wrapper_snapshot()

        result = self.run_wrapper(
            wrapper,
            ("--config", str(self.config), "--project-root", str(self.project)),
            mode="review",
        )

        self.assertEqual(0, result.returncode, result.stderr.decode())
        self.assertEqual(self.expected_review_output(), result.stdout)
        active_codex = Path(self.humanize_codex.read_text().strip())
        self.assertNotEqual(self.fake_codex.resolve(), active_codex.resolve())
        self.assertTrue(str(active_codex).startswith(str(self.xdg)))
        humanize = (
            self.home / ".agents/skills/humanize/scripts/rlcr-stop-gate.sh"
        )
        self.assertEqual(humanize_before, humanize.read_bytes())

    def test_normal_gcc_humanize_round_enables_two_stage_review_by_default(
        self,
    ) -> None:
        wrapper, humanize_before = self.prepare_wrapper_snapshot()

        result = self.run_wrapper(
            wrapper,
            ("--project-root", str(self.project)),
            mode="review",
        )

        self.assertEqual(0, result.returncode, result.stderr.decode())
        self.assertEqual(self.expected_review_output(), result.stdout)
        traces = self.read_traces()
        self.assertEqual(2, len(traces))
        self.assertFalse(traces[0]["context_readable"])
        self.assertTrue(traces[1]["context_readable"])
        audits = self.read_gate_audits()
        self.assertEqual(1, len(audits))
        self.assertEqual(2, audits[0]["schema_version"])
        self.assertEqual("accepted", audits[0]["result"])
        humanize = (
            self.home / ".agents/skills/humanize/scripts/rlcr-stop-gate.sh"
        )
        self.assertEqual(humanize_before, humanize.read_bytes())

    def test_gcc_wrapper_exposes_gate_p1_and_nonreview_passthrough(self) -> None:
        wrapper, _ = self.prepare_wrapper_snapshot()
        missing = self.run_wrapper(
            wrapper,
            ("--config", str(self.config)),
            mode="review",
            output="No findings.\n",
        )
        self.assertEqual(0, missing.returncode, missing.stderr.decode())
        self.assertIn(b"- [P1]", missing.stdout)

        passthrough = self.run_wrapper(
            wrapper,
            ("--config", str(self.config)),
            mode="exec",
            output="exec output\n",
            exit_status=7,
        )
        self.assertEqual(7, passthrough.returncode)
        self.assertEqual(b"exec output\n", passthrough.stdout)
        self.assertEqual(["exec", "--flag", "value"], self.read_trace()["argv"])


class CanonicalReviewGateConfigTests(unittest.TestCase):
    def test_repository_config_is_bound_to_the_published_snapshot(self) -> None:
        from scripts.review_gate import _load_review_gate_config

        repository = Path(__file__).resolve().parents[1]
        config = _load_review_gate_config(
            repository / "review-config/gerrit-review-gate.json"
        )

        self.assertEqual(2113, len(config["intents"]))
        self.assertEqual(1965, len(config["experiences"]))
        self.assertEqual("external-gcc", config["target"]["project"])
        self.assertEqual(0, config["target"]["change_number"])


if __name__ == "__main__":
    unittest.main()
