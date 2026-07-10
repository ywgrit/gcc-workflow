#!/usr/bin/env python3
"""Export private review data for the approved Hygon GCC projects."""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.gerrit_review_lib import GerritClient, GerritError


SCHEMA_VERSION = 1
ALLOWED_PROJECTS = ("hgcc", "hgcc-plugin")
FORBIDDEN_AUTH_FIELDS = {
    "access_token",
    "authorization",
    "cookie",
    "gerrit_cookie",
    "http_password",
    "refresh_token",
}
DETAIL_OPTIONS = ("ALL_REVISIONS", "MESSAGES", "DETAILED_ACCOUNTS")


class ExportError(RuntimeError):
    """The requested export violates its schema or project boundary."""


def utc_now() -> str:
    return (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def atomic_write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, ensure_ascii=False, indent=2, sort_keys=True)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise


def change_list_path(project: str, page_size: int, start: int) -> str:
    query = urllib.parse.urlencode(
        [("q", f"project:{project}"), ("n", page_size), ("S", start)]
    )
    return f"/changes/?{query}"


def list_project_changes(client: Any, project: str, page_size: int) -> list[dict[str, Any]]:
    if project not in ALLOWED_PROJECTS:
        raise ExportError(f"project is outside the approved export boundary: {project}")
    if page_size < 1:
        raise ValueError("page_size must be at least 1")

    changes: list[dict[str, Any]] = []
    start = 0
    while True:
        page = client.get_json(change_list_path(project, page_size, start))
        if not isinstance(page, list):
            raise ExportError(f"Gerrit change query for {project} did not return a list")
        for change in page:
            if not isinstance(change, dict) or change.get("project") != project:
                raise ExportError(f"Gerrit query returned a change outside project {project}")
            changes.append(change)

        more = bool(page and page[-1].get("_more_changes"))
        if not more:
            break
        if not page:
            raise ExportError(f"Gerrit pagination stalled for project {project}")
        start += len(page)
    return changes


def detail_path(change_number: int) -> str:
    options = urllib.parse.urlencode([("o", option) for option in DETAIL_OPTIONS])
    return f"/changes/{change_number}/detail?{options}"


def count_grouped_comments(grouped: object) -> int:
    if not isinstance(grouped, dict):
        return 0
    return sum(len(items) for items in grouped.values() if isinstance(items, list))


def collect_change_bundle(
    client: Any,
    change: dict[str, Any],
    *,
    now: Any = utc_now,
) -> dict[str, Any]:
    number = change.get("_number")
    if not isinstance(number, int):
        raise ExportError("change is missing an integer _number")
    detail = client.get_json(detail_path(number))
    comments = client.get_json(f"/changes/{number}/comments")
    robot_comments = client.get_json(f"/changes/{number}/robotcomments")
    return {
        "schema_version": SCHEMA_VERSION,
        "exported_at": now(),
        "change": change,
        "detail": detail,
        "comments": comments,
        "robot_comments": robot_comments,
    }


def bundle_path(output: Path, change: dict[str, Any]) -> Path:
    return output / "raw" / str(change["project"]) / f"{change['_number']}.json"


def bundle_is_current(path: Path, change: dict[str, Any]) -> bool:
    try:
        bundle = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    stored = bundle.get("change", {})
    return bool(
        bundle.get("schema_version") == SCHEMA_VERSION
        and stored.get("_number") == change.get("_number")
        and stored.get("project") == change.get("project")
        and stored.get("updated") == change.get("updated")
        and isinstance(bundle.get("detail"), dict)
        and isinstance(bundle.get("comments"), dict)
        and isinstance(bundle.get("robot_comments"), dict)
    )


def safe_failure(change: dict[str, Any], exc: BaseException) -> dict[str, object]:
    message = str(exc) if isinstance(exc, (GerritError, ExportError)) else "unexpected export error"
    return {
        "project": change.get("project"),
        "change_number": change.get("_number"),
        "error_type": type(exc).__name__,
        "message": message,
    }


def listed_change(change: dict[str, Any]) -> dict[str, object]:
    return {
        "project": str(change["project"]),
        "change_number": int(change["_number"]),
        "updated": str(change.get("updated", "")),
        "reported_inline_comments": int(change.get("total_comment_count") or 0),
    }


