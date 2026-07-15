from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from tests.test_review_experience_recuration import audit_record
from tests.test_review_knowledge import active_experience, mapped_intent


class ReviewExperienceRecurationRunnerTests(unittest.TestCase):
    def test_runtime_manifest_and_batch_are_digest_bound(self) -> None:
        from scripts.review_experience_recuration import prepare_recuration_runtime
        from scripts.run_review_experience_recuration_agents import (
            RecurationRunnerError,
            _load_runtime_manifest,
            _verify_entry,
        )

        card = active_experience(
            "HG-EXP-RUNNER", source_intents=["hgcc:1:runner"]
        )
        evidence = {
            "experience": card,
            "source_intents": [mapped_intent("hgcc:1:runner", [card["id"]])],
            "contexts": [],
            "lineage": {
                "canonical_id": card["id"],
                "draft_card_ids": ["DRAFT-CARD:CAND-0000000000000001:1"],
                "draft_cards": [],
            },
            "verification_evidence": [
                {
                    "candidate_id": "CAND-0000000000000001",
                    "limitations": [],
                    "current_source": [{"evidence_id": "gcc/tree-ssa.cc"}],
                    "authoritative_sources": [
                        {"evidence_id": "gccint-analysis-ssa"}
                    ],
                }
            ],
        }
        selection = {
            "failed_target_ids": ["experience:HG-EXP-RUNNER"],
            "experience_ids": [card["id"]],
            "unresolvable_intent_ids": [],
            "feedback_by_experience": {
                card["id"]: [
                    audit_record(
                        "session-a", "experience:HG-EXP-RUNNER", "recurate"
                    )
                ]
            },
            "feedback_by_unresolvable_intent": {},
        }
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            prepare_recuration_runtime(
                selection=selection,
                evidence_by_experience={card["id"]: evidence},
                source_campaign_manifest_digest="a" * 64,
                audit_ledger_digests=[
                    {"session_id": "session-a", "digest": "b" * 64}
                ],
                output_dir=root,
            )
            runtime = _load_runtime_manifest(root / "manifest.json")
            path, batch = _verify_entry(root, runtime["batches"][0])
            self.assertEqual(card["id"], batch["targets"][0]["canonical_id"])

            path.write_text(path.read_text() + " ", encoding="utf-8")
            with self.assertRaisesRegex(RecurationRunnerError, "digest mismatch"):
                _verify_entry(root, runtime["batches"][0])

    def test_event_policy_blocks_network_and_unrelated_file_reads(self) -> None:
        from scripts.run_review_experience_recuration_agents import (
            _recuration_event_failure,
        )

        allowed = json.dumps(
            {
                "item": {
                    "type": "command_execution",
                    "command": "zsh -lc \"sed -n '1,80p' batch.json\"",
                }
            }
        )
        network = json.dumps({"item": {"type": "web_search"}})
        unrelated = json.dumps(
            {
                "item": {
                    "type": "command_execution",
                    "command": "zsh -lc \"sed -n '1,80p' ../secret\"",
                }
            }
        )

        self.assertIsNone(_recuration_event_failure(allowed))
        self.assertEqual("forbidden_tool:web_search", _recuration_event_failure(network))
        self.assertTrue(
            _recuration_event_failure(unrelated).startswith("forbidden_command:")
        )


if __name__ == "__main__":
    unittest.main()
