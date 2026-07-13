from __future__ import annotations

import hashlib
import os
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


class ReviewDiffTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        git(self.root, "init", "-q")
        git(self.root, "config", "user.name", "Review Test")
        git(self.root, "config", "user.email", "review@example.invalid")
        (self.root / ".gitignore").write_text("ignored.bin\n", encoding="utf-8")
        (self.root / "tracked.cc").write_text("int baseline;\n", encoding="utf-8")
        git(self.root, "add", ".gitignore", "tracked.cc")
        git(self.root, "commit", "-q", "-m", "baseline")
        self.base = git(self.root, "rev-parse", "HEAD")

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def test_resolves_explicit_base_and_head_to_full_commits(self) -> None:
        from scripts.review_diff import capture_review_state

        (self.root / "tracked.cc").write_text("int committed;\n", encoding="utf-8")
        git(self.root, "add", "tracked.cc")
        git(self.root, "commit", "-q", "-m", "second")
        head = git(self.root, "rev-parse", "HEAD")

        state = capture_review_state(self.root, "HEAD~1")
        head_state = capture_review_state(self.root, "HEAD")

        self.assertEqual(self.base, state["review_base"])
        self.assertEqual(head, state["head"])
        self.assertEqual(head, head_state["review_base"])
        self.assertEqual(40, len(state["review_base"]))

    def test_binds_index_and_worktree_content_separately(self) -> None:
        from scripts.review_diff import capture_review_state

        (self.root / "tracked.cc").write_text("int staged;\n", encoding="utf-8")
        git(self.root, "add", "tracked.cc")
        (self.root / "tracked.cc").write_text("int worktree;\n", encoding="utf-8")

        state = capture_review_state(self.root, "HEAD")

        self.assertNotEqual(state["index_diff_digest"], state["worktree_diff_digest"])
        self.assertIn("int staged;", state["index_diff"])
        self.assertIn("int worktree;", state["worktree_diff"])
        self.assertEqual("M", state["status"][0]["index"])
        self.assertEqual("M", state["status"][0]["worktree"])

    def test_captures_allowed_untracked_bytes_and_rejects_others(self) -> None:
        from scripts.review_diff import ReviewDiffError, capture_review_state

        payload = b"review-local evidence\n"
        (self.root / "evidence.txt").write_bytes(payload)

        with self.assertRaisesRegex(ReviewDiffError, "unexpected untracked"):
            capture_review_state(self.root, "HEAD")

        state = capture_review_state(
            self.root, "HEAD", allowed_untracked=("evidence.txt",)
        )
        entry = next(item for item in state["files"] if item["path"] == "evidence.txt")
        self.assertEqual(hashlib.sha256(payload).hexdigest(), entry["sha256"])
        self.assertEqual(len(payload), entry["size"])
        self.assertEqual("untracked", entry["source"])

        (self.root / "another.txt").write_text("not allowed\n", encoding="utf-8")
        with self.assertRaisesRegex(ReviewDiffError, "another.txt"):
            capture_review_state(
                self.root, "HEAD", allowed_untracked=("evidence.txt",)
            )

    def test_includes_allowed_untracked_source_in_task_diff_and_signals(self) -> None:
        from scripts.review_diff import capture_review_state

        source = self.root / "new-pass.cc"
        source.write_text(
            "gimple *build_untracked_stmt (tree value);\n"
            "update_ssa (TODO_update_ssa);\n",
            encoding="utf-8",
        )

        state = capture_review_state(
            self.root, "HEAD", allowed_untracked=("new-pass.cc",)
        )

        self.assertIn("+++ b/new-pass.cc", state["task_diff"])
        self.assertIn("new-pass.cc", state["signals"]["paths"])
        self.assertIn("update_ssa", state["signals"]["exact_apis"])
        self.assertIn(
            ("function", "build_untracked_stmt"),
            {
                (item["kind"], item["name"])
                for item in state["signals"]["interface_candidates"]
            },
        )

    def test_untracked_diff_signal_preserves_a_path_with_spaces(self) -> None:
        from scripts.review_diff import capture_review_state

        (self.root / "new pass.cc").write_text(
            "gimple *build_spaced_stmt (tree value);\n", encoding="utf-8"
        )

        state = capture_review_state(
            self.root, "HEAD", allowed_untracked=("new pass.cc",)
        )

        self.assertEqual(["new pass.cc"], state["signals"]["paths"])
        candidate = state["signals"]["interface_candidates"][0]
        self.assertEqual("new pass.cc", candidate["path"])

    def test_rejects_unexpected_ignored_paths(self) -> None:
        from scripts.review_diff import ReviewDiffError, capture_review_state

        (self.root / "ignored.bin").write_bytes(b"ignored")

        with self.assertRaisesRegex(ReviewDiffError, "unexpected ignored"):
            capture_review_state(self.root, "HEAD")

        state = capture_review_state(
            self.root, "HEAD", allowed_untracked=("ignored.bin",)
        )
        entry = next(item for item in state["files"] if item["path"] == "ignored.bin")
        self.assertEqual("ignored", entry["source"])

    def test_records_executable_modes_and_symlink_targets(self) -> None:
        from scripts.review_diff import capture_review_state

        script = self.root / "check.sh"
        script.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        script.chmod(0o755)
        os.symlink("check.sh", self.root / "check-link")

        state = capture_review_state(
            self.root,
            "HEAD",
            allowed_untracked=("check-link", "check.sh"),
        )
        by_path = {item["path"]: item for item in state["files"]}
        self.assertEqual("100755", by_path["check.sh"]["mode"])
        self.assertEqual("file", by_path["check.sh"]["kind"])
        self.assertEqual("120000", by_path["check-link"]["mode"])
        self.assertEqual("symlink", by_path["check-link"]["kind"])
        self.assertEqual("check.sh", by_path["check-link"]["link_target"])
        self.assertEqual(
            hashlib.sha256(b"check.sh").hexdigest(),
            by_path["check-link"]["sha256"],
        )

    def test_detects_renames_without_losing_old_or_new_path(self) -> None:
        from scripts.review_diff import capture_review_state

        git(self.root, "mv", "tracked.cc", "renamed.cc")
        state = capture_review_state(self.root, "HEAD")

        rename = next(item for item in state["changes"] if item["status"] == "R")
        self.assertEqual("tracked.cc", rename["old_path"])
        self.assertEqual("renamed.cc", rename["path"])
        self.assertGreaterEqual(rename["score"], 50)

    def test_state_is_canonical_and_changes_with_mode_only_diff(self) -> None:
        from scripts.review_diff import capture_review_state

        first = capture_review_state(self.root, "HEAD")
        second = capture_review_state(self.root, "HEAD")
        self.assertEqual(first, second)

        (self.root / "tracked.cc").chmod(0o755)
        executable = capture_review_state(self.root, "HEAD")
        self.assertNotEqual(first["state_digest"], executable["state_digest"])
        tracked = next(item for item in executable["files"] if item["path"] == "tracked.cc")
        self.assertEqual("100755", tracked["mode"])

    def test_diff_serialization_ignores_local_presentation_configuration(self) -> None:
        from scripts.review_diff import capture_review_state

        (self.root / "tracked.cc").write_text(
            "int baseline;\nint changed;\n", encoding="utf-8"
        )
        canonical = capture_review_state(self.root, "HEAD")
        git(self.root, "config", "color.ui", "always")
        git(self.root, "config", "diff.noprefix", "true")
        git(self.root, "config", "diff.context", "0")
        git(self.root, "config", "diff.algorithm", "histogram")
        git(self.root, "config", "diff.renames", "false")

        configured = capture_review_state(self.root, "HEAD")

        self.assertEqual(canonical["task_diff"], configured["task_diff"])
        self.assertEqual(canonical["task_diff_digest"], configured["task_diff_digest"])
        self.assertNotIn("\x1b", configured["task_diff"])
        self.assertIn("+++ b/tracked.cc", configured["task_diff"])

    def test_mode_capture_overrides_core_filemode_false(self) -> None:
        from scripts.review_diff import capture_review_state

        baseline = capture_review_state(self.root, "HEAD")
        git(self.root, "config", "core.fileMode", "false")
        (self.root / "tracked.cc").chmod(0o755)

        executable = capture_review_state(self.root, "HEAD")

        self.assertNotEqual(baseline["state_digest"], executable["state_digest"])
        tracked = next(item for item in executable["files"] if item["path"] == "tracked.cc")
        self.assertEqual("100755", tracked["mode"])
        self.assertIn("new mode 100755", executable["task_diff"])

    def test_extracts_gcc_domains_apis_and_narrow_interface_candidates(self) -> None:
        from scripts.review_diff import extract_diff_signals

        diff = """\
diff --git a/gcc/tree-ssa-demo.cc b/gcc/tree-ssa-demo.cc
--- a/gcc/tree-ssa-demo.cc
+++ b/gcc/tree-ssa-demo.cc
@@ -1,2 +1,9 @@
-int old_count = 0;
+#define TARGET_DEMO_HOOK hook_impl
+gimple *build_demo_stmt (tree lhs, tree rhs);
+int local_count = old_count + 1;
+update_ssa (TODO_update_ssa);
+return build_transient_stmt (lhs);
+class pass_demo : public gimple_opt_pass {};
+NEXT_PASS (pass_demo);
+/* Keep CFG and PHI nodes valid for LTO.  */
"""
        signals = extract_diff_signals(diff)

        self.assertEqual(["gcc/tree-ssa-demo.cc"], signals["paths"])
        self.assertTrue({"GIMPLE", "SSA", "CFG", "PHI", "LTO"}.issubset(signals["gcc_domains"]))
        self.assertIn("update_ssa", signals["exact_apis"])
        candidates = {
            (item["kind"], item["name"])
            for item in signals["interface_candidates"]
        }
        self.assertIn(("function", "build_demo_stmt"), candidates)
        self.assertIn(("hook", "TARGET_DEMO_HOOK"), candidates)
        self.assertIn(("pass", "pass_demo"), candidates)
        self.assertNotIn(("variable", "local_count"), candidates)
        self.assertNotIn(("function", "build_transient_stmt"), candidates)
        self.assertIn("build_transient_stmt", signals["exact_apis"])
        self.assertIn("local_count", signals["added_identifiers"])
        self.assertIn("old_count", signals["modified_identifiers"])

    def test_detects_tests_and_options_as_change_kinds(self) -> None:
        from scripts.review_diff import extract_diff_signals

        diff = """\
diff --git a/gcc/common.opt b/gcc/common.opt
--- a/gcc/common.opt
+++ b/gcc/common.opt
@@ -1 +1,2 @@
+fnew-demo
+Common Var(flag_new_demo)
diff --git a/gcc/testsuite/gcc.dg/new-demo.c b/gcc/testsuite/gcc.dg/new-demo.c
new file mode 100644
--- /dev/null
+++ b/gcc/testsuite/gcc.dg/new-demo.c
@@ -0,0 +1 @@
+/* { dg-do compile } */
"""
        signals = extract_diff_signals(diff)

        self.assertIn("option", signals["change_kinds"])
        self.assertIn("test", signals["change_kinds"])
        self.assertIn("fnew-demo", signals["options"])
        self.assertEqual(["gcc/testsuite/gcc.dg/new-demo.c"], signals["test_paths"])

    def test_distinguishes_method_and_compiler_parameter_declarations(self) -> None:
        from scripts.review_diff import extract_diff_signals

        diff = """\
diff --git a/gcc/demo-pass.cc b/gcc/demo-pass.cc
--- a/gcc/demo-pass.cc
+++ b/gcc/demo-pass.cc
@@ -1 +1,3 @@
+bool demo_pass::gate (function *fun);
+const char *option = "--param=demo-threshold";
"""
        signals = extract_diff_signals(diff)
        candidates = {
            (item["kind"], item["name"])
            for item in signals["interface_candidates"]
        }

        self.assertIn(("method", "demo_pass::gate"), candidates)
        self.assertIn(("parameter", "demo-threshold"), candidates)
        self.assertEqual(
            signals["interface_candidates"], signals["added_declarations"]
        )


if __name__ == "__main__":
    unittest.main()
