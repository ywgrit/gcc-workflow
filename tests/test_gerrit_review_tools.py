from __future__ import annotations

import io
import json
import subprocess
import sys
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
    def test_private_corpus_is_git_managed_and_complete(self) -> None:
        patterns = {
            line.strip()
            for line in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        }

        self.assertNotIn("review-data/", patterns)
        attributes = (ROOT / ".gitattributes").read_text(encoding="utf-8")
        self.assertIn("review-data/raw/**", attributes)
        self.assertIn("review-data/derived/*.jsonl", attributes)

        corpus = ROOT / "review-data"
        manifest = json.loads(
            (corpus / "export-manifest.json").read_text(encoding="utf-8")
        )
        self.assertEqual(679, manifest["expected_changes"])
        self.assertEqual(679, manifest["completed_changes"])
        self.assertEqual([], manifest["failed_changes"])
        self.assertEqual(679, len(list((corpus / "raw").glob("*/*.json"))))

    def test_corpus_documentation_states_security_and_visibility_boundaries(self) -> None:
        path = ROOT / "docs" / "gerrit-review-corpus.md"
        self.assertTrue(path.is_file(), f"missing {path.relative_to(ROOT)}")

        text = path.read_text(encoding="utf-8")
        normalized = " ".join(text.split())
        for phrase in [
            "published comments visible to the authenticated account",
            "Raw Bundle Schema",
            "Export Manifest Schema",
            "plain-text corpus is versioned",
            "public GitHub remote",
            "must never be pushed without explicit authorization",
            "must never contain authentication credentials",
            "OpenCLI",
        ]:
            self.assertIn(phrase, normalized)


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

    def test_validator_rejects_persisted_authentication_fields(self) -> None:
        from scripts.export_gerrit_reviews import validate_export

        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            self.create_export(output)
            bundle_path = output / "raw" / "hgcc" / "41.json"
            bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
            bundle["cookie"] = "GerritAccount=must-not-be-persisted"
            bundle_path.write_text(json.dumps(bundle), encoding="utf-8")

            report = validate_export(output)

            self.assertIn(
                "credential_material", {error["code"] for error in report["errors"]}
            )
            self.assertNotIn("must-not-be-persisted", json.dumps(report))


