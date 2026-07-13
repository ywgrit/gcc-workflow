#!/usr/bin/env python3
"""Export bounded review-time context for substantive Gerrit review roots."""

from __future__ import annotations

import argparse
import ctypes
import fcntl
import hashlib
import json
import os
import re
import stat
import sys
import threading
from collections import Counter
from concurrent.futures import Future, ThreadPoolExecutor, as_completed
from contextlib import contextmanager
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterable, Iterator
from urllib.parse import urlsplit

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.gerrit_review_lib import (
    GerritClient,
    GerritError,
    GerritHTTPError,
    authentication_secret_fragments,
    contains_authentication_material,
    contains_exact_secret,
    contains_forbidden_authentication_field,
    normalize_https_base_url,
    quote_path_segment,
    redact_authentication_material,
    strict_json_loads,
    url_contains_authentication_material,
)
from scripts.analyze_gerrit_reviews import build_threads, normalize_bundle


SCHEMA_VERSION = 1
ALLOWED_PROJECTS = ("hgcc", "hgcc-plugin")
DEFAULT_BASE_URL = "https://gerrit.hygon.cn"
MAX_DIFF_CONTEXT = 50
MAX_WORKERS = 4
_MAX_SOURCE_RANGE_LINES = 10_000
_DIFF_MISSING_SOURCE_ERROR = (
    "Gerrit DiffInfo skips a substantive source line or range"
)
_MAX_COOKIE_INPUT_BYTES = 64 * 1024
SPECIAL_KINDS = {
    "/COMMIT_MSG": "commit_message",
    "/PATCHSET_LEVEL": "patchset",
    "/CHANGE_MESSAGE": "patchset",
}
SOURCE_LOCATION_FIELDS = (
    "line",
    "range",
    "side",
    "parent",
    "commit_id",
    "unresolved",
    "updated",
)
COMMENT_PROVENANCE_OPTIONAL_FIELDS = SOURCE_LOCATION_FIELDS + ("in_reply_to",)
SOURCE_REQUIRED_FIELDS = frozenset(
    {
        "root_id",
        "source_kind",
        "file",
        "patch_set",
        "comment_ids",
        "message_digests",
        "comments",
    }
)
SOURCE_OPTIONAL_FIELDS = frozenset(
    {
        *SOURCE_LOCATION_FIELDS,
        "last_patch_set",
        "last_updated",
        "resolved",
        "outcome",
        "change_status",
    }
)
_COMMIT_ID_RE = re.compile(r"^[0-9a-f]{40}$", re.IGNORECASE)
_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_PROC_SELF_FD_RE = re.compile(r"^/proc/self/fd/([0-9]+)$")
_PUBLICATION_PROOF_NAME_RE = re.compile(r"^!!proof-[0-9a-f]{64}\.json$")
_MANIFEST_STAGE_RE = re.compile(
    r"^\.context-manifest\."
    r"([0-9]+)-([0-9]+)\.([0-9]+)-([0-9]+)\."
    r"([0-9a-f]{64})\.([0-9a-f]{64})\.stage$"
)
_MANIFEST_TIMESTAMP_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
DIFF_CHANGE_TYPES = frozenset(
    {"ADDED", "MODIFIED", "DELETED", "RENAMED", "COPIED", "REWRITE"}
)
DIFF_INTRALINE_STATUSES = frozenset({"OK", "ERROR", "TIMEOUT", "FAILURE"})
FILE_STATUSES = frozenset({"A", "D", "R", "C", "W"})
REQUEST_STATUSES = frozenset(
    {"completed", "resumed", "failed", "permanent", "resumed_permanent"}
)
SUCCESS_REQUEST_STATUSES = frozenset({"completed", "resumed"})
PERMANENT_REQUEST_STATUSES = frozenset({"permanent", "resumed_permanent"})
PERMANENT_EVIDENCE_FIELDS = frozenset(
    {
        "schema_version",
        "gerrit_origin",
        "artifact_key",
        "project",
        "change_number",
        "patch_set",
        "file",
        "kind",
        "comparison_parent",
        "raw_revision_digest",
        "source_digest",
        "source_root_ids",
        "endpoint",
        "http_status",
        "attempts",
        "reason",
    }
)
SUCCESS_ARTIFACT_FIELDS = frozenset(
    {
        "schema_version",
        "gerrit_origin",
        "artifact_key",
        "project",
        "change_number",
        "patch_set",
        "file",
        "kind",
        "endpoint",
        "source_digest",
        "sources",
        "payload",
        "change_context",
    }
)
EXPORT_MANIFEST_FIELDS = frozenset(
    {
        "schema_version",
        "base_url",
        "projects",
        "started_at",
        "completed_at",
        "expected_changes",
        "completed_changes",
        "resumed_changes",
        "failed_changes",
        "listed_changes",
        "project_counts",
        "endpoint_counts",
    }
)
EXPORT_LISTED_CHANGE_FIELDS = frozenset(
    {"project", "change_number", "updated", "reported_inline_comments"}
)
EXPORT_PROJECT_COUNT_FIELDS = frozenset({"expected", "completed", "failed"})
EXPORT_ENDPOINT_COUNT_FIELDS = frozenset(
    {
        "review_messages",
        "inline_comments",
        "robot_comments",
        "reported_inline_comments",
    }
)
RAW_BUNDLE_FIELDS = frozenset(
    {
        "schema_version",
        "exported_at",
        "change",
        "detail",
        "comments",
        "robot_comments",
    }
)
SOURCE_SNAPSHOT_FIELDS = frozenset(
    {"digest", "export_manifest", "raw_bundles", "comments", "threads"}
)
SOURCE_FILE_DIGEST_FIELDS = frozenset({"path", "digest"})
SOURCE_COLLECTION_DIGEST_FIELDS = frozenset({"count", "digest"})
SOURCE_JSONL_DIGEST_FIELDS = frozenset({"path", "count", "digest"})
OWNERSHIP_ENTRY_FIELDS = frozenset({"path", "digest"})
PUBLICATION_PROOF_FIELDS = frozenset(
    {"path", "digest", "identity", "prior_digest", "prior_identity"}
)
TRANSITION_ENTRY_FIELDS = frozenset({"path", "digest", "identity"})
TRANSITION_FIELDS = frozenset({"id", "prior", "target", "removals", "proof"})
MANIFEST_FIELDS = frozenset(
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
    }
)
FAILURE_EXTRA_FIELDS = frozenset(
    {
        "endpoint",
        "attempts",
        "http_status",
        "stage",
        "reason",
        "error_type",
        "message",
    }
)


class ContextExportError(RuntimeError):
    """Context inputs or outputs violate the approved export contract."""

    def __init__(
        self,
        message: str,
        *,
        endpoint: str | None = None,
        attempts: int | None = None,
        reason: str | None = None,
    ) -> None:
        super().__init__(message)
        self.endpoint = endpoint
        self.attempts = attempts
        self.reason = reason


class _ManifestValidationError(ContextExportError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message, reason=code)
        self.code = code


class _GeneratedWriteError(OSError):
    """A generated-file write failed, with whether publication already occurred."""

    def __init__(self, message: str, *, published: bool) -> None:
        super().__init__(message)
        self.published = published


class _StagedPublicationProof:
    """One anonymous staged inode that is linked only after manifest binding."""

    def __init__(
        self,
        directory_fd: int,
        file_fd: int,
        name: str,
        digest: str,
        identity: tuple[int, int],
    ) -> None:
        self._directory_fd = directory_fd
        self._file_fd = file_fd
        self._name = name
        self._digest = digest
        self.identity = identity
        self._published = False
        self._closed = False

    def __iter__(self) -> Iterable[int]:
        return iter(self.identity)

    def publish(self) -> None:
        if self._closed or self._published:
            raise OSError("publication staging inode is not publishable")
        _link_fd_noreplace(self._file_fd, self._directory_fd, self._name)
        path_stat = os.stat(
            self._name,
            dir_fd=self._directory_fd,
            follow_symlinks=False,
        )
        digest, identity = _stable_fd_digest(self._file_fd)
        if (
            digest != self._digest
            or _inode_identity(identity) != self.identity
            or _inode_identity(path_stat) != self.identity
        ):
            raise OSError("publication staging link changed identity")
        os.fsync(self._directory_fd)
        self._published = True

    def close(self) -> None:
        if self._closed:
            return
        os.close(self._file_fd)
        os.close(self._directory_fd)
        self._closed = True

    def __del__(self) -> None:
        try:
            self.close()
        except OSError:
            pass


@dataclass(frozen=True)
class ContextRequest:
    """One unique Gerrit patch-set/location context request."""

    project: str
    change_number: int
    patch_set: int
    file: str
    kind: str
    comparison_parent: int | None
    sources: tuple[dict[str, Any], ...]
    source_digest: str

    @property
    def key(self) -> tuple[str, int, int, str, int | None]:
        return (
            self.project,
            self.change_number,
            self.patch_set,
            self.file,
            self.comparison_parent,
        )

    @property
    def artifact_key(self) -> str:
        base = (
            f"{self.project}:{self.change_number}:{self.patch_set}:"
            f"{quote_path_segment(self.file)}"
        )
        if self.comparison_parent is not None:
            return f"{base}:parent={self.comparison_parent}"
        return base


class _DeduplicatingReadClient:
    """Share only GETs with multiple dependents and release them after use."""

    def __init__(self, client: Any, endpoint_counts: Counter[str]) -> None:
        self._client = client
        self._remaining = {
            endpoint: count
            for endpoint, count in endpoint_counts.items()
            if count > 1
        }
        self._results: dict[str, Future[Any]] = {}
        self._lock = threading.Lock()

    def get_json(self, endpoint: str) -> Any:
        with self._lock:
            if endpoint not in self._remaining:
                shared_result = None
                leader = False
            else:
                shared_result = self._results.get(endpoint)
                leader = shared_result is None
                if shared_result is None:
                    shared_result = Future()
                    self._results[endpoint] = shared_result

        if shared_result is None:
            return self._client.get_json(endpoint)

        try:
            if leader:
                try:
                    value = self._client.get_json(endpoint)
                except BaseException as exc:
                    shared_result.set_exception(exc)
                else:
                    shared_result.set_result(value)
            return shared_result.result()
        finally:
            with self._lock:
                remaining = self._remaining[endpoint] - 1
                if remaining:
                    self._remaining[endpoint] = remaining
                else:
                    del self._remaining[endpoint]
                    del self._results[endpoint]


