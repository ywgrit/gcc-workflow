#!/usr/bin/env python3
"""Run paired baseline and Gerrit-experience reviews on sealed Git tasks."""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path, PurePosixPath
from typing import Any, Sequence
from urllib.parse import urlsplit


class ReviewABError(RuntimeError):
    """The paired review inputs or runtime differ from the frozen contract."""


SCHEMA_VERSION = 1
ARMS = ("baseline", "treatment")
DISABLED_CODEX_FEATURES = (
    "apps",
    "browser_use",
    "browser_use_external",
    "computer_use",
    "in_app_browser",
    "plugins",
    "remote_plugin",
    "standalone_web_search",
)
CONTROL_FILES = (
    "scripts/build_review_context.py",
    "scripts/review_diff.py",
    "scripts/review_gate.py",
    "scripts/review_knowledge.py",
    "skills/gcc-skill/helpers/gcc-review-codex-shim",
    "skills/gcc-skill/reference/gerrit-review-agent-overlay.md",
    "review-knowledge/schemas/intent-batch.schema.json",
    "review-knowledge/schemas/experience-batch.schema.json",
)


def _canonical_bytes(value: object) -> bytes:
    return (
        json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
        + "\n"
    ).encode("utf-8")


def _digest_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _digest_file(path: Path) -> str:
    try:
        return _digest_bytes(path.read_bytes())
    except OSError as exc:
        raise ReviewABError(f"cannot digest {path}: {exc}") from exc


def _write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.tmp")
    temporary.write_bytes(_canonical_bytes(value))
    os.replace(temporary, path)


def _load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ReviewABError(f"cannot read JSON {path}: {exc}") from exc


def _safe_relative(value: object, label: str) -> str:
    if not isinstance(value, str) or not value:
        raise ReviewABError(f"{label} must be a nonempty relative path")
    path = PurePosixPath(value)
    if path.is_absolute() or any(part in {"", ".", ".."} for part in path.parts):
        raise ReviewABError(f"{label} is unsafe")
    return value


def load_tasks(path: Path, tasks_root: Path) -> list[dict[str, Any]]:
    manifest = _load_json(path)
    if not isinstance(manifest, dict) or set(manifest) != {
        "schema_version",
        "kind",
        "tasks",
    }:
        raise ReviewABError("task manifest fields differ from contract")
    if (
        manifest.get("schema_version") != SCHEMA_VERSION
        or manifest.get("kind") != "review_ab_tasks"
        or not isinstance(manifest.get("tasks"), list)
        or not manifest["tasks"]
    ):
        raise ReviewABError("task manifest differs from contract")
    resolved_root = tasks_root.resolve(strict=True)
    tasks: list[dict[str, Any]] = []
    seen: set[str] = set()
    required = {"task_id", "project", "change_number", "repository"}
    for record in manifest["tasks"]:
        if not isinstance(record, dict) or set(record) != required:
            raise ReviewABError("task record fields differ from contract")
        task_id = record.get("task_id")
        project = record.get("project")
        change_number = record.get("change_number")
        if (
            not isinstance(task_id, str)
            or not task_id
            or task_id in seen
            or project not in {"hgcc", "hgcc-plugin", "external-gcc"}
            or isinstance(change_number, bool)
            or not isinstance(change_number, int)
            or change_number < 0
        ):
            raise ReviewABError("task record identity is invalid")
        relative = _safe_relative(record.get("repository"), "task repository")
        repository = (resolved_root / relative).resolve(strict=True)
        try:
            repository.relative_to(resolved_root)
        except ValueError as exc:
            raise ReviewABError("task repository escapes the task root") from exc
        seen.add(task_id)
        tasks.append(
            {
                "task_id": task_id,
                "project": project,
                "change_number": change_number,
                "repository": repository,
            }
        )
    return sorted(tasks, key=lambda item: item["task_id"])


def _run_git(repository: Path, arguments: Sequence[str]) -> bytes:
    completed = subprocess.run(
        ["git", "-C", str(repository), *arguments],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
        env={
            **os.environ,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
        },
    )
    if completed.returncode != 0:
        diagnostic = completed.stderr.decode("utf-8", "replace").strip()
        raise ReviewABError(f"git {' '.join(arguments[:2])} failed: {diagnostic[:300]}")
    return completed.stdout


