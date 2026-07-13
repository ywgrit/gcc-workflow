#!/usr/bin/env python3
"""Export a review task into a closed two-commit Git repository."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath
from typing import BinaryIO, Sequence


_OBJECT_ID_RE = re.compile(r"^[0-9a-f]{40,64}$")
_GERRIT_PATCH_SET_REF_RE = re.compile(
    r"^refs/changes/[0-9]{2}/[1-9][0-9]*/[1-9][0-9]*$"
)
_TREE_MODES = frozenset({"100644", "100755", "120000"})


class ReviewEvaluationError(RuntimeError):
    """A source revision cannot be exported without leaking repository state."""


def _clean_git_environment(
    overrides: dict[str, str] | None = None,
) -> dict[str, str]:
    environment = {
        key: value for key, value in os.environ.items() if not key.startswith("GIT_")
    }
    environment.update(
        {
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
        }
    )
    if overrides:
        if any(key.startswith("GIT_") for key in overrides):
            raise ReviewEvaluationError("Git environment overrides are not allowed")
        environment.update(overrides)
    return environment


def _run_git(
    repo: Path,
    arguments: Sequence[str],
    *,
    check: bool = True,
    environment: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[bytes]:
    try:
        completed = subprocess.run(
            ["git", "-C", str(repo), *arguments],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
            env=_clean_git_environment(environment),
        )
    except OSError as exc:
        raise ReviewEvaluationError(f"cannot execute git: {exc}") from exc
    if check and completed.returncode != 0:
        diagnostic = completed.stderr.decode("utf-8", "replace").strip()
        raise ReviewEvaluationError(
            f"git {' '.join(arguments[:2])} failed: {diagnostic[:400]}"
        )
    return completed


def _resolve_commit(repo: Path, revision: str) -> str:
    if (
        not isinstance(revision, str)
        or not revision
        or revision.startswith("-")
        or len(revision) > 4096
        or any(ord(character) < 32 or ord(character) == 127 for character in revision)
    ):
        raise ReviewEvaluationError("source revision must be a nonempty string")
    value = _run_git(repo, ["rev-parse", "--verify", f"{revision}^{{commit}}"])
    commit = value.stdout.decode("ascii", "strict").strip()
    if _OBJECT_ID_RE.fullmatch(commit) is None:
        raise ReviewEvaluationError("source revision did not resolve to a commit")
    return commit


def _tree_entries(repo: Path, commit: str) -> list[tuple[str, str, str]]:
    output = _run_git(
        repo,
        ["ls-tree", "-r", "-z", "--full-tree", commit],
    ).stdout
    entries: list[tuple[str, str, str]] = []
    seen_paths: set[str] = set()
    for raw_record in output.split(b"\0"):
        if not raw_record:
            continue
        try:
            metadata, raw_path = raw_record.split(b"\t", 1)
            mode_bytes, kind_bytes, object_bytes = metadata.split(b" ", 2)
            mode = mode_bytes.decode("ascii", "strict")
            kind = kind_bytes.decode("ascii", "strict")
            object_id = object_bytes.decode("ascii", "strict")
            path = raw_path.decode("utf-8", "strict")
        except (UnicodeError, ValueError) as exc:
            raise ReviewEvaluationError("source tree contains an unsafe entry") from exc
        pure = PurePosixPath(path)
        if (
            not path
            or pure.is_absolute()
            or any(part in {"", ".", ".."} for part in pure.parts)
            or pure.parts[0] == ".git"
            or any(ord(character) < 32 or ord(character) == 127 for character in path)
            or path in seen_paths
        ):
            raise ReviewEvaluationError(f"source tree path is unsafe: {path!r}")
        if kind != "blob" or mode not in _TREE_MODES:
            raise ReviewEvaluationError(
                f"source tree entry {path!r} has unsupported {mode} {kind}"
            )
        if _OBJECT_ID_RE.fullmatch(object_id) is None:
            raise ReviewEvaluationError(f"source tree entry {path!r} has invalid object ID")
        seen_paths.add(path)
        entries.append((mode, object_id, path))
    return entries


def _quote_fast_import_path(path: str) -> bytes:
    encoded = json.dumps(path, ensure_ascii=False).encode("utf-8")
    if b"\n" in encoded or b"\r" in encoded:
        raise ReviewEvaluationError("cannot encode source tree path")
    return encoded


def _validate_symlink(path: str, payload: bytes) -> None:
    try:
        target = payload.decode("utf-8", "strict")
    except UnicodeError as exc:
        raise ReviewEvaluationError(
            f"symlink {path!r} has a non-UTF-8 target"
        ) from exc
    pure_target = PurePosixPath(target)
    if (
        not target
        or pure_target.is_absolute()
        or any(ord(character) < 32 or ord(character) == 127 for character in target)
    ):
        raise ReviewEvaluationError(f"symlink {path!r} has an unsafe target")
    depth = len(PurePosixPath(path).parent.parts)
    for part in pure_target.parts:
        if part in {"", "."}:
            continue
        if part == "..":
            depth -= 1
            if depth < 0:
                raise ReviewEvaluationError(
                    f"symlink {path!r} escapes the task repository"
                )
        else:
            depth += 1


class _BatchBlobReader:
    def __init__(self, repo: Path) -> None:
        try:
            self._process = subprocess.Popen(
                ["git", "-C", str(repo), "cat-file", "--batch"],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=_clean_git_environment(),
            )
        except OSError as exc:
            raise ReviewEvaluationError(f"cannot start git cat-file: {exc}") from exc
        if self._process.stdin is None or self._process.stdout is None:
            raise ReviewEvaluationError("git cat-file pipes are unavailable")
        self._closed = False

    def read(self, object_id: str) -> bytes:
        stdin = self._process.stdin
        stdout = self._process.stdout
        try:
            stdin.write(object_id.encode("ascii") + b"\n")
            stdin.flush()
            header = stdout.readline()
            fields = header.rstrip(b"\n").split(b" ")
            if len(fields) != 3 or fields[1] != b"blob":
                raise ReviewEvaluationError(
                    f"source object {object_id} is not an available blob"
                )
            size = int(fields[2])
            payload = stdout.read(size)
            terminator = stdout.read(1)
        except (OSError, ValueError) as exc:
            raise ReviewEvaluationError(
                f"cannot read source blob {object_id}: {exc}"
            ) from exc
        if len(payload) != size or terminator != b"\n":
            raise ReviewEvaluationError(f"source blob {object_id} is truncated")
        return payload

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        if self._process.stdin is not None:
            self._process.stdin.close()
        returncode = self._process.wait()
        diagnostic = (
            self._process.stderr.read().decode("utf-8", "replace")
            if self._process.stderr is not None
            else ""
        )
        if self._process.stdout is not None:
            self._process.stdout.close()
        if self._process.stderr is not None:
            self._process.stderr.close()
        if returncode != 0:
            raise ReviewEvaluationError(
                f"git cat-file failed: {diagnostic.strip()[:400]}"
            )


def _write_data(stream: BinaryIO, payload: bytes) -> None:
    stream.write(f"data {len(payload)}\n".encode("ascii"))
    stream.write(payload)
    stream.write(b"\n")


def _write_commit(
    stream: BinaryIO,
    *,
    ref: str,
    mark: int,
    parent_mark: int | None,
    message: bytes,
    entries: Sequence[tuple[str, int, str]],
    timestamp: int,
) -> None:
    stream.write(f"commit refs/heads/{ref}\nmark :{mark}\n".encode("ascii"))
    identity = f"Review Task <review-task@example.invalid> {timestamp} +0000\n"
    stream.write(f"author {identity}committer {identity}".encode("ascii"))
    _write_data(stream, message)
    if parent_mark is not None:
        stream.write(f"from :{parent_mark}\n".encode("ascii"))
    stream.write(b"deleteall\n")
    for mode, blob_mark, path in entries:
        stream.write(f"M {mode} :{blob_mark} ".encode("ascii"))
        stream.write(_quote_fast_import_path(path))
        stream.write(b"\n")
    stream.write(b"\n")


def _import_two_commits(
    source_repo: Path,
    output_repo: Path,
    base_entries: Sequence[tuple[str, str, str]],
    target_entries: Sequence[tuple[str, str, str]],
) -> None:
    try:
        importer = subprocess.Popen(
            ["git", "-C", str(output_repo), "fast-import", "--quiet"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=_clean_git_environment(),
        )
    except OSError as exc:
        raise ReviewEvaluationError(f"cannot start git fast-import: {exc}") from exc
    if importer.stdin is None:
        raise ReviewEvaluationError("git fast-import input is unavailable")
    blob_reader = _BatchBlobReader(source_repo)
    marks: dict[str, int] = {}
    next_mark = 1
    imported_entries: list[list[tuple[str, int, str]]] = []
    try:
        for tree in (base_entries, target_entries):
            current: list[tuple[str, int, str]] = []
            for mode, object_id, path in tree:
                blob_mark = marks.get(object_id)
                payload: bytes | None = None
                if blob_mark is None:
                    blob_mark = next_mark
                    next_mark += 1
                    marks[object_id] = blob_mark
                    payload = blob_reader.read(object_id)
                    importer.stdin.write(f"blob\nmark :{blob_mark}\n".encode("ascii"))
                    _write_data(importer.stdin, payload)
                if mode == "120000":
                    _validate_symlink(
                        path,
                        payload if payload is not None else blob_reader.read(object_id),
                    )
                current.append((mode, blob_mark, path))
            imported_entries.append(current)
        base_mark = next_mark
        target_mark = next_mark + 1
        _write_commit(
            importer.stdin,
            ref="review-base",
            mark=base_mark,
            parent_mark=None,
            message=b"Synthetic review base\n",
            entries=imported_entries[0],
            timestamp=946684800,
        )
        _write_commit(
            importer.stdin,
            ref="review-task",
            mark=target_mark,
            parent_mark=base_mark,
            message=b"Synthetic review task\n",
            entries=imported_entries[1],
            timestamp=946771200,
        )
        importer.stdin.write(b"done\n")
        importer.stdin.close()
        blob_reader.close()
        returncode = importer.wait()
    except BaseException:
        try:
            importer.stdin.close()
        except (BrokenPipeError, OSError, ValueError):
            pass
        importer.kill()
        importer.wait()
        if importer.stdout is not None:
            importer.stdout.close()
        if importer.stderr is not None:
            importer.stderr.close()
        try:
            blob_reader.close()
        except ReviewEvaluationError:
            pass
        raise
    diagnostic = (
        importer.stderr.read().decode("utf-8", "replace")
        if importer.stderr is not None
        else ""
    )
    if importer.stdout is not None:
        importer.stdout.close()
    if importer.stderr is not None:
        importer.stderr.close()
    if returncode != 0:
        raise ReviewEvaluationError(
            f"git fast-import failed: {diagnostic.strip()[:400]}"
        )


def _tree_id(repo: Path, revision: str) -> str:
    return _run_git(repo, ["rev-parse", f"{revision}^{{tree}}"]).stdout.decode(
        "ascii", "strict"
    ).strip()


def export_isolated_task(
    *,
    source_repo: Path,
    base_revision: str,
    target_revision: str,
    output_repo: Path,
    task_namespace: str,
) -> dict[str, str]:
    """Copy two source trees into a new repository with no source connectivity."""
    source_repo = source_repo.resolve()
    output_repo = output_repo.resolve()
    source_probe = (
        _run_git(
            source_repo,
            ["rev-parse", "--is-inside-work-tree"],
            check=False,
        )
        if source_repo.is_dir()
        else None
    )
    if source_probe is None or source_probe.stdout.strip() != b"true":
        raise ReviewEvaluationError("source repository is not a Git worktree")
    if not isinstance(task_namespace, str) or not task_namespace.strip():
        raise ReviewEvaluationError("task namespace must be nonempty")
    if output_repo.exists():
        raise ReviewEvaluationError("output repository already exists")
    try:
        output_repo.relative_to(source_repo)
    except ValueError:
        pass
    else:
        raise ReviewEvaluationError(
            "output repository must not be inside the source worktree"
        )
    base_commit = _resolve_commit(source_repo, base_revision)
    target_commit = _resolve_commit(source_repo, target_revision)
    if base_commit == target_commit:
        raise ReviewEvaluationError("base and target revisions must differ")
    ancestry = _run_git(
        source_repo,
        ["merge-base", "--is-ancestor", base_commit, target_commit],
        check=False,
    )
    if ancestry.returncode != 0:
        raise ReviewEvaluationError("review base is not an ancestor of the target")
    base_entries = _tree_entries(source_repo, base_commit)
    target_entries = _tree_entries(source_repo, target_commit)
    base_tree = _tree_id(source_repo, base_commit)
    target_tree = _tree_id(source_repo, target_commit)

    output_repo.mkdir(parents=True, mode=0o700)
    try:
        _run_git(output_repo, ["init", "-q"])
        _run_git(
            output_repo,
            ["symbolic-ref", "HEAD", "refs/heads/review-task"],
        )
        for name, value in (
            ("core.logAllRefUpdates", "false"),
            ("core.fileMode", "true"),
            ("core.autocrlf", "false"),
            ("gc.auto", "0"),
        ):
            _run_git(output_repo, ["config", name, value])
        _import_two_commits(
            source_repo,
            output_repo,
            base_entries,
            target_entries,
        )
        _run_git(output_repo, ["symbolic-ref", "HEAD", "refs/heads/review-task"])
        _run_git(output_repo, ["reset", "--hard", "-q", "review-task"])
        logs = output_repo / ".git" / "logs"
        if logs.exists():
            shutil.rmtree(logs)
        alternates = output_repo / ".git" / "objects" / "info" / "alternates"
        if alternates.exists():
            raise ReviewEvaluationError("isolated repository unexpectedly has alternates")
        if _tree_id(output_repo, "review-base") != base_tree:
            raise ReviewEvaluationError("isolated base tree differs from source")
        if _tree_id(output_repo, "review-task") != target_tree:
            raise ReviewEvaluationError("isolated target tree differs from source")
        refs = _run_git(
            output_repo,
            ["for-each-ref", "--format=%(refname)", "refs/heads"],
        ).stdout.decode("utf-8", "strict").splitlines()
        if refs != ["refs/heads/review-base", "refs/heads/review-task"]:
            raise ReviewEvaluationError("isolated repository has unexpected heads")
        fsck = _run_git(
            output_repo,
            ["fsck", "--full", "--no-reflogs", "--unreachable"],
        )
        if fsck.stdout.strip() or fsck.stderr.strip():
            raise ReviewEvaluationError("isolated repository has unreachable objects")
    except BaseException:
        shutil.rmtree(output_repo, ignore_errors=True)
        raise

    task_key = {
        "namespace": task_namespace,
        "base_tree": base_tree,
        "target_tree": target_tree,
    }
    task_digest = hashlib.sha256(
        json.dumps(task_key, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return {
        "task_id": f"TASK-{task_digest[:16].upper()}",
        "base_tree": base_tree,
        "target_tree": target_tree,
        "review_base": _resolve_commit(output_repo, "review-base"),
        "review_task": _resolve_commit(output_repo, "review-task"),
    }


def fetch_gerrit_patch_set_task(
    *,
    remote_url: str,
    patch_set_ref: str,
    expected_target_commit: str,
    output_repo: Path,
    task_namespace: str,
    staging_root: Path,
) -> dict[str, str]:
    """Fetch one Gerrit patch set and export it without retaining connectivity."""

    if (
        not isinstance(remote_url, str)
        or not remote_url
        or remote_url.startswith("-")
        or len(remote_url) > 4096
        or any(ord(character) < 32 or ord(character) == 127 for character in remote_url)
    ):
        raise ReviewEvaluationError("Gerrit remote URL is invalid")
    if (
        not isinstance(patch_set_ref, str)
        or _GERRIT_PATCH_SET_REF_RE.fullmatch(patch_set_ref) is None
    ):
        raise ReviewEvaluationError("Gerrit patch-set ref is invalid")
    if (
        not isinstance(expected_target_commit, str)
        or _OBJECT_ID_RE.fullmatch(expected_target_commit) is None
    ):
        raise ReviewEvaluationError("expected Gerrit commit is invalid")
    staging_root = staging_root.resolve()
    if not staging_root.is_dir():
        raise ReviewEvaluationError("staging root must be an existing directory")

    try:
        with tempfile.TemporaryDirectory(
            prefix="gerrit-review-fetch-", dir=staging_root
        ) as temporary:
            staging_repo = Path(temporary) / "repository"
            staging_repo.mkdir(mode=0o700)
            _run_git(staging_repo, ["init", "-q"])
            _run_git(
                staging_repo,
                [
                    "fetch",
                    "--quiet",
                    "--no-tags",
                    "--depth=2",
                    remote_url,
                    f"+{patch_set_ref}:refs/evaluation/review-task",
                ],
            )
            target_commit = _resolve_commit(
                staging_repo, "refs/evaluation/review-task"
            )
            if target_commit != expected_target_commit:
                raise ReviewEvaluationError(
                    "Gerrit patch-set ref does not match the expected commit"
                )
            parent_record = _run_git(
                staging_repo, ["rev-list", "--parents", "-n", "1", target_commit]
            ).stdout.decode("ascii", "strict").strip().split()
            if len(parent_record) != 2 or parent_record[0] != target_commit:
                raise ReviewEvaluationError(
                    "Gerrit patch set must have exactly one available parent"
                )
            return export_isolated_task(
                source_repo=staging_repo,
                base_revision=parent_record[1],
                target_revision=target_commit,
                output_repo=output_repo,
                task_namespace=task_namespace,
            )
    except OSError as exc:
        raise ReviewEvaluationError(f"cannot manage Gerrit staging area: {exc}") from exc


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-repo", type=Path, required=True)
    parser.add_argument("--base", required=True)
    parser.add_argument("--target", required=True)
    parser.add_argument("--output-repo", type=Path, required=True)
    parser.add_argument("--task-namespace", required=True)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        result = export_isolated_task(
            source_repo=args.source_repo,
            base_revision=args.base,
            target_revision=args.target,
            output_repo=args.output_repo,
            task_namespace=args.task_namespace,
        )
    except ReviewEvaluationError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
