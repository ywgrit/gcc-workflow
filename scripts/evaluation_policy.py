#!/usr/bin/env python3
"""Load the precommitted real-task review evaluation policies."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping


class EvaluationPolicyError(ValueError):
    """Raised when an evaluation policy differs from the frozen contract."""


_BLIND_POLICY: dict[str, Any] = {
    "schema_version": 1,
    "kind": "blind-evaluation",
    "model": {
        "name": "gpt-5.6-sol",
        "reasoning_effort": "max",
        "timeout_seconds": 1800,
    },
    "randomization": {
        "seed_sha256": (
            "9f895a002b6c075e4d538bd51ff61e05e"
            "a55beff59c2a1ebf10c93b3b7dcbf8b"
        ),
        "arm_order": "deterministic-per-task",
        "adjudication_output_order": "deterministic-per-session",
    },
    "adjudication": {
        "independent_sessions": 2,
        "tie_break_sessions": 1,
        "blind_to_arm_identity": True,
        "paired_bootstrap_confidence": 0.95,
    },
    "hygon": {
        "initial_tasks": 12,
        "max_tasks": 30,
        "expansion_step_tasks": 4,
        "minimum_behavioral_roots": 40,
        "minimum_roots_per_represented_high_impact_category": 5,
        "recall_delta_min_points": 10,
        "recall_paired_ci_must_exclude_zero": True,
        "supported_precision_delta_floor_points": -2,
        "unsupported_findings_per_task_delta_ceiling": 0,
        "high_impact_category_recall_delta_floor_points": -5,
    },
    "external_generalization": {
        "initial_tasks": 8,
        "max_tasks": 16,
        "expansion_step_tasks": 4,
        "minimum_independently_known_issues": 12,
        "minimum_behavioral_categories": 4,
        "recall_delta_floor_points": 0,
        "supported_precision_delta_floor_points": 0,
        "unsupported_findings_per_task_delta_ceiling": 0,
        "task_supported_finding_gain_fraction_min": 0.25,
        "task_supported_finding_loss_fraction_max": 0.10,
    },
    "decision": {
        "all_thresholds_required": True,
        "insufficient_evidence_at_expansion_limit": "inconclusive",
        "failure_result": "fail",
    },
}

_FULL_PRODUCTION_POLICY: dict[str, Any] = {
    "schema_version": 1,
    "kind": "full-production-confirmation",
    "model": {
        "name": "gpt-5.6-sol",
        "reasoning_effort": "max",
        "timeout_seconds": 1800,
    },
    "randomization": {
        "seed_sha256": (
            "1c7b7c1c608f0e2bbef03f0e61e63950"
            "b0c7d10e7e20a59f09a8bc641e1bf707"
        ),
        "arm_order": "deterministic-per-task",
        "adjudication_output_order": "deterministic-per-session",
    },
    "adjudication": {
        "independent_sessions": 2,
        "tie_break_sessions": 1,
        "blind_to_arm_identity": True,
        "paired_bootstrap_confidence": 0.95,
    },
    "external_confirmation": {
        "initial_tasks": 8,
        "max_tasks": 16,
        "expansion_step_tasks": 4,
        "minimum_independently_known_issues": 12,
        "minimum_behavioral_categories": 4,
        "recall_paired_ci_lower_bound_points": -5,
        "supported_precision_paired_ci_lower_bound_points": -2,
        "unsupported_findings_per_task_delta_ceiling": 0,
        "task_supported_finding_gain_fraction_min": 0.25,
        "task_supported_finding_loss_fraction_max": 0.10,
    },
    "decision": {
        "all_thresholds_required": True,
        "insufficient_evidence_at_expansion_limit": "inconclusive",
        "failure_result": "fail",
        "fail_or_inconclusive_blocks_rollout": True,
    },
}

_APPROVED_POLICIES: dict[str, dict[str, Any]] = {
    _BLIND_POLICY["kind"]: _BLIND_POLICY,
    _FULL_PRODUCTION_POLICY["kind"]: _FULL_PRODUCTION_POLICY,
}


def _canonical_json(value: object) -> str:
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"))


def _reject_duplicate_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise EvaluationPolicyError(f"duplicate policy key: {key}")
        result[key] = value
    return result


def validate_evaluation_policy(
    policy: Mapping[str, object], *, expected_kind: str
) -> None:
    """Require exact equality with the versioned, approved evaluation contract."""

    approved = _APPROVED_POLICIES.get(expected_kind)
    if approved is None:
        raise EvaluationPolicyError(f"unknown expected policy kind: {expected_kind}")
    if not isinstance(policy, dict):
        raise EvaluationPolicyError("evaluation policy must be a JSON object")
    if policy.get("kind") != expected_kind:
        raise EvaluationPolicyError(
            f"policy kind must be {expected_kind!r}, got {policy.get('kind')!r}"
        )
    if policy.get("model") != approved["model"]:
        raise EvaluationPolicyError(
            "model, reasoning effort, and timeout must match the approved contract"
        )
    if _canonical_json(policy) != _canonical_json(approved):
        raise EvaluationPolicyError(
            f"{expected_kind} policy differs from the approved contract"
        )


def load_evaluation_policy(path: Path, *, expected_kind: str) -> dict[str, Any]:
    """Load and validate an evaluation policy without accepting duplicate keys."""

    try:
        loaded = json.loads(
            path.read_text(encoding="utf-8"), object_pairs_hook=_reject_duplicate_keys
        )
    except OSError as error:
        raise EvaluationPolicyError(f"cannot read evaluation policy {path}: {error}") from error
    except json.JSONDecodeError as error:
        raise EvaluationPolicyError(f"invalid JSON in evaluation policy {path}: {error}") from error
    if not isinstance(loaded, dict):
        raise EvaluationPolicyError("evaluation policy must be a JSON object")
    validate_evaluation_policy(loaded, expected_kind=expected_kind)
    return loaded


__all__ = [
    "EvaluationPolicyError",
    "load_evaluation_policy",
    "validate_evaluation_policy",
]
