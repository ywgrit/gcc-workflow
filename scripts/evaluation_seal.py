#!/usr/bin/env python3
"""Symmetrically seal private evaluation locators and answer evidence."""

from __future__ import annotations

import hashlib
import json
import os
import secrets
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any


class EvaluationSealError(RuntimeError):
    """Private evaluation material could not be sealed or opened safely."""


def _canonical_json(value: object) -> bytes:
    try:
        return json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as error:
        raise EvaluationSealError(f"evaluation payload is not canonical JSON: {error}") from error


def _outside_root(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
    except ValueError:
        return True
    return False


def _gpg_binary() -> str:
    binary = shutil.which("gpg")
    if binary is None:
        raise EvaluationSealError("gpg is required to seal evaluation material")
    return binary


def _gpg_environment(home: str) -> dict[str, str]:
    return {"HOME": home, "LANG": "C", "LC_ALL": "C"}


def _run_gpg(arguments: list[str], *, payload: bytes | None = None) -> bytes:
    with tempfile.TemporaryDirectory(prefix="review-evaluation-gpg-") as home:
        Path(home).chmod(0o700)
        try:
            completed = subprocess.run(
                [
                    _gpg_binary(),
                    "--no-options",
                    "--homedir",
                    home,
                    "--batch",
                    "--yes",
                    "--pinentry-mode",
                    "loopback",
                    *arguments,
                ],
                input=payload,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=False,
                env=_gpg_environment(home),
            )
        except OSError as error:
            raise EvaluationSealError(f"cannot execute gpg: {error}") from error
    if completed.returncode != 0:
        diagnostic = completed.stderr.decode("utf-8", "replace").strip()
        raise EvaluationSealError(f"gpg failed: {diagnostic[:400]}")
    return completed.stdout


def seal_json_payload(
    payload: object,
    *,
    ciphertext_path: Path,
    key_path: Path,
    forbidden_root: Path,
) -> dict[str, str]:
    """Encrypt canonical JSON while keeping its independently generated key external."""

    forbidden_root = forbidden_root.resolve()
    ciphertext_path = ciphertext_path.resolve()
    key_path = key_path.resolve()
    if not forbidden_root.is_dir():
        raise EvaluationSealError("forbidden repository root does not exist")
    if not _outside_root(key_path, forbidden_root):
        raise EvaluationSealError("evaluation key must remain outside the repository")
    if not ciphertext_path.parent.is_dir():
        raise EvaluationSealError("ciphertext parent directory does not exist")
    if not key_path.parent.is_dir():
        raise EvaluationSealError("key parent directory does not exist")
    if ciphertext_path.exists() or key_path.exists():
        raise EvaluationSealError("ciphertext and key paths must be new")

    plaintext = _canonical_json(payload)
    key_bytes = (secrets.token_urlsafe(48) + "\n").encode("ascii")
    key_fd: int | None = None
    temporary_path: Path | None = None
    try:
        key_fd = os.open(key_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(key_fd, "wb", closefd=True) as stream:
            key_fd = None
            stream.write(key_bytes)
            stream.flush()
            os.fsync(stream.fileno())
        if key_path.stat().st_mode & 0o077:
            raise EvaluationSealError("evaluation key permissions are broader than 0600")
        with tempfile.NamedTemporaryFile(
            prefix=f".{ciphertext_path.name}.",
            suffix=".tmp",
            dir=ciphertext_path.parent,
            delete=False,
        ) as temporary:
            temporary_path = Path(temporary.name)
        _run_gpg(
            [
                "--passphrase-file",
                str(key_path),
                "--symmetric",
                "--cipher-algo",
                "AES256",
                "--compress-algo",
                "none",
                "--output",
                str(temporary_path),
            ],
            payload=plaintext,
        )
        if not temporary_path.is_file() or temporary_path.stat().st_size == 0:
            raise EvaluationSealError("gpg produced an empty ciphertext")
        os.replace(temporary_path, ciphertext_path)
        temporary_path = None
    except BaseException:
        if key_fd is not None:
            os.close(key_fd)
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        key_path.unlink(missing_ok=True)
        ciphertext_path.unlink(missing_ok=True)
        raise

    return {
        "ciphertext": ciphertext_path.name,
        "ciphertext_sha256": hashlib.sha256(ciphertext_path.read_bytes()).hexdigest(),
        "encryption": "gpg-symmetric-aes256-v1",
    }


def decrypt_json_payload(ciphertext_path: Path, *, key_path: Path) -> Any:
    """Decrypt one sealed JSON payload into memory without a plaintext file."""

    ciphertext_path = ciphertext_path.resolve()
    key_path = key_path.resolve()
    if not ciphertext_path.is_file() or not key_path.is_file():
        raise EvaluationSealError("ciphertext and key must both exist")
    if key_path.stat().st_mode & 0o077:
        raise EvaluationSealError("evaluation key permissions are broader than 0600")
    plaintext = _run_gpg(
        [
            "--passphrase-file",
            str(key_path),
            "--decrypt",
            str(ciphertext_path),
        ]
    )
    try:
        return json.loads(plaintext.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as error:
        raise EvaluationSealError("decrypted evaluation payload is invalid JSON") from error


__all__ = [
    "EvaluationSealError",
    "decrypt_json_payload",
    "seal_json_payload",
]
