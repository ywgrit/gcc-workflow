#!/usr/bin/env python3
"""Shared Gerrit REST helpers for the private review corpus tools."""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from typing import Any


XSSI_PREFIX = b")]}'"
RETRYABLE_HTTP_STATUSES = {429, 500, 502, 503, 504}


class GerritError(RuntimeError):
    """Base error for review-corpus operations."""


class GerritAuthError(GerritError):
    """Authentication is missing or expired."""


class GerritHTTPError(GerritError):
    """A non-retryable Gerrit HTTP request failed."""


class GerritProtocolError(GerritError):
    """Gerrit returned a response that does not match its REST protocol."""


def parse_gerrit_json(body: bytes) -> Any:
    """Parse Gerrit's XSSI-prefixed JSON response."""
    if not body.startswith(XSSI_PREFIX):
        raise GerritProtocolError("Gerrit response is missing the XSSI prefix")
    newline = body.find(b"\n")
    if newline < 0:
        raise GerritProtocolError("Gerrit response has no JSON payload")
    try:
        return json.loads(body[newline + 1 :].decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise GerritProtocolError("Gerrit returned invalid JSON") from exc


def quote_path_segment(value: str | int) -> str:
    """Encode one Gerrit REST path segment without preserving slashes."""
    return urllib.parse.quote(str(value), safe="")


def is_retryable_status(status: int) -> bool:
    return status in RETRYABLE_HTTP_STATUSES


class GerritClient:
    """Small read-only Gerrit JSON client with bounded transient retries."""

    def __init__(
        self,
        base_url: str,
        cookie: str,
        *,
        opener: Any | None = None,
        sleep: Callable[[float], None] = time.sleep,
        max_attempts: int = 4,
        timeout: float = 60.0,
    ) -> None:
        if not base_url.startswith(("http://", "https://")):
            raise ValueError("base_url must use HTTP or HTTPS")
        if not cookie.strip():
            raise GerritAuthError("Gerrit cookie is empty")
        if max_attempts < 1:
            raise ValueError("max_attempts must be at least 1")

        self.base_url = base_url.rstrip("/")
        self._cookie = cookie
        self._opener = opener or urllib.request.build_opener()
        self._sleep = sleep
        self.max_attempts = max_attempts
        self.timeout = timeout

    def get_json(self, path: str) -> Any:
        if not path.startswith("/"):
            path = "/" + path
        url = self.base_url + path

        for attempt in range(1, self.max_attempts + 1):
            request = urllib.request.Request(
                url,
                method="GET",
                headers={
                    "Accept": "application/json",
                    "Cookie": self._cookie,
                    "User-Agent": "gcc-workflow-agents-gerrit-review-export/1",
                },
            )
            try:
                with self._opener.open(request, timeout=self.timeout) as response:
                    return parse_gerrit_json(response.read())
            except urllib.error.HTTPError as exc:
                if exc.code in {401, 403}:
                    raise GerritAuthError(
                        f"Gerrit authentication failed with HTTP {exc.code} for {path}"
                    ) from None
                if is_retryable_status(exc.code) and attempt < self.max_attempts:
                    self._sleep(float(2 ** (attempt - 1)))
                    continue
                raise GerritHTTPError(
                    f"Gerrit GET {path} failed with HTTP {exc.code}"
                ) from None
            except urllib.error.URLError as exc:
                if attempt < self.max_attempts:
                    self._sleep(float(2 ** (attempt - 1)))
                    continue
                raise GerritHTTPError(f"Gerrit GET {path} failed: network error") from exc

        raise AssertionError("retry loop exhausted without returning or raising")