def task_tree_identity(
    repository: Path, *, allow_review_runtime: bool = False
) -> dict[str, str]:
    if not repository.is_dir():
        raise ReviewABError("task repository is missing")
    heads = _run_git(
        repository,
        ["for-each-ref", "--format=%(refname)", "refs/heads"],
    ).decode("utf-8", "strict").splitlines()
    if heads != ["refs/heads/review-base", "refs/heads/review-task"]:
        raise ReviewABError("task repository has unexpected branch refs")
    head = _run_git(repository, ["rev-parse", "HEAD"]).decode("ascii").strip()
    task = _run_git(repository, ["rev-parse", "review-task"]).decode("ascii").strip()
    if head != task:
        raise ReviewABError("task repository is not checked out at review-task")
    status = _run_git(repository, ["status", "--porcelain=v1", "--untracked-files=all"])
    if status:
        lines = status.decode("utf-8", "strict").splitlines()
        if not allow_review_runtime:
            raise ReviewABError("task repository is not clean")
        if any(not line.startswith("?? .humanize/gerrit-review/") for line in lines):
            raise ReviewABError("task repository has unexpected runtime changes")
    return {
        "base_tree": _run_git(repository, ["rev-parse", "review-base^{tree}"])
        .decode("ascii")
        .strip(),
        "target_tree": _run_git(repository, ["rev-parse", "review-task^{tree}"])
        .decode("ascii")
        .strip(),
        "diff_digest": _digest_bytes(
            _run_git(
                repository,
                [
                    "diff",
                    "--no-ext-diff",
                    "--no-textconv",
                    "--binary",
                    "review-base..review-task",
                ],
            )
        ),
    }


def review_arguments(model: str, effort: str) -> list[str]:
    if not model or not effort:
        raise ReviewABError("model and effort must be nonempty")
    arguments = [
        "exec",
        "review",
        "-c",
        f"model={json.dumps(model)}",
        "-c",
        f"model_reasoning_effort={json.dumps(effort)}",
        "-c",
        'web_search="disabled"',
        "-c",
        'approval_policy="never"',
        "-c",
        'sandbox_mode="read-only"',
        "--ephemeral",
        "--ignore-user-config",
        "--ignore-rules",
    ]
    for feature in DISABLED_CODEX_FEATURES:
        arguments.extend(("--disable", feature))
    arguments.extend(("--base", "review-base"))
    return arguments


def review_sandbox_arguments(
    *,
    bwrap: Path,
    package_root: Path,
    package_binary: Path,
    repository: Path,
    codex_home: Path,
    runtime_directory: Path,
    review_arguments: Sequence[str],
    treatment_control: dict[str, Any] | None,
    proxy_environment: dict[str, str],
) -> list[str]:
    """Build one externally isolated baseline or treatment review command."""
    try:
        relative_binary = package_binary.resolve().relative_to(package_root.resolve())
    except ValueError as exc:
        raise ReviewABError("Codex binary is outside its package root") from exc
    inside_binary = Path("/opt/codex-package") / relative_binary
    arguments = [
        str(bwrap),
        "--die-with-parent",
        "--new-session",
        "--unshare-all",
        "--share-net",
        "--proc",
        "/proc",
        "--dev",
        "/dev",
        "--tmpfs",
        "/tmp",
    ]
    for source in (Path("/usr"), Path("/bin"), Path("/lib"), Path("/lib64")):
        if source.exists():
            arguments.extend(("--ro-bind", str(source), str(source)))
    arguments.extend(("--dir", "/etc"))
    for source in (
        Path("/etc/alternatives"),
        Path("/etc/ssl"),
        Path("/etc/resolv.conf"),
        Path("/etc/hosts"),
        Path("/etc/nsswitch.conf"),
        Path("/etc/passwd"),
        Path("/etc/group"),
        Path("/etc/localtime"),
    ):
        if source.exists():
            arguments.extend(("--ro-bind", str(source), str(source)))
    arguments.extend(
        (
            "--dir",
            "/opt",
            "--dir",
            "/home",
            "--dir",
            "/home/codex",
            "--ro-bind",
            str(package_root.resolve()),
            "/opt/codex-package",
            "--bind",
            str(repository.resolve()),
            "/workspace",
            "--bind",
            str(codex_home.resolve()),
            "/codex-home",
            "--bind",
            str(runtime_directory.resolve()),
            "/runtime",
            "--setenv",
            "HOME",
            "/home/codex",
            "--setenv",
            "CODEX_HOME",
            "/codex-home",
            "--setenv",
            "XDG_RUNTIME_DIR",
            "/runtime",
            "--setenv",
            "GIT_CONFIG_NOSYSTEM",
            "1",
            "--setenv",
            "GIT_CONFIG_GLOBAL",
            "/dev/null",
            "--setenv",
            "PATH",
            "/usr/bin:/bin",
            "--setenv",
            "LANG",
            "C.UTF-8",
        )
    )
    for name, value in sorted(proxy_environment.items()):
        arguments.extend(("--setenv", name, value))
    executable = str(inside_binary)
    if treatment_control is not None:
        control_root = treatment_control.get("root")
        if not isinstance(control_root, Path):
            raise ReviewABError("treatment control root is invalid")
        arguments.extend(
            (
                "--ro-bind",
                str(control_root.resolve()),
                "/control",
                "--setenv",
                "GCC_REVIEW_REAL_CODEX",
                str(inside_binary),
                "--setenv",
                "GCC_REVIEW_GATE_CONFIG",
                "/control/review-config/gerrit-review-gate.json",
            )
        )
        executable = "/control/skills/gcc-skill/helpers/gcc-review-codex-shim"
    arguments.extend(("--chdir", "/workspace", "--", executable))
    arguments.extend(review_arguments)
    return arguments


