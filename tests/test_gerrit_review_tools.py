from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class GerritReviewRepositoryTests(unittest.TestCase):
    def test_private_corpus_is_ignored(self) -> None:
        patterns = {
            line.strip()
            for line in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        }

        self.assertIn("review-data/", patterns)

    def test_corpus_documentation_states_security_and_visibility_boundaries(self) -> None:
        path = ROOT / "docs" / "gerrit-review-corpus.md"
        self.assertTrue(path.is_file(), f"missing {path.relative_to(ROOT)}")

        text = path.read_text(encoding="utf-8")
        for phrase in [
            "published comments visible to the authenticated account",
            "Raw Bundle Schema",
            "Export Manifest Schema",
            "must never be committed",
            "OpenCLI",
        ]:
            self.assertIn(phrase, text)


if __name__ == "__main__":
    unittest.main()
