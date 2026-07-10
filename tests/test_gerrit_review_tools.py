from __future__ import annotations

import io
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]


class FakeResponse:
    def __init__(self, body: bytes, status: int = 200) -> None:
        self.body = body
        self.status = status

    def read(self) -> bytes:
        return self.body

    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, *_args: Any) -> None:
        return None


class SequenceOpener:
    def __init__(self, outcomes: list[object]) -> None:
        self.outcomes = list(outcomes)
        self.requests: list[object] = []

    def open(self, request: object, timeout: float) -> FakeResponse:
        self.requests.append(request)
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, BaseException):
            raise outcome
        assert isinstance(outcome, FakeResponse)
        return outcome


class FakeGerritClient:
    def __init__(self, responses: dict[str, object]) -> None:
        self.responses = responses
        self.paths: list[str] = []

    def get_json(self, path: str) -> object:
        self.paths.append(path)
        if path not in self.responses:
            raise AssertionError(f"unexpected Gerrit path: {path}")
        outcome = self.responses[path]
        if isinstance(outcome, BaseException):
            raise outcome
        return outcome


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


class GerritReviewClientTests(unittest.TestCase):
    def test_parse_gerrit_json_requires_and_removes_xssi_prefix(self) -> None:
        from scripts.gerrit_review_lib import GerritProtocolError, parse_gerrit_json

        self.assertEqual({"ok": True}, parse_gerrit_json(b")]}'\n{\"ok\": true}\n"))
        with self.assertRaises(GerritProtocolError):
            parse_gerrit_json(b'{"ok": true}')

    def test_quote_path_segment_encodes_slashes_and_existing_escapes(self) -> None:
        from scripts.gerrit_review_lib import quote_path_segment

        self.assertEqual("Compiler%2FHygon-GCC12", quote_path_segment("Compiler/Hygon-GCC12"))
        self.assertEqual("Compiler%252FCTests", quote_path_segment("Compiler%2FCTests"))

    def test_client_retries_transient_http_error_then_returns_json(self) -> None:
        from scripts.gerrit_review_lib import GerritClient

        transient = urllib.error.HTTPError(
            "https://gerrit.example/changes/1",
            503,
            "unavailable",
            {},
            io.BytesIO(b"temporarily unavailable"),
        )
        opener = SequenceOpener(
            [transient, FakeResponse(b")]}'\n{\"value\": 7}\n")]
        )
        sleeps: list[float] = []
        client = GerritClient(
            "https://gerrit.example/",
            "session=secret",
            opener=opener,
            sleep=sleeps.append,
            max_attempts=3,
        )

        self.assertEqual({"value": 7}, client.get_json("/changes/1"))
        self.assertEqual(2, len(opener.requests))
        self.assertEqual([1.0], sleeps)

    def test_client_redacts_cookie_from_authentication_errors(self) -> None:
        from scripts.gerrit_review_lib import GerritAuthError, GerritClient

        unauthorized = urllib.error.HTTPError(
            "https://gerrit.example/accounts/self",
            401,
            "unauthorized",
            {},
            io.BytesIO(b"sign in"),
        )
        opener = SequenceOpener([unauthorized])
        cookie = "GerritAccount=top-secret"
        client = GerritClient(
            "https://gerrit.example",
            cookie,
            opener=opener,
            sleep=lambda _delay: None,
        )

        with self.assertRaises(GerritAuthError) as caught:
            client.get_json("/accounts/self")

        self.assertNotIn(cookie, str(caught.exception))
        self.assertNotIn("top-secret", str(caught.exception))
        self.assertEqual(1, len(opener.requests))