class GerritReviewAnalyzerTests(unittest.TestCase):
    def sample_bundle(self) -> dict[str, object]:
        return {
            "schema_version": 1,
            "exported_at": "2026-07-10T05:00:00Z",
            "change": {
                "_number": 51,
                "project": "hgcc-plugin",
                "branch": "master",
                "status": "MERGED",
                "subject": "review analyzer fixture",
                "updated": "2026-07-10 05:00:00.000000000",
            },
            "detail": {
                "messages": [
                    {
                        "id": "message-1",
                        "author": {"_account_id": 9, "username": "reviewer"},
                        "date": "2026-07-10 04:00:00.000000000",
                        "message": "Please explain why this belongs in this patch.",
                        "_revision_number": 1,
                    },
                    {
                        "id": "message-2",
                        "tag": "autogenerated:gerrit:merged",
                        "date": "2026-07-10 05:00:00.000000000",
                        "message": "Change has been successfully merged",
                    },
                ]
            },
            "comments": {
                "hcc1/example.cc": [
                    {
                        "id": "root-1",
                        "author": {"_account_id": 9, "username": "reviewer"},
                        "patch_set": 1,
                        "line": 20,
                        "updated": "2026-07-10 03:00:00.000000000",
                        "unresolved": True,
                        "message": (
                            "建议复用已有 stmt_dominates_stmt_p 接口；"
                            "还要考虑 virtual PHI，并添加反向测试。"
                        ),
                    },
                    {
                        "id": "reply-1",
                        "in_reply_to": "root-1",
                        "author": {"_account_id": 10, "username": "author"},
                        "patch_set": 2,
                        "line": 20,
                        "updated": "2026-07-10 03:30:00.000000000",
                        "unresolved": False,
                        "message": "已修改",
                    },
                    {
                        "id": "root-2",
                        "author": {"_account_id": 9, "username": "reviewer"},
                        "patch_set": 1,
                        "line": 30,
                        "updated": "2026-07-10 03:10:00.000000000",
                        "unresolved": True,
                        "message": "formatting nit: 超过80列，缩进有问题",
                    },
                ],
                "/PATCHSET_LEVEL": [
                    {
                        "id": "jira-only",
                        "author": {"_account_id": 10, "username": "author"},
                        "patch_set": 2,
                        "updated": "2026-07-10 03:40:00.000000000",
                        "message": "https://jira.example/browse/COMPILER-1",
                    }
                ],
            },
            "robot_comments": {
                "hcc1/example.cc": [
                    {
                        "id": "robot-1",
                        "robot_id": "lint",
                        "robot_run_id": "run-1",
                        "patch_set": 1,
                        "line": 4,
                        "message": "lint failure",
                    }
                ]
            },
        }

    def test_normalizer_preserves_provenance_and_classifies_comments(self) -> None:
        from scripts.analyze_gerrit_reviews import normalize_bundle

        records = normalize_bundle(self.sample_bundle())
        by_id = {record["id"]: record for record in records}

        root = by_id["root-1"]
        self.assertEqual("hgcc-plugin", root["project"])
        self.assertEqual(51, root["change_number"])
        self.assertEqual("hcc1/example.cc", root["file"])
        self.assertEqual("human_inline", root["kind"])
        self.assertTrue(root["is_root"])
        self.assertTrue(root["is_substantive"])
        self.assertEqual(
            {"reuse_redundancy", "correctness_legality", "tests"},
            set(root["categories"]),
        )

        self.assertTrue(by_id["reply-1"]["is_acknowledgement"])
        self.assertFalse(by_id["reply-1"]["is_substantive"])
        self.assertTrue(by_id["jira-only"]["is_acknowledgement"])
        self.assertEqual(["style"], by_id["root-2"]["categories"])
        self.assertEqual("robot_inline", by_id["robot-1"]["kind"])
        self.assertTrue(by_id["robot-1"]["is_automated"])
        self.assertTrue(by_id["message-2"]["is_automated"])

    def test_thread_builder_links_replies_and_tracks_resolution(self) -> None:
        from scripts.analyze_gerrit_reviews import build_threads, normalize_bundle

        threads = build_threads(normalize_bundle(self.sample_bundle()))
        by_root = {thread["root_id"]: thread for thread in threads}

        resolved = by_root["root-1"]
        self.assertEqual(["root-1", "reply-1"], resolved["comment_ids"])
        self.assertEqual(1, resolved["reply_count"])
        self.assertTrue(resolved["resolved"])
        self.assertEqual(1, resolved["root_patch_set"])
        self.assertEqual("2026-07-10 03:00:00.000000000", resolved["root_updated"])
        self.assertEqual(
            {"reuse_redundancy", "correctness_legality", "tests"},
            set(resolved["categories"]),
        )
        self.assertEqual("accepted_acknowledged", resolved["outcome"])
        self.assertFalse(by_root["root-2"]["resolved"])
        self.assertEqual("unresolved", by_root["root-2"]["outcome"])

    def test_analyze_corpus_writes_jsonl_and_aggregate_counts(self) -> None:
        from scripts.analyze_gerrit_reviews import analyze_corpus

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw = root / "raw" / "hgcc-plugin"
            raw.mkdir(parents=True)
            (raw / "51.json").write_text(
                json.dumps(self.sample_bundle(), ensure_ascii=False), encoding="utf-8"
            )

            summary = analyze_corpus(root)

            self.assertEqual(1, summary["changes"])
            self.assertEqual(7, summary["records"])
            self.assertEqual(2, summary["human_root_comments"])
            self.assertEqual(1, summary["resolved_human_threads"])
            self.assertEqual(1, summary["categories"]["reuse_redundancy"])
            comments = (root / "derived" / "comments.jsonl").read_text(
                encoding="utf-8"
            )
            threads = (root / "derived" / "threads.jsonl").read_text(
                encoding="utf-8"
            )
            self.assertIn('"id": "root-1"', comments)
            self.assertIn('"root_id": "root-1"', threads)

    def test_classifier_covers_recurrent_real_corpus_review_phrases(self) -> None:
        from scripts.analyze_gerrit_reviews import classify_message

        cases = [
            ("有好几个地方都有相同代码，最好放在一个helper函数中", {"reuse_redundancy"}),
            ("这里可以直接换成integer_zerop (rhs1)", {"reuse_redundancy"}),
            ("这个参数没有使用，可以去掉", {"reuse_redundancy"}),
            ("def_stmt不一定是assign语句", {"correctness_legality"}),
            ("datarefs没有释放，退出前需要free", {"correctness_legality", "resource_lifetime"}),
            ("4是平台无关的cost阈值，为什么不改后端branch_cost", {"architecture_scope", "performance"}),
            ("文件范围内全局变量需要加static", {"interface_design"}),
            ("所有dump信息适当添加opt/miss等label", {"diagnostics"}),
        ]
        for message, expected in cases:
            with self.subTest(message=message):
                self.assertTrue(expected.issubset(set(classify_message(message))))

    def test_classifier_avoids_recurrent_false_positive_phrases(self) -> None:
        from scripts.analyze_gerrit_reviews import classify_message

        cases = [
            ("安装路径改成hgcc-install-release", "resource_lifetime"),
            ("commit log里面补充修改原因", "diagnostics"),
            ("浮点比较建议使用epsilon方式", "reuse_redundancy"),
        ]
        for message, forbidden in cases:
            with self.subTest(message=message):
                self.assertNotIn(forbidden, classify_message(message))

    def test_record_categories_use_file_context(self) -> None:
        from scripts.analyze_gerrit_reviews import classify_record_categories

        self.assertIn(
            "tests",
            classify_record_categories("这里需要修改", "gcc/testsuite/gcc.dg/a.c"),
        )
        self.assertIn(
            "documentation_commit",
            classify_record_categories("why is this needed", "/COMMIT_MSG"),
        )
        self.assertIn(
            "build_configuration",
            classify_record_categories("check this path", "build-script/build-gcc.sh"),
        )

    def test_procedural_change_message_is_retained_but_not_substantive(self) -> None:
        from scripts.analyze_gerrit_reviews import finalize_record

        record = finalize_record(
            {
                "kind": "change_message",
                "file": "/CHANGE_MESSAGE",
                "message": (
                    "Patch Set 3: Code-Review-2 "
                    "1. Jira ID or DCN review missing "
                    "2. Need someone code review +2"
                ),
                "author": {"_account_id": 77, "username": "quality-gate"},
            }
        )

        self.assertTrue(record["is_procedural"])
        self.assertFalse(record["is_substantive"])

    def test_multiple_vote_labels_are_not_substantive_review_feedback(self) -> None:
        from scripts.analyze_gerrit_reviews import finalize_record

        record = finalize_record(
            {
                "kind": "change_message",
                "file": "/CHANGE_MESSAGE",
                "message": "Patch Set 14: Code-Review+2 Verified+1",
                "author": {"_account_id": 77, "username": "reviewer"},
            }
        )

        self.assertTrue(record["is_procedural"])
        self.assertFalse(record["is_substantive"])


