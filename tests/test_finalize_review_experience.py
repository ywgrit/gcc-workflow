from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from tests.test_review_knowledge import active_experience, mapped_intent


class FinalizeReviewExperienceTests(unittest.TestCase):
    def test_historical_intent_conflicts_expand_to_draft_card_pairs(self) -> None:
        from scripts.finalize_review_experience import historical_card_conflicts

        first_id = "hgcc:1:root-a"
        second_id = "hgcc:2:root-b"
        first = mapped_intent(first_id, ["DRAFT:first"])
        second = mapped_intent(second_id, ["DRAFT:second"])
        first["conflicting_intent_ids"] = [second_id]
        second["conflicting_intent_ids"] = [first_id]
        first_card = active_experience(
            "DRAFT-CARD:CAND-0000000000000001:1",
            source_intents=[first_id],
        )
        first_card["status"] = "draft"
        second_card = active_experience(
            "DRAFT-CARD:CAND-0000000000000002:1",
            source_intents=[second_id],
        )
        second_card["status"] = "draft"

        self.assertEqual(
            [(first_card["id"], second_card["id"])],
            historical_card_conflicts([first, second], [first_card, second_card]),
        )

    def test_finalize_writes_valid_canonical_snapshot_and_rendered_docs(self) -> None:
        from scripts.build_review_knowledge import (
            _digest_value,
            build_experience_candidates,
        )
        from scripts.finalize_review_experience import finalize_experience_snapshot
        from scripts.review_experience_audit import _validate_intent_provenance

        intent = mapped_intent(
            "hgcc:10:root-singleton",
            ["DRAFT:hgcc:10:root-singleton:1"],
            change_number=10,
            root_id="root-singleton",
        )
        candidates = build_experience_candidates([intent])
        candidate_id = candidates["clusters"][0]["candidate_id"]
        draft = active_experience(
            f"DRAFT-CARD:{candidate_id}:1",
            source_intents=[intent["intent_id"]],
        )
        draft["status"] = "draft"
        source_digest = "f" * 64
        source_set_digest = _digest_value(
            [{"source_id": intent["intent_id"], "source_digest": source_digest}]
        )
        input_provenance = {
            "schema_version": 1,
            "kind": "intent_recuration_application",
            "ledger_digest": "a" * 64,
            "ledger_records_digest": _digest_value([intent]),
            "source_set_digest": source_set_digest,
        }
        input_provenance["audit_digest"] = _digest_value(input_provenance)

        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "snapshot"
            summary = finalize_experience_snapshot(
                intents=[intent],
                candidates=candidates,
                draft_cards=[draft],
                relations=[],
                merged_cards=[],
                intent_provenance=input_provenance,
                output_dir=output,
            )

            self.assertEqual(1, summary["experience_count"])
            experiences = json.loads(
                (output / "experiences.json").read_text(encoding="utf-8")
            )
            self.assertRegex(experiences[0]["id"], r"^HG-EXP-[0-9A-F]{16}$")
            final_intent = json.loads(
                (output / "intent-ledger.jsonl").read_text(encoding="utf-8")
            )
            self.assertEqual([experiences[0]["id"]], final_intent["experience_ids"])
            self.assertTrue((output / "taste-profile.md").is_file())
            self.assertTrue(any((output / "topics").glob("*.md")))
            manifest = json.loads(
                (output / "snapshot-manifest.json").read_text(encoding="utf-8")
            )
            self.assertEqual("review_experience_snapshot", manifest["kind"])
            self.assertEqual(1, manifest["experience_count"])
            self.assertRegex(manifest["manifest_digest"], r"^[0-9a-f]{64}$")
            self.assertEqual(source_set_digest, manifest["intent_source_set_digest"])
            self.assertEqual(
                input_provenance["audit_digest"],
                manifest["input_intent_provenance_digest"],
            )
            self.assertEqual(
                (manifest["manifest_digest"], source_set_digest),
                _validate_intent_provenance(
                    [final_intent],
                    {
                        final_intent["intent_id"]: {
                            "source_digest": source_digest,
                        }
                    },
                    manifest,
                    experiences=experiences,
                    groups=json.loads(
                        (output / "reconciliation-groups.json").read_text(
                            encoding="utf-8"
                        )
                    ),
                    draft_cards=[draft],
                ),
            )

    def test_finalize_applies_digest_bound_recuration_without_changing_lineage(self) -> None:
        from scripts.build_review_knowledge import (
            _digest_value,
            build_experience_candidates,
        )
        from scripts.finalize_review_experience import finalize_experience_snapshot

        intent = mapped_intent(
            "hgcc:20:root-recurate",
            ["DRAFT:hgcc:20:root-recurate:1"],
            change_number=20,
            root_id="root-recurate",
        )
        candidates = build_experience_candidates([intent])
        candidate_id = candidates["clusters"][0]["candidate_id"]
        draft = active_experience(
            f"DRAFT-CARD:{candidate_id}:1",
            source_intents=[intent["intent_id"]],
        )
        draft["status"] = "draft"
        input_provenance = {
            "schema_version": 1,
            "kind": "intent_recuration_application",
            "ledger_digest": "a" * 64,
            "ledger_records_digest": _digest_value([intent]),
            "source_set_digest": "b" * 64,
        }
        input_provenance["audit_digest"] = _digest_value(input_provenance)

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            finalize_experience_snapshot(
                intents=[intent],
                candidates=candidates,
                draft_cards=[draft],
                relations=[],
                merged_cards=[],
                intent_provenance=input_provenance,
                output_dir=root / "base",
            )
            base_cards = json.loads(
                (root / "base" / "experiences.json").read_text(encoding="utf-8")
            )
            rewritten = json.loads(json.dumps(base_cards[0]))
            rewritten["statement"] = "Use the narrow reviewer judgment supported by evidence."
            recuration_provenance = {
                "schema_version": 1,
                "kind": "experience_recuration_application",
                "source_experience_digest": _digest_value(base_cards),
                "recurated_experience_ids": [rewritten["id"]],
                "recurated_experience_digest": _digest_value([rewritten]),
                "run_manifest_digest": "c" * 64,
            }
            recuration_provenance["application_digest"] = _digest_value(
                recuration_provenance
            )

            manifest = finalize_experience_snapshot(
                intents=[intent],
                candidates=candidates,
                draft_cards=[draft],
                relations=[],
                merged_cards=[],
                intent_provenance=input_provenance,
                output_dir=root / "recurated",
                recurated_cards=[rewritten],
                recuration_provenance=recuration_provenance,
            )

            final_cards = json.loads(
                (root / "recurated" / "experiences.json").read_text(
                    encoding="utf-8"
                )
            )
            final_intent = json.loads(
                (root / "recurated" / "intent-ledger.jsonl").read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual(rewritten, final_cards[0])
            self.assertEqual([rewritten["id"]], final_intent["experience_ids"])
            self.assertEqual(
                recuration_provenance["application_digest"],
                manifest["recuration_application_digest"],
            )
            self.assertEqual(1, manifest["recurated_experience_count"])

    def test_recuration_provenance_requires_a_complete_accepted_run(self) -> None:
        from scripts.build_review_knowledge import (
            _digest_file,
            _digest_value,
            write_json,
            write_jsonl,
        )
        from scripts.finalize_review_experience import (
            ReconciliationError,
            build_experience_recuration_provenance,
            main,
        )

        base = active_experience("HG-EXP-0000000000000001")
        rewritten = json.loads(json.dumps(base))
        rewritten["statement"] = "Keep only the reviewer judgment supported by evidence."

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            batch_path = root / "recurate-0001-deadbeef0000.json"
            batch = {
                "schema_version": 1,
                "batch_id": "recurate-0001-deadbeef0000",
                "source_campaign_manifest_digest": "a" * 64,
                "targets": [
                    {
                        "canonical_id": base["id"],
                        "current_evidence": {"experience": base},
                        "audit_feedback": [],
                    }
                ],
            }
            write_json(batch_path, batch)
            ledger_path = root / "recurated-experiences.jsonl"
            write_jsonl(ledger_path, [rewritten])
            entry = {
                "batch_id": batch["batch_id"],
                "path": batch_path.name,
                "digest": _digest_file(batch_path),
                "bytes": batch_path.stat().st_size,
                "experience_count": 1,
                "experience_ids_digest": _digest_value([base["id"]]),
                "oversized_singleton": False,
            }
            runtime_manifest = {
                "schema_version": 1,
                "kind": "review_experience_recuration",
                "source_experience_digest": _digest_value([base]),
                "experience_count": 1,
                "batch_count": 1,
                "batches": [entry],
            }
            runtime_manifest["manifest_digest"] = _digest_value(runtime_manifest)
            run_manifest = {
                "schema_version": 1,
                "kind": "review_experience_recuration_run",
                "runtime_manifest_digest": runtime_manifest["manifest_digest"],
                "experience_count": 1,
                "model": "gpt-5.6-sol",
                "effort": "max",
                "recurated_ledger_digest": _digest_file(ledger_path),
                "batches": [
                    {
                        "batch_id": batch["batch_id"],
                        "batch_digest": entry["digest"],
                        "experience_count": 1,
                        "experience_ids_digest": entry["experience_ids_digest"],
                        "attempt_count": 1,
                        "failures": [],
                        "output_digest": "b" * 64,
                        "status": "accepted",
                        "tool_failure": None,
                    }
                ],
            }
            run_manifest["manifest_digest"] = _digest_value(run_manifest)

            provenance = build_experience_recuration_provenance(
                base_experiences=[base],
                recurated_cards=[rewritten],
                batches_dir=root,
                runtime_manifest=runtime_manifest,
                run_manifest=run_manifest,
                recurated_ledger_digest=_digest_file(ledger_path),
            )

            self.assertEqual(_digest_value([base]), provenance["source_experience_digest"])
            self.assertEqual(
                run_manifest["manifest_digest"], provenance["run_manifest_digest"]
            )
            self.assertEqual([base["id"]], provenance["recurated_experience_ids"])
            self.assertEqual(
                _digest_value(
                    {
                        key: value
                        for key, value in provenance.items()
                        if key != "application_digest"
                    }
                ),
                provenance["application_digest"],
            )

            base_path = root / "base-experiences.json"
            runtime_path = root / "manifest.json"
            run_path = root / "run-manifest.json"
            output_path = root / "recuration-provenance.json"
            write_json(base_path, [base])
            write_json(runtime_path, runtime_manifest)
            write_json(run_path, run_manifest)
            self.assertEqual(
                0,
                main(
                    [
                        "build-recuration-provenance",
                        "--base-experiences",
                        str(base_path),
                        "--batches-dir",
                        str(root),
                        "--recurated-ledger",
                        str(ledger_path),
                        "--run-manifest",
                        str(run_path),
                        "--output",
                        str(output_path),
                    ]
                ),
            )
            self.assertEqual(
                provenance,
                json.loads(output_path.read_text(encoding="utf-8")),
            )

            run_manifest["batches"][0]["status"] = "pending"
            run_manifest["manifest_digest"] = _digest_value(
                {
                    key: value
                    for key, value in run_manifest.items()
                    if key != "manifest_digest"
                }
            )
            with self.assertRaisesRegex(ReconciliationError, "not fully accepted"):
                build_experience_recuration_provenance(
                    base_experiences=[base],
                    recurated_cards=[rewritten],
                    batches_dir=root,
                    runtime_manifest=runtime_manifest,
                    run_manifest=run_manifest,
                    recurated_ledger_digest=_digest_file(ledger_path),
                )


if __name__ == "__main__":
    unittest.main()
