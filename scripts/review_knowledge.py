#!/usr/bin/env python3
"""Validate canonical Gerrit review intents and experience cards."""

from __future__ import annotations

import datetime
import math
import re
from typing import Any


# These are the only closed vocabularies defined by the approved design.
INTENT_DISPOSITIONS = frozenset(
    {"mapped", "unresolvable_context", "ambiguous_pending_context"}
)
EXPERIENCE_KINDS = frozenset(
    {"invariant", "heuristic", "taste", "smell", "review_question", "case_lesson"}
)
GENERALITIES = frozenset(
    {"cross_cutting", "gcc_domain", "subsystem", "case_specific"}
)
LIFECYCLE_STATUSES = frozenset({"draft", "active", "conflicted", "retired"})
APPLICABILITY_LANGUAGES = frozenset(
    {
        "c",
        "c++",
        "cmake",
        "commit-message",
        "gcc-option",
        "make",
        "markdown",
        "none",
        "python",
        "shell",
        "text",
    }
)
APPLICABILITY_IR_DOMAINS = frozenset(
    {
        "CFG",
        "CONFIGURE",
        "DIAGNOSTICS",
        "GIMPLE",
        "IPA",
        "LOOP",
        "LTO",
        "NONE",
        "PHI",
        "RTL",
        "SSA",
        "TARGET",
        "TESTSUITE",
    }
)
APPLICABILITY_CHANGE_KINDS = frozenset(
    {
        "build",
        "commit_message",
        "delete_file",
        "documentation",
        "file_mode",
        "implementation",
        "interface",
        "new_file",
        "option",
        "rename",
        "script",
        "test",
    }
)
SPECIAL_REVIEW_PATHS = frozenset({"/COMMIT_MSG", "/PATCHSET_LEVEL"})
UNIVERSAL_REVIEW_PATHS = frozenset({"*", "**", "**/*", "*.*", "**/*.*"})

_INTENT_SOURCE_FIELDS = frozenset(
    {
        "intent_id",
        "source_kind",
        "project",
        "change_number",
        "root_id",
        "patch_set",
        "file",
        "line",
        "context_ref",
    }
)
_INTENT_DISPOSITION_FIELDS = frozenset(
    {"ambiguity", "disposition", "experience_ids", "conflicting_intent_ids"}
)
_MAPPED_INTENT_SEMANTIC_FIELDS = frozenset(
    {
        "concern",
        "reviewer_intent",
        "desired_quality",
        "rationale",
        "applicability",
        "strength",
        "outcome",
    }
)
_MAPPED_INTENT_FIELDS = (
    _INTENT_SOURCE_FIELDS
    | _INTENT_DISPOSITION_FIELDS
    | _MAPPED_INTENT_SEMANTIC_FIELDS
)
_UNRESOLVABLE_INTENT_FIELDS = (
    _INTENT_SOURCE_FIELDS
    | _INTENT_DISPOSITION_FIELDS
    | frozenset({"unresolvable_evidence"})
)
_PENDING_INTENT_FIELDS = _INTENT_SOURCE_FIELDS | _INTENT_DISPOSITION_FIELDS

_EXPERIENCE_BASE_FIELDS = frozenset(
    {
        "id",
        "title",
        "category",
        "kind",
        "generality",
        "scope",
        "confidence",
        "enforcement",
        "status",
        "source_intents",
        "related_ids",
        "conflicts",
    }
)
_CANONICAL_JUDGMENT_FIELDS = frozenset(
    {
        "reviewer_intent",
        "desired_quality",
        "statement",
        "rationale",
        "applicability",
        "checks",
        "counterexamples",
        "taste_dimensions",
        "examples",
        "verification",
    }
)
_ALL_EXPERIENCE_FIELDS = _EXPERIENCE_BASE_FIELDS | _CANONICAL_JUDGMENT_FIELDS

_APPLICABILITY_FIELDS = frozenset(
    {"paths", "languages", "ir", "keywords", "change_kinds"}
)
_EXAMPLE_FIELDS = frozenset({"positive", "negative_near_miss"})
_VERIFICATION_FIELDS = frozenset(
    {"current_source", "authoritative_sources", "last_verified"}
)