def export_projects(
    client: Any,
    projects: list[str] | tuple[str, ...],
    output: Path,
    *,
    page_size: int = 500,
    workers: int = 4,
    resume: bool = True,
    now: Any = utc_now,
    base_url: str = "",
) -> dict[str, Any]:
    if workers < 1:
        raise ValueError("workers must be at least 1")
    if not projects:
        raise ValueError("at least one project is required")
    if len(set(projects)) != len(projects):
        raise ValueError("projects must not contain duplicates")

    started_at = now()
    changes: list[dict[str, Any]] = []
    project_counts: dict[str, dict[str, int]] = {}
    seen_numbers: set[int] = set()
    for project in projects:
        project_changes = list_project_changes(client, project, page_size)
        project_counts[project] = {
            "expected": len(project_changes),
            "completed": 0,
            "failed": 0,
        }
        for change in project_changes:
            number = change["_number"]
            if number in seen_numbers:
                raise ExportError(f"duplicate Gerrit change number in listing: {number}")
            seen_numbers.add(number)
            changes.append(change)

    completed: list[dict[str, Any]] = []
    pending: list[dict[str, Any]] = []
    resumed_changes = 0
    for change in changes:
        path = bundle_path(output, change)
        if resume and bundle_is_current(path, change):
            completed.append(json.loads(path.read_text(encoding="utf-8")))
            resumed_changes += 1
        else:
            pending.append(change)

    failures: list[dict[str, object]] = []
    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = {
            executor.submit(collect_change_bundle, client, change, now=now): change
            for change in pending
        }
        for future in as_completed(futures):
            change = futures[future]
            try:
                bundle = future.result()
                atomic_write_json(bundle_path(output, change), bundle)
                completed.append(bundle)
            except BaseException as exc:
                failures.append(safe_failure(change, exc))

    endpoint_counts = {
        "review_messages": 0,
        "inline_comments": 0,
        "robot_comments": 0,
        "reported_inline_comments": sum(
            int(change.get("total_comment_count") or 0) for change in changes
        ),
    }
    for bundle in completed:
        detail = bundle.get("detail", {})
        messages = detail.get("messages", []) if isinstance(detail, dict) else []
        endpoint_counts["review_messages"] += len(messages) if isinstance(messages, list) else 0
        endpoint_counts["inline_comments"] += count_grouped_comments(bundle.get("comments"))
        endpoint_counts["robot_comments"] += count_grouped_comments(
            bundle.get("robot_comments")
        )
        project = str(bundle["change"]["project"])
        project_counts[project]["completed"] += 1
    for failure in failures:
        project_counts[str(failure["project"])]["failed"] += 1

    failures.sort(key=lambda item: (str(item["project"]), int(item["change_number"])))
    manifest: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "base_url": base_url.rstrip("/"),
        "projects": list(projects),
        "started_at": started_at,
        "completed_at": now(),
        "expected_changes": len(changes),
        "completed_changes": len(completed),
        "resumed_changes": resumed_changes,
        "failed_changes": failures,
        "listed_changes": [listed_change(change) for change in changes],
        "project_counts": project_counts,
        "endpoint_counts": endpoint_counts,
    }
    atomic_write_json(output / "export-manifest.json", manifest)
    return manifest


def validation_error(
    code: str,
    message: str,
    *,
    project: object | None = None,
    change_number: object | None = None,
) -> dict[str, object]:
    error: dict[str, object] = {"code": code, "message": message}
    if project is not None:
        error["project"] = project
    if change_number is not None:
        error["change_number"] = change_number
    return error


def contains_authentication_field(value: object) -> bool:
    if isinstance(value, dict):
        for key, child in value.items():
            normalized = str(key).strip().lower().replace("-", "_")
            if normalized in FORBIDDEN_AUTH_FIELDS:
                return True
            if contains_authentication_field(child):
                return True
    elif isinstance(value, list):
        return any(contains_authentication_field(child) for child in value)
    return False


