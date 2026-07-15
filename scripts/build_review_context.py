#!/usr/bin/env python3
"""Select canonical review experience and bounded historical evidence."""

from __future__ import annotations

import fnmatch
import hashlib
import html
import json
import os
import re
import stat
import tempfile
import threading
import unicodedata
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence
from urllib.parse import quote, urlsplit, urlunsplit

if __package__ in {None, ""}:
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.review_knowledge import (  # noqa: E402
    KnowledgeValidationError,
    validate_experience_batch,
    validate_intent_batch,
)


class ReviewContextError(RuntimeError):
    """Review context inputs violate the canonical selection contract."""


_ACTIVE_STATUSES = frozenset({"active", "conflicted"})
_LANGUAGE_SUFFIXES = {
    ".c": frozenset({"c"}),
    ".cc": frozenset({"c++"}),
    ".cmake": frozenset({"cmake"}),
    ".cpp": frozenset({"c++"}),
    ".cxx": frozenset({"c++"}),
    ".h": frozenset({"c", "c++"}),
    ".hh": frozenset({"c++"}),
    ".inc": frozenset({"c", "c++"}),
    ".md": frozenset({"markdown"}),
    ".opt": frozenset({"gcc-option"}),
    ".py": frozenset({"python"}),
    ".rst": frozenset({"markdown"}),
    ".sh": frozenset({"shell"}),
    ".texi": frozenset({"markdown"}),
    ".txt": frozenset({"text"}),
}
_TRIGGER_WEIGHTS = {
    "exact_api": 100,
    "paths": 60,
    "ir": 40,
    "change_kinds": 30,
    "keywords": 20,
    "taste_dimensions": 15,
    "languages": 10,
}
_SEMANTIC_INTENT_FIELDS = (
    "concern",
    "reviewer_intent",
    "desired_quality",
    "rationale",
    "applicability",
    "outcome",
)
_DIGEST_RE = re.compile(r"^[0-9a-f]{64}$")
_COMMIT_RE = re.compile(r"^[0-9a-f]{40,64}$")
_INPUT_DIGEST_FIELDS = frozenset(
    {"corpus_manifest", "intent_ledger", "experience_base", "config", "overlay"}
)
_PRIVATE_UMASK_LOCK = threading.Lock()


def _canonical_clone(value: Any) -> Any:
    return json.loads(
        json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
    )


