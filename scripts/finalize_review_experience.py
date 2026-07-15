#!/usr/bin/env python3
"""Prepare reconciliation stages and finalize canonical review experience."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Sequence

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.build_review_knowledge import (
    ReviewSourceError,
    _digest_file,
    _digest_value,
    _load_json,
    _reject_duplicate_keys,
    read_jsonl,
    reconcile_experience_snapshot,
    render_experience_knowledge,
    validate_complete_experience_snapshot,
    validate_rendered_experience_knowledge,
    write_json,
    write_jsonl,
)
from scripts.review_reconciliation import (
    ReconciliationError,
    assemble_canonical_cards,
    build_canonical_groups,
    build_reconciliation_payload,
    prepare_merge_runtime,
    prepare_relation_runtime,
)
from scripts.review_experience_audit import (
    _digest as _audit_digest,
    _manifest_digest as _audit_manifest_digest,
)
from scripts.review_knowledge import KnowledgeValidationError, validate_experience_batch


SCHEMA_VERSION = 1


def _read_optional_jsonl(path: Path) -> list[dict[str, Any]]:
    return read_jsonl(path) if path.exists() else []


def _read_json_array(path: Path) -> list[dict[str, Any]]:
    try:
        value = json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=_reject_duplicate_keys,
            parse_constant=lambda token: (_ for _ in ()).throw(
                ReviewSourceError(f"JSON contains non-finite number {token}")
            ),
        )
    except ReviewSourceError:
        raise
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ReviewSourceError(f"cannot read JSON array from {path}: {exc}") from exc
    if not isinstance(value, list) or any(not isinstance(item, dict) for item in value):
        raise ReviewSourceError(f"{path} must contain an array of objects")
    return value


def _read_json_string_array(path: Path) -> list[str]:
    try:
        value = json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=_reject_duplicate_keys,
            parse_constant=lambda token: (_ for _ in ()).throw(
                ReviewSourceError(f"JSON contains non-finite number {token}")
            ),
        )
    except ReviewSourceError:
        raise
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ReviewSourceError(f"cannot read JSON array from {path}: {exc}") from exc
    if not isinstance(value, list) or any(
        not isinstance(item, str) or not item for item in value
    ):
        raise ReviewSourceError(f"{path} must contain an array of nonempty strings")
    return value


def historical_card_conflicts(
    intents: Sequence[dict[str, Any]], draft_cards: Sequence[dict[str, Any]]
) -> list[tuple[str, str]]:
    """Expand intent-level conflicts into exact draft-card conflict pairs."""
    intents_by_id: dict[str, dict[str, Any]] = {}
    for index, intent in enumerate(intents, 1):
        intent_id = intent.get("intent_id") if isinstance(intent, dict) else None
        if not isinstance(intent_id, str) or not intent_id or intent_id in intents_by_id:
            raise ReconciliationError(f"intent {index} has an invalid or repeated ID")
        intents_by_id[intent_id] = intent
    cards_by_intent: dict[str, set[str]] = {}
    seen_cards: set[str] = set()
    for index, card in enumerate(draft_cards, 1):
        card_id = card.get("id") if isinstance(card, dict) else None
        source_intents = card.get("source_intents") if isinstance(card, dict) else None
        if (
            not isinstance(card_id, str)
            or not card_id
            or card_id in seen_cards
            or not isinstance(source_intents, list)
            or not source_intents
        ):
            raise ReconciliationError(f"draft card {index} has invalid lineage")
        seen_cards.add(card_id)
        for intent_id in source_intents:
            if intent_id not in intents_by_id:
                raise ReconciliationError(
                    f"draft card {card_id!r} references unknown intent {intent_id!r}"
                )
            cards_by_intent.setdefault(intent_id, set()).add(card_id)

    pairs: set[tuple[str, str]] = set()
    for intent_id, intent in intents_by_id.items():
        conflicts = intent.get("conflicting_intent_ids")
        if not isinstance(conflicts, list):
            raise ReconciliationError(f"intent {intent_id!r} has invalid conflicts")
        for conflict_id in conflicts:
            if conflict_id not in intents_by_id:
                raise ReconciliationError(
                    f"intent {intent_id!r} conflicts with unknown intent {conflict_id!r}"
                )
            for left_id in cards_by_intent.get(intent_id, set()):
                for right_id in cards_by_intent.get(conflict_id, set()):
                    if left_id == right_id:
                        raise ReconciliationError(
                            "one draft card collapses historically conflicting intents"
                        )
                    pairs.add(tuple(sorted((left_id, right_id))))
    return sorted(pairs)


def _snapshot_manifest(
    *,
    input_intents: Sequence[dict[str, Any]],
    candidates: dict[str, Any],
    draft_cards: Sequence[dict[str, Any]],
    relations: Sequence[dict[str, Any]],
    merged_cards: Sequence[dict[str, Any]],
    historical_conflicts: Sequence[tuple[str, str]],
    groups: Sequence[dict[str, Any]],
    result: dict[str, Any],
    render_manifest: dict[str, Any],
    intent_provenance: dict[str, Any],
    intent_ledger_digest: str,
    base_experience_digest: str | None = None,
    recuration_provenance: dict[str, Any] | None = None,
) -> dict[str, Any]:
    manifest: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "kind": "review_experience_snapshot",
        "input_intent_provenance_digest": intent_provenance["audit_digest"],
        "intent_source_set_digest": intent_provenance["source_set_digest"],
        "intent_ledger_digest": intent_ledger_digest,
        "input_intent_digest": _digest_value(list(input_intents)),
        "candidate_set_digest": candidates.get("candidate_set_digest"),
        "draft_card_digest": _digest_value(list(draft_cards)),
        "relation_digest": _digest_value(list(relations)),
        "merged_card_digest": _digest_value(list(merged_cards)),
        "historical_conflict_digest": _digest_value(
            [list(pair) for pair in historical_conflicts]
        ),
        "canonical_group_digest": _digest_value(list(groups)),
        "intent_digest": result["intent_digest"],
        "experience_digest": result["experience_digest"],
        "lineage_digest": result["lineage_digest"],
        "render_manifest_digest": render_manifest["manifest_digest"],
        "intent_count": len(result["intents"]),
        "experience_count": len(result["experiences"]),
        "draft_card_count": len(draft_cards),
        "relation_count": len(relations),
        "merged_group_count": len(merged_cards),
        "historical_conflict_count": len(historical_conflicts),
        "canonical_group_count": len(groups),
    }
    if recuration_provenance is not None:
        run_digests = recuration_provenance.get("run_manifest_digests") or [
            recuration_provenance["run_manifest_digest"]
        ]
        runtime_digests = recuration_provenance.get(
            "source_recuration_manifest_digests"
        ) or (
            [recuration_provenance["source_recuration_manifest_digest"]]
            if "source_recuration_manifest_digest" in recuration_provenance
            else []
        )
        ledger_digests = recuration_provenance.get("recurated_ledger_digests") or (
            [recuration_provenance["recurated_ledger_digest"]]
            if "recurated_ledger_digest" in recuration_provenance
            else []
        )
        manifest.update(
            {
                "base_experience_digest": base_experience_digest,
                "recuration_application_digest": recuration_provenance[
                    "application_digest"
                ],
                "recurated_experience_digest": recuration_provenance[
                    "recurated_experience_digest"
                ],
                "recurated_experience_count": len(
                    recuration_provenance["recurated_experience_ids"]
                ),
                "recuration_run_count": len(run_digests),
                "recuration_run_manifest_digests": run_digests,
            }
        )
        if runtime_digests:
            manifest["recuration_runtime_manifest_digests"] = runtime_digests
        if ledger_digests:
            manifest["recuration_ledger_digests"] = ledger_digests
        if len(run_digests) == 1:
            manifest["recuration_run_manifest_digest"] = run_digests[0]
    manifest["manifest_digest"] = _digest_value(manifest)
    return manifest


def _validate_input_intent_provenance(
    intents: Sequence[dict[str, Any]], provenance: dict[str, Any]
) -> None:
    audit_digest = provenance.get("audit_digest") if isinstance(provenance, dict) else None
    source_set_digest = (
        provenance.get("source_set_digest") if isinstance(provenance, dict) else None
    )
    if (
        not isinstance(provenance, dict)
        or provenance.get("schema_version") != SCHEMA_VERSION
        or provenance.get("kind") != "intent_recuration_application"
        or not isinstance(audit_digest, str)
        or audit_digest
        != _digest_value(
            {key: value for key, value in provenance.items() if key != "audit_digest"}
        )
        or not isinstance(source_set_digest, str)
        or len(source_set_digest) != 64
        or any(character not in "0123456789abcdef" for character in source_set_digest)
    ):
        raise ReconciliationError("input intent provenance differs from contract")
    if provenance.get("ledger_records_digest") != _digest_value(list(intents)):
        raise ReconciliationError("input intent provenance does not bind the ledger")


def _validated_manifest_digest(
    manifest: dict[str, Any], *, kind: str, label: str
) -> str:
    digest = manifest.get("manifest_digest") if isinstance(manifest, dict) else None
    if (
        not isinstance(manifest, dict)
        or manifest.get("schema_version") != SCHEMA_VERSION
        or manifest.get("kind") != kind
        or not isinstance(digest, str)
        or digest != _audit_manifest_digest(manifest)
    ):
        raise ReconciliationError(f"{label} differs from contract")
    return digest


def _recuration_verification_ids(
    evidence: dict[str, Any], *, batch_id: str
) -> dict[str, set[str]]:
    records = evidence.get("verification_evidence", [])
    if not isinstance(records, list):
        raise ReconciliationError(
            f"recuration batch {batch_id!r} has invalid verification evidence"
        )
    result = {"current_source": set(), "authoritative_sources": set()}
    for record in records:
        if not isinstance(record, dict):
            raise ReconciliationError(
                f"recuration batch {batch_id!r} has invalid verification evidence"
            )
        for field in result:
            items = record.get(field)
            if not isinstance(items, list):
                raise ReconciliationError(
                    f"recuration batch {batch_id!r} has invalid verification evidence"
                )
            for item in items:
                evidence_id = item.get("evidence_id") if isinstance(item, dict) else None
                if not isinstance(evidence_id, str) or not evidence_id:
                    raise ReconciliationError(
                        f"recuration batch {batch_id!r} has invalid verification evidence"
                    )
                result[field].add(evidence_id)
    return result


def build_experience_recuration_provenance(
    *,
    base_experiences: Sequence[dict[str, Any]],
    recurated_cards: Sequence[dict[str, Any]],
    batches_dir: Path | None = None,
    runtime_manifest: dict[str, Any] | None = None,
    run_manifest: dict[str, Any] | None = None,
    recurated_ledger_digest: str | None = None,
    run_bundles: Sequence[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Bind accepted primary and supplemental runs to one output ledger."""
    ordered_base = sorted(base_experiences, key=lambda card: card["id"])
    ordered_recurated = sorted(recurated_cards, key=lambda card: card["id"])
    try:
        validate_experience_batch({"experiences": ordered_base})
        validate_experience_batch({"experiences": ordered_recurated})
    except (KeyError, KnowledgeValidationError) as exc:
        raise ReconciliationError(f"recuration experience ledger is invalid: {exc}") from exc
    base_by_id = {card["id"]: card for card in ordered_base}
    recurated_by_id = {card["id"]: card for card in ordered_recurated}
    if len(base_by_id) != len(ordered_base) or len(recurated_by_id) != len(
        ordered_recurated
    ):
        raise ReconciliationError("recuration experience ledger repeats an ID")

    if run_bundles is None:
        if (
            batches_dir is None
            or runtime_manifest is None
            or run_manifest is None
            or recurated_ledger_digest is None
        ):
            raise ReconciliationError("recuration run bundle is incomplete")
        normalized_bundles: list[dict[str, Any]] = [
            {
                "batches_dir": batches_dir,
                "runtime_manifest": runtime_manifest,
                "run_manifest": run_manifest,
                "recurated_cards": ordered_recurated,
                "recurated_ledger_digest": recurated_ledger_digest,
            }
        ]
    else:
        if any(
            value is not None
            for value in (
                batches_dir,
                runtime_manifest,
                run_manifest,
                recurated_ledger_digest,
            )
        ):
            raise ReconciliationError("legacy and multi-run recuration inputs conflict")
        normalized_bundles = list(run_bundles)
        if not normalized_bundles:
            raise ReconciliationError("recuration requires at least one run bundle")

    selected_source_by_id: dict[str, dict[str, Any]] = {}
    accepted_cards_by_id: dict[str, dict[str, Any]] = {}
    accepted_verification_by_id: dict[str, dict[str, set[str]]] = {}
    run_summaries: list[dict[str, Any]] = []
    for ordinal, bundle in enumerate(normalized_bundles, 1):
        required = {
            "batches_dir",
            "runtime_manifest",
            "run_manifest",
            "recurated_cards",
            "recurated_ledger_digest",
        }
        if not isinstance(bundle, dict) or set(bundle) != required:
            raise ReconciliationError(f"recuration run bundle {ordinal} is invalid")
        bundle_root = bundle["batches_dir"]
        bundle_runtime = bundle["runtime_manifest"]
        bundle_run = bundle["run_manifest"]
        bundle_cards = bundle["recurated_cards"]
        bundle_ledger_digest = bundle["recurated_ledger_digest"]
        if not isinstance(bundle_root, Path) or not isinstance(bundle_cards, list):
            raise ReconciliationError(f"recuration run bundle {ordinal} is invalid")
        ordered_bundle_cards = sorted(bundle_cards, key=lambda card: card["id"])
        try:
            validate_experience_batch({"experiences": ordered_bundle_cards})
        except (KeyError, KnowledgeValidationError) as exc:
            raise ReconciliationError(
                f"recuration run bundle {ordinal} output is invalid: {exc}"
            ) from exc
        bundle_cards_by_id = {card["id"]: card for card in ordered_bundle_cards}
        if len(bundle_cards_by_id) != len(ordered_bundle_cards):
            raise ReconciliationError("recuration run output repeats an ID")

        runtime_digest = _validated_manifest_digest(
            bundle_runtime,
            kind="review_experience_recuration",
            label="recuration runtime manifest",
        )
        run_digest = _validated_manifest_digest(
            bundle_run,
            kind="review_experience_recuration_run",
            label="recuration run manifest",
        )
        if bundle_run.get("runtime_manifest_digest") != runtime_digest:
            raise ReconciliationError("recuration run belongs to a different runtime")
        if (
            not isinstance(bundle_ledger_digest, str)
            or len(bundle_ledger_digest) != 64
            or any(
                character not in "0123456789abcdef"
                for character in bundle_ledger_digest
            )
            or bundle_run.get("recurated_ledger_digest") != bundle_ledger_digest
        ):
            raise ReconciliationError("recuration run does not bind the output ledger")

        entries = bundle_runtime.get("batches")
        states = bundle_run.get("batches")
        if (
            not isinstance(entries, list)
            or bundle_runtime.get("batch_count") != len(entries)
            or not isinstance(states, list)
            or len(states) != len(entries)
        ):
            raise ReconciliationError("recuration batch inventory is invalid")
        states_by_id = {
            state.get("batch_id"): state for state in states if isinstance(state, dict)
        }
        if len(states_by_id) != len(states):
            raise ReconciliationError("recuration run repeats a batch")

        bundle_source_ids: list[str] = []
        bundle_source_cards: list[dict[str, Any]] = []
        accepted_ids: set[str] = set()
        batches_root = bundle_root.resolve()
        for entry in entries:
            if not isinstance(entry, dict):
                raise ReconciliationError("recuration batch inventory is invalid")
            batch_id = entry.get("batch_id")
            path_value = entry.get("path")
            if (
                not isinstance(batch_id, str)
                or not batch_id
                or not isinstance(path_value, str)
                or not path_value
                or Path(path_value).name != path_value
            ):
                raise ReconciliationError("recuration batch identity is invalid")
            batch_path = batches_root / path_value
            if (
                batch_path.is_symlink()
                or not batch_path.is_file()
                or _digest_file(batch_path) != entry.get("digest")
                or batch_path.stat().st_size != entry.get("bytes")
            ):
                raise ReconciliationError(f"recuration batch {batch_id!r} changed")
            batch = _load_json(batch_path)
            targets = batch.get("targets")
            if (
                batch.get("schema_version") != SCHEMA_VERSION
                or batch.get("batch_id") != batch_id
                or not isinstance(targets, list)
                or entry.get("experience_count") != len(targets)
            ):
                raise ReconciliationError(f"recuration batch {batch_id!r} is invalid")
            batch_ids: list[str] = []
            batch_verification_by_id: dict[str, dict[str, set[str]]] = {}
            for target in targets:
                experience_id = (
                    target.get("canonical_id") if isinstance(target, dict) else None
                )
                evidence = (
                    target.get("current_evidence") if isinstance(target, dict) else None
                )
                source_card = (
                    evidence.get("experience") if isinstance(evidence, dict) else None
                )
                if (
                    not isinstance(experience_id, str)
                    or not experience_id
                    or not isinstance(source_card, dict)
                    or source_card.get("id") != experience_id
                    or base_by_id.get(experience_id) != source_card
                ):
                    raise ReconciliationError(
                        f"recuration batch {batch_id!r} does not bind its source card"
                    )
                prior_source = selected_source_by_id.get(experience_id)
                if prior_source is not None and prior_source != source_card:
                    raise ReconciliationError("recuration runs disagree on a source card")
                selected_source_by_id[experience_id] = source_card
                batch_verification_by_id[experience_id] = (
                    _recuration_verification_ids(
                        evidence,
                        batch_id=batch_id,
                    )
                )
                batch_ids.append(experience_id)
                bundle_source_ids.append(experience_id)
                bundle_source_cards.append(source_card)
            if (
                len(batch_ids) != len(set(batch_ids))
                or _audit_digest(batch_ids) != entry.get("experience_ids_digest")
            ):
                raise ReconciliationError(
                    f"recuration batch {batch_id!r} coverage changed"
                )
            state = states_by_id.get(batch_id)
            if (
                not isinstance(state, dict)
                or state.get("batch_digest") != entry.get("digest")
                or state.get("experience_count") != entry.get("experience_count")
                or state.get("experience_ids_digest")
                != entry.get("experience_ids_digest")
                or state.get("status") not in {"accepted", "failed", "pending"}
            ):
                raise ReconciliationError("recuration run batch state is invalid")
            if state["status"] == "accepted":
                output_digest = state.get("output_digest")
                if (
                    state.get("tool_failure") is not None
                    or not isinstance(output_digest, str)
                    or len(output_digest) != 64
                    or any(
                        character not in "0123456789abcdef"
                        for character in output_digest
                    )
                ):
                    raise ReconciliationError("accepted recuration batch is invalid")
                accepted_ids.update(batch_ids)
                for experience_id in batch_ids:
                    accepted = accepted_verification_by_id.setdefault(
                        experience_id,
                        {"current_source": set(), "authoritative_sources": set()},
                    )
                    supplied = batch_verification_by_id[experience_id]
                    for field in accepted:
                        accepted[field].update(supplied[field])

        if (
            len(bundle_source_ids) != len(set(bundle_source_ids))
            or bundle_runtime.get("experience_count") != len(bundle_source_ids)
            or bundle_run.get("experience_count") != len(bundle_source_ids)
            or bundle_runtime.get("source_experience_digest")
            != _audit_digest(bundle_source_cards)
        ):
            raise ReconciliationError("recuration source coverage is invalid")
        if set(bundle_cards_by_id) != accepted_ids:
            raise ReconciliationError("recuration run is not fully accepted")
        for experience_id, card in bundle_cards_by_id.items():
            base = base_by_id[experience_id]
            for field in ("status", "source_intents", "related_ids", "conflicts"):
                if card[field] != base[field]:
                    raise ReconciliationError(
                        f"recurated experience {experience_id!r} changes frozen field {field!r}"
                    )
            if (
                card["verification"]["last_verified"]
                != base["verification"]["last_verified"]
            ):
                raise ReconciliationError(
                    f"recurated experience {experience_id!r} changes verification date"
                )
            prior = accepted_cards_by_id.get(experience_id)
            if prior is not None and prior != card:
                raise ReconciliationError("accepted recuration runs disagree on output")
            accepted_cards_by_id[experience_id] = card
        run_summaries.append(
            {
                "runtime_manifest_digest": runtime_digest,
                "run_manifest_digest": run_digest,
                "recurated_ledger_digest": bundle_ledger_digest,
                "accepted_experience_count": len(accepted_ids),
                "accepted_experience_ids_digest": _digest_value(sorted(accepted_ids)),
                "model": bundle_run.get("model"),
                "effort": bundle_run.get("effort"),
            }
        )

    ordered_selected_ids = sorted(selected_source_by_id)
    if (
        sorted(recurated_by_id) != ordered_selected_ids
        or accepted_cards_by_id != recurated_by_id
    ):
        raise ReconciliationError("recuration output coverage is invalid")
    model_effort = {(item["model"], item["effort"]) for item in run_summaries}
    if len(model_effort) != 1 or any(
        not isinstance(value, str) or not value
        for pair in model_effort
        for value in pair
    ):
        raise ReconciliationError("recuration runs use inconsistent model settings")
    model, effort = next(iter(model_effort))

    provenance: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "kind": "experience_recuration_application",
        "source_experience_digest": _digest_value(ordered_base),
        "source_recuration_manifest_digests": [
            item["runtime_manifest_digest"] for item in run_summaries
        ],
        "selected_source_experience_digest": _digest_value(
            [selected_source_by_id[experience_id] for experience_id in ordered_selected_ids]
        ),
        "recurated_experience_ids": ordered_selected_ids,
        "recurated_experience_digest": _digest_value(ordered_recurated),
        "verification_evidence_by_experience": {
            experience_id: {
                field: sorted(values)
                for field, values in accepted_verification_by_id.get(
                    experience_id,
                    {"current_source": set(), "authoritative_sources": set()},
                ).items()
            }
            for experience_id in ordered_selected_ids
        },
        "recurated_ledger_digests": [
            item["recurated_ledger_digest"] for item in run_summaries
        ],
        "run_manifest_digests": [item["run_manifest_digest"] for item in run_summaries],
        "runs": run_summaries,
        "model": model,
        "effort": effort,
    }
    if len(run_summaries) == 1:
        provenance.update(
            {
                "source_recuration_manifest_digest": run_summaries[0][
                    "runtime_manifest_digest"
                ],
                "recurated_ledger_digest": run_summaries[0][
                    "recurated_ledger_digest"
                ],
                "run_manifest_digest": run_summaries[0]["run_manifest_digest"],
            }
        )
    provenance["application_digest"] = _digest_value(provenance)
    return provenance


