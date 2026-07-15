#!/usr/bin/env python3
"""Build and validate audit-driven review-experience recuration work."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from copy import deepcopy
from pathlib import Path
from typing import Any, Sequence

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.build_review_knowledge import (
    _digest_file,
    _load_json,
    read_jsonl,
    write_jsonl,
)
from scripts.review_experience_audit import (
    _atomic_write,
    _digest,
    _experience_evidence_bundle,
    _json_bytes,
    _load_audit_ledger,
    _manifest_digest,
    _verification_index,
    build_curation_source_index,
)
from scripts.review_knowledge import (
    KnowledgeValidationError,
    validate_experience_batch,
)


SCHEMA_VERSION = 1
_AUDIT_DISPOSITIONS = frozenset({"accept", "recurate", "manual_review"})
_HEX_DIGITS = frozenset("0123456789abcdef")


class RecurationError(RuntimeError):
    """Audit-driven recuration input or output violates its contract."""


def _load_json_value(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RecurationError(f"cannot read recuration JSON {path}: {exc}") from exc


def _unique_index(
    records: Sequence[dict[str, Any]], id_field: str, label: str
) -> dict[str, dict[str, Any]]:
    indexed: dict[str, dict[str, Any]] = {}
    for ordinal, record in enumerate(records, 1):
        record_id = record.get(id_field) if isinstance(record, dict) else None
        if (
            not isinstance(record_id, str)
            or not record_id
            or record_id in indexed
        ):
            raise RecurationError(f"{label} {ordinal} has an invalid or repeated ID")
        indexed[record_id] = record
    return indexed


def select_recuration_targets(
    *,
    selection: Sequence[dict[str, Any]],
    audit_ledgers: Sequence[Sequence[dict[str, Any]]],
    intents: Sequence[dict[str, Any]],
    experiences: Sequence[dict[str, Any]],
) -> dict[str, Any]:
    """Map every non-accepted diagnostic target to its canonical records."""
    selection_by_id = _unique_index(selection, "target_id", "audit selection target")
    intents_by_id = _unique_index(intents, "intent_id", "intent")
    experiences_by_id = _unique_index(experiences, "id", "experience")

    records_by_target: dict[str, list[dict[str, Any]]] = {}
    session_ids: set[str] = set()
    for ledger_ordinal, ledger in enumerate(audit_ledgers, 1):
        ledger_session: str | None = None
        covered: set[str] = set()
        for line_number, record in enumerate(ledger, 1):
            session_id = record.get("session_id") if isinstance(record, dict) else None
            verdict = record.get("verdict") if isinstance(record, dict) else None
            target_id = verdict.get("target_id") if isinstance(verdict, dict) else None
            disposition = (
                verdict.get("disposition") if isinstance(verdict, dict) else None
            )
            if (
                not isinstance(session_id, str)
                or not session_id
                or not isinstance(target_id, str)
                or not target_id
                or disposition not in _AUDIT_DISPOSITIONS
            ):
                raise RecurationError(
                    f"audit ledger {ledger_ordinal} line {line_number} is invalid"
                )
            if target_id not in selection_by_id:
                raise RecurationError(
                    f"audit verdict {target_id!r} is outside the frozen selection"
                )
            if ledger_session is None:
                ledger_session = session_id
            elif ledger_session != session_id:
                raise RecurationError(
                    f"audit ledger {ledger_ordinal} mixes session identities"
                )
            if target_id in covered:
                raise RecurationError(
                    f"audit ledger {ledger_ordinal} repeats target {target_id!r}"
                )
            covered.add(target_id)
            records_by_target.setdefault(target_id, []).append(deepcopy(record))
        if ledger_session is None:
            raise RecurationError(f"audit ledger {ledger_ordinal} is empty")
        if ledger_session in session_ids:
            raise RecurationError(f"audit session {ledger_session!r} is repeated")
        session_ids.add(ledger_session)

    failed_target_ids = sorted(
        target_id
        for target_id, records in records_by_target.items()
        if any(record["verdict"]["disposition"] != "accept" for record in records)
    )
    experience_ids: set[str] = set()
    unresolvable_intent_ids: set[str] = set()
    target_experience_ids: dict[str, list[str]] = {}
    for target_id in failed_target_ids:
        target = selection_by_id[target_id]
        target_kind = target.get("target_kind")
        record_id = target.get("record_id")
        if not isinstance(record_id, str) or not record_id:
            raise RecurationError(f"audit target {target_id!r} has no record ID")
        if target_kind == "experience":
            if record_id not in experiences_by_id:
                raise RecurationError(
                    f"audit target {target_id!r} references a missing experience"
                )
            mapped_ids = [record_id]
        elif target_kind == "mapped_intent":
            intent = intents_by_id.get(record_id)
            mapped_ids = intent.get("experience_ids") if intent is not None else None
            if (
                intent is None
                or intent.get("disposition") != "mapped"
                or not isinstance(mapped_ids, list)
                or not mapped_ids
                or any(experience_id not in experiences_by_id for experience_id in mapped_ids)
            ):
                raise RecurationError(
                    f"audit target {target_id!r} has invalid mapped experiences"
                )
        elif target_kind == "unresolvable_intent":
            intent = intents_by_id.get(record_id)
            if intent is None or intent.get("disposition") != "unresolvable_context":
                raise RecurationError(
                    f"audit target {target_id!r} is not an unresolvable intent"
                )
            unresolvable_intent_ids.add(record_id)
            mapped_ids = []
        else:
            raise RecurationError(f"audit target {target_id!r} has an invalid kind")
        normalized_ids = sorted(set(mapped_ids))
        target_experience_ids[target_id] = normalized_ids
        experience_ids.update(normalized_ids)

    feedback_by_experience: dict[str, list[dict[str, Any]]] = {
        experience_id: [] for experience_id in sorted(experience_ids)
    }
    for target_id in failed_target_ids:
        for experience_id in target_experience_ids[target_id]:
            feedback_by_experience[experience_id].extend(
                deepcopy(records_by_target[target_id])
            )
    for feedback in feedback_by_experience.values():
        feedback.sort(
            key=lambda record: (
                record["verdict"]["target_id"],
                record["session_id"],
            )
        )

    return {
        "failed_target_ids": failed_target_ids,
        "experience_ids": sorted(experience_ids),
        "unresolvable_intent_ids": sorted(unresolvable_intent_ids),
        "feedback_by_experience": feedback_by_experience,
        "feedback_by_unresolvable_intent": {
            intent_id: deepcopy(records_by_target[f"intent:{intent_id}"])
            for intent_id in sorted(unresolvable_intent_ids)
        },
    }


def _verification_ids(target: dict[str, Any], field: str) -> set[str]:
    evidence = target["current_evidence"].get("verification_evidence")
    if not isinstance(evidence, list):
        raise RecurationError(
            f"recuration target {target.get('canonical_id')!r} lacks verification evidence"
        )
    result: set[str] = set()
    for bundle in evidence:
        values = bundle.get(field) if isinstance(bundle, dict) else None
        if not isinstance(values, list):
            raise RecurationError(
                f"recuration target {target.get('canonical_id')!r} has invalid evidence"
            )
        for value in values:
            evidence_id = value.get("evidence_id") if isinstance(value, dict) else None
            if not isinstance(evidence_id, str) or not evidence_id:
                raise RecurationError(
                    f"recuration target {target.get('canonical_id')!r} has invalid evidence"
                )
            result.add(evidence_id)
    return result


def validate_recuration_output_for_batch(
    batch: dict[str, Any], output: dict[str, Any]
) -> list[dict[str, Any]]:
    """Validate semantic rewrites while freezing identity and provenance fields."""
    required_batch = {
        "schema_version",
        "batch_id",
        "source_campaign_manifest_digest",
        "targets",
    }
    if not isinstance(batch, dict) or set(batch) != required_batch:
        raise RecurationError("recuration batch fields differ from contract")
    if batch.get("schema_version") != SCHEMA_VERSION:
        raise RecurationError("recuration batch schema version is unsupported")
    targets = batch.get("targets")
    if not isinstance(targets, list) or not targets:
        raise RecurationError("recuration batch has no targets")
    targets_by_id: dict[str, dict[str, Any]] = {}
    for ordinal, target in enumerate(targets, 1):
        canonical_id = target.get("canonical_id") if isinstance(target, dict) else None
        current = target.get("current_evidence") if isinstance(target, dict) else None
        current_card = current.get("experience") if isinstance(current, dict) else None
        if (
            not isinstance(canonical_id, str)
            or not canonical_id
            or canonical_id in targets_by_id
            or not isinstance(current_card, dict)
            or current_card.get("id") != canonical_id
        ):
            raise RecurationError(f"recuration target {ordinal} is invalid")
        targets_by_id[canonical_id] = target

    try:
        validate_experience_batch(output)
    except KnowledgeValidationError as exc:
        raise RecurationError(f"recuration output is invalid: {exc}") from exc
    cards = output["experiences"]
    cards_by_id = {card["id"]: card for card in cards}
    if len(cards_by_id) != len(cards) or set(cards_by_id) != set(targets_by_id):
        raise RecurationError("recuration output coverage differs from batch targets")

    for canonical_id, target in targets_by_id.items():
        current = target["current_evidence"]["experience"]
        card = cards_by_id[canonical_id]
        for field in ("status", "source_intents", "related_ids", "conflicts"):
            if card[field] != current[field]:
                raise RecurationError(
                    f"recuration output {canonical_id!r} changes frozen field {field!r}"
                )
        verification = card["verification"]
        if verification["last_verified"] != current["verification"]["last_verified"]:
            raise RecurationError(
                f"recuration output {canonical_id!r} changes verification date"
            )
        for field in ("current_source", "authoritative_sources"):
            allowed = _verification_ids(target, field)
            if not set(verification[field]) <= allowed:
                raise RecurationError(
                    f"recuration output {canonical_id!r} expands verification evidence"
                )
    return [cards_by_id[target["canonical_id"]] for target in targets]


def _sha256_digest(value: object, label: str) -> str:
    if (
        not isinstance(value, str)
        or len(value) != 64
        or any(character not in _HEX_DIGITS for character in value)
    ):
        raise RecurationError(f"{label} is not a SHA-256 digest")
    return value


def _batch_payload(
    ordinal: int,
    targets: Sequence[dict[str, Any]],
    source_campaign_manifest_digest: str,
) -> dict[str, Any]:
    ids = [target["canonical_id"] for target in targets]
    return {
        "schema_version": SCHEMA_VERSION,
        "batch_id": f"recurate-{ordinal:04d}-{_digest(ids)[:12]}",
        "source_campaign_manifest_digest": source_campaign_manifest_digest,
        "targets": list(targets),
    }


def prepare_recuration_runtime(
    *,
    selection: dict[str, Any],
    evidence_by_experience: dict[str, dict[str, Any]],
    source_campaign_manifest_digest: str,
    audit_ledger_digests: Sequence[dict[str, str]],
    output_dir: Path,
    max_experiences: int = 4,
    max_batch_bytes: int = 220_000,
) -> dict[str, Any]:
    """Write deterministic, size-bounded batches for canonical-card recuration."""
    source_campaign_manifest_digest = _sha256_digest(
        source_campaign_manifest_digest, "source campaign manifest digest"
    )
    if (
        isinstance(max_experiences, bool)
        or not isinstance(max_experiences, int)
        or max_experiences < 1
    ):
        raise RecurationError("max_experiences must be a positive integer")
    if (
        isinstance(max_batch_bytes, bool)
        or not isinstance(max_batch_bytes, int)
        or max_batch_bytes < 1
    ):
        raise RecurationError("max_batch_bytes must be a positive integer")
    experience_ids = selection.get("experience_ids") if isinstance(selection, dict) else None
    feedback_by_experience = (
        selection.get("feedback_by_experience")
        if isinstance(selection, dict)
        else None
    )
    unresolvable_ids = (
        selection.get("unresolvable_intent_ids")
        if isinstance(selection, dict)
        else None
    )
    if (
        not isinstance(experience_ids, list)
        or not experience_ids
        or experience_ids != sorted(set(experience_ids))
        or not isinstance(feedback_by_experience, dict)
        or set(feedback_by_experience) != set(experience_ids)
        or not isinstance(unresolvable_ids, list)
    ):
        raise RecurationError("recuration selection is invalid")
    if set(evidence_by_experience) != set(experience_ids):
        raise RecurationError("recuration evidence coverage differs from selection")

    normalized_ledger_digests: list[dict[str, str]] = []
    seen_sessions: set[str] = set()
    for ordinal, item in enumerate(audit_ledger_digests, 1):
        session_id = item.get("session_id") if isinstance(item, dict) else None
        digest = item.get("digest") if isinstance(item, dict) else None
        if (
            not isinstance(session_id, str)
            or not session_id
            or session_id in seen_sessions
        ):
            raise RecurationError(f"audit ledger digest {ordinal} has invalid session")
        seen_sessions.add(session_id)
        normalized_ledger_digests.append(
            {
                "session_id": session_id,
                "digest": _sha256_digest(digest, "audit ledger digest"),
            }
        )
    if not normalized_ledger_digests:
        raise RecurationError("recuration requires at least one audit ledger")
    normalized_ledger_digests.sort(key=lambda item: item["session_id"])

    targets: list[dict[str, Any]] = []
    for experience_id in experience_ids:
        evidence = evidence_by_experience[experience_id]
        current = evidence.get("experience") if isinstance(evidence, dict) else None
        feedback = feedback_by_experience[experience_id]
        if (
            not isinstance(current, dict)
            or current.get("id") != experience_id
            or not isinstance(feedback, list)
            or not feedback
        ):
            raise RecurationError(
                f"recuration target {experience_id!r} has invalid evidence or feedback"
            )
        targets.append(
            {
                "canonical_id": experience_id,
                "audit_feedback": deepcopy(
                    sorted(
                        feedback,
                        key=lambda record: (
                            record["verdict"]["target_id"], record["session_id"]
                        ),
                    )
                ),
                "current_evidence": deepcopy(evidence),
            }
        )

    batches: list[list[dict[str, Any]]] = []
    current_batch: list[dict[str, Any]] = []
    for target in targets:
        candidate = [*current_batch, target]
        payload = _batch_payload(
            len(batches) + 1, candidate, source_campaign_manifest_digest
        )
        if current_batch and (
            len(candidate) > max_experiences
            or len(_json_bytes(payload)) > max_batch_bytes
        ):
            batches.append(current_batch)
            current_batch = [target]
        else:
            current_batch = candidate
    if current_batch:
        batches.append(current_batch)

    output_dir.mkdir(parents=True, exist_ok=True)
    expected_paths: set[Path] = set()
    entries: list[dict[str, Any]] = []
    oversized_singletons = 0
    for ordinal, batch_targets in enumerate(batches, 1):
        payload = _batch_payload(
            ordinal, batch_targets, source_campaign_manifest_digest
        )
        content = _json_bytes(payload)
        path = output_dir / f"{payload['batch_id']}.json"
        _atomic_write(path, content)
        expected_paths.add(path.resolve())
        ids = [target["canonical_id"] for target in batch_targets]
        oversized = len(content) > max_batch_bytes
        if oversized:
            if len(ids) != 1:
                raise RecurationError("an oversized recuration batch is not a singleton")
            oversized_singletons += 1
        entries.append(
            {
                "batch_id": payload["batch_id"],
                "path": path.name,
                "digest": hashlib.sha256(content).hexdigest(),
                "bytes": len(content),
                "experience_count": len(ids),
                "experience_ids_digest": _digest(ids),
                "oversized_singleton": oversized,
            }
        )
    for stale in output_dir.glob("recurate-*.json"):
        if stale.resolve() not in expected_paths:
            stale.unlink()

    manifest: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "kind": "review_experience_recuration",
        "source_campaign_manifest_digest": source_campaign_manifest_digest,
        "audit_ledger_digests": normalized_ledger_digests,
        "selection_digest": _digest(selection),
        "source_experience_digest": _digest(
            [evidence_by_experience[experience_id]["experience"] for experience_id in experience_ids]
        ),
        "source_evidence_digest": _digest(
            [evidence_by_experience[experience_id] for experience_id in experience_ids]
        ),
        "experience_count": len(experience_ids),
        "unresolvable_intent_count": len(unresolvable_ids),
        "unresolvable_intent_ids_digest": _digest(sorted(unresolvable_ids)),
        "max_experiences_per_batch": max_experiences,
        "max_batch_bytes": max_batch_bytes,
        "oversized_singleton_count": oversized_singletons,
        "batch_count": len(entries),
        "batches": entries,
        "batch_set_digest": _digest(entries),
    }
    manifest["manifest_digest"] = _manifest_digest(manifest)
    _atomic_write(output_dir / "manifest.json", _json_bytes(manifest))
    _atomic_write(output_dir / "selection.json", _json_bytes(selection))
    return manifest


def materialize_recuration_evidence(
    *,
    experience_ids: Sequence[str],
    intents: Sequence[dict[str, Any]],
    experiences: Sequence[dict[str, Any]],
    groups: Sequence[dict[str, Any]],
    draft_cards: Sequence[dict[str, Any]],
    source_root: Path,
    verification_by_candidate: dict[str, dict[str, Any]],
    curation_sources_by_id: dict[str, dict[str, Any]] | None,
) -> dict[str, dict[str, Any]]:
    """Materialize the complete source, lineage, and code context for each card."""
    normalized_ids = list(experience_ids)
    if normalized_ids != sorted(set(normalized_ids)) or not normalized_ids:
        raise RecurationError("recuration experience IDs are invalid")
    intents_by_id = _unique_index(intents, "intent_id", "intent")
    experiences_by_id = _unique_index(experiences, "id", "experience")
    groups_by_id = _unique_index(groups, "canonical_id", "reconciliation group")
    drafts_by_id = _unique_index(draft_cards, "id", "draft card")
    missing = sorted(set(normalized_ids) - set(experiences_by_id))
    if missing:
        raise RecurationError(f"recuration experiences are missing: {missing!r}")

    result: dict[str, dict[str, Any]] = {}
    for experience_id in normalized_ids:
        try:
            result[experience_id] = _experience_evidence_bundle(
                experiences_by_id[experience_id],
                target_id=f"experience:{experience_id}",
                intents_by_id=intents_by_id,
                groups_by_id=groups_by_id,
                drafts_by_id=drafts_by_id,
                source_root=source_root,
                verification_by_candidate=verification_by_candidate,
                curation_sources_by_id=curation_sources_by_id,
            )
        except RuntimeError as exc:
            raise RecurationError(
                f"cannot materialize recuration evidence for {experience_id!r}: {exc}"
            ) from exc
    return result


def import_recuration_batch(
    *,
    batch_path: Path,
    output_path: Path,
    ledger_path: Path,
    expected_batch_digest: str,
) -> dict[str, Any]:
    """Validate and atomically import one exact recuration-agent result."""
    _sha256_digest(expected_batch_digest, "expected recuration batch digest")
    if _digest_file(batch_path) != expected_batch_digest:
        raise RecurationError("recuration batch digest mismatch before import")
    try:
        batch = _load_json(batch_path)
        output = _load_json(output_path)
    except (OSError, ValueError) as exc:
        raise RecurationError(f"cannot read recuration import: {exc}") from exc
    cards = validate_recuration_output_for_batch(batch, output)

    try:
        existing = read_jsonl(ledger_path) if ledger_path.exists() else []
        if existing:
            validate_experience_batch({"experiences": existing})
    except (OSError, KnowledgeValidationError) as exc:
        raise RecurationError(f"existing recuration ledger is invalid: {exc}") from exc
    merged = {card["id"]: card for card in existing}
    if len(merged) != len(existing):
        raise RecurationError("existing recuration ledger repeats an experience ID")
    imported = 0
    for card in cards:
        prior = merged.get(card["id"])
        if prior is not None and prior != card:
            raise RecurationError(
                f"recurated experience {card['id']!r} differs from existing ledger"
            )
        if prior is None:
            merged[card["id"]] = card
            imported += 1
    if _digest_file(batch_path) != expected_batch_digest:
        raise RecurationError("recuration batch digest changed before atomic write")
    write_jsonl(ledger_path, [merged[card_id] for card_id in sorted(merged)])
    return {
        "batch_id": batch["batch_id"],
        "imported": imported,
        "experience_count": len(cards),
        "output_digest": _digest_file(output_path),
    }


def prepare_recuration_from_files(
    *,
    campaign_dir: Path,
    intents_path: Path,
    experiences_path: Path,
    groups_path: Path,
    draft_ledger_path: Path,
    verification_evidence_path: Path,
    source_set_path: Path,
    split_path: Path,
    source_root: Path,
    output_dir: Path,
    max_experiences: int = 4,
    max_batch_bytes: int = 220_000,
) -> dict[str, Any]:
    """Load one diagnostic campaign and prepare complete recuration batches."""
    campaign = _load_json(campaign_dir / "manifest.json")
    if (
        not isinstance(campaign, dict)
        or campaign.get("kind") != "review_experience_audit_campaign"
        or campaign.get("manifest_digest") != _manifest_digest(campaign)
    ):
        raise RecurationError("source audit campaign manifest is invalid")
    selection = _load_json_value(campaign_dir / "selection.json")
    if not isinstance(selection, list) or _digest(selection) != campaign.get(
        "selection_digest"
    ):
        raise RecurationError("source audit campaign selection is invalid")
    sessions = campaign.get("sessions")
    if not isinstance(sessions, list) or len(sessions) != 2:
        raise RecurationError("source audit campaign lacks two sessions")
    audit_ledgers: list[list[dict[str, Any]]] = []
    ledger_digests: list[dict[str, str]] = []
    for session in sessions:
        session_id = session.get("session_id") if isinstance(session, dict) else None
        relative = session.get("path") if isinstance(session, dict) else None
        if (
            not isinstance(session_id, str)
            or not session_id
            or not isinstance(relative, str)
            or Path(relative).name != relative
        ):
            raise RecurationError("source audit campaign session is invalid")
        ledger_path = campaign_dir / relative / "audit-ledger.jsonl"
        audit_ledgers.append(_load_audit_ledger(ledger_path, session_id))
        ledger_digests.append(
            {"session_id": session_id, "digest": _digest_file(ledger_path)}
        )

    intents = read_jsonl(intents_path)
    experiences_value = _load_json_value(experiences_path)
    groups_value = _load_json_value(groups_path)
    if not isinstance(experiences_value, list) or not isinstance(groups_value, list):
        raise RecurationError("canonical snapshot artifacts are invalid")
    selected = select_recuration_targets(
        selection=selection,
        audit_ledgers=audit_ledgers,
        intents=intents,
        experiences=experiences_value,
    )
    sources = read_jsonl(source_set_path)
    split = _load_json(split_path)
    curation_sources = build_curation_source_index(sources, split, source_root)
    verification = _load_json(verification_evidence_path)
    evidence = materialize_recuration_evidence(
        experience_ids=selected["experience_ids"],
        intents=intents,
        experiences=experiences_value,
        groups=groups_value,
        draft_cards=read_jsonl(draft_ledger_path),
        source_root=source_root,
        verification_by_candidate=_verification_index(verification),
        curation_sources_by_id=curation_sources,
    )
    manifest = prepare_recuration_runtime(
        selection=selected,
        evidence_by_experience=evidence,
        source_campaign_manifest_digest=campaign["manifest_digest"],
        audit_ledger_digests=ledger_digests,
        output_dir=output_dir,
        max_experiences=max_experiences,
        max_batch_bytes=max_batch_bytes,
    )
    return {
        "failed_target_count": len(selected["failed_target_ids"]),
        "experience_count": manifest["experience_count"],
        "unresolvable_intent_count": len(selected["unresolvable_intent_ids"]),
        "batch_count": manifest["batch_count"],
        "oversized_singleton_count": manifest["oversized_singleton_count"],
        "manifest_digest": manifest["manifest_digest"],
        "output_dir": output_dir.as_posix(),
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Prepare audit-driven review-experience recuration"
    )
    parser.add_argument("--campaign-dir", type=Path, required=True)
    parser.add_argument("--intents", type=Path, required=True)
    parser.add_argument("--experiences", type=Path, required=True)
    parser.add_argument("--groups", type=Path, required=True)
    parser.add_argument("--draft-ledger", type=Path, required=True)
    parser.add_argument("--verification-evidence", type=Path, required=True)
    parser.add_argument("--source-set", type=Path, required=True)
    parser.add_argument("--split", type=Path, required=True)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--max-experiences", type=int, default=4)
    parser.add_argument("--max-batch-bytes", type=int, default=220_000)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        result = prepare_recuration_from_files(
            campaign_dir=args.campaign_dir,
            intents_path=args.intents,
            experiences_path=args.experiences,
            groups_path=args.groups,
            draft_ledger_path=args.draft_ledger,
            verification_evidence_path=args.verification_evidence,
            source_set_path=args.source_set,
            split_path=args.split,
            source_root=args.source_root,
            output_dir=args.output_dir,
            max_experiences=args.max_experiences,
            max_batch_bytes=args.max_batch_bytes,
        )
    except (OSError, RecurationError, RuntimeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
