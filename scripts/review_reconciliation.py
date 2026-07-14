#!/usr/bin/env python3
"""Deterministic preparation and validation for experience reconciliation."""

from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
from copy import deepcopy
from pathlib import Path
from typing import Any, Iterable, Sequence

from scripts.review_knowledge import KnowledgeValidationError, validate_experience_batch


SCHEMA_VERSION = 1
RELATIONS = frozenset({"semantic_duplicate", "related", "conflict", "distinct"})
_TEXT_FIELDS = (
    "title",
    "reviewer_intent",
    "desired_quality",
    "statement",
    "rationale",
    "scope",
)
_TOKEN_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_:+.-]*|[0-9]+")
_STOP_WORDS = frozenset(
    {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "before",
        "by",
        "for",
        "from",
        "in",
        "into",
        "is",
        "it",
        "of",
        "on",
        "or",
        "should",
        "that",
        "the",
        "their",
        "this",
        "to",
        "when",
        "with",
    }
)


class ReconciliationError(RuntimeError):
    """Reconciliation input or output violates a frozen contract."""


def _canonical_json(value: object) -> bytes:
    return (
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
        + "\n"
    ).encode("ascii")


def _digest(value: object) -> str:
    return hashlib.sha256(_canonical_json(value)).hexdigest()


def _string_list(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, str) and item]


def _text_tokens(card: dict[str, Any]) -> set[str]:
    values = [card.get(field, "") for field in _TEXT_FIELDS]
    tokens = {
        token.lower()
        for value in values
        if isinstance(value, str)
        for token in _TOKEN_RE.findall(value)
    }
    return tokens - _STOP_WORDS


def _applicability_values(card: dict[str, Any], field: str) -> set[str]:
    applicability = card.get("applicability")
    if not isinstance(applicability, dict):
        return set()
    return set(_string_list(applicability.get(field)))


def _jaccard(left: set[str], right: set[str]) -> float:
    union = left | right
    if not union:
        return 0.0
    return len(left & right) / len(union)


def _card_features(card: dict[str, Any]) -> dict[str, object]:
    return {
        "text": _text_tokens(card),
        "category": card.get("category"),
        "taste_dimensions": set(_string_list(card.get("taste_dimensions"))),
        **{
            field: _applicability_values(card, field)
            for field in ("keywords", "ir", "paths", "change_kinds", "languages")
        },
    }


def _pair_score(
    left: dict[str, object], right: dict[str, object]
) -> tuple[float, list[str]]:
    score = 0.55 * _jaccard(left["text"], right["text"])
    signals: list[str] = []
    if left["category"] == right["category"]:
        score += 0.15
        signals.append("same_category")
    if left["taste_dimensions"] & right["taste_dimensions"]:
        score += 0.10
        signals.append("shared_taste_dimension")
    weights = {
        "keywords": 0.15,
        "ir": 0.08,
        "paths": 0.05,
        "change_kinds": 0.03,
        "languages": 0.02,
    }
    for field, weight in weights.items():
        overlap = left[field] & right[field]
        if field == "ir":
            overlap -= {"NONE"}
        if overlap:
            score += weight
            signals.append(f"shared_{field}")
    return min(score, 1.0), signals