# Shared with both JSON Schemas: the union of Python's whitespace characters
# and ECMAScript whitespace, expressed explicitly so engine shorthands cannot
# disagree (notably for U+0085 and U+FEFF).
_NONBLANK_STRING_PATTERN = re.compile(
    r"[^\u0009-\u000D\u001C-\u0020\u0085\u00A0\u1680"
    r"\u2000-\u200A\u2028-\u2029\u202F\u205F\u3000\uFEFF]"
)
_MAX_DIAGNOSTIC_VALUE_LENGTH = 160


def _is_nonblank_string(value: object) -> bool:
    return (
        isinstance(value, str)
        and _NONBLANK_STRING_PATTERN.search(value) is not None
    )


class KnowledgeValidationError(ValueError):
    """A review-knowledge record violates the canonical contract."""


def _format_diagnostic_value(value: object) -> str:
    rendered = ascii(value).encode("ascii", "backslashreplace").decode("ascii")
    suffix = "...<truncated>"
    if len(rendered) > _MAX_DIAGNOSTIC_VALUE_LENGTH:
        rendered = rendered[
            : _MAX_DIAGNOSTIC_VALUE_LENGTH - len(suffix)
        ] + suffix
    return rendered


def _record_label(kind: str, line: int, record: object) -> str:
    if isinstance(record, dict):
        id_field = "intent_id" if kind == "intent" else "id"
        record_id = record.get(id_field)
        if _is_nonblank_string(record_id):
            return (
                f"{kind} {_format_diagnostic_value(record_id)} "
                f"(JSONL line {line})"
            )
    return f"{kind} JSONL line {line}"


def _fail(label: str, message: str) -> None:
    raise KnowledgeValidationError(f"{label}: {message}")


