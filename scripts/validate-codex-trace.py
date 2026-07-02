#!/usr/bin/env python3
"""Validate Codex JSONL traces using actual command execution events."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


def load_command_events(path: Path) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError as exc:
            raise SystemExit(f"{path}:{lineno}: invalid JSON: {exc}") from exc
        item = event.get("item") or {}
        if event.get("type") == "item.completed" and item.get("type") == "command_execution":
            events.append(item)
    return events


def has_match(pattern: str, values: list[str]) -> bool:
    regex = re.compile(pattern, re.MULTILINE | re.DOTALL)
    return any(regex.search(value) for value in values)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path, help="Codex --json JSONL trace")
    parser.add_argument(
        "--require-command",
        action="append",
        default=[],
        metavar="REGEX",
        help="Require at least one completed command_execution.command to match REGEX",
    )
    parser.add_argument(
        "--require-output",
        action="append",
        default=[],
        metavar="REGEX",
        help="Require at least one completed command_execution.aggregated_output to match REGEX",
    )
    args = parser.parse_args(argv)

    events = load_command_events(args.trace)
    commands = [str(event.get("command") or "") for event in events]
    outputs = [str(event.get("aggregated_output") or "") for event in events]

    errors: list[str] = []
    for pattern in args.require_command:
        if not has_match(pattern, commands):
            errors.append(f"missing required command: {pattern}")
    for pattern in args.require_output:
        if not has_match(pattern, outputs):
            errors.append(f"missing required output: {pattern}")

    if errors:
        print("FAIL codex trace")
        for error in errors:
            print(f"- {error}")
        print(f"- completed command executions: {len(events)}")
        return 1

    print("PASS codex trace")
    print(f"- completed command executions: {len(events)}")
    print(f"- required commands: {len(args.require_command)}")
    print(f"- required outputs: {len(args.require_output)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