def utc_now() -> str:
    return (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def _parse_manifest_timestamp(value: object) -> datetime | None:
    if not isinstance(value, str) or _MANIFEST_TIMESTAMP_RE.fullmatch(value) is None:
        return None
    try:
        parsed = datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return None
    return parsed.replace(tzinfo=timezone.utc)


def canonical_json_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        allow_nan=False,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def sha256_json(value: object) -> str:
    return hashlib.sha256(canonical_json_bytes(value)).hexdigest()


def _strict_json_equal(actual: object, expected: object) -> bool:
    return type(actual) is type(expected) and actual == expected


def _generated_json_bytes(value: object) -> bytes:
    return (
        json.dumps(
            value,
            allow_nan=False,
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        )
        + "\n"
    ).encode("utf-8")


def _generated_json_digest(value: object) -> str:
    return hashlib.sha256(_generated_json_bytes(value)).hexdigest()


def _stable_stat_identity(value: os.stat_result) -> tuple[int, ...]:
    return (
        value.st_dev,
        value.st_ino,
        value.st_mode,
        value.st_nlink,
        value.st_size,
        value.st_mtime_ns,
        value.st_ctime_ns,
    )


def _inode_identity(value: os.stat_result | tuple[int, ...]) -> tuple[int, int]:
    """Return the stable device/inode identity used at publication boundaries."""
    if isinstance(value, os.stat_result):
        return value.st_dev, value.st_ino
    return value[0], value[1]


def _stable_fd_digest(file_fd: int) -> tuple[str, tuple[int, ...]]:
    before = os.fstat(file_fd)
    if not stat.S_ISREG(before.st_mode):
        raise OSError("generated artifact is not a regular file")
    os.lseek(file_fd, 0, os.SEEK_SET)
    digest = hashlib.sha256()
    while True:
        chunk = os.read(file_fd, 1024 * 1024)
        if not chunk:
            break
        digest.update(chunk)
    after = os.fstat(file_fd)
    before_identity = _stable_stat_identity(before)
    if before_identity != _stable_stat_identity(after):
        raise OSError("generated artifact changed while it was being verified")
    return digest.hexdigest(), before_identity


def _lock_generated_file(file_fd: int) -> None:
    try:
        fcntl.flock(file_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError as exc:
        raise OSError("generated artifact is locked by another writer") from exc


_RENAME_NOREPLACE = 1
_RENAME_EXCHANGE = 2
_AT_FDCWD = -100
_AT_SYMLINK_FOLLOW = 0x400


def _renameat2(
    old_directory_fd: int,
    old_name: str,
    new_directory_fd: int,
    new_name: str,
    flags: int,
) -> None:
    """Invoke Linux renameat2 so publication never blindly clobbers a path."""
    try:
        renameat2 = ctypes.CDLL(None, use_errno=True).renameat2
    except AttributeError as exc:
        raise OSError("atomic generated-path CAS is unavailable") from exc
    renameat2.argtypes = (
        ctypes.c_int,
        ctypes.c_char_p,
        ctypes.c_int,
        ctypes.c_char_p,
        ctypes.c_uint,
    )
    renameat2.restype = ctypes.c_int
    if renameat2(
        old_directory_fd,
        os.fsencode(old_name),
        new_directory_fd,
        os.fsencode(new_name),
        flags,
    ) != 0:
        error_number = ctypes.get_errno()
        raise OSError(error_number, os.strerror(error_number))


def _rename_generated_noreplace(
    directory_fd: int, old_name: str, new_name: str
) -> None:
    _renameat2(
        directory_fd,
        old_name,
        directory_fd,
        new_name,
        _RENAME_NOREPLACE,
    )


def _exchange_generated_entries(
    directory_fd: int, first_name: str, second_name: str
) -> None:
    _renameat2(
        directory_fd,
        first_name,
        directory_fd,
        second_name,
        _RENAME_EXCHANGE,
    )


def _generated_entry_state_at(
    directory_fd: int,
    name: str,
) -> tuple[str, tuple[int, ...]]:
    """Read one adjacent regular entry without accepting a pathname swap."""
    flags = os.O_RDONLY | os.O_NOFOLLOW
    if hasattr(os, "O_NONBLOCK"):
        flags |= os.O_NONBLOCK
    if hasattr(os, "O_CLOEXEC"):
        flags |= os.O_CLOEXEC
    file_fd = os.open(name, flags, dir_fd=directory_fd)
    try:
        _lock_generated_file(file_fd)
        digest, identity = _stable_fd_digest(file_fd)
        path_stat = os.stat(
            name,
            dir_fd=directory_fd,
            follow_symlinks=False,
        )
        final_digest, final_identity = _stable_fd_digest(file_fd)
        if (
            _stable_stat_identity(path_stat) != identity
            or final_identity != identity
            or final_digest != digest
        ):
            raise OSError("generated exchange pathname changed")
        return digest, identity
    finally:
        os.close(file_fd)


def _held_generated_entry_matches_path(
    directory_fd: int,
    name: str,
    file_fd: int,
    *,
    expected_digest: str,
    expected_identity: tuple[int, int],
) -> bool:
    """Bind a mutable adjacent name back to one already-held regular inode."""
    try:
        before_digest, before_identity = _stable_fd_digest(file_fd)
        path_stat = os.stat(
            name,
            dir_fd=directory_fd,
            follow_symlinks=False,
        )
        after_digest, after_identity = _stable_fd_digest(file_fd)
    except OSError:
        return False
    return bool(
        before_digest == expected_digest
        and after_digest == expected_digest
        and _inode_identity(before_identity) == expected_identity
        and _inode_identity(after_identity) == expected_identity
        and _stable_stat_identity(path_stat) == after_identity
    )


def _open_held_generated_entry_at(
    directory_fd: int,
    name: str,
    *,
    expected_digest: str,
    expected_identity: tuple[int, int],
) -> int:
    """Open and retain exactly one expected adjacent generated inode."""
    flags = os.O_RDONLY | os.O_NOFOLLOW
    if hasattr(os, "O_NONBLOCK"):
        flags |= os.O_NONBLOCK
    if hasattr(os, "O_CLOEXEC"):
        flags |= os.O_CLOEXEC
    file_fd = os.open(name, flags, dir_fd=directory_fd)
    try:
        _lock_generated_file(file_fd)
        if not _held_generated_entry_matches_path(
            directory_fd,
            name,
            file_fd,
            expected_digest=expected_digest,
            expected_identity=expected_identity,
        ):
            raise OSError("generated pathname no longer names its held inode")
        return file_fd
    except BaseException:
        os.close(file_fd)
        raise


def _restore_held_generated_target(
    directory_fd: int,
    target_name: str,
    prior_fd: int,
    *,
    prior_digest: str,
    prior_identity: tuple[int, int],
) -> bool:
    """Restore only the held prior inode, never a mutable quarantine name."""
    try:
        _link_fd_noreplace(prior_fd, directory_fd, target_name)
        os.fsync(directory_fd)
    except OSError:
        return False
    return _held_generated_entry_matches_path(
        directory_fd,
        target_name,
        prior_fd,
        expected_digest=prior_digest,
        expected_identity=prior_identity,
    )


def _publish_held_generated_entry(
    directory_fd: int,
    source_name: str,
    source_fd: int,
    target_name: str,
    prior_fd: int,
    prior_quarantine_name: str,
    *,
    source_digest: str,
    source_identity: tuple[int, int],
    prior_digest: str,
    prior_identity: tuple[int, int],
) -> None:
    """Publish an fd-bound inode after quarantining the exact owned target."""
    published = False
    _rename_generated_noreplace(
        directory_fd,
        target_name,
        prior_quarantine_name,
    )
    try:
        if not _held_generated_entry_matches_path(
            directory_fd,
            prior_quarantine_name,
            prior_fd,
            expected_digest=prior_digest,
            expected_identity=prior_identity,
        ):
            raise OSError("publication quarantine lost the owned prior inode")
        if not _held_generated_entry_matches_path(
            directory_fd,
            source_name,
            source_fd,
            expected_digest=source_digest,
            expected_identity=source_identity,
        ):
            raise OSError("publication source pathname changed at quarantine boundary")
        _link_fd_noreplace(source_fd, directory_fd, target_name)
        published = True
        os.fsync(directory_fd)
        if not _held_generated_entry_matches_path(
            directory_fd,
            target_name,
            source_fd,
            expected_digest=source_digest,
            expected_identity=source_identity,
        ):
            raise OSError("published target lost its held staging inode")
    except OSError as exc:
        if not published:
            _restore_held_generated_target(
                directory_fd,
                target_name,
                prior_fd,
                prior_digest=prior_digest,
                prior_identity=prior_identity,
            )
        raise _GeneratedWriteError(
            "fd-bound generated publication failed",
            published=published,
        ) from exc


def _rollback_identity_bound_exchange(
    directory_fd: int,
    displaced_name: str,
    target_name: str,
    *,
    prior_digest: str,
    prior_identity: tuple[int, int],
    expected_installed_digest: str,
    expected_installed_identity: tuple[int, int],
) -> bool:
    """Reverse an exchange only while both sides retain their exact identities."""
    try:
        displaced_before = _generated_entry_state_at(
            directory_fd, displaced_name
        )
        installed_before = _generated_entry_state_at(
            directory_fd, target_name
        )
    except OSError:
        return False
    displaced_is_prior = bool(
        displaced_before[0] == prior_digest
        and _inode_identity(displaced_before[1]) == prior_identity
    )
    installed_is_expected = bool(
        installed_before[0] == expected_installed_digest
        and _inode_identity(installed_before[1])
        == expected_installed_identity
    )
    if not (displaced_is_prior and installed_is_expected):
        return False

    displaced_digest = displaced_before[0]
    displaced_identity = _inode_identity(displaced_before[1])
    installed_digest = installed_before[0]
    installed_identity = _inode_identity(installed_before[1])
    _exchange_generated_entries(
        directory_fd,
        displaced_name,
        target_name,
    )
    os.fsync(directory_fd)
    restored = _generated_entry_state_at(directory_fd, target_name)
    preserved = _generated_entry_state_at(directory_fd, displaced_name)
    if (
        restored[0] != displaced_digest
        or _inode_identity(restored[1]) != displaced_identity
        or preserved[0] != installed_digest
        or _inode_identity(preserved[1]) != installed_identity
    ):
        raise OSError("generated exchange rollback did not converge")
    return True


def _link_fd_noreplace(file_fd: int, directory_fd: int, name: str) -> None:
    """Give an anonymous inode one adjacent name without replacing a path."""
    try:
        linkat = ctypes.CDLL(None, use_errno=True).linkat
    except AttributeError as exc:
        raise OSError("anonymous generated-path linking is unavailable") from exc
    linkat.argtypes = (
        ctypes.c_int,
        ctypes.c_char_p,
        ctypes.c_int,
        ctypes.c_char_p,
        ctypes.c_int,
    )
    linkat.restype = ctypes.c_int
    source = f"/proc/self/fd/{file_fd}".encode("ascii")
    if linkat(
        _AT_FDCWD,
        source,
        directory_fd,
        os.fsencode(name),
        _AT_SYMLINK_FOLLOW,
    ) != 0:
        error_number = ctypes.get_errno()
        raise OSError(error_number, os.strerror(error_number))


def _open_corpus_directory(corpus: Path, flags: int) -> int:
    """Open an ordinary corpus root or a verified internal fd anchor."""
    corpus_text = os.fspath(corpus)
    anchor_match = _PROC_SELF_FD_RE.fullmatch(corpus_text)
    if anchor_match is None:
        return os.open(corpus, flags)

    anchor_fd = int(anchor_match.group(1))
    expected = os.fstat(anchor_fd)
    if not stat.S_ISDIR(expected.st_mode):
        raise OSError("locked corpus fd anchor is not a directory")
    opened_fd = os.open(f"{corpus_text}/", flags)
    observed = os.fstat(opened_fd)
    if _inode_identity(observed) != _inode_identity(expected):
        os.close(opened_fd)
        raise OSError("locked corpus fd anchor changed identity")
    return opened_fd


def _open_generated_parent(
    corpus: Path,
    path: Path,
    *,
    strict_ancestors: bool = False,
) -> tuple[int, str] | None:
    """Open a generated parent, optionally distinguishing unsafe ancestors."""
    try:
        relative = path.relative_to(corpus)
    except ValueError as exc:
        if strict_ancestors:
            raise OSError("generated artifact path escapes its corpus") from exc
        return None
    if (
        not relative.parts
        or any(part in {"", ".", ".."} for part in relative.parts)
        or not hasattr(os, "O_NOFOLLOW")
    ):
        if strict_ancestors:
            raise OSError("generated artifact path is unsafe")
        return None

    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    if hasattr(os, "O_CLOEXEC"):
        directory_flags |= os.O_CLOEXEC
    try:
        directory_fd = _open_corpus_directory(corpus, directory_flags)
    except FileNotFoundError:
        return None
    except OSError:
        if strict_ancestors:
            raise
        return None
    for part in relative.parts[:-1]:
        try:
            next_fd = os.open(part, directory_flags, dir_fd=directory_fd)
        except FileNotFoundError:
            os.close(directory_fd)
            return None
        except OSError:
            os.close(directory_fd)
            if strict_ancestors:
                raise
            return None
        os.close(directory_fd)
        directory_fd = next_fd
    return directory_fd, relative.parts[-1]


def _open_or_create_generated_parent(corpus: Path, path: Path) -> tuple[int, str]:
    """Open or create a generated parent without traversing symlinks."""
    try:
        relative = path.relative_to(corpus)
    except ValueError as exc:
        raise OSError("generated artifact path escapes its corpus") from exc
    if (
        not relative.parts
        or any(part in {"", ".", ".."} for part in relative.parts)
        or not hasattr(os, "O_NOFOLLOW")
    ):
        raise OSError("generated artifact path is unsafe")

    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    if hasattr(os, "O_CLOEXEC"):
        directory_flags |= os.O_CLOEXEC
    directory_fd = _open_corpus_directory(corpus, directory_flags)
    try:
        for part in relative.parts[:-1]:
            try:
                next_fd = os.open(part, directory_flags, dir_fd=directory_fd)
            except FileNotFoundError:
                try:
                    os.mkdir(part, mode=0o777, dir_fd=directory_fd)
                    os.fsync(directory_fd)
                except FileExistsError:
                    pass
                next_fd = os.open(part, directory_flags, dir_fd=directory_fd)
            os.close(directory_fd)
            directory_fd = next_fd
    except BaseException:
        os.close(directory_fd)
        raise
    return directory_fd, relative.parts[-1]


def _atomic_write_generated_json(
    corpus: Path,
    path: Path,
    value: object,
    *,
    authorized_existing: bool,
    expected_existing_digest: str | None,
    expected_existing_identity: tuple[int, int] | None = None,
    allow_identical_unowned: bool = True,
) -> tuple[int, int]:
    """Publish JSON with an inode-bound, crash-recoverable manifest stage."""
    del allow_identical_unowned
    data = _generated_json_bytes(value)
    intended_digest = hashlib.sha256(data).hexdigest()
    directory_fd, name = _open_or_create_generated_parent(corpus, path)
    existing_fd: int | None = None
    staged_fd: int | None = None
    existing_identity: tuple[int, ...] | None = None
    staged_inode: tuple[int, int] | None = None
    stage_name: str | None = None
    prior_quarantine_name: str | None = None
    staged_quarantine_name: str | None = None
    published = False
    try:
        read_flags = os.O_RDONLY | os.O_NOFOLLOW
        if hasattr(os, "O_NONBLOCK"):
            read_flags |= os.O_NONBLOCK
        if hasattr(os, "O_CLOEXEC"):
            read_flags |= os.O_CLOEXEC
        try:
            existing_fd = os.open(name, read_flags, dir_fd=directory_fd)
        except FileNotFoundError:
            if authorized_existing:
                raise OSError("authorized generated artifact is missing")
        else:
            _lock_generated_file(existing_fd)
            existing_digest, existing_identity = _stable_fd_digest(existing_fd)
            if not authorized_existing:
                raise OSError("refusing to replace an unowned generated path")
            if (
                expected_existing_digest is None
                or existing_digest != expected_existing_digest
            ):
                raise OSError("refusing to replace a modified generated artifact")
            if (
                expected_existing_identity is not None
                and _inode_identity(existing_identity)
                != expected_existing_identity
            ):
                raise OSError("refusing to replace a different generated inode")

        if not hasattr(os, "O_TMPFILE"):
            raise OSError("anonymous generated staging is unavailable")
        write_flags = os.O_RDWR | os.O_TMPFILE
        if hasattr(os, "O_CLOEXEC"):
            write_flags |= os.O_CLOEXEC
        staged_fd = os.open(".", write_flags, 0o600, dir_fd=directory_fd)
        with os.fdopen(staged_fd, "wb", closefd=False) as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        staged_digest, staged_identity = _stable_fd_digest(staged_fd)
        staged_inode = _inode_identity(staged_identity)
        if staged_digest != intended_digest or os.fstat(staged_fd).st_nlink != 0:
            raise OSError("generated staging bytes changed while being written")

        if existing_fd is not None:
            final_digest, final_identity = _stable_fd_digest(existing_fd)
            if (
                final_identity != existing_identity
                or final_digest != expected_existing_digest
            ):
                raise OSError("generated artifact changed before publication")
        try:
            current_stat = os.stat(name, dir_fd=directory_fd, follow_symlinks=False)
        except FileNotFoundError:
            current_identity = None
        else:
            current_identity = _stable_stat_identity(current_stat)
        if current_identity != existing_identity:
            raise OSError("generated artifact changed before publication")

        if existing_fd is None:
            _link_fd_noreplace(staged_fd, directory_fd, name)
            published = True
        else:
            assert existing_identity is not None
            prior_inode = _inode_identity(existing_identity)
            stage_name = (
                f".context-manifest.{prior_inode[0]}-{prior_inode[1]}."
                f"{staged_inode[0]}-{staged_inode[1]}."
                f"{expected_existing_digest}.{intended_digest}.stage"
            )
            prior_quarantine_name = f"{stage_name}.remove"
            staged_quarantine_name = f"{stage_name}.publish-remove"
            _link_fd_noreplace(staged_fd, directory_fd, stage_name)
            os.fsync(directory_fd)
            _publish_held_generated_entry(
                directory_fd,
                stage_name,
                staged_fd,
                name,
                existing_fd,
                prior_quarantine_name,
                source_digest=intended_digest,
                source_identity=staged_inode,
                prior_digest=expected_existing_digest,
                prior_identity=prior_inode,
            )
            published = True
            os.close(existing_fd)
            existing_fd = None
            if not _remove_owned_generated_file(
                corpus,
                corpus / stage_name,
                intended_digest,
                expected_identity=staged_inode,
                quarantine_path=corpus / staged_quarantine_name,
            ):
                raise OSError("generated staged manifest cleanup failed")
            if not _remove_owned_generated_file(
                corpus,
                corpus / prior_quarantine_name,
                expected_existing_digest,
                expected_identity=prior_inode,
                quarantine_path=corpus / stage_name,
            ):
                raise OSError("generated prior manifest cleanup failed")
            stage_name = None
            prior_quarantine_name = None
            staged_quarantine_name = None
        os.fsync(directory_fd)
        if staged_inode is None:
            raise OSError("generated publication lost its staged inode identity")
        return staged_inode
    except OSError as exc:
        if isinstance(exc, _GeneratedWriteError):
            published = published or exc.published
        if (
            not published
            and prior_quarantine_name is not None
            and staged_quarantine_name is not None
            and stage_name is not None
        ):
            try:
                assert existing_identity is not None
                _remove_owned_generated_file(
                    corpus,
                    corpus / prior_quarantine_name,
                    expected_existing_digest,
                    expected_identity=_inode_identity(existing_identity),
                    quarantine_path=corpus / staged_quarantine_name,
                )
            except OSError:
                pass
        raise _GeneratedWriteError(
            "generated artifact publication failed", published=published
        ) from exc
    finally:
        if staged_fd is not None:
            os.close(staged_fd)
        if existing_fd is not None:
            os.close(existing_fd)
        os.close(directory_fd)


def _atomic_write_publication_proof(
    corpus: Path,
    path: Path,
    value: object,
) -> _StagedPublicationProof:
    """Prepare an anonymous proof inode for manifest-before-link binding."""
    data = _generated_json_bytes(value)
    expected_digest = hashlib.sha256(data).hexdigest()
    directory_fd, name = _open_or_create_generated_parent(corpus, path)
    file_fd: int | None = None
    try:
        if not hasattr(os, "O_TMPFILE"):
            raise OSError("anonymous publication staging is unavailable")
        flags = os.O_RDWR | os.O_TMPFILE
        if hasattr(os, "O_CLOEXEC"):
            flags |= os.O_CLOEXEC
        file_fd = os.open(".", flags, 0o600, dir_fd=directory_fd)
        with os.fdopen(file_fd, "wb", closefd=False) as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        digest, identity = _stable_fd_digest(file_fd)
        if digest != expected_digest or os.fstat(file_fd).st_nlink != 0:
            raise OSError("anonymous publication staging changed while written")
        staged = _StagedPublicationProof(
            directory_fd,
            file_fd,
            name,
            expected_digest,
            _inode_identity(identity),
        )
        directory_fd = -1
        file_fd = None
        return staged
    except BaseException:
        if file_fd is not None:
            os.close(file_fd)
        if directory_fd >= 0:
            os.close(directory_fd)
        raise


def _generated_entry_exists(corpus: Path, path: Path) -> bool:
    opened_parent = _open_generated_parent(corpus, path)
    if opened_parent is None:
        return False
    directory_fd, name = opened_parent
    try:
        try:
            os.stat(name, dir_fd=directory_fd, follow_symlinks=False)
        except FileNotFoundError:
            return False
        except OSError:
            return True
        return True
    finally:
        os.close(directory_fd)


def _read_generated_regular_file_snapshot(
    corpus: Path, path: Path
) -> tuple[bytes, tuple[int, ...]] | None:
    """Read stable regular-file bytes and full held-descriptor identity."""
    opened_parent = _open_generated_parent(corpus, path)
    if opened_parent is None:
        return None
    directory_fd, name = opened_parent
    file_fd: int | None = None
    try:
        flags = os.O_RDONLY | os.O_NOFOLLOW
        if hasattr(os, "O_NONBLOCK"):
            flags |= os.O_NONBLOCK
        if hasattr(os, "O_CLOEXEC"):
            flags |= os.O_CLOEXEC
        file_fd = os.open(name, flags, dir_fd=directory_fd)
        _lock_generated_file(file_fd)
        before = os.fstat(file_fd)
        if not stat.S_ISREG(before.st_mode):
            return None
        chunks: list[bytes] = []
        while True:
            chunk = os.read(file_fd, 1024 * 1024)
            if not chunk:
                break
            chunks.append(chunk)
        after = os.fstat(file_fd)
        path_stat = os.stat(name, dir_fd=directory_fd, follow_symlinks=False)
        if (
            _stable_stat_identity(before) != _stable_stat_identity(after)
            or _stable_stat_identity(path_stat) != _stable_stat_identity(after)
        ):
            raise OSError("generated artifact changed while it was being read")
        return b"".join(chunks), _stable_stat_identity(after)
    except OSError:
        return None
    finally:
        if file_fd is not None:
            os.close(file_fd)
        os.close(directory_fd)


def _read_generated_regular_file_state(
    corpus: Path, path: Path
) -> tuple[bytes, tuple[int, int]] | None:
    """Read stable regular-file bytes and the inode held by the same fd."""
    snapshot = _read_generated_regular_file_snapshot(corpus, path)
    if snapshot is None:
        return None
    data, identity = snapshot
    return data, _inode_identity(identity)


def _read_generated_regular_file(corpus: Path, path: Path) -> bytes | None:
    """Read a regular generated file without following any symlink."""
    opened_parent = _open_generated_parent(corpus, path)
    if opened_parent is None:
        return None
    directory_fd, name = opened_parent
    file_fd: int | None = None
    try:
        flags = os.O_RDONLY | os.O_NOFOLLOW
        if hasattr(os, "O_NONBLOCK"):
            flags |= os.O_NONBLOCK
        if hasattr(os, "O_CLOEXEC"):
            flags |= os.O_CLOEXEC
        file_fd = os.open(name, flags, dir_fd=directory_fd)
        if not stat.S_ISREG(os.fstat(file_fd).st_mode):
            return None
        chunks: list[bytes] = []
        while True:
            chunk = os.read(file_fd, 1024 * 1024)
            if not chunk:
                return b"".join(chunks)
            chunks.append(chunk)
    except OSError:
        return None
    finally:
        if file_fd is not None:
            os.close(file_fd)
        os.close(directory_fd)


def _read_generated_json(corpus: Path, path: Path) -> tuple[object, str] | None:
    data = _read_generated_regular_file(corpus, path)
    if data is None:
        return None
    try:
        value = strict_json_loads(data.decode("utf-8"))
    except (UnicodeError, ValueError):
        return None
    return value, hashlib.sha256(data).hexdigest()


def _remove_owned_generated_file(
    corpus: Path,
    path: Path,
    expected_digest: str | None,
    *,
    expected_identity: tuple[int, int] | None = None,
    quarantine_path: Path | None = None,
) -> bool:
    """Quarantine and remove exactly the held owned inode.

    Moving the pathname with ``RENAME_NOREPLACE`` before deletion means a path
    swapped after the final stat is moved aside, detected, and restored instead
    of being unlinked.
    """
    if expected_digest is None:
        return False
    opened_parent = _open_generated_parent(corpus, path)
    if opened_parent is None:
        return False
    directory_fd, name = opened_parent
    file_fd: int | None = None
    quarantine_name = (
        quarantine_path.name
        if quarantine_path is not None
        else f"!!remove-{os.urandom(32).hex()}.tmp"
    )
    if quarantine_path is not None and quarantine_path.parent != path.parent:
        os.close(directory_fd)
        raise OSError("generated removal quarantine is not adjacent to its target")
    moved = False

    def rollback_held_owned_quarantine() -> bool:
        if file_fd is None:
            return False
        try:
            quarantine_stat = os.stat(
                quarantine_name,
                dir_fd=directory_fd,
                follow_symlinks=False,
            )
            held_digest, held_identity = _stable_fd_digest(file_fd)
            if (
                held_digest != expected_digest
                or _inode_identity(held_identity)
                != _inode_identity(observed_identity)
                or _inode_identity(quarantine_stat)
                != _inode_identity(held_identity)
            ):
                return False
            _link_fd_noreplace(file_fd, directory_fd, name)
            os.fsync(directory_fd)
            return True
        except OSError:
            return False

    try:
        try:
            quarantine_stat = os.stat(
                quarantine_name, dir_fd=directory_fd, follow_symlinks=False
            )
        except FileNotFoundError:
            quarantine_stat = None
        if quarantine_stat is not None:
            try:
                target_stat = os.stat(
                    name, dir_fd=directory_fd, follow_symlinks=False
                )
            except FileNotFoundError:
                target_stat = None
            if target_stat is not None:
                raise OSError("generated removal has conflicting target state")
            flags = os.O_RDONLY | os.O_NOFOLLOW
            if hasattr(os, "O_CLOEXEC"):
                flags |= os.O_CLOEXEC
            file_fd = os.open(quarantine_name, flags, dir_fd=directory_fd)
            digest, identity = _stable_fd_digest(file_fd)
            if (
                digest != expected_digest
                or (
                    expected_identity is not None
                    and _inode_identity(identity) != expected_identity
                )
            ):
                raise OSError("generated removal quarantine is unowned or changed")
            final_stat = os.stat(
                quarantine_name, dir_fd=directory_fd, follow_symlinks=False
            )
            final_digest, final_identity = _stable_fd_digest(file_fd)
            if (
                final_digest != expected_digest
                or _stable_stat_identity(final_stat) != final_identity
                or (
                    expected_identity is not None
                    and _inode_identity(final_identity) != expected_identity
                )
            ):
                raise OSError("generated removal quarantine changed before cleanup")
            os.unlink(quarantine_name, dir_fd=directory_fd)
            os.fsync(directory_fd)
            return True

        flags = os.O_RDONLY | os.O_NOFOLLOW
        if hasattr(os, "O_NONBLOCK"):
            flags |= os.O_NONBLOCK
        if hasattr(os, "O_CLOEXEC"):
            flags |= os.O_CLOEXEC
        try:
            file_fd = os.open(name, flags, dir_fd=directory_fd)
        except FileNotFoundError:
            return True
        except OSError:
            return False
        _lock_generated_file(file_fd)
        try:
            observed_digest, observed_identity = _stable_fd_digest(file_fd)
        except OSError:
            return False
        if (
            observed_digest != expected_digest
            or (
                expected_identity is not None
                and _inode_identity(observed_identity) != expected_identity
            )
        ):
            return False
        try:
            final_digest, final_identity = _stable_fd_digest(file_fd)
        except OSError:
            return False
        if final_digest != expected_digest or final_identity != observed_identity:
            return False
        try:
            path_stat = os.stat(name, dir_fd=directory_fd, follow_symlinks=False)
        except OSError:
            return False
        if _stable_stat_identity(path_stat) != final_identity:
            return False
        try:
            path_stat = os.stat(name, dir_fd=directory_fd, follow_symlinks=False)
            final_digest, final_identity = _stable_fd_digest(file_fd)
        except OSError:
            return False
        if (
            final_digest != expected_digest
            or _inode_identity(final_identity)
            != _inode_identity(observed_identity)
            or _inode_identity(path_stat) != _inode_identity(final_identity)
        ):
            return False
        try:
            _rename_generated_noreplace(directory_fd, name, quarantine_name)
            moved = True
            quarantine_stat = os.stat(
                quarantine_name, dir_fd=directory_fd, follow_symlinks=False
            )
            final_digest, final_identity = _stable_fd_digest(file_fd)
            if (
                _stable_stat_identity(quarantine_stat) != final_identity
                or _inode_identity(final_identity)
                != _inode_identity(observed_identity)
                or final_digest != expected_digest
            ):
                if rollback_held_owned_quarantine():
                    moved = False
                return False
            os.unlink(quarantine_name, dir_fd=directory_fd)
            moved = False
            os.fsync(directory_fd)
            return True
        except OSError:
            if moved and rollback_held_owned_quarantine():
                moved = False
            return False
    finally:
        if file_fd is not None:
            os.close(file_fd)
        os.close(directory_fd)


def _context_artifact_entries(
    context_root: Path,
    *,
    expected_digests: dict[Path, str] | None = None,
) -> tuple[set[Path], bool]:
    """Inventory one exact no-follow tree through held directory descriptors."""
    artifacts: set[Path] = set()
    unsafe = False
    if not hasattr(os, "O_NOFOLLOW"):
        return artifacts, True
    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    file_flags = os.O_RDONLY | os.O_NOFOLLOW
    if hasattr(os, "O_NONBLOCK"):
        file_flags |= os.O_NONBLOCK
    if hasattr(os, "O_CLOEXEC"):
        directory_flags |= os.O_CLOEXEC
        file_flags |= os.O_CLOEXEC
    try:
        root_fd = os.open(context_root, directory_flags)
    except FileNotFoundError:
        return artifacts, False
    except OSError:
        return artifacts, True

    # Canonical Task 2 trees are at most six components below their root.
    # The larger fixed ceiling keeps descriptor use bounded while making any
    # unexpectedly deep attacker-created tree fail closed.
    maximum_depth = 16
    maximum_entries = 100_000
    observed_entries = 0

    def inventory(directory_fd: int, relative: tuple[str, ...]) -> None:
        nonlocal observed_entries, unsafe
        try:
            before_directory = os.fstat(directory_fd)
            names = os.listdir(directory_fd)
        except OSError:
            unsafe = True
            return
        if not stat.S_ISDIR(before_directory.st_mode):
            unsafe = True
            return
        for name in sorted(names):
            observed_entries += 1
            if (
                observed_entries > maximum_entries
                or not isinstance(name, str)
                or name in {"", ".", ".."}
                or "/" in name
                or "\x00" in name
            ):
                unsafe = True
                return
            try:
                entry_before = os.stat(
                    name, dir_fd=directory_fd, follow_symlinks=False
                )
            except OSError:
                unsafe = True
                continue
            if stat.S_ISDIR(entry_before.st_mode):
                if len(relative) >= maximum_depth:
                    unsafe = True
                    continue
                child_fd: int | None = None
                try:
                    child_fd = os.open(
                        name, directory_flags, dir_fd=directory_fd
                    )
                    child_before = os.fstat(child_fd)
                    if _stable_stat_identity(child_before) != _stable_stat_identity(
                        entry_before
                    ):
                        unsafe = True
                        continue
                    inventory(child_fd, (*relative, name))
                    child_after = os.fstat(child_fd)
                    entry_after = os.stat(
                        name, dir_fd=directory_fd, follow_symlinks=False
                    )
                    if not (
                        _stable_stat_identity(child_before)
                        == _stable_stat_identity(child_after)
                        == _stable_stat_identity(entry_after)
                    ):
                        unsafe = True
                except OSError:
                    unsafe = True
                finally:
                    if child_fd is not None:
                        os.close(child_fd)
                continue
            if not stat.S_ISREG(entry_before.st_mode):
                unsafe = True
                continue
            file_fd: int | None = None
            try:
                file_fd = os.open(name, file_flags, dir_fd=directory_fd)
                if expected_digests is None:
                    file_identity = _stable_stat_identity(os.fstat(file_fd))
                    observed_digest = None
                else:
                    _lock_generated_file(file_fd)
                    observed_digest, file_identity = _stable_fd_digest(file_fd)
                entry_after = os.stat(
                    name, dir_fd=directory_fd, follow_symlinks=False
                )
                file_after = os.fstat(file_fd)
                artifact = context_root.joinpath(*relative, name)
                if not (
                    stat.S_ISREG(file_after.st_mode)
                    and file_identity == _stable_stat_identity(file_after)
                    == _stable_stat_identity(entry_before)
                    == _stable_stat_identity(entry_after)
                ):
                    unsafe = True
                    continue
                if (
                    expected_digests is not None
                    and observed_digest != expected_digests.get(artifact)
                ):
                    unsafe = True
                    continue
                artifacts.add(artifact)
            except OSError:
                unsafe = True
            finally:
                if file_fd is not None:
                    os.close(file_fd)
        try:
            after_directory = os.fstat(directory_fd)
        except OSError:
            unsafe = True
        else:
            if _stable_stat_identity(before_directory) != _stable_stat_identity(
                after_directory
            ):
                unsafe = True

    try:
        inventory(root_fd, ())
        try:
            held_root = os.fstat(root_fd)
            live_root = os.stat(context_root, follow_symlinks=False)
            if (
                not stat.S_ISDIR(live_root.st_mode)
                or _inode_identity(held_root) != _inode_identity(live_root)
            ):
                unsafe = True
        except OSError:
            unsafe = True
    finally:
        os.close(root_fd)
    return artifacts, unsafe


def _reserved_transaction_name(name: str) -> bool:
    return bool(
        _PUBLICATION_PROOF_NAME_RE.fullmatch(name) is not None
        or name.startswith("!!remove-")
        or name.endswith((".tmp", ".stage", ".remove"))
    )


def _reject_orphan_temporary_state(
    corpus: Path,
    *,
    allowed_transaction_paths: frozenset[str] = frozenset(),
) -> None:
    context_root = corpus / "context"
    try:
        context_root_stat = context_root.lstat()
    except FileNotFoundError:
        context_root_stat = None
    except OSError as exc:
        raise ContextExportError("context directory is unreadable") from exc
    if context_root_stat is not None:
        if stat.S_ISLNK(context_root_stat.st_mode) or not stat.S_ISDIR(
            context_root_stat.st_mode
        ):
            raise ContextExportError("context directory root is unsafe")

        def raise_walk_error(error: OSError) -> None:
            raise ContextExportError(
                "context directory contains unreadable staging state"
            ) from error

        for root, directory_names, file_names in os.walk(
            context_root,
            topdown=True,
            onerror=raise_walk_error,
            followlinks=False,
        ):
            for name in directory_names:
                path = Path(root) / name
                if not _reserved_transaction_name(name):
                    continue
                try:
                    path.lstat()
                except OSError as exc:
                    raise ContextExportError(
                        "context directory contains unreadable staging state"
                    ) from exc
                raise ContextExportError(
                    "context directory contains unsafe reserved staging state"
                )
            for name in file_names:
                if not _reserved_transaction_name(name):
                    continue
                path = Path(root) / name
                try:
                    entry_stat = path.lstat()
                except OSError as exc:
                    raise ContextExportError(
                        "context directory contains unreadable staging state"
                    ) from exc
                if not stat.S_ISREG(entry_stat.st_mode):
                    raise ContextExportError(
                        "context directory contains unsafe reserved staging state"
                    )
                relative = path.relative_to(corpus).as_posix()
                if relative not in allowed_transaction_paths:
                    raise ContextExportError(
                        "context directory contains orphan temporary or transaction state"
                    )
    try:
        root_entries = list(os.scandir(corpus))
    except OSError as exc:
        raise ContextExportError("context corpus root is unreadable") from exc
    for entry in root_entries:
        name = entry.name
        if name.startswith(".context-"):
            raise ContextExportError(
                "context corpus contains orphan temporary or transaction staging state"
            )


def _require_nonempty_string(value: object, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ContextExportError(f"substantive source has invalid {label}")
    return value


def _require_positive_integer(value: object, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ContextExportError(f"substantive source has invalid {label}")
    return value


def _kind_for_file(file_name: str) -> str:
    if file_name in SPECIAL_KINDS:
        return SPECIAL_KINDS[file_name]
    if file_name.startswith("/"):
        raise ContextExportError(
            f"unsupported Gerrit special comment location: {file_name}"
        )
    return "file_diff"


def _source_kind(file_name: str) -> str:
    return {
        "/COMMIT_MSG": "commit_message_root",
        "/PATCHSET_LEVEL": "patch_set_root",
        "/CHANGE_MESSAGE": "change_message",
    }.get(file_name, "inline_root")


def _validate_range(value: object) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ContextExportError("substantive source has malformed comment range")
    required = ("start_line", "start_character", "end_line", "end_character")
    if set(value) != set(required):
        raise ContextExportError("substantive source has malformed comment range")
    for field in required:
        item = value.get(field)
        minimum = 1 if field.endswith("line") else 0
        if isinstance(item, bool) or not isinstance(item, int) or item < minimum:
            raise ContextExportError("substantive source has malformed comment range")
    if (value["start_line"], value["start_character"]) > (
        value["end_line"],
        value["end_character"],
    ):
        raise ContextExportError("substantive source has malformed comment range")
    return deepcopy(value)


def _validate_source_location_fields(
    record: dict[str, Any], file_name: str
) -> None:
    line = record.get("line")
    if "line" in record:
        if line is None:
            if file_name not in {"/PATCHSET_LEVEL", "/CHANGE_MESSAGE"}:
                raise ContextExportError("substantive source has invalid line")
        elif isinstance(line, bool) or not isinstance(line, int) or line < 1:
            raise ContextExportError("substantive source has invalid line")
    if "range" in record:
        comment_range = _validate_range(record["range"])
        if not isinstance(line, int) or isinstance(line, bool):
            raise ContextExportError("substantive source range requires a line")
        if line != comment_range["end_line"]:
            raise ContextExportError(
                "substantive source line does not match its range end"
            )
        if file_name in {"/PATCHSET_LEVEL", "/CHANGE_MESSAGE"}:
            raise ContextExportError(
                "patch-set substantive source cannot declare a comment range"
            )
    if "unresolved" in record and not isinstance(record["unresolved"], bool):
        raise ContextExportError("substantive source has invalid unresolved")
    if "updated" in record and (
        not isinstance(record["updated"], str) or not record["updated"].strip()
    ):
        raise ContextExportError("substantive source has invalid updated")


def _message_digest(value: object, label: str) -> str:
    if not isinstance(value, str):
        raise ContextExportError(f"{label} has an invalid message")
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _validate_source_comparison(record: dict[str, Any]) -> int | None:
    side = record.get("side", "REVISION")
    if side not in {"REVISION", "PARENT"}:
        raise ContextExportError("substantive source has invalid side")
    parent = record.get("parent")
    if parent is not None:
        if (
            isinstance(parent, bool)
            or not isinstance(parent, int)
            or parent < 1
        ):
            raise ContextExportError("substantive source has invalid parent")
        if side != "PARENT":
            raise ContextExportError(
                "substantive source parent requires side=PARENT"
            )
    commit_id = record.get("commit_id")
    if commit_id is not None and (
        not isinstance(commit_id, str)
        or _COMMIT_ID_RE.fullmatch(commit_id) is None
    ):
        raise ContextExportError("substantive source has invalid commit_id")
    return parent


def _comment_provenance(record: dict[str, Any]) -> dict[str, Any]:
    comment_id = _require_nonempty_string(record.get("id"), "comment id")
    patch_set = _require_positive_integer(record.get("patch_set"), "patch_set")
    file_name = _require_nonempty_string(record.get("file"), "file")
    if record.get("kind") not in {"human_inline", "change_message"}:
        raise ContextExportError("substantive provenance is not a human comment")
    _kind_for_file(file_name)
    _validate_source_location_fields(record, file_name)
    _validate_source_comparison(record)
    message = record.get("message")
    provenance: dict[str, Any] = {
        "id": comment_id,
        "message": message,
        "message_digest": _message_digest(message, "substantive comment"),
        "patch_set": patch_set,
        "file": file_name,
    }
    if "in_reply_to" in record:
        provenance["in_reply_to"] = _require_nonempty_string(
            record["in_reply_to"], "in_reply_to"
        )
    for field in SOURCE_LOCATION_FIELDS:
        if field in record:
            value = record[field]
            provenance[field] = (
                _validate_range(value) if field == "range" else deepcopy(value)
            )
    return provenance


def _validate_human_comment_record(record: dict[str, Any]) -> None:
    _comment_provenance(record)
    is_root = record.get("is_root")
    if not isinstance(is_root, bool):
        raise ContextExportError("derived human comment has invalid is_root")
    has_parent = "in_reply_to" in record
    if is_root == has_parent:
        raise ContextExportError(
            "derived human comment root/reply provenance is inconsistent"
        )


def _canonical_human_thread_data(
    comment_records: list[dict[str, Any]],
) -> tuple[
    dict[tuple[str, int, str], dict[str, Any]],
    dict[tuple[str, int, str], str],
    dict[tuple[str, int, str], dict[str, Any]],
]:
    human_index: dict[tuple[str, int, str], dict[str, Any]] = {}
    for record in comment_records:
        if not isinstance(record, dict):
            raise ContextExportError("derived comments contain a non-object record")
        if record.get("kind") != "human_inline":
            continue
        project = _require_nonempty_string(record.get("project"), "project")
        change_number = _require_positive_integer(
            record.get("change_number"), "change_number"
        )
        comment_id = _require_nonempty_string(record.get("id"), "comment id")
        identity = (project, change_number, comment_id)
        if identity in human_index:
            raise ContextExportError(
                f"derived comments contain duplicate comment id {comment_id}"
            )
        _validate_human_comment_record(record)
        human_index[identity] = record

    roots: dict[tuple[str, int, str], str] = {}
    for identity, record in human_index.items():
        project, change_number, comment_id = identity
        current_id = comment_id
        current = record
        visited: set[str] = set()
        while "in_reply_to" in current:
            if current_id in visited:
                raise ContextExportError("derived human comment chain contains a cycle")
            visited.add(current_id)
            parent_id = _require_nonempty_string(
                current["in_reply_to"], "in_reply_to"
            )
            parent = human_index.get((project, change_number, parent_id))
            if parent is None:
                raise ContextExportError(
                    "derived human comment chain has a missing ancestor"
                )
            if parent.get("file") != record.get("file"):
                raise ContextExportError(
                    "derived human comment chain crosses Gerrit threads"
                )
            current_id = parent_id
            current = parent
        if current_id in visited:
            raise ContextExportError("derived human comment chain contains a cycle")
        roots[identity] = current_id

    canonical_threads: dict[tuple[str, int, str], dict[str, Any]] = {}
    for thread in build_threads(comment_records):
        project = thread.get("project")
        change_number = thread.get("change_number")
        root_id = thread.get("root_id")
        if (
            not isinstance(project, str)
            or not _valid_integer(change_number)
            or not isinstance(root_id, str)
        ):
            raise ContextExportError("canonical human thread identity is malformed")
        identity = (project, change_number, root_id)
        if identity in canonical_threads:
            raise ContextExportError("canonical human threads repeat a root")
        canonical_threads[identity] = thread
    return human_index, roots, canonical_threads


def _source_from_comment(
    record: dict[str, Any],
) -> tuple[tuple[str, int, int, str, int | None], dict[str, Any]]:
    project = _require_nonempty_string(record.get("project"), "project")
    if project not in ALLOWED_PROJECTS:
        raise ContextExportError(
            f"project is outside the approved context boundary: {project}"
        )
    change_number = _require_positive_integer(
        record.get("change_number"), "change_number"
    )
    patch_set = _require_positive_integer(record.get("patch_set"), "patch_set")
    file_name = _require_nonempty_string(record.get("file"), "file")
    root_id = _require_nonempty_string(record.get("id"), "root comment id")
    _kind_for_file(file_name)
    comparison_parent = _validate_source_comparison(record)
    _validate_source_location_fields(record, file_name)
    if (
        record.get("side", "REVISION") == "PARENT"
        and file_name in {"/PATCHSET_LEVEL", "/CHANGE_MESSAGE"}
    ):
        raise ContextExportError(
            "parent-side context is invalid for a patch-set pseudo-location"
        )

    source: dict[str, Any] = {
        "root_id": root_id,
        "source_kind": _source_kind(file_name),
        "file": file_name,
        "patch_set": patch_set,
        "comment_ids": [root_id],
        "message_digests": {
            root_id: _message_digest(record.get("message"), "substantive root")
        },
        "comments": [_comment_provenance(record)],
    }
    for field in SOURCE_LOCATION_FIELDS:
        if field in record:
            value = record[field]
            source[field] = _validate_range(value) if field == "range" else deepcopy(value)
    return (
        project,
        change_number,
        patch_set,
        file_name,
        comparison_parent,
    ), source


def _source_from_thread(
    record: dict[str, Any],
    canonical_root: dict[str, Any],
    comment_index: dict[tuple[str, int, str], dict[str, Any]],
) -> tuple[tuple[str, int, int, str, int | None], dict[str, Any]]:
    project = _require_nonempty_string(record.get("project"), "project")
    if project not in ALLOWED_PROJECTS:
        raise ContextExportError(
            f"project is outside the approved context boundary: {project}"
        )
    change_number = _require_positive_integer(
        record.get("change_number"), "change_number"
    )
    patch_set = _require_positive_integer(
        record.get("root_patch_set"), "root_patch_set"
    )
    file_name = _require_nonempty_string(record.get("file"), "file")
    root_id = _require_nonempty_string(record.get("root_id"), "thread root id")
    _kind_for_file(file_name)

    canonical_key, source = _source_from_comment(canonical_root)
    if (
        canonical_key[0] != project
        or canonical_key[1] != change_number
        or canonical_key[2] != patch_set
        or canonical_key[3] != file_name
    ):
        raise ContextExportError(
            f"conflicting metadata for substantive root {root_id}"
        )
    thread_line = record.get("line")
    if thread_line is not None and (
        isinstance(thread_line, bool)
        or not isinstance(thread_line, int)
        or thread_line < 1
        or thread_line != source.get("line")
    ):
        raise ContextExportError(
            f"conflicting metadata for substantive root {root_id}"
        )

    comment_ids_value = record.get("comment_ids")
    if not isinstance(comment_ids_value, list) or not comment_ids_value:
        raise ContextExportError("substantive thread has invalid comment_ids")
    comment_ids: list[str] = []
    for value in comment_ids_value:
        comment_id = _require_nonempty_string(value, "thread comment id")
        if comment_id in comment_ids:
            raise ContextExportError("substantive thread has duplicate comment_ids")
        comment_ids.append(comment_id)
    if comment_ids[0] != root_id:
        raise ContextExportError("substantive thread comment_ids omit the root")
    message_digests: dict[str, str] = {}
    comments: list[dict[str, Any]] = []
    for comment_id in comment_ids:
        comment = comment_index.get((project, change_number, comment_id))
        if comment is None or comment.get("kind") != "human_inline":
            raise ContextExportError(
                f"substantive thread comment {comment_id} is missing"
            )
        message_digests[comment_id] = _message_digest(
            comment.get("message"), "substantive thread comment"
        )
        comments.append(_comment_provenance(comment))
    source["comment_ids"] = comment_ids
    source["message_digests"] = message_digests
    source["comments"] = comments
    thread_fields = {
        "root_updated": "updated",
        "last_patch_set": "last_patch_set",
        "last_updated": "last_updated",
        "resolved": "resolved",
        "outcome": "outcome",
        "status": "change_status",
    }
    for input_field, output_field in thread_fields.items():
        if input_field in record:
            value = record[input_field]
            if input_field in {"root_updated", "last_updated"} and (
                not isinstance(value, str) or not value.strip()
            ):
                raise ContextExportError(
                    f"substantive thread has invalid {input_field}"
                )
            if input_field == "last_patch_set" and (
                isinstance(value, bool)
                or not isinstance(value, int)
                or value < patch_set
            ):
                raise ContextExportError(
                    "substantive thread has invalid last_patch_set"
                )
            if input_field in {"resolved"} and not isinstance(value, bool):
                raise ContextExportError(
                    f"substantive thread has invalid {input_field}"
                )
            if input_field == "outcome" and (
                not isinstance(value, str) or not value.strip()
            ):
                raise ContextExportError(
                    "substantive thread has invalid outcome"
                )
            if input_field == "status" and (
                not isinstance(value, str) or not value.strip()
            ):
                raise ContextExportError(
                    "substantive thread has invalid change status"
                )
            source[output_field] = deepcopy(value)
    return canonical_key, source


def _merge_source(existing: dict[str, Any], incoming: dict[str, Any]) -> None:
    for field, value in incoming.items():
        if field == "comment_ids":
            combined: list[str] = []
            for comment_id in [*existing.get(field, []), *value]:
                if comment_id not in combined:
                    combined.append(comment_id)
            existing[field] = combined
            continue
        if field == "message_digests":
            existing_digests = existing.setdefault(field, {})
            if not isinstance(existing_digests, dict) or not isinstance(value, dict):
                raise ContextExportError("substantive source message digests conflict")
            for comment_id, digest in value.items():
                if (
                    comment_id in existing_digests
                    and existing_digests[comment_id] != digest
                ):
                    raise ContextExportError(
                        f"conflicting metadata for substantive root "
                        f"{existing.get('root_id', 'unknown')}"
                    )
                existing_digests[comment_id] = digest
            existing[field] = {
                comment_id: existing_digests[comment_id]
                for comment_id in sorted(existing_digests)
            }
            continue
        if field == "comments":
            existing_values = existing.setdefault(field, [])
            if not isinstance(existing_values, list) or not isinstance(value, list):
                raise ContextExportError(
                    "substantive source comment provenance conflicts"
                )
            by_id: dict[str, dict[str, Any]] = {}
            for item in [*existing_values, *value]:
                if not isinstance(item, dict) or not isinstance(item.get("id"), str):
                    raise ContextExportError(
                        "substantive source comment provenance conflicts"
                    )
                comment_id = item["id"]
                if comment_id in by_id and not _strict_json_equal(
                    by_id[comment_id], item
                ):
                    raise ContextExportError(
                        "substantive source comment provenance conflicts"
                    )
                by_id.setdefault(comment_id, deepcopy(item))
            canonical_ids = existing.get("comment_ids", [])
            if not isinstance(canonical_ids, list) or set(by_id) != set(
                canonical_ids
            ):
                raise ContextExportError(
                    "substantive source comment provenance conflicts"
                )
            existing[field] = [by_id[comment_id] for comment_id in canonical_ids]
            continue
        if field not in existing or existing[field] is None:
            existing[field] = deepcopy(value)
            continue
        if value is None:
            continue
        if existing[field] != value:
            root_id = existing.get("root_id", "unknown")
            raise ContextExportError(
                f"conflicting metadata for substantive root {root_id}"
            )


def _request_digest(
    key: tuple[str, int, int, str, int | None],
    sources: Iterable[dict[str, Any]],
) -> str:
    project, change_number, patch_set, file_name, comparison_parent = key
    return sha256_json(
        {
            "project": project,
            "change_number": change_number,
            "patch_set": patch_set,
            "file": file_name,
            "comparison_parent": comparison_parent,
            "sources": list(sources),
        }
    )


def collect_context_requests(
    comments: Iterable[dict[str, Any]],
    threads: Iterable[dict[str, Any]],
) -> list[ContextRequest]:
    """Collect deterministic unique requests without dropping distinct roots."""
    comment_records = list(comments)
    thread_records = list(threads)
    for records in (comment_records, thread_records):
        for record in records:
            if (
                isinstance(record, dict)
                and isinstance(record.get("project"), str)
                and record["project"] not in ALLOWED_PROJECTS
            ):
                raise ContextExportError(
                    "project is outside the approved context boundary: "
                    f"{record['project']}"
                )
    grouped: dict[
        tuple[str, int, int, str, int | None], dict[str, dict[str, Any]]
    ] = {}
    root_locations: dict[
        tuple[str, int, str],
        tuple[str, int, int, str, int | None],
    ] = {}
    comment_index: dict[tuple[str, int, str], dict[str, Any]] = {}
    human_index, human_roots, canonical_threads = _canonical_human_thread_data(
        comment_records
    )

    for record in comment_records:
        if not isinstance(record, dict):
            raise ContextExportError("derived comments contain a non-object record")
        project = _require_nonempty_string(record.get("project"), "project")
        change_number = _require_positive_integer(
            record.get("change_number"), "change_number"
        )
        comment_id = _require_nonempty_string(record.get("id"), "comment id")
        identity = (project, change_number, comment_id)
        existing = comment_index.get(identity)
        if existing is not None:
            raise ContextExportError(
                f"derived comments contain duplicate Gerrit comment {comment_id}"
            )
        comment_index[identity] = record

    def add(
        key_and_source: tuple[
            tuple[str, int, int, str, int | None], dict[str, Any]
        ],
        *,
        inherit_comment_location: bool = False,
    ) -> None:
        key, source = key_and_source
        root_identity = (key[0], key[1], str(source["root_id"]))
        existing_key = root_locations.get(root_identity)
        if existing_key is not None:
            if inherit_comment_location:
                key = existing_key
            elif existing_key != key:
                raise ContextExportError(
                    f"conflicting metadata for substantive root {source['root_id']}"
                )
        else:
            root_locations[root_identity] = key
        by_root = grouped.setdefault(key, {})
        root_id = str(source["root_id"])
        if root_id in by_root:
            _merge_source(by_root[root_id], source)
        else:
            by_root[root_id] = deepcopy(source)

    for record in comment_records:
        if record.get("is_substantive") is True and record.get("is_root") is True:
            add(_source_from_comment(record))

    seen_thread_roots: set[tuple[str, int, str]] = set()
    thread_member_owner: dict[tuple[str, int, str], str] = {}
    for record in thread_records:
        if not isinstance(record, dict):
            raise ContextExportError("derived threads contain a non-object record")
        if record.get("is_substantive") is True:
            project = _require_nonempty_string(record.get("project"), "project")
            change_number = _require_positive_integer(
                record.get("change_number"), "change_number"
            )
            root_id = _require_nonempty_string(
                record.get("root_id"), "thread root id"
            )
            thread_identity = (project, change_number, root_id)
            if thread_identity in seen_thread_roots:
                raise ContextExportError("derived threads repeat a substantive root")
            seen_thread_roots.add(thread_identity)
            canonical_thread = canonical_threads.get(thread_identity)
            if canonical_thread is None or not _strict_json_equal(
                record, canonical_thread
            ):
                raise ContextExportError(
                    f"substantive thread {root_id} outcome or aggregate is not its "
                    "canonical projection"
                )
            canonical_root = human_index.get(thread_identity)
            if canonical_root is None or canonical_root.get("is_root") is not True:
                raise ContextExportError(
                    f"substantive thread {root_id} has no canonical root comment"
                )
            if canonical_root.get("is_substantive") is not True:
                raise ContextExportError(
                    f"substantive thread {root_id} has a non-substantive root"
                )
            comment_ids = canonical_thread.get("comment_ids")
            if not isinstance(comment_ids, list) or not comment_ids:
                raise ContextExportError(
                    f"substantive thread {root_id} has invalid membership"
                )
            for comment_id in comment_ids:
                member_identity = (project, change_number, str(comment_id))
                if human_roots.get(member_identity) != root_id:
                    raise ContextExportError(
                        f"substantive thread {root_id} crosses reply chains"
                    )
                previous_owner = thread_member_owner.get(member_identity)
                if previous_owner is not None and previous_owner != root_id:
                    raise ContextExportError(
                        "derived substantive threads share a comment"
                    )
                thread_member_owner[member_identity] = root_id
            add(
                _source_from_thread(record, canonical_root, comment_index),
                inherit_comment_location=True,
            )

    requests: list[ContextRequest] = []
    for key in sorted(
        grouped,
        key=lambda item: (*item[:4], item[4] is not None, item[4] or 0),
    ):
        project, change_number, patch_set, file_name, comparison_parent = key
        sources = tuple(
            deepcopy(grouped[key][root_id]) for root_id in sorted(grouped[key])
        )
        kind = _kind_for_file(file_name)
        if file_name == "/COMMIT_MSG" and any(
            source.get("side", "REVISION") == "PARENT" for source in sources
        ):
            kind = "file_diff"
        requests.append(
            ContextRequest(
                project=project,
                change_number=change_number,
                patch_set=patch_set,
                file=file_name,
                kind=kind,
                comparison_parent=comparison_parent,
                sources=sources,
                source_digest=_request_digest(key, sources),
            )
        )
    return requests


def _merged_resolved_review_sources(
    comments: Iterable[dict[str, Any]],
    threads: Iterable[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Select only resolved human review threads from merged changes."""
    selected_threads = [
        thread
        for thread in threads
        if isinstance(thread, dict)
        and thread.get("status") == "MERGED"
        and thread.get("resolved") is True
        and thread.get("is_substantive") is True
    ]
    selected_comment_ids = {
        (thread.get("project"), thread.get("change_number"), comment_id)
        for thread in selected_threads
        for comment_id in thread.get("comment_ids", [])
    }
    selected_comments = [
        comment
        for comment in comments
        if isinstance(comment, dict)
        and comment.get("kind") == "human_inline"
        and (
            comment.get("project"),
            comment.get("change_number"),
            comment.get("id"),
        )
        in selected_comment_ids
    ]
    return selected_comments, selected_threads


def artifact_path(corpus: Path, request: ContextRequest) -> Path:
    encoded_name = quote_path_segment(request.file)
    if not encoded_name or encoded_name in {".", ".."}:
        raise ContextExportError("request cannot produce a safe artifact name")
    parent = (
        corpus
        / "context"
        / request.project
        / str(request.change_number)
        / str(request.patch_set)
    )
    if request.comparison_parent is not None:
        parent /= f"parent-{request.comparison_parent}"
    return parent / f"{encoded_name}.json"


def failure_artifact_path(corpus: Path, request: ContextRequest) -> Path:
    path = artifact_path(corpus, request)
    # quote_path_segment always percent-encodes "!", so no success artifact
    # basename can begin with this reserved failure-evidence discriminator.
    return path.with_name(f"!{path.stem}.failure.json")


def _validate_context_bound(context: object) -> int:
    if (
        isinstance(context, bool)
        or not isinstance(context, int)
        or context < 1
        or context > MAX_DIFF_CONTEXT
    ):
        raise ValueError(f"diff context must be between 1 and {MAX_DIFF_CONTEXT}")
    return context


def request_endpoint(request: ContextRequest, *, context: int = MAX_DIFF_CONTEXT) -> str:
    revision = (
        f"/changes/{request.change_number}/revisions/{request.patch_set}"
    )
    if request.kind in {"file_diff", "commit_message"}:
        bounded = _validate_context_bound(context)
        endpoint = (
            f"{revision}/files/{quote_path_segment(request.file)}/diff"
            f"?context={bounded}"
        )
        if request.comparison_parent is not None:
            endpoint += f"&parent={request.comparison_parent}"
        return endpoint
    if request.kind == "patchset":
        return f"{revision}/files"
    raise ContextExportError(f"unsupported context request kind: {request.kind}")


def _revision_commit_endpoint(request: ContextRequest) -> str:
    return (
        f"/changes/{request.change_number}/revisions/{request.patch_set}/commit"
    )


def _request_endpoints(
    request: ContextRequest, *, context: int
) -> tuple[str, ...]:
    endpoints = [
        request_endpoint(request, context=context),
        _revision_commit_endpoint(request),
    ]
    endpoints.extend(
        _source_content_endpoint(request, source)
        for source in request.sources
        if _source_line_span(source) is not None
    )
    return tuple(dict.fromkeys(endpoints))


def _valid_integer(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _valid_string_list(value: object) -> bool:
    return isinstance(value, list) and all(isinstance(item, str) for item in value)


def _valid_web_link(value: object, *, diff_link: bool = False) -> bool:
    if not isinstance(value, dict):
        return False
    if not isinstance(value.get("name"), str) or not isinstance(
        value.get("url"), str
    ):
        return False
    if any(
        field in value and not isinstance(value[field], str)
        for field in ("tooltip", "image_url")
    ):
        return False
    if any(
        url_contains_authentication_material(value[field])
        for field in ("url", "image_url")
        if field in value
    ):
        return False
    if diff_link:
        view_fields = (
            "show_on_side_by_side_diff_view",
            "show_on_unified_diff_view",
        )
        for field in view_fields:
            if (
                field in value
                and value[field] is not None
                and not isinstance(value[field], bool)
            ):
                return False
        if not any(value.get(field) is True for field in view_fields):
            return False
    return True


def _valid_web_links(value: object, *, diff_links: bool = False) -> bool:
    return isinstance(value, list) and all(
        _valid_web_link(item, diff_link=diff_links) for item in value
    )


def _valid_diff_file_meta(value: object) -> bool:
    if not isinstance(value, dict):
        return False
    if not isinstance(value.get("name"), str) or not isinstance(
        value.get("content_type"), str
    ):
        return False
    if not _valid_integer(value.get("lines")) or value["lines"] < 0:
        return False
    return "web_links" not in value or _valid_web_links(value["web_links"])


def _valid_diff_content(content: object) -> bool:
    if not isinstance(content, dict) or not content:
        return False
    has_lines_or_skip = False
    for field in ("a", "b", "ab"):
        if field not in content:
            continue
        lines = content[field]
        if not isinstance(lines, list) or not all(
            isinstance(line, str) for line in lines
        ):
            return False
        has_lines_or_skip = True
    if "skip" in content:
        if not _valid_integer(content["skip"]) or content["skip"] < 0:
            return False
        has_lines_or_skip = True
    nonempty_line_fields = {
        field for field in ("a", "b", "ab") if content.get(field)
    }
    if "ab" in nonempty_line_fields and nonempty_line_fields & {"a", "b"}:
        return False
    if content.get("skip", 0) > 0 and nonempty_line_fields:
        return False
    if content.get("common") is True and not {"a", "b"}.issubset(
        nonempty_line_fields
    ):
        return False
    for field in ("edit_a", "edit_b"):
        if field not in content:
            continue
        if not isinstance(content.get("a"), list) or not isinstance(
            content.get("b"), list
        ):
            return False
        related_lines = content["a" if field == "edit_a" else "b"]
        if not _valid_intraline_edits(content[field], related_lines):
            return False
    for field in ("common", "due_to_rebase", "due_to_move"):
        if field in content and not isinstance(content[field], bool):
            return False
    return has_lines_or_skip


def _valid_file_info(file_info: object) -> bool:
    if not isinstance(file_info, dict):
        return False
    if "status" in file_info and file_info["status"] not in FILE_STATUSES:
        return False
    string_fields = ("old_path", "old_sha", "new_sha")
    if any(
        field in file_info and not isinstance(file_info[field], str)
        for field in string_fields
    ):
        return False
    integer_fields = (
        "lines_inserted",
        "lines_deleted",
        "size_delta",
        "size",
        "old_mode",
        "new_mode",
    )
    if any(
        field in file_info and not _valid_integer(file_info[field])
        for field in integer_fields
    ):
        return False
    if any(
        field in file_info and file_info[field] < 0
        for field in (
            "lines_inserted",
            "lines_deleted",
            "size",
            "old_mode",
            "new_mode",
        )
    ):
        return False
    if "binary" in file_info and not isinstance(file_info["binary"], bool):
        return False
    if "web_links" in file_info and not _valid_web_links(file_info["web_links"]):
        return False
    return True


def _utf16_code_units(value: str) -> int:
    return len(value.encode("utf-16-le")) // 2


def _valid_intraline_edits(value: object, related_lines: list[str]) -> bool:
    if not isinstance(value, list):
        return False
    available_units = sum(
        _utf16_code_units(line) + 1 for line in related_lines
    )
    consumed_units = 0
    for pair in value:
        if (
            not isinstance(pair, list)
            or len(pair) != 2
            or not all(
                _valid_integer(item) and item >= 0 for item in pair
            )
        ):
            return False
        consumed_units += pair[0] + pair[1]
        if consumed_units > available_units:
            return False
    return True


def _materialized_diff_lines(
    payload: dict[str, Any],
) -> tuple[dict[int, str], dict[int, str], dict[str, int]]:
    a_line = 1
    b_line = 1
    materialized_a: dict[int, str] = {}
    materialized_b: dict[int, str] = {}
    for section in payload.get("content", []):
        skip = section.get("skip", 0)
        a_line += skip
        b_line += skip

        common_lines = section.get("ab", [])
        for offset, line_text in enumerate(common_lines):
            materialized_a[a_line + offset] = line_text
            materialized_b[b_line + offset] = line_text
        a_line += len(common_lines)
        b_line += len(common_lines)

        a_lines = section.get("a", [])
        b_lines = section.get("b", [])
        for offset, line_text in enumerate(a_lines):
            materialized_a[a_line + offset] = line_text
        for offset, line_text in enumerate(b_lines):
            materialized_b[b_line + offset] = line_text
        a_line += len(a_lines)
        b_line += len(b_lines)

    return (
        materialized_a,
        materialized_b,
        {"meta_a": a_line - 1, "meta_b": b_line - 1},
    )


def _request_aware_diff_error(
    request: ContextRequest, payload: dict[str, Any]
) -> str | None:
    change_type = payload["change_type"]
    applicable_meta = {
        "ADDED": ("meta_b",),
        "DELETED": ("meta_a",),
        "RENAMED": ("meta_b",),
        "COPIED": ("meta_b",),
    }.get(change_type, ("meta_a", "meta_b"))
    if any(payload[field].get("name") != request.file for field in applicable_meta):
        return "Gerrit DiffInfo metadata does not match the requested file"

    if change_type == "ADDED" and any(
        source.get("side", "REVISION") == "PARENT"
        for source in request.sources
        if payload.get("binary") is True or _source_line_span(source) is not None
    ):
        return "Gerrit ADDED DiffInfo cannot materialize a PARENT-side source"
    if change_type == "DELETED" and any(
        source.get("side", "REVISION") == "REVISION"
        for source in request.sources
        if payload.get("binary") is True or _source_line_span(source) is not None
    ):
        return "Gerrit DELETED DiffInfo cannot materialize a REVISION-side source"

    if payload.get("binary") is True:
        if any("line" in source or "range" in source for source in request.sources):
            return "Gerrit binary DiffInfo cannot materialize a source location"
        return None

    materialized_a, materialized_b, totals = _materialized_diff_lines(payload)
    for field in ("meta_a", "meta_b"):
        if field in payload and payload[field]["lines"] != totals[field]:
            return "Gerrit DiffInfo content line accounting is inconsistent"

    for source in request.sources:
        materialized = (
            materialized_a
            if source.get("side", "REVISION") == "PARENT"
            else materialized_b
        )
        line = source.get("line")
        if (
            isinstance(line, int)
            and not isinstance(line, bool)
            and line not in materialized
        ):
            return _DIFF_MISSING_SOURCE_ERROR
        comment_range = source.get("range")
        if isinstance(comment_range, dict):
            start_line = comment_range["start_line"]
            end_line = comment_range["end_line"]
            required_span = end_line - start_line + 1
            if required_span > len(materialized) or any(
                required_line not in materialized
                for required_line in range(start_line, end_line + 1)
            ):
                return _DIFF_MISSING_SOURCE_ERROR
        if isinstance(comment_range, dict):
            start_text = materialized[comment_range["start_line"]]
            end_text = materialized[comment_range["end_line"]]
            if (
                comment_range["start_character"] > _utf16_code_units(start_text)
                or comment_range["end_character"] > _utf16_code_units(end_text)
            ):
                return "Gerrit DiffInfo source range exceeds a UTF-16 line boundary"
    return None


def _commit_info_error(payload: object) -> str | None:
    if not isinstance(payload, dict):
        return "Gerrit CommitInfo is not an object"
    required_strings = ("commit", "subject", "message")
    if any(not isinstance(payload.get(field), str) for field in required_strings):
        return "Gerrit CommitInfo is missing a required string"
    if _COMMIT_ID_RE.fullmatch(payload["commit"]) is None:
        return "Gerrit CommitInfo commit identity is malformed"
    parents = payload.get("parents")
    if not isinstance(parents, list) or not all(
        isinstance(parent, dict)
        and isinstance(parent.get("commit"), str)
        and _COMMIT_ID_RE.fullmatch(parent["commit"]) is not None
        for parent in parents
    ):
        return "Gerrit CommitInfo parents are malformed"
    if "web_links" in payload and not _valid_web_links(payload["web_links"]):
        return "Gerrit CommitInfo web_links are malformed"
    return None


def _payload_error(
    kind: str,
    payload: object,
    *,
    request: ContextRequest | None = None,
) -> str | None:
    if not isinstance(payload, dict):
        return "Gerrit payload is not an object"
    if kind in {"file_diff", "commit_message"}:
        change_type = payload.get("change_type")
        if change_type not in DIFF_CHANGE_TYPES:
            return "Gerrit DiffInfo has an invalid change_type"
        if "binary" in payload and not isinstance(payload["binary"], bool):
            return "Gerrit DiffInfo binary is not a boolean"
        if "content" in payload and not isinstance(payload["content"], list):
            return "Gerrit DiffInfo content is not an array"
        if "content" not in payload and payload.get("binary") is not True:
            return "Gerrit DiffInfo has neither content nor binary marker"
        if isinstance(payload.get("content"), list) and not all(
            _valid_diff_content(item) for item in payload["content"]
        ):
            return "Gerrit DiffInfo contains a malformed content section"
        if payload.get("binary") is True and any(
            section.get(field)
            for section in payload.get("content", [])
            for field in ("a", "b", "ab")
        ):
            return "Gerrit binary DiffInfo contains textual content"
        absent_side_fields = {
            "ADDED": ("a", "ab"),
            "DELETED": ("b", "ab"),
        }.get(change_type, ())
        if isinstance(payload.get("content"), list) and any(
            section.get(field)
            for section in payload["content"]
            for field in absent_side_fields
        ):
            return "Gerrit DiffInfo content does not match change_type"
        if payload.get("binary") is not True and change_type in {
            "ADDED",
            "DELETED",
        } and any(
            section.get("skip", 0) > 0 for section in payload.get("content", [])
        ):
            return "Gerrit DiffInfo one-sided content cannot contain a positive skip"
        required_meta = {
            "ADDED": ("meta_b",),
            "DELETED": ("meta_a",),
        }.get(change_type, ("meta_a", "meta_b"))
        forbidden_meta = {
            "ADDED": ("meta_a",),
            "DELETED": ("meta_b",),
        }.get(change_type, ())
        for field in required_meta:
            if not _valid_diff_file_meta(payload.get(field)):
                return f"Gerrit DiffInfo {field} is missing or malformed"
        if any(field in payload for field in forbidden_meta):
            return "Gerrit DiffInfo metadata does not match change_type"
        if (
            "intraline_status" in payload
            and payload["intraline_status"] not in DIFF_INTRALINE_STATUSES
        ):
            return "Gerrit DiffInfo intraline_status is invalid"
        if "diff_header" in payload and not _valid_string_list(
            payload["diff_header"]
        ):
            return "Gerrit DiffInfo diff_header is malformed"
        if "web_links" in payload and not _valid_web_links(
            payload["web_links"], diff_links=True
        ):
            return "Gerrit DiffInfo web_links are malformed"
        if "edit_web_links" in payload and not _valid_web_links(
            payload["edit_web_links"]
        ):
            return "Gerrit DiffInfo edit_web_links are malformed"
        if request is not None:
            return _request_aware_diff_error(request, payload)
        return None
    if kind == "patchset":
        if not all(
            isinstance(file_name, str)
            and bool(file_name)
            and _valid_file_info(file_info)
            for file_name, file_info in payload.items()
        ):
            return "Gerrit files response is malformed"
        if request is not None and any(
            source.get("line") is not None or "range" in source
            for source in request.sources
        ):
            return "Gerrit files response cannot materialize a line source"
        return None
    return "context artifact has an unknown kind"


def _source_line_span(source: dict[str, Any]) -> tuple[int, int] | None:
    comment_range = source.get("range")
    if isinstance(comment_range, dict):
        return comment_range["start_line"], comment_range["end_line"]
    line = source.get("line")
    if isinstance(line, int) and not isinstance(line, bool):
        return line, line
    return None


def _missing_diff_sources(
    request: ContextRequest, payload: dict[str, Any]
) -> list[dict[str, Any]]:
    materialized_a, materialized_b, _totals = _materialized_diff_lines(payload)
    missing: list[dict[str, Any]] = []
    for source in request.sources:
        span = _source_line_span(source)
        if span is None:
            continue
        materialized = (
            materialized_a
            if source.get("side", "REVISION") == "PARENT"
            else materialized_b
        )
        required_span = span[1] - span[0] + 1
        if required_span > len(materialized) or any(
            line not in materialized for line in range(span[0], span[1] + 1)
        ):
            missing.append(source)
    return missing


def _source_content_endpoint(
    request: ContextRequest, source: dict[str, Any]
) -> str:
    endpoint = (
        f"/changes/{request.change_number}/revisions/{request.patch_set}/files/"
        f"{quote_path_segment(request.file)}/content"
    )
    if source.get("side", "REVISION") == "PARENT":
        parent = source.get("parent", request.comparison_parent or 1)
        if not _valid_integer(parent) or parent < 1:
            raise ContextExportError("parent file content has no comparison identity")
        endpoint += f"?parent={parent}"
    return endpoint


def _source_contexts_cover_missing_lines(
    request: ContextRequest,
    payload: dict[str, Any],
    value: object,
    *,
    context: int,
) -> bool:
    missing = _missing_diff_sources(request, payload)
    if not isinstance(value, list) or len(value) != len(missing):
        return False
    by_root = {source["root_id"]: source for source in missing}
    if len(by_root) != len(missing):
        return False
    required_fields = {
        "root_id",
        "file",
        "side",
        "endpoint",
        "start_line",
        "end_line",
        "total_lines",
        "lines",
        "content_digest",
    }
    seen: set[str] = set()
    for item in value:
        if not isinstance(item, dict) or set(item) != required_fields:
            return False
        root_id = item.get("root_id")
        source = by_root.get(root_id)
        if source is None or root_id in seen:
            return False
        span = _source_line_span(source)
        lines = item.get("lines")
        start_line = item.get("start_line")
        end_line = item.get("end_line")
        total_lines = item.get("total_lines")
        if (
            span is None
            or item.get("file") != request.file
            or item.get("side") != source.get("side", "REVISION")
            or item.get("endpoint") != _source_content_endpoint(request, source)
            or not _valid_integer(start_line)
            or not _valid_integer(end_line)
            or not _valid_integer(total_lines)
            or not isinstance(lines, list)
            or not all(isinstance(line, str) for line in lines)
            or not isinstance(item.get("content_digest"), str)
            or _SHA256_RE.fullmatch(item["content_digest"]) is None
            or total_lines < span[1]
            or start_line != max(1, span[0] - context)
            or end_line != min(total_lines, span[1] + context)
            or end_line - start_line + 1 != len(lines)
        ):
            return False
        comment_range = source.get("range")
        if isinstance(comment_range, dict):
            start_text = lines[comment_range["start_line"] - start_line]
            end_text = lines[comment_range["end_line"] - start_line]
            if (
                comment_range["start_character"] > _utf16_code_units(start_text)
                or comment_range["end_character"] > _utf16_code_units(end_text)
            ):
                return False
        seen.add(root_id)
    return seen == set(by_root)


def _fetch_source_contexts(
    client: Any,
    request: ContextRequest,
    payload: dict[str, Any],
    *,
    context: int,
    secrets: tuple[str, ...],
) -> list[dict[str, Any]]:
    contexts: list[dict[str, Any]] = []
    content_by_endpoint: dict[str, tuple[bytes, list[str]]] = {}
    for source in _missing_diff_sources(request, payload):
        span = _source_line_span(source)
        if span is None:
            continue
        if span[1] - span[0] + 1 > _MAX_SOURCE_RANGE_LINES:
            raise ContextExportError(
                "substantive source range is too large to materialize",
                endpoint=request_endpoint(request, context=context),
                reason="response_validation",
            )
        endpoint = _source_content_endpoint(request, source)
        content = content_by_endpoint.get(endpoint)
        if content is None:
            text = _get_json(client, endpoint)
            if not isinstance(text, str):
                raise ContextExportError(
                    "Gerrit file content is not text",
                    endpoint=endpoint,
                    reason="response_validation",
                )
            try:
                decoded = text.encode("utf-8")
            except UnicodeError as exc:
                raise ContextExportError(
                    "Gerrit file content is malformed",
                    endpoint=endpoint,
                    reason="response_validation",
                ) from exc
            if contains_exact_secret(text, secrets):
                raise ContextExportError(
                    "Gerrit file content contains authentication material",
                    endpoint=endpoint,
                    reason="response_validation",
                )
            content = decoded, text.splitlines()
            content_by_endpoint[endpoint] = content
        decoded, lines = content
        if span[1] > len(lines):
            raise ContextExportError(
                "Gerrit file content does not materialize a source location",
                endpoint=endpoint,
                reason="response_validation",
            )
        start_line = max(1, span[0] - context)
        end_line = min(len(lines), span[1] + context)
        contexts.append(
            {
                "root_id": source["root_id"],
                "file": request.file,
                "side": source.get("side", "REVISION"),
                "endpoint": endpoint,
                "start_line": start_line,
                "end_line": end_line,
                "total_lines": len(lines),
                "lines": lines[start_line - 1 : end_line],
                "content_digest": hashlib.sha256(decoded).hexdigest(),
            }
        )
    contexts.sort(key=lambda item: item["root_id"])
    return contexts


def _contextual_payload_error(
    request: ContextRequest,
    payload: object,
    source_contexts: object,
    *,
    context: int,
) -> str | None:
    error = _payload_error(request.kind, payload, request=request)
    if error != _DIFF_MISSING_SOURCE_ERROR:
        if source_contexts is not None:
            return "context artifact has unexpected supplemental source context"
        return error
    if not isinstance(payload, dict) or not _source_contexts_cover_missing_lines(
        request, payload, source_contexts, context=context
    ):
        return error
    return None


def _payload_contains_authentication_material(
    kind: str,
    payload: object,
    *,
    secrets: tuple[str, ...] = (),
) -> bool:
    if contains_exact_secret(payload, secrets):
        return True
    if kind == "patchset" and isinstance(payload, dict):
        return any(
            contains_forbidden_authentication_field(file_info)
            for file_info in payload.values()
        )
    return contains_forbidden_authentication_field(payload)


def _artifact_contains_authentication_material(
    artifact: object,
    *,
    secrets: tuple[str, ...] = (),
) -> bool:
    if contains_exact_secret(artifact, secrets):
        return True
    if not isinstance(artifact, dict):
        return contains_authentication_material(artifact)
    trusted_fields = {
        key: child
        for key, child in artifact.items()
        if key
        not in {
            "artifact_key",
            "file",
            "sources",
            "payload",
            "change_context",
            "source_contexts",
        }
    }
    if contains_authentication_material(trusted_fields):
        return True
    if contains_forbidden_authentication_field(artifact.get("sources")):
        return True
    if contains_forbidden_authentication_field(artifact.get("change_context")):
        return True
    if contains_forbidden_authentication_field(artifact.get("source_contexts")):
        return True
    return _payload_contains_authentication_material(
        str(artifact.get("kind")), artifact.get("payload"), secrets=secrets
    )


def _metadata_contains_authentication_material(
    value: object,
    *,
    secrets: tuple[str, ...] = (),
) -> bool:
    return contains_exact_secret(
        value, secrets
    ) or contains_forbidden_authentication_field(value)


def _generated_bytes_contain_exact_secret(
    data: bytes, secrets: tuple[str, ...]
) -> bool:
    for secret in secrets:
        try:
            encoded = secret.encode("utf-8")
        except UnicodeError:
            encoded = secret.encode("utf-8", errors="surrogatepass")
        if encoded and encoded in data:
            return True
        escaped = json.dumps(secret, ensure_ascii=True)[1:-1].encode("ascii")
        if escaped and escaped in data:
            return True
    return False


def _get_json(client: Any, endpoint: str) -> Any:
    try:
        return client.get_json(endpoint)
    except (ContextExportError, GerritError, KeyboardInterrupt, SystemExit):
        raise
    except TimeoutError:
        raise ContextExportError(
            "Gerrit context GET timed out",
            endpoint=endpoint,
            attempts=1,
            reason="network_timeout",
        ) from None
    except OSError:
        raise ContextExportError(
            "Gerrit context GET failed",
            endpoint=endpoint,
            attempts=1,
            reason="network_error",
        ) from None


def fetch_context_artifact(
    client: Any,
    request: ContextRequest,
    *,
    context: int = MAX_DIFF_CONTEXT,
    origin: str = DEFAULT_BASE_URL,
    secrets: tuple[str, ...] = (),
) -> dict[str, Any]:
    """Fetch one artifact using exactly one read-only Gerrit GET."""
    if request.kind in {"file_diff", "commit_message"}:
        _validate_context_bound(context)
    endpoint = request_endpoint(request, context=context)
    payload = _get_json(client, endpoint)
    payload_error = _payload_error(request.kind, payload, request=request)
    source_contexts: list[dict[str, Any]] | None = None
    if payload_error == _DIFF_MISSING_SOURCE_ERROR and isinstance(payload, dict):
        source_contexts = _fetch_source_contexts(
            client,
            request,
            payload,
            context=context,
            secrets=secrets,
        )
        payload_error = _contextual_payload_error(
            request,
            payload,
            source_contexts,
            context=context,
        )
    if payload_error:
        raise ContextExportError(
            payload_error,
            endpoint=endpoint,
            attempts=1,
            reason="response_validation",
        )
    if _payload_contains_authentication_material(
        request.kind, payload, secrets=secrets
    ):
        raise ContextExportError(
            "Gerrit payload contains authentication material",
            endpoint=endpoint,
            attempts=1,
            reason="response_validation",
        )

    artifact: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "gerrit_origin": _safe_base_url(origin),
        "artifact_key": request.artifact_key,
        "project": request.project,
        "change_number": request.change_number,
        "patch_set": request.patch_set,
        "file": request.file,
        "kind": request.kind,
        "endpoint": endpoint,
        "source_digest": request.source_digest,
        "sources": deepcopy(list(request.sources)),
        "payload": payload,
    }
    if source_contexts:
        artifact["source_contexts"] = source_contexts
    if request.kind in {"file_diff", "commit_message"}:
        artifact["diff_context"] = context
    if request.comparison_parent is not None:
        artifact["comparison_parent"] = request.comparison_parent
    return artifact


def _canonical_jsonl_bytes(values: Iterable[dict[str, Any]]) -> bytes:
    return b"".join(
        (
            json.dumps(
                value,
                allow_nan=False,
                ensure_ascii=False,
                sort_keys=True,
            )
            + "\n"
        ).encode("utf-8")
        for value in values
    )


def _read_source_regular_file(
    corpus: Path,
    relative_path: str,
    label: str,
    *,
    observed_states: dict[str, tuple[str, tuple[int, ...]]] | None = None,
) -> bytes:
    path = corpus / relative_path
    snapshot = _read_generated_regular_file_snapshot(corpus, path)
    if snapshot is None:
        reason = "unsafe" if _generated_entry_exists(corpus, path) else "missing"
        raise ContextExportError(f"source {label} is {reason}")
    data, identity = snapshot
    if observed_states is not None:
        if relative_path in observed_states:
            raise ContextExportError("source replay repeats a source path")
        observed_states[relative_path] = (
            hashlib.sha256(data).hexdigest(),
            identity,
        )
    return data


def _strict_nonnegative_integer(value: object) -> bool:
    return _valid_integer(value) and value >= 0


def _valid_grouped_raw_comments(value: object) -> bool:
    return bool(
        isinstance(value, dict)
        and all(
            isinstance(file_name, str)
            and bool(file_name)
            and isinstance(items, list)
            and all(isinstance(item, dict) for item in items)
            for file_name, items in value.items()
        )
    )


def _verified_source_data(
    corpus: Path,
) -> tuple[
    list[dict[str, Any]],
    list[dict[str, Any]],
    dict[str, Any],
    dict[tuple[str, int], bytes],
]:
    """Read and deterministically replay the tracked raw source of record."""
    observed_source_states: dict[str, tuple[str, tuple[int, ...]]] = {}
    manifest_bytes = _read_source_regular_file(
        corpus,
        "export-manifest.json",
        "export manifest",
        observed_states=observed_source_states,
    )
    try:
        export_manifest = strict_json_loads(manifest_bytes.decode("utf-8"))
    except (UnicodeError, ValueError) as exc:
        raise ContextExportError("source export manifest is malformed") from exc
    if (
        not isinstance(export_manifest, dict)
        or set(export_manifest) != EXPORT_MANIFEST_FIELDS
        or manifest_bytes != _generated_json_bytes(export_manifest)
        or not _strict_json_equal(export_manifest.get("schema_version"), SCHEMA_VERSION)
        or export_manifest.get("projects") != list(ALLOWED_PROJECTS)
        or export_manifest.get("failed_changes") != []
    ):
        raise ContextExportError("source export manifest is partial or noncanonical")
    try:
        manifest_origin = _safe_base_url(export_manifest["base_url"])
    except (ContextExportError, TypeError) as exc:
        raise ContextExportError("source export manifest origin is invalid") from exc
    if manifest_origin != export_manifest["base_url"]:
        raise ContextExportError("source export manifest origin is not normalized")
    if (
        _parse_manifest_timestamp(export_manifest.get("started_at")) is None
        or _parse_manifest_timestamp(export_manifest.get("completed_at")) is None
    ):
        raise ContextExportError("source export manifest timestamps are invalid")
    started_at = _parse_manifest_timestamp(export_manifest["started_at"])
    completed_at = _parse_manifest_timestamp(export_manifest["completed_at"])
    if started_at is None or completed_at is None or completed_at < started_at:
        raise ContextExportError("source export manifest timestamps are invalid")

    listed_changes = export_manifest.get("listed_changes")
    if not isinstance(listed_changes, list) or not listed_changes:
        raise ContextExportError("source export manifest has no complete change list")
    listed_by_key: dict[tuple[str, int], dict[str, Any]] = {}
    seen_numbers: set[int] = set()
    project_order: list[str] = []
    for item in listed_changes:
        if (
            not isinstance(item, dict)
            or set(item) != EXPORT_LISTED_CHANGE_FIELDS
            or item.get("project") not in ALLOWED_PROJECTS
            or not _valid_integer(item.get("change_number"))
            or item["change_number"] < 1
            or not isinstance(item.get("updated"), str)
            or not item["updated"]
            or not _strict_nonnegative_integer(
                item.get("reported_inline_comments")
            )
        ):
            raise ContextExportError("source export manifest change list is malformed")
        project = item["project"]
        number = item["change_number"]
        key = (project, number)
        if key in listed_by_key or number in seen_numbers:
            raise ContextExportError("source export manifest repeats a change")
        listed_by_key[key] = item
        seen_numbers.add(number)
        if not project_order or project_order[-1] != project:
            project_order.append(project)
    if tuple(project_order) != ALLOWED_PROJECTS:
        raise ContextExportError("source export manifest lacks canonical project coverage")

    expected_changes = export_manifest.get("expected_changes")
    completed_changes = export_manifest.get("completed_changes")
    resumed_changes = export_manifest.get("resumed_changes")
    if not all(
        _strict_nonnegative_integer(value)
        for value in (expected_changes, completed_changes, resumed_changes)
    ) or not (
        expected_changes == len(listed_changes)
        and completed_changes == len(listed_changes)
        and resumed_changes <= completed_changes
    ):
        raise ContextExportError("source export manifest counts are inconsistent")

    project_counts = export_manifest.get("project_counts")
    if not isinstance(project_counts, dict) or set(project_counts) != set(
        ALLOWED_PROJECTS
    ):
        raise ContextExportError("source export manifest project counts are malformed")
    listed_project_counts = Counter(item["project"] for item in listed_changes)
    for project in ALLOWED_PROJECTS:
        counts = project_counts[project]
        if (
            not isinstance(counts, dict)
            or set(counts) != EXPORT_PROJECT_COUNT_FIELDS
            or not all(_strict_nonnegative_integer(value) for value in counts.values())
            or counts
            != {
                "expected": listed_project_counts[project],
                "completed": listed_project_counts[project],
                "failed": 0,
            }
            or counts["expected"] < 1
        ):
            raise ContextExportError(
                "source export manifest project counts are inconsistent"
            )

    endpoint_counts = export_manifest.get("endpoint_counts")
    if (
        not isinstance(endpoint_counts, dict)
        or set(endpoint_counts) != EXPORT_ENDPOINT_COUNT_FIELDS
        or not all(
            _strict_nonnegative_integer(value) for value in endpoint_counts.values()
        )
        or endpoint_counts["reported_inline_comments"]
        != sum(item["reported_inline_comments"] for item in listed_changes)
    ):
        raise ContextExportError("source export endpoint counts are inconsistent")

    actual_raw_paths, raw_tree_unsafe = _context_artifact_entries(corpus / "raw")
    if raw_tree_unsafe:
        raise ContextExportError("source raw bundle tree is unsafe")
    expected_raw_paths = {
        corpus / "raw" / project / f"{number}.json"
        for project, number in listed_by_key
    }
    if actual_raw_paths != expected_raw_paths:
        raise ContextExportError("source raw bundle coverage is incomplete")

    records: list[dict[str, Any]] = []
    raw_digest_entries: list[dict[str, str]] = []
    raw_bundles: dict[tuple[str, int], bytes] = {}
    observed_endpoint_counts = {
        "review_messages": 0,
        "inline_comments": 0,
        "robot_comments": 0,
        "reported_inline_comments": 0,
    }
    for path in sorted(expected_raw_paths, key=lambda item: item.relative_to(corpus).as_posix()):
        relative_path = path.relative_to(corpus).as_posix()
        data = _read_source_regular_file(
            corpus,
            relative_path,
            "raw bundle",
            observed_states=observed_source_states,
        )
        try:
            bundle = strict_json_loads(data.decode("utf-8"))
        except (UnicodeError, ValueError) as exc:
            raise ContextExportError("source raw bundle is malformed") from exc
        if (
            not isinstance(bundle, dict)
            or set(bundle) != RAW_BUNDLE_FIELDS
            or data != _generated_json_bytes(bundle)
            or not _strict_json_equal(bundle.get("schema_version"), SCHEMA_VERSION)
            or _parse_manifest_timestamp(bundle.get("exported_at")) is None
            or contains_forbidden_authentication_field(bundle)
        ):
            raise ContextExportError("source raw bundle is partial or noncanonical")
        change = bundle.get("change")
        detail = bundle.get("detail")
        comments = bundle.get("comments")
        robot_comments = bundle.get("robot_comments")
        project = path.parent.name
        try:
            number = int(path.stem)
        except ValueError as exc:
            raise ContextExportError("source raw bundle path is malformed") from exc
        listed = listed_by_key[(project, number)]
        if (
            not isinstance(change, dict)
            or change.get("project") != project
            or not _strict_json_equal(change.get("_number"), number)
            or change.get("updated") != listed["updated"]
            or not isinstance(detail, dict)
            or detail.get("project") != project
            or not _strict_json_equal(detail.get("_number"), number)
            or not isinstance(detail.get("messages"), list)
            or not all(isinstance(item, dict) for item in detail["messages"])
            or not isinstance(detail.get("revisions"), dict)
            or not all(
                isinstance(commit_id, str)
                and _COMMIT_ID_RE.fullmatch(commit_id) is not None
                and isinstance(revision, dict)
                and _valid_integer(revision.get("_number"))
                and revision["_number"] > 0
                and (
                    "description" not in revision
                    or revision["description"] is None
                    or isinstance(revision["description"], str)
                )
                for commit_id, revision in detail["revisions"].items()
            )
            or not _valid_grouped_raw_comments(comments)
            or not _valid_grouped_raw_comments(robot_comments)
        ):
            raise ContextExportError("source raw bundle identity or payload is invalid")
        inline_count = sum(len(items) for items in comments.values())
        robot_count = sum(len(items) for items in robot_comments.values())
        if inline_count != listed["reported_inline_comments"]:
            raise ContextExportError("source raw bundle comment coverage is incomplete")
        observed_endpoint_counts["review_messages"] += len(detail["messages"])
        observed_endpoint_counts["inline_comments"] += inline_count
        observed_endpoint_counts["robot_comments"] += robot_count
        observed_endpoint_counts["reported_inline_comments"] += inline_count
        records.extend(normalize_bundle(bundle))
        raw_bundles[(project, number)] = data
        raw_digest_entries.append(
            {"path": relative_path, "digest": hashlib.sha256(data).hexdigest()}
        )
    if observed_endpoint_counts != endpoint_counts:
        raise ContextExportError("source raw endpoint counts are inconsistent")

    records.sort(
        key=lambda record: (
            str(record.get("project")),
            int(record.get("change_number") or 0),
            str(record.get("updated") or ""),
            str(record.get("id") or ""),
        )
    )
    canonical_threads = build_threads(records)
    comments_bytes = _read_source_regular_file(
        corpus,
        "derived/comments.jsonl",
        "derived comments",
        observed_states=observed_source_states,
    )
    threads_bytes = _read_source_regular_file(
        corpus,
        "derived/threads.jsonl",
        "derived threads",
        observed_states=observed_source_states,
    )
    if comments_bytes != _canonical_jsonl_bytes(records):
        raise ContextExportError(
            "source derived comments are not the canonical raw projection"
        )
    if threads_bytes != _canonical_jsonl_bytes(canonical_threads):
        raise ContextExportError(
            "source derived threads are not the canonical raw projection"
        )

    provenance: dict[str, Any] = {
        "export_manifest": {
            "path": "export-manifest.json",
            "digest": hashlib.sha256(manifest_bytes).hexdigest(),
        },
        "raw_bundles": {
            "count": len(raw_digest_entries),
            "digest": sha256_json(raw_digest_entries),
        },
        "comments": {
            "path": "derived/comments.jsonl",
            "count": len(records),
            "digest": hashlib.sha256(comments_bytes).hexdigest(),
        },
        "threads": {
            "path": "derived/threads.jsonl",
            "count": len(canonical_threads),
            "digest": hashlib.sha256(threads_bytes).hexdigest(),
        },
    }
    for relative_path in sorted(observed_source_states):
        expected_digest, expected_identity = observed_source_states[relative_path]
        try:
            final_state = _observed_generated_state(corpus, relative_path)
        except ContextExportError as exc:
            raise ContextExportError(
                "source replay inputs changed during verification"
            ) from exc
        if (
            final_state is None
            or final_state[0] != expected_digest
            or final_state[1] != expected_identity
        ):
            raise ContextExportError(
                "source replay inputs changed during verification"
            )
    return (
        records,
        canonical_threads,
        {
            "digest": sha256_json(provenance),
            **provenance,
        },
        raw_bundles,
    )


def _source_snapshot_is_well_formed(value: object) -> bool:
    if not isinstance(value, dict) or set(value) != SOURCE_SNAPSHOT_FIELDS:
        return False
    if not isinstance(value.get("digest"), str) or _SHA256_RE.fullmatch(
        value["digest"]
    ) is None:
        return False
    export_manifest = value.get("export_manifest")
    raw_bundles = value.get("raw_bundles")
    comments = value.get("comments")
    threads = value.get("threads")
    if (
        not isinstance(export_manifest, dict)
        or set(export_manifest) != SOURCE_FILE_DIGEST_FIELDS
        or export_manifest.get("path") != "export-manifest.json"
        or not isinstance(export_manifest.get("digest"), str)
        or _SHA256_RE.fullmatch(export_manifest["digest"]) is None
        or not isinstance(raw_bundles, dict)
        or set(raw_bundles) != SOURCE_COLLECTION_DIGEST_FIELDS
        or not _strict_nonnegative_integer(raw_bundles.get("count"))
        or not isinstance(raw_bundles.get("digest"), str)
        or _SHA256_RE.fullmatch(raw_bundles["digest"]) is None
    ):
        return False
    for expected_path, item in (
        ("derived/comments.jsonl", comments),
        ("derived/threads.jsonl", threads),
    ):
        if (
            not isinstance(item, dict)
            or set(item) != SOURCE_JSONL_DIGEST_FIELDS
            or item.get("path") != expected_path
            or not _strict_nonnegative_integer(item.get("count"))
            or not isinstance(item.get("digest"), str)
            or _SHA256_RE.fullmatch(item["digest"]) is None
        ):
            return False
    provenance = {field: value[field] for field in SOURCE_SNAPSHOT_FIELDS - {"digest"}}
    return value["digest"] == sha256_json(provenance)


def _valid_owned_relative_path(value: object) -> bool:
    if (
        not isinstance(value, str)
        or not value
        or "\\" in value
        or value.startswith("/")
    ):
        return False
    path = Path(value)
    return bool(
        path.as_posix() == value
        and len(path.parts) >= 2
        and path.parts[0] == "context"
        and all(part not in {"", ".", ".."} for part in path.parts)
        and path.suffix == ".json"
        and _PUBLICATION_PROOF_NAME_RE.fullmatch(path.name) is None
    )


def _valid_publication_proof_path(value: object) -> bool:
    if (
        not isinstance(value, str)
        or not value
        or "\\" in value
        or value.startswith("/")
    ):
        return False
    path = Path(value)
    return bool(
        path.as_posix() == value
        and len(path.parts) >= 2
        and path.parts[0] == "context"
        and all(part not in {"", ".", ".."} for part in path.parts)
        and _PUBLICATION_PROOF_NAME_RE.fullmatch(path.name) is not None
    )


def _ownership_entry_is_well_formed(value: object) -> bool:
    return bool(
        isinstance(value, dict)
        and set(value) == OWNERSHIP_ENTRY_FIELDS
        and _valid_owned_relative_path(value.get("path"))
        and isinstance(value.get("digest"), str)
        and _SHA256_RE.fullmatch(value["digest"]) is not None
    )


def _ownership_map(value: object) -> dict[str, str] | None:
    if not isinstance(value, list) or not all(
        _ownership_entry_is_well_formed(item) for item in value
    ):
        return None
    paths = [item["path"] for item in value]
    if paths != sorted(set(paths)):
        return None
    return {item["path"]: item["digest"] for item in value}


def _ownership_entries(value: dict[str, str]) -> list[dict[str, str]]:
    return [
        {"path": path, "digest": value[path]}
        for path in sorted(value)
    ]


def _transition_body(
    prior: list[dict[str, Any]],
    target: dict[str, str] | None,
    removals: list[dict[str, Any]],
    proof: dict[str, Any] | None,
) -> dict[str, Any]:
    return {
        "prior": prior,
        "target": target,
        "removals": removals,
        "proof": proof,
    }


def _publication_proof_entry(
    target: dict[str, str],
    *,
    path_token: str | None = None,
    identity: list[int] | None = None,
    prior_digest: str | None = None,
    prior_identity: list[int] | None = None,
) -> dict[str, Any]:
    target_path = Path(target["path"])
    token = path_token or sha256_json(target)
    proof_path = target_path.with_name(f"!!proof-{token}.json").as_posix()
    return {
        "path": proof_path,
        "digest": target["digest"],
        "identity": identity,
        "prior_digest": prior_digest,
        "prior_identity": prior_identity,
    }


def _transition_identity_body(
    prior: list[dict[str, Any]],
    target: dict[str, str] | None,
    removals: list[dict[str, Any]],
    proof: dict[str, Any] | None,
) -> dict[str, Any]:
    normalized_proof = None
    if proof is not None:
        normalized_proof = {**proof, "identity": None}
    return _transition_body(prior, target, removals, normalized_proof)


def _transition_intent(
    ownership: dict[str, str],
    observed_states: dict[str, tuple[str, tuple[int, ...]]],
    *,
    target: dict[str, str] | None,
    removal_paths: Iterable[str],
) -> dict[str, Any]:
    removal_values = sorted(set(removal_paths))
    removals = [
        {
            "path": path,
            "digest": ownership[path],
            "identity": list(_inode_identity(observed_states[path][1])),
        }
        for path in removal_values
    ]
    involved_paths = set(removal_values)
    if target is not None and target["path"] in ownership:
        involved_paths.add(target["path"])
    prior = [
        {
            "path": path,
            "digest": ownership[path],
            "identity": list(_inode_identity(observed_states[path][1])),
        }
        for path in sorted(involved_paths)
    ]
    proof = None
    if target is not None:
        prior_target = next(
            (entry for entry in prior if entry["path"] == target["path"]), None
        )
        proof = _publication_proof_entry(
            target,
            path_token=os.urandom(32).hex(),
            identity=None,
            prior_digest=(prior_target["digest"] if prior_target is not None else None),
            prior_identity=(
                prior_target["identity"] if prior_target is not None else None
            ),
        )
    body = _transition_body(prior, target, removals, proof)
    identity_body = _transition_identity_body(prior, target, removals, proof)
    return {"id": sha256_json(identity_body), **body}


def _transition_entry_is_well_formed(value: object) -> bool:
    return bool(
        isinstance(value, dict)
        and set(value) == TRANSITION_ENTRY_FIELDS
        and _valid_owned_relative_path(value.get("path"))
        and isinstance(value.get("digest"), str)
        and _SHA256_RE.fullmatch(value["digest"]) is not None
        and isinstance(value.get("identity"), list)
        and len(value["identity"]) == 2
        and all(
            isinstance(item, int) and not isinstance(item, bool) and item >= 0
            for item in value["identity"]
        )
    )


def _transition_is_well_formed(
    value: object, ownership: dict[str, str]
) -> bool:
    if value is None:
        return True
    if not isinstance(value, dict) or set(value) != TRANSITION_FIELDS:
        return False
    prior = value.get("prior")
    target = value.get("target")
    removals = value.get("removals")
    proof = value.get("proof")
    if (
        not isinstance(prior, list)
        or not isinstance(removals, list)
        or not all(_transition_entry_is_well_formed(item) for item in prior)
        or not all(_transition_entry_is_well_formed(item) for item in removals)
        or (target is not None and not _ownership_entry_is_well_formed(target))
        or (
            proof is not None
            and not (
                isinstance(proof, dict)
                and set(proof) == PUBLICATION_PROOF_FIELDS
                and _valid_publication_proof_path(proof.get("path"))
                and isinstance(proof.get("digest"), str)
                and _SHA256_RE.fullmatch(proof["digest"]) is not None
                and (
                    proof.get("identity") is None
                    or (
                        isinstance(proof["identity"], list)
                        and len(proof["identity"]) == 2
                        and all(
                            isinstance(item, int)
                            and not isinstance(item, bool)
                            and item >= 0
                            for item in proof["identity"]
                        )
                    )
                )
                and (
                    (proof.get("prior_digest") is None and proof.get("prior_identity") is None)
                    or (
                        isinstance(proof.get("prior_digest"), str)
                        and _SHA256_RE.fullmatch(proof["prior_digest"]) is not None
                        and isinstance(proof.get("prior_identity"), list)
                        and len(proof["prior_identity"]) == 2
                        and all(
                            isinstance(item, int)
                            and not isinstance(item, bool)
                            and item >= 0
                            for item in proof["prior_identity"]
                        )
                    )
                )
            )
        )
    ):
        return False
    prior_paths = [item["path"] for item in prior]
    removal_paths = [item["path"] for item in removals]
    expected_prior_paths = set(removal_paths)
    if target is not None and target["path"] in ownership:
        expected_prior_paths.add(target["path"])
    if (
        prior_paths != sorted(set(prior_paths))
        or prior_paths != sorted(expected_prior_paths)
        or removal_paths != sorted(set(removal_paths))
        or not set(removal_paths).issubset(prior_paths)
        or (target is None and not removal_paths)
        or any(ownership.get(item["path"]) != item["digest"] for item in prior)
        or any(
            ownership.get(item["path"]) != item["digest"] for item in removals
        )
        or any(
            item
            != next(
                prior_item
                for prior_item in prior
                if prior_item["path"] == item["path"]
            )
            for item in removals
        )
        or (
            target is not None
            and target["path"] in set(removal_paths)
        )
        or (
            target is not None
            and (
                proof is None
                or Path(proof["path"]).parent != Path(target["path"]).parent
                or proof["digest"] != target["digest"]
            )
        )
        or (
            target is None and proof is not None
        )
        or (
            target is not None
            and target["path"] in ownership
            and (
                proof["prior_digest"] != ownership[target["path"]]
                or proof["prior_identity"]
                != next(
                    item["identity"]
                    for item in prior
                    if item["path"] == target["path"]
                )
            )
        )
        or (
            target is not None
            and target["path"] not in ownership
            and (
                proof["prior_digest"] is not None
                or proof["prior_identity"] is not None
            )
        )
    ):
        return False
    body = _transition_identity_body(prior, target, removals, proof)
    return bool(
        isinstance(value.get("id"), str)
        and _SHA256_RE.fullmatch(value["id"]) is not None
        and value["id"] == sha256_json(body)
    )


def _removal_quarantine_path(
    transition: dict[str, Any], index: int
) -> str:
    removal_path = Path(transition["removals"][index]["path"])
    return removal_path.with_name(
        f"!!remove-{transition['id']}-{index}.tmp"
    ).as_posix()


def _proof_quarantine_path(proof: dict[str, Any]) -> str:
    proof_path = Path(proof["path"])
    token = proof_path.name.removeprefix("!!proof-").removesuffix(".json")
    return proof_path.with_name(f"!!remove-proof-{token}.tmp").as_posix()


def _proof_staged_quarantine_path(proof: dict[str, Any]) -> str:
    proof_path = Path(proof["path"])
    token = proof_path.name.removeprefix("!!proof-").removesuffix(".json")
    return proof_path.with_name(
        f"!!remove-staged-proof-{token}.tmp"
    ).as_posix()


def _allowed_transaction_paths(
    manifest: dict[str, Any] | None,
) -> frozenset[str]:
    if manifest is None:
        return frozenset()
    ownership = _ownership_map(manifest.get("ownership"))
    if ownership is None:
        return frozenset()
    allowed: set[str] = set()
    transition = manifest.get("pending_transition")
    if _transition_is_well_formed(transition, ownership) and transition is not None:
        proof = transition.get("proof")
        if proof is not None:
            allowed.add(proof["path"])
            allowed.add(_proof_quarantine_path(proof))
            allowed.add(_proof_staged_quarantine_path(proof))
        allowed.update(
            _removal_quarantine_path(transition, index)
            for index in range(len(transition["removals"]))
        )
    return frozenset(allowed)


@dataclass(frozen=True)
class _ContextSourceLedger:
    requests: list[ContextRequest]
    snapshot: dict[str, Any]
    raw_bundles: dict[tuple[str, int], bytes]

    def __iter__(self) -> Iterator[object]:
        """Keep the established two-value internal/public unpacking contract."""
        yield self.requests
        yield self.snapshot


def _load_context_source(corpus: Path) -> _ContextSourceLedger:
    comments, threads, snapshot, raw_bundles = _verified_source_data(corpus)
    comments, threads = _merged_resolved_review_sources(comments, threads)
    return _ContextSourceLedger(
        collect_context_requests(comments, threads), snapshot, raw_bundles
    )


def load_context_requests(corpus: Path) -> list[ContextRequest]:
    requests, _snapshot = _load_context_source(corpus)
    return requests


def _retained_raw_bundle(
    raw_bundles: dict[tuple[str, int], bytes], request: ContextRequest
) -> bytes:
    try:
        return raw_bundles[(request.project, request.change_number)]
    except KeyError as exc:
        raise ContextExportError("retained raw source ledger is incomplete") from exc


def _load_change_context(
    corpus: Path,
    request: ContextRequest,
    *,
    source_data: bytes | None = None,
) -> dict[str, Any]:
    try:
        data = source_data
        if data is None:
            relative_path = f"raw/{request.project}/{request.change_number}.json"
            data = _read_source_regular_file(
                corpus, relative_path, "raw change bundle"
            )
        bundle = strict_json_loads(data.decode("utf-8"))
    except ContextExportError:
        raise
    except (UnicodeError, ValueError) as exc:
        raise ContextExportError("raw change bundle is malformed") from exc
    if not isinstance(bundle, dict):
        raise ContextExportError("raw change bundle is malformed")
    if not _strict_json_equal(bundle.get("schema_version"), SCHEMA_VERSION):
        raise ContextExportError("raw change bundle schema is unsupported")

    change = bundle.get("change")
    if (
        not isinstance(change, dict)
        or change.get("project") != request.project
        or not _strict_json_equal(change.get("_number"), request.change_number)
    ):
        raise ContextExportError("raw change bundle identity is invalid")

    detail = bundle.get("detail")
    if (
        not isinstance(detail, dict)
        or detail.get("project") != request.project
        or not _strict_json_equal(detail.get("_number"), request.change_number)
    ):
        raise ContextExportError("raw change detail identity is invalid")
    revisions = detail.get("revisions")
    if not isinstance(revisions, dict):
        raise ContextExportError("raw change bundle has no revisions object")
    matches = [
        (commit, revision)
        for commit, revision in revisions.items()
        if isinstance(commit, str)
        and _COMMIT_ID_RE.fullmatch(commit) is not None
        and isinstance(revision, dict)
        and _strict_json_equal(revision.get("_number"), request.patch_set)
    ]
    if len(matches) != 1:
        raise ContextExportError("raw change bundle lacks the requested patch set")
    revision_commit, revision = matches[0]
    for source in request.sources:
        commit_id = source.get("commit_id")
        side = source.get("side", "REVISION")
        if (
            commit_id is not None
            and side == "REVISION"
            and str(commit_id).lower() != revision_commit.lower()
        ):
            raise ContextExportError(
                "revision-side source commit_id does not match the raw revision"
            )
    description = revision.get("description")
    if description is not None and not isinstance(description, str):
        raise ContextExportError("raw patch-set description is malformed")
    raw_revision_digest = sha256_json(
        {
            "schema_version": SCHEMA_VERSION,
            "project": request.project,
            "change_number": request.change_number,
            "patch_set": request.patch_set,
            "revision_commit": revision_commit.lower(),
        }
    )
    return {
        "revision_commit": revision_commit,
        "raw_revision_digest": raw_revision_digest,
        "patch_set_description": description,
    }


def _build_change_context(
    raw_context: dict[str, Any],
    commit_info: dict[str, Any],
    *,
    endpoint: str,
    request: ContextRequest,
) -> dict[str, Any]:
    if commit_info.get("commit") != raw_context.get("revision_commit"):
        raise ContextExportError(
            "Gerrit CommitInfo does not match the requested raw revision",
            endpoint=endpoint,
        )
    parent_commits = [
        parent.get("commit")
        for parent in commit_info.get("parents", [])
        if isinstance(parent, dict) and isinstance(parent.get("commit"), str)
    ]
    try:
        comparison_base = _comparison_base(
            parent_commits, raw_context["revision_commit"], request
        )
    except ContextExportError as exc:
        exc.endpoint = endpoint
        raise
    return {
        "commit": commit_info["commit"],
        "subject": commit_info["subject"],
        "patch_set_description": raw_context["patch_set_description"],
        "parent_commits": parent_commits,
        "comparison_base": comparison_base,
    }


def _comparison_base(
    parent_commits: list[str], revision_commit: str, request: ContextRequest
) -> dict[str, Any] | None:
    parent_sources = [
        source
        for source in request.sources
        if source.get("side", "REVISION") == "PARENT"
    ]
    if not parent_sources:
        return None
    if request.comparison_parent is not None:
        if request.comparison_parent > len(parent_commits):
            raise ContextExportError(
                "explicit comparison parent is absent from Gerrit CommitInfo"
            )
        selected = parent_commits[request.comparison_parent - 1]
        for source in parent_sources:
            commit_id = source.get("commit_id")
            if commit_id is not None and str(commit_id).lower() != selected.lower():
                raise ContextExportError(
                    "parent-side source commit_id does not match its comparison parent"
                )
        return {
            "kind": "parent",
            "parent": request.comparison_parent,
            "commit": selected,
        }
    if len(parent_commits) == 1:
        selected = parent_commits[0]
        for source in parent_sources:
            commit_id = source.get("commit_id")
            if commit_id is not None and str(commit_id).lower() != selected.lower():
                raise ContextExportError(
                    "parent-side source commit_id does not match the sole parent"
                )
        return {"kind": "parent", "parent": 1, "commit": selected}
    if len(parent_commits) < 2:
        raise ContextExportError("parent-side source has no comparison base")

    source_commits = [source.get("commit_id") for source in parent_sources]
    if any(commit_id is None for commit_id in source_commits):
        raise ContextExportError(
            "auto-merge comparison identity is unavailable for a multi-parent revision"
        )
    normalized = {str(commit_id).lower() for commit_id in source_commits}
    if len(normalized) != 1:
        raise ContextExportError(
            "parent-side sources disagree on the auto-merge comparison identity"
        )
    comparison_commit = normalized.pop()
    if comparison_commit in {
        revision_commit.lower(),
        *(parent.lower() for parent in parent_commits),
    }:
        raise ContextExportError(
            "auto-merge comparison identity matches the revision or a real parent"
        )
    return {"kind": "auto_merge", "commit": comparison_commit}


def _change_context_matches(
    value: object,
    raw_context: dict[str, Any],
    request: ContextRequest,
) -> bool:
    if not (
        isinstance(value, dict)
        and set(value)
        == {
            "commit",
            "subject",
            "patch_set_description",
            "parent_commits",
            "comparison_base",
        }
        and value.get("commit") == raw_context.get("revision_commit")
        and isinstance(value.get("subject"), str)
        and value.get("patch_set_description")
        == raw_context.get("patch_set_description")
    ):
        return False
    parent_commits = value.get("parent_commits")
    if not isinstance(parent_commits, list) or not all(
        isinstance(parent, str) and _COMMIT_ID_RE.fullmatch(parent) is not None
        for parent in parent_commits
    ):
        return False
    try:
        expected_comparison = _comparison_base(
            parent_commits, raw_context["revision_commit"], request
        )
    except ContextExportError:
        return False
    if not _strict_json_equal(value.get("comparison_base"), expected_comparison):
        return False
    return True


def _artifact_relative_path(corpus: Path, request: ContextRequest) -> str:
    return artifact_path(corpus, request).relative_to(corpus).as_posix()


def _failure_artifact_relative_path(corpus: Path, request: ContextRequest) -> str:
    return failure_artifact_path(corpus, request).relative_to(corpus).as_posix()


def _request_descriptor(
    corpus: Path,
    request: ContextRequest,
    status: str,
    *,
    artifact_digest: str | None = None,
    failure_artifact_digest: str | None = None,
) -> dict[str, Any]:
    descriptor = {
        "artifact_key": request.artifact_key,
        "project": request.project,
        "change_number": request.change_number,
        "patch_set": request.patch_set,
        "file": request.file,
        "kind": request.kind,
        "artifact": _artifact_relative_path(corpus, request),
        "failure_artifact": _failure_artifact_relative_path(corpus, request),
        "artifact_digest": artifact_digest,
        "failure_artifact_digest": failure_artifact_digest,
        "source_digest": request.source_digest,
        "source_root_ids": [source["root_id"] for source in request.sources],
        "status": status,
    }
    if request.comparison_parent is not None:
        descriptor["comparison_parent"] = request.comparison_parent
    return descriptor


def _is_permanent_http_failure(
    exc: BaseException,
    request: ContextRequest,
    *,
    context: int,
) -> bool:
    return bool(
        isinstance(exc, GerritHTTPError)
        and isinstance(exc.http_status, int)
        and not isinstance(exc.http_status, bool)
        and exc.http_status in {404, 410}
        and isinstance(exc.attempts, int)
        and not isinstance(exc.attempts, bool)
        and exc.attempts > 0
        and isinstance(exc.endpoint, str)
        and exc.endpoint in _request_endpoints(request, context=context)
    )


def _permanent_evidence(
    request: ContextRequest,
    exc: GerritHTTPError,
    raw_context: dict[str, Any],
    *,
    origin: str,
) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "gerrit_origin": origin,
        "artifact_key": request.artifact_key,
        "project": request.project,
        "change_number": request.change_number,
        "patch_set": request.patch_set,
        "file": request.file,
        "kind": request.kind,
        "comparison_parent": request.comparison_parent,
        "raw_revision_digest": raw_context["raw_revision_digest"],
        "source_digest": request.source_digest,
        "source_root_ids": [source["root_id"] for source in request.sources],
        "endpoint": exc.endpoint,
        "http_status": exc.http_status,
        "attempts": exc.attempts,
        "reason": "permanent_unavailable",
    }


def _permanent_manifest_entry(
    corpus: Path,
    request: ContextRequest,
    evidence: dict[str, Any],
    *,
    status: str,
) -> dict[str, Any]:
    return {
        **evidence,
        "failure_artifact": _failure_artifact_relative_path(corpus, request),
        "status": status,
    }


def _artifact_is_current(
    corpus: Path,
    path: Path,
    request: ContextRequest,
    *,
    context: int,
    origin: str,
    change_context: dict[str, Any],
    secrets: tuple[str, ...] = (),
) -> bool:
    loaded = _read_generated_json(corpus, path)
    if loaded is None:
        return False
    artifact, _digest = loaded
    return _artifact_value_is_current(
        artifact,
        request,
        context=context,
        origin=origin,
        change_context=change_context,
        secrets=secrets,
    )


def _success_artifact_fields(
    request: ContextRequest, *, has_source_contexts: bool = False
) -> set[str]:
    fields = set(SUCCESS_ARTIFACT_FIELDS)
    if request.kind in {"file_diff", "commit_message"}:
        fields.add("diff_context")
    if request.comparison_parent is not None:
        fields.add("comparison_parent")
    if has_source_contexts:
        fields.add("source_contexts")
    return fields


def _artifact_value_is_current(
    artifact: object,
    request: ContextRequest,
    *,
    context: int,
    origin: str,
    change_context: dict[str, Any],
    secrets: tuple[str, ...] = (),
) -> bool:
    if not isinstance(artifact, dict) or _artifact_contains_authentication_material(
        artifact, secrets=secrets
    ):
        return False
    if set(artifact) != _success_artifact_fields(
        request, has_source_contexts="source_contexts" in artifact
    ):
        return False
    identity = {
        "schema_version": SCHEMA_VERSION,
        "gerrit_origin": origin,
        "artifact_key": request.artifact_key,
        "project": request.project,
        "change_number": request.change_number,
        "patch_set": request.patch_set,
        "file": request.file,
        "kind": request.kind,
        "endpoint": request_endpoint(request, context=context),
        "source_digest": request.source_digest,
        "sources": list(request.sources),
    }
    if request.comparison_parent is not None:
        identity["comparison_parent"] = request.comparison_parent
    if any(
        not _strict_json_equal(artifact.get(field), value)
        for field, value in identity.items()
    ):
        return False
    sources = artifact.get("sources")
    if (
        not isinstance(sources, list)
        or _request_digest(request.key, sources) != request.source_digest
    ):
        return False
    if not _change_context_matches(
        artifact.get("change_context"), change_context, request
    ):
        return False
    if request.kind in {"file_diff", "commit_message"}:
        if not _strict_json_equal(artifact.get("diff_context"), context):
            return False
    elif "diff_context" in artifact:
        return False
    payload = artifact.get("payload")
    if _contextual_payload_error(
        request,
        payload,
        artifact.get("source_contexts"),
        context=context,
    ) is not None:
        return False
    return True


def _previous_request_descriptor(
    corpus: Path, item: object
) -> tuple[ContextRequest, str] | None:
    if not isinstance(item, dict):
        return None
    key = _descriptor_key(item)
    if not _valid_descriptor_key(key):
        return None
    project, change_number, patch_set, file_name, comparison_parent = key
    status = item.get("status")
    source_digest = item.get("source_digest")
    source_root_ids = item.get("source_root_ids")
    kind = item.get("kind")
    artifact_digest = item.get("artifact_digest")
    failure_artifact_digest = item.get("failure_artifact_digest")
    if (
        not isinstance(status, str)
        or status not in REQUEST_STATUSES
        or not isinstance(source_digest, str)
        or _SHA256_RE.fullmatch(source_digest) is None
        or not isinstance(source_root_ids, list)
        or not source_root_ids
        or not all(
            isinstance(root_id, str) and bool(root_id.strip())
            for root_id in source_root_ids
        )
        or source_root_ids != sorted(set(source_root_ids))
        or not isinstance(kind, str)
    ):
        return None
    if status in SUCCESS_REQUEST_STATUSES:
        if (
            not isinstance(artifact_digest, str)
            or _SHA256_RE.fullmatch(artifact_digest) is None
            or failure_artifact_digest is not None
        ):
            return None
    elif status in PERMANENT_REQUEST_STATUSES:
        if (
            artifact_digest is not None
            or not isinstance(failure_artifact_digest, str)
            or _SHA256_RE.fullmatch(failure_artifact_digest) is None
        ):
            return None
    elif artifact_digest is not None or failure_artifact_digest is not None:
        return None
    try:
        ordinary_kind = _kind_for_file(file_name)  # type: ignore[arg-type]
    except ContextExportError:
        return None
    if file_name == "/COMMIT_MSG":
        if kind not in {"commit_message", "file_diff"}:
            return None
    elif kind != ordinary_kind:
        return None
    if comparison_parent is not None and kind != "file_diff":
        return None

    request = ContextRequest(
        project=project,  # type: ignore[arg-type]
        change_number=change_number,  # type: ignore[arg-type]
        patch_set=patch_set,  # type: ignore[arg-type]
        file=file_name,  # type: ignore[arg-type]
        kind=kind,
        comparison_parent=comparison_parent,  # type: ignore[arg-type]
        sources=tuple({"root_id": root_id} for root_id in source_root_ids),
        source_digest=source_digest,
    )
    if canonical_json_bytes(item) != canonical_json_bytes(
        _request_descriptor(
            corpus,
            request,
            status,
            artifact_digest=artifact_digest,
            failure_artifact_digest=failure_artifact_digest,
        )
    ):
        return None
    return request, status


def _valid_persisted_comment_provenance(
    value: object,
    *,
    file_name: str,
    comment_ids: list[str],
    message_digests: dict[str, str],
) -> bool:
    if not isinstance(value, list) or len(value) != len(comment_ids):
        return False
    seen: set[str] = set()
    for index, item in enumerate(value):
        if not isinstance(item, dict):
            return False
        required = {"id", "message", "message_digest", "patch_set", "file"}
        if not required.issubset(item) or not set(item).issubset(
            required | set(COMMENT_PROVENANCE_OPTIONAL_FIELDS)
        ):
            return False
        comment_id = item.get("id")
        if (
            comment_id != comment_ids[index]
            or not isinstance(comment_id, str)
            or comment_id in seen
            or item.get("file") != file_name
            or not isinstance(item.get("message"), str)
            or not _valid_integer(item.get("patch_set"))
            or item["patch_set"] < 1
            or item.get("message_digest") != message_digests.get(comment_id)
            or _message_digest(item.get("message"), "persisted comment")
            != item.get("message_digest")
        ):
            return False
        if index == 0:
            if "in_reply_to" in item:
                return False
        else:
            parent_id = item.get("in_reply_to")
            if not isinstance(parent_id, str) or parent_id not in seen:
                return False
        try:
            _validate_source_location_fields(item, file_name)
            _validate_source_comparison(item)
        except ContextExportError:
            return False
        seen.add(comment_id)
    return True


def _parse_strict_manifest_value(
    corpus: Path,
    value: object,
    *,
    secrets: tuple[str, ...] = (),
) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise _ManifestValidationError(
            "malformed_manifest", "context manifest is not an object"
        )
    if set(value) != MANIFEST_FIELDS:
        raise _ManifestValidationError(
            "invalid_manifest", "context manifest fields are malformed"
        )
    if _metadata_contains_authentication_material(value, secrets=secrets):
        raise _ManifestValidationError(
            "credential_material", "context manifest contains authentication material"
        )
    if not _strict_json_equal(value.get("schema_version"), SCHEMA_VERSION):
        raise _ManifestValidationError(
            "invalid_manifest", "context manifest schema is unsupported"
        )
    try:
        origin = _safe_base_url(value["base_url"])
    except (ContextExportError, TypeError) as exc:
        try:
            parsed = urlsplit(str(value.get("base_url", "")))
            has_auth = parsed.username is not None or parsed.password is not None
        except ValueError:
            has_auth = False
        raise _ManifestValidationError(
            "credential_material" if has_auth else "invalid_manifest",
            "context manifest base URL is invalid",
        ) from exc
    if value["base_url"] != origin:
        raise _ManifestValidationError(
            "invalid_manifest", "context manifest base URL is not normalized"
        )
    try:
        projects = _validated_projects(value["projects"])
        context = _validate_context_bound(value["diff_context"])
    except (ContextExportError, TypeError, ValueError) as exc:
        raise _ManifestValidationError(
            "invalid_manifest", "context manifest scope is invalid"
        ) from exc
    if list(projects) != value["projects"]:
        raise _ManifestValidationError(
            "invalid_manifest", "context manifest project scope is malformed"
        )
    if not _source_snapshot_is_well_formed(value.get("source_snapshot")):
        raise _ManifestValidationError(
            "invalid_manifest", "context manifest source provenance is malformed"
        )
    ownership = _ownership_map(value.get("ownership"))
    if ownership is None:
        raise _ManifestValidationError(
            "invalid_manifest", "context manifest ownership ledger is malformed"
        )
    if not _transition_is_well_formed(value.get("pending_transition"), ownership):
        raise _ManifestValidationError(
            "invalid_manifest", "context manifest transition intent is malformed"
        )
    started_at = _parse_manifest_timestamp(value["started_at"])
    completed_at = _parse_manifest_timestamp(value["completed_at"])
    if started_at is None or completed_at is None or completed_at < started_at:
        raise _ManifestValidationError(
            "invalid_manifest", "context manifest timestamps are invalid"
        )

    request_items = value["requests"]
    failed_items = value["failed_requests"]
    permanent_items = value["permanent_failures"]
    if not all(
        isinstance(items, list)
        for items in (request_items, failed_items, permanent_items)
    ):
        raise _ManifestValidationError(
            "invalid_manifest", "context manifest arrays are malformed"
        )

    descriptors: dict[
        tuple[str, int, int, str, int | None],
        tuple[ContextRequest, str, dict[str, Any]],
    ] = {}
    for item in request_items:
        parsed_descriptor = _previous_request_descriptor(corpus, item)
        if parsed_descriptor is None:
            raise _ManifestValidationError(
                "invalid_manifest", "context manifest request is malformed"
            )
        request, status = parsed_descriptor
        if request.key in descriptors:
            raise _ManifestValidationError(
                "invalid_manifest", "context manifest repeats a request"
            )
        descriptors[request.key] = (request, status, item)

    success_count = sum(
        status in SUCCESS_REQUEST_STATUSES
        for _request, status, _item in descriptors.values()
    )
    permanent_count = sum(
        status in PERMANENT_REQUEST_STATUSES
        for _request, status, _item in descriptors.values()
    )
    resumed_count = sum(
        status in {"resumed", "resumed_permanent"}
        for _request, status, _item in descriptors.values()
    )
    failed_keys = {
        key
        for key, (_request, status, _item) in descriptors.items()
        if status == "failed"
    }
    count_values = (
        value["expected_requests"],
        value["completed_requests"],
        value["resumed_requests"],
        value["permanent_requests"],
    )
    if not all(_valid_integer(item) and item >= 0 for item in count_values):
        raise _ManifestValidationError(
            "invalid_manifest", "context manifest counts are malformed"
        )
    if (
        value["expected_requests"] != len(descriptors)
        or value["completed_requests"] != success_count
        or value["resumed_requests"] != resumed_count
        or value["permanent_requests"] != permanent_count
        or len(failed_items) != len(failed_keys)
        or len(permanent_items) != permanent_count
    ):
        raise _ManifestValidationError(
            "invalid_manifest", "context manifest counts are inconsistent"
        )

    seen_failed: set[tuple[str, int, int, str, int | None]] = set()
    for item in failed_items:
        if not isinstance(item, dict):
            raise _ManifestValidationError(
                "invalid_manifest", "context manifest failure is malformed"
            )
        key = _descriptor_key(item)
        if not _valid_descriptor_key(key) or key not in failed_keys:
            raise _ManifestValidationError(
                "invalid_manifest", "context manifest failure identity is invalid"
            )
        typed_key = key  # type: ignore[assignment]
        if typed_key in seen_failed:
            raise _ManifestValidationError(
                "invalid_manifest", "context manifest repeats a failure"
            )
        descriptor = descriptors[typed_key][2]
        if set(item) != set(descriptor) | FAILURE_EXTRA_FIELDS or any(
            not _strict_json_equal(item.get(field), expected)
            for field, expected in descriptor.items()
        ):
            raise _ManifestValidationError(
                "invalid_manifest", "context manifest failure fields are malformed"
            )
        if (
            not isinstance(item["endpoint"], str)
            or not _valid_integer(item["attempts"])
            or item["attempts"] < 0
            or (
                item["http_status"] is not None
                and (
                    not _valid_integer(item["http_status"])
                    or not 100 <= item["http_status"] <= 599
                )
            )
            or item["stage"] not in {"source", "fetch", "write"}
            or not isinstance(item["reason"], str)
            or not isinstance(item["error_type"], str)
            or not isinstance(item["message"], str)
        ):
            raise _ManifestValidationError(
                "invalid_manifest", "context manifest failure values are malformed"
            )
        seen_failed.add(typed_key)
    if seen_failed != failed_keys:
        raise _ManifestValidationError(
            "invalid_manifest", "context manifest omits a failed request"
        )

    expected_permanent = {
        key
        for key, (_request, status, _item) in descriptors.items()
        if status in PERMANENT_REQUEST_STATUSES
    }
    seen_permanent: set[tuple[str, int, int, str, int | None]] = set()
    for item in permanent_items:
        if not isinstance(item, dict):
            raise _ManifestValidationError(
                "invalid_manifest", "permanent manifest entry is malformed"
            )
        key = _descriptor_key(item)
        if (
            not _valid_descriptor_key(key)
            or key not in expected_permanent
            or key in seen_permanent
        ):
            raise _ManifestValidationError(
                "invalid_manifest", "permanent manifest identity is invalid"
            )
        typed_key = key  # type: ignore[assignment]
        request, status, _descriptor = descriptors[typed_key]
        if set(item) != PERMANENT_EVIDENCE_FIELDS | {
            "failure_artifact",
            "status",
        }:
            raise _ManifestValidationError(
                "invalid_manifest", "permanent manifest fields are malformed"
            )
        evidence = {field: item[field] for field in PERMANENT_EVIDENCE_FIELDS}
        raw_digest = evidence.get("raw_revision_digest")
        if (
            not isinstance(raw_digest, str)
            or _SHA256_RE.fullmatch(raw_digest) is None
            or _validate_permanent_evidence(
                evidence,
                request,
                context=context,
                origin=origin,
                raw_context={"raw_revision_digest": raw_digest},
                secrets=secrets,
            )
            or canonical_json_bytes(item)
            != canonical_json_bytes(
                _permanent_manifest_entry(corpus, request, evidence, status=status)
            )
        ):
            raise _ManifestValidationError(
                "invalid_manifest", "permanent manifest evidence is malformed"
            )
        seen_permanent.add(typed_key)
    if seen_permanent != expected_permanent:
        raise _ManifestValidationError(
            "invalid_manifest", "context manifest omits permanent evidence"
        )
    return value


def _read_strict_manifest(
    corpus: Path,
    *,
    secrets: tuple[str, ...] = (),
) -> tuple[dict[str, Any], str, tuple[int, int]] | None:
    path = corpus / "context-manifest.json"
    state = _read_generated_regular_file_state(corpus, path)
    if state is None:
        if _generated_entry_exists(corpus, path):
            raise _ManifestValidationError(
                "malformed_manifest",
                "context manifest is not a no-follow regular file",
            )
        return None
    data, identity = state
    try:
        value = strict_json_loads(data.decode("utf-8"))
    except (UnicodeError, ValueError) as exc:
        raise _ManifestValidationError(
            "malformed_manifest", "context manifest is not readable JSON"
        ) from exc
    manifest = _parse_strict_manifest_value(corpus, value, secrets=secrets)
    return manifest, hashlib.sha256(data).hexdigest(), identity


def _recover_manifest_publication(
    corpus: Path, *, secrets: tuple[str, ...]
) -> None:
    """Finish one inode-bound manifest exchange or cleanup after a hard crash."""
    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    if hasattr(os, "O_CLOEXEC"):
        directory_flags |= os.O_CLOEXEC
    directory_fd = _open_corpus_directory(corpus, directory_flags)
    try:
        names = os.listdir(directory_fd)
    finally:
        os.close(directory_fd)

    recoverable: dict[str, re.Match[str]] = {}
    for name in names:
        stage_candidate = name
        if name.endswith(".publish-remove"):
            stage_candidate = name.removesuffix(".publish-remove")
        elif name.endswith(".remove"):
            stage_candidate = name.removesuffix(".remove")
        match = _MANIFEST_STAGE_RE.fullmatch(stage_candidate)
        if match is not None:
            recoverable[stage_candidate] = match
    if not recoverable:
        return
    if len(recoverable) != 1:
        raise ContextExportError("manifest publication staging is ambiguous")

    stage_name, match = next(iter(recoverable.items()))
    quarantine_name = f"{stage_name}.remove"
    staged_quarantine_name = f"{stage_name}.publish-remove"
    prior_identity = (int(match.group(1)), int(match.group(2)))
    staged_identity = (int(match.group(3)), int(match.group(4)))
    prior_digest = match.group(5)
    staged_digest = match.group(6)

    def observed(relative_path: str) -> tuple[str, tuple[int, ...]] | None:
        return _observed_generated_state(corpus, relative_path)

    def matches(
        state: tuple[str, tuple[int, ...]] | None,
        digest: str,
        identity: tuple[int, int],
    ) -> bool:
        return bool(
            state is not None
            and state[0] == digest
            and _inode_identity(state[1]) == identity
        )

    def require_valid_manifest(relative_path: str) -> None:
        state = _read_generated_regular_file_state(
            corpus, corpus / relative_path
        )
        if state is None:
            raise ContextExportError("manifest publication stage is unreadable")
        data, _identity = state
        try:
            value = strict_json_loads(data.decode("utf-8"))
        except (UnicodeError, ValueError) as exc:
            raise ContextExportError(
                "manifest publication stage is malformed"
            ) from exc
        if data != _generated_json_bytes(value):
            raise ContextExportError(
                "manifest publication stage is noncanonical"
            )
        _parse_strict_manifest_value(corpus, value, secrets=secrets)

    target_state = observed("context-manifest.json")
    stage_state = observed(stage_name)
    quarantine_state = observed(quarantine_name)
    staged_quarantine_state = observed(staged_quarantine_name)
    target_is_prior = matches(target_state, prior_digest, prior_identity)
    target_is_staged = matches(target_state, staged_digest, staged_identity)
    stage_is_prior = matches(stage_state, prior_digest, prior_identity)
    stage_is_staged = matches(stage_state, staged_digest, staged_identity)
    quarantine_is_prior = matches(
        quarantine_state, prior_digest, prior_identity
    )
    staged_quarantine_is_staged = matches(
        staged_quarantine_state, staged_digest, staged_identity
    )

    before_quarantine = bool(
        target_is_prior
        and stage_is_staged
        and quarantine_state is None
        and staged_quarantine_state is None
    )
    after_quarantine = bool(
        target_state is None
        and stage_is_staged
        and quarantine_is_prior
        and staged_quarantine_state is None
    )
    cleanup_states = bool(
        target_is_staged
        and (
            (
                stage_is_staged
                and quarantine_is_prior
                and staged_quarantine_state is None
            )
            or (
                stage_state is None
                and quarantine_is_prior
                and (
                    staged_quarantine_state is None
                    or staged_quarantine_is_staged
                )
            )
            or (
                stage_is_prior
                and quarantine_state is None
                and staged_quarantine_state is None
            )
        )
    )
    if not (before_quarantine or after_quarantine or cleanup_states):
        raise ContextExportError("manifest publication stage is ambiguous")
    for relative_path, state in (
        ("context-manifest.json", target_state),
        (stage_name, stage_state),
        (quarantine_name, quarantine_state),
        (staged_quarantine_name, staged_quarantine_state),
    ):
        if state is not None:
            require_valid_manifest(relative_path)

    if before_quarantine or after_quarantine:
        directory_fd = _open_corpus_directory(corpus, directory_flags)
        target_fd: int | None = None
        stage_fd: int | None = None
        try:
            target_fd = _open_held_generated_entry_at(
                directory_fd,
                (
                    "context-manifest.json"
                    if before_quarantine
                    else quarantine_name
                ),
                expected_digest=prior_digest,
                expected_identity=prior_identity,
            )
            stage_fd = _open_held_generated_entry_at(
                directory_fd,
                stage_name,
                expected_digest=staged_digest,
                expected_identity=staged_identity,
            )
            if before_quarantine:
                _publish_held_generated_entry(
                    directory_fd,
                    stage_name,
                    stage_fd,
                    "context-manifest.json",
                    target_fd,
                    quarantine_name,
                    source_digest=staged_digest,
                    source_identity=staged_identity,
                    prior_digest=prior_digest,
                    prior_identity=prior_identity,
                )
            else:
                _link_fd_noreplace(
                    stage_fd, directory_fd, "context-manifest.json"
                )
                os.fsync(directory_fd)
                if not _held_generated_entry_matches_path(
                    directory_fd,
                    "context-manifest.json",
                    stage_fd,
                    expected_digest=staged_digest,
                    expected_identity=staged_identity,
                ):
                    raise OSError(
                        "recovered manifest lost its held staged inode"
                    )
        except OSError as exc:
            raise ContextExportError(
                "manifest publication exchange did not converge"
            ) from exc
        finally:
            if stage_fd is not None:
                os.close(stage_fd)
            if target_fd is not None:
                os.close(target_fd)
            os.close(directory_fd)

    stage_state = observed(stage_name)
    staged_quarantine_state = observed(staged_quarantine_name)
    if matches(stage_state, staged_digest, staged_identity):
        if not _remove_owned_generated_file(
            corpus,
            corpus / stage_name,
            staged_digest,
            expected_identity=staged_identity,
            quarantine_path=corpus / staged_quarantine_name,
        ):
            raise ContextExportError(
                "manifest staged publication cleanup did not converge"
            )
    elif stage_state is None and matches(
        staged_quarantine_state, staged_digest, staged_identity
    ):
        if not _remove_owned_generated_file(
            corpus,
            corpus / stage_name,
            staged_digest,
            expected_identity=staged_identity,
            quarantine_path=corpus / staged_quarantine_name,
        ):
            raise ContextExportError(
                "manifest staged publication cleanup did not converge"
            )
    elif not (
        stage_state is None and staged_quarantine_state is None
    ) and not matches(stage_state, prior_digest, prior_identity):
        raise ContextExportError("manifest staged cleanup state is ambiguous")

    stage_state = observed(stage_name)
    quarantine_state = observed(quarantine_name)
    if matches(quarantine_state, prior_digest, prior_identity) and stage_state is None:
        if not _remove_owned_generated_file(
            corpus,
            corpus / quarantine_name,
            prior_digest,
            expected_identity=prior_identity,
            quarantine_path=corpus / stage_name,
        ):
            raise ContextExportError(
                "manifest prior publication cleanup did not converge"
            )
    elif matches(stage_state, prior_digest, prior_identity) and quarantine_state is None:
        if not _remove_owned_generated_file(
            corpus,
            corpus / quarantine_name,
            prior_digest,
            expected_identity=prior_identity,
            quarantine_path=corpus / stage_name,
        ):
            raise ContextExportError(
                "manifest prior publication cleanup did not converge"
            )
    elif not (stage_state is None and quarantine_state is None):
        raise ContextExportError("manifest prior cleanup state is ambiguous")

    if (
        observed(stage_name) is not None
        or observed(quarantine_name) is not None
        or observed(staged_quarantine_name) is not None
        or not matches(
            observed("context-manifest.json"), staged_digest, staged_identity
        )
    ):
        raise ContextExportError("manifest publication recovery is incomplete")


def _previous_manifest_owned_files(
    corpus: Path,
    *,
    secrets: tuple[str, ...],
    manifest: dict[str, Any] | None = None,
) -> tuple[dict[str, str], set[str]]:
    """Return the independent byte ledger and active request locators."""
    if manifest is None:
        loaded_manifest = _read_strict_manifest(corpus, secrets=secrets)
        if loaded_manifest is None:
            return {}, set()
        manifest, _manifest_digest, _manifest_identity = loaded_manifest
    if manifest is None:
        return {}, set()
    try:
        _parse_strict_manifest_value(corpus, manifest, secrets=secrets)
    except _ManifestValidationError:
        return {}, set()
    owned = _ownership_map(manifest.get("ownership"))
    if owned is None:
        return {}, set()
    manifested_locators: set[str] = set()
    for item in manifest["requests"]:
        parsed = _previous_request_descriptor(corpus, item)
        if parsed is None:
            return {}, set()
        request, status = parsed
        if status in SUCCESS_REQUEST_STATUSES:
            manifested_locators.add(_artifact_relative_path(corpus, request))
        elif status in PERMANENT_REQUEST_STATUSES:
            manifested_locators.add(
                _failure_artifact_relative_path(corpus, request)
            )
    return owned, manifested_locators


def _safe_failure(
    corpus: Path,
    request: ContextRequest,
    exc: BaseException,
    *,
    context: int,
    stage: str,
) -> dict[str, Any]:
    endpoint = request_endpoint(request, context=context)
    allowed_endpoints = set(_request_endpoints(request, context=context))
    attempts = 0
    http_status: int | None = None
    if isinstance(exc, GerritError):
        message = "Gerrit context request failed"
        if exc.endpoint in allowed_endpoints:
            endpoint = exc.endpoint
        if (
            isinstance(exc.attempts, int)
            and not isinstance(exc.attempts, bool)
            and exc.attempts > 0
        ):
            attempts = exc.attempts
        else:
            attempts = 1
        if (
            isinstance(exc.http_status, int)
            and not isinstance(exc.http_status, bool)
            and 100 <= exc.http_status <= 599
        ):
            http_status = exc.http_status
        reason = (
            exc.reason
            if exc.reason
            in {
                "authentication",
                "http_error",
                "network_error",
                "network_timeout",
                "invalid_content_length",
                "malformed_framing",
                "protocol_error",
                "redirect",
                "response_deadline",
                "response_too_large",
                "response_truncated",
            }
            else "gerrit_error"
        )
    elif isinstance(exc, ContextExportError):
        message = "Gerrit response or source context failed validation"
        if exc.endpoint in allowed_endpoints:
            endpoint = exc.endpoint
        if stage == "source":
            reason = "source_context"
            attempts = 0
        else:
            reason = (
                exc.reason
                if exc.reason
                in {"network_error", "network_timeout", "response_validation"}
                else "response_validation"
            )
            if reason in {"network_error", "network_timeout"}:
                message = "Gerrit context request failed"
            attempts = (
                exc.attempts
                if isinstance(exc.attempts, int)
                and not isinstance(exc.attempts, bool)
                and exc.attempts > 0
                else 1
            )
    elif isinstance(exc, TimeoutError) and stage == "fetch":
        message = "Gerrit context request timed out"
        reason = "network_timeout"
        attempts = 1
    elif isinstance(exc, OSError):
        message = "context artifact write failed"
        reason = "artifact_write" if stage == "write" else "network_error"
        attempts = 1
    else:
        message = "unexpected context export error"
        reason = "unexpected_error"
    return {
        **_request_descriptor(corpus, request, "failed"),
        "endpoint": endpoint,
        "attempts": attempts,
        "http_status": http_status,
        "stage": stage,
        "reason": reason,
        "error_type": type(exc).__name__,
        "message": message,
    }


def _verify_descriptor_file_digests(
    corpus: Path, descriptors: Iterable[dict[str, Any]]
) -> None:
    for descriptor in descriptors:
        status = descriptor.get("status")
        if status in SUCCESS_REQUEST_STATUSES:
            relative_path = descriptor["artifact"]
            expected_digest = descriptor["artifact_digest"]
        elif status in PERMANENT_REQUEST_STATUSES:
            relative_path = descriptor["failure_artifact"]
            expected_digest = descriptor["failure_artifact_digest"]
        else:
            continue
        data = _read_generated_regular_file(corpus, corpus / relative_path)
        if (
            data is None
            or not isinstance(expected_digest, str)
            or hashlib.sha256(data).hexdigest() != expected_digest
        ):
            raise ContextExportError(
                "generated evidence changed before manifest publication"
            )


def _verify_context_source_snapshot(
    corpus: Path,
    expected_requests: list[ContextRequest],
    expected_snapshot: dict[str, Any],
) -> None:
    try:
        current_requests, current_snapshot = _load_context_source(corpus)
    except ContextExportError as exc:
        raise ContextExportError(
            "source snapshot changed during context export"
        ) from exc
    if current_requests != expected_requests or not _strict_json_equal(
        current_snapshot, expected_snapshot
    ):
        raise ContextExportError("source snapshot changed during context export")


def _context_root_identity(context_root: Path) -> tuple[int, ...] | None:
    """Bind the live context-root pathname to one stable held descriptor."""
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    if hasattr(os, "O_CLOEXEC"):
        flags |= os.O_CLOEXEC
    root_fd: int | None = None
    try:
        try:
            root_fd = os.open(context_root, flags)
        except FileNotFoundError:
            return None
        before = os.fstat(root_fd)
        live = os.stat(context_root, follow_symlinks=False)
        after = os.fstat(root_fd)
        before_identity = _stable_stat_identity(before)
        if (
            not stat.S_ISDIR(live.st_mode)
            or before_identity != _stable_stat_identity(after)
            or before_identity != _stable_stat_identity(live)
        ):
            raise ContextExportError(
                "generated context root changed during observation"
            )
        return before_identity
    except OSError as exc:
        raise ContextExportError("generated context root is unsafe") from exc
    finally:
        if root_fd is not None:
            os.close(root_fd)


def _generated_context_checkpoint(
    corpus: Path, manifest: dict[str, Any]
) -> tuple[
    str,
    tuple[int, int],
    tuple[int, ...] | None,
    tuple[tuple[str, str, tuple[int, ...]], ...],
    tuple[str, ...],
    bool,
]:
    """Capture one transient inode-bound view of all completed generated state."""
    ownership = _ownership_map(manifest.get("ownership"))
    request_items = manifest.get("requests")
    if ownership is None or not isinstance(request_items, list):
        raise ContextExportError("generated context manifest is incomplete")

    active: dict[str, str] = {}
    for item in request_items:
        if not isinstance(item, dict):
            raise ContextExportError("generated context manifest is incomplete")
        status = item.get("status")
        if status in SUCCESS_REQUEST_STATUSES:
            relative_path = item.get("artifact")
            expected_digest = item.get("artifact_digest")
        elif status in PERMANENT_REQUEST_STATUSES:
            relative_path = item.get("failure_artifact")
            expected_digest = item.get("failure_artifact_digest")
        else:
            continue
        if (
            not isinstance(relative_path, str)
            or not isinstance(expected_digest, str)
            or _SHA256_RE.fullmatch(expected_digest) is None
            or relative_path in active
        ):
            raise ContextExportError("generated context manifest is incomplete")
        active[relative_path] = expected_digest
    if any(ownership.get(path) != digest for path, digest in active.items()):
        raise ContextExportError("generated context ownership is incomplete")

    def observe_artifacts() -> tuple[tuple[str, str, tuple[int, ...]], ...]:
        observed: list[tuple[str, str, tuple[int, ...]]] = []
        for relative_path in sorted(ownership):
            state = _observed_generated_state(corpus, relative_path)
            if state is None or state[0] != ownership[relative_path]:
                raise ContextExportError("generated context artifact changed")
            observed.append((relative_path, state[0], state[1]))
        return tuple(observed)

    initial_manifest = _read_strict_manifest(corpus)
    if initial_manifest is None or not _strict_json_equal(
        initial_manifest[0], manifest
    ):
        raise ContextExportError("generated context manifest changed")
    initial_root = _context_root_identity(corpus / "context")
    initial_artifacts = observe_artifacts()
    inventory, unsafe = _context_artifact_entries(
        corpus / "context"
    )
    inventory_relative = {
        path.relative_to(corpus).as_posix() for path in inventory
    }
    if unsafe or inventory_relative != set(ownership):
        raise ContextExportError("generated context inventory is unsafe")
    final_artifacts = observe_artifacts()
    final_root = _context_root_identity(corpus / "context")
    final_manifest = _read_strict_manifest(corpus)
    if (
        initial_artifacts != final_artifacts
        or initial_root != final_root
        or final_manifest is None
        or not _strict_json_equal(final_manifest[0], manifest)
        or initial_manifest[1:] != final_manifest[1:]
    ):
        raise ContextExportError("generated context changed during observation")
    return (
        final_manifest[1],
        final_manifest[2],
        final_root,
        final_artifacts,
        tuple(
            sorted(inventory_relative)
        ),
        unsafe,
    )


def _observed_generated_digest(corpus: Path, relative_path: str) -> str | None:
    path = corpus / relative_path
    data = _read_generated_regular_file(corpus, path)
    if data is None:
        if _generated_entry_exists(corpus, path):
            raise ContextExportError("generated transition path is unsafe")
        return None
    return hashlib.sha256(data).hexdigest()


def _observed_generated_state(
    corpus: Path, relative_path: str
) -> tuple[str, tuple[int, ...]] | None:
    """Observe bytes and inode identity without accepting a pathname swap."""
    path = corpus / relative_path
    try:
        opened_parent = _open_generated_parent(
            corpus, path, strict_ancestors=True
        )
    except OSError as exc:
        raise ContextExportError("generated transition path is unsafe") from exc
    if opened_parent is None:
        return None
    directory_fd, name = opened_parent
    file_fd: int | None = None
    try:
        flags = os.O_RDONLY | os.O_NOFOLLOW
        if hasattr(os, "O_NONBLOCK"):
            flags |= os.O_NONBLOCK
        if hasattr(os, "O_CLOEXEC"):
            flags |= os.O_CLOEXEC
        try:
            file_fd = os.open(name, flags, dir_fd=directory_fd)
        except FileNotFoundError:
            return None
        except OSError as exc:
            raise ContextExportError("generated transition path is unsafe") from exc
        _lock_generated_file(file_fd)
        digest, identity = _stable_fd_digest(file_fd)
        try:
            path_stat = os.stat(
                name, dir_fd=directory_fd, follow_symlinks=False
            )
        except OSError as exc:
            raise ContextExportError(
                "generated transition pathname changed during observation"
            ) from exc
        final_digest, final_identity = _stable_fd_digest(file_fd)
        if (
            _stable_stat_identity(path_stat) != identity
            or final_identity != identity
            or final_digest != digest
        ):
            raise ContextExportError(
                "generated transition pathname changed during observation"
            )
        return digest, identity
    except OSError as exc:
        raise ContextExportError("generated transition path is unsafe") from exc
    finally:
        if file_fd is not None:
            os.close(file_fd)
        os.close(directory_fd)


def _observed_publication_proof_state(
    corpus: Path, proof: dict[str, Any]
) -> tuple[str, tuple[int, ...]] | None:
    return _observed_generated_state(corpus, proof["path"])


def _publication_proof_state_matches(
    proof: dict[str, Any],
    state: tuple[str, tuple[int, ...]],
) -> bool:
    digest, identity = state
    persisted_identity = proof.get("identity")
    return bool(
        digest == proof["digest"]
        and persisted_identity is not None
        and _inode_identity(identity) == tuple(persisted_identity)
    )


def _proof_and_target_share_publication(
    corpus: Path,
    target: dict[str, str],
    proof: dict[str, Any],
) -> bool:
    target_state = _observed_generated_state(corpus, target["path"])
    proof_state = _observed_publication_proof_state(corpus, proof)
    if target_state is None or proof.get("identity") is None:
        return False
    if (
        target_state[0] != target["digest"]
        or _inode_identity(target_state[1]) != tuple(proof["identity"])
    ):
        return False
    if proof["prior_identity"] is None:
        return proof_state is None
    if proof_state is None:
        return True
    return bool(
        proof_state[0] == proof["prior_digest"]
        and _inode_identity(proof_state[1]) == tuple(proof["prior_identity"])
    )


def _publish_generated_from_proof(
    corpus: Path,
    target: dict[str, str],
    proof: dict[str, Any],
) -> None:
    """Publish a bound staging inode without clobbering a raced pathname."""
    target_path = corpus / target["path"]
    proof_path = corpus / proof["path"]
    if target_path.parent != proof_path.parent:
        raise OSError("publication proof is not adjacent to its target")
    prior_identity = proof["prior_identity"]
    prior_digest = proof["prior_digest"]
    directory_fd, target_name = _open_or_create_generated_parent(
        corpus, target_path
    )
    proof_fd: int | None = None
    prior_fd: int | None = None
    proof_identity = tuple(proof["identity"])
    prior_quarantine_relative = _proof_quarantine_path(proof)
    staged_quarantine_relative = _proof_staged_quarantine_path(proof)
    prior_quarantine_name = Path(prior_quarantine_relative).name
    try:
        proof_fd = _open_held_generated_entry_at(
            directory_fd,
            proof_path.name,
            expected_digest=proof["digest"],
            expected_identity=proof_identity,
        )
        if prior_identity is None:
            _link_fd_noreplace(proof_fd, directory_fd, target_name)
            os.fsync(directory_fd)
            if not _held_generated_entry_matches_path(
                directory_fd,
                target_name,
                proof_fd,
                expected_digest=proof["digest"],
                expected_identity=proof_identity,
            ):
                raise OSError("published target lost its held proof inode")
        else:
            prior_identity_value = tuple(prior_identity)
            already_quarantined = False
            try:
                prior_fd = _open_held_generated_entry_at(
                    directory_fd,
                    target_name,
                    expected_digest=prior_digest,
                    expected_identity=prior_identity_value,
                )
            except FileNotFoundError:
                prior_fd = _open_held_generated_entry_at(
                    directory_fd,
                    prior_quarantine_name,
                    expected_digest=prior_digest,
                    expected_identity=prior_identity_value,
                )
                already_quarantined = True
            if already_quarantined:
                _link_fd_noreplace(proof_fd, directory_fd, target_name)
                os.fsync(directory_fd)
                if not _held_generated_entry_matches_path(
                    directory_fd,
                    target_name,
                    proof_fd,
                    expected_digest=proof["digest"],
                    expected_identity=proof_identity,
                ):
                    raise OSError("published target lost its held proof inode")
            else:
                _publish_held_generated_entry(
                    directory_fd,
                    proof_path.name,
                    proof_fd,
                    target_name,
                    prior_fd,
                    prior_quarantine_name,
                    source_digest=proof["digest"],
                    source_identity=proof_identity,
                    prior_digest=prior_digest,
                    prior_identity=prior_identity_value,
                )
    finally:
        if prior_fd is not None:
            os.close(prior_fd)
        if proof_fd is not None:
            os.close(proof_fd)
        os.close(directory_fd)

    try:
        _cleanup_publication_proof(corpus, target, proof)
    except ContextExportError as exc:
        raise OSError("publication proof cleanup failed") from exc
    if not _proof_and_target_share_publication(corpus, target, proof):
        raise OSError("published target no longer matches its staging inode")


def _cleanup_publication_proof(
    corpus: Path,
    target: dict[str, str],
    proof: dict[str, Any],
) -> None:
    del target
    proof_state = _observed_publication_proof_state(corpus, proof)
    quarantine_relative = _proof_quarantine_path(proof)
    quarantine_state = _observed_generated_state(corpus, quarantine_relative)
    staged_quarantine_relative = _proof_staged_quarantine_path(proof)
    staged_quarantine_state = _observed_generated_state(
        corpus, staged_quarantine_relative
    )
    if proof["prior_identity"] is None:
        if staged_quarantine_state is not None:
            raise ContextExportError(
                "publication proof cleanup state is ambiguous"
            )
        cleanup_state = proof_state if proof_state is not None else quarantine_state
        if cleanup_state is None:
            return
        if not _publication_proof_state_matches(proof, cleanup_state):
            raise ContextExportError(
                "publication proof no longer holds its staged inode"
            )
        if not _remove_owned_generated_file(
            corpus,
            corpus / proof["path"],
            proof["digest"],
            expected_identity=tuple(proof["identity"]),
            quarantine_path=corpus / quarantine_relative,
        ):
            raise ContextExportError("publication proof cleanup failed")
    else:
        proof_is_staged = bool(
            proof_state is not None
            and _publication_proof_state_matches(proof, proof_state)
        )
        staged_quarantine_is_staged = bool(
            staged_quarantine_state is not None
            and _publication_proof_state_matches(
                proof, staged_quarantine_state
            )
        )
        proof_holds_prior = bool(
            proof_state is not None
            and proof_state[0] == proof["prior_digest"]
            and _inode_identity(proof_state[1])
            == tuple(proof["prior_identity"])
        )
        quarantine_holds_prior = bool(
            quarantine_state is not None
            and quarantine_state[0] == proof["prior_digest"]
            and _inode_identity(quarantine_state[1])
            == tuple(proof["prior_identity"])
        )
        if proof_is_staged and staged_quarantine_state is None:
            if not _remove_owned_generated_file(
                corpus,
                corpus / proof["path"],
                proof["digest"],
                expected_identity=tuple(proof["identity"]),
                quarantine_path=corpus / staged_quarantine_relative,
            ):
                raise ContextExportError("publication proof cleanup failed")
        elif proof_state is None and staged_quarantine_is_staged:
            if not _remove_owned_generated_file(
                corpus,
                corpus / proof["path"],
                proof["digest"],
                expected_identity=tuple(proof["identity"]),
                quarantine_path=corpus / staged_quarantine_relative,
            ):
                raise ContextExportError("publication proof cleanup failed")
        elif not (
            staged_quarantine_state is None
            and (proof_state is None or proof_holds_prior)
        ):
            raise ContextExportError("publication proof cleanup state is ambiguous")

        proof_state = _observed_publication_proof_state(corpus, proof)
        quarantine_state = _observed_generated_state(corpus, quarantine_relative)
        staged_quarantine_state = _observed_generated_state(
            corpus, staged_quarantine_relative
        )
        proof_holds_prior = bool(
            proof_state is not None
            and proof_state[0] == proof["prior_digest"]
            and _inode_identity(proof_state[1])
            == tuple(proof["prior_identity"])
        )
        quarantine_holds_prior = bool(
            quarantine_state is not None
            and quarantine_state[0] == proof["prior_digest"]
            and _inode_identity(quarantine_state[1])
            == tuple(proof["prior_identity"])
        )
        if staged_quarantine_state is not None:
            raise ContextExportError("publication proof cleanup state is ambiguous")
        if quarantine_holds_prior and proof_state is None:
            if not _remove_owned_generated_file(
                corpus,
                corpus / quarantine_relative,
                proof["prior_digest"],
                expected_identity=tuple(proof["prior_identity"]),
                quarantine_path=corpus / proof["path"],
            ):
                raise ContextExportError("publication prior cleanup failed")
        elif proof_holds_prior and quarantine_state is None:
            if not _remove_owned_generated_file(
                corpus,
                corpus / quarantine_relative,
                proof["prior_digest"],
                expected_identity=tuple(proof["prior_identity"]),
                quarantine_path=corpus / proof["path"],
            ):
                raise ContextExportError("publication prior cleanup failed")
        elif not (proof_state is None and quarantine_state is None):
            raise ContextExportError("publication prior cleanup state is ambiguous")
    if (
        _observed_generated_state(corpus, proof["path"]) is not None
        or _observed_generated_state(corpus, quarantine_relative) is not None
        or _observed_generated_state(corpus, staged_quarantine_relative)
        is not None
    ):
        raise ContextExportError("publication proof could not be removed")


def _publish_strict_manifest(
    corpus: Path,
    value: dict[str, Any],
    *,
    expected_digest: str | None,
    expected_identity: tuple[int, int] | None,
    secrets: tuple[str, ...],
) -> tuple[dict[str, Any], str, tuple[int, int]]:
    _parse_strict_manifest_value(corpus, value, secrets=secrets)
    if (expected_digest is None) != (expected_identity is None):
        raise ContextExportError("context manifest CAS state is incomplete")
    try:
        installed_identity = _atomic_write_generated_json(
            corpus,
            corpus / "context-manifest.json",
            value,
            authorized_existing=expected_digest is not None,
            expected_existing_digest=expected_digest,
            expected_existing_identity=expected_identity,
            allow_identical_unowned=False,
        )
    except OSError as exc:
        raise ContextExportError(
            "context manifest changed before conditional publication"
        ) from exc
    return value, _generated_json_digest(value), installed_identity


def _transition_final_ownership(
    ownership: dict[str, str], transition: dict[str, Any]
) -> dict[str, str]:
    result = dict(ownership)
    for entry in transition["removals"]:
        result.pop(entry["path"], None)
    target = transition["target"]
    if target is not None:
        result[target["path"]] = target["digest"]
    return result


def _recover_pending_transition(
    corpus: Path,
    manifest: dict[str, Any],
    manifest_digest: str,
    manifest_identity: tuple[int, int],
    *,
    secrets: tuple[str, ...],
) -> tuple[dict[str, Any], str, tuple[int, int]]:
    transition = manifest.get("pending_transition")
    if transition is None:
        return manifest, manifest_digest, manifest_identity
    ownership = _ownership_map(manifest.get("ownership"))
    if ownership is None or not _transition_is_well_formed(transition, ownership):
        raise ContextExportError("pending generated transition is malformed")
    prior = {entry["path"]: entry for entry in transition["prior"]}
    target = transition["target"]
    proof = transition["proof"]
    removal_entries = transition["removals"]

    def state_matches(
        state: tuple[str, tuple[int, ...]] | None, entry: dict[str, Any]
    ) -> bool:
        return bool(
            state is not None
            and state[0] == entry["digest"]
            and _inode_identity(state[1]) == tuple(entry["identity"])
        )

    target_state = (
        _observed_generated_state(corpus, target["path"])
        if target is not None
        else None
    )
    proof_state = (
        _observed_publication_proof_state(corpus, proof)
        if proof is not None
        else None
    )
    proof_quarantine_relative = (
        _proof_quarantine_path(proof) if proof is not None else None
    )
    proof_quarantine_state = (
        _observed_generated_state(corpus, proof_quarantine_relative)
        if proof_quarantine_relative is not None
        else None
    )
    proof_staged_quarantine_relative = (
        _proof_staged_quarantine_path(proof) if proof is not None else None
    )
    proof_staged_quarantine_state = (
        _observed_generated_state(corpus, proof_staged_quarantine_relative)
        if proof_staged_quarantine_relative is not None
        else None
    )
    removal_states = [
        (
            _observed_generated_state(corpus, entry["path"]),
            _observed_generated_state(
                corpus, _removal_quarantine_path(transition, index)
            ),
        )
        for index, entry in enumerate(removal_entries)
    ]
    removal_actions: list[str] = []
    for entry, (path_state, quarantine_state) in zip(
        removal_entries, removal_states, strict=True
    ):
        path_is_prior = state_matches(path_state, entry)
        quarantine_is_prior = state_matches(quarantine_state, entry)
        if path_is_prior and quarantine_state is None:
            removal_actions.append("remove")
        elif path_state is None and quarantine_is_prior:
            removal_actions.append("clean_quarantine")
        elif path_state is None and quarantine_state is None:
            removal_actions.append("complete")
        else:
            raise ContextExportError(
                "pending removal state is ambiguous and was left unchanged"
            )

    target_action = "complete"
    if target is not None:
        assert proof is not None
        prior_target = prior.get(target["path"])
        target_is_prior = (
            target_state is None
            if prior_target is None
            else state_matches(target_state, prior_target)
        )
        if proof["identity"] is None:
            if (
                proof_state is None
                and proof_quarantine_state is None
                and proof_staged_quarantine_state is None
                and target_is_prior
                and all(action == "remove" for action in removal_actions)
            ):
                rolled_back = deepcopy(manifest)
                rolled_back["pending_transition"] = None
                return _publish_strict_manifest(
                    corpus,
                    rolled_back,
                    expected_digest=manifest_digest,
                    expected_identity=manifest_identity,
                    secrets=secrets,
                )
            raise ContextExportError(
                "pending staging state is ambiguous before inode binding"
            )

        if (
            proof_state is None
            and proof_quarantine_state is None
            and proof_staged_quarantine_state is None
            and target_is_prior
            and all(action == "remove" for action in removal_actions)
        ):
            rolled_back = deepcopy(manifest)
            rolled_back["pending_transition"] = None
            return _publish_strict_manifest(
                corpus,
                rolled_back,
                expected_digest=manifest_digest,
                expected_identity=manifest_identity,
                secrets=secrets,
            )

        proof_is_staged = bool(
            proof_state is not None
            and _publication_proof_state_matches(proof, proof_state)
        )
        target_is_staged = bool(
            target_state is not None
            and target_state[0] == target["digest"]
            and _inode_identity(target_state[1]) == tuple(proof["identity"])
        )
        proof_holds_prior = bool(
            proof_state is not None
            and proof["prior_identity"] is not None
            and proof_state[0] == proof["prior_digest"]
            and _inode_identity(proof_state[1])
            == tuple(proof["prior_identity"])
        )
        proof_quarantine_holds_prior = bool(
            proof_quarantine_state is not None
            and proof["prior_identity"] is not None
            and proof_quarantine_state[0] == proof["prior_digest"]
            and _inode_identity(proof_quarantine_state[1])
            == tuple(proof["prior_identity"])
        )
        proof_quarantine_is_staged = bool(
            proof_quarantine_state is not None
            and _publication_proof_state_matches(
                proof, proof_quarantine_state
            )
        )
        proof_staged_quarantine_is_staged = bool(
            proof_staged_quarantine_state is not None
            and _publication_proof_state_matches(
                proof, proof_staged_quarantine_state
            )
        )
        target_is_quarantined_prior = bool(
            prior_target is not None
            and target_state is None
            and proof_quarantine_holds_prior
        )
        if (
            proof_is_staged
            and target_is_prior
            and proof_quarantine_state is None
            and proof_staged_quarantine_state is None
        ):
            target_action = "publish"
        elif (
            proof_is_staged
            and target_is_quarantined_prior
            and proof_staged_quarantine_state is None
        ):
            target_action = "publish"
        elif (
            target_is_staged
            and (
                (
                    proof["prior_identity"] is None
                    and (
                        (
                            proof_is_staged
                            and proof_quarantine_state is None
                            and proof_staged_quarantine_state is None
                        )
                        or (
                            proof_state is None
                            and proof_quarantine_is_staged
                            and proof_staged_quarantine_state is None
                        )
                    )
                )
                or (
                    proof["prior_identity"] is not None
                    and (
                        (
                            proof_is_staged
                            and proof_quarantine_holds_prior
                            and proof_staged_quarantine_state is None
                        )
                        or (
                            proof_state is None
                            and proof_quarantine_holds_prior
                            and proof_staged_quarantine_is_staged
                        )
                        or (
                            proof_state is None
                            and proof_quarantine_holds_prior
                            and proof_staged_quarantine_state is None
                        )
                        or (
                            proof_holds_prior
                            and proof_quarantine_state is None
                            and proof_staged_quarantine_state is None
                        )
                    )
                )
            )
        ):
            target_action = "clean_proof"
        elif not (
            target_is_staged
            and proof_state is None
            and proof_quarantine_state is None
            and proof_staged_quarantine_state is None
        ):
            raise ContextExportError(
                "pending target and staging paths are intrinsically ambiguous"
            )
        if target_action != "complete" and any(
            action != "remove" for action in removal_actions
        ):
            raise ContextExportError(
                "pending target and removal phases are out of order"
            )

    if target is not None:
        assert proof is not None
        if target_action == "publish":
            try:
                _publish_generated_from_proof(corpus, target, proof)
            except OSError as exc:
                raise ContextExportError(
                    "pending target publication could not be completed"
                ) from exc
        elif target_action == "clean_proof":
            _cleanup_publication_proof(corpus, target, proof)
        if (
            not _proof_and_target_share_publication(corpus, target, proof)
            or _observed_generated_state(
                corpus, _proof_quarantine_path(proof)
            )
            is not None
            or _observed_generated_state(
                corpus, _proof_staged_quarantine_path(proof)
            )
            is not None
        ):
            raise ContextExportError(
                "pending target publication lacks manifest-bound inode evidence"
            )

    for index, (entry, action) in enumerate(
        zip(removal_entries, removal_actions, strict=True)
    ):
        quarantine_relative = _removal_quarantine_path(transition, index)
        if action in {"remove", "clean_quarantine"}:
            removed = _remove_owned_generated_file(
                corpus,
                corpus / entry["path"],
                entry["digest"],
                expected_identity=tuple(entry["identity"]),
                quarantine_path=corpus / quarantine_relative,
            )
        else:
            removed = True
        if not removed:
            raise ContextExportError("pending owned removal could not be completed")
        if (
            _observed_generated_state(corpus, entry["path"]) is not None
            or _observed_generated_state(corpus, quarantine_relative) is not None
        ):
            raise ContextExportError("pending removal did not reach a clean state")

    completed = deepcopy(manifest)
    completed["ownership"] = _ownership_entries(
        _transition_final_ownership(ownership, transition)
    )
    completed["pending_transition"] = None
    return _publish_strict_manifest(
        corpus,
        completed,
        expected_digest=manifest_digest,
        expected_identity=manifest_identity,
        secrets=secrets,
    )


def _apply_generated_transition(
    corpus: Path,
    manifest: dict[str, Any],
    manifest_digest: str,
    manifest_identity: tuple[int, int],
    *,
    target_path: str | None,
    target_value: object | None,
    removal_paths: Iterable[str],
    secrets: tuple[str, ...],
) -> tuple[dict[str, Any], str, tuple[int, int], bool]:
    ownership = _ownership_map(manifest.get("ownership"))
    if ownership is None or manifest.get("pending_transition") is not None:
        raise ContextExportError("generated ownership state is not transition-ready")
    removal_values = sorted(set(removal_paths))
    if any(path not in ownership for path in removal_values):
        raise ContextExportError("generated removal is not exporter-owned")
    target: dict[str, str] | None = None
    if target_path is not None:
        if target_value is None or not _valid_owned_relative_path(target_path):
            raise ContextExportError("generated transition target is invalid")
        target = {
            "path": target_path,
            "digest": _generated_json_digest(target_value),
        }
        if target_path in removal_values:
            raise ContextExportError("generated transition cannot remove its target")

    involved = set(removal_values)
    if target is not None:
        involved.add(target["path"])
    observed_states: dict[str, tuple[str, tuple[int, ...]]] = {}
    for path in sorted(involved):
        observed = _observed_generated_state(corpus, path)
        expected = ownership.get(path)
        if expected is None:
            if observed is not None:
                raise ContextExportError(
                    "refusing to preauthorize an unowned generated path"
                )
        elif observed is None or observed[0] != expected:
            raise ContextExportError(
                "owned generated path changed before transition authorization"
            )
        else:
            observed_states[path] = observed

    transition = _transition_intent(
        ownership,
        observed_states,
        target=target,
        removal_paths=removal_values,
    )
    pending = deepcopy(manifest)
    pending["pending_transition"] = transition
    pending, pending_digest, pending_identity = _publish_strict_manifest(
        corpus,
        pending,
        expected_digest=manifest_digest,
        expected_identity=manifest_identity,
        secrets=secrets,
    )
    proof = transition["proof"]
    try:
        if target is not None:
            assert proof is not None
            staged_proof = _atomic_write_publication_proof(
                corpus,
                corpus / proof["path"],
                target_value,
            )
            try:
                pending = deepcopy(pending)
                pending["pending_transition"]["proof"]["identity"] = list(
                    staged_proof.identity
                )
                transition = pending["pending_transition"]
                proof = transition["proof"]
                pending, pending_digest, pending_identity = _publish_strict_manifest(
                    corpus,
                    pending,
                    expected_digest=pending_digest,
                    expected_identity=pending_identity,
                    secrets=secrets,
                )
                staged_proof.publish()
                _publish_generated_from_proof(corpus, target, proof)
            finally:
                staged_proof.close()
        for index, entry in enumerate(transition["removals"]):
            if not _remove_owned_generated_file(
                corpus,
                corpus / entry["path"],
                entry["digest"],
                expected_identity=tuple(entry["identity"]),
                quarantine_path=corpus / _removal_quarantine_path(transition, index),
            ):
                raise OSError("owned generated removal was not completed")
    except Exception as exc:
        if target is not None and proof is not None and proof["identity"] is None:
            proof_state = _observed_publication_proof_state(corpus, proof)
            target_state = _observed_generated_state(corpus, target["path"])
            prior_target = next(
                (
                    entry
                    for entry in transition["prior"]
                    if entry["path"] == target["path"]
                ),
                None,
            )
            target_unchanged = (
                target_state is None
                if prior_target is None
                else bool(
                    target_state is not None
                    and target_state[0] == prior_target["digest"]
                    and _inode_identity(target_state[1])
                    == tuple(prior_target["identity"])
                )
            )
            if proof_state is None and target_unchanged:
                rolled_back = deepcopy(pending)
                rolled_back["pending_transition"] = None
                recovered, recovered_digest, recovered_identity = (
                    _publish_strict_manifest(
                        corpus,
                        rolled_back,
                        expected_digest=pending_digest,
                        expected_identity=pending_identity,
                        secrets=secrets,
                    )
                )
                return recovered, recovered_digest, recovered_identity, False
            raise ContextExportError(
                "failed publication left ambiguous unbound staging state"
            ) from exc
        if target is not None and proof is not None:
            proof_state = _observed_publication_proof_state(corpus, proof)
            target_state = _observed_generated_state(corpus, target["path"])
            prior_target = next(
                (
                    entry
                    for entry in transition["prior"]
                    if entry["path"] == target["path"]
                ),
                None,
            )
            target_unchanged = (
                target_state is None
                if prior_target is None
                else bool(
                    target_state is not None
                    and target_state[0] == prior_target["digest"]
                    and _inode_identity(target_state[1])
                    == tuple(prior_target["identity"])
                )
            )
            removals_unchanged = all(
                (
                    (state := _observed_generated_state(corpus, entry["path"]))
                    is not None
                    and state[0] == entry["digest"]
                    and _inode_identity(state[1]) == tuple(entry["identity"])
                    and _observed_generated_state(
                        corpus, _removal_quarantine_path(transition, index)
                    )
                    is None
                )
                for index, entry in enumerate(transition["removals"])
            )
            if (
                proof_state is not None
                and _publication_proof_state_matches(proof, proof_state)
                and target_unchanged
                and removals_unchanged
                and _remove_owned_generated_file(
                    corpus,
                    corpus / proof["path"],
                    proof["digest"],
                    expected_identity=tuple(proof["identity"]),
                    quarantine_path=corpus / _proof_quarantine_path(proof),
                )
            ):
                rolled_back = deepcopy(pending)
                rolled_back["pending_transition"] = None
                recovered, recovered_digest, recovered_identity = (
                    _publish_strict_manifest(
                        corpus,
                        rolled_back,
                        expected_digest=pending_digest,
                        expected_identity=pending_identity,
                        secrets=secrets,
                    )
                )
                return recovered, recovered_digest, recovered_identity, False
        recovered, recovered_digest, recovered_identity = _recover_pending_transition(
            corpus,
            pending,
            pending_digest,
            pending_identity,
            secrets=secrets,
        )
        # A live exception remains a failed publication even if cleanup can
        # safely finish the ownership transition for a later retry.
        return recovered, recovered_digest, recovered_identity, False
    recovered, recovered_digest, recovered_identity = _recover_pending_transition(
        corpus,
        pending,
        pending_digest,
        pending_identity,
        secrets=secrets,
    )
    return recovered, recovered_digest, recovered_identity, True


def _validated_projects(projects: Iterable[str]) -> tuple[str, ...]:
    values = tuple(projects)
    if values != ALLOWED_PROJECTS:
        raise ContextExportError(
            "projects must be the canonical ordered pair hgcc,hgcc-plugin"
        )
    return values


def _safe_base_url(base_url: str) -> str:
    try:
        return normalize_https_base_url(base_url)
    except ValueError as exc:
        raise ContextExportError(
            "base URL must be a valid HTTPS URL without authentication data"
        ) from exc


@contextmanager
def _exclusive_corpus_lock(corpus: Path) -> Iterable[Path]:
    if not hasattr(os, "O_NOFOLLOW"):
        raise ContextExportError("locked corpus fd anchoring is unavailable")
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    if hasattr(os, "O_CLOEXEC"):
        flags |= os.O_CLOEXEC
    try:
        directory_fd = os.open(corpus, flags)
    except OSError as exc:
        raise ContextExportError("context corpus directory is unsafe or missing") from exc
    try:
        try:
            fcntl.flock(directory_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise ContextExportError(
                "another Gerrit context export is already in progress"
            ) from exc
        anchor = Path(f"/proc/self/fd/{directory_fd}")
        try:
            anchor_fd = _open_corpus_directory(anchor, flags)
        except OSError as exc:
            raise ContextExportError(
                "locked corpus fd anchoring is unavailable"
            ) from exc
        else:
            os.close(anchor_fd)
        yield anchor
    finally:
        try:
            fcntl.flock(directory_fd, fcntl.LOCK_UN)
        finally:
            os.close(directory_fd)


def _corpus_path_matches_anchor(corpus: Path, anchor: Path) -> bool:
    """Check that a locked corpus pathname still names the anchored inode."""
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    if hasattr(os, "O_CLOEXEC"):
        flags |= os.O_CLOEXEC
    corpus_fd: int | None = None
    anchor_fd: int | None = None
    try:
        corpus_fd = os.open(corpus, flags)
        anchor_fd = _open_corpus_directory(anchor, flags)
        return _inode_identity(os.fstat(corpus_fd)) == _inode_identity(
            os.fstat(anchor_fd)
        )
    except OSError:
        return False
    finally:
        if anchor_fd is not None:
            os.close(anchor_fd)
        if corpus_fd is not None:
            os.close(corpus_fd)


def export_contexts(
    client: Any,
    corpus: Path,
    *,
    projects: Iterable[str] = ALLOWED_PROJECTS,
    workers: int = MAX_WORKERS,
    context: int = MAX_DIFF_CONTEXT,
    resume: bool = True,
    now: Callable[[], str] = utc_now,
    base_url: str = DEFAULT_BASE_URL,
    secrets: Iterable[str] = (),
) -> dict[str, Any]:
    """Fetch and publish one complete export while holding the corpus lock."""
    if (
        isinstance(workers, bool)
        or not isinstance(workers, int)
        or not 1 <= workers <= MAX_WORKERS
    ):
        raise ValueError(f"workers must be between 1 and {MAX_WORKERS}")
    _validate_context_bound(context)
    selected_projects = _validated_projects(projects)
    persisted_base_url = _safe_base_url(base_url)
    with _exclusive_corpus_lock(corpus) as locked_corpus:
        return _export_contexts_locked(
            client,
            locked_corpus,
            projects=selected_projects,
            workers=workers,
            context=context,
            resume=resume,
            now=now,
            base_url=persisted_base_url,
            secrets=secrets,
        )


def _export_contexts_locked(
    client: Any,
    corpus: Path,
    *,
    projects: Iterable[str] = ALLOWED_PROJECTS,
    workers: int = MAX_WORKERS,
    context: int = MAX_DIFF_CONTEXT,
    resume: bool = True,
    now: Callable[[], str] = utc_now,
    base_url: str = DEFAULT_BASE_URL,
    secrets: Iterable[str] = (),
) -> dict[str, Any]:
    """Fetch, atomically persist, and manifest every selected context request."""
    if (
        isinstance(workers, bool)
        or not isinstance(workers, int)
        or not 1 <= workers <= MAX_WORKERS
    ):
        raise ValueError(f"workers must be between 1 and {MAX_WORKERS}")
    bounded_context = _validate_context_bound(context)
    selected_projects = _validated_projects(projects)
    persisted_base_url = _safe_base_url(base_url)
    supplied_secrets = [
        secret for secret in secrets if isinstance(secret, str) and secret
    ]
    secret_provider = getattr(client, "authentication_secrets", None)
    if callable(secret_provider):
        try:
            client_secrets = secret_provider()
        except Exception as exc:
            raise ContextExportError(
                "Gerrit client authentication metadata is unavailable"
            ) from exc
        if not isinstance(client_secrets, tuple) or not all(
            isinstance(secret, str) for secret in client_secrets
        ):
            raise ContextExportError(
                "Gerrit client authentication metadata is malformed"
            )
        supplied_secrets.extend(secret for secret in client_secrets if secret)
    live_secrets = tuple(dict.fromkeys(supplied_secrets))
    _recover_manifest_publication(corpus, secrets=live_secrets)
    previous_manifest_state = _read_strict_manifest(
        corpus, secrets=live_secrets
    )
    previous_manifest = (
        previous_manifest_state[0] if previous_manifest_state is not None else None
    )
    previous_manifest_had_pending_transition = bool(
        previous_manifest is not None
        and previous_manifest.get("pending_transition") is not None
    )
    previous_manifest_digest = (
        previous_manifest_state[1] if previous_manifest_state is not None else None
    )
    previous_manifest_identity = (
        previous_manifest_state[2] if previous_manifest_state is not None else None
    )
    _reject_orphan_temporary_state(
        corpus,
        allowed_transaction_paths=_allowed_transaction_paths(previous_manifest),
    )
    context_source = _load_context_source(corpus)
    requests, source_snapshot = context_source
    raw_bundles = context_source.raw_bundles
    requests = [
        request for request in requests if request.project in selected_projects
    ]
    if (
        previous_manifest is not None
        and previous_manifest_digest is not None
        and previous_manifest_identity is not None
    ):
        (
            previous_manifest,
            previous_manifest_digest,
            previous_manifest_identity,
        ) = _recover_pending_transition(
            corpus,
            previous_manifest,
            previous_manifest_digest,
            previous_manifest_identity,
            secrets=live_secrets,
        )
        _reject_orphan_temporary_state(
            corpus,
            allowed_transaction_paths=_allowed_transaction_paths(previous_manifest),
        )
    (
        previous_owned_files,
        _previous_manifest_locators,
    ) = _previous_manifest_owned_files(
        corpus, secrets=live_secrets, manifest=previous_manifest
    )
    credential_tainted_owned_paths = {
        relative_path
        for relative_path in previous_owned_files
        if (
            (data := _read_generated_regular_file(
                corpus, corpus / relative_path
            ))
            is not None
            and _generated_bytes_contain_exact_secret(data, live_secrets)
        )
    }
    if (
        resume
        and not credential_tainted_owned_paths
        and not previous_manifest_had_pending_transition
        and previous_manifest is not None
        and previous_manifest.get("projects") == list(selected_projects)
        and _strict_json_equal(
            previous_manifest.get("source_snapshot"), source_snapshot
        )
        and previous_manifest.get("base_url") == persisted_base_url
        and _strict_json_equal(
            previous_manifest.get("diff_context"), bounded_context
        )
    ):
        validation = _validate_context_export_locked(
            corpus, secrets=live_secrets
        )
        if (
            validation["valid"]
            and validation["request_count"] == len(requests)
            and validation["artifact_count"]
            + validation["permanent_count"]
            == len(requests)
        ):
            return previous_manifest
    can_resume = bool(
        resume
        and previous_manifest is not None
        and _strict_json_equal(
            previous_manifest.get("source_snapshot"), source_snapshot
        )
        and previous_manifest.get("base_url") == persisted_base_url
        and _strict_json_equal(
            previous_manifest.get("diff_context"), bounded_context
        )
    )
    started_at = now()
    bootstrap_failures = [
        _safe_failure(
            corpus,
            request,
            ContextExportError("context export transaction is pending"),
            context=bounded_context,
            stage="source",
        )
        for request in requests
    ]
    working_manifest: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "base_url": persisted_base_url,
        "projects": list(selected_projects),
        "diff_context": bounded_context,
        "started_at": started_at,
        "completed_at": started_at,
        "expected_requests": len(requests),
        "completed_requests": 0,
        "resumed_requests": 0,
        "permanent_requests": 0,
        "failed_requests": bootstrap_failures,
        "permanent_failures": [],
        "requests": [
            _request_descriptor(corpus, request, "failed") for request in requests
        ],
        "source_snapshot": source_snapshot,
        "ownership": _ownership_entries(previous_owned_files),
        "pending_transition": None,
    }
    (
        working_manifest,
        working_manifest_digest,
        working_manifest_identity,
    ) = _publish_strict_manifest(
        corpus,
        working_manifest,
        expected_digest=previous_manifest_digest,
        expected_identity=previous_manifest_identity,
        secrets=live_secrets,
    )

    def apply_transition(
        *,
        target_path: str | None,
        target_value: object | None,
        removal_paths: Iterable[str],
    ) -> None:
        nonlocal working_manifest, working_manifest_digest
        nonlocal working_manifest_identity, previous_owned_files
        updated, updated_digest, updated_identity, succeeded = (
            _apply_generated_transition(
                corpus,
                working_manifest,
                working_manifest_digest,
                working_manifest_identity,
                target_path=target_path,
                target_value=target_value,
                removal_paths=removal_paths,
                secrets=live_secrets,
            )
        )
        working_manifest = updated
        working_manifest_digest = updated_digest
        working_manifest_identity = updated_identity
        previous_owned_files = _ownership_map(updated["ownership"]) or {}
        if not succeeded:
            raise OSError("generated transition mutation failed")

    for relative_path in sorted(
        credential_tainted_owned_paths & set(previous_owned_files)
    ):
        data = _read_generated_regular_file(corpus, corpus / relative_path)
        if data is None or not _generated_bytes_contain_exact_secret(
            data, live_secrets
        ):
            continue
        try:
            apply_transition(
                target_path=None,
                target_value=None,
                removal_paths=[relative_path],
            )
        except Exception as exc:
            raise ContextExportError(
                "owned credential-bearing context could not be removed"
            ) from exc

    change_contexts: dict[
        tuple[str, int, int, str, int | None], dict[str, Any]
    ] = {}
    resumed: set[tuple[str, int, int, str, int | None]] = set()
    resumed_permanent: set[tuple[str, int, int, str, int | None]] = set()
    success_digests: dict[tuple[str, int, int, str, int | None], str] = {}
    permanent_digests: dict[tuple[str, int, int, str, int | None], str] = {}
    pending: list[ContextRequest] = []
    failures: list[dict[str, Any]] = []
    permanent: dict[
        tuple[str, int, int, str, int | None], dict[str, Any]
    ] = {}
    for request in requests:
        try:
            change_context = _load_change_context(
                corpus,
                request,
                source_data=_retained_raw_bundle(raw_bundles, request),
            )
        except Exception as exc:
            failures.append(
                _safe_failure(
                    corpus,
                    request,
                    exc,
                    context=bounded_context,
                    stage="source",
                )
            )
            continue
        change_contexts[request.key] = change_context
        path = artifact_path(corpus, request)
        evidence_path = failure_artifact_path(corpus, request)
        if can_resume:
            evidence_relative_path = _failure_artifact_relative_path(
                corpus, request
            )
            evidence = None
            if evidence_relative_path in previous_owned_files:
                evidence = _load_current_permanent_evidence(
                    corpus,
                    evidence_path,
                    request,
                    context=bounded_context,
                    origin=persisted_base_url,
                    raw_context=change_context,
                    secrets=live_secrets,
                )
            artifact_relative_path = _artifact_relative_path(corpus, request)
            if (
                evidence is not None
                and evidence_relative_path not in credential_tainted_owned_paths
                and artifact_relative_path not in previous_owned_files
                and not _generated_entry_exists(corpus, path)
                and _observed_generated_digest(corpus, evidence_relative_path)
                == previous_owned_files[evidence_relative_path]
            ):
                resumed_permanent.add(request.key)
                permanent[request.key] = evidence
                permanent_digests[request.key] = previous_owned_files[
                    evidence_relative_path
                ]
                continue
            if (
                artifact_relative_path in previous_owned_files
                and artifact_relative_path not in credential_tainted_owned_paths
                and evidence_relative_path not in previous_owned_files
                and not _generated_entry_exists(corpus, evidence_path)
                and _observed_generated_digest(corpus, artifact_relative_path)
                == previous_owned_files[artifact_relative_path]
                and _artifact_is_current(
                    corpus,
                    path,
                    request,
                    context=bounded_context,
                    origin=persisted_base_url,
                    change_context=change_context,
                    secrets=live_secrets,
                )
            ):
                resumed.add(request.key)
                success_digests[request.key] = previous_owned_files[
                    artifact_relative_path
                ]
                continue
        pending.append(request)

    completed: set[tuple[str, int, int, str, int | None]] = set(resumed)
    endpoint_counts: Counter[str] = Counter(
        endpoint
        for request in pending
        for endpoint in _request_endpoints(request, context=bounded_context)
    )
    read_client = _DeduplicatingReadClient(client, endpoint_counts)

    def fetch(request: ContextRequest) -> dict[str, Any]:
        def load_commit_info() -> tuple[str, dict[str, Any]]:
            commit_endpoint = _revision_commit_endpoint(request)
            commit_value = _get_json(read_client, commit_endpoint)
            commit_error = _commit_info_error(commit_value)
            if commit_error:
                raise ContextExportError(commit_error, endpoint=commit_endpoint)
            if _payload_contains_authentication_material(
                "commit_message", commit_value, secrets=live_secrets
            ):
                raise ContextExportError(
                    "Gerrit CommitInfo contains authentication material",
                    endpoint=commit_endpoint,
                )
            return commit_endpoint, commit_value

        parent_sensitive = any(
            source.get("side", "REVISION") == "PARENT"
            for source in request.sources
        )
        change_context: dict[str, Any] | None = None
        if parent_sensitive:
            commit_endpoint, commit_info = load_commit_info()
            change_context = _build_change_context(
                change_contexts[request.key],
                commit_info,
                endpoint=commit_endpoint,
                request=request,
            )

        artifact = fetch_context_artifact(
            read_client,
            request,
            context=bounded_context,
            origin=persisted_base_url,
            secrets=live_secrets,
        )
        if change_context is None:
            commit_endpoint, commit_info = load_commit_info()
            change_context = _build_change_context(
                change_contexts[request.key],
                commit_info,
                endpoint=commit_endpoint,
                request=request,
            )
        artifact["change_context"] = change_context
        if _artifact_contains_authentication_material(
            artifact, secrets=live_secrets
        ):
            raise ContextExportError("context artifact contains authentication material")
        return artifact

    with ThreadPoolExecutor(max_workers=workers) as executor:
        pending_requests = iter(pending)
        futures: dict[Any, ContextRequest] = {}

        def submit_next() -> bool:
            try:
                request = next(pending_requests)
            except StopIteration:
                return False
            futures[executor.submit(fetch, request)] = request
            return True

        try:
            for _worker in range(workers):
                if not submit_next():
                    break
            while futures:
                future = next(as_completed(futures))
                request = futures.pop(future)
                try:
                    artifact = future.result()
                except Exception as exc:
                    if (
                        request.key in change_contexts
                        and _is_permanent_http_failure(
                            exc, request, context=bounded_context
                        )
                    ):
                        evidence = _permanent_evidence(
                            request,
                            exc,
                            change_contexts[request.key],
                            origin=persisted_base_url,
                        )
                        try:
                            if _metadata_contains_authentication_material(
                                evidence, secrets=live_secrets
                            ):
                                raise ContextExportError(
                                    "permanent evidence contains authentication material"
                                )
                            evidence_relative_path = (
                                _failure_artifact_relative_path(corpus, request)
                            )
                            artifact_relative_path = _artifact_relative_path(
                                corpus, request
                            )
                            if (
                                artifact_relative_path not in previous_owned_files
                                and _generated_entry_exists(
                                    corpus, corpus / artifact_relative_path
                                )
                            ):
                                raise OSError(
                                    "refusing to remove an unowned success artifact"
                                )
                            apply_transition(
                                target_path=evidence_relative_path,
                                target_value=evidence,
                                removal_paths=(
                                    [artifact_relative_path]
                                    if artifact_relative_path in previous_owned_files
                                    else []
                                ),
                            )
                        except Exception as write_exc:
                            failures.append(
                                _safe_failure(
                                    corpus,
                                    request,
                                    write_exc,
                                    context=bounded_context,
                                    stage="write",
                                )
                            )
                        else:
                            permanent[request.key] = evidence
                            permanent_digests[request.key] = previous_owned_files[
                                evidence_relative_path
                            ]
                    else:
                        failures.append(
                            _safe_failure(
                                corpus,
                                request,
                                exc,
                                context=bounded_context,
                                stage="fetch",
                            )
                        )
                else:
                    try:
                        relative_path = _artifact_relative_path(corpus, request)
                        evidence_relative_path = _failure_artifact_relative_path(
                            corpus, request
                        )
                        if (
                            evidence_relative_path not in previous_owned_files
                            and _generated_entry_exists(
                                corpus, corpus / evidence_relative_path
                            )
                        ):
                            raise OSError(
                                "refusing to remove unowned permanent evidence"
                            )
                        apply_transition(
                            target_path=relative_path,
                            target_value=artifact,
                            removal_paths=(
                                [evidence_relative_path]
                                if evidence_relative_path in previous_owned_files
                                else []
                            ),
                        )
                    except Exception as exc:
                        failures.append(
                            _safe_failure(
                                corpus,
                                request,
                                exc,
                                context=bounded_context,
                                stage="write",
                            )
                        )
                    else:
                        completed.add(request.key)
                        success_digests[request.key] = previous_owned_files[
                            relative_path
                        ]
                submit_next()
        except (KeyboardInterrupt, SystemExit):
            for future in futures:
                future.cancel()
            raise

    current_locations = {
        relative_path
        for request in requests
        for relative_path in (
            _artifact_relative_path(corpus, request),
            _failure_artifact_relative_path(corpus, request),
        )
    }
    for relative_path in sorted(set(previous_owned_files) - current_locations):
        try:
            apply_transition(
                target_path=None,
                target_value=None,
                removal_paths=[relative_path],
            )
        except ContextExportError:
            current_manifest_state = _read_strict_manifest(
                corpus, secrets=live_secrets
            )
            if (
                current_manifest_state is not None
                and current_manifest_state[0].get("pending_transition") is not None
            ):
                raise

    failed_keys = {
        (
            failure["project"],
            failure["change_number"],
            failure["patch_set"],
            failure["file"],
            failure.get("comparison_parent"),
        )
        for failure in failures
    }
    permanent_keys = set(permanent)
    descriptors = []
    for request in requests:
        if request.key in failed_keys:
            status = "failed"
        elif request.key in resumed_permanent:
            status = "resumed_permanent"
        elif request.key in permanent_keys:
            status = "permanent"
        elif request.key in resumed:
            status = "resumed"
        else:
            status = "completed"
        artifact_digest: str | None = None
        failure_artifact_digest: str | None = None
        if status in SUCCESS_REQUEST_STATUSES:
            artifact_digest = success_digests.get(request.key)
            data = _read_generated_regular_file(
                corpus, artifact_path(corpus, request)
            )
            if (
                artifact_digest is None
                or data is None
                or hashlib.sha256(data).hexdigest() != artifact_digest
            ):
                raise ContextExportError(
                    "successful context artifact changed before manifest publication"
                )
        elif status in PERMANENT_REQUEST_STATUSES:
            failure_artifact_digest = permanent_digests.get(request.key)
            data = _read_generated_regular_file(
                corpus, failure_artifact_path(corpus, request)
            )
            if (
                failure_artifact_digest is None
                or data is None
                or hashlib.sha256(data).hexdigest()
                != failure_artifact_digest
            ):
                raise ContextExportError(
                    "permanent context evidence changed before manifest publication"
                )
        descriptors.append(
            _request_descriptor(
                corpus,
                request,
                status,
                artifact_digest=artifact_digest,
                failure_artifact_digest=failure_artifact_digest,
            )
        )

    failures.sort(
        key=lambda item: (
            str(item["project"]),
            int(item["change_number"]),
            int(item["patch_set"]),
            str(item["file"]),
            item.get("comparison_parent") is not None,
            int(item.get("comparison_parent") or 0),
            str(item["artifact_key"]),
        )
    )
    permanent_failures = [
        _permanent_manifest_entry(
            corpus,
            request,
            permanent[request.key],
            status=(
                "resumed_permanent"
                if request.key in resumed_permanent
                else "permanent"
            ),
        )
        for request in requests
        if request.key in permanent
    ]
    manifest: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "base_url": persisted_base_url,
        "projects": list(selected_projects),
        "diff_context": bounded_context,
        "started_at": started_at,
        "completed_at": now(),
        "expected_requests": len(requests),
        "completed_requests": len(completed),
        "resumed_requests": len(resumed) + len(resumed_permanent),
        "permanent_requests": len(permanent),
        "failed_requests": failures,
        "permanent_failures": permanent_failures,
        "requests": descriptors,
        "source_snapshot": source_snapshot,
        "ownership": _ownership_entries(previous_owned_files),
        "pending_transition": None,
    }
    if _metadata_contains_authentication_material(
        manifest, secrets=live_secrets
    ):
        raise ContextExportError("context manifest contains authentication material")
    _verify_descriptor_file_digests(corpus, descriptors)
    _verify_context_source_snapshot(corpus, requests, source_snapshot)
    manifest, _final_manifest_digest, _final_manifest_identity = (
        _publish_strict_manifest(
            corpus,
            manifest,
            expected_digest=working_manifest_digest,
            expected_identity=working_manifest_identity,
            secrets=live_secrets,
        )
    )
    _verify_descriptor_file_digests(corpus, descriptors)
    generated_checkpoint = _generated_context_checkpoint(corpus, manifest)
    _verify_context_source_snapshot(corpus, requests, source_snapshot)
    if _generated_context_checkpoint(corpus, manifest) != generated_checkpoint:
        raise ContextExportError(
            "generated context changed during final source verification"
        )
    return manifest


def validation_error(code: str, message: str) -> dict[str, str]:
    return {"code": code, "message": message}


def _read_manifest(corpus: Path) -> tuple[dict[str, Any] | None, list[dict[str, str]]]:
    path = corpus / "context-manifest.json"
    data = _read_generated_regular_file(corpus, path)
    if data is None:
        if _generated_entry_exists(corpus, path):
            return None, [
                validation_error(
                    "malformed_manifest",
                    "context manifest is not a no-follow regular file",
                )
            ]
        return None, [validation_error("missing_manifest", "context manifest is missing")]
    try:
        value = strict_json_loads(data.decode("utf-8"))
    except (UnicodeError, ValueError):
        return None, [
            validation_error("malformed_manifest", "context manifest is not readable JSON")
        ]
    if not isinstance(value, dict):
        return None, [
            validation_error("malformed_manifest", "context manifest is not an object")
        ]
    try:
        _parse_strict_manifest_value(corpus, value)
    except _ManifestValidationError as exc:
        return value, [validation_error(exc.code, str(exc))]
    return value, []


def _descriptor_key(
    item: dict[str, Any],
) -> tuple[object, object, object, object, object]:
    return (
        item.get("project"),
        item.get("change_number"),
        item.get("patch_set"),
        item.get("file"),
        item.get("comparison_parent"),
    )


def _valid_descriptor_key(
    key: tuple[object, object, object, object, object]
) -> bool:
    project, change_number, patch_set, file_name, comparison_parent = key
    return bool(
        isinstance(project, str)
        and project in ALLOWED_PROJECTS
        and isinstance(change_number, int)
        and not isinstance(change_number, bool)
        and change_number > 0
        and isinstance(patch_set, int)
        and not isinstance(patch_set, bool)
        and patch_set > 0
        and isinstance(file_name, str)
        and file_name
        and (
            comparison_parent is None
            or (
                isinstance(comparison_parent, int)
                and not isinstance(comparison_parent, bool)
                and comparison_parent > 0
            )
        )
    )


def _validate_artifact(
    artifact: object,
    request: ContextRequest,
    *,
    context: int,
    origin: str,
    change_context: dict[str, Any],
    secrets: tuple[str, ...] = (),
) -> list[dict[str, str]]:
    errors: list[dict[str, str]] = []
    if not isinstance(artifact, dict):
        return [validation_error("malformed_artifact", "context artifact is not an object")]
    if set(artifact) != _success_artifact_fields(
        request, has_source_contexts="source_contexts" in artifact
    ):
        errors.append(
            validation_error(
                "malformed_artifact",
                "context artifact envelope fields are malformed",
            )
        )
    if _artifact_contains_authentication_material(artifact, secrets=secrets):
        errors.append(
            validation_error(
                "credential_material",
                "context artifact contains authentication material",
            )
        )

    identity = {
        "schema_version": SCHEMA_VERSION,
        "gerrit_origin": origin,
        "artifact_key": request.artifact_key,
        "project": request.project,
        "change_number": request.change_number,
        "patch_set": request.patch_set,
        "file": request.file,
        "kind": request.kind,
        "endpoint": request_endpoint(request, context=context),
    }
    if request.comparison_parent is not None:
        identity["comparison_parent"] = request.comparison_parent
    if any(
        not _strict_json_equal(artifact.get(field), value)
        for field, value in identity.items()
    ):
        errors.append(
            validation_error(
                "identity_mismatch",
                "context artifact identity does not match its expected request",
            )
        )

    sources = artifact.get("sources")
    stored_digest = artifact.get("source_digest")
    if (
        not isinstance(sources, list)
        or stored_digest != request.source_digest
        or sources != list(request.sources)
        or (
            isinstance(sources, list)
            and _request_digest(request.key, sources) != request.source_digest
        )
    ):
        errors.append(
            validation_error(
                "source_digest_mismatch",
                "context artifact no longer matches its substantive source roots",
            )
        )

    if not _change_context_matches(
        artifact.get("change_context"), change_context, request
    ):
        errors.append(
            validation_error(
                "change_context_mismatch",
                "context artifact no longer matches its raw change bundle",
            )
        )

    if request.kind in {"file_diff", "commit_message"}:
        if not _strict_json_equal(artifact.get("diff_context"), context):
            errors.append(
                validation_error(
                    "context_bound_mismatch",
                    "file diff artifact uses the wrong context bound",
                )
            )
    elif "diff_context" in artifact:
        errors.append(
            validation_error(
                "context_bound_mismatch",
                "non-diff artifact unexpectedly declares a diff context",
            )
        )

    payload = artifact.get("payload")
    if _contextual_payload_error(
        request,
        payload,
        artifact.get("source_contexts"),
        context=context,
    ):
        errors.append(
            validation_error(
                "malformed_payload",
                "context artifact contains a malformed Gerrit payload",
            )
        )
    return errors


def _validate_permanent_evidence(
    evidence: object,
    request: ContextRequest,
    *,
    context: int,
    origin: str,
    raw_context: dict[str, Any],
    secrets: tuple[str, ...] = (),
) -> list[dict[str, str]]:
    errors: list[dict[str, str]] = []
    if not isinstance(evidence, dict):
        return [
            validation_error(
                "malformed_permanent_evidence",
                "permanent context evidence is not an object",
            )
        ]
    if _metadata_contains_authentication_material(evidence, secrets=secrets):
        errors.append(
            validation_error(
                "credential_material",
                "permanent context evidence contains authentication material",
            )
        )
    if set(evidence) != PERMANENT_EVIDENCE_FIELDS:
        errors.append(
            validation_error(
                "malformed_permanent_evidence",
                "permanent context evidence fields are malformed",
            )
        )

    identity = {
        "schema_version": SCHEMA_VERSION,
        "gerrit_origin": origin,
        "artifact_key": request.artifact_key,
        "project": request.project,
        "change_number": request.change_number,
        "patch_set": request.patch_set,
        "file": request.file,
        "kind": request.kind,
        "comparison_parent": request.comparison_parent,
        "raw_revision_digest": raw_context["raw_revision_digest"],
        "source_root_ids": [source["root_id"] for source in request.sources],
    }
    if any(
        not _strict_json_equal(evidence.get(field), value)
        for field, value in identity.items()
    ):
        errors.append(
            validation_error(
                "permanent_evidence_mismatch",
                "permanent context evidence identity is not current",
            )
        )
    if evidence.get("source_digest") != request.source_digest:
        errors.append(
            validation_error(
                "source_digest_mismatch",
                "permanent context evidence no longer matches its source roots",
            )
        )
    if evidence.get("endpoint") not in _request_endpoints(
        request, context=context
    ):
        errors.append(
            validation_error(
                "permanent_evidence_mismatch",
                "permanent context evidence endpoint is not exact",
            )
        )
    http_status = evidence.get("http_status")
    attempts = evidence.get("attempts")
    if (
        not isinstance(http_status, int)
        or isinstance(http_status, bool)
        or http_status not in {404, 410}
        or not isinstance(attempts, int)
        or isinstance(attempts, bool)
        or attempts < 1
        or evidence.get("reason") != "permanent_unavailable"
    ):
        errors.append(
            validation_error(
                "permanent_evidence_mismatch",
                "permanent context evidence classification is invalid",
            )
        )
    return errors


def _load_current_permanent_evidence(
    corpus: Path,
    path: Path,
    request: ContextRequest,
    *,
    context: int,
    origin: str,
    raw_context: dict[str, Any],
    secrets: tuple[str, ...] = (),
) -> dict[str, Any] | None:
    loaded = _read_generated_json(corpus, path)
    if loaded is None:
        return None
    evidence, _digest = loaded
    if _validate_permanent_evidence(
        evidence,
        request,
        context=context,
        origin=origin,
        raw_context=raw_context,
        secrets=secrets,
    ):
        return None
    return evidence


def _validate_context_export_locked(
    corpus: Path, *, secrets: Iterable[str] = ()
) -> dict[str, Any]:
    """Validate entirely through a caller-held, verified corpus fd anchor."""
    errors: list[dict[str, str]] = []
    live_secrets = tuple(
        dict.fromkeys(secret for secret in secrets if isinstance(secret, str) and secret)
    )
    manifest, manifest_errors = _read_manifest(corpus)
    try:
        _reject_orphan_temporary_state(
            corpus,
            allowed_transaction_paths=_allowed_transaction_paths(manifest),
        )
    except ContextExportError:
        errors.append(
            validation_error(
                "unexpected_temporary",
                "context corpus contains orphan temporary or staging state",
            )
        )
    if manifest is None:
        return {
            "valid": False,
            "errors": [*errors, *manifest_errors],
            "request_count": 0,
            "artifact_count": 0,
            "permanent_count": 0,
        }
    errors.extend(manifest_errors)
    if _metadata_contains_authentication_material(
        manifest, secrets=live_secrets
    ):
        errors.append(
            validation_error(
                "credential_material",
                "context manifest contains authentication material",
            )
        )

    base_url = manifest.get("base_url")
    manifest_origin = DEFAULT_BASE_URL
    if not isinstance(base_url, str):
        errors.append(
            validation_error("invalid_manifest", "context manifest base URL is invalid")
        )
    else:
        try:
            parsed_base_url = urlsplit(base_url)
            has_url_auth = (
                parsed_base_url.username is not None
                or parsed_base_url.password is not None
            )
        except ValueError:
            has_url_auth = False
        if has_url_auth:
            errors.append(
                validation_error(
                    "credential_material",
                    "context manifest base URL contains authentication material",
                )
            )
        else:
            try:
                manifest_origin = _safe_base_url(base_url)
            except ContextExportError:
                errors.append(
                    validation_error(
                        "invalid_manifest", "context manifest base URL is invalid"
                    )
                )

    try:
        bounded_context = _validate_context_bound(manifest.get("diff_context"))
    except ValueError:
        bounded_context = MAX_DIFF_CONTEXT
        errors.append(
            validation_error(
                "invalid_manifest",
                "context manifest has an invalid diff context bound",
            )
        )

    if manifest.get("projects") != list(ALLOWED_PROJECTS):
        errors.append(
            validation_error(
                "invalid_manifest",
                "context manifest must cover both approved projects",
            )
        )

    current_source_snapshot: dict[str, Any] | None = None
    raw_bundles: dict[tuple[str, int], bytes] = {}
    try:
        context_source = _load_context_source(corpus)
        expected_requests, current_source_snapshot = context_source
        raw_bundles = context_source.raw_bundles
    except ContextExportError:
        expected_requests = []
        errors.append(
            validation_error(
                "invalid_sources",
                "derived substantive source records cannot be enumerated",
            )
        )
    if current_source_snapshot is not None and not _strict_json_equal(
        manifest.get("source_snapshot"), current_source_snapshot
    ):
        errors.append(
            validation_error(
                "source_snapshot_mismatch",
                "context manifest no longer matches the exact source snapshot",
            )
        )
    ownership = _ownership_map(manifest.get("ownership"))
    if ownership is None:
        ownership = {}
        errors.append(
            validation_error(
                "invalid_manifest", "context ownership ledger is malformed"
            )
        )
    if manifest.get("pending_transition") is not None:
        errors.append(
            validation_error(
                "pending_transition",
                "context manifest contains an unfinished generated transition",
            )
        )
    for relative_path, expected_digest in ownership.items():
        try:
            observed_digest = _observed_generated_digest(corpus, relative_path)
        except ContextExportError:
            observed_digest = None
        if observed_digest != expected_digest:
            errors.append(
                validation_error(
                    "ownership_digest_mismatch",
                    "owned context bytes differ from the ownership ledger",
                )
            )
    expected_by_key = {request.key: request for request in expected_requests}

    request_items = manifest.get("requests")
    if not isinstance(request_items, list):
        request_items = []
        errors.append(
            validation_error("invalid_manifest", "context manifest has no requests array")
        )

    manifest_keys: set[tuple[object, object, object, object, object]] = set()
    artifact_keys: set[object] = set()
    artifact_paths: set[object] = set()
    failure_paths: set[object] = set()
    usable_items: dict[
        tuple[str, int, int, str, int | None], dict[str, Any]
    ] = {}
    status_counts = {status: 0 for status in REQUEST_STATUSES}
    for item in request_items:
        if not isinstance(item, dict):
            errors.append(
                validation_error("invalid_request", "manifest request is not an object")
            )
            continue
        key = _descriptor_key(item)
        if not _valid_descriptor_key(key):
            errors.append(
                validation_error(
                    "invalid_request", "manifest request identity is malformed"
                )
            )
            continue
        artifact_key = item.get("artifact_key")
        relative_path = item.get("artifact")
        relative_failure_path = item.get("failure_artifact")
        if not all(
            isinstance(value, str)
            for value in (artifact_key, relative_path, relative_failure_path)
        ):
            errors.append(
                validation_error(
                    "invalid_request", "manifest request artifact locator is malformed"
                )
            )
            continue
        if artifact_key in artifact_keys:
            errors.append(
                validation_error(
                    "duplicate_artifact_key", "manifest repeats a context artifact key"
                )
            )
        artifact_keys.add(artifact_key)
        if relative_path in artifact_paths:
            errors.append(
                validation_error(
                    "duplicate_artifact_path", "manifest repeats a context artifact path"
                )
            )
        artifact_paths.add(relative_path)
        if relative_failure_path in failure_paths:
            errors.append(
                validation_error(
                    "duplicate_artifact_path",
                    "manifest repeats a permanent evidence path",
                )
            )
        failure_paths.add(relative_failure_path)
        if key in manifest_keys:
            errors.append(
                validation_error("duplicate_request", "manifest repeats a context request")
            )
        manifest_keys.add(key)

        request = expected_by_key.get(key)  # type: ignore[arg-type]
        if request is None:
            errors.append(
                validation_error(
                    "unexpected_request",
                    "manifest contains a request absent from current substantive roots",
                )
            )
            continue
        status = item.get("status")
        artifact_digest = item.get("artifact_digest")
        failure_artifact_digest = item.get("failure_artifact_digest")
        if not isinstance(status, str) or status not in REQUEST_STATUSES:
            errors.append(
                validation_error(
                    "invalid_request_status", "manifest request status is invalid"
                )
            )
        else:
            status_counts[status] += 1
            digests_valid = bool(
                (
                    status in SUCCESS_REQUEST_STATUSES
                    and isinstance(artifact_digest, str)
                    and _SHA256_RE.fullmatch(artifact_digest) is not None
                    and failure_artifact_digest is None
                )
                or (
                    status in PERMANENT_REQUEST_STATUSES
                    and artifact_digest is None
                    and isinstance(failure_artifact_digest, str)
                    and _SHA256_RE.fullmatch(failure_artifact_digest) is not None
                )
                or (
                    status == "failed"
                    and artifact_digest is None
                    and failure_artifact_digest is None
                )
            )
            if not digests_valid:
                errors.append(
                    validation_error(
                        "invalid_request",
                        "manifest request artifact digests are malformed",
                    )
                )
        expected_descriptor = _request_descriptor(
            corpus,
            request,
            status if isinstance(status, str) else "",
            artifact_digest=(
                artifact_digest if isinstance(artifact_digest, str) else None
            ),
            failure_artifact_digest=(
                failure_artifact_digest
                if isinstance(failure_artifact_digest, str)
                else None
            ),
        )
        if canonical_json_bytes(item) != canonical_json_bytes(expected_descriptor):
            code = (
                "source_digest_mismatch"
                if item.get("source_digest") != request.source_digest
                else "invalid_request"
            )
            errors.append(
                validation_error(code, "manifest request does not match current sources")
            )
        usable_items.setdefault(request.key, item)

    for request in expected_requests:
        if request.key not in manifest_keys:
            errors.append(
                validation_error(
                    "missing_request",
                    "a current substantive source has no manifest request",
                )
            )

    failures = manifest.get("failed_requests")
    if not isinstance(failures, list):
        failures = []
        errors.append(
            validation_error(
                "invalid_manifest", "context manifest has no failed_requests array"
            )
        )
    elif failures:
        errors.append(
            validation_error(
                "failed_requests", "context manifest records failed Gerrit requests"
            )
        )

    permanent_items = manifest.get("permanent_failures")
    if not isinstance(permanent_items, list):
        permanent_items = []
        errors.append(
            validation_error(
                "invalid_manifest", "context manifest has no permanent_failures array"
            )
        )
    permanent_by_key: dict[
        tuple[str, int, int, str, int | None], dict[str, Any]
    ] = {}
    for item in permanent_items:
        if not isinstance(item, dict):
            errors.append(
                validation_error(
                    "permanent_manifest_mismatch",
                    "permanent manifest entry is not an object",
                )
            )
            continue
        if _metadata_contains_authentication_material(
            item, secrets=live_secrets
        ):
            errors.append(
                validation_error(
                    "credential_material",
                    "permanent manifest entry contains authentication material",
                )
            )
        key = _descriptor_key(item)
        if not _valid_descriptor_key(key) or key not in expected_by_key:
            errors.append(
                validation_error(
                    "permanent_manifest_mismatch",
                    "permanent manifest entry identity is invalid",
                )
            )
            continue
        typed_key = key  # type: ignore[assignment]
        if typed_key in permanent_by_key:
            errors.append(
                validation_error(
                    "permanent_manifest_mismatch",
                    "permanent manifest repeats a request",
                )
            )
            continue
        permanent_by_key[typed_key] = item

    expected_paths: set[Path] = set()
    seen_artifact_keys: set[object] = set()
    artifact_count = 0
    permanent_count = 0
    for request in expected_requests:
        item = usable_items.get(request.key)
        if item is None:
            continue
        status = item.get("status")
        artifact = artifact_path(corpus, request)
        failure_artifact = failure_artifact_path(corpus, request)
        try:
            change_context = _load_change_context(
                corpus,
                request,
                source_data=_retained_raw_bundle(raw_bundles, request),
            )
        except ContextExportError:
            errors.append(
                validation_error(
                    "invalid_source_bundle",
                    "raw change bundle cannot validate current context evidence",
                )
            )
            continue

        if status in SUCCESS_REQUEST_STATUSES:
            expected_paths.add(artifact)
            artifact_relative = _artifact_relative_path(corpus, request)
            if ownership.get(artifact_relative) != item.get("artifact_digest"):
                errors.append(
                    validation_error(
                        "ownership_mismatch",
                        "successful context is absent from the ownership ledger",
                    )
                )
            if failure_artifact.exists():
                errors.append(
                    validation_error(
                        "stale_permanent_evidence",
                        "successful context has a stale permanent evidence sibling",
                    )
                )
            artifact_bytes = _read_generated_regular_file(corpus, artifact)
            if artifact_bytes is None:
                errors.append(
                    validation_error(
                        "missing_artifact", "manifested context artifact is missing"
                    )
                )
                continue
            if hashlib.sha256(artifact_bytes).hexdigest() != item.get(
                "artifact_digest"
            ):
                errors.append(
                    validation_error(
                        "artifact_digest_mismatch",
                        "context artifact bytes differ from the manifest digest",
                    )
                )
            try:
                artifact_value = strict_json_loads(artifact_bytes.decode("utf-8"))
            except (UnicodeError, ValueError):
                errors.append(
                    validation_error(
                        "malformed_artifact", "context artifact is not readable JSON"
                    )
                )
                continue
            artifact_count += 1
            if isinstance(artifact_value, dict):
                actual_artifact_key = artifact_value.get("artifact_key")
                if not isinstance(actual_artifact_key, str):
                    errors.append(
                        validation_error(
                            "malformed_artifact",
                            "persisted artifact key is not a string",
                        )
                    )
                elif actual_artifact_key in seen_artifact_keys:
                    errors.append(
                        validation_error(
                            "duplicate_artifact_key",
                            "persisted artifacts repeat an artifact key",
                        )
                    )
                else:
                    seen_artifact_keys.add(actual_artifact_key)
            errors.extend(
                _validate_artifact(
                    artifact_value,
                    request,
                    context=bounded_context,
                    origin=manifest_origin,
                    change_context=change_context,
                    secrets=live_secrets,
                )
            )
            if request.key in permanent_by_key:
                errors.append(
                    validation_error(
                        "permanent_manifest_mismatch",
                        "successful request has a permanent manifest entry",
                    )
                )
        elif status in PERMANENT_REQUEST_STATUSES:
            expected_paths.add(failure_artifact)
            failure_relative = _failure_artifact_relative_path(corpus, request)
            if ownership.get(failure_relative) != item.get(
                "failure_artifact_digest"
            ):
                errors.append(
                    validation_error(
                        "ownership_mismatch",
                        "permanent evidence is absent from the ownership ledger",
                    )
                )
            if artifact.exists():
                errors.append(
                    validation_error(
                        "stale_success_artifact",
                        "permanent request has a stale success artifact",
                    )
                )
            evidence_bytes = _read_generated_regular_file(
                corpus, failure_artifact
            )
            if evidence_bytes is None:
                errors.append(
                    validation_error(
                        "missing_permanent_evidence",
                        "manifested permanent context evidence is missing",
                    )
                )
                continue
            if hashlib.sha256(evidence_bytes).hexdigest() != item.get(
                "failure_artifact_digest"
            ):
                errors.append(
                    validation_error(
                        "artifact_digest_mismatch",
                        "permanent evidence bytes differ from the manifest digest",
                    )
                )
            try:
                evidence = strict_json_loads(evidence_bytes.decode("utf-8"))
            except (UnicodeError, ValueError):
                errors.append(
                    validation_error(
                        "malformed_permanent_evidence",
                        "permanent context evidence is not readable JSON",
                    )
                )
                continue
            permanent_count += 1
            evidence_errors = _validate_permanent_evidence(
                evidence,
                request,
                context=bounded_context,
                origin=manifest_origin,
                raw_context=change_context,
                secrets=live_secrets,
            )
            errors.extend(evidence_errors)
            manifest_entry = permanent_by_key.get(request.key)
            if manifest_entry is None:
                errors.append(
                    validation_error(
                        "missing_permanent_manifest_entry",
                        "permanent request has no manifest evidence entry",
                    )
                )
            elif isinstance(evidence, dict) and canonical_json_bytes(
                manifest_entry
            ) != canonical_json_bytes(
                _permanent_manifest_entry(
                    corpus, request, evidence, status=str(status)
                )
            ):
                errors.append(
                    validation_error(
                        "permanent_manifest_mismatch",
                        "permanent manifest entry does not match its evidence",
                    )
                )

    for key in permanent_by_key:
        request_item = usable_items.get(key)
        if request_item is None or request_item.get("status") not in PERMANENT_REQUEST_STATUSES:
            errors.append(
                validation_error(
                    "permanent_manifest_mismatch",
                    "permanent manifest entry is not attached to a permanent request",
                )
            )

    context_root = corpus / "context"
    actual_paths, has_unsafe_entry = _context_artifact_entries(context_root)
    owned_paths = {corpus / relative_path for relative_path in ownership}
    if has_unsafe_entry:
        errors.append(
            validation_error(
                "unexpected_artifact",
                "context directory contains a symlink or non-regular entry",
            )
        )
    if actual_paths != owned_paths:
        errors.append(
            validation_error(
                "unexpected_artifact",
                "context directory does not exactly match owned artifacts",
            )
        )
    active_relative_paths = {
        path.relative_to(corpus).as_posix() for path in expected_paths
    }
    if not active_relative_paths.issubset(ownership):
        errors.append(
            validation_error(
                "ownership_mismatch",
                "active request evidence is absent from the ownership ledger",
            )
        )

    if not _strict_json_equal(manifest.get("schema_version"), SCHEMA_VERSION):
        errors.append(
            validation_error("invalid_manifest", "context manifest schema is unsupported")
        )
    for field in (
        "expected_requests",
        "completed_requests",
        "resumed_requests",
        "permanent_requests",
    ):
        value = manifest.get(field)
        if not _valid_integer(value) or value < 0:
            errors.append(
                validation_error(
                    "manifest_count_mismatch",
                    "context manifest request count has an invalid type",
                )
            )
    completed_status_count = sum(
        status_counts[status] for status in SUCCESS_REQUEST_STATUSES
    )
    permanent_status_count = sum(
        status_counts[status] for status in PERMANENT_REQUEST_STATUSES
    )
    if manifest.get("expected_requests") != len(expected_requests):
        errors.append(
            validation_error(
                "manifest_count_mismatch",
                "expected_requests does not match current substantive requests",
            )
        )
    if manifest.get("completed_requests") not in {
        artifact_count,
        completed_status_count,
    } or artifact_count != completed_status_count:
        errors.append(
            validation_error(
                "manifest_count_mismatch",
                "completed_requests is inconsistent with success evidence",
            )
        )
    resumed_status_count = (
        status_counts["resumed"] + status_counts["resumed_permanent"]
    )
    if manifest.get("resumed_requests") != resumed_status_count:
        errors.append(
            validation_error(
                "manifest_count_mismatch",
                "resumed_requests does not match resumed request statuses",
            )
        )
    if manifest.get("permanent_requests") not in {
        permanent_count,
        permanent_status_count,
        len(permanent_by_key),
    } or not (
        permanent_count == permanent_status_count == len(permanent_by_key)
    ):
        errors.append(
            validation_error(
                "manifest_count_mismatch",
                "permanent_requests is inconsistent with permanent evidence",
            )
        )
    if len(failures) != status_counts["failed"]:
        errors.append(
            validation_error(
                "manifest_count_mismatch",
                "failed request statuses do not match failed_requests",
            )
        )
    if len(expected_requests) != (
        completed_status_count
        + permanent_status_count
        + status_counts["failed"]
    ):
        errors.append(
            validation_error(
                "manifest_count_mismatch",
                "request statuses do not cover every expected request",
            )
        )

    for relative_path, expected_digest in ownership.items():
        try:
            final_state = _observed_generated_state(corpus, relative_path)
        except ContextExportError:
            final_state = None
        if final_state is None or final_state[0] != expected_digest:
            errors.append(
                validation_error(
                    "ownership_digest_mismatch",
                    "owned context pathname changed during validation",
                )
            )

    try:
        final_manifest_state = _read_strict_manifest(
            corpus, secrets=live_secrets
        )
    except _ManifestValidationError:
        final_manifest_state = None
    if (
        final_manifest_state is None
        or not _strict_json_equal(final_manifest_state[0], manifest)
    ):
        errors.append(
            validation_error(
                "manifest_changed",
                "context manifest pathname changed during validation",
            )
        )

    final_expected_digests = {
        corpus / relative_path: expected_digest
        for relative_path, expected_digest in ownership.items()
    }
    final_paths, final_has_unsafe_entry = _context_artifact_entries(
        context_root,
        expected_digests=final_expected_digests,
    )
    if final_has_unsafe_entry or final_paths != owned_paths:
        errors.append(
            validation_error(
                "unexpected_artifact",
                "context directory changed during final validation",
            )
        )
    generated_checkpoint = None
    try:
        generated_checkpoint = _generated_context_checkpoint(corpus, manifest)
    except ContextExportError:
        errors.append(
            validation_error(
                "generated_changed",
                "generated context changed during final validation",
            )
        )
    if current_source_snapshot is not None:
        try:
            _verify_context_source_snapshot(
                corpus, expected_requests, current_source_snapshot
            )
        except ContextExportError:
            errors.append(
                validation_error(
                    "source_changed",
                    "context source snapshot changed during final validation",
                )
            )
    if generated_checkpoint is not None:
        try:
            final_generated_checkpoint = _generated_context_checkpoint(
                corpus, manifest
            )
        except ContextExportError:
            final_generated_checkpoint = None
        if final_generated_checkpoint != generated_checkpoint:
            errors.append(
                validation_error(
                    "generated_changed",
                    "generated context changed during final source verification",
                )
            )

    return {
        "valid": not errors,
        "errors": errors,
        "request_count": len(expected_requests),
        "artifact_count": artifact_count,
        "permanent_count": permanent_count,
    }


def validate_context_export(
    corpus: Path, *, secrets: Iterable[str] = ()
) -> dict[str, Any]:
    """Fail closed unless one locked corpus inode is complete and current."""
    try:
        with _exclusive_corpus_lock(corpus) as locked_corpus:
            report = _validate_context_export_locked(
                locked_corpus, secrets=secrets
            )
            path_is_stable = _corpus_path_matches_anchor(corpus, locked_corpus)
    except ContextExportError:
        return {
            "valid": False,
            "errors": [
                validation_error(
                    "corpus_lock",
                    "context corpus could not be exclusively locked",
                )
            ],
            "request_count": 0,
            "artifact_count": 0,
            "permanent_count": 0,
        }
    if not path_is_stable:
        report["valid"] = False
        report["errors"] = [
            *report["errors"],
            validation_error(
                "corpus_path_changed",
                "context corpus pathname changed during validation",
            ),
        ]
    return report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Export bounded Gerrit review-time context for hgcc projects",
        allow_abbrev=False,
    )
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--project", action="append", choices=ALLOWED_PROJECTS)
    parser.add_argument("--corpus", type=Path, default=Path("review-data"))
    parser.add_argument("--workers", type=int, default=MAX_WORKERS)
    parser.add_argument("--context", type=int, default=MAX_DIFF_CONTEXT)
    parser.add_argument(
        "--resume", action=argparse.BooleanOptionalAction, default=True
    )
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument(
        "--cookie-stdin",
        action="store_true",
        help=argparse.SUPPRESS,
    )
    return parser


def _read_bounded_cookie_input() -> str:
    stream = getattr(sys.stdin, "buffer", sys.stdin)
    value = stream.read(_MAX_COOKIE_INPUT_BYTES + 1)
    if not isinstance(value, bytes):
        raise ContextExportError("invalid internal cookie input")
    if not value or len(value) > _MAX_COOKIE_INPUT_BYTES:
        raise ContextExportError("invalid internal cookie input")
    try:
        cookie = value.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ContextExportError("invalid internal cookie input") from exc

    parts = cookie.split(";")
    if not parts:
        raise ContextExportError("invalid internal cookie input")
    for raw_part in parts:
        pair = raw_part.strip()
        if not pair or "=" not in pair:
            raise ContextExportError("invalid internal cookie input")
        name, value = pair.split("=", 1)
        if (
            not name
            or any(ord(character) <= 0x20 or ord(character) == 0x7F for character in name)
            or any(character in ";=" for character in name)
            or any(
                ord(character) < 0x20
                or ord(character) == 0x7F
                or character == ";"
                for character in value
            )
        ):
            raise ContextExportError("invalid internal cookie input")
    return cookie


def main(argv: list[str] | None = None) -> int:
    legacy_cookie = os.environ.pop("GERRIT_COOKIE", "")
    args = build_parser().parse_args(argv)
    live_secrets = authentication_secret_fragments(legacy_cookie)
    try:
        cookie = (
            _read_bounded_cookie_input()
            if args.cookie_stdin
            else legacy_cookie
        )
        live_secrets = authentication_secret_fragments(cookie)
        if args.validate_only:
            report = validate_context_export(args.corpus, secrets=live_secrets)
            print(
                json.dumps(
                    report, allow_nan=False, ensure_ascii=False, sort_keys=True
                )
            )
            return 0 if report["valid"] else 1

        base_url = _safe_base_url(args.base_url)
        projects = _validated_projects(args.project or ALLOWED_PROJECTS)
        client = GerritClient(base_url, cookie)
        with _exclusive_corpus_lock(args.corpus) as locked_corpus:
            manifest = _export_contexts_locked(
                client,
                locked_corpus,
                projects=projects,
                workers=args.workers,
                context=args.context,
                resume=args.resume,
                base_url=base_url,
                secrets=live_secrets,
            )
            validation = _validate_context_export_locked(
                locked_corpus, secrets=live_secrets
            )
            if not _corpus_path_matches_anchor(args.corpus, locked_corpus):
                raise ContextExportError(
                    "context corpus pathname changed during export"
                )
    except (ContextExportError, GerritError, OSError, ValueError) as exc:
        message = redact_authentication_material(
            exc, secrets=live_secrets
        )
        print(
            json.dumps(
                {
                    "valid": False,
                    "error_type": type(exc).__name__,
                    "message": message.replace("\r", r"\r").replace("\n", r"\n")[:1024],
                },
                allow_nan=False,
                ensure_ascii=False,
                sort_keys=True,
            ),
            file=sys.stderr,
        )
        return 1

    expected_requests = manifest.get("expected_requests")
    completed_requests = manifest.get("completed_requests")
    resumed_requests = manifest.get("resumed_requests")
    permanent_requests = manifest.get("permanent_requests")
    failed_values = manifest.get("failed_requests")
    failed_requests = len(failed_values) if isinstance(failed_values, list) else 1
    count_values = (
        expected_requests,
        completed_requests,
        resumed_requests,
        permanent_requests,
    )
    counts_are_safe = all(
        isinstance(value, int) and not isinstance(value, bool) and value >= 0
        for value in count_values
    )
    complete = bool(
        counts_are_safe
        and expected_requests == completed_requests + permanent_requests
        and failed_requests == 0
        and validation["valid"]
    )
    print(
        json.dumps(
            {
                "expected_requests": expected_requests,
                "completed_requests": completed_requests,
                "resumed_requests": resumed_requests,
                "permanent_requests": permanent_requests,
                "failed_requests": failed_requests,
            },
            allow_nan=False,
            ensure_ascii=False,
            sort_keys=True,
        )
    )
    return 0 if complete else 1


if __name__ == "__main__":
    raise SystemExit(main())
