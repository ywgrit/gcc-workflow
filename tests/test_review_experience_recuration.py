from __future__ import annotations

import copy
import hashlib
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tests.test_review_knowledge import active_experience, mapped_intent


def audit_record(
    session_id: str,
    target_id: str,
    disposition: str,
) -> dict[str, object]:
    failed = disposition == "recurate"
    return {
        "session_id": session_id,
        "batch_id": f"batch-{session_id}",
        "verdict": {
            "target_id": target_id,
            "source_agreement": "fail" if failed else "pass",
            "intent_quality": "distorted" if failed else "pass",
            "scope_quality": "overbroad" if failed else "pass",
            "fabricated_evidence": [],
            "disposition": disposition,
            "issues": ["The reusable rule exceeds the supplied source."] if failed else [],
            "rationale": "The source supports a narrower reviewer purpose.",
        },
    }


class ReviewExperienceRecurationTests(unittest.TestCase):
    def test_selection_maps_failed_audit_targets_to_every_affected_experience(self) -> None:
        from scripts.review_experience_recuration import select_recuration_targets

        first = active_experience(
            "HG-EXP-FIRST", source_intents=["hgcc:1:first"]
        )
        second = active_experience(
            "HG-EXP-SECOND", source_intents=["hgcc:2:second"]
        )
        third = active_experience(
            "HG-EXP-THIRD", source_intents=["hgcc:2:second"]
        )
        intents = [
            mapped_intent("hgcc:1:first", [first["id"]]),
            mapped_intent("hgcc:2:second", [second["id"], third["id"]]),
            {
                **mapped_intent("hgcc:3:missing", []),
                "disposition": "unresolvable_context",
                "experience_ids": [],
            },
        ]
        selection = [
            {
                "target_id": "experience:HG-EXP-FIRST",
                "target_kind": "experience",
                "record_id": "HG-EXP-FIRST",
                "reasons": ["promoted_singleton"],
                "stratum": "hgcc|correctness|case_lesson|case_specific",
            },
            {
                "target_id": "intent:hgcc:2:second",
                "target_kind": "mapped_intent",
                "record_id": "hgcc:2:second",
                "reasons": ["seeded_stratified_sample"],
                "stratum": "hgcc|correctness|inline|case_specific",
            },
            {
                "target_id": "intent:hgcc:3:missing",
                "target_kind": "unresolvable_intent",
                "record_id": "hgcc:3:missing",
                "reasons": ["unresolvable_context"],
                "stratum": "hgcc|unresolvable|unknown|not_applicable",
            },
        ]
        ledgers = [
            [
                audit_record("session-a", "experience:HG-EXP-FIRST", "accept"),
                audit_record("session-a", "intent:hgcc:2:second", "recurate"),
                audit_record("session-a", "intent:hgcc:3:missing", "recurate"),
            ],
            [
                audit_record("session-b", "experience:HG-EXP-FIRST", "accept"),
                audit_record("session-b", "intent:hgcc:2:second", "accept"),
                audit_record("session-b", "intent:hgcc:3:missing", "recurate"),
            ],
        ]

        result = select_recuration_targets(
            selection=selection,
            audit_ledgers=ledgers,
            intents=intents,
            experiences=[first, second, third],
        )

        self.assertEqual(
            ["HG-EXP-SECOND", "HG-EXP-THIRD"], result["experience_ids"]
        )
        self.assertEqual(["hgcc:3:missing"], result["unresolvable_intent_ids"])
        self.assertEqual(
            ["intent:hgcc:2:second", "intent:hgcc:3:missing"],
            result["failed_target_ids"],
        )
        self.assertEqual(
            {"session-a", "session-b"},
            {
                item["session_id"]
                for item in result["feedback_by_experience"]["HG-EXP-SECOND"]
            },
        )

    def test_selection_rejects_a_verdict_outside_the_frozen_selection(self) -> None:
        from scripts.review_experience_recuration import (
            RecurationError,
            select_recuration_targets,
        )

        experience = active_experience(
            "HG-EXP-ONLY", source_intents=["hgcc:1:only"]
        )
        selection = [
            {
                "target_id": "experience:HG-EXP-ONLY",
                "target_kind": "experience",
                "record_id": "HG-EXP-ONLY",
                "reasons": ["promoted_singleton"],
                "stratum": "hgcc|correctness|case_lesson|case_specific",
            }
        ]

        with self.assertRaisesRegex(RecurationError, "frozen selection"):
            select_recuration_targets(
                selection=selection,
                audit_ledgers=[
                    [audit_record("session-a", "experience:UNKNOWN", "recurate")]
                ],
                intents=[mapped_intent("hgcc:1:only", [experience["id"]])],
                experiences=[experience],
            )

    @staticmethod
    def _batch() -> tuple[dict[str, object], dict[str, object]]:
        experience = active_experience(
            "HG-EXP-REWRITE", source_intents=["hgcc:1:rewrite"]
        )
        batch = {
            "schema_version": 1,
            "batch_id": "recurate-0001",
            "source_campaign_manifest_digest": "a" * 64,
            "targets": [
                {
                    "canonical_id": experience["id"],
                    "audit_feedback": [
                        audit_record(
                            "session-a",
                            "experience:HG-EXP-REWRITE",
                            "recurate",
                        )
                    ],
                    "current_evidence": {
                        "experience": experience,
                        "source_intents": [
                            mapped_intent("hgcc:1:rewrite", [experience["id"]])
                        ],
                        "contexts": [],
                        "lineage": {
                            "canonical_id": experience["id"],
                            "draft_card_ids": ["DRAFT-CARD:CAND-0000000000000001:1"],
                            "draft_cards": [],
                        },
                        "verification_evidence": [
                            {
                                "candidate_id": "CAND-0000000000000001",
                                "limitations": [],
                                "current_source": [
                                    {"evidence_id": "gcc/tree-ssa.cc"}
                                ],
                                "authoritative_sources": [
                                    {"evidence_id": "gccint-analysis-ssa"}
                                ],
                            }
                        ],
                    },
                }
            ],
        }
        return batch, experience

    def test_output_validation_preserves_provenance_and_accepts_semantic_rewrite(self) -> None:
        from scripts.review_experience_recuration import (
            validate_recuration_output_for_batch,
        )

        batch, experience = self._batch()
        rewritten = copy.deepcopy(experience)
        rewritten["statement"] = "Validate the defining statement before downcasting."

        result = validate_recuration_output_for_batch(
            batch, {"experiences": [rewritten]}
        )

        self.assertEqual([rewritten], result)

    def test_output_validation_rejects_identity_or_evidence_expansion(self) -> None:
        from scripts.review_experience_recuration import (
            RecurationError,
            validate_recuration_output_for_batch,
        )

        batch, experience = self._batch()
        wrong_id = copy.deepcopy(experience)
        wrong_id["id"] = "HG-EXP-OTHER"
        with self.assertRaisesRegex(RecurationError, "coverage"):
            validate_recuration_output_for_batch(
                batch, {"experiences": [wrong_id]}
            )

        invented = copy.deepcopy(experience)
        invented["verification"]["current_source"].append("invented-evidence")
        with self.assertRaisesRegex(RecurationError, "verification evidence"):
            validate_recuration_output_for_batch(
                batch, {"experiences": [invented]}
            )

    def test_runtime_batches_are_deterministic_bounded_and_remove_stale_files(self) -> None:
        from scripts.review_experience_recuration import prepare_recuration_runtime

        experiences = [
            active_experience(
                f"HG-EXP-{ordinal}", source_intents=[f"hgcc:{ordinal}:root"]
            )
            for ordinal in range(1, 4)
        ]
        selection = {
            "failed_target_ids": [f"experience:{card['id']}" for card in experiences],
            "experience_ids": [card["id"] for card in experiences],
            "unresolvable_intent_ids": [],
            "feedback_by_experience": {
                card["id"]: [
                    audit_record(
                        "session-a", f"experience:{card['id']}", "recurate"
                    ),
                    audit_record(
                        "session-b", f"experience:{card['id']}", "accept"
                    ),
                ]
                for card in experiences
            },
            "feedback_by_unresolvable_intent": {},
        }
        evidence_by_id = {
            card["id"]: {
                "experience": card,
                "source_intents": [
                    mapped_intent(card["source_intents"][0], [card["id"]])
                ],
                "contexts": [{"payload": "x" * 700}],
                "lineage": {
                    "canonical_id": card["id"],
                    "draft_card_ids": [
                        f"DRAFT-CARD:CAND-{ordinal:016X}:1"
                    ],
                    "draft_cards": [],
                },
                "verification_evidence": [
                    {
                        "candidate_id": f"CAND-{ordinal:016X}",
                        "limitations": [],
                        "current_source": [
                            {"evidence_id": "gcc/tree-ssa.cc"}
                        ],
                        "authoritative_sources": [
                            {"evidence_id": "gccint-analysis-ssa"}
                        ],
                    }
                ],
            }
            for ordinal, card in enumerate(experiences, 1)
        }
        ledger_digests = [
            {"session_id": "session-a", "digest": "b" * 64},
            {"session_id": "session-b", "digest": "c" * 64},
        ]

        with TemporaryDirectory() as temporary:
            output_dir = Path(temporary)
            (output_dir / "recurate-stale.json").write_text("{}", encoding="utf-8")
            first = prepare_recuration_runtime(
                selection=selection,
                evidence_by_experience=evidence_by_id,
                source_campaign_manifest_digest="a" * 64,
                audit_ledger_digests=ledger_digests,
                output_dir=output_dir,
                max_experiences=3,
                max_batch_bytes=9_000,
            )
            first_files = {
                entry["path"]: (output_dir / entry["path"]).read_bytes()
                for entry in first["batches"]
            }
            second = prepare_recuration_runtime(
                selection=selection,
                evidence_by_experience=dict(reversed(list(evidence_by_id.items()))),
                source_campaign_manifest_digest="a" * 64,
                audit_ledger_digests=list(reversed(ledger_digests)),
                output_dir=output_dir,
                max_experiences=3,
                max_batch_bytes=9_000,
            )

            self.assertEqual(first, second)
            self.assertEqual(
                first_files,
                {
                    entry["path"]: (output_dir / entry["path"]).read_bytes()
                    for entry in second["batches"]
                },
            )
            self.assertFalse((output_dir / "recurate-stale.json").exists())
            self.assertEqual(3, first["experience_count"])
            self.assertEqual(2, len(first["audit_ledger_digests"]))
            self.assertTrue(all(entry["experience_count"] <= 3 for entry in first["batches"]))
            for entry in first["batches"]:
                batch = json.loads((output_dir / entry["path"]).read_text())
                self.assertEqual(entry["experience_count"], len(batch["targets"]))
                if entry["experience_count"] > 1:
                    self.assertLessEqual(entry["bytes"], 9_000)

    def test_materialization_reads_every_source_context_for_an_affected_card(self) -> None:
        from scripts.review_experience_recuration import (
            materialize_recuration_evidence,
        )
        from tests.test_review_experience_audit import ReviewExperienceAuditTests

        intent_a = mapped_intent("hgcc:11:first", ["HG-EXP-FULL-CONTEXT"])
        intent_b = mapped_intent("hgcc-plugin:12:second", ["HG-EXP-FULL-CONTEXT"])
        card = active_experience(
            "HG-EXP-FULL-CONTEXT",
            source_intents=[intent_a["intent_id"], intent_b["intent_id"]],
        )
        draft_id = "DRAFT-CARD:CAND-0000000000000001:1"
        curation_sources = {
            intent["intent_id"]: ReviewExperienceAuditTests._curation_source(intent)
            for intent in (intent_a, intent_b)
        }
        verification_by_candidate = {
            "CAND-0000000000000001": {
                "candidate_id": "CAND-0000000000000001",
                "limitations": [],
                "current_source": [{"evidence_id": "gcc/tree-ssa.cc"}],
                "authoritative_sources": [
                    {"evidence_id": "gccint-analysis-ssa"}
                ],
            }
        }

        result = materialize_recuration_evidence(
            experience_ids=[card["id"]],
            intents=[intent_a, intent_b],
            experiences=[card],
            groups=[
                {
                    "canonical_id": card["id"],
                    "draft_card_ids": [draft_id],
                }
            ],
            draft_cards=[{"id": draft_id}],
            source_root=Path("."),
            verification_by_candidate=verification_by_candidate,
            curation_sources_by_id=curation_sources,
        )

        evidence = result[card["id"]]
        self.assertEqual(
            {intent_a["intent_id"], intent_b["intent_id"]},
            {intent["intent_id"] for intent in evidence["source_intents"]},
        )
        self.assertEqual(2, len(evidence["contexts"]))
        self.assertEqual(
            {
                curation_sources[intent_a["intent_id"]]["source_digest"],
                curation_sources[intent_b["intent_id"]]["source_digest"],
            },
            {context["curation_source_digest"] for context in evidence["contexts"]},
        )

    def test_import_is_atomic_idempotent_and_rejects_a_conflicting_rewrite(self) -> None:
        from scripts.review_experience_recuration import (
            RecurationError,
            import_recuration_batch,
        )

        batch, experience = self._batch()
        rewritten = copy.deepcopy(experience)
        rewritten["statement"] = "Validate a definition before using its shape."
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            batch_path = root / "batch.json"
            output_path = root / "output.json"
            ledger_path = root / "recurated.jsonl"
            batch_path.write_text(
                json.dumps(batch, sort_keys=True) + "\n", encoding="utf-8"
            )
            output_path.write_text(
                json.dumps({"experiences": [rewritten]}, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            batch_digest = hashlib.sha256(batch_path.read_bytes()).hexdigest()

            first = import_recuration_batch(
                batch_path=batch_path,
                output_path=output_path,
                ledger_path=ledger_path,
                expected_batch_digest=batch_digest,
            )
            second = import_recuration_batch(
                batch_path=batch_path,
                output_path=output_path,
                ledger_path=ledger_path,
                expected_batch_digest=batch_digest,
            )

            self.assertEqual(1, first["imported"])
            self.assertEqual(0, second["imported"])
            self.assertEqual(rewritten, json.loads(ledger_path.read_text()))

            changed = copy.deepcopy(rewritten)
            changed["statement"] = "A conflicting second rewrite."
            output_path.write_text(
                json.dumps({"experiences": [changed]}, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(RecurationError, "differs from existing"):
                import_recuration_batch(
                    batch_path=batch_path,
                    output_path=output_path,
                    ledger_path=ledger_path,
                    expected_batch_digest=batch_digest,
                )


if __name__ == "__main__":
    unittest.main()