class GerritReviewQueryTests(unittest.TestCase):
    def write_threads(self, root: Path) -> None:
        derived = root / "derived"
        derived.mkdir(parents=True)
        records = [
            {
                "project": "hgcc-plugin",
                "change_number": 60,
                "file": "hcc1/generic.cc",
                "root_id": "generic-helper",
                "root_message": "下面逻辑可以放到一个 helper 函数中",
                "resolved": True,
                "is_substantive": True,
                "categories": ["reuse_redundancy"],
            },
            {
                "project": "hgcc-plugin",
                "change_number": 61,
                "file": "hcc1/ipa-ifcombine.cc",
                "root_id": "reuse-1",
                "root_message": (
                    "建议复用 tree-ssa-loop-niter.h 中已有的 "
                    "stmt_dominates_stmt_p"
                ),
                "resolved": True,
                "is_substantive": True,
                "categories": ["reuse_redundancy", "correctness_legality"],
            },
            {
                "project": "hgcc",
                "change_number": 62,
                "file": "gcc/testsuite/gcc.dg/example.c",
                "root_id": "test-1",
                "root_message": "Please add a negative testcase for the cost threshold.",
                "resolved": True,
                "is_substantive": True,
                "categories": ["tests", "performance"],
            },
            {
                "project": "hgcc-plugin",
                "change_number": 63,
                "file": "hcc1/style.cc",
                "root_id": "style-1",
                "root_message": "formatting nit: line exceeds 80 columns",
                "resolved": False,
                "is_substantive": True,
                "categories": ["style"],
            },
        ]
        with (derived / "threads.jsonl").open("w", encoding="utf-8") as stream:
            for record in records:
                stream.write(json.dumps(record, ensure_ascii=False) + "\n")

    def test_query_ranks_matching_api_and_returns_provenance(self) -> None:
        from scripts.query_gerrit_reviews import query_reviews

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_threads(root)

            results = query_reviews(root, "stmt_dominates_stmt_p existing helper")

            self.assertEqual("reuse-1", results[0]["root_id"])
            self.assertGreater(results[0]["score"], 0)
            self.assertEqual(61, results[0]["change_number"])
            self.assertEqual("hgcc-plugin", results[0]["project"])

    def test_query_applies_project_file_and_category_filters(self) -> None:
        from scripts.query_gerrit_reviews import query_reviews

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_threads(root)

            results = query_reviews(
                root,
                "test cost",
                project="hgcc",
                file_prefix="gcc/testsuite/",
                category="tests",
            )

            self.assertEqual(["test-1"], [result["root_id"] for result in results])

    def test_query_is_deterministic_and_omits_nonmatching_zero_scores(self) -> None:
        from scripts.query_gerrit_reviews import query_reviews

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_threads(root)

            first = query_reviews(root, "formatting 80 columns", limit=2)
            second = query_reviews(root, "formatting 80 columns", limit=2)

            self.assertEqual(first, second)
            self.assertEqual(["style-1"], [result["root_id"] for result in first])

    def test_query_reports_missing_private_corpus(self) -> None:
        from scripts.query_gerrit_reviews import CorpusNotFoundError, query_reviews

        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(CorpusNotFoundError):
                query_reviews(Path(tmp), "helper")