def _card_map(cards: Sequence[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for index, card in enumerate(cards, 1):
        if not isinstance(card, dict):
            raise ReconciliationError(f"draft card {index} is not an object")
        card_id = card.get("id")
        if not isinstance(card_id, str) or not card_id:
            raise ReconciliationError(f"draft card {index} has an invalid ID")
        if card_id in result:
            raise ReconciliationError(f"draft card ID {card_id!r} is repeated")
        result[card_id] = card
    return result


def build_relation_pairs(
    cards: Sequence[dict[str, Any]],
    *,
    max_neighbors: int = 4,
    minimum_score: float = 0.35,
) -> list[dict[str, Any]]:
    """Select deterministic likely-neighbor pairs without deciding relations."""
    if isinstance(max_neighbors, bool) or max_neighbors < 1:
        raise ReconciliationError("max_neighbors must be a positive integer")
    if not 0.0 <= minimum_score <= 1.0:
        raise ReconciliationError("minimum_score must be between zero and one")
    by_id = _card_map(cards)
    ordered_ids = sorted(by_id)
    features = {card_id: _card_features(by_id[card_id]) for card_id in ordered_ids}
    scores: dict[tuple[str, str], tuple[float, list[str]]] = {}
    for index, left_id in enumerate(ordered_ids):
        for right_id in ordered_ids[index + 1 :]:
            score, signals = _pair_score(features[left_id], features[right_id])
            if score >= minimum_score:
                scores[(left_id, right_id)] = (score, signals)

    selected: set[tuple[str, str]] = set()
    for card_id in ordered_ids:
        neighbors = sorted(
            (
                (score, other_id, pair)
                for pair, (score, _) in scores.items()
                if card_id in pair
                for other_id in pair
                if other_id != card_id
            ),
            key=lambda item: (-item[0], item[1]),
        )
        selected.update(pair for _, _, pair in neighbors[:max_neighbors])

    return [
        {
            "left_id": left_id,
            "right_id": right_id,
            "score": round(scores[(left_id, right_id)][0], 6),
            "signals": scores[(left_id, right_id)][1],
        }
        for left_id, right_id in sorted(selected)
    ]


def build_relation_batches(
    cards: Sequence[dict[str, Any]],
    pairs: Sequence[dict[str, Any]],
    *,
    max_cards: int = 12,
    max_pairs: int = 24,
) -> list[dict[str, Any]]:
    """Pack requested comparisons while preserving exact pair coverage."""
    limits = ((max_cards, "max_cards", 2), (max_pairs, "max_pairs", 1))
    for value, label, minimum in limits:
        if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
            raise ReconciliationError(
                f"{label} must be an integer of at least {minimum}"
            )
    by_id = _card_map(cards)
    normalized: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    for index, pair in enumerate(pairs, 1):
        if not isinstance(pair, dict):
            raise ReconciliationError(f"relation pair {index} is not an object")
        left_id = pair.get("left_id")
        right_id = pair.get("right_id")
        if left_id not in by_id or right_id not in by_id or left_id == right_id:
            raise ReconciliationError(f"relation pair {index} references unknown cards")
        key = tuple(sorted((left_id, right_id)))
        if key in seen:
            raise ReconciliationError(f"relation pair {key!r} is repeated")
        seen.add(key)
        normalized.append(
            {
                "left_id": key[0],
                "right_id": key[1],
                "score": pair.get("score"),
                "signals": pair.get("signals"),
            }
        )
    normalized.sort(key=lambda item: (item["left_id"], item["right_id"]))

    packed: list[list[dict[str, Any]]] = []
    for pair in normalized:
        pair_ids = {pair["left_id"], pair["right_id"]}
        placed = False
        for current in packed:
            current_ids = {
                card_id
                for item in current
                for card_id in (item["left_id"], item["right_id"])
            }
            if len(current) < max_pairs and len(current_ids | pair_ids) <= max_cards:
                current.append(pair)
                placed = True
                break
        if not placed:
            packed.append([pair])

    result: list[dict[str, Any]] = []
    for ordinal, batch_pairs in enumerate(packed, 1):
        card_ids = sorted(
            {
                card_id
                for pair in batch_pairs
                for card_id in (pair["left_id"], pair["right_id"])
            }
        )
        identity = [(pair["left_id"], pair["right_id"]) for pair in batch_pairs]
        result.append(
            {
                "schema_version": SCHEMA_VERSION,
                "batch_id": f"relation-{ordinal:04d}-{_digest(identity)[:12]}",
                "cards": [deepcopy(by_id[card_id]) for card_id in card_ids],
                "pairs": deepcopy(batch_pairs),
            }
        )
    return result


def _atomic_write(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise


def _json_bytes(value: object) -> bytes:
    return (
        json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True) + "\n"
    ).encode("ascii")


def _manifest_digest(manifest: dict[str, Any]) -> str:
    return _digest(
        {key: value for key, value in manifest.items() if key != "manifest_digest"}
    )


def prepare_relation_runtime(
    cards: Sequence[dict[str, Any]],
    output_dir: Path,
    *,
    max_neighbors: int = 4,
    minimum_score: float = 0.35,
    max_cards: int = 12,
    max_pairs: int = 24,
) -> dict[str, Any]:
    """Write frozen relation-comparison batches and a digest-bound manifest."""
    by_id = _card_map(cards)
    ordered_cards = [deepcopy(by_id[card_id]) for card_id in sorted(by_id)]
    pairs = build_relation_pairs(
        ordered_cards,
        max_neighbors=max_neighbors,
        minimum_score=minimum_score,
    )
    batches = build_relation_batches(
        ordered_cards, pairs, max_cards=max_cards, max_pairs=max_pairs
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    expected_paths: set[Path] = set()
    entries: list[dict[str, Any]] = []
    for batch in batches:
        path = output_dir / f"{batch['batch_id']}.json"
        content = _json_bytes(batch)
        _atomic_write(path, content)
        expected_paths.add(path.resolve())
        pair_ids = [
            [pair["left_id"], pair["right_id"]] for pair in batch["pairs"]
        ]
        entries.append(
            {
                "batch_id": batch["batch_id"],
                "path": path.name,
                "digest": hashlib.sha256(content).hexdigest(),
                "pair_count": len(pair_ids),
                "pair_ids_digest": _digest(pair_ids),
            }
        )
    for stale in output_dir.glob("relation-*.json"):
        if stale.resolve() not in expected_paths:
            stale.unlink()
    manifest: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "kind": "experience_relation_curation",
        "draft_card_digest": _digest(ordered_cards),
        "card_count": len(ordered_cards),
        "pair_count": len(pairs),
        "max_neighbors": max_neighbors,
        "minimum_score": minimum_score,
        "max_cards_per_batch": max_cards,
        "max_pairs_per_batch": max_pairs,
        "batch_count": len(entries),
        "batches": entries,
        "batch_set_digest": _digest(entries),
    }
    manifest["manifest_digest"] = _manifest_digest(manifest)
    _atomic_write(output_dir / "manifest.json", _json_bytes(manifest))
    return manifest


def _pair_key(left_id: object, right_id: object) -> tuple[str, str] | None:
    if (
        not isinstance(left_id, str)
        or not left_id
        or not isinstance(right_id, str)
        or not right_id
        or left_id == right_id
    ):
        return None
    return tuple(sorted((left_id, right_id)))


def validate_relation_output(
    batch: dict[str, Any], output: dict[str, Any]
) -> list[dict[str, str]]:
    """Require exactly one model decision for every requested pair."""
    if not isinstance(output, dict) or set(output) != {"relations"}:
        raise ReconciliationError("relation output fields differ from contract")
    requested = {
        _pair_key(pair.get("left_id"), pair.get("right_id"))
        for pair in batch.get("pairs", [])
        if isinstance(pair, dict)
    }
    if None in requested:
        raise ReconciliationError("relation batch contains an invalid pair")
    relations = output.get("relations")
    if not isinstance(relations, list):
        raise ReconciliationError("relation output is not a list")
    accepted: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for index, relation in enumerate(relations, 1):
        if not isinstance(relation, dict) or set(relation) != {
            "left_id",
            "right_id",
            "relation",
            "rationale",
        }:
            raise ReconciliationError(
                f"relation decision {index} fields differ from contract"
            )
        key = _pair_key(relation.get("left_id"), relation.get("right_id"))
        if key not in requested:
            raise ReconciliationError(f"relation decision {index} has an unknown pair")
        if key in seen:
            raise ReconciliationError(f"relation decision for {key!r} is repeated")
        kind = relation.get("relation")
        rationale = relation.get("rationale")
        if kind not in RELATIONS or not isinstance(rationale, str) or not rationale.strip():
            raise ReconciliationError(f"relation decision {index} is invalid")
        seen.add(key)
        accepted.append(
            {
                "left_id": key[0],
                "right_id": key[1],
                "relation": kind,
                "rationale": rationale.strip(),
            }
        )
    if seen != requested:
        raise ReconciliationError("relation decision coverage differs from requested pairs")
    return sorted(accepted, key=lambda item: (item["left_id"], item["right_id"]))


class _DisjointSet:
    def __init__(self, values: Iterable[str]) -> None:
        self.parent = {value: value for value in values}

    def find(self, value: str) -> str:
        parent = self.parent[value]
        if parent != value:
            self.parent[value] = self.find(parent)
        return self.parent[value]

    def union(self, left: str, right: str) -> None:
        first = self.find(left)
        second = self.find(right)
        if first == second:
            return
        low, high = sorted((first, second))
        self.parent[high] = low


def _canonical_id(draft_ids: Sequence[str]) -> str:
    return f"HG-EXP-{_digest(sorted(draft_ids))[:16].upper()}"


def build_canonical_groups(
    cards: Sequence[dict[str, Any]],
    relations: Sequence[dict[str, Any]],
    *,
    historical_conflicts: Iterable[tuple[str, str]] = (),
) -> list[dict[str, Any]]:
    """Build exhaustive groups using only explicit semantic-duplicate decisions."""
    by_id = _card_map(cards)
    decisions: dict[tuple[str, str], set[str]] = {}
    for index, relation in enumerate(relations, 1):
        if not isinstance(relation, dict):
            raise ReconciliationError(f"relation {index} is not an object")
        key = _pair_key(relation.get("left_id"), relation.get("right_id"))
        kind = relation.get("relation")
        if key is None or any(card_id not in by_id for card_id in key):
            raise ReconciliationError(f"relation {index} references unknown cards")
        if kind not in RELATIONS:
            raise ReconciliationError(f"relation {index} has an invalid decision")
        decisions.setdefault(key, set()).add(kind)
    for key, kinds in decisions.items():
        if "semantic_duplicate" in kinds and "conflict" in kinds:
            raise ReconciliationError(
                f"pair {key!r} is both duplicate and conflict"
            )

    conflicts = {key for key, kinds in decisions.items() if "conflict" in kinds}
    for raw_pair in historical_conflicts:
        key = _pair_key(*raw_pair)
        if key is None or any(card_id not in by_id for card_id in key):
            raise ReconciliationError("historical conflict references unknown cards")
        conflicts.add(key)

    groups = _DisjointSet(by_id)
    for key, kinds in sorted(decisions.items()):
        if "semantic_duplicate" in kinds:
            groups.union(*key)
    for left_id, right_id in conflicts:
        if groups.find(left_id) == groups.find(right_id):
            raise ReconciliationError(
                f"conflicting cards {left_id!r} and {right_id!r} were merged"
            )

    members: dict[str, list[str]] = {}
    for card_id in sorted(by_id):
        members.setdefault(groups.find(card_id), []).append(card_id)
    result = [
        {
            "canonical_id": _canonical_id(draft_ids),
            "draft_card_ids": draft_ids,
            "requires_merge": len(draft_ids) > 1,
        }
        for draft_ids in members.values()
    ]
    result.sort(key=lambda item: item["draft_card_ids"])
    if sum(len(item["draft_card_ids"]) for item in result) != len(by_id):
        raise ReconciliationError("canonical grouping lost a draft card")
    return result


def canonicalize_singleton(card: dict[str, Any]) -> dict[str, Any]:
    """Promote one full draft without broadening or discarding its judgment."""
    by_id = _card_map([card])
    original = next(iter(by_id.values()))
    canonical = deepcopy(original)
    canonical["id"] = _canonical_id([original["id"]])
    canonical["status"] = "active"
    canonical["related_ids"] = []
    canonical["conflicts"] = []
    return canonical


def _group_drafts(
    group: dict[str, Any], cards: Sequence[dict[str, Any]]
) -> list[dict[str, Any]]:
    by_id = _card_map(cards)
    draft_ids = group.get("draft_card_ids")
    if (
        not isinstance(draft_ids, list)
        or not draft_ids
        or not all(isinstance(card_id, str) for card_id in draft_ids)
        or len(draft_ids) != len(set(draft_ids))
    ):
        raise ReconciliationError("canonical group has invalid draft card IDs")
    missing = sorted(set(draft_ids) - set(by_id))
    if missing:
        raise ReconciliationError(f"canonical group references missing drafts: {missing!r}")
    return [by_id[card_id] for card_id in draft_ids]


def _verification_values(
    cards: Sequence[dict[str, Any]], field: str
) -> set[str]:
    result: set[str] = set()
    for card in cards:
        verification = card.get("verification")
        if not isinstance(verification, dict):
            continue
        value = verification.get(field)
        if field == "last_verified":
            if isinstance(value, str) and value:
                result.add(value)
        else:
            result.update(_string_list(value))
    return result


def _normalize_canonical_card(card: dict[str, Any]) -> dict[str, Any]:
    normalized = deepcopy(card)
    for field in ("source_intents", "taste_dimensions", "related_ids", "conflicts"):
        values = normalized.get(field)
        if isinstance(values, list):
            normalized[field] = sorted(set(values))
    applicability = normalized.get("applicability")
    if isinstance(applicability, dict):
        for field, values in applicability.items():
            if isinstance(values, list):
                applicability[field] = sorted(set(values))
    verification = normalized.get("verification")
    if isinstance(verification, dict):
        for field in ("current_source", "authoritative_sources"):
            values = verification.get(field)
            if isinstance(values, list):
                verification[field] = sorted(set(values))
    return normalized


def validate_merge_card(
    group: dict[str, Any],
    cards: Sequence[dict[str, Any]],
    card: dict[str, Any],
) -> dict[str, Any]:
    """Validate one model-synthesized canonical card against draft lineage."""
    drafts = _group_drafts(group, cards)
    if len(drafts) < 2 or group.get("requires_merge") is not True:
        raise ReconciliationError("merge validation requires a multi-draft group")
    if not isinstance(card, dict) or card.get("id") != group.get("canonical_id"):
        raise ReconciliationError("merge card ID differs from its prescribed group ID")
    if card.get("status") != "active":
        raise ReconciliationError("merge card must enter reconciliation as active")
    if card.get("related_ids") != [] or card.get("conflicts") != []:
        raise ReconciliationError("merge card links must be empty before global linking")
    expected_sources = {
        intent_id
        for draft in drafts
        for intent_id in _string_list(draft.get("source_intents"))
    }
    actual_sources = _string_list(card.get("source_intents"))
    if len(actual_sources) != len(set(actual_sources)) or set(actual_sources) != expected_sources:
        raise ReconciliationError("merge card source intent coverage is incomplete")
    verification = card.get("verification")
    if not isinstance(verification, dict):
        raise ReconciliationError("merge card verification is invalid")
    for field in ("current_source", "authoritative_sources"):
        values = _string_list(verification.get(field))
        allowed = _verification_values(drafts, field)
        if not values or len(values) != len(set(values)) or not set(values) <= allowed:
            raise ReconciliationError("merge card verification lineage is invalid")
    if verification.get("last_verified") not in _verification_values(
        drafts, "last_verified"
    ):
        raise ReconciliationError("merge card verification lineage is invalid")
    try:
        validate_experience_batch({"experiences": [card]})
    except KnowledgeValidationError as exc:
        raise ReconciliationError(f"merge card schema is invalid: {exc}") from exc
    return _normalize_canonical_card(card)


def _validated_group_inventory(
    cards: Sequence[dict[str, Any]], groups: Sequence[dict[str, Any]]
) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    by_id = _card_map(cards)
    group_by_draft: dict[str, dict[str, Any]] = {}
    group_by_canonical: dict[str, dict[str, Any]] = {}
    for group in groups:
        canonical_id = group.get("canonical_id")
        if not isinstance(canonical_id, str) or not canonical_id:
            raise ReconciliationError("canonical group has an invalid ID")
        if canonical_id in group_by_canonical:
            raise ReconciliationError(f"canonical group ID {canonical_id!r} is repeated")
        drafts = _group_drafts(group, cards)
        expected_requires_merge = len(drafts) > 1
        if group.get("requires_merge") is not expected_requires_merge:
            raise ReconciliationError("canonical group merge flag differs from membership")
        group_by_canonical[canonical_id] = group
        for draft in drafts:
            draft_id = draft["id"]
            if draft_id in group_by_draft:
                raise ReconciliationError(f"draft card {draft_id!r} appears in two groups")
            group_by_draft[draft_id] = group
    if set(group_by_draft) != set(by_id):
        raise ReconciliationError("canonical group coverage differs from draft inventory")
    return group_by_draft, group_by_canonical


def assemble_canonical_cards(
    cards: Sequence[dict[str, Any]],
    groups: Sequence[dict[str, Any]],
    merged_cards: Sequence[dict[str, Any]],
    *,
    relations: Sequence[dict[str, Any]] = (),
    historical_conflicts: Iterable[tuple[str, str]] = (),
) -> list[dict[str, Any]]:
    """Combine validated merges with lossless singleton promotion and links."""
    by_id = _card_map(cards)
    group_by_draft, group_by_canonical = _validated_group_inventory(cards, groups)
    merged_by_id: dict[str, dict[str, Any]] = {}
    for card in merged_cards:
        card_id = card.get("id") if isinstance(card, dict) else None
        if not isinstance(card_id, str) or card_id in merged_by_id:
            raise ReconciliationError("merged card inventory has an invalid or repeated ID")
        merged_by_id[card_id] = card
    expected_merged = {
        canonical_id
        for canonical_id, group in group_by_canonical.items()
        if group["requires_merge"]
    }
    if set(merged_by_id) != expected_merged:
        raise ReconciliationError("merged card coverage differs from duplicate groups")

    canonical_by_id: dict[str, dict[str, Any]] = {}
    for canonical_id, group in sorted(group_by_canonical.items()):
        drafts = _group_drafts(group, cards)
        if group["requires_merge"]:
            canonical = validate_merge_card(group, cards, merged_by_id[canonical_id])
        else:
            canonical = canonicalize_singleton(drafts[0])
            if canonical["id"] != canonical_id:
                raise ReconciliationError("singleton canonical ID differs from group ID")
        canonical_by_id[canonical_id] = canonical

    related: dict[str, set[str]] = {card_id: set() for card_id in canonical_by_id}
    conflicts: dict[str, set[str]] = {card_id: set() for card_id in canonical_by_id}

    def add_link(left_draft: str, right_draft: str, kind: str) -> None:
        if left_draft not in by_id or right_draft not in by_id:
            raise ReconciliationError("canonical link references an unknown draft")
        left_id = group_by_draft[left_draft]["canonical_id"]
        right_id = group_by_draft[right_draft]["canonical_id"]
        if left_id == right_id:
            if kind == "conflict":
                raise ReconciliationError("a canonical group contains conflicting drafts")
            return
        target = conflicts if kind == "conflict" else related
        target[left_id].add(right_id)
        target[right_id].add(left_id)

    for index, relation in enumerate(relations, 1):
        if not isinstance(relation, dict) or relation.get("relation") not in RELATIONS:
            raise ReconciliationError(f"relation {index} is invalid")
        key = _pair_key(relation.get("left_id"), relation.get("right_id"))
        if key is None:
            raise ReconciliationError(f"relation {index} has invalid IDs")
        if relation["relation"] in {"related", "conflict"}:
            add_link(key[0], key[1], relation["relation"])
    for raw_pair in historical_conflicts:
        key = _pair_key(*raw_pair)
        if key is None:
            raise ReconciliationError("historical conflict has invalid IDs")
        add_link(key[0], key[1], "conflict")

    for card_id, canonical in canonical_by_id.items():
        related[card_id] -= conflicts[card_id]
        canonical["related_ids"] = sorted(related[card_id])
        canonical["conflicts"] = sorted(conflicts[card_id])
        canonical["status"] = "conflicted" if conflicts[card_id] else "active"
    result = [canonical_by_id[card_id] for card_id in sorted(canonical_by_id)]
    try:
        validate_experience_batch({"experiences": result})
    except KnowledgeValidationError as exc:
        raise ReconciliationError(f"canonical experience schema is invalid: {exc}") from exc
    return result


def build_reconciliation_payload(
    cards: Sequence[dict[str, Any]],
    groups: Sequence[dict[str, Any]],
    canonical_cards: Sequence[dict[str, Any]],
) -> dict[str, Any]:
    """Create the explicit draft-to-canonical lineage consumed by final validation."""
    by_id = _card_map(cards)
    group_by_draft, group_by_canonical = _validated_group_inventory(cards, groups)
    canonical_by_id = {
        card.get("id"): card for card in canonical_cards if isinstance(card, dict)
    }
    if len(canonical_by_id) != len(canonical_cards) or set(canonical_by_id) != set(
        group_by_canonical
    ):
        raise ReconciliationError("canonical card inventory differs from groups")
    resolutions: list[dict[str, Any]] = []
    for draft_id in sorted(by_id):
        draft = by_id[draft_id]
        group = group_by_draft[draft_id]
        canonical = canonical_by_id[group["canonical_id"]]
        resolutions.append(
            {
                "draft_card_id": draft_id,
                "decision": (
                    "merged_semantic_duplicate"
                    if group["requires_merge"]
                    else "canonicalized"
                ),
                "targets": [
                    {
                        "experience_id": canonical["id"],
                        "source_intents": sorted(
                            _string_list(draft.get("source_intents"))
                        ),
                    }
                ],
                "rationale": (
                    "Merged only after an explicit semantic-duplicate decision; "
                    "the complete draft lineage remains mapped."
                    if group["requires_merge"]
                    else "Preserved as an unmatched narrow review experience."
                ),
                "scope_justification": str(canonical.get("scope", "")).strip()
                or "The canonical scope is inherited from the validated draft.",
            }
        )
    return {
        "schema_version": SCHEMA_VERSION,
        "draft_resolutions": resolutions,
        "experiences": [canonical_by_id[card_id] for card_id in sorted(canonical_by_id)],
    }


def prepare_merge_runtime(
    cards: Sequence[dict[str, Any]],
    groups: Sequence[dict[str, Any]],
    relations: Sequence[dict[str, Any]],
    output_dir: Path,
    *,
    max_groups: int = 4,
    max_cards: int = 12,
) -> dict[str, Any]:
    """Write only explicit duplicate groups as frozen synthesis batches."""
    for value, label, minimum in (
        (max_groups, "max_groups", 1),
        (max_cards, "max_cards", 2),
    ):
        if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
            raise ReconciliationError(
                f"{label} must be an integer of at least {minimum}"
            )
    by_id = _card_map(cards)
    _, group_by_canonical = _validated_group_inventory(cards, groups)
    duplicate_relations: list[dict[str, Any]] = []
    for index, relation in enumerate(relations, 1):
        if not isinstance(relation, dict) or relation.get("relation") not in RELATIONS:
            raise ReconciliationError(f"relation {index} is invalid")
        key = _pair_key(relation.get("left_id"), relation.get("right_id"))
        if key is None or any(card_id not in by_id for card_id in key):
            raise ReconciliationError(f"relation {index} references unknown drafts")
        if relation["relation"] == "semantic_duplicate":
            duplicate_relations.append(deepcopy(relation))

    runtime_groups: list[dict[str, Any]] = []
    for canonical_id, group in sorted(group_by_canonical.items()):
        if not group["requires_merge"]:
            continue
        draft_ids = group["draft_card_ids"]
        if len(draft_ids) > max_cards:
            raise ReconciliationError(
                f"duplicate group {canonical_id!r} exceeds max_cards"
            )
        draft_set = set(draft_ids)
        evidence = [
            relation
            for relation in duplicate_relations
            if {relation["left_id"], relation["right_id"]} <= draft_set
        ]
        if not evidence:
            raise ReconciliationError(
                f"duplicate group {canonical_id!r} lacks relation evidence"
            )
        runtime_groups.append(
            {
                "canonical_id": canonical_id,
                "draft_card_ids": list(draft_ids),
                "requires_merge": True,
                "draft_cards": [deepcopy(by_id[card_id]) for card_id in draft_ids],
                "duplicate_relations": sorted(
                    evidence,
                    key=lambda item: (item["left_id"], item["right_id"]),
                ),
            }
        )

    packed: list[list[dict[str, Any]]] = []
    for group in runtime_groups:
        placed = False
        for batch_groups in packed:
            card_count = sum(len(item["draft_cards"]) for item in batch_groups)
            if (
                len(batch_groups) < max_groups
                and card_count + len(group["draft_cards"]) <= max_cards
            ):
                batch_groups.append(group)
                placed = True
                break
        if not placed:
            packed.append([group])

    output_dir.mkdir(parents=True, exist_ok=True)
    expected_paths: set[Path] = set()
    entries: list[dict[str, Any]] = []
    for ordinal, batch_groups in enumerate(packed, 1):
        group_ids = [group["canonical_id"] for group in batch_groups]
        batch_id = f"merge-{ordinal:04d}-{_digest(group_ids)[:12]}"
        batch = {
            "schema_version": SCHEMA_VERSION,
            "batch_id": batch_id,
            "groups": batch_groups,
        }
        path = output_dir / f"{batch_id}.json"
        content = _json_bytes(batch)
        _atomic_write(path, content)
        expected_paths.add(path.resolve())
        entries.append(
            {
                "batch_id": batch_id,
                "path": path.name,
                "digest": hashlib.sha256(content).hexdigest(),
                "group_count": len(batch_groups),
                "card_count": sum(
                    len(group["draft_cards"]) for group in batch_groups
                ),
                "group_ids_digest": _digest(group_ids),
            }
        )
    for stale in output_dir.glob("merge-*.json"):
        if stale.resolve() not in expected_paths:
            stale.unlink()
    ordered_cards = [deepcopy(by_id[card_id]) for card_id in sorted(by_id)]
    manifest: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "kind": "experience_merge_curation",
        "draft_card_digest": _digest(ordered_cards),
        "group_digest": _digest(runtime_groups),
        "relation_digest": _digest(
            sorted(
                duplicate_relations,
                key=lambda item: (item["left_id"], item["right_id"]),
            )
        ),
        "group_count": len(runtime_groups),
        "card_count": sum(len(group["draft_cards"]) for group in runtime_groups),
        "max_groups_per_batch": max_groups,
        "max_cards_per_batch": max_cards,
        "batch_count": len(entries),
        "batches": entries,
        "batch_set_digest": _digest(entries),
    }
    manifest["manifest_digest"] = _manifest_digest(manifest)
    _atomic_write(output_dir / "manifest.json", _json_bytes(manifest))
    return manifest


def validate_merge_output_for_batch(
    batch: dict[str, Any], output: dict[str, Any]
) -> list[dict[str, Any]]:
    """Require one lineage-valid canonical experience for every merge group."""
    if not isinstance(batch, dict) or set(batch) != {
        "schema_version",
        "batch_id",
        "groups",
    }:
        raise ReconciliationError("merge batch fields differ from contract")
    groups = batch.get("groups")
    if not isinstance(groups, list) or not groups:
        raise ReconciliationError("merge batch has no groups")
    if not isinstance(output, dict) or set(output) != {"experiences"}:
        raise ReconciliationError("merge output fields differ from contract")
    experiences = output.get("experiences")
    if not isinstance(experiences, list):
        raise ReconciliationError("merge output experiences are not a list")
    by_id: dict[str, dict[str, Any]] = {}
    for card in experiences:
        card_id = card.get("id") if isinstance(card, dict) else None
        if not isinstance(card_id, str) or card_id in by_id:
            raise ReconciliationError("merge output has an invalid or repeated ID")
        by_id[card_id] = card
    expected_ids = {
        group.get("canonical_id") for group in groups if isinstance(group, dict)
    }
    if None in expected_ids or set(by_id) != expected_ids:
        raise ReconciliationError("merge output group coverage differs from batch")
    accepted: list[dict[str, Any]] = []
    for group in groups:
        required = {
            "canonical_id",
            "draft_card_ids",
            "requires_merge",
            "draft_cards",
            "duplicate_relations",
        }
        if not isinstance(group, dict) or set(group) != required:
            raise ReconciliationError("merge group fields differ from contract")
        accepted.append(
            validate_merge_card(group, group["draft_cards"], by_id[group["canonical_id"]])
        )
    return sorted(accepted, key=lambda card: card["id"])
