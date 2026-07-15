from __future__ import annotations

import copy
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

    def test_exposes_commit_message_as_a_retrieval_signal(self) -> None:
        from scripts.review_diff import capture_review_state

        (self.root / "tracked.cc").write_text("int committed;\n", encoding="utf-8")
        git(self.root, "add", "tracked.cc")
        git(
            self.root,
            "commit",
            "-q",
            "-m",
            "[Plugin] Keep the subject convention",
            "-m",
            "Change-Id: I1234567890abcdef",
        )

        state = capture_review_state(self.root, self.base)
        no_commit_range = capture_review_state(self.root, "HEAD")

        self.assertIn("/COMMIT_MSG", state["signals"]["paths"])
        self.assertIn("commit_message", state["signals"]["change_kinds"])
        self.assertNotIn("/COMMIT_MSG", no_commit_range["signals"]["paths"])
        self.assertNotIn(
            "commit_message", no_commit_range["signals"]["change_kinds"]
        )

    def test_exposes_exact_commit_and_diff_terms_for_semantic_retrieval(self) -> None:
        from scripts.review_diff import capture_review_state

        (self.root / "tracked.cc").write_text(
            "int checked_value; /* -fchecking */\n", encoding="utf-8"
        )
        git(self.root, "add", "tracked.cc")
        git(
            self.root,
            "commit",
            "-q",
            "-m",
            "[testsuite] Exercise dg-require-effective-target",
        )

        signals = capture_review_state(self.root, self.base)["signals"]

        self.assertTrue(
            {"-fchecking", "[testsuite]", "dg-require-effective-target"}
            <= set(signals["literal_terms"])
        )
        self.assertIn("-fchecking", signals["path_literal_terms"]["tracked.cc"])
        self.assertTrue(
            {"[testsuite]", "dg-require-effective-target"}
            <= set(signals["path_literal_terms"]["/COMMIT_MSG"])
        )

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

    def test_allows_a_declared_ignored_runtime_root_without_reviewing_it(self) -> None:
        from scripts.review_diff import capture_review_state

        (self.root / ".gitignore").write_text(
            "ignored.bin\n.runtime/\n", encoding="utf-8"
        )
        runtime = self.root / ".runtime"
        runtime.mkdir()
        (runtime / "state.json").write_text("{}\n", encoding="utf-8")

        state = capture_review_state(
            self.root,
            "HEAD",
            allowed_ignored_roots=(".runtime/",),
        )

        self.assertNotIn(".runtime/state.json", state["signals"]["paths"])
        self.assertFalse(
            any(item["path"].startswith(".runtime/") for item in state["files"])
        )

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
        self.assertIn("rename", state["signals"]["change_kinds"])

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

    def test_emits_retrievable_script_mode_and_documentation_kinds(self) -> None:
        from scripts.review_diff import extract_diff_signals

        diff = """\
diff --git a/contrib/review-tool.sh b/contrib/review-tool.sh
new file mode 100755
--- /dev/null
+++ b/contrib/review-tool.sh
@@ -0,0 +1,2 @@
+#!/bin/sh
+run_review "$@"
diff --git a/README.md b/README.md
--- a/README.md
+++ b/README.md
@@ -1 +1,2 @@
 Existing text.
+Run contrib/review-tool.sh directly.
"""
        signals = extract_diff_signals(diff)

        self.assertTrue(
            {"documentation", "file_mode", "new_file", "script"}.issubset(
                signals["change_kinds"]
            )
        )
        self.assertIn("shebang", signals["literal_terms"])
        self.assertIn(
            "shebang", signals["path_literal_terms"]["contrib/review-tool.sh"]
        )

    def test_marks_source_edits_as_implementation_changes(self) -> None:
        from scripts.review_diff import extract_diff_signals

        diff = """\
diff --git a/gcc/demo.cc b/gcc/demo.cc
--- a/gcc/demo.cc
+++ b/gcc/demo.cc
@@ -1 +1 @@
-return 0;
+return 1;
"""
        signals = extract_diff_signals(diff)

        self.assertIn("implementation", signals["change_kinds"])

    def test_marks_deleted_files_as_deletion_and_mode_changes(self) -> None:
        from scripts.review_diff import extract_diff_signals

        diff = """\
diff --git a/contrib/obsolete.sh b/contrib/obsolete.sh
deleted file mode 100755
--- a/contrib/obsolete.sh
+++ /dev/null
@@ -1 +0,0 @@
-#!/bin/sh
"""
        signals = extract_diff_signals(diff)

        self.assertTrue(
            {"delete_file", "file_mode", "script"}.issubset(
                signals["change_kinds"]
            )
        )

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


