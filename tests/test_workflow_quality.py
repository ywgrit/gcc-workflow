#!/usr/bin/env python3
"""Regression checks for workflow documentation and GCCWiki integrity."""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
GCCWIKI = ROOT / "skills" / "gccwiki"
SKILLS = {
    "gccwiki": ROOT / "skills" / "gccwiki",
    "gcc-skill": ROOT / "skills" / "gcc-skill",
    "creduce-skill": ROOT / "skills" / "creduce-skill",
}


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class WorkflowQualityTests(unittest.TestCase):
    def test_operational_docs_do_not_reference_prompt_templates(self) -> None:
        docs = [
            ROOT / "README.md",
            ROOT / "docs" / "README.md",
            ROOT / "docs" / "usage-guide.md",
            ROOT / "docs" / "testing-guide.md",
            ROOT / "docs" / "workflow-design.md",
        ]
        offenders: list[str] = []
        for path in docs:
            text = read(path)
            if re.search(r"prompts/|main\.md|optimize\.md|diagnose\.md|upstream\.md", text):
                offenders.append(str(path.relative_to(ROOT)))

        self.assertEqual([], offenders)

    def test_agents_bug_triage_does_not_start_fresh_builds_by_default(self) -> None:
        text = read(ROOT / "AGENTS.md")
        lowered = text.lower()

        self.assertIn("Do not start a fresh compiler build during triage drafting", text)
        self.assertIn("If no suitable current build exists, record that as a blocker", text)
        self.assertIn("do not spend the triage session building gcc from scratch", lowered)

    def test_operational_docs_describe_canonical_skill_installation(self) -> None:
        docs = [
            ROOT / "README.md",
            ROOT / "docs" / "usage-guide.md",
        ]

        for path in docs:
            text = read(path)
            self.assertIn(".codex-config/agents/skills", text, path)
            self.assertIn(".codex-config/scripts/bootstrap.sh", text, path)
            self.assertNotIn("bootstrap-workflow.sh", text, path)
            self.assertNotIn("~/.codex/skills", text, path)

    def test_skill_entrypoints_have_valid_trigger_metadata(self) -> None:
        for name, skill_root in SKILLS.items():
            text = read(skill_root / "SKILL.md")
            match = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
            self.assertIsNotNone(match, name)

            frontmatter = yaml.safe_load(match.group(1)) or {}
            self.assertEqual({"name", "description"}, set(frontmatter), name)
            self.assertEqual(name, frontmatter["name"])
            self.assertRegex(frontmatter["name"], r"^[a-z0-9-]+$")
            self.assertTrue(frontmatter["description"].startswith("Use when"), name)
            self.assertLessEqual(
                len(frontmatter["description"]),
                500,
                f"{name} description should stay trigger-focused",
            )

    def test_skill_entrypoints_navigate_to_existing_files(self) -> None:
        prefixes_by_skill = {
            "gccwiki": ("index.md", "queries/", "references/", "wiki/", "sources/"),
            "gcc-skill": ("reference/", "helpers/"),
            "creduce-skill": ("templates/", "gcc-specific/"),
        }
        missing: list[str] = []

        for name, skill_root in SKILLS.items():
            text = read(skill_root / "SKILL.md")
            refs = re.findall(r"`([^`]+)`", text)
            for ref in refs:
                if ref == "index.md" or ref.startswith(prefixes_by_skill[name]):
                    if not (skill_root / ref).exists():
                        missing.append(f"{name}: {ref}")

        self.assertEqual([], missing)

    def test_gccwiki_skill_mentions_only_existing_page_ids(self) -> None:
        all_ids = self.gccwiki_ids()
        text = read(GCCWIKI / "SKILL.md")
        cited_ids = set(
            re.findall(
                r"`((?:pass|technique|component|convention|pattern|migration)-[A-Za-z0-9_.-]+)`",
                text,
            )
        )

        self.assertIn("technique-gsi-iteration", cited_ids)
        self.assertTrue(cited_ids)
        self.assertEqual(set(), cited_ids - all_ids)

    def test_gccwiki_skill_description_has_narrow_trigger_boundary(self) -> None:
        text = read(GCCWIKI / "SKILL.md")
        match = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
        self.assertIsNotNone(match)
        frontmatter = yaml.safe_load(match.group(1)) or {}
        description = frontmatter["description"]

        for phrase in [
            "GCC/compiler internals",
            "GCC pass development",
            "GIMPLE/RTL/IPA IR",
            "compiler implementation evidence",
        ]:
            self.assertIn(phrase, description)

        for phrase in [
            "Do not use",
            "generic programming",
            "non-compiler questions",
            "product/workflow discussion",
            "unrelated software engineering tasks",
        ]:
            self.assertIn(phrase, description)

    def test_gccwiki_skill_uses_installed_runtime_root_for_scripts(self) -> None:
        text = read(GCCWIKI / "SKILL.md")

        self.assertIn('GCCWIKI="${CODEX_HOME:-$HOME/.codex}/skills/gccwiki"', text)
        self.assertIn('sed -n \'1,220p\' "$GCCWIKI/index.md"', text)
        self.assertIn('python3 "$GCCWIKI/scripts/query.py"', text)
        self.assertIn('python3 "$GCCWIKI/scripts/grep_wiki.py"', text)
        self.assertIn('python3 "$GCCWIKI/scripts/get_page.py"', text)
        self.assertNotIn("python3 skills/gccwiki/scripts/query.py", text)
        self.assertNotIn("python3 skills/gccwiki/scripts/grep_wiki.py", text)
        self.assertNotIn("python3 skills/gccwiki/scripts/get_page.py", text)

    def test_gccwiki_skill_requires_agent_led_retrieval(self) -> None:
        text = read(GCCWIKI / "SKILL.md")

        self.assertIn("GCCWiki retrieval is agent-led and tool-assisted", text)
        self.assertIn("Do not reduce retrieval to `query.py -> answer`", text)
        self.assertIn("Do not read the whole wiki by default", text)
        self.assertIn("query.py` scans wiki pages locally, filters, scores", text)
        self.assertIn("grep_wiki.py` prints matching files, line numbers", text)
        self.assertIn("Read selected page bodies before answering", text)

    def test_gccwiki_skill_presents_retrieval_paths_as_same_level_entries(self) -> None:
        text = read(GCCWIKI / "SKILL.md")

        for heading in [
            "### Path 1: Navigation indices",
            "### Path 2: Unified search with `query.py`",
            "### Path 3: Exact text search with `grep_wiki.py`",
            "### Path 4: Fetch selected pages with `get_page.py`",
        ]:
            self.assertIn(heading, text)

        for phrase in [
            "same-level retrieval paths",
            "Use more than one path for non-trivial compiler questions",
            "navigation, query.py, and grep_wiki.py are candidate sources",
            "Only get_page.py output or direct file reads count as evidence",
            "Candidate Merge Policy",
        ]:
            self.assertIn(phrase, text)

        self.assertNotIn("Then choose the first matching navigation index", text)
        self.assertNotIn("Use for natural-language or keyword lookup when the right page is unclear", text)

    def test_gccwiki_skill_documents_query_filters(self) -> None:
        text = read(GCCWIKI / "SKILL.md")

        for option in [
            "--tag",
            "--type",
            "--ir-level",
            "--confidence",
            "--limit",
            "--compact",
            "--paths-only",
        ]:
            self.assertIn(option, text)

        for example in [
            'python3 "$GCCWIKI/scripts/query.py" --tag ssa --type technique --compact --limit 10',
            'python3 "$GCCWIKI/scripts/query.py" --ir-level gimple --type pass --compact --limit 10',
            'python3 "$GCCWIKI/scripts/query.py" --confidence verified --paths-only',
        ]:
            self.assertIn(example, text)

        for phrase in [
            "`query.py` output is a ranked candidate list",
            "compact output prints one candidate per line",
            "full output includes id, type, ir_level, confidence, tags, related, sources, and file",
            "`--paths-only` prints only wiki-relative paths",
            "`grep_wiki.py` output is exact-match evidence for locating pages",
            "grep output prints matching files, line numbers, and matching line snippets",
            "grep output is not semantic ranking",
        ]:
            self.assertIn(phrase, text)

    def test_gccwiki_navigation_indexes_resolve_and_cover_unit_pages(self) -> None:
        navigation_pages = [GCCWIKI / "index.md", *sorted((GCCWIKI / "queries").glob("*.md"))]
        unit_pages = {path.relative_to(GCCWIKI).as_posix() for path in (GCCWIKI / "wiki").rglob("*.md")}
        linked_unit_pages: set[str] = set()
        broken_links: list[str] = []

        for nav_page in navigation_pages:
            text = read(nav_page)
            for target in re.findall(r"\[[^\]]+\]\(([^)#]+)", text):
                if target.startswith(("http://", "https://")):
                    continue
                resolved = (nav_page.parent / target).resolve()
                try:
                    rel = resolved.relative_to(GCCWIKI.resolve()).as_posix()
                except ValueError:
                    broken_links.append(f"{nav_page.relative_to(ROOT)} -> {target}")
                    continue
                if not (GCCWIKI / rel).exists():
                    broken_links.append(f"{nav_page.relative_to(ROOT)} -> {target}")
                    continue
                if rel.startswith("wiki/"):
                    linked_unit_pages.add(rel)

        self.assertEqual([], broken_links)
        self.assertEqual(unit_pages, linked_unit_pages)

    def test_verify_pass_supports_build_dir_and_dump_dir(self) -> None:
        script = read(ROOT / "scripts" / "verify-pass.sh")

        self.assertIn("--build-dir DIR", script)
        self.assertIn("-B$BUILD_DIR", script)
        self.assertIn("-dumpbase", script)

    def test_verify_bug_fix_supports_build_dir(self) -> None:
        script = read(ROOT / "scripts" / "verify-bug-fix.sh")

        self.assertIn("--build-dir DIR", script)
        self.assertIn("-B$BUILD_DIR", script)

    def test_codex_trace_validator_accepts_actual_command_reads(self) -> None:
        trace = "\n".join(
            [
                '{"type":"item.completed","item":{"type":"command_execution","command":"sed -n 1,260p /home/wx/.codex/skills/gccwiki/SKILL.md","aggregated_output":"# GCCWiki","exit_code":0}}',
                '{"type":"item.completed","item":{"type":"command_execution","command":"sed -n 1,220p $GCCWIKI/index.md","aggregated_output":"# GCC Internals Knowledge Base","exit_code":0}}',
                '{"type":"item.completed","item":{"type":"command_execution","command":"python3 $GCCWIKI/scripts/query.py \\"gcc pass type\\" --compact --limit 10","aggregated_output":"[component-passes] Pass Manager Architecture","exit_code":0}}',
                '{"type":"item.completed","item":{"type":"command_execution","command":"python3 $GCCWIKI/scripts/get_page.py component-passes --follow-sources","aggregated_output":"file: wiki/components/passes.md\\n| `GIMPLE_PASS` | Tree SSA optimization | GIMPLE |","exit_code":0}}',
            ]
        )
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".jsonl") as tmp:
            tmp.write(trace)
            tmp.flush()
            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/validate-codex-trace.py",
                    tmp.name,
                    "--require-command",
                    r"gccwiki/SKILL\.md",
                    "--require-command",
                    r"\$GCCWIKI/index\.md",
                    "--require-command",
                    r"scripts/query\.py",
                    "--require-command",
                    r"get_page\.py component-passes",
                    "--require-output",
                    r"wiki/components/passes\.md",
                    "--require-output",
                    r"GIMPLE_PASS",
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_codex_trace_validator_rejects_final_answer_claims_without_commands(self) -> None:
        trace = (
            '{"type":"item.completed","item":{"type":"agent_message",'
            '"text":"I read gccwiki/SKILL.md and ran scripts/query.py."}}\n'
        )
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".jsonl") as tmp:
            tmp.write(trace)
            tmp.flush()
            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/validate-codex-trace.py",
                    tmp.name,
                    "--require-command",
                    r"gccwiki/SKILL\.md",
                    "--require-command",
                    r"scripts/query\.py",
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("missing required command", result.stdout)

    def test_codex_trace_validator_rejects_empty_page_output_when_body_required(self) -> None:
        trace = (
            '{"type":"item.completed","item":{"type":"command_execution",'
            '"command":"python3 $GCCWIKI/scripts/get_page.py component-passes",'
            '"aggregated_output":"","exit_code":0}}\n'
        )
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".jsonl") as tmp:
            tmp.write(trace)
            tmp.flush()
            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/validate-codex-trace.py",
                    tmp.name,
                    "--require-command",
                    r"get_page\.py component-passes",
                    "--require-output",
                    r"GIMPLE_PASS",
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("missing required output", result.stdout)

    def test_gcc_skill_references_existing_files(self) -> None:
        skill_root = ROOT / "skills" / "gcc-skill"
        missing: list[str] = []
        for md_file in skill_root.rglob("*.md"):
            text = read(md_file)
            refs = re.findall(r"`((?:reference|helpers)/[^`]+)`", text)
            for ref in refs:
                if not (skill_root / ref).exists():
                    missing.append(f"{md_file.relative_to(skill_root)} -> {ref}")

        self.assertEqual([], missing)

    def test_gcc_review_playbook_requires_current_evidence_and_reuse_search(self) -> None:
        skill_root = ROOT / "skills" / "gcc-skill"
        skill = read(skill_root / "SKILL.md")
        playbook_path = skill_root / "reference" / "review-playbook.md"

        self.assertTrue(playbook_path.is_file())
        self.assertIn("reference/review-playbook.md", skill)
        playbook = read(playbook_path)
        normalized = " ".join(playbook.split())
        for phrase in [
            "Current source and tests are authoritative",
            "Novelty Evidence",
            "Current callers",
            "Candidates searched",
            "Why reuse is insufficient",
            "git log -S",
            "query_gerrit_reviews.py",
            "stmt_dominates_stmt_p",
            "Historical comments are retrieval hints",
            "file and line evidence",
        ]:
            self.assertIn(phrase, normalized)

    def test_review_guidance_is_wired_into_manual_and_humanize_review(self) -> None:
        agents = read(ROOT / "AGENTS.md")
        readme = read(ROOT / "README.md")

        for text in [agents, readme]:
            lowered = text.lower()
            self.assertIn("reference/review-playbook.md", lowered)
            self.assertIn("every humanize review round", lowered)
            self.assertIn("manual review", lowered)

    def test_gerrit_grounded_review_uses_only_the_repository_owned_gate(self) -> None:
        agents = read(ROOT / "AGENTS.md")
        skill = read(ROOT / "skills/gcc-skill/SKILL.md")
        readme = read(ROOT / "README.md")
        usage = read(ROOT / "docs/usage-guide.md")

        for text in (agents, skill):
            normalized = " ".join(text.split())
            self.assertIn("helpers/gcc-rlcr-stop-gate.sh", normalized)
            self.assertIn("review-config/gerrit-review-gate.json", normalized)
            self.assertIn("every Humanize review round", normalized)
            self.assertIn("default", normalized.lower())
            self.assertIn("must not invoke the direct Humanize gate", normalized)
            self.assertIn(".humanize/gerrit-review/context.md", normalized)

        combined = " ".join((agents + skill + readme + usage).split())
        self.assertIn("Humanize source remains unchanged", combined)
        self.assertIn("direct Humanize gate bypasses", combined)
        self.assertNotIn("opted-in Humanize", combined)
        self.assertIn("Do not copy the config, overlay, or shim", combined)
        self.assertIn(
            '"$GCC_WORKFLOW_AGENTS/skills/gcc-skill/helpers/'
            'gcc-rlcr-stop-gate.sh"',
            usage,
        )
        self.assertIn('normal path does not require `--config`', usage)
        self.assertIn('--project-root "$PWD"', usage)
        self.assertNotRegex(
            usage,
            r"cp\s+.*(?:gerrit-review-gate\.json|gerrit-review-agent-overlay|"
            r"gcc-review-codex-shim)",
        )

    def test_gerrit_context_is_additive_to_the_ordinary_review(self) -> None:
        overlay = read(
            ROOT
            / "skills"
            / "gcc-skill"
            / "reference"
            / "gerrit-review-agent-overlay.md"
        )
        normalized = " ".join(overlay.split()).lower()

        self.assertIn("two passes", normalized)
        self.assertIn("ordinary correctness", normalized)
        self.assertIn("context is additive", normalized)
        self.assertIn("do not discard", normalized)

    def test_review_checklist_covers_mined_high_value_gates(self) -> None:
        checklist = read(GCCWIKI / "wiki" / "conventions" / "review-checklist.md")
        lowered = checklist.lower()

        for phrase in [
            "Existing API and redundancy",
            "Transformation legality",
            "SSA, CFG, and memory SSA",
            "Resource lifetime",
            "Positive, negative, boundary, and unsupported cases",
            "compile-time cost",
        ]:
            self.assertIn(phrase.lower(), lowered)

    def test_coding_style_matches_official_gnu_function_brace_rule(self) -> None:
        style = read(GCCWIKI / "wiki" / "conventions" / "coding-style.md")

        self.assertNotIn(
            "Opening brace on the same line as function/if/for/while", style
        )
        self.assertIn("Function definitions start in column one", style)
        self.assertIn("opening brace starts in column one", style)
        self.assertIn("https://gcc.gnu.org/codingconventions.html", style)
        self.assertIn(
            "https://www.gnu.org/prep/standards/html_node/Formatting.html", style
        )

    def test_sanitized_review_analysis_documents_complete_corpus(self) -> None:
        analysis_path = ROOT / "docs" / "gerrit-review-analysis.md"
        evaluation_path = ROOT / "docs" / "gerrit-review-evaluation.md"

        self.assertTrue(analysis_path.is_file())
        self.assertTrue(evaluation_path.is_file())
        analysis = read(analysis_path)
        normalized_analysis = " ".join(analysis.split())
        for phrase in [
            "679 changes",
            "8,236 published inline comments",
            "38,592 normalized records",
            "3,103 substantive root comments",
            "Reuse and redundancy",
            "No reviewer identities",
            "not ground truth",
        ]:
            self.assertIn(phrase, normalized_analysis)

        evaluation = read(evaluation_path)
        normalized_evaluation = " ".join(evaluation.split())
        for phrase in [
            "chronological",
            "change-level split",
            "precision",
            "recall",
            "holdout",
            "must not expose private comment text",
        ]:
            self.assertIn(phrase, normalized_evaluation)

    def test_gccwiki_validate_rejects_dead_references(self) -> None:
        result = subprocess.run(
            [sys.executable, "scripts/validate.py"],
            cwd=GCCWIKI,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_gccwiki_follow_sources_finds_gsi_sources(self) -> None:
        result = subprocess.run(
            [sys.executable, "scripts/get_page.py", "technique-gsi-iteration", "--follow-sources"],
            cwd=GCCWIKI,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("Source not found", result.stdout)

    def test_gccwiki_get_page_formats_metadata_on_separate_lines(self) -> None:
        result = subprocess.run(
            [sys.executable, "scripts/get_page.py", "technique-gsi-iteration"],
            cwd=GCCWIKI,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("# GIMPLE Statement Iteration Patterns\nid: technique-gsi-iteration", result.stdout)

    def test_gccwiki_get_page_accepts_multiple_targets(self) -> None:
        result = subprocess.run(
            [
                sys.executable,
                "scripts/get_page.py",
                "technique-gsi-iteration",
                "technique-ssa-update",
            ],
            cwd=GCCWIKI,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("id: technique-gsi-iteration", result.stdout)
        self.assertIn("id: technique-ssa-update", result.stdout)
        self.assertIn("wiki/techniques/gsi-iteration.md", result.stdout)
        self.assertIn("wiki/techniques/ssa-update.md", result.stdout)

    def test_gccwiki_query_uses_aliases(self) -> None:
        result = subprocess.run(
            [sys.executable, "scripts/query.py", "gimple_stmt_iterator", "--compact"],
            cwd=GCCWIKI,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("technique-gsi-iteration", result.stdout)

    def test_gccwiki_query_does_not_expand_aliases_by_substring(self) -> None:
        result = subprocess.run(
            [sys.executable, "scripts/query.py", "ira pass", "--compact", "--limit", "5"],
            cwd=GCCWIKI,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stdout)
        lines = result.stdout.splitlines()
        self.assertTrue(lines, result.stdout)
        self.assertIn("[pass-ira]", lines[0])
        self.assertNotIn("component-value-range", result.stdout)

    def test_gccwiki_query_routes_generic_optimization_to_onboarding_pages(self) -> None:
        result = subprocess.run(
            [sys.executable, "scripts/query.py", "how do I add my own optimization", "--compact", "--limit", "3"],
            cwd=GCCWIKI,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stdout)
        lines = result.stdout.splitlines()
        self.assertTrue(lines, result.stdout)
        self.assertIn("[component-passes]", lines[0])
        self.assertIn("technique-match-pd", result.stdout)

    def test_gccwiki_query_does_not_route_rtl_optimization_to_match_pd(self) -> None:
        result = subprocess.run(
            [
                sys.executable,
                "scripts/query.py",
                "how do i add my own optimization in rtl",
                "--type",
                "technique",
                "--compact",
                "--limit",
                "5",
            ],
            cwd=GCCWIKI,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("technique-match-pd", result.stdout)
        self.assertNotIn("technique-dom-walk", result.stdout)
        self.assertNotIn("technique-scev", result.stdout)
        self.assertNotIn("technique-gsi-iteration", result.stdout)

    def test_gccwiki_query_does_not_route_rtl_simplification_to_match_pd(self) -> None:
        result = subprocess.run(
            [
                sys.executable,
                "scripts/query.py",
                "how do I add simplification in rtl",
                "--type",
                "technique",
                "--compact",
                "--limit",
                "5",
            ],
            cwd=GCCWIKI,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("technique-match-pd", result.stdout)

    def test_gccwiki_query_keeps_gimple_technique_for_ipa_gimple_query(self) -> None:
        result = subprocess.run(
            [
                sys.executable,
                "scripts/query.py",
                "gimple statement iterator in ipa pass",
                "--type",
                "technique",
                "--compact",
                "--limit",
                "5",
            ],
            cwd=GCCWIKI,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("technique-gsi-iteration", result.stdout)

    def test_gccwiki_query_keeps_gimple_api_for_rtl_query(self) -> None:
        result = subprocess.run(
            [
                sys.executable,
                "scripts/query.py",
                "gimple_build_assign in rtl pass",
                "--type",
                "technique",
                "--compact",
                "--limit",
                "5",
            ],
            cwd=GCCWIKI,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("No results found.", result.stdout)

    def test_gccwiki_query_keeps_dom_walk_for_ipa_pass_query(self) -> None:
        result = subprocess.run(
            [
                sys.executable,
                "scripts/query.py",
                "dominator walk in ipa pass",
                "--type",
                "technique",
                "--compact",
                "--limit",
                "5",
            ],
            cwd=GCCWIKI,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("technique-dom-walk", result.stdout)

    def test_gsi_replace_description_matches_gccint_signature(self) -> None:
        page = read(GCCWIKI / "wiki" / "techniques" / "gsi-iteration.md")
        source = read(GCCWIKI / "sources" / "gccint-gimple.md")
        gccint = read(GCCWIKI / "sources" / "gccint.md")
        start = gccint.index("void gsi_replace")
        excerpt = gccint[start : start + 500]

        self.assertIn("void gsi_replace", excerpt)
        self.assertIn("update_eh_info", excerpt.lower())
        for text in (page, source):
            self.assertNotIn("return value is a new iterator", text)
            self.assertNotIn("return new iterator position", text)
            self.assertNotIn("true = update SSA", text)
            self.assertNotIn("true = release SSA operands", text)
            self.assertNotIn("true = release operands", text)
            self.assertIn("true = move EH information", text)

    def gccwiki_ids(self) -> set[str]:
        all_ids: set[str] = set()
        for md_file in GCCWIKI.rglob("*.md"):
            text = read(md_file)
            match = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
            if not match:
                continue
            frontmatter = yaml.safe_load(match.group(1)) or {}
            page_id = frontmatter.get("id")
            if page_id:
                all_ids.add(page_id)
        return all_ids

    def test_all_wiki_related_and_source_ids_resolve(self) -> None:
        all_ids = self.gccwiki_ids()

        missing: list[str] = []
        for md_file in (GCCWIKI / "wiki").rglob("*.md"):
            text = read(md_file)
            match = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
            self.assertIsNotNone(match, md_file)
            frontmatter = yaml.safe_load(match.group(1)) or {}
            for field in ("sources", "related"):
                for ref_id in frontmatter.get(field, []) or []:
                    if ref_id not in all_ids:
                        missing.append(f"{md_file.relative_to(GCCWIKI)} {field}:{ref_id}")

        self.assertEqual([], missing)

    def test_workflow_task_fixture_passes(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        result = subprocess.run(
            [
                sys.executable,
                "scripts/verify-workflow-task.py",
                "--task",
                str(fixture / "task.md"),
                "--draft",
                str(fixture / "draft.good.md"),
                "--plan",
                str(fixture / "plan.good.md"),
                "--humanize-dir",
                str(fixture / ".humanize"),
            ],
            cwd=ROOT,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("PASS workflow task", result.stdout)

    def test_workflow_task_verifier_accepts_repo_relative_wiki_paths(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        replacements = {
            "technique-gsi-iteration": "wiki/techniques/gsi-iteration.md",
            "technique-match-pd": "wiki/techniques/match-pd.md",
            "technique-ssa-update": "wiki/techniques/ssa-update.md",
            "component-passes": "wiki/components/passes.md",
            "pass-forwprop": "wiki/passes/forwprop.md",
        }
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            draft_text = read(fixture / "draft.good.md")
            plan_text = read(fixture / "plan.good.md")
            for old, new in replacements.items():
                draft_text = draft_text.replace(old, new)
                plan_text = plan_text.replace(old, new)
            draft.write_text(draft_text, encoding="utf-8")
            plan.write_text(plan_text, encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_rejects_nonexistent_wiki_paths(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        replacements = {
            "technique-gsi-iteration": "wiki/not-real-1.md",
            "technique-match-pd": "wiki/not-real-2.md",
            "technique-ssa-update": "wiki/not-real-3.md",
            "component-passes": "wiki/not-real-4.md",
            "pass-forwprop": "wiki/not-real-5.md",
        }
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            draft_text = read(fixture / "draft.good.md")
            plan_text = read(fixture / "plan.good.md")
            for old, new in replacements.items():
                draft_text = draft_text.replace(old, new)
                plan_text = plan_text.replace(old, new)
            draft.write_text(draft_text, encoding="utf-8")
            plan.write_text(plan_text, encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("draft must cite at least 3 GCCWiki pages", result.stdout)

    def test_workflow_task_verifier_rejects_non_evidence_wiki_docs(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        replacements = {
            "technique-gsi-iteration": "skills/gccwiki/SKILL.md",
            "technique-match-pd": "skills/gccwiki/README.md",
            "technique-ssa-update": "skills/gccwiki/index.md",
            "component-passes": "skills/gccwiki/references/primer.md",
            "pass-forwprop": "skills/gccwiki/queries/by-problem.md",
        }
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            draft_text = read(fixture / "draft.good.md")
            plan_text = read(fixture / "plan.good.md")
            for old, new in replacements.items():
                draft_text = draft_text.replace(old, new)
                plan_text = plan_text.replace(old, new)
            draft.write_text(draft_text, encoding="utf-8")
            plan.write_text(plan_text, encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("draft must cite at least 3 GCCWiki pages", result.stdout)

    def test_workflow_task_verifier_accepts_path_refs_before_punctuation(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        replacements = {
            "technique-gsi-iteration": "wiki/techniques/gsi-iteration.md.",
            "technique-match-pd": "wiki/techniques/match-pd.md.",
            "technique-ssa-update": "wiki/techniques/ssa-update.md.",
            "component-passes": "wiki/components/passes.md.",
            "pass-forwprop": "wiki/passes/forwprop.md.",
        }
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            draft_text = read(fixture / "draft.good.md")
            plan_text = read(fixture / "plan.good.md")
            for old, new in replacements.items():
                draft_text = draft_text.replace(old, new)
                plan_text = plan_text.replace(old, new)
            plan_text += "\nAlso re-open skills/gcc-skill/helpers/compare_gimple_dumps.py.\n"
            draft.write_text(draft_text, encoding="utf-8")
            plan.write_text(plan_text, encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_rejects_suffixed_pseudo_paths(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        replacements = {
            "technique-gsi-iteration": "wiki/techniques/gsi-iteration.md.old",
            "technique-match-pd": "wiki/techniques/match-pd.md.bak",
            "technique-ssa-update": "wiki/techniques/ssa-update.md.tmp",
            "component-passes": "wiki/components/passes.md.old",
            "pass-forwprop": "wiki/passes/forwprop.md.bak",
            "reference/pass-insertion.md": "reference/pass-insertion.md.bak",
            "reference/dump-analysis.md": "reference/dump-analysis.md.old",
            "helpers/find_first_divergence.sh": "helpers/find_first_divergence.sh.bak",
            "helpers/compare_gimple_dumps.py": "helpers/compare_gimple_dumps.py.old",
            "scripts/verify-pass.sh": "scripts/verify-pass.sh.tmp",
        }
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            draft_text = read(fixture / "draft.good.md")
            plan_text = read(fixture / "plan.good.md")
            for old, new in replacements.items():
                draft_text = draft_text.replace(old, new)
                plan_text = plan_text.replace(old, new)
            draft.write_text(draft_text, encoding="utf-8")
            plan.write_text(plan_text, encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("draft must cite at least 3 GCCWiki pages", result.stdout)

    def test_workflow_task_verifier_counts_multiple_skill_reference_files(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            draft_text = read(fixture / "draft.good.md")
            plan_text = read(fixture / "plan.good.md")
            for old in [
                "gcc-skill",
                "skills/gcc-skill/helpers/find_first_divergence.sh",
                "skills/gcc-skill/helpers/compare_gimple_dumps.py",
                "helpers/find_first_divergence.sh",
                "helpers/compare_gimple_dumps.py",
                "scripts/verify-pass.sh",
            ]:
                draft_text = draft_text.replace(old, "skill-guide")
                plan_text = plan_text.replace(old, "skill-guide")
            plan_text = plan_text.replace(
                "Every RLCR implementation or review round must re-open GCCWiki pages and\n"
                "skill-guide references before GCC internals decisions.",
                "Every RLCR implementation or review round must re-open GCCWiki "
                "`technique-match-pd`, `reference/pass-insertion.md`, and "
                "`reference/dump-analysis.md` before GCC internals decisions.",
            )
            draft_text += "\nSkill references: `reference/pass-insertion.md`, `reference/dump-analysis.md`.\n"
            plan_text += "\nSkill references: `reference/pass-insertion.md`, `reference/dump-analysis.md`.\n"
            draft.write_text(draft_text, encoding="utf-8")
            plan.write_text(plan_text, encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_rejects_nonexistent_skill_references(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            draft_text = read(fixture / "draft.good.md")
            plan_text = read(fixture / "plan.good.md")
            for old in [
                "gcc-skill",
                "skills/gcc-skill/reference/pass-insertion.md",
                "reference/pass-insertion.md",
                "helpers/find_first_divergence.sh",
                "helpers/compare_gimple_dumps.py",
                "scripts/verify-pass.sh",
            ]:
                draft_text = draft_text.replace(old, "reference/not-real-a.md")
                plan_text = plan_text.replace(old, "reference/not-real-b.md")
            draft.write_text(draft_text, encoding="utf-8")
            plan.write_text(plan_text, encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("draft must cite at least 2 gcc-skill references or helpers", result.stdout)

    def test_workflow_task_verifier_accepts_no_pass_terminal_result(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            task = tmpdir / "task.md"
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            humanize = tmpdir / ".humanize" / "rlcr" / "20260624-000000"
            humanize.mkdir(parents=True)

            task.write_text("Develop a GCC pass for x - 0.\n", encoding="utf-8")
            draft.write_text(
                """# Draft

## Design
### Pattern Recognition Strategy
Current GCC already handles this no-pass/no-code result through `technique-match-pd`,
`pass-forwprop`, and `component-passes`.
### Transformation Legality Checks
Scalar integer legality, side effects, volatile operands, and overflow were checked.
### IR and Data-Flow Invariants
No new IR or data-flow changes are needed because existing coverage is sufficient.
### Pass Ordering
No insertion is needed; anchor pass evidence from `reference/pass-insertion.md` says stop.
### GCC Context to Refresh During Humanize
Re-open `technique-match-pd`, `pass-forwprop`, `component-passes`, and
`skills/gcc-skill/reference/pass-insertion.md`.
### Humanize Handoff (review base and no-pass default)
Review base: `base_commit: abc123`. Default result: no-pass/no-code.
## Implementation Plan
### Files to create/modify
None.
### Key GCC APIs
`match.pd` and `gimple_simplify`.
### Testing Strategy
Dump evidence shows no implementation is required.
## Non-Blocking Follow-Ups
Optional testsuite-only coverage if explicitly requested later.
## Open Questions
None.
""",
                encoding="utf-8",
            )
            plan.write_text(
                """# Plan

## Goal Description
Preserve the no-pass/no-code result.

## Acceptance Criteria
- AC-1: Preserve GCCWiki evidence from `technique-match-pd`, `pass-forwprop`,
  and `component-passes`.

## Positive Tests
- Existing GCC coverage is documented.

## Negative Tests
- Do not require an implementation patch.

## Path Boundaries
- No required GCC source changes.

## Dependencies/Sequence
Every RLCR implementation or review round must re-open GCCWiki pages and
gcc-skill references before GCC internals decisions.
Review base: `base_commit: abc123`.
References include gcc-skill `reference/pass-insertion.md` and
`reference/dump-analysis.md`.
""",
                encoding="utf-8",
            )
            (humanize / "goal-tracker.md").write_text(
                "# Goal Tracker\n\n- AC-1: no-pass/no-code result with `base_commit: abc123`.\n",
                encoding="utf-8",
            )
            (humanize / "complete-state.md").write_text("complete: true\nbase_commit: abc123\n", encoding="utf-8")
            (humanize / "round-0-summary.md").write_text(
                "# Round 0 Summary\n\nRefreshed GCCWiki `technique-match-pd` and gcc-skill `reference/pass-insertion.md` plus `reference/dump-analysis.md`. This is a no-pass/no-code result; no GCC implementation files were modified.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(task),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(tmpdir / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_rejects_incomplete_no_pass_without_helpers(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            run = humanize / "rlcr" / "20260624-000000"
            for md_file in run.rglob("*.md"):
                text = read(md_file)
                text = text.replace("helpers/find_first_divergence.sh", "helper-removed")
                text = text.replace("helpers/compare_gimple_dumps.py", "helper-removed")
                text = text.replace("scripts/verify-pass.sh", "helper-removed")
                md_file.write_text(text, encoding="utf-8")
            (run / "round-2-summary.md").write_text(
                "# Round 2 Summary\n\nRefreshed GCCWiki `technique-match-pd` and "
                "read gcc-skill `reference/pass-insertion.md`. This is a no-pass/no-code "
                "result; no GCC implementation files were modified.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("humanize artifacts must preserve GCC verification helper usage", result.stdout)

    def test_workflow_task_verifier_skips_setup_round_zero_refresh(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            run = humanize / "rlcr" / "20260624-000000"
            (run / "round-0-summary.md").write_text(
                "# Round 0 Summary\n\nInitialized the RLCR loop and goal tracker.\n",
                encoding="utf-8",
            )
            (run / "round-1-summary.md").write_text(
                "# Round 1 Summary\n\nThis round refreshed the required GCC context.\n"
                "- GCCWiki: `technique-match-pd` and `component-passes`.\n"
                "- gcc-skill: `reference/pass-insertion.md`.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_rejects_missing_review_base(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            humanize = tmpdir / ".humanize"
            draft.write_text(read(fixture / "draft.good.md").replace("Review base: `base_commit: fixture-base`.", ""), encoding="utf-8")
            plan.write_text(read(fixture / "plan.good.md").replace("Review base: `base_commit: fixture-base`.", ""), encoding="utf-8")
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(humanize),
                    "--review-base-resolution",
                    "trunk=abcdef1234567890abcdef1234567890abcdef12",
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("workflow must record a Humanize review base", result.stdout)

    def test_workflow_task_verifier_rejects_round_without_refresh(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            summary = humanize / "rlcr" / "20260624-000000" / "round-1-summary.md"
            summary.write_text("# Round 1 Summary\n\nImplemented from memory and skipped refresh.\n", encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("round summary missing per-round GCC context refresh", result.stdout)

    def test_workflow_task_verifier_rejects_future_round_refresh_claim(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            summary = humanize / "rlcr" / "20260624-000000" / "round-1-summary.md"
            summary.write_text(
                "# Round 1 Summary\n\nNext round should refresh `technique-match-pd` "
                "and `reference/pass-insertion.md`; this round implemented from memory.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("round summary missing per-round GCC context refresh", result.stdout)

    def test_workflow_task_verifier_rejects_explicitly_skipped_refresh(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            summary = humanize / "rlcr" / "20260624-000000" / "round-1-summary.md"
            summary.write_text(
                "# Round 1 Summary\n\nDid not refresh GCCWiki `technique-match-pd` "
                "or gcc-skill `reference/pass-insertion.md` this round; used memory instead.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("round summary missing per-round GCC context refresh", result.stdout)

    def test_workflow_task_verifier_rejects_remembered_notes_refresh(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            summary = humanize / "rlcr" / "20260624-000000" / "round-1-summary.md"
            summary.write_text(
                "# Round 1 Summary\n\nUsed remembered notes about GCCWiki "
                "`technique-match-pd` and gcc-skill `reference/pass-insertion.md`.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("round summary missing per-round GCC context refresh", result.stdout)

    def test_workflow_task_verifier_rejects_prior_notes_refresh(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            summary = humanize / "rlcr" / "20260624-000000" / "round-1-summary.md"
            summary.write_text(
                "# Round 1 Summary\n\nUsed prior GCCWiki notes about "
                "`technique-match-pd` and gcc-skill `reference/pass-insertion.md` this round.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("round summary missing per-round GCC context refresh", result.stdout)

    def test_workflow_task_verifier_rejects_earlier_round_refresh_claim(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            summary = humanize / "rlcr" / "20260624-000000" / "round-1-summary.md"
            summary.write_text(
                "# Round 1 Summary\n\nRefreshed GCCWiki `technique-match-pd` and "
                "gcc-skill `reference/pass-insertion.md` that I read in round 0.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("round summary missing per-round GCC context refresh", result.stdout)

    def test_workflow_task_verifier_rejects_next_step_refresh_claim(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            summary = humanize / "rlcr" / "20260624-000000" / "round-1-summary.md"
            summary.write_text(
                "# Round 1 Summary\n\nWill use GCCWiki `technique-match-pd` and "
                "gcc-skill `reference/pass-insertion.md` in the next step.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("round summary missing per-round GCC context refresh", result.stdout)

    def test_workflow_task_verifier_accepts_completed_refresh_with_next_step_note(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            summary = humanize / "rlcr" / "20260624-000000" / "round-1-summary.md"
            summary.write_text(
                "# Round 1 Summary\n\nRefreshed GCCWiki `technique-match-pd` and "
                "gcc-skill `reference/pass-insertion.md`; will use the same references "
                "again in the next step.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_accepts_refresh_with_previous_rounds_note(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            summary = humanize / "rlcr" / "20260624-000000" / "round-1-summary.md"
            summary.write_text(
                "# Round 1 Summary\n\nUnlike previous rounds, this round refreshed "
                "GCCWiki `technique-match-pd` and gcc-skill "
                "`reference/pass-insertion.md`.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_rejects_skill_reference_without_refresh(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            summary = humanize / "rlcr" / "20260624-000000" / "round-1-summary.md"
            summary.write_text(
                "# Round 1 Summary\n\nRefreshed GCCWiki `technique-match-pd` before "
                "implementation. The plan still references gcc-skill "
                "`reference/pass-insertion.md`.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("round summary missing per-round GCC context refresh", result.stdout)

    def test_workflow_task_verifier_accepts_current_round_number_refresh(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            summary = humanize / "rlcr" / "20260624-000000" / "round-1-summary.md"
            summary.write_text(
                "# Round 1 Summary\n\nRefreshed GCCWiki `technique-match-pd` and read "
                "gcc-skill `reference/pass-insertion.md` in round 1 before deciding "
                "pass placement.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_accepts_refreshed_summary_with_prior_notes(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            summary = humanize / "rlcr" / "20260624-000000" / "round-1-summary.md"
            summary.write_text(
                "# Round 1 Summary\n\nThis round I re-opened GCCWiki "
                "`technique-match-pd` and read gcc-skill "
                "`reference/pass-insertion.md`, then compared them with previous notes.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_accepts_refreshed_summary_with_round_zero_notes(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            summary = humanize / "rlcr" / "20260624-000000" / "round-1-summary.md"
            summary.write_text(
                "# Round 1 Summary\n\nThis round I re-opened GCCWiki "
                "`technique-match-pd` and read gcc-skill "
                "`reference/pass-insertion.md`, then compared them with notes from round 0.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_accepts_consulted_round_refresh(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            summary = humanize / "rlcr" / "20260624-000000" / "round-1-summary.md"
            summary.write_text(
                "# Round 1 Summary\n\nThis round I consulted GCCWiki "
                "`technique-match-pd` and gcc-skill `reference/pass-insertion.md` "
                "before implementation.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_accepts_bulleted_round_refresh_sources(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            summary = humanize / "rlcr" / "20260624-000000" / "round-1-summary.md"
            summary.write_text(
                "# Round 1 Summary\n\nThis round refreshed the required GCC context.\n"
                "- GCCWiki: `technique-match-pd` and `wiki/components/passes.md`.\n"
                "- gcc-skill: `reference/pass-insertion.md`.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_accepts_markdown_linked_refresh_sources(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            summary = humanize / "rlcr" / "20260624-000000" / "round-1-summary.md"
            summary.write_text(
                "# Round 1 Summary\n\nThis round refreshed the required GCC context.\n"
                "- GCCWiki: [technique-match-pd](wiki/techniques/match-pd.md) and "
                "[wiki/components/passes.md](wiki/components/passes.md).\n"
                "- gcc-skill: [reference/pass-insertion.md](reference/pass-insertion.md).\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_accepts_source_page_refresh_id(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            summary = humanize / "rlcr" / "20260624-000000" / "round-1-summary.md"
            summary.write_text(
                "# Round 1 Summary\n\nThis round refreshed `source-gccint-gimple` "
                "and read gcc-skill `reference/pass-insertion.md`.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_rejects_no_pass_round_without_refresh(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            summary = humanize / "rlcr" / "20260624-000000" / "round-1-summary.md"
            summary.write_text(
                "# Round 1 Summary\n\nNo GCC implementation files were modified.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("round summary missing per-round GCC context refresh", result.stdout)

    def test_workflow_task_verifier_accepts_broad_round_refresh_references(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            summary = humanize / "rlcr" / "20260624-000000" / "round-1-summary.md"
            summary.write_text(
                "# Round 1 Summary\n\nRefreshed GCCWiki `component-testsuite` and "
                "`convention-changelog`, plus gcc-skill `reference/dump-analysis.md`.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_accepts_relative_wiki_path_refresh(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            summary = humanize / "rlcr" / "20260624-000000" / "round-1-summary.md"
            summary.write_text(
                "# Round 1 Summary\n\nRefreshed `wiki/components/passes.md` and "
                "gcc-skill `reference/pass-insertion.md`.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_rejects_skill_only_round_refresh(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            summary = humanize / "rlcr" / "20260624-000000" / "round-1-summary.md"
            summary.write_text(
                "# Round 1 Summary\n\nRefreshed gcc-skill `reference/pass-insertion.md` only.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("round summary missing per-round GCC context refresh", result.stdout)

    def test_workflow_task_verifier_accepts_wrapped_plan_refresh_rule(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            plan = tmpdir / "plan.md"
            plan.write_text(
                read(fixture / "plan.good.md").replace(
                    "Every RLCR implementation or review round must re-open",
                    "Every RLCR implementation or review round\nmust re-open",
                ),
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_accepts_paraphrased_plan_refresh_rule(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            plan = tmpdir / "plan.md"
            plan.write_text(
                read(fixture / "plan.good.md").replace(
                    "Every RLCR implementation or review round must re-open GCCWiki pages and\n"
                    "gcc-skill references before GCC internals decisions.",
                    "Before each implementation or review round, revisit the relevant GCCWiki pages "
                    "and gcc-skill references before GCC internals decisions.",
                ),
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_accepts_plan_refresh_with_ids_and_paths(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            plan = tmpdir / "plan.md"
            plan.write_text(
                read(fixture / "plan.good.md").replace(
                    "Every RLCR implementation or review round must re-open GCCWiki pages and\n"
                    "gcc-skill references before GCC internals decisions.",
                    "Before every round, re-open `technique-match-pd`, `component-passes`, "
                    "and `reference/pass-insertion.md` before GCC internals decisions.",
                ),
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_accepts_bullet_listed_plan_refresh_evidence(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            plan = tmpdir / "plan.md"
            plan.write_text(
                read(fixture / "plan.good.md").replace(
                    "Every RLCR implementation or review round must re-open GCCWiki pages and\n"
                    "gcc-skill references before GCC internals decisions.",
                    "Before every round, refresh GCC context before GCC internals decisions.\n"
                    "- Re-open `technique-match-pd` and `component-passes`.\n"
                    "- Re-open `reference/pass-insertion.md`.",
                ),
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_accepts_adjacent_paragraph_plan_refresh_evidence(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            plan = tmpdir / "plan.md"
            plan.write_text(
                read(fixture / "plan.good.md").replace(
                    "Every RLCR implementation or review round must re-open GCCWiki pages and\n"
                    "gcc-skill references before GCC internals decisions.",
                    "Every RLCR implementation or review round must re-open the task-relevant references before GCC internals decisions.\n\n"
                    "Refresh list: GCCWiki `technique-match-pd`, `wiki/components/passes.md`, "
                    "and gcc-skill `reference/pass-insertion.md`.",
                ),
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_accepts_equivalent_plan_refresh_wording(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            plan = tmpdir / "plan.md"
            plan.write_text(
                read(fixture / "plan.good.md").replace(
                    "Every RLCR implementation or review round must re-open GCCWiki pages and\n"
                    "gcc-skill references before GCC internals decisions.",
                    "Implementation and review rounds start by re-opening GCCWiki "
                    "`technique-match-pd` and consulting `reference/pass-insertion.md` "
                    "before GCC internals decisions.",
                ),
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_accepts_multibullet_plan_refresh_block(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            plan = tmpdir / "plan.md"
            plan.write_text(
                read(fixture / "plan.good.md").replace(
                    "Every RLCR implementation or review round must re-open GCCWiki pages and\n"
                    "gcc-skill references before GCC internals decisions.",
                    "Every RLCR implementation or review round must re-open the task context before GCC internals decisions.\n"
                    "- GCCWiki refs: `technique-match-pd` and `component-passes`.\n"
                    "- Skill refs: gcc-skill `reference/pass-insertion.md`.",
                ),
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_accepts_long_plan_refresh_list(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            plan = tmpdir / "plan.md"
            plan.write_text(
                read(fixture / "plan.good.md").replace(
                    "Every RLCR implementation or review round must re-open GCCWiki pages and\n"
                    "gcc-skill references before GCC internals decisions.",
                    "Every RLCR implementation or review round must re-open the task context before GCC internals decisions.\n"
                    "- GCCWiki refs: `technique-match-pd`.\n"
                    "- GCCWiki refs: `technique-gsi-iteration`.\n"
                    "- GCCWiki refs: `technique-ssa-update`.\n"
                    "- GCCWiki refs: `component-passes`.\n"
                    "- GCCWiki refs: `wiki/components/match-pd.md`.\n"
                    "- GCCWiki refs: `wiki/passes/forwprop.md`.\n"
                    "- GCCWiki refs: `wiki/passes/ccp.md`.\n"
                    "- GCCWiki refs: `wiki/conventions/test-naming.md`.\n"
                    "- GCCWiki refs: `wiki/conventions/changelog.md`.\n"
                    "- Skill refs: gcc-skill `reference/pass-insertion.md`.",
                ),
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_rejects_disconnected_plan_refresh_words(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            plan = tmpdir / "plan.md"
            plan.write_text(
                read(fixture / "plan.good.md").replace(
                    "Every RLCR implementation or review round must re-open GCCWiki pages and\n"
                    "gcc-skill references before GCC internals decisions.",
                    "Every round summary should list progress. GCCWiki page "
                    "`technique-match-pd` and gcc-skill `reference/pass-insertion.md` "
                    "were read during research.",
                ),
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("plan must require per-round GCC context refresh", result.stdout)

    def test_workflow_task_verifier_rejects_generic_plan_refresh_without_attached_refs(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            plan = tmpdir / "plan.md"
            plan.write_text(
                read(fixture / "plan.good.md").replace(
                    "Every RLCR implementation or review round must re-open GCCWiki pages and\n"
                    "gcc-skill references before GCC internals decisions.",
                    "Every RLCR round must refresh GCC context before GCC internals decisions.",
                ),
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("plan must require per-round GCC context refresh", result.stdout)

    def test_workflow_task_verifier_rejects_negated_plan_refresh_rule(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            plan = tmpdir / "plan.md"
            plan.write_text(
                read(fixture / "plan.good.md").replace(
                    "Every RLCR implementation or review round must re-open GCCWiki pages and\n"
                    "gcc-skill references before GCC internals decisions.",
                    "Before every round, do not re-open GCCWiki `technique-match-pd` "
                    "or gcc-skill `reference/pass-insertion.md`.",
                ),
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("plan must require per-round GCC context refresh", result.stdout)

    def test_workflow_task_verifier_rejects_implementation_with_only_no_pass_mention(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            tracker = humanize / "rlcr" / "20260624-000000" / "goal-tracker.md"
            text = read(tracker)
            text = re.sub(r"helpers/find_first_divergence\.sh|helpers/compare_gimple_dumps\.py|scripts/verify-pass\.sh", "helper-removed", text)
            text += "\nMentioned no-pass as fallback only; implementation still proceeds.\n"
            tracker.write_text(text, encoding="utf-8")
            summary = humanize / "rlcr" / "20260624-000000" / "round-1-summary.md"
            summary.write_text(re.sub(r"helpers/find_first_divergence\.sh|helpers/compare_gimple_dumps\.py|scripts/verify-pass\.sh", "helper-removed", read(summary)), encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                    "--review-base-resolution",
                    "trunk=abcdef1234567890abcdef1234567890abcdef12",
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("humanize artifacts must preserve GCC verification helper usage", result.stdout)

    def test_workflow_task_verifier_rejects_early_no_pass_summary_as_final_waiver(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            run = humanize / "rlcr" / "20260624-000000"
            tracker = run / "goal-tracker.md"
            text = read(tracker)
            text = re.sub(r"helpers/find_first_divergence\.sh|helpers/compare_gimple_dumps\.py|scripts/verify-pass\.sh", "helper-removed", text)
            tracker.write_text(text, encoding="utf-8")
            (run / "round-0-summary.md").write_text(
                "# Round 0 Summary\n\nRefreshed GCCWiki `technique-match-pd` and "
                "gcc-skill `reference/dump-analysis.md`. This is a no-pass/no-code "
                "result; no GCC implementation files were modified.\n",
                encoding="utf-8",
            )
            summary = run / "round-1-summary.md"
            summary.write_text(
                re.sub(
                    r"helpers/find_first_divergence\.sh|helpers/compare_gimple_dumps\.py|scripts/verify-pass\.sh",
                    "helper-removed",
                    read(summary),
                ),
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("humanize artifacts must preserve GCC verification helper usage", result.stdout)

    def test_workflow_task_verifier_ignores_abandoned_older_rlcr_run(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            old_run = humanize / "rlcr" / "20200101-000000"
            old_run.mkdir(parents=True)
            (old_run / "goal-tracker.md").write_text("# Goal Tracker\n\nStale abandoned run.\n", encoding="utf-8")
            (old_run / "round-1-summary.md").write_text("# Round 1 Summary\n\nSkipped refresh.\n", encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_prefers_completed_run_over_newer_partial(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            completed = humanize / "rlcr" / "20260624-000000"
            (completed / "complete-state.md").write_text("complete: true\n", encoding="utf-8")
            newer_partial = humanize / "rlcr" / "20990101-000000"
            newer_partial.mkdir(parents=True)
            (newer_partial / "goal-tracker.md").write_text("# Goal Tracker\n\nPartial retry.\n", encoding="utf-8")
            (newer_partial / "round-1-summary.md").write_text("# Round 1 Summary\n\nSkipped refresh.\n", encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_checks_newer_terminal_cancel_run(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            completed = humanize / "rlcr" / "20260624-000000"
            (completed / "complete-state.md").write_text("complete: true\n", encoding="utf-8")
            cancelled = humanize / "rlcr" / "2026-06-26_10-53-44"
            cancelled.mkdir(parents=True)
            (cancelled / "cancel-state.md").write_text("cancelled: true\n", encoding="utf-8")
            (cancelled / "goal-tracker.md").write_text("# Goal Tracker\n\nCancelled retry.\n", encoding="utf-8")
            (cancelled / "round-1-summary.md").write_text("# Round 1 Summary\n\nSkipped refresh.\n", encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("humanize artifacts must mention GCCWiki", result.stdout)

    def test_workflow_task_verifier_orders_mixed_rlcr_formats_by_timestamp(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            old_completed = humanize / "rlcr" / "20260624-000000"
            newer_completed = humanize / "rlcr" / "2026-06-26_10-53-44"
            subprocess.run(["cp", "-R", str(old_completed), str(newer_completed)], check=True)
            (old_completed / "complete-state.md").write_text("complete: true\n", encoding="utf-8")
            (newer_completed / "complete-state.md").write_text("complete: true\n", encoding="utf-8")
            (old_completed / "round-1-summary.md").write_text("# Round 1 Summary\n\nSkipped refresh.\n", encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_rejects_current_worktree_commit_as_review_base(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            humanize = tmpdir / ".humanize"
            draft_text = read(fixture / "draft.good.md").replace("Review base: `base_commit: fixture-base`.", "Current worktree commit: `fixture-head`.")
            plan_text = read(fixture / "plan.good.md").replace("Review base: `base_commit: fixture-base`.", "Current worktree commit: `fixture-head`.")
            draft.write_text(draft_text, encoding="utf-8")
            plan.write_text(plan_text, encoding="utf-8")
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            tracker = humanize / "rlcr" / "20260624-000000" / "goal-tracker.md"
            tracker.write_text(read(tracker).replace("`base_commit: fixture-base`", "`fixture-head`"), encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(humanize),
                    "--review-base-resolution",
                    "trunk=abcdef1234567890abcdef1234567890abcdef12",
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("workflow must record a Humanize review base", result.stdout)

    def test_workflow_task_verifier_rejects_current_head_review_base_value(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            humanize = tmpdir / ".humanize"
            draft.write_text(
                read(fixture / "draft.good.md").replace("Review base: `base_commit: fixture-base`.", "Review base: `base_commit: fixture-head`."),
                encoding="utf-8",
            )
            plan.write_text(
                read(fixture / "plan.good.md").replace("Review base: `base_commit: fixture-base`.", "Review base: `base_commit: fixture-head`."),
                encoding="utf-8",
            )
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(humanize),
                    "--current-head",
                    "fixture-head",
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("workflow must record a Humanize review base before the current HEAD", result.stdout)

    def test_workflow_task_verifier_rejects_current_head_short_sha_review_base(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            short_sha = "abcdef1"
            full_sha = "abcdef1234567890abcdef1234567890abcdef12"
            draft.write_text(
                read(fixture / "draft.good.md").replace("Review base: `base_commit: fixture-base`.", f"Review base: `base_commit: {short_sha}`."),
                encoding="utf-8",
            )
            plan.write_text(
                read(fixture / "plan.good.md").replace("Review base: `base_commit: fixture-base`.", f"Review base: `base_commit: {short_sha}`."),
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                    "--current-head",
                    full_sha,
                    "--review-base-resolution",
                    f"trunk={full_sha}",
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("workflow must record a Humanize review base before the current HEAD", result.stdout)

    def test_workflow_task_verifier_rejects_humanize_review_base_mismatch(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            run = humanize / "rlcr" / "20260624-000000"
            (run / "state.md").write_text("base_commit: fixture-base\n", encoding="utf-8")
            (run / "complete-state.md").write_text("base_branch: master\n", encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("humanize artifacts must use the recorded Humanize review base", result.stdout)

    def test_workflow_task_verifier_ignores_finalize_summary_for_actual_base(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            run = humanize / "rlcr" / "20260624-000000"
            (run / "complete-state.md").write_text("base_commit: wrongbase\n", encoding="utf-8")
            (run / "finalize-summary.md").write_text("Review base: `base_commit: fixture-base`.\n", encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("humanize artifacts must use the recorded Humanize review base", result.stdout)

    def test_workflow_task_verifier_rejects_stray_base_without_handoff(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            draft.write_text(
                read(fixture / "draft.good.md").replace("Review base: `base_commit: fixture-base`.", "")
                + "\nNegative example: do not use `base_branch: master` here.\n",
                encoding="utf-8",
            )
            plan.write_text(
                read(fixture / "plan.good.md").replace("Review base: `base_commit: fixture-base`.", "")
                + "\nNegative example: do not use `base_branch: master` here.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("workflow must record a Humanize review base", result.stdout)

    def test_workflow_task_verifier_ignores_negated_review_base_prose(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            draft.write_text(
                read(fixture / "draft.good.md").replace("Review base: `base_commit: fixture-base`.", "")
                + "\nDo not use branch master as the Humanize review base.\n",
                encoding="utf-8",
            )
            plan.write_text(
                read(fixture / "plan.good.md").replace("Review base: `base_commit: fixture-base`.", "")
                + "\nDo not use branch master as the Humanize review base.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("workflow must record a Humanize review base", result.stdout)

    def test_workflow_task_verifier_ignores_negated_review_base_colon_warning(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            draft.write_text(
                read(fixture / "draft.good.md").replace("Review base: `base_commit: fixture-base`.", "")
                + "\nDo not use review base: master.\n",
                encoding="utf-8",
            )
            plan.write_text(
                read(fixture / "plan.good.md").replace("Review base: `base_commit: fixture-base`.", "")
                + "\nDo not use review base: master.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("workflow must record a Humanize review base", result.stdout)

    def test_workflow_task_verifier_ignores_never_review_base_prose(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            draft.write_text(
                read(fixture / "draft.good.md").replace("Review base: `base_commit: fixture-base`.", "")
                + "\nNever use branch master as the Humanize review base.\n",
                encoding="utf-8",
            )
            plan.write_text(
                read(fixture / "plan.good.md").replace("Review base: `base_commit: fixture-base`.", "")
                + "\nNever use branch master as the Humanize review base.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("workflow must record a Humanize review base", result.stdout)

    def test_workflow_task_verifier_rejects_humanize_without_actual_review_base(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            humanize = tmpdir / ".humanize"
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            state = humanize / "rlcr" / "20260624-000000" / "state.md"
            state.unlink()

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(fixture / "draft.good.md"),
                    "--plan",
                    str(fixture / "plan.good.md"),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("humanize artifacts must record the actual Humanize review base", result.stdout)

    def test_workflow_task_verifier_rejects_empty_review_base_placeholder(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            draft.write_text(
                read(fixture / "draft.good.md").replace(
                    "Review base: `base_commit: fixture-base`.",
                    "Review base: `base_commit: `.",
                ),
                encoding="utf-8",
            )
            plan.write_text(
                read(fixture / "plan.good.md").replace(
                    "Review base: `base_commit: fixture-base`.",
                    "Review base: `base_commit: `.",
                ),
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("workflow must record a Humanize review base", result.stdout)

    def test_workflow_task_verifier_rejects_tbd_review_base_placeholder(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            draft.write_text(
                read(fixture / "draft.good.md").replace(
                    "Review base: `base_commit: fixture-base`.",
                    "Review base: TBD.",
                ),
                encoding="utf-8",
            )
            plan.write_text(
                read(fixture / "plan.good.md").replace(
                    "Review base: `base_commit: fixture-base`.",
                    "Review base: later.",
                ),
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(fixture / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("workflow must record a Humanize review base", result.stdout)

    def test_workflow_task_verifier_accepts_humanize_review_base_short_sha_match(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            humanize = tmpdir / ".humanize"
            short_sha = "abcdef1"
            full_sha = "abcdef1234567890abcdef1234567890abcdef12"
            draft.write_text(
                read(fixture / "draft.good.md").replace("Review base: `base_commit: fixture-base`.", f"Review base: `base_commit: {short_sha}`."),
                encoding="utf-8",
            )
            plan.write_text(
                read(fixture / "plan.good.md").replace("Review base: `base_commit: fixture-base`.", f"Review base: `base_commit: {short_sha}`."),
                encoding="utf-8",
            )
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            run = humanize / "rlcr" / "20260624-000000"
            (run / "complete-state.md").write_text(f"base_commit: {full_sha}\n", encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_accepts_actual_branch_resolution(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            humanize = tmpdir / ".humanize"
            full_sha = "abcdef1234567890abcdef1234567890abcdef12"
            draft.write_text(
                read(fixture / "draft.good.md").replace("Review base: `base_commit: fixture-base`.", f"Review base: `base_commit: {full_sha}`."),
                encoding="utf-8",
            )
            plan.write_text(
                read(fixture / "plan.good.md").replace("Review base: `base_commit: fixture-base`.", f"Review base: `base_commit: {full_sha}`."),
                encoding="utf-8",
            )
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            run = humanize / "rlcr" / "20260624-000000"
            (run / "state.md").write_text("base_branch: trunk\n", encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(humanize),
                    "--review-base-resolution",
                    f"trunk={full_sha}",
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_rejects_non_trunk_branch_to_sha_mismatch(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            humanize = tmpdir / ".humanize"
            full_sha = "abcdef1234567890abcdef1234567890abcdef12"
            draft.write_text(
                read(fixture / "draft.good.md").replace("Review base: `base_commit: fixture-base`.", "Review base: `base_branch: master`."),
                encoding="utf-8",
            )
            plan.write_text(
                read(fixture / "plan.good.md").replace("Review base: `base_commit: fixture-base`.", "Review base: `base_branch: master`."),
                encoding="utf-8",
            )
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            run = humanize / "rlcr" / "20260624-000000"
            (run / "complete-state.md").write_text(f"base_commit: {full_sha}\n", encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(humanize),
                    "--review-base-resolution",
                    f"master={full_sha}",
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("humanize artifacts must use the recorded Humanize review base", result.stdout)

    def test_workflow_task_verifier_accepts_explicit_task_branch_resolution(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            humanize = tmpdir / ".humanize"
            branch = "gcc-workflow-nopass-base-20260626-1"
            full_sha = "abcdef1234567890abcdef1234567890abcdef12"
            draft.write_text(
                read(fixture / "draft.good.md").replace("Review base: `base_commit: fixture-base`.", f"Review base: `base_branch: {branch}`."),
                encoding="utf-8",
            )
            plan.write_text(
                read(fixture / "plan.good.md").replace("Review base: `base_commit: fixture-base`.", f"Review base: `base_branch: {branch}`."),
                encoding="utf-8",
            )
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            run = humanize / "rlcr" / "20260624-000000"
            (run / "complete-state.md").write_text(f"base_commit: {full_sha}\n", encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(humanize),
                    "--review-base-resolution",
                    f"{branch}={full_sha}",
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_accepts_prose_review_base(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            humanize = tmpdir / ".humanize"
            draft.write_text(
                read(fixture / "draft.good.md").replace(
                    "Review base: `base_commit: fixture-base`.",
                    "Use branch trunk as the Humanize review base.",
                ),
                encoding="utf-8",
            )
            plan.write_text(
                read(fixture / "plan.good.md").replace(
                    "Review base: `base_commit: fixture-base`.",
                    "Use branch trunk as the Humanize review base.",
                ),
                encoding="utf-8",
            )
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            tracker = humanize / "rlcr" / "20260624-000000" / "goal-tracker.md"
            tracker.write_text(read(tracker).replace("base_commit: fixture-base", "base_branch: trunk"), encoding="utf-8")
            complete_state = humanize / "rlcr" / "20260624-000000" / "complete-state.md"
            complete_state.write_text("base_commit: abcdef1234567890abcdef1234567890abcdef12\n", encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(humanize),
                    "--review-base-resolution",
                    "trunk=abcdef1234567890abcdef1234567890abcdef12",
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_accepts_review_base_branch_prose(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            humanize = tmpdir / ".humanize"
            draft.write_text(
                read(fixture / "draft.good.md").replace(
                    "Review base: `base_commit: fixture-base`.",
                    "Review base: branch trunk.",
                ),
                encoding="utf-8",
            )
            plan.write_text(
                read(fixture / "plan.good.md").replace(
                    "Review base: `base_commit: fixture-base`.",
                    "Review base: branch trunk.",
                ),
                encoding="utf-8",
            )
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            run = humanize / "rlcr" / "20260624-000000"
            (run / "state.md").write_text("base_branch: trunk\n", encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(humanize),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_accepts_warning_plus_handoff_prose(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            humanize = tmpdir / ".humanize"
            full_sha = "abcdef1234567890abcdef1234567890abcdef12"
            handoff = "Do not let review default to master; use branch trunk as the Humanize review base."
            draft.write_text(
                read(fixture / "draft.good.md").replace("Review base: `base_commit: fixture-base`.", handoff),
                encoding="utf-8",
            )
            plan.write_text(
                read(fixture / "plan.good.md").replace("Review base: `base_commit: fixture-base`.", handoff),
                encoding="utf-8",
            )
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            run = humanize / "rlcr" / "20260624-000000"
            (run / "complete-state.md").write_text(f"base_commit: {full_sha}\n", encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(humanize),
                    "--review-base-resolution",
                    f"trunk={full_sha}",
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_workflow_task_verifier_rejects_trunk_resolved_to_current_head(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "workflow-task" / "gimple-mul2"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            humanize = tmpdir / ".humanize"
            full_sha = "abcdef1234567890abcdef1234567890abcdef12"
            draft.write_text(
                read(fixture / "draft.good.md").replace(
                    "Review base: `base_commit: fixture-base`.",
                    "Use branch trunk as the Humanize review base.",
                ),
                encoding="utf-8",
            )
            plan.write_text(
                read(fixture / "plan.good.md").replace(
                    "Review base: `base_commit: fixture-base`.",
                    "Use branch trunk as the Humanize review base.",
                ),
                encoding="utf-8",
            )
            subprocess.run(["cp", "-R", str(fixture / ".humanize"), str(humanize)], check=True)
            run = humanize / "rlcr" / "20260624-000000"
            (run / "complete-state.md").write_text(f"base_commit: {full_sha}\n", encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(fixture / "task.md"),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(humanize),
                    "--current-head",
                    full_sha,
                    "--review-base-resolution",
                    f"trunk={full_sha}",
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("workflow must record a Humanize review base before the current HEAD", result.stdout)

    def test_workflow_task_verifier_rejects_missing_skill_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            task = tmpdir / "task.md"
            draft = tmpdir / "draft.md"
            plan = tmpdir / "plan.md"
            humanize = tmpdir / ".humanize" / "rlcr" / "20260624-000000"
            humanize.mkdir(parents=True)

            task.write_text("Design a small GCC pass.\n", encoding="utf-8")
            draft.write_text(
                """# Draft

## Design
### Pattern Recognition Strategy
Find x * 2.
### Transformation Legality Checks
Handle integer types.
### SSA Update Strategy
Update SSA.
### Pass Ordering
Run near optimization.
## Implementation Plan
### Files to create/modify
gcc/tree-pass.cc
### Key GCC APIs
gimple_build_assign
### Testing Strategy
Compile a file.
## Open Questions
None.
""",
                encoding="utf-8",
            )
            plan.write_text(
                """# Plan

## Goal Description
Implement the pass.

## Acceptance Criteria
- AC-1: It works.

## Positive Tests
- Compile a sample.

## Negative Tests
- Avoid bad cases.

## Path Boundaries
- GCC only.

## Dependencies/Sequence
- Implement then test.
""",
                encoding="utf-8",
            )
            (humanize / "goal-tracker.md").write_text(
                "# Goal Tracker\n\n- Implement pass.\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/verify-workflow-task.py",
                    "--task",
                    str(task),
                    "--draft",
                    str(draft),
                    "--plan",
                    str(plan),
                    "--humanize-dir",
                    str(tmpdir / ".humanize"),
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("draft must cite at least 3 GCCWiki pages", result.stdout)
        self.assertIn("plan must carry GCCWiki evidence", result.stdout)
        self.assertIn("humanize artifacts must mention GCCWiki", result.stdout)


if __name__ == "__main__":
    unittest.main()
