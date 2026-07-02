#!/usr/bin/env python3
"""Real compiler task regression tests for GCCWiki query routing."""

from __future__ import annotations

import re
import subprocess
import sys
import unittest
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
GCCWIKI = ROOT / "skills" / "gccwiki"
CASES_FILE = GCCWIKI / "eval" / "query-real-tasks.yaml"


def query_ids(query: str, limit: int = 5) -> list[str]:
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


class GCCWikiRealTaskQueryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cases = yaml.safe_load(CASES_FILE.read_text(encoding="utf-8"))["cases"]

    def test_real_tasks_route_to_expected_first_page(self) -> None:
        failures: list[str] = []
        for case in self.cases:
            ids = query_ids(case["query"], limit=5)
            expected = case["expected_first"]
            if not ids or ids[0] != expected:
                failures.append(
                    f"{case['id']}: expected first {expected!r}, got {ids[:5]!r} "
                    f"for query {case['query']!r}"
                )

        self.assertEqual([], failures)


if __name__ == "__main__":
    unittest.main()