def _positive_limit(value: object, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ReviewContextError(f"{label} must be a positive integer")
    return value


def _string_list(value: object, label: str) -> list[str]:
    if not isinstance(value, list) or any(
        not isinstance(item, str) or not item for item in value
    ):
        raise ReviewContextError(f"{label} must be an array of nonempty strings")
    return value


def _validate_signals(signals: object) -> dict[str, Any]:
    if not isinstance(signals, dict):
        raise ReviewContextError("diff signals must be an object")
    required = {
        "paths",
        "file_types",
        "added_identifiers",
        "removed_identifiers",
        "modified_identifiers",
        "exact_apis",
        "gcc_domains",
        "options",
        "test_paths",
        "change_kinds",
    }
    missing = sorted(required - set(signals))
    if missing:
        raise ReviewContextError(f"diff signals are missing fields: {missing!r}")
    for field in required:
        _string_list(signals[field], f"signals.{field}")
    for field in ("interface_candidates", "added_declarations"):
        if field in signals and not isinstance(signals[field], list):
            raise ReviewContextError(f"signals.{field} must be an array")
    if "literal_terms" in signals:
        _string_list(signals["literal_terms"], "signals.literal_terms")
    if "path_literal_terms" in signals:
        path_terms = signals["path_literal_terms"]
        if not isinstance(path_terms, dict) or any(
            not isinstance(path, str) or not path
            for path in path_terms
        ):
            raise ReviewContextError(
                "signals.path_literal_terms must be an object keyed by path"
            )
        for path, terms in path_terms.items():
            _string_list(terms, f"signals.path_literal_terms.{path}")
    return signals


def _languages_for_signals(signals: Mapping[str, Any]) -> set[str]:
    languages: set[str] = set()
    for suffix in signals["file_types"]:
        languages.update(_LANGUAGE_SUFFIXES.get(suffix.lower(), ()))
    for path in signals["paths"]:
        name = Path(path).name
        if path == "/COMMIT_MSG":
            languages.add("commit-message")
        elif name == "CMakeLists.txt":
            languages.add("cmake")
        elif name in {"Makefile", "Makefile.in", "GNUmakefile"}:
            languages.add("make")
    return languages


def _path_trigger_matches(path: str, trigger: str) -> bool:
    variants = {trigger}
    pending = [trigger]
    while pending and len(variants) < 64:
        current = pending.pop()
        start = 0
        while True:
            index = current.find("**/", start)
            if index < 0:
                break
            variant = current[:index] + current[index + 3 :]
            if variant not in variants:
                variants.add(variant)
                pending.append(variant)
            start = index + 3
    return any(fnmatch.fnmatchcase(path, variant) for variant in variants)


def _trigger_matches(
    card: Mapping[str, Any], signals: Mapping[str, Any]
) -> tuple[list[dict[str, str]], bool]:
    applicability = card["applicability"]
    paths = signals["paths"]
    path_matches: list[dict[str, str]] = []
    for trigger in applicability["paths"]:
        for signal in paths:
            if _path_trigger_matches(signal, trigger):
                path_matches.append(
                    {"field": "paths", "trigger": trigger, "signal": signal}
                )

    matches = list(path_matches)
    domains = {item.casefold(): item for item in signals["gcc_domains"]}
    for trigger in applicability["ir"]:
        signal = domains.get(trigger.casefold())
        if signal is not None:
            matches.append({"field": "ir", "trigger": trigger, "signal": signal})

    exact_apis = set(signals["exact_apis"])
    signal_terms = {
        *signals["added_identifiers"],
        *signals["removed_identifiers"],
        *signals["modified_identifiers"],
        *signals["options"],
        *signals["gcc_domains"],
        *signals.get("literal_terms", []),
    }
    path_literal_terms = signals.get("path_literal_terms", {})
    if path_literal_terms:
        signal_terms = {
            term
            for path, terms in path_literal_terms.items()
            if any(
                _path_trigger_matches(path, trigger)
                for trigger in applicability["paths"]
            )
            for term in terms
        }
        folded_signal_terms = {term.casefold() for term in signal_terms}
        exact_apis = {
            api
            for api in exact_apis
            if api.casefold() in folded_signal_terms
        }
    folded_terms = {item.casefold(): item for item in signal_terms}
    for trigger in applicability["keywords"]:
        if trigger in exact_apis:
            matches.append(
                {
                    "field": "exact_api",
                    "trigger": trigger,
                    "signal": trigger,
                }
            )
        elif trigger.casefold() in folded_terms:
            matches.append(
                {
                    "field": "keywords",
                    "trigger": trigger,
                    "signal": folded_terms[trigger.casefold()],
                }
            )

    kinds = {item.casefold(): item for item in signals["change_kinds"]}
    for trigger in applicability["change_kinds"]:
        signal = kinds.get(trigger.casefold())
        if signal is not None:
            matches.append(
                {
                    "field": "change_kinds",
                    "trigger": trigger,
                    "signal": signal,
                }
            )

    languages = _languages_for_signals(signals)
    for trigger in applicability["languages"]:
        if trigger.casefold() in languages:
            matches.append(
                {
                    "field": "languages",
                    "trigger": trigger,
                    "signal": trigger.casefold(),
                }
            )

    taste_signals = {
        item.casefold(): item for item in signals.get("taste_dimensions", [])
    }
    for trigger in card["taste_dimensions"]:
        signal = taste_signals.get(trigger.casefold())
        if signal is not None:
            matches.append(
                {
                    "field": "taste_dimensions",
                    "trigger": trigger,
                    "signal": signal,
                }
            )

    unique = {
        (item["field"], item["trigger"], item["signal"]): item for item in matches
    }
    ordered = [unique[key] for key in sorted(unique)]
    semantic_match = any(
        item["field"] in {"exact_api", "keywords"} for item in ordered
    )
    if path_literal_terms:
        scoped_terms = {
            term.casefold()
            for path, terms in path_literal_terms.items()
            if any(
                _path_trigger_matches(path, trigger)
                for trigger in applicability["paths"]
            )
            for term in terms
        }
        semantic_match = any(
            keyword.casefold() in scoped_terms
            for keyword in applicability["keywords"]
        )
    if (
        card["generality"] == "case_specific"
        and applicability["keywords"]
        and not semantic_match
    ):
        return [], False
    narrow = card["generality"] in {"subsystem", "case_specific"}
    scope_rejected = narrow and bool(ordered) and not path_matches
    return ordered, scope_rejected


def _selection_score(matches: Sequence[Mapping[str, str]], mandatory: bool) -> int:
    score = 10_000 if mandatory else 0
    score += sum(
        _TRIGGER_WEIGHTS[field] for field in {item["field"] for item in matches}
    )
    semantic_triggers = {
        item["trigger"]
        for item in matches
        if item["field"] in {"exact_api", "keywords"}
    }
    score += 10 * min(len(semantic_triggers), 4)
    return score


def select_experiences(
    experiences: Sequence[dict[str, Any]],
    signals: dict[str, Any],
    *,
    mandatory_ids: Iterable[str] = (),
    max_cards: int,
    max_per_category: int,
) -> dict[str, Any]:
    """Select applicable canonical cards with deterministic explanations."""
    max_cards = _positive_limit(max_cards, "max_cards")
    max_per_category = _positive_limit(
        max_per_category, "max_per_category"
    )
    signals = _validate_signals(signals)
    try:
        validate_experience_batch({"experiences": list(experiences)})
    except KnowledgeValidationError as exc:
        raise ReviewContextError(f"experience input is not canonical: {exc}") from exc
    cards = {card["id"]: card for card in experiences}
    mandatory_input = tuple(mandatory_ids)
    mandatory = tuple(sorted(set(mandatory_input)))
    if len(mandatory) != len(mandatory_input):
        raise ReviewContextError("mandatory experience IDs must be unique")
    missing_mandatory = sorted(set(mandatory) - set(cards))
    if missing_mandatory:
        raise ReviewContextError(
            f"mandatory experience IDs are missing: {missing_mandatory!r}"
        )
    inactive_mandatory = sorted(
        card_id
        for card_id in mandatory
        if cards[card_id]["status"] not in _ACTIVE_STATUSES
    )
    if inactive_mandatory:
        raise ReviewContextError(
            f"mandatory experiences are not active: {inactive_mandatory!r}"
        )
    non_cross_cutting = sorted(
        card_id
        for card_id in mandatory
        if cards[card_id]["generality"] != "cross_cutting"
    )
    if non_cross_cutting:
        raise ReviewContextError(
            "mandatory experiences must be cross_cutting: "
            f"{non_cross_cutting!r}"
        )
    if len(mandatory) > max_cards:
        raise ReviewContextError("mandatory experiences exceed max_cards")

    candidates: dict[str, dict[str, Any]] = {}
    scope_rejected: list[str] = []
    for card_id, card in sorted(cards.items()):
        if card["status"] not in _ACTIVE_STATUSES:
            continue
        matches, rejected = _trigger_matches(card, signals)
        is_mandatory = card_id in mandatory
        if rejected and not is_mandatory:
            scope_rejected.append(card_id)
            continue
        if not matches and not is_mandatory:
            continue
        routes = []
        if is_mandatory:
            routes.append("mandatory")
        if matches:
            routes.append("trigger")
        candidates[card_id] = {
            "id": card_id,
            "experience": _canonical_clone(card),
            "routes": routes,
            "matched_triggers": matches,
            "expanded_from": [],
            "score": _selection_score(matches, is_mandatory),
        }

    queue = list(sorted(candidates))
    while queue:
        owner_id = queue.pop(0)
        owner = cards[owner_id]
        for field, route in (("related_ids", "related"), ("conflicts", "conflict")):
            for adjacent_id in sorted(owner[field]):
                adjacent = cards.get(adjacent_id)
                if adjacent is None:
                    raise ReviewContextError(
                        f"experience {owner_id!r} references missing {adjacent_id!r}"
                    )
                if adjacent["status"] not in _ACTIVE_STATUSES:
                    continue
                existing = candidates.get(adjacent_id)
                if existing is None:
                    matches, _ = _trigger_matches(adjacent, signals)
                    existing = {
                        "id": adjacent_id,
                        "experience": _canonical_clone(adjacent),
                        "routes": [route],
                        "matched_triggers": matches,
                        "expanded_from": [owner_id],
                        "score": _selection_score(matches, False) + 5,
                    }
                    candidates[adjacent_id] = existing
                else:
                    if route not in existing["routes"]:
                        existing["routes"].append(route)
                    if owner_id not in existing["expanded_from"]:
                        existing["expanded_from"].append(owner_id)

    ordered_candidates = sorted(
        candidates.values(), key=lambda item: (-item["score"], item["id"])
    )
    selected: list[dict[str, Any]] = []
    category_counts: dict[str, int] = defaultdict(int)
    mandatory_candidates = [
        item for item in ordered_candidates if "mandatory" in item["routes"]
    ]
    for item in mandatory_candidates:
        selected.append(item)
        category_counts[item["experience"]["category"]] += 1
    if any(count > max_per_category for count in category_counts.values()):
        raise ReviewContextError("mandatory experiences exceed max_per_category")
    for item in ordered_candidates:
        if item in mandatory_candidates or len(selected) >= max_cards:
            continue
        category = item["experience"]["category"]
        if category_counts[category] >= max_per_category:
            continue
        selected.append(item)
        category_counts[category] += 1

    for item in selected:
        item["routes"].sort()
        item["expanded_from"].sort()
    selected.sort(key=lambda item: item["id"])
    return {
        "selected": selected,
        "candidate_count": len(candidates),
        "omitted_count": len(candidates) - len(selected),
        "scope_rejected_ids": sorted(scope_rejected),
        "limits": {
            "max_cards": max_cards,
            "max_per_category": max_per_category,
        },
    }


def _normalize_gerrit_base(value: str) -> str:
    if not isinstance(value, str) or not value:
        raise ReviewContextError("gerrit_base_url must be a nonempty HTTPS URL")
    parsed = urlsplit(value)
    if (
        parsed.scheme != "https"
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query
        or parsed.fragment
    ):
        raise ReviewContextError("gerrit_base_url must be a credential-free HTTPS URL")
    path = parsed.path.rstrip("/")
    return urlunsplit((parsed.scheme, parsed.netloc, path, "", ""))


def _safe_text(value: object, max_chars: int) -> tuple[str, bool]:
    if not isinstance(value, str):
        return "", False
    text = value.replace("\r\n", "\n").replace("\r", "\n").replace("\t", " ")
    text = "".join(
        character
        for character in text
        if character == "\n"
        or (
            ord(character) >= 32
            and ord(character) != 127
            and not unicodedata.category(character).startswith("C")
        )
    )
    text = "\n".join(line.rstrip() for line in text.splitlines()).strip()
    if len(text) <= max_chars:
        return text, False
    return text[: max_chars - 3].rstrip() + "...", True


def _source_search_text(
    source: Mapping[str, Any], intent: Mapping[str, Any] | None
) -> str:
    values = [str(source.get("file", "")), str(source.get("outcome", ""))]
    comments = source.get("comments", [])
    if isinstance(comments, list):
        values.extend(
            comment.get("message", "")
            for comment in comments
            if isinstance(comment, dict) and isinstance(comment.get("message"), str)
        )
    if intent is not None:
        values.extend(
            str(intent.get(field, "")) for field in _SEMANTIC_INTENT_FIELDS
        )
    return "\n".join(values)


def _score_source(
    source: Mapping[str, Any],
    intent: Mapping[str, Any] | None,
    signals: Mapping[str, Any],
) -> dict[str, int]:
    text = _source_search_text(source, intent)
    folded = text.casefold()
    exact_api = sum(
        100
        for api in signals["exact_apis"]
        if re.search(rf"(?<![A-Za-z0-9_]){re.escape(api)}(?![A-Za-z0-9_])", text)
    )
    source_file = source.get("file") if isinstance(source.get("file"), str) else ""
    path = 0
    for changed_path in signals["paths"]:
        if source_file == changed_path:
            path = max(path, 40)
        elif source_file and (
            Path(source_file).name == Path(changed_path).name
            or source_file.rsplit("/", 1)[0] == changed_path.rsplit("/", 1)[0]
        ):
            path = max(path, 20)
    domain = sum(
        15 for item in signals["gcc_domains"] if item.casefold() in folded
    )
    identifier = sum(
        3
        for item in {
            *signals["added_identifiers"],
            *signals["modified_identifiers"],
            *signals["options"],
        }
        if item and item.casefold() in folded
    )
    return {
        "exact_api": exact_api,
        "path": path,
        "domain": domain,
        "identifier": identifier,
    }


def _source_url(base: str, source: Mapping[str, Any]) -> str:
    project = quote(str(source["project"]), safe="/")
    change = int(source["change_number"])
    patch_set = int(source["patch_set"])
    return f"{base}/c/{project}/+/{change}/{patch_set}"


def _thread_record(
    source: Mapping[str, Any],
    *,
    base_url: str,
    routes: set[str],
    provenance_ids: set[str],
    categories: set[str],
    components: Mapping[str, int],
    max_excerpt_chars: int,
) -> dict[str, Any]:
    messages: list[dict[str, str]] = []
    truncated = False
    comments = source.get("comments")
    if not isinstance(comments, list):
        raise ReviewContextError(
            f"source {source.get('source_id')!r} comments must be an array"
        )
    for comment in comments:
        if not isinstance(comment, dict):
            raise ReviewContextError("historical comment must be an object")
        text, was_truncated = _safe_text(comment.get("message"), max_excerpt_chars)
        if not text:
            continue
        messages.append(
            {
                "role": "reply" if comment.get("in_reply_to") else "root",
                "text": text,
            }
        )
        truncated = truncated or was_truncated
    score_components = {key: int(components[key]) for key in sorted(components)}
    return {
        "source_id": source["source_id"],
        "project": source["project"],
        "change_number": int(source["change_number"]),
        "patch_set": int(source["patch_set"]),
        "file": source.get("file"),
        "line": source.get("line"),
        "outcome": source.get("outcome"),
        "routes": sorted(routes),
        "provenance_experience_ids": sorted(provenance_ids),
        "categories": sorted(categories) or ["uncategorized"],
        "score_components": score_components,
        "score": sum(score_components.values()) + (1000 if "provenance" in routes else 0),
        "messages": messages,
        "excerpt_truncated": truncated,
        "source_url": _source_url(base_url, source),
    }


def retrieve_historical_threads(
    *,
    selection: Mapping[str, Any],
    experiences: Sequence[Mapping[str, Any]],
    intents: Sequence[Mapping[str, Any]],
    sources: Sequence[Mapping[str, Any]],
    signals: dict[str, Any],
    target_project: str,
    target_change_number: int,
    gerrit_base_url: str,
    max_threads: int,
    max_per_card: int,
    max_per_category: int,
    max_excerpt_chars: int,
) -> dict[str, Any]:
    """Retrieve provenance plus free historical evidence with stable caps."""
    signals = _validate_signals(signals)
    max_threads = _positive_limit(max_threads, "max_threads")
    max_per_card = _positive_limit(max_per_card, "max_per_card")
    max_per_category = _positive_limit(
        max_per_category, "max_per_category"
    )
    if max_excerpt_chars < 16:
        raise ReviewContextError("max_excerpt_chars must be at least 16")
    if not isinstance(target_project, str) or not target_project:
        raise ReviewContextError("target_project must be nonempty")
    if isinstance(target_change_number, bool) or not isinstance(
        target_change_number, int
    ):
        raise ReviewContextError("target_change_number must be an integer")
    base_url = _normalize_gerrit_base(gerrit_base_url)
    try:
        validate_experience_batch({"experiences": list(experiences)})
        validate_intent_batch({"intents": list(intents)})
    except KnowledgeValidationError as exc:
        raise ReviewContextError(
            f"retrieval knowledge input is not canonical: {exc}"
        ) from exc
    canonical_experiences = {card["id"]: card for card in experiences}

    selected_items = selection.get("selected")
    if not isinstance(selected_items, list):
        raise ReviewContextError("selection.selected must be an array")
    selected_cards: dict[str, Mapping[str, Any]] = {}
    for item in selected_items:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str):
            raise ReviewContextError("selected experience entry is malformed")
        card = item.get("experience")
        if not isinstance(card, dict) or card.get("id") != item["id"]:
            raise ReviewContextError("selected experience payload does not match its ID")
        if canonical_experiences.get(item["id"]) != card:
            raise ReviewContextError(
                "selected experience is not the canonical knowledge record"
            )
        selected_cards[item["id"]] = card

    intent_by_id = {
        intent["intent_id"]: intent
        for intent in intents
        if isinstance(intent, dict) and isinstance(intent.get("intent_id"), str)
    }
    categories_by_intent: dict[str, set[str]] = defaultdict(set)
    for card in experiences:
        if not isinstance(card, dict) or not isinstance(card.get("id"), str):
            raise ReviewContextError("experience retrieval input is malformed")
        category = card.get("category")
        for intent_id in card.get("source_intents", []):
            if isinstance(intent_id, str):
                if isinstance(category, str):
                    categories_by_intent[intent_id].add(category)

    provenance: dict[str, set[str]] = defaultdict(set)
    for card_id, card in selected_cards.items():
        for intent_id in card["source_intents"]:
            provenance[intent_id].add(card_id)

    seen_sources: set[str] = set()
    candidates: list[dict[str, Any]] = []
    excluded_target = 0
    for source in sources:
        if not isinstance(source, dict) or not isinstance(source.get("source_id"), str):
            raise ReviewContextError("historical source is malformed")
        source_id = source["source_id"]
        if source_id in seen_sources:
            raise ReviewContextError(f"historical source is duplicated: {source_id!r}")
        seen_sources.add(source_id)
        if (
            source.get("project") == target_project
            and source.get("change_number") == target_change_number
        ):
            excluded_target += 1
            continue
        components = _score_source(
            source, intent_by_id.get(source_id), signals
        )
        free_score = sum(components.values())
        provenance_ids = provenance.get(source_id, set())
        routes: set[str] = set()
        if free_score > 0:
            routes.add("free")
        if provenance_ids:
            routes.add("provenance")
        if not routes:
            continue
        categories = set(categories_by_intent.get(source_id, set()))
        candidates.append(
            _thread_record(
                source,
                base_url=base_url,
                routes=routes,
                provenance_ids=provenance_ids,
                categories=categories,
                components=components,
                max_excerpt_chars=max_excerpt_chars,
            )
        )

    provenance_rankings: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for thread in candidates:
        for card_id in thread["provenance_experience_ids"]:
            provenance_rankings[card_id].append(thread)
    allowed_provenance: dict[str, set[str]] = defaultdict(set)
    for card_id, ranked in provenance_rankings.items():
        ranked.sort(
            key=lambda item: (
                -sum(item["score_components"].values()),
                item["source_id"],
            )
        )
        for thread in ranked[:max_per_card]:
            allowed_provenance[thread["source_id"]].add(card_id)

    eligible_candidates: list[dict[str, Any]] = []
    for thread in candidates:
        retained = sorted(allowed_provenance.get(thread["source_id"], set()))
        thread["provenance_experience_ids"] = retained
        if retained:
            if "provenance" not in thread["routes"]:
                thread["routes"].append("provenance")
        else:
            thread["routes"] = [
                route for route in thread["routes"] if route != "provenance"
            ]
        thread["routes"].sort()
        thread["score"] = sum(thread["score_components"].values()) + (
            1000 if retained else 0
        )
        if thread["routes"]:
            eligible_candidates.append(thread)

    eligible_candidates.sort(
        key=lambda item: (-item["score"], item["source_id"])
    )
    selected_threads: list[dict[str, Any]] = []
    category_counts: dict[str, int] = defaultdict(int)
    for thread in eligible_candidates:
        if len(selected_threads) >= max_threads:
            break
        eligible_categories = [
            category
            for category in thread["categories"]
            if category_counts[category] < max_per_category
        ]
        if not eligible_categories:
            continue
        primary_category = min(
            eligible_categories,
            key=lambda category: (category_counts[category], category),
        )
        selected_threads.append(thread)
        category_counts[primary_category] += 1

    return {
        "threads": selected_threads,
        "excluded_target_count": excluded_target,
        "truncation": {
            "candidate_count": len(candidates),
            "selected_count": len(selected_threads),
            "omitted_count": len(candidates) - len(selected_threads),
            "query": {
                "paths": sorted(signals["paths"]),
                "exact_apis": sorted(signals["exact_apis"]),
                "gcc_domains": sorted(signals["gcc_domains"]),
                "selected_experience_ids": sorted(selected_cards),
            },
            "limits": {
                "max_threads": max_threads,
                "max_per_card": max_per_card,
                "max_per_category": max_per_category,
                "max_excerpt_chars": max_excerpt_chars,
            },
        },
    }


