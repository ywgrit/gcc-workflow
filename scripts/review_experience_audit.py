#!/usr/bin/env python3
"""Deterministic selection and validation for review-experience audits."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys
import tempfile
from collections import defaultdict
from copy import deepcopy
from pathlib import Path
from typing import Any, Iterable, Sequence

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.build_review_knowledge import (
    ReviewSourceError,
    _INTENT_SOURCE_BINDING_FIELDS,
    _digest_value as _knowledge_digest,
    _is_runtime_curation_path,
    _verification_evidence_by_candidate,
    prepare_intent_batches,
)


SOURCE_AGREEMENT = frozenset({"pass", "fail", "uncertain"})
INTENT_QUALITY = frozenset({"pass", "paraphrase_only", "distorted", "uncertain"})
SCOPE_QUALITY = frozenset({"pass", "overbroad", "underbroad", "not_applicable", "uncertain"})
DISPOSITIONS = frozenset({"accept", "recurate", "manual_review"})
_EMAIL_RE = re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.IGNORECASE)
_CJK_RUN_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+")
_MIN_PRIVATE_WORD_FRAGMENT_CHARS = 16
_PRIVATE_CJK_FRAGMENT_CHARS = 8
_AUDIT_RUN_CONTRACT_FIELDS = (
    "model",
    "effort",
    "web_search_mode",
    "disabled_features",
    "concurrency",
    "max_attempts",
    "timeout_seconds",
    "isolation",
    "runner_digest",
    "builder_digest",
    "shared_runner_digest",
    "relation_runner_digest",
    "command_policy_digest",
    "event_policy_digest",
    "codex_digest",
    "bwrap_digest",
    "network_config_digest",
    "rubric_digest",
    "schema_digest",
    "prompt_digest",
)


class AuditError(RuntimeError):
    """Audit selection, output, or scoring violates the frozen contract."""


def _canonical_json(value: object) -> bytes:
    return (
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
        + "\n"
    ).encode("ascii")


def _digest(value: object) -> str:
    return hashlib.sha256(_canonical_json(value)).hexdigest()


def _json_bytes(value: object) -> bytes:
    return (
        json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True) + "\n"
    ).encode("ascii")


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


def _manifest_digest(manifest: dict[str, Any]) -> str:
    return _digest(
        {key: value for key, value in manifest.items() if key != "manifest_digest"}
    )


def _stable_rank(seed: str, value: str) -> str:
    return hashlib.sha256(f"{seed}\0{value}".encode("utf-8")).hexdigest()


def _project_from_intent(intent_id: str) -> str:
    return intent_id.split(":", 1)[0] if ":" in intent_id else "unknown"


def _experience_stratum(card: dict[str, Any]) -> str:
    projects = sorted(
        {
            _project_from_intent(intent_id)
            for intent_id in card.get("source_intents", [])
            if isinstance(intent_id, str)
        }
    )
    return "|".join(
        [
            ",".join(projects) or "unknown",
            str(card.get("category", "unknown")),
            str(card.get("kind", "unknown")),
            str(card.get("generality", "unknown")),
        ]
    )


def _outcome_signal(
    intent: dict[str, Any], structured_outcome: str | None = None
) -> str:
    outcome = str(
        intent.get("outcome", "") if structured_outcome is None else structured_outcome
    ).strip().casefold()
    prefix = outcome.split(":", 1)[0].strip()
    if prefix in {
        "accepted_acknowledged",
        "resolved_after_discussion",
        "resolved_without_reply",
        "declined",
        "uncertain",
    }:
        return prefix
    return "other"


def _intent_location(intent: dict[str, Any]) -> str:
    file_name = intent.get("file")
    if file_name == "/COMMIT_MSG":
        return "commit_message"
    if file_name == "/PATCHSET_LEVEL":
        return "patchset_level"
    return str(intent.get("source_kind", "inline_file"))


def _mapped_intent_stratum(
    intent: dict[str, Any],
    cards_by_id: dict[str, dict[str, Any]],
    *,
    structured_outcome: str | None = None,
) -> str:
    experience_ids = intent.get("experience_ids")
    if not isinstance(experience_ids, list) or not experience_ids:
        raise AuditError(f"mapped intent {intent.get('intent_id')!r} has no experiences")
    missing = [card_id for card_id in experience_ids if card_id not in cards_by_id]
    if missing:
        raise AuditError(
            f"mapped intent {intent.get('intent_id')!r} references missing experiences"
        )
    categories = sorted({str(cards_by_id[card_id].get("category")) for card_id in experience_ids})
    generalities = sorted(
        {str(cards_by_id[card_id].get("generality")) for card_id in experience_ids}
    )
    project = str(intent.get("project") or _project_from_intent(intent["intent_id"]))
    return "|".join(
        [
            project,
            _intent_location(intent),
            ",".join(categories),
            _outcome_signal(intent, structured_outcome),
            ",".join(generalities),
        ]
    )


def _mapped_intent_marginals(
    intent: dict[str, Any],
    cards_by_id: dict[str, dict[str, Any]],
    *,
    structured_outcome: str | None = None,
) -> set[tuple[str, str]]:
    cards = [cards_by_id[card_id] for card_id in intent["experience_ids"]]
    project = str(intent.get("project") or _project_from_intent(intent["intent_id"]))
    values = {
        ("project", project),
        ("location", _intent_location(intent)),
        ("outcome", _outcome_signal(intent, structured_outcome)),
    }
    values.update(("category", str(card.get("category"))) for card in cards)
    values.update(("generality", str(card.get("generality"))) for card in cards)
    return values


def select_audit_targets(
    intents: Sequence[dict[str, Any]],
    experiences: Sequence[dict[str, Any]],
    *,
    singleton_ids: Iterable[str],
    seed: str,
    sample_size: int = 300,
    minimum_sample_floor: int = 300,
    source_outcomes_by_intent: dict[str, str] | None = None,
    required_experience_ids: Iterable[str] | None = None,
) -> list[dict[str, Any]]:
    """Select all risk targets plus a deterministic stratified card sample."""
    if not isinstance(seed, str) or not seed.strip():
        raise AuditError("audit seed must be nonblank")
    seed = seed.strip()
    if isinstance(sample_size, bool) or not isinstance(sample_size, int) or sample_size < 0:
        raise AuditError("sample_size must be a nonnegative integer")
    if (
        isinstance(minimum_sample_floor, bool)
        or not isinstance(minimum_sample_floor, int)
        or minimum_sample_floor < 0
    ):
        raise AuditError("minimum_sample_floor must be a nonnegative integer")
    singleton_set = set(singleton_ids)
    intents_by_id: dict[str, dict[str, Any]] = {}
    for intent in intents:
        intent_id = intent.get("intent_id") if isinstance(intent, dict) else None
        if not isinstance(intent_id, str) or not intent_id or intent_id in intents_by_id:
            raise AuditError("intent inventory has an invalid or repeated ID")
        intents_by_id[intent_id] = intent
    pending = sorted(
        intent_id
        for intent_id, intent in intents_by_id.items()
        if intent.get("disposition") == "ambiguous_pending_context"
    )
    if pending:
        raise AuditError(f"audit intent inventory retains pending context: {pending!r}")
    unsupported = sorted(
        intent_id
        for intent_id, intent in intents_by_id.items()
        if intent.get("disposition") not in {"mapped", "unresolvable_context"}
    )
    if unsupported:
        raise AuditError(
            f"audit intent inventory has unsupported dispositions: {unsupported!r}"
        )
    if source_outcomes_by_intent is not None and (
        set(source_outcomes_by_intent) != set(intents_by_id)
        or any(
            not isinstance(outcome, str) or not outcome.strip()
            for outcome in source_outcomes_by_intent.values()
        )
    ):
        raise AuditError("structured source outcomes differ from intent inventory")
    cards_by_id: dict[str, dict[str, Any]] = {}
    for card in experiences:
        card_id = card.get("id") if isinstance(card, dict) else None
        if not isinstance(card_id, str) or not card_id or card_id in cards_by_id:
            raise AuditError("experience inventory has an invalid or repeated ID")
        cards_by_id[card_id] = card

    selected: dict[str, dict[str, Any]] = {}
    required_ids: list[str] | None = None
    if required_experience_ids is not None:
        required_ids = list(required_experience_ids)
        if (
            any(not isinstance(card_id, str) or not card_id for card_id in required_ids)
            or len(required_ids) != len(set(required_ids))
        ):
            raise AuditError("required audit experience IDs are invalid")
        missing = sorted(set(required_ids) - set(cards_by_id))
        if missing:
            raise AuditError(f"required audit experiences are missing: {missing!r}")
        for card_id in required_ids:
            card = cards_by_id[card_id]
            target_id = f"experience:{card_id}"
            selected[target_id] = {
                "target_id": target_id,
                "target_kind": "experience",
                "record_id": card_id,
                "reasons": ["explicit_recuration_audit"],
                "stratum": _experience_stratum(card),
            }
    else:
        for card_id, card in cards_by_id.items():
            reasons: set[str] = set()
            generality = card.get("generality")
            if generality == "cross_cutting" and card.get("status") == "active":
                reasons.add("broad_generality")
            if card.get("status") == "conflicted" or card.get("conflicts"):
                reasons.add("conflicted")
            if card_id in singleton_set and generality != "case_specific":
                reasons.add("promoted_singleton")
            if reasons:
                target_id = f"experience:{card_id}"
                selected[target_id] = {
                    "target_id": target_id,
                    "target_kind": "experience",
                    "record_id": card_id,
                    "reasons": sorted(reasons),
                    "stratum": _experience_stratum(card),
                }
    for intent_id, intent in intents_by_id.items():
        if intent.get("disposition") != "unresolvable_context":
            continue
        target_id = f"intent:{intent_id}"
        selected[target_id] = {
            "target_id": target_id,
            "target_kind": "unresolvable_intent",
            "record_id": intent_id,
            "reasons": ["unresolvable_context"],
            "stratum": f"{_project_from_intent(intent_id)}|unresolvable_context",
        }

    if required_ids is not None:
        return [selected[target_id] for target_id in sorted(selected)]

    covered_intents = {
        intent_id
        for target in selected.values()
        if target["target_kind"] == "experience"
        for intent_id in cards_by_id[target["record_id"]].get("source_intents", [])
    }
    remaining_intents = [
        intent
        for intent_id, intent in intents_by_id.items()
        if intent.get("disposition") == "mapped" and intent_id not in covered_intents
    ]
    buckets: dict[str, list[str]] = defaultdict(list)
    for intent in remaining_intents:
        intent_id = intent["intent_id"]
        buckets[
            _mapped_intent_stratum(
                intent,
                cards_by_id,
                structured_outcome=(
                    source_outcomes_by_intent[intent_id]
                    if source_outcomes_by_intent is not None
                    else None
                ),
            )
        ].append(
            f"intent:{intent_id}"
        )
    for stratum, target_ids in buckets.items():
        target_ids.sort(key=lambda target_id: (_stable_rank(seed, target_id), target_id))
    bucket_order = sorted(
        buckets, key=lambda stratum: (_stable_rank(seed, stratum), stratum)
    )
    base_sample_size = min(
        len(remaining_intents),
        max(
            minimum_sample_floor,
            sample_size,
            math.ceil(len(remaining_intents) * 0.10),
        ),
    )
    intents_by_target = {
        f"intent:{intent['intent_id']}": intent for intent in remaining_intents
    }
    marginals_by_target = {
        target_id: _mapped_intent_marginals(
            intent,
            cards_by_id,
            structured_outcome=(
                source_outcomes_by_intent[intent["intent_id"]]
                if source_outcomes_by_intent is not None
                else None
            ),
        )
        for target_id, intent in intents_by_target.items()
    }
    uncovered = (
        set().union(*marginals_by_target.values()) if marginals_by_target else set()
    )
    sampled: list[str] = []
    available = set(intents_by_target)
    while uncovered:
        target_id = min(
            available,
            key=lambda candidate: (
                -len(marginals_by_target[candidate] & uncovered),
                _stable_rank(seed, candidate),
                candidate,
            ),
        )
        gained = marginals_by_target[target_id] & uncovered
        if not gained:
            raise AuditError("audit marginal coverage cannot be completed")
        sampled.append(target_id)
        available.remove(target_id)
        uncovered.difference_update(gained)
    required_sample_size = max(base_sample_size, len(sampled))
    sampled_set = set(sampled)
    offsets = {stratum: 0 for stratum in bucket_order}
    while len(sampled) < required_sample_size:
        advanced = False
        for stratum in bucket_order:
            while offsets[stratum] < len(buckets[stratum]):
                target_id = buckets[stratum][offsets[stratum]]
                offsets[stratum] += 1
                if target_id in sampled_set:
                    continue
                sampled.append(target_id)
                sampled_set.add(target_id)
                advanced = True
                break
            if len(sampled) == required_sample_size:
                break
        if not advanced:
            break
    for target_id in sampled:
        intent_id = target_id.removeprefix("intent:")
        intent = intents_by_id[intent_id]
        selected[target_id] = {
            "target_id": target_id,
            "target_kind": "mapped_intent",
            "record_id": intent_id,
            "reasons": ["seeded_stratified_sample"],
            "stratum": _mapped_intent_stratum(
                intent,
                cards_by_id,
                structured_outcome=(
                    source_outcomes_by_intent[intent_id]
                    if source_outcomes_by_intent is not None
                    else None
                ),
            ),
        }
    return [selected[target_id] for target_id in sorted(selected)]


def _all_strings(value: object) -> Iterable[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _all_strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _all_strings(item)


def _context_views(value: object) -> Iterable[dict[str, Any]]:
    if isinstance(value, dict):
        for key, item in value.items():
            if key == "contexts" and isinstance(item, list):
                for context in item:
                    if isinstance(context, dict):
                        yield context
                continue
            yield from _context_views(item)
    elif isinstance(value, list):
        for item in value:
            yield from _context_views(item)


def _strings_for_key(value: object, expected_key: str) -> Iterable[str]:
    if isinstance(value, dict):
        for key, item in value.items():
            if key == expected_key and isinstance(item, str):
                yield item
            yield from _strings_for_key(item, expected_key)
    elif isinstance(value, list):
        for item in value:
            yield from _strings_for_key(item, expected_key)


def _normalized_text(value: str) -> str:
    return " ".join(value.casefold().split())


def _normalized_lexical_text(value: str) -> str:
    return " ".join(re.sub(r"[^\w]+", " ", value.casefold()).split())


def _private_source_fragments(target: dict[str, Any]) -> set[str]:
    raw: list[str] = []
    for context in _context_views(target):
        for source in context.get("sources", []):
            if not isinstance(source, dict):
                continue
            for comment in source.get("comments", []):
                if isinstance(comment, dict) and isinstance(comment.get("message"), str):
                    raw.append(comment["message"])
        raw.extend(_all_strings(context.get("payload")))
        raw.extend(_all_strings(context.get("curation_context")))
    raw.extend(_strings_for_key(target, "excerpt"))
    fragments: set[str] = set()
    for value in raw:
        parts = [value, *value.splitlines()]
        parts.extend(
            stripped
            for part in value.splitlines()
            if (stripped := re.sub(r"^\s*[0-9]+:\s*", "", part)) != part
        )
        for part in parts:
            normalized = _normalized_text(part)
            if normalized:
                fragments.add(normalized)
            words = normalized.split()
            for width in range(4, min(6, len(words)) + 1):
                for index in range(len(words) - width + 1):
                    fragment = " ".join(words[index : index + width])
                    if len(fragment) >= _MIN_PRIVATE_WORD_FRAGMENT_CHARS:
                        fragments.add(fragment)
            for run in _CJK_RUN_RE.findall(normalized):
                for index in range(len(run) - _PRIVATE_CJK_FRAGMENT_CHARS + 1):
                    fragments.add(run[index : index + _PRIVATE_CJK_FRAGMENT_CHARS])
    return fragments


def _private_comment_tokens(target: dict[str, Any]) -> set[str]:
    tokens: set[str] = set()

    def visit(value: object) -> None:
        if isinstance(value, dict):
            comments = value.get("comments")
            if isinstance(comments, list):
                for comment in comments:
                    if not isinstance(comment, dict):
                        continue
                    message = comment.get("message")
                    if not isinstance(message, str):
                        continue
                    normalized = _normalized_text(message)
                    if len(normalized) >= 4 and len(normalized.split()) == 1:
                        tokens.add(normalized)
            for item in value.values():
                visit(item)
        elif isinstance(value, list):
            for item in value:
                visit(item)

    visit(target)
    return tokens


def _private_code_identifiers(target: dict[str, Any]) -> set[str]:
    identifiers: set[str] = set()
    raw: list[str] = []
    for context in _context_views(target):
        for source in context.get("sources", []):
            if not isinstance(source, dict):
                continue
            for comment in source.get("comments", []):
                if isinstance(comment, dict) and isinstance(comment.get("message"), str):
                    raw.append(comment["message"])
        raw.extend(_all_strings(context.get("payload")))
        raw.extend(_all_strings(context.get("curation_context")))
    raw.extend(_strings_for_key(target, "excerpt"))
    for value in raw:
        for token in re.findall(
            r"(?<![A-Za-z0-9_])[A-Za-z_][A-Za-z0-9_]*(?![A-Za-z0-9_])",
            value,
        ):
            if (
                len(token) >= 4
                and (
                    "_" in token
                    or re.search(r"[a-z][A-Z]", token) is not None
                )
            ):
                identifiers.add(token.casefold())
    return identifiers


def _published_experience_identifiers(target: dict[str, Any]) -> set[str]:
    identifiers: set[str] = set()

    def visit(value: object) -> None:
        if isinstance(value, dict):
            for key, item in value.items():
                if key == "experience" and isinstance(item, dict):
                    for text in _all_strings(item):
                        identifiers.update(
                            token.casefold()
                            for token in re.findall(
                                r"(?<![A-Za-z0-9_])[A-Za-z_][A-Za-z0-9_]*"
                                r"(?![A-Za-z0-9_])",
                                text,
                            )
                        )
                visit(item)
        elif isinstance(value, list):
            for item in value:
                visit(item)

    visit(target)
    return identifiers


def _private_identifiers(target: dict[str, Any]) -> set[str]:
    identifiers: set[str] = set()

    def visit(value: object, *, author_scope: bool = False) -> None:
        if isinstance(value, dict):
            for key, item in value.items():
                in_author = author_scope or key in {"author", "reviewer", "updated_by"}
                if key in {"intent_id", "root_id"} and isinstance(item, str):
                    identifiers.add(item)
                elif key == "change_number" and isinstance(item, int) and item >= 1000:
                    identifiers.add(str(item))
                if in_author:
                    for text in _all_strings(item):
                        if len(text.strip()) >= 4:
                            identifiers.add(text.strip())
                visit(item, author_scope=in_author)
        elif isinstance(value, list):
            for item in value:
                visit(item, author_scope=author_scope)

    visit(target)
    for text in _all_strings(target):
        identifiers.update(_EMAIL_RE.findall(text))
    return identifiers


def _validate_sanitized_verdict_text(
    target: dict[str, Any], audit: dict[str, Any], index: int
) -> None:
    output_values = [audit["rationale"], *audit["issues"], *audit["fabricated_evidence"]]
    normalized_outputs = [_normalized_text(value) for value in output_values]
    lexical_outputs = [_normalized_lexical_text(value) for value in output_values]
    for fragment in _private_source_fragments(target):
        words = fragment.split()
        code_like = any(
            not (character.isalnum() or character in "_ ") for character in fragment
        )
        cjk_fragment = _CJK_RUN_RE.fullmatch(fragment) is not None
        if any(
            output == fragment
            or (len(words) >= 4 and fragment in output)
            or (len(fragment) >= 4 and code_like and fragment in output)
            or (cjk_fragment and fragment in output)
            for output in normalized_outputs
        ):
            raise AuditError(f"audit verdict {index} includes private source text")
        lexical_fragment = _normalized_lexical_text(fragment)
        lexical_words = lexical_fragment.split()
        if lexical_fragment and any(
            output == lexical_fragment
            or (len(lexical_words) >= 4 and lexical_fragment in output)
            for output in lexical_outputs
        ):
            raise AuditError(f"audit verdict {index} includes private source text")
    for token in _private_comment_tokens(target):
        pattern = re.compile(
            rf"(?<![A-Za-z0-9_]){re.escape(token)}(?![A-Za-z0-9_])"
        )
        if any(pattern.search(output) for output in normalized_outputs):
            raise AuditError(f"audit verdict {index} includes private source text")
    private_code_identifiers = _private_code_identifiers(target).difference(
        _published_experience_identifiers(target)
    )
    for identifier in private_code_identifiers:
        pattern = re.compile(
            rf"(?<![A-Za-z0-9_]){re.escape(identifier)}(?![A-Za-z0-9_])"
        )
        if any(pattern.search(output) for output in normalized_outputs):
            raise AuditError(f"audit verdict {index} includes private source text")
    for identifier in _private_identifiers(target):
        pattern = re.compile(
            rf"(?<![A-Za-z0-9_]){re.escape(identifier.casefold())}(?![A-Za-z0-9_])"
        )
        if any(pattern.search(output) for output in normalized_outputs):
            raise AuditError(f"audit verdict {index} includes a private identifier")


def _expected_audit_disposition(audit: dict[str, Any]) -> str:
    definite_failure = (
        audit["source_agreement"] == "fail"
        or audit["intent_quality"] in {"paraphrase_only", "distorted"}
        or audit["scope_quality"] in {"overbroad", "underbroad"}
        or bool(audit["fabricated_evidence"])
    )
    if definite_failure:
        return "recurate"
    if "uncertain" in {
        audit["source_agreement"],
        audit["intent_quality"],
        audit["scope_quality"],
    }:
        return "manual_review"
    return "accept"


def validate_audit_output(
    batch: dict[str, Any], output: dict[str, Any]
) -> list[dict[str, Any]]:
    """Require one internally consistent audit verdict for every target."""
    targets = batch.get("targets") if isinstance(batch, dict) else None
    if not isinstance(targets, list) or not targets:
        raise AuditError("audit batch has no targets")
    target_ids = [
        target.get("target_id") if isinstance(target, dict) else None
        for target in targets
    ]
    if (
        any(not isinstance(target_id, str) or not target_id for target_id in target_ids)
        or len(target_ids) != len(set(target_ids))
    ):
        raise AuditError("audit batch target IDs are invalid")
    target_kinds = {
        target["target_id"]: target.get("target_kind")
        for target in targets
        if isinstance(target, dict)
    }
    if any(
        target_kind not in {"experience", "mapped_intent", "unresolvable_intent"}
        for target_kind in target_kinds.values()
    ):
        raise AuditError("audit batch target kinds are invalid")
    if not isinstance(output, dict) or set(output) != {"audits"}:
        raise AuditError("audit output fields differ from contract")
    audits = output.get("audits")
    if not isinstance(audits, list):
        raise AuditError("audit output is not a list")
    required = {
        "target_id",
        "source_agreement",
        "intent_quality",
        "scope_quality",
        "fabricated_evidence",
        "disposition",
        "issues",
        "rationale",
    }
    by_id: dict[str, dict[str, Any]] = {}
    targets_by_id = {target["target_id"]: target for target in targets}
    for index, audit in enumerate(audits, 1):
        if not isinstance(audit, dict) or set(audit) != required:
            raise AuditError(f"audit verdict {index} fields differ from contract")
        target_id = audit.get("target_id")
        if target_id not in target_ids or target_id in by_id:
            raise AuditError(f"audit verdict {index} has an unknown or repeated target")
        if audit.get("source_agreement") not in SOURCE_AGREEMENT:
            raise AuditError(f"audit verdict {index} has invalid source agreement")
        if audit.get("intent_quality") not in INTENT_QUALITY:
            raise AuditError(f"audit verdict {index} has invalid intent quality")
        if audit.get("scope_quality") not in SCOPE_QUALITY:
            raise AuditError(f"audit verdict {index} has invalid scope quality")
        if audit.get("disposition") not in DISPOSITIONS:
            raise AuditError(f"audit verdict {index} has invalid disposition")
        for field in ("fabricated_evidence", "issues"):
            values = audit.get(field)
            if (
                not isinstance(values, list)
                or not all(isinstance(value, str) and value.strip() for value in values)
                or len(values) != len(set(values))
            ):
                raise AuditError(f"audit verdict {index} has invalid {field}")
        rationale = audit.get("rationale")
        if not isinstance(rationale, str) or not rationale.strip():
            raise AuditError(f"audit verdict {index} has blank rationale")
        if (
            audit["scope_quality"] == "not_applicable"
            and target_kinds[target_id] != "unresolvable_intent"
        ):
            raise AuditError(
                f"audit verdict {index} uses not_applicable for a scoped target"
            )
        for private_target in targets:
            _validate_sanitized_verdict_text(private_target, audit, index)
        expected_disposition = _expected_audit_disposition(audit)
        if audit["disposition"] != expected_disposition:
            if audit["disposition"] == "accept":
                raise AuditError(f"audit verdict {index} cannot accept failed evidence")
            raise AuditError(
                f"audit verdict {index} disposition differs from its audit fields"
            )
        by_id[target_id] = audit
    if set(by_id) != set(target_ids):
        raise AuditError("audit verdict coverage differs from batch targets")
    return [by_id[target_id] for target_id in target_ids]


def score_audit_sessions(
    target_ids: Sequence[str],
    sessions: dict[str, Sequence[dict[str, Any]]],
    *,
    minimum_source_agreement: float = 0.95,
) -> dict[str, Any]:
    """Accept only two-or-more complete sessions with no fabricated evidence."""
    expected = list(target_ids)
    if len(expected) != len(set(expected)) or not expected:
        raise AuditError("audit scoring target inventory is invalid")
    if len(sessions) < 2:
        raise AuditError("at least two independent audit sessions are required")
    if not 0.0 <= minimum_source_agreement <= 1.0:
        raise AuditError("minimum source agreement must be between zero and one")
    summaries: list[dict[str, Any]] = []
    fabricated_count = 0
    recurate: set[str] = set()
    manual_review: set[str] = set()
    for session_id, records in sorted(sessions.items()):
        by_id: dict[str, dict[str, Any]] = {}
        for record in records:
            target_id = record.get("target_id") if isinstance(record, dict) else None
            if target_id not in expected or target_id in by_id:
                raise AuditError(f"session {session_id!r} has unknown or repeated targets")
            by_id[target_id] = record
        if set(by_id) != set(expected):
            raise AuditError(f"session {session_id!r} target coverage is incomplete")
        passing = sum(
            record.get("source_agreement") == "pass" for record in by_id.values()
        )
        agreement = passing / len(expected)
        session_fabricated = sum(
            len(record.get("fabricated_evidence", []))
            for record in by_id.values()
            if isinstance(record.get("fabricated_evidence"), list)
        )
        fabricated_count += session_fabricated
        session_recurate = 0
        session_manual_review = 0
        for target_id, record in by_id.items():
            if record.get("disposition") == "manual_review":
                manual_review.add(target_id)
                session_manual_review += 1
            elif (
                record.get("source_agreement") != "pass"
                or record.get("intent_quality") != "pass"
                or record.get("scope_quality") not in {"pass", "not_applicable"}
                or record.get("disposition") != "accept"
                or record.get("fabricated_evidence")
            ):
                recurate.add(target_id)
                session_recurate += 1
        summaries.append(
            {
                "session_id": session_id,
                "source_agreement": agreement,
                "fabricated_evidence_count": session_fabricated,
                "recurate_count": session_recurate,
                "manual_review_count": session_manual_review,
                "accepted": agreement >= minimum_source_agreement
                and session_fabricated == 0,
            }
        )
    recurate.difference_update(manual_review)
    accepted = (
        all(summary["accepted"] for summary in summaries)
        and fabricated_count == 0
        and not recurate
        and not manual_review
    )
    return {
        "accepted": accepted,
        "target_count": len(expected),
        "session_count": len(sessions),
        "minimum_source_agreement": minimum_source_agreement,
        "fabricated_evidence_count": fabricated_count,
        "recurate_target_ids": sorted(recurate),
        "manual_review_target_ids": sorted(manual_review),
        "sessions": summaries,
    }


def _load_context(
    source_root: Path,
    intent: dict[str, Any],
    curation_sources_by_id: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    context_ref = intent.get("context_ref")
    if not isinstance(context_ref, str) or not context_ref:
        raise AuditError(f"intent {intent.get('intent_id')!r} lacks a context reference")
    if curation_sources_by_id is not None:
        intent_id = intent.get("intent_id")
        source = curation_sources_by_id.get(intent_id)
        expected = {"source_id": intent_id}
        expected.update(
            {field: intent.get(field) for field in _INTENT_SOURCE_BINDING_FIELDS}
        )
        if not isinstance(source, dict) or any(
            source.get(field) != value for field, value in expected.items()
        ):
            raise AuditError(
                f"intent {intent_id!r} differs from its frozen curation source"
            )
        curation_context = source.get("context")
        comments = source.get("comments")
        if not isinstance(curation_context, dict) or not isinstance(comments, list):
            raise AuditError(f"intent {intent_id!r} lacks frozen curation context")
        safe_source = {
            key: deepcopy(value) for key, value in source.items() if key != "context"
        }
        return {
            "schema_version": source.get("schema_version"),
            "kind": source.get("context_kind"),
            "project": source.get("project"),
            "change_number": source.get("change_number"),
            "patch_set": source.get("patch_set"),
            "file": source.get("file"),
            "context_ref": context_ref,
            "curation_source_digest": source.get("source_digest"),
            "sources": [safe_source],
            "curation_context": deepcopy(curation_context),
        }
    root = source_root.resolve()
    path = (root / context_ref).resolve()
    try:
        path.relative_to(root)
    except ValueError as exc:
        raise AuditError(f"context reference escapes source root: {context_ref!r}") from exc
    if path.is_symlink() or not path.is_file():
        raise AuditError(f"context artifact is missing: {context_ref!r}")
    try:
        context = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AuditError(f"cannot read context artifact {context_ref!r}: {exc}") from exc
    if not isinstance(context, dict):
        raise AuditError(f"context artifact is not an object: {context_ref!r}")
    root_id = intent.get("root_id")
    sources = context.get("sources")
    if not isinstance(sources, list):
        raise AuditError(f"context artifact lacks sources: {context_ref!r}")
    matching = [
        deepcopy(source)
        for source in sources
        if isinstance(source, dict) and source.get("root_id") == root_id
    ]
    if not matching:
        raise AuditError(
            f"context artifact {context_ref!r} lacks root {root_id!r}"
        )
    allowed = (
        "artifact_key",
        "change_context",
        "change_number",
        "diff_context",
        "endpoint",
        "file",
        "kind",
        "patch_set",
        "payload",
        "project",
        "schema_version",
        "source_digest",
    )
    return {
        **{key: deepcopy(context[key]) for key in allowed if key in context},
        "context_ref": context_ref,
        "sources": matching,
    }


def build_curation_source_index(
    sources: Sequence[dict[str, Any]],
    split: dict[str, Any],
    source_root: Path,
) -> dict[str, dict[str, Any]]:
    """Rebuild the exact bounded source evidence used by intent curation."""
    try:
        batches = prepare_intent_batches(
            sources,
            split,
            source_root,
            partition="evaluation-train",
        )
    except ReviewSourceError as exc:
        raise AuditError(f"cannot rebuild frozen curation sources: {exc}") from exc
    indexed: dict[str, dict[str, Any]] = {}
    for batch in batches:
        for source in batch["sources"]:
            source_id = source.get("source_id") if isinstance(source, dict) else None
            if not isinstance(source_id, str) or not source_id or source_id in indexed:
                raise AuditError("frozen curation sources repeat or omit a source ID")
            indexed[source_id] = source
    expected = {
        source.get("source_id") if isinstance(source, dict) else None for source in sources
    }
    if None in expected or set(indexed) != expected:
        raise AuditError("frozen curation source coverage differs from source set")
    return indexed


def _verification_index(
    verification: dict[str, Any], *, candidate_set_digest: str | None = None
) -> dict[str, dict[str, Any]]:
    expected_digest = (
        candidate_set_digest
        if candidate_set_digest is not None
        else verification.get("candidate_set_digest")
    )
    if not isinstance(expected_digest, str) or not expected_digest:
        raise AuditError("verification evidence lacks a candidate-set digest")
    try:
        by_candidate = _verification_evidence_by_candidate(
            verification, expected_digest
        )
    except ReviewSourceError as exc:
        raise AuditError(f"verification evidence {exc}") from exc
    return {
        candidate_id: deepcopy(by_candidate[candidate_id])
        for candidate_id in sorted(by_candidate)
    }


def _candidate_id_from_draft_id(draft_id: str) -> str:
    prefix = "DRAFT-CARD:"
    if not draft_id.startswith(prefix) or ":" not in draft_id[len(prefix) :]:
        raise AuditError(f"draft card ID {draft_id!r} has no candidate lineage")
    candidate_id, ordinal = draft_id[len(prefix) :].rsplit(":", 1)
    if not candidate_id or not ordinal.isdigit():
        raise AuditError(f"draft card ID {draft_id!r} has invalid candidate lineage")
    return candidate_id


def _merge_context(
    contexts: dict[str, dict[str, Any]], context: dict[str, Any]
) -> None:
    context_ref = context["context_ref"]
    context_key = context_ref
    if "curation_source_digest" in context:
        sources = context.get("sources")
        if not isinstance(sources, list) or len(sources) != 1:
            raise AuditError(
                f"curation context {context_ref!r} must contain one source view"
            )
        root_id = sources[0].get("root_id") if isinstance(sources[0], dict) else None
        if not isinstance(root_id, str) or not root_id:
            raise AuditError(f"curation context {context_ref!r} has an invalid root")
        context_key = f"{context_ref}\x00{root_id}"
    prior = contexts.get(context_key)
    if prior is None:
        contexts[context_key] = context
        return
    if {key: value for key, value in prior.items() if key != "sources"} != {
        key: value for key, value in context.items() if key != "sources"
    }:
        raise AuditError(f"context artifact {context_ref!r} changed across intents")
    by_root = {
        source.get("root_id"): source
        for source in prior["sources"]
        if isinstance(source, dict)
    }
    for source in context["sources"]:
        root_id = source.get("root_id") if isinstance(source, dict) else None
        if not isinstance(root_id, str) or not root_id:
            raise AuditError(f"context artifact {context_ref!r} has an invalid root")
        existing = by_root.get(root_id)
        if existing is not None and existing != source:
            raise AuditError(
                f"context artifact {context_ref!r} repeats a conflicting root"
            )
        by_root[root_id] = source
    prior["sources"] = [by_root[root_id] for root_id in sorted(by_root)]


def _card_verification_evidence(
    card: dict[str, Any],
    draft_ids: Sequence[str],
    verification_by_candidate: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    verification = card.get("verification")
    if not isinstance(verification, dict):
        raise AuditError(f"audit card {card.get('id')!r} has invalid verification")
    cited_by_field: dict[str, set[str]] = {}
    for field in ("current_source", "authoritative_sources"):
        values = verification.get(field)
        if not isinstance(values, list) or not all(
            isinstance(value, str) and value for value in values
        ):
            raise AuditError(f"audit card {card.get('id')!r} has invalid verification")
        cited_by_field[field] = set(values)

    found = {field: set() for field in cited_by_field}
    bundles: list[dict[str, Any]] = []
    candidate_ids = sorted({_candidate_id_from_draft_id(draft_id) for draft_id in draft_ids})
    for candidate_id in candidate_ids:
        candidate = verification_by_candidate.get(candidate_id)
        if candidate is None:
            raise AuditError(
                f"audit card {card.get('id')!r} lacks candidate evidence {candidate_id!r}"
            )
        bundle: dict[str, Any] = {
            "candidate_id": candidate_id,
            "limitations": deepcopy(candidate["limitations"]),
        }
        for field, cited_ids in cited_by_field.items():
            selected = [
                deepcopy(record)
                for record in candidate[field]
                if record.get("evidence_id") in cited_ids
            ]
            bundle[field] = selected
            found[field].update(record["evidence_id"] for record in selected)
        bundles.append(bundle)
    missing = {
        field: sorted(cited_by_field[field] - found[field])
        for field in cited_by_field
        if cited_by_field[field] - found[field]
    }
    if missing:
        raise AuditError(
            f"audit card {card.get('id')!r} cites missing candidate verification: {missing!r}"
        )
    return bundles


def _experience_evidence_bundle(
    card: dict[str, Any],
    *,
    target_id: str,
    intents_by_id: dict[str, dict[str, Any]],
    groups_by_id: dict[str, dict[str, Any]],
    drafts_by_id: dict[str, dict[str, Any]],
    source_root: Path,
    verification_by_candidate: dict[str, dict[str, Any]],
    curation_sources_by_id: dict[str, dict[str, Any]] | None,
) -> dict[str, Any]:
    source_ids = card.get("source_intents")
    if not isinstance(source_ids, list) or not source_ids:
        raise AuditError(f"audit target {target_id!r} has no source intents")
    source_intents = []
    contexts: dict[str, dict[str, Any]] = {}
    for intent_id in source_ids:
        intent = intents_by_id.get(intent_id)
        if intent is None:
            raise AuditError(
                f"audit target {target_id!r} references missing intent {intent_id!r}"
            )
        source_intents.append(deepcopy(intent))
        context = _load_context(source_root, intent, curation_sources_by_id)
        _merge_context(contexts, context)
    group = groups_by_id.get(card["id"])
    if group is None:
        raise AuditError(f"audit target {target_id!r} has no reconciliation lineage")
    draft_ids = group.get("draft_card_ids")
    if not isinstance(draft_ids, list) or any(
        draft_id not in drafts_by_id for draft_id in draft_ids
    ):
        raise AuditError(f"audit target {target_id!r} has invalid draft lineage")
    return {
        "experience": deepcopy(card),
        "source_intents": source_intents,
        "contexts": [contexts[key] for key in sorted(contexts)],
        "lineage": {
            **deepcopy(group),
            "draft_cards": [deepcopy(drafts_by_id[draft_id]) for draft_id in draft_ids],
        },
        "verification_evidence": _card_verification_evidence(
            card, draft_ids, verification_by_candidate
        ),
    }


def _target_evidence(
    target: dict[str, Any],
    *,
    intents_by_id: dict[str, dict[str, Any]],
    experiences_by_id: dict[str, dict[str, Any]],
    groups_by_id: dict[str, dict[str, Any]],
    drafts_by_id: dict[str, dict[str, Any]],
    source_root: Path,
    verification_by_candidate: dict[str, dict[str, Any]],
    curation_sources_by_id: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    target_id = target["target_id"]
    if target["target_kind"] == "experience":
        card = experiences_by_id.get(target["record_id"])
        if card is None:
            raise AuditError(f"audit target {target_id!r} references a missing card")
        evidence = _experience_evidence_bundle(
            card,
            target_id=target_id,
            intents_by_id=intents_by_id,
            groups_by_id=groups_by_id,
            drafts_by_id=drafts_by_id,
            source_root=source_root,
            verification_by_candidate=verification_by_candidate,
            curation_sources_by_id=curation_sources_by_id,
        )
        conflicts = card.get("conflicts", [])
        if (
            not isinstance(conflicts, list)
            or len(conflicts) != len(set(conflicts))
            or any(
                not isinstance(conflict_id, str)
                or not conflict_id
                or conflict_id == card["id"]
                for conflict_id in conflicts
            )
        ):
            raise AuditError(f"audit target {target_id!r} has invalid conflicts")
        conflict_evidence = []
        for conflict_id in conflicts:
            conflict = experiences_by_id.get(conflict_id)
            if conflict is None:
                raise AuditError(
                    f"audit target {target_id!r} references missing conflict {conflict_id!r}"
                )
            conflict_evidence.append(
                _experience_evidence_bundle(
                    conflict,
                    target_id=f"experience:{conflict_id}",
                    intents_by_id=intents_by_id,
                    groups_by_id=groups_by_id,
                    drafts_by_id=drafts_by_id,
                    source_root=source_root,
                    verification_by_candidate=verification_by_candidate,
                    curation_sources_by_id=curation_sources_by_id,
                )
            )
        return {
            **deepcopy(target),
            **evidence,
            "conflict_evidence": conflict_evidence,
        }
    intent = intents_by_id.get(target["record_id"])
    if intent is None:
        raise AuditError(f"audit target {target_id!r} references a missing intent")
    if target["target_kind"] == "mapped_intent":
        if intent.get("disposition") != "mapped":
            raise AuditError(f"audit target {target_id!r} is not a mapped intent")
        experience_ids = intent.get("experience_ids")
        if not isinstance(experience_ids, list) or not experience_ids:
            raise AuditError(f"audit target {target_id!r} has no mapped experiences")
        mapped_experiences: list[dict[str, Any]] = []
        for card_id in experience_ids:
            card = experiences_by_id.get(card_id)
            if card is None or intent["intent_id"] not in card.get("source_intents", []):
                raise AuditError(
                    f"audit target {target_id!r} has broken experience mapping"
                )
            group = groups_by_id.get(card_id)
            if group is None:
                raise AuditError(
                    f"audit target {target_id!r} has no reconciliation lineage"
                )
            draft_ids = group.get("draft_card_ids")
            if not isinstance(draft_ids, list) or any(
                draft_id not in drafts_by_id for draft_id in draft_ids
            ):
                raise AuditError(
                    f"audit target {target_id!r} has invalid draft lineage"
                )
            mapped_experiences.append(
                {
                    "experience": deepcopy(card),
                    "lineage": {
                        **deepcopy(group),
                        "draft_cards": [
                            deepcopy(drafts_by_id[draft_id]) for draft_id in draft_ids
                        ],
                    },
                    "verification_evidence": _card_verification_evidence(
                        card, draft_ids, verification_by_candidate
                    ),
                }
            )
        return {
            **deepcopy(target),
            "source_intents": [deepcopy(intent)],
            "contexts": [
                _load_context(source_root, intent, curation_sources_by_id)
            ],
            "mapped_experiences": mapped_experiences,
        }
    if target["target_kind"] != "unresolvable_intent" or intent.get(
        "disposition"
    ) != "unresolvable_context":
        raise AuditError(f"audit target {target_id!r} has an invalid intent kind")
    return {
        **deepcopy(target),
        "experience": None,
        "source_intents": [deepcopy(intent)],
        "contexts": [_load_context(source_root, intent, curation_sources_by_id)],
        "lineage": None,
        "verification_evidence": [],
    }


def _materialize_audit_evidence(
    *,
    targets: Sequence[dict[str, Any]],
    intents: Sequence[dict[str, Any]],
    experiences: Sequence[dict[str, Any]],
    groups: Sequence[dict[str, Any]],
    draft_cards: Sequence[dict[str, Any]],
    source_root: Path,
    verification_evidence: dict[str, Any],
    curation_sources_by_id: dict[str, dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    target_ids = [target.get("target_id") for target in targets]
    if (
        any(not isinstance(target_id, str) or not target_id for target_id in target_ids)
        or len(target_ids) != len(set(target_ids))
    ):
        raise AuditError("audit target inventory is invalid")
    intents_by_id = {intent["intent_id"]: intent for intent in intents}
    experiences_by_id = {card["id"]: card for card in experiences}
    groups_by_id = {group["canonical_id"]: group for group in groups}
    drafts_by_id = {card["id"]: card for card in draft_cards}
    if len(intents_by_id) != len(intents) or len(experiences_by_id) != len(experiences):
        raise AuditError("audit source inventory repeats IDs")
    verification_by_candidate = _verification_index(verification_evidence)
    draft_candidate_ids = {
        _candidate_id_from_draft_id(card["id"]) for card in draft_cards
    }
    if draft_candidate_ids != set(verification_by_candidate):
        raise AuditError(
            "audit draft-card candidates differ from verification evidence"
        )
    evidence_targets = [
        _target_evidence(
            target,
            intents_by_id=intents_by_id,
            experiences_by_id=experiences_by_id,
            groups_by_id=groups_by_id,
            drafts_by_id=drafts_by_id,
            source_root=source_root,
            verification_by_candidate=verification_by_candidate,
            curation_sources_by_id=curation_sources_by_id,
        )
        for target in targets
    ]
    return sorted(evidence_targets, key=lambda target: target["target_id"])


def prepare_audit_runtime(
    *,
    targets: Sequence[dict[str, Any]],
    intents: Sequence[dict[str, Any]],
    experiences: Sequence[dict[str, Any]],
    groups: Sequence[dict[str, Any]],
    draft_cards: Sequence[dict[str, Any]],
    source_root: Path,
    verification_evidence: dict[str, Any],
    curation_sources_by_id: dict[str, dict[str, Any]] | None = None,
    frozen_evidence_targets: Sequence[dict[str, Any]] | None = None,
    session_id: str,
    session_seed: str,
    output_dir: Path,
    max_targets: int = 2,
) -> dict[str, Any]:
    """Build frozen raw-source audit batches for one independent session."""
    if not _is_runtime_curation_path(output_dir):
        raise AuditError(
            "raw audit batches must stay under the private runtime tree "
            ".humanize/gerrit-review-curation"
        )
    if not session_id or not session_seed:
        raise AuditError("audit session ID and seed must be nonblank")
    if isinstance(max_targets, bool) or not isinstance(max_targets, int) or max_targets < 1:
        raise AuditError("max_targets must be a positive integer")
    target_ids = [target.get("target_id") for target in targets]
    if (
        any(not isinstance(target_id, str) or not target_id for target_id in target_ids)
        or len(target_ids) != len(set(target_ids))
    ):
        raise AuditError("audit target inventory is invalid")
    if frozen_evidence_targets is None:
        canonical_evidence = _materialize_audit_evidence(
            targets=targets,
            intents=intents,
            experiences=experiences,
            groups=groups,
            draft_cards=draft_cards,
            source_root=source_root,
            verification_evidence=verification_evidence,
            curation_sources_by_id=curation_sources_by_id,
        )
    else:
        canonical_evidence = deepcopy(list(frozen_evidence_targets))
        evidence_ids = [
            target.get("target_id") if isinstance(target, dict) else None
            for target in canonical_evidence
        ]
        if (
            len(evidence_ids) != len(set(evidence_ids))
            or set(evidence_ids) != set(target_ids)
        ):
            raise AuditError("frozen audit evidence differs from target inventory")
        canonical_evidence.sort(key=lambda target: target["target_id"])
    evidence_targets = deepcopy(canonical_evidence)
    evidence_targets.sort(
        key=lambda target: (
            _stable_rank(session_seed, target["target_id"]),
            target["target_id"],
        )
    )
    selection_digest = _digest(sorted(targets, key=lambda target: target["target_id"]))
    batches = [
        evidence_targets[index : index + max_targets]
        for index in range(0, len(evidence_targets), max_targets)
    ]
    output_dir.mkdir(parents=True, exist_ok=True)
    expected_paths: set[Path] = set()
    entries: list[dict[str, Any]] = []
    for ordinal, batch_targets in enumerate(batches, 1):
        ids = [target["target_id"] for target in batch_targets]
        batch_id = f"audit-{ordinal:04d}-{_digest(ids)[:12]}"
        batch = {
            "schema_version": 1,
            "batch_id": batch_id,
            "session_id": session_id,
            "selection_digest": selection_digest,
            "targets": batch_targets,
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
                "target_count": len(ids),
                "target_ids_digest": _digest(ids),
            }
        )
    for stale in output_dir.glob("audit-*.json"):
        if stale.resolve() not in expected_paths:
            stale.unlink()
    manifest: dict[str, Any] = {
        "schema_version": 1,
        "kind": "review_experience_audit",
        "session_id": session_id,
        "session_seed": session_seed,
        "selection_digest": selection_digest,
        "intent_digest": _digest(sorted(intents, key=lambda item: item["intent_id"])),
        "experience_digest": _digest(
            sorted(experiences, key=lambda item: item["id"])
        ),
        "group_digest": _digest(sorted(groups, key=lambda item: item["canonical_id"])),
        "draft_card_digest": _digest(
            sorted(draft_cards, key=lambda item: item["id"])
        ),
        "verification_evidence_digest": _digest(verification_evidence),
        "source_evidence_digest": _digest(canonical_evidence),
        "target_count": len(targets),
        "max_targets_per_batch": max_targets,
        "batch_count": len(entries),
        "batches": entries,
        "batch_set_digest": _digest(entries),
    }
    manifest["manifest_digest"] = _manifest_digest(manifest)
    _atomic_write(output_dir / "manifest.json", _json_bytes(manifest))
    _atomic_write(
        output_dir / "selection.json",
        _json_bytes(sorted(targets, key=lambda target: target["target_id"])),
    )
    return manifest


def _validate_campaign_sessions(
    sessions: Sequence[tuple[str, str]],
) -> list[tuple[str, str]]:
    if len(sessions) != 2:
        raise AuditError("an audit campaign requires two independent sessions")
    normalized: list[tuple[str, str]] = []
    for session in sessions:
        if (
            not isinstance(session, tuple)
            or len(session) != 2
            or not all(isinstance(value, str) and value.strip() for value in session)
        ):
            raise AuditError("audit campaign has an invalid independent session")
        session_id, session_seed = (value.strip() for value in session)
        if (
            Path(session_id).name != session_id
            or session_id in {".", ".."}
            or "\x00" in session_id
        ):
            raise AuditError("audit campaign has an unsafe independent session ID")
        normalized.append((session_id, session_seed))
    if len({session_id for session_id, _ in normalized}) != len(normalized) or len(
        {session_seed for _, session_seed in normalized}
    ) != len(normalized):
        raise AuditError("audit campaign sessions are not independent")
    return normalized


def _singleton_experience_ids(
    experiences: Sequence[dict[str, Any]], groups: Sequence[dict[str, Any]]
) -> set[str]:
    experience_ids = {
        card.get("id") for card in experiences if isinstance(card, dict)
    }
    if None in experience_ids or len(experience_ids) != len(experiences):
        raise AuditError("audit campaign experience inventory is invalid")
    seen: set[str] = set()
    singleton_ids: set[str] = set()
    for group in groups:
        canonical_id = group.get("canonical_id") if isinstance(group, dict) else None
        draft_ids = group.get("draft_card_ids") if isinstance(group, dict) else None
        requires_merge = group.get("requires_merge") if isinstance(group, dict) else None
        if (
            not isinstance(canonical_id, str)
            or canonical_id not in experience_ids
            or canonical_id in seen
            or not isinstance(draft_ids, list)
            or not draft_ids
            or not all(isinstance(draft_id, str) and draft_id for draft_id in draft_ids)
            or len(draft_ids) != len(set(draft_ids))
            or not isinstance(requires_merge, bool)
            or requires_merge is not (len(draft_ids) > 1)
        ):
            raise AuditError("audit campaign reconciliation groups are invalid")
        seen.add(canonical_id)
        if not requires_merge:
            singleton_ids.add(canonical_id)
    if seen != experience_ids:
        raise AuditError("audit campaign reconciliation group coverage is incomplete")
    return singleton_ids


def prepare_audit_campaign(
    *,
    intents: Sequence[dict[str, Any]],
    experiences: Sequence[dict[str, Any]],
    groups: Sequence[dict[str, Any]],
    draft_cards: Sequence[dict[str, Any]],
    source_root: Path,
    verification_evidence: dict[str, Any],
    curation_sources_by_id: dict[str, dict[str, Any]],
    intent_provenance: dict[str, Any] | None = None,
    campaign_seed: str,
    sessions: Sequence[tuple[str, str]],
    output_dir: Path,
    sample_size: int = 300,
    max_targets: int = 2,
    required_experience_ids: Iterable[str] | None = None,
) -> dict[str, Any]:
    """Freeze one target selection and prepare two independently ordered audits."""
    normalized_sessions = _validate_campaign_sessions(sessions)
    if not isinstance(campaign_seed, str) or not campaign_seed.strip():
        raise AuditError("audit campaign seed must be nonblank")
    if not _is_runtime_curation_path(output_dir):
        raise AuditError(
            "raw audit campaign must stay under the private runtime tree "
            ".humanize/gerrit-review-curation"
        )
    provenance_digest, intent_source_set_digest = _validate_intent_provenance(
        intents,
        curation_sources_by_id,
        intent_provenance,
        experiences=experiences,
        groups=groups,
        draft_cards=draft_cards,
    )
    singleton_ids = _singleton_experience_ids(experiences, groups)
    targets = select_audit_targets(
        intents,
        experiences,
        singleton_ids=singleton_ids,
        seed=campaign_seed,
        sample_size=sample_size,
        source_outcomes_by_intent={
            intent_id: source.get("outcome")
            for intent_id, source in curation_sources_by_id.items()
        },
        required_experience_ids=required_experience_ids,
    )
    if not targets:
        raise AuditError("audit campaign target selection is empty")

    output_dir.mkdir(parents=True, exist_ok=True)
    ordered_targets = sorted(targets, key=lambda target: target["target_id"])
    frozen_evidence_targets = _materialize_audit_evidence(
        targets=ordered_targets,
        intents=intents,
        experiences=experiences,
        groups=groups,
        draft_cards=draft_cards,
        source_root=source_root,
        verification_evidence=verification_evidence,
        curation_sources_by_id=curation_sources_by_id,
    )
    source_evidence_digest = _digest(frozen_evidence_targets)
    session_records: list[dict[str, Any]] = []
    for session_id, session_seed in normalized_sessions:
        session_dir = output_dir / session_id
        runtime = prepare_audit_runtime(
            targets=ordered_targets,
            intents=intents,
            experiences=experiences,
            groups=groups,
            draft_cards=draft_cards,
            source_root=source_root,
            verification_evidence=verification_evidence,
            curation_sources_by_id=curation_sources_by_id,
            frozen_evidence_targets=frozen_evidence_targets,
            session_id=session_id,
            session_seed=session_seed,
            output_dir=session_dir,
            max_targets=max_targets,
        )
        if runtime["source_evidence_digest"] != source_evidence_digest:
            raise AuditError("independent session evidence differs from frozen snapshot")
        session_records.append(
            {
                "session_id": session_id,
                "session_seed": session_seed,
                "path": session_id,
                "runtime_manifest_digest": runtime["manifest_digest"],
                "source_evidence_digest": runtime["source_evidence_digest"],
                "batch_set_digest": runtime["batch_set_digest"],
            }
        )

    manifest: dict[str, Any] = {
        "schema_version": 1,
        "kind": "review_experience_audit_campaign",
        "campaign_seed": campaign_seed.strip(),
        "intent_provenance_digest": provenance_digest,
        "intent_source_set_digest": intent_source_set_digest,
        "selection_digest": _digest(ordered_targets),
        "source_evidence_digest": source_evidence_digest,
        "target_count": len(ordered_targets),
        "session_count": len(session_records),
        "sessions": session_records,
    }
    manifest["manifest_digest"] = _manifest_digest(manifest)
    _atomic_write(output_dir / "selection.json", _json_bytes(ordered_targets))
    _atomic_write(output_dir / "manifest.json", _json_bytes(manifest))
    return manifest


def _validate_intent_provenance(
    intents: Sequence[dict[str, Any]],
    curation_sources_by_id: dict[str, dict[str, Any]],
    provenance: dict[str, Any] | None,
    *,
    experiences: Sequence[dict[str, Any]],
    groups: Sequence[dict[str, Any]],
    draft_cards: Sequence[dict[str, Any]],
) -> tuple[str, str]:
    if not isinstance(provenance, dict):
        raise AuditError("audit campaign requires final intent provenance")
    ordered_intents = sorted(intents, key=lambda intent: intent["intent_id"])
    kind = provenance.get("kind")
    if kind == "intent_recuration_application":
        provenance_digest = provenance.get("audit_digest")
        expected_digest = _knowledge_digest(
            {key: value for key, value in provenance.items() if key != "audit_digest"}
        )
        intent_digest = provenance.get("ledger_records_digest")
        recorded_source_set_digest = provenance.get("source_set_digest")
    elif kind == "review_experience_snapshot":
        provenance_digest = provenance.get("manifest_digest")
        expected_digest = _knowledge_digest(
            {key: value for key, value in provenance.items() if key != "manifest_digest"}
        )
        intent_digest = provenance.get("intent_digest")
        recorded_source_set_digest = provenance.get("intent_source_set_digest")
    else:
        raise AuditError("final intent provenance differs from contract")
    if (
        provenance.get("schema_version") != 1
        or not isinstance(provenance_digest, str)
        or provenance_digest != expected_digest
    ):
        raise AuditError("final intent provenance differs from contract")
    if intent_digest != _knowledge_digest(ordered_intents):
        raise AuditError("final intent provenance does not bind the intent ledger")
    refs: list[dict[str, str]] = []
    for source_id in sorted(curation_sources_by_id):
        source = curation_sources_by_id[source_id]
        source_digest = source.get("source_digest") if isinstance(source, dict) else None
        if (
            not isinstance(source_id, str)
            or not source_id
            or not isinstance(source_digest, str)
            or re.fullmatch(r"[0-9a-f]{64}", source_digest) is None
        ):
            raise AuditError("frozen curation source snapshot is invalid")
        refs.append({"source_id": source_id, "source_digest": source_digest})
    source_set_digest = _knowledge_digest(refs)
    if recorded_source_set_digest != source_set_digest:
        raise AuditError("intent provenance belongs to a different source snapshot")
    if kind == "review_experience_snapshot":
        artifacts = (
            (
                "experience_digest",
                experiences,
                "id",
                False,
            ),
            (
                "canonical_group_digest",
                groups,
                "canonical_id",
                True,
            ),
            (
                "draft_card_digest",
                draft_cards,
                "id",
                False,
            ),
        )
        for digest_field, records, identity_field, preserve_order in artifacts:
            if any(
                not isinstance(record, dict)
                or not isinstance(record.get(identity_field), str)
                or not record[identity_field]
                for record in records
            ):
                raise AuditError("audit campaign snapshot artifacts are invalid")
            ordered_records = (
                list(records)
                if preserve_order
                else sorted(records, key=lambda record: record[identity_field])
            )
            if provenance.get(digest_field) != _knowledge_digest(ordered_records):
                raise AuditError(
                    "final experience snapshot does not bind the audit snapshot artifacts"
                )
    return provenance_digest, source_set_digest


def _load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AuditError(f"cannot read audit JSON {path}: {exc}") from exc


def _load_audit_ledger(path: Path, session_id: str) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise AuditError(f"cannot read audit ledger {path}: {exc}") from exc
    for line_number, raw_line in enumerate(lines, 1):
        if not raw_line.strip():
            continue
        try:
            record = json.loads(raw_line)
        except json.JSONDecodeError as exc:
            raise AuditError(
                f"audit ledger {path} line {line_number} is invalid JSON"
            ) from exc
        if not isinstance(record, dict) or set(record) != {
            "session_id",
            "batch_id",
            "verdict",
        }:
            raise AuditError(
                f"audit ledger {path} line {line_number} differs from contract"
            )
        if record.get("session_id") != session_id:
            raise AuditError(f"audit ledger {path} has a session identity mismatch")
        if not isinstance(record.get("batch_id"), str) or not record["batch_id"]:
            raise AuditError(f"audit ledger {path} has an invalid batch identity")
        verdict = record.get("verdict")
        if not isinstance(verdict, dict):
            raise AuditError(f"audit ledger {path} has an invalid verdict")
        records.append(record)
    return records


def _load_campaign_runtime(
    campaign_dir: Path,
    session: dict[str, Any],
    *,
    selection_digest: str,
    source_evidence_digest: str,
    target_ids: set[str],
) -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    session_path = session["path"]
    if (
        not isinstance(session_path, str)
        or Path(session_path).name != session_path
        or session_path in {".", ".."}
    ):
        raise AuditError("audit campaign has an unsafe session runtime path")
    session_dir = campaign_dir / session_path
    runtime = _load_json(session_dir / "manifest.json")
    required = {
        "schema_version",
        "kind",
        "session_id",
        "session_seed",
        "selection_digest",
        "intent_digest",
        "experience_digest",
        "group_digest",
        "draft_card_digest",
        "verification_evidence_digest",
        "source_evidence_digest",
        "target_count",
        "max_targets_per_batch",
        "batch_count",
        "batches",
        "batch_set_digest",
        "manifest_digest",
    }
    if (
        not isinstance(runtime, dict)
        or set(runtime) != required
        or runtime.get("schema_version") != 1
        or runtime.get("kind") != "review_experience_audit"
        or runtime.get("manifest_digest") != _manifest_digest(runtime)
        or runtime.get("manifest_digest") != session["runtime_manifest_digest"]
        or runtime.get("session_id") != session["session_id"]
        or runtime.get("session_seed") != session["session_seed"]
        or runtime.get("selection_digest") != selection_digest
        or runtime.get("source_evidence_digest") != source_evidence_digest
        or runtime.get("source_evidence_digest") != session["source_evidence_digest"]
        or runtime.get("batch_set_digest") != session["batch_set_digest"]
    ):
        raise AuditError("audit campaign frozen runtime differs from its session")
    entries = runtime.get("batches")
    if (
        not isinstance(entries, list)
        or runtime.get("batch_count") != len(entries)
        or _digest(entries) != runtime.get("batch_set_digest")
    ):
        raise AuditError("audit campaign frozen runtime batch inventory is invalid")
    batches_by_id: dict[str, dict[str, Any]] = {}
    covered: set[str] = set()
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {
            "batch_id",
            "path",
            "digest",
            "target_count",
            "target_ids_digest",
        }:
            raise AuditError("audit campaign frozen runtime entry is invalid")
        path_value = entry["path"]
        if not isinstance(path_value, str) or Path(path_value).name != path_value:
            raise AuditError("audit campaign frozen runtime entry path is unsafe")
        batch_path = session_dir / path_value
        try:
            batch_bytes = batch_path.read_bytes()
        except OSError as exc:
            raise AuditError(f"cannot read frozen audit batch {batch_path}: {exc}") from exc
        if hashlib.sha256(batch_bytes).hexdigest() != entry["digest"]:
            raise AuditError("audit campaign frozen runtime batch digest mismatch")
        batch = _load_json(batch_path)
        if (
            not isinstance(batch, dict)
            or batch.get("batch_id") != entry["batch_id"]
            or batch.get("session_id") != session["session_id"]
            or batch.get("selection_digest") != selection_digest
            or not isinstance(batch.get("targets"), list)
        ):
            raise AuditError("audit campaign frozen runtime batch identity is invalid")
        ids = [
            target.get("target_id") if isinstance(target, dict) else None
            for target in batch["targets"]
        ]
        if (
            any(not isinstance(target_id, str) or not target_id for target_id in ids)
            or len(ids) != len(set(ids))
            or len(ids) != entry["target_count"]
            or _digest(ids) != entry["target_ids_digest"]
            or covered.intersection(ids)
        ):
            raise AuditError("audit campaign frozen runtime target coverage is invalid")
        batches_by_id[entry["batch_id"]] = batch
        covered.update(ids)
    if covered != target_ids or runtime.get("target_count") != len(target_ids):
        raise AuditError("audit campaign frozen runtime target coverage is incomplete")
    return runtime, batches_by_id


def _load_audit_run_manifest(
    path: Path,
    *,
    session: dict[str, Any],
    runtime: dict[str, Any],
    ledger_digest: str,
) -> dict[str, Any]:
    run = _load_json(path)
    required = {
        "schema_version",
        "kind",
        "session_id",
        "session_seed",
        "selection_digest",
        "target_count",
        "source_evidence_digest",
        *_AUDIT_RUN_CONTRACT_FIELDS,
        "runtime_manifest_digest",
        "audit_ledger_digest",
        "batches",
        "manifest_digest",
    }
    if (
        not isinstance(run, dict)
        or set(run) != required
        or run.get("schema_version") != 1
        or run.get("kind") != "review_experience_audit_run"
        or run.get("manifest_digest") != _manifest_digest(run)
        or run.get("session_id") != session["session_id"]
        or run.get("session_seed") != session["session_seed"]
        or run.get("selection_digest") != runtime["selection_digest"]
        or run.get("target_count") != runtime["target_count"]
        or run.get("source_evidence_digest") != runtime["source_evidence_digest"]
        or run.get("runtime_manifest_digest") != runtime["manifest_digest"]
    ):
        raise AuditError("audit run manifest differs from its frozen runtime")
    if run.get("audit_ledger_digest") != ledger_digest:
        raise AuditError("audit run manifest does not bind the scored ledger")
    runtime_entries = {entry["batch_id"]: entry for entry in runtime["batches"]}
    states = run.get("batches")
    if not isinstance(states, list) or len(states) != len(runtime_entries):
        raise AuditError("audit run manifest batch coverage is incomplete")
    seen: set[str] = set()
    for state in states:
        batch_id = state.get("batch_id") if isinstance(state, dict) else None
        entry = runtime_entries.get(batch_id)
        if (
            entry is None
            or batch_id in seen
            or state.get("batch_digest") != entry["digest"]
            or state.get("target_count") != entry["target_count"]
            or state.get("target_ids_digest") != entry["target_ids_digest"]
            or state.get("status") != "accepted"
            or not isinstance(state.get("output_digest"), str)
        ):
            raise AuditError("audit run manifest has an unaccepted frozen batch")
        seen.add(batch_id)
    return run


def score_audit_campaign(
    *,
    campaign_dir: Path,
    audit_ledgers: dict[str, Path],
    run_manifests: dict[str, Path],
    output_path: Path,
    minimum_source_agreement: float = 0.95,
) -> dict[str, Any]:
    """Validate both audit ledgers, enforce thresholds, and write one report."""
    manifest = _load_json(campaign_dir / "manifest.json")
    required = {
        "schema_version",
        "kind",
        "campaign_seed",
        "intent_provenance_digest",
        "intent_source_set_digest",
        "selection_digest",
        "source_evidence_digest",
        "target_count",
        "session_count",
        "sessions",
        "manifest_digest",
    }
    if (
        not isinstance(manifest, dict)
        or set(manifest) != required
        or manifest.get("schema_version") != 1
        or manifest.get("kind") != "review_experience_audit_campaign"
        or manifest.get("manifest_digest") != _manifest_digest(manifest)
        or any(
            re.fullmatch(r"[0-9a-f]{64}", str(manifest.get(field))) is None
            for field in ("intent_provenance_digest", "intent_source_set_digest")
        )
    ):
        raise AuditError("audit campaign manifest differs from contract")
    selection = _load_json(campaign_dir / "selection.json")
    if not isinstance(selection, list) or _digest(selection) != manifest["selection_digest"]:
        raise AuditError("audit campaign selection digest mismatch")
    target_ids = [
        target.get("target_id") if isinstance(target, dict) else None
        for target in selection
    ]
    if (
        manifest.get("target_count") != len(target_ids)
        or any(not isinstance(target_id, str) or not target_id for target_id in target_ids)
        or len(target_ids) != len(set(target_ids))
    ):
        raise AuditError("audit campaign target inventory is invalid")
    raw_sessions = manifest.get("sessions")
    if not isinstance(raw_sessions, list):
        raise AuditError("audit campaign session inventory is invalid")
    session_pairs: list[tuple[str, str]] = []
    for session in raw_sessions:
        if not isinstance(session, dict) or set(session) != {
            "session_id",
            "session_seed",
            "path",
            "runtime_manifest_digest",
            "source_evidence_digest",
            "batch_set_digest",
        }:
            raise AuditError("audit campaign session inventory is invalid")
        session_pairs.append((session["session_id"], session["session_seed"]))
    source_evidence_digest = manifest.get("source_evidence_digest")
    if (
        not isinstance(source_evidence_digest, str)
        or len(source_evidence_digest) != 64
        or any(
            session["source_evidence_digest"] != source_evidence_digest
            for session in raw_sessions
        )
    ):
        raise AuditError("independent sessions do not use the same frozen evidence")
    normalized_sessions = _validate_campaign_sessions(session_pairs)
    if manifest.get("session_count") != len(normalized_sessions):
        raise AuditError("audit campaign session count mismatch")
    expected_sessions = {session_id for session_id, _ in normalized_sessions}
    if set(audit_ledgers) != expected_sessions:
        raise AuditError("audit campaign ledger inventory differs from sessions")
    if set(run_manifests) != expected_sessions:
        raise AuditError("audit run-manifest inventory differs from sessions")

    session_verdicts: dict[str, list[dict[str, Any]]] = {}
    ledger_digests: dict[str, str] = {}
    run_manifest_digests: dict[str, str] = {}
    contract_digest: str | None = None
    sessions_by_id = {session["session_id"]: session for session in raw_sessions}
    for session_id in sorted(expected_sessions):
        ledger_path = audit_ledgers[session_id]
        records = _load_audit_ledger(ledger_path, session_id)
        try:
            ledger_digest = hashlib.sha256(ledger_path.read_bytes()).hexdigest()
        except OSError as exc:
            raise AuditError(f"cannot digest audit ledger {ledger_path}: {exc}") from exc
        ledger_digests[session_id] = ledger_digest
        session = sessions_by_id[session_id]
        runtime, batches_by_id = _load_campaign_runtime(
            campaign_dir,
            session,
            selection_digest=manifest["selection_digest"],
            source_evidence_digest=source_evidence_digest,
            target_ids=set(target_ids),
        )
        targets_by_batch = {
            batch_id: {target["target_id"] for target in batch["targets"]}
            for batch_id, batch in batches_by_id.items()
        }
        run = _load_audit_run_manifest(
            run_manifests[session_id],
            session=session,
            runtime=runtime,
            ledger_digest=ledger_digest,
        )
        current_contract_digest = _digest(
            {field: run[field] for field in _AUDIT_RUN_CONTRACT_FIELDS}
        )
        if contract_digest is None:
            contract_digest = current_contract_digest
        elif current_contract_digest != contract_digest:
            raise AuditError("independent audit sessions used different run contracts")
        run_manifest_digests[session_id] = run["manifest_digest"]
        actual_by_batch: dict[str, set[str]] = defaultdict(set)
        for record in records:
            batch_id = record["batch_id"]
            target_id = record["verdict"]["target_id"]
            if batch_id not in targets_by_batch or target_id not in targets_by_batch[batch_id]:
                raise AuditError("audit ledger verdict is not bound to its frozen batch")
            if target_id in actual_by_batch[batch_id]:
                raise AuditError("audit ledger repeats a frozen target")
            actual_by_batch[batch_id].add(target_id)
        if actual_by_batch != targets_by_batch:
            raise AuditError("audit ledger frozen batch coverage is incomplete")
        verdicts = [record["verdict"] for record in records]
        records_by_batch: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for record in records:
            records_by_batch[record["batch_id"]].append(record["verdict"])
        for batch_id, batch in batches_by_id.items():
            validate_audit_output(batch, {"audits": records_by_batch[batch_id]})
        session_verdicts[session_id] = verdicts

    report = score_audit_sessions(
        target_ids,
        session_verdicts,
        minimum_source_agreement=minimum_source_agreement,
    )
    report["campaign_manifest_digest"] = manifest["manifest_digest"]
    report["selection_digest"] = manifest["selection_digest"]
    report["ledger_digests"] = ledger_digests
    report["run_manifest_digests"] = run_manifest_digests
    report["run_contract_digest"] = contract_digest
    _atomic_write(output_path, _json_bytes(report))
    return report


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise AuditError(f"cannot read audit input {path}: {exc}") from exc
    for line_number, raw_line in enumerate(lines, 1):
        if not raw_line.strip():
            continue
        try:
            record = json.loads(raw_line)
        except json.JSONDecodeError as exc:
            raise AuditError(
                f"audit input {path} line {line_number} is invalid JSON"
            ) from exc
        if not isinstance(record, dict):
            raise AuditError(f"audit input {path} line {line_number} is not an object")
        records.append(record)
    return records


def _named_spec(value: str, label: str) -> tuple[str, str]:
    name, separator, payload = value.partition("=")
    if not separator or not name.strip() or not payload.strip():
        raise AuditError(f"{label} must use NAME=VALUE")
    return name.strip(), payload.strip()


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Prepare and score independent review-experience audits"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    prepare = subparsers.add_parser("prepare")
    prepare.add_argument("--intents", type=Path, required=True)
    prepare.add_argument("--experiences", type=Path, required=True)
    prepare.add_argument("--groups", type=Path, required=True)
    prepare.add_argument("--draft-ledger", type=Path, required=True)
    prepare.add_argument("--source-root", type=Path, required=True)
    prepare.add_argument("--source-set", type=Path, required=True)
    prepare.add_argument("--intent-provenance", type=Path, required=True)
    prepare.add_argument("--split", type=Path, required=True)
    prepare.add_argument("--verification-evidence", type=Path, required=True)
    prepare.add_argument("--campaign-seed", required=True)
    prepare.add_argument("--session", action="append", required=True)
    prepare.add_argument("--output-dir", type=Path, required=True)
    prepare.add_argument("--sample-size", type=int, default=300)
    prepare.add_argument("--max-targets", type=int, default=2)
    prepare.add_argument("--experience-ids", type=Path)

    score = subparsers.add_parser("score")
    score.add_argument("--campaign-dir", type=Path, required=True)
    score.add_argument("--ledger", action="append", required=True)
    score.add_argument("--run-manifest", action="append", required=True)
    score.add_argument("--output", type=Path, required=True)
    score.add_argument("--minimum-source-agreement", type=float, default=0.95)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "prepare":
            sessions = [_named_spec(value, "session") for value in args.session]
            experiences = _load_json(args.experiences)
            groups = _load_json(args.groups)
            verification = _load_json(args.verification_evidence)
            split = _load_json(args.split)
            if not isinstance(experiences, list) or not all(
                isinstance(card, dict) for card in experiences
            ):
                raise AuditError("experience input must be an object array")
            if not isinstance(groups, list) or not all(
                isinstance(group, dict) for group in groups
            ):
                raise AuditError("group input must be an object array")
            if not isinstance(verification, dict):
                raise AuditError("verification evidence must be an object")
            if not isinstance(split, dict):
                raise AuditError("source split must be an object")
            required_experience_ids = (
                _load_json(args.experience_ids)
                if args.experience_ids is not None
                else None
            )
            if required_experience_ids is not None and (
                not isinstance(required_experience_ids, list)
                or any(not isinstance(item, str) for item in required_experience_ids)
            ):
                raise AuditError("experience ID input must be a string array")
            curation_sources = build_curation_source_index(
                _load_jsonl(args.source_set),
                split,
                args.source_root,
            )
            intents = _load_jsonl(args.intents)
            intent_provenance = _load_json(args.intent_provenance)
            if not isinstance(intent_provenance, dict):
                raise AuditError("final intent provenance must be an object")
            try:
                intent_ledger_digest = hashlib.sha256(args.intents.read_bytes()).hexdigest()
            except OSError as exc:
                raise AuditError(f"cannot digest intent ledger {args.intents}: {exc}") from exc
            provenance_ledger_field = (
                "intent_ledger_digest"
                if intent_provenance.get("kind") == "review_experience_snapshot"
                else "ledger_digest"
            )
            if intent_provenance.get(provenance_ledger_field) != intent_ledger_digest:
                raise AuditError("final intent provenance does not bind the intent ledger file")
            result = prepare_audit_campaign(
                intents=intents,
                experiences=experiences,
                groups=groups,
                draft_cards=_load_jsonl(args.draft_ledger),
                source_root=args.source_root,
                verification_evidence=verification,
                curation_sources_by_id=curation_sources,
                intent_provenance=intent_provenance,
                campaign_seed=args.campaign_seed,
                sessions=sessions,
                output_dir=args.output_dir,
                sample_size=args.sample_size,
                max_targets=args.max_targets,
                required_experience_ids=required_experience_ids,
            )
        else:
            ledger_specs = [_named_spec(value, "ledger") for value in args.ledger]
            run_specs = [
                _named_spec(value, "run manifest") for value in args.run_manifest
            ]
            if len({name for name, _ in ledger_specs}) != len(ledger_specs):
                raise AuditError("audit ledger session name is repeated")
            if len({name for name, _ in run_specs}) != len(run_specs):
                raise AuditError("audit run-manifest session name is repeated")
            result = score_audit_campaign(
                campaign_dir=args.campaign_dir,
                audit_ledgers={name: Path(path) for name, path in ledger_specs},
                run_manifests={name: Path(path) for name, path in run_specs},
                output_path=args.output,
                minimum_source_agreement=args.minimum_source_agreement,
            )
    except AuditError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True))
    return 1 if args.command == "score" and result.get("accepted") is not True else 0


if __name__ == "__main__":
    raise SystemExit(main())
