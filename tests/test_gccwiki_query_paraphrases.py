#!/usr/bin/env python3
"""Paraphrase regression tests for GCCWiki query routing."""

from __future__ import annotations

import re
import subprocess
import sys
import unittest
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
GCCWIKI = ROOT / "skills" / "gccwiki"
CASES_FILE = GCCWIKI / "eval" / "query-paraphrases.yaml"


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


class GCCWikiQueryParaphraseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.groups = yaml.safe_load(CASES_FILE.read_text(encoding="utf-8"))["groups"]

    def test_paraphrases_route_to_expected_pages(self) -> None:
        failures: list[str] = []
        for group in self.groups:
            for query in group["queries"]:
                ids = query_ids(query, limit=5)
                if "expected_first" in group:
                    if not ids or ids[0] != group["expected_first"]:
                        failures.append(
                            f"{group['id']}: {query!r} expected first "
                            f"{group['expected_first']!r}, got {ids[:5]!r}"
                        )
                    continue

                top_contains = group["expected_top_contains"]
                top_ids = ids[: top_contains["within"]]
                missing = [page_id for page_id in top_contains["ids"] if page_id not in top_ids]
                if missing:
                    failures.append(
                        f"{group['id']}: {query!r} expected top {top_contains['within']} "
                        f"to contain {top_contains['ids']!r}, got {top_ids!r}"
                    )

        self.assertEqual([], failures)


if __name__ == "__main__":
    unittest.main()