def apply_recurated_cards(
    canonical: Sequence[dict[str, Any]],
    recurated_cards: Sequence[dict[str, Any]],
    provenance: dict[str, Any],
) -> list[dict[str, Any]]:
    """Replace semantic cards while preserving canonical identity and lineage."""
    ordered_base = sorted(canonical, key=lambda card: card["id"])
    ordered_recurated = sorted(recurated_cards, key=lambda card: card["id"])
    application_digest = (
        provenance.get("application_digest") if isinstance(provenance, dict) else None
    )
    if (
        not isinstance(provenance, dict)
        or provenance.get("schema_version") != SCHEMA_VERSION
        or provenance.get("kind") != "experience_recuration_application"
        or not isinstance(application_digest, str)
        or application_digest
        != _digest_value(
            {key: value for key, value in provenance.items() if key != "application_digest"}
        )
        or provenance.get("source_experience_digest") != _digest_value(ordered_base)
        or provenance.get("recurated_experience_digest")
        != _digest_value(ordered_recurated)
        or provenance.get("recurated_experience_ids")
        != [card["id"] for card in ordered_recurated]
    ):
        raise ReconciliationError("experience recuration provenance differs from contract")
    run_digests = provenance.get("run_manifest_digests")
    if run_digests is None:
        run_digests = [provenance.get("run_manifest_digest")]
    if (
        not isinstance(run_digests, list)
        or not run_digests
        or len(run_digests) != len(set(run_digests))
        or any(
            not isinstance(run_digest, str)
            or len(run_digest) != 64
            or any(character not in "0123456789abcdef" for character in run_digest)
            for run_digest in run_digests
        )
        or (
            provenance.get("run_manifest_digest") is not None
            and run_digests != [provenance["run_manifest_digest"]]
        )
    ):
        raise ReconciliationError("experience recuration run digest is invalid")
    try:
        validate_experience_batch({"experiences": ordered_recurated})
    except KnowledgeValidationError as exc:
        raise ReconciliationError(f"recurated experiences are invalid: {exc}") from exc

    base_by_id = {card["id"]: card for card in ordered_base}
    if len(base_by_id) != len(ordered_base) or any(
        card["id"] not in base_by_id for card in ordered_recurated
    ):
        raise ReconciliationError("recurated experience coverage is invalid")
    evidence_by_id = provenance.get("verification_evidence_by_experience", {})
    if not isinstance(evidence_by_id, dict) or (
        evidence_by_id
        and sorted(evidence_by_id) != [card["id"] for card in ordered_recurated]
    ):
        raise ReconciliationError("recuration verification evidence is invalid")
    for card in ordered_recurated:
        base = base_by_id[card["id"]]
        for field in ("status", "source_intents", "related_ids", "conflicts"):
            if card[field] != base[field]:
                raise ReconciliationError(
                    f"recurated experience {card['id']!r} changes frozen field {field!r}"
                )
        if (
            card["verification"]["last_verified"]
            != base["verification"]["last_verified"]
        ):
            raise ReconciliationError(
                f"recurated experience {card['id']!r} changes verification date"
            )
        supplied = evidence_by_id.get(
            card["id"], {"current_source": [], "authoritative_sources": []}
        )
        if not isinstance(supplied, dict) or set(supplied) != {
            "current_source",
            "authoritative_sources",
        }:
            raise ReconciliationError("recuration verification evidence is invalid")
        for field in ("current_source", "authoritative_sources"):
            supplied_ids = supplied[field]
            if (
                not isinstance(supplied_ids, list)
                or supplied_ids != sorted(set(supplied_ids))
                or any(not isinstance(item, str) or not item for item in supplied_ids)
            ):
                raise ReconciliationError("recuration verification evidence is invalid")
            added_ids = set(card["verification"][field]) - set(
                base["verification"][field]
            )
            if not added_ids <= set(supplied_ids):
                raise ReconciliationError(
                    f"recurated experience {card['id']!r} cites unsupplied "
                    "verification evidence"
                )
        base_by_id[card["id"]] = card
    return [base_by_id[card["id"]] for card in ordered_base]


