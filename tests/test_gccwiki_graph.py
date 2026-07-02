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


if __name__ == "__main__":
    unittest.main()