def validate_export(output: Path) -> dict[str, Any]:
    errors: list[dict[str, object]] = []
    manifest_path = output / "export-manifest.json"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {
            "valid": False,
            "errors": [validation_error("missing_manifest", "export manifest is missing")],
            "bundle_count": 0,
            "inline_comments": 0,
        }
    except json.JSONDecodeError:
        return {
            "valid": False,
            "errors": [validation_error("malformed_manifest", "export manifest is invalid JSON")],
            "bundle_count": 0,
            "inline_comments": 0,
        }

    if contains_authentication_field(manifest):
        errors.append(
            validation_error(
                "credential_material",
                "export manifest contains a forbidden authentication field",
            )
        )

    listed = manifest.get("listed_changes")
    if not isinstance(listed, list):
        listed = []
        errors.append(
            validation_error("missing_change_list", "manifest has no listed_changes array")
        )

    seen: set[tuple[object, object]] = set()
    expected_paths: set[Path] = set()
    bundle_count = 0
    inline_comments = 0
    for item in listed:
        if not isinstance(item, dict):
            errors.append(validation_error("invalid_change", "manifest change is not an object"))
            continue
        project = item.get("project")
        number = item.get("change_number")
        key = (project, number)
        if key in seen:
            errors.append(
                validation_error(
                    "duplicate_change",
                    "manifest contains the same change more than once",
                    project=project,
                    change_number=number,
                )
            )
            continue
        seen.add(key)

        if project not in ALLOWED_PROJECTS or not isinstance(number, int):
            errors.append(
                validation_error(
                    "invalid_change",
                    "manifest change identity is outside the approved schema",
                    project=project,
                    change_number=number,
                )
            )
            continue
        path = output / "raw" / project / f"{number}.json"
        expected_paths.add(path)
        if not path.is_file():
            errors.append(
                validation_error(
                    "missing_bundle",
                    "change bundle is missing",
                    project=project,
                    change_number=number,
                )
            )
            continue
        try:
            bundle = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            errors.append(
                validation_error(
                    "malformed_bundle",
                    "change bundle is not readable JSON",
                    project=project,
                    change_number=number,
                )
            )
            continue

        if contains_authentication_field(bundle):
            errors.append(
                validation_error(
                    "credential_material",
                    "change bundle contains a forbidden authentication field",
                    project=project,
                    change_number=number,
                )
            )

        change = bundle.get("change", {})
        if (
            bundle.get("schema_version") != SCHEMA_VERSION
            or change.get("project") != project
            or change.get("_number") != number
            or change.get("updated") != item.get("updated")
            or not isinstance(bundle.get("detail"), dict)
            or not isinstance(bundle.get("comments"), dict)
            or not isinstance(bundle.get("robot_comments"), dict)
        ):
            errors.append(
                validation_error(
                    "invalid_bundle",
                    "change bundle does not match the manifest or endpoint schema",
                    project=project,
                    change_number=number,
                )
            )
            continue

        bundle_count += 1
        actual_comments = count_grouped_comments(bundle["comments"])
        inline_comments += actual_comments
        reported_comments = int(item.get("reported_inline_comments") or 0)
        if actual_comments != reported_comments:
            errors.append(
                validation_error(
                    "comment_count_mismatch",
                    f"bundle has {actual_comments} comments; listing reported {reported_comments}",
                    project=project,
                    change_number=number,
                )
            )

    raw_root = output / "raw"
    actual_paths = set(raw_root.glob("*/*.json")) if raw_root.is_dir() else set()
    for unexpected in sorted(actual_paths - expected_paths):
        errors.append(
            validation_error(
                "unexpected_bundle",
                f"bundle is not present in the current manifest: {unexpected.relative_to(output)}",
            )
        )

    if manifest.get("failed_changes"):
        errors.append(
            validation_error("failed_changes", "manifest contains failed change exports")
        )
    if manifest.get("expected_changes") != len(listed):
        errors.append(
            validation_error(
                "manifest_count_mismatch",
                "expected_changes does not match listed_changes",
            )
        )
    if manifest.get("completed_changes") != bundle_count:
        errors.append(
            validation_error(
                "completed_count_mismatch",
                "completed_changes does not match valid bundle count",
            )
        )

    return {
        "valid": not errors,
        "errors": errors,
        "listed_changes": len(listed),
        "bundle_count": bundle_count,
        "inline_comments": inline_comments,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Export private Gerrit reviews for hgcc and hgcc-plugin"
    )
    parser.add_argument("--base-url", default="https://gerrit.hygon.cn")
    parser.add_argument("--project", action="append", choices=ALLOWED_PROJECTS)
    parser.add_argument("--output", type=Path, default=Path("review-data"))
    parser.add_argument("--page-size", type=int, default=500)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--no-resume", action="store_true")
    parser.add_argument("--validate-only", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.validate_only:
        report = validate_export(args.output)
        print(json.dumps(report, ensure_ascii=False))
        return 0 if report["valid"] else 1

    cookie = os.environ.get("GERRIT_COOKIE", "")
    client = GerritClient(args.base_url, cookie)
    projects = args.project or list(ALLOWED_PROJECTS)
    manifest = export_projects(
        client,
        projects,
        args.output,
        page_size=args.page_size,
        workers=args.workers,
        resume=not args.no_resume,
        base_url=args.base_url,
    )
    print(
        json.dumps(
            {
                "expected_changes": manifest["expected_changes"],
                "completed_changes": manifest["completed_changes"],
                "failed_changes": len(manifest["failed_changes"]),
                "endpoint_counts": manifest["endpoint_counts"],
            },
            ensure_ascii=False,
        )
    )
    return 0 if not manifest["failed_changes"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