def _require_object(value: object, label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        _fail(label, "must be an object")
    return value


def _require_exact_fields(
    record: dict[str, Any], required: frozenset[str], label: str
) -> None:
    missing = sorted(required - record.keys())
    if missing:
        _fail(label, f"missing required field(s): {', '.join(missing)}")
    unexpected = sorted(
        record.keys() - required, key=_format_diagnostic_value
    )
    if unexpected:
        _fail(
            label,
            "unexpected field(s): "
            f"{_format_diagnostic_value(unexpected)}",
        )


def _require_allowed_fields(
    record: dict[str, Any],
    required: frozenset[str],
    allowed: frozenset[str],
    label: str,
) -> None:
    missing = sorted(required - record.keys())
    if missing:
        _fail(label, f"missing required field(s): {', '.join(missing)}")
    unexpected = sorted(
        record.keys() - allowed, key=_format_diagnostic_value
    )
    if unexpected:
        _fail(
            label,
            "unexpected field(s): "
            f"{_format_diagnostic_value(unexpected)}",
        )


def _require_nonempty_string(value: object, field: str, label: str) -> str:
    if not _is_nonblank_string(value):
        _fail(label, f"field '{field}' must be a nonblank string")
    assert isinstance(value, str)
    return value


def _require_nullable_nonempty_string(
    value: object, field: str, label: str
) -> str | None:
    if value is None:
        return None
    return _require_nonempty_string(value, field, label)


def _require_enum(
    value: object, field: str, choices: frozenset[str], label: str
) -> str:
    if not isinstance(value, str) or value not in choices:
        allowed = ", ".join(sorted(choices))
        _fail(label, f"field '{field}' must be one of: {allowed}")
    return value


def _require_positive_integer(
    value: object, field: str, label: str
) -> int | float:
    if isinstance(value, bool):
        _fail(label, f"field '{field}' must be a positive integer")
    if isinstance(value, int):
        pass
    elif isinstance(value, float):
        if not math.isfinite(value) or not value.is_integer():
            _fail(label, f"field '{field}' must be a positive integer")
    else:
        _fail(label, f"field '{field}' must be a positive integer")
    if value < 1:
        _fail(label, f"field '{field}' must be a positive integer")
    return value


def _require_nullable_positive_integer(
    value: object, field: str, label: str
) -> int | float | None:
    if value is None:
        return None
    return _require_positive_integer(value, field, label)


def _require_string_list(
    value: object,
    field: str,
    label: str,
    *,
    minimum: int = 0,
) -> list[str]:
    if not isinstance(value, list):
        _fail(label, f"field '{field}' must be an array")
    if len(value) < minimum:
        _fail(label, f"field '{field}' must contain at least {minimum} item(s)")

    strings: list[str] = []
    for index, item in enumerate(value, 1):
        if not _is_nonblank_string(item):
            _fail(label, f"field '{field}' item {index} must be a nonblank string")
        assert isinstance(item, str)
        strings.append(item)
    seen: set[str] = set()
    duplicates: set[str] = set()
    for item in strings:
        if item in seen:
            duplicates.add(item)
        seen.add(item)
    if duplicates:
        _fail(
            label,
            f"field '{field}' must not contain duplicate value(s): "
            f"{_format_diagnostic_value(sorted(duplicates))}",
        )
    return strings


def _require_empty_array(
    value: object,
    field: str,
    label: str,
    nonempty_message: str,
) -> None:
    if not isinstance(value, list):
        _fail(label, f"field '{field}' must be an array")
    if value:
        _fail(label, nonempty_message)


def _reject_owner_reference(
    references: list[str],
    owner_id: str,
    field: str,
    owner_kind: str,
    label: str,
) -> None:
    if owner_id in references:
        _fail(
            label,
            f"field '{field}' must not contain its owning {owner_kind} ID "
            f"{_format_diagnostic_value(owner_id)}",
        )


def _validate_intent_source_fields(intent: dict[str, Any], label: str) -> None:
    for field in ("intent_id", "source_kind", "project", "root_id", "file"):
        _require_nonempty_string(intent[field], field, label)
    change_number = _require_positive_integer(
        intent["change_number"], "change_number", label
    )
    if intent["source_kind"] == "inline_root":
        canonical_id = (
            f"{intent['project']}:{int(change_number)}:{intent['root_id']}"
        )
        if intent["intent_id"] != canonical_id:
            _fail(
                label,
                "field 'intent_id' must equal canonical inline_root ID "
                f"{_format_diagnostic_value(canonical_id)}; got "
                f"{_format_diagnostic_value(intent['intent_id'])}",
            )
    _require_positive_integer(intent["patch_set"], "patch_set", label)
    _require_nullable_positive_integer(intent["line"], "line", label)

    _require_nonempty_string(intent["context_ref"], "context_ref", label)


def _validate_unresolvable_evidence(value: object, label: str) -> None:
    evidence = _require_object(value, label)
    fields = frozenset({"endpoint", "attempts", "failure"})
    _require_exact_fields(evidence, fields, label)
    _require_nonempty_string(
        evidence["endpoint"], "unresolvable_evidence.endpoint", label
    )
    _require_string_list(
        evidence["attempts"],
        "unresolvable_evidence.attempts",
        label,
        minimum=1,
    )
    _require_nonempty_string(
        evidence["failure"], "unresolvable_evidence.failure", label
    )


def _validate_intent(record: object, line: int) -> dict[str, Any]:
    label = _record_label("intent", line, record)
    intent = _require_object(record, label)

    if "intent_id" not in intent:
        _fail(label, "missing required field: intent_id")
    _require_nonempty_string(intent["intent_id"], "intent_id", label)
    if "disposition" not in intent:
        _fail(label, "missing required field: disposition")
    disposition = _require_enum(
        intent["disposition"], "disposition", INTENT_DISPOSITIONS, label
    )

    if disposition == "mapped":
        _require_exact_fields(intent, _MAPPED_INTENT_FIELDS, label)
        _validate_intent_source_fields(intent, label)
        for field in _MAPPED_INTENT_SEMANTIC_FIELDS:
            _require_nonempty_string(intent[field], field, label)
        _require_nullable_nonempty_string(intent["ambiguity"], "ambiguity", label)
        _require_string_list(
            intent["experience_ids"], "experience_ids", label, minimum=1
        )
        conflict_ids = _require_string_list(
            intent["conflicting_intent_ids"],
            "conflicting_intent_ids",
            label,
        )
        _reject_owner_reference(
            conflict_ids,
            intent["intent_id"],
            "conflicting_intent_ids",
            "intent",
            label,
        )
    elif disposition == "unresolvable_context":
        _require_exact_fields(intent, _UNRESOLVABLE_INTENT_FIELDS, label)
        _validate_intent_source_fields(intent, label)
        _require_nonempty_string(intent["ambiguity"], "ambiguity", label)
        _require_empty_array(
            intent["experience_ids"],
            "experience_ids",
            label,
            "an unresolvable intent cannot map to experience cards",
        )
        _require_empty_array(
            intent["conflicting_intent_ids"],
            "conflicting_intent_ids",
            label,
            "an unresolvable intent cannot assert semantic conflicts",
        )
        _validate_unresolvable_evidence(intent["unresolvable_evidence"], label)
    else:
        _require_exact_fields(intent, _PENDING_INTENT_FIELDS, label)
        _validate_intent_source_fields(intent, label)
        _require_nonempty_string(intent["ambiguity"], "ambiguity", label)
        _require_empty_array(
            intent["experience_ids"],
            "experience_ids",
            label,
            "a pending intent cannot map to experience cards",
        )
        _require_empty_array(
            intent["conflicting_intent_ids"],
            "conflicting_intent_ids",
            label,
            "a pending intent cannot assert semantic conflicts",
        )

    return intent


def _validate_applicability(value: object, label: str) -> None:
    applicability = _require_object(value, label)
    _require_exact_fields(applicability, _APPLICABILITY_FIELDS, label)
    values: dict[str, list[str]] = {}
    for field in sorted(_APPLICABILITY_FIELDS):
        values[field] = _require_string_list(
            applicability[field],
            f"applicability.{field}",
            label,
            minimum=1,
        )

    for path in values["paths"]:
        invalid_character = any(
            character == "\\"
            or character.isspace()
            or ord(character) < 32
            or ord(character) == 127
            for character in path
        )
        segments = path.split("/")
        invalid_segment = any(
            not segment or segment == "." or segment.startswith("..")
            for segment in segments
        )
        if (
            path not in SPECIAL_REVIEW_PATHS
            and (
                path.startswith("/")
                or invalid_segment
                or invalid_character
            )
        ):
            _fail(
                label,
                "field 'applicability.paths' must contain only repository-relative "
                "POSIX paths/globs or canonical review pseudo-paths",
            )

    for field, allowed in (
        ("languages", APPLICABILITY_LANGUAGES),
        ("ir", APPLICABILITY_IR_DOMAINS),
        ("change_kinds", APPLICABILITY_CHANGE_KINDS),
    ):
        unsupported = sorted(set(values[field]) - allowed)
        if unsupported:
            _fail(
                label,
                f"field 'applicability.{field}' contains unsupported retrieval "
                f"trigger(s): {_format_diagnostic_value(unsupported)}",
            )

    for keyword in values["keywords"]:
        if any(
            character.isspace()
            or ord(character) < 32
            or ord(character) == 127
            for character in keyword
        ):
            _fail(
                label,
                "field 'applicability.keywords' must contain exact, whitespace-free "
                "diff signal tokens",
            )


def _validate_examples(value: object, label: str) -> None:
    examples = _require_object(value, label)
    _require_exact_fields(examples, _EXAMPLE_FIELDS, label)
    _require_string_list(
        examples["positive"], "examples.positive", label, minimum=1
    )
    _require_string_list(
        examples["negative_near_miss"],
        "examples.negative_near_miss",
        label,
        minimum=1,
    )


def _validate_verification(value: object, label: str) -> None:
    verification = _require_object(value, label)
    _require_exact_fields(verification, _VERIFICATION_FIELDS, label)
    _require_string_list(
        verification["current_source"],
        "verification.current_source",
        label,
        minimum=1,
    )
    _require_string_list(
        verification["authoritative_sources"],
        "verification.authoritative_sources",
        label,
        minimum=1,
    )
    last_verified = _require_nonempty_string(
        verification["last_verified"], "verification.last_verified", label
    )
    try:
        parsed = datetime.date.fromisoformat(last_verified)
    except ValueError:
        _fail(label, "field 'verification.last_verified' must be a real ISO date")
    if parsed.isoformat() != last_verified:
        _fail(label, "field 'verification.last_verified' must use YYYY-MM-DD")


def _validate_acceptance_fields(experience: dict[str, Any], label: str) -> None:
    for field in ("reviewer_intent", "desired_quality", "statement", "rationale"):
        if field in experience:
            _require_nonempty_string(experience[field], field, label)
    if "applicability" in experience:
        _validate_applicability(experience["applicability"], label)
    if "checks" in experience:
        _require_string_list(experience["checks"], "checks", label, minimum=1)
    if "counterexamples" in experience:
        _require_string_list(
            experience["counterexamples"],
            "counterexamples",
            label,
            minimum=1,
        )
    if "taste_dimensions" in experience:
        _require_string_list(
            experience["taste_dimensions"],
            "taste_dimensions",
            label,
            minimum=1,
        )
    if "examples" in experience:
        _validate_examples(experience["examples"], label)
    if "verification" in experience:
        _validate_verification(experience["verification"], label)


def _validate_retrieval_scope(experience: dict[str, Any], label: str) -> None:
    applicability = experience.get("applicability")
    if not isinstance(applicability, dict):
        return
    paths = applicability["paths"]
    universal = sorted(set(paths) & UNIVERSAL_REVIEW_PATHS)
    if universal and experience["generality"] != "cross_cutting":
        _fail(
            label,
            "field 'applicability.paths' uses a universal path trigger outside "
            f"cross_cutting scope: {_format_diagnostic_value(universal)}",
        )
    if not any(
        path in SPECIAL_REVIEW_PATHS or any(marker in path for marker in "*?[")
        for path in paths
    ):
        _fail(
            label,
            "field 'applicability.paths' has no transferable path class; an exact "
            "source path cannot be its only path trigger",
        )


def _validate_experience(record: object, line: int) -> dict[str, Any]:
    label = _record_label("experience", line, record)
    experience = _require_object(record, label)
    _require_allowed_fields(
        experience,
        _EXPERIENCE_BASE_FIELDS,
        _ALL_EXPERIENCE_FIELDS,
        label,
    )

    for field in ("id", "title", "category", "scope", "confidence", "enforcement"):
        _require_nonempty_string(experience[field], field, label)
    _require_enum(experience["kind"], "kind", EXPERIENCE_KINDS, label)
    _require_enum(experience["generality"], "generality", GENERALITIES, label)
    status = _require_enum(
        experience["status"], "status", LIFECYCLE_STATUSES, label
    )
    _require_string_list(
        experience["source_intents"], "source_intents", label, minimum=1
    )
    related_ids = _require_string_list(
        experience["related_ids"], "related_ids", label
    )
    conflicts = _require_string_list(
        experience["conflicts"], "conflicts", label
    )
    _reject_owner_reference(
        related_ids,
        experience["id"],
        "related_ids",
        "experience",
        label,
    )
    _reject_owner_reference(
        conflicts,
        experience["id"],
        "conflicts",
        "experience",
        label,
    )

    judgment_fields = _CANONICAL_JUDGMENT_FIELDS & experience.keys()
    if status == "draft":
        if judgment_fields and judgment_fields != _CANONICAL_JUDGMENT_FIELDS:
            missing = sorted(_CANONICAL_JUDGMENT_FIELDS - judgment_fields)
            _fail(
                label,
                "draft card must use either the base-only or full canonical "
                "shape; partial judgment is missing field(s): "
                f"{', '.join(missing)}",
            )
    else:
        missing = sorted(_CANONICAL_JUDGMENT_FIELDS - experience.keys())
        if missing:
            _fail(
                label,
                "card with status "
                f"{_format_diagnostic_value(status)} missing canonical "
                "judgment field(s): "
                f"{', '.join(missing)}",
            )
    if status == "conflicted" and not conflicts:
        _fail(label, "conflicted card field 'conflicts' must not be empty")
    _validate_acceptance_fields(experience, label)
    _validate_retrieval_scope(experience, label)
    return experience


def _validate_records(records: object, kind: str) -> list[dict[str, Any]]:
    if not isinstance(records, list):
        raise KnowledgeValidationError(f"{kind} records must be an array")

    validator = _validate_intent if kind == "intent" else _validate_experience
    id_field = "intent_id" if kind == "intent" else "id"
    validated: list[dict[str, Any]] = []
    seen: dict[str, int] = {}
    for line, record in enumerate(records, 1):
        item = validator(record, line)
        item_id = item[id_field]
        if item_id in seen:
            label = _record_label(kind, line, item)
            _fail(
                label,
                f"duplicate ID; first seen at JSONL line {seen[item_id]}",
            )
        seen[item_id] = line
        validated.append(item)
    return validated


def _extract_batch(batch: object, field: str, kind: str) -> object:
    if not isinstance(batch, dict):
        raise KnowledgeValidationError(f"{kind} batch must be an object")
    if set(batch) != {field}:
        if field not in batch:
            raise KnowledgeValidationError(
                f"{kind} batch is missing required field '{field}'"
            )
        unexpected = sorted(
            set(batch) - {field}, key=_format_diagnostic_value
        )
        raise KnowledgeValidationError(
            f"{kind} batch has unexpected field(s): "
            f"{_format_diagnostic_value(unexpected)}"
        )
    return batch[field]


def _validate_unique_intent_sources(intents: list[dict[str, Any]]) -> None:
    seen: dict[tuple[str, str, int, str], tuple[str, int]] = {}
    for line, intent in enumerate(intents, 1):
        locator = (
            intent["source_kind"],
            intent["project"],
            int(intent["change_number"]),
            intent["root_id"],
        )
        previous = seen.get(locator)
        if previous is not None:
            previous_id, previous_line = previous
            intent_id = intent["intent_id"]
            label = _record_label("intent", line, intent)
            _fail(
                label,
                "canonical source locator "
                f"{_format_diagnostic_value(locator)} is represented by both "
                f"intent {_format_diagnostic_value(previous_id)} "
                f"(JSONL line {previous_line}) and intent "
                f"{_format_diagnostic_value(intent_id)} "
                f"(JSONL line {line})",
            )
        seen[locator] = (intent["intent_id"], line)


def validate_intent_batch(batch: object) -> None:
    """Validate one Codex intent batch without resolving cross-record edges."""
    _validate_records(_extract_batch(batch, "intents", "intent"), "intent")


def validate_experience_batch(batch: object) -> None:
    """Validate one Codex experience batch without resolving snapshot edges."""
    _validate_records(
        _extract_batch(batch, "experiences", "experience"), "experience"
    )


def validate_snapshot(intents: object, experiences: object) -> None:
    """Validate a complete snapshot and every cross-record reference."""
    valid_intents = _validate_records(intents, "intent")
    _validate_unique_intent_sources(valid_intents)
    valid_experiences = _validate_records(experiences, "experience")
    intents_by_id = {item["intent_id"]: item for item in valid_intents}
    experiences_by_id = {item["id"]: item for item in valid_experiences}
    intent_lines = {
        item["intent_id"]: line for line, item in enumerate(valid_intents, 1)
    }
    experience_lines = {
        item["id"]: line for line, item in enumerate(valid_experiences, 1)
    }

    for experience in valid_experiences:
        if experience["status"] == "draft":
            label = _record_label(
                "experience",
                experience_lines[experience["id"]],
                experience,
            )
            _fail(label, "draft card is not allowed in a complete snapshot")

    for intent in valid_intents:
        intent_id = intent["intent_id"]
        label = _record_label("intent", intent_lines[intent_id], intent)
        for conflict_id in intent["conflicting_intent_ids"]:
            conflict = intents_by_id.get(conflict_id)
            if conflict is None:
                _fail(
                    label,
                    "field 'conflicting_intent_ids' references missing intent "
                    f"{_format_diagnostic_value(conflict_id)}",
                )
            if conflict["disposition"] != "mapped":
                _fail(
                    label,
                    "field 'conflicting_intent_ids' references intent "
                    f"{_format_diagnostic_value(conflict_id)} with disposition "
                    f"{_format_diagnostic_value(conflict['disposition'])}, "
                    "not 'mapped'",
                )

        if intent["disposition"] == "ambiguous_pending_context":
            _fail(label, "pending ambiguity is not allowed in a complete snapshot")
        if intent["disposition"] != "mapped":
            continue
        for experience_id in intent["experience_ids"]:
            experience = experiences_by_id.get(experience_id)
            if experience is None:
                _fail(
                    label,
                    "references missing experience "
                    f"{_format_diagnostic_value(experience_id)}",
                )
            if intent_id not in experience["source_intents"]:
                _fail(
                    label,
                    "mapping to "
                    f"{_format_diagnostic_value(experience_id)} is not "
                    "mirrored by that card",
                )

    for experience in valid_experiences:
        experience_id = experience["id"]
        label = _record_label(
            "experience", experience_lines[experience_id], experience
        )
        for intent_id in experience["source_intents"]:
            intent = intents_by_id.get(intent_id)
            if intent is None:
                _fail(
                    label,
                    "references missing source intent "
                    f"{_format_diagnostic_value(intent_id)}",
                )
            if intent["disposition"] != "mapped":
                _fail(
                    label,
                    "source intent "
                    f"{_format_diagnostic_value(intent_id)} has disposition "
                    f"{_format_diagnostic_value(intent['disposition'])}, "
                    "not 'mapped'",
                )
            if experience_id not in intent["experience_ids"]:
                _fail(
                    label,
                    "source intent "
                    f"{_format_diagnostic_value(intent_id)} does not mirror "
                    "this card",
                )
        for field in ("related_ids", "conflicts"):
            for reference in experience[field]:
                if reference not in experiences_by_id:
                    _fail(
                        label,
                        f"field '{field}' references missing card "
                        f"{_format_diagnostic_value(reference)}",
                    )
