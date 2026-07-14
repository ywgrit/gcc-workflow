from __future__ import annotations

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


def draft_card(
    card_id: str,
    *,
    title: str,
    category: str,
    statement: str,
    taste: str,
    keyword: str,
    intent_id: str,
) -> dict[str, object]:
    return {
        "id": card_id,
        "title": title,
        "category": category,
        "kind": "case_lesson",
        "generality": "case_specific",
        "reviewer_intent": statement,
        "desired_quality": statement,
        "statement": statement,
        "rationale": statement,
        "scope": statement,
        "confidence": "limited",
        "enforcement": "advisory",
        "status": "draft",
        "taste_dimensions": [taste],
        "applicability": {
            "paths": ["**/*.cc"],
            "languages": ["c++"],
            "ir": ["NONE"],
            "keywords": [keyword],
            "change_kinds": ["implementation"],
        },
        "checks": [statement],
        "counterexamples": [f"Not applicable outside {keyword}."],
        "examples": {
            "positive": [statement],
            "negative_near_miss": [f"No {keyword} change."],
        },
        "source_intents": [intent_id],
        "related_ids": [],
        "verification": {
            "current_source": [f"source:{keyword}"],
            "authoritative_sources": [f"wiki:{keyword}"],
            "last_verified": "2026-05-01",
        },
        "conflicts": [],
    }


class ReviewReconciliationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.first = draft_card(
            "DRAFT-CARD:CAND-0000000000000001:1",
            title="Reuse existing loop edge queries",
            category="performance_cost",
            statement="Hoist invariant loop edge queries outside repeated traversal.",
            taste="cost_visibility",
            keyword="loop_latch_edge",
            intent_id="hgcc:1:root-a",
        )
        self.second = draft_card(
            "DRAFT-CARD:CAND-0000000000000002:1",
            title="Avoid repeated loop edge lookup",
            category="performance_cost",
            statement="Compute invariant loop latch and preheader edges once before walking blocks.",
            taste="cost_visibility",
            keyword="loop_latch_edge",
            intent_id="hgcc:2:root-b",
        )
        self.unrelated = draft_card(
            "DRAFT-CARD:CAND-0000000000000003:1",
            title="Keep diagnostics actionable",
            category="diagnostics",
            statement="Diagnostics should identify the invalid option and accepted values.",
            taste="diagnostic_precision",
            keyword="error_at",
            intent_id="hgcc-plugin:3:root-c",
        )

    def test_relation_pair_selection_is_deterministic_and_bounded(self) -> None:
        from scripts.review_reconciliation import build_relation_pairs

        cards = [self.unrelated, self.second, self.first]
        first = build_relation_pairs(cards, max_neighbors=1)
        second = build_relation_pairs(list(reversed(cards)), max_neighbors=1)

        self.assertEqual(first, second)
        self.assertEqual(
            [
                (
                    "DRAFT-CARD:CAND-0000000000000001:1",
                    "DRAFT-CARD:CAND-0000000000000002:1",
                )
            ],
            [(item["left_id"], item["right_id"]) for item in first],
        )

    def test_relation_batches_cover_every_pair_exactly_once(self) -> None:
        from scripts.review_reconciliation import build_relation_batches

        cards = [self.first, self.second, self.unrelated]
        pairs = [
            {
                "left_id": self.first["id"],
                "right_id": self.second["id"],
                "score": 0.9,
                "signals": ["same_category"],
            },
            {
                "left_id": self.second["id"],
                "right_id": self.unrelated["id"],
                "score": 0.4,
                "signals": ["shared_language"],
            },
        ]

        batches = build_relation_batches(cards, pairs, max_cards=2, max_pairs=1)

        flattened = [
            (pair["left_id"], pair["right_id"])
            for batch in batches
            for pair in batch["pairs"]
        ]
        self.assertEqual(
            [
                (self.first["id"], self.second["id"]),
                (self.second["id"], self.unrelated["id"]),
            ],
            flattened,
        )
        self.assertTrue(all(len(batch["cards"]) <= 2 for batch in batches))

    def test_relation_output_requires_one_decision_per_requested_pair(self) -> None:
        from scripts.review_reconciliation import (
            ReconciliationError,
            validate_relation_output,
        )

        batch = {
            "schema_version": 1,
            "batch_id": "relation-0001",
            "cards": [self.first, self.second],
            "pairs": [
                {
                    "left_id": self.first["id"],
                    "right_id": self.second["id"],
                    "score": 0.9,
                    "signals": ["same_category"],
                }
            ],
        }
        valid = {
            "relations": [
                {
                    "left_id": self.first["id"],
                    "right_id": self.second["id"],
                    "relation": "semantic_duplicate",
                    "rationale": "Both protect the same loop-invariant query boundary.",
                }
            ]
        }

        self.assertEqual(valid["relations"], validate_relation_output(batch, valid))
        with self.assertRaisesRegex(ReconciliationError, "coverage"):
            validate_relation_output(batch, {"relations": []})
        invalid = {"relations": [dict(valid["relations"][0])]}
        invalid["relations"][0]["right_id"] = self.unrelated["id"]
        with self.assertRaisesRegex(ReconciliationError, "unknown pair"):
            validate_relation_output(batch, invalid)

    def test_duplicate_groups_preserve_singletons_and_reject_conflicts(self) -> None:
        from scripts.review_reconciliation import (
            ReconciliationError,
            build_canonical_groups,
        )

        duplicate = {
            "left_id": self.first["id"],
            "right_id": self.second["id"],
            "relation": "semantic_duplicate",
            "rationale": "Same decision boundary.",
        }
        groups = build_canonical_groups(
            [self.first, self.second, self.unrelated], [duplicate]
        )

        self.assertEqual(2, len(groups))
        self.assertEqual(
            [self.first["id"], self.second["id"]], groups[0]["draft_card_ids"]
        )
        self.assertEqual([self.unrelated["id"]], groups[1]["draft_card_ids"])

        conflicting = [
            duplicate,
            {
                "left_id": self.first["id"],
                "right_id": self.second["id"],
                "relation": "conflict",
                "rationale": "Opposite enforcement.",
            },
        ]
        with self.assertRaisesRegex(ReconciliationError, "both duplicate and conflict"):
            build_canonical_groups(
                [self.first, self.second, self.unrelated], conflicting
            )

    def test_singleton_canonicalization_retains_the_full_judgment(self) -> None:
        from scripts.review_reconciliation import canonicalize_singleton

        canonical = canonicalize_singleton(self.unrelated)

        self.assertRegex(canonical["id"], r"^HG-EXP-[0-9A-F]{16}$")
        self.assertEqual("active", canonical["status"])
        self.assertEqual(self.unrelated["statement"], canonical["statement"])
        self.assertEqual(self.unrelated["source_intents"], canonical["source_intents"])
        self.assertEqual(self.unrelated["verification"], canonical["verification"])
        self.assertNotEqual(self.unrelated["id"], canonical["id"])

    def test_relation_runtime_is_reproducible_and_digest_bound(self) -> None:
        from scripts.review_reconciliation import prepare_relation_runtime

        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            first_dir = root / "first"
            second_dir = root / "second"
            first = prepare_relation_runtime(
                [self.first, self.second, self.unrelated],
                first_dir,
                max_neighbors=1,
                minimum_score=0.35,
                max_cards=2,
                max_pairs=1,
            )
            second = prepare_relation_runtime(
                [self.unrelated, self.second, self.first],
                second_dir,
                max_neighbors=1,
                minimum_score=0.35,
                max_cards=2,
                max_pairs=1,
            )

            self.assertEqual(first, second)
            self.assertEqual(3, first["card_count"])
            self.assertEqual(1, first["pair_count"])
            self.assertEqual(1, first["batch_count"])
            self.assertEqual(
                (first_dir / "manifest.json").read_bytes(),
                (second_dir / "manifest.json").read_bytes(),
            )
            batch_name = first["batches"][0]["path"]
            self.assertEqual(
                (first_dir / batch_name).read_bytes(),
                (second_dir / batch_name).read_bytes(),
            )

    def test_final_assembly_merges_only_explicit_groups_and_keeps_singletons(self) -> None:
        from scripts.review_reconciliation import (
            assemble_canonical_cards,
            build_canonical_groups,
            build_reconciliation_payload,
        )

        relations = [
            {
                "left_id": self.first["id"],
                "right_id": self.second["id"],
                "relation": "semantic_duplicate",
                "rationale": "Both protect the same repeated loop query boundary.",
            },
            {
                "left_id": self.second["id"],
                "right_id": self.unrelated["id"],
                "relation": "related",
                "rationale": "Both ask reviewers to make failures observable.",
            },
        ]
        drafts = [self.first, self.second, self.unrelated]
        groups = build_canonical_groups(drafts, relations)
        merged = dict(self.first)
        merged["id"] = groups[0]["canonical_id"]
        merged["status"] = "active"
        merged["source_intents"] = sorted(
            self.first["source_intents"] + self.second["source_intents"]
        )
        merged["verification"] = {
            "current_source": sorted(
                set(self.first["verification"]["current_source"])
                | set(self.second["verification"]["current_source"])
            ),
            "authoritative_sources": sorted(
                set(self.first["verification"]["authoritative_sources"])
                | set(self.second["verification"]["authoritative_sources"])
            ),
            "last_verified": "2026-05-01",
        }

        canonical = assemble_canonical_cards(
            drafts, groups, [merged], relations=relations
        )
        payload = build_reconciliation_payload(drafts, groups, canonical)

        self.assertEqual(2, len(canonical))
        merged_result = canonical[0]
        singleton = canonical[1]
        self.assertEqual(merged["source_intents"], merged_result["source_intents"])
        self.assertEqual(self.unrelated["statement"], singleton["statement"])
        self.assertEqual([singleton["id"]], merged_result["related_ids"])
        self.assertEqual([merged_result["id"]], singleton["related_ids"])
        self.assertEqual(3, len(payload["draft_resolutions"]))
        self.assertEqual(canonical, payload["experiences"])

    def test_merge_card_cannot_drop_sources_or_invent_verification(self) -> None:
        from scripts.review_reconciliation import (
            ReconciliationError,
            build_canonical_groups,
            validate_merge_card,
        )

        relations = [
            {
                "left_id": self.first["id"],
                "right_id": self.second["id"],
                "relation": "semantic_duplicate",
                "rationale": "Same decision boundary.",
            }
        ]
        drafts = [self.first, self.second]
        group = build_canonical_groups(drafts, relations)[0]
        merged = dict(self.first)
        merged["id"] = group["canonical_id"]
        merged["status"] = "active"

        with self.assertRaisesRegex(ReconciliationError, "source intent coverage"):
            validate_merge_card(group, drafts, merged)

        merged["source_intents"] = sorted(
            self.first["source_intents"] + self.second["source_intents"]
        )
        merged["verification"] = dict(merged["verification"])
        merged["verification"]["current_source"] = ["source:invented"]
        with self.assertRaisesRegex(ReconciliationError, "verification lineage"):
            validate_merge_card(group, drafts, merged)

    def test_conflicts_are_symmetric_and_prevent_active_status(self) -> None:
        from scripts.review_reconciliation import (
            assemble_canonical_cards,
            build_canonical_groups,
        )

        relations = [
            {
                "left_id": self.first["id"],
                "right_id": self.unrelated["id"],
                "relation": "conflict",
                "rationale": "The same scope would require incompatible enforcement.",
            }
        ]
        drafts = [self.first, self.unrelated]
        groups = build_canonical_groups(drafts, relations)

        canonical = assemble_canonical_cards(
            drafts, groups, [], relations=relations
        )

        self.assertEqual([canonical[1]["id"]], canonical[0]["conflicts"])
        self.assertEqual([canonical[0]["id"]], canonical[1]["conflicts"])
        self.assertTrue(all(card["status"] == "conflicted" for card in canonical))

    def test_merge_runtime_and_output_cover_every_duplicate_group(self) -> None:
        from scripts.review_reconciliation import (
            ReconciliationError,
            build_canonical_groups,
            prepare_merge_runtime,
            validate_merge_output_for_batch,
        )

        relation = {
            "left_id": self.first["id"],
            "right_id": self.second["id"],
            "relation": "semantic_duplicate",
            "rationale": "Both protect the same repeated loop query boundary.",
        }
        drafts = [self.first, self.second, self.unrelated]
        groups = build_canonical_groups(drafts, [relation])
        merge_group = groups[0]
        merged = dict(self.first)
        merged["id"] = merge_group["canonical_id"]
        merged["status"] = "active"
        merged["source_intents"] = sorted(
            self.first["source_intents"] + self.second["source_intents"]
        )

        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest = prepare_merge_runtime(
                drafts,
                groups,
                [relation],
                root,
                max_groups=1,
                max_cards=2,
            )
            self.assertEqual(1, manifest["group_count"])
            self.assertEqual(1, manifest["batch_count"])
            batch = json.loads(
                (root / manifest["batches"][0]["path"]).read_text(encoding="utf-8")
            )
            accepted = validate_merge_output_for_batch(
                batch, {"experiences": [merged]}
            )
            self.assertEqual([merged], accepted)
            with self.assertRaisesRegex(ReconciliationError, "coverage"):
                validate_merge_output_for_batch(batch, {"experiences": []})


if __name__ == "__main__":
    unittest.main()
