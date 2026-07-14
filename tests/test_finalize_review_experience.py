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


if __name__ == "__main__":
    unittest.main()
