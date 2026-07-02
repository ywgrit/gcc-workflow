#!/usr/bin/env python3
"""Regression tests for GCCWiki graph helpers."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GCCWIKI = ROOT / "skills" / "gccwiki"


class GCCWikiGraphTests(unittest.TestCase):
    def copy_gccwiki(self, tmpdir: Path) -> Path:
        dst = tmpdir / "gccwiki"
        shutil.copytree(GCCWIKI, dst)
        return dst

    def run_script(self, wiki: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, *args],
            cwd=wiki,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )

    def write_wiki_page(self, wiki: Path, relpath: str, content: str) -> None:
        path = wiki / relpath
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def test_build_graph_writes_frontmatter_edges(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wiki = self.copy_gccwiki(Path(tmp))

            result = self.run_script(wiki, "scripts/build_graph.py", "--no-html")

            self.assertEqual(result.returncode, 0, result.stdout)
            graph_path = wiki / "graph" / "graph.json"
            self.assertTrue(graph_path.exists(), result.stdout)
            graph = json.loads(graph_path.read_text(encoding="utf-8"))

        node_ids = {node["id"] for node in graph["nodes"]}
        edge_keys = {(edge["from"], edge["to"], edge["type"]) for edge in graph["edges"]}

        self.assertIn("component-passes", node_ids)
        self.assertIn("technique-pass-gating", node_ids)
        self.assertIn(("component-passes", "technique-pass-gating", "RELATED"), edge_keys)
        self.assertIn(("component-passes", "gccint-pass-manager", "SOURCE"), edge_keys)

    def test_build_graph_adds_groups_and_structural_edges(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wiki = self.copy_gccwiki(Path(tmp))

            result = self.run_script(wiki, "scripts/build_graph.py", "--no-html")

            self.assertEqual(result.returncode, 0, result.stdout)
            graph = json.loads((wiki / "graph" / "graph.json").read_text(encoding="utf-8"))

        component_passes = next(node for node in graph["nodes"] if node["id"] == "component-passes")
        edge_keys = {(edge["from"], edge["to"], edge["type"]) for edge in graph["edges"]}

        self.assertIsInstance(component_passes.get("group"), int)
        self.assertIn(("pass-ccp", "pass-dce", "SAME_IR"), edge_keys)
        self.assertIn(("component-passes", "pass-ccp", "SAME_TAG"), edge_keys)

    def test_build_graph_writes_vis_html(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wiki = self.copy_gccwiki(Path(tmp))

            result = self.run_script(wiki, "scripts/build_graph.py")

            self.assertEqual(result.returncode, 0, result.stdout)
            html = (wiki / "graph" / "graph.html").read_text(encoding="utf-8")

        self.assertIn("vis-network", html)
        self.assertIn("new vis.Network", html)
        self.assertIn("component-passes", html)

    def test_build_graph_resolves_markdown_links(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wiki = self.copy_gccwiki(Path(tmp))
            self.write_wiki_page(
                wiki,
                "wiki/components/graph-md-link-test.md",
                """---
id: component-graph-md-link-test
title: Graph Markdown Link Test
type: component
tags: []
confidence: inferred
sources: []
related: []
---

See [SSA update](../techniques/ssa-update.md) for operand repair.
""",
            )

            result = self.run_script(wiki, "scripts/build_graph.py", "--no-html")

            self.assertEqual(result.returncode, 0, result.stdout)
            graph = json.loads((wiki / "graph" / "graph.json").read_text(encoding="utf-8"))

        edge_keys = {(edge["from"], edge["to"], edge["type"]) for edge in graph["edges"]}
        self.assertIn(("component-graph-md-link-test", "technique-ssa-update", "MARKDOWN"), edge_keys)

    def test_build_graph_report_records_phantom_hubs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wiki = self.copy_gccwiki(Path(tmp))
            for idx in (1, 2):
                self.write_wiki_page(
                    wiki,
                    f"wiki/components/phantom-ref-{idx}.md",
                    f"""---
id: component-phantom-ref-{idx}
title: Phantom Ref {idx}
type: component
tags: []
confidence: inferred
sources: []
related:
  - component-missing-graph-target
---