def validate_treatment_audit(
    runtime_directory: Path,
    *,
    expected_context_id: str,
    expected_experience_ids: Sequence[str],
) -> dict[str, Any]:
    audit_directory = (
        runtime_directory
        / "gcc-workflow-agents-review-gate"
        / "audits"
    )
    if audit_directory.is_symlink() or not audit_directory.is_dir():
        raise ReviewABError("treatment gate audit directory is missing")
    paths = sorted(audit_directory.glob("audit-*.json"))
    if len(paths) != 1 or paths[0].is_symlink() or not paths[0].is_file():
        raise ReviewABError("treatment must produce exactly one private gate audit")
    audit = _load_json(paths[0])
    required_fields = {
        "schema_version",
        "result",
        "review_exit_status",
        "review_stage",
        "context_id",
        "snapshot_digest",
        "pre_external_state_digest",
        "post_external_state_digest",
        "pre_sealed_context_digest",
        "post_sealed_context_digest",
        "required_experience_ids",
        "output_sha256",
        "ordinary_candidate_digest",
        "ordinary_review",
        "verification_review",
        "failure_reason",
    }
    if not isinstance(audit, dict) or set(audit) != required_fields:
        raise ReviewABError("treatment gate audit fields differ from contract")
    if audit.get("result") != "accepted" or audit.get("failure_reason") is not None:
        raise ReviewABError("treatment gate did not accept the review")
    expected_ids = sorted(expected_experience_ids)
    if (
        audit.get("schema_version") != 2
        or audit.get("review_exit_status") != 0
        or audit.get("review_stage") != "verification"
        or audit.get("context_id") != expected_context_id
        or audit.get("required_experience_ids") != expected_ids
        or audit.get("pre_external_state_digest")
        != audit.get("post_external_state_digest")
        or audit.get("pre_sealed_context_digest")
        != audit.get("post_sealed_context_digest")
    ):
        raise ReviewABError("treatment gate audit differs from the sealed review")
    ordinary = audit.get("ordinary_review")
    verification = audit.get("verification_review")
    stage_fields = {"exit_status", "output_size", "output_sha256"}
    if (
        not isinstance(ordinary, dict)
        or set(ordinary) != stage_fields
        or not isinstance(verification, dict)
        or set(verification) != stage_fields
        or ordinary.get("exit_status") != 0
        or verification.get("exit_status") != 0
        or ordinary.get("output_sha256") != audit.get("ordinary_candidate_digest")
        or verification.get("output_sha256") != audit.get("output_sha256")
        or any(
            isinstance(stage.get("output_size"), bool)
            or not isinstance(stage.get("output_size"), int)
            or stage["output_size"] < 0
            for stage in (ordinary, verification)
        )
    ):
        raise ReviewABError("treatment gate did not prove both review stages")
    digest_fields = (
        "context_id",
        "snapshot_digest",
        "pre_external_state_digest",
        "post_external_state_digest",
        "pre_sealed_context_digest",
        "post_sealed_context_digest",
        "output_sha256",
        "ordinary_candidate_digest",
    )
    digest_values = [audit.get(field) for field in digest_fields]
    digest_values.extend(
        (ordinary["output_sha256"], verification["output_sha256"])
    )
    if any(
        not isinstance(value, str)
        or len(value) != 64
        or any(character not in "0123456789abcdef" for character in value)
        for value in digest_values
    ):
        raise ReviewABError("treatment gate audit contains a malformed digest")
    return {
        "path": paths[0],
        "sha256": _digest_file(paths[0]),
        "audit": audit,
    }