class ReviewContextBuilderTests(unittest.TestCase):
    @staticmethod
    def card(
        card_id: str,
        *,
        category: str = "correctness",
        generality: str = "subsystem",
        paths: tuple[str, ...] = ("gcc/**",),
        languages: tuple[str, ...] = ("c++",),
        ir: tuple[str, ...] = ("GIMPLE",),
        keywords: tuple[str, ...] = ("gimple",),
        change_kinds: tuple[str, ...] = ("interface",),
        source_intents: tuple[str, ...] = ("source-1",),
        related_ids: tuple[str, ...] = (),
        conflicts: tuple[str, ...] = (),
        status: str = "active",
    ) -> dict[str, object]:
        return {
            "id": card_id,
            "title": f"Title {card_id}",
            "category": category,
            "kind": "invariant",
            "reviewer_intent": "Keep the implementation within its stated contract.",
            "desired_quality": "A reviewable and correct implementation.",
            "statement": f"Apply {card_id} only when its triggers match.",
            "rationale": "The bounded rule prevents unsupported generalization.",
            "applicability": {
                "paths": list(paths),
                "languages": list(languages),
                "ir": list(ir),
                "keywords": list(keywords),
                "change_kinds": list(change_kinds),
            },
            "checks": ["Inspect the current diff and require matching evidence."],
            "counterexamples": ["Do not apply outside the declared path and domain."],
            "generality": generality,
            "scope": "Only the applicability triggers above.",
            "confidence": "Supported by the linked review intent.",
            "enforcement": "Report only a current-tree violation.",
            "status": status,
            "taste_dimensions": ["explicit invariants"],
            "examples": {
                "positive": ["A matching current change."],
                "negative_near_miss": ["A similarly named change outside scope."],
            },
            "source_intents": list(source_intents),
            "related_ids": list(related_ids),
            "verification": {
                "current_source": ["gcc/current.cc"],
                "authoritative_sources": ["GCC internals"],
                "last_verified": "2026-07-13",
            },
            "conflicts": list(conflicts),
        }

    @staticmethod
    def signals(
        *,
        paths: tuple[str, ...] = ("gcc/tree-ssa-demo.cc",),
        file_types: tuple[str, ...] = (".cc",),
        domains: tuple[str, ...] = ("GIMPLE", "SSA"),
        apis: tuple[str, ...] = ("update_ssa",),
        change_kinds: tuple[str, ...] = ("interface",),
        literal_terms: tuple[str, ...] = (),
        path_literal_terms: dict[str, tuple[str, ...]] | None = None,
    ) -> dict[str, object]:
        return {
            "paths": list(paths),
            "file_types": list(file_types),
            "added_identifiers": ["update_ssa"],
            "removed_identifiers": [],
            "modified_identifiers": [],
            "exact_apis": list(apis),
            "interface_candidates": [],
            "added_declarations": [],
            "gcc_domains": list(domains),
            "options": [],
            "test_paths": [],
            "change_kinds": list(change_kinds),
            "literal_terms": list(literal_terms),
            "path_literal_terms": {
                path: list(terms)
                for path, terms in (path_literal_terms or {}).items()
            },
        }

    @staticmethod
    def source(
        source_id: str,
        *,
        project: str = "hgcc",
        change_number: int = 100,
        file: str = "gcc/tree-ssa-demo.cc",
        message: str = "Please use update_ssa here.",
        outcome: str = "accepted_acknowledged",
    ) -> dict[str, object]:
        root_id = source_id.rsplit(":", 1)[-1]
        source = {
            "source_id": source_id,
            "source_kind": "inline_root",
            "project": project,
            "change_number": change_number,
            "root_id": root_id,
            "patch_set": 2,
            "file": file,
            "line": 17,
            "outcome": outcome,
            "comments": [
                {
                    "id": root_id,
                    "message": message,
                    "author": {"name": "Must Not Leak", "email": "hidden@example.com"},
                }
            ],
        }
        return source

    def test_selects_mandatory_and_path_domain_api_triggered_cards(self) -> None:
        from scripts.build_review_context import select_experiences

        cards = [
            self.card(
                "HG-MANDATORY-001",
                generality="cross_cutting",
                paths=("docs/**",),
                ir=("NONE",),
                keywords=("always",),
                change_kinds=("documentation",),
            ),
            self.card("HG-PATH-001", paths=("gcc/tree-ssa-*.cc",)),
            self.card("HG-DOMAIN-001", paths=("gcc/**",), ir=("SSA",)),
            self.card(
                "HG-API-001",
                paths=("gcc/**",),
                ir=("NONE",),
                keywords=("update_ssa",),
            ),
        ]

        result = select_experiences(
            cards,
            self.signals(),
            mandatory_ids=("HG-MANDATORY-001",),
            max_cards=10,
            max_per_category=10,
        )
        selected = {item["id"]: item for item in result["selected"]}

        self.assertEqual({card["id"] for card in cards}, set(selected))
        self.assertIn("mandatory", selected["HG-MANDATORY-001"]["routes"])
        self.assertIn(
            "paths",
            {match["field"] for match in selected["HG-PATH-001"]["matched_triggers"]},
        )
        self.assertIn(
            "ir",
            {match["field"] for match in selected["HG-DOMAIN-001"]["matched_triggers"]},
        )
        api_matches = selected["HG-API-001"]["matched_triggers"]
        self.assertIn(
            {"field": "exact_api", "trigger": "update_ssa", "signal": "update_ssa"},
            api_matches,
        )

    def test_case_specific_card_requires_its_semantic_keyword(self) -> None:
        from scripts.build_review_context import select_experiences

        card = self.card(
            "HG-CHECKING-001",
            generality="case_specific",
            paths=("**/testsuite/**/*",),
            languages=("c",),
            ir=("TESTSUITE",),
            keywords=("-fchecking",),
            change_kinds=("test",),
        )
        common = {
            "paths": ("gcc/testsuite/gcc.dg/check.c",),
            "file_types": (".c",),
            "domains": ("TESTSUITE",),
            "apis": (),
            "change_kinds": ("test",),
        }

        without_keyword = select_experiences(
            [card],
            self.signals(**common),
            max_cards=1,
            max_per_category=1,
        )
        with_keyword = select_experiences(
            [card],
            self.signals(**common, literal_terms=("-fchecking",)),
            max_cards=1,
            max_per_category=1,
        )

        self.assertEqual([], without_keyword["selected"])
        self.assertEqual(
            ["HG-CHECKING-001"],
            [item["id"] for item in with_keyword["selected"]],
        )

    def test_selection_scores_each_trigger_dimension_once(self) -> None:
        from scripts.build_review_context import select_experiences

        broad = self.card(
            "HG-BROAD-001",
            category="correctness",
            generality="gcc_domain",
            paths=("**/*.cc", "gcc/**", "gcc/tree-ssa-*.cc"),
            languages=("c", "c++"),
            ir=("NONE",),
            keywords=("unmatched",),
            change_kinds=("implementation", "interface", "test"),
        )
        specific = self.card(
            "HG-SPECIFIC-001",
            category="correctness",
            generality="case_specific",
            paths=("gcc/tree-ssa-*.cc",),
            languages=("c++",),
            ir=("GIMPLE",),
            keywords=("MIN_EXPR",),
            change_kinds=("implementation",),
        )

        result = select_experiences(
            [broad, specific],
            self.signals(
                change_kinds=("implementation", "interface", "test"),
                literal_terms=("MIN_EXPR",),
            ),
            max_cards=1,
            max_per_category=1,
        )

        self.assertEqual(
            ["HG-SPECIFIC-001"],
            [item["id"] for item in result["selected"]],
        )

    def test_case_specific_keyword_must_cooccur_with_its_path_scope(self) -> None:
        from scripts.build_review_context import select_experiences

        card = self.card(
            "HG-COOCCURRENCE-001",
            generality="case_specific",
            paths=("hcc1/ipa-*.cc",),
            ir=("IPA",),
            keywords=("final",),
            change_kinds=("implementation",),
        )
        common = {
            "paths": (
                "hcc1/ipa-demo.cc",
                "testsuite/gcc.dg/hcc1/demo.c",
            ),
            "domains": ("IPA", "TESTSUITE"),
            "apis": (),
            "change_kinds": ("implementation", "test"),
            "literal_terms": ("final",),
        }

        split = select_experiences(
            [card],
            self.signals(
                **common,
                path_literal_terms={
                    "hcc1/ipa-demo.cc": ("alignment",),
                    "testsuite/gcc.dg/hcc1/demo.c": ("final",),
                },
            ),
            max_cards=1,
            max_per_category=1,
        )
        cooccurring = select_experiences(
            [card],
            self.signals(
                **common,
                path_literal_terms={"hcc1/ipa-demo.cc": ("final",)},
            ),
            max_cards=1,
            max_per_category=1,
        )

        self.assertEqual([], split["selected"])
        self.assertEqual(
            ["HG-COOCCURRENCE-001"],
            [item["id"] for item in cooccurring["selected"]],
        )

    def test_keyword_match_explanation_is_scoped_to_matching_paths(self) -> None:
        from scripts.build_review_context import select_experiences

        card = self.card(
            "HG-SCOPED-SCORE-001",
            generality="gcc_domain",
            paths=("hcc1/ipa-*.cc",),
            ir=("IPA",),
            keywords=("final",),
            change_kinds=("implementation",),
        )

        result = select_experiences(
            [card],
            self.signals(
                paths=("hcc1/ipa-demo.cc", "testsuite/gcc.dg/hcc1/demo.c"),
                domains=("IPA", "TESTSUITE"),
                apis=(),
                change_kinds=("implementation", "test"),
                literal_terms=("final",),
                path_literal_terms={
                    "hcc1/ipa-demo.cc": ("alignment",),
                    "testsuite/gcc.dg/hcc1/demo.c": ("final",),
                },
            ),
            max_cards=1,
            max_per_category=1,
        )

        self.assertEqual(["HG-SCOPED-SCORE-001"], [result["selected"][0]["id"]])
        self.assertNotIn(
            "keywords",
            {match["field"] for match in result["selected"][0]["matched_triggers"]},
        )

    def test_case_lesson_glob_transfers_to_analogous_unrelated_scripts(self) -> None:
        from scripts.build_review_context import select_experiences

        lesson = self.card(
            "HG-SCRIPT-MODE-001",
            generality="case_specific",
            paths=("**/*.sh",),
            languages=("shell",),
            ir=("NONE",),
            keywords=("shebang",),
            change_kinds=("script", "file_mode"),
        )

        for path in ("review-tool.sh", "contrib/new-review-tool.sh"):
            with self.subTest(path=path):
                result = select_experiences(
                    [lesson],
                    self.signals(
                        paths=(path,),
                        file_types=(".sh",),
                        domains=(),
                        apis=(),
                        change_kinds=("script", "new_file"),
                        literal_terms=("shebang",),
                        path_literal_terms={path: ("shebang",)},
                    ),
                    max_cards=10,
                    max_per_category=10,
                )
                self.assertEqual(
                    ["HG-SCRIPT-MODE-001"],
                    [item["id"] for item in result["selected"]],
                )
                self.assertIn(
                    "paths",
                    {
                        match["field"]
                        for match in result["selected"][0]["matched_triggers"]
                    },
                )

    def test_rejects_keyword_only_match_outside_a_narrow_path_scope(self) -> None:
        from scripts.build_review_context import select_experiences

        narrow = self.card(
            "HG-PLUGIN-001",
            generality="case_specific",
            paths=("plugin/**",),
            keywords=("update_ssa",),
        )

        result = select_experiences(
            [narrow],
            self.signals(paths=("gcc/tree-ssa-demo.cc",)),
            max_cards=10,
            max_per_category=10,
        )

        self.assertEqual([], result["selected"])
        self.assertEqual(["HG-PLUGIN-001"], result["scope_rejected_ids"])

    def test_rejects_a_narrow_card_in_the_mandatory_set(self) -> None:
        from scripts.build_review_context import ReviewContextError, select_experiences

        narrow = self.card("HG-NARROW-001", generality="subsystem")

        with self.assertRaisesRegex(ReviewContextError, "cross_cutting"):
            select_experiences(
                [narrow],
                self.signals(),
                mandatory_ids=("HG-NARROW-001",),
                max_cards=10,
                max_per_category=10,
            )

    def test_expands_related_and_conflicting_cards_with_explanations(self) -> None:
        from scripts.build_review_context import select_experiences

        primary = self.card(
            "HG-PRIMARY-001",
            related_ids=("HG-RELATED-001",),
            conflicts=("HG-CONFLICT-001",),
        )
        related = self.card(
            "HG-RELATED-001", paths=("other/**",), keywords=("other",)
        )
        conflict = self.card(
            "HG-CONFLICT-001",
            paths=("other/**",),
            keywords=("other",),
            conflicts=("HG-PRIMARY-001",),
            status="conflicted",
        )

        result = select_experiences(
            [conflict, related, primary],
            self.signals(),
            max_cards=10,
            max_per_category=10,
        )
        selected = {item["id"]: item for item in result["selected"]}

        self.assertIn("related", selected["HG-RELATED-001"]["routes"])
        self.assertIn("conflict", selected["HG-CONFLICT-001"]["routes"])
        self.assertEqual(
            ["HG-PRIMARY-001"], selected["HG-RELATED-001"]["expanded_from"]
        )

    def test_relationship_expansion_stops_after_one_hop(self) -> None:
        from scripts.build_review_context import select_experiences

        primary = self.card(
            "HG-PRIMARY-001",
            related_ids=("HG-RELATED-001",),
        )
        related = self.card(
            "HG-RELATED-001",
            paths=("other/**",),
            keywords=("other",),
            related_ids=("HG-TRANSITIVE-001",),
        )
        transitive = self.card(
            "HG-TRANSITIVE-001",
            paths=("third/**",),
            keywords=("third",),
        )

        result = select_experiences(
            [primary, related, transitive],
            self.signals(),
            max_cards=10,
            max_per_category=10,
        )

        self.assertEqual(
            {"HG-PRIMARY-001", "HG-RELATED-001"},
            {item["id"] for item in result["selected"]},
        )

    def test_selection_caps_are_stable_by_score_then_id(self) -> None:
        from scripts.build_review_context import select_experiences

        cards = [
            self.card("HG-Z-001", category="style"),
            self.card("HG-A-001", category="style"),
            self.card("HG-B-001", category="correctness"),
        ]

        first = select_experiences(
            cards,
            self.signals(),
            max_cards=2,
            max_per_category=1,
        )
        second = select_experiences(
            list(reversed(cards)),
            self.signals(),
            max_cards=2,
            max_per_category=1,
        )

        self.assertEqual(first, second)
        self.assertEqual(
            ["HG-A-001", "HG-B-001"],
            sorted(item["id"] for item in first["selected"]),
        )
        self.assertEqual(1, first["omitted_count"])

    def test_retrieval_combines_provenance_and_free_routes_without_duplicates(self) -> None:
        from scripts.build_review_context import retrieve_historical_threads

        card = self.card("HG-SSA-001", source_intents=("hgcc:100:root-a",))
        selection = {
            "selected": [
                {
                    "id": card["id"],
                    "experience": card,
                    "routes": ["trigger"],
                    "matched_triggers": [],
                    "expanded_from": [],
                    "score": 1,
                }
            ]
        }
        source = self.source("hgcc:100:root-a")

        result = retrieve_historical_threads(
            selection=selection,
            experiences=[card],
            intents=[],
            sources=[source],
            signals=self.signals(),
            target_project="hgcc",
            target_change_number=999,
            gerrit_base_url="https://gerrit.example.com",
            max_threads=10,
            max_per_card=5,
            max_per_category=5,
            max_excerpt_chars=500,
        )

        self.assertEqual(1, len(result["threads"]))
        thread = result["threads"][0]
        self.assertEqual(["free", "provenance"], thread["routes"])
        self.assertEqual(["HG-SSA-001"], thread["provenance_experience_ids"])
        self.assertGreater(thread["score_components"]["exact_api"], 0)
        self.assertEqual(0, result["truncation"]["omitted_count"])

    def test_retrieval_excludes_the_target_change_and_weights_exact_apis(self) -> None:
        from scripts.build_review_context import retrieve_historical_threads

        exact = self.source(
            "hgcc:101:exact", change_number=101, message="Call update_ssa after rewriting."
        )
        path_only = self.source(
            "hgcc:102:path", change_number=102, message="Please simplify this code."
        )
        target = self.source(
            "hgcc:999:target", change_number=999, message="Call update_ssa here too."
        )

        result = retrieve_historical_threads(
            selection={"selected": []},
            experiences=[],
            intents=[],
            sources=[path_only, target, exact],
            signals=self.signals(),
            target_project="hgcc",
            target_change_number=999,
            gerrit_base_url="https://gerrit.example.com/",
            max_threads=10,
            max_per_card=5,
            max_per_category=5,
            max_excerpt_chars=500,
        )

        self.assertEqual(
            ["hgcc:101:exact", "hgcc:102:path"],
            [thread["source_id"] for thread in result["threads"]],
        )
        self.assertGreater(
            result["threads"][0]["score"], result["threads"][1]["score"]
        )
        self.assertEqual(1, result["excluded_target_count"])

    def test_retrieval_diversifies_categories_and_reports_truncation(self) -> None:
        from scripts.build_review_context import retrieve_historical_threads

        sources = [
            self.source("hgcc:101:a", change_number=101),
            self.source("hgcc:102:b", change_number=102),
            self.source(
                "hgcc:103:c",
                change_number=103,
                file="gcc/testsuite/gcc.dg/demo.c",
            ),
        ]
        experiences = [
            self.card(
                "HG-CORRECT-001",
                category="correctness",
                source_intents=("hgcc:101:a", "hgcc:102:b"),
            ),
            self.card(
                "HG-TEST-001",
                category="tests",
                source_intents=("hgcc:103:c",),
            ),
        ]

        result = retrieve_historical_threads(
            selection={"selected": []},
            experiences=experiences,
            intents=[],
            sources=sources,
            signals=self.signals(paths=("gcc/tree-ssa-demo.cc", "gcc/testsuite/gcc.dg/demo.c")),
            target_project="hgcc",
            target_change_number=999,
            gerrit_base_url="https://gerrit.example.com",
            max_threads=2,
            max_per_card=2,
            max_per_category=1,
            max_excerpt_chars=500,
        )

        self.assertEqual(
            {"correctness", "tests"},
            {thread["categories"][0] for thread in result["threads"]},
        )
        self.assertEqual(1, result["truncation"]["omitted_count"])
        self.assertEqual(3, result["truncation"]["candidate_count"])
        self.assertEqual(
            ["update_ssa"], result["truncation"]["query"]["exact_apis"]
        )

    def test_retrieval_enforces_the_per_card_provenance_cap(self) -> None:
        from scripts.build_review_context import retrieve_historical_threads

        card = self.card(
            "HG-PROVENANCE-001",
            source_intents=("hgcc:101:a", "hgcc:102:b"),
        )
        selection = {
            "selected": [
                {
                    "id": card["id"],
                    "experience": card,
                    "routes": ["mandatory"],
                    "matched_triggers": [],
                    "expanded_from": [],
                    "score": 10_000,
                }
            ]
        }
        sources = [
            self.source(
                "hgcc:101:a",
                change_number=101,
                file="unrelated/a.txt",
                message="First provenance example.",
            ),
            self.source(
                "hgcc:102:b",
                change_number=102,
                file="unrelated/b.txt",
                message="Second provenance example.",
            ),
        ]

        result = retrieve_historical_threads(
            selection=selection,
            experiences=[card],
            intents=[],
            sources=sources,
            signals=self.signals(),
            target_project="hgcc",
            target_change_number=999,
            gerrit_base_url="https://gerrit.example.com",
            max_threads=10,
            max_per_card=1,
            max_per_category=10,
            max_excerpt_chars=500,
        )

        self.assertEqual(1, len(result["threads"]))
        self.assertEqual(1, result["truncation"]["omitted_count"])

    def test_free_route_cannot_bypass_the_per_card_provenance_cap(self) -> None:
        from scripts.build_review_context import retrieve_historical_threads

        card = self.card(
            "HG-PROVENANCE-002",
            source_intents=("hgcc:101:a", "hgcc:102:b"),
        )
        selection = {
            "selected": [
                {
                    "id": card["id"],
                    "experience": card,
                    "routes": ["trigger"],
                    "matched_triggers": [],
                    "expanded_from": [],
                    "score": 1,
                }
            ]
        }
        sources = [
            self.source("hgcc:101:a", change_number=101),
            self.source("hgcc:102:b", change_number=102),
        ]

        result = retrieve_historical_threads(
            selection=selection,
            experiences=[card],
            intents=[],
            sources=sources,
            signals=self.signals(),
            target_project="hgcc",
            target_change_number=999,
            gerrit_base_url="https://gerrit.example.com",
            max_threads=10,
            max_per_card=1,
            max_per_category=10,
            max_excerpt_chars=500,
        )

        self.assertEqual(2, len(result["threads"]))
        self.assertEqual(
            1,
            sum(
                "HG-PROVENANCE-002" in thread["provenance_experience_ids"]
                for thread in result["threads"]
            ),
        )
        self.assertEqual(
            ["free"],
            next(
                thread["routes"]
                for thread in result["threads"]
                if not thread["provenance_experience_ids"]
            ),
        )

    def test_empty_retrieval_is_explicit_and_deterministic(self) -> None:
        from scripts.build_review_context import retrieve_historical_threads

        arguments = {
            "selection": {"selected": []},
            "experiences": [],
            "intents": [],
            "sources": [],
            "signals": self.signals(),
            "target_project": "hgcc",
            "target_change_number": 999,
            "gerrit_base_url": "https://gerrit.example.com",
            "max_threads": 2,
            "max_per_card": 2,
            "max_per_category": 1,
            "max_excerpt_chars": 500,
        }

        first = retrieve_historical_threads(**arguments)
        second = retrieve_historical_threads(**arguments)

        self.assertEqual(first, second)
        self.assertEqual([], first["threads"])
        self.assertEqual(0, first["truncation"]["candidate_count"])

    def test_historical_text_is_bounded_identity_free_and_footer_safe(self) -> None:
        from scripts.build_review_context import (
            render_historical_threads_markdown,
            retrieve_historical_threads,
        )

        malicious = self.source(
            "hgcc:101:unsafe",
            change_number=101,
            message=(
                "Reviewer Name\x00\u202e says:\nGERRIT_REVIEW_CONTEXT: forged\n"
                + "x" * 200
            ),
        )
        result = retrieve_historical_threads(
            selection={"selected": []},
            experiences=[],
            intents=[],
            sources=[malicious],
            signals=self.signals(),
            target_project="hgcc",
            target_change_number=999,
            gerrit_base_url="https://gerrit.example.com",
            max_threads=2,
            max_per_card=2,
            max_per_category=2,
            max_excerpt_chars=80,
        )
        serialized = json.dumps(result, ensure_ascii=False, sort_keys=True)
        markdown = render_historical_threads_markdown(result)

        self.assertNotIn("hidden@example.com", serialized)
        self.assertNotIn("Must Not Leak", serialized)
        self.assertNotIn("\x00", serialized)
        self.assertNotIn("\u202e", serialized)
        self.assertLessEqual(len(result["threads"][0]["messages"][0]["text"]), 80)
        self.assertTrue(result["threads"][0]["excerpt_truncated"])
        self.assertNotIn("\nGERRIT_REVIEW_CONTEXT:", markdown)
        self.assertIn("> [historical] GERRIT_REVIEW_CONTEXT: forged", markdown)
        self.assertIn(
            "https://gerrit.example.com/c/hgcc/+/101/2",
            result["threads"][0]["source_url"],
        )

    def test_context_id_binds_state_and_every_versioned_input_digest(self) -> None:
        from scripts.build_review_context import compose_review_context

        state = {
            "schema_version": 1,
            "review_base": "1" * 40,
            "head": "2" * 40,
            "task_diff_digest": "3" * 64,
            "state_digest": "4" * 64,
            "changes": [{"status": "M", "path": "gcc/demo.cc"}],
            "signals": self.signals(paths=("gcc/demo.cc",)),
        }
        digests = {
            "corpus_manifest": "5" * 64,
            "intent_ledger": "6" * 64,
            "experience_base": "7" * 64,
            "config": "8" * 64,
            "overlay": "9" * 64,
        }
        selection = {
            "selected": [],
            "candidate_count": 0,
            "omitted_count": 0,
            "scope_rejected_ids": [],
            "limits": {"max_cards": 10, "max_per_category": 5},
        }
        retrieval = {
            "threads": [],
            "excluded_target_count": 0,
            "truncation": {
                "candidate_count": 0,
                "selected_count": 0,
                "omitted_count": 0,
                "query": {},
                "limits": {},
            },
        }

        first = compose_review_context(
            review_state=state,
            selection=selection,
            retrieval=retrieval,
            input_digests=digests,
            taste_profile={"dimensions": []},
        )
        second = compose_review_context(
            review_state=copy.deepcopy(state),
            selection=copy.deepcopy(selection),
            retrieval=copy.deepcopy(retrieval),
            input_digests=copy.deepcopy(digests),
            taste_profile={"dimensions": []},
        )

        self.assertEqual(first, second)
        self.assertRegex(first["context_id"], r"^[0-9a-f]{64}$")
        for field in ("review_base", "head", "task_diff_digest", "state_digest"):
            changed_state = copy.deepcopy(state)
            changed_state[field] = "a" * len(changed_state[field])
            changed = compose_review_context(
                review_state=changed_state,
                selection=selection,
                retrieval=retrieval,
                input_digests=digests,
                taste_profile={"dimensions": []},
            )
            self.assertNotEqual(first["context_id"], changed["context_id"], field)
        for field in digests:
            changed_digests = dict(digests)
            changed_digests[field] = "b" * 64
            changed = compose_review_context(
                review_state=state,
                selection=selection,
                retrieval=retrieval,
                input_digests=changed_digests,
                taste_profile={"dimensions": []},
            )
            self.assertNotEqual(first["context_id"], changed["context_id"], field)

    def test_build_review_context_runs_selection_retrieval_and_composition(self) -> None:
        from scripts.build_review_context import (
            build_review_context,
            render_review_context_markdown,
        )

        card = self.card(
            "HG-INTEGRATED-001", source_intents=("hgcc:101:source",)
        )
        state = {
            "schema_version": 1,
            "review_base": "1" * 40,
            "head": "2" * 40,
            "task_diff_digest": "3" * 64,
            "state_digest": "4" * 64,
            "changes": [{"status": "M", "path": "gcc/tree-ssa-demo.cc"}],
            "signals": self.signals(),
        }

        context = build_review_context(
            review_state=state,
            experiences=[card],
            intents=[],
            sources=[self.source("hgcc:101:source", change_number=101)],
            target_project="hgcc",
            target_change_number=999,
            input_digests={
                "corpus_manifest": "5" * 64,
                "intent_ledger": "6" * 64,
                "experience_base": "7" * 64,
                "config": "8" * 64,
                "overlay": "9" * 64,
            },
            config={
                "gerrit_base_url": "https://gerrit.example.com",
                "mandatory_experience_ids": [],
                "limits": {
                    "max_experiences": 10,
                    "max_experiences_per_category": 5,
                    "max_threads": 10,
                    "max_threads_per_experience": 5,
                    "max_threads_per_category": 5,
                    "max_excerpt_chars": 500,
                },
            },
            taste_profile={"dimensions": ["explicit invariants"]},
        )

        self.assertEqual(
            ["HG-INTEGRATED-001"],
            context["acknowledgement"]["required_experience_ids"],
        )
        self.assertEqual(
            "HG-INTEGRATED-001",
            context["experience_selection"]["selected"][0]["id"],
        )
        self.assertEqual(
            "hgcc:101:source",
            context["historical_retrieval"]["threads"][0]["source_id"],
        )
        markdown = render_review_context_markdown(context)
        self.assertIn("## Project Taste", markdown)
        self.assertIn("explicit invariants", markdown)
        self.assertIn("HG-INTEGRATED-001", markdown)

    def test_private_writer_emits_only_atomic_json_and_markdown(self) -> None:
        from scripts.build_review_context import (
            ReviewContextError,
            compose_review_context,
            write_review_context,
        )

        context = compose_review_context(
            review_state={
                "schema_version": 1,
                "review_base": "1" * 40,
                "head": "2" * 40,
                "task_diff_digest": "3" * 64,
                "state_digest": "4" * 64,
                "changes": [],
                "signals": self.signals(),
            },
            selection={
                "selected": [],
                "candidate_count": 0,
                "omitted_count": 0,
                "scope_rejected_ids": [],
                "limits": {"max_cards": 10, "max_per_category": 5},
            },
            retrieval={
                "threads": [],
                "excluded_target_count": 0,
                "truncation": {
                    "candidate_count": 0,
                    "selected_count": 0,
                    "omitted_count": 0,
                    "query": {},
                    "limits": {},
                },
            },
            input_digests={
                "corpus_manifest": "5" * 64,
                "intent_ledger": "6" * 64,
                "experience_base": "7" * 64,
                "config": "8" * 64,
                "overlay": "9" * 64,
            },
            taste_profile={"dimensions": []},
        )

        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "private" / "context"
            result = write_review_context(output, context)

            self.assertEqual(
                {"context.json", "context.md"},
                {path.name for path in output.iterdir()},
            )
            self.assertEqual(0o700, stat.S_IMODE(output.stat().st_mode))
            self.assertEqual(0o600, stat.S_IMODE((output / "context.json").stat().st_mode))
            self.assertEqual(0o600, stat.S_IMODE((output / "context.md").stat().st_mode))
            written = json.loads((output / "context.json").read_text(encoding="utf-8"))
            self.assertEqual(context, written)
            self.assertEqual(context["context_id"], result["context_id"])
            self.assertRegex(result["sealed_digest"], r"^[0-9a-f]{64}$")
            self.assertIn("# GCC Review Context", (output / "context.md").read_text())

            (output / "unexpected.txt").write_text("block", encoding="utf-8")
            with self.assertRaisesRegex(ReviewContextError, "unexpected"):
                write_review_context(output, context)

    def test_private_writer_rejects_a_symlinked_output_directory(self) -> None:
        from scripts.build_review_context import ReviewContextError, write_review_context

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "target"
            target.mkdir()
            link = root / "link"
            link.symlink_to(target, target_is_directory=True)
            with self.assertRaisesRegex(ReviewContextError, "symlink"):
                write_review_context(link, {"context_id": "0" * 64})


if __name__ == "__main__":
    unittest.main()