Synthetic page for graph report testing.
""",
                )

            result = self.run_script(wiki, "scripts/build_graph.py", "--no-html", "--report", "--save")

            self.assertEqual(result.returncode, 0, result.stdout)
            report = (wiki / "graph" / "graph-report.md").read_text(encoding="utf-8")

        self.assertIn("## Phantom Hubs", report)
        self.assertIn("component-missing-graph-target", report)

    def test_query_can_expand_results_with_graph_neighbors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wiki = self.copy_gccwiki(Path(tmp))
            graph_result = self.run_script(wiki, "scripts/build_graph.py", "--no-html")
            self.assertEqual(graph_result.returncode, 0, graph_result.stdout)

            result = self.run_script(
                wiki,
                "scripts/query.py",
                "Pass Manager Architecture",
                "--compact",
                "--limit",
                "4",
                "--expand-graph",
            )

        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("[component-passes]", result.stdout)
        self.assertIn("technique-pass-gating", result.stdout)

    def test_task_shaped_pass_registration_finds_neighbor_pages(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wiki = self.copy_gccwiki(Path(tmp))
            graph_result = self.run_script(wiki, "scripts/build_graph.py", "--no-html")
            self.assertEqual(graph_result.returncode, 0, graph_result.stdout)

            result = self.run_script(
                wiki,
                "scripts/query.py",
                "where do I register a new GCC pass",
                "--compact",
                "--limit",
                "4",
                "--expand-graph",
            )

        self.assertEqual(result.returncode, 0, result.stdout)
        lines = result.stdout.splitlines()
        self.assertIn("[component-passes]", lines[0])
        self.assertIn("technique-pass-gating", result.stdout)

    def test_task_shaped_ssa_update_finds_gsi_neighbor(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wiki = self.copy_gccwiki(Path(tmp))
            graph_result = self.run_script(wiki, "scripts/build_graph.py", "--no-html")
            self.assertEqual(graph_result.returncode, 0, graph_result.stdout)

            result = self.run_script(
                wiki,
                "scripts/query.py",
                "how to update SSA after changing GIMPLE operands",
                "--compact",
                "--limit",
                "5",
                "--expand-graph",
            )

        self.assertEqual(result.returncode, 0, result.stdout)
        lines = result.stdout.splitlines()
        self.assertIn("[technique-ssa-update]", lines[0])
        self.assertIn("technique-gsi-iteration", result.stdout)

    def test_task_shaped_testsuite_directive_finds_related_testing_pages(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wiki = self.copy_gccwiki(Path(tmp))
            graph_result = self.run_script(wiki, "scripts/build_graph.py", "--no-html")
            self.assertEqual(graph_result.returncode, 0, graph_result.stdout)

            result = self.run_script(
                wiki,
                "scripts/query.py",
                "how to write scan-tree-dump dg-final directive",
                "--compact",
                "--limit",
                "5",
                "--expand-graph",
            )

        self.assertEqual(result.returncode, 0, result.stdout)
        lines = result.stdout.splitlines()
        self.assertIn("[convention-test-naming]", lines[0])
        self.assertTrue(
            "component-testsuite" in result.stdout
            or "pattern-regression-isolation" in result.stdout
            or "convention-changelog" in result.stdout,
            result.stdout,
        )

    def test_task_shaped_dump_output_finds_debugging_neighbors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wiki = self.copy_gccwiki(Path(tmp))
            graph_result = self.run_script(wiki, "scripts/build_graph.py", "--no-html")
            self.assertEqual(graph_result.returncode, 0, graph_result.stdout)

            result = self.run_script(
                wiki,
                "scripts/query.py",
                "how to add dump output in a GCC pass",
                "--compact",
                "--limit",
                "5",
                "--expand-graph",
            )

        self.assertEqual(result.returncode, 0, result.stdout)
        lines = result.stdout.splitlines()
        self.assertIn("[technique-dump-output]", lines[0])
        self.assertIn("technique-debug-counter", result.stdout)

    def test_task_shaped_gimple_dump_equivalence_routes_to_convention(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wiki = self.copy_gccwiki(Path(tmp))
            graph_result = self.run_script(wiki, "scripts/build_graph.py", "--no-html")
            self.assertEqual(graph_result.returncode, 0, graph_result.stdout)

            result = self.run_script(
                wiki,
                "scripts/query.py",
                "how to compare gimple dumps structurally",
                "--compact",
                "--limit",
                "5",
                "--expand-graph",
            )

        self.assertEqual(result.returncode, 0, result.stdout)
        lines = result.stdout.splitlines()
        self.assertIn("[convention-gimple-equivalence]", lines[0])
        self.assertIn("component-gimple", result.stdout)

    def test_task_shaped_ice_diagnosis_routes_to_problem_pattern(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wiki = self.copy_gccwiki(Path(tmp))
            graph_result = self.run_script(wiki, "scripts/build_graph.py", "--no-html")
            self.assertEqual(graph_result.returncode, 0, graph_result.stdout)

            result = self.run_script(
                wiki,
                "scripts/query.py",
                "how to diagnose ICE in GCC pass",
                "--compact",
                "--limit",
                "5",
                "--expand-graph",
            )

        self.assertEqual(result.returncode, 0, result.stdout)
        lines = result.stdout.splitlines()
        self.assertIn("[pattern-ice-diagnosis]", lines[0])
        self.assertIn("pattern-pass-bisection", result.stdout)


if __name__ == "__main__":
    unittest.main()