def _copy_file(source: Path, destination: Path) -> None:
    if source.is_symlink() or not source.is_file():
        raise ReviewABError(f"control input must be a regular file: {source}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def _contract(root: Path, relative: str) -> dict[str, str]:
    path = root / relative
    return {"path": relative, "sha256": _digest_file(path)}


def prepare_treatment_control(
    *,
    repository_root: Path,
    output_root: Path,
    task: dict[str, Any],
    corpus_manifest: Path,
    sources: Path,
    intents: Path,
    experiences: Path,
) -> dict[str, Any]:
    if output_root.exists():
        raise ReviewABError("treatment control directory already exists")
    output_root.mkdir(parents=True, mode=0o700)
    for relative in CONTROL_FILES:
        _copy_file(repository_root / relative, output_root / relative)
    supplied = {
        "review-data/evaluation/source-manifest.json": corpus_manifest,
        "review-data/evaluation/review-sources.jsonl": sources,
        "review-knowledge/intent-ledger.jsonl": intents,
        "review-knowledge/experiences.json": experiences,
    }
    for relative, source in supplied.items():
        _copy_file(source, output_root / relative)
    shim = output_root / "skills/gcc-skill/helpers/gcc-review-codex-shim"
    shim.chmod(0o755)
    config = {
        "schema_version": 1,
        "overlay": _contract(
            output_root,
            "skills/gcc-skill/reference/gerrit-review-agent-overlay.md",
        ),
        "knowledge": {
            "corpus_manifest": _contract(
                output_root, "review-data/evaluation/source-manifest.json"
            ),
            "sources": _contract(
                output_root, "review-data/evaluation/review-sources.jsonl"
            ),
            "intent_ledger": _contract(
                output_root, "review-knowledge/intent-ledger.jsonl"
            ),
            "experience_base": _contract(
                output_root, "review-knowledge/experiences.json"
            ),
        },
        "schemas": {
            "intent_batch": _contract(
                output_root,
                "review-knowledge/schemas/intent-batch.schema.json",
            ),
            "experience_batch": _contract(
                output_root,
                "review-knowledge/schemas/experience-batch.schema.json",
            ),
        },
        "runtime": {
            "context_directory": ".humanize/gerrit-review",
            "optional_humanize_paths": [],
        },
        "retrieval": {
            "gerrit_base_url": "https://gerrit.hygon.cn",
            "mandatory_experience_ids": [],
            "limits": {
                "max_experiences": 8,
                "max_experiences_per_category": 3,
                "max_threads": 12,
                "max_threads_per_experience": 3,
                "max_threads_per_category": 4,
                "max_excerpt_chars": 1200,
            },
        },
        "target": {
            "project": task["project"],
            "change_number": task["change_number"],
        },
        "blocking": {
            "missing_evidence": True,
            "state_change": True,
            "acknowledgement": True,
        },
    }
    config_path = output_root / "review-config/gerrit-review-gate.json"
    _write_json(config_path, config)
    files = []
    for path in sorted(item for item in output_root.rglob("*") if item.is_file()):
        files.append(
            {
                "path": path.relative_to(output_root).as_posix(),
                "sha256": _digest_file(path),
                "mode": stat.S_IMODE(path.stat().st_mode),
            }
        )
    return {
        "root": output_root,
        "shim": shim,
        "config": config_path,
        "manifest": {
            "schema_version": 1,
            "kind": "review_ab_treatment_control",
            "task_id": task["task_id"],
            "files": files,
            "digest": _digest_bytes(_canonical_bytes(files)),
        },
    }


def _copy_task_tree(source: Path, destination: Path) -> None:
    if destination.exists():
        raise ReviewABError("arm repository already exists")

    def copy_file(source_name: str, destination_name: str) -> str:
        source_path = Path(source_name)
        relative = source_path.relative_to(source)
        if relative.parts and relative.parts[0] == ".git":
            return shutil.copy2(source_name, destination_name)
        os.link(source_name, destination_name)
        return destination_name

    try:
        shutil.copytree(
            source,
            destination,
            copy_function=copy_file,
            symlinks=True,
        )
    except OSError:
        shutil.rmtree(destination, ignore_errors=True)
        shutil.copytree(source, destination, symlinks=True)
    exclude = destination / ".git/info/exclude"
    with exclude.open("a", encoding="utf-8") as stream:
        stream.write("\n.humanize/\n")
    (destination / ".humanize").mkdir(mode=0o700)


def _prepare_codex_home(destination: Path, auth_source: Path) -> None:
    destination.mkdir(parents=True, mode=0o700)
    if auth_source.is_symlink() or not auth_source.is_file():
        raise ReviewABError("Codex auth source must be a regular file")
    auth = destination / "auth.json"
    shutil.copy2(auth_source, auth)
    auth.chmod(0o600)
    for name in ("models_cache.json", "version.json", "installation_id"):
        source = auth_source.parent / name
        if source.is_file() and not source.is_symlink():
            target = destination / name
            shutil.copy2(source, target)
            target.chmod(0o600)


def _safe_proxy_environment(environment: dict[str, str]) -> dict[str, str]:
    proxies: dict[str, str] = {}
    for name in ("http_proxy", "https_proxy"):
        value = environment.get(name)
        if not value:
            continue
        parsed = urlsplit(value)
        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or parsed.query
            or parsed.fragment
            or parsed.path not in {"", "/"}
        ):
            raise ReviewABError(f"{name} must be a credential-free HTTP proxy URL")
        proxies[name] = value
    return proxies


