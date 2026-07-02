#!/usr/bin/env python3
"""Validate a real GCCWiki Codex-session trace against a task case.

This validator is intentionally stricter than a generic regex check. A real task
test must prove from command_execution events that the agent actually read the
skill/navigation/scripts/pages and produced the expected draft or triage file.
Final-answer claims do not count.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CASES = ROOT / "skills" / "gccwiki" / "eval" / "real-session-tasks.yaml"


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise SystemExit(f"{path}:{lineno}: invalid JSON: {exc}") from exc
    return events


def command_events(events: list[dict[str, Any]]) -> list[dict[str, str]]:
    commands: list[dict[str, str]] = []
    for event in events:
        item = event.get("item") or {}
        if event.get("type") != "item.completed" or item.get("type") != "command_execution":
            continue
        commands.append(
            {
                "command": str(item.get("command") or ""),
                "output": str(item.get("aggregated_output") or ""),
                "exit_code": str(item.get("exit_code") if item.get("exit_code") is not None else ""),
            }
        )
    return commands


def load_case(cases_path: Path, case_id: str) -> dict[str, Any]:
    data = yaml.safe_load(cases_path.read_text(encoding="utf-8")) or {}
    for case in data.get("cases", []):
        if case.get("id") == case_id:
            return case
    raise SystemExit(f"case not found: {case_id}")


def any_match(pattern: str, values: list[str]) -> bool:
    regex = re.compile(pattern, re.IGNORECASE | re.MULTILINE | re.DOTALL)
    return any(regex.search(value) for value in values)


def page_patterns(page_id: str) -> list[str]:
    suffix = page_id.split("-", 1)[-1]
    suffix_path = suffix.replace("-", r"[-_/]")
    return [
        rf"\b{re.escape(page_id)}\b",
        rf"wiki/.*/{suffix_path}\.md",
    ]


def script_pattern(script_name: str) -> str:
    return rf"(?:^|/|\$GCCWIKI/scripts/){re.escape(script_name)}(?:\s|$|['\"])"


def validate_trace(case: dict[str, Any], trace: Path) -> list[str]:
    events = command_events(load_jsonl(trace))
    commands = [event["command"] for event in events]
    outputs = [event["output"] for event in events]
    joined_commands = "\n".join(commands)
    joined_outputs = "\n".join(outputs)
    joined_all = joined_commands + "\n" + joined_outputs

    errors: list[str] = []
    if not events:
        return ["trace has no completed command_execution events"]

    required_command_patterns = [
        r"gccwiki/SKILL\.md",
        r"gcc-skill/SKILL\.md",
    ]
    for pattern in required_command_patterns:
        if not any_match(pattern, commands):
            errors.append(f"missing command evidence for {pattern}")

    expected_navigation = case.get("expected_navigation", []) or []
    if isinstance(expected_navigation, list):
        required_navigation = expected_navigation
        any_navigation: list[str] = []
    else:
        required_navigation = expected_navigation.get("required", []) or []
        any_navigation = expected_navigation.get("any", []) or []

    for nav in required_navigation:
        nav_regex = re.escape(nav).replace(r"\.md", r"\.md")
        if not any_match(nav_regex, commands):
            errors.append(f"missing navigation read: {nav}")
    if any_navigation:
        if not any(any_match(re.escape(nav), commands) for nav in any_navigation):
            errors.append(f"missing at least one navigation read from: {', '.join(any_navigation)}")

    scripts = case.get("expected_scripts", {}) or {}
    for script in scripts.get("required", []) or []:
        if not any_match(script_pattern(script), commands):
            errors.append(f"missing required script invocation: {script}")

    any_scripts = scripts.get("any", []) or []
    if any_scripts and not any(any_match(script_pattern(script), commands) for script in any_scripts):
        errors.append(f"missing at least one script invocation from: {', '.join(any_scripts)}")

    if not (
        any_match(r"get_page\.py", commands)
        or any_match(r"wiki/.+\.md", commands)
        or any_match(r"wiki/.+\.md", outputs)
    ):
        errors.append("missing wiki page body read via get_page.py or direct file read")

    for page_id in case.get("expected_pages", []) or []:
        if not any(any_match(pattern, [joined_all]) for pattern in page_patterns(page_id)):
            errors.append(f"missing expected page evidence: {page_id}")

    for output_path in case.get("expected_outputs", []) or []:
        output_regex = re.escape(output_path)
        if not any(
            event["exit_code"] == "0" and any_match(output_regex, [event["command"]])
            for event in events
        ):
            errors.append(f"missing expected output artifact command: {output_path}")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path, help="Codex --json JSONL trace")
    parser.add_argument("--case", required=True, help="Case id from real-session-tasks.yaml")
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES, help="Real session task YAML")
    args = parser.parse_args(argv)

    case = load_case(args.cases, args.case)
    errors = validate_trace(case, args.trace)
    if errors:
        print("FAIL gccwiki real task trace")
        print(f"- case: {args.case}")
        for error in errors:
            print(f"- {error}")
        return 1

    print("PASS gccwiki real task trace")
    print(f"- case: {args.case}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