class GerritReviewReplayTests(unittest.TestCase):
    def write_replay_threads(self, root: Path) -> None:
        derived = root / "derived"
        derived.mkdir(parents=True)
        records = []
        for change_number, updated in [
            (71, "2026-01-01 00:00:00.000000000"),
            (72, "2026-02-01 00:00:00.000000000"),
            (73, "2026-03-01 00:00:00.000000000"),
            (74, "2026-04-01 00:00:00.000000000"),
        ]:
            for suffix in ["a", "b"]:
                records.append(
                    {
                        "project": "hgcc",
                        "change_number": change_number,
                        "file": "gcc/example.cc",
                        "line": 10,
                        "root_id": f"{change_number}-{suffix}",
                        "root_message": "private review text",
                        "root_patch_set": 1,
                        "root_updated": updated,
                        "resolved": True,
                        "outcome": "accepted_acknowledged",
                        "is_substantive": True,
                        "categories": ["reuse_redundancy"],
                    }
                )
        with (derived / "threads.jsonl").open("w", encoding="utf-8") as stream:
            for record in records:
                stream.write(json.dumps(record) + "\n")

    def test_replay_split_is_chronological_and_groups_each_change(self) -> None:
        from scripts.build_review_replay import build_replay_manifest

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_replay_threads(root)

            rows = build_replay_manifest(root, holdout_fraction=0.25)

            splits_by_change: dict[int, set[str]] = {}
            for row in rows:
                splits_by_change.setdefault(row["change_number"], set()).add(row["split"])
            self.assertTrue(all(len(splits) == 1 for splits in splits_by_change.values()))
            self.assertEqual({"holdout"}, splits_by_change[74])
            self.assertEqual({"train"}, splits_by_change[73])

    def test_replay_manifest_references_private_labels_without_copying_text(self) -> None:
        from scripts.build_review_replay import build_replay_manifest

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_replay_threads(root)

            rows = build_replay_manifest(root, holdout_fraction=0.25)
            row = rows[0]

            self.assertEqual("accepted", row["label_strength"])
            self.assertEqual("raw/hgcc/71.json", row["source_bundle"])
            self.assertEqual(1, row["comment_patch_set"])
            self.assertNotIn("root_message", row)
            self.assertNotIn("private review text", json.dumps(row))

    def test_replay_fraction_validation_prevents_empty_train_or_holdout(self) -> None:
        from scripts.build_review_replay import build_replay_manifest

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_replay_threads(root)
            for fraction in [0.0, 1.0]:
                with self.subTest(fraction=fraction):
                    with self.assertRaises(ValueError):
                        build_replay_manifest(root, holdout_fraction=fraction)

    def test_replay_cli_runs_from_repository_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_replay_threads(root)

            result = subprocess.run(
                [
                    sys.executable,
                    "scripts/build_review_replay.py",
                    "--corpus",
                    str(root),
                    "--holdout-fraction",
                    "0.25",
                ],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

            self.assertEqual(0, result.returncode, result.stdout)
            self.assertTrue((root / "derived" / "replay.jsonl").is_file())


if __name__ == "__main__":
    unittest.main()