def _resolve_packaged_codex(codex: Path) -> tuple[Path, Path]:
    resolved = codex.resolve(strict=True)
    package_root = next(
        (
            parent
            for parent in resolved.parents
            if parent.name.startswith("codex-linux-") and (parent / "vendor").is_dir()
        ),
        None,
    )
    if package_root is None:
        raise ReviewABError("cannot determine the frozen native Codex package root")
    return package_root, resolved


def _process_tree(root_pid: int) -> set[int]:
    """Snapshot root_pid and all Linux descendants, including new sessions."""
    parents: dict[int, int] = {}
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit():
            continue
        try:
            status = (entry / "status").read_text(encoding="ascii")
        except (FileNotFoundError, PermissionError, ProcessLookupError):
            continue
        parent_line = next(
            (line for line in status.splitlines() if line.startswith("PPid:")), None
        )
        if parent_line is not None:
            parents[int(entry.name)] = int(parent_line.split()[1])

    result = {root_pid}
    while True:
        descendants = {pid for pid, parent in parents.items() if parent in result}
        expanded = result | descendants
        if expanded == result:
            return result
        result = expanded


def _signal_processes(processes: set[int], signal_number: signal.Signals) -> None:
    for pid in sorted(processes, reverse=True):
        try:
            os.kill(pid, signal_number)
        except ProcessLookupError:
            continue


def _run_process(
    command: Sequence[str],
    *,
    cwd: Path,
    environment: dict[str, str],
    timeout: int,
) -> tuple[int, bytes, bytes, bool]:
    """Run one arm without allowing descendants to retain captured pipes."""
    with tempfile.TemporaryFile() as stdout_file, tempfile.TemporaryFile() as stderr_file:
        process = subprocess.Popen(
            list(command),
            cwd=cwd,
            env=environment,
            stdin=subprocess.DEVNULL,
            stdout=stdout_file,
            stderr=stderr_file,
            start_new_session=True,
        )
        timed_out = False
        deadline = time.clock_gettime(time.CLOCK_BOOTTIME) + timeout
        while process.poll() is None:
            remaining = deadline - time.clock_gettime(time.CLOCK_BOOTTIME)
            if remaining <= 0:
                timed_out = True
                break
            time.sleep(min(0.2, remaining))
        if timed_out:
            timed_out = True
            processes = _process_tree(process.pid)
            _signal_processes(processes, signal.SIGTERM)
            try:
                process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                pass
            _signal_processes(processes | _process_tree(process.pid), signal.SIGKILL)
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired as exc:
                raise ReviewABError("timed-out review process could not be killed") from exc
            returncode = 124
        else:
            returncode = process.returncode
        stdout_file.seek(0)
        stderr_file.seek(0)
        return returncode, stdout_file.read(), stderr_file.read(), timed_out


