#!/usr/bin/env python3
"""Shard frozen experience curation and merge only fully validated results."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from copy import deepcopy
from pathlib import Path
from typing import Any, Sequence

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.build_review_knowledge import (
    ReviewSourceError,
    _digest_file,
    _digest_value,
    _is_runtime_curation_path,
    _manifest_digest,
    read_jsonl,
    validate_experience_output_for_batch,
    write_json,
    write_jsonl,
)
from scripts.run_review_experience_agents import (
    ExperienceRunnerError,
    _load_runtime_manifest,
    _selected_cards_for_candidates,
    _verify_entry,
)


class ShardError(RuntimeError):
    """A shard plan or result violates the frozen source runtime."""


def _load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ShardError(f"cannot read JSON {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ShardError(f"JSON object required in {path}")
    return value


def partition_entries(
    entries: Sequence[dict[str, Any]],
    *,
    shard_count: int,
    weights: dict[str, int],
) -> list[list[dict[str, Any]]]:
    """Greedily balance immutable entries by weight with deterministic ties."""
    if isinstance(shard_count, bool) or not isinstance(shard_count, int) or shard_count < 1:
        raise ShardError("shard_count must be a positive integer")
    by_id: dict[str, dict[str, Any]] = {}
    for entry in entries:
        batch_id = entry.get("batch_id") if isinstance(entry, dict) else None
        if not isinstance(batch_id, str) or not batch_id or batch_id in by_id:
            raise ShardError("batch inventory has an invalid or repeated ID")
        weight = weights.get(batch_id)
        if isinstance(weight, bool) or not isinstance(weight, int) or weight < 0:
            raise ShardError(f"batch {batch_id!r} has an invalid weight")
        by_id[batch_id] = entry
    shards: list[list[dict[str, Any]]] = [[] for _ in range(shard_count)]
    loads = [0] * shard_count
    for batch_id in sorted(by_id, key=lambda item: (-weights[item], item)):
        index = min(range(shard_count), key=lambda item: (loads[item], item))
        shards[index].append(deepcopy(by_id[batch_id]))
        loads[index] += weights[batch_id]
    for shard in shards:
        shard.sort(key=lambda entry: entry["batch_id"])
    return shards


def _validate_curation_manifest(path: Path) -> dict[str, Any]:
    manifest = _load_json(path)
    if manifest.get("manifest_digest") != _manifest_digest(manifest):
        raise ShardError(f"curation manifest digest mismatch: {path}")
    batches = manifest.get("batches")
    if not isinstance(batches, list):
        raise ShardError(f"curation manifest has no batch states: {path}")
    return manifest


def validate_matching_curation_contract(
    base: dict[str, Any], shard: dict[str, Any], *, shard_id: str
) -> None:
    mutable = {"batches", "manifest_digest", "runtime_manifest_digest"}
    base_contract = {key: value for key, value in base.items() if key not in mutable}
    shard_contract = {key: value for key, value in shard.items() if key not in mutable}
    if base_contract != shard_contract:
        raise ShardError(
            f"frozen curation contract differs for shard {shard_id!r}"
        )


def _runtime_subset(runtime: dict[str, Any], entries: list[dict[str, Any]]) -> dict[str, Any]:
    result = deepcopy(runtime)
    result["candidate_count"] = sum(len(entry["candidate_ids"]) for entry in entries)
    result["batch_count"] = len(entries)
    result["batches"] = entries
    result["batch_set_digest"] = _digest_value(entries)
    result["manifest_digest"] = _manifest_digest(result)
    return result


def _validated_cards_for_entry(
    batches_dir: Path,
    entry: dict[str, Any],
    ledger_path: Path,
    *,
    candidate_set_digest: str,
) -> list[dict[str, Any]]:
    _, _, batch, evidence = _verify_entry(
        batches_dir, entry, candidate_set_digest=candidate_set_digest
    )
    cards = _selected_cards_for_candidates(ledger_path, entry["candidate_ids"])
    try:
        validate_experience_output_for_batch(
            batch, {"experiences": cards}, verification_evidence=evidence
        )
    except ReviewSourceError as exc:
        raise ShardError(
            f"ledger validation failed for {entry['batch_id']!r}: {exc}"
        ) from exc
    return cards


def create_shards(
    *,
    batches_dir: Path,
    curation_manifest_path: Path,
    draft_ledger_path: Path,
    output_root: Path,
    shard_count: int,
) -> dict[str, Any]:
    """Freeze accepted base work and split every remaining batch exactly once."""
    if not _is_runtime_curation_path(output_root):
        raise ShardError(
            "shard copies must stay under the private runtime tree "
            ".humanize/gerrit-review-curation"
        )
    batches_dir = batches_dir.resolve()
    runtime = _load_runtime_manifest(batches_dir / "manifest.json")
    curation = _validate_curation_manifest(curation_manifest_path)
    if curation.get("runtime_manifest_digest") != runtime["manifest_digest"]:
        raise ShardError("curation manifest does not belong to the source runtime")
    states = {state["batch_id"]: state for state in curation["batches"]}
    if set(states) != {entry["batch_id"] for entry in runtime["batches"]}:
        raise ShardError("curation state coverage differs from source runtime")
    accepted_ids = sorted(
        batch_id for batch_id, state in states.items() if state.get("status") == "accepted"
    )
    if accepted_ids and not draft_ledger_path.is_file():
        raise ShardError("accepted source batches have no draft ledger")
    entries_by_id = {entry["batch_id"]: entry for entry in runtime["batches"]}
    for batch_id in accepted_ids:
        _validated_cards_for_entry(
            batches_dir,
            entries_by_id[batch_id],
            draft_ledger_path,
            candidate_set_digest=runtime["candidate_set_digest"],
        )
    remaining = [
        entry for entry in runtime["batches"] if entry["batch_id"] not in accepted_ids
    ]
    if not remaining:
        raise ShardError("source curation has no remaining batches to shard")
    verified_paths: dict[str, tuple[Path, Path]] = {}
    for entry in remaining:
        try:
            batch_path, evidence_path, _, _ = _verify_entry(
                batches_dir,
                entry,
                candidate_set_digest=runtime["candidate_set_digest"],
            )
        except ExperienceRunnerError as exc:
            raise ShardError(
                f"invalid shard source entry {entry.get('batch_id')!r}: {exc}"
            ) from exc
        verified_paths[entry["batch_id"]] = (batch_path, evidence_path)
    if output_root.exists() and any(output_root.iterdir()):
        raise ShardError(f"shard output directory is not empty: {output_root}")
    output_root.mkdir(parents=True, exist_ok=True)
    weights = {
        entry["batch_id"]: sum(
            path.stat().st_size for path in verified_paths[entry["batch_id"]]
        )
        for entry in remaining
    }
    shards = partition_entries(remaining, shard_count=shard_count, weights=weights)
    shard_records: list[dict[str, Any]] = []
    for ordinal, entries in enumerate(shards, 1):
        if not entries:
            continue
        shard_id = f"shard-{ordinal:02d}"
        shard_dir = output_root / shard_id
        shard_dir.mkdir(parents=True)
        for entry in entries:
            try:
                source_paths = _verify_entry(
                    batches_dir,
                    entry,
                    candidate_set_digest=runtime["candidate_set_digest"],
                )[:2]
            except ExperienceRunnerError as exc:
                raise ShardError(
                    f"invalid shard source entry {entry.get('batch_id')!r}: {exc}"
                ) from exc
            for field, source_path in zip(("path", "evidence_path"), source_paths):
                destination = shard_dir / entry[field]
                shutil.copyfile(source_path, destination)
                expected_digest = entry[
                    "digest" if field == "path" else "evidence_digest"
                ]
                if destination.is_symlink() or _digest_file(destination) != expected_digest:
                    raise ShardError(
                        f"copied shard source differs for {entry['batch_id']!r}"
                    )
        shard_runtime = _runtime_subset(runtime, entries)
        write_json(shard_dir / "manifest.json", shard_runtime)
        shard_records.append(
            {
                "shard_id": shard_id,
                "path": shard_id,
                "runtime_manifest_digest": shard_runtime["manifest_digest"],
                "batch_count": len(entries),
                "candidate_count": shard_runtime["candidate_count"],
                "input_bytes": sum(weights[entry["batch_id"]] for entry in entries),
                "batch_ids": [entry["batch_id"] for entry in entries],
            }
        )
    plan: dict[str, Any] = {
        "schema_version": 1,
        "kind": "experience_curation_shards",
        "source_batches_dir": str(batches_dir),
        "source_runtime_manifest_digest": runtime["manifest_digest"],
        "source_curation_manifest": str(curation_manifest_path.resolve()),
        "source_curation_manifest_digest": curation["manifest_digest"],
        "source_draft_ledger": str(draft_ledger_path.resolve()),
        "source_draft_ledger_digest": (
            _digest_file(draft_ledger_path) if draft_ledger_path.is_file() else None
        ),
        "model": curation.get("model"),
        "effort": curation.get("effort"),
        "accepted_batch_ids": accepted_ids,
        "remaining_batch_count": len(remaining),
        "shard_count": len(shard_records),
        "shards": shard_records,
    }
    plan["manifest_digest"] = _manifest_digest(plan)
    write_json(output_root / "shard-plan.json", plan)
    return plan


def merge_shards(*, plan_path: Path, output_ledger: Path, output_manifest: Path) -> dict[str, Any]:
    """Validate every original or shard batch before producing one full ledger."""
    plan = _load_json(plan_path)
    if plan.get("manifest_digest") != _manifest_digest(plan):
        raise ShardError("shard plan digest mismatch")
    root = plan_path.resolve().parent
    source_dir = Path(plan["source_batches_dir"])
    runtime = _load_runtime_manifest(source_dir / "manifest.json")
    if runtime["manifest_digest"] != plan["source_runtime_manifest_digest"]:
        raise ShardError("source runtime changed after sharding")
    source_curation_path = Path(plan["source_curation_manifest"])
    source_curation = _validate_curation_manifest(source_curation_path)
    if source_curation["manifest_digest"] != plan["source_curation_manifest_digest"]:
        raise ShardError("source curation manifest changed after sharding")
    source_ledger = Path(plan["source_draft_ledger"])
    if (
        plan["source_draft_ledger_digest"] is not None
        and _digest_file(source_ledger) != plan["source_draft_ledger_digest"]
    ):
        raise ShardError("source accepted ledger changed after sharding")
    entries_by_id = {entry["batch_id"]: entry for entry in runtime["batches"]}
    cards_by_id: dict[str, dict[str, Any]] = {}
    covered_batches: set[str] = set()

    def add_cards(cards: Sequence[dict[str, Any]]) -> None:
        for card in cards:
            prior = cards_by_id.get(card["id"])
            if prior is not None and prior != card:
                raise ShardError(f"draft card {card['id']!r} differs across ledgers")
            cards_by_id[card["id"]] = card

    for batch_id in plan["accepted_batch_ids"]:
        add_cards(
            _validated_cards_for_entry(
                source_dir,
                entries_by_id[batch_id],
                source_ledger,
                candidate_set_digest=runtime["candidate_set_digest"],
            )
        )
        covered_batches.add(batch_id)

    shard_manifests: list[dict[str, str]] = []
    for shard in plan["shards"]:
        shard_dir = root / shard["path"]
        shard_runtime = _load_runtime_manifest(shard_dir / "manifest.json")
        if shard_runtime["manifest_digest"] != shard["runtime_manifest_digest"]:
            raise ShardError(f"runtime changed for {shard['shard_id']!r}")
        curation_path = shard_dir / "curation-manifest.json"
        ledger_path = shard_dir / "draft-ledger.jsonl"
        curation = _validate_curation_manifest(curation_path)
        validate_matching_curation_contract(
            source_curation, curation, shard_id=shard["shard_id"]
        )
        if curation.get("runtime_manifest_digest") != shard_runtime["manifest_digest"]:
            raise ShardError(f"curation runtime mismatch for {shard['shard_id']!r}")
        states = {state["batch_id"]: state for state in curation["batches"]}
        for entry in shard_runtime["batches"]:
            state = states.get(entry["batch_id"])
            if state is None or state.get("status") != "accepted":
                raise ShardError(
                    f"shard batch {entry['batch_id']!r} is not accepted"
                )
            add_cards(
                _validated_cards_for_entry(
                    shard_dir,
                    entry,
                    ledger_path,
                    candidate_set_digest=runtime["candidate_set_digest"],
                )
            )
            if entry["batch_id"] in covered_batches:
                raise ShardError(f"batch {entry['batch_id']!r} is covered twice")
            covered_batches.add(entry["batch_id"])
        shard_manifests.append(
            {
                "shard_id": shard["shard_id"],
                "runtime_manifest_digest": shard_runtime["manifest_digest"],
                "curation_manifest_digest": curation["manifest_digest"],
                "ledger_digest": _digest_file(ledger_path),
            }
        )
    if covered_batches != set(entries_by_id):
        missing = sorted(set(entries_by_id) - covered_batches)
        raise ShardError(f"merged shard coverage is incomplete: {missing!r}")
    ordered_cards = [cards_by_id[card_id] for card_id in sorted(cards_by_id)]
    write_jsonl(output_ledger, ordered_cards)
    manifest: dict[str, Any] = {
        "schema_version": 1,
        "kind": "consolidated_experience_curation",
        "source_runtime_manifest_digest": runtime["manifest_digest"],
        "source_curation_manifest_digest": source_curation["manifest_digest"],
        "shard_plan_digest": plan["manifest_digest"],
        "model": plan["model"],
        "effort": plan["effort"],
        "batch_count": len(covered_batches),
        "candidate_count": runtime["candidate_count"],
        "card_count": len(ordered_cards),
        "ledger_digest": _digest_file(output_ledger),
        "shards": shard_manifests,
    }
    manifest["manifest_digest"] = _manifest_digest(manifest)
    write_json(output_manifest, manifest)
    return manifest


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Shard frozen experience curation")
    subparsers = parser.add_subparsers(dest="command", required=True)
    split = subparsers.add_parser("split")
    split.add_argument("--batches-dir", type=Path, required=True)
    split.add_argument("--curation-manifest", type=Path, required=True)
    split.add_argument("--draft-ledger", type=Path, required=True)
    split.add_argument("--output-root", type=Path, required=True)
    split.add_argument("--shards", type=int, required=True)
    merge = subparsers.add_parser("merge")
    merge.add_argument("--plan", type=Path, required=True)
    merge.add_argument("--output-ledger", type=Path, required=True)
    merge.add_argument("--output-manifest", type=Path, required=True)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "split":
            result = create_shards(
                batches_dir=args.batches_dir,
                curation_manifest_path=args.curation_manifest,
                draft_ledger_path=args.draft_ledger,
                output_root=args.output_root,
                shard_count=args.shards,
            )
        else:
            result = merge_shards(
                plan_path=args.plan,
                output_ledger=args.output_ledger,
                output_manifest=args.output_manifest,
            )
    except (OSError, ShardError, ExperienceRunnerError, ReviewSourceError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
