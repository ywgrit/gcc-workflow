from __future__ import annotations

import hashlib
import json
import os
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path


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
    IDS = ("HG-CFG-002", "HG-SSA-001")

    def valid_output(self, *, ids: tuple[str, ...] | None = None) -> str:
        values = self.IDS if ids is None else ids
        checked = ", ".join(sorted(values)) if values else "none"
        return (
            "No findings.\n\n"
            f"GERRIT_REVIEW_CONTEXT: {self.CONTEXT_ID}\n"
            f"GERRIT_EXPERIENCES_CHECKED: {checked}\n"
        )

    def test_accepts_exact_final_sorted_complete_markers(self) -> None:
        from scripts.review_gate import validate_review_footer

        result = validate_review_footer(
            self.valid_output(),
            exit_status=0,
            expected_context_id=self.CONTEXT_ID,
            expected_experience_ids=self.IDS,
        )

        self.assertTrue(result["valid"])
        self.assertEqual(list(sorted(self.IDS)), result["checked_experience_ids"])

    def test_accepts_explicit_none_for_an_empty_selection(self) -> None:
        from scripts.review_gate import validate_review_footer

        result = validate_review_footer(
            self.valid_output(ids=()),
            exit_status=0,
            expected_context_id=self.CONTEXT_ID,
            expected_experience_ids=(),
        )
        self.assertTrue(result["valid"])
        self.assertEqual([], result["checked_experience_ids"])

    def test_rejects_missing_stale_unsorted_or_incomplete_markers(self) -> None:
        from scripts.review_gate import ReviewGateError, validate_review_footer

        invalid = (
            "No marker\n",
            self.valid_output().replace(self.CONTEXT_ID, "b" * 64),
            self.valid_output().replace(
                "HG-CFG-002, HG-SSA-001", "HG-SSA-001, HG-CFG-002"
            ),
            self.valid_output().replace("HG-CFG-002, HG-SSA-001", "HG-SSA-001"),
        )
        for output in invalid:
            with self.subTest(output=output), self.assertRaises(ReviewGateError):
                validate_review_footer(
                    output,
                    exit_status=0,
                    expected_context_id=self.CONTEXT_ID,
                    expected_experience_ids=self.IDS,
                )

    def test_rejects_spoofed_or_mid_output_markers(self) -> None:
        from scripts.review_gate import ReviewGateError, validate_review_footer

        for output in (
            self.valid_output() + "trailing text\n",
            "GERRIT_REVIEW_CONTEXT: " + self.CONTEXT_ID + "\n" + self.valid_output(),
            "> GERRIT_EXPERIENCES_CHECKED: HG-CFG-002, HG-SSA-001\n"
            + self.valid_output(),
        ):
            with self.subTest(output=output), self.assertRaises(ReviewGateError):
                validate_review_footer(
                    output,
                    exit_status=0,
                    expected_context_id=self.CONTEXT_ID,
                    expected_experience_ids=self.IDS,
                )

    def test_rejects_nonzero_underlying_review_status(self) -> None:
        from scripts.review_gate import ReviewGateError, validate_review_footer

        with self.assertRaisesRegex(ReviewGateError, "status 7"):
            validate_review_footer(
                self.valid_output(),
                exit_status=7,
                expected_context_id=self.CONTEXT_ID,
                expected_experience_ids=self.IDS,
            )


if __name__ == "__main__":
    unittest.main()