def _run_arm(
    *,
    task: dict[str, Any],
    arm: str,
    repository: Path,
    command: Sequence[str],
    arguments: Sequence[str],
    environment: dict[str, str],
    timeout: int,
    output_directory: Path,
    expected_tree: dict[str, str],
    gate_runtime: Path | None,
) -> dict[str, Any]:
    if arm not in ARMS:
        raise ReviewABError("review arm is invalid")
    before = task_tree_identity(repository)
    if before != expected_tree:
        raise ReviewABError("arm task tree differs from its paired input")
    started = time.monotonic()
    returncode, stdout, stderr, timed_out = _run_process(
        command,
        cwd=repository,
        environment=environment,
        timeout=timeout,
    )
    elapsed_ms = round((time.monotonic() - started) * 1000)
    after = task_tree_identity(repository, allow_review_runtime=True)
    if after != expected_tree:
        raise ReviewABError("review arm changed the paired task tree")
    output_directory.mkdir(parents=True, exist_ok=True)
    stdout_path = output_directory / "review.txt"
    stderr_path = output_directory / "stderr.txt"
    stdout_path.write_bytes(stdout)
    stderr_path.write_bytes(stderr)
    context_path = repository / ".humanize/gerrit-review/context.json"
    context: dict[str, Any] | None = None
    if context_path.is_file():
        loaded = _load_json(context_path)
        if isinstance(loaded, dict):
            context = loaded
    context_markdown = repository / ".humanize/gerrit-review/context.md"
    gate_audit: dict[str, Any] | None = None
    if gate_runtime is not None:
        if context is None:
            raise ReviewABError("treatment did not generate a sealed review context")
        gate_audit = validate_treatment_audit(
            gate_runtime,
            expected_context_id=context.get("context_id"),
            expected_experience_ids=context.get("acknowledgement", {}).get(
                "required_experience_ids", []
            ),
        )
    elif context is not None:
        raise ReviewABError("baseline unexpectedly generated Gerrit review context")
    return {
        "task_id": task["task_id"],
        "arm": arm,
        "model": task["model"],
        "effort": task["effort"],
        "timeout_seconds": timeout,
        "tree_identity": expected_tree,
        "argument_sha256": _digest_bytes(_canonical_bytes(list(arguments))),
        "exit_code": returncode,
        "timed_out": timed_out,
        "elapsed_ms": elapsed_ms,
        "stdout_sha256": _digest_bytes(stdout),
        "stderr_sha256": _digest_bytes(stderr),
        "stdout_path": stdout_path.as_posix(),
        "stderr_path": stderr_path.as_posix(),
        "context_id": context.get("context_id") if context else None,
        "experience_ids": (
            context.get("acknowledgement", {}).get("required_experience_ids", [])
            if context
            else []
        ),
        "context_bytes": context_markdown.stat().st_size if context_markdown.is_file() else 0,
        "gate_accepted": gate_audit is not None,
        "gate_audit_sha256": gate_audit["sha256"] if gate_audit else None,
    }