def render_historical_threads_markdown(retrieval: Mapping[str, Any]) -> str:
    """Render historical data as visibly quoted, non-authoritative evidence."""
    threads = retrieval.get("threads")
    if not isinstance(threads, list):
        raise ReviewContextError("retrieval.threads must be an array")
    lines = ["## Historical Review Evidence", ""]
    if not threads:
        lines.extend(["No relevant historical threads were selected.", ""])
        return "\n".join(lines)
    for thread in threads:
        lines.extend(
            [
                f"### {thread['source_id']}",
                "",
                f"- Source: {thread['source_url']}",
                f"- Outcome: {thread.get('outcome') or 'not recorded'}",
                f"- Routes: {', '.join(thread['routes'])}",
                "",
            ]
        )
        for message in thread["messages"]:
            for raw_line in message["text"].splitlines() or [""]:
                escaped = html.escape(raw_line, quote=False)
                lines.append(f"> [historical] {escaped}")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def _required_digest(value: object, label: str) -> str:
    if not isinstance(value, str) or _DIGEST_RE.fullmatch(value) is None:
        raise ReviewContextError(f"{label} must be a lowercase SHA-256 digest")
    return value


def compose_review_context(
    *,
    review_state: Mapping[str, Any],
    selection: Mapping[str, Any],
    retrieval: Mapping[str, Any],
    input_digests: Mapping[str, str],
    taste_profile: Mapping[str, Any],
) -> dict[str, Any]:
    """Compose the immutable selected-context payload and derive its ID."""
    if not isinstance(review_state, dict):
        raise ReviewContextError("review_state must be an object")
    if not isinstance(selection, dict) or not isinstance(retrieval, dict):
        raise ReviewContextError("selection and retrieval must be objects")
    if not isinstance(taste_profile, dict):
        raise ReviewContextError("taste_profile must be an object")
    if set(input_digests) != _INPUT_DIGEST_FIELDS:
        raise ReviewContextError(
            "input_digests must contain exactly "
            f"{sorted(_INPUT_DIGEST_FIELDS)!r}"
        )
    for field in ("review_base", "head"):
        value = review_state.get(field)
        if not isinstance(value, str) or _COMMIT_RE.fullmatch(value) is None:
            raise ReviewContextError(f"review_state.{field} must be a commit ID")
    for field in ("task_diff_digest", "state_digest"):
        _required_digest(review_state.get(field), f"review_state.{field}")
    changes = review_state.get("changes")
    signals = review_state.get("signals")
    if not isinstance(changes, list):
        raise ReviewContextError("review_state.changes must be an array")
    _validate_signals(signals)
    selected = selection.get("selected")
    if not isinstance(selected, list):
        raise ReviewContextError("selection.selected must be an array")
    required_ids: list[str] = []
    for item in selected:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str):
            raise ReviewContextError("selection contains a malformed experience")
        required_ids.append(item["id"])
    if len(required_ids) != len(set(required_ids)):
        raise ReviewContextError("selection repeats an experience ID")

    digest_payload = {
        f"{field}_digest": _required_digest(input_digests[field], field)
        for field in sorted(_INPUT_DIGEST_FIELDS)
    }
    payload = {
        "schema_version": 1,
        "inputs": {
            "review_base": review_state["review_base"],
            "head": review_state["head"],
            "task_diff_digest": review_state["task_diff_digest"],
            "external_state_digest": review_state["state_digest"],
            **digest_payload,
        },
        "diff": {
            "changes": _canonical_clone(changes),
            "signals": _canonical_clone(signals),
        },
        "experience_selection": _canonical_clone(selection),
        "historical_retrieval": _canonical_clone(retrieval),
        "taste_profile": _canonical_clone(taste_profile),
        "acknowledgement": {
            "required_experience_ids": sorted(required_ids),
        },
    }
    context_id = hashlib.sha256(
        json.dumps(
            payload,
            ensure_ascii=True,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
    ).hexdigest()
    return {"context_id": context_id, **payload}


def build_review_context(
    *,
    review_state: Mapping[str, Any],
    experiences: Sequence[dict[str, Any]],
    intents: Sequence[Mapping[str, Any]],
    sources: Sequence[Mapping[str, Any]],
    target_project: str,
    target_change_number: int,
    input_digests: Mapping[str, str],
    config: Mapping[str, Any],
    taste_profile: Mapping[str, Any],
) -> dict[str, Any]:
    """Run canonical selection, retrieval, and context composition."""
    if not isinstance(config, dict) or set(config) != {
        "gerrit_base_url",
        "mandatory_experience_ids",
        "limits",
    }:
        raise ReviewContextError(
            "context config must contain gerrit_base_url, "
            "mandatory_experience_ids, and limits"
        )
    mandatory = config["mandatory_experience_ids"]
    if not isinstance(mandatory, list) or any(
        not isinstance(item, str) or not item for item in mandatory
    ):
        raise ReviewContextError(
            "mandatory_experience_ids must be an array of nonempty strings"
        )
    limits = config["limits"]
    required_limits = {
        "max_experiences",
        "max_experiences_per_category",
        "max_threads",
        "max_threads_per_experience",
        "max_threads_per_category",
        "max_excerpt_chars",
    }
    if not isinstance(limits, dict) or set(limits) != required_limits:
        raise ReviewContextError(
            f"context limits must contain exactly {sorted(required_limits)!r}"
        )
    selection = select_experiences(
        experiences,
        review_state.get("signals"),
        mandatory_ids=mandatory,
        max_cards=limits["max_experiences"],
        max_per_category=limits["max_experiences_per_category"],
    )
    retrieval = retrieve_historical_threads(
        selection=selection,
        experiences=experiences,
        intents=intents,
        sources=sources,
        signals=review_state.get("signals"),
        target_project=target_project,
        target_change_number=target_change_number,
        gerrit_base_url=config["gerrit_base_url"],
        max_threads=limits["max_threads"],
        max_per_card=limits["max_threads_per_experience"],
        max_per_category=limits["max_threads_per_category"],
        max_excerpt_chars=limits["max_excerpt_chars"],
    )
    return compose_review_context(
        review_state=review_state,
        selection=selection,
        retrieval=retrieval,
        input_digests=input_digests,
        taste_profile=taste_profile,
    )


def _verify_context_id(context: Mapping[str, Any]) -> None:
    context_id = context.get("context_id")
    if not isinstance(context_id, str) or _DIGEST_RE.fullmatch(context_id) is None:
        raise ReviewContextError("context_id must be a lowercase SHA-256 digest")
    payload = {key: value for key, value in context.items() if key != "context_id"}
    expected = hashlib.sha256(
        json.dumps(
            payload,
            ensure_ascii=True,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
    ).hexdigest()
    if context_id != expected:
        raise ReviewContextError("context_id does not match the canonical payload")


def render_review_context_markdown(context: Mapping[str, Any]) -> str:
    """Render the canonical context without treating historical text as rules."""
    _verify_context_id(context)
    inputs = context["inputs"]
    selection = context["experience_selection"]
    lines = [
        "# GCC Review Context",
        "",
        f"Context ID: `{context['context_id']}`",
        f"Review base: `{inputs['review_base']}`",
        f"HEAD: `{inputs['head']}`",
        f"Task diff SHA-256: `{inputs['task_diff_digest']}`",
        "",
        "## Applicable Experience",
        "",
    ]
    selected = selection["selected"]
    if not selected:
        lines.extend(["No experience card matched this diff.", ""])
    for item in selected:
        card = item["experience"]
        lines.extend(
            [
                f"### {card['id']}: {card['title']}",
                "",
                card["statement"],
                "",
                f"Reviewer intent: {card['reviewer_intent']}",
                f"Desired quality: {card['desired_quality']}",
                "Matched triggers:",
            ]
        )
        if item["matched_triggers"]:
            for trigger in item["matched_triggers"]:
                lines.append(
                    f"- {trigger['field']}: `{trigger['trigger']}` matched "
                    f"`{trigger['signal']}`"
                )
        else:
            lines.append("- Selected by mandatory or adjacency policy.")
        lines.extend(["Checks:", *[f"- {check}" for check in card["checks"]], ""])
    taste_cards: dict[str, list[str]] = defaultdict(list)
    for item in selected:
        card = item["experience"]
        for dimension in card.get("taste_dimensions", []):
            taste_cards[dimension].append(card["id"])
    lines.extend(["## Project Taste", ""])
    if taste_cards:
        for dimension, card_ids in sorted(taste_cards.items()):
            lines.append(f"- {dimension}: {', '.join(sorted(card_ids))}")
    else:
        lines.append("No project-taste dimension was activated by this diff.")
    lines.append("")
    lines.append(
        render_historical_threads_markdown(context["historical_retrieval"]).rstrip()
    )
    lines.extend(
        [
            "",
            "## Required Acknowledgement",
            "",
            "The final review must acknowledge this context ID and every selected "
            "experience ID using the gate-required footer format.",
            "",
        ]
    )
    return "\n".join(lines)


def _reject_symlink_components(path: Path) -> None:
    absolute = Path(os.path.abspath(path))
    current = Path(absolute.anchor)
    for part in absolute.parts[1:]:
        current /= part
        try:
            metadata = current.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(metadata.st_mode):
            raise ReviewContextError(f"output path contains a symlink: {current}")


def _prepare_output_directory(path: Path) -> Path:
    output = Path(os.path.abspath(path))
    _reject_symlink_components(output)
    output.mkdir(mode=0o700, parents=True, exist_ok=True)
    _reject_symlink_components(output)
    metadata = output.lstat()
    if not stat.S_ISDIR(metadata.st_mode):
        raise ReviewContextError("review context output is not a directory")
    os.chmod(output, 0o700)
    allowed = {"context.json", "context.md"}
    unexpected = sorted(item.name for item in output.iterdir() if item.name not in allowed)
    if unexpected:
        raise ReviewContextError(
            f"review context output contains unexpected paths: {unexpected!r}"
        )
    for name in sorted(allowed):
        target = output / name
        try:
            target_metadata = target.lstat()
        except FileNotFoundError:
            continue
        if not stat.S_ISREG(target_metadata.st_mode):
            raise ReviewContextError(f"review context target is unsafe: {name!r}")
    return output


def _atomic_private_write(path: Path, content: bytes) -> None:
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=path.parent
    )
    temporary = Path(temporary_name)
    try:
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "wb", closefd=True) as stream:
            descriptor = -1
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        os.chmod(path, 0o600)
    finally:
        if descriptor >= 0:
            os.close(descriptor)
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass


def _sealed_context_digest(output: Path) -> str:
    entries = []
    for name in ("context.json", "context.md"):
        path = output / name
        metadata = path.lstat()
        if not stat.S_ISREG(metadata.st_mode):
            raise ReviewContextError(f"sealed context target is unsafe: {name!r}")
        content = path.read_bytes()
        entries.append(
            {
                "path": name,
                "mode": f"{stat.S_IMODE(metadata.st_mode):04o}",
                "size": len(content),
                "sha256": hashlib.sha256(content).hexdigest(),
            }
        )
    return hashlib.sha256(
        json.dumps(
            entries,
            ensure_ascii=True,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
    ).hexdigest()


def write_review_context(
    output_directory: Path, context: Mapping[str, Any]
) -> dict[str, str]:
    """Atomically write the two private sealed context files."""
    with _PRIVATE_UMASK_LOCK:
        previous_umask = os.umask(0o077)
        try:
            output = _prepare_output_directory(output_directory)
            _verify_context_id(context)
            json_bytes = (
                json.dumps(
                    context,
                    ensure_ascii=True,
                    sort_keys=True,
                    indent=2,
                )
                + "\n"
            ).encode("utf-8")
            markdown_bytes = render_review_context_markdown(context).encode("utf-8")
            _atomic_private_write(output / "context.json", json_bytes)
            _atomic_private_write(output / "context.md", markdown_bytes)
            directory_descriptor = os.open(
                output, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
            )
            try:
                os.fsync(directory_descriptor)
            finally:
                os.close(directory_descriptor)
            return {
                "context_id": context["context_id"],
                "sealed_digest": _sealed_context_digest(output),
            }
        finally:
            os.umask(previous_umask)


__all__ = [
    "ReviewContextError",
    "build_review_context",
    "compose_review_context",
    "render_historical_threads_markdown",
    "render_review_context_markdown",
    "retrieve_historical_threads",
    "select_experiences",
    "write_review_context",
]