def revise_experience_snapshot(
    *,
    source_snapshot: Path,
    draft_cards: Sequence[dict[str, Any]],
    recurated_cards: Sequence[dict[str, Any]],
    recuration_provenance: dict[str, Any],
    output_dir: Path,
) -> dict[str, Any]:
    """Apply one audited recuration layer to an immutable canonical snapshot."""
    if output_dir.exists():
        raise ReconciliationError("revised snapshot output already exists")
    manifest = _load_json(source_snapshot / "snapshot-manifest.json")
    if (
        not isinstance(manifest, dict)
        or manifest.get("schema_version") != SCHEMA_VERSION
        or manifest.get("kind") != "review_experience_snapshot"
        or manifest.get("manifest_digest")
        != _digest_value(
            {key: value for key, value in manifest.items() if key != "manifest_digest"}
        )
    ):
        raise ReconciliationError("source snapshot manifest is invalid")

    intents_path = source_snapshot / "intent-ledger.jsonl"
    intents = read_jsonl(intents_path)
    experiences = _read_json_array(source_snapshot / "experiences.json")
    groups = _read_json_array(source_snapshot / "reconciliation-groups.json")
    lineage = _read_json_array(source_snapshot / "reconciliation-lineage.json")
    relations = read_jsonl(source_snapshot / "relation-ledger.jsonl")
    merged_cards = _read_json_array(source_snapshot / "merged-experiences.json")
    ordered_drafts = sorted(draft_cards, key=lambda card: card["id"])
    expected = {
        "intent_ledger_digest": _digest_file(intents_path),
        "intent_digest": _digest_value(sorted(intents, key=lambda item: item["intent_id"])),
        "experience_digest": _digest_value(
            sorted(experiences, key=lambda item: item["id"])
        ),
        "canonical_group_digest": _digest_value(groups),
        "lineage_digest": _digest_value(lineage),
        "relation_digest": _digest_value(relations),
        "merged_card_digest": _digest_value(merged_cards),
        "draft_card_digest": _digest_value(ordered_drafts),
    }
    if any(manifest.get(field) != digest for field, digest in expected.items()):
        raise ReconciliationError("source snapshot artifacts differ from manifest")
    counts = {
        "intent_count": len(intents),
        "experience_count": len(experiences),
        "canonical_group_count": len(groups),
        "relation_count": len(relations),
        "merged_group_count": len(merged_cards),
        "draft_card_count": len(ordered_drafts),
    }
    if any(manifest.get(field) != count for field, count in counts.items()):
        raise ReconciliationError("source snapshot counts differ from manifest")
    validate_complete_experience_snapshot(intents, experiences)
    validate_rendered_experience_knowledge(intents, experiences, source_snapshot)

    revised = apply_recurated_cards(
        experiences,
        recurated_cards,
        recuration_provenance,
    )
    validate_complete_experience_snapshot(intents, revised)
    source_ids_path = source_snapshot / "recurated-experience-ids.json"
    source_ids: list[str] = []
    if source_ids_path.exists():
        loaded_ids = _read_json_string_array(source_ids_path)
        expected_source_id_count = manifest.get(
            "cumulative_recurated_experience_count",
            manifest.get("recurated_experience_count"),
        )
        if (
            loaded_ids != sorted(set(loaded_ids))
            or expected_source_id_count != len(loaded_ids)
            or not set(loaded_ids) <= {card["id"] for card in experiences}
        ):
            raise ReconciliationError("source recuration inventory is invalid")
        source_ids = loaded_ids
    cumulative_ids = sorted(
        set(source_ids) | set(recuration_provenance["recurated_experience_ids"])
    )

    render_manifest = render_experience_knowledge(intents, revised, output_dir)
    write_jsonl(output_dir / "intent-ledger.jsonl", intents)
    write_json(output_dir / "experiences.json", revised)
    write_json(output_dir / "reconciliation-groups.json", groups)
    write_json(output_dir / "reconciliation-lineage.json", lineage)
    write_jsonl(output_dir / "relation-ledger.jsonl", relations)
    write_json(output_dir / "merged-experiences.json", merged_cards)
    write_json(output_dir / "recurated-experience-ids.json", cumulative_ids)
    validate_rendered_experience_knowledge(intents, revised, output_dir)

    run_digests = recuration_provenance.get("run_manifest_digests") or [
        recuration_provenance["run_manifest_digest"]
    ]
    runtime_digests = recuration_provenance.get(
        "source_recuration_manifest_digests", []
    )
    ledger_digests = recuration_provenance.get("recurated_ledger_digests", [])
    revised_manifest = {
        key: value for key, value in manifest.items() if key != "manifest_digest"
    }
    revised_manifest.update(
        {
            "source_snapshot_manifest_digest": manifest["manifest_digest"],
            "snapshot_revision": manifest.get("snapshot_revision", 0) + 1,
            "base_experience_digest": manifest["experience_digest"],
            "experience_digest": _digest_value(revised),
            "render_manifest_digest": render_manifest["manifest_digest"],
            "recuration_application_digest": recuration_provenance[
                "application_digest"
            ],
            "recurated_experience_digest": recuration_provenance[
                "recurated_experience_digest"
            ],
            "recurated_experience_count": len(
                recuration_provenance["recurated_experience_ids"]
            ),
            "recuration_run_count": len(run_digests),
            "recuration_run_manifest_digests": run_digests,
            "cumulative_recurated_experience_count": len(cumulative_ids),
            "cumulative_recurated_experience_ids_digest": _digest_value(
                cumulative_ids
            ),
        }
    )
    if runtime_digests:
        revised_manifest["recuration_runtime_manifest_digests"] = runtime_digests
    if ledger_digests:
        revised_manifest["recuration_ledger_digests"] = ledger_digests
    if len(run_digests) == 1:
        revised_manifest["recuration_run_manifest_digest"] = run_digests[0]
    else:
        revised_manifest.pop("recuration_run_manifest_digest", None)
    revised_manifest["manifest_digest"] = _digest_value(revised_manifest)
    write_json(output_dir / "snapshot-manifest.json", revised_manifest)
    return revised_manifest


