#!/usr/bin/env python3
"""Navigation-quality tests for GCCWiki route pages.

These are unit tests. They do not launch Codex. They verify that the manually
chosen navigation route for a compiler task covers the intended unit pages, and
that query.py can independently recall the same pages in a small candidate set.
"""

from __future__ import annotations

import re
import subprocess
import sys
import unittest
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
GCCWIKI = ROOT / "skills" / "gccwiki"
CASES_FILE = GCCWIKI / "eval" / "navigation-quality.yaml"


def query_ids(query: str, limit: int) -> list[str]:
    result = subprocess.run(
        [sys.executable, "scripts/query.py", query, "--compact", "--limit", str(limit)],
        cwd=GCCWIKI,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    if result.returncode != 0:
        raise AssertionError(result.stdout)
    return re.findall(r"^\[([^\]]+)\]", result.stdout, flags=re.MULTILINE)


class GCCWikiNavigationQualityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cases = yaml.safe_load(CASES_FILE.read_text(encoding="utf-8"))["cases"]

    def test_route_pages_cover_manually_selected_unit_pages(self) -> None:
        failures: list[str] = []
        for case in self.cases:
            route = GCCWIKI / case["expected_route"]
            self.assertTrue(route.exists(), case["expected_route"])
            content = route.read_text(encoding="utf-8")
            missing = [page_id for page_id in case["route_must_link"] if f"[{page_id}]" not in content]
            if missing:
                failures.append(
                    f"{case['id']}: {case['expected_route']} missing route links {missing!r}"
                )

        self.assertEqual([], failures)

    def test_query_path_recalls_same_unit_pages_with_small_candidate_set(self) -> None:
        failures: list[str] = []
        for case in self.cases:
            expected = case["query_must_contain"]
            ids = query_ids(case["query"], limit=expected["within"])
            first = case.get("query_expected_first")
            if first and (not ids or ids[0] != first):
                failures.append(
                    f"{case['id']}: expected first {first!r}, got {ids!r} "
                    f"for query {case['query']!r}"
                )
                continue

            missing = [page_id for page_id in expected["ids"] if page_id not in ids]
            if missing:
                failures.append(
                    f"{case['id']}: top {expected['within']} missing {missing!r}, got {ids!r}"
                )

        self.assertEqual([], failures)


if __name__ == "__main__":
    unittest.main()
