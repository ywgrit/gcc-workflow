from __future__ import annotations

import datetime
import json
import re
import unittest
from copy import deepcopy
from pathlib import Path
from typing import Any, Callable

from scripts.review_knowledge import (
    KnowledgeValidationError,
    validate_experience_batch,
    validate_intent_batch,
    validate_snapshot,
)


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "review-knowledge" / "schemas"

MAPPED_INTENT_FIELDS = {
    "intent_id",
    "source_kind",
    "project",
    "change_number",
    "root_id",
    "patch_set",
    "file",
    "line",
    "context_ref",
    "concern",
    "reviewer_intent",
    "desired_quality",
    "rationale",
    "applicability",
    "strength",
    "outcome",
    "ambiguity",
    "disposition",
    "experience_ids",
    "conflicting_intent_ids",
}

EXPERIENCE_BASE_FIELDS = {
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

ACTIVE_EXPERIENCE_FIELDS = EXPERIENCE_BASE_FIELDS | {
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


class SchemaMismatch(AssertionError):
    """Raised by the JSON Schema subset checker used in these tests."""


def _schema_type_matches(value: object, expected: str) -> bool:
    if expected == "object":
        return isinstance(value, dict)
    if expected == "array":
        return isinstance(value, list)
    if expected == "string":
        return isinstance(value, str)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "null":
        return value is None
    raise AssertionError(f"unsupported schema type in test checker: {expected}")


def _check_schema(value: object, schema: dict[str, Any], root: dict[str, Any]) -> None:
    if "$ref" in schema:
        reference = schema["$ref"]
        prefix = "#/$defs/"
        if not isinstance(reference, str) or not reference.startswith(prefix):
            raise AssertionError(f"unsupported schema reference: {reference!r}")
        name = reference[len(prefix) :]
        _check_schema(value, root["$defs"][name], root)
        return

    if "oneOf" in schema:
        matches = 0
        for alternative in schema["oneOf"]:
            try:
                _check_schema(value, alternative, root)
            except SchemaMismatch:
                continue
            matches += 1
        if matches != 1:
            raise SchemaMismatch(f"expected exactly one matching schema, got {matches}")
        return

    if "const" in schema and value != schema["const"]:
        raise SchemaMismatch(f"expected {schema['const']!r}, got {value!r}")
    if "enum" in schema and value not in schema["enum"]:
        raise SchemaMismatch(f"{value!r} is not in {schema['enum']!r}")

    expected_type = schema.get("type")
    if expected_type is not None:
        expected_types = (
            expected_type if isinstance(expected_type, list) else [expected_type]
        )
        if not any(_schema_type_matches(value, item) for item in expected_types):
            raise SchemaMismatch(
                f"expected type {expected_type!r}, got {type(value).__name__}"
            )

    if isinstance(value, dict):
        required = schema.get("required", [])
        missing = [name for name in required if name not in value]
        if missing:
            raise SchemaMismatch(f"missing required properties: {missing!r}")

        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            unexpected = sorted(set(value) - set(properties))
            if unexpected:
                raise SchemaMismatch(f"unexpected properties: {unexpected!r}")
        for name, item in value.items():
            if name in properties:
                _check_schema(item, properties[name], root)

    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            raise SchemaMismatch("array has too few items")
        if schema.get("uniqueItems"):
            serialized = [
                json.dumps(item, ensure_ascii=False, sort_keys=True) for item in value
            ]
            if len(serialized) != len(set(serialized)):
                raise SchemaMismatch("array items are not unique")
        item_schema = schema.get("items")
        if item_schema is not None:
            for item in value:
                _check_schema(item, item_schema, root)

    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            raise SchemaMismatch("string is too short")
        pattern = schema.get("pattern")
        if pattern is not None and re.search(pattern, value) is None:
            raise SchemaMismatch(f"string does not match {pattern!r}")
        if schema.get("format") == "date":
            try:
                parsed = datetime.date.fromisoformat(value)
            except ValueError as error:
                raise SchemaMismatch("string is not a real calendar date") from error
            if parsed.isoformat() != value:
                raise SchemaMismatch("date must use YYYY-MM-DD")

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            raise SchemaMismatch(f"number is less than {schema['minimum']!r}")


def _source_fields(
    intent_id: str,
    *,
    source_kind: str = "inline_root",
    project: str = "hgcc",
    change_number: int = 314,
    root_id: str | None = None,
    patch_set: int = 4,
    file: str = "gcc/tree-ssa.cc",
    line: int | None = 217,
    context_ref: str | None = None,
) -> dict[str, object]:
    return {
        "intent_id": intent_id,
        "source_kind": source_kind,
        "project": project,
        "change_number": change_number,
        "root_id": root_id or intent_id.rsplit(":", 1)[-1],
        "patch_set": patch_set,
        "file": file,
        "line": line,
        "context_ref": context_ref
        if context_ref is not None
        else (
            f"review-data/context/{project}/{change_number}/{patch_set}/"
            f"{file.replace('/', '%2F')}.json"
        ),
    }


def mapped_intent(
    intent_id: str = "hgcc:314:root-ssa-003",
    experience_ids: list[str] | None = None,
    *,
    conflicting_intent_ids: list[str] | None = None,
    **source_overrides: object,
) -> dict[str, object]:
    return {
        **_source_fields(intent_id, **source_overrides),
        "concern": "The transformation relies on an unproved definition shape.",
        "reviewer_intent": (
            "Prevent valid non-assignment definitions from crashing the pass."
        ),
        "desired_quality": "State and enforce the IR precondition explicitly.",
        "rationale": "SSA definitions can have multiple valid forms.",
        "applicability": "Reads or casts an SSA defining statement.",
        "strength": "must_check",
        "outcome": "accepted_acknowledged",
        "ambiguity": None,
        "disposition": "mapped",
        "experience_ids": list(experience_ids or ["HG-SSA-003"]),
        "conflicting_intent_ids": list(conflicting_intent_ids or []),
    }


def unresolvable_intent(
    intent_id: str = "hgcc-plugin:271:root-context-001",
) -> dict[str, object]:
    return {
        **_source_fields(
            intent_id,
            source_kind="patch_set_root",
            project="hgcc-plugin",
            change_number=271,
            root_id="root-context-001",
            patch_set=4,
            file="/PATCHSET_LEVEL",
            line=None,
            context_ref=(
                "review-data/context/hgcc-plugin/271/4/"
                "PATCHSET_LEVEL.failure.json"
            ),
        ),
        "ambiguity": "The review-time patch-set context is permanently unavailable.",
        "disposition": "unresolvable_context",
        "experience_ids": [],
        "conflicting_intent_ids": [],
        "unresolvable_evidence": {
            "endpoint": "/changes/271/revisions/4/files",
            "attempts": [
                "Fetched every exported revision and patch-set endpoint.",
                "Searched the raw change bundle for the missing context.",
            ],
            "failure": "The referenced pre-export patch set is unavailable.",
        },
    }


def pending_intent(
    intent_id: str = "hgcc:512:root-pending-001",
) -> dict[str, object]:
    return {
        **_source_fields(
            intent_id,
            source_kind="commit_message_root",
            project="hgcc",
            change_number=512,
            root_id="root-pending-001",
            patch_set=2,
            file="/COMMIT_MSG",
            line=3,
            context_ref="review-data/context-manifest.json#hgcc:512:2:COMMIT_MSG",
        ),
        "ambiguity": "The exact commit message for patch set 2 is not fetched yet.",
        "disposition": "ambiguous_pending_context",
        "experience_ids": [],
        "conflicting_intent_ids": [],
    }


def active_experience(
    experience_id: str = "HG-SSA-003",
    *,
    kind: str = "case_lesson",
    generality: str = "case_specific",
    source_intents: list[str] | None = None,
) -> dict[str, object]:
    return {
        "id": experience_id,
        "title": "Validate the form of SSA definitions",
        "category": "correctness_legality",
        "kind": kind,
        "reviewer_intent": "Prevent a pass from relying on an unproved IR shape.",
        "desired_quality": (
            "Make IR preconditions explicit and safe across valid forms."
        ),
        "statement": "Do not assume an SSA definition is a gassign.",
        "rationale": "Definitions can be PHIs, calls, defaults, or absent.",
        "applicability": {
            "paths": ["gcc/**/*.cc", "hcc1/**/*.cc"],
            "languages": ["c++"],
            "ir": ["gimple", "ssa"],
            "keywords": ["SSA_NAME_DEF_STMT", "gimple_assign", "phi"],
            "change_kinds": ["implementation", "new_pass"],
        },
        "checks": [
            "Identify every possible defining statement kind and verify each cast."
        ],
        "counterexamples": [
            "A caller-proven gassign invariant can make a duplicate check redundant."
        ],
        "generality": generality,
        "scope": "GIMPLE SSA transformations across passes and plugins",
        "confidence": "strong",
        "enforcement": "must_check",
        "status": "active",
        "taste_dimensions": ["explicit_invariants", "defensive_ir_handling"],
        "examples": {
            "positive": ["Validate a definition before downcasting."],
            "negative_near_miss": [
                "A caller-proven assignment invariant needs no duplicate check."
            ],
        },
        "source_intents": list(
            source_intents or ["hgcc:314:root-ssa-003"]
        ),
        "related_ids": [],
        "verification": {
            "current_source": ["gcc/tree-ssa.cc"],
            "authoritative_sources": ["gccint-analysis-ssa"],
            "last_verified": "2026-07-10",
        },
        "conflicts": [],
    }


def inactive_experience(
    experience_id: str,
    *,
    status: str = "retired",
    source_intents: list[str] | None = None,
    related_ids: list[str] | None = None,
    conflicts: list[str] | None = None,
) -> dict[str, object]:
    return {
        "id": experience_id,
        "title": "Historical experience awaiting or retaining disposition",
        "category": "historical_context",
        "kind": "heuristic",
        "generality": "subsystem",
        "scope": "The subsystem named by the source intent",
        "confidence": "limited",
        "enforcement": "advisory",
        "status": status,
        "source_intents": list(source_intents or []),
        "related_ids": list(related_ids or []),
        "conflicts": list(conflicts or []),
    }


class KnowledgeSchemaTests(unittest.TestCase):
    def load_schema(self, name: str) -> dict[str, Any]:
        with (SCHEMA_DIR / name).open(encoding="utf-8") as stream:
            schema = json.load(stream)
        self.assertIsInstance(schema, dict)
        return schema

    def assert_schema_accepts(self, schema_name: str, value: object) -> None:
        schema = self.load_schema(schema_name)
        _check_schema(value, schema, schema)

    def assert_schema_rejects(self, schema_name: str, value: object) -> None:
        schema = self.load_schema(schema_name)
        with self.assertRaises(SchemaMismatch):
            _check_schema(value, schema, schema)

    def assert_rejected_by_both(
        self,
        schema_name: str,
        batch: object,
        validator: Callable[[object], None],
        *,
        error_pattern: str | None = None,
    ) -> None:
        self.assert_schema_rejects(schema_name, batch)
        if error_pattern is None:
            with self.assertRaises(KnowledgeValidationError):
                validator(batch)
        else:
            with self.assertRaisesRegex(KnowledgeValidationError, error_pattern):
                validator(batch)

    def test_valid_mapped_intent_uses_the_exact_canonical_contract(self) -> None:
        intent = mapped_intent()
        self.assertEqual(MAPPED_INTENT_FIELDS, set(intent))
        batch = {"intents": [intent]}

        self.assert_schema_accepts("intent-batch.schema.json", batch)
        self.assertIsNone(validate_intent_batch(batch))

    def test_permanent_unresolvable_intent_preserves_provenance_and_failure(self) -> None:
        intent = unresolvable_intent()
        batch = {"intents": [intent]}

        self.assertIsInstance(intent["context_ref"], str)
        self.assertIsNone(intent["line"])
        self.assert_schema_accepts("intent-batch.schema.json", batch)
        self.assertIsNone(validate_intent_batch(batch))

    def test_pending_intent_is_batch_valid_but_snapshot_incomplete(self) -> None:
        intent = pending_intent()
        batch = {"intents": [intent]}

        self.assert_schema_accepts("intent-batch.schema.json", batch)
        self.assertIsNone(validate_intent_batch(batch))
        with self.assertRaisesRegex(
            KnowledgeValidationError, "hgcc:512:root-pending-001"
        ):
            validate_snapshot(batch["intents"], [])

    def test_singleton_case_lesson_is_a_valid_active_experience(self) -> None:
        experience = active_experience()
        batch = {"experiences": [experience]}

        self.assertEqual(ACTIVE_EXPERIENCE_FIELDS, set(experience))
        self.assertEqual(1, len(experience["source_intents"]))
        self.assert_schema_accepts("experience-batch.schema.json", batch)
        self.assertIsNone(validate_experience_batch(batch))
        self.assertIsNone(validate_snapshot([mapped_intent()], [experience]))

    def test_broad_active_experience_maps_multiple_intents(self) -> None:
        first_id = "hgcc:314:root-ssa-003"
        second_id = "hgcc-plugin:902:root-ipa-009"
        experience = active_experience(
            "HG-CROSS-001",
            kind="invariant",
            generality="cross_cutting",
            source_intents=[first_id, second_id],
        )
        experience["title"] = "Require evidence for transformation preconditions"
        experience["category"] = "cross_domain_legality"
        experience["scope"] = "Compiler transformations across GCC domains"
        intents = [
            mapped_intent(first_id, ["HG-CROSS-001"]),
            mapped_intent(
                second_id,
                ["HG-CROSS-001"],
                project="hgcc-plugin",
                change_number=902,
                root_id="root-ipa-009",
                file="plugin/hcc1/ipa-example.cc",
            ),
        ]

        self.assert_schema_accepts(
            "experience-batch.schema.json", {"experiences": [experience]}
        )
        self.assertIsNone(validate_snapshot(intents, [experience]))

    def test_all_documented_enum_values_are_accepted(self) -> None:
        for kind in (
            "invariant",
            "heuristic",
            "taste",
            "smell",
            "review_question",
            "case_lesson",
        ):
            with self.subTest(kind=kind):
                batch = {"experiences": [active_experience(kind=kind)]}
                self.assert_schema_accepts("experience-batch.schema.json", batch)
                self.assertIsNone(validate_experience_batch(batch))

        for generality in (
            "cross_cutting",
            "gcc_domain",
            "subsystem",
            "case_specific",
        ):
            with self.subTest(generality=generality):
                batch = {
                    "experiences": [active_experience(generality=generality)]
                }
                self.assert_schema_accepts("experience-batch.schema.json", batch)
                self.assertIsNone(validate_experience_batch(batch))

        for status in ("draft", "active", "conflicted", "retired"):
            with self.subTest(status=status):
                experience = (
                    active_experience()
                    if status == "active"
                    else inactive_experience("HG-STATE-001", status=status)
                )
                batch = {"experiences": [experience]}
                self.assert_schema_accepts("experience-batch.schema.json", batch)
                self.assertIsNone(validate_experience_batch(batch))

    def test_only_explicit_design_enums_are_closed(self) -> None:
        intent = mapped_intent(
            source_kind="future_distinct_message",
            project="future-gerrit-project",
        )
        intent["strength"] = "advisory_with_owner_confirmation"
        intent["outcome"] = "no_resolution_visible"
        experience = active_experience()
        experience["category"] = "future_compiler_quality_category"
        experience["confidence"] = "moderate_from_single_source"
        experience["enforcement"] = "investigate_only"

        intent_batch = {"intents": [intent]}
        experience_batch = {"experiences": [experience]}
        self.assert_schema_accepts("intent-batch.schema.json", intent_batch)
        self.assertIsNone(validate_intent_batch(intent_batch))
        self.assert_schema_accepts(
            "experience-batch.schema.json", experience_batch
        )
        self.assertIsNone(validate_experience_batch(experience_batch))

    def test_invalid_enum_values_are_rejected_by_schema_and_python(self) -> None:
        invalid_cases: list[
            tuple[str, dict[str, object], Callable[[object], None]]
        ] = []

        for disposition in ("ignored", "non_substantive"):
            intent = mapped_intent()
            intent["disposition"] = disposition
            invalid_cases.append(
                (
                    "intent-batch.schema.json",
                    {"intents": [intent]},
                    validate_intent_batch,
                )
            )

        for field in ("kind", "generality", "status"):
            experience = active_experience()
            experience[field] = "unknown"
            invalid_cases.append(
                (
                    "experience-batch.schema.json",
                    {"experiences": [experience]},
                    validate_experience_batch,
                )
            )

        for schema_name, batch, validator in invalid_cases:
            with self.subTest(schema=schema_name, batch=batch):
                self.assert_rejected_by_both(schema_name, batch, validator)

    def test_every_mapped_intent_field_is_required(self) -> None:
        for field in sorted(MAPPED_INTENT_FIELDS):
            intent = mapped_intent()
            del intent[field]
            batch = {"intents": [intent]}
            with self.subTest(field=field):
                self.assert_rejected_by_both(
                    "intent-batch.schema.json", batch, validate_intent_batch
                )

    def test_unresolved_dispositions_require_canonical_source_fields(self) -> None:
        source_fields = {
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
        for factory in (unresolvable_intent, pending_intent):
            for field in sorted(source_fields):
                intent = factory()
                del intent[field]
                batch = {"intents": [intent]}
                with self.subTest(disposition=factory.__name__, field=field):
                    self.assert_rejected_by_both(
                        "intent-batch.schema.json", batch, validate_intent_batch
                    )

    def test_disposition_specific_mapping_cardinality_is_enforced(self) -> None:
        mapped = mapped_intent()
        mapped["experience_ids"] = []
        permanent = unresolvable_intent()
        permanent["experience_ids"] = ["HG-SSA-003"]
        pending = pending_intent()
        pending["experience_ids"] = ["HG-SSA-003"]

        for intent in (mapped, permanent, pending):
            with self.subTest(disposition=intent["disposition"]):
                self.assert_rejected_by_both(
                    "intent-batch.schema.json",
                    {"intents": [intent]},
                    validate_intent_batch,
                    error_pattern=str(intent["intent_id"]),
                )

    def test_unresolved_dispositions_forbid_invented_semantics(self) -> None:
        permanent = unresolvable_intent()
        permanent["reviewer_intent"] = "A guess unsupported by source context."
        pending = pending_intent()
        pending["concern"] = "A concern guessed before the context is fetched."

        for intent in (permanent, pending):
            with self.subTest(disposition=intent["disposition"]):
                self.assert_rejected_by_both(
                    "intent-batch.schema.json",
                    {"intents": [intent]},
                    validate_intent_batch,
                )

    def test_unresolvable_evidence_is_exact_and_complete(self) -> None:
        invalid: list[dict[str, object]] = []
        for field in ("endpoint", "attempts", "failure"):
            intent = unresolvable_intent()
            del intent["unresolvable_evidence"][field]
            invalid.append(intent)

        empty_attempts = unresolvable_intent()
        empty_attempts["unresolvable_evidence"]["attempts"] = []
        invalid.append(empty_attempts)

        extra = unresolvable_intent()
        extra["unresolvable_evidence"]["temporary"] = True
        invalid.append(extra)

        for intent in invalid:
            with self.subTest(intent=intent):
                self.assert_rejected_by_both(
                    "intent-batch.schema.json",
                    {"intents": [intent]},
                    validate_intent_batch,
                    error_pattern="hgcc-plugin:271:root-context-001",
                )

    def test_ambiguity_and_context_reference_follow_disposition(self) -> None:
        mapped = mapped_intent()
        mapped["context_ref"] = None
        permanent = unresolvable_intent()
        permanent["ambiguity"] = None
        pending = pending_intent()
        pending["ambiguity"] = "   "
        permanent_without_reference = unresolvable_intent()
        permanent_without_reference["context_ref"] = None
        pending_without_reference = pending_intent()
        pending_without_reference["context_ref"] = None

        for intent in (
            mapped,
            permanent,
            pending,
            permanent_without_reference,
            pending_without_reference,
        ):
            with self.subTest(disposition=intent["disposition"]):
                self.assert_rejected_by_both(
                    "intent-batch.schema.json",
                    {"intents": [intent]},
                    validate_intent_batch,
                )

    def test_every_active_experience_field_is_required(self) -> None:
        for field in sorted(ACTIVE_EXPERIENCE_FIELDS):
            experience = active_experience()
            del experience[field]
            batch = {"experiences": [experience]}
            with self.subTest(field=field):
                self.assert_rejected_by_both(
                    "experience-batch.schema.json",
                    batch,
                    validate_experience_batch,
                )

    def test_inactive_cards_require_the_canonical_base_fields(self) -> None:
        for field in sorted(EXPERIENCE_BASE_FIELDS):
            experience = inactive_experience("HG-DRAFT-001", status="draft")
            del experience[field]
            batch = {"experiences": [experience]}
            with self.subTest(field=field):
                self.assert_rejected_by_both(
                    "experience-batch.schema.json",
                    batch,
                    validate_experience_batch,
                )

    def test_active_acceptance_collections_must_be_nonempty(self) -> None:
        mutations = (
            ("checks", lambda card: card["checks"].clear()),
            ("counterexamples", lambda card: card["counterexamples"].clear()),
            ("taste_dimensions", lambda card: card["taste_dimensions"].clear()),
            ("source_intents", lambda card: card["source_intents"].clear()),
            (
                "examples.positive",
                lambda card: card["examples"]["positive"].clear(),
            ),
            (
                "examples.negative_near_miss",
                lambda card: card["examples"]["negative_near_miss"].clear(),
            ),
            (
                "verification.current_source",
                lambda card: card["verification"]["current_source"].clear(),
            ),
            (
                "verification.authoritative_sources",
                lambda card: card["verification"][
                    "authoritative_sources"
                ].clear(),
            ),
        )
        for name, mutate in mutations:
            experience = active_experience()
            mutate(experience)
            batch = {"experiences": [experience]}
            with self.subTest(field=name):
                self.assert_rejected_by_both(
                    "experience-batch.schema.json",
                    batch,
                    validate_experience_batch,
                )

    def test_canonical_nested_experience_shapes_are_strict(self) -> None:
        invalid: list[tuple[str, dict[str, object]]] = []

        applicability = active_experience()
        applicability["applicability"] = {
            "applies_when": ["A GIMPLE rewrite changes definitions."],
            "does_not_apply_when": ["The change is formatting-only."],
        }
        invalid.append(("applicability", applicability))

        checks = active_experience()
        checks["checks"] = [
            {
                "procedure": "Inspect every definition.",
                "expected_result": "Every cast has a proven precondition.",
            }
        ]
        invalid.append(("checks", checks))

        examples = active_experience()
        examples["examples"] = ["Validate a definition before downcasting."]
        invalid.append(("examples", examples))

        verification = active_experience()
        verification["verification"] = {
            "last_verified": "2026-07-10",
            "evidence": ["Inspected tree-ssa.cc."],
        }
        invalid.append(("verification", verification))

        for name, experience in invalid:
            with self.subTest(field=name):
                self.assert_rejected_by_both(
                    "experience-batch.schema.json",
                    {"experiences": [experience]},
                    validate_experience_batch,
                )

    def test_nested_experience_objects_require_exact_fields(self) -> None:
        nested_fields = {
            "applicability": (
                "paths",
                "languages",
                "ir",
                "keywords",
                "change_kinds",
            ),
            "examples": ("positive", "negative_near_miss"),
            "verification": (
                "current_source",
                "authoritative_sources",
                "last_verified",
            ),
        }

        for container, fields in nested_fields.items():
            for field in fields:
                experience = active_experience()
                del experience[container][field]
                with self.subTest(container=container, field=field):
                    self.assert_rejected_by_both(
                        "experience-batch.schema.json",
                        {"experiences": [experience]},
                        validate_experience_batch,
                    )

            experience = active_experience()
            experience[container]["ad_hoc"] = "not canonical"
            with self.subTest(container=container, field="ad_hoc"):
                self.assert_rejected_by_both(
                    "experience-batch.schema.json",
                    {"experiences": [experience]},
                    validate_experience_batch,
                )

    def test_required_open_vocabulary_strings_reject_whitespace(self) -> None:
        intent_fields = (
            "source_kind",
            "project",
            "root_id",
            "file",
            "concern",
            "reviewer_intent",
            "desired_quality",
            "rationale",
            "applicability",
            "strength",
            "outcome",
        )
        for field in intent_fields:
            intent = mapped_intent()
            intent[field] = "   "
            with self.subTest(kind="intent", field=field):
                self.assert_rejected_by_both(
                    "intent-batch.schema.json",
                    {"intents": [intent]},
                    validate_intent_batch,
                )

        experience_fields = (
            "title",
            "category",
            "scope",
            "confidence",
            "enforcement",
        )
        for field in experience_fields:
            experience = active_experience()
            experience[field] = "   "
            with self.subTest(kind="experience", field=field):
                self.assert_rejected_by_both(
                    "experience-batch.schema.json",
                    {"experiences": [experience]},
                    validate_experience_batch,
                )

    def test_source_numbers_and_nullable_line_use_canonical_types(self) -> None:
        no_line = mapped_intent(line=None)
        batch = {"intents": [no_line]}
        self.assert_schema_accepts("intent-batch.schema.json", batch)
        self.assertIsNone(validate_intent_batch(batch))

        for field, value in (
            ("change_number", 0),
            ("patch_set", 0),
            ("line", 0),
            ("change_number", True),
        ):
            intent = mapped_intent()
            intent[field] = value
            with self.subTest(field=field, value=value):
                self.assert_rejected_by_both(
                    "intent-batch.schema.json",
                    {"intents": [intent]},
                    validate_intent_batch,
                )

    def test_duplicate_ids_are_rejected_with_id_and_jsonl_line(self) -> None:
        duplicate_intent = mapped_intent()
        duplicate_intent["root_id"] = "a-different-source-with-the-same-id"
        with self.assertRaises(KnowledgeValidationError) as caught:
            validate_intent_batch(
                {"intents": [mapped_intent(), duplicate_intent]}
            )
        self.assertIn("hgcc:314:root-ssa-003", str(caught.exception))
        self.assertIn("JSONL line 2", str(caught.exception))

        duplicate_experience = active_experience()
        duplicate_experience["statement"] = (
            "A different statement attached to the same card ID."
        )
        with self.assertRaises(KnowledgeValidationError) as caught:
            validate_experience_batch(
                {
                    "experiences": [
                        active_experience(),
                        duplicate_experience,
                    ]
                }
            )
        self.assertIn("HG-SSA-003", str(caught.exception))
        self.assertIn("JSONL line 2", str(caught.exception))

    def test_missing_intent_id_error_names_the_jsonl_line(self) -> None:
        intent = mapped_intent()
        del intent["intent_id"]

        with self.assertRaisesRegex(KnowledgeValidationError, "JSONL line 1"):
            validate_intent_batch({"intents": [intent]})

    def test_mapped_intent_requires_existing_mirrored_experience(self) -> None:
        with self.assertRaisesRegex(
            KnowledgeValidationError, "hgcc:314:root-ssa-003"
        ):
            validate_snapshot([mapped_intent()], [])

        experience = active_experience()
        experience["source_intents"] = ["hgcc:999:other-root"]
        with self.assertRaisesRegex(
            KnowledgeValidationError, "hgcc:314:root-ssa-003"
        ):
            validate_snapshot([mapped_intent()], [experience])

    def test_experience_requires_existing_mirrored_source_intent(self) -> None:
        experience = active_experience()
        with self.assertRaisesRegex(KnowledgeValidationError, "HG-SSA-003"):
            validate_snapshot([], [experience])

        intent = mapped_intent(experience_ids=["HG-OTHER-001"])
        other = active_experience(
            "HG-OTHER-001", source_intents=["hgcc:314:root-ssa-003"]
        )
        with self.assertRaisesRegex(KnowledgeValidationError, "HG-SSA-003"):
            validate_snapshot([intent], [experience, other])

    def test_snapshot_resolves_every_conflicting_intent_reference(self) -> None:
        first_id = "hgcc:314:root-ssa-003"
        second_id = "hgcc:315:root-ssa-004"
        first = mapped_intent(
            first_id,
            ["HG-SSA-003"],
            conflicting_intent_ids=[second_id],
        )
        second = mapped_intent(
            second_id,
            ["HG-SSA-004"],
            conflicting_intent_ids=[first_id],
            change_number=315,
            root_id="root-ssa-004",
        )
        first_card = active_experience("HG-SSA-003", source_intents=[first_id])
        second_card = active_experience("HG-SSA-004", source_intents=[second_id])
        first_card["conflicts"] = ["HG-SSA-004"]
        second_card["conflicts"] = ["HG-SSA-003"]

        self.assertIsNone(
            validate_snapshot([first, second], [first_card, second_card])
        )

        first["conflicting_intent_ids"] = ["hgcc:999:missing-root"]
        with self.assertRaises(KnowledgeValidationError) as caught:
            validate_snapshot([first, second], [first_card, second_card])
        self.assertIn(first_id, str(caught.exception))
        self.assertIn("hgcc:999:missing-root", str(caught.exception))

    def test_snapshot_resolves_card_references_for_every_status(self) -> None:
        active = active_experience()
        active["related_ids"] = ["HG-OLD-001"]
        active["conflicts"] = ["HG-OLD-001"]
        retired = inactive_experience(
            "HG-OLD-001",
            status="retired",
            related_ids=["HG-SSA-003"],
            conflicts=["HG-SSA-003"],
        )

        self.assertIsNone(validate_snapshot([mapped_intent()], [active, retired]))

        retired["conflicts"] = ["HG-MISSING-001"]
        with self.assertRaises(KnowledgeValidationError) as caught:
            validate_snapshot([mapped_intent()], [active, retired])
        self.assertIn("HG-OLD-001", str(caught.exception))
        self.assertIn("HG-MISSING-001", str(caught.exception))

    def test_duplicate_and_missing_references_are_actionable(self) -> None:
        intent = mapped_intent()
        intent["conflicting_intent_ids"] = [
            "hgcc:315:root-ssa-004",
            "hgcc:315:root-ssa-004",
        ]
        with self.assertRaisesRegex(
            KnowledgeValidationError, "hgcc:314:root-ssa-003"
        ):
            validate_intent_batch({"intents": [intent]})

        experience = active_experience()
        experience["related_ids"] = ["HG-OTHER-001", "HG-OTHER-001"]
        with self.assertRaisesRegex(KnowledgeValidationError, "HG-SSA-003"):
            validate_experience_batch({"experiences": [experience]})

    def test_schema_and_python_agree_on_real_calendar_dates(self) -> None:
        leap_day = active_experience()
        leap_day["verification"]["last_verified"] = "2024-02-29"
        valid_batch = {"experiences": [leap_day]}
        self.assert_schema_accepts("experience-batch.schema.json", valid_batch)
        self.assertIsNone(validate_experience_batch(valid_batch))

        for bad_date in ("2026-02-30", "2026-7-10"):
            experience = active_experience()
            experience["verification"]["last_verified"] = bad_date
            batch = {"experiences": [experience]}
            with self.subTest(date=bad_date):
                self.assert_rejected_by_both(
                    "experience-batch.schema.json",
                    batch,
                    validate_experience_batch,
                )

    def test_schema_date_format_assertion_rejects_impossible_date(self) -> None:
        schema = self.load_schema("experience-batch.schema.json")
        date_schema = schema["$defs"]["verification"]["properties"][
            "last_verified"
        ]

        with self.assertRaises(SchemaMismatch):
            _check_schema("2026-02-30", date_schema, schema)

    def test_top_level_and_record_fields_are_exact(self) -> None:
        intent_batch = {"intents": [mapped_intent()], "notes": "not canonical"}
        experience = active_experience()
        experience["advice"] = "not part of the approved contract"

        self.assert_rejected_by_both(
            "intent-batch.schema.json", intent_batch, validate_intent_batch
        )
        self.assert_rejected_by_both(
            "experience-batch.schema.json",
            {"experiences": [experience]},
            validate_experience_batch,
        )

    def test_mapped_intent_rejects_disposition_specific_extra_fields(self) -> None:
        intent = mapped_intent()
        intent["unresolvable_evidence"] = deepcopy(
            unresolvable_intent()["unresolvable_evidence"]
        )
        self.assert_rejected_by_both(
            "intent-batch.schema.json",
            {"intents": [intent]},
            validate_intent_batch,
        )


if __name__ == "__main__":
    unittest.main()
