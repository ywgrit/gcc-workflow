#!/usr/bin/env python3
"""Shared Gerrit REST helpers for the private review corpus tools."""

from __future__ import annotations

import http.client
import ipaddress
import json
import math
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from typing import Any


XSSI_PREFIX = b")]}'"
RETRYABLE_HTTP_STATUSES = {429, 500, 502, 503, 504}
# Gerrit DiffInfo responses can contain many changed hunks and surrounding
# source.  A 64 MiB wire-body ceiling is conservative for those legitimate
# review responses while still bounding one authenticated request.
_MAX_GERRIT_RESPONSE_BYTES = 64 * 1024 * 1024
_GERRIT_RESPONSE_READ_CHUNK_BYTES = 64 * 1024
_GERRIT_RESPONSE_DEADLINE_SECONDS = 120.0
_MAX_TRANSPORT_REQUEST_BYTES = 1024 * 1024
_MAX_TRANSPORT_CONTROL_BYTES = 1024
_TRANSPORT_CHILD_ARGUMENT = "--bounded-gerrit-transport-child"
FORBIDDEN_AUTH_FIELDS = frozenset(
    {
        "access_token",
        "authorization",
        "cookie",
        "gerrit_cookie",
        "http_password",
        "password",
        "proxy_authorization",
        "refresh_token",
        "set_cookie",
        "x_auth_token",
    }
)
_AUTH_HEADER_RE = re.compile(
    r"(?i)\b(authorization|proxy-authorization|cookie|set-cookie)\s*[:=]\s*([^\r\n]+)"
)
_COOKIE_PAIR_RE = re.compile(
    r"(?i)\b(gerritaccount|gerrit_cookie|jsessionid|xsrf_token)\s*=\s*([^\s;,]+)"
)
_BEARER_RE = re.compile(r"(?i)\bbearer\s+[a-z0-9._~+/=-]+")
_CONTENT_LENGTH_RE = re.compile(r"[0-9]+")
# Short bare cookie values are too collision-prone for substring matching.
_MIN_DISTINCT_BARE_SECRET_LENGTH = 16
_HEX_DIGITS = frozenset("0123456789abcdefABCDEF")
_UNSAFE_ESCAPED_URL_BYTES = frozenset(
    {*range(0x21), 0x7F, ord("\\"), ord("/"), ord("?"), ord("#")}
)


class GerritError(RuntimeError):
    """Base error for review-corpus operations."""

    def __init__(
        self,
        message: str,
        *,
        endpoint: str | None = None,
        http_status: int | None = None,
        attempts: int | None = None,
        reason: str | None = None,
    ) -> None:
        super().__init__(message)
        self.endpoint = endpoint
        self.http_status = http_status
        self.attempts = attempts
        self.reason = reason


class GerritAuthError(GerritError):
    """Authentication is missing or expired."""


class GerritHTTPError(GerritError):
    """A non-retryable Gerrit HTTP request failed."""


class GerritProtocolError(GerritError):
    """Gerrit returned a response that does not match its REST protocol."""


class RejectRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Never forward an authenticated Gerrit request through a redirect."""

    def redirect_request(
        self,
        req: urllib.request.Request,
        fp: Any,
        code: int,
        msg: str,
        headers: Any,
        newurl: str,
    ) -> urllib.request.Request:
        original = urllib.parse.urlsplit(req.full_url)
        endpoint = original.path + (f"?{original.query}" if original.query else "")
        raise GerritHTTPError(
            "Gerrit refused an HTTP redirect",
            endpoint=endpoint,
            http_status=code,
            reason="redirect",
        )


def redact_authentication_material(
    value: object, *, secrets: tuple[str, ...] = ()
) -> str:
    """Return a diagnostic string with credential-shaped material removed."""
    text = str(value)
    for secret in sorted((item for item in secrets if item), key=len, reverse=True):
        text = text.replace(secret, "<redacted>")
    text = _AUTH_HEADER_RE.sub(lambda match: f"{match.group(1)}: <redacted>", text)
    text = _COOKIE_PAIR_RE.sub(lambda match: f"{match.group(1)}=<redacted>", text)
    return _BEARER_RE.sub("Bearer <redacted>", text)


def contains_authentication_material(value: object) -> bool:
    """Conservatively detect authentication fields or values in JSON data."""
    if isinstance(value, dict):
        for key, child in value.items():
            normalized = str(key).strip().lower().replace("-", "_")
            if normalized in FORBIDDEN_AUTH_FIELDS:
                return True
            if contains_authentication_material(child):
                return True
        return False
    if isinstance(value, list):
        return any(contains_authentication_material(child) for child in value)
    if isinstance(value, str):
        header_matches = _AUTH_HEADER_RE.finditer(value)
        if any(match.group(2).strip().lower() != "<redacted>" for match in header_matches):
            return True
        cookie_matches = _COOKIE_PAIR_RE.finditer(value)
        if any(match.group(2).strip().lower() != "<redacted>" for match in cookie_matches):
            return True
        return bool(_BEARER_RE.search(value))
    return False


def authentication_secret_fragments(cookie: str) -> tuple[str, ...]:
    """Return exact live cookie fragments for in-memory persistence checks."""
    candidates: set[str] = set()
    stripped_cookie = cookie.strip()
    if stripped_cookie:
        candidates.add(stripped_cookie)
    for part in cookie.split(";"):
        pair = part.strip()
        if not pair:
            continue
        candidates.add(pair)
        if "=" in pair:
            _name, value = pair.split("=", 1)
            if len(value) >= _MIN_DISTINCT_BARE_SECRET_LENGTH:
                candidates.add(value)
    return tuple(sorted(candidates, key=lambda item: (-len(item), item)))


def contains_exact_secret(value: object, secrets: tuple[str, ...]) -> bool:
    """Return whether JSON-shaped data contains an exact known secret fragment."""
    if isinstance(value, dict):
        return any(
            contains_exact_secret(key, secrets)
            or contains_exact_secret(child, secrets)
            for key, child in value.items()
        )
    if isinstance(value, list):
        return any(contains_exact_secret(child, secrets) for child in value)
    if isinstance(value, str):
        return any(secret and secret in value for secret in secrets)
    return False


def contains_forbidden_authentication_field(value: object) -> bool:
    """Detect authentication field names without interpreting untrusted text."""
    if isinstance(value, dict):
        for key, child in value.items():
            normalized = str(key).strip().lower().replace("-", "_")
            if normalized in FORBIDDEN_AUTH_FIELDS:
                return True
            if contains_forbidden_authentication_field(child):
                return True
    elif isinstance(value, list):
        return any(contains_forbidden_authentication_field(child) for child in value)
    return False


def _reject_nonstandard_json_constant(_value: str) -> None:
    raise ValueError("JSON contains a non-standard numeric constant")


def _parse_finite_json_float(value: str) -> float:
    parsed = float(value)
    if not math.isfinite(parsed):
        raise ValueError("JSON number exceeds the finite float range")
    return parsed


def _reject_duplicate_json_members(
    members: list[tuple[str, Any]],
) -> dict[str, Any]:
    parsed: dict[str, Any] = {}
    for name, value in members:
        if name in parsed:
            raise ValueError("JSON object contains a duplicate member")
        parsed[name] = value
    return parsed


def strict_json_loads(value: str | bytes | bytearray) -> Any:
    """Parse standard JSON without extensions or duplicate object members."""
    return json.loads(
        value,
        object_pairs_hook=_reject_duplicate_json_members,
        parse_constant=_reject_nonstandard_json_constant,
        parse_float=_parse_finite_json_float,
    )


def parse_gerrit_json(body: bytes) -> Any:
    """Parse Gerrit's XSSI-prefixed JSON response."""
    if not body.startswith(XSSI_PREFIX):
        raise GerritProtocolError("Gerrit response is missing the XSSI prefix")
    newline = body.find(b"\n")
    if newline < 0:
        raise GerritProtocolError("Gerrit response has no JSON payload")
    try:
        return strict_json_loads(body[newline + 1 :].decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise GerritProtocolError("Gerrit returned invalid JSON") from exc


def _query_contains_authentication_key(query: str) -> bool:
    return any(
        key.strip().lower().replace("-", "_") in FORBIDDEN_AUTH_FIELDS
        for key, _query_value in urllib.parse.parse_qsl(
            query, keep_blank_values=True
        )
    )


def _fragment_contains_authentication_key(fragment: str) -> bool:
    if _query_contains_authentication_key(fragment):
        return True
    if "?" not in fragment:
        return False
    _route, query = fragment.split("?", 1)
    return _query_contains_authentication_key(query)


def _raw_url_authority_contains_userinfo(value: str) -> bool:
    authority_start: int | None = None
    if value.startswith("//"):
        authority_start = 2
    else:
        scheme = re.match(r"^[A-Za-z][A-Za-z0-9+.-]*://", value)
        if scheme is not None:
            authority_start = scheme.end()
    if authority_start is None:
        return False
    authority = re.split(r"[/?#]", value[authority_start:], maxsplit=1)[0]
    return "@" in authority


def _browser_http_authority_contains_userinfo(value: str) -> bool:
    normalized = re.sub(r"[\t\r\n]", "", value.strip())
    scheme = re.match(r"(?i)^https?:", normalized)
    if scheme is None:
        if re.match(r"^[\\/]{2,}", normalized) is None:
            return False
        remainder = normalized
    else:
        remainder = normalized[scheme.end() :]
    remainder = remainder.replace("\\", "/").lstrip("/")
    authority = re.split(r"[/?#]", remainder, maxsplit=1)[0]
    return "@" in authority


def url_contains_authentication_material(value: str) -> bool:
    """Inspect URL structure without scanning ordinary URL text or values."""
    if _browser_http_authority_contains_userinfo(value):
        return True
    try:
        parsed = urllib.parse.urlsplit(value)
    except ValueError:
        query = value.split("?", 1)[1].split("#", 1)[0] if "?" in value else ""
        fragment = value.split("#", 1)[1] if "#" in value else ""
        return _raw_url_authority_contains_userinfo(
            value
        ) or _query_contains_authentication_key(
            query
        ) or _fragment_contains_authentication_key(fragment)
    return bool(
        parsed.username is not None
        or parsed.password is not None
        or _query_contains_authentication_key(parsed.query)
        or _fragment_contains_authentication_key(parsed.fragment)
    )


def quote_path_segment(value: str | int) -> str:
    """Encode one Gerrit REST path segment without preserving slashes."""
    return urllib.parse.quote(str(value), safe="")


def is_retryable_status(status: int) -> bool:
    return status in RETRYABLE_HTTP_STATUSES


def _response_header_values(response: Any, name: str) -> list[object]:
    """Read all instances of one response header across supported clients."""
    headers = getattr(response, "headers", None)
    if headers is None:
        return []
    try:
        get_all = getattr(headers, "get_all", None)
        if callable(get_all):
            values = get_all(name)
            if values is None:
                return []
            return list(values) if isinstance(values, (list, tuple)) else [values]
        items = getattr(headers, "items", None)
        if callable(items):
            matches: list[object] = []
            for key, value in items():
                if isinstance(key, str) and key.lower() == name.lower():
                    if isinstance(value, (list, tuple)):
                        matches.extend(value)
                    else:
                        matches.append(value)
            if matches:
                return matches
        get = getattr(headers, "get", None)
        value = get(name) if callable(get) else None
        return [] if value is None else [value]
    except Exception:
        return [None]


def _response_content_length(
    response: Any, *, endpoint: str, attempt: int
) -> int | None:
    """Return one unambiguous decimal Content-Length, when present."""
    transfer_encodings = _response_header_values(response, "Transfer-Encoding")
    values = _response_header_values(response, "Content-Length")
    if transfer_encodings and values:
        raise GerritProtocolError(
            "Gerrit returned ambiguous HTTP response framing",
            endpoint=endpoint,
            attempts=attempt,
            reason="malformed_framing",
        )
    if not values:
        return None
    if len(values) != 1 or not isinstance(values[0], str):
        raise GerritProtocolError(
            "Gerrit returned an invalid Content-Length",
            endpoint=endpoint,
            attempts=attempt,
            reason="invalid_content_length",
        )
    value = values[0].strip()
    if _CONTENT_LENGTH_RE.fullmatch(value) is None:
        raise GerritProtocolError(
            "Gerrit returned an invalid Content-Length",
            endpoint=endpoint,
            attempts=attempt,
            reason="invalid_content_length",
        )
    try:
        return int(value)
    except ValueError:
        raise GerritProtocolError(
            "Gerrit returned an invalid Content-Length",
            endpoint=endpoint,
            attempts=attempt,
            reason="invalid_content_length",
        ) from None


def _set_response_socket_timeout(response: Any, timeout: float) -> None:
    """Apply a body-read timeout to urllib's underlying HTTP socket."""
    fp = getattr(response, "fp", None)
    raw = getattr(fp, "raw", None)
    candidates = (
        getattr(raw, "_sock", None),
        getattr(fp, "_sock", None),
        getattr(response, "_sock", None),
        response,
    )
    for candidate in candidates:
        setter = getattr(candidate, "settimeout", None)
        if callable(setter):
            setter(timeout)
            return


def _incomplete_read_is_malformed(exc: http.client.IncompleteRead) -> bool:
    current: BaseException | None = exc
    while current is not None:
        if isinstance(current, (ValueError, http.client.LineTooLong)):
            return True
        current = current.__cause__ or current.__context__
    return False


def _normalize_safe_percent_escapes(path: str) -> str:
    """Uppercase valid path escapes and reject encoded URL delimiters."""
    normalized: list[str] = []
    index = 0
    while index < len(path):
        character = path[index]
        if character != "%":
            normalized.append(character)
            index += 1
            continue
        if (
            index + 2 >= len(path)
            or path[index + 1] not in _HEX_DIGITS
            or path[index + 2] not in _HEX_DIGITS
        ):
            raise ValueError("base_url path has a malformed percent escape")
        escaped = path[index + 1 : index + 3]
        if int(escaped, 16) in _UNSAFE_ESCAPED_URL_BYTES:
            raise ValueError("base_url path has an unsafe percent escape")
        normalized.append(f"%{escaped.upper()}")
        index += 3
    return "".join(normalized)


def normalize_https_base_url(base_url: str) -> str:
    """Validate and normalize one credential-free HTTPS Gerrit base URL."""
    if not isinstance(base_url, str) or not base_url:
        raise ValueError("base_url must be a nonempty HTTPS URL")
    if "\\" in base_url or any(
        ord(character) <= 0x20 or ord(character) == 0x7F
        for character in base_url
    ):
        raise ValueError("base_url contains unsafe URL characters")
    try:
        parsed = urllib.parse.urlsplit(base_url)
        if "%" in parsed.netloc:
            raise ValueError("base_url authority cannot contain percent escapes")
        hostname = parsed.hostname
        port = parsed.port
    except ValueError as exc:
        raise ValueError("base_url is malformed") from exc
    if (
        parsed.scheme != "https"
        or not parsed.netloc
        or not hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query
        or parsed.fragment
        or parsed.netloc.endswith(":")
        or (port is not None and port < 1)
    ):
        raise ValueError("base_url must use HTTPS without authentication data")

    bracketed_host = parsed.netloc.startswith("[")
    if bracketed_host:
        closing_bracket = parsed.netloc.find("]")
        authority_suffix = parsed.netloc[closing_bracket + 1 :]
        if closing_bracket < 0 or (
            authority_suffix
            and re.fullmatch(r":[0-9]+", authority_suffix) is None
        ):
            raise ValueError("base_url has malformed text after a bracketed host")
    elif "[" in parsed.netloc or "]" in parsed.netloc:
        raise ValueError("base_url has malformed host brackets")

    normalized_host = hostname.lower()
    if bracketed_host:
        try:
            normalized_host = ipaddress.IPv6Address(normalized_host).compressed
        except ipaddress.AddressValueError as exc:
            raise ValueError("base_url has a malformed bracketed host") from exc
        normalized_host = f"[{normalized_host}]"
    elif ":" in normalized_host:
        raise ValueError("base_url IPv6 hosts must use brackets")
    normalized_authority = normalized_host
    if port is not None and port != 443:
        normalized_authority += f":{port}"
    normalized_path = _normalize_safe_percent_escapes(parsed.path).rstrip("/")
    return urllib.parse.urlunsplit(
        ("https", normalized_authority, normalized_path, "", "")
    )


def _transport_child_environment() -> dict[str, str]:
    """Return the deterministic empty environment for the transport child."""
    return {}


def _run_bounded_transport_process(
    request_payload: bytes,
    *,
    endpoint: str,
    deadline_seconds: float,
    command: tuple[str, ...] | None = None,
) -> bytes:
    """Run one complete HTTP exchange behind a killable wall-clock boundary."""
    if len(request_payload) > _MAX_TRANSPORT_REQUEST_BYTES:
        raise GerritProtocolError(
            "Gerrit request metadata exceeds the byte limit",
            endpoint=endpoint,
            attempts=1,
            reason="protocol_error",
        )
    if command is None:
        command = (
            sys.executable,
            "-I",
            os.path.abspath(__file__),
            _TRANSPORT_CHILD_ARGUMENT,
        )
    deadline = time.monotonic() + deadline_seconds
    try:
        process = subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            env=_transport_child_environment(),
            close_fds=True,
        )
    except OSError as exc:
        raise GerritHTTPError(
            "Gerrit request transport could not start",
            endpoint=endpoint,
            attempts=1,
            reason="network_error",
        ) from exc
    remaining = deadline - time.monotonic()
    try:
        if remaining <= 0:
            raise subprocess.TimeoutExpired(command, deadline_seconds)
        output, _stderr = process.communicate(
            input=request_payload, timeout=remaining
        )
    except subprocess.TimeoutExpired:
        process.kill()
        try:
            process.communicate(timeout=1.0)
        except subprocess.TimeoutExpired:
            process.kill()
        raise GerritProtocolError(
            "Gerrit response exceeded the response deadline",
            endpoint=endpoint,
            attempts=1,
            reason="response_deadline",
        ) from None
    if process.returncode != 0:
        raise GerritHTTPError(
            "Gerrit request transport failed",
            endpoint=endpoint,
            attempts=1,
            reason="network_error",
        )
    if len(output) > _MAX_GERRIT_RESPONSE_BYTES + _MAX_TRANSPORT_CONTROL_BYTES:
        raise GerritProtocolError(
            "Gerrit response exceeds the byte limit",
            endpoint=endpoint,
            attempts=1,
            reason="response_too_large",
        )
    return output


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
        normalized_base_url = normalize_https_base_url(base_url)
        if not cookie.strip():
            raise GerritAuthError("Gerrit cookie is empty")
        if max_attempts < 1:
            raise ValueError("max_attempts must be at least 1")
        if (
            isinstance(timeout, bool)
            or not isinstance(timeout, (int, float))
            or not math.isfinite(timeout)
            or timeout <= 0
        ):
            raise ValueError("timeout must be a positive finite number")

        self.base_url = normalized_base_url
        self._cookie = cookie
        self._production_transport = opener is None
        self._opener = opener or urllib.request.build_opener(RejectRedirectHandler())
        self._sleep = sleep
        self.max_attempts = max_attempts
        self.timeout = timeout

    def authentication_secrets(self) -> tuple[str, ...]:
        """Expose exact in-memory fragments only to the persistence guard."""
        return authentication_secret_fragments(self._cookie)

    def _get_production_response_body(self, path: str) -> bytes:
        request_payload = json.dumps(
            {
                "base_url": self.base_url,
                "path": path,
                "cookie": self._cookie,
                "timeout": float(self.timeout),
            },
            allow_nan=False,
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("ascii")
        output = _run_bounded_transport_process(
            request_payload,
            endpoint=path,
            deadline_seconds=_GERRIT_RESPONSE_DEADLINE_SECONDS,
        )
        if not output:
            raise GerritProtocolError(
                "Gerrit request transport returned no result",
                endpoint=path,
                reason="protocol_error",
            )
        tag, payload = output[:1], output[1:]
        if tag == b"S":
            if len(payload) > _MAX_GERRIT_RESPONSE_BYTES:
                raise GerritProtocolError(
                    "Gerrit response exceeds the byte limit",
                    endpoint=path,
                    reason="response_too_large",
                )
            return payload
        if tag == b"A":
            status = int(payload) if payload.isdigit() else None
            raise GerritAuthError(
                "Gerrit authentication failed",
                endpoint=path,
                http_status=status,
                reason="authentication",
            )
        if tag == b"H":
            status = int(payload) if payload.isdigit() else None
            raise GerritHTTPError(
                "Gerrit request failed with an HTTP status",
                endpoint=path,
                http_status=status,
                reason="http_error",
            )
        if tag == b"R":
            status = int(payload) if payload.isdigit() else None
            raise GerritHTTPError(
                "Gerrit refused an HTTP redirect",
                endpoint=path,
                http_status=status,
                reason="redirect",
            )
        if tag == b"T":
            raise GerritHTTPError(
                "Gerrit request timed out",
                endpoint=path,
                reason="network_timeout",
            )
        if tag == b"N":
            raise GerritHTTPError(
                "Gerrit request failed: network error",
                endpoint=path,
                reason="network_error",
            )
        if tag == b"P":
            try:
                reason = payload.decode("ascii")
            except UnicodeError:
                reason = "protocol_error"
            if reason not in {
                "invalid_content_length",
                "malformed_framing",
                "protocol_error",
                "response_deadline",
                "response_truncated",
                "response_too_large",
            }:
                reason = "protocol_error"
            raise GerritProtocolError(
                "Gerrit returned an invalid response",
                endpoint=path,
                reason=reason,
            )
        raise GerritProtocolError(
            "Gerrit request transport returned an invalid result",
            endpoint=path,
            reason="protocol_error",
        )

    def _read_response_body(
        self,
        response: Any,
        *,
        endpoint: str,
        attempt: int,
        deadline: float,
    ) -> bytes:
        """Stream one response within byte and monotonic body-read bounds."""
        content_length = _response_content_length(
            response, endpoint=endpoint, attempt=attempt
        )
        byte_limit = _MAX_GERRIT_RESPONSE_BYTES
        if content_length is not None and content_length > byte_limit:
            raise GerritProtocolError(
                "Gerrit response exceeds the byte limit",
                endpoint=endpoint,
                attempts=attempt,
                reason="response_too_large",
            )

        reader = getattr(response, "read1", None)
        if not callable(reader):
            prebuffered_body = getattr(response, "body", None)
            if isinstance(prebuffered_body, bytes):
                if time.monotonic() >= deadline:
                    raise GerritProtocolError(
                        "Gerrit response exceeded the response deadline",
                        endpoint=endpoint,
                        attempts=attempt,
                        reason="response_deadline",
                    )
                if len(prebuffered_body) > byte_limit:
                    raise GerritProtocolError(
                        "Gerrit response exceeds the byte limit",
                        endpoint=endpoint,
                        attempts=attempt,
                        reason="response_too_large",
                    )
                if (
                    content_length is not None
                    and len(prebuffered_body) != content_length
                ):
                    raise GerritProtocolError(
                        (
                            "Gerrit response framing was truncated"
                            if len(prebuffered_body) < content_length
                            else "Gerrit response does not match Content-Length"
                        ),
                        endpoint=endpoint,
                        attempts=attempt,
                        reason=(
                            "response_truncated"
                            if len(prebuffered_body) < content_length
                            else "invalid_content_length"
                        ),
                    )
                return prebuffered_body
            reader = getattr(response, "read", None)
        if not callable(reader):
            raise GerritProtocolError(
                "Gerrit response body is unreadable",
                endpoint=endpoint,
                attempts=attempt,
                reason="protocol_error",
            )

        body = bytearray()
        while True:
            remaining_time = deadline - time.monotonic()
            if remaining_time <= 0:
                raise GerritProtocolError(
                    "Gerrit response exceeded the response deadline",
                    endpoint=endpoint,
                    attempts=attempt,
                    reason="response_deadline",
                )
            read_timeout = min(float(self.timeout), remaining_time)
            # Keep the injected-response compatibility path bounded per I/O.
            # HTTPResponse.read1 may perform additional framing reads; the
            # default production path therefore relies on the killable parent
            # process boundary for the absolute whole-request deadline.
            _set_response_socket_timeout(response, read_timeout)
            read_size = min(
                _GERRIT_RESPONSE_READ_CHUNK_BYTES,
                byte_limit + 1 - len(body),
            )
            if read_size <= 0:
                raise GerritProtocolError(
                    "Gerrit response exceeds the byte limit",
                    endpoint=endpoint,
                    attempts=attempt,
                    reason="response_too_large",
                )
            try:
                chunk = reader(read_size)
            except http.client.IncompleteRead as exc:
                malformed = _incomplete_read_is_malformed(exc)
                raise GerritProtocolError(
                    (
                        "Gerrit response has malformed HTTP framing"
                        if malformed
                        else "Gerrit response framing was truncated"
                    ),
                    endpoint=endpoint,
                    attempts=attempt,
                    reason=(
                        "malformed_framing"
                        if malformed
                        else "response_truncated"
                    ),
                ) from None
            except http.client.LineTooLong:
                raise GerritProtocolError(
                    "Gerrit response has malformed HTTP framing",
                    endpoint=endpoint,
                    attempts=attempt,
                    reason="malformed_framing",
                ) from None
            except TimeoutError:
                if remaining_time <= self.timeout:
                    raise GerritProtocolError(
                        "Gerrit response exceeded the response deadline",
                        endpoint=endpoint,
                        attempts=attempt,
                        reason="response_deadline",
                    ) from None
                raise
            if time.monotonic() >= deadline:
                raise GerritProtocolError(
                    "Gerrit response exceeded the response deadline",
                    endpoint=endpoint,
                    attempts=attempt,
                    reason="response_deadline",
                )
            if not isinstance(chunk, bytes):
                raise GerritProtocolError(
                    "Gerrit response body is invalid",
                    endpoint=endpoint,
                    attempts=attempt,
                    reason="protocol_error",
                )
            if len(chunk) > read_size:
                raise GerritProtocolError(
                    "Gerrit response exceeds the byte limit",
                    endpoint=endpoint,
                    attempts=attempt,
                    reason="response_too_large",
                )
            if not chunk:
                break
            body.extend(chunk)
            if content_length is not None and len(body) > content_length:
                raise GerritProtocolError(
                    "Gerrit response does not match Content-Length",
                    endpoint=endpoint,
                    attempts=attempt,
                    reason="invalid_content_length",
                )
            if len(body) > byte_limit:
                raise GerritProtocolError(
                    "Gerrit response exceeds the byte limit",
                    endpoint=endpoint,
                    attempts=attempt,
                    reason="response_too_large",
                )

        if content_length is not None and len(body) != content_length:
            raise GerritProtocolError(
                "Gerrit response framing was truncated",
                endpoint=endpoint,
                attempts=attempt,
                reason="response_truncated",
            )
        return bytes(body)

    def get_json(self, path: str) -> Any:
        if not path.startswith("/"):
            path = "/" + path
        url = self.base_url + path

        for attempt in range(1, self.max_attempts + 1):
            response_deadline = (
                time.monotonic() + _GERRIT_RESPONSE_DEADLINE_SECONDS
            )
            try:
                if self._production_transport:
                    body = self._get_production_response_body(path)
                else:
                    request = urllib.request.Request(
                        url,
                        method="GET",
                        headers={
                            "Accept": "application/json",
                            "Cookie": self._cookie,
                            "User-Agent": (
                                "gcc-workflow-agents-gerrit-review-export/1"
                            ),
                        },
                    )
                    with self._opener.open(
                        request,
                        timeout=min(
                            float(self.timeout),
                            _GERRIT_RESPONSE_DEADLINE_SECONDS,
                        ),
                    ) as response:
                        body = self._read_response_body(
                            response,
                            endpoint=path,
                            attempt=attempt,
                            deadline=response_deadline,
                        )
                return parse_gerrit_json(body)
            except GerritError as exc:
                if exc.endpoint is None:
                    exc.endpoint = path
                if self._production_transport:
                    exc.attempts = attempt
                elif exc.attempts is None:
                    exc.attempts = attempt
                if (
                    isinstance(exc, GerritHTTPError)
                    and attempt < self.max_attempts
                    and (
                        (
                            isinstance(exc.http_status, int)
                            and is_retryable_status(exc.http_status)
                        )
                        or exc.reason in {"network_error", "network_timeout"}
                    )
                ):
                    self._sleep(float(2 ** (attempt - 1)))
                    continue
                if (
                    isinstance(exc, GerritProtocolError)
                    and exc.reason == "response_truncated"
                    and attempt < self.max_attempts
                ):
                    self._sleep(float(2 ** (attempt - 1)))
                    continue
                raise
            except urllib.error.HTTPError as exc:
                if exc.code in {401, 403}:
                    raise GerritAuthError(
                        f"Gerrit authentication failed with HTTP {exc.code} for {path}",
                        endpoint=path,
                        http_status=exc.code,
                        attempts=attempt,
                        reason="authentication",
                    ) from None
                if is_retryable_status(exc.code) and attempt < self.max_attempts:
                    self._sleep(float(2 ** (attempt - 1)))
                    continue
                raise GerritHTTPError(
                    f"Gerrit GET {path} failed with HTTP {exc.code}",
                    endpoint=path,
                    http_status=exc.code,
                    attempts=attempt,
                    reason="http_error",
                ) from None
            except TimeoutError:
                if attempt < self.max_attempts:
                    self._sleep(float(2 ** (attempt - 1)))
                    continue
                raise GerritHTTPError(
                    f"Gerrit GET {path} timed out",
                    endpoint=path,
                    attempts=attempt,
                    reason="network_timeout",
                ) from None
            except urllib.error.URLError as exc:
                if attempt < self.max_attempts:
                    self._sleep(float(2 ** (attempt - 1)))
                    continue
                is_timeout = isinstance(exc.reason, TimeoutError)
                raise GerritHTTPError(
                    (
                        f"Gerrit GET {path} timed out"
                        if is_timeout
                        else f"Gerrit GET {path} failed: network error"
                    ),
                    endpoint=path,
                    attempts=attempt,
                    reason="network_timeout" if is_timeout else "network_error",
                ) from exc
            except OSError:
                if attempt < self.max_attempts:
                    self._sleep(float(2 ** (attempt - 1)))
                    continue
                raise GerritHTTPError(
                    f"Gerrit GET {path} failed: network error",
                    endpoint=path,
                    attempts=attempt,
                    reason="network_error",
                ) from None

        raise AssertionError("retry loop exhausted without returning or raising")


def _transport_child_main() -> int:
    """Perform one authenticated request; the parent owns the hard deadline."""
    request_bytes = sys.stdin.buffer.read(_MAX_TRANSPORT_REQUEST_BYTES + 1)
    if len(request_bytes) > _MAX_TRANSPORT_REQUEST_BYTES:
        return 2
    try:
        value = strict_json_loads(request_bytes.decode("ascii"))
    except (UnicodeError, ValueError):
        return 2
    if not isinstance(value, dict) or set(value) != {
        "base_url",
        "path",
        "cookie",
        "timeout",
    }:
        return 2
    base_url = value.get("base_url")
    path = value.get("path")
    cookie = value.get("cookie")
    timeout = value.get("timeout")
    if (
        not isinstance(base_url, str)
        or normalize_https_base_url(base_url) != base_url
        or not isinstance(path, str)
        or not path.startswith("/")
        or url_contains_authentication_material(path)
        or not isinstance(cookie, str)
        or not cookie.strip()
        or not isinstance(timeout, (int, float))
        or isinstance(timeout, bool)
        or not math.isfinite(timeout)
        or timeout <= 0
    ):
        return 2

    opener = urllib.request.build_opener(RejectRedirectHandler())
    request = urllib.request.Request(
        base_url + path,
        method="GET",
        headers={
            "Accept": "application/json",
            "Cookie": cookie,
            "User-Agent": "gcc-workflow-agents-gerrit-review-export/1",
        },
    )
    client = GerritClient(
        base_url,
        cookie,
        opener=opener,
        max_attempts=1,
        timeout=float(timeout),
    )
    deadline = time.monotonic() + _GERRIT_RESPONSE_DEADLINE_SECONDS
    try:
        with opener.open(
            request,
            timeout=min(float(timeout), _GERRIT_RESPONSE_DEADLINE_SECONDS),
        ) as response:
            body = client._read_response_body(
                response,
                endpoint=path,
                attempt=1,
                deadline=deadline,
            )
    except urllib.error.HTTPError as exc:
        tag = b"A" if exc.code in {401, 403} else b"H"
        sys.stdout.buffer.write(tag + str(exc.code).encode("ascii"))
    except GerritHTTPError as exc:
        if exc.reason == "redirect":
            status = str(exc.http_status or "").encode("ascii")
            sys.stdout.buffer.write(b"R" + status)
        else:
            sys.stdout.buffer.write(b"N")
    except GerritProtocolError as exc:
        reason = exc.reason or "protocol_error"
        if reason not in {
            "invalid_content_length",
            "malformed_framing",
            "protocol_error",
            "response_deadline",
            "response_truncated",
            "response_too_large",
        }:
            reason = "protocol_error"
        sys.stdout.buffer.write(b"P" + reason.encode("ascii"))
    except TimeoutError:
        sys.stdout.buffer.write(b"T")
    except urllib.error.URLError as exc:
        sys.stdout.buffer.write(
            b"T" if isinstance(exc.reason, TimeoutError) else b"N"
        )
    except OSError:
        sys.stdout.buffer.write(b"N")
    except BaseException:
        sys.stdout.buffer.write(b"Pprotocol_error")
    else:
        sys.stdout.buffer.write(b"S" + body)
    sys.stdout.buffer.flush()
    return 0


if __name__ == "__main__":
    if sys.argv[1:] != [_TRANSPORT_CHILD_ARGUMENT]:
        raise SystemExit(2)
    raise SystemExit(_transport_child_main())
