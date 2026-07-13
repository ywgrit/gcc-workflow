from __future__ import annotations

import io
import hashlib
import http.client
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import Future
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from email.message import Message
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit
from unittest.mock import patch

import scripts.gerrit_review_lib as gerrit_review_lib

from scripts.analyze_gerrit_reviews import build_threads, normalize_bundle
from scripts.gerrit_review_context import (
    MAX_DIFF_CONTEXT,
    MAX_WORKERS,
    ContextExportError,
    _atomic_write_generated_json,
    _atomic_write_publication_proof,
    _build_change_context,
    _publication_proof_entry,
    _publish_generated_from_proof,
    artifact_path,
    build_parser,
    collect_context_requests,
    export_contexts,
    failure_artifact_path,
    fetch_context_artifact,
    load_context_requests,
    main,
    request_endpoint,
    validate_context_export,
)
from scripts.export_gerrit_reviews import validate_export
from scripts.gerrit_review_lib import (
    GerritAuthError,
    GerritClient,
    GerritHTTPError,
    GerritProtocolError,
    authentication_secret_fragments,
    contains_exact_secret,
    parse_gerrit_json,
)


ROOT = Path(__file__).resolve().parents[1]
WRAPPER = ROOT / "scripts" / "export-gerrit-review-context.sh"


class FakeGerritClient:
    """A client that exposes only the read operation allowed by Task 2."""

    def __init__(self, responses: dict[str, object]) -> None:
        self.responses = responses
        self.paths: list[str] = []

    def get_json(self, path: str) -> object:
        self.paths.append(path)
        if path not in self.responses:
            raise AssertionError(f"unexpected Gerrit path: {path}")
        response = self.responses[path]
        if isinstance(response, BaseException):
            raise response
        return deepcopy(response)

    def post_json(self, _path: str, _value: object) -> object:
        raise AssertionError("the context exporter must be read-only")

    def put_json(self, _path: str, _value: object) -> object:
        raise AssertionError("the context exporter must be read-only")

    def delete(self, _path: str) -> object:
        raise AssertionError("the context exporter must be read-only")


class _RecordingSocket:
    def __init__(self) -> None:
        self.timeouts: list[float] = []

    def settimeout(self, timeout: float) -> None:
        self.timeouts.append(timeout)


class _StreamingHTTPResponse:
    """Minimal urllib/http.client-shaped streaming response double."""

    def __init__(
        self,
        body: bytes,
        *,
        content_lengths: tuple[str, ...] = (),
        transfer_encodings: tuple[str, ...] = (),
        max_chunk: int | None = None,
        on_read: Any | None = None,
    ) -> None:
        self.headers = Message()
        for value in content_lengths:
            self.headers.add_header("Content-Length", value)
        for value in transfer_encodings:
            self.headers.add_header("Transfer-Encoding", value)
        self.body = body
        self.max_chunk = max_chunk
        self.on_read = on_read
        self.offset = 0
        self.bytes_returned = 0
        self.read_sizes: list[int] = []
        self.read1_sizes: list[int] = []
        self.socket = _RecordingSocket()
        raw = type("SyntheticRaw", (), {})()
        raw._sock = self.socket
        self.fp = type("SyntheticBuffered", (), {"raw": raw})()

    def __enter__(self) -> "_StreamingHTTPResponse":
        return self

    def __exit__(self, *_args: object) -> None:
        return None

    def _read(self, size: int) -> bytes:
        if self.on_read is not None:
            self.on_read()
        remaining = len(self.body) - self.offset
        requested = remaining if size < 0 else min(size, remaining)
        if self.max_chunk is not None:
            requested = min(requested, self.max_chunk)
        chunk = self.body[self.offset : self.offset + requested]
        self.offset += len(chunk)
        self.bytes_returned += len(chunk)
        return chunk

    def read(self, size: int = -1) -> bytes:
        self.read_sizes.append(size)
        return self._read(size)

    def read1(self, size: int = -1) -> bytes:
        self.read1_sizes.append(size)
        return self._read(size)


class _SingleResponseOpener:
    def __init__(self, response: _StreamingHTTPResponse) -> None:
        self.response = response
        self.calls = 0
        self.timeouts: list[float] = []

    def open(
        self, _request: object, timeout: float
    ) -> _StreamingHTTPResponse:
        self.calls += 1
        self.timeouts.append(timeout)
        return self.response


class _BinaryStdin:
    def __init__(self, value: bytes) -> None:
        self.buffer = io.BytesIO(value)


class GerritTransportSecurityTests(unittest.TestCase):
    def _assert_safe_protocol_failure(
        self,
        caught: GerritProtocolError,
        *,
        reason: str,
        secret: str,
    ) -> None:
        self.assertEqual("/changes/1", caught.endpoint)
        self.assertEqual(1, caught.attempts)
        self.assertEqual(reason, caught.reason)
        self.assertNotIn(secret, str(caught))
        self.assertNotIn("synthetic-cookie", str(caught))

    def test_real_client_rejects_oversized_content_length_before_body_read(
        self,
    ) -> None:
        secret = "opaque-oversized-response-secret"
        response = _StreamingHTTPResponse(
            secret.encode("utf-8"), content_lengths=("65",)
        )
        opener = _SingleResponseOpener(response)
        client = GerritClient(
            "https://gerrit.example",
            "GerritAccount=synthetic-cookie",
            opener=opener,
            sleep=lambda _delay: None,
            max_attempts=4,
        )

        with (
            patch.object(
                gerrit_review_lib,
                "_MAX_GERRIT_RESPONSE_BYTES",
                64,
            ),
            self.assertRaises(GerritProtocolError) as caught,
        ):
            client.get_json("/changes/1")

        self._assert_safe_protocol_failure(
            caught.exception, reason="response_too_large", secret=secret
        )
        self.assertEqual(1, opener.calls)
        self.assertEqual([], response.read_sizes)
        self.assertEqual([], response.read1_sizes)
        self.assertEqual(0, response.bytes_returned)

    def test_real_client_rejects_ambiguous_or_malformed_content_length(
        self,
    ) -> None:
        values = (
            ("-1",),
            ("+1",),
            ("1, 1",),
            ("1", "1"),
            ("9" * 5_000,),
        )
        for content_lengths in values:
            with self.subTest(content_lengths=content_lengths):
                response = _StreamingHTTPResponse(
                    b")]}'\n{}", content_lengths=content_lengths
                )
                opener = _SingleResponseOpener(response)
                client = GerritClient(
                    "https://gerrit.example",
                    "GerritAccount=synthetic-cookie",
                    opener=opener,
                    sleep=lambda _delay: None,
                    max_attempts=4,
                )

                with self.assertRaises(GerritProtocolError) as caught:
                    client.get_json("/changes/1")

                self._assert_safe_protocol_failure(
                    caught.exception,
                    reason="invalid_content_length",
                    secret="opaque-not-present",
                )
                self.assertEqual(1, opener.calls)
                self.assertEqual([], response.read_sizes)
                self.assertEqual([], response.read1_sizes)

    def test_real_client_caps_absent_and_lying_content_length_while_streaming(
        self,
    ) -> None:
        secret = "opaque-streaming-response-secret"
        cases = (
            ((), "response_too_large"),
            (("32",), "invalid_content_length"),
        )
        for content_lengths, reason in cases:
            with self.subTest(content_lengths=content_lengths):
                response = _StreamingHTTPResponse(
                    (b")]}'\n" + secret.encode("utf-8") + b"x" * 128),
                    content_lengths=content_lengths,
                    max_chunk=7,
                )
                opener = _SingleResponseOpener(response)
                client = GerritClient(
                    "https://gerrit.example",
                    "GerritAccount=synthetic-cookie",
                    opener=opener,
                    sleep=lambda _delay: None,
                    max_attempts=4,
                )

                with (
                    patch.object(
                        gerrit_review_lib,
                        "_MAX_GERRIT_RESPONSE_BYTES",
                        64,
                    ),
                    self.assertRaises(GerritProtocolError) as caught,
                ):
                    client.get_json("/changes/1")

                self._assert_safe_protocol_failure(
                    caught.exception, reason=reason, secret=secret
                )
                self.assertEqual(1, opener.calls)
                self.assertEqual([], response.read_sizes)
                self.assertTrue(response.read1_sizes)
                self.assertLessEqual(response.bytes_returned, 65)

    def test_real_client_accepts_exact_bound_streamed_xssi_json(self) -> None:
        limit = 64
        opening = b")]}'\n{\"padding\":\""
        closing = b"\"}"
        body = opening + b"x" * (limit - len(opening) - len(closing)) + closing
        self.assertEqual(limit, len(body))
        response = _StreamingHTTPResponse(
            body, content_lengths=(str(limit),), max_chunk=7
        )
        opener = _SingleResponseOpener(response)
        client = GerritClient(
            "https://gerrit.example",
            "GerritAccount=synthetic-cookie",
            opener=opener,
            sleep=lambda _delay: None,
            max_attempts=4,
        )

        with patch.object(
            gerrit_review_lib,
            "_MAX_GERRIT_RESPONSE_BYTES",
            limit,
        ):
            try:
                value = client.get_json("/changes/1")
            except GerritProtocolError as exc:
                self.fail(f"exact-bound streamed response was rejected: {exc}")

        self.assertEqual("x" * (limit - len(opening) - len(closing)), value["padding"])
        self.assertEqual(1, opener.calls)
        self.assertEqual([], response.read_sizes)
        self.assertTrue(response.read1_sizes)
        self.assertEqual(limit, response.bytes_returned)

    def test_real_client_stops_slow_trickle_at_monotonic_response_deadline(
        self,
    ) -> None:
        secret = "opaque-slow-trickle-response-secret"
        clock = [0.0]

        def advance_clock() -> None:
            clock[0] += 0.4

        response = _StreamingHTTPResponse(
            b")]}'\n{\"secret\":\"" + secret.encode("utf-8") + b"\"}",
            max_chunk=1,
            on_read=advance_clock,
        )
        opener = _SingleResponseOpener(response)
        client = GerritClient(
            "https://gerrit.example",
            "GerritAccount=synthetic-cookie",
            opener=opener,
            sleep=lambda _delay: None,
            max_attempts=4,
            timeout=0.75,
        )

        with (
            patch.object(
                gerrit_review_lib,
                "_GERRIT_RESPONSE_DEADLINE_SECONDS",
                1.0,
            ),
            patch.object(
                gerrit_review_lib.time,
                "monotonic",
                side_effect=lambda: clock[0],
            ),
            self.assertRaises(GerritProtocolError) as caught,
        ):
            client.get_json("/changes/1")

        self._assert_safe_protocol_failure(
            caught.exception, reason="response_deadline", secret=secret
        )
        self.assertEqual(1, opener.calls)
        self.assertEqual([], response.read_sizes)
        self.assertLess(response.bytes_returned, len(response.body))
        self.assertGreaterEqual(len(response.socket.timeouts), 2)
        self.assertLess(
            response.socket.timeouts[-1], response.socket.timeouts[0]
        )

    def test_gerrit_parser_rejects_nonstandard_json_constants(self) -> None:
        for constant in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(constant=constant), self.assertRaisesRegex(
                GerritProtocolError, "invalid JSON"
            ):
                parse_gerrit_json(
                    f")]}}'\n{{\"value\":{constant}}}".encode("utf-8")
                )

    def test_gerrit_parser_rejects_numbers_that_overflow_to_nonfinite(
        self,
    ) -> None:
        for value in ("1e999", "-1e999"):
            with self.subTest(value=value), self.assertRaisesRegex(
                GerritProtocolError, "invalid JSON"
            ):
                parse_gerrit_json(
                    f")]}}'\n{{\"value\":{value}}}".encode("utf-8")
                )

    def test_real_client_records_safe_retry_evidence(self) -> None:
        class AlwaysUnavailableOpener:
            def __init__(self) -> None:
                self.calls = 0

            def open(self, request: object, timeout: float) -> object:
                self.calls += 1
                raise urllib.error.HTTPError(
                    "https://gerrit.example/changes/1",
                    503,
                    "synthetic unavailable",
                    {},
                    io.BytesIO(b"synthetic response"),
                )

        opener = AlwaysUnavailableOpener()
        client = GerritClient(
            "https://gerrit.example",
            "GerritAccount=synthetic-cookie",
            opener=opener,
            sleep=lambda _delay: None,
            max_attempts=3,
        )

        with self.assertRaises(GerritHTTPError) as caught:
            client.get_json("/changes/1")

        self.assertEqual(3, opener.calls)
        self.assertEqual("/changes/1", caught.exception.endpoint)
        self.assertEqual(503, caught.exception.http_status)
        self.assertEqual(3, caught.exception.attempts)
        self.assertEqual("http_error", caught.exception.reason)

    def test_real_client_retries_and_classifies_network_timeout(self) -> None:
        class AlwaysTimeoutOpener:
            def __init__(self) -> None:
                self.calls = 0

            def open(self, request: object, timeout: float) -> object:
                self.calls += 1
                raise TimeoutError("opaque-synthetic-timeout-secret")

        opener = AlwaysTimeoutOpener()
        client = GerritClient(
            "https://gerrit.example",
            "GerritAccount=synthetic-cookie",
            opener=opener,
            sleep=lambda _delay: None,
            max_attempts=3,
        )

        try:
            client.get_json("/changes/1")
        except BaseException as exc:
            caught = exc
        else:
            self.fail("timeout did not fail")

        if not isinstance(caught, GerritHTTPError):
            self.fail(f"timeout remained {type(caught).__name__}")
        self.assertEqual(3, opener.calls)
        self.assertEqual("/changes/1", caught.endpoint)
        self.assertEqual(3, caught.attempts)
        self.assertEqual("network_timeout", caught.reason)
        self.assertNotIn("opaque-synthetic-timeout-secret", str(caught))

    def test_real_client_classifies_urlerror_wrapped_timeout(self) -> None:
        class WrappedTimeoutOpener:
            def open(self, request: object, timeout: float) -> object:
                raise urllib.error.URLError(
                    TimeoutError("opaque-synthetic-wrapped-timeout-secret")
                )

        client = GerritClient(
            "https://gerrit.example",
            "GerritAccount=synthetic-cookie",
            opener=WrappedTimeoutOpener(),
            sleep=lambda _delay: None,
            max_attempts=2,
        )

        with self.assertRaises(GerritHTTPError) as caught:
            client.get_json("/changes/1")

        self.assertEqual("/changes/1", caught.exception.endpoint)
        self.assertEqual(2, caught.exception.attempts)
        self.assertEqual("network_timeout", caught.exception.reason)
        self.assertNotIn(
            "opaque-synthetic-wrapped-timeout-secret", str(caught.exception)
        )

    def test_real_client_retries_and_classifies_connection_reset(self) -> None:
        class ResettingResponse:
            def __enter__(self) -> "ResettingResponse":
                return self

            def __exit__(self, *_args: object) -> None:
                return None

            def read(self, _size: int = -1) -> bytes:
                raise ConnectionResetError(
                    "Cookie: GerritAccount=opaque-synthetic-reset-secret"
                )

        class ResettingOpener:
            def __init__(self) -> None:
                self.calls = 0

            def open(self, request: object, timeout: float) -> ResettingResponse:
                self.calls += 1
                return ResettingResponse()

        opener = ResettingOpener()
        client = GerritClient(
            "https://gerrit.example",
            "GerritAccount=synthetic-cookie",
            opener=opener,
            sleep=lambda _delay: None,
            max_attempts=3,
        )

        try:
            client.get_json("/changes/1")
        except BaseException as exc:
            caught = exc
        else:
            self.fail("connection reset did not fail")

        if not isinstance(caught, GerritHTTPError):
            self.fail(f"connection reset remained {type(caught).__name__}")
        self.assertEqual(3, opener.calls)
        self.assertEqual("/changes/1", caught.endpoint)
        self.assertEqual(3, caught.attempts)
        self.assertEqual("network_error", caught.reason)
        self.assertNotIn("opaque-synthetic-reset-secret", str(caught))

    def test_real_client_rejects_every_authenticated_redirect(self) -> None:
        client = GerritClient(
            "https://gerrit.example",
            "GerritAccount=synthetic-cookie",
            sleep=lambda _delay: None,
        )
        redirect_handler = next(
            handler
            for handler in client._opener.handlers
            if isinstance(handler, urllib.request.HTTPRedirectHandler)
        )
        original = urllib.request.Request(
            "https://gerrit.example/changes/1",
            headers={"Cookie": "GerritAccount=synthetic-cookie"},
        )

        for target in (
            "https://attacker.invalid/capture",
            "http://gerrit.example/cleartext",
            "https://gerrit.example/login",
        ):
            with self.subTest(target=target), self.assertRaises(GerritHTTPError):
                redirect_handler.redirect_request(
                    original, None, 302, "Found", {}, target
                )

    def test_cookie_transport_requires_https(self) -> None:
        with self.assertRaisesRegex(ValueError, "HTTPS"):
            GerritClient("http://gerrit.example", "GerritAccount=synthetic-cookie")

        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            with self.assertRaisesRegex(ContextExportError, "HTTPS"):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    base_url="http://gerrit.example",
                )

    def test_short_bare_cookie_value_does_not_match_unrelated_content(self) -> None:
        secrets = authentication_secret_fragments("preference=1")

        self.assertFalse(contains_exact_secret("hgcc:101", secrets))

    def test_complete_short_cookie_pair_is_still_detected(self) -> None:
        secrets = authentication_secret_fragments("preference=1")

        self.assertTrue(
            contains_exact_secret("stored preference=1 value", secrets)
        )

    def test_long_bare_cookie_token_is_still_detected(self) -> None:
        token = "opaque-synthetic-session-token"
        secrets = authentication_secret_fragments(f"session={token}")

        self.assertTrue(contains_exact_secret(f"stored {token} value", secrets))

def _sample_raw_bundles() -> list[dict[str, object]]:
    multiline_range = {
        "start_line": 7,
        "start_character": 2,
        "end_line": 9,
        "end_character": 14,
    }
    changes = (
        (
            "hgcc",
            101,
            3,
            "Synthetic file review",
            {
                "gcc/tree example%.cc": [
                    {
                        "id": "root-file-a",
                        "patch_set": 3,
                        "line": 9,
                        "range": multiline_range,
                        "side": "REVISION",
                        "commit_id": f"{101:040x}",
                        "unresolved": False,
                        "updated": "2026-07-01 00:00:01.000000000",
                        "message": "synthetic source text",
                    },
                    {
                        "id": "reply-file-a",
                        "in_reply_to": "root-file-a",
                        "patch_set": 4,
                        "line": 9,
                        "side": "REVISION",
                        "commit_id": f"{101:040x}",
                        "unresolved": False,
                        "updated": "2026-07-01 00:00:02.000000000",
                        "message": "synthetic reply",
                    },
                    {
                        "id": "root-file-b",
                        "patch_set": 3,
                        "line": 22,
                        "range": {
                            "start_line": 22,
                            "start_character": 0,
                            "end_line": 22,
                            "end_character": 8,
                        },
                        "unresolved": False,
                        "updated": "2026-07-01 00:00:03.000000000",
                        "message": "second synthetic source",
                    },
                    {
                        "id": "root-thread-only",
                        "patch_set": 3,
                        "line": 31,
                        "unresolved": False,
                        "updated": "2026-07-01 00:00:04.000000000",
                        "message": (
                            "third synthetic source with canonical provenance"
                        ),
                    },
                ]
            },
        ),
        (
            "hgcc",
            103,
            5,
            "Synthetic patch-set review",
            {
                "/PATCHSET_LEVEL": [
                    {
                        "id": "root-patchset",
                        "patch_set": 5,
                        "unresolved": False,
                        "updated": "2026-07-01 00:00:05.000000000",
                        "message": "synthetic patch-set source",
                    }
                ]
            },
        ),
        (
            "hgcc",
            104,
            1,
            "Synthetic ignored review",
            {
                "gcc/ignored.cc": [
                    {
                        "id": "non-substantive",
                        "patch_set": 1,
                        "line": 1,
                        "unresolved": False,
                        "updated": "2026-07-01 00:00:06.000000000",
                        "message": "done",
                    }
                ]
            },
        ),
        (
            "hgcc-plugin",
            102,
            4,
            "Synthetic commit review",
            {
                "/COMMIT_MSG": [
                    {
                        "id": "root-commit",
                        "patch_set": 4,
                        "line": 3,
                        "side": "REVISION",
                        "commit_id": f"{102:040x}",
                        "unresolved": False,
                        "updated": "2026-07-01 00:00:07.000000000",
                        "message": "synthetic commit-message source",
                    }
                ]
            },
        ),
    )
    bundles: list[dict[str, object]] = []
    for project, change_number, patch_set, subject, comments in changes:
        inline_count = sum(len(items) for items in comments.values())
        revisions: dict[str, object] = {
            f"{change_number:040x}": {
                "_number": patch_set,
                "description": f"Synthetic patch set {patch_set}",
            }
        }
        if change_number == 101:
            revisions[f"{change_number + 1_000:040x}"] = {
                "_number": 4,
                "description": "Synthetic patch set 4",
            }
        bundles.append(
            {
                "schema_version": 1,
                "exported_at": "2026-07-01T00:00:00Z",
                "change": {
                    "project": project,
                    "_number": change_number,
                    "branch": "synthetic-branch",
                    "status": "MERGED",
                    "subject": subject,
                    "updated": "2026-07-01 00:01:00.000000000",
                    "total_comment_count": inline_count,
                },
                "detail": {
                    "project": project,
                    "_number": change_number,
                    "messages": [],
                    "revisions": revisions,
                },
                "comments": comments,
                "robot_comments": {},
            }
        )
    return bundles


def sample_comments() -> list[dict[str, object]]:
    records: list[dict[str, object]] = []
    for bundle in _sample_raw_bundles():
        records.extend(normalize_bundle(deepcopy(bundle)))
    records.sort(
        key=lambda record: (
            str(record.get("project")),
            int(record.get("change_number") or 0),
            str(record.get("updated") or ""),
            str(record.get("id") or ""),
        )
    )
    return records


def sample_threads() -> list[dict[str, object]]:
    return build_threads(deepcopy(sample_comments()))


def diff_payload() -> dict[str, object]:
    return {
        "change_type": "MODIFIED",
        "meta_a": {
            "name": "gcc/tree example%.cc",
            "content_type": "text/x-c++src",
            "lines": 32,
        },
        "meta_b": {
            "name": "gcc/tree example%.cc",
            "content_type": "text/x-c++src",
            "lines": 32,
        },
        "diff_header": ["diff --git a/gcc/example.cc b/gcc/example.cc"],
        "content": [
            {"skip": 6},
            {
                "ab": [
                    "synthetic range line 7",
                    "synthetic range line 8",
                    "synthetic range line 9",
                ]
            },
            {"skip": 12},
            {
                "a": ["synthetic old line 22"],
                "b": ["synthetic target line 22"],
            },
            {"skip": 8},
            {"ab": ["synthetic canonical root line 31"]},
            {"skip": 1},
        ],
    }


def commit_message_diff_payload(lines: int = 10) -> dict[str, object]:
    return {
        "change_type": "ADDED",
        "meta_b": {
            "name": "/COMMIT_MSG",
            "content_type": "text/plain",
            "lines": lines,
        },
        "content": [
            {
                "b": [
                    f"synthetic virtual commit-message line {line}"
                    for line in range(1, lines + 1)
                ]
            }
        ],
    }


def simple_diff_payload(file_name: str, lines: int) -> dict[str, object]:
    return {
        "change_type": "MODIFIED",
        "meta_a": {
            "name": file_name,
            "content_type": "text/x-c++src",
            "lines": lines,
        },
        "meta_b": {
            "name": file_name,
            "content_type": "text/x-c++src",
            "lines": lines,
        },
        "content": [
            {
                "ab": [
                    f"synthetic materialized line {line}"
                    for line in range(1, lines + 1)
                ]
            }
        ],
    }


def synthetic_commit(change_number: int) -> str:
    return f"{change_number:040x}"


def commit_payload(
    *,
    commit: str = "a" * 40,
    subject: str = "Synthetic commit subject",
) -> dict[str, object]:
    return {
        "commit": commit,
        "parents": [{"commit": "b" * 40, "subject": "Synthetic base"}],
        "author": {"name": "Synthetic Author", "email": "author@example.invalid"},
        "committer": {"name": "Synthetic Committer", "email": "committer@example.invalid"},
        "subject": subject,
        "message": f"{subject}\n\nSynthetic commit body.\n",
    }


def files_payload() -> dict[str, object]:
    return {
        "/COMMIT_MSG": {"lines_inserted": 2, "lines_deleted": 1},
        "gcc/example.cc": {"lines_inserted": 4, "lines_deleted": 2},
    }


def response_map() -> dict[str, object]:
    return {
        (
            "/changes/101/revisions/3/files/"
            "gcc%2Ftree%20example%25.cc/diff?context=50"
        ): diff_payload(),
        "/changes/101/revisions/3/commit": commit_payload(
            commit=synthetic_commit(101), subject="Synthetic file subject at patch set 3"
        ),
        "/changes/102/revisions/4/commit": commit_payload(
            commit=synthetic_commit(102),
            subject="Synthetic commit subject at patch set 4",
        ),
        (
            "/changes/102/revisions/4/files/"
            "%2FCOMMIT_MSG/diff?context=50"
        ): commit_message_diff_payload(),
        "/changes/103/revisions/5/files": files_payload(),
        "/changes/103/revisions/5/commit": commit_payload(
            commit=synthetic_commit(103),
            subject="Synthetic patch-set subject at patch set 5",
        ),
    }


def single_file_request(
    file_name: str,
    *,
    line: int | None = 1,
    side: str = "REVISION",
    parent: int | None = None,
    commit_id: str | None = None,
) -> object:
    comment: dict[str, object] = {
        "project": "hgcc",
        "change_number": 101,
        "kind": "human_inline",
        "file": file_name,
        "id": "single-file-root",
        "patch_set": 3,
        "side": side,
        "is_root": True,
        "is_substantive": True,
        "message": "single synthetic source",
    }
    if line is not None:
        comment["line"] = line
    if parent is not None:
        comment["parent"] = parent
    if commit_id is not None:
        comment["commit_id"] = commit_id
    return collect_context_requests([comment], [])[0]


def permanent_response_map(status: int = 404) -> dict[str, object]:
    responses = response_map()
    diff_path = next(path for path in responses if "/diff?" in path)
    responses[diff_path] = GerritHTTPError(
        "synthetic permanent response",
        endpoint=diff_path,
        http_status=status,
        attempts=1,
        reason="http_error",
    )
    return responses


def write_jsonl(path: Path, values: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as stream:
        for value in values:
            stream.write(json.dumps(value, ensure_ascii=False, sort_keys=True))
            stream.write("\n")


def write_canonical_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def write_export_manifest(corpus: Path) -> None:
    bundles = [
        json.loads(path.read_text(encoding="utf-8"))
        for project in ("hgcc", "hgcc-plugin")
        for path in sorted(
            (corpus / "raw" / project).glob("*.json"),
            key=lambda item: int(item.stem),
        )
    ]
    listed_changes = []
    project_counts: dict[str, dict[str, int]] = {}
    endpoint_counts = {
        "review_messages": 0,
        "inline_comments": 0,
        "robot_comments": 0,
        "reported_inline_comments": 0,
    }
    for project in ("hgcc", "hgcc-plugin"):
        project_bundles = [
            bundle for bundle in bundles if bundle["change"]["project"] == project
        ]
        project_counts[project] = {
            "expected": len(project_bundles),
            "completed": len(project_bundles),
            "failed": 0,
        }
    for bundle in bundles:
        change = bundle["change"]
        inline_count = sum(len(items) for items in bundle["comments"].values())
        robot_count = sum(
            len(items) for items in bundle["robot_comments"].values()
        )
        messages = bundle["detail"].get("messages", [])
        listed_changes.append(
            {
                "project": change["project"],
                "change_number": change["_number"],
                "updated": change["updated"],
                "reported_inline_comments": inline_count,
            }
        )
        endpoint_counts["review_messages"] += len(messages)
        endpoint_counts["inline_comments"] += inline_count
        endpoint_counts["robot_comments"] += robot_count
        endpoint_counts["reported_inline_comments"] += inline_count
    write_canonical_json(
        corpus / "export-manifest.json",
        {
            "schema_version": 1,
            "base_url": "https://gerrit.synthetic.invalid",
            "projects": ["hgcc", "hgcc-plugin"],
            "started_at": "2026-07-01T00:00:00Z",
            "completed_at": "2026-07-01T00:00:01Z",
            "expected_changes": len(bundles),
            "completed_changes": len(bundles),
            "resumed_changes": 0,
            "failed_changes": [],
            "listed_changes": listed_changes,
            "project_counts": project_counts,
            "endpoint_counts": endpoint_counts,
        },
    )


def write_raw_bundle(corpus: Path, bundle: dict[str, object]) -> None:
    change = bundle["change"]
    assert isinstance(change, dict)
    path = corpus / "raw" / str(change["project"]) / f"{change['_number']}.json"
    write_canonical_json(path, bundle)


def write_canonical_projection(corpus: Path) -> None:
    bundle_paths = sorted((corpus / "raw").glob("*/*.json"))
    records: list[dict[str, object]] = []
    for path in bundle_paths:
        records.extend(normalize_bundle(json.loads(path.read_text(encoding="utf-8"))))
    records.sort(
        key=lambda record: (
            str(record.get("project")),
            int(record.get("change_number") or 0),
            str(record.get("updated") or ""),
            str(record.get("id") or ""),
        )
    )
    write_jsonl(corpus / "derived" / "comments.jsonl", records)
    write_jsonl(corpus / "derived" / "threads.jsonl", build_threads(records))


def replace_corpus_comments(
    corpus: Path,
    records: list[dict[str, object]],
    *,
    threads: list[dict[str, object]] | None = None,
) -> None:
    bundle_paths = sorted((corpus / "raw").glob("*/*.json"))
    bundles: dict[tuple[str, int], dict[str, object]] = {}
    for path in bundle_paths:
        bundle = json.loads(path.read_text(encoding="utf-8"))
        change = bundle["change"]
        key = (str(change["project"]), int(change["_number"]))
        bundle["comments"] = {}
        bundle["robot_comments"] = {}
        bundle["detail"]["messages"] = []
        bundles[key] = bundle

    derived_fields = {
        "project",
        "change_number",
        "branch",
        "status",
        "subject",
        "change_updated",
        "kind",
        "file",
        "is_root",
        "author_key",
        "is_acknowledgement",
        "is_automated",
        "is_procedural",
        "is_substantive",
        "categories",
    }
    for record in records:
        key = (str(record["project"]), int(record["change_number"]))
        bundle = bundles[key]
        raw_record = {
            field: deepcopy(value)
            for field, value in record.items()
            if field not in derived_fields
        }
        if record.get("kind") == "change_message":
            raw_record.pop("patch_set", None)
            raw_record["_revision_number"] = record.get("patch_set")
            raw_record["date"] = record.get("updated")
            raw_record.pop("updated", None)
            bundle["detail"]["messages"].append(raw_record)
        else:
            file_name = str(record["file"])
            grouped = bundle["comments"]
            grouped.setdefault(file_name, []).append(raw_record)

    for bundle in bundles.values():
        change = bundle["change"]
        change["total_comment_count"] = sum(
            len(items) for items in bundle["comments"].values()
        )
        write_raw_bundle(corpus, bundle)
    write_export_manifest(corpus)
    write_canonical_projection(corpus)
    if threads is not None:
        write_jsonl(corpus / "derived" / "threads.jsonl", threads)


def make_corpus(root: Path) -> None:
    for bundle in _sample_raw_bundles():
        write_raw_bundle(root, bundle)
    write_export_manifest(root)
    write_canonical_projection(root)
    self_check = validate_export(root)
    if not self_check["valid"]:
        raise AssertionError(self_check)


def add_same_revision_file_request(root: Path) -> str:
    comments = sample_comments()
    comments.append(
        {
            "project": "hgcc",
            "change_number": 101,
            "kind": "human_inline",
            "file": "gcc/second.cc",
            "id": "root-second-file",
            "patch_set": 3,
            "line": 4,
            "unresolved": False,
            "updated": "2026-07-01 00:00:04.500000000",
            "is_root": True,
            "is_substantive": True,
            "message": "synthetic second-file source",
        }
    )
    replace_corpus_comments(root, comments)
    return "/changes/101/revisions/3/files/gcc%2Fsecond.cc/diff?context=50"


def export_permanent_fixture(
    corpus: Path, *, include_revision_commit_id: bool = True
) -> dict[str, Any]:
    make_corpus(corpus)
    if not include_revision_commit_id:
        comments = sample_comments()
        comments[0].pop("commit_id", None)
        replace_corpus_comments(corpus, comments)
    responses = response_map()
    diff_path = next(path for path in responses if "/diff?" in path)
    responses[diff_path] = GerritHTTPError(
        "synthetic permanent response",
        endpoint=diff_path,
        http_status=404,
        attempts=2,
        reason="http_error",
    )
    return export_contexts(
        FakeGerritClient(responses), corpus, workers=1, resume=False
    )


def read_artifact(corpus: Path, manifest: dict[str, Any], index: int = 0) -> dict[str, Any]:
    relative = manifest["requests"][index]["artifact"]
    return json.loads((corpus / relative).read_text(encoding="utf-8"))


def write_artifact(corpus: Path, manifest: dict[str, Any], value: object, index: int = 0) -> None:
    relative = manifest["requests"][index]["artifact"]
    (corpus / relative).write_text(
        json.dumps(value, ensure_ascii=False, sort_keys=True), encoding="utf-8"
    )


def write_digest_consistent_artifact(
    corpus: Path,
    manifest: dict[str, Any],
    value: object,
    index: int,
) -> None:
    relative = manifest["requests"][index]["artifact"]
    path = corpus / relative
    write_canonical_json(path, value)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest["requests"][index]["artifact_digest"] = digest
    ownership = next(
        entry for entry in manifest["ownership"] if entry["path"] == relative
    )
    ownership["digest"] = digest
    write_canonical_json(corpus / "context-manifest.json", manifest)


def prepend_raw_json_member(
    path: Path, member_name: str, member_value: object
) -> None:
    data = path.read_bytes()
    object_start = data.find(b"{")
    if object_start < 0:
        raise AssertionError("JSON fixture has no object start")
    member = (
        json.dumps(member_name, ensure_ascii=False)
        + ": "
        + json.dumps(member_value, ensure_ascii=False)
        + ","
    ).encode("utf-8")
    path.write_bytes(data[: object_start + 1] + b"\n  " + member + data[object_start + 1 :])


def rebind_manifested_file_digest(
    corpus: Path,
    manifest: dict[str, Any],
    index: int,
    *,
    locator_field: str,
    digest_field: str,
) -> None:
    relative = manifest["requests"][index][locator_field]
    digest = hashlib.sha256((corpus / relative).read_bytes()).hexdigest()
    manifest["requests"][index][digest_field] = digest
    ownership = next(
        entry for entry in manifest["ownership"] if entry["path"] == relative
    )
    ownership["digest"] = digest
    write_canonical_json(corpus / "context-manifest.json", manifest)


class ContextRequestTests(unittest.TestCase):
    @staticmethod
    def omitted_parent_request(*commit_ids: str) -> Any:
        comments = []
        for index, commit_id in enumerate(commit_ids):
            comment = deepcopy(sample_comments()[0])
            comment["id"] = f"omitted-parent-{index}"
            comment["side"] = "PARENT"
            comment.pop("parent", None)
            comment["commit_id"] = commit_id
            comments.append(comment)
        return collect_context_requests(comments, [])[0]

    def omitted_parent_change_context(self, *commit_ids: str) -> dict[str, Any]:
        revision = "a" * 40
        request = self.omitted_parent_request(*commit_ids)
        return _build_change_context(
            {
                "revision_commit": revision,
                "patch_set_description": "Synthetic patch set",
            },
            {
                "commit": revision,
                "subject": "Synthetic merge",
                "parents": [
                    {"commit": "b" * 40, "subject": "Synthetic first parent"},
                    {"commit": "c" * 40, "subject": "Synthetic second parent"},
                ],
            },
            endpoint="/synthetic/commit",
            request=request,
        )

    def test_requests_are_unique_and_keep_special_locations(self) -> None:
        requests = collect_context_requests(sample_comments(), sample_threads())

        self.assertEqual(3, len(requests))
        self.assertEqual(
            {"file_diff", "commit_message", "patchset"},
            {request.kind for request in requests},
        )
        self.assertEqual(
            {
                ("hgcc", 101, 3, "gcc/tree example%.cc", None),
                ("hgcc-plugin", 102, 4, "/COMMIT_MSG", None),
                ("hgcc", 103, 5, "/PATCHSET_LEVEL", None),
            },
            {request.key for request in requests},
        )

    def test_duplicate_request_keeps_every_distinct_source_root_once(self) -> None:
        requests = collect_context_requests(sample_comments(), sample_threads())
        file_request = next(request for request in requests if request.kind == "file_diff")

        by_root = {source["root_id"]: source for source in file_request.sources}
        self.assertEqual(
            {"root-file-a", "root-file-b", "root-thread-only"}, set(by_root)
        )
        self.assertEqual(
            ["root-file-a", "reply-file-a"], by_root["root-file-a"]["comment_ids"]
        )
        self.assertEqual(3, len(file_request.sources))

    def test_multiline_range_and_comment_location_metadata_are_exact(self) -> None:
        requests = collect_context_requests(sample_comments(), sample_threads())
        file_request = next(request for request in requests if request.kind == "file_diff")
        source = next(
            source for source in file_request.sources if source["root_id"] == "root-file-a"
        )

        self.assertEqual(
            {
                "start_line": 7,
                "start_character": 2,
                "end_line": 9,
                "end_character": 14,
            },
            source["range"],
        )
        self.assertEqual(9, source["line"])
        self.assertEqual("REVISION", source["side"])
        self.assertNotIn("parent", source)
        self.assertIn("commit_id", source)
        self.assertEqual(synthetic_commit(101), source["commit_id"])

    def test_request_order_and_source_digests_are_deterministic(self) -> None:
        comments = sample_comments()
        threads = sample_threads()

        first = collect_context_requests(comments, threads)
        second = collect_context_requests(list(reversed(comments)), list(reversed(threads)))

        self.assertEqual(
            [(request.key, request.source_digest) for request in first],
            [(request.key, request.source_digest) for request in second],
        )

    def test_substantive_change_message_uses_patchset_context(self) -> None:
        comments = [
            {
                "project": "hgcc",
                "change_number": 105,
                "kind": "change_message",
                "file": "/CHANGE_MESSAGE",
                "id": "change-message-id",
                "patch_set": 6,
                "is_root": True,
                "is_substantive": True,
                "message": "Synthetic change-level concern",
            }
        ]

        requests = collect_context_requests(comments, [])

        self.assertEqual(1, len(requests))
        self.assertEqual("patchset", requests[0].kind)
        self.assertEqual("/CHANGE_MESSAGE", requests[0].file)

    def test_production_selection_keeps_only_merged_resolved_human_threads(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _merged_resolved_review_sources

        comments = sample_comments()
        threads = sample_threads()
        unresolved = next(
            thread for thread in threads if thread["root_id"] == "root-thread-only"
        )
        unresolved["resolved"] = False
        open_change = next(
            thread for thread in threads if thread["root_id"] == "root-patchset"
        )
        open_change["status"] = "NEW"
        comments.append(
            {
                "project": "hgcc",
                "change_number": 105,
                "kind": "change_message",
                "file": "/CHANGE_MESSAGE",
                "id": "vote-only",
                "patch_set": 6,
                "is_root": True,
                "is_substantive": True,
                "message": "Patch Set 6: Code-Review+2 Verified+1",
            }
        )

        selected_comments, selected_threads = _merged_resolved_review_sources(
            comments, threads
        )

        self.assertTrue(selected_threads)
        self.assertTrue(
            all(
                thread["status"] == "MERGED" and thread["resolved"] is True
                for thread in selected_threads
            )
        )
        self.assertNotIn(
            "root-thread-only", {thread["root_id"] for thread in selected_threads}
        )
        self.assertNotIn(
            "root-patchset", {thread["root_id"] for thread in selected_threads}
        )
        self.assertNotIn("change_message", {item["kind"] for item in selected_comments})

    def test_request_enumeration_rejects_projects_outside_the_boundary(self) -> None:
        comments = sample_comments()
        comments[0]["project"] = "unapproved-project"

        with self.assertRaisesRegex(ContextExportError, "approved"):
            collect_context_requests(comments, sample_threads())

    def test_request_enumeration_rejects_invalid_comparison_metadata(self) -> None:
        invalid_locations = (
            {"side": "REVISION", "parent": 1},
            {"side": None, "parent": 1},
            {"side": "PARENT", "parent": 0},
            {"side": "PARENT", "parent": True},
            {"side": "LEFT"},
            {"side": "REVISION", "commit_id": "not-a-commit"},
        )

        for location in invalid_locations:
            with self.subTest(location=location):
                comment = deepcopy(sample_comments()[0])
                comment.pop("side", None)
                comment.pop("parent", None)
                comment.pop("commit_id", None)
                for field, value in location.items():
                    if value is not None:
                        comment[field] = value

                with self.assertRaisesRegex(ContextExportError, "side|parent|commit_id"):
                    collect_context_requests([comment], [])

    def test_explicit_merge_parents_have_unique_requests_paths_and_endpoints(
        self,
    ) -> None:
        comments: list[dict[str, object]] = []
        for root_id, side, parent, commit_id in (
            ("revision-root", "REVISION", None, synthetic_commit(101)),
            ("parent-two-root", "PARENT", 2, "c" * 40),
            ("parent-three-root", "PARENT", 3, "d" * 40),
        ):
            comment = deepcopy(sample_comments()[0])
            comment["id"] = root_id
            comment["side"] = side
            comment["commit_id"] = commit_id
            comment.pop("parent", None)
            if parent is not None:
                comment["parent"] = parent
            comments.append(comment)

        requests = collect_context_requests(comments, [])

        self.assertEqual(3, len(requests))
        self.assertEqual(
            {None, 2, 3}, {request.comparison_parent for request in requests}
        )
        endpoints = {request_endpoint(request) for request in requests}
        stem = (
            "/changes/101/revisions/3/files/"
            "gcc%2Ftree%20example%25.cc/diff?context=50"
        )
        self.assertEqual(
            {stem, f"{stem}&parent=2", f"{stem}&parent=3"}, endpoints
        )
        self.assertEqual(3, len({request.artifact_key for request in requests}))
        self.assertEqual(
            3,
            len(
                {
                    artifact_path(Path("/synthetic/corpus"), request)
                    for request in requests
                }
            ),
        )

    def test_omitted_merge_parent_rejects_revision_as_auto_merge(self) -> None:
        with self.assertRaisesRegex(ContextExportError, "revision|auto-merge"):
            self.omitted_parent_change_context("a" * 40)

    def test_omitted_merge_parent_rejects_each_real_parent_as_auto_merge(
        self,
    ) -> None:
        for parent_commit in ("b" * 40, "c" * 40):
            with self.subTest(parent_commit=parent_commit), self.assertRaisesRegex(
                ContextExportError, "parent|auto-merge"
            ):
                self.omitted_parent_change_context(parent_commit)

    def test_omitted_merge_parent_rejects_disagreeing_auto_merge_ids(self) -> None:
        with self.assertRaisesRegex(ContextExportError, "disagree"):
            self.omitted_parent_change_context("d" * 40, "e" * 40)

    def test_omitted_merge_parent_accepts_distinct_auto_merge_id(self) -> None:
        change_context = self.omitted_parent_change_context("d" * 40)

        self.assertEqual(
            {"kind": "auto_merge", "commit": "d" * 40},
            change_context["comparison_base"],
        )

    def test_parent_side_commit_message_uses_exact_diff_endpoint(self) -> None:
        comment = deepcopy(
            next(
                item
                for item in sample_comments()
                if item.get("file") == "/COMMIT_MSG"
            )
        )
        comment["side"] = "PARENT"
        comment["parent"] = 2
        comment["commit_id"] = "c" * 40

        request = collect_context_requests([comment], [])[0]

        self.assertEqual("file_diff", request.kind)
        self.assertEqual(2, request.comparison_parent)
        self.assertEqual(
            (
                "/changes/102/revisions/4/files/%2FCOMMIT_MSG/diff"
                "?context=50&parent=2"
            ),
            request_endpoint(request),
        )

    def test_parent_side_patchset_pseudo_location_fails_closed(self) -> None:
        comment = deepcopy(
            next(
                item
                for item in sample_comments()
                if item.get("file") == "/PATCHSET_LEVEL"
            )
        )
        comment["side"] = "PARENT"
        comment["parent"] = 2

        with self.assertRaisesRegex(ContextExportError, "PARENT|parent"):
            collect_context_requests([comment], [])


class RealCorpusMetadataTests(unittest.TestCase):
    def test_real_corpus_request_metadata_invariants(self) -> None:
        corpus = ROOT / "review-data"
        requests = load_context_requests(corpus)
        sources = [
            (request, source)
            for request in requests
            for source in request.sources
        ]

        self.assertEqual(859, len(requests))
        self.assertEqual(2_621, len(sources))
        self.assertEqual(7_009, sum(len(source["comments"]) for _, source in sources))
        self.assertEqual(
            {"commit_message": 98, "file_diff": 684, "patchset": 77},
            dict(Counter(request.kind for request in requests)),
        )
        self.assertEqual(
            {
                "commit_message_root": 118,
                "inline_root": 2_421,
                "patch_set_root": 82,
            },
            dict(Counter(source["source_kind"] for _, source in sources)),
        )
        self.assertTrue(all(source["resolved"] is True for _, source in sources))
        self.assertTrue(
            all(source["change_status"] == "MERGED" for _, source in sources)
        )
        self.assertNotIn("/CHANGE_MESSAGE", {request.file for request in requests})
        self.assertEqual(
            len(requests), len({request.artifact_key for request in requests})
        )
        self.assertEqual(
            len(requests),
            len({artifact_path(Path("/metadata-only"), request) for request in requests}),
        )
        all_generated_paths = {
            path
            for request in requests
            for path in (
                artifact_path(Path("/metadata-only"), request),
                failure_artifact_path(Path("/metadata-only"), request),
            )
        }
        self.assertEqual(2 * len(requests), len(all_generated_paths))

        expected_ranges: dict[tuple[object, ...], object] = {}
        comments_path = corpus / "derived" / "comments.jsonl"
        threads_path = corpus / "derived" / "threads.jsonl"
        eligible_roots = {
            (thread["project"], thread["change_number"], thread["root_id"])
            for thread in (
                json.loads(line)
                for line in threads_path.read_text(encoding="utf-8").splitlines()
            )
            if thread.get("status") == "MERGED"
            and thread.get("resolved") is True
            and thread.get("is_substantive") is True
        }
        for line in comments_path.read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            if (
                record.get("is_substantive") is True
                and record.get("is_root") is True
                and (
                    record.get("project"),
                    record.get("change_number"),
                    record.get("id"),
                )
                in eligible_roots
                and "range" in record
            ):
                key = (
                    record["project"],
                    record["change_number"],
                    record["patch_set"],
                    record["file"],
                    record["id"],
                )
                expected_ranges[key] = record["range"]
        actual_ranges = {
            (
                request.project,
                request.change_number,
                request.patch_set,
                request.file,
                source["root_id"],
            ): source["range"]
            for request, source in sources
            if "range" in source
        }
        self.assertEqual(257, len(expected_ranges))
        self.assertEqual(expected_ranges, actual_ranges)

        parent_sources = [
            (request, source)
            for request, source in sources
            if source.get("side") == "PARENT"
        ]
        self.assertEqual(21, len(parent_sources))
        self.assertEqual(
            19,
            len(
                {
                    (request.project, request.change_number, request.patch_set)
                    for request, _source in parent_sources
                }
            ),
        )
        self.assertTrue(
            all(request.comparison_parent is None for request, _source in parent_sources)
        )
        for request, source in parent_sources:
            bundle = json.loads(
                (
                    corpus
                    / "raw"
                    / request.project
                    / f"{request.change_number}.json"
                ).read_text(encoding="utf-8")
            )
            revision_commits = [
                commit
                for commit, revision in bundle["detail"]["revisions"].items()
                if revision.get("_number") == request.patch_set
            ]
            self.assertEqual(1, len(revision_commits))
            self.assertIsInstance(source.get("commit_id"), str)
            self.assertNotEqual(
                revision_commits[0].lower(), str(source["commit_id"]).lower()
            )


class ContextEndpointTests(unittest.TestCase):
    def setUp(self) -> None:
        self.requests = collect_context_requests(sample_comments(), sample_threads())

    def request_for(self, kind: str) -> object:
        return next(request for request in self.requests if request.kind == kind)

    def test_file_diff_uses_encoded_read_only_endpoint_and_bounded_context(self) -> None:
        path = (
            "/changes/101/revisions/3/files/"
            "gcc%2Ftree%20example%25.cc/diff?context=50"
        )
        client = FakeGerritClient({path: diff_payload()})

        artifact = fetch_context_artifact(
            client, self.request_for("file_diff"), context=MAX_DIFF_CONTEXT
        )

        self.assertEqual([path], client.paths)
        self.assertEqual(diff_payload(), artifact["payload"])
        self.assertEqual(50, artifact["diff_context"])

    def test_commit_message_uses_virtual_diff_to_materialize_gerrit_line(self) -> None:
        comment = deepcopy(
            next(
                item
                for item in sample_comments()
                if item.get("file") == "/COMMIT_MSG"
            )
        )
        comment["line"] = 7
        request = collect_context_requests([comment], [])[0]
        path = (
            "/changes/102/revisions/4/files/"
            "%2FCOMMIT_MSG/diff?context=50"
        )
        payload = commit_message_diff_payload()
        client = FakeGerritClient({path: payload})

        artifact = fetch_context_artifact(client, request)

        self.assertEqual([path], client.paths)
        self.assertEqual(payload, artifact["payload"])
        self.assertEqual(50, artifact["diff_context"])

    def test_fetch_rejects_commit_message_diff_web_link_authentication_urls(self) -> None:
        request = self.request_for("commit_message")
        path = request_endpoint(request)
        cases = (
            (
                "url",
                "https://synthetic-user:opaque-secret@evil.invalid/review",
            ),
            (
                "image_url",
                "https://evil.invalid/icon?access_token=opaque-secret",
            ),
        )

        for field, credential_url in cases:
            payload = commit_message_diff_payload()
            web_link = {
                "name": "synthetic",
                "url": "https://example.invalid/review",
                "image_url": "https://example.invalid/icon.png",
            }
            web_link[field] = credential_url
            payload["meta_b"]["web_links"] = [web_link]
            with self.subTest(field=field):
                try:
                    fetch_context_artifact(
                        FakeGerritClient({path: payload}), request
                    )
                except ContextExportError as exc:
                    self.assertNotIn("opaque-secret", str(exc))
                else:
                    self.fail("credential-bearing commit-message WebLinkInfo was accepted")

    def test_fetch_accepts_ordinary_commit_message_diff_web_links(self) -> None:
        request = self.request_for("commit_message")
        path = request_endpoint(request)
        payload = commit_message_diff_payload()
        payload["meta_b"]["web_links"] = [
            {
                "name": "synthetic",
                "url": "https://example.invalid/review?view=unified",
                "image_url": "/plugins/icons/review.png?theme=dark",
                "tooltip": "Open review",
            }
        ]

        artifact = fetch_context_artifact(
            FakeGerritClient({path: payload}), request
        )

        self.assertEqual(payload, artifact["payload"])

    def test_patchset_uses_revision_files_endpoint(self) -> None:
        path = "/changes/103/revisions/5/files"
        client = FakeGerritClient({path: files_payload()})

        artifact = fetch_context_artifact(client, self.request_for("patchset"))

        self.assertEqual([path], client.paths)
        self.assertEqual(files_payload(), artifact["payload"])
        self.assertNotIn("diff_context", artifact)

    def test_diff_context_cannot_exceed_the_conservative_bound(self) -> None:
        client = FakeGerritClient({})
        for invalid in (0, MAX_DIFF_CONTEXT + 1):
            with self.subTest(context=invalid):
                with self.assertRaises(ValueError):
                    fetch_context_artifact(
                        client, self.request_for("file_diff"), context=invalid
                    )
        self.assertEqual([], client.paths)

    def test_fetch_rejects_malformed_inner_diff_and_file_info(self) -> None:
        file_request = self.request_for("file_diff")
        patch_request = self.request_for("patchset")
        file_path = request_path = (
            "/changes/101/revisions/3/files/"
            "gcc%2Ftree%20example%25.cc/diff?context=50"
        )
        patch_path = "/changes/103/revisions/5/files"
        malformed_payloads = (
            (
                file_request,
                file_path,
                {"change_type": "MODIFIED", "content": [{}]},
            ),
            (
                file_request,
                request_path,
                {"change_type": "MODIFIED", "content": [{"ab": "not-an-array"}]},
            ),
            (
                patch_request,
                patch_path,
                {"gcc/example.cc": {"lines_inserted": "four"}},
            ),
        )
        for request, path, payload in malformed_payloads:
            with self.subTest(payload=payload):
                client = FakeGerritClient({path: payload})
                with self.assertRaisesRegex(ContextExportError, "malformed|DiffInfo|files"):
                    fetch_context_artifact(client, request)

    def test_fetch_accepts_nested_per_line_intraline_edits(self) -> None:
        request = single_file_request("gcc/tree example%.cc")
        path = (
            "/changes/101/revisions/3/files/"
            "gcc%2Ftree%20example%25.cc/diff?context=50"
        )
        payload = diff_payload()
        payload["meta_a"]["lines"] = 1
        payload["meta_b"]["lines"] = 1
        payload["content"] = [
            {
                "a": ["synthetic old line"],
                "b": ["synthetic new line"],
                "edit_a": [[10, 3]],
                "edit_b": [[10, 3]],
            }
        ]

        artifact = fetch_context_artifact(
            FakeGerritClient({path: payload}), request
        )

        self.assertEqual(payload, artifact["payload"])

    def test_fetch_rejects_missing_required_diff_info_structure(self) -> None:
        request = self.request_for("file_diff")
        path = (
            "/changes/101/revisions/3/files/"
            "gcc%2Ftree%20example%25.cc/diff?context=50"
        )
        malformed: list[tuple[str, dict[str, object]]] = []
        for field in ("meta_a", "meta_b"):
            payload = diff_payload()
            del payload[field]
            malformed.append((field, payload))
        invalid_intraline = diff_payload()
        invalid_intraline["content"] = [
            {"ab": ["synthetic unchanged"], "edit_a": [[0, 1]]}
        ]
        malformed.append(("edit_a_without_replacement", invalid_intraline))
        invalid_added = diff_payload()
        invalid_added["change_type"] = "ADDED"
        invalid_added.pop("meta_a")
        invalid_added.pop("meta_b")
        malformed.append(("added_without_meta_b", invalid_added))

        for case, payload in malformed:
            with self.subTest(case=case):
                with self.assertRaisesRegex(ContextExportError, "DiffInfo"):
                    fetch_context_artifact(
                        FakeGerritClient({path: payload}), request
                    )

    def test_fetch_accepts_binary_added_diff_with_conditional_metadata(self) -> None:
        request = single_file_request("gcc/new.bin", line=None)
        path = (
            "/changes/101/revisions/3/files/gcc%2Fnew.bin/diff?context=50"
        )
        payload = {
            "change_type": "ADDED",
            "meta_b": {
                "name": "gcc/new.bin",
                "content_type": "application/octet-stream",
                "lines": 0,
            },
            "diff_header": ["diff --git a/gcc/new.bin b/gcc/new.bin"],
            "binary": True,
        }

        artifact = fetch_context_artifact(
            FakeGerritClient({path: payload}), request
        )

        self.assertEqual(payload, artifact["payload"])

    def test_fetch_accepts_default_diff_without_nonempty_patch_header(self) -> None:
        request = self.request_for("file_diff")
        path = (
            "/changes/101/revisions/3/files/"
            "gcc%2Ftree%20example%25.cc/diff?context=50"
        )
        payload = diff_payload()
        del payload["diff_header"]

        try:
            artifact = fetch_context_artifact(
                FakeGerritClient({path: payload}), request
            )
        except ContextExportError as exc:
            self.fail(f"official headerless DiffInfo was rejected: {exc}")

        self.assertEqual(payload, artifact["payload"])

    def test_fetch_accepts_gerrit_39_failure_intraline_status(self) -> None:
        request = self.request_for("file_diff")
        path = (
            "/changes/101/revisions/3/files/"
            "gcc%2Ftree%20example%25.cc/diff?context=50"
        )
        payload = diff_payload()
        payload["intraline_status"] = "FAILURE"

        try:
            artifact = fetch_context_artifact(
                FakeGerritClient({path: payload}), request
            )
        except ContextExportError as exc:
            self.fail(f"Gerrit 3.9 intraline status was rejected: {exc}")

        self.assertEqual(payload, artifact["payload"])

    def test_fetch_rejects_invalid_diff_info_change_type_and_binary(self) -> None:
        request = self.request_for("file_diff")
        path = (
            "/changes/101/revisions/3/files/"
            "gcc%2Ftree%20example%25.cc/diff?context=50"
        )
        invalid_values = (
            ("change_type", "SYNTHETIC"),
            ("binary", "false"),
            ("binary", 1),
        )

        for field, value in invalid_values:
            payload = diff_payload()
            payload[field] = value
            with self.subTest(field=field, value=value):
                with self.assertRaisesRegex(ContextExportError, "DiffInfo"):
                    fetch_context_artifact(
                        FakeGerritClient({path: payload}), request
                    )

    def test_fetch_validates_official_optional_diff_info_types(self) -> None:
        request = self.request_for("file_diff")
        path = (
            "/changes/101/revisions/3/files/"
            "gcc%2Ftree%20example%25.cc/diff?context=50"
        )
        malformed: list[tuple[str, dict[str, object]]] = []

        for field, value in (
            ("intraline_status", "SYNTHETIC"),
            ("diff_header", ["valid", 7]),
            (
                "meta_a",
                {
                    "name": "gcc/tree example%.cc",
                    "content_type": "text/x-c++src",
                    "lines": "one",
                },
            ),
            (
                "web_links",
                [
                    {
                        "name": "synthetic",
                        "url": "https://example.invalid/diff",
                        "show_on_side_by_side_diff_view": "true",
                        "show_on_unified_diff_view": False,
                    }
                ],
            ),
            (
                "edit_web_links",
                [{"name": "synthetic", "url": 7}],
            ),
        ):
            payload = diff_payload()
            payload[field] = value
            malformed.append((field, payload))

        for field in ("due_to_rebase", "due_to_move", "common"):
            payload = diff_payload()
            payload["content"] = [{"ab": ["synthetic"], field: "true"}]
            malformed.append((field, payload))

        for field, payload in malformed:
            with self.subTest(field=field):
                with self.assertRaisesRegex(ContextExportError, "DiffInfo"):
                    fetch_context_artifact(
                        FakeGerritClient({path: payload}), request
                    )

    def test_fetch_rejects_incomplete_nested_gerrit_entities(self) -> None:
        request = self.request_for("file_diff")
        path = (
            "/changes/101/revisions/3/files/"
            "gcc%2Ftree%20example%25.cc/diff?context=50"
        )
        malformed_values = (
            ("meta_a", {}),
            (
                "meta_a",
                {
                    "name": "gcc/example.cc",
                    "content_type": "text/x-c++src",
                    "lines": 1,
                    "web_links": [{}],
                },
            ),
            (
                "web_links",
                [
                    {
                        "name": "synthetic",
                        "url": "https://example.invalid/diff",
                    }
                ],
            ),
            (
                "web_links",
                [
                    {
                        "name": "synthetic",
                        "url": "https://example.invalid/diff",
                        "show_on_side_by_side_diff_view": False,
                        "show_on_unified_diff_view": None,
                    }
                ],
            ),
            ("edit_web_links", [{}]),
        )

        for field, value in malformed_values:
            payload = diff_payload()
            payload[field] = value
            with self.subTest(field=field, value=value):
                with self.assertRaisesRegex(ContextExportError, "DiffInfo"):
                    fetch_context_artifact(
                        FakeGerritClient({path: payload}), request
                    )

    def test_fetch_accepts_semantically_usable_nullable_diff_web_link_flags(
        self,
    ) -> None:
        request = self.request_for("file_diff")
        path = (
            "/changes/101/revisions/3/files/"
            "gcc%2Ftree%20example%25.cc/diff?context=50"
        )
        links = (
            {"show_on_side_by_side_diff_view": True},
            {"show_on_unified_diff_view": True},
            {
                "show_on_side_by_side_diff_view": True,
                "show_on_unified_diff_view": None,
            },
            {
                "show_on_side_by_side_diff_view": False,
                "show_on_unified_diff_view": True,
            },
        )

        for flags in links:
            with self.subTest(flags=flags):
                payload = diff_payload()
                payload["web_links"] = [
                    {
                        "name": "synthetic",
                        "url": "https://example.invalid/diff",
                        **flags,
                    }
                ]

                try:
                    artifact = fetch_context_artifact(
                        FakeGerritClient({path: payload}), request
                    )
                except ContextExportError as exc:
                    self.fail(f"official DiffWebLinkInfo was rejected: {exc}")

                self.assertEqual(payload, artifact["payload"])

    def test_fetch_accepts_fully_typed_official_diff_info(self) -> None:
        request = single_file_request("gcc/new.cc")
        path = (
            "/changes/101/revisions/3/files/gcc%2Fnew.cc/diff?context=50"
        )
        web_link = {
            "name": "synthetic",
            "url": "https://example.invalid/file",
            "image_url": "https://example.invalid/icon.png",
        }
        payload = {
            "meta_a": {
                "name": "gcc/old.cc",
                "content_type": "text/x-c++src",
                "lines": 1,
                "web_links": [web_link],
            },
            "meta_b": {
                "name": "gcc/new.cc",
                "content_type": "text/x-c++src",
                "lines": 1,
            },
            "change_type": "RENAMED",
            "intraline_status": "OK",
            "diff_header": ["diff --git a/gcc/old.cc b/gcc/new.cc"],
            "content": [
                {
                    "a": ["synthetic old line"],
                    "b": ["synthetic new line"],
                    "edit_a": [[10, 3]],
                    "edit_b": [[10, 3]],
                    "due_to_rebase": False,
                    "due_to_move": True,
                    "common": False,
                }
            ],
            "web_links": [
                {
                    **web_link,
                    "show_on_side_by_side_diff_view": True,
                    "show_on_unified_diff_view": False,
                }
            ],
            "edit_web_links": [web_link],
            "binary": False,
        }

        artifact = fetch_context_artifact(
            FakeGerritClient({path: payload}), request
        )

        self.assertEqual(payload, artifact["payload"])

    def test_fetch_validates_official_optional_file_info_types(self) -> None:
        request = self.request_for("patchset")
        path = "/changes/103/revisions/5/files"
        invalid_values = (
            ("status", "RENAMED"),
            ("status", "M"),
            ("old_mode", "100644"),
            ("new_mode", False),
            ("old_sha", 7),
            ("new_sha", []),
            ("lines_inserted", -1),
            ("size", -1),
        )

        for field, value in invalid_values:
            payload = {"gcc/example.cc": {field: value}}
            with self.subTest(field=field, value=value):
                with self.assertRaisesRegex(ContextExportError, "files"):
                    fetch_context_artifact(
                        FakeGerritClient({path: payload}), request
                    )

    def test_fetch_accepts_empty_and_fully_populated_file_info(self) -> None:
        request = self.request_for("patchset")
        path = "/changes/103/revisions/5/files"
        payload = {
            "gcc/modified.cc": {},
            "gcc/renamed.cc": {
                "status": "R",
                "binary": False,
                "old_path": "gcc/old.cc",
                "lines_inserted": 4,
                "lines_deleted": 2,
                "size_delta": 12,
                "size": 128,
                "old_mode": 33188,
                "new_mode": 33261,
                "old_sha": "a" * 40,
                "new_sha": "b" * 40,
            },
        }

        artifact = fetch_context_artifact(
            FakeGerritClient({path: payload}), request
        )

        self.assertEqual(payload, artifact["payload"])

    def test_artifact_names_are_percent_encoded_and_cannot_add_path_components(self) -> None:
        comments = [
            {
                "project": "hgcc",
                "change_number": 106,
                "kind": "human_inline",
                "file": "../gcc/space %雪.cc",
                "id": "safe-name-root",
                "patch_set": 2,
                "line": 1,
                "is_root": True,
                "is_substantive": True,
                "message": "Synthetic safe-name source",
            }
        ]
        request = collect_context_requests(comments, [])[0]

        path = artifact_path(Path("/synthetic/corpus"), request)

        self.assertEqual(
            Path("/synthetic/corpus/context/hgcc/106/2"), path.parent
        )
        self.assertEqual("..%2Fgcc%2Fspace%20%25%E9%9B%AA.cc.json", path.name)
        self.assertNotIn("/", path.name)
        self.assertNotIn("\\", path.name)

    def test_special_location_artifact_names_match_canonical_context_refs(self) -> None:
        commit = self.request_for("commit_message")
        patchset = self.request_for("patchset")

        self.assertEqual(
            "%2FCOMMIT_MSG.json", artifact_path(Path("/tmp/c"), commit).name
        )
        self.assertEqual(
            "%2FPATCHSET_LEVEL.json", artifact_path(Path("/tmp/c"), patchset).name
        )

    def test_special_location_and_same_named_real_file_never_collide(self) -> None:
        comments = [
            next(
                comment
                for comment in sample_comments()
                if comment.get("file") == "/COMMIT_MSG"
            ),
            {
                "project": "hgcc-plugin",
                "change_number": 102,
                "kind": "human_inline",
                "file": "COMMIT_MSG",
                "id": "real-file-root",
                "patch_set": 4,
                "line": 1,
                "is_root": True,
                "is_substantive": True,
                "message": "Synthetic real-file source",
            },
        ]

        requests = collect_context_requests(comments, [])
        names = {artifact_path(Path("/tmp/c"), request).name for request in requests}

        self.assertEqual(2, len(requests))
        self.assertEqual({"%2FCOMMIT_MSG.json", "COMMIT_MSG.json"}, names)

    def test_failure_sibling_cannot_collide_with_another_success_artifact(self) -> None:
        comments = []
        for root_id, file_name in (
            ("plain-root", "gcc/example.cc"),
            ("suffix-root", "gcc/example.cc.failure"),
        ):
            comments.append(
                {
                    "project": "hgcc",
                    "change_number": 107,
                    "kind": "human_inline",
                    "file": file_name,
                    "id": root_id,
                    "patch_set": 2,
                    "line": 1,
                    "is_root": True,
                    "is_substantive": True,
                    "message": "synthetic path-collision source",
                }
            )
        plain, suffixed = collect_context_requests(comments, [])
        if plain.file.endswith(".failure"):
            plain, suffixed = suffixed, plain

        paths = {
            artifact_path(Path("/tmp/c"), plain),
            failure_artifact_path(Path("/tmp/c"), plain),
            artifact_path(Path("/tmp/c"), suffixed),
            failure_artifact_path(Path("/tmp/c"), suffixed),
        }

        self.assertEqual(4, len(paths))
        self.assertEqual(
            artifact_path(Path("/tmp/c"), plain).parent,
            failure_artifact_path(Path("/tmp/c"), plain).parent,
        )
        self.assertTrue(
            failure_artifact_path(Path("/tmp/c"), plain).name.endswith(
                ".failure.json"
            )
        )


class ContextPersistenceTests(unittest.TestCase):
    def test_programmatic_exporter_uses_production_gerrit_url_by_default(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)

            manifest = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )

            self.assertEqual("https://gerrit.hygon.cn", manifest["base_url"])

    def test_programmatic_exporter_rejects_explicit_empty_base_url(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)

            with self.assertRaisesRegex(ContextExportError, "base URL"):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    base_url="",
                )

    def test_unsupported_raw_bundle_schema_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            path = corpus / "raw" / "hgcc" / "101.json"
            bundle = json.loads(path.read_text(encoding="utf-8"))
            bundle["schema_version"] = 2
            write_canonical_json(path, bundle)
            client = FakeGerritClient(response_map())

            with self.assertRaisesRegex(ContextExportError, "source|raw"):
                export_contexts(client, corpus, workers=1, resume=False)

            self.assertEqual([], client.paths)
            self.assertFalse((corpus / "context-manifest.json").exists())

    def test_raw_detail_project_mismatch_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            path = corpus / "raw" / "hgcc" / "101.json"
            bundle = json.loads(path.read_text(encoding="utf-8"))
            bundle["detail"]["project"] = "hgcc-plugin"
            write_canonical_json(path, bundle)
            client = FakeGerritClient(response_map())

            with self.assertRaisesRegex(ContextExportError, "source|raw"):
                export_contexts(client, corpus, workers=1, resume=False)

            self.assertEqual([], client.paths)
            self.assertFalse((corpus / "context-manifest.json").exists())

    def test_raw_detail_change_number_mismatch_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            path = corpus / "raw" / "hgcc" / "101.json"
            bundle = json.loads(path.read_text(encoding="utf-8"))
            bundle["detail"]["_number"] = 999
            write_canonical_json(path, bundle)
            client = FakeGerritClient(response_map())

            with self.assertRaisesRegex(ContextExportError, "source|raw"):
                export_contexts(client, corpus, workers=1, resume=False)

            self.assertEqual([], client.paths)
            self.assertFalse((corpus / "context-manifest.json").exists())

    def test_malformed_raw_revision_identity_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            path = corpus / "raw" / "hgcc" / "101.json"
            bundle = json.loads(path.read_text(encoding="utf-8"))
            revision = bundle["detail"]["revisions"].pop(synthetic_commit(101))
            bundle["detail"]["revisions"]["not-a-commit"] = revision
            write_canonical_json(path, bundle)
            client = FakeGerritClient(response_map())

            with self.assertRaisesRegex(ContextExportError, "source|raw"):
                export_contexts(client, corpus, workers=1, resume=False)

            self.assertEqual([], client.paths)
            self.assertFalse((corpus / "context-manifest.json").exists())

    def test_revision_commit_id_must_match_raw_revision_before_fetch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            comments = sample_comments()
            comments[0]["commit_id"] = "f" * 40
            comments[1]["commit_id"] = "f" * 40
            replace_corpus_comments(corpus, comments)
            client = FakeGerritClient(response_map())

            manifest = export_contexts(client, corpus, workers=1, resume=False)

            failures = [
                item
                for item in manifest["failed_requests"]
                if item["change_number"] == 101
            ]
            self.assertEqual(1, len(failures))
            self.assertEqual("source", failures[0]["stage"])
            self.assertNotIn(
                next(path for path in response_map() if "/diff?" in path),
                client.paths,
            )

    def test_parent_commit_id_must_match_the_explicit_parent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            comment = deepcopy(sample_comments()[0])
            comment["id"] = "explicit-parent-root"
            comment["side"] = "PARENT"
            comment["parent"] = 2
            comment["commit_id"] = "d" * 40
            replace_corpus_comments(corpus, [comment])
            diff_path = (
                "/changes/101/revisions/3/files/"
                "gcc%2Ftree%20example%25.cc/diff?context=50&parent=2"
            )
            commit_path = "/changes/101/revisions/3/commit"
            commit = commit_payload(commit=synthetic_commit(101))
            commit["parents"] = [
                {"commit": "b" * 40, "subject": "Synthetic first parent"},
                {"commit": "c" * 40, "subject": "Synthetic second parent"},
            ]
            client = FakeGerritClient(
                {diff_path: diff_payload(), commit_path: commit}
            )

            manifest = export_contexts(client, corpus, workers=1, resume=False)

            self.assertEqual(1, len(manifest["failed_requests"]))
            self.assertEqual("response_validation", manifest["failed_requests"][0]["reason"])
            self.assertEqual([commit_path], client.paths)
            self.assertFalse(
                (corpus / manifest["requests"][0]["artifact"]).exists()
            )

    def test_invalid_parent_source_cannot_become_permanent_diff_evidence(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            comment = deepcopy(sample_comments()[0])
            comment["id"] = "invalid-permanent-parent-root"
            comment["side"] = "PARENT"
            comment["parent"] = 2
            comment["commit_id"] = "d" * 40
            replace_corpus_comments(corpus, [comment])
            diff_path = (
                "/changes/101/revisions/3/files/"
                "gcc%2Ftree%20example%25.cc/diff?context=50&parent=2"
            )
            commit_path = "/changes/101/revisions/3/commit"
            commit = commit_payload(commit=synthetic_commit(101))
            commit["parents"] = [
                {"commit": "b" * 40, "subject": "Synthetic first parent"},
                {"commit": "c" * 40, "subject": "Synthetic second parent"},
            ]
            client = FakeGerritClient(
                {
                    diff_path: GerritHTTPError(
                        "synthetic unavailable diff",
                        endpoint=diff_path,
                        http_status=404,
                        attempts=1,
                        reason="http_error",
                    ),
                    commit_path: commit,
                }
            )

            manifest = export_contexts(client, corpus, workers=1, resume=False)

            self.assertEqual(0, manifest["permanent_requests"])
            self.assertEqual(1, len(manifest["failed_requests"]))
            self.assertEqual("response_validation", manifest["failed_requests"][0]["reason"])
            self.assertEqual([commit_path], client.paths)

    def test_explicit_parent_number_must_exist_in_revision_commit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            comment = deepcopy(sample_comments()[0])
            comment["id"] = "missing-parent-root"
            comment["side"] = "PARENT"
            comment["parent"] = 3
            comment.pop("commit_id", None)
            replace_corpus_comments(corpus, [comment])
            diff_path = (
                "/changes/101/revisions/3/files/"
                "gcc%2Ftree%20example%25.cc/diff?context=50&parent=3"
            )
            commit_path = "/changes/101/revisions/3/commit"
            commit = commit_payload(commit=synthetic_commit(101))
            commit["parents"] = [
                {"commit": "b" * 40, "subject": "Synthetic first parent"},
                {"commit": "c" * 40, "subject": "Synthetic second parent"},
            ]
            client = FakeGerritClient(
                {diff_path: diff_payload(), commit_path: commit}
            )

            manifest = export_contexts(client, corpus, workers=1, resume=False)

            self.assertEqual(1, len(manifest["failed_requests"]))
            self.assertEqual("response_validation", manifest["failed_requests"][0]["reason"])
            self.assertEqual([commit_path], client.paths)

    def test_explicit_parent_commit_identity_must_be_well_formed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            comment = deepcopy(sample_comments()[0])
            comment["id"] = "malformed-parent-commit-root"
            comment["side"] = "PARENT"
            comment["parent"] = 2
            comment.pop("commit_id", None)
            replace_corpus_comments(corpus, [comment])
            diff_path = (
                "/changes/101/revisions/3/files/"
                "gcc%2Ftree%20example%25.cc/diff?context=50&parent=2"
            )
            commit_path = "/changes/101/revisions/3/commit"
            commit = commit_payload(commit=synthetic_commit(101))
            commit["parents"] = [
                {"commit": "b" * 40, "subject": "Synthetic first parent"},
                {"commit": "not-a-commit", "subject": "Malformed second parent"},
            ]
            client = FakeGerritClient(
                {diff_path: diff_payload(), commit_path: commit}
            )

            manifest = export_contexts(client, corpus, workers=1, resume=False)

            self.assertEqual(1, len(manifest["failed_requests"]))
            self.assertEqual(
                "response_validation", manifest["failed_requests"][0]["reason"]
            )
            self.assertEqual([commit_path], client.paths)
            self.assertFalse(
                (corpus / manifest["requests"][0]["artifact"]).exists()
            )

    def test_parent_commit_id_matches_selected_parent_not_revision(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            comment = deepcopy(sample_comments()[0])
            comment["id"] = "valid-parent-root"
            comment["side"] = "PARENT"
            comment["parent"] = 2
            comment["commit_id"] = "c" * 40
            replace_corpus_comments(corpus, [comment])
            diff_path = (
                "/changes/101/revisions/3/files/"
                "gcc%2Ftree%20example%25.cc/diff?context=50&parent=2"
            )
            commit_path = "/changes/101/revisions/3/commit"
            commit = commit_payload(commit=synthetic_commit(101))
            commit["parents"] = [
                {"commit": "b" * 40, "subject": "Synthetic first parent"},
                {"commit": "c" * 40, "subject": "Synthetic second parent"},
            ]
            client = FakeGerritClient(
                {diff_path: diff_payload(), commit_path: commit}
            )

            manifest = export_contexts(client, corpus, workers=1, resume=False)

            self.assertEqual([], manifest["failed_requests"])
            self.assertEqual([commit_path, diff_path], client.paths)
            request = manifest["requests"][0]
            self.assertEqual(2, request["comparison_parent"])
            self.assertIn("/parent-2/", request["artifact"])
            artifact = read_artifact(corpus, manifest)
            self.assertEqual("PARENT", artifact["sources"][0]["side"])
            self.assertEqual("c" * 40, artifact["sources"][0]["commit_id"])
            self.assertTrue(validate_context_export(corpus)["valid"])

    def test_parent_without_number_uses_default_comparison_endpoint(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            comment = deepcopy(sample_comments()[0])
            comment["id"] = "default-parent-root"
            comment["side"] = "PARENT"
            comment.pop("parent", None)
            comment["commit_id"] = "b" * 40
            replace_corpus_comments(corpus, [comment])
            diff_path = (
                "/changes/101/revisions/3/files/"
                "gcc%2Ftree%20example%25.cc/diff?context=50"
            )
            commit_path = "/changes/101/revisions/3/commit"
            commit = commit_payload(commit=synthetic_commit(101))
            commit["parents"] = [
                {"commit": "b" * 40, "subject": "Synthetic default parent"}
            ]
            client = FakeGerritClient(
                {diff_path: diff_payload(), commit_path: commit}
            )

            manifest = export_contexts(client, corpus, workers=1, resume=False)

            self.assertEqual([], manifest["failed_requests"])
            self.assertEqual([commit_path, diff_path], client.paths)
            self.assertNotIn("comparison_parent", manifest["requests"][0])
            self.assertTrue(validate_context_export(corpus)["valid"])

    def test_resume_reuses_current_permanent_evidence_without_gets(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            first = export_permanent_fixture(corpus)
            client = FakeGerritClient({})

            second = export_contexts(client, corpus, workers=1, resume=True)

            self.assertEqual([], client.paths)
            self.assertEqual(first, second)
            self.assertEqual(2, second["completed_requests"])
            self.assertEqual(1, second["permanent_requests"])
            self.assertEqual(0, second["resumed_requests"])
            permanent_request = next(
                item for item in second["requests"] if item["kind"] == "file_diff"
            )
            self.assertEqual("permanent", permanent_request["status"])
            self.assertTrue(validate_context_export(corpus)["valid"])
            self.assertEqual(
                first["permanent_failures"][0]["failure_artifact"],
                second["permanent_failures"][0]["failure_artifact"],
            )

    def test_resume_refetches_permanent_evidence_after_raw_revision_changes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            first = export_permanent_fixture(
                corpus, include_revision_commit_id=False
            )
            evidence_path = (
                corpus / first["permanent_failures"][0]["failure_artifact"]
            )
            raw_path = corpus / "raw" / "hgcc" / "101.json"
            bundle = json.loads(raw_path.read_text(encoding="utf-8"))
            revision = bundle["detail"]["revisions"].pop(synthetic_commit(101))
            new_revision = "f" * 40
            bundle["detail"]["revisions"][new_revision] = revision
            write_raw_bundle(corpus, bundle)
            responses = response_map()
            commit_path = "/changes/101/revisions/3/commit"
            responses[commit_path] = commit_payload(
                commit=new_revision,
                subject="Synthetic file subject at replacement revision",
            )
            client = FakeGerritClient(responses)

            second = export_contexts(client, corpus, workers=1, resume=True)

            diff_path = next(path for path in responses if "/diff?" in path)
            self.assertEqual(
                [
                    diff_path,
                    commit_path,
                    "/changes/103/revisions/5/files",
                    "/changes/103/revisions/5/commit",
                    (
                        "/changes/102/revisions/4/files/"
                        "%2FCOMMIT_MSG/diff?context=50"
                    ),
                    "/changes/102/revisions/4/commit",
                ],
                client.paths,
            )
            self.assertEqual(0, second["resumed_requests"])
            self.assertEqual(0, second["permanent_requests"])
            file_request = next(
                item for item in second["requests"] if item["kind"] == "file_diff"
            )
            self.assertEqual("completed", file_request["status"])
            self.assertFalse(evidence_path.exists())
            self.assertTrue(validate_context_export(corpus)["valid"])

    def test_no_resume_retries_permanent_and_success_removes_failure(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            first = export_permanent_fixture(corpus)
            evidence_path = (
                corpus / first["permanent_failures"][0]["failure_artifact"]
            )
            client = FakeGerritClient(response_map())

            second = export_contexts(client, corpus, workers=1, resume=False)

            diff_path = next(path for path in response_map() if "/diff?" in path)
            self.assertIn(diff_path, client.paths)
            self.assertEqual(3, second["completed_requests"])
            self.assertEqual(0, second["permanent_requests"])
            self.assertEqual(0, second["resumed_requests"])
            self.assertFalse(evidence_path.exists())
            self.assertTrue(validate_context_export(corpus)["valid"])

    def test_tampered_permanent_evidence_is_refetched_but_never_replaced(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            first = export_permanent_fixture(corpus)
            evidence_path = (
                corpus / first["permanent_failures"][0]["failure_artifact"]
            )
            evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
            evidence["source_digest"] = "0" * 64
            evidence_path.write_text(json.dumps(evidence), encoding="utf-8")
            tampered_bytes = evidence_path.read_bytes()
            client = FakeGerritClient(response_map())

            with self.assertRaisesRegex(
                ContextExportError, "generated context artifact changed"
            ):
                export_contexts(client, corpus, workers=1, resume=True)
            second = json.loads(
                (corpus / "context-manifest.json").read_text(encoding="utf-8")
            )

            diff_path = next(path for path in response_map() if "/diff?" in path)
            self.assertIn(diff_path, client.paths)
            self.assertEqual(2, second["resumed_requests"])
            self.assertEqual(0, second["permanent_requests"])
            self.assertEqual(1, len(second["failed_requests"]))
            self.assertEqual(tampered_bytes, evidence_path.read_bytes())
            self.assertFalse(validate_context_export(corpus)["valid"])

    def test_later_permanent_result_removes_stale_success_artifact(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            first = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            file_request = next(
                item for item in first["requests"] if item["kind"] == "file_diff"
            )
            success_path = corpus / file_request["artifact"]
            self.assertTrue(success_path.is_file())
            responses = response_map()
            diff_path = next(path for path in responses if "/diff?" in path)
            responses[diff_path] = GerritHTTPError(
                "synthetic permanent response",
                endpoint=diff_path,
                http_status=410,
                attempts=2,
                reason="http_error",
            )

            second = export_contexts(
                FakeGerritClient(responses), corpus, workers=1, resume=False
            )

            self.assertFalse(success_path.exists())
            self.assertEqual(1, second["permanent_requests"])
            self.assertTrue(
                (corpus / second["permanent_failures"][0]["failure_artifact"]).is_file()
            )
            self.assertTrue(validate_context_export(corpus)["valid"])

    def test_permanent_evidence_write_failure_remains_blocking(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            responses = response_map()
            diff_path = next(path for path in responses if "/diff?" in path)
            responses[diff_path] = GerritHTTPError(
                "synthetic permanent response",
                endpoint=diff_path,
                http_status=404,
                attempts=1,
                reason="http_error",
            )
            real_publish = _publish_generated_from_proof

            def fail_evidence_write(
                corpus_root: Path,
                target: dict[str, str],
                proof: dict[str, str],
            ) -> None:
                if target["path"].endswith(".failure.json"):
                    raise OSError("opaque-synthetic-evidence-write-secret")
                real_publish(corpus_root, target, proof)

            with patch(
                "scripts.gerrit_review_context._publish_generated_from_proof",
                side_effect=fail_evidence_write,
            ):
                manifest = export_contexts(
                    FakeGerritClient(responses),
                    corpus,
                    workers=1,
                    resume=False,
                )

            self.assertEqual(0, manifest["permanent_requests"])
            self.assertEqual(1, len(manifest["failed_requests"]))
            self.assertEqual("write", manifest["failed_requests"][0]["stage"])
            self.assertEqual(
                "artifact_write", manifest["failed_requests"][0]["reason"]
            )
            self.assertNotIn(
                "opaque-synthetic-evidence-write-secret", json.dumps(manifest)
            )

    def test_auth_failure_never_becomes_permanent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            responses = response_map()
            diff_path = next(path for path in responses if "/diff?" in path)
            responses[diff_path] = GerritAuthError(
                "synthetic authentication failure",
                endpoint=diff_path,
                http_status=403,
                attempts=1,
                reason="authentication",
            )

            manifest = export_contexts(
                FakeGerritClient(responses), corpus, workers=1, resume=False
            )

            self.assertEqual(0, manifest["permanent_requests"])
            self.assertEqual(1, len(manifest["failed_requests"]))
            self.assertEqual("authentication", manifest["failed_requests"][0]["reason"])
    def test_exact_404_and_410_persist_deterministic_permanent_evidence(self) -> None:
        for http_status in (404, 410):
            with (
                self.subTest(http_status=http_status),
                tempfile.TemporaryDirectory() as tmp,
            ):
                corpus = Path(tmp)
                make_corpus(corpus)
                responses = response_map()
                diff_path = next(path for path in responses if "/diff?" in path)
                responses[diff_path] = GerritHTTPError(
                    "Cookie: GerritAccount=opaque-synthetic-permanent-secret",
                    endpoint=diff_path,
                    http_status=http_status,
                    attempts=2,
                    reason="http_error",
                )

                first = export_contexts(
                    FakeGerritClient(responses),
                    corpus,
                    workers=1,
                    resume=False,
                )

                self.assertEqual([], first["failed_requests"])
                self.assertEqual(1, first.get("permanent_requests"))
                permanent = first.get("permanent_failures", [])
                self.assertEqual(1, len(permanent))
                entry = permanent[0]
                evidence_path = corpus / entry["failure_artifact"]
                self.assertTrue(evidence_path.is_file())
                evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
                self.assertEqual(diff_path, evidence["endpoint"])
                self.assertEqual(http_status, evidence["http_status"])
                self.assertEqual(2, evidence["attempts"])
                self.assertEqual("permanent_unavailable", evidence["reason"])
                self.assertIn("raw_revision_digest", evidence)
                self.assertRegex(evidence["raw_revision_digest"], r"^[0-9a-f]{64}$")
                self.assertEqual(
                    first["requests"][0]["source_digest"],
                    evidence["source_digest"],
                )
                self.assertEqual(
                    first["requests"][0]["source_root_ids"],
                    evidence["source_root_ids"],
                )
                self.assertEqual("permanent", first["requests"][0]["status"])
                self.assertTrue(
                    entry["failure_artifact"].endswith(".failure.json")
                )
                first_bytes = evidence_path.read_bytes()

                second = export_contexts(
                    FakeGerritClient(responses),
                    corpus,
                    workers=1,
                    resume=False,
                )

                self.assertEqual(1, second.get("permanent_requests"))
                self.assertEqual(first_bytes, evidence_path.read_bytes())
                serialized = json.dumps(second)
                self.assertNotIn("opaque-synthetic-permanent-secret", serialized)
                self.assertNotIn("opaque-synthetic-permanent-secret", evidence_path.read_text())

    def test_wrong_endpoint_404_remains_transient_without_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            responses = response_map()
            diff_path = next(path for path in responses if "/diff?" in path)
            responses[diff_path] = GerritHTTPError(
                "synthetic wrong endpoint",
                endpoint="/changes/999/revisions/1/commit",
                http_status=404,
                attempts=1,
                reason="http_error",
            )

            manifest = export_contexts(
                FakeGerritClient(responses), corpus, workers=1, resume=False
            )

            self.assertEqual(1, len(manifest["failed_requests"]))
            self.assertEqual(0, manifest.get("permanent_requests"))
            self.assertEqual([], manifest.get("permanent_failures", []))
            self.assertEqual([], list((corpus / "context").rglob("*.failure.json")))

    def test_export_deduplicates_shared_get_and_preserves_logical_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            second_diff_path = add_same_revision_file_request(corpus)
            responses = response_map()
            responses[second_diff_path] = simple_diff_payload("gcc/second.cc", 4)
            commit_path = "/changes/101/revisions/3/commit"

            class SlowCountingClient(FakeGerritClient):
                def get_json(self, path: str) -> object:
                    if path == commit_path:
                        time.sleep(0.05)
                    return super().get_json(path)

            client = SlowCountingClient(responses)

            manifest = export_contexts(
                client, corpus, workers=2, resume=False
            )

            self.assertEqual(1, client.paths.count(commit_path))
            self.assertEqual(1, client.paths.count(second_diff_path))
            self.assertEqual(4, manifest["expected_requests"])
            self.assertEqual(4, manifest["completed_requests"])
            self.assertEqual(4, len({item["artifact_key"] for item in manifest["requests"]}))
            source_roots: set[str] = set()
            for index in range(len(manifest["requests"])):
                source_roots.update(
                    source["root_id"]
                    for source in read_artifact(corpus, manifest, index)["sources"]
                )
            self.assertEqual(
                {
                    "root-file-a",
                    "root-file-b",
                    "root-thread-only",
                    "root-second-file",
                    "root-commit",
                    "root-patchset",
                },
                source_roots,
            )

    def test_shared_endpoint_failure_covers_every_dependent_request_once(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            second_diff_path = add_same_revision_file_request(corpus)
            responses = response_map()
            responses[second_diff_path] = simple_diff_payload("gcc/second.cc", 4)
            commit_path = "/changes/101/revisions/3/commit"
            responses[commit_path] = GerritHTTPError(
                "opaque-synthetic-secret",
                endpoint=commit_path,
                http_status=503,
                attempts=3,
                reason="http_error",
            )
            client = FakeGerritClient(responses)

            manifest = export_contexts(
                client, corpus, workers=2, resume=False
            )

            self.assertEqual(1, client.paths.count(commit_path))
            dependent_failures = [
                failure
                for failure in manifest["failed_requests"]
                if failure["change_number"] == 101
            ]
            self.assertEqual(2, len(dependent_failures))
            self.assertEqual(
                {"gcc/tree example%.cc", "gcc/second.cc"},
                {failure["file"] for failure in dependent_failures},
            )
            self.assertTrue(
                all(failure["endpoint"] == commit_path for failure in dependent_failures)
            )
            self.assertNotIn("opaque-synthetic-secret", json.dumps(manifest))

    def test_export_persists_exact_sources_and_patchset_description(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)

            manifest = export_contexts(
                FakeGerritClient(response_map()),
                corpus,
                workers=1,
                now=lambda: "2026-07-10T06:00:00Z",
                base_url="https://gerrit.example",
            )

            file_index = next(
                index
                for index, item in enumerate(manifest["requests"])
                if item["kind"] == "file_diff"
            )
            file_artifact = read_artifact(corpus, manifest, file_index)
            source = next(
                source
                for source in file_artifact["sources"]
                if source["root_id"] == "root-file-a"
            )
            self.assertEqual(sample_comments()[0]["range"], source["range"])
            self.assertEqual("MERGED", source["change_status"])
            self.assertTrue(source["resolved"])
            self.assertEqual(
                ["synthetic source text", "synthetic reply"],
                [comment["message"] for comment in source["comments"]],
            )
            self.assertEqual(diff_payload(), file_artifact["payload"])

            patch_index = next(
                index
                for index, item in enumerate(manifest["requests"])
                if item["kind"] == "patchset"
            )
            patch_artifact = read_artifact(corpus, manifest, patch_index)
            self.assertEqual(
                {
                    "commit": synthetic_commit(103),
                    "subject": "Synthetic patch-set subject at patch set 5",
                    "patch_set_description": "Synthetic patch set 5",
                    "parent_commits": ["b" * 40],
                    "comparison_base": None,
                },
                patch_artifact["change_context"],
            )

    def test_resume_skips_only_complete_current_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            first = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            resume_client = FakeGerritClient({})

            manifest = export_contexts(resume_client, corpus, workers=1, resume=True)

            self.assertEqual(first, manifest)
            self.assertEqual(0, manifest["resumed_requests"])
            self.assertEqual(3, manifest["completed_requests"])
            self.assertEqual([], manifest["failed_requests"])
            self.assertEqual([], resume_client.paths)

    def test_resume_removes_manifest_owned_artifact_for_disappeared_request(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            first = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            old_item = next(
                item for item in first["requests"] if item["change_number"] == 101
            )
            old_artifact = corpus / old_item["artifact"]
            comments = [
                item
                for item in sample_comments()
                if item.get("change_number") != 101
            ]
            replace_corpus_comments(corpus, comments)

            second = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1, resume=True
            )

            self.assertFalse(old_artifact.exists())
            self.assertEqual(2, second["expected_requests"])
            self.assertEqual(0, second["resumed_requests"])
            self.assertTrue(validate_context_export(corpus)["valid"])

    def test_resume_removes_old_artifact_when_request_relocates_to_parent(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            comment = deepcopy(sample_comments()[0])
            comment["id"] = "relocating-parent-root"
            replace_corpus_comments(corpus, [comment])
            initial_responses = response_map()
            initial = export_contexts(
                FakeGerritClient(
                    {
                        next(path for path in initial_responses if "/diff?" in path):
                            next(
                                value
                                for path, value in initial_responses.items()
                                if "/diff?" in path
                            ),
                        "/changes/101/revisions/3/commit": initial_responses[
                            "/changes/101/revisions/3/commit"
                        ],
                    }
                ),
                corpus,
                workers=1,
                resume=False,
            )
            old_artifact = corpus / initial["requests"][0]["artifact"]
            comment["side"] = "PARENT"
            comment["parent"] = 2
            comment["commit_id"] = "c" * 40
            replace_corpus_comments(corpus, [comment])
            parent_diff_path = (
                "/changes/101/revisions/3/files/"
                "gcc%2Ftree%20example%25.cc/diff?context=50&parent=2"
            )
            commit_path = "/changes/101/revisions/3/commit"
            commit = commit_payload(commit=synthetic_commit(101))
            commit["parents"] = [
                {"commit": "b" * 40, "subject": "Synthetic first parent"},
                {"commit": "c" * 40, "subject": "Synthetic second parent"},
            ]

            relocated = export_contexts(
                FakeGerritClient(
                    {parent_diff_path: diff_payload(), commit_path: commit}
                ),
                corpus,
                workers=1,
                resume=True,
            )

            self.assertFalse(old_artifact.exists())
            self.assertIn("/parent-2/", relocated["requests"][0]["artifact"])
            self.assertTrue(validate_context_export(corpus)["valid"])

    def test_resume_removes_manifest_owned_permanent_evidence_for_disappeared_request(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            first = export_permanent_fixture(corpus)
            old_evidence = (
                corpus / first["permanent_failures"][0]["failure_artifact"]
            )
            comments = [
                item
                for item in sample_comments()
                if item.get("change_number") != 101
            ]
            replace_corpus_comments(corpus, comments)

            second = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1, resume=True
            )

            self.assertFalse(old_evidence.exists())
            self.assertEqual(2, second["expected_requests"])
            self.assertEqual(0, second["resumed_requests"])
            self.assertTrue(validate_context_export(corpus)["valid"])

    def test_resume_removes_disappeared_owned_artifact_after_raw_revision_changes(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            first = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            old_item = next(
                item for item in first["requests"] if item["change_number"] == 101
            )
            old_artifact = corpus / old_item["artifact"]
            raw_path = corpus / "raw" / "hgcc" / "101.json"
            bundle = json.loads(raw_path.read_text(encoding="utf-8"))
            revision = bundle["detail"]["revisions"].pop(synthetic_commit(101))
            bundle["detail"]["revisions"]["f" * 40] = revision
            write_raw_bundle(corpus, bundle)
            replace_corpus_comments(
                corpus,
                [
                    item
                    for item in sample_comments()
                    if item.get("change_number") != 101
                ],
            )

            export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1, resume=True
            )

            self.assertFalse(old_artifact.exists())
            self.assertTrue(validate_context_export(corpus)["valid"])

    def test_resume_removes_disappeared_permanent_evidence_after_raw_revision_changes(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            first = export_permanent_fixture(corpus)
            old_evidence = (
                corpus / first["permanent_failures"][0]["failure_artifact"]
            )
            raw_path = corpus / "raw" / "hgcc" / "101.json"
            bundle = json.loads(raw_path.read_text(encoding="utf-8"))
            revision = bundle["detail"]["revisions"].pop(synthetic_commit(101))
            bundle["detail"]["revisions"]["f" * 40] = revision
            write_raw_bundle(corpus, bundle)
            replace_corpus_comments(
                corpus,
                [
                    item
                    for item in sample_comments()
                    if item.get("change_number") != 101
                ],
            )

            export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1, resume=True
            )

            self.assertFalse(old_evidence.exists())
            self.assertTrue(validate_context_export(corpus)["valid"])

    def test_resume_preserves_unmanifested_artifact_while_removing_owned_stale(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            first = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            old_item = next(
                item for item in first["requests"] if item["change_number"] == 101
            )
            old_artifact = corpus / old_item["artifact"]
            unmanifested = corpus / "context" / "user-owned.json"
            unmanifested.write_text('{"owner": "user"}\n', encoding="utf-8")
            replace_corpus_comments(
                corpus,
                [
                    item
                    for item in sample_comments()
                    if item.get("change_number") != 101
                ],
            )

            with self.assertRaisesRegex(
                ContextExportError, "generated context inventory is unsafe"
            ):
                export_contexts(
                    FakeGerritClient({}), corpus, workers=1, resume=True
                )

            self.assertFalse(old_artifact.exists())
            self.assertEqual(
                '{"owner": "user"}\n', unmanifested.read_text(encoding="utf-8")
            )
            report = validate_context_export(corpus)
            self.assertFalse(report["valid"])
            self.assertIn(
                "unexpected_artifact",
                {error["code"] for error in report["errors"]},
            )

    def test_resume_rejects_tampered_manifest_locator_without_escaping_corpus(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            make_corpus(corpus)
            first = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            old_item = next(
                item for item in first["requests"] if item["change_number"] == 101
            )
            old_artifact = corpus / old_item["artifact"]
            outside = root / "outside.json"
            outside.write_text('{"owner": "outside"}\n', encoding="utf-8")
            manifest_path = corpus / "context-manifest.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            manifest["requests"][0]["artifact"] = "../outside.json"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            replace_corpus_comments(
                corpus,
                [
                    item
                    for item in sample_comments()
                    if item.get("change_number") != 101
                ],
            )

            with self.assertRaises(ContextExportError):
                export_contexts(
                    FakeGerritClient({}), corpus, workers=1, resume=True
                )

            self.assertEqual(
                '{"owner": "outside"}\n', outside.read_text(encoding="utf-8")
            )
            self.assertTrue(old_artifact.exists())
            self.assertFalse(validate_context_export(corpus)["valid"])

    def test_resume_does_not_follow_manifested_artifact_symlink(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            make_corpus(corpus)
            first = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            old_item = next(
                item for item in first["requests"] if item["change_number"] == 101
            )
            old_artifact = corpus / old_item["artifact"]
            outside = root / "outside.json"
            outside.write_bytes(old_artifact.read_bytes())
            old_artifact.unlink()
            old_artifact.symlink_to(outside)
            replace_corpus_comments(
                corpus,
                [
                    item
                    for item in sample_comments()
                    if item.get("change_number") != 101
                ],
            )

            with self.assertRaisesRegex(
                ContextExportError, "generated transition path is unsafe"
            ):
                export_contexts(
                    FakeGerritClient({}), corpus, workers=1, resume=True
                )

            self.assertTrue(old_artifact.is_symlink())
            self.assertTrue(outside.is_file())
            self.assertFalse(validate_context_export(corpus)["valid"])

    def test_resume_does_not_follow_current_permanent_evidence_symlink(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            first = export_permanent_fixture(corpus)
            evidence_path = (
                corpus / first["permanent_failures"][0]["failure_artifact"]
            )
            outside = root / "outside-evidence.json"
            outside.write_bytes(evidence_path.read_bytes())
            evidence_path.unlink()
            evidence_path.symlink_to(outside)
            responses = {
                path: value
                for path, value in response_map().items()
                if path.startswith("/changes/101/")
            }
            client = FakeGerritClient(responses)

            with self.assertRaisesRegex(
                ContextExportError, "generated transition path is unsafe"
            ):
                export_contexts(client, corpus, workers=1, resume=True)
            second = json.loads(
                (corpus / "context-manifest.json").read_text(encoding="utf-8")
            )

            self.assertEqual(
                [
                    next(path for path in responses if "/diff?" in path),
                    "/changes/101/revisions/3/commit",
                ],
                client.paths,
            )
            self.assertEqual(0, second["permanent_requests"])
            self.assertEqual(2, second["resumed_requests"])
            self.assertTrue(evidence_path.is_symlink())
            self.assertTrue(outside.is_file())
            self.assertFalse(validate_context_export(corpus)["valid"])

    def test_resume_does_not_hide_manifested_artifact_beneath_directory_symlink(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            make_corpus(corpus)
            first = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            old_item = next(
                item for item in first["requests"] if item["change_number"] == 101
            )
            old_artifact = corpus / old_item["artifact"]
            change_directory = old_artifact.parents[1]
            outside_directory = root / "outside-change"
            os.rename(change_directory, outside_directory)
            change_directory.symlink_to(outside_directory, target_is_directory=True)
            replace_corpus_comments(
                corpus,
                [
                    item
                    for item in sample_comments()
                    if item.get("change_number") != 101
                ],
            )

            with self.assertRaisesRegex(
                ContextExportError, "generated transition path is unsafe"
            ):
                export_contexts(
                    FakeGerritClient({}), corpus, workers=1, resume=True
                )

            self.assertTrue(change_directory.is_symlink())
            self.assertTrue((outside_directory / "3" / old_artifact.name).is_file())
            report = validate_context_export(corpus)
            self.assertFalse(report["valid"])
            self.assertIn(
                "unexpected_artifact",
                {error["code"] for error in report["errors"]},
            )

    def test_resume_does_not_write_through_current_artifact_directory_symlink(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            make_corpus(corpus)
            first = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            old_item = next(
                item for item in first["requests"] if item["change_number"] == 101
            )
            old_artifact = corpus / old_item["artifact"]
            change_directory = old_artifact.parents[1]
            outside_directory = root / "outside-current-change"
            os.rename(change_directory, outside_directory)
            change_directory.symlink_to(outside_directory, target_is_directory=True)
            outside_artifact = outside_directory / "3" / old_artifact.name
            outside_before = outside_artifact.read_bytes()
            responses = {
                path: deepcopy(value)
                for path, value in response_map().items()
                if path.startswith("/changes/101/")
            }
            diff_path = next(path for path in responses if "/diff?" in path)
            responses[diff_path]["content"].append(  # type: ignore[index]
                {"b": ["must-not-be-written-outside-corpus"]}
            )
            responses[diff_path]["meta_b"]["lines"] += 1  # type: ignore[index,operator]
            client = FakeGerritClient(responses)

            with self.assertRaisesRegex(
                ContextExportError, "generated transition path is unsafe"
            ):
                export_contexts(client, corpus, workers=1, resume=True)
            second = json.loads(
                (corpus / "context-manifest.json").read_text(encoding="utf-8")
            )

            self.assertEqual(outside_before, outside_artifact.read_bytes())
            self.assertTrue(change_directory.is_symlink())
            self.assertEqual(1, len(second["failed_requests"]))
            self.assertEqual("write", second["failed_requests"][0]["stage"])
            self.assertFalse(validate_context_export(corpus)["valid"])

    def test_stale_source_digest_is_refetched_on_resume(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            first = export_contexts(FakeGerritClient(response_map()), corpus, workers=1)
            comments = sample_comments()
            changed_range = {
                "start_line": 7,
                "start_character": 1,
                "end_line": 9,
                "end_character": 13,
            }
            comments[0]["range"] = changed_range
            comments[1]["range"] = deepcopy(changed_range)
            replace_corpus_comments(corpus, comments)
            file_path = next(
                path
                for path in response_map()
                if path.endswith("/diff?context=50")
            )
            commit_path = "/changes/101/revisions/3/commit"
            client = FakeGerritClient(response_map())

            second = export_contexts(client, corpus, workers=1, resume=True)

            self.assertEqual(Counter(response_map().keys()), Counter(client.paths))
            self.assertEqual(0, second["resumed_requests"])
            self.assertNotEqual(
                next(item for item in first["requests"] if item["kind"] == "file_diff")[
                    "source_digest"
                ],
                next(item for item in second["requests"] if item["kind"] == "file_diff")[
                    "source_digest"
                ],
            )

    def test_resume_does_not_replace_commit_artifact_with_wrong_revision_commit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            first = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            commit_index = next(
                index
                for index, item in enumerate(first["requests"])
                if item["kind"] == "commit_message"
            )
            artifact = read_artifact(corpus, first, commit_index)
            artifact["change_context"]["commit"] = "f" * 40
            write_artifact(corpus, first, artifact, commit_index)
            tampered_path = corpus / first["requests"][commit_index]["artifact"]
            tampered_bytes = tampered_path.read_bytes()
            diff_path = request_endpoint(
                next(
                    request
                    for request in load_context_requests(corpus)
                    if request.kind == "commit_message"
                )
            )
            commit_path = "/changes/102/revisions/4/commit"
            client = FakeGerritClient(
                {
                    diff_path: response_map()[diff_path],
                    commit_path: response_map()[commit_path],
                }
            )

            with self.assertRaisesRegex(
                ContextExportError, "generated context artifact changed"
            ):
                export_contexts(client, corpus, workers=1, resume=True)
            second = json.loads(
                (corpus / "context-manifest.json").read_text(encoding="utf-8")
            )

            self.assertEqual([diff_path, commit_path], client.paths)
            self.assertEqual(2, second["resumed_requests"])
            self.assertEqual(1, len(second["failed_requests"]))
            self.assertEqual(tampered_bytes, tampered_path.read_bytes())
            self.assertFalse(validate_context_export(corpus)["valid"])

    def test_resume_does_not_replace_artifact_with_non_integer_identity(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            first = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            file_index = next(
                index
                for index, item in enumerate(first["requests"])
                if item["kind"] == "file_diff"
            )
            artifact = read_artifact(corpus, first, file_index)
            artifact["change_number"] = 101.0
            write_artifact(corpus, first, artifact, file_index)
            tampered_path = corpus / first["requests"][file_index]["artifact"]
            tampered_bytes = tampered_path.read_bytes()
            diff_path = next(path for path in response_map() if "/diff?" in path)
            commit_path = "/changes/101/revisions/3/commit"
            client = FakeGerritClient(
                {
                    diff_path: response_map()[diff_path],
                    commit_path: response_map()[commit_path],
                }
            )

            with self.assertRaisesRegex(
                ContextExportError, "generated context artifact changed"
            ):
                export_contexts(client, corpus, workers=1, resume=True)
            second = json.loads(
                (corpus / "context-manifest.json").read_text(encoding="utf-8")
            )

            self.assertEqual([diff_path, commit_path], client.paths)
            self.assertEqual(2, second["resumed_requests"])
            self.assertEqual(1, len(second["failed_requests"]))
            self.assertEqual(tampered_bytes, tampered_path.read_bytes())
            self.assertFalse(validate_context_export(corpus)["valid"])

    def test_resume_does_not_replace_type_tampered_nested_source_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            first = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            file_index = next(
                index
                for index, item in enumerate(first["requests"])
                if item["kind"] == "file_diff"
            )
            artifact = read_artifact(corpus, first, file_index)
            ranged_source = next(
                source for source in artifact["sources"] if "range" in source
            )
            ranged_source["range"]["start_line"] = 7.0
            write_artifact(corpus, first, artifact, file_index)
            tampered_path = corpus / first["requests"][file_index]["artifact"]
            tampered_bytes = tampered_path.read_bytes()
            diff_path = next(path for path in response_map() if "/diff?" in path)
            commit_path = "/changes/101/revisions/3/commit"
            client = FakeGerritClient(
                {
                    diff_path: response_map()[diff_path],
                    commit_path: response_map()[commit_path],
                }
            )

            with self.assertRaisesRegex(
                ContextExportError, "generated context artifact changed"
            ):
                export_contexts(client, corpus, workers=1, resume=True)
            second = json.loads(
                (corpus / "context-manifest.json").read_text(encoding="utf-8")
            )

            self.assertEqual([diff_path, commit_path], client.paths)
            self.assertEqual(2, second["resumed_requests"])
            self.assertEqual(1, len(second["failed_requests"]))
            self.assertEqual(tampered_bytes, tampered_path.read_bytes())
            self.assertFalse(validate_context_export(corpus)["valid"])

    def test_failed_fetch_has_no_partial_artifact_and_redacts_credentials(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            responses = response_map()
            diff_path = next(path for path in responses if "/diff?" in path)
            responses[diff_path] = GerritHTTPError(
                "opaque-synthetic-credential-without-a-label",
                endpoint=diff_path,
                http_status=503,
                attempts=4,
                reason="http_error",
            )

            manifest = export_contexts(
                FakeGerritClient(responses), corpus, workers=1, resume=False
            )

            serialized = json.dumps(manifest)
            self.assertEqual(1, len(manifest["failed_requests"]))
            self.assertNotIn("opaque-synthetic-credential-without-a-label", serialized)
            failure = manifest["failed_requests"][0]
            self.assertEqual(diff_path, failure["endpoint"])
            self.assertEqual(503, failure["http_status"])
            self.assertEqual(4, failure["attempts"])
            self.assertEqual("http_error", failure["reason"])
            failed_artifact = corpus / manifest["failed_requests"][0]["artifact"]
            self.assertFalse(failed_artifact.exists())
            self.assertEqual([], list(failed_artifact.parent.glob(".*.tmp")))

    def test_export_never_persists_commit_info_web_link_authentication_urls(
        self,
    ) -> None:
        cases = (
            (
                "url",
                "https://synthetic-user:opaque-secret@evil.invalid/review",
            ),
            (
                "image_url",
                "https://evil.invalid/icon?access_token=opaque-secret",
            ),
        )
        for field, credential_url in cases:
            with self.subTest(field=field), tempfile.TemporaryDirectory() as tmp:
                corpus = Path(tmp)
                make_corpus(corpus)
                responses = response_map()
                commit_path = "/changes/102/revisions/4/commit"
                commit = deepcopy(responses[commit_path])
                web_link = {
                    "name": "synthetic",
                    "url": "https://example.invalid/review",
                    "image_url": "https://example.invalid/icon.png",
                }
                web_link[field] = credential_url
                commit["web_links"] = [web_link]
                responses[commit_path] = commit

                manifest = export_contexts(
                    FakeGerritClient(responses), corpus, workers=1, resume=False
                )

                item = next(
                    value
                    for value in manifest["requests"]
                    if value["kind"] == "commit_message"
                )
                self.assertEqual("failed", item["status"])
                self.assertFalse((corpus / item["artifact"]).exists())
                self.assertNotIn("opaque-secret", json.dumps(manifest))

    def test_export_never_persists_web_link_fragment_authentication_urls(
        self,
    ) -> None:
        cases = (
            (
                "url",
                "https://example.invalid/review#access_token=opaque-secret",
            ),
            (
                "image_url",
                "https://example.invalid/icon.png#refresh-token=opaque-secret",
            ),
        )
        for field, credential_url in cases:
            with self.subTest(field=field), tempfile.TemporaryDirectory() as tmp:
                corpus = Path(tmp)
                make_corpus(corpus)
                responses = response_map()
                commit_path = "/changes/102/revisions/4/commit"
                commit = deepcopy(responses[commit_path])
                web_link = {
                    "name": "synthetic",
                    "url": "https://example.invalid/review",
                    "image_url": "https://example.invalid/icon.png",
                }
                web_link[field] = credential_url
                commit["web_links"] = [web_link]
                responses[commit_path] = commit

                manifest = export_contexts(
                    FakeGerritClient(responses), corpus, workers=1, resume=False
                )

                item = next(
                    value
                    for value in manifest["requests"]
                    if value["kind"] == "commit_message"
                )
                self.assertEqual("failed", item["status"])
                self.assertFalse((corpus / item["artifact"]).exists())
                self.assertNotIn("opaque-secret", json.dumps(manifest))

    def test_export_preserves_credential_shaped_untrusted_source_literals(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            responses = response_map()
            diff_path = next(path for path in responses if "/diff?" in path)
            diff = deepcopy(responses[diff_path])
            diff["content"].append(
                {"b": ["Authorization: Bearer example-token"]}
            )
            diff["meta_b"]["lines"] += 1  # type: ignore[index,operator]
            responses[diff_path] = diff
            commit_path = (
                "/changes/102/revisions/4/files/"
                "%2FCOMMIT_MSG/diff?context=50"
            )
            commit = deepcopy(responses[commit_path])
            commit["content"][0]["b"].append(  # type: ignore[index]
                "Authorization: Bearer example-token"
            )
            commit["meta_b"]["lines"] += 1  # type: ignore[index,operator]
            responses[commit_path] = commit
            files_path = "/changes/103/revisions/5/files"
            files = deepcopy(responses[files_path])
            files["password"] = {"lines_inserted": 1}
            responses[files_path] = files

            manifest = export_contexts(
                FakeGerritClient(responses), corpus, workers=1, resume=False
            )

            self.assertEqual([], manifest["failed_requests"])
            self.assertEqual(3, manifest["completed_requests"])
            self.assertTrue(validate_context_export(corpus)["valid"])
            serialized_artifacts = "\n".join(
                path.read_text(encoding="utf-8")
                for path in sorted((corpus / "context").rglob("*.json"))
            )
            self.assertIn("Authorization: Bearer example-token", serialized_artifacts)
            self.assertIn('"password"', serialized_artifacts)

    def test_failure_manifest_rejects_untrusted_exception_endpoint_text(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            responses = response_map()
            diff_path = next(path for path in responses if "/diff?" in path)
            responses[diff_path] = GerritHTTPError(
                "synthetic malformed client endpoint",
                endpoint=(
                    "/changes/999/revisions/1/commit?"
                    "access_token=opaque-synthetic-endpoint-secret"
                ),
                http_status=503,
                attempts=2,
                reason="http_error",
            )

            manifest = export_contexts(
                FakeGerritClient(responses), corpus, workers=1, resume=False
            )

            failure = next(
                item
                for item in manifest["failed_requests"]
                if item["change_number"] == 101
            )
            self.assertEqual(diff_path, failure["endpoint"])
            self.assertNotIn(
                "opaque-synthetic-endpoint-secret", json.dumps(manifest)
            )

    def test_secondary_timeout_records_exact_fetch_stage_without_text(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            responses = response_map()
            commit_path = "/changes/101/revisions/3/commit"
            responses[commit_path] = TimeoutError(
                "Cookie: GerritAccount=opaque-synthetic-timeout-secret"
            )

            manifest = export_contexts(
                FakeGerritClient(responses), corpus, workers=1, resume=False
            )

            failure = next(
                item
                for item in manifest["failed_requests"]
                if item["change_number"] == 101
            )
            self.assertEqual(commit_path, failure["endpoint"])
            self.assertEqual("fetch", failure.get("stage"))
            self.assertEqual("network_timeout", failure["reason"])
            self.assertEqual(1, failure["attempts"])
            self.assertNotIn("opaque-synthetic-timeout-secret", json.dumps(manifest))

    def test_secondary_connection_reset_records_exact_safe_fetch_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            responses = response_map()
            commit_path = "/changes/101/revisions/3/commit"
            responses[commit_path] = ConnectionResetError(
                "Cookie: GerritAccount=opaque-synthetic-reset-secret"
            )

            manifest = export_contexts(
                FakeGerritClient(responses), corpus, workers=1, resume=False
            )

            failure = next(
                item
                for item in manifest["failed_requests"]
                if item["change_number"] == 101
            )
            self.assertEqual(commit_path, failure["endpoint"])
            self.assertEqual("fetch", failure.get("stage"))
            self.assertEqual("network_error", failure["reason"])
            self.assertEqual(1, failure["attempts"])
            self.assertEqual("Gerrit context request failed", failure["message"])
            self.assertNotIn("opaque-synthetic-reset-secret", json.dumps(manifest))

    def test_classified_client_timeout_keeps_its_manifest_reason(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            responses = response_map()
            commit_path = "/changes/101/revisions/3/commit"
            responses[commit_path] = GerritHTTPError(
                "safe synthetic timeout",
                endpoint=commit_path,
                attempts=4,
                reason="network_timeout",
            )

            manifest = export_contexts(
                FakeGerritClient(responses), corpus, workers=1, resume=False
            )

            failure = next(
                item
                for item in manifest["failed_requests"]
                if item["change_number"] == 101
            )
            self.assertEqual("network_timeout", failure["reason"])
            self.assertEqual(4, failure["attempts"])

    def test_artifact_write_oserror_has_distinct_safe_failure_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            commit_path = (
                "/changes/102/revisions/4/files/"
                "%2FCOMMIT_MSG/diff?context=50"
            )
            real_publish = _publish_generated_from_proof

            def fail_one_artifact(
                corpus_root: Path,
                target: dict[str, str],
                proof: dict[str, str],
            ) -> None:
                if Path(target["path"]).name == "%2FCOMMIT_MSG.json":
                    raise OSError(
                        "Authorization: Bearer opaque-synthetic-write-secret"
                    )
                real_publish(corpus_root, target, proof)

            with patch(
                "scripts.gerrit_review_context._publish_generated_from_proof",
                side_effect=fail_one_artifact,
            ):
                manifest = export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=False,
                )

            failure = next(
                item
                for item in manifest["failed_requests"]
                if item["change_number"] == 102
            )
            self.assertEqual(commit_path, failure["endpoint"])
            self.assertEqual("write", failure.get("stage"))
            self.assertEqual("artifact_write", failure["reason"])
            self.assertEqual(1, failure["attempts"])
            self.assertNotIn("opaque-synthetic-write-secret", json.dumps(manifest))

    def test_missing_source_bundle_blocks_before_generated_state_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            (corpus / "raw" / "hgcc" / "101.json").unlink()
            client = FakeGerritClient(response_map())

            with self.assertRaisesRegex(
                ContextExportError, "source|raw|validation"
            ):
                export_contexts(client, corpus, workers=1, resume=False)

            self.assertEqual([], client.paths)
            self.assertFalse((corpus / "context-manifest.json").exists())
            self.assertFalse((corpus / "context").exists())

    def test_malformed_secondary_commit_records_the_commit_endpoint(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            responses = response_map()
            commit_path = "/changes/101/revisions/3/commit"
            responses[commit_path] = {"commit": synthetic_commit(101)}

            manifest = export_contexts(
                FakeGerritClient(responses), corpus, workers=1, resume=False
            )

            failure = next(
                item
                for item in manifest["failed_requests"]
                if item["change_number"] == 101
            )
            self.assertEqual(commit_path, failure["endpoint"])
            self.assertEqual("response_validation", failure["reason"])

    def test_worker_count_is_conservatively_capped(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)

            with self.assertRaisesRegex(ValueError, str(MAX_WORKERS)):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=MAX_WORKERS + 1,
                )

    def test_process_cancellation_leaves_a_recoverable_write_ahead_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            with patch(
                "scripts.gerrit_review_context._load_change_context",
                side_effect=KeyboardInterrupt,
            ), self.assertRaises(KeyboardInterrupt):
                export_contexts(FakeGerritClient(response_map()), corpus, workers=1)
            interrupted = json.loads(
                (corpus / "context-manifest.json").read_text(encoding="utf-8")
            )
            self.assertIsNone(interrupted["pending_transition"])
            self.assertEqual([], interrupted["ownership"])
            recovered = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1, resume=True
            )
            self.assertEqual([], recovered["failed_requests"])
            self.assertTrue(validate_context_export(corpus)["valid"])

        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            responses = response_map()
            diff_path = next(path for path in responses if "/diff?" in path)
            responses[diff_path] = KeyboardInterrupt()
            with self.assertRaises(KeyboardInterrupt):
                export_contexts(
                    FakeGerritClient(responses), corpus, workers=1, resume=False
                )
            interrupted = json.loads(
                (corpus / "context-manifest.json").read_text(encoding="utf-8")
            )
            self.assertIsNone(interrupted["pending_transition"])
            self.assertEqual([], interrupted["ownership"])
            recovered = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1, resume=True
            )
            self.assertEqual([], recovered["failed_requests"])
            self.assertTrue(validate_context_export(corpus)["valid"])

    def test_cancellation_does_not_drain_queued_logical_requests(self) -> None:
        diff_path = next(path for path in response_map() if "/diff?" in path)
        patchset_path = "/changes/103/revisions/5/files"
        queued_path = "/changes/102/revisions/4/commit"

        for interruption_type in (KeyboardInterrupt, SystemExit):
            with (
                self.subTest(interruption=interruption_type.__name__),
                tempfile.TemporaryDirectory() as tmp,
            ):
                corpus = Path(tmp)
                make_corpus(corpus)

                class SlowCancellingClient(FakeGerritClient):
                    def __init__(self) -> None:
                        super().__init__(response_map())
                        self.other_worker_started = threading.Event()

                    def get_json(self, path: str) -> object:
                        self.paths.append(path)
                        if path == diff_path:
                            if not self.other_worker_started.wait(timeout=1):
                                raise AssertionError("slow worker did not start")
                            raise interruption_type()
                        if path == patchset_path:
                            self.other_worker_started.set()
                            time.sleep(0.1)
                        response = self.responses[path]
                        return deepcopy(response)

                client = SlowCancellingClient()

                with self.assertRaises(interruption_type):
                    export_contexts(
                        client, corpus, workers=2, resume=False
                    )

                self.assertIn(diff_path, client.paths)
                self.assertIn(patchset_path, client.paths)
                self.assertNotIn(queued_path, client.paths)
                interrupted = json.loads(
                    (corpus / "context-manifest.json").read_text(encoding="utf-8")
                )
                self.assertIsNone(interrupted["pending_transition"])
                self.assertEqual([], interrupted["ownership"])
                recovered = export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=True,
                )
                self.assertEqual([], recovered["failed_requests"])
                self.assertTrue(validate_context_export(corpus)["valid"])

    def test_cancellation_during_initial_submit_cancels_pending_future(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)

            class InterruptingExecutor:
                future: Future[object] | None = None

                def __init__(self, max_workers: int) -> None:
                    self.max_workers = max_workers

                def __enter__(self) -> InterruptingExecutor:
                    return self

                def __exit__(self, *args: object) -> None:
                    return None

                def submit(self, function: object, request: object) -> Future[object]:
                    if self.future is not None:
                        raise SystemExit()
                    self.future = Future()
                    return self.future

            executor = InterruptingExecutor(2)
            with (
                patch(
                    "scripts.gerrit_review_context.ThreadPoolExecutor",
                    return_value=executor,
                ),
                self.assertRaises(SystemExit),
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=2,
                    resume=False,
                )

            self.assertIsNotNone(executor.future)
            self.assertTrue(executor.future.cancelled())
            interrupted = json.loads(
                (corpus / "context-manifest.json").read_text(encoding="utf-8")
            )
            self.assertIsNone(interrupted["pending_transition"])
            self.assertEqual([], interrupted["ownership"])
            recovered = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1, resume=True
            )
            self.assertEqual([], recovered["failed_requests"])
            self.assertTrue(validate_context_export(corpus)["valid"])

    def test_validation_fails_closed_while_corpus_lock_is_held(self) -> None:
        from scripts.gerrit_review_context import _exclusive_corpus_lock

        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )

            with _exclusive_corpus_lock(corpus):
                report = validate_context_export(corpus)

            self.assertFalse(report["valid"])

    def test_standalone_validation_fails_closed_on_corpus_rotation(self) -> None:
        from scripts.gerrit_review_context import _read_manifest

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            replacement = root / "replacement"
            locked_original = root / "locked-original"
            make_corpus(corpus)
            export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            shutil.copytree(corpus, replacement)
            real_read_manifest = _read_manifest
            rotated = False

            def rotate_after_manifest_read(
                corpus_root: Path,
            ) -> tuple[dict[str, Any] | None, list[dict[str, str]]]:
                nonlocal rotated
                result = real_read_manifest(corpus_root)
                if not rotated:
                    rotated = True
                    corpus.rename(locked_original)
                    replacement.rename(corpus)
                return result

            with patch(
                "scripts.gerrit_review_context._read_manifest",
                side_effect=rotate_after_manifest_read,
            ):
                report = validate_context_export(corpus)

            self.assertTrue(rotated)
            self.assertFalse(report["valid"])
            self.assertTrue(validate_context_export(locked_original)["valid"])
            self.assertTrue(validate_context_export(corpus)["valid"])

    def test_change_context_does_not_follow_post_snapshot_raw_symlink(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _load_context_source

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            outside = root / "outside.json"
            make_corpus(corpus)
            raw_bundle = corpus / "raw" / "hgcc" / "101.json"
            outside_bundle = json.loads(raw_bundle.read_text(encoding="utf-8"))
            outside_marker = "outside-only-patch-set-description"
            outside_bundle["detail"]["revisions"][synthetic_commit(101)][
                "description"
            ] = outside_marker
            write_canonical_json(outside, outside_bundle)
            outside_before = outside.read_bytes()
            real_load_context_source = _load_context_source
            real_path_open = Path.open
            swapped = False
            external_target_opened = False

            def swap_after_source_verification(
                corpus_root: Path,
            ) -> tuple[list[Any], dict[str, Any]]:
                nonlocal swapped
                result = real_load_context_source(corpus_root)
                if not swapped:
                    swapped = True
                    raw_bundle.unlink()
                    raw_bundle.symlink_to(outside)
                return result

            def reject_external_target_open(
                path: Path, *args: Any, **kwargs: Any
            ) -> Any:
                nonlocal external_target_opened
                if (
                    path.parts[-3:] == ("raw", "hgcc", "101.json")
                    and path.is_symlink()
                ):
                    external_target_opened = True
                    raise OSError("external raw-bundle target must not be opened")
                return real_path_open(path, *args, **kwargs)

            with (
                patch(
                    "scripts.gerrit_review_context._load_context_source",
                    side_effect=swap_after_source_verification,
                ),
                patch.object(Path, "open", reject_external_target_open),
                self.assertRaisesRegex(ContextExportError, "source|snapshot|raw"),
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=False,
                )

            self.assertTrue(swapped)
            self.assertTrue(raw_bundle.is_symlink())
            self.assertFalse(external_target_opened)
            self.assertEqual(outside_before, outside.read_bytes())
            generated_files = [corpus / "context-manifest.json"] + [
                path
                for path in (corpus / "context").rglob("*")
                if path.is_file()
            ]
            self.assertTrue(any(path.is_file() for path in generated_files))
            self.assertTrue(
                all(
                    outside_marker.encode("utf-8") not in path.read_bytes()
                    for path in generated_files
                    if path.is_file()
                )
            )


class ContextValidationTests(unittest.TestCase):
    def export_fixture(self, corpus: Path) -> dict[str, Any]:
        make_corpus(corpus)
        return export_contexts(FakeGerritClient(response_map()), corpus, workers=1)

    def export_permanent_fixture(self, corpus: Path) -> dict[str, Any]:
        return export_permanent_fixture(corpus)

    def error_codes(self, corpus: Path) -> set[str]:
        report = validate_context_export(corpus)
        self.assertFalse(report["valid"], report)
        return {str(error["code"]) for error in report["errors"]}

    def test_validator_accepts_complete_context_export(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            self.export_fixture(corpus)

            report = validate_context_export(corpus)

            self.assertTrue(report["valid"], report)
            self.assertEqual([], report["errors"])
            self.assertEqual(3, report["request_count"])
            self.assertEqual(3, report["artifact_count"])

    def test_validator_accepts_covered_or_permanent_context_export(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            self.export_permanent_fixture(corpus)

            report = validate_context_export(corpus)

            self.assertTrue(report["valid"], report)
            self.assertEqual([], report["errors"])
            self.assertEqual(3, report["request_count"])
            self.assertEqual(2, report["artifact_count"])
            self.assertEqual(1, report.get("permanent_count"))

    def test_validator_rejects_corrupt_permanent_evidence(self) -> None:
        mutations = (
            ("missing", "missing_permanent_evidence", None),
            ("http_status", "permanent_evidence_mismatch", 503),
            (
                "endpoint",
                "permanent_evidence_mismatch",
                "/changes/999/revisions/1/commit",
            ),
            ("source_digest", "source_digest_mismatch", "0" * 64),
            (
                "authorization",
                "credential_material",
                "Bearer opaque-synthetic-evidence-secret",
            ),
        )
        for field, expected_code, value in mutations:
            with self.subTest(field=field), tempfile.TemporaryDirectory() as tmp:
                corpus = Path(tmp)
                manifest = self.export_permanent_fixture(corpus)
                evidence_path = (
                    corpus
                    / manifest["permanent_failures"][0]["failure_artifact"]
                )
                if field == "missing":
                    evidence_path.unlink()
                else:
                    evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
                    evidence[field] = value
                    evidence_path.write_text(json.dumps(evidence), encoding="utf-8")

                report = validate_context_export(corpus)

                self.assertFalse(report["valid"], report)
                self.assertIn(
                    expected_code,
                    {error["code"] for error in report["errors"]},
                )
                self.assertNotIn(
                    "opaque-synthetic-evidence-secret", json.dumps(report)
                )

    def test_validator_rejects_permanent_evidence_for_replaced_raw_revision(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            export_permanent_fixture(
                corpus, include_revision_commit_id=False
            )
            raw_path = corpus / "raw" / "hgcc" / "101.json"
            bundle = json.loads(raw_path.read_text(encoding="utf-8"))
            revision = bundle["detail"]["revisions"].pop(synthetic_commit(101))
            bundle["detail"]["revisions"]["f" * 40] = revision
            write_raw_bundle(corpus, bundle)

            self.assertIn("permanent_evidence_mismatch", self.error_codes(corpus))

    def test_validator_rejects_missing_or_tampered_permanent_manifest_entry(
        self,
    ) -> None:
        for mutation, expected_code in (
            ("missing", "missing_permanent_manifest_entry"),
            ("endpoint", "permanent_manifest_mismatch"),
            ("attempts_type", "permanent_manifest_mismatch"),
        ):
            with (
                self.subTest(mutation=mutation),
                tempfile.TemporaryDirectory() as tmp,
            ):
                corpus = Path(tmp)
                self.export_permanent_fixture(corpus)
                manifest_path = corpus / "context-manifest.json"
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                if mutation == "missing":
                    manifest["permanent_failures"] = []
                elif mutation == "attempts_type":
                    manifest["permanent_failures"][0]["attempts"] = 2.0
                else:
                    manifest["permanent_failures"][0]["endpoint"] = (
                        "/changes/999/revisions/1/commit"
                    )
                manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

                self.assertIn(expected_code, self.error_codes(corpus))

    def test_validator_rejects_stale_success_beside_permanent_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            success = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            file_item = next(
                item for item in success["requests"] if item["kind"] == "file_diff"
            )
            success_path = corpus / file_item["artifact"]
            stale_bytes = success_path.read_bytes()
            self.export_permanent_fixture(corpus)
            success_path.write_bytes(stale_bytes)

            self.assertIn("stale_success_artifact", self.error_codes(corpus))

    def test_validator_fails_when_an_expected_request_is_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            self.export_fixture(corpus)
            path = corpus / "context-manifest.json"
            manifest = json.loads(path.read_text(encoding="utf-8"))
            manifest["requests"].pop()
            path.write_text(json.dumps(manifest), encoding="utf-8")

            self.assertIn("missing_request", self.error_codes(corpus))

    def test_validator_cannot_hide_requests_by_narrowing_manifest_projects(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            self.export_fixture(corpus)
            path = corpus / "context-manifest.json"
            manifest = json.loads(path.read_text(encoding="utf-8"))
            manifest["projects"] = ["hgcc"]
            removed = [
                item for item in manifest["requests"] if item["project"] == "hgcc-plugin"
            ]
            manifest["requests"] = [
                item for item in manifest["requests"] if item["project"] == "hgcc"
            ]
            manifest["expected_requests"] = len(manifest["requests"])
            manifest["completed_requests"] = len(manifest["requests"])
            path.write_text(json.dumps(manifest), encoding="utf-8")
            for item in removed:
                (corpus / item["artifact"]).unlink()

            self.assertIn("missing_request", self.error_codes(corpus))

    def test_validator_reports_malformed_request_identity_without_raising(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            self.export_fixture(corpus)
            path = corpus / "context-manifest.json"
            manifest = json.loads(path.read_text(encoding="utf-8"))
            manifest["requests"][0]["project"] = ["not", "hashable"]
            path.write_text(json.dumps(manifest), encoding="utf-8")

            self.assertIn("invalid_request", self.error_codes(corpus))

    def test_validator_rejects_non_string_and_unknown_request_status(self) -> None:
        for status in (None, 7, "synthetic"):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as tmp:
                corpus = Path(tmp)
                self.export_fixture(corpus)
                path = corpus / "context-manifest.json"
                manifest = json.loads(path.read_text(encoding="utf-8"))
                manifest["requests"][0]["status"] = status
                path.write_text(json.dumps(manifest), encoding="utf-8")

                self.assertIn("invalid_request_status", self.error_codes(corpus))

    def test_validator_rejects_inconsistent_manifest_request_counts(self) -> None:
        mutations = (
            ("completed_requests", 2),
            ("resumed_requests", 1),
            ("permanent_requests", 1),
        )
        for field, value in mutations:
            with self.subTest(field=field), tempfile.TemporaryDirectory() as tmp:
                corpus = Path(tmp)
                manifest = self.export_fixture(corpus)
                path = corpus / "context-manifest.json"
                manifest[field] = value
                path.write_text(json.dumps(manifest), encoding="utf-8")

                self.assertIn("manifest_count_mismatch", self.error_codes(corpus))

    def test_validator_rejects_non_integer_permanent_request_count(self) -> None:
        for value in (True, 1.0):
            with self.subTest(value=value), tempfile.TemporaryDirectory() as tmp:
                corpus = Path(tmp)
                self.export_permanent_fixture(corpus)
                path = corpus / "context-manifest.json"
                manifest = json.loads(path.read_text(encoding="utf-8"))
                manifest["permanent_requests"] = value
                path.write_text(json.dumps(manifest), encoding="utf-8")

                self.assertIn("manifest_count_mismatch", self.error_codes(corpus))

    def test_export_manifest_initializes_permanent_request_count(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            manifest = self.export_fixture(corpus)

            self.assertEqual(0, manifest.get("permanent_requests"))

    def test_validator_fails_when_an_artifact_is_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            manifest = self.export_fixture(corpus)
            (corpus / manifest["requests"][0]["artifact"]).unlink()

            self.assertIn("missing_artifact", self.error_codes(corpus))

    def test_validator_fails_on_malformed_gerrit_payload(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            manifest = self.export_fixture(corpus)
            artifact = read_artifact(corpus, manifest)
            artifact["payload"] = ["not", "a", "DiffInfo"]
            write_artifact(corpus, manifest, artifact)

            self.assertIn("malformed_payload", self.error_codes(corpus))

    def test_validator_fails_on_malformed_inner_gerrit_payload(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            manifest = self.export_fixture(corpus)
            file_index = next(
                index
                for index, item in enumerate(manifest["requests"])
                if item["kind"] == "file_diff"
            )
            artifact = read_artifact(corpus, manifest, file_index)
            artifact["payload"]["content"] = [{"a": "not-an-array"}]
            write_artifact(corpus, manifest, artifact, file_index)

            self.assertIn("malformed_payload", self.error_codes(corpus))

    def test_validator_rejects_commit_context_from_a_different_revision(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            manifest = self.export_fixture(corpus)
            commit_index = next(
                index
                for index, item in enumerate(manifest["requests"])
                if item["kind"] == "commit_message"
            )
            artifact = read_artifact(corpus, manifest, commit_index)
            artifact["change_context"]["commit"] = "f" * 40
            write_artifact(corpus, manifest, artifact, commit_index)

            self.assertIn("change_context_mismatch", self.error_codes(corpus))

    def test_validator_rejects_parent_commit_id_outside_recorded_comparison(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            comment = deepcopy(sample_comments()[0])
            comment["id"] = "validated-parent-root"
            comment["side"] = "PARENT"
            comment["parent"] = 2
            comment["commit_id"] = "c" * 40
            replace_corpus_comments(corpus, [comment])
            diff_path = (
                "/changes/101/revisions/3/files/"
                "gcc%2Ftree%20example%25.cc/diff?context=50&parent=2"
            )
            commit_path = "/changes/101/revisions/3/commit"
            commit = commit_payload(commit=synthetic_commit(101))
            commit["parents"] = [
                {"commit": "b" * 40, "subject": "Synthetic first parent"},
                {"commit": "c" * 40, "subject": "Synthetic second parent"},
            ]
            manifest = export_contexts(
                FakeGerritClient({diff_path: diff_payload(), commit_path: commit}),
                corpus,
                workers=1,
                resume=False,
            )
            comment["commit_id"] = "d" * 40
            replace_corpus_comments(corpus, [comment])
            request = load_context_requests(corpus)[0]
            artifact = read_artifact(corpus, manifest)
            artifact["sources"] = list(request.sources)
            artifact["source_digest"] = request.source_digest
            write_artifact(corpus, manifest, artifact)
            manifest["requests"][0]["source_digest"] = request.source_digest
            (corpus / "context-manifest.json").write_text(
                json.dumps(manifest), encoding="utf-8"
            )

            self.assertIn("change_context_mismatch", self.error_codes(corpus))

    def test_validator_fails_on_wrong_project_change_or_patch_set(self) -> None:
        for field, value in (
            ("project", "hgcc-plugin"),
            ("change_number", 999),
            ("patch_set", 999),
        ):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as tmp:
                corpus = Path(tmp)
                manifest = self.export_fixture(corpus)
                artifact = read_artifact(corpus, manifest)
                artifact[field] = value
                write_artifact(corpus, manifest, artifact)

                self.assertIn("identity_mismatch", self.error_codes(corpus))

    def test_validator_rejects_type_coerced_artifact_identity(self) -> None:
        for field, value in (
            ("schema_version", True),
            ("change_number", 101.0),
            ("patch_set", 3.0),
        ):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as tmp:
                corpus = Path(tmp)
                manifest = self.export_fixture(corpus)
                file_index = next(
                    index
                    for index, item in enumerate(manifest["requests"])
                    if item["kind"] == "file_diff"
                )
                artifact = read_artifact(corpus, manifest, file_index)
                artifact[field] = value
                write_artifact(corpus, manifest, artifact, file_index)

                self.assertIn("identity_mismatch", self.error_codes(corpus))

    def test_validator_reports_unhashable_artifact_key_without_raising(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            manifest = self.export_fixture(corpus)
            artifact = read_artifact(corpus, manifest)
            artifact["artifact_key"] = []
            write_artifact(corpus, manifest, artifact)

            self.assertIn("malformed_artifact", self.error_codes(corpus))

    def test_validator_reports_invalid_utf8_artifact_without_raising(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            manifest = self.export_fixture(corpus)
            (corpus / manifest["requests"][0]["artifact"]).write_bytes(b"\xff")

            self.assertIn("malformed_artifact", self.error_codes(corpus))

    def test_validator_fails_on_duplicate_artifact_keys(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            self.export_fixture(corpus)
            path = corpus / "context-manifest.json"
            manifest = json.loads(path.read_text(encoding="utf-8"))
            duplicate = deepcopy(manifest["requests"][0])
            manifest["requests"].append(duplicate)
            path.write_text(json.dumps(manifest), encoding="utf-8")

            self.assertIn("duplicate_artifact_key", self.error_codes(corpus))

    def test_validator_rejects_a_derived_file_that_is_not_the_raw_projection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            self.export_fixture(corpus)
            comments = sample_comments()
            comments[0]["range"] = {
                "start_line": 7,
                "start_character": 1,
                "end_line": 9,
                "end_character": 13,
            }
            comments[1]["range"] = deepcopy(comments[0]["range"])
            write_jsonl(corpus / "derived" / "comments.jsonl", comments)

            self.assertIn("invalid_sources", self.error_codes(corpus))

    def test_validator_fails_closed_on_persisted_authentication_material(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            manifest = self.export_fixture(corpus)
            artifact = read_artifact(corpus, manifest)
            artifact["payload"]["authorization"] = "Bearer must-not-persist"
            write_artifact(corpus, manifest, artifact)

            report = validate_context_export(corpus)
            serialized = json.dumps(report)

            self.assertFalse(report["valid"])
            self.assertIn(
                "credential_material", {error["code"] for error in report["errors"]}
            )
            self.assertNotIn("must-not-persist", serialized)

    def test_validator_rejects_commit_info_web_link_authentication_urls(
        self,
    ) -> None:
        cases = (
            (
                "url",
                "https://synthetic-user:opaque-secret@evil.invalid/review",
            ),
            (
                "image_url",
                "https://evil.invalid/icon?access_token=opaque-secret",
            ),
        )
        for field, credential_url in cases:
            with self.subTest(field=field), tempfile.TemporaryDirectory() as tmp:
                corpus = Path(tmp)
                manifest = self.export_fixture(corpus)
                commit_index = next(
                    index
                    for index, item in enumerate(manifest["requests"])
                    if item["kind"] == "commit_message"
                )
                artifact = read_artifact(corpus, manifest, commit_index)
                web_link = {
                    "name": "synthetic",
                    "url": "https://example.invalid/review",
                    "image_url": "https://example.invalid/icon.png",
                }
                web_link[field] = credential_url
                artifact["payload"]["web_links"] = [web_link]
                write_artifact(corpus, manifest, artifact, commit_index)

                report = validate_context_export(corpus)

                self.assertFalse(report["valid"])
                self.assertIn(
                    "malformed_payload",
                    {error["code"] for error in report["errors"]},
                )
                self.assertNotIn("opaque-secret", json.dumps(report))

    def test_validator_rejects_web_link_fragment_authentication_urls(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            manifest = self.export_fixture(corpus)
            commit_index = next(
                index
                for index, item in enumerate(manifest["requests"])
                if item["kind"] == "commit_message"
            )
            artifact = read_artifact(corpus, manifest, commit_index)
            artifact["payload"]["web_links"] = [
                {
                    "name": "synthetic",
                    "url": (
                        "https://example.invalid/review"
                        "#access_token=opaque-secret"
                    ),
                }
            ]
            write_artifact(corpus, manifest, artifact, commit_index)

            report = validate_context_export(corpus)

            self.assertFalse(report["valid"])
            self.assertIn(
                "malformed_payload",
                {error["code"] for error in report["errors"]},
            )
            self.assertNotIn("opaque-secret", json.dumps(report))

    def test_validator_detects_cookie_material_even_under_a_generic_field(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            manifest = self.export_fixture(corpus)
            artifact = read_artifact(corpus, manifest)
            artifact["synthetic_note"] = "Cookie: GerritAccount=must-not-persist"
            write_artifact(corpus, manifest, artifact)

            self.assertIn("credential_material", self.error_codes(corpus))

    def test_validator_scans_exact_known_secret_fragments_in_untrusted_content(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            manifest = self.export_fixture(corpus)
            file_index = next(
                index
                for index, item in enumerate(manifest["requests"])
                if item["kind"] == "file_diff"
            )
            artifact = read_artifact(corpus, manifest, file_index)
            secret = "opaque-synthetic-live-cookie-value"
            artifact["payload"]["content"].append({"b": [secret]})
            write_artifact(corpus, manifest, artifact, file_index)

            try:
                report = validate_context_export(corpus, secrets=(secret,))
            except TypeError as exc:
                self.fail(f"validator cannot receive in-memory secrets: {exc}")

            self.assertFalse(report["valid"])
            self.assertIn(
                "credential_material", {error["code"] for error in report["errors"]}
            )
            self.assertNotIn(secret, json.dumps(report))

    def test_validator_rejects_basic_auth_persisted_in_manifest_url(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            self.export_fixture(corpus)
            path = corpus / "context-manifest.json"
            manifest = json.loads(path.read_text(encoding="utf-8"))
            manifest["base_url"] = "https://synthetic-user:must-not-persist@example.invalid"
            path.write_text(json.dumps(manifest), encoding="utf-8")

            report = validate_context_export(corpus)

            self.assertFalse(report["valid"])
            self.assertIn(
                "credential_material", {error["code"] for error in report["errors"]}
            )
            self.assertNotIn("must-not-persist", json.dumps(report))

    def test_validator_rejects_empty_or_malformed_manifest_base_url(self) -> None:
        unsafe_urls = (
            "",
            "http://gerrit.example",
            "https://gerrit.example?access_token=synthetic",
            "https://gerrit.example#synthetic",
            "https://gerrit.example:invalid",
            "https://gerrit.example host",
            "https:///missing-host",
        )
        for base_url in unsafe_urls:
            with self.subTest(base_url=base_url), tempfile.TemporaryDirectory() as tmp:
                corpus = Path(tmp)
                self.export_fixture(corpus)
                path = corpus / "context-manifest.json"
                manifest = json.loads(path.read_text(encoding="utf-8"))
                manifest["base_url"] = base_url
                path.write_text(json.dumps(manifest), encoding="utf-8")

                self.assertIn("invalid_manifest", self.error_codes(corpus))

    def test_validate_only_cli_returns_nonzero_for_corruption(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            manifest = self.export_fixture(corpus)
            (corpus / manifest["requests"][0]["artifact"]).unlink()
            output = io.StringIO()

            with redirect_stdout(output):
                status = main(["--corpus", str(corpus), "--validate-only"])

            self.assertNotEqual(0, status)
            report = json.loads(output.getvalue())
            self.assertFalse(report["valid"])


class ContextMainTests(unittest.TestCase):
    def test_main_reads_internal_cookie_from_bounded_stdin_and_clears_legacy_env(
        self,
    ) -> None:
        cookie = "GerritAccount=opaque-stdin-only-cookie-value"
        observed_secrets: list[tuple[str, ...]] = []

        def validate(
            _corpus: Path,
            *,
            secrets: tuple[str, ...],
        ) -> dict[str, Any]:
            self.assertNotIn("GERRIT_COOKIE", os.environ)
            observed_secrets.append(secrets)
            return {"valid": True}

        with tempfile.TemporaryDirectory() as tmp:
            output = io.StringIO()
            error = io.StringIO()
            with (
                patch.dict(
                    os.environ,
                    {"GERRIT_COOKIE": "GerritAccount=legacy-cookie-value"},
                ),
                patch("sys.stdin", _BinaryStdin(cookie.encode("ascii"))),
                patch(
                    "scripts.gerrit_review_context.validate_context_export",
                    side_effect=validate,
                ),
                redirect_stdout(output),
                redirect_stderr(error),
            ):
                try:
                    status = main(
                        [
                            "--corpus",
                            tmp,
                            "--validate-only",
                            "--cookie-stdin",
                        ]
                    )
                except SystemExit as exc:
                    self.fail(f"internal cookie mode escaped argparse: {exc}")

        self.assertEqual(0, status)
        self.assertEqual(1, len(observed_secrets))
        self.assertIn(cookie, observed_secrets[0])
        self.assertNotIn(cookie, output.getvalue())
        self.assertNotIn(cookie, error.getvalue())

    def test_main_rejects_unsafe_or_oversized_internal_cookie_input(self) -> None:
        unsafe_inputs = (
            b"GerritAccount=opaque-value\nunexpected-input",
            b"GerritAccount=" + (b"x" * (64 * 1024)),
        )
        for cookie_input in unsafe_inputs:
            with self.subTest(size=len(cookie_input)), tempfile.TemporaryDirectory() as tmp:
                output = io.StringIO()
                error = io.StringIO()
                with (
                    patch.dict(
                        os.environ,
                        {"GERRIT_COOKIE": "GerritAccount=legacy-cookie-value"},
                    ),
                    patch("sys.stdin", _BinaryStdin(cookie_input)),
                    patch(
                        "scripts.gerrit_review_context.validate_context_export"
                    ) as validate,
                    redirect_stdout(output),
                    redirect_stderr(error),
                ):
                    try:
                        status = main(
                            [
                                "--corpus",
                                tmp,
                                "--validate-only",
                                "--cookie-stdin",
                            ]
                        )
                    except SystemExit as exc:
                        self.fail(f"internal cookie mode escaped argparse: {exc}")

                self.assertNotEqual(0, status)
                validate.assert_not_called()
                self.assertEqual("", output.getvalue())
                self.assertNotIn("opaque-value", error.getvalue())
                self.assertNotIn("legacy-cookie-value", error.getvalue())

    def test_main_blocks_exact_live_cookie_value_before_persistence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            responses = response_map()
            diff_path = next(path for path in responses if "/diff?" in path)
            secret = "opaque-synthetic-live-cookie-value"
            diff = deepcopy(responses[diff_path])
            diff["content"].append({"b": [secret]})
            responses[diff_path] = diff
            output = io.StringIO()
            error = io.StringIO()

            with (
                patch.dict(
                    os.environ,
                    {"GERRIT_COOKIE": f"GerritAccount={secret}; GerritXsrf=xsrf"},
                ),
                patch(
                    "scripts.gerrit_review_context.GerritClient",
                    return_value=FakeGerritClient(responses),
                ),
                redirect_stdout(output),
                redirect_stderr(error),
            ):
                status = main(
                    [
                        "--corpus",
                        str(corpus),
                        "--workers",
                        "1",
                        "--no-resume",
                    ]
                )

            self.assertNotEqual(0, status)
            self.assertNotIn(secret, output.getvalue())
            self.assertNotIn(secret, error.getvalue())
            for path in corpus.rglob("*"):
                if path.is_file():
                    self.assertNotIn(secret, path.read_text(encoding="utf-8"))

    def test_main_accepts_covered_or_permanent_and_reports_all_counts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            responses = response_map()
            diff_path = next(path for path in responses if "/diff?" in path)
            responses[diff_path] = GerritHTTPError(
                "synthetic permanent response",
                endpoint=diff_path,
                http_status=404,
                attempts=2,
                reason="http_error",
            )
            output = io.StringIO()

            with (
                patch.dict(os.environ, {"GERRIT_COOKIE": "synthetic-cookie"}),
                patch(
                    "scripts.gerrit_review_context.GerritClient",
                    return_value=FakeGerritClient(responses),
                ),
                redirect_stdout(output),
            ):
                status = main(
                    [
                        "--corpus",
                        str(corpus),
                        "--workers",
                        "1",
                        "--no-resume",
                    ]
                )

            summary = json.loads(output.getvalue())
            self.assertEqual(0, status)
            self.assertEqual(2, summary["completed_requests"])
            self.assertEqual(0, summary["resumed_requests"])
            self.assertEqual(1, summary.get("permanent_requests"))
            self.assertEqual(0, summary["failed_requests"])

    def test_main_fails_closed_if_corpus_path_rotates_after_export(self) -> None:
        from scripts.gerrit_review_context import _export_contexts_locked

        def file_snapshot(root: Path) -> dict[str, bytes]:
            return {
                path.relative_to(root).as_posix(): path.read_bytes()
                for path in root.rglob("*")
                if path.is_file()
            }

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            locked_original = root / "locked-original"
            make_corpus(corpus)
            real_locked_export = _export_contexts_locked
            replacement_before: dict[str, bytes] | None = None
            rotated = False

            def rotate_after_export(
                client: object,
                corpus_root: Path,
                **kwargs: Any,
            ) -> dict[str, Any]:
                nonlocal replacement_before, rotated
                manifest = real_locked_export(client, corpus_root, **kwargs)
                corpus.rename(locked_original)
                make_corpus(corpus)
                (corpus / "replacement-only.bin").write_bytes(
                    b"replacement corpus must remain untouched\n"
                )
                replacement_before = file_snapshot(corpus)
                rotated = True
                return manifest

            output = io.StringIO()
            error = io.StringIO()
            with (
                patch.dict(os.environ, {"GERRIT_COOKIE": "synthetic-cookie"}),
                patch(
                    "scripts.gerrit_review_context.GerritClient",
                    return_value=FakeGerritClient(response_map()),
                ),
                patch(
                    "scripts.gerrit_review_context._export_contexts_locked",
                    side_effect=rotate_after_export,
                ),
                redirect_stdout(output),
                redirect_stderr(error),
            ):
                status = main(
                    [
                        "--corpus",
                        str(corpus),
                        "--base-url",
                        "https://gerrit.synthetic.invalid",
                        "--workers",
                        "1",
                        "--no-resume",
                    ]
                )

            self.assertTrue(rotated)
            self.assertNotEqual(0, status)
            self.assertEqual(replacement_before, file_snapshot(corpus))
            self.assertFalse((corpus / "context-manifest.json").exists())
            self.assertTrue(validate_context_export(locked_original)["valid"])
            self.assertEqual("", output.getvalue())
            failure = json.loads(error.getvalue())
            self.assertFalse(failure["valid"])
            self.assertEqual("ContextExportError", failure["error_type"])
            self.assertEqual(
                "context corpus pathname changed during export",
                failure["message"],
            )
            self.assertNotIn("synthetic-cookie", error.getvalue())

    def test_main_rejects_incomplete_counts_without_transient_failure(self) -> None:
        incomplete = {
            "expected_requests": 3,
            "completed_requests": 2,
            "resumed_requests": 0,
            "permanent_requests": 0,
            "failed_requests": [],
        }
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            output = io.StringIO()

            with (
                patch.dict(os.environ, {"GERRIT_COOKIE": "synthetic-cookie"}),
                patch(
                    "scripts.gerrit_review_context.GerritClient",
                    return_value=object(),
                ),
                patch(
                    "scripts.gerrit_review_context._export_contexts_locked",
                    return_value=incomplete,
                ),
                patch(
                    "scripts.gerrit_review_context._validate_context_export_locked",
                    return_value={"valid": True},
                ),
                redirect_stdout(output),
            ):
                status = main(["--corpus", str(corpus)])

        self.assertNotEqual(0, status)


class OpenCLIWrapperTests(unittest.TestCase):
    def make_fake_tools(self, root: Path) -> tuple[Path, Path, Path, Path]:
        bin_dir = root / "bin"
        bin_dir.mkdir()
        opencli_log = root / "opencli.log"
        python_args = root / "python-args.log"
        cookie_seen = root / "cookie-seen.log"

        opencli = bin_dir / "opencli"
        opencli.write_text(
            """#!/usr/bin/env bash
set -euo pipefail
printf '%s\\n' \"$*\" >> \"$OPENCLI_LOG\"
if [[ \"${FAIL_OPENCLI_COMMAND:-}\" == \"$*\" ]]; then
  exit 7
fi
""",
            encoding="utf-8",
        )
        opencli.chmod(0o755)

        (bin_dir / "package.json").write_text(
            json.dumps({"type": "module"}), encoding="utf-8"
        )
        browser_dir = bin_dir / "browser"
        browser_dir.mkdir()
        (browser_dir / "page.js").write_text(
            """export class Page {
  constructor(workspace) {
    if (workspace !== 'browser:default') throw new Error('wrong workspace');
  }
  async getCookies(options) {
    if (options.url !== process.env.GERRIT_BASE_URL) throw new Error('wrong URL');
    return [
      {name: ['Gerrit', 'Account'].join(''), value: ['synthetic', 'cookie', 'value'].join('-'), httpOnly: true},
      {name: ['Gerrit', 'Xsrf'].join(''), value: ['synthetic', 'xsrf', 'value'].join('-'), httpOnly: false},
    ];
  }
}
""",
            encoding="utf-8",
        )

        python3 = bin_dir / "python3"
        python3.write_text(
            """#!/usr/bin/env bash
set -euo pipefail
if [[ \"${1:-}\" == \"-c\" ]]; then
  exec \"$REAL_PYTHON\" \"$@\"
fi
cookie=\"\"
IFS= read -r cookie || true
if [[ -z \"$cookie\" ]]; then
  printf 'missing cookie input\\n' >&2
  exit 9
fi
: > \"$PYTHON_ARGS_LOG\"
for argument in \"$@\"; do
  printf '%s\\n' \"$argument\" >> \"$PYTHON_ARGS_LOG\"
  if [[ \"$argument\" == *\"$cookie\"* ]]; then
    printf 'cookie appeared in argv\\n' >&2
    exit 9
  fi
done
while IFS= read -r variable; do
  if [[ \"$variable\" == *\"$cookie\"* ]]; then
    printf 'cookie appeared in environment\\n' >&2
    exit 9
  fi
done < <(env)
digest=$(printf '%s' \"$cookie\" | \"$REAL_PYTHON\" -c \
  'import hashlib, sys; print(hashlib.sha256(sys.stdin.buffer.read()).hexdigest())')
printf 'stdin-only %s\\n' \"$digest\" > \"$COOKIE_SEEN_LOG\"
printf '{\"synthetic\": true}\\n'
""",
            encoding="utf-8",
        )
        python3.chmod(0o755)
        return bin_dir, opencli_log, python_args, cookie_seen

    @staticmethod
    def synthetic_cookie() -> str:
        return (
            "GerritAccount=synthetic-cookie-value; "
            "GerritXsrf=synthetic-xsrf-value"
        )

    def assert_cookie_seen_only_on_stdin(self, cookie_seen: Path) -> None:
        cookie_digest = hashlib.sha256(
            self.synthetic_cookie().encode("utf-8")
        ).hexdigest()
        self.assertEqual(
            f"stdin-only {cookie_digest}",
            cookie_seen.read_text(encoding="utf-8").strip(),
        )

    def wrapper_environment(self, root: Path, bin_dir: Path) -> dict[str, str]:
        environment = dict(os.environ)
        environment.update(
            {
                "PATH": f"{bin_dir}:{environment['PATH']}",
                "GERRIT_BASE_URL": "https://gerrit.synthetic.invalid",
                "OPENCLI_LOG": str(root / "opencli.log"),
                "PYTHON_ARGS_LOG": str(root / "python-args.log"),
                "COOKIE_SEEN_LOG": str(root / "cookie-seen.log"),
                "REAL_PYTHON": sys.executable,
            }
        )
        environment.pop("GERRIT_COOKIE", None)
        return environment

    def test_wrapper_keeps_chrome_cookie_in_memory_and_fixes_project_scope(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bin_dir, opencli_log, python_args, cookie_seen = self.make_fake_tools(root)
            environment = self.wrapper_environment(root, bin_dir)

            result = subprocess.run(
                ["bash", str(WRAPPER), "--resume", "--workers", "1"],
                cwd=ROOT,
                env=environment,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=False,
            )

            self.assertEqual(0, result.returncode, result.stderr)
            self.assertTrue(os.access(WRAPPER, os.X_OK))
            cookie = self.synthetic_cookie()
            self.assertNotIn(cookie, result.stdout)
            self.assertNotIn(cookie, result.stderr)
            self.assert_cookie_seen_only_on_stdin(cookie_seen)

            arguments = python_args.read_text(encoding="utf-8").splitlines()
            project_values = [
                arguments[index + 1]
                for index, argument in enumerate(arguments[:-1])
                if argument == "--project"
            ]
            self.assertEqual(["hgcc", "hgcc-plugin"], project_values)
            corpus_values = [
                arguments[index + 1]
                for index, argument in enumerate(arguments[:-1])
                if argument == "--corpus"
            ]
            self.assertEqual([str(ROOT / "review-data")], corpus_values)
            self.assertIn("--resume", arguments)
            self.assertNotIn(cookie, "\n".join(arguments))

            self.assertEqual(
                [
                    "browser open https://gerrit.synthetic.invalid/dashboard/self",
                    "browser wait time 1",
                ],
                opencli_log.read_text(encoding="utf-8").splitlines(),
            )
            for path in root.rglob("*"):
                if path.is_file():
                    self.assertNotIn(cookie, path.read_text(encoding="utf-8"))

    def test_wrapper_pins_repository_corpus_from_an_unrelated_cwd(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bin_dir, _opencli_log, python_args, _cookie_seen = self.make_fake_tools(
                root
            )
            environment = self.wrapper_environment(root, bin_dir)

            result = subprocess.run(
                ["bash", str(WRAPPER), "--resume"],
                cwd=root,
                env=environment,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=False,
            )

            self.assertEqual(0, result.returncode, result.stderr)
            arguments = python_args.read_text(encoding="utf-8").splitlines()
            corpus_indices = [
                index
                for index, argument in enumerate(arguments)
                if argument == "--corpus"
            ]
            self.assertEqual(1, len(corpus_indices))
            self.assertEqual(
                str(ROOT / "review-data"),
                arguments[corpus_indices[0] + 1],
            )
            self.assertNotEqual(
                str(root / "review-data"),
                arguments[corpus_indices[0] + 1],
            )

    def test_wrapper_disables_xtrace_while_cookie_is_live(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bin_dir, _opencli_log, python_args, cookie_seen = self.make_fake_tools(
                root
            )
            environment = self.wrapper_environment(root, bin_dir)

            result = subprocess.run(
                ["bash", "-x", str(WRAPPER), "--resume", "--workers", "1"],
                cwd=ROOT,
                env=environment,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=False,
            )

            self.assertEqual(0, result.returncode, result.stderr)
            cookie = self.synthetic_cookie()
            self.assert_cookie_seen_only_on_stdin(cookie_seen)
            self.assertNotIn(cookie, result.stdout)
            self.assertNotIn(cookie, result.stderr)
            self.assertNotIn(cookie, python_args.read_text(encoding="utf-8"))
            for path in root.rglob("*"):
                if path.is_file():
                    self.assertNotIn(cookie, path.read_text(encoding="utf-8"))

    def test_wrapper_clears_inherited_lowercase_cookie_export_attribute(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bin_dir, _opencli_log, _python_args, cookie_seen = self.make_fake_tools(
                root
            )
            environment = self.wrapper_environment(root, bin_dir)
            environment["cookie"] = "inherited-lowercase-placeholder"

            result = subprocess.run(
                ["bash", str(WRAPPER), "--resume", "--workers", "1"],
                cwd=ROOT,
                env=environment,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=False,
            )

            self.assertEqual(0, result.returncode, result.stderr)
            self.assert_cookie_seen_only_on_stdin(cookie_seen)
            self.assertNotIn(self.synthetic_cookie(), result.stdout)
            self.assertNotIn(self.synthetic_cookie(), result.stderr)

    def test_wrapper_disables_allexport_before_reading_browser_cookie(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bin_dir, _opencli_log, _python_args, cookie_seen = self.make_fake_tools(
                root
            )
            environment = self.wrapper_environment(root, bin_dir)

            result = subprocess.run(
                ["bash", "-a", str(WRAPPER), "--resume", "--workers", "1"],
                cwd=ROOT,
                env=environment,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=False,
            )

            self.assertEqual(0, result.returncode, result.stderr)
            self.assert_cookie_seen_only_on_stdin(cookie_seen)
            self.assertNotIn(self.synthetic_cookie(), result.stdout)
            self.assertNotIn(self.synthetic_cookie(), result.stderr)

    def test_wrapper_reports_generic_opencli_stage_failure(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bin_dir, _opencli_log, _python_args, _cookie_seen = self.make_fake_tools(root)
            environment = self.wrapper_environment(root, bin_dir)
            environment["FAIL_OPENCLI_COMMAND"] = (
                "browser open https://gerrit.synthetic.invalid/dashboard/self"
            )

            result = subprocess.run(
                ["bash", str(WRAPPER), "--resume"],
                cwd=ROOT,
                env=environment,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=False,
            )

            self.assertNotEqual(0, result.returncode)
            self.assertIn("failed to open Gerrit through OpenCLI", result.stderr)
            self.assertNotIn(self.synthetic_cookie(), result.stderr)

    def test_wrapper_rejects_scope_overrides_before_invoking_opencli(self) -> None:
        overrides = (
            ["--project", "outside"],
            ["--base=https://evil.invalid"],
            ["--base-u=https://evil.invalid"],
            ["--corpus", "/tmp/outside-review-data"],
            ["--corpus=/tmp/outside-review-data"],
            ["--cookie-stdin"],
            ["--cookie-stdin=true"],
        )
        for override in overrides:
            with self.subTest(override=override), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                bin_dir, opencli_log, python_args, _cookie_seen = self.make_fake_tools(root)
                environment = self.wrapper_environment(root, bin_dir)

                result = subprocess.run(
                    ["bash", str(WRAPPER), *override],
                    cwd=ROOT,
                    env=environment,
                    text=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    check=False,
                )

                self.assertNotEqual(0, result.returncode)
                self.assertFalse(opencli_log.exists())
                self.assertFalse(python_args.exists())
                self.assertFalse((root / "cookie-seen.log").exists())
                self.assertNotIn(self.synthetic_cookie(), result.stderr)

    def test_wrapper_rejects_unsafe_base_url_before_opencli(self) -> None:
        unsafe_urls = (
            "https://synthetic-user:opaque-secret@gerrit.synthetic.invalid",
            "https://gerrit.synthetic.invalid?access_token=opaque-secret",
            "https://gerrit.synthetic.invalid#opaque-secret",
            "https:///missing-host",
            "https://gerrit.synthetic.invalid:bad",
            "https://gerrit.synthetic.invalid:70000",
            "https://gerrit.synthetic.invalid:",
            "https://gerrit.synthetic.invalid:0",
            "https://gerrit.synthetic.invalid\\evil",
            "https://gerrit.synthetic.invalid path",
            "https://gerrit.synthetic.invalid\t/path",
            "https://gerrit.synthetic.invalid\n/path",
            "https://[not-an-ip]",
            "https://[]",
            "https://[::1]evil/path",
            "https://[::1].evil/path",
        )
        for base_url in unsafe_urls:
            with self.subTest(base_url=base_url), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                bin_dir, opencli_log, python_args, _cookie_seen = self.make_fake_tools(root)
                environment = self.wrapper_environment(root, bin_dir)
                environment["GERRIT_BASE_URL"] = base_url

                result = subprocess.run(
                    ["bash", str(WRAPPER), "--resume"],
                    cwd=ROOT,
                    env=environment,
                    text=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    check=False,
                )

                self.assertNotEqual(0, result.returncode)
                self.assertFalse(opencli_log.exists())
                self.assertFalse(python_args.exists())
                self.assertNotIn("opaque-secret", result.stderr)

    def test_wrapper_rejects_unsafe_percent_escapes_before_cookie_access(
        self,
    ) -> None:
        unsafe_urls = (
            "https://gerrit%2Esynthetic.invalid/gerrit",
            "https://gerrit.synthetic.invalid/gerrit%",
            "https://gerrit.synthetic.invalid/gerrit%2",
            "https://gerrit.synthetic.invalid/gerrit%GG",
            "https://gerrit.synthetic.invalid/gerrit%00path",
            "https://gerrit.synthetic.invalid/gerrit%7fpath",
            "https://gerrit.synthetic.invalid/gerrit%5Cpath",
            "https://gerrit.synthetic.invalid/gerrit%2fpath",
            "https://gerrit.synthetic.invalid/gerrit%3Fquery",
            "https://gerrit.synthetic.invalid/gerrit%23fragment",
        )
        for base_url in unsafe_urls:
            with self.subTest(base_url=base_url), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                bin_dir, opencli_log, python_args, cookie_seen = self.make_fake_tools(
                    root
                )
                environment = self.wrapper_environment(root, bin_dir)
                environment["GERRIT_BASE_URL"] = base_url

                result = subprocess.run(
                    ["bash", str(WRAPPER), "--resume"],
                    cwd=ROOT,
                    env=environment,
                    text=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    check=False,
                )

                self.assertNotEqual(0, result.returncode)
                self.assertFalse(opencli_log.exists())
                self.assertFalse(python_args.exists())
                self.assertFalse(cookie_seen.exists())

    def test_wrapper_uses_python_normalized_base_path_and_ipv6_before_opencli(
        self,
    ) -> None:
        cases = (
            (
                "https://GERRIT.synthetic.invalid:443/gerrit/",
                "https://gerrit.synthetic.invalid/gerrit",
            ),
            (
                "https://[2001:db8::1]:443/r/",
                "https://[2001:db8::1]/r",
            ),
            (
                "https://GERRIT.synthetic.invalid:443/gerrit/%7euser/%c3%a9/",
                "https://gerrit.synthetic.invalid/gerrit/%7Euser/%C3%A9",
            ),
        )
        for supplied, normalized in cases:
            with self.subTest(supplied=supplied), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                bin_dir, opencli_log, python_args, cookie_seen = self.make_fake_tools(
                    root
                )
                environment = self.wrapper_environment(root, bin_dir)
                environment["GERRIT_BASE_URL"] = supplied

                result = subprocess.run(
                    ["bash", str(WRAPPER), "--resume", "--workers", "1"],
                    cwd=ROOT,
                    env=environment,
                    text=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    check=False,
                )

                self.assertEqual(0, result.returncode, result.stderr)
                self.assertEqual(
                    [
                        f"browser open {normalized}/dashboard/self",
                        "browser wait time 1",
                    ],
                    opencli_log.read_text(encoding="utf-8").splitlines(),
                )
                arguments = python_args.read_text(encoding="utf-8").splitlines()
                self.assertIn(normalized, arguments)
                self.assert_cookie_seen_only_on_stdin(cookie_seen)

    def test_python_cli_disables_abbreviated_scope_options(self) -> None:
        for argument in (
            "--base=https://evil.invalid",
            "--base-u=https://evil.invalid",
            "--proj=hgcc",
        ):
            with (
                self.subTest(argument=argument),
                redirect_stderr(io.StringIO()),
                self.assertRaises(SystemExit),
            ):
                build_parser().parse_args([argument])


class StrictSourceProvenanceRegressionTests(unittest.TestCase):
    def test_substantive_thread_requires_its_canonical_root_comment(self) -> None:
        thread = deepcopy(sample_threads()[0])

        with self.assertRaisesRegex(ContextExportError, "canonical|root"):
            collect_context_requests([], [thread])

    def test_root_identity_is_stable_across_patch_set_file_and_location(self) -> None:
        original = deepcopy(sample_comments()[0])
        conflicting = deepcopy(original)
        conflicting["patch_set"] = 4
        conflicting["file"] = "gcc/other.cc"
        conflicting["line"] = 1
        conflicting.pop("range", None)

        with self.assertRaisesRegex(ContextExportError, "duplicate comment id"):
            collect_context_requests([original, conflicting], [])

    def test_source_digest_binds_and_stores_root_and_reply_messages(
        self,
    ) -> None:
        comments = sample_comments()
        threads = sample_threads()
        first = collect_context_requests(comments, threads)
        request = next(item for item in first if item.kind == "file_diff")
        source = next(
            item for item in request.sources if item["root_id"] == "root-file-a"
        )

        self.assertEqual(
            {
                "root-file-a": hashlib.sha256(
                    b"synthetic source text"
                ).hexdigest(),
                "reply-file-a": hashlib.sha256(b"synthetic reply").hexdigest(),
            },
            source["message_digests"],
        )
        self.assertEqual(
            ["synthetic source text", "synthetic reply"],
            [comment["message"] for comment in source["comments"]],
        )

        changed_root = deepcopy(comments)
        changed_root[0]["message"] = "changed root text"
        changed_reply = deepcopy(comments)
        reply = next(item for item in changed_reply if item.get("id") == "reply-file-a")
        reply["message"] = "changed reply text"

        root_digest = next(
            item.source_digest
            for item in collect_context_requests(
                changed_root, build_threads(changed_root)
            )
            if item.kind == "file_diff"
        )
        reply_digest = next(
            item.source_digest
            for item in collect_context_requests(
                changed_reply, build_threads(changed_reply)
            )
            if item.kind == "file_diff"
        )
        self.assertNotEqual(request.source_digest, root_digest)
        self.assertNotEqual(request.source_digest, reply_digest)

    def test_source_location_and_state_types_are_strict(self) -> None:
        invalid_values = (
            ("line", 9.0),
            ("line", True),
            ("unresolved", "false"),
            ("updated", 7),
        )
        for field, value in invalid_values:
            with self.subTest(field=field, value=value):
                comment = deepcopy(sample_comments()[0])
                comment[field] = value
                with self.assertRaisesRegex(ContextExportError, field):
                    collect_context_requests([comment], [])

    def test_comment_line_must_match_the_end_of_its_range(self) -> None:
        comment = deepcopy(sample_comments()[0])
        comment["line"] = 8

        with self.assertRaisesRegex(ContextExportError, "line|range"):
            collect_context_requests([comment], [])

    def test_thread_outcome_has_a_basic_string_contract(self) -> None:
        thread = deepcopy(sample_threads()[0])
        thread["outcome"] = ["not", "a", "string"]

        with self.assertRaisesRegex(ContextExportError, "outcome"):
            collect_context_requests(sample_comments(), [thread])


class FinalCanonicalThreadProvenanceTests(unittest.TestCase):
    def test_thread_must_be_the_exact_same_change_reply_chain_projection(self) -> None:
        mutations: dict[str, Any] = {}

        def omitted_reply(
            comments: list[dict[str, object]], thread: dict[str, object]
        ) -> None:
            thread["comment_ids"] = [thread["root_id"]]

        mutations["omitted_reply"] = omitted_reply

        def grafted_comment(
            comments: list[dict[str, object]], thread: dict[str, object]
        ) -> None:
            thread["comment_ids"] = [thread["root_id"], "root-file-b"]

        mutations["grafted_comment"] = grafted_comment

        def duplicated_membership(
            comments: list[dict[str, object]], thread: dict[str, object]
        ) -> None:
            thread["comment_ids"] = [
                thread["root_id"],
                "reply-file-a",
                "reply-file-a",
            ]

        mutations["duplicated_membership"] = duplicated_membership

        def wrong_order(
            comments: list[dict[str, object]], thread: dict[str, object]
        ) -> None:
            thread["comment_ids"] = list(reversed(thread["comment_ids"]))

        mutations["wrong_order"] = wrong_order

        def cycle(
            comments: list[dict[str, object]], thread: dict[str, object]
        ) -> None:
            root = next(item for item in comments if item.get("id") == "root-file-a")
            root["in_reply_to"] = "reply-file-a"

        mutations["cycle"] = cycle

        def missing_ancestor(
            comments: list[dict[str, object]], thread: dict[str, object]
        ) -> None:
            reply = next(item for item in comments if item.get("id") == "reply-file-a")
            reply["in_reply_to"] = "missing-ancestor"

        mutations["missing_ancestor"] = missing_ancestor

        def cross_thread(
            comments: list[dict[str, object]], thread: dict[str, object]
        ) -> None:
            reply = next(item for item in comments if item.get("id") == "reply-file-a")
            reply["in_reply_to"] = "root-file-b"

        mutations["cross_thread"] = cross_thread

        def inconsistent_aggregate(
            comments: list[dict[str, object]], thread: dict[str, object]
        ) -> None:
            thread["reply_count"] = int(thread["reply_count"]) + 1

        mutations["inconsistent_aggregate"] = inconsistent_aggregate

        for name, mutate in mutations.items():
            with self.subTest(name=name):
                comments = deepcopy(sample_comments())
                thread = deepcopy(
                    next(
                        item
                        for item in sample_threads()
                        if item["root_id"] == "root-file-a"
                    )
                )
                mutate(comments, thread)
                with self.assertRaisesRegex(
                    ContextExportError,
                    "thread|reply|ancestor|cycle|canonical|comment",
                ):
                    collect_context_requests(comments, [thread])

    def test_duplicate_comment_ids_are_rejected_even_when_bytes_match(self) -> None:
        comments = sample_comments()
        comments.append(deepcopy(comments[0]))

        with self.assertRaisesRegex(ContextExportError, "duplicate|comment"):
            collect_context_requests(comments, sample_threads())

    def test_canonical_comment_id_order_is_preserved_not_lexically_sorted(self) -> None:
        comments = deepcopy(sample_comments())
        root = next(item for item in comments if item.get("id") == "root-file-a")
        reply = next(item for item in comments if item.get("id") == "reply-file-a")
        root["id"] = "z-root"
        reply["id"] = "y-reply"
        reply["in_reply_to"] = "z-root"
        later_reply = deepcopy(reply)
        later_reply["id"] = "a-reply"
        later_reply["in_reply_to"] = "y-reply"
        later_reply["updated"] = "2026-07-01 00:00:02.500000000"
        later_reply["message"] = "later synthetic reply"
        comments.append(later_reply)
        threads = build_threads(comments)

        request = next(
            item
            for item in collect_context_requests(comments, threads)
            if item.kind == "file_diff"
        )
        source = next(item for item in request.sources if item["root_id"] == "z-root")

        self.assertEqual(["z-root", "y-reply", "a-reply"], source["comment_ids"])

    def test_each_root_and_reply_binds_message_digest_and_nonbody_provenance(
        self,
    ) -> None:
        request = next(
            item
            for item in collect_context_requests(sample_comments(), sample_threads())
            if item.kind == "file_diff"
        )
        source = next(
            item for item in request.sources if item["root_id"] == "root-file-a"
        )
        provenance = source["comments"]

        self.assertEqual(["root-file-a", "reply-file-a"], [item["id"] for item in provenance])
        self.assertEqual(
            {
                "id",
                "message",
                "message_digest",
                "patch_set",
                "file",
                "line",
                "range",
                "side",
                "commit_id",
                "updated",
                "unresolved",
            },
            set(provenance[0]),
        )
        self.assertEqual("root-file-a", provenance[1]["in_reply_to"])
        self.assertEqual(
            hashlib.sha256(b"synthetic reply").hexdigest(),
            provenance[1]["message_digest"],
        )
        self.assertEqual("synthetic source text", provenance[0]["message"])
        self.assertEqual("synthetic reply", provenance[1]["message"])
        serialized = json.dumps(source, ensure_ascii=False)
        self.assertNotIn("author", serialized.lower())

    def test_reply_provenance_types_are_strict(self) -> None:
        invalid_values = (
            ("patch_set", "4"),
            ("line", True),
            ("in_reply_to", 17),
            ("unresolved", "false"),
            ("updated", 7),
        )
        for field, value in invalid_values:
            with self.subTest(field=field):
                comments = deepcopy(sample_comments())
                reply = next(
                    item for item in comments if item.get("id") == "reply-file-a"
                )
                reply[field] = value
                with self.assertRaisesRegex(
                    ContextExportError,
                    "provenance|thread|comment|patch_set|line|unresolved|updated|in_reply_to",
                ):
                    collect_context_requests(comments, sample_threads())


class RequestAwareDiffRegressionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.request = next(
            item
            for item in collect_context_requests(sample_comments(), sample_threads())
            if item.kind == "file_diff"
        )
        self.path = request_endpoint(self.request)

    def test_file_level_parent_comment_on_added_file_needs_no_parent_line(self) -> None:
        comment = deepcopy(sample_comments()[0])
        comment["file"] = "gcc/added.cc"
        comment.pop("line", None)
        comment.pop("range", None)
        comment["side"] = "PARENT"
        request = collect_context_requests([comment], [])[0]
        payload = {
            "change_type": "ADDED",
            "meta_b": {
                "name": "gcc/added.cc",
                "content_type": "text/x-c++src",
                "lines": 1,
            },
            "content": [{"b": ["int added;"]}],
        }

        artifact = fetch_context_artifact(
            FakeGerritClient({request_endpoint(request): payload}), request
        )

        self.assertEqual(payload, artifact["payload"])

    def test_unchanged_commented_line_falls_back_to_bounded_file_content(self) -> None:
        comment = deepcopy(sample_comments()[0])
        comment["file"] = "gcc/unchanged.cc"
        comment["line"] = 60
        comment.pop("range", None)
        comment["side"] = "REVISION"
        request = collect_context_requests([comment], [])[0]
        diff = {
            "change_type": "MODIFIED",
            "meta_a": {
                "name": "gcc/unchanged.cc",
                "content_type": "text/x-c++src",
                "lines": 120,
            },
            "meta_b": {
                "name": "gcc/unchanged.cc",
                "content_type": "text/x-c++src",
                "lines": 120,
            },
            "content": [{"skip": 120}],
        }
        content_lines = [f"source line {line}" for line in range(1, 121)]
        content = "\n".join(content_lines) + "\n"
        diff_endpoint = request_endpoint(request)
        content_endpoint = (
            "/changes/101/revisions/3/files/gcc%2Funchanged.cc/content"
        )
        client = FakeGerritClient(
            {diff_endpoint: diff, content_endpoint: content}
        )

        artifact = fetch_context_artifact(client, request)

        self.assertEqual([diff_endpoint, content_endpoint], client.paths)
        self.assertEqual(diff, artifact["payload"])
        context = artifact["source_contexts"][0]
        self.assertEqual("root-file-a", context["root_id"])
        self.assertEqual(10, context["start_line"])
        self.assertEqual(110, context["end_line"])
        self.assertEqual("source line 60", context["lines"][50])

    def test_diff_rejects_metadata_for_a_different_requested_file(self) -> None:
        payload = diff_payload()
        payload["meta_a"]["name"] = "gcc/wrong.cc"
        payload["meta_b"]["name"] = "gcc/wrong.cc"

        with self.assertRaisesRegex(ContextExportError, "file|metadata"):
            fetch_context_artifact(
                FakeGerritClient({self.path: payload}), self.request
            )

    def test_diff_rejects_impossible_section_line_accounting(self) -> None:
        payload = diff_payload()
        payload["meta_b"]["lines"] = 31

        with self.assertRaisesRegex(ContextExportError, "line|DiffInfo"):
            fetch_context_artifact(
                FakeGerritClient({self.path: payload}), self.request
            )

    def test_diff_materializes_a_source_range_hidden_inside_skip(self) -> None:
        payload = diff_payload()
        payload["content"] = [
            {"skip": 21},
            {
                "a": ["synthetic old line 22"],
                "b": ["synthetic target line 22"],
            },
            {"skip": 8},
            {"ab": ["synthetic canonical root line 31"]},
            {"skip": 1},
        ]

        content_lines = [
            f"synthetic source content line {line}" for line in range(1, 33)
        ]
        content = "\n".join(content_lines) + "\n"
        content_path = (
            "/changes/101/revisions/3/files/"
            "gcc%2Ftree%20example%25.cc/content"
        )

        artifact = fetch_context_artifact(
            FakeGerritClient(
                {self.path: payload, content_path: content}
            ),
            self.request,
        )

        self.assertEqual(["root-file-a"], [
            context["root_id"] for context in artifact["source_contexts"]
        ])

    def test_diff_file_matching_handles_add_delete_rename_copy_and_special_paths(
        self,
    ) -> None:
        cases = (
            (
                single_file_request("gcc/new.cc"),
                {
                    "change_type": "ADDED",
                    "meta_b": {
                        "name": "gcc/new.cc",
                        "content_type": "text/x-c++src",
                        "lines": 1,
                    },
                    "content": [{"b": ["new"]}],
                },
            ),
            (
                single_file_request(
                    "gcc/deleted.cc",
                    side="PARENT",
                    commit_id="b" * 40,
                ),
                {
                    "change_type": "DELETED",
                    "meta_a": {
                        "name": "gcc/deleted.cc",
                        "content_type": "text/x-c++src",
                        "lines": 1,
                    },
                    "content": [{"a": ["old"]}],
                },
            ),
            *(
                (
                    single_file_request("gcc/new-name.cc"),
                    {
                        "change_type": change_type,
                        "meta_a": {
                            "name": "gcc/old-name.cc",
                            "content_type": "text/x-c++src",
                            "lines": 1,
                        },
                        "meta_b": {
                            "name": "gcc/new-name.cc",
                            "content_type": "text/x-c++src",
                            "lines": 1,
                        },
                        "content": [{"a": ["old"], "b": ["new"]}],
                    },
                )
                for change_type in ("RENAMED", "COPIED")
            ),
            (
                single_file_request(
                    "/COMMIT_MSG",
                    side="PARENT",
                    parent=1,
                    commit_id="b" * 40,
                ),
                {
                    "change_type": "MODIFIED",
                    "meta_a": {
                        "name": "/COMMIT_MSG",
                        "content_type": "text/plain",
                        "lines": 1,
                    },
                    "meta_b": {
                        "name": "/COMMIT_MSG",
                        "content_type": "text/plain",
                        "lines": 1,
                    },
                    "content": [{"a": ["old"], "b": ["new"]}],
                },
            ),
        )
        for request, payload in cases:
            with self.subTest(change_type=payload["change_type"], file=request.file):
                artifact = fetch_context_artifact(
                    FakeGerritClient({request_endpoint(request): payload}), request
                )
                self.assertEqual(payload, artifact["payload"])

    def test_gerrit_payloads_remain_forward_compatible(self) -> None:
        payload = diff_payload()
        payload["future_gerrit_field"] = {"opaque": [1, 2, 3]}

        artifact = fetch_context_artifact(
            FakeGerritClient({self.path: payload}), self.request
        )

        self.assertEqual(payload, artifact["payload"])

    def test_added_parent_and_deleted_revision_sources_are_impossible_even_binary(
        self,
    ) -> None:
        cases = (
            (
                single_file_request(
                    "gcc/added.cc",
                    line=None,
                    side="PARENT",
                    commit_id="b" * 40,
                ),
                {
                    "change_type": "ADDED",
                    "binary": True,
                    "meta_b": {
                        "name": "gcc/added.cc",
                        "content_type": "application/octet-stream",
                        "lines": 0,
                    },
                },
            ),
            (
                single_file_request(
                    "gcc/deleted.cc", line=None, side="REVISION"
                ),
                {
                    "change_type": "DELETED",
                    "binary": True,
                    "meta_a": {
                        "name": "gcc/deleted.cc",
                        "content_type": "application/octet-stream",
                        "lines": 0,
                    },
                },
            ),
        )
        for request, payload in cases:
            with self.subTest(change_type=payload["change_type"]), self.assertRaisesRegex(
                ContextExportError, "side|ADDED|DELETED|source"
            ):
                fetch_context_artifact(
                    FakeGerritClient({request_endpoint(request): payload}), request
                )

    def test_added_and_deleted_diffs_reject_lines_on_the_absent_side(self) -> None:
        cases = (
            ("ADDED", "a", "REVISION", 0),
            ("ADDED", "ab", "REVISION", 1),
            ("DELETED", "b", "PARENT", 0),
            ("DELETED", "ab", "PARENT", 1),
        )
        for change_type, field, side, present_lines in cases:
            file_name = f"gcc/{change_type.lower()}-{field}.cc"
            request = single_file_request(
                file_name,
                line=None,
                side=side,
                commit_id="b" * 40 if side == "PARENT" else None,
            )
            meta_field = "meta_b" if change_type == "ADDED" else "meta_a"
            payload = {
                "change_type": change_type,
                meta_field: {
                    "name": file_name,
                    "content_type": "text/x-c++src",
                    "lines": present_lines,
                },
                "content": [{field: ["impossible absent-side line"]}],
            }

            with self.subTest(change_type=change_type, field=field), self.assertRaisesRegex(
                ContextExportError, "content|side|ADDED|DELETED|DiffInfo"
            ):
                fetch_context_artifact(
                    FakeGerritClient({request_endpoint(request): payload}), request
                )

    def test_added_and_deleted_diffs_keep_empty_and_binary_boundaries_valid(
        self,
    ) -> None:
        for change_type, side in (("ADDED", "REVISION"), ("DELETED", "PARENT")):
            for boundary in ("empty", "binary"):
                file_name = f"gcc/{change_type.lower()}-{boundary}.bin"
                request = single_file_request(
                    file_name,
                    line=None,
                    side=side,
                    commit_id="b" * 40 if side == "PARENT" else None,
                )
                meta_field = "meta_b" if change_type == "ADDED" else "meta_a"
                payload = {
                    "change_type": change_type,
                    meta_field: {
                        "name": file_name,
                        "content_type": "application/octet-stream",
                        "lines": 0,
                    },
                }
                if boundary == "empty":
                    payload["content"] = []
                else:
                    payload["binary"] = True

                with self.subTest(change_type=change_type, boundary=boundary):
                    artifact = fetch_context_artifact(
                        FakeGerritClient(
                            {request_endpoint(request): deepcopy(payload)}
                        ),
                        request,
                    )
                    self.assertEqual(payload, artifact["payload"])

    def test_added_and_deleted_diffs_reject_positive_skip(self) -> None:
        for change_type, side, content_field in (
            ("ADDED", "REVISION", "b"),
            ("DELETED", "PARENT", "a"),
        ):
            file_name = f"gcc/{change_type.lower()}-skip.cc"
            request = single_file_request(
                file_name,
                line=None,
                side=side,
                commit_id="b" * 40 if side == "PARENT" else None,
            )
            meta_field = "meta_b" if change_type == "ADDED" else "meta_a"
            payload = {
                "change_type": change_type,
                meta_field: {
                    "name": file_name,
                    "content_type": "text/x-c++src",
                    "lines": 2,
                },
                "content": [
                    {"skip": 1},
                    {content_field: ["synthetic one-sided line"]},
                ],
            }

            with self.subTest(change_type=change_type), self.assertRaisesRegex(
                ContextExportError, "skip|content|DiffInfo"
            ):
                fetch_context_artifact(
                    FakeGerritClient({request_endpoint(request): payload}), request
                )

    def test_added_and_deleted_diffs_accept_zero_skip(self) -> None:
        for change_type, side, content_field in (
            ("ADDED", "REVISION", "b"),
            ("DELETED", "PARENT", "a"),
        ):
            file_name = f"gcc/{change_type.lower()}-zero-skip.cc"
            request = single_file_request(
                file_name,
                side=side,
                commit_id="b" * 40 if side == "PARENT" else None,
            )
            meta_field = "meta_b" if change_type == "ADDED" else "meta_a"
            payload = {
                "change_type": change_type,
                meta_field: {
                    "name": file_name,
                    "content_type": "text/x-c++src",
                    "lines": 1,
                },
                "content": [
                    {"skip": 0},
                    {content_field: ["synthetic one-sided line"]},
                ],
            }

            with self.subTest(change_type=change_type):
                artifact = fetch_context_artifact(
                    FakeGerritClient({request_endpoint(request): deepcopy(payload)}),
                    request,
                )
                self.assertEqual(payload, artifact["payload"])

    def test_range_offsets_use_java_utf16_code_units_on_the_materialized_side(
        self,
    ) -> None:
        comment = deepcopy(sample_comments()[0])
        comment["id"] = "utf16-root"
        comment["file"] = "gcc/utf16.cc"
        comment["line"] = 1
        comment["range"] = {
            "start_line": 1,
            "start_character": 1,
            "end_line": 1,
            "end_character": 4,
        }
        request = collect_context_requests([comment], [])[0]
        payload = {
            "change_type": "MODIFIED",
            "meta_a": {
                "name": "gcc/utf16.cc",
                "content_type": "text/x-c++src",
                "lines": 1,
            },
            "meta_b": {
                "name": "gcc/utf16.cc",
                "content_type": "text/x-c++src",
                "lines": 1,
            },
            "content": [{"ab": ["a😀b"]}],
        }

        artifact = fetch_context_artifact(
            FakeGerritClient({request_endpoint(request): payload}), request
        )
        self.assertEqual(payload, artifact["payload"])

        invalid = deepcopy(comment)
        invalid["range"]["end_character"] = 5
        invalid_request = collect_context_requests([invalid], [])[0]
        with self.assertRaisesRegex(ContextExportError, "character|range|UTF-16"):
            fetch_context_artifact(
                FakeGerritClient(
                    {request_endpoint(invalid_request): deepcopy(payload)}
                ),
                invalid_request,
            )

    def test_valid_multiline_utf16_range_is_preserved(self) -> None:
        comment = deepcopy(sample_comments()[0])
        comment["id"] = "multiline-utf16-root"
        comment["file"] = "gcc/multiline.cc"
        comment["line"] = 2
        comment["range"] = {
            "start_line": 1,
            "start_character": 1,
            "end_line": 2,
            "end_character": 3,
        }
        request = collect_context_requests([comment], [])[0]
        payload = {
            "change_type": "MODIFIED",
            "meta_a": {
                "name": "gcc/multiline.cc",
                "content_type": "text/x-c++src",
                "lines": 2,
            },
            "meta_b": {
                "name": "gcc/multiline.cc",
                "content_type": "text/x-c++src",
                "lines": 2,
            },
            "content": [{"ab": ["x😀", "yz😀"]}],
        }

        artifact = fetch_context_artifact(
            FakeGerritClient({request_endpoint(request): payload}), request
        )

        self.assertEqual(comment["range"], artifact["sources"][0]["range"])

    def test_commit_message_ranges_use_java_utf16_code_units(self) -> None:
        comment = deepcopy(
            next(item for item in sample_comments() if item.get("file") == "/COMMIT_MSG")
        )
        comment["line"] = 1
        comment["range"] = {
            "start_line": 1,
            "start_character": 1,
            "end_line": 1,
            "end_character": 4,
        }
        request = collect_context_requests([comment], [])[0]
        payload = {
            "change_type": "ADDED",
            "meta_b": {
                "name": "/COMMIT_MSG",
                "content_type": "text/plain",
                "lines": 1,
            },
            "content": [{"b": ["a😀b"]}],
        }

        artifact = fetch_context_artifact(
            FakeGerritClient({request_endpoint(request): payload}), request
        )
        self.assertEqual(comment["range"], artifact["sources"][0]["range"])

        invalid = deepcopy(comment)
        invalid["range"]["end_character"] = 5
        invalid_request = collect_context_requests([invalid], [])[0]
        with self.assertRaisesRegex(ContextExportError, "range|UTF-16"):
            fetch_context_artifact(
                FakeGerritClient(
                    {request_endpoint(invalid_request): deepcopy(payload)}
                ),
                invalid_request,
            )


class FinalSourceOfRecordHardeningTests(unittest.TestCase):
    @staticmethod
    def generated_state(corpus: Path) -> dict[str, bytes]:
        paths = [corpus / "context-manifest.json"]
        context_root = corpus / "context"
        if context_root.exists():
            paths.extend(path for path in context_root.rglob("*") if path.is_file())
        return {
            path.relative_to(corpus).as_posix(): path.read_bytes()
            for path in paths
            if path.exists()
        }

    def test_export_and_validate_reject_invalid_source_of_record_before_mutation(
        self,
    ) -> None:
        def missing_manifest(corpus: Path) -> None:
            (corpus / "export-manifest.json").unlink()

        def malformed_manifest(corpus: Path) -> None:
            (corpus / "export-manifest.json").write_bytes(b"{not-json")

        def partial_manifest(corpus: Path) -> None:
            path = corpus / "export-manifest.json"
            value = json.loads(path.read_text(encoding="utf-8"))
            del value["listed_changes"]
            write_canonical_json(path, value)

        def failed_export(corpus: Path) -> None:
            path = corpus / "export-manifest.json"
            value = json.loads(path.read_text(encoding="utf-8"))
            value["failed_changes"] = [
                {
                    "project": "hgcc",
                    "change_number": 101,
                    "error_type": "SyntheticFailure",
                    "message": "safe synthetic failure",
                }
            ]
            write_canonical_json(path, value)

        def absent_project_coverage(corpus: Path) -> None:
            path = corpus / "export-manifest.json"
            value = json.loads(path.read_text(encoding="utf-8"))
            value["projects"] = ["hgcc"]
            del value["project_counts"]["hgcc-plugin"]
            write_canonical_json(path, value)

        def invalid_raw_bundle(corpus: Path) -> None:
            (corpus / "raw" / "hgcc" / "101.json").write_bytes(b"[]\n")

        mutations = {
            "missing_manifest": missing_manifest,
            "malformed_manifest": malformed_manifest,
            "partial_manifest": partial_manifest,
            "failed_export": failed_export,
            "absent_project_coverage": absent_project_coverage,
            "invalid_raw_bundle": invalid_raw_bundle,
        }
        for name, mutate in mutations.items():
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                corpus = Path(tmp)
                make_corpus(corpus)
                export_contexts(
                    FakeGerritClient(response_map()), corpus, workers=1
                )
                before = self.generated_state(corpus)
                mutate(corpus)
                client = FakeGerritClient(response_map())

                with self.assertRaisesRegex(
                    ContextExportError, "source|export|manifest|bundle|project"
                ):
                    export_contexts(client, corpus, workers=1, resume=True)

                self.assertEqual([], client.paths)
                self.assertEqual(before, self.generated_state(corpus))
                report = validate_context_export(corpus)
                self.assertFalse(report["valid"])
                self.assertIn(
                    "invalid_sources", {error["code"] for error in report["errors"]}
                )

    def test_derived_projection_rejects_truncation_subset_omission_duplicate_and_order(
        self,
    ) -> None:
        def empty_comments(corpus: Path) -> None:
            write_jsonl(corpus / "derived" / "comments.jsonl", [])

        def empty_threads(corpus: Path) -> None:
            write_jsonl(corpus / "derived" / "threads.jsonl", [])

        def one_project_subset(corpus: Path) -> None:
            write_jsonl(
                corpus / "derived" / "comments.jsonl",
                [
                    item
                    for item in sample_comments()
                    if item.get("project") == "hgcc"
                ],
            )
            write_jsonl(
                corpus / "derived" / "threads.jsonl",
                [
                    item
                    for item in sample_threads()
                    if item.get("project") == "hgcc"
                ],
            )

        def omitted_reply(corpus: Path) -> None:
            write_jsonl(
                corpus / "derived" / "comments.jsonl",
                [
                    item
                    for item in sample_comments()
                    if item.get("id") != "reply-file-a"
                ],
            )

        def duplicated_replacement(corpus: Path) -> None:
            comments = sample_comments()
            duplicate = deepcopy(
                next(item for item in comments if item.get("id") == "root-file-b")
            )
            index = next(
                index
                for index, item in enumerate(comments)
                if item.get("id") == "non-substantive"
            )
            comments[index] = duplicate
            write_jsonl(corpus / "derived" / "comments.jsonl", comments)

        def reordered_rows(corpus: Path) -> None:
            comments = sample_comments()
            comments[0], comments[1] = comments[1], comments[0]
            write_jsonl(corpus / "derived" / "comments.jsonl", comments)

        mutations = {
            "empty_comments": empty_comments,
            "empty_threads": empty_threads,
            "one_project_subset": one_project_subset,
            "omitted_reply": omitted_reply,
            "duplicated_replacement": duplicated_replacement,
            "reordered_rows": reordered_rows,
        }
        for name, mutate in mutations.items():
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                corpus = Path(tmp)
                make_corpus(corpus)
                export_contexts(
                    FakeGerritClient(response_map()), corpus, workers=1
                )
                before = self.generated_state(corpus)
                mutate(corpus)
                client = FakeGerritClient(response_map())

                with self.assertRaisesRegex(
                    ContextExportError,
                    "source|derived|projection|canonical|substantive|missing",
                ):
                    export_contexts(client, corpus, workers=1, resume=True)

                self.assertEqual([], client.paths)
                self.assertEqual(before, self.generated_state(corpus))
                report = validate_context_export(corpus)
                self.assertFalse(report["valid"])
                self.assertIn(
                    "invalid_sources", {error["code"] for error in report["errors"]}
                )

    def test_manifest_binds_exact_source_snapshot_and_drift_forces_refetch(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            first = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            snapshot = first["source_snapshot"]
            self.assertEqual(
                {"digest", "export_manifest", "raw_bundles", "comments", "threads"},
                set(snapshot),
            )
            self.assertRegex(snapshot["digest"], r"^[0-9a-f]{64}$")
            self.assertEqual(
                {"path", "digest"}, set(snapshot["export_manifest"])
            )
            self.assertEqual(
                {"count", "digest"}, set(snapshot["raw_bundles"])
            )
            self.assertEqual(
                {"path", "count", "digest"}, set(snapshot["comments"])
            )
            self.assertEqual(
                {"path", "count", "digest"}, set(snapshot["threads"])
            )

            comments = sample_comments()
            extra = deepcopy(
                next(item for item in comments if item.get("id") == "non-substantive")
            )
            extra["id"] = "later-nonsubstantive-source"
            extra["updated"] = "2026-07-01 00:00:06.500000000"
            comments.append(extra)
            replace_corpus_comments(corpus, comments)

            self.assertFalse(validate_context_export(corpus)["valid"])
            client = FakeGerritClient(response_map())
            second = export_contexts(client, corpus, workers=1, resume=True)

            self.assertGreater(len(client.paths), 0)
            self.assertNotEqual(
                first["source_snapshot"]["digest"],
                second["source_snapshot"]["digest"],
            )
            self.assertTrue(validate_context_export(corpus)["valid"])

    def test_source_drift_during_fetch_cannot_be_blessed_by_final_manifest(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)

            class DriftingClient(FakeGerritClient):
                def __init__(self) -> None:
                    super().__init__(response_map())
                    self.drifted = False

                def get_json(self, path: str) -> object:
                    value = super().get_json(path)
                    if path == "/changes/102/revisions/4/commit" and not self.drifted:
                        self.drifted = True
                        comments = sample_comments()
                        extra = deepcopy(
                            next(
                                item
                                for item in comments
                                if item.get("id") == "non-substantive"
                            )
                        )
                        extra["id"] = "mid-export-nonsubstantive-source"
                        extra["updated"] = "2026-07-01 00:00:06.750000000"
                        comments.append(extra)
                        replace_corpus_comments(corpus, comments)
                    return value

            client = DriftingClient()

            with self.assertRaisesRegex(
                ContextExportError, "source|snapshot|changed"
            ):
                export_contexts(client, corpus, workers=1, resume=False)

            self.assertTrue(client.drifted)
            manifest = json.loads(
                (corpus / "context-manifest.json").read_text(encoding="utf-8")
            )
            self.assertNotEqual(
                manifest["source_snapshot"]["digest"],
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=True,
                )["source_snapshot"]["digest"],
            )
            self.assertTrue(validate_context_export(corpus)["valid"])


class OwnershipManifestAndScopeRegressionTests(unittest.TestCase):
    def export_fixture(
        self, corpus: Path, *, base_url: str = "https://gerrit.synthetic.invalid"
    ) -> dict[str, Any]:
        make_corpus(corpus)
        return export_contexts(
            FakeGerritClient(response_map()),
            corpus,
            workers=1,
            base_url=base_url,
        )

    def test_tampered_manifested_success_is_untouched_and_blocks_resume(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            manifest = self.export_fixture(corpus)
            item = next(entry for entry in manifest["requests"] if entry["kind"] == "file_diff")
            path = corpus / item["artifact"]
            tampered = b'{"owner":"external","tampered":true}\n'
            path.write_bytes(tampered)

            with self.assertRaisesRegex(
                ContextExportError, "generated context artifact changed"
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=True,
                    base_url="https://gerrit.synthetic.invalid",
                )
            resumed = json.loads(
                (corpus / "context-manifest.json").read_text(encoding="utf-8")
            )

            self.assertEqual(tampered, path.read_bytes())
            self.assertTrue(resumed["failed_requests"])
            self.assertFalse(validate_context_export(corpus)["valid"])

    def test_structurally_valid_byte_tamper_is_not_reclassified_as_owned(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            manifest = self.export_fixture(corpus)
            index = next(
                index
                for index, item in enumerate(manifest["requests"])
                if item["kind"] == "file_diff"
            )
            path = corpus / manifest["requests"][index]["artifact"]
            artifact = read_artifact(corpus, manifest, index)
            artifact["payload"]["content"][1]["ab"][0] = (
                "externally modified but structurally valid line"
            )
            path.write_text(
                json.dumps(artifact, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            tampered_bytes = path.read_bytes()

            with self.assertRaisesRegex(
                ContextExportError, "generated context artifact changed"
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=True,
                    base_url="https://gerrit.synthetic.invalid",
                )
            resumed = json.loads(
                (corpus / "context-manifest.json").read_text(encoding="utf-8")
            )

            self.assertEqual(tampered_bytes, path.read_bytes())
            self.assertEqual(1, len(resumed["failed_requests"]))
            self.assertFalse(validate_context_export(corpus)["valid"])

    def test_valid_owned_file_keeps_its_digest_guard_when_another_is_tampered(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            manifest = self.export_fixture(corpus)
            file_item = next(entry for entry in manifest["requests"] if entry["kind"] == "file_diff")
            stale_item = next(entry for entry in manifest["requests"] if entry["kind"] == "patchset")
            (corpus / file_item["artifact"]).write_bytes(b'{"tampered":true}\n')
            stale_path = corpus / stale_item["artifact"]
            external_bytes = b'{"owner":"external-after-validation"}\n'
            replace_corpus_comments(
                corpus,
                [
                    item
                    for item in sample_comments()
                    if item.get("change_number") != 103
                ],
            )
            calls = 0

            def edit_after_ownership_validation() -> str:
                nonlocal calls
                calls += 1
                if calls == 1:
                    stale_path.write_bytes(external_bytes)
                return "2026-07-12T00:00:00Z"

            with self.assertRaisesRegex(
                ContextExportError, "generated context artifact changed"
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=True,
                    now=edit_after_ownership_validation,
                    base_url="https://gerrit.synthetic.invalid",
                )

            self.assertEqual(external_bytes, stale_path.read_bytes())
            self.assertFalse(validate_context_export(corpus)["valid"])

    def test_invalid_existing_manifest_blocks_before_artifact_mutation(self) -> None:
        for mutation in ("unknown", "missing", "timestamp"):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as tmp:
                corpus = Path(tmp)
                manifest = self.export_fixture(corpus)
                artifact = corpus / manifest["requests"][0]["artifact"]
                artifact_before = artifact.read_bytes()
                manifest_path = corpus / "context-manifest.json"
                value = json.loads(manifest_path.read_text(encoding="utf-8"))
                if mutation == "unknown":
                    value["unexpected"] = True
                elif mutation == "missing":
                    del value["completed_at"]
                else:
                    value["completed_at"] = "not-a-timestamp"
                invalid_bytes = json.dumps(value, sort_keys=True).encode("utf-8")
                manifest_path.write_bytes(invalid_bytes)

                with self.assertRaises(ContextExportError):
                    export_contexts(
                        FakeGerritClient(response_map()),
                        corpus,
                        workers=1,
                        resume=True,
                        base_url="https://gerrit.synthetic.invalid",
                    )

                self.assertEqual(invalid_bytes, manifest_path.read_bytes())
                self.assertEqual(artifact_before, artifact.read_bytes())

    def test_manifest_is_read_without_following_symlinks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            self.export_fixture(corpus)
            path = corpus / "context-manifest.json"
            outside = root / "outside-manifest.json"
            outside.write_bytes(path.read_bytes())
            path.unlink()
            path.symlink_to(outside)
            outside_before = outside.read_bytes()

            with self.assertRaises(ContextExportError):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=True,
                    base_url="https://gerrit.synthetic.invalid",
                )

            self.assertTrue(path.is_symlink())
            self.assertEqual(outside_before, outside.read_bytes())

    def test_manifest_publish_uses_unchanged_digest_cas(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            self.export_fixture(corpus)
            path = corpus / "context-manifest.json"
            external_bytes = b'{"owner":"external-concurrent-edit"}\n'
            calls = 0

            def edit_before_publish() -> str:
                nonlocal calls
                calls += 1
                if calls == 2:
                    path.write_bytes(external_bytes)
                return "2026-07-12T00:00:00Z"

            with self.assertRaises(ContextExportError):
                export_contexts(
                    FakeGerritClient({}),
                    corpus,
                    workers=1,
                    resume=False,
                    now=edit_before_publish,
                    base_url="https://gerrit.synthetic.invalid",
                )

            self.assertEqual(external_bytes, path.read_bytes())

    def test_manifest_publish_rejects_an_identical_fresh_inode_before_fetch(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            self.export_fixture(corpus)
            manifest_path = corpus / "context-manifest.json"
            manifest_bytes = manifest_path.read_bytes()
            replacement_identity: tuple[int, int, int] | None = None
            swapped = False

            def swap_before_first_publication() -> str:
                nonlocal replacement_identity, swapped
                if not swapped:
                    swapped = True
                    replacement = corpus / "identical-manifest-replacement"
                    replacement.write_bytes(manifest_bytes)
                    os.replace(replacement, manifest_path)
                    replacement_stat = manifest_path.stat()
                    replacement_identity = (
                        replacement_stat.st_dev,
                        replacement_stat.st_ino,
                        replacement_stat.st_nlink,
                    )
                return "2026-07-12T00:00:00Z"

            client = FakeGerritClient(response_map())
            with self.assertRaisesRegex(
                ContextExportError, "manifest.*changed|conditional publication"
            ):
                export_contexts(
                    client,
                    corpus,
                    workers=1,
                    resume=True,
                    now=swap_before_first_publication,
                    base_url="https://replacement-gerrit.synthetic.invalid",
                )

            self.assertTrue(swapped)
            self.assertEqual([], client.paths)
            self.assertEqual(manifest_bytes, manifest_path.read_bytes())
            final_stat = manifest_path.stat()
            self.assertEqual(
                replacement_identity,
                (final_stat.st_dev, final_stat.st_ino, final_stat.st_nlink),
            )

    def test_external_artifact_edit_before_manifest_publish_is_not_blessed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            first = self.export_fixture(
                corpus, base_url="https://old-gerrit.synthetic.invalid"
            )
            target = corpus / next(
                item["artifact"]
                for item in first["requests"]
                if item["kind"] == "file_diff"
            )
            real_publish = _publish_generated_from_proof
            external_bytes: bytes | None = None

            def edit_after_artifact_publish(
                corpus_root: Path,
                target_entry: dict[str, str],
                proof: dict[str, Any],
            ) -> None:
                nonlocal external_bytes
                real_publish(corpus_root, target_entry, proof)
                path = corpus_root / target_entry["path"]
                if (
                    target_entry["path"] == target.relative_to(corpus).as_posix()
                    and external_bytes is None
                ):
                    changed = json.loads(path.read_text(encoding="utf-8"))
                    changed["payload"]["content"][1]["ab"][0] = (
                        "external edit after exporter publication"
                    )
                    path.write_text(
                        json.dumps(
                            changed, ensure_ascii=False, indent=2, sort_keys=True
                        )
                        + "\n",
                        encoding="utf-8",
                    )
                    external_bytes = path.read_bytes()

            with (
                patch(
                    "scripts.gerrit_review_context._publish_generated_from_proof",
                    side_effect=edit_after_artifact_publish,
                ),
                self.assertRaises(ContextExportError),
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=True,
                    base_url="https://new-gerrit.synthetic.invalid",
                )

            self.assertIsNotNone(external_bytes)
            self.assertEqual(external_bytes, target.read_bytes())
            pending_manifest = json.loads(
                (corpus / "context-manifest.json").read_text(encoding="utf-8")
            )
            self.assertEqual(
                "https://new-gerrit.synthetic.invalid",
                pending_manifest["base_url"],
            )
            self.assertIsNotNone(pending_manifest["pending_transition"])
            self.assertEqual(
                target.relative_to(corpus).as_posix(),
                pending_manifest["pending_transition"]["target"]["path"],
            )
            retry_client = FakeGerritClient(response_map())
            with self.assertRaisesRegex(ContextExportError, "pending|target"):
                export_contexts(
                    retry_client,
                    corpus,
                    workers=1,
                    resume=True,
                    base_url="https://new-gerrit.synthetic.invalid",
                )
            self.assertEqual([], retry_client.paths)
            self.assertEqual(external_bytes, target.read_bytes())

    def test_initial_manifest_publish_requires_continued_absence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            real_write = _atomic_write_generated_json
            injected = False

            def inject_identical_manifest(
                corpus_root: Path,
                path: Path,
                value: object,
                *,
                authorized_existing: bool,
                expected_existing_digest: str | None,
                expected_existing_identity: tuple[int, int] | None = None,
                allow_identical_unowned: bool = True,
            ) -> tuple[int, int]:
                nonlocal injected
                if path.name == "context-manifest.json" and not injected:
                    injected = True
                    real_write(
                        corpus_root,
                        path,
                        value,
                        authorized_existing=False,
                        expected_existing_digest=None,
                    )
                return real_write(
                    corpus_root,
                    path,
                    value,
                    authorized_existing=authorized_existing,
                    expected_existing_digest=expected_existing_digest,
                    expected_existing_identity=expected_existing_identity,
                    allow_identical_unowned=allow_identical_unowned,
                )

            with (
                patch(
                    "scripts.gerrit_review_context._atomic_write_generated_json",
                    side_effect=inject_identical_manifest,
                ),
                self.assertRaises(ContextExportError),
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=False,
                )

    def test_export_holds_one_exclusive_corpus_lock_without_a_lock_file(self) -> None:
        class BlockingClient(FakeGerritClient):
            def __init__(self, responses: dict[str, object]) -> None:
                super().__init__(responses)
                self.entered = threading.Event()
                self.release = threading.Event()

            def get_json(self, path: str) -> object:
                if not self.entered.is_set():
                    self.entered.set()
                    self.release.wait(timeout=5)
                return super().get_json(path)

        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            blocking = BlockingClient(response_map())
            first_errors: list[BaseException] = []

            def run_first() -> None:
                try:
                    export_contexts(
                        blocking,
                        corpus,
                        workers=1,
                        resume=False,
                        base_url="https://gerrit.synthetic.invalid",
                    )
                except BaseException as exc:
                    first_errors.append(exc)

            thread = threading.Thread(target=run_first)
            thread.start()
            self.assertTrue(blocking.entered.wait(timeout=5))
            try:
                with self.assertRaisesRegex(ContextExportError, "lock|progress"):
                    export_contexts(
                        FakeGerritClient(response_map()),
                        corpus,
                        workers=1,
                        resume=False,
                        base_url="https://gerrit.synthetic.invalid",
                    )
            finally:
                blocking.release.set()
                thread.join(timeout=10)

            self.assertFalse(thread.is_alive())
            self.assertEqual([], first_errors)
            self.assertFalse(any("lock" in path.name for path in corpus.rglob("*")))

    def test_export_stays_on_locked_inode_after_corpus_path_rotation(self) -> None:
        from scripts.gerrit_review_context import (
            _exclusive_corpus_lock,
            _export_contexts_locked,
        )

        def file_snapshot(root: Path) -> dict[str, bytes]:
            return {
                path.relative_to(root).as_posix(): path.read_bytes()
                for path in root.rglob("*")
                if path.is_file()
            }

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            locked_original = root / "locked-original"
            make_corpus(corpus)
            real_locked_export = _export_contexts_locked
            replacement_before: dict[str, bytes] | None = None
            replacement_lock_acquired = False
            rotated = False

            def rotate_after_lock(
                client: object,
                corpus_root: Path,
                **kwargs: Any,
            ) -> dict[str, Any]:
                nonlocal replacement_before, replacement_lock_acquired, rotated
                self.assertFalse(rotated)
                rotated = True
                corpus.rename(locked_original)
                make_corpus(corpus)
                replace_corpus_comments(
                    corpus,
                    [
                        item
                        for item in sample_comments()
                        if item.get("change_number") != 103
                    ],
                )
                (corpus / "replacement-only.bin").write_bytes(
                    b"replacement corpus must remain untouched\n"
                )
                replacement_before = file_snapshot(corpus)
                with _exclusive_corpus_lock(corpus):
                    replacement_lock_acquired = True
                return real_locked_export(client, corpus_root, **kwargs)

            client = FakeGerritClient(response_map())
            with patch(
                "scripts.gerrit_review_context._export_contexts_locked",
                side_effect=rotate_after_lock,
            ):
                manifest = export_contexts(
                    client,
                    corpus,
                    workers=1,
                    resume=False,
                    base_url="https://gerrit.synthetic.invalid",
                )

            self.assertTrue(rotated)
            self.assertTrue(replacement_lock_acquired)
            self.assertTrue(client.paths)
            self.assertEqual(replacement_before, file_snapshot(corpus))
            self.assertFalse((corpus / "context-manifest.json").exists())
            self.assertTrue((locked_original / "context-manifest.json").is_file())
            self.assertTrue(validate_context_export(locked_original)["valid"])
            self.assertEqual(
                len(load_context_requests(locked_original)),
                manifest["expected_requests"],
            )
            self.assertNotEqual(
                len(load_context_requests(corpus)),
                manifest["expected_requests"],
            )
            self.assertNotIn("/proc/", json.dumps(manifest, sort_keys=True))
            generated_paths = [locked_original / "context-manifest.json"] + [
                path
                for path in (locked_original / "context").rglob("*")
                if path.is_file()
            ]
            self.assertTrue(generated_paths)
            self.assertTrue(
                all(b"/proc/" not in path.read_bytes() for path in generated_paths)
            )
            for item in manifest["requests"]:
                for field in ("artifact", "failure_artifact"):
                    locator = Path(item[field])
                    self.assertFalse(locator.is_absolute())
                    self.assertNotIn("..", locator.parts)
                    self.assertEqual(item[field], locator.as_posix())

    def test_scope_must_be_the_exact_canonical_order_before_mutation(self) -> None:
        invalid_scopes = (
            ("hgcc",),
            ("hgcc-plugin",),
            ("hgcc-plugin", "hgcc"),
            ("hgcc", "hgcc-plugin", "hgcc"),
        )
        for projects in invalid_scopes:
            with self.subTest(projects=projects), tempfile.TemporaryDirectory() as tmp:
                corpus = Path(tmp)
                make_corpus(corpus)
                with self.assertRaisesRegex(
                    (ContextExportError, ValueError), "canonical|projects|duplicates"
                ):
                    export_contexts(
                        FakeGerritClient(response_map()),
                        corpus,
                        projects=projects,
                        workers=1,
                        resume=False,
                    )
                self.assertFalse((corpus / "context-manifest.json").exists())
                self.assertFalse((corpus / "context").exists())

    def test_cli_subset_scope_fails_without_creating_context(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            with (
                patch.dict(os.environ, {"GERRIT_COOKIE": "synthetic-cookie"}),
                patch(
                    "scripts.gerrit_review_context.GerritClient",
                    return_value=FakeGerritClient(response_map()),
                ),
                redirect_stderr(io.StringIO()),
            ):
                status = main(
                    [
                        "--corpus",
                        str(corpus),
                        "--project",
                        "hgcc",
                        "--workers",
                        "1",
                        "--no-resume",
                    ]
                )
            self.assertNotEqual(0, status)
            self.assertFalse((corpus / "context-manifest.json").exists())
            self.assertFalse((corpus / "context").exists())

    def test_origin_change_refetches_and_rebinds_every_success_artifact(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            first = self.export_fixture(
                corpus, base_url="https://old-gerrit.synthetic.invalid"
            )
            client = FakeGerritClient(response_map())

            second = export_contexts(
                client,
                corpus,
                workers=1,
                resume=True,
                base_url="https://new-gerrit.synthetic.invalid",
            )

            self.assertGreater(len(client.paths), 0)
            self.assertEqual(
                "https://new-gerrit.synthetic.invalid", second["base_url"]
            )
            for item in second["requests"]:
                if item["status"] in {"completed", "resumed"}:
                    artifact = json.loads(
                        (corpus / item["artifact"]).read_text(encoding="utf-8")
                    )
                    self.assertEqual(second["base_url"], artifact["gerrit_origin"])
            self.assertNotEqual(first["base_url"], second["base_url"])
            self.assertTrue(validate_context_export(corpus)["valid"])

    def test_origin_change_refetches_permanent_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            first = export_contexts(
                FakeGerritClient(permanent_response_map()),
                corpus,
                workers=1,
                resume=False,
                base_url="https://old-gerrit.synthetic.invalid",
            )
            old_evidence = corpus / first["permanent_failures"][0]["failure_artifact"]
            client = FakeGerritClient(permanent_response_map())

            second = export_contexts(
                client,
                corpus,
                workers=1,
                resume=True,
                base_url="https://new-gerrit.synthetic.invalid",
            )

            self.assertGreater(len(client.paths), 0)
            evidence = json.loads(old_evidence.read_text(encoding="utf-8"))
            self.assertEqual(second["base_url"], evidence["gerrit_origin"])
            self.assertTrue(validate_context_export(corpus)["valid"])

    def test_omitted_parent_on_merge_records_auto_merge_without_claiming_a_parent(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            comment = deepcopy(sample_comments()[0])
            comment["id"] = "auto-merge-root"
            comment["side"] = "PARENT"
            comment.pop("parent", None)
            comment["commit_id"] = "d" * 40
            replace_corpus_comments(corpus, [comment])
            request = collect_context_requests([comment], [])[0]
            commit = commit_payload(commit=synthetic_commit(101))
            commit["parents"] = [
                {"commit": "b" * 40, "subject": "Synthetic first parent"},
                {"commit": "c" * 40, "subject": "Synthetic second parent"},
            ]
            client = FakeGerritClient(
                {
                    request_endpoint(request): diff_payload(),
                    "/changes/101/revisions/3/commit": commit,
                }
            )

            manifest = export_contexts(
                client, corpus, workers=1, resume=False
            )

            self.assertEqual([], manifest["failed_requests"])
            artifact = read_artifact(corpus, manifest)
            self.assertEqual(
                {"kind": "auto_merge", "commit": "d" * 40},
                artifact["change_context"]["comparison_base"],
            )
            self.assertNotIn("parent", artifact["change_context"]["comparison_base"])
            self.assertTrue(validate_context_export(corpus)["valid"])

    def test_omitted_parent_merge_without_auto_merge_identity_fails_closed(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            comment = deepcopy(sample_comments()[0])
            comment["id"] = "unknown-auto-merge-root"
            comment["side"] = "PARENT"
            comment.pop("parent", None)
            comment.pop("commit_id", None)
            replace_corpus_comments(corpus, [comment])
            request = collect_context_requests([comment], [])[0]
            commit = commit_payload(commit=synthetic_commit(101))
            commit["parents"] = [
                {"commit": "b" * 40, "subject": "Synthetic first parent"},
                {"commit": "c" * 40, "subject": "Synthetic second parent"},
            ]
            client = FakeGerritClient(
                {
                    request_endpoint(request): diff_payload(),
                    "/changes/101/revisions/3/commit": commit,
                }
            )

            manifest = export_contexts(
                client, corpus, workers=1, resume=False
            )

            self.assertEqual(1, len(manifest["failed_requests"]))
            self.assertEqual(
                "response_validation", manifest["failed_requests"][0]["reason"]
            )
            self.assertFalse((corpus / manifest["requests"][0]["artifact"]).exists())


class FinalOwnershipAndWriteAheadHardeningTests(unittest.TestCase):
    def test_byte_identical_unmanifested_artifact_is_never_adopted_or_deleted(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            reference = root / "reference"
            make_corpus(reference)
            reference_manifest = export_contexts(
                FakeGerritClient(response_map()), reference, workers=1
            )
            reference_item = next(
                item
                for item in reference_manifest["requests"]
                if item["kind"] == "file_diff"
            )
            identical_bytes = (reference / reference_item["artifact"]).read_bytes()

            corpus = root / "fresh"
            make_corpus(corpus)
            unowned = corpus / reference_item["artifact"]
            unowned.parent.mkdir(parents=True, exist_ok=True)
            unowned.write_bytes(identical_bytes)

            with self.assertRaisesRegex(
                ContextExportError, "generated context inventory is unsafe"
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=False,
                )
            first = json.loads(
                (corpus / "context-manifest.json").read_text(encoding="utf-8")
            )

            self.assertTrue(first["failed_requests"])
            self.assertEqual(identical_bytes, unowned.read_bytes())
            owned_paths = {entry["path"] for entry in first["ownership"]}
            self.assertNotIn(reference_item["artifact"], owned_paths)
            self.assertFalse(validate_context_export(corpus)["valid"])

            remaining = [
                item
                for item in sample_comments()
                if item.get("change_number") != 101
            ]
            replace_corpus_comments(corpus, remaining)
            with self.assertRaisesRegex(
                ContextExportError, "generated context inventory is unsafe"
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=True,
                )

            self.assertEqual(identical_bytes, unowned.read_bytes())

    def test_identical_target_created_after_intent_is_not_adopted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            real_publish = _publish_generated_from_proof
            injected_path: Path | None = None

            def inject_identical_target(
                corpus_root: Path,
                target: dict[str, str],
                proof: dict[str, str],
            ) -> None:
                nonlocal injected_path
                injected_path = corpus / target["path"]
                (corpus_root / target["path"]).write_bytes(
                    (corpus_root / proof["path"]).read_bytes()
                )
                real_publish(corpus_root, target, proof)

            with (
                patch(
                    "scripts.gerrit_review_context._publish_generated_from_proof",
                    side_effect=inject_identical_target,
                ),
                self.assertRaisesRegex(
                    ContextExportError, "pending|unowned|publication|transition"
                ),
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=False,
                )

            self.assertIsNotNone(injected_path)
            assert injected_path is not None
            pending = json.loads(
                (corpus / "context-manifest.json").read_text(encoding="utf-8")
            )
            self.assertNotIn(
                injected_path.relative_to(corpus).as_posix(),
                {entry["path"] for entry in pending["ownership"]},
            )
            self.assertTrue(injected_path.exists())
            self.assertFalse(validate_context_export(corpus)["valid"])

    def test_crash_after_intent_does_not_adopt_identical_external_target(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            real_write = _atomic_write_publication_proof
            injected_path: Path | None = None

            def crash_before_target_publication(
                corpus_root: Path,
                path: Path,
                value: object,
            ) -> tuple[int, int]:
                nonlocal injected_path
                manifest_path = corpus_root / "context-manifest.json"
                if path.is_relative_to(corpus_root / "context"):
                    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                    transition = manifest.get("pending_transition")
                    if isinstance(transition, dict) and injected_path is None:
                        target = transition.get("target")
                        assert isinstance(target, dict)
                        injected_path = corpus / target["path"]
                        write_canonical_json(corpus_root / target["path"], value)
                        raise KeyboardInterrupt
                return real_write(
                    corpus_root,
                    path,
                    value,
                )

            with (
                patch(
                    "scripts.gerrit_review_context._atomic_write_publication_proof",
                    side_effect=crash_before_target_publication,
                ),
                self.assertRaises(KeyboardInterrupt),
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=False,
                )

            self.assertIsNotNone(injected_path)
            assert injected_path is not None
            external_bytes = injected_path.read_bytes()
            client = FakeGerritClient(response_map())
            with self.assertRaisesRegex(
                ContextExportError, "pending|unowned|publication|transition"
            ):
                export_contexts(client, corpus, workers=1, resume=True)

            self.assertEqual([], client.paths)
            self.assertEqual(external_bytes, injected_path.read_bytes())
            pending = json.loads(
                (corpus / "context-manifest.json").read_text(encoding="utf-8")
            )
            self.assertIsNotNone(pending["pending_transition"])
            self.assertNotIn(
                injected_path.relative_to(corpus).as_posix(),
                {entry["path"] for entry in pending["ownership"]},
            )

    def test_crash_after_intent_does_not_adopt_identical_external_proof(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            real_write = _atomic_write_publication_proof
            injected_proof: Path | None = None
            target_path: Path | None = None

            def crash_before_proof_publication(
                corpus_root: Path,
                path: Path,
                value: object,
            ) -> tuple[int, int]:
                nonlocal injected_proof, target_path
                if path.is_relative_to(corpus_root / "context"):
                    manifest = json.loads(
                        (corpus_root / "context-manifest.json").read_text(
                            encoding="utf-8"
                        )
                    )
                    transition = manifest.get("pending_transition")
                    if isinstance(transition, dict) and injected_proof is None:
                        injected_proof = corpus / path.relative_to(corpus_root)
                        target_path = corpus / transition["target"]["path"]
                        write_canonical_json(path, value)
                        raise KeyboardInterrupt
                return real_write(
                    corpus_root,
                    path,
                    value,
                )

            with (
                patch(
                    "scripts.gerrit_review_context._atomic_write_publication_proof",
                    side_effect=crash_before_proof_publication,
                ),
                self.assertRaises(KeyboardInterrupt),
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=False,
                )

            self.assertIsNotNone(injected_proof)
            self.assertIsNotNone(target_path)
            assert injected_proof is not None and target_path is not None
            external_bytes = injected_proof.read_bytes()
            client = FakeGerritClient(response_map())
            with self.assertRaisesRegex(
                ContextExportError, "proof|pending|unowned|transition"
            ):
                export_contexts(client, corpus, workers=1, resume=True)

            self.assertEqual([], client.paths)
            self.assertEqual(external_bytes, injected_proof.read_bytes())
            self.assertFalse(target_path.exists())

    def test_final_manifest_does_not_authorize_a_later_external_proof_link(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            manifest = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            target = manifest["ownership"][0]
            proof = _publication_proof_entry(target)
            target_path = corpus / target["path"]
            proof_path = corpus / proof["path"]
            os.link(target_path, proof_path)
            external_inode = proof_path.stat().st_ino
            client = FakeGerritClient(response_map())

            with self.assertRaisesRegex(
                ContextExportError, "proof|orphan|temporary|transaction"
            ):
                export_contexts(client, corpus, workers=1, resume=True)

            self.assertEqual([], client.paths)
            self.assertTrue(proof_path.exists())
            self.assertEqual(external_inode, proof_path.stat().st_ino)

    def test_transient_origin_migration_failure_retains_ownership_for_retry(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            first = export_contexts(
                FakeGerritClient(response_map()),
                corpus,
                workers=1,
                base_url="https://old-gerrit.synthetic.invalid",
            )
            item = next(
                value for value in first["requests"] if value["kind"] == "file_diff"
            )
            path = corpus / item["artifact"]
            old_bytes = path.read_bytes()
            old_digest = hashlib.sha256(old_bytes).hexdigest()
            failing = response_map()
            diff_endpoint = next(value for value in failing if "/diff?" in value)
            failing[diff_endpoint] = GerritHTTPError(
                "synthetic transient migration failure",
                endpoint=diff_endpoint,
                http_status=503,
                attempts=4,
                reason="http_error",
            )

            failed = export_contexts(
                FakeGerritClient(failing),
                corpus,
                workers=1,
                resume=True,
                base_url="https://new-gerrit.synthetic.invalid",
            )

            failed_item = next(
                value
                for value in failed["requests"]
                if value["artifact"] == item["artifact"]
            )
            self.assertEqual("failed", failed_item["status"])
            self.assertEqual(old_bytes, path.read_bytes())
            self.assertIn(
                {"path": item["artifact"], "digest": old_digest},
                failed["ownership"],
            )
            self.assertFalse(validate_context_export(corpus)["valid"])

            recovered = export_contexts(
                FakeGerritClient(response_map()),
                corpus,
                workers=1,
                resume=True,
                base_url="https://new-gerrit.synthetic.invalid",
            )

            self.assertEqual([], recovered["failed_requests"])
            artifact = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(
                "https://new-gerrit.synthetic.invalid", artifact["gerrit_origin"]
            )
            self.assertTrue(validate_context_export(corpus)["valid"])

    def test_no_resume_refetches_but_still_cleans_disappeared_owned_paths(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            first = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            disappeared = next(
                item for item in first["requests"] if item["kind"] == "patchset"
            )
            disappeared_path = corpus / disappeared["artifact"]
            self.assertTrue(disappeared_path.exists())
            remaining = [
                item
                for item in sample_comments()
                if item.get("change_number") != 103
            ]
            replace_corpus_comments(corpus, remaining)
            client = FakeGerritClient(response_map())

            second = export_contexts(
                client, corpus, workers=1, resume=False
            )

            self.assertGreater(len(client.paths), 0)
            self.assertFalse(disappeared_path.exists())
            self.assertNotIn(
                disappeared["artifact"],
                {entry["path"] for entry in second["ownership"]},
            )
            self.assertTrue(validate_context_export(corpus)["valid"])

    def test_every_initial_artifact_mutation_has_a_published_write_ahead_intent(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            real_write = _atomic_write_publication_proof
            real_publish = _publish_generated_from_proof
            observations: list[bool] = []

            def observe_write_ahead(
                corpus_root: Path,
                path: Path,
                value: object,
            ) -> tuple[int, int]:
                if path.is_relative_to(corpus_root / "context"):
                    manifest_path = corpus_root / "context-manifest.json"
                    if manifest_path.exists():
                        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                        transition = manifest.get("pending_transition")
                        observations.append(
                            isinstance(transition, dict)
                            and transition.get("proof", {}).get("path")
                            == path.relative_to(corpus_root).as_posix()
                            and isinstance(manifest.get("ownership"), list)
                        )
                    else:
                        observations.append(False)
                return real_write(
                    corpus_root,
                    path,
                    value,
                )

            def observe_target_publication(
                corpus_root: Path,
                target: dict[str, str],
                proof: dict[str, str],
            ) -> None:
                manifest = json.loads(
                    (corpus_root / "context-manifest.json").read_text(
                        encoding="utf-8"
                    )
                )
                transition = manifest.get("pending_transition")
                observations.append(
                    isinstance(transition, dict)
                    and transition.get("target") == target
                    and transition.get("proof") == proof
                    and isinstance(manifest.get("ownership"), list)
                )
                real_publish(corpus_root, target, proof)

            with (
                patch(
                    "scripts.gerrit_review_context._atomic_write_publication_proof",
                    side_effect=observe_write_ahead,
                ),
                patch(
                    "scripts.gerrit_review_context._publish_generated_from_proof",
                    side_effect=observe_target_publication,
                ),
            ):
                manifest = export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=False,
                )

            self.assertTrue(observations)
            self.assertTrue(all(observations))
            self.assertIsNone(manifest["pending_transition"])
            self.assertEqual(
                {"path", "digest"},
                set(manifest["ownership"][0]),
            )


class PublicationBoundaryRegressionTests(unittest.TestCase):
    @staticmethod
    def swapping_stat(
        target: Path, replacement: Path
    ) -> tuple[Any, Any]:
        real_stat = os.stat
        injected = False

        def inject_after_stat(
            path: Any, *args: Any, dir_fd: int | None = None, **kwargs: Any
        ) -> os.stat_result:
            nonlocal injected
            result = real_stat(path, *args, dir_fd=dir_fd, **kwargs)
            if not injected and dir_fd is not None and path == target.name:
                injected = True
                os.replace(
                    replacement.name,
                    target.name,
                    src_dir_fd=dir_fd,
                    dst_dir_fd=dir_fd,
                )
            return result

        return lambda: injected, inject_after_stat

    def test_replace_preserves_inode_swapped_after_final_stat_without_rollback(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            path = corpus / "context-manifest.json"
            replacement = corpus / "external.json"
            write_canonical_json(path, {"old": "owned"})
            write_canonical_json(replacement, {"external": "unowned"})
            old_digest = hashlib.sha256(path.read_bytes()).hexdigest()
            external_bytes = replacement.read_bytes()
            external_stat = replacement.stat()
            external_identity = (external_stat.st_dev, external_stat.st_ino)
            staged_bytes = (
                json.dumps(
                    {"new": "exporter"},
                    ensure_ascii=False,
                    indent=2,
                    sort_keys=True,
                )
                + "\n"
            ).encode("utf-8")
            was_injected, inject_after_stat = self.swapping_stat(path, replacement)

            with (
                patch(
                    "scripts.gerrit_review_context.os.stat",
                    side_effect=inject_after_stat,
                ),
                self.assertRaises(OSError),
            ):
                _atomic_write_generated_json(
                    corpus,
                    path,
                    {"new": "exporter"},
                    authorized_existing=True,
                    expected_existing_digest=old_digest,
                    allow_identical_unowned=False,
                )

            self.assertTrue(was_injected())
            self.assertFalse(path.exists())
            self.assertFalse(replacement.exists())
            stages = [
                item
                for item in corpus.iterdir()
                if item.name.startswith(".context-manifest.")
                and item.name.endswith(".stage")
            ]
            self.assertEqual(1, len(stages))
            self.assertEqual(staged_bytes, stages[0].read_bytes())
            quarantines = [
                item
                for item in corpus.iterdir()
                if item.name.startswith(".context-manifest.")
                and item.name.endswith(".stage.remove")
            ]
            self.assertEqual(1, len(quarantines))
            self.assertEqual(external_bytes, quarantines[0].read_bytes())
            final_external = quarantines[0].stat()
            self.assertEqual(
                external_identity,
                (final_external.st_dev, final_external.st_ino),
            )

    def test_absent_publication_never_clobbers_a_late_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            path = corpus / "context-manifest.json"
            external_bytes = b'{"external":"unowned"}\n'
            real_stat = os.stat
            injected = False

            def create_after_absence(
                stat_path: Any,
                *args: Any,
                dir_fd: int | None = None,
                **kwargs: Any,
            ) -> os.stat_result:
                nonlocal injected
                if not injected and dir_fd is not None and stat_path == path.name:
                    injected = True
                    external_fd = os.open(
                        path.name,
                        os.O_WRONLY | os.O_CREAT | os.O_EXCL,
                        0o600,
                        dir_fd=dir_fd,
                    )
                    try:
                        os.write(external_fd, external_bytes)
                        os.fsync(external_fd)
                    finally:
                        os.close(external_fd)
                    raise FileNotFoundError
                return real_stat(stat_path, *args, dir_fd=dir_fd, **kwargs)

            with (
                patch(
                    "scripts.gerrit_review_context.os.stat",
                    side_effect=create_after_absence,
                ),
                self.assertRaises(OSError),
            ):
                _atomic_write_generated_json(
                    corpus,
                    path,
                    {"new": "exporter"},
                    authorized_existing=False,
                    expected_existing_digest=None,
                    allow_identical_unowned=False,
                )

            self.assertTrue(injected)
            self.assertEqual(external_bytes, path.read_bytes())

    def test_delete_preserves_path_swapped_after_final_stat(self) -> None:
        from scripts.gerrit_review_context import _remove_owned_generated_file

        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            path = corpus / "context" / "owned.json"
            replacement = path.with_name("external.json")
            write_canonical_json(path, {"old": "owned"})
            write_canonical_json(replacement, {"external": "unowned"})
            old_digest = hashlib.sha256(path.read_bytes()).hexdigest()
            external_bytes = replacement.read_bytes()
            was_injected, inject_after_stat = self.swapping_stat(path, replacement)

            with patch(
                "scripts.gerrit_review_context.os.stat",
                side_effect=inject_after_stat,
            ):
                removed = _remove_owned_generated_file(corpus, path, old_digest)

            self.assertFalse(removed)
            self.assertTrue(was_injected())
            self.assertEqual(external_bytes, path.read_bytes())

    def test_delete_does_not_rollback_replaced_quarantine_inode(self) -> None:
        from scripts.gerrit_review_context import (
            _remove_owned_generated_file,
            _rename_generated_noreplace,
        )

        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            path = corpus / "context" / "owned.json"
            quarantine = path.with_name("!!remove-owned.tmp")
            external = path.with_name("external-quarantine-replacement")
            write_canonical_json(path, {"old": "owned"})
            expected_digest = hashlib.sha256(path.read_bytes()).hexdigest()
            expected_stat = path.stat()
            expected_identity = (expected_stat.st_dev, expected_stat.st_ino)
            external_bytes = b'{"external":"preserve at quarantine"}\n'
            real_rename = _rename_generated_noreplace
            external_identity: tuple[int, int] | None = None
            injected = False

            def replace_quarantine_after_rename(
                directory_fd: int,
                old_name: str,
                new_name: str,
            ) -> None:
                nonlocal external_identity, injected
                real_rename(directory_fd, old_name, new_name)
                if (
                    old_name == path.name
                    and new_name == quarantine.name
                    and not injected
                ):
                    external.write_bytes(external_bytes)
                    os.replace(external, quarantine)
                    external_stat = quarantine.stat()
                    external_identity = (
                        external_stat.st_dev,
                        external_stat.st_ino,
                    )
                    injected = True

            with patch(
                "scripts.gerrit_review_context._rename_generated_noreplace",
                side_effect=replace_quarantine_after_rename,
            ):
                removed = _remove_owned_generated_file(
                    corpus,
                    path,
                    expected_digest,
                    expected_identity=expected_identity,
                    quarantine_path=quarantine,
                )

            self.assertFalse(removed)
            self.assertTrue(injected)
            self.assertIsNotNone(external_identity)
            assert external_identity is not None
            self.assertFalse(path.exists())
            self.assertTrue(quarantine.exists())
            self.assertEqual(external_bytes, quarantine.read_bytes())
            final_quarantine = quarantine.stat()
            self.assertEqual(
                external_identity,
                (final_quarantine.st_dev, final_quarantine.st_ino),
            )

    def test_delete_rollback_never_installs_quarantine_replaced_at_restore_boundary(
        self,
    ) -> None:
        from scripts.gerrit_review_context import (
            _link_fd_noreplace,
            _remove_owned_generated_file,
            _renameat2,
        )

        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            path = corpus / "context" / "owned.json"
            quarantine = path.with_name("!!remove-owned-final-window.tmp")
            external = path.with_name("external-final-window-replacement")
            mismatch = path.with_name("mismatch-stat-source")
            write_canonical_json(path, {"old": "owned"})
            write_canonical_json(mismatch, {"mismatch": True})
            prior_stat = path.stat()
            prior_identity = (prior_stat.st_dev, prior_stat.st_ino)
            expected_digest = hashlib.sha256(path.read_bytes()).hexdigest()
            external_bytes = b'{"external":"never install live"}\n'
            real_link = _link_fd_noreplace
            real_renameat2 = _renameat2
            real_stat = os.stat
            moved_to_quarantine = False
            forced_rollback = False
            injected = False
            external_identity: tuple[int, int] | None = None

            def force_one_post_move_mismatch(
                stat_path: Any,
                *args: Any,
                dir_fd: int | None = None,
                **kwargs: Any,
            ) -> os.stat_result:
                nonlocal forced_rollback
                if (
                    moved_to_quarantine
                    and not forced_rollback
                    and dir_fd is not None
                    and stat_path == quarantine.name
                ):
                    forced_rollback = True
                    return mismatch.stat()
                return real_stat(stat_path, *args, dir_fd=dir_fd, **kwargs)

            def observe_quarantine_move(
                old_directory_fd: int,
                old_name: str,
                new_directory_fd: int,
                new_name: str,
                flags: int,
            ) -> None:
                nonlocal external_identity, injected, moved_to_quarantine
                if (
                    flags == 1
                    and old_name == path.name
                    and new_name == quarantine.name
                ):
                    real_renameat2(
                        old_directory_fd,
                        old_name,
                        new_directory_fd,
                        new_name,
                        flags,
                    )
                    moved_to_quarantine = True
                    return
                real_renameat2(
                    old_directory_fd,
                    old_name,
                    new_directory_fd,
                    new_name,
                    flags,
                )

            def replace_at_restore_link(
                file_fd: int,
                directory_fd: int,
                name: str,
            ) -> None:
                nonlocal external_identity, injected
                if name == path.name and moved_to_quarantine and forced_rollback:
                    external.write_bytes(external_bytes)
                    os.replace(external, quarantine)
                    external_stat = quarantine.stat()
                    external_identity = (
                        external_stat.st_dev,
                        external_stat.st_ino,
                    )
                    injected = True
                real_link(file_fd, directory_fd, name)

            with (
                patch(
                    "scripts.gerrit_review_context.os.stat",
                    side_effect=force_one_post_move_mismatch,
                ),
                patch(
                    "scripts.gerrit_review_context._renameat2",
                    side_effect=observe_quarantine_move,
                ),
                patch(
                    "scripts.gerrit_review_context._link_fd_noreplace",
                    side_effect=replace_at_restore_link,
                ),
            ):
                removed = _remove_owned_generated_file(
                    corpus,
                    path,
                    expected_digest,
                    expected_identity=prior_identity,
                    quarantine_path=quarantine,
                )

            self.assertFalse(removed)
            self.assertTrue(moved_to_quarantine)
            self.assertTrue(forced_rollback)
            self.assertTrue(injected)
            self.assertIsNotNone(external_identity)
            assert external_identity is not None
            if path.exists():
                final_target = path.stat()
                self.assertEqual(prior_identity, (final_target.st_dev, final_target.st_ino))
                self.assertNotEqual(external_bytes, path.read_bytes())
            self.assertTrue(quarantine.exists())
            final_quarantine = quarantine.stat()
            self.assertEqual(
                external_identity,
                (final_quarantine.st_dev, final_quarantine.st_ino),
            )
            self.assertEqual(external_bytes, quarantine.read_bytes())



class SchemaCrashAndDeterminismRegressionTests(unittest.TestCase):
    def test_final_manifest_ownership_transition_and_source_schemas_are_exact(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            manifest = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )

            self.assertEqual(
                {
                    "schema_version",
                    "base_url",
                    "projects",
                    "diff_context",
                    "started_at",
                    "completed_at",
                    "expected_requests",
                    "completed_requests",
                    "resumed_requests",
                    "permanent_requests",
                    "failed_requests",
                    "permanent_failures",
                    "requests",
                    "source_snapshot",
                    "ownership",
                    "pending_transition",
                },
                set(manifest),
            )
            self.assertIsNone(manifest["pending_transition"])
            self.assertEqual(
                len(manifest["ownership"]),
                len(manifest["requests"]),
            )
            self.assertTrue(
                all(
                    set(item) == {"path", "digest"}
                    for item in manifest["ownership"]
                )
            )

    def test_cli_rejects_nonfinite_in_memory_payloads_before_persistence(
        self,
    ) -> None:
        def reject_constant(constant: str) -> None:
            raise AssertionError(f"persisted non-standard JSON constant: {constant}")

        for label, value in (
            ("nan", float("nan")),
            ("positive-infinity", float("inf")),
            ("negative-infinity", float("-inf")),
        ):
            with self.subTest(value=label), tempfile.TemporaryDirectory() as tmp:
                corpus = Path(tmp)
                make_corpus(corpus)
                responses = response_map()
                diff_path = next(path for path in responses if "/diff?" in path)
                diff = deepcopy(responses[diff_path])
                diff["synthetic_nonfinite"] = value
                responses[diff_path] = diff
                output = io.StringIO()
                error = io.StringIO()

                with (
                    patch.dict(
                        os.environ, {"GERRIT_COOKIE": "synthetic-cookie"}
                    ),
                    patch(
                        "scripts.gerrit_review_context.GerritClient",
                        return_value=FakeGerritClient(responses),
                    ),
                    redirect_stdout(output),
                    redirect_stderr(error),
                ):
                    status = main(
                        [
                            "--corpus",
                            str(corpus),
                            "--workers",
                            "1",
                            "--no-resume",
                        ]
                    )

                self.assertNotEqual(0, status)
                self.assertNotIn("Traceback", error.getvalue())
                manifest_path = corpus / "context-manifest.json"
                manifest = json.loads(
                    manifest_path.read_text(encoding="utf-8"),
                    parse_constant=reject_constant,
                )
                failed_item = next(
                    item
                    for item in manifest["requests"]
                    if item["kind"] == "file_diff"
                )
                self.assertEqual("failed", failed_item["status"])
                self.assertFalse((corpus / failed_item["artifact"]).exists())
                for path in (corpus / "context").rglob("*.json"):
                    json.loads(
                        path.read_text(encoding="utf-8"),
                        parse_constant=reject_constant,
                    )

    def test_validator_rejects_digest_consistent_nonstandard_artifact_json(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            manifest = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            item = next(
                value for value in manifest["requests"] if value["kind"] == "file_diff"
            )
            artifact_path = corpus / item["artifact"]
            artifact = json.loads(artifact_path.read_text(encoding="utf-8"))
            artifact["payload"]["synthetic_nonstandard"] = float("nan")
            artifact_path.write_text(
                json.dumps(
                    artifact,
                    ensure_ascii=False,
                    indent=2,
                    sort_keys=True,
                    allow_nan=True,
                )
                + "\n",
                encoding="utf-8",
            )
            digest = hashlib.sha256(artifact_path.read_bytes()).hexdigest()
            item["artifact_digest"] = digest
            ownership = next(
                entry
                for entry in manifest["ownership"]
                if entry["path"] == item["artifact"]
            )
            ownership["digest"] = digest
            write_canonical_json(corpus / "context-manifest.json", manifest)

            report = validate_context_export(corpus)

            self.assertFalse(report["valid"])
            self.assertIn(
                "malformed_artifact",
                {error["code"] for error in report["errors"]},
            )

    def test_validator_rejects_digest_consistent_overflowing_json_number(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            manifest = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            item = next(
                value for value in manifest["requests"] if value["kind"] == "file_diff"
            )
            artifact_path = corpus / item["artifact"]
            artifact = json.loads(artifact_path.read_text(encoding="utf-8"))
            marker = "synthetic-overflowing-number-marker"
            artifact["payload"]["synthetic_overflow"] = marker
            artifact_bytes = (
                json.dumps(
                    artifact,
                    allow_nan=False,
                    ensure_ascii=False,
                    indent=2,
                    sort_keys=True,
                )
                + "\n"
            ).encode("utf-8").replace(f'"{marker}"'.encode("utf-8"), b"1e999")
            artifact_path.write_bytes(artifact_bytes)
            digest = hashlib.sha256(artifact_bytes).hexdigest()
            item["artifact_digest"] = digest
            ownership = next(
                entry
                for entry in manifest["ownership"]
                if entry["path"] == item["artifact"]
            )
            ownership["digest"] = digest
            write_canonical_json(corpus / "context-manifest.json", manifest)

            report = validate_context_export(corpus)

            self.assertFalse(report["valid"])
            self.assertIn(
                "malformed_artifact",
                {error["code"] for error in report["errors"]},
            )

    def test_success_leaves_no_reserved_transaction_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)

            manifest = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )

            expected_context_files = {
                corpus / entry["path"] for entry in manifest["ownership"]
            }
            actual_context_files = {
                path
                for path in (corpus / "context").rglob("*")
                if path.is_file()
            }
            self.assertEqual(expected_context_files, actual_context_files)
            self.assertFalse(
                any(
                    path.name.startswith((".context-", "!!proof-"))
                    or path.name.endswith((".tmp", ".stage", ".remove"))
                    for path in corpus.rglob("*")
                )
            )

    def test_pending_removal_identity_must_exactly_match_prior(self) -> None:
        from scripts.gerrit_review_context import _remove_owned_generated_file

        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            initial = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            disappeared_path = corpus / next(
                item["artifact"]
                for item in initial["requests"]
                if item["kind"] == "patchset"
            )
            disappeared_relative = disappeared_path.relative_to(corpus).as_posix()
            remaining = [
                item
                for item in sample_comments()
                if item.get("change_number") != 103
            ]
            replace_corpus_comments(corpus, remaining)

            def interrupt_stale_removal(
                corpus_root: Path,
                path: Path,
                expected_digest: str | None,
                **kwargs: Any,
            ) -> bool:
                if path.relative_to(corpus_root).as_posix() == disappeared_relative:
                    raise KeyboardInterrupt
                return _remove_owned_generated_file(
                    corpus_root, path, expected_digest, **kwargs
                )

            with (
                patch(
                    "scripts.gerrit_review_context._remove_owned_generated_file",
                    side_effect=interrupt_stale_removal,
                ),
                self.assertRaises(KeyboardInterrupt),
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=True,
                )

            manifest_path = corpus / "context-manifest.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            transition = manifest["pending_transition"]
            self.assertIsNone(transition["target"])
            transition["removals"][0]["identity"][1] += 1
            body = {
                field: transition[field]
                for field in ("prior", "target", "removals", "proof")
            }
            transition["id"] = hashlib.sha256(
                json.dumps(
                    body,
                    ensure_ascii=False,
                    sort_keys=True,
                    separators=(",", ":"),
                ).encode("utf-8")
            ).hexdigest()
            write_canonical_json(manifest_path, manifest)
            manifest_bytes = manifest_path.read_bytes()
            client = FakeGerritClient(response_map())

            with self.assertRaisesRegex(
                ContextExportError, "transition|manifest|removal"
            ):
                export_contexts(client, corpus, workers=1, resume=True)

            self.assertEqual([], client.paths)
            self.assertEqual(manifest_bytes, manifest_path.read_bytes())
            report = validate_context_export(corpus)
            self.assertFalse(report["valid"])
            self.assertIn(
                "invalid_manifest", {error["code"] for error in report["errors"]}
            )

    def test_pending_removal_rejects_a_symlinked_intermediate_ancestor(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _remove_owned_generated_file

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            make_corpus(corpus)
            initial = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            disappeared = next(
                item for item in initial["requests"] if item["kind"] == "patchset"
            )
            disappeared_relative = disappeared["artifact"]
            disappeared_path = corpus / disappeared_relative
            original_bytes = disappeared_path.read_bytes()
            replace_corpus_comments(
                corpus,
                [
                    item
                    for item in sample_comments()
                    if item.get("change_number") != 103
                ],
            )

            def interrupt_removal(
                corpus_root: Path,
                path: Path,
                expected_digest: str | None,
                **kwargs: Any,
            ) -> bool:
                if path.relative_to(corpus_root).as_posix() == disappeared_relative:
                    raise KeyboardInterrupt
                return _remove_owned_generated_file(
                    corpus_root, path, expected_digest, **kwargs
                )

            with (
                patch(
                    "scripts.gerrit_review_context._remove_owned_generated_file",
                    side_effect=interrupt_removal,
                ),
                self.assertRaises(KeyboardInterrupt),
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=True,
                )

            manifest_path = corpus / "context-manifest.json"
            manifest_before = manifest_path.read_bytes()
            manifest_stat = manifest_path.stat()
            manifest_identity = (manifest_stat.st_dev, manifest_stat.st_ino)
            pending = json.loads(manifest_before.decode("utf-8"))
            self.assertIsNone(pending["pending_transition"]["target"])
            self.assertEqual(
                disappeared_relative,
                pending["pending_transition"]["removals"][0]["path"],
            )

            intermediate = disappeared_path.parent
            detached = root / "detached-owned-parent"
            intermediate.rename(detached)
            detached_target = detached / disappeared_path.name
            external = root / "external-parent"
            external.mkdir()
            external_target = external / disappeared_path.name
            external_bytes = b'{"external":"must not be adopted or removed"}\n'
            external_target.write_bytes(external_bytes)
            intermediate.symlink_to(external, target_is_directory=True)
            client = FakeGerritClient(response_map())

            with self.assertRaisesRegex(
                ContextExportError, "unsafe|pending|transition|removal"
            ):
                export_contexts(client, corpus, workers=1, resume=True)

            self.assertEqual([], client.paths)
            self.assertEqual(manifest_before, manifest_path.read_bytes())
            final_manifest_stat = manifest_path.stat()
            self.assertEqual(
                manifest_identity,
                (final_manifest_stat.st_dev, final_manifest_stat.st_ino),
            )
            self.assertTrue(intermediate.is_symlink())
            self.assertEqual(original_bytes, detached_target.read_bytes())
            self.assertEqual(external_bytes, external_target.read_bytes())

    def test_recovery_classifies_every_removal_before_publishing_target(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1, resume=False
            )
            real_publish = _publish_generated_from_proof

            def interrupt_transition_with_removal(
                corpus_root: Path,
                target: dict[str, str],
                proof: dict[str, Any],
            ) -> None:
                manifest = json.loads(
                    (corpus_root / "context-manifest.json").read_text(
                        encoding="utf-8"
                    )
                )
                transition = manifest.get("pending_transition")
                if isinstance(transition, dict) and transition["removals"]:
                    raise KeyboardInterrupt
                real_publish(corpus_root, target, proof)

            with (
                patch(
                    "scripts.gerrit_review_context._publish_generated_from_proof",
                    side_effect=interrupt_transition_with_removal,
                ),
                self.assertRaises(KeyboardInterrupt),
            ):
                export_contexts(
                    FakeGerritClient(permanent_response_map()),
                    corpus,
                    workers=1,
                    resume=False,
                )

            manifest_path = corpus / "context-manifest.json"
            pending = json.loads(manifest_path.read_text(encoding="utf-8"))
            transition = pending["pending_transition"]
            self.assertIsNotNone(transition)
            self.assertTrue(transition["removals"])
            target_path = corpus / transition["target"]["path"]
            proof_path = corpus / transition["proof"]["path"]
            removal_path = corpus / transition["removals"][0]["path"]
            tampered_bytes = b'{"external":"tampered while exporter was down"}\n'
            removal_path.write_bytes(tampered_bytes)

            def optional_bytes(path: Path) -> bytes | None:
                return path.read_bytes() if path.exists() else None

            before = {
                "target": optional_bytes(target_path),
                "proof": optional_bytes(proof_path),
                "manifest": manifest_path.read_bytes(),
            }
            client = FakeGerritClient(permanent_response_map())

            with self.assertRaisesRegex(
                ContextExportError, "pending|removal|transition"
            ):
                export_contexts(client, corpus, workers=1, resume=True)

            self.assertEqual([], client.paths)
            self.assertEqual(before["target"], optional_bytes(target_path))
            self.assertEqual(before["proof"], optional_bytes(proof_path))
            self.assertEqual(before["manifest"], manifest_path.read_bytes())
            self.assertEqual(tampered_bytes, removal_path.read_bytes())


    def test_pending_staging_schema_binds_one_exact_inode(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)

            def interrupt_before_target(
                _corpus: Path,
                _target: dict[str, str],
                _proof: dict[str, Any],
            ) -> None:
                raise KeyboardInterrupt

            with (
                patch(
                    "scripts.gerrit_review_context._publish_generated_from_proof",
                    side_effect=interrupt_before_target,
                ),
                self.assertRaises(KeyboardInterrupt),
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=False,
                )

            manifest = json.loads(
                (corpus / "context-manifest.json").read_text(encoding="utf-8")
            )
            transition = manifest["pending_transition"]
            self.assertEqual(
                {"id", "prior", "target", "removals", "proof"},
                set(transition),
            )
            self.assertEqual(
                {
                    "path",
                    "digest",
                    "identity",
                    "prior_digest",
                    "prior_identity",
                },
                set(transition["proof"]),
            )
            self.assertRegex(
                Path(transition["proof"]["path"]).name,
                r"^!!proof-[0-9a-f]{64}\.json$",
            )
            self.assertEqual(
                transition["target"]["digest"],
                transition["proof"]["digest"],
            )
            self.assertEqual(2, len(transition["proof"]["identity"]))
            self.assertIsNone(transition["proof"]["prior_digest"])
            self.assertIsNone(transition["proof"]["prior_identity"])
            self.assertFalse(validate_context_export(corpus)["valid"])

            recovered = export_contexts(
                FakeGerritClient(response_map()),
                corpus,
                workers=1,
                resume=True,
            )
            self.assertIsNone(recovered["pending_transition"])
            self.assertEqual(
                [], list((corpus / "context").rglob("!!proof-*.json"))
            )
            self.assertTrue(validate_context_export(corpus)["valid"])


    def test_live_failure_after_publication_is_not_reclassified_as_success(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            real_publish = _publish_generated_from_proof
            failed_once = False

            def fail_after_publication(
                corpus_root: Path,
                target: dict[str, str],
                proof: dict[str, Any],
            ) -> None:
                nonlocal failed_once
                real_publish(corpus_root, target, proof)
                if not failed_once:
                    failed_once = True
                    raise OSError("synthetic post-publication failure")

            with patch(
                "scripts.gerrit_review_context._publish_generated_from_proof",
                side_effect=fail_after_publication,
            ):
                manifest = export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=False,
                )

            self.assertTrue(failed_once)
            self.assertEqual(1, len(manifest["failed_requests"]))
            failed = manifest["failed_requests"][0]
            self.assertEqual("failed", next(
                item["status"]
                for item in manifest["requests"]
                if item["artifact_key"] == failed["artifact_key"]
            ))
            self.assertIn(
                failed["artifact"],
                {entry["path"] for entry in manifest["ownership"]},
            )
            self.assertFalse(validate_context_export(corpus)["valid"])


    def test_orphan_reserved_publication_proof_blocks_before_fetch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            orphan = corpus / "context" / "hgcc" / (
                "!!proof-" + "0" * 64 + ".json"
            )
            write_canonical_json(orphan, {"unowned": True})
            orphan_bytes = orphan.read_bytes()
            client = FakeGerritClient(response_map())

            with self.assertRaisesRegex(
                ContextExportError, "orphan|proof|temporary|transaction"
            ):
                export_contexts(client, corpus, workers=1, resume=False)

            self.assertEqual([], client.paths)
            self.assertEqual(orphan_bytes, orphan.read_bytes())
            report = validate_context_export(corpus)
            self.assertFalse(report["valid"])
            self.assertIn(
                "unexpected_temporary",
                {error["code"] for error in report["errors"]},
            )

    def test_crash_after_exchange_recovers_manifest_bound_staging(self) -> None:
        from scripts.gerrit_review_context import _remove_owned_generated_file

        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            export_contexts(
                FakeGerritClient(response_map()),
                corpus,
                workers=1,
                base_url="https://old-gerrit.synthetic.invalid",
            )
            real_remove = _remove_owned_generated_file
            interrupted = False

            def interrupt_before_cleanup(
                corpus_root: Path,
                path: Path,
                expected_digest: str | None,
                *,
                expected_identity: tuple[int, int] | None = None,
                quarantine_path: Path | None = None,
            ) -> bool:
                nonlocal interrupted
                if (
                    path.name.startswith("!!proof-")
                    and quarantine_path is not None
                    and quarantine_path.name.startswith("!!remove-staged-proof-")
                ):
                    interrupted = True
                    raise KeyboardInterrupt
                return real_remove(
                    corpus_root,
                    path,
                    expected_digest,
                    expected_identity=expected_identity,
                    quarantine_path=quarantine_path,
                )

            with (
                patch(
                    "scripts.gerrit_review_context._remove_owned_generated_file",
                    side_effect=interrupt_before_cleanup,
                ),
                self.assertRaises(KeyboardInterrupt),
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=True,
                    base_url="https://new-gerrit.synthetic.invalid",
                )

            self.assertTrue(interrupted)
            pending = json.loads(
                (corpus / "context-manifest.json").read_text(encoding="utf-8")
            )
            self.assertIsNotNone(pending["pending_transition"])
            self.assertEqual(
                1, len(list((corpus / "context").rglob("!!proof-*.json")))
            )

            recovered = export_contexts(
                FakeGerritClient(response_map()),
                corpus,
                workers=1,
                resume=True,
                base_url="https://new-gerrit.synthetic.invalid",
            )
            self.assertEqual([], recovered["failed_requests"])
            self.assertIsNone(recovered["pending_transition"])
            self.assertEqual(
                [], list((corpus / "context").rglob("!!proof-*.json"))
            )
            self.assertTrue(validate_context_export(corpus)["valid"])

    def test_crash_after_proof_quarantine_rename_recovers_before_fetch(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _rename_generated_noreplace

        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            export_contexts(
                FakeGerritClient(response_map()),
                corpus,
                workers=1,
                base_url="https://old-gerrit.synthetic.invalid",
            )
            real_rename = _rename_generated_noreplace
            interrupted = False

            def interrupt_after_proof_quarantine(
                directory_fd: int,
                old_name: str,
                new_name: str,
            ) -> None:
                nonlocal interrupted
                real_rename(directory_fd, old_name, new_name)
                if old_name.startswith("!!proof-") and old_name.endswith(".json"):
                    token = old_name.removeprefix("!!proof-").removesuffix(".json")
                    expected_quarantine = f"!!remove-staged-proof-{token}.tmp"
                    if new_name == expected_quarantine:
                        interrupted = True
                        raise KeyboardInterrupt

            with (
                patch(
                    "scripts.gerrit_review_context._rename_generated_noreplace",
                    side_effect=interrupt_after_proof_quarantine,
                ),
                self.assertRaises(KeyboardInterrupt),
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=True,
                    base_url="https://new-gerrit.synthetic.invalid",
                )

            self.assertTrue(interrupted)
            pending = json.loads(
                (corpus / "context-manifest.json").read_text(encoding="utf-8")
            )
            transition = pending["pending_transition"]
            proof_path = corpus / transition["proof"]["path"]
            token = proof_path.name.removeprefix("!!proof-").removesuffix(".json")
            proof_quarantine = proof_path.with_name(
                f"!!remove-staged-proof-{token}.tmp"
            )
            self.assertFalse(proof_path.exists())
            self.assertTrue(proof_quarantine.exists())

            class RecoveryObservingClient(FakeGerritClient):
                def __init__(self) -> None:
                    super().__init__(response_map())
                    self.recovered_before_fetch = False

                def get_json(self, path: str) -> object:
                    current = json.loads(
                        (corpus / "context-manifest.json").read_text(
                            encoding="utf-8"
                        )
                    )
                    reserved = [
                        entry
                        for entry in (corpus / "context").rglob("*")
                        if entry.name.startswith(("!!proof-", "!!remove-"))
                        or entry.name.endswith((".tmp", ".stage", ".remove"))
                    ]
                    if current["pending_transition"] is not None or reserved:
                        raise AssertionError("recovery must complete before fetch")
                    self.recovered_before_fetch = True
                    return super().get_json(path)

            client = RecoveryObservingClient()
            recovered = export_contexts(
                client,
                corpus,
                workers=1,
                resume=True,
                base_url="https://new-gerrit.synthetic.invalid",
            )

            self.assertTrue(client.recovered_before_fetch or not client.paths)
            self.assertIsNone(recovered["pending_transition"])
            self.assertFalse(
                any(
                    entry.name.startswith(("!!proof-", "!!remove-"))
                    or entry.name.endswith((".tmp", ".stage", ".remove"))
                    for entry in (corpus / "context").rglob("*")
                )
            )
            self.assertTrue(validate_context_export(corpus)["valid"])


    def test_crash_after_removal_quarantine_recovers_cleanly(self) -> None:
        from scripts.gerrit_review_context import _rename_generated_noreplace

        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            first = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            disappeared = next(
                item for item in first["requests"] if item["kind"] == "patchset"
            )
            disappeared_path = corpus / disappeared["artifact"]
            remaining = [
                item
                for item in sample_comments()
                if item.get("change_number") != 103
            ]
            replace_corpus_comments(corpus, remaining)
            real_rename = _rename_generated_noreplace
            interrupted = False

            def interrupt_after_quarantine(
                directory_fd: int,
                old_name: str,
                new_name: str,
            ) -> None:
                nonlocal interrupted
                real_rename(directory_fd, old_name, new_name)
                if (
                    not interrupted
                    and old_name == disappeared_path.name
                    and new_name.startswith("!!remove-")
                ):
                    interrupted = True
                    raise KeyboardInterrupt

            with (
                patch(
                    "scripts.gerrit_review_context._rename_generated_noreplace",
                    side_effect=interrupt_after_quarantine,
                ),
                self.assertRaises(KeyboardInterrupt),
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=True,
                )

            self.assertTrue(interrupted)
            self.assertFalse(disappeared_path.exists())
            self.assertEqual(
                1, len(list((corpus / "context").rglob("!!remove-*.tmp")))
            )

            recovered = export_contexts(
                FakeGerritClient(response_map()),
                corpus,
                workers=1,
                resume=True,
            )
            self.assertEqual([], recovered["failed_requests"])
            self.assertFalse(disappeared_path.exists())
            self.assertEqual(
                [], list((corpus / "context").rglob("!!remove-*.tmp"))
            )
            self.assertTrue(validate_context_export(corpus)["valid"])


    def test_success_artifact_and_manifest_envelopes_are_exact(self) -> None:
        for target, mutation in (
            ("artifact", "unknown"),
            ("artifact", "missing"),
            ("manifest", "unknown"),
            ("manifest", "missing"),
        ):
            with self.subTest(target=target, mutation=mutation), tempfile.TemporaryDirectory() as tmp:
                corpus = Path(tmp)
                make_corpus(corpus)
                manifest = export_contexts(
                    FakeGerritClient(response_map()), corpus, workers=1
                )
                path = (
                    corpus / manifest["requests"][0]["artifact"]
                    if target == "artifact"
                    else corpus / "context-manifest.json"
                )
                value = json.loads(path.read_text(encoding="utf-8"))
                if mutation == "unknown":
                    value["unexpected_envelope_field"] = True
                else:
                    del value["schema_version"]
                path.write_text(json.dumps(value), encoding="utf-8")

                report = validate_context_export(corpus)

                self.assertFalse(report["valid"])
                self.assertIn(
                    "malformed_artifact" if target == "artifact" else "invalid_manifest",
                    {error["code"] for error in report["errors"]},
                )

    def test_context_scanning_rejects_every_unmanifested_regular_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            export_contexts(FakeGerritClient(response_map()), corpus, workers=1)
            orphan = corpus / "context" / ".export-orphan.tmp"
            orphan.write_bytes(b"non-json staging bytes")

            report = validate_context_export(corpus)

            self.assertFalse(report["valid"])
            self.assertIn(
                "unexpected_artifact", {error["code"] for error in report["errors"]}
            )

    def test_root_manifest_temporary_is_rejected_by_export_and_validate_only(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            orphan = corpus / ".context-manifest.json.deadbeef.tmp"
            orphan_bytes = b"orphan root manifest publication bytes"
            orphan.write_bytes(orphan_bytes)
            client = FakeGerritClient({})

            with self.assertRaisesRegex(
                ContextExportError, "temporary|staging|transaction"
            ):
                export_contexts(client, corpus, workers=1, resume=True)

            self.assertEqual([], client.paths)
            self.assertEqual(orphan_bytes, orphan.read_bytes())
            report = validate_context_export(corpus)
            self.assertFalse(report["valid"])
            self.assertIn(
                "unexpected_temporary",
                {error["code"] for error in report["errors"]},
            )

    def test_manifest_exchange_crash_recovers_bound_prior_entry(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _remove_owned_generated_file

        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1, resume=False
            )
            real_remove = _remove_owned_generated_file
            interrupted = False

            def interrupt_after_staged_manifest_cleanup(
                corpus_root: Path,
                path: Path,
                expected_digest: str | None,
                *,
                expected_identity: tuple[int, int] | None = None,
                quarantine_path: Path | None = None,
            ) -> bool:
                nonlocal interrupted
                result = real_remove(
                    corpus_root,
                    path,
                    expected_digest,
                    expected_identity=expected_identity,
                    quarantine_path=quarantine_path,
                )
                if (
                    path.name.startswith(".context-manifest.")
                    and path.name.endswith(".stage")
                    and quarantine_path is not None
                    and quarantine_path.name.endswith(".stage.publish-remove")
                ):
                    interrupted = True
                    raise KeyboardInterrupt
                return result

            with (
                patch(
                    "scripts.gerrit_review_context._remove_owned_generated_file",
                    side_effect=interrupt_after_staged_manifest_cleanup,
                ),
                self.assertRaises(KeyboardInterrupt),
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=False,
                )

            self.assertTrue(interrupted)
            manifest_path = corpus / "context-manifest.json"
            staged = [
                path
                for path in corpus.iterdir()
                if path.name.startswith(".context-manifest")
            ]
            self.assertEqual(1, len(staged))
            client = FakeGerritClient(response_map())

            recovered = export_contexts(
                client, corpus, workers=1, resume=True
            )

            self.assertEqual([], recovered["failed_requests"])
            self.assertEqual(
                [],
                [
                    path
                    for path in corpus.iterdir()
                    if path.name.startswith(".context-manifest")
                ],
            )
            self.assertTrue(manifest_path.is_file())
            self.assertTrue(validate_context_export(corpus)["valid"])

    def test_export_fails_before_fetching_when_orphan_temporary_state_exists(
        self,
    ) -> None:
        for name in (".artifact.deadbeef.tmp", ".artifact.deadbeef.stage"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                corpus = Path(tmp)
                make_corpus(corpus)
                orphan = corpus / "context" / name
                orphan.parent.mkdir(parents=True)
                orphan_bytes = b"orphan exporter staging bytes"
                orphan.write_bytes(orphan_bytes)
                client = FakeGerritClient(response_map())

                with self.assertRaisesRegex(ContextExportError, "temporary|staging"):
                    export_contexts(client, corpus, workers=1, resume=False)

                self.assertEqual([], client.paths)
                self.assertEqual(orphan_bytes, orphan.read_bytes())
                self.assertFalse((corpus / "context-manifest.json").exists())

    def test_context_temporary_directory_or_symlink_blocks_before_mutation(
        self,
    ) -> None:
        for entry_kind in ("directory", "symlink"):
            with self.subTest(entry_kind=entry_kind), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                corpus = root / "corpus"
                make_corpus(corpus)
                temporary = corpus / "context" / ".artifact.deadbeef.tmp"
                temporary.parent.mkdir(parents=True)
                if entry_kind == "directory":
                    temporary.mkdir()
                else:
                    outside = root / "outside"
                    outside.mkdir()
                    temporary.symlink_to(outside, target_is_directory=True)
                client = FakeGerritClient(response_map())

                with self.assertRaisesRegex(
                    ContextExportError, "temporary|staging|unsafe"
                ):
                    export_contexts(client, corpus, workers=1, resume=False)

                self.assertEqual([], client.paths)
                self.assertFalse((corpus / "context-manifest.json").exists())
                report = validate_context_export(corpus)
                self.assertFalse(report["valid"])
                self.assertIn(
                    "unexpected_temporary",
                    {error["code"] for error in report["errors"]},
                )

    def test_reserved_file_symlink_blocks_before_fetch_or_manifest_mutation(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            make_corpus(corpus)
            outside = root / "outside.json"
            outside.write_bytes(b"external reserved-name target\n")
            reserved = corpus / "context" / "hgcc" / (
                "!!proof-" + "0" * 64 + ".json"
            )
            reserved.parent.mkdir(parents=True)
            reserved.symlink_to(outside)
            before = reserved.lstat()

            report = validate_context_export(corpus)

            self.assertFalse(report["valid"])
            self.assertEqual((before.st_dev, before.st_ino), (
                reserved.lstat().st_dev,
                reserved.lstat().st_ino,
            ))
            client = FakeGerritClient(response_map())
            with self.assertRaisesRegex(
                ContextExportError, "temporary|transaction|unsafe|reserved"
            ):
                export_contexts(client, corpus, workers=1, resume=False)

            self.assertEqual([], client.paths)
            self.assertFalse((corpus / "context-manifest.json").exists())
            self.assertEqual(b"external reserved-name target\n", outside.read_bytes())

    def test_reserved_fifo_blocks_before_fetch_or_manifest_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            reserved = corpus / "context" / "hgcc" / ".artifact.stage.tmp"
            reserved.parent.mkdir(parents=True)
            os.mkfifo(reserved, 0o600)
            before = reserved.lstat()

            report = validate_context_export(corpus)

            self.assertFalse(report["valid"])
            self.assertEqual((before.st_dev, before.st_ino), (
                reserved.lstat().st_dev,
                reserved.lstat().st_ino,
            ))
            client = FakeGerritClient(response_map())
            with self.assertRaisesRegex(
                ContextExportError, "temporary|staging|unsafe|reserved"
            ):
                export_contexts(client, corpus, workers=1, resume=False)

            self.assertEqual([], client.paths)
            self.assertFalse((corpus / "context-manifest.json").exists())
            self.assertTrue(reserved.exists())

    def test_context_root_symlink_is_invalid_and_blocks_before_fetch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            make_corpus(corpus)
            outside = root / "outside-context"
            outside.mkdir()
            context_root = corpus / "context"
            context_root.symlink_to(outside, target_is_directory=True)
            before = context_root.lstat()

            report = validate_context_export(corpus)

            self.assertFalse(report["valid"])
            self.assertEqual((before.st_dev, before.st_ino), (
                context_root.lstat().st_dev,
                context_root.lstat().st_ino,
            ))
            client = FakeGerritClient(response_map())
            with self.assertRaisesRegex(ContextExportError, "context|unsafe"):
                export_contexts(client, corpus, workers=1, resume=False)

            self.assertEqual([], client.paths)
            self.assertFalse((corpus / "context-manifest.json").exists())
            self.assertEqual([], list(outside.iterdir()))

    def test_interruption_at_each_transition_mutation_boundary_is_resumable(
        self,
    ) -> None:
        real_publish = _publish_generated_from_proof
        from scripts.gerrit_review_context import _remove_owned_generated_file

        real_remove = _remove_owned_generated_file
        boundaries = ("before_write", "after_write", "before_remove", "after_remove")
        for initial_permanent in (False, True):
            for boundary in boundaries:
                with (
                    self.subTest(
                        initial_permanent=initial_permanent, boundary=boundary
                    ),
                    tempfile.TemporaryDirectory() as tmp,
                ):
                    corpus = Path(tmp)
                    make_corpus(corpus)
                    initial_responses = (
                        permanent_response_map()
                        if initial_permanent
                        else response_map()
                    )
                    initial = export_contexts(
                        FakeGerritClient(initial_responses),
                        corpus,
                        workers=1,
                        resume=False,
                    )
                    file_item = next(
                        item for item in initial["requests"] if item["kind"] == "file_diff"
                    )
                    success_path = corpus / file_item["artifact"]
                    evidence_path = corpus / file_item["failure_artifact"]
                    target_path = success_path if initial_permanent else evidence_path
                    sibling_path = evidence_path if initial_permanent else success_path
                    target_relative = target_path.relative_to(corpus).as_posix()
                    sibling_relative = sibling_path.relative_to(corpus).as_posix()
                    replacement_responses = (
                        response_map()
                        if initial_permanent
                        else permanent_response_map(410)
                    )

                    def interrupt_write(
                        corpus_root: Path,
                        target: dict[str, str],
                        proof: dict[str, str],
                    ) -> None:
                        if target["path"] == target_relative:
                            if boundary == "after_write":
                                real_publish(corpus_root, target, proof)
                            raise KeyboardInterrupt
                        real_publish(corpus_root, target, proof)

                    def interrupt_remove(
                        corpus_root: Path,
                        path: Path,
                        expected_digest: str | None,
                        **kwargs: Any,
                    ) -> bool:
                        if path.relative_to(corpus_root).as_posix() == sibling_relative:
                            if boundary == "after_remove":
                                real_remove(
                                    corpus_root, path, expected_digest, **kwargs
                                )
                            raise KeyboardInterrupt
                        return real_remove(
                            corpus_root, path, expected_digest, **kwargs
                        )

                    patch_target = (
                        patch(
                            "scripts.gerrit_review_context._publish_generated_from_proof",
                            side_effect=interrupt_write,
                        )
                        if "write" in boundary
                        else patch(
                            "scripts.gerrit_review_context._remove_owned_generated_file",
                            side_effect=interrupt_remove,
                        )
                    )
                    with patch_target, self.assertRaises(KeyboardInterrupt):
                        export_contexts(
                            FakeGerritClient(replacement_responses),
                            corpus,
                            workers=1,
                            resume=False,
                        )

                    recovered = export_contexts(
                        FakeGerritClient(replacement_responses),
                        corpus,
                        workers=1,
                        resume=True,
                    )
                    self.assertEqual([], recovered["failed_requests"])
                    self.assertTrue(validate_context_export(corpus)["valid"])

    def test_interruption_at_manifest_publication_boundaries_is_resumable(self) -> None:
        real_write = _atomic_write_generated_json
        for boundary in ("before_manifest", "after_manifest"):
            with self.subTest(boundary=boundary), tempfile.TemporaryDirectory() as tmp:
                corpus = Path(tmp)
                make_corpus(corpus)
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    base_url="https://old-gerrit.synthetic.invalid",
                )

                def interrupt_manifest(
                    corpus_root: Path,
                    path: Path,
                    value: object,
                    *,
                    authorized_existing: bool,
                    expected_existing_digest: str | None,
                    expected_existing_identity: tuple[int, int] | None = None,
                    allow_identical_unowned: bool = True,
                ) -> tuple[int, int]:
                    is_final_manifest = bool(
                        path.name == "context-manifest.json"
                        and isinstance(value, dict)
                        and value.get("completed_requests")
                        == value.get("expected_requests")
                        and value.get("failed_requests") == []
                        and value.get("pending_transition") is None
                    )
                    if is_final_manifest:
                        if boundary == "after_manifest":
                            real_write(
                                corpus_root,
                                path,
                                value,
                                authorized_existing=authorized_existing,
                                expected_existing_digest=expected_existing_digest,
                                expected_existing_identity=expected_existing_identity,
                                allow_identical_unowned=allow_identical_unowned,
                            )
                        raise KeyboardInterrupt
                    return real_write(
                        corpus_root,
                        path,
                        value,
                        authorized_existing=authorized_existing,
                        expected_existing_digest=expected_existing_digest,
                        expected_existing_identity=expected_existing_identity,
                        allow_identical_unowned=allow_identical_unowned,
                    )

                with (
                    patch(
                        "scripts.gerrit_review_context._atomic_write_generated_json",
                        side_effect=interrupt_manifest,
                    ),
                    self.assertRaises(KeyboardInterrupt),
                ):
                    export_contexts(
                        FakeGerritClient(response_map()),
                        corpus,
                        workers=1,
                        resume=True,
                        base_url="https://new-gerrit.synthetic.invalid",
                    )

                recovered = export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=True,
                    base_url="https://new-gerrit.synthetic.invalid",
                )
                self.assertEqual([], recovered["failed_requests"])
                self.assertTrue(validate_context_export(corpus)["valid"])

    def test_failed_staging_write_preserves_the_last_valid_evidence(self) -> None:
        for initial_permanent in (False, True):
            with (
                self.subTest(initial_permanent=initial_permanent),
                tempfile.TemporaryDirectory() as tmp,
            ):
                corpus = Path(tmp)
                make_corpus(corpus)
                initial = export_contexts(
                    FakeGerritClient(
                        permanent_response_map()
                        if initial_permanent
                        else response_map()
                    ),
                    corpus,
                    workers=1,
                    resume=False,
                )
                item = next(
                    entry
                    for entry in initial["requests"]
                    if entry["kind"] == "file_diff"
                )
                old_path = corpus / (
                    item["failure_artifact"]
                    if initial_permanent
                    else item["artifact"]
                )
                old_bytes = old_path.read_bytes()

                with patch(
                    "scripts.gerrit_review_context._atomic_write_publication_proof",
                    side_effect=OSError("synthetic staging write failure"),
                ):
                    failed = export_contexts(
                        FakeGerritClient(
                            response_map()
                            if initial_permanent
                            else permanent_response_map()
                        ),
                        corpus,
                        workers=1,
                        resume=False,
                    )

                self.assertEqual(old_bytes, old_path.read_bytes())
                self.assertTrue(failed["failed_requests"])
                self.assertIsNone(failed["pending_transition"])


    def test_failure_sorting_uses_comparison_parent_full_identity(self) -> None:
        class ReverseFailureClient:
            def __init__(self, commit: dict[str, object], paths: tuple[str, str]) -> None:
                self.commit = commit
                self.paths = paths

            def get_json(self, path: str) -> object:
                if path.endswith("/commit"):
                    return deepcopy(self.commit)
                if path == self.paths[0]:
                    time.sleep(0.05)
                raise GerritHTTPError(
                    "synthetic transient failure",
                    endpoint=path,
                    http_status=500,
                    attempts=1,
                    reason="http_error",
                )

        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            comments = []
            for parent, commit_id in ((1, "b" * 40), (2, "c" * 40)):
                comment = deepcopy(sample_comments()[0])
                comment["id"] = f"parent-{parent}-root"
                comment["side"] = "PARENT"
                comment["parent"] = parent
                comment["commit_id"] = commit_id
                comments.append(comment)
            replace_corpus_comments(corpus, comments)
            requests = collect_context_requests(comments, [])
            paths = tuple(request_endpoint(request) for request in requests)
            commit = commit_payload(commit=synthetic_commit(101))
            commit["parents"] = [
                {"commit": "b" * 40, "subject": "Synthetic first parent"},
                {"commit": "c" * 40, "subject": "Synthetic second parent"},
            ]

            manifest = export_contexts(
                ReverseFailureClient(commit, paths),
                corpus,
                workers=2,
                resume=False,
            )

            self.assertEqual(
                [1, 2],
                [item["comparison_parent"] for item in manifest["failed_requests"]],
            )


class URLBoundaryRegressionTests(unittest.TestCase):
    @staticmethod
    def structured_web_link_payloads(
        field: str, value: str
    ) -> list[tuple[str, object, str, dict[str, object]]]:
        requests = collect_context_requests(sample_comments(), sample_threads())
        patchset_request = next(
            request for request in requests if request.kind == "patchset"
        )
        diff_request = single_file_request("gcc/structured-links.cc", line=None)

        def link(*, diff_link: bool = False) -> dict[str, object]:
            result: dict[str, object] = {
                "name": "synthetic",
                "url": "https://example.invalid/review",
                "image_url": "https://example.invalid/icon.png",
            }
            result[field] = value
            if diff_link:
                result["show_on_side_by_side_diff_view"] = True
            return result

        diff = simple_diff_payload(diff_request.file, 1)
        diff_meta_a = deepcopy(diff)
        diff_meta_a["meta_a"]["web_links"] = [link()]
        diff_meta_b = deepcopy(diff)
        diff_meta_b["meta_b"]["web_links"] = [link()]
        diff_links = deepcopy(diff)
        diff_links["web_links"] = [link(diff_link=True)]
        diff_edit_links = deepcopy(diff)
        diff_edit_links["edit_web_links"] = [link()]
        files = {"gcc/example.cc": {"web_links": [link()]}}
        return [
            (
                "DiffInfo.meta_a.web_links",
                diff_request,
                request_endpoint(diff_request),
                diff_meta_a,
            ),
            (
                "DiffInfo.meta_b.web_links",
                diff_request,
                request_endpoint(diff_request),
                diff_meta_b,
            ),
            (
                "DiffInfo.web_links",
                diff_request,
                request_endpoint(diff_request),
                diff_links,
            ),
            (
                "DiffInfo.edit_web_links",
                diff_request,
                request_endpoint(diff_request),
                diff_edit_links,
            ),
            (
                "FileInfo.web_links",
                patchset_request,
                request_endpoint(patchset_request),
                files,
            ),
        ]

    def test_all_structured_web_link_consumers_reject_routed_fragment_authentication_keys(
        self,
    ) -> None:
        credential_url = (
            "https://example.invalid/review"
            "#/callback?%61ccess_token=opaque-route-secret"
        )
        for field in ("url", "image_url"):
            for consumer, request, path, payload in self.structured_web_link_payloads(
                field, credential_url
            ):
                with self.subTest(field=field, consumer=consumer):
                    try:
                        fetch_context_artifact(
                            FakeGerritClient({path: payload}), request
                        )
                    except ContextExportError as exc:
                        self.assertNotIn("opaque-route-secret", str(exc))
                    else:
                        self.fail(
                            f"routed-fragment authentication key reached {consumer}"
                        )

    def test_all_structured_web_link_consumers_accept_ordinary_routed_fragments(
        self,
    ) -> None:
        ordinary_url = (
            "https://example.invalid/review"
            "#/callback?note=access_token%3Dsource-literal"
        )
        for field in ("url", "image_url"):
            for consumer, request, path, payload in self.structured_web_link_payloads(
                field, ordinary_url
            ):
                with self.subTest(field=field, consumer=consumer):
                    artifact = fetch_context_artifact(
                        FakeGerritClient({path: payload}), request
                    )
                    self.assertEqual(payload, artifact["payload"])

    def test_export_never_persists_routed_fragment_authentication_urls(
        self,
    ) -> None:
        credential_url = (
            "https://example.invalid/review"
            "#/callback?%61ccess_token=opaque-route-secret"
        )
        for field in ("url", "image_url"):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as tmp:
                corpus = Path(tmp)
                make_corpus(corpus)
                responses = response_map()
                commit_path = "/changes/102/revisions/4/commit"
                commit = deepcopy(responses[commit_path])
                link = {
                    "name": "synthetic",
                    "url": "https://example.invalid/review",
                    "image_url": "https://example.invalid/icon.png",
                }
                link[field] = credential_url
                commit["web_links"] = [link]
                responses[commit_path] = commit

                manifest = export_contexts(
                    FakeGerritClient(responses), corpus, workers=1, resume=False
                )

                item = next(
                    value
                    for value in manifest["requests"]
                    if value["kind"] == "commit_message"
                )
                self.assertEqual("failed", item["status"])
                self.assertFalse((corpus / item["artifact"]).exists())
                self.assertNotIn("opaque-route-secret", json.dumps(manifest))

    def test_validator_rejects_digest_consistent_routed_fragment_authentication_url(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            manifest = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            index = next(
                index
                for index, item in enumerate(manifest["requests"])
                if item["kind"] == "commit_message"
            )
            artifact = read_artifact(corpus, manifest, index)
            artifact["payload"]["web_links"] = [
                {
                    "name": "synthetic",
                    "url": (
                        "https://example.invalid/review"
                        "#/callback?%61ccess_token=opaque-route-secret"
                    ),
                }
            ]
            write_digest_consistent_artifact(corpus, manifest, artifact, index)

            report = validate_context_export(corpus)

            self.assertFalse(report["valid"])
            self.assertIn(
                "malformed_payload", {error["code"] for error in report["errors"]}
            )
            self.assertNotIn("opaque-route-secret", json.dumps(report))

    def test_structured_web_link_browser_relative_authorities_reject_userinfo(
        self,
    ) -> None:
        request = next(
            value
            for value in collect_context_requests(sample_comments(), sample_threads())
            if value.kind == "file_diff"
        )
        path = (
            "/changes/101/revisions/3/files/"
            "gcc%2Ftree%20example%25.cc/diff?context=50"
        )
        credential_urls = (
            ("repeated-forward-slashes", "///user:pass@evil.invalid/path"),
            ("repeated-backslashes", r"\\user:pass@evil.invalid/path"),
            ("mixed-separators", r"/\\user:pass@evil.invalid/path"),
        )

        for field in ("url", "image_url"):
            for spelling, credential_url in credential_urls:
                payload = diff_payload()
                link = {
                    "name": "synthetic",
                    "url": "https://example.invalid/diff",
                    "image_url": "https://example.invalid/icon.png",
                    "show_on_side_by_side_diff_view": True,
                }
                link[field] = credential_url
                payload["web_links"] = [link]
                with self.subTest(field=field, spelling=spelling):
                    with self.assertRaises(ContextExportError):
                        fetch_context_artifact(
                            FakeGerritClient({path: payload}), request
                        )

    def test_structured_web_link_urls_reject_authentication_material(self) -> None:
        request = next(
            value
            for value in collect_context_requests(sample_comments(), sample_threads())
            if value.kind == "file_diff"
        )
        path = (
            "/changes/101/revisions/3/files/"
            "gcc%2Ftree%20example%25.cc/diff?context=50"
        )
        cases = (
            (
                "url-userinfo",
                "url",
                "https://synthetic-user:opaque-secret@example.invalid/diff",
            ),
            (
                "url-query",
                "url",
                "https://example.invalid/diff?access_token=opaque-secret",
            ),
            (
                "image-userinfo",
                "image_url",
                "https://synthetic-user@example.invalid/icon.png",
            ),
            (
                "image-query",
                "image_url",
                "https://example.invalid/icon.png?refresh-token=opaque-secret",
            ),
            (
                "malformed-authority-userinfo",
                "url",
                "https://synthetic-user:opaque-secret@[broken/diff",
            ),
            (
                "malformed-authority-query",
                "url",
                "https://[broken/diff?access_token=opaque-secret",
            ),
            (
                "browser-backslash-authority",
                "url",
                r"https:\\synthetic-user:opaque-secret@example.invalid/path",
            ),
            (
                "browser-mixed-slash-authority",
                "url",
                r"https:/\synthetic-user:opaque-secret@example.invalid/path",
            ),
            (
                "browser-extra-slash-authority",
                "url",
                "https:///synthetic-user:opaque-secret@example.invalid/path",
            ),
            (
                "browser-schemeless-authority",
                "url",
                "https:synthetic-user:opaque-secret@example.invalid/path",
            ),
        )

        for label, field, credential_url in cases:
            payload = diff_payload()
            link = {
                "name": "synthetic",
                "url": "https://example.invalid/diff",
                "image_url": "https://example.invalid/icon.png",
                "show_on_side_by_side_diff_view": True,
            }
            link[field] = credential_url
            payload["web_links"] = [link]
            with self.subTest(case=label):
                try:
                    fetch_context_artifact(
                        FakeGerritClient({path: payload}), request
                    )
                except ContextExportError as exc:
                    self.assertNotIn("opaque-secret", str(exc))
                else:
                    self.fail("credential-bearing WebLinkInfo URL was accepted")

    def test_structured_web_link_urls_accept_ordinary_query_strings(self) -> None:
        request = next(
            value
            for value in collect_context_requests(sample_comments(), sample_threads())
            if value.kind == "file_diff"
        )
        path = (
            "/changes/101/revisions/3/files/"
            "gcc%2Ftree%20example%25.cc/diff?context=50"
        )
        payload = diff_payload()
        payload["web_links"] = [
            {
                "name": "synthetic",
                "url": (
                    "https://example.invalid/diff?view=side-by-side&"
                    "query=access_token%3Dsource-literal"
                ),
                "image_url": "/plugins/icons/review.png?theme=dark&scale=2",
                "show_on_unified_diff_view": True,
            },
            {
                "name": "source-literal",
                "url": r"docs\user:pass@evil.invalid\review.txt?note=source",
                "image_url": r"\plugins\icons\review.png?theme=dark",
                "show_on_side_by_side_diff_view": True,
            },
        ]

        artifact = fetch_context_artifact(
            FakeGerritClient({path: payload}), request
        )

        self.assertEqual(payload, artifact["payload"])

    def test_structured_web_link_urls_reject_authentication_fragment_keys(
        self,
    ) -> None:
        request = next(
            value
            for value in collect_context_requests(sample_comments(), sample_threads())
            if value.kind == "file_diff"
        )
        path = (
            "/changes/101/revisions/3/files/"
            "gcc%2Ftree%20example%25.cc/diff?context=50"
        )
        cases = (
            (
                "url-fragment",
                "url",
                "https://example.invalid/diff#access_token=opaque-secret",
            ),
            (
                "image-fragment",
                "image_url",
                "https://example.invalid/icon.png#refresh-token=opaque-secret",
            ),
            (
                "malformed-url-fragment",
                "url",
                "https://[broken/diff#access_token=opaque-secret",
            ),
        )

        for label, field, credential_url in cases:
            payload = diff_payload()
            link = {
                "name": "synthetic",
                "url": "https://example.invalid/diff",
                "image_url": "https://example.invalid/icon.png",
                "show_on_side_by_side_diff_view": True,
            }
            link[field] = credential_url
            payload["web_links"] = [link]
            with self.subTest(case=label):
                try:
                    fetch_context_artifact(
                        FakeGerritClient({path: payload}), request
                    )
                except ContextExportError as exc:
                    self.assertNotIn("opaque-secret", str(exc))
                else:
                    self.fail("credential-bearing URL fragment was accepted")

    def test_structured_web_link_urls_accept_ordinary_fragments(self) -> None:
        request = next(
            value
            for value in collect_context_requests(sample_comments(), sample_threads())
            if value.kind == "file_diff"
        )
        path = (
            "/changes/101/revisions/3/files/"
            "gcc%2Ftree%20example%25.cc/diff?context=50"
        )
        payload = diff_payload()
        payload["web_links"] = [
            {
                "name": "synthetic",
                "url": (
                    "https://example.invalid/diff"
                    "#section=access_token%3Dsource-literal"
                ),
                "image_url": (
                    "/plugins/icons/review.png"
                    "#icon-refresh_token-source-literal"
                ),
                "show_on_unified_diff_view": True,
            }
        ]

        artifact = fetch_context_artifact(
            FakeGerritClient({path: payload}), request
        )

        self.assertEqual(payload, artifact["payload"])

    def test_gerrit_client_rejects_malformed_https_urls_before_transport(self) -> None:
        class RecordingOpener:
            def __init__(self) -> None:
                self.calls = 0

            def open(self, request: object, timeout: float) -> object:
                self.calls += 1
                raise AssertionError("transport must not be invoked")

        unsafe_urls = (
            "https://gerrit.synthetic.invalid:bad",
            "https://gerrit.synthetic.invalid:70000",
            "https://gerrit.synthetic.invalid:",
            "https://gerrit.synthetic.invalid:0",
            "https://gerrit.synthetic.invalid\\evil",
            "https://gerrit.synthetic.invalid path",
            "https://gerrit.synthetic.invalid\t/path",
            "https://gerrit.synthetic.invalid\n/path",
            "https://[not-an-ip]",
            "https://[]",
            "https://[::1]evil/path",
            "https://[::1].evil/path",
        )
        for base_url in unsafe_urls:
            with self.subTest(base_url=repr(base_url)):
                opener = RecordingOpener()
                with self.assertRaises(ValueError):
                    GerritClient(
                        base_url,
                        "GerritAccount=synthetic-cookie",
                        opener=opener,
                    )
                self.assertEqual(0, opener.calls)

    def test_gerrit_client_rejects_unsafe_percent_escapes_before_transport(
        self,
    ) -> None:
        class RecordingOpener:
            def __init__(self) -> None:
                self.calls = 0

            def open(self, request: object, timeout: float) -> object:
                self.calls += 1
                raise AssertionError("transport must not be invoked")

        unsafe_urls = (
            "https://gerrit%2Esynthetic.invalid/gerrit",
            "https://gerrit.synthetic.invalid/gerrit%",
            "https://gerrit.synthetic.invalid/gerrit%2",
            "https://gerrit.synthetic.invalid/gerrit%GG",
            "https://gerrit.synthetic.invalid/gerrit%00path",
            "https://gerrit.synthetic.invalid/gerrit%1fpath",
            "https://gerrit.synthetic.invalid/gerrit%7Fpath",
            "https://gerrit.synthetic.invalid/gerrit%5cpath",
            "https://gerrit.synthetic.invalid/gerrit%2Fpath",
            "https://gerrit.synthetic.invalid/gerrit%3fquery",
            "https://gerrit.synthetic.invalid/gerrit%23fragment",
        )
        for base_url in unsafe_urls:
            with self.subTest(base_url=base_url):
                opener = RecordingOpener()
                with self.assertRaises(ValueError):
                    GerritClient(
                        base_url,
                        "GerritAccount=synthetic-cookie",
                        opener=opener,
                    )
                self.assertEqual(0, opener.calls)

    def test_gerrit_client_normalizes_safe_percent_encoded_base_path(self) -> None:
        client = GerritClient(
            "https://GERRIT.synthetic.invalid:443/gerrit/%7euser/%c3%a9/",
            "GerritAccount=synthetic-cookie",
        )

        self.assertEqual(
            "https://gerrit.synthetic.invalid/gerrit/%7Euser/%C3%A9",
            client.base_url,
        )

    def test_gerrit_client_preserves_valid_ipv6_and_base_path_normalization(
        self,
    ) -> None:
        client = GerritClient(
            "https://[2001:DB8::1]:443/gerrit/",
            "GerritAccount=synthetic-cookie",
        )

        self.assertEqual("https://[2001:db8::1]/gerrit", client.base_url)


class DiffContentUnionRegressionTests(unittest.TestCase):
    @staticmethod
    def payload_for(
        file_name: str,
        content: list[dict[str, object]],
        *,
        binary: bool = False,
        change_type: str = "MODIFIED",
    ) -> dict[str, object]:
        a_lines = 0
        b_lines = 0
        for section in content:
            skip = int(section.get("skip", 0))
            common = section.get("ab", [])
            a = section.get("a", [])
            b = section.get("b", [])
            a_lines += skip + len(common) + len(a)
            b_lines += skip + len(common) + len(b)
        payload: dict[str, object] = {
            "change_type": change_type,
            "content": deepcopy(content),
        }
        if binary:
            payload["binary"] = True
        meta = {
            "name": file_name,
            "content_type": (
                "application/octet-stream" if binary else "text/x-c++src"
            ),
        }
        if change_type != "ADDED":
            payload["meta_a"] = {**meta, "lines": a_lines}
        if change_type != "DELETED":
            payload["meta_b"] = {**meta, "lines": b_lines}
        return payload

    def test_fetch_rejects_contradictory_diff_content_unions(self) -> None:
        malformed = (
            ("ab-with-one-sided-lines", {"ab": ["same"], "a": ["old"], "b": ["new"]}),
            ("skip-with-lines", {"skip": 1, "a": ["old"], "b": ["new"]}),
            ("common-with-ab", {"ab": ["same"], "common": True}),
            ("common-with-one-side", {"a": ["old"], "common": True}),
            ("common-with-empty-sides", {"a": [], "b": [], "common": True}),
            (
                "common-with-positive-skip",
                {"skip": 1, "a": ["old"], "b": ["new"], "common": True},
            ),
        )
        for label, section in malformed:
            file_name = f"gcc/{label}.cc"
            request = single_file_request(file_name, line=None)
            payload = self.payload_for(file_name, [section])
            with self.subTest(case=label), self.assertRaisesRegex(
                ContextExportError, "content|DiffInfo"
            ):
                fetch_context_artifact(
                    FakeGerritClient({request_endpoint(request): payload}), request
                )

    def test_fetch_rejects_binary_text_for_each_diff_content_line_field(
        self,
    ) -> None:
        for field in ("a", "b", "ab"):
            file_name = f"gcc/binary-{field}.bin"
            request = single_file_request(file_name, line=None)
            payload = self.payload_for(
                file_name, [{field: ["text must not accompany binary"]}], binary=True
            )
            with self.subTest(field=field), self.assertRaisesRegex(
                ContextExportError, "binary|content|DiffInfo"
            ):
                fetch_context_artifact(
                    FakeGerritClient({request_endpoint(request): payload}), request
                )

    def test_fetch_preserves_valid_diff_content_union_boundaries(self) -> None:
        cases = (
            ("ab-only", [{"ab": ["same"]}], False),
            ("a-only", [{"a": ["old"]}], False),
            ("b-only", [{"b": ["new"]}], False),
            ("replace", [{"a": ["old"], "b": ["new"]}], False),
            (
                "whitespace-common",
                [{"a": ["old"], "b": ["new"], "common": True}],
                False,
            ),
            ("empty-file", [], False),
            ("zero-skip", [{"skip": 0, "a": ["old"]}], False),
            ("binary-only", [], True),
            ("binary-empty-lines", [{"a": [], "b": [], "ab": []}], True),
            ("binary-skip-only", [{"skip": 3}], True),
        )
        for label, content, binary in cases:
            file_name = f"gcc/{label}.bin"
            request = single_file_request(file_name, line=None)
            payload = self.payload_for(file_name, content, binary=binary)
            if binary and not content:
                payload.pop("content")
            with self.subTest(case=label):
                artifact = fetch_context_artifact(
                    FakeGerritClient({request_endpoint(request): deepcopy(payload)}),
                    request,
                )
                self.assertEqual(payload, artifact["payload"])

    def test_binary_added_and_deleted_diffs_accept_positive_skip_only_content(
        self,
    ) -> None:
        for change_type, side in (("ADDED", "REVISION"), ("DELETED", "PARENT")):
            file_name = f"gcc/{change_type.lower()}-image.bin"
            request = single_file_request(
                file_name,
                line=None,
                side=side,
                commit_id="b" * 40 if side == "PARENT" else None,
            )
            payload = self.payload_for(
                file_name,
                [{"skip": 7}],
                binary=True,
                change_type=change_type,
            )
            with self.subTest(change_type=change_type):
                artifact = fetch_context_artifact(
                    FakeGerritClient({request_endpoint(request): deepcopy(payload)}),
                    request,
                )
                self.assertEqual(payload, artifact["payload"])

    def test_export_never_persists_contradictory_diff_content(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            responses = response_map()
            path = next(value for value in responses if "/diff?" in value)
            payload = deepcopy(responses[path])
            payload["content"].append(
                {"ab": ["same tail"], "a": ["old tail"], "b": ["new tail"]}
            )
            payload["meta_a"]["lines"] += 2
            payload["meta_b"]["lines"] += 2
            responses[path] = payload

            manifest = export_contexts(
                FakeGerritClient(responses), corpus, workers=1, resume=False
            )

            item = next(
                value for value in manifest["requests"] if value["kind"] == "file_diff"
            )
            self.assertEqual("failed", item["status"])
            self.assertFalse((corpus / item["artifact"]).exists())

    def test_validator_rejects_digest_consistent_contradictory_diff_content(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            manifest = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            index = next(
                index
                for index, item in enumerate(manifest["requests"])
                if item["kind"] == "file_diff"
            )
            artifact = read_artifact(corpus, manifest, index)
            artifact["payload"]["content"].append(
                {"ab": ["same tail"], "a": ["old tail"], "b": ["new tail"]}
            )
            artifact["payload"]["meta_a"]["lines"] += 2
            artifact["payload"]["meta_b"]["lines"] += 2
            write_digest_consistent_artifact(corpus, manifest, artifact, index)

            report = validate_context_export(corpus)

            self.assertFalse(report["valid"])
            self.assertIn(
                "malformed_payload", {error["code"] for error in report["errors"]}
            )


class DuplicateJsonMemberRegressionTests(unittest.TestCase):
    def test_gerrit_parser_rejects_duplicate_members_at_every_depth(self) -> None:
        secret = "opaque-duplicate-parser-secret"
        payloads = (
            f'{{"field":"{secret}","field":"safe"}}',
            f'{{"outer":{{"field":"{secret}","field":"safe"}}}}',
        )

        for payload in payloads:
            with self.subTest(payload=payload):
                try:
                    parse_gerrit_json(f")]}}'\n{payload}".encode("utf-8"))
                except GerritProtocolError as exc:
                    self.assertRegex(str(exc), "invalid JSON")
                    self.assertNotIn(secret, str(exc))
                else:
                    self.fail("duplicate JSON member was accepted")

    def test_standalone_validator_rejects_duplicate_manifest_member(self) -> None:
        secret = "Cookie: GerritAccount=opaque-duplicate-manifest-secret"
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            manifest_path = corpus / "context-manifest.json"
            prepend_raw_json_member(manifest_path, "base_url", secret)

            report = validate_context_export(corpus)

            self.assertFalse(report["valid"], report)
            self.assertIn(
                "malformed_manifest",
                {error["code"] for error in report["errors"]},
            )
            self.assertNotIn(secret, json.dumps(report))

    def test_standalone_validator_rejects_digest_consistent_duplicate_success_member(
        self,
    ) -> None:
        secret = "Cookie: GerritAccount=opaque-duplicate-success-secret"
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            manifest = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            index = next(
                index
                for index, item in enumerate(manifest["requests"])
                if item["kind"] == "file_diff"
            )
            artifact = corpus / manifest["requests"][index]["artifact"]
            prepend_raw_json_member(artifact, "artifact_key", secret)
            rebind_manifested_file_digest(
                corpus,
                manifest,
                index,
                locator_field="artifact",
                digest_field="artifact_digest",
            )

            report = validate_context_export(corpus)

            self.assertFalse(report["valid"], report)
            self.assertIn(
                "malformed_artifact",
                {error["code"] for error in report["errors"]},
            )
            self.assertNotIn(secret, json.dumps(report))

    def test_standalone_validator_rejects_digest_consistent_duplicate_permanent_member(
        self,
    ) -> None:
        secret = "Cookie: GerritAccount=opaque-duplicate-permanent-secret"
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            manifest = export_permanent_fixture(corpus)
            index = next(
                index
                for index, item in enumerate(manifest["requests"])
                if item["status"] == "permanent"
            )
            evidence = corpus / manifest["requests"][index]["failure_artifact"]
            prepend_raw_json_member(evidence, "artifact_key", secret)
            rebind_manifested_file_digest(
                corpus,
                manifest,
                index,
                locator_field="failure_artifact",
                digest_field="failure_artifact_digest",
            )

            report = validate_context_export(corpus)

            self.assertFalse(report["valid"], report)
            self.assertIn(
                "malformed_permanent_evidence",
                {error["code"] for error in report["errors"]},
            )
            self.assertNotIn(secret, json.dumps(report))


class StablePathReconciliationRegressionTests(unittest.TestCase):
    def test_public_validator_rejects_regular_file_added_after_first_inventory(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _context_artifact_entries

        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            export_contexts(FakeGerritClient(response_map()), corpus, workers=1)
            injected = corpus / "context" / "opaque-private-added-name.json"
            inventories = 0

            def inject_after_first_inventory(
                context_root: Path,
                *,
                expected_digests: dict[Path, str] | None = None,
            ) -> tuple[set[Path], bool]:
                nonlocal inventories
                result = _context_artifact_entries(
                    context_root,
                    expected_digests=expected_digests,
                )
                if context_root.name == "context":
                    inventories += 1
                    if inventories == 1:
                        injected.write_text(
                            '{"external":true}\n', encoding="utf-8"
                        )
                return result

            with patch(
                "scripts.gerrit_review_context._context_artifact_entries",
                side_effect=inject_after_first_inventory,
            ):
                report = validate_context_export(corpus)

            serialized = json.dumps(report)
            self.assertFalse(report["valid"], report)
            self.assertGreaterEqual(inventories, 2)
            self.assertIn(
                "unexpected_artifact",
                {error["code"] for error in report["errors"]},
            )
            self.assertNotIn(injected.name, serialized)
            self.assertNotIn(str(injected), serialized)

    def test_public_validator_rejects_unsafe_entry_added_after_first_inventory(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _context_artifact_entries

        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            manifest = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            target = corpus / manifest["requests"][0]["artifact"]
            injected = corpus / "context" / "opaque-private-unsafe-name"
            inventories = 0

            def inject_after_first_inventory(
                context_root: Path,
                *,
                expected_digests: dict[Path, str] | None = None,
            ) -> tuple[set[Path], bool]:
                nonlocal inventories
                result = _context_artifact_entries(
                    context_root,
                    expected_digests=expected_digests,
                )
                if context_root.name == "context":
                    inventories += 1
                    if inventories == 1:
                        injected.symlink_to(target)
                return result

            with patch(
                "scripts.gerrit_review_context._context_artifact_entries",
                side_effect=inject_after_first_inventory,
            ):
                report = validate_context_export(corpus)

            serialized = json.dumps(report)
            self.assertFalse(report["valid"], report)
            self.assertGreaterEqual(inventories, 2)
            self.assertIn(
                "unexpected_artifact",
                {error["code"] for error in report["errors"]},
            )
            self.assertNotIn(injected.name, serialized)
            self.assertNotIn(str(injected), serialized)

    def test_standalone_validator_rejects_artifact_replaced_before_inventory(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _context_artifact_entries

        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            manifest = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            item = next(
                value for value in manifest["requests"] if value["kind"] == "file_diff"
            )
            target = corpus / item["artifact"]
            replacement = target.with_name("attacker-replacement.json")
            replacement_bytes = b'{"external":"replacement survives validation"}\n'
            replacement.write_bytes(replacement_bytes)
            replaced = False

            def replace_before_context_inventory(
                context_root: Path,
                *,
                expected_digests: dict[Path, str] | None = None,
            ) -> tuple[set[Path], bool]:
                nonlocal replaced
                if context_root.name == "context" and not replaced:
                    replaced = True
                    os.replace(replacement, target)
                return _context_artifact_entries(
                    context_root,
                    expected_digests=expected_digests,
                )

            with patch(
                "scripts.gerrit_review_context._context_artifact_entries",
                side_effect=replace_before_context_inventory,
            ):
                report = validate_context_export(corpus)

            self.assertTrue(replaced)
            self.assertFalse(report["valid"], report)
            self.assertEqual(replacement_bytes, target.read_bytes())
            self.assertFalse(replacement.exists())


class BoundedSourceRangeRegressionTests(unittest.TestCase):
    def test_fetch_rejects_huge_unmaterialized_range_before_range_expansion(
        self,
    ) -> None:
        comment = deepcopy(sample_comments()[0])
        comment["id"] = "huge-range-root"
        comment["file"] = "gcc/huge-range.cc"
        comment["line"] = 999_999_999
        comment["range"] = {
            "start_line": 1,
            "start_character": 0,
            "end_line": 999_999_999,
            "end_character": 0,
        }
        request = collect_context_requests([comment], [])[0]
        payload = simple_diff_payload(request.file, 1)
        real_range = range
        expanded_spans: list[int] = []

        def bounded_range(*args: int) -> range:
            candidate = real_range(*args)
            expanded_spans.append(len(candidate))
            if len(candidate) > 10_000:
                raise AssertionError("source range expanded before coverage bound")
            return candidate

        with (
            patch("builtins.range", side_effect=bounded_range),
            self.assertRaisesRegex(ContextExportError, "source|range|skip"),
        ):
            fetch_context_artifact(
                FakeGerritClient({request_endpoint(request): payload}), request
            )

        self.assertTrue(
            all(span <= 10_000 for span in expanded_spans), expanded_spans
        )


class GerritIntralineEditRegressionTests(unittest.TestCase):
    @staticmethod
    def fetch(payload: dict[str, object]) -> dict[str, Any]:
        file_name = str(payload["meta_b"]["name"])  # type: ignore[index]
        request = single_file_request(file_name, line=None)
        return fetch_context_artifact(
            FakeGerritClient({request_endpoint(request): deepcopy(payload)}),
            request,
        )

    @staticmethod
    def replacement_payload(
        file_name: str,
        a_lines: list[str],
        b_lines: list[str],
        *,
        edit_a: list[list[object]],
        edit_b: list[list[object]],
    ) -> dict[str, object]:
        return {
            "change_type": "MODIFIED",
            "meta_a": {
                "name": file_name,
                "content_type": "text/x-c++src",
                "lines": len(a_lines),
            },
            "meta_b": {
                "name": file_name,
                "content_type": "text/x-c++src",
                "lines": len(b_lines),
            },
            "content": [
                {
                    "a": a_lines,
                    "b": b_lines,
                    "edit_a": edit_a,
                    "edit_b": edit_b,
                }
            ],
        }

    def test_fetch_rejects_intraline_edit_with_non_pair_length(self) -> None:
        payload = self.replacement_payload(
            "gcc/non-pair.cc",
            ["old"],
            ["new"],
            edit_a=[[0, 1, 0, 1]],
            edit_b=[[0, 1]],
        )

        with self.assertRaisesRegex(ContextExportError, "content|DiffInfo"):
            self.fetch(payload)

    def test_fetch_rejects_negative_and_boolean_intraline_units(self) -> None:
        for value in (-1, True, False):
            with self.subTest(value=value):
                payload = self.replacement_payload(
                    "gcc/invalid-unit.cc",
                    ["old"],
                    ["new"],
                    edit_a=[[value, 1]],
                    edit_b=[[0, 1]],
                )
                with self.assertRaisesRegex(
                    ContextExportError, "content|DiffInfo"
                ):
                    self.fetch(payload)

    def test_fetch_rejects_cumulative_intraline_edit_overrun(self) -> None:
        payload = self.replacement_payload(
            "gcc/overrun.cc",
            ["a", "b"],
            ["new"],
            edit_a=[[1, 2], [1, 1]],
            edit_b=[[0, 1]],
        )

        with self.assertRaisesRegex(ContextExportError, "content|DiffInfo"):
            self.fetch(payload)

    def test_fetch_preserves_official_intraline_edit_boundaries(self) -> None:
        payloads = (
            self.replacement_payload(
                "gcc/multiline-edits.cc",
                ["ab", "cd"],
                ["xy"],
                edit_a=[[1, 3], [0, 1], [0, 1]],
                edit_b=[[0, 2]],
            ),
            self.replacement_payload(
                "gcc/empty-edits.cc",
                ["old"],
                ["new"],
                edit_a=[],
                edit_b=[],
            ),
            self.replacement_payload(
                "gcc/utf16-edits.cc",
                ["😀"],
                ["x"],
                edit_a=[[0, 2]],
                edit_b=[],
            ),
        )

        for payload in payloads:
            with self.subTest(file=payload["meta_b"]["name"]):  # type: ignore[index]
                artifact = self.fetch(payload)
                self.assertEqual(payload, artifact["payload"])

    def test_standalone_validator_rejects_digest_consistent_bad_intraline_edit(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            manifest = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            index = next(
                index
                for index, item in enumerate(manifest["requests"])
                if item["kind"] == "file_diff"
            )
            artifact = read_artifact(corpus, manifest, index)
            replacement = next(
                section
                for section in artifact["payload"]["content"]
                if section.get("a") and section.get("b")
            )
            replacement["edit_a"] = [[0, 1, 0, 1]]
            replacement["edit_b"] = [[0, 1]]
            write_digest_consistent_artifact(
                corpus, manifest, artifact, index
            )

            report = validate_context_export(corpus)

            self.assertFalse(report["valid"], report)
            self.assertIn(
                "malformed_payload",
                {error["code"] for error in report["errors"]},
            )


class OfficialBinarySkipBoundaryRegressionTests(unittest.TestCase):
    def test_official_binary_skip_only_shapes_remain_accepted(self) -> None:
        cases = (
            (
                "ADDED",
                "REVISION",
                {
                    "meta_b": {
                        "name": "gcc/added.bin",
                        "content_type": "application/octet-stream",
                        "lines": 560,
                    }
                },
            ),
            (
                "DELETED",
                "PARENT",
                {
                    "meta_a": {
                        "name": "gcc/deleted.bin",
                        "content_type": "application/octet-stream",
                        "lines": 560,
                    }
                },
            ),
            (
                "MODIFIED",
                "REVISION",
                {
                    "meta_a": {
                        "name": "gcc/modified.bin",
                        "content_type": "application/octet-stream",
                        "lines": 66,
                    },
                    "meta_b": {
                        "name": "gcc/modified.bin",
                        "content_type": "application/octet-stream",
                        "lines": 560,
                    },
                },
            ),
        )

        for change_type, side, metadata in cases:
            file_name = next(iter(metadata.values()))["name"]
            request = single_file_request(
                file_name,
                line=None,
                side=side,
                commit_id="b" * 40 if side == "PARENT" else None,
            )
            payload = {
                "change_type": change_type,
                "binary": True,
                "content": [{"skip": 66}],
                **deepcopy(metadata),
            }

            with self.subTest(change_type=change_type):
                artifact = fetch_context_artifact(
                    FakeGerritClient(
                        {request_endpoint(request): deepcopy(payload)}
                    ),
                    request,
                )
                self.assertEqual(payload, artifact["payload"])


class CompleteResumeIdempotenceRegressionTests(unittest.TestCase):
    @staticmethod
    def generated_bytes(corpus: Path) -> dict[str, bytes]:
        paths = [corpus / "context-manifest.json"]
        paths.extend(
            path for path in (corpus / "context").rglob("*") if path.is_file()
        )
        return {
            path.relative_to(corpus).as_posix(): path.read_bytes()
            for path in paths
        }

    def test_complete_unchanged_resume_is_a_byte_exact_noop(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            first = export_contexts(
                FakeGerritClient(response_map()),
                corpus,
                workers=1,
                resume=False,
                now=lambda: "2026-07-12T00:00:00Z",
            )
            before = self.generated_bytes(corpus)
            client = FakeGerritClient({})

            second = export_contexts(
                client,
                corpus,
                workers=1,
                resume=True,
                now=lambda: "2027-01-01T00:00:00Z",
            )

            self.assertEqual([], client.paths)
            self.assertEqual(first, second)
            self.assertEqual(before, self.generated_bytes(corpus))


class FinalInventoryDescriptorRaceRegressionTests(unittest.TestCase):
    def test_public_validator_rejects_bytes_replaced_after_final_ownership_pass(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _observed_generated_state

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            make_corpus(corpus)
            manifest = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            item = next(
                value
                for value in manifest["requests"]
                if value["kind"] == "commit_message"
            )
            target = corpus / item["artifact"]
            replacement = root / "opaque-fresh-regular-replacement"
            replacement_bytes = b'{"different":"regular bytes"}\n'
            replacement.write_bytes(replacement_bytes)
            owned_relative_paths = {
                entry["path"] for entry in manifest["ownership"]
            }
            ownership_reads = 0
            replaced = False

            def replace_after_last_ownership_digest(
                corpus_root: Path,
                relative_path: str,
            ) -> tuple[str, tuple[int, ...]] | None:
                nonlocal ownership_reads, replaced
                result = _observed_generated_state(corpus_root, relative_path)
                if relative_path in owned_relative_paths:
                    ownership_reads += 1
                    if ownership_reads == len(manifest["ownership"]):
                        os.replace(replacement, target)
                        replaced = True
                return result

            with patch(
                "scripts.gerrit_review_context._observed_generated_state",
                side_effect=replace_after_last_ownership_digest,
            ):
                report = validate_context_export(corpus)

            self.assertTrue(replaced)
            self.assertGreaterEqual(
                ownership_reads, len(manifest["ownership"])
            )
            self.assertFalse(report["valid"], report)
            self.assertEqual(replacement_bytes, target.read_bytes())
            self.assertIn(
                "unexpected_artifact",
                {error["code"] for error in report["errors"]},
            )
            serialized = json.dumps(report)
            self.assertNotIn(replacement.name, serialized)
            self.assertNotIn(str(replacement), serialized)

    def test_public_validator_rejects_live_context_root_replaced_after_final_open(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            context_root = corpus / "context"
            detached = root / "opaque-detached-context"
            replacement = root / "opaque-copied-context"
            make_corpus(corpus)
            export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            shutil.copytree(context_root, replacement)
            real_open = os.open
            context_root_opens = 0
            swapped = False

            def swap_after_final_root_open(
                path: Any,
                flags: int,
                mode: int = 0o777,
                *,
                dir_fd: int | None = None,
            ) -> int:
                nonlocal context_root_opens, swapped
                file_fd = real_open(path, flags, mode, dir_fd=dir_fd)
                if (
                    dir_fd is None
                    and flags & os.O_DIRECTORY
                    and Path(path).name == "context"
                ):
                    context_root_opens += 1
                    if context_root_opens == 2:
                        context_root.rename(detached)
                        replacement.rename(context_root)
                        swapped = True
                return file_fd

            with patch(
                "scripts.gerrit_review_context.os.open",
                side_effect=swap_after_final_root_open,
            ):
                report = validate_context_export(corpus)

            self.assertTrue(swapped)
            self.assertGreaterEqual(context_root_opens, 2)
            self.assertFalse(report["valid"], report)
            self.assertIn(
                "unexpected_artifact",
                {error["code"] for error in report["errors"]},
            )
            self.assertTrue(context_root.is_dir())
            self.assertTrue(detached.is_dir())
            serialized = json.dumps(report)
            self.assertNotIn(detached.name, serialized)
            self.assertNotIn(replacement.name, serialized)
            self.assertNotIn(str(detached), serialized)

    def test_public_validator_rejects_regular_artifact_swapped_during_final_inventory(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _context_artifact_entries

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            outside = root / "opaque-outside-artifact.json"
            make_corpus(corpus)
            manifest = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            item = next(
                value
                for value in manifest["requests"]
                if value["kind"] == "commit_message"
            )
            target = corpus / item["artifact"]
            displaced = target.with_name("displaced-owned-artifact.json")
            outside.write_bytes(target.read_bytes())

            real_inventory = _context_artifact_entries
            real_lstat = Path.lstat
            real_open = os.open
            context_inventories = 0
            armed = False
            swapped = False

            def swap_target() -> None:
                nonlocal swapped
                if swapped:
                    return
                target.rename(displaced)
                target.symlink_to(outside)
                swapped = True

            def count_context_inventory(
                context_root: Path,
                *,
                expected_digests: dict[Path, str] | None = None,
            ) -> tuple[set[Path], bool]:
                nonlocal armed, context_inventories
                if context_root.name == "context":
                    context_inventories += 1
                    armed = context_inventories == 2
                try:
                    return real_inventory(
                        context_root,
                        expected_digests=expected_digests,
                    )
                finally:
                    armed = False

            def swap_after_path_lstat(path: Path) -> os.stat_result:
                result = real_lstat(path)
                if armed and path.name == target.name:
                    swap_target()
                return result

            def swap_after_descriptor_open(
                path: Any,
                flags: int,
                mode: int = 0o777,
                *,
                dir_fd: int | None = None,
            ) -> int:
                file_fd = real_open(path, flags, mode, dir_fd=dir_fd)
                if armed and dir_fd is not None and path == target.name:
                    swap_target()
                return file_fd

            with (
                patch(
                    "scripts.gerrit_review_context._context_artifact_entries",
                    side_effect=count_context_inventory,
                ),
                patch.object(Path, "lstat", swap_after_path_lstat),
                patch(
                    "scripts.gerrit_review_context.os.open",
                    side_effect=swap_after_descriptor_open,
                ),
            ):
                report = validate_context_export(corpus)

            self.assertTrue(swapped)
            self.assertGreaterEqual(context_inventories, 2)
            self.assertFalse(report["valid"], report)
            self.assertIn(
                "unexpected_artifact",
                {error["code"] for error in report["errors"]},
            )
            self.assertTrue(target.is_symlink())
            self.assertEqual(outside.read_bytes(), target.read_bytes())
            serialized = json.dumps(report)
            self.assertNotIn(outside.name, serialized)
            self.assertNotIn(str(outside), serialized)


class PublicCredentialPersistenceRegressionTests(unittest.TestCase):
    class MappedJSONOpener:
        def __init__(self, responses: dict[str, object]) -> None:
            self.responses = responses
            self.paths: list[str] = []

        def open(
            self, request: urllib.request.Request, timeout: float
        ) -> _StreamingHTTPResponse:
            del timeout
            parsed = urlsplit(request.full_url)
            endpoint = parsed.path + (f"?{parsed.query}" if parsed.query else "")
            self.paths.append(endpoint)
            if endpoint not in self.responses:
                raise AssertionError(f"unexpected Gerrit path: {endpoint}")
            body = (
                b")]}'\n"
                + json.dumps(
                    self.responses[endpoint],
                    ensure_ascii=False,
                    sort_keys=True,
                ).encode("utf-8")
            )
            return _StreamingHTTPResponse(body)

    @staticmethod
    def assert_secret_absent(corpus: Path, secret: str) -> None:
        encoded = secret.encode("utf-8")
        for path in corpus.rglob("*"):
            if path.is_file() and not path.is_symlink():
                if encoded in path.read_bytes():
                    raise AssertionError(
                        "live credential material persisted in generated state"
                    )

    @staticmethod
    def responses_with_secret(secret: str) -> dict[str, object]:
        responses = response_map()
        diff_path = next(path for path in responses if "/diff?" in path)
        diff = deepcopy(responses[diff_path])
        diff["content"].append({"b": [secret]})
        diff["meta_b"]["lines"] += 1  # type: ignore[index,operator]
        responses[diff_path] = diff
        return responses

    def test_public_export_derives_client_cookie_and_never_persists_echo(
        self,
    ) -> None:
        secret = "opaque-public-export-cookie-value"
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            opener = self.MappedJSONOpener(self.responses_with_secret(secret))
            client = GerritClient(
                "https://gerrit.synthetic.invalid",
                f"GerritAccount={secret}; GerritXsrf=synthetic-xsrf",
                opener=opener,
                sleep=lambda _delay: None,
                max_attempts=1,
            )

            manifest = export_contexts(
                client, corpus, workers=1, resume=False
            )

            self.assertEqual(1, len(manifest["failed_requests"]))
            self.assertNotIn(secret, json.dumps(manifest))
            self.assert_secret_absent(corpus, secret)

    def test_public_resume_removes_owned_artifact_containing_live_cookie(
        self,
    ) -> None:
        secret = "opaque-public-resume-cookie-value"
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            responses = self.responses_with_secret(secret)
            initial = GerritClient(
                "https://gerrit.synthetic.invalid",
                "GerritAccount=unrelated-benign-cookie",
                opener=self.MappedJSONOpener(responses),
                sleep=lambda _delay: None,
                max_attempts=1,
            )
            export_contexts(initial, corpus, workers=1, resume=False)
            self.assertTrue(
                any(
                    secret.encode("utf-8") in path.read_bytes()
                    for path in (corpus / "context").rglob("*.json")
                )
            )

            opener = self.MappedJSONOpener(responses)
            resumed = GerritClient(
                "https://gerrit.synthetic.invalid",
                f"GerritAccount={secret}; GerritXsrf=synthetic-xsrf",
                opener=opener,
                sleep=lambda _delay: None,
                max_attempts=1,
            )
            manifest = export_contexts(
                resumed, corpus, workers=1, resume=True
            )

            self.assertTrue(opener.paths)
            self.assertEqual(1, len(manifest["failed_requests"]))
            self.assertNotIn(secret, json.dumps(manifest))
            self.assert_secret_absent(corpus, secret)

    def test_fast_resume_removes_known_cookie_before_change_context_interrupt(
        self,
    ) -> None:
        secret = "opaque-fast-resume-cleanup-cookie-value"

        class NoNetworkClient:
            def __init__(self) -> None:
                self.calls = 0

            def authentication_secrets(self) -> tuple[str, ...]:
                return (secret,)

            def get_json(self, _endpoint: str) -> object:
                self.calls += 1
                raise AssertionError("network access preceded credential cleanup")

        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            responses = self.responses_with_secret(secret)
            initial = GerritClient(
                "https://gerrit.synthetic.invalid",
                "GerritAccount=unrelated-benign-cookie",
                opener=self.MappedJSONOpener(responses),
                sleep=lambda _delay: None,
                max_attempts=1,
            )
            manifest = export_contexts(initial, corpus, workers=1, resume=False)
            tainted_paths = [
                corpus / entry["path"]
                for entry in manifest["ownership"]
                if secret.encode("utf-8")
                in (corpus / entry["path"]).read_bytes()
            ]
            self.assertTrue(tainted_paths)
            client = NoNetworkClient()

            with (
                patch(
                    "scripts.gerrit_review_context._load_change_context",
                    side_effect=KeyboardInterrupt,
                ),
                self.assertRaises(KeyboardInterrupt),
            ):
                export_contexts(client, corpus, workers=1, resume=True)

            self.assertEqual(0, client.calls)
            self.assertTrue(all(not path.exists() for path in tainted_paths))
            self.assert_secret_absent(corpus, secret)

    def test_resume_removes_known_live_credential_before_first_fetch_interrupt(
        self,
    ) -> None:
        secret = "opaque-pre-fetch-removal-cookie-value"

        class InterruptingClient:
            def __init__(self, interruption: type[BaseException]) -> None:
                self.interruption = interruption
                self.calls = 0

            def authentication_secrets(self) -> tuple[str, ...]:
                return (
                    f"GerritAccount={secret}",
                    secret,
                )

            def get_json(self, _endpoint: str) -> object:
                self.calls += 1
                raise self.interruption()

        for interruption in (KeyboardInterrupt, SystemExit):
            with (
                self.subTest(interruption=interruption.__name__),
                tempfile.TemporaryDirectory() as tmp,
            ):
                corpus = Path(tmp)
                make_corpus(corpus)
                responses = self.responses_with_secret(secret)
                initial = GerritClient(
                    "https://gerrit.synthetic.invalid",
                    "GerritAccount=unrelated-benign-cookie",
                    opener=self.MappedJSONOpener(responses),
                    sleep=lambda _delay: None,
                    max_attempts=1,
                )
                manifest = export_contexts(
                    initial, corpus, workers=1, resume=False
                )
                tainted_paths = [
                    corpus / entry["path"]
                    for entry in manifest["ownership"]
                    if secret.encode("utf-8")
                    in (corpus / entry["path"]).read_bytes()
                ]
                self.assertTrue(tainted_paths)
                client = InterruptingClient(interruption)

                with self.assertRaises(interruption):
                    export_contexts(
                        client,
                        corpus,
                        workers=1,
                        resume=True,
                    )

                self.assertEqual(1, client.calls)
                self.assert_secret_absent(corpus, secret)
                interrupted_manifest = json.loads(
                    (corpus / "context-manifest.json").read_text(
                        encoding="utf-8"
                    )
                )
                self.assertIsNone(interrupted_manifest["pending_transition"])
                self.assertTrue(
                    all(not path.exists() for path in tainted_paths)
                )

    def test_pre_fetch_cleanup_never_deletes_modified_or_unowned_path(self) -> None:
        secret = "opaque-external-path-cookie-value"

        class NoNetworkClient:
            def __init__(self) -> None:
                self.calls = 0

            def authentication_secrets(self) -> tuple[str, ...]:
                return (secret,)

            def get_json(self, _endpoint: str) -> object:
                self.calls += 1
                raise KeyboardInterrupt()

        for path_kind in ("modified_owned", "unowned"):
            with (
                self.subTest(path_kind=path_kind),
                tempfile.TemporaryDirectory() as tmp,
            ):
                corpus = Path(tmp)
                make_corpus(corpus)
                responses = self.responses_with_secret(secret)
                initial = GerritClient(
                    "https://gerrit.synthetic.invalid",
                    "GerritAccount=unrelated-benign-cookie",
                    opener=self.MappedJSONOpener(responses),
                    sleep=lambda _delay: None,
                    max_attempts=1,
                )
                manifest = export_contexts(
                    initial, corpus, workers=1, resume=False
                )
                if path_kind == "modified_owned":
                    target = next(
                        corpus / entry["path"]
                        for entry in manifest["ownership"]
                        if secret.encode("utf-8")
                        in (corpus / entry["path"]).read_bytes()
                    )
                    target.write_bytes(
                        target.read_bytes() + b"external modification\n"
                    )
                    expected_exception: type[BaseException] = ContextExportError
                else:
                    target = corpus / "context" / "opaque-unowned.json"
                    target.write_text(secret, encoding="utf-8")
                    expected_exception = KeyboardInterrupt
                before = target.read_bytes()
                client = NoNetworkClient()

                with self.assertRaises(expected_exception):
                    export_contexts(
                        client,
                        corpus,
                        workers=1,
                        resume=True,
                    )

                self.assertEqual(before, target.read_bytes())
                expected_calls = 0 if path_kind == "modified_owned" else 1
                self.assertEqual(expected_calls, client.calls)
                interrupted_manifest = json.loads(
                    (corpus / "context-manifest.json").read_text(
                        encoding="utf-8"
                    )
                )
                self.assertIsNone(interrupted_manifest["pending_transition"])


class StandaloneFinalSourceStabilityRegressionTests(unittest.TestCase):
    def test_validator_rechecks_earlier_source_mutated_during_final_replay(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _read_source_regular_file

        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            export_manifest = corpus / "export-manifest.json"
            export_manifest_reads = 0
            mutated = False

            def mutate_after_later_final_source_read(
                corpus_root: Path,
                relative_path: str,
                label: str,
                **kwargs: Any,
            ) -> bytes:
                nonlocal export_manifest_reads, mutated
                data = _read_source_regular_file(
                    corpus_root,
                    relative_path,
                    label,
                    **kwargs,
                )
                if relative_path == "export-manifest.json":
                    export_manifest_reads += 1
                elif (
                    relative_path == "derived/threads.jsonl"
                    and export_manifest_reads == 2
                    and not mutated
                ):
                    export_manifest.write_bytes(
                        export_manifest.read_bytes() + b" "
                    )
                    mutated = True
                return data

            with patch(
                "scripts.gerrit_review_context._read_source_regular_file",
                side_effect=mutate_after_later_final_source_read,
            ):
                report = validate_context_export(corpus)

            self.assertTrue(mutated)
            self.assertEqual(2, export_manifest_reads)
            self.assertFalse(report["valid"], report)
            self.assertIn(
                "source_changed",
                {error["code"] for error in report["errors"]},
            )
            serialized = json.dumps(report)
            self.assertNotIn("export-manifest.json", serialized)
            self.assertNotIn(str(export_manifest), serialized)

    def test_validator_rechecks_every_source_class_after_its_last_snapshot_read(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _load_context_source

        mutations = {
            "export_manifest": lambda corpus: (
                corpus / "export-manifest.json"
            ).write_bytes(
                (corpus / "export-manifest.json").read_bytes() + b" "
            ),
            "derived_comments": lambda corpus: (
                corpus / "derived" / "comments.jsonl"
            ).write_bytes(
                (corpus / "derived" / "comments.jsonl").read_bytes() + b"\n"
            ),
            "unused_raw_bundle": lambda corpus: (
                corpus / "raw" / "hgcc" / "104.json"
            ).write_bytes(
                (corpus / "raw" / "hgcc" / "104.json").read_bytes() + b" "
            ),
        }
        for label, mutate in mutations.items():
            with self.subTest(label=label), tempfile.TemporaryDirectory() as tmp:
                corpus = Path(tmp)
                make_corpus(corpus)
                export_contexts(
                    FakeGerritClient(response_map()), corpus, workers=1
                )
                real_load = _load_context_source
                source_reads = 0
                mutated = False

                def mutate_after_first_snapshot(
                    corpus_root: Path,
                ) -> tuple[list[Any], dict[str, Any]]:
                    nonlocal mutated, source_reads
                    source_reads += 1
                    result = real_load(corpus_root)
                    if not mutated:
                        mutate(corpus)
                        mutated = True
                    return result

                with patch(
                    "scripts.gerrit_review_context._load_context_source",
                    side_effect=mutate_after_first_snapshot,
                ):
                    report = validate_context_export(corpus)

                self.assertTrue(mutated)
                self.assertGreaterEqual(source_reads, 2)
                self.assertFalse(report["valid"], report)
                self.assertIn(
                    "source_changed",
                    {error["code"] for error in report["errors"]},
                )
                serialized = json.dumps(report)
                self.assertNotIn("export-manifest.json", serialized)
                self.assertNotIn("comments.jsonl", serialized)
                self.assertNotIn("104.json", serialized)


class PostSourceReplayGeneratedStateRegressionTests(unittest.TestCase):
    @staticmethod
    def retained_failure_responses() -> dict[str, object]:
        failing = response_map()
        diff_endpoint = next(value for value in failing if "/diff?" in value)
        failing[diff_endpoint] = GerritHTTPError(
            "synthetic retained-evidence failure",
            endpoint=diff_endpoint,
            http_status=503,
            attempts=4,
            reason="http_error",
        )
        return failing

    def test_programmatic_export_rechecks_failed_retained_inode_after_source_replay(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _verify_context_source_snapshot

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            replacement = root / "same-byte-retained-export-replacement"
            make_corpus(corpus)
            first = export_contexts(
                FakeGerritClient(response_map()),
                corpus,
                workers=1,
                base_url="https://old-gerrit.synthetic.invalid",
            )
            retained_item = next(
                item for item in first["requests"] if item["kind"] == "file_diff"
            )
            target = corpus / retained_item["artifact"]
            retained_bytes = target.read_bytes()
            prior_stat = target.stat()
            prior_identity = (prior_stat.st_dev, prior_stat.st_ino)
            real_verify = _verify_context_source_snapshot
            source_replays = 0
            replacement_identity: tuple[int, int] | None = None

            def replace_retained_after_final_source_replay(
                corpus_root: Path,
                expected_requests: list[Any],
                expected_snapshot: dict[str, Any],
            ) -> None:
                nonlocal replacement_identity, source_replays
                real_verify(corpus_root, expected_requests, expected_snapshot)
                source_replays += 1
                if source_replays == 2:
                    replacement.write_bytes(retained_bytes)
                    os.replace(replacement, target)
                    replacement_stat = target.stat()
                    replacement_identity = (
                        replacement_stat.st_dev,
                        replacement_stat.st_ino,
                    )

            with (
                patch(
                    "scripts.gerrit_review_context._verify_context_source_snapshot",
                    side_effect=replace_retained_after_final_source_replay,
                ),
                self.assertRaisesRegex(
                    ContextExportError, "generated|artifact|context|manifest"
                ),
            ):
                export_contexts(
                    FakeGerritClient(self.retained_failure_responses()),
                    corpus,
                    workers=1,
                    resume=True,
                    base_url="https://new-gerrit.synthetic.invalid",
                )

            self.assertEqual(2, source_replays)
            self.assertIsNotNone(replacement_identity)
            assert replacement_identity is not None
            self.assertNotEqual(prior_identity, replacement_identity)
            self.assertEqual(retained_bytes, target.read_bytes())
            final_stat = target.stat()
            self.assertEqual(
                replacement_identity,
                (final_stat.st_dev, final_stat.st_ino),
            )

    def test_validator_rechecks_failed_retained_inode_after_source_replay(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _verify_context_source_snapshot

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            replacement = root / "same-byte-retained-validator-replacement"
            make_corpus(corpus)
            first = export_contexts(
                FakeGerritClient(response_map()),
                corpus,
                workers=1,
                base_url="https://old-gerrit.synthetic.invalid",
            )
            retained_item = next(
                item for item in first["requests"] if item["kind"] == "file_diff"
            )
            target = corpus / retained_item["artifact"]
            retained_bytes = target.read_bytes()
            failed = export_contexts(
                FakeGerritClient(self.retained_failure_responses()),
                corpus,
                workers=1,
                resume=True,
                base_url="https://new-gerrit.synthetic.invalid",
            )
            failed_item = next(
                item
                for item in failed["requests"]
                if item["artifact"] == retained_item["artifact"]
            )
            self.assertEqual("failed", failed_item["status"])
            self.assertIn(
                retained_item["artifact"],
                {entry["path"] for entry in failed["ownership"]},
            )
            real_verify = _verify_context_source_snapshot
            source_replays = 0
            replacement_identity: tuple[int, int] | None = None

            def replace_retained_after_source_replay(
                corpus_root: Path,
                expected_requests: list[Any],
                expected_snapshot: dict[str, Any],
            ) -> None:
                nonlocal replacement_identity, source_replays
                real_verify(corpus_root, expected_requests, expected_snapshot)
                source_replays += 1
                replacement.write_bytes(retained_bytes)
                os.replace(replacement, target)
                replacement_stat = target.stat()
                replacement_identity = (
                    replacement_stat.st_dev,
                    replacement_stat.st_ino,
                )

            with patch(
                "scripts.gerrit_review_context._verify_context_source_snapshot",
                side_effect=replace_retained_after_source_replay,
            ):
                report = validate_context_export(corpus)

            self.assertEqual(1, source_replays)
            self.assertIsNotNone(replacement_identity)
            assert replacement_identity is not None
            self.assertEqual(retained_bytes, target.read_bytes())
            codes = {error["code"] for error in report["errors"]}
            self.assertFalse(report["valid"], report)
            self.assertIn("failed_requests", codes)
            self.assertIn("generated_changed", codes)
            self.assertNotIn("inactive_owned_artifact", codes)
            self.assertNotIn("unexpected_artifact", codes)

    def test_programmatic_export_rechecks_artifact_after_final_source_replay(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _verify_context_source_snapshot

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            replacement = root / "external-final-replay-artifact"
            replacement_bytes = b'{"external":"post-source artifact"}\n'
            make_corpus(corpus)
            real_verify = _verify_context_source_snapshot
            source_replays = 0
            target: Path | None = None
            replacement_identity: tuple[int, int] | None = None

            def replace_after_final_source_replay(
                corpus_root: Path,
                expected_requests: list[Any],
                expected_snapshot: dict[str, Any],
            ) -> None:
                nonlocal replacement_identity, source_replays, target
                real_verify(corpus_root, expected_requests, expected_snapshot)
                source_replays += 1
                if source_replays == 2:
                    target = artifact_path(corpus, expected_requests[0])
                    replacement.write_bytes(replacement_bytes)
                    os.replace(replacement, target)
                    replacement_stat = target.stat()
                    replacement_identity = (
                        replacement_stat.st_dev,
                        replacement_stat.st_ino,
                    )

            with (
                patch(
                    "scripts.gerrit_review_context._verify_context_source_snapshot",
                    side_effect=replace_after_final_source_replay,
                ),
                self.assertRaisesRegex(
                    ContextExportError, "generated|artifact|context|manifest"
                ),
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=False,
                )

            self.assertEqual(2, source_replays)
            self.assertIsNotNone(target)
            self.assertIsNotNone(replacement_identity)
            assert target is not None and replacement_identity is not None
            self.assertEqual(replacement_bytes, target.read_bytes())
            final_stat = target.stat()
            self.assertEqual(
                replacement_identity,
                (final_stat.st_dev, final_stat.st_ino),
            )

    def test_programmatic_export_rechecks_context_root_after_final_source_replay(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _verify_context_source_snapshot

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            context_root = corpus / "context"
            detached = root / "detached-final-replay-context"
            replacement = root / "external-final-replay-context"
            make_corpus(corpus)
            real_verify = _verify_context_source_snapshot
            source_replays = 0
            replacement_identity: tuple[int, int] | None = None

            def replace_root_after_final_source_replay(
                corpus_root: Path,
                expected_requests: list[Any],
                expected_snapshot: dict[str, Any],
            ) -> None:
                nonlocal replacement_identity, source_replays
                real_verify(corpus_root, expected_requests, expected_snapshot)
                source_replays += 1
                if source_replays == 2:
                    shutil.copytree(context_root, replacement)
                    context_root.rename(detached)
                    replacement.rename(context_root)
                    replacement_stat = context_root.stat()
                    replacement_identity = (
                        replacement_stat.st_dev,
                        replacement_stat.st_ino,
                    )

            with (
                patch(
                    "scripts.gerrit_review_context._verify_context_source_snapshot",
                    side_effect=replace_root_after_final_source_replay,
                ),
                self.assertRaisesRegex(
                    ContextExportError, "generated|artifact|context|manifest"
                ),
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=False,
                )

            self.assertEqual(2, source_replays)
            self.assertIsNotNone(replacement_identity)
            assert replacement_identity is not None
            self.assertTrue(detached.is_dir())
            final_stat = context_root.stat()
            self.assertEqual(
                replacement_identity,
                (final_stat.st_dev, final_stat.st_ino),
            )

    def test_validator_rechecks_artifact_after_final_source_replay(self) -> None:
        from scripts.gerrit_review_context import _verify_context_source_snapshot

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            make_corpus(corpus)
            manifest = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            target = corpus / manifest["requests"][0]["artifact"]
            replacement = root / "external-validator-final-replay-artifact"
            replacement_bytes = b'{"external":"validator post-source artifact"}\n'
            real_verify = _verify_context_source_snapshot
            source_replays = 0
            replacement_identity: tuple[int, int] | None = None

            def replace_after_source_replay(
                corpus_root: Path,
                expected_requests: list[Any],
                expected_snapshot: dict[str, Any],
            ) -> None:
                nonlocal replacement_identity, source_replays
                real_verify(corpus_root, expected_requests, expected_snapshot)
                source_replays += 1
                replacement.write_bytes(replacement_bytes)
                os.replace(replacement, target)
                replacement_stat = target.stat()
                replacement_identity = (
                    replacement_stat.st_dev,
                    replacement_stat.st_ino,
                )

            with patch(
                "scripts.gerrit_review_context._verify_context_source_snapshot",
                side_effect=replace_after_source_replay,
            ):
                report = validate_context_export(corpus)

            self.assertEqual(1, source_replays)
            self.assertFalse(report["valid"], report)
            self.assertIsNotNone(replacement_identity)
            assert replacement_identity is not None
            self.assertEqual(replacement_bytes, target.read_bytes())
            final_stat = target.stat()
            self.assertEqual(
                replacement_identity,
                (final_stat.st_dev, final_stat.st_ino),
            )

    def test_validator_rechecks_context_root_after_final_source_replay(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _verify_context_source_snapshot

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            context_root = corpus / "context"
            detached = root / "detached-validator-final-replay-context"
            replacement = root / "external-validator-final-replay-context"
            make_corpus(corpus)
            export_contexts(FakeGerritClient(response_map()), corpus, workers=1)
            real_verify = _verify_context_source_snapshot
            source_replays = 0
            replacement_identity: tuple[int, int] | None = None

            def replace_root_after_source_replay(
                corpus_root: Path,
                expected_requests: list[Any],
                expected_snapshot: dict[str, Any],
            ) -> None:
                nonlocal replacement_identity, source_replays
                real_verify(corpus_root, expected_requests, expected_snapshot)
                source_replays += 1
                shutil.copytree(context_root, replacement)
                context_root.rename(detached)
                replacement.rename(context_root)
                replacement_stat = context_root.stat()
                replacement_identity = (
                    replacement_stat.st_dev,
                    replacement_stat.st_ino,
                )

            with patch(
                "scripts.gerrit_review_context._verify_context_source_snapshot",
                side_effect=replace_root_after_source_replay,
            ):
                report = validate_context_export(corpus)

            self.assertEqual(1, source_replays)
            self.assertFalse(report["valid"], report)
            self.assertIsNotNone(replacement_identity)
            assert replacement_identity is not None
            self.assertTrue(detached.is_dir())
            final_stat = context_root.stat()
            self.assertEqual(
                replacement_identity,
                (final_stat.st_dev, final_stat.st_ino),
            )


class RetainedSourceLedgerRegressionTests(unittest.TestCase):
    @staticmethod
    def alternate_raw_bundle(
        raw_bundle: Path, alternate: Path, marker: str
    ) -> None:
        value = json.loads(raw_bundle.read_text(encoding="utf-8"))
        value["detail"]["revisions"][synthetic_commit(101)][
            "description"
        ] = marker
        write_canonical_json(alternate, value)

    def test_export_does_not_accept_swap_in_raw_description_after_replay(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _load_change_context

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            raw_bundle = corpus / "raw" / "hgcc" / "101.json"
            held = root / "held-original-raw-bundle"
            alternate = root / "alternate-raw-bundle"
            marker = "alternate-description-seen-only-by-reread"
            make_corpus(corpus)
            self.alternate_raw_bundle(raw_bundle, alternate, marker)
            real_load = _load_change_context
            swapped = False

            def swap_only_during_change_context(
                corpus_root: Path,
                request: Any,
                *args: Any,
                **kwargs: Any,
            ) -> dict[str, Any]:
                nonlocal swapped
                if request.change_number != 101:
                    return real_load(corpus_root, request, *args, **kwargs)
                raw_bundle.rename(held)
                alternate.rename(raw_bundle)
                try:
                    result = real_load(corpus_root, request, *args, **kwargs)
                    swapped = True
                    return result
                finally:
                    raw_bundle.rename(alternate)
                    held.rename(raw_bundle)

            with patch(
                "scripts.gerrit_review_context._load_change_context",
                side_effect=swap_only_during_change_context,
            ):
                manifest = export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=False,
                )

            self.assertTrue(swapped)
            item = next(
                item
                for item in manifest["requests"]
                if item["change_number"] == 101
            )
            artifact = json.loads(
                (corpus / item["artifact"]).read_text(encoding="utf-8")
            )
            self.assertEqual(
                "Synthetic patch set 3",
                artifact["change_context"]["patch_set_description"],
            )
            self.assertNotIn(marker, json.dumps(manifest))

    def test_validator_rejects_description_bound_to_swap_in_raw_bundle(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _load_change_context

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            raw_bundle = corpus / "raw" / "hgcc" / "101.json"
            held = root / "held-validator-original-raw-bundle"
            alternate = root / "alternate-validator-raw-bundle"
            marker = "alternate-validator-description-seen-only-by-reread"
            make_corpus(corpus)
            manifest = export_contexts(
                FakeGerritClient(response_map()), corpus, workers=1
            )
            index = next(
                index
                for index, item in enumerate(manifest["requests"])
                if item["change_number"] == 101
            )
            artifact = read_artifact(corpus, manifest, index)
            artifact["change_context"]["patch_set_description"] = marker
            write_digest_consistent_artifact(corpus, manifest, artifact, index)
            self.alternate_raw_bundle(raw_bundle, alternate, marker)
            real_load = _load_change_context
            swapped = False

            def swap_only_during_change_context(
                corpus_root: Path,
                request: Any,
                *args: Any,
                **kwargs: Any,
            ) -> dict[str, Any]:
                nonlocal swapped
                if request.change_number != 101:
                    return real_load(corpus_root, request, *args, **kwargs)
                raw_bundle.rename(held)
                alternate.rename(raw_bundle)
                try:
                    result = real_load(corpus_root, request, *args, **kwargs)
                    swapped = True
                    return result
                finally:
                    raw_bundle.rename(alternate)
                    held.rename(raw_bundle)

            with patch(
                "scripts.gerrit_review_context._load_change_context",
                side_effect=swap_only_during_change_context,
            ):
                report = validate_context_export(corpus)

            self.assertTrue(swapped)
            self.assertFalse(report["valid"], report)


class ProductionAbsoluteDeadlineRegressionTests(unittest.TestCase):
    def test_production_retries_report_outer_attempt_in_error_and_failure_entry(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _safe_failure

        retry_error = GerritHTTPError(
            "synthetic bounded transport failure",
            endpoint="/changes/1",
            attempts=1,
            reason="network_error",
        )
        sleeps: list[float] = []
        client = GerritClient(
            "https://gerrit.synthetic.invalid",
            "GerritAccount=synthetic-cookie",
            sleep=sleeps.append,
            max_attempts=3,
        )
        with (
            patch.object(
                gerrit_review_lib,
                "_run_bounded_transport_process",
                side_effect=retry_error,
            ) as boundary,
            self.assertRaises(GerritHTTPError) as caught,
        ):
            client.get_json("/changes/1")

        self.assertEqual(3, boundary.call_count)
        self.assertEqual([1.0, 2.0], sleeps)
        self.assertEqual(3, caught.exception.attempts)

        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            request = load_context_requests(corpus)[0]
            failure = _safe_failure(
                corpus,
                request,
                caught.exception,
                context=MAX_DIFF_CONTEXT,
                stage="fetch",
            )
        self.assertEqual(3, failure["attempts"])

        class MetadataOpener:
            def open(self, _request: object, timeout: float) -> object:
                del timeout
                raise GerritHTTPError(
                    "synthetic injected-opener failure",
                    endpoint="/changes/1",
                    attempts=17,
                    reason="network_error",
                )

        injected_client = GerritClient(
            "https://gerrit.synthetic.invalid",
            "GerritAccount=synthetic-cookie",
            opener=MetadataOpener(),
            sleep=lambda _delay: None,
            max_attempts=1,
        )
        with self.assertRaises(GerritHTTPError) as injected:
            injected_client.get_json("/changes/1")
        self.assertEqual(17, injected.exception.attempts)

    def test_production_boundary_uses_isolated_python_empty_env_and_stdin_only(
        self,
    ) -> None:
        runner = gerrit_review_lib._run_bounded_transport_process
        real_popen = subprocess.Popen
        captured: dict[str, Any] = {}
        secret = b"opaque-production-transport-stdin-secret"
        probe_code = (
            "import hashlib,json,os,sys;"
            "data=sys.stdin.buffer.read();"
            "sys.stdout.write(json.dumps({"
            "'environment_names':sorted(os.environ),"
            "'stdin_digest':hashlib.sha256(data).hexdigest(),"
            "'stdin_size':len(data)"
            "},sort_keys=True))"
        )

        def capture_and_probe(
            command: tuple[str, ...],
            **kwargs: Any,
        ) -> subprocess.Popen[bytes]:
            captured["command"] = tuple(command)
            captured["environment"] = dict(kwargs["env"])
            captured["stdin"] = kwargs["stdin"]
            captured["stdout"] = kwargs["stdout"]
            captured["stderr"] = kwargs["stderr"]
            captured["close_fds"] = kwargs["close_fds"]
            return real_popen(
                (sys.executable, "-I", "-c", probe_code),
                **kwargs,
            )

        polluted = {
            "SSLKEYLOGFILE": "/tmp/opaque-tls-key-log",
            "AWS_SECRET_ACCESS_KEY": "opaque-aws-secret",
            "PYTHONPATH": "/tmp/opaque-python-injection",
            "LD_PRELOAD": "/tmp/opaque-loader-injection.so",
            "HOME": "/tmp/opaque-home",
            "HTTPS_PROXY": "https://opaque-proxy-credential.invalid",
            "ARBITRARY_PARENT_VALUE": "opaque-arbitrary-value",
        }
        with (
            patch.dict(os.environ, polluted),
            patch.object(
                gerrit_review_lib.subprocess,
                "Popen",
                side_effect=capture_and_probe,
            ),
        ):
            output = runner(
                secret,
                endpoint="/changes/1",
                deadline_seconds=2.0,
            )

        report = json.loads(output)
        self.assertEqual(
            (
                sys.executable,
                "-I",
                os.path.abspath(gerrit_review_lib.__file__),
                "--bounded-gerrit-transport-child",
            ),
            captured["command"],
        )
        self.assertEqual(0, len(captured["environment"]))
        self.assertIs(subprocess.PIPE, captured["stdin"])
        self.assertIs(subprocess.PIPE, captured["stdout"])
        self.assertIs(subprocess.DEVNULL, captured["stderr"])
        self.assertTrue(captured["close_fds"])
        self.assertEqual(len(secret), report["stdin_size"])
        self.assertEqual(hashlib.sha256(secret).hexdigest(), report["stdin_digest"])
        self.assertTrue(
            set(report["environment_names"]).issubset({"LC_CTYPE"})
        )
        self.assertNotIn(secret.decode("ascii"), output.decode("utf-8"))

    def test_default_client_routes_connect_headers_and_body_through_boundary(
        self,
    ) -> None:
        secret = "opaque-process-boundary-cookie"
        client = GerritClient(
            "https://gerrit.synthetic.invalid",
            f"GerritAccount={secret}",
            sleep=lambda _delay: None,
            max_attempts=1,
        )
        # Keep the old in-process implementation offline.  The corrected
        # default path must ignore this opener and enter the bounded process.
        client._opener = _SingleResponseOpener(
            _StreamingHTTPResponse(b")]}'\n{}")
        )
        deadline_error = GerritProtocolError(
            "Gerrit response exceeded the response deadline",
            endpoint="/changes/1",
            attempts=1,
            reason="response_deadline",
        )

        with (
            patch.object(
                gerrit_review_lib,
                "_run_bounded_transport_process",
                create=True,
                side_effect=deadline_error,
            ) as boundary,
            self.assertRaises(GerritProtocolError) as caught,
        ):
            client.get_json("/changes/1")

        self.assertEqual("response_deadline", caught.exception.reason)
        self.assertEqual(1, caught.exception.attempts)
        self.assertNotIn(secret, str(caught.exception))
        boundary.assert_called_once()

    def test_process_boundary_kills_a_child_blocked_before_response(self) -> None:
        runner = getattr(
            gerrit_review_lib, "_run_bounded_transport_process", None
        )
        if runner is None:
            self.fail("production request process boundary is missing")
        secret = "opaque-child-stdin-cookie"
        command = (
            sys.executable,
            "-c",
            (
                "import sys,time;"
                "sys.stdin.buffer.read();"
                "time.sleep(5)"
            ),
        )
        started = time.monotonic()

        with self.assertRaises(GerritProtocolError) as caught:
            runner(
                json.dumps({"cookie": secret}).encode("utf-8"),
                endpoint="/changes/1",
                deadline_seconds=0.1,
                command=command,
            )

        elapsed = time.monotonic() - started
        self.assertLess(elapsed, 1.5)
        self.assertEqual("response_deadline", caught.exception.reason)
        self.assertEqual("/changes/1", caught.exception.endpoint)
        self.assertNotIn(secret, str(caught.exception))


class BoundedCrashRecoveryRegressionTests(unittest.TestCase):
    def test_crash_after_proof_creation_before_identity_manifest_converges(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            real_write = _atomic_write_publication_proof
            interrupted = False

            def interrupt_after_proof_creation(
                corpus_root: Path,
                path: Path,
                value: object,
            ) -> Any:
                nonlocal interrupted
                result = real_write(corpus_root, path, value)
                if not interrupted:
                    interrupted = True
                    raise KeyboardInterrupt
                return result

            with (
                patch(
                    "scripts.gerrit_review_context._atomic_write_publication_proof",
                    side_effect=interrupt_after_proof_creation,
                ),
                self.assertRaises(KeyboardInterrupt),
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=False,
                )

            self.assertTrue(interrupted)
            recovered = export_contexts(
                FakeGerritClient(response_map()),
                corpus,
                workers=1,
                resume=True,
            )
            self.assertIsNone(recovered["pending_transition"])
            self.assertTrue(validate_context_export(corpus)["valid"])

            client = FakeGerritClient({})
            repeated = export_contexts(
                client, corpus, workers=1, resume=True
            )
            self.assertEqual([], client.paths)
            self.assertEqual(recovered, repeated)

    def test_crash_before_manifest_exchange_recovers_one_bounded_stage(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _renameat2

        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            export_contexts(
                FakeGerritClient(response_map()),
                corpus,
                workers=1,
                base_url="https://old-gerrit.synthetic.invalid",
            )
            real_renameat2 = _renameat2
            real_unlink = os.unlink
            interrupted = False

            def interrupt_before_manifest_quarantine(
                old_directory_fd: int,
                old_name: str,
                new_directory_fd: int,
                new_name: str,
                flags: int,
            ) -> None:
                nonlocal interrupted
                if (
                    flags == 1
                    and old_name == "context-manifest.json"
                    and new_name.endswith(".stage.remove")
                    and not interrupted
                ):
                    real_renameat2(
                        old_directory_fd,
                        old_name,
                        new_directory_fd,
                        new_name,
                        flags,
                    )
                    interrupted = True
                    raise KeyboardInterrupt
                real_renameat2(
                    old_directory_fd,
                    old_name,
                    new_directory_fd,
                    new_name,
                    flags,
                )

            def preserve_crash_stage(
                path: Any,
                *args: Any,
                dir_fd: int | None = None,
                **kwargs: Any,
            ) -> None:
                name = os.fspath(path)
                if name.startswith(".context-manifest") and name != (
                    "context-manifest.json"
                ):
                    return
                real_unlink(path, *args, dir_fd=dir_fd, **kwargs)

            with (
                patch(
                    "scripts.gerrit_review_context._renameat2",
                    side_effect=interrupt_before_manifest_quarantine,
                ),
                patch(
                    "scripts.gerrit_review_context.os.unlink",
                    side_effect=preserve_crash_stage,
                ),
                self.assertRaises(KeyboardInterrupt),
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=True,
                    base_url="https://new-gerrit.synthetic.invalid",
                )

            stages = [
                path
                for path in corpus.iterdir()
                if path.name.startswith(".context-manifest")
            ]
            self.assertTrue(interrupted)
            self.assertEqual(2, len(stages))
            self.assertEqual(
                1,
                sum(path.name.endswith(".stage") for path in stages),
            )
            self.assertEqual(
                1,
                sum(path.name.endswith(".stage.remove") for path in stages),
            )

            recovered = export_contexts(
                FakeGerritClient(response_map()),
                corpus,
                workers=1,
                resume=True,
                base_url="https://new-gerrit.synthetic.invalid",
            )
            self.assertEqual([], recovered["failed_requests"])
            self.assertEqual(
                [],
                [
                    path
                    for path in corpus.iterdir()
                    if path.name.startswith(".context-manifest")
                ],
            )
            self.assertTrue(validate_context_export(corpus)["valid"])

    def test_identical_external_manifest_stage_is_never_recovered_or_removed(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _renameat2

        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            make_corpus(corpus)
            export_contexts(
                FakeGerritClient(response_map()),
                corpus,
                workers=1,
                base_url="https://old-gerrit.synthetic.invalid",
            )
            real_renameat2 = _renameat2
            interrupted = False

            def interrupt_before_manifest_quarantine(
                old_directory_fd: int,
                old_name: str,
                new_directory_fd: int,
                new_name: str,
                flags: int,
            ) -> None:
                nonlocal interrupted
                if (
                    flags == 1
                    and old_name == "context-manifest.json"
                    and new_name.endswith(".stage.remove")
                    and not interrupted
                ):
                    interrupted = True
                    raise KeyboardInterrupt
                real_renameat2(
                    old_directory_fd,
                    old_name,
                    new_directory_fd,
                    new_name,
                    flags,
                )

            with (
                patch(
                    "scripts.gerrit_review_context._renameat2",
                    side_effect=interrupt_before_manifest_quarantine,
                ),
                self.assertRaises(KeyboardInterrupt),
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=True,
                    base_url="https://new-gerrit.synthetic.invalid",
                )

            stages = [
                path
                for path in corpus.iterdir()
                if path.name.startswith(".context-manifest")
            ]
            self.assertTrue(interrupted)
            self.assertEqual(1, len(stages))
            stage = stages[0]
            stage_bytes = stage.read_bytes()
            held_original = corpus.parent / "held-tool-created-stage"
            stage.rename(held_original)
            stage.write_bytes(stage_bytes)
            external_stat = stage.stat()
            client = FakeGerritClient(response_map())

            with self.assertRaisesRegex(
                ContextExportError, "manifest|stage|temporary|transaction"
            ):
                export_contexts(
                    client,
                    corpus,
                    workers=1,
                    resume=True,
                    base_url="https://new-gerrit.synthetic.invalid",
                )

            self.assertEqual([], client.paths)
            self.assertEqual(stage_bytes, stage.read_bytes())
            final_stat = stage.stat()
            self.assertEqual(
                (external_stat.st_dev, external_stat.st_ino),
                (final_stat.st_dev, final_stat.st_ino),
            )


class LastMomentExchangeRollbackRegressionTests(unittest.TestCase):
    def test_manifest_exchange_does_not_rollback_external_post_exchange_stage(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _link_fd_noreplace

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            corpus.mkdir()
            target = corpus / "context-manifest.json"
            write_canonical_json(target, {"state": "owned prior"})
            prior_stat = target.stat()
            prior_identity = (prior_stat.st_dev, prior_stat.st_ino)
            prior_digest = hashlib.sha256(target.read_bytes()).hexdigest()
            external = root / "external-post-exchange-stage"
            external_bytes = b'{"external":"preserve at stage"}\n'
            real_link = _link_fd_noreplace
            stage_path: Path | None = None
            external_identity: tuple[int, int] | None = None

            def replace_displaced_after_publication(
                file_fd: int,
                directory_fd: int,
                name: str,
            ) -> None:
                nonlocal external_identity, stage_path
                real_link(file_fd, directory_fd, name)
                if name == target.name and stage_path is None:
                    stage_path = next(
                        path
                        for path in corpus.iterdir()
                        if path.name.startswith(".context-manifest.")
                        and path.name.endswith(".stage")
                    )
                    external.write_bytes(external_bytes)
                    os.replace(external, stage_path)
                    external_stat = stage_path.stat()
                    external_identity = (
                        external_stat.st_dev,
                        external_stat.st_ino,
                    )

            with (
                patch(
                    "scripts.gerrit_review_context._link_fd_noreplace",
                    side_effect=replace_displaced_after_publication,
                ),
                self.assertRaises(OSError),
            ):
                _atomic_write_generated_json(
                    corpus,
                    target,
                    {"state": "tool staged replacement"},
                    authorized_existing=True,
                    expected_existing_digest=prior_digest,
                    expected_existing_identity=prior_identity,
                    allow_identical_unowned=False,
                )

            self.assertIsNotNone(stage_path)
            self.assertIsNotNone(external_identity)
            assert stage_path is not None and external_identity is not None
            self.assertEqual(external_bytes, stage_path.read_bytes())
            final_stage = stage_path.stat()
            self.assertEqual(
                external_identity,
                (final_stage.st_dev, final_stage.st_ino),
            )
            self.assertNotEqual(external_bytes, target.read_bytes())

    def test_target_proof_exchange_does_not_rollback_external_displaced_proof(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _link_fd_noreplace

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            target_path = corpus / "context" / "hgcc" / "owned.json"
            write_canonical_json(target_path, {"state": "owned prior"})
            prior_stat = target_path.stat()
            prior_identity = (prior_stat.st_dev, prior_stat.st_ino)
            prior_digest = hashlib.sha256(target_path.read_bytes()).hexdigest()
            staged_value = {"state": "tool staged replacement"}
            staged_bytes = (
                json.dumps(
                    staged_value,
                    ensure_ascii=False,
                    indent=2,
                    sort_keys=True,
                )
                + "\n"
            ).encode("utf-8")
            target_entry = {
                "path": target_path.relative_to(corpus).as_posix(),
                "digest": hashlib.sha256(staged_bytes).hexdigest(),
            }
            proof = _publication_proof_entry(
                target_entry,
                path_token="b" * 64,
                prior_digest=prior_digest,
                prior_identity=list(prior_identity),
            )
            proof_path = corpus / proof["path"]
            proof_path.write_bytes(staged_bytes)
            proof_stat = proof_path.stat()
            proof["identity"] = [proof_stat.st_dev, proof_stat.st_ino]
            external = root / "external-post-exchange-proof"
            external_bytes = b'{"external":"preserve at proof"}\n'
            external_identity: tuple[int, int] | None = None
            real_link = _link_fd_noreplace
            injected = False

            def replace_displaced_proof_after_publication(
                file_fd: int,
                directory_fd: int,
                name: str,
            ) -> None:
                nonlocal external_identity, injected
                real_link(file_fd, directory_fd, name)
                if (
                    name == target_path.name
                    and not injected
                ):
                    external.write_bytes(external_bytes)
                    os.replace(external, proof_path)
                    external_stat = proof_path.stat()
                    external_identity = (
                        external_stat.st_dev,
                        external_stat.st_ino,
                    )
                    injected = True

            with (
                patch(
                    "scripts.gerrit_review_context._link_fd_noreplace",
                    side_effect=replace_displaced_proof_after_publication,
                ),
                self.assertRaises(OSError),
            ):
                _publish_generated_from_proof(corpus, target_entry, proof)

            self.assertTrue(injected)
            self.assertIsNotNone(external_identity)
            assert external_identity is not None
            self.assertEqual(external_bytes, proof_path.read_bytes())
            final_proof = proof_path.stat()
            self.assertEqual(
                external_identity,
                (final_proof.st_dev, final_proof.st_ino),
            )
            self.assertEqual(staged_bytes, target_path.read_bytes())

    def test_manifest_recovery_does_not_rollback_external_displaced_stage(
        self,
    ) -> None:
        from scripts.gerrit_review_context import (
            _link_fd_noreplace,
            _renameat2,
        )

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            make_corpus(corpus)
            export_contexts(
                FakeGerritClient(response_map()),
                corpus,
                workers=1,
                base_url="https://old-gerrit.synthetic.invalid",
            )
            target = corpus / "context-manifest.json"
            real_link = _link_fd_noreplace
            real_renameat2 = _renameat2
            interrupted = False

            def interrupt_before_quarantine(
                old_directory_fd: int,
                old_name: str,
                new_directory_fd: int,
                new_name: str,
                flags: int,
            ) -> None:
                nonlocal interrupted
                if (
                    flags == 1
                    and old_name == target.name
                    and new_name.endswith(".stage.remove")
                    and not interrupted
                ):
                    interrupted = True
                    raise KeyboardInterrupt
                real_renameat2(
                    old_directory_fd,
                    old_name,
                    new_directory_fd,
                    new_name,
                    flags,
                )

            with (
                patch(
                    "scripts.gerrit_review_context._renameat2",
                    side_effect=interrupt_before_quarantine,
                ),
                self.assertRaises(KeyboardInterrupt),
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=True,
                    base_url="https://new-gerrit.synthetic.invalid",
                )

            stages = [
                path
                for path in corpus.iterdir()
                if path.name.startswith(".context-manifest.")
                and path.name.endswith(".stage")
            ]
            self.assertTrue(interrupted)
            self.assertEqual(1, len(stages))
            stage = stages[0]
            staged_bytes = stage.read_bytes()
            external = root / "external-recovery-stage"
            external_bytes = b'{"external":"preserve during recovery"}\n'
            external_identity: tuple[int, int] | None = None
            injected = False

            def replace_displaced_recovery_stage(
                file_fd: int,
                directory_fd: int,
                name: str,
            ) -> None:
                nonlocal external_identity, injected
                real_link(file_fd, directory_fd, name)
                if (
                    name == target.name
                    and not injected
                ):
                    external.write_bytes(external_bytes)
                    os.replace(external, stage)
                    external_stat = stage.stat()
                    external_identity = (
                        external_stat.st_dev,
                        external_stat.st_ino,
                    )
                    injected = True

            client = FakeGerritClient(response_map())
            with (
                patch(
                    "scripts.gerrit_review_context._link_fd_noreplace",
                    side_effect=replace_displaced_recovery_stage,
                ),
                self.assertRaises(ContextExportError),
            ):
                export_contexts(
                    client,
                    corpus,
                    workers=1,
                    resume=True,
                    base_url="https://new-gerrit.synthetic.invalid",
                )

            self.assertTrue(injected)
            self.assertIsNotNone(external_identity)
            assert external_identity is not None
            self.assertEqual([], client.paths)
            self.assertEqual(external_bytes, stage.read_bytes())
            final_stage = stage.stat()
            self.assertEqual(
                external_identity,
                (final_stage.st_dev, final_stage.st_ino),
            )
            self.assertEqual(staged_bytes, target.read_bytes())

    def test_manifest_exchange_does_not_rollback_fresh_external_stage_inode(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _renameat2

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            corpus.mkdir()
            target = corpus / "context-manifest.json"
            write_canonical_json(target, {"state": "owned prior"})
            prior_bytes = target.read_bytes()
            prior_stat = target.stat()
            prior_identity = (prior_stat.st_dev, prior_stat.st_ino)
            prior_digest = hashlib.sha256(prior_bytes).hexdigest()
            staged_bytes = (
                json.dumps(
                    {"state": "tool staged replacement"},
                    ensure_ascii=False,
                    indent=2,
                    sort_keys=True,
                )
                + "\n"
            ).encode("utf-8")
            external = root / "opaque-external-manifest-stage"
            real_renameat2 = _renameat2
            stage_path: Path | None = None
            external_identity: tuple[int, int] | None = None

            def replace_stage_at_exchange_boundary(
                old_directory_fd: int,
                old_name: str,
                new_directory_fd: int,
                new_name: str,
                flags: int,
            ) -> None:
                nonlocal external_identity, stage_path
                if (
                    flags == 1
                    and old_name == target.name
                    and new_name.endswith(".stage.remove")
                    and stage_path is None
                ):
                    stage_path = corpus / new_name.removesuffix(".remove")
                    external.write_bytes(stage_path.read_bytes())
                    os.replace(external, stage_path)
                    external_stat = stage_path.stat()
                    external_identity = (
                        external_stat.st_dev,
                        external_stat.st_ino,
                    )
                real_renameat2(
                    old_directory_fd,
                    old_name,
                    new_directory_fd,
                    new_name,
                    flags,
                )

            with (
                patch(
                    "scripts.gerrit_review_context._renameat2",
                    side_effect=replace_stage_at_exchange_boundary,
                ),
                self.assertRaises(OSError),
            ):
                _atomic_write_generated_json(
                    corpus,
                    target,
                    {"state": "tool staged replacement"},
                    authorized_existing=True,
                    expected_existing_digest=prior_digest,
                    expected_existing_identity=prior_identity,
                    allow_identical_unowned=False,
                )

            self.assertIsNotNone(stage_path)
            self.assertIsNotNone(external_identity)
            assert stage_path is not None and external_identity is not None
            self.assertEqual(prior_bytes, target.read_bytes())
            final_target = target.stat()
            self.assertEqual(
                prior_identity,
                (final_target.st_dev, final_target.st_ino),
            )
            self.assertTrue(stage_path.exists())
            self.assertEqual(staged_bytes, stage_path.read_bytes())
            final_stage = stage_path.stat()
            self.assertEqual(
                external_identity,
                (final_stage.st_dev, final_stage.st_ino),
            )

    def test_target_proof_exchange_does_not_rollback_fresh_external_proof_inode(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _renameat2

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            target_path = corpus / "context" / "hgcc" / "owned.json"
            write_canonical_json(target_path, {"state": "owned prior"})
            prior_bytes = target_path.read_bytes()
            prior_stat = target_path.stat()
            prior_identity = (prior_stat.st_dev, prior_stat.st_ino)
            prior_digest = hashlib.sha256(prior_bytes).hexdigest()
            staged_value = {"state": "tool staged replacement"}
            staged_bytes = (
                json.dumps(
                    staged_value,
                    ensure_ascii=False,
                    indent=2,
                    sort_keys=True,
                )
                + "\n"
            ).encode("utf-8")
            target_entry = {
                "path": target_path.relative_to(corpus).as_posix(),
                "digest": hashlib.sha256(staged_bytes).hexdigest(),
            }
            proof = _publication_proof_entry(
                target_entry,
                path_token="a" * 64,
                prior_digest=prior_digest,
                prior_identity=list(prior_identity),
            )
            proof_path = corpus / proof["path"]
            proof_path.write_bytes(staged_bytes)
            proof_stat = proof_path.stat()
            proof["identity"] = [proof_stat.st_dev, proof_stat.st_ino]
            external = root / "opaque-external-proof"
            real_renameat2 = _renameat2
            external_identity: tuple[int, int] | None = None
            injected = False

            def replace_proof_at_exchange_boundary(
                old_directory_fd: int,
                old_name: str,
                new_directory_fd: int,
                new_name: str,
                flags: int,
            ) -> None:
                nonlocal external_identity, injected
                if (
                    flags == 1
                    and old_name == target_path.name
                    and new_name == f"!!remove-proof-{'a' * 64}.tmp"
                    and not injected
                ):
                    external.write_bytes(proof_path.read_bytes())
                    os.replace(external, proof_path)
                    external_stat = proof_path.stat()
                    external_identity = (
                        external_stat.st_dev,
                        external_stat.st_ino,
                    )
                    injected = True
                real_renameat2(
                    old_directory_fd,
                    old_name,
                    new_directory_fd,
                    new_name,
                    flags,
                )

            with (
                patch(
                    "scripts.gerrit_review_context._renameat2",
                    side_effect=replace_proof_at_exchange_boundary,
                ),
                self.assertRaises(OSError),
            ):
                _publish_generated_from_proof(corpus, target_entry, proof)

            self.assertTrue(injected)
            self.assertIsNotNone(external_identity)
            assert external_identity is not None
            self.assertEqual(prior_bytes, target_path.read_bytes())
            final_target = target_path.stat()
            self.assertEqual(
                prior_identity,
                (final_target.st_dev, final_target.st_ino),
            )
            self.assertTrue(proof_path.exists())
            self.assertEqual(staged_bytes, proof_path.read_bytes())
            final_proof = proof_path.stat()
            self.assertEqual(
                external_identity,
                (final_proof.st_dev, final_proof.st_ino),
            )

    def test_manifest_recovery_does_not_rollback_fresh_external_crash_stage_inode(
        self,
    ) -> None:
        from scripts.gerrit_review_context import _renameat2

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            make_corpus(corpus)
            export_contexts(
                FakeGerritClient(response_map()),
                corpus,
                workers=1,
                base_url="https://old-gerrit.synthetic.invalid",
            )
            target = corpus / "context-manifest.json"
            prior_bytes = target.read_bytes()
            prior_stat = target.stat()
            prior_identity = (prior_stat.st_dev, prior_stat.st_ino)
            real_renameat2 = _renameat2
            interrupted = False

            def interrupt_before_manifest_quarantine(
                old_directory_fd: int,
                old_name: str,
                new_directory_fd: int,
                new_name: str,
                flags: int,
            ) -> None:
                nonlocal interrupted
                if (
                    flags == 1
                    and old_name == target.name
                    and new_name.endswith(".stage.remove")
                    and not interrupted
                ):
                    interrupted = True
                    raise KeyboardInterrupt()
                real_renameat2(
                    old_directory_fd,
                    old_name,
                    new_directory_fd,
                    new_name,
                    flags,
                )

            with (
                patch(
                    "scripts.gerrit_review_context._renameat2",
                    side_effect=interrupt_before_manifest_quarantine,
                ),
                self.assertRaises(KeyboardInterrupt),
            ):
                export_contexts(
                    FakeGerritClient(response_map()),
                    corpus,
                    workers=1,
                    resume=True,
                    base_url="https://new-gerrit.synthetic.invalid",
                )

            stages = [
                path
                for path in corpus.iterdir()
                if path.name.startswith(".context-manifest.")
                and path.name.endswith(".stage")
            ]
            self.assertTrue(interrupted)
            self.assertEqual(1, len(stages))
            stage = stages[0]
            staged_bytes = stage.read_bytes()
            external = root / "opaque-external-crash-stage"
            external_identity: tuple[int, int] | None = None
            injected = False

            def replace_crash_stage_at_exchange_boundary(
                old_directory_fd: int,
                old_name: str,
                new_directory_fd: int,
                new_name: str,
                flags: int,
            ) -> None:
                nonlocal external_identity, injected
                if (
                    flags == 1
                    and old_name == target.name
                    and new_name == f"{stage.name}.remove"
                    and not injected
                ):
                    external.write_bytes(staged_bytes)
                    os.replace(external, stage)
                    external_stat = stage.stat()
                    external_identity = (
                        external_stat.st_dev,
                        external_stat.st_ino,
                    )
                    injected = True
                real_renameat2(
                    old_directory_fd,
                    old_name,
                    new_directory_fd,
                    new_name,
                    flags,
                )

            client = FakeGerritClient(response_map())
            with (
                patch(
                    "scripts.gerrit_review_context._renameat2",
                    side_effect=replace_crash_stage_at_exchange_boundary,
                ),
                self.assertRaises(ContextExportError),
            ):
                export_contexts(
                    client,
                    corpus,
                    workers=1,
                    resume=True,
                    base_url="https://new-gerrit.synthetic.invalid",
                )

            self.assertTrue(injected)
            self.assertIsNotNone(external_identity)
            assert external_identity is not None
            self.assertEqual([], client.paths)
            self.assertEqual(prior_bytes, target.read_bytes())
            final_target = target.stat()
            self.assertEqual(
                prior_identity,
                (final_target.st_dev, final_target.st_ino),
            )
            self.assertEqual(staged_bytes, stage.read_bytes())
            final_stage = stage.stat()
            self.assertEqual(
                external_identity,
                (final_stage.st_dev, final_stage.st_ino),
            )


class HTTPClientFramingRegressionTests(unittest.TestCase):
    class BytesSocket:
        def __init__(self, response_bytes: bytes) -> None:
            self.response_bytes = response_bytes

        def makefile(self, *_args: Any, **_kwargs: Any) -> io.BytesIO:
            return io.BytesIO(self.response_bytes)

    class RawResponseOpener:
        def __init__(self, response_bytes: bytes) -> None:
            self.response_bytes = response_bytes
            self.calls = 0

        def open(
            self, _request: urllib.request.Request, timeout: float
        ) -> http.client.HTTPResponse:
            del timeout
            self.calls += 1
            response = http.client.HTTPResponse(
                HTTPClientFramingRegressionTests.BytesSocket(
                    self.response_bytes
                )
            )
            response.begin()
            return response

    def test_raw_chunked_response_with_content_length_is_rejected_once(
        self,
    ) -> None:
        secret = "opaque-ambiguous-raw-framing-secret"
        body = b")]}'\n{\"value\":\"" + secret.encode("ascii") + b"\"}"
        response_bytes = (
            b"HTTP/1.1 200 OK\r\n"
            b"Transfer-Encoding: chunked\r\n"
            + f"Content-Length: {len(body)}\r\n".encode("ascii")
            + b"Content-Type: application/json\r\n\r\n"
            + f"{len(body):X}\r\n".encode("ascii")
            + body
            + b"\r\n0\r\n\r\n"
        )
        opener = self.RawResponseOpener(response_bytes)
        client = GerritClient(
            "https://gerrit.synthetic.invalid",
            "GerritAccount=synthetic-cookie",
            opener=opener,
            sleep=lambda _delay: None,
            max_attempts=3,
        )

        with self.assertRaises(GerritProtocolError) as caught:
            client.get_json("/changes/1")

        self.assertEqual(1, opener.calls)
        self.assertEqual(1, caught.exception.attempts)
        self.assertEqual("malformed_framing", caught.exception.reason)
        self.assertNotIn(secret, str(caught.exception))

    def test_injected_response_with_both_framing_headers_is_rejected_unread(
        self,
    ) -> None:
        secret = "opaque-ambiguous-injected-framing-secret"
        body = b")]}'\n{\"value\":\"" + secret.encode("ascii") + b"\"}"
        response = _StreamingHTTPResponse(
            body,
            content_lengths=(str(len(body)),),
            transfer_encodings=("chunked",),
        )
        opener = _SingleResponseOpener(response)
        client = GerritClient(
            "https://gerrit.synthetic.invalid",
            "GerritAccount=synthetic-cookie",
            opener=opener,
            sleep=lambda _delay: None,
            max_attempts=3,
        )

        with self.assertRaises(GerritProtocolError) as caught:
            client.get_json("/changes/1")

        self.assertEqual(1, opener.calls)
        self.assertEqual(1, caught.exception.attempts)
        self.assertEqual("malformed_framing", caught.exception.reason)
        self.assertEqual([], response.read1_sizes)
        self.assertEqual(0, response.bytes_returned)
        self.assertNotIn(secret, str(caught.exception))

    def test_truncated_chunked_response_retries_then_reports_safe_metadata(
        self,
    ) -> None:
        secret = "opaque-truncated-chunk-secret"
        partial = b")]}'\n{\"value\":\"" + secret.encode("ascii")
        response_bytes = (
            b"HTTP/1.1 200 OK\r\n"
            b"Transfer-Encoding: chunked\r\n"
            b"Content-Type: application/json\r\n\r\n"
            + f"{len(partial) + 7:X}\r\n".encode("ascii")
            + partial
        )
        opener = self.RawResponseOpener(response_bytes)
        client = GerritClient(
            "https://gerrit.synthetic.invalid",
            "GerritAccount=synthetic-cookie",
            opener=opener,
            sleep=lambda _delay: None,
            max_attempts=3,
        )

        with self.assertRaises(GerritProtocolError) as caught:
            client.get_json("/changes/1")

        self.assertEqual(3, opener.calls)
        self.assertEqual("/changes/1", caught.exception.endpoint)
        self.assertEqual(3, caught.exception.attempts)
        self.assertEqual("response_truncated", caught.exception.reason)
        self.assertNotIn(secret, str(caught.exception))

    def test_fixed_content_length_premature_eof_retries_as_truncation(
        self,
    ) -> None:
        body = b"secret"
        self.assertEqual(6, len(body))
        response_bytes = (
            b"HTTP/1.1 200 OK\r\n"
            b"Content-Length: 100\r\n"
            b"Content-Type: application/json\r\n\r\n"
            + body
        )
        opener = self.RawResponseOpener(response_bytes)
        client = GerritClient(
            "https://gerrit.synthetic.invalid",
            "GerritAccount=synthetic-cookie",
            opener=opener,
            sleep=lambda _delay: None,
            max_attempts=3,
        )

        with self.assertRaises(GerritProtocolError) as caught:
            client.get_json("/changes/1")

        self.assertEqual(3, opener.calls)
        self.assertEqual("/changes/1", caught.exception.endpoint)
        self.assertEqual(3, caught.exception.attempts)
        self.assertEqual("response_truncated", caught.exception.reason)
        self.assertNotIn(body.decode("ascii"), str(caught.exception))

    def test_malformed_chunk_size_is_protocol_failure_without_retry(self) -> None:
        secret = "opaque-malformed-chunk-secret"
        response_bytes = (
            b"HTTP/1.1 200 OK\r\n"
            b"Transfer-Encoding: chunked\r\n\r\n"
            b"not-a-hex-size\r\n"
            + secret.encode("ascii")
            + b"\r\n"
        )
        opener = self.RawResponseOpener(response_bytes)
        client = GerritClient(
            "https://gerrit.synthetic.invalid",
            "GerritAccount=synthetic-cookie",
            opener=opener,
            sleep=lambda _delay: None,
            max_attempts=3,
        )

        with self.assertRaises(GerritProtocolError) as caught:
            client.get_json("/changes/1")

        self.assertEqual(1, opener.calls)
        self.assertEqual("/changes/1", caught.exception.endpoint)
        self.assertEqual(1, caught.exception.attempts)
        self.assertEqual("malformed_framing", caught.exception.reason)
        self.assertNotIn(secret, str(caught.exception))

    def test_context_failure_manifest_preserves_safe_protocol_reason(self) -> None:
        reasons = (
            "response_deadline",
            "response_too_large",
            "invalid_content_length",
        )
        for reason in reasons:
            with self.subTest(reason=reason), tempfile.TemporaryDirectory() as tmp:
                corpus = Path(tmp)
                make_corpus(corpus)
                responses = response_map()
                diff_path = next(path for path in responses if "/diff?" in path)
                responses[diff_path] = GerritProtocolError(
                    "opaque protocol response bytes must not persist",
                    endpoint=diff_path,
                    attempts=2,
                    reason=reason,
                )

                manifest = export_contexts(
                    FakeGerritClient(responses),
                    corpus,
                    workers=1,
                    resume=False,
                )

                failure = next(
                    item
                    for item in manifest["failed_requests"]
                    if item["change_number"] == 101
                )
                self.assertEqual(reason, failure["reason"])
                self.assertEqual(2, failure["attempts"])
                self.assertNotIn(
                    "opaque protocol response bytes", json.dumps(manifest)
                )


if __name__ == "__main__":
    unittest.main()
