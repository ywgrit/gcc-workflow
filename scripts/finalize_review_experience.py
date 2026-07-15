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
from scripts.review_knowledge import KnowledgeValidationError, validate_experience_batch


SCHEMA_VERSION = 1


def _read_optional_jsonl(path: Path) -> list[dict[str, Any]]:
    return read_jsonl(path) if path.exists() else []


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
                "recuration_run_manifest_digest": recuration_provenance[
                    "run_manifest_digest"
                ],
            }
        )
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
    run_digest = provenance.get("run_manifest_digest")
    if (
        not isinstance(run_digest, str)
        or len(run_digest) != 64
        or any(character not in "0123456789abcdef" for character in run_digest)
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
        base_by_id[card["id"]] = card
    return [base_by_id[card["id"]] for card in ordered_base]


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
    if recurated_cards is not None and recuration_provenance is not None:
        canonical = apply_recurated_cards(
            canonical, recurated_cards, recuration_provenance
        )
    payload = build_reconciliation_payload(ordered_drafts, groups, canonical)
    result = reconcile_experience_snapshot(
        ordered_intents,
        candidates,
        ordered_drafts,
        payload,
    )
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