def finalize_experience_snapshot(
    *,
    intents: Sequence[dict[str, Any]],
    candidates: dict[str, Any],
    draft_cards: Sequence[dict[str, Any]],
    relations: Sequence[dict[str, Any]],
    merged_cards: Sequence[dict[str, Any]],
    intent_provenance: dict[str, Any],
    output_dir: Path,
    recurated_cards: Sequence[dict[str, Any]] | None = None,
    recuration_provenance: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate, assemble, render, and manifest one canonical snapshot."""
    ordered_intents = sorted(intents, key=lambda item: item["intent_id"])
    ordered_drafts = sorted(draft_cards, key=lambda item: item["id"])
    ordered_relations = sorted(
        relations, key=lambda item: (item["left_id"], item["right_id"])
    )
    ordered_merged = sorted(merged_cards, key=lambda item: item["id"])
    _validate_input_intent_provenance(ordered_intents, intent_provenance)
    historical = historical_card_conflicts(ordered_intents, ordered_drafts)
    groups = build_canonical_groups(
        ordered_drafts,
        ordered_relations,
        historical_conflicts=historical,
    )
    canonical = assemble_canonical_cards(
        ordered_drafts,
        groups,
        ordered_merged,
        relations=ordered_relations,
        historical_conflicts=historical,
    )
    base_experience_digest = _digest_value(canonical)
    if (recurated_cards is None) != (recuration_provenance is None):
        raise ReconciliationError(
            "recurated cards and recuration provenance must be supplied together"
        )
    payload = build_reconciliation_payload(ordered_drafts, groups, canonical)
    result = reconcile_experience_snapshot(
        ordered_intents,
        candidates,
        ordered_drafts,
        payload,
    )
    if recurated_cards is not None and recuration_provenance is not None:
        result["experiences"] = apply_recurated_cards(
            result["experiences"], recurated_cards, recuration_provenance
        )
        result["experience_digest"] = _digest_value(result["experiences"])
    validate_complete_experience_snapshot(result["intents"], result["experiences"])

    output_dir.mkdir(parents=True, exist_ok=True)
    render_manifest = render_experience_knowledge(
        result["intents"], result["experiences"], output_dir
    )
    write_jsonl(output_dir / "intent-ledger.jsonl", result["intents"])
    write_json(output_dir / "experiences.json", result["experiences"])
    write_json(output_dir / "reconciliation-groups.json", groups)
    write_json(output_dir / "reconciliation-lineage.json", result["lineage"])
    write_jsonl(output_dir / "relation-ledger.jsonl", ordered_relations)
    write_json(output_dir / "merged-experiences.json", ordered_merged)
    validate_rendered_experience_knowledge(
        result["intents"], result["experiences"], output_dir
    )
    manifest = _snapshot_manifest(
        input_intents=ordered_intents,
        candidates=candidates,
        draft_cards=ordered_drafts,
        relations=ordered_relations,
        merged_cards=ordered_merged,
        historical_conflicts=historical,
        groups=groups,
        result=result,
        render_manifest=render_manifest,
        intent_provenance=intent_provenance,
        intent_ledger_digest=_digest_file(output_dir / "intent-ledger.jsonl"),
        base_experience_digest=base_experience_digest,
        recuration_provenance=recuration_provenance,
    )
    write_json(output_dir / "snapshot-manifest.json", manifest)
    return manifest


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Prepare and finalize canonical Gerrit review experience"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    relations = subparsers.add_parser("prepare-relations")
    relations.add_argument("--draft-ledger", type=Path, required=True)
    relations.add_argument("--output-dir", type=Path, required=True)
    relations.add_argument("--max-neighbors", type=int, default=4)
    relations.add_argument("--minimum-score", type=float, default=0.35)
    relations.add_argument("--max-cards", type=int, default=12)
    relations.add_argument("--max-pairs", type=int, default=24)

    merges = subparsers.add_parser("prepare-merges")
    merges.add_argument("--intents", type=Path, required=True)
    merges.add_argument("--draft-ledger", type=Path, required=True)
    merges.add_argument("--relations-ledger", type=Path, required=True)
    merges.add_argument("--output-dir", type=Path, required=True)
    merges.add_argument("--max-groups", type=int, default=4)
    merges.add_argument("--max-cards", type=int, default=12)

    provenance = subparsers.add_parser("build-recuration-provenance")
    provenance.add_argument("--base-experiences", type=Path, required=True)
    provenance.add_argument("--batches-dir", type=Path, required=True)
    provenance.add_argument("--primary-recurated-ledger", type=Path)
    provenance.add_argument("--recurated-ledger", type=Path, required=True)
    provenance.add_argument("--run-manifest", type=Path, required=True)
    provenance.add_argument(
        "--supplemental-batches-dir", type=Path, action="append", default=[]
    )
    provenance.add_argument(
        "--supplemental-recurated-ledger", type=Path, action="append", default=[]
    )
    provenance.add_argument(
        "--supplemental-run-manifest", type=Path, action="append", default=[]
    )
    provenance.add_argument("--output", type=Path, required=True)

    apply_recuration = subparsers.add_parser("apply-recuration")
    apply_recuration.add_argument("--base-experiences", type=Path, required=True)
    apply_recuration.add_argument("--recurated-ledger", type=Path, required=True)
    apply_recuration.add_argument(
        "--recuration-provenance", type=Path, required=True
    )
    apply_recuration.add_argument("--output", type=Path, required=True)

    revise = subparsers.add_parser("revise")
    revise.add_argument("--source-snapshot", type=Path, required=True)
    revise.add_argument("--draft-ledger", type=Path, required=True)
    revise.add_argument("--recurated-ledger", type=Path, required=True)
    revise.add_argument("--recuration-provenance", type=Path, required=True)
    revise.add_argument("--output-dir", type=Path, required=True)

    finalize = subparsers.add_parser("finalize")
    finalize.add_argument("--intents", type=Path, required=True)
    finalize.add_argument("--candidates", type=Path, required=True)
    finalize.add_argument("--draft-ledger", type=Path, required=True)
    finalize.add_argument("--relations-ledger", type=Path, required=True)
    finalize.add_argument("--merged-ledger", type=Path, required=True)
    finalize.add_argument("--intent-provenance", type=Path, required=True)
    finalize.add_argument("--recurated-ledger", type=Path)
    finalize.add_argument("--recuration-provenance", type=Path)
    finalize.add_argument("--output-dir", type=Path, required=True)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "prepare-relations":
            result = prepare_relation_runtime(
                read_jsonl(args.draft_ledger),
                args.output_dir,
                max_neighbors=args.max_neighbors,
                minimum_score=args.minimum_score,
                max_cards=args.max_cards,
                max_pairs=args.max_pairs,
            )
        elif args.command == "prepare-merges":
            intents = read_jsonl(args.intents)
            drafts = read_jsonl(args.draft_ledger)
            relations = _read_optional_jsonl(args.relations_ledger)
            historical = historical_card_conflicts(intents, drafts)
            groups = build_canonical_groups(
                drafts, relations, historical_conflicts=historical
            )
            result = prepare_merge_runtime(
                drafts,
                groups,
                relations,
                args.output_dir,
                max_groups=args.max_groups,
                max_cards=args.max_cards,
            )
            write_json(args.output_dir / "canonical-groups.json", groups)
            write_json(
                args.output_dir / "historical-conflicts.json",
                [list(pair) for pair in historical],
            )
        elif args.command == "build-recuration-provenance":
            supplemental_counts = {
                len(args.supplemental_batches_dir),
                len(args.supplemental_recurated_ledger),
                len(args.supplemental_run_manifest),
            }
            if len(supplemental_counts) != 1:
                raise ReconciliationError(
                    "supplemental recuration inputs must be supplied together"
                )
            primary_ledger = args.primary_recurated_ledger or args.recurated_ledger
            run_bundles = [
                {
                    "batches_dir": args.batches_dir,
                    "runtime_manifest": _load_json(args.batches_dir / "manifest.json"),
                    "run_manifest": _load_json(args.run_manifest),
                    "recurated_cards": read_jsonl(primary_ledger),
                    "recurated_ledger_digest": _digest_file(primary_ledger),
                }
            ]
            for batches_dir, ledger, run_manifest in zip(
                args.supplemental_batches_dir,
                args.supplemental_recurated_ledger,
                args.supplemental_run_manifest,
                strict=True,
            ):
                run_bundles.append(
                    {
                        "batches_dir": batches_dir,
                        "runtime_manifest": _load_json(batches_dir / "manifest.json"),
                        "run_manifest": _load_json(run_manifest),
                        "recurated_cards": read_jsonl(ledger),
                        "recurated_ledger_digest": _digest_file(ledger),
                    }
                )
            result = build_experience_recuration_provenance(
                base_experiences=_read_json_array(args.base_experiences),
                recurated_cards=read_jsonl(args.recurated_ledger),
                run_bundles=run_bundles,
            )
            write_json(args.output, result)
        elif args.command == "apply-recuration":
            provenance = _load_json(args.recuration_provenance)
            recurated_cards = read_jsonl(args.recurated_ledger)
            experiences = apply_recurated_cards(
                _read_json_array(args.base_experiences),
                recurated_cards,
                provenance,
            )
            write_json(args.output, experiences)
            result = {
                "experience_count": len(experiences),
                "experience_digest": _digest_value(experiences),
                "recurated_experience_count": len(recurated_cards),
                "recuration_application_digest": provenance["application_digest"],
            }
        elif args.command == "revise":
            result = revise_experience_snapshot(
                source_snapshot=args.source_snapshot,
                draft_cards=read_jsonl(args.draft_ledger),
                recurated_cards=read_jsonl(args.recurated_ledger),
                recuration_provenance=_load_json(args.recuration_provenance),
                output_dir=args.output_dir,
            )
        else:
            intent_provenance = _load_json(args.intent_provenance)
            if intent_provenance.get("ledger_digest") != _digest_file(args.intents):
                raise ReconciliationError(
                    "input intent provenance does not bind the ledger file"
                )
            result = finalize_experience_snapshot(
                intents=read_jsonl(args.intents),
                candidates=_load_json(args.candidates),
                draft_cards=read_jsonl(args.draft_ledger),
                relations=_read_optional_jsonl(args.relations_ledger),
                merged_cards=_read_optional_jsonl(args.merged_ledger),
                intent_provenance=intent_provenance,
                output_dir=args.output_dir,
                recurated_cards=(
                    read_jsonl(args.recurated_ledger)
                    if args.recurated_ledger is not None
                    else None
                ),
                recuration_provenance=(
                    _load_json(args.recuration_provenance)
                    if args.recuration_provenance is not None
                    else None
                ),
            )
    except (OSError, ReviewSourceError, ReconciliationError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