def run_review_ab(
    *,
    tasks: Sequence[dict[str, Any]],
    repository_root: Path,
    output_dir: Path,
    codex: Path,
    auth_source: Path,
    corpus_manifest: Path,
    sources: Path,
    intents: Path,
    experiences: Path,
    model: str,
    effort: str,
    timeout: int,
    concurrency: int,
    seed: str,
    bwrap: Path = Path("/usr/bin/bwrap"),
) -> dict[str, Any]:
    output_dir = output_dir.resolve()
    repository_root = repository_root.resolve(strict=True)
    if output_dir.exists():
        raise ReviewABError("A/B output directory already exists")
    if not codex.is_absolute() or not codex.is_file() or not os.access(codex, os.X_OK):
        raise ReviewABError("Codex executable must be an absolute executable file")
    if not bwrap.is_absolute() or not bwrap.is_file() or not os.access(bwrap, os.X_OK):
        raise ReviewABError("Bubblewrap must be an absolute executable file")
    if timeout < 1 or concurrency < 1 or not seed:
        raise ReviewABError("timeout, concurrency, and seed are invalid")
    package_root, package_binary = _resolve_packaged_codex(codex)
    proxy_environment = _safe_proxy_environment(dict(os.environ))
    arguments = review_arguments(model, effort)
    output_dir.mkdir(parents=True, mode=0o700)
    jobs: list[dict[str, Any]] = []
    task_records: list[dict[str, Any]] = []
    for task_value in tasks:
        task = dict(task_value)
        task["model"] = model
        task["effort"] = effort
        identity = task_tree_identity(task["repository"])
        task_root = output_dir / "tasks" / task["task_id"]
        control = prepare_treatment_control(
            repository_root=repository_root,
            output_root=task_root / "treatment-control",
            task=task,
            corpus_manifest=corpus_manifest,
            sources=sources,
            intents=intents,
            experiences=experiences,
        )
        ordered_arms = sorted(
            ARMS,
            key=lambda arm: (
                hashlib.sha256(f"{seed}\0{task['task_id']}\0{arm}".encode()).hexdigest(),
                arm,
            ),
        )
        task_records.append(
            {
                "task_id": task["task_id"],
                "project": task["project"],
                "change_number": task["change_number"],
                "tree_identity": identity,
                "arm_order": ordered_arms,
                "control_digest": control["manifest"]["digest"],
            }
        )
        for arm in ordered_arms:
            arm_root = task_root / arm
            repository = arm_root / "repository"
            _copy_task_tree(task["repository"], repository)
            home = arm_root / "codex-home"
            _prepare_codex_home(home, auth_source)
            runtime = arm_root / "xdg-runtime"
            runtime.mkdir(mode=0o700)
            arm_control = control if arm == "treatment" else None
            command = review_sandbox_arguments(
                bwrap=bwrap,
                package_root=package_root,
                package_binary=package_binary,
                repository=repository,
                codex_home=home,
                runtime_directory=runtime,
                review_arguments=arguments,
                treatment_control=arm_control,
                proxy_environment=proxy_environment,
            )
            jobs.append(
                {
                    "task": task,
                    "arm": arm,
                    "repository": repository,
                    "command": command,
                    "arguments": arguments,
                    "environment": {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"},
                    "timeout": timeout,
                    "output_directory": arm_root,
                    "expected_tree": identity,
                    "gate_runtime": runtime if arm == "treatment" else None,
                }
            )

    results: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as executor:
        futures = [executor.submit(_run_arm, **job) for job in jobs]
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())
    ordered_results = sorted(results, key=lambda item: (item["task_id"], item["arm"]))
    manifest = {
        "schema_version": SCHEMA_VERSION,
        "kind": "review_ab_run",
        "model": model,
        "effort": effort,
        "timeout_seconds": timeout,
        "seed": seed,
        "arguments": arguments,
        "argument_sha256": _digest_bytes(_canonical_bytes(arguments)),
        "codex_sha256": _digest_file(package_binary),
        "bwrap_sha256": _digest_file(bwrap),
        "task_count": len(task_records),
        "arm_count": len(ordered_results),
        "tasks": sorted(task_records, key=lambda item: item["task_id"]),
        "results": ordered_results,
    }
    manifest["manifest_digest"] = _digest_bytes(_canonical_bytes(manifest))
    _write_json(output_dir / "run-manifest.json", manifest)
    return manifest


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tasks", type=Path, required=True)
    parser.add_argument("--tasks-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--codex", type=Path, required=True)
    parser.add_argument("--bwrap", type=Path, default=Path("/usr/bin/bwrap"))
    parser.add_argument("--auth", type=Path, required=True)
    parser.add_argument("--corpus-manifest", type=Path, required=True)
    parser.add_argument("--sources", type=Path, required=True)
    parser.add_argument("--intents", type=Path, required=True)
    parser.add_argument("--experiences", type=Path, required=True)
    parser.add_argument("--model", default="gpt-5.6-sol")
    parser.add_argument("--effort", default="max")
    parser.add_argument("--timeout", type=int, default=1800)
    parser.add_argument("--concurrency", type=int, default=4)
    parser.add_argument("--seed", required=True)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        tasks = load_tasks(args.tasks, args.tasks_root)
        result = run_review_ab(
            tasks=tasks,
            repository_root=Path(__file__).resolve().parents[1],
            output_dir=args.output_dir,
            codex=args.codex.resolve(strict=True),
            auth_source=args.auth.resolve(strict=True),
            corpus_manifest=args.corpus_manifest.resolve(strict=True),
            sources=args.sources.resolve(strict=True),
            intents=args.intents.resolve(strict=True),
            experiences=args.experiences.resolve(strict=True),
            model=args.model,
            effort=args.effort,
            timeout=args.timeout,
            concurrency=args.concurrency,
            seed=args.seed,
            bwrap=args.bwrap,
        )
    except (OSError, ReviewABError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=True, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