class GerritReviewExporterTests(unittest.TestCase):
    def make_change(
        self,
        number: int,
        *,
        project: str = "hgcc",
        updated: str = "2026-07-10 01:00:00.000000000",
        more: bool = False,
        comment_count: int = 1,
    ) -> dict[str, object]:
        change: dict[str, object] = {
            "_number": number,
            "project": project,
            "updated": updated,
            "status": "MERGED",
            "subject": f"change {number}",
            "total_comment_count": comment_count,
        }
        if more:
            change["_more_changes"] = True
        return change

    def responses_for_change(self, number: int) -> dict[str, object]:
        return {
            (
                f"/changes/{number}/detail?o=ALL_REVISIONS&o=MESSAGES"
                "&o=DETAILED_ACCOUNTS"
            ): {
                "_number": number,
                "revisions": {"deadbeef": {"_number": 1}},
                "messages": [{"id": f"m-{number}", "message": "Patch Set 1"}],
            },
            f"/changes/{number}/comments": {
                "gcc/example.cc": [
                    {
                        "id": f"c-{number}",
                        "patch_set": 1,
                        "line": 10,
                        "message": "review",
                    }
                ]
            },
            f"/changes/{number}/robotcomments": {},
        }

    def test_export_pages_exact_project_and_writes_complete_bundles(self) -> None:
        from scripts.export_gerrit_reviews import export_projects

        first = self.make_change(11)
        second = self.make_change(12, more=True)
        third = self.make_change(13)
        responses: dict[str, object] = {
            "/changes/?q=project%3Ahgcc&n=2&S=0": [first, second],
            "/changes/?q=project%3Ahgcc&n=2&S=2": [third],
            **self.responses_for_change(11),
            **self.responses_for_change(12),
            **self.responses_for_change(13),
        }
        client = FakeGerritClient(responses)

        with tempfile.TemporaryDirectory() as tmp:
            manifest = export_projects(
                client,
                ["hgcc"],
                Path(tmp),
                page_size=2,
                workers=1,
                now=lambda: "2026-07-10T02:00:00Z",
            )

            self.assertEqual(3, manifest["expected_changes"])
            self.assertEqual(3, manifest["completed_changes"])
            self.assertEqual([], manifest["failed_changes"])
            self.assertEqual(3, manifest["endpoint_counts"]["inline_comments"])
            for number in [11, 12, 13]:
                bundle_path = Path(tmp) / "raw" / "hgcc" / f"{number}.json"
                bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
                self.assertEqual(number, bundle["change"]["_number"])
                self.assertIn("detail", bundle)
                self.assertIn("comments", bundle)
                self.assertIn("robot_comments", bundle)

            saved_manifest = json.loads(
                (Path(tmp) / "export-manifest.json").read_text(encoding="utf-8")
            )
            self.assertEqual(manifest, saved_manifest)

    def test_resume_skips_current_bundle_and_refetches_updated_change(self) -> None:
        from scripts.export_gerrit_reviews import export_projects

        current = self.make_change(21)
        list_path = "/changes/?q=project%3Ahgcc&n=500&S=0"
        first_client = FakeGerritClient(
            {list_path: [current], **self.responses_for_change(21)}
        )

        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            export_projects(first_client, ["hgcc"], output, workers=1)

            resume_client = FakeGerritClient({list_path: [current]})
            manifest = export_projects(resume_client, ["hgcc"], output, workers=1)
            self.assertEqual(1, manifest["resumed_changes"])
            self.assertEqual([list_path], resume_client.paths)

            changed = self.make_change(21, updated="2026-07-10 03:00:00.000000000")
            refresh_client = FakeGerritClient(
                {list_path: [changed], **self.responses_for_change(21)}
            )
            manifest = export_projects(refresh_client, ["hgcc"], output, workers=1)
            self.assertEqual(0, manifest["resumed_changes"])
            self.assertIn("/changes/21/comments", refresh_client.paths)

    def test_failed_change_is_manifested_without_partial_bundle(self) -> None:
        from scripts.export_gerrit_reviews import export_projects
        from scripts.gerrit_review_lib import GerritHTTPError

        change = self.make_change(31, project="hgcc-plugin")
        list_path = "/changes/?q=project%3Ahgcc-plugin&n=500&S=0"
        responses = {list_path: [change], **self.responses_for_change(31)}
        responses["/changes/31/comments"] = GerritHTTPError(
            "Gerrit GET /changes/31/comments failed with HTTP 500"
        )
        client = FakeGerritClient(responses)

        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            manifest = export_projects(
                client, ["hgcc-plugin"], output, workers=1
            )

            self.assertEqual(0, manifest["completed_changes"])
            self.assertEqual(31, manifest["failed_changes"][0]["change_number"])
            self.assertFalse((output / "raw" / "hgcc-plugin" / "31.json").exists())
            serialized = json.dumps(manifest)
            self.assertNotIn("Cookie", serialized)
            self.assertNotIn("secret", serialized)


class GerritReviewValidatorTests(unittest.TestCase):
    def create_export(self, output: Path) -> None:
        from scripts.export_gerrit_reviews import export_projects

        change = {
            "_number": 41,
            "project": "hgcc",
            "updated": "2026-07-10 04:00:00.000000000",
            "status": "MERGED",
            "subject": "validator fixture",
            "total_comment_count": 1,
        }
        responses: dict[str, object] = {
            "/changes/?q=project%3Ahgcc&n=500&S=0": [change],
            (
                "/changes/41/detail?o=ALL_REVISIONS&o=MESSAGES"
                "&o=DETAILED_ACCOUNTS"
            ): {"_number": 41, "revisions": {}, "messages": []},
            "/changes/41/comments": {
                "gcc/example.cc": [
                    {"id": "comment-41", "patch_set": 1, "message": "review"}
                ]
            },
            "/changes/41/robotcomments": {},
        }
        export_projects(FakeGerritClient(responses), ["hgcc"], output, workers=1)

    def test_validator_accepts_complete_export(self) -> None:
        from scripts.export_gerrit_reviews import validate_export

        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            self.create_export(output)

            report = validate_export(output)

            self.assertTrue(report["valid"], report)
            self.assertEqual([], report["errors"])
            self.assertEqual(1, report["bundle_count"])
            self.assertEqual(1, report["inline_comments"])

    def test_validator_reports_missing_bundle(self) -> None:
        from scripts.export_gerrit_reviews import validate_export

        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            self.create_export(output)
            (output / "raw" / "hgcc" / "41.json").unlink()

            report = validate_export(output)

            self.assertFalse(report["valid"])
            self.assertIn("missing_bundle", {error["code"] for error in report["errors"]})

    def test_validator_reports_malformed_bundle_and_comment_count_mismatch(self) -> None:
        from scripts.export_gerrit_reviews import validate_export

        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            self.create_export(output)
            bundle_path = output / "raw" / "hgcc" / "41.json"
            bundle_path.write_text("not json", encoding="utf-8")
            malformed = validate_export(output)
            self.assertIn("malformed_bundle", {e["code"] for e in malformed["errors"]})

        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            self.create_export(output)
            bundle_path = output / "raw" / "hgcc" / "41.json"
            bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
            bundle["comments"] = {}
            bundle_path.write_text(json.dumps(bundle), encoding="utf-8")
            mismatch = validate_export(output)
            self.assertIn(
                "comment_count_mismatch", {e["code"] for e in mismatch["errors"]}
            )

    def test_validator_reports_duplicate_manifest_change(self) -> None:
        from scripts.export_gerrit_reviews import validate_export

        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            self.create_export(output)
            manifest_path = output / "export-manifest.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            manifest["listed_changes"].append(dict(manifest["listed_changes"][0]))
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

            report = validate_export(output)

            self.assertIn("duplicate_change", {e["code"] for e in report["errors"]})


if __name__ == "__main__":
    unittest.main()
