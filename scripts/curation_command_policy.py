#!/usr/bin/env python3
"""Recognize the narrow read-only shell commands allowed during curation."""

from __future__ import annotations

import json
import re
import shlex
from pathlib import Path
from typing import AbstractSet


_SED_LINE_PRINT_RE = re.compile(r"^(?:[0-9]+|\$)(?:,(?:[0-9]+|\$))?p$")
_SED_LINE_COUNT_RE = re.compile(r"^(?:[0-9]+|\$)=$")
_SED_PATTERN_PRINT_RE = re.compile(r"^/(?:\\.|[^/\n])*/p$")
_JQ_VARIABLE_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_JQ_FORBIDDEN_FILTER_RE = re.compile(
    r"(?:\$(?:ENV)\b|\b(?:env|import|include|input|inputs|module)\b)"
)
_JQ_READ_FLAGS = frozenset(
    {
        "-M",
        "-R",
        "-S",
        "-a",
        "-c",
        "-e",
        "-j",
        "-r",
        "-s",
        "--ascii-output",
        "--compact-output",
        "--exit-status",
        "--join-output",
        "--monochrome-output",
        "--raw-input",
        "--raw-output",
        "--slurp",
        "--sort-keys",
    }
)


def _split_shell_commands(command: object) -> list[list[str]] | None:
    if not isinstance(command, str) or not command.strip():
        return None
    try:
        outer = shlex.split(command, posix=True)
    except ValueError:
        return None
    if (
        len(outer) != 3
        or Path(outer[0]).name != "zsh"
        or outer[1] not in {"-c", "-lc"}
    ):
        return None
    program = outer[2]
    if "$(" in program or "`" in program:
        return None
    lexer = shlex.shlex(program, posix=True, punctuation_chars=";&|><")
    lexer.whitespace_split = True
    lexer.commenters = ""
    try:
        tokens = list(lexer)
    except ValueError:
        return None
    commands: list[list[str]] = [[]]
    for token in tokens:
        if token in {";", "&&"}:
            if not commands[-1]:
                return None
            commands.append([])
        elif token in {"&", "|", "||", ">", ">>", "<", "<<"}:
            return None
        else:
            commands[-1].append(token)
    if not commands[-1]:
        return None
    return commands


def _is_safe_sed(arguments: list[str], allowed_files: AbstractSet[str]) -> bool:
    if len(arguments) != 4 or arguments[1] not in {
        "-n",
        "--quiet",
        "--silent",
    }:
        return False
    script, filename = arguments[2:]
    if filename not in allowed_files:
        return False
    return bool(
        _SED_LINE_PRINT_RE.fullmatch(script)
        or _SED_LINE_COUNT_RE.fullmatch(script)
        or _SED_PATTERN_PRINT_RE.fullmatch(script)
    )


def _is_safe_jq(arguments: list[str], allowed_files: AbstractSet[str]) -> bool:
    index = 1
    while index < len(arguments):
        argument = arguments[index]
        if argument in _JQ_READ_FLAGS:
            index += 1
            continue
        if argument in {"--arg", "--argjson"}:
            if index + 2 >= len(arguments):
                return False
            name, value = arguments[index + 1 : index + 3]
            if _JQ_VARIABLE_RE.fullmatch(name) is None:
                return False
            if argument == "--argjson":
                try:
                    json.loads(value)
                except json.JSONDecodeError:
                    return False
            index += 3
            continue
        if argument == "--":
            index += 1
        break
    if index >= len(arguments):
        return False
    jq_filter = arguments[index]
    if not jq_filter or _JQ_FORBIDDEN_FILTER_RE.search(jq_filter):
        return False
    files = arguments[index + 1 :]
    return bool(files) and all(filename in allowed_files for filename in files)


def is_allowed_curation_read_command(
    command: object, *, allowed_files: AbstractSet[str]
) -> bool:
    """Allow bounded sed prints and jq queries over an exact local file set."""
    if not allowed_files or any(Path(name).name != name for name in allowed_files):
        raise ValueError("allowed curation filenames must be safe basenames")
    commands = _split_shell_commands(command)
    if commands is None:
        return False
    for arguments in commands:
        program = Path(arguments[0]).name
        if program == "sed":
            allowed = _is_safe_sed(arguments, allowed_files)
        elif program == "jq":
            allowed = _is_safe_jq(arguments, allowed_files)
        else:
            allowed = False
        if not allowed:
            return False
    return True


__all__ = ["is_allowed_curation_read_command"]
