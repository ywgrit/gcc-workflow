from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.test_review_knowledge import active_experience, mapped_intent


class ReviewExperienceAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.normal = active_experience(
            "HG-EXP-NORMAL",
            generality="case_specific",
            source_intents=["hgcc:1:normal"],
        )
        self.broad = active_experience(
            "HG-EXP-BROAD",
            generality="cross_cutting",
            source_intents=["hgcc:2:broad"],
        )
        self.conflicted = active_experience(
            "HG-EXP-CONFLICT",
            source_intents=["hgcc-plugin:3:conflict"],
        )
        self.conflicted["status"] = "conflicted"
        self.conflicted["conflicts"] = ["HG-EXP-OTHER"]
        self.intents = [
            mapped_intent("hgcc:1:normal", [self.normal["id"]]),
            mapped_intent("hgcc:2:broad", [self.broad["id"]]),
            mapped_intent("hgcc-plugin:3:conflict", [self.conflicted["id"]]),
            {
                **mapped_intent("hgcc:4:unresolvable", ["DRAFT:unused"]),
                "disposition": "unresolvable_context",
                "experience_ids": [],
                "ambiguity": {
                    "reason": "The complete export has no interpretable antecedent.",
                    "missing_context": ["unique_antecedent"],
                    "searches_performed": ["thread", "change", "repository"],
                },
            },
        ]

    @staticmethod
    def _verification(
        candidate_id: str,
        *,
        current_source: list[dict[str, object]],
        authoritative_sources: list[dict[str, object]],
        limitations: list[str] | None = None,
    ) -> dict[str, object]:
        from scripts.build_review_knowledge import _digest_value

        verification: dict[str, object] = {
            "schema_version": 1,
            "cutoff": "2026-05-01T00:00:00Z",
            "verified_on": "2026-05-01",
            "candidate_set_digest": "a" * 64,
            "upstream_gcc": {},
            "gccwiki": {},
            "candidate_evidence": [
                {
                    "candidate_id": candidate_id,
                    "current_source": current_source,
                    "authoritative_sources": authoritative_sources,
                    "limitations": limitations or [],
                }
            ],
        }
        verification["evidence_digest"] = _digest_value(verification)
        return verification

    @staticmethod
    def _curation_source(intent: dict[str, object]) -> dict[str, object]:
        return {
            "source_id": intent["intent_id"],
            "source_digest": "f" * 64,
            "root_id": intent["root_id"],
            "context_ref": intent["context_ref"],
            "project": intent["project"],
            "change_number": intent["change_number"],
            "patch_set": intent["patch_set"],
            "file": intent["file"],
            "line": intent["line"],
            "schema_version": 1,
            "source_kind": intent["source_kind"],
            "context_kind": "file_diff",
            "outcome": "accepted_acknowledged",
            "comments": [{"message": "Check the invariant."}],
            "context": {
                "related_review_roots": [],
                "review_event_roots": [],
            },
        }

    @staticmethod
    def _intent_provenance(
        intents: list[dict[str, object]],
        curation_sources: dict[str, dict[str, object]],
        *,
        experiences: list[dict[str, object]] | None = None,
        groups: list[dict[str, object]] | None = None,
        draft_cards: list[dict[str, object]] | None = None,
    ) -> dict[str, object]:
        from scripts.build_review_knowledge import _digest_value

        experiences = experiences or []
        groups = groups or []
        draft_cards = draft_cards or []
        provenance: dict[str, object] = {
            "schema_version": 1,
            "kind": "review_experience_snapshot",
            "input_intent_provenance_digest": "e" * 64,
            "intent_digest": _digest_value(
                sorted(intents, key=lambda intent: str(intent["intent_id"]))
            ),
            "intent_ledger_digest": "d" * 64,
            "intent_source_set_digest": _digest_value(
                [
                    {
                        "source_id": source_id,
                        "source_digest": curation_sources[source_id]["source_digest"],
                    }
                    for source_id in sorted(curation_sources)
                ]
            ),
            "experience_digest": _digest_value(
                sorted(experiences, key=lambda card: str(card["id"]))
            ),
            "canonical_group_digest": _digest_value(
                groups
            ),
            "draft_card_digest": _digest_value(
                sorted(draft_cards, key=lambda card: str(card["id"]))
            ),
        }
        provenance["manifest_digest"] = _digest_value(provenance)
        return provenance

    def test_selection_includes_required_risk_and_seeded_sample(self) -> None:
        from scripts.review_experience_audit import select_audit_targets

        cards = [self.normal, self.broad, self.conflicted]
        first = select_audit_targets(
            self.intents,
            cards,
            singleton_ids={self.normal["id"], self.broad["id"], self.conflicted["id"]},
            seed="audit-seed",
            sample_size=1,
        )
        second = select_audit_targets(
            list(reversed(self.intents)),
            list(reversed(cards)),
            singleton_ids={self.normal["id"], self.broad["id"], self.conflicted["id"]},
            seed="audit-seed",
            sample_size=1,
        )

        self.assertEqual(first, second)
        by_id = {target["target_id"]: target for target in first}
        self.assertIn("experience:HG-EXP-BROAD", by_id)
        self.assertIn("experience:HG-EXP-CONFLICT", by_id)
        self.assertIn("intent:hgcc:4:unresolvable", by_id)
        self.assertIn("intent:hgcc:1:normal", by_id)
        self.assertIn("broad_generality", by_id["experience:HG-EXP-BROAD"]["reasons"])
        self.assertIn("conflicted", by_id["experience:HG-EXP-CONFLICT"]["reasons"])
        self.assertEqual("mapped_intent", by_id["intent:hgcc:1:normal"]["target_kind"])
        self.assertIn("seeded_stratified_sample", by_id["intent:hgcc:1:normal"]["reasons"])

    def test_selection_mandates_only_active_cross_cutting_cards(self) -> None:
        from scripts.review_experience_audit import select_audit_targets

        cross_cutting = active_experience(
            "HG-EXP-ACTIVE-CROSS",
            generality="cross_cutting",
            source_intents=["hgcc:10:cross"],
        )
        gcc_domain = active_experience(
            "HG-EXP-GCC-DOMAIN",
            generality="gcc_domain",
            source_intents=["hgcc:11:domain"],
        )
        retired_cross_cutting = active_experience(
            "HG-EXP-RETIRED-CROSS",
            generality="cross_cutting",
            source_intents=["hgcc:12:retired"],
        )
        retired_cross_cutting["status"] = "retired"
        cards = [cross_cutting, gcc_domain, retired_cross_cutting]
        intents = [
            mapped_intent("hgcc:10:cross", [cross_cutting["id"]]),
            mapped_intent("hgcc:11:domain", [gcc_domain["id"]]),
            mapped_intent("hgcc:12:retired", [retired_cross_cutting["id"]]),
        ]

        targets = select_audit_targets(
            intents,
            cards,
            singleton_ids=set(),
            seed="active-cross-cutting-only",
            sample_size=0,
            minimum_sample_floor=0,
        )

        experience_targets = [
            target for target in targets if target["target_kind"] == "experience"
        ]
        self.assertEqual(
            ["experience:HG-EXP-ACTIVE-CROSS"],
            [target["target_id"] for target in experience_targets],
        )
        self.assertEqual(["broad_generality"], experience_targets[0]["reasons"])

    def test_selection_can_audit_an_explicit_experience_set_without_sampling(self) -> None:
        from scripts.review_experience_audit import select_audit_targets

        targets = select_audit_targets(
            self.intents,
            [self.normal, self.broad, self.conflicted],
            singleton_ids=set(),
            seed="explicit-recuration-audit",
            required_experience_ids=[self.normal["id"], self.broad["id"]],
        )

        by_id = {target["target_id"]: target for target in targets}
        self.assertEqual(
            {
                "experience:HG-EXP-NORMAL",
                "experience:HG-EXP-BROAD",
                "intent:hgcc:4:unresolvable",
            },
            set(by_id),
        )
        self.assertEqual(
            ["explicit_recuration_audit"],
            by_id["experience:HG-EXP-NORMAL"]["reasons"],
        )

    def test_selection_rejects_pending_intents_instead_of_omitting_them(self) -> None:
        from scripts.review_experience_audit import AuditError, select_audit_targets

        pending = {
            **self.intents[0],
            "disposition": "ambiguous_pending_context",
            "experience_ids": [],
        }

        with self.assertRaisesRegex(AuditError, "pending"):
            select_audit_targets(
                [pending],
                [self.normal],
                singleton_ids=set(),
                seed="pending-intent",
                sample_size=0,
                minimum_sample_floor=0,
            )

    def test_selection_samples_at_least_ten_percent_of_remaining_mapped_intents(self) -> None:
        from scripts.review_experience_audit import select_audit_targets

        cards = []
        intents = []
        for index in range(40):
            card = active_experience(
                f"HG-EXP-SAMPLE-{index:02d}",
                generality="case_specific",
                source_intents=[f"hgcc:{1000 + index}:root"],
            )
            cards.append(card)
            intents.append(
                mapped_intent(
                    f"hgcc:{1000 + index}:root",
                    [card["id"]],
                    change_number=1000 + index,
                    root_id="root",
                )
            )

        targets = select_audit_targets(
            intents,
            cards,
            singleton_ids=set(),
            seed="ten-percent-seed",
            sample_size=1,
            minimum_sample_floor=0,
        )
        padded_seed_targets = select_audit_targets(
            intents,
            cards,
            singleton_ids=set(),
            seed="  ten-percent-seed  ",
            sample_size=1,
            minimum_sample_floor=0,
        )

        self.assertEqual(4, len(targets))
        self.assertEqual({"mapped_intent"}, {target["target_kind"] for target in targets})
        self.assertEqual(targets, padded_seed_targets)

    def test_selection_covers_every_marginal_value_before_seeded_fill(self) -> None:
        from scripts.review_experience_audit import select_audit_targets

        cards = []
        intents = []
        for index in range(301):
            project = "hgcc-plugin" if index == 300 else "hgcc"
            intent_id = f"{project}:{3000 + index}:root"
            card = active_experience(
                f"HG-EXP-MARGINAL-{index:03d}",
                source_intents=[intent_id],
            )
            card["category"] = f"category-{index:03d}"
            cards.append(card)
            intents.append(
                mapped_intent(
                    intent_id,
                    [card["id"]],
                    change_number=3000 + index,
                    root_id="root",
                )
            )

        targets = select_audit_targets(
            intents,
            cards,
            singleton_ids=set(),
            seed="seed-176",
            sample_size=300,
        )

        self.assertEqual(301, len(targets))
        self.assertEqual(
            {"hgcc", "hgcc-plugin"},
            {target["record_id"].split(":", 1)[0] for target in targets},
        )
        self.assertEqual(
            {card["category"] for card in cards},
            {
                cards[int(target["record_id"].split(":")[1]) - 3000]["category"]
                for target in targets
            },
        )

    def test_selection_enforces_three_hundred_target_production_floor(self) -> None:
        from scripts.review_experience_audit import select_audit_targets

        cards = []
        intents = []
        for index in range(400):
            intent_id = f"hgcc:{2000 + index}:root"
            card = active_experience(
                f"HG-EXP-FLOOR-{index:03d}",
                generality="case_specific",
                source_intents=[intent_id],
            )
            cards.append(card)
            intents.append(
                mapped_intent(
                    intent_id,
                    [card["id"]],
                    change_number=2000 + index,
                    root_id="root",
                )
            )

        targets = select_audit_targets(
            intents,
            cards,
            singleton_ids=set(),
            seed="production-floor-seed",
            sample_size=1,
        )

        self.assertEqual(300, len(targets))

    def test_outcome_stratum_uses_structured_prefix_not_narrative_words(self) -> None:
        from scripts.review_experience_audit import (
            _mapped_intent_stratum,
            _outcome_signal,
        )

        self.assertEqual(
            "accepted_acknowledged",
            _outcome_signal(
                {
                    "outcome": (
                        "accepted_acknowledged: The fix now rejects invalid values "
                        "and the reviewer marked the thread done."
                    )
                }
            ),
        )
        self.assertEqual(
            "declined",
            _outcome_signal({"outcome": "declined: The author did not apply it."}),
        )
        self.assertEqual(
            "uncertain",
            _outcome_signal({"outcome": "uncertain: No result was observable."}),
        )
        self.assertEqual(
            "other",
            _outcome_signal({"outcome": "The implementation rejects invalid values."}),
        )
        intent = dict(self.intents[0])
        intent["outcome"] = "The implementation rejects invalid values."
        self.assertIn(
            "|resolved_without_reply|",
            _mapped_intent_stratum(
                intent,
                {self.normal["id"]: self.normal},
                structured_outcome="resolved_without_reply",
            ),
        )

    def test_verification_index_accepts_string_limitations_and_candidate_scoped_ids(self) -> None:
        from scripts.build_review_knowledge import _digest_value
        from scripts.review_experience_audit import AuditError, _verification_index

        shared_id = "gccwiki:review-checklist"
        verification = {
            "schema_version": 1,
            "cutoff": "2026-05-01T00:00:00Z",
            "verified_on": "2026-05-01",
            "candidate_set_digest": "a" * 64,
            "upstream_gcc": {},
            "gccwiki": {},
            "candidate_evidence": [
                {
                    "candidate_id": "CAND-ONE",
                    "current_source": [{"evidence_id": "source:one"}],
                    "authoritative_sources": [
                        {"evidence_id": shared_id, "matched_signals": ["one"]}
                    ],
                    "limitations": ["no_exact_upstream_gcc_api_hit"],
                },
                {
                    "candidate_id": "CAND-TWO",
                    "current_source": [{"evidence_id": "source:two"}],
                    "authoritative_sources": [
                        {"evidence_id": shared_id, "matched_signals": ["two"]}
                    ],
                    "limitations": ["no_matching_gccwiki_page"],
                },
            ],
        }
        verification["evidence_digest"] = _digest_value(verification)

        by_candidate = _verification_index(
            verification, candidate_set_digest="a" * 64
        )

        self.assertEqual({"CAND-ONE", "CAND-TWO"}, set(by_candidate))
        self.assertEqual(
            ["no_exact_upstream_gcc_api_hit"],
            by_candidate["CAND-ONE"]["limitations"],
        )
        self.assertNotEqual(
            by_candidate["CAND-ONE"]["authoritative_sources"][0],
            by_candidate["CAND-TWO"]["authoritative_sources"][0],
        )

        tampered = json.loads(json.dumps(verification))
        tampered["candidate_evidence"][0]["limitations"] = []
        with self.assertRaisesRegex(AuditError, "digest mismatch"):
            _verification_index(tampered, candidate_set_digest="a" * 64)

    def test_audit_output_requires_exact_coverage_and_consistent_disposition(self) -> None:
        from scripts.review_experience_audit import (
            AuditError,
            validate_audit_output,
        )

        batch = {
            "schema_version": 1,
            "batch_id": "audit-0001",
            "session_id": "session-a",
            "targets": [
                {
                    "target_id": "experience:HG-EXP-NORMAL",
                    "target_kind": "experience",
                },
                {
                    "target_id": "intent:hgcc:4:unresolvable",
                    "target_kind": "unresolvable_intent",
                },
            ],
        }
        output = {
            "audits": [
                {
                    "target_id": target["target_id"],
                    "source_agreement": "pass",
                    "intent_quality": "pass",
                    "scope_quality": "pass",
                    "fabricated_evidence": [],
                    "disposition": "accept",
                    "issues": [],
                    "rationale": "The judgment is fully supported by the supplied source.",
                }
                for target in batch["targets"]
            ]
        }

        self.assertEqual(output["audits"], validate_audit_output(batch, output))
        with self.assertRaisesRegex(AuditError, "coverage"):
            validate_audit_output(batch, {"audits": output["audits"][:1]})
        invalid = {"audits": [dict(item) for item in output["audits"]]}
        invalid["audits"][0]["fabricated_evidence"] = ["invented:path"]
        with self.assertRaisesRegex(AuditError, "cannot accept"):
            validate_audit_output(batch, invalid)
        invalid_scope = {"audits": [dict(item) for item in output["audits"]]}
        invalid_scope["audits"][0]["scope_quality"] = "not_applicable"
        with self.assertRaisesRegex(AuditError, "not_applicable"):
            validate_audit_output(batch, invalid_scope)

        clean_recurate = {"audits": [dict(item) for item in output["audits"]]}
        clean_recurate["audits"][0]["disposition"] = "recurate"
        with self.assertRaisesRegex(AuditError, "disposition"):
            validate_audit_output(batch, clean_recurate)

        failed_manual = {"audits": [dict(item) for item in output["audits"]]}
        failed_manual["audits"][0].update(
            {
                "source_agreement": "fail",
                "fabricated_evidence": ["An unsupported claim was introduced."],
                "disposition": "manual_review",
            }
        )
        with self.assertRaisesRegex(AuditError, "disposition"):
            validate_audit_output(batch, failed_manual)

        uncertain_manual = {"audits": [dict(item) for item in output["audits"]]}
        uncertain_manual["audits"][0].update(
            {
                "source_agreement": "uncertain",
                "intent_quality": "uncertain",
                "scope_quality": "uncertain",
                "disposition": "manual_review",
            }
        )
        self.assertEqual(
            uncertain_manual["audits"],
            validate_audit_output(batch, uncertain_manual),
        )

    def test_audit_output_rejects_private_source_text_and_identifiers(self) -> None:
        from scripts.review_experience_audit import AuditError, validate_audit_output

        batch = {
            "targets": [
                {
                    "target_id": "experience:HG-EXP-PRIVATE",
                    "target_kind": "experience",
                    "source_intents": [
                        {
                            "intent_id": "hgcc:123:private-root",
                            "root_id": "private-root",
                            "change_number": 123,
                        }
                    ],
                    "contexts": [
                        {
                            "sources": [
                                {
                                    "root_id": "private-root",
                                    "comments": [
                                        {
                                            "message": (
                                                "Use exact_secret_helper before the unsafe "
                                                "conversion in this path."
                                            )
                                        }
                                    ],
                                }
                            ],
                            "payload": {"content": [{"b": ["secret_call (arg);"]}]},
                        }
                    ],
                }
            ]
        }
        verdict = {
            "target_id": "experience:HG-EXP-PRIVATE",
            "source_agreement": "pass",
            "intent_quality": "pass",
            "scope_quality": "pass",
            "fabricated_evidence": [],
            "disposition": "accept",
            "issues": [],
            "rationale": "Use exact_secret_helper before the unsafe conversion in this path.",
        }
        with self.assertRaisesRegex(AuditError, "private source text"):
            validate_audit_output(batch, {"audits": [verdict]})

        identifier = dict(verdict)
        identifier["rationale"] = "The private-root discussion supports this judgment."
        with self.assertRaisesRegex(AuditError, "private identifier"):
            validate_audit_output(batch, {"audits": [identifier]})

    def test_audit_output_rejects_short_verbatim_source_fragments(self) -> None:
        from scripts.review_experience_audit import AuditError, validate_audit_output

        batch = {
            "targets": [
                {
                    "target_id": "experience:HG-EXP-SHORT",
                    "target_kind": "experience",
                    "contexts": [
                        {
                            "sources": [{"comments": [{"message": "check it"}]}],
                            "payload": {"content": ["foo();"]},
                        }
                    ],
                }
            ]
        }
        verdict = {
            "target_id": "experience:HG-EXP-SHORT",
            "source_agreement": "pass",
            "intent_quality": "pass",
            "scope_quality": "pass",
            "fabricated_evidence": [],
            "disposition": "accept",
            "issues": [],
            "rationale": "foo();",
        }

        with self.assertRaisesRegex(AuditError, "private source text"):
            validate_audit_output(batch, {"audits": [verdict]})

    def test_audit_output_rejects_partial_private_word_sequences(self) -> None:
        from scripts.review_experience_audit import AuditError, validate_audit_output

        batch = {
            "targets": [
                {
                    "target_id": "experience:HG-EXP-PARTIAL-WORDS",
                    "target_kind": "experience",
                    "contexts": [
                        {
                            "sources": [
                                {
                                    "comments": [
                                        {
                                            "message": (
                                                "Please replace this fragile pattern before "
                                                "the conversion is performed."
                                            )
                                        }
                                    ]
                                }
                            ]
                        }
                    ],
                }
            ]
        }
        verdict = {
            "target_id": "experience:HG-EXP-PARTIAL-WORDS",
            "source_agreement": "pass",
            "intent_quality": "pass",
            "scope_quality": "pass",
            "fabricated_evidence": [],
            "disposition": "accept",
            "issues": ["replace this fragile pattern"],
            "rationale": "The source supports the bounded judgment.",
        }

        with self.assertRaisesRegex(AuditError, "private source text"):
            validate_audit_output(batch, {"audits": [verdict]})

    def test_audit_output_rejects_punctuation_stripped_private_prose(self) -> None:
        from scripts.review_experience_audit import AuditError, validate_audit_output

        batch = {
            "targets": [
                {
                    "target_id": "experience:HG-EXP-PUNCTUATION-PROSE",
                    "target_kind": "experience",
                    "contexts": [
                        {
                            "sources": [
                                {
                                    "comments": [
                                        {
                                            "message": (
                                                "Check ownership/lifetime before returning."
                                            )
                                        }
                                    ]
                                }
                            ]
                        }
                    ],
                }
            ]
        }
        verdict = {
            "target_id": "experience:HG-EXP-PUNCTUATION-PROSE",
            "source_agreement": "pass",
            "intent_quality": "pass",
            "scope_quality": "pass",
            "fabricated_evidence": [],
            "disposition": "accept",
            "issues": [],
            "rationale": "Check ownership lifetime before returning",
        }

        with self.assertRaisesRegex(AuditError, "private source text"):
            validate_audit_output(batch, {"audits": [verdict]})

    def test_audit_output_rejects_partial_private_cjk_text(self) -> None:
        from scripts.review_experience_audit import AuditError, validate_audit_output

        batch = {
            "targets": [
                {
                    "target_id": "experience:HG-EXP-PARTIAL-CJK",
                    "target_kind": "experience",
                    "contexts": [
                        {
                            "sources": [
                                {
                                    "comments": [
                                        {
                                            "message": (
                                                "请在转换之前验证这个条件并保留所有异常路径上的原始行为"
                                            )
                                        }
                                    ]
                                }
                            ]
                        }
                    ],
                }
            ]
        }
        verdict = {
            "target_id": "experience:HG-EXP-PARTIAL-CJK",
            "source_agreement": "pass",
            "intent_quality": "pass",
            "scope_quality": "pass",
            "fabricated_evidence": [],
            "disposition": "accept",
            "issues": ["验证这个条件并保留所有异常路径"],
            "rationale": "The source supports the bounded judgment.",
        }

        with self.assertRaisesRegex(AuditError, "private source text"):
            validate_audit_output(batch, {"audits": [verdict]})

    def test_audit_output_rejects_verification_source_excerpt(self) -> None:
        from scripts.review_experience_audit import AuditError, validate_audit_output

        batch = {
            "targets": [
                {
                    "target_id": "experience:HG-EXP-VERIFICATION",
                    "target_kind": "experience",
                    "contexts": [],
                    "verification_evidence": [
                        {
                            "current_source": [
                                {
                                    "evidence_id": "upstream-gcc:source-hit",
                                    "excerpt": (
                                        "41: if (ready)\n"
                                        "42:   secret_internal_call (arg);\n"
                                        "43: return result;"
                                    ),
                                }
                            ],
                            "authoritative_sources": [],
                        }
                    ],
                }
            ]
        }
        verdict = {
            "target_id": "experience:HG-EXP-VERIFICATION",
            "source_agreement": "pass",
            "intent_quality": "pass",
            "scope_quality": "pass",
            "fabricated_evidence": [],
            "disposition": "accept",
            "issues": [],
            "rationale": "The evidence executes secret_internal_call (arg); here.",
        }

        with self.assertRaisesRegex(AuditError, "private source text"):
            validate_audit_output(batch, {"audits": [verdict]})

    def test_audit_output_rejects_punctuation_changed_private_code_identifier(self) -> None:
        from scripts.review_experience_audit import AuditError, validate_audit_output

        batch = {
            "targets": [
                {
                    "target_id": "experience:HG-EXP-CODE-TOKEN",
                    "target_kind": "experience",
                    "contexts": [
                        {
                            "sources": [],
                            "payload": {
                                "content": [{"b": ["secret_internal_call (arg);"]}]
                            },
                        }
                    ],
                }
            ]
        }
        verdict = {
            "target_id": "experience:HG-EXP-CODE-TOKEN",
            "source_agreement": "pass",
            "intent_quality": "pass",
            "scope_quality": "pass",
            "fabricated_evidence": [],
            "disposition": "accept",
            "issues": [],
            "rationale": "The evidence calls secret_internal_call(arg) here.",
        }

        with self.assertRaisesRegex(AuditError, "private source text"):
            validate_audit_output(batch, {"audits": [verdict]})

    def test_audit_output_rejects_private_code_identifier_from_multiword_comment(self) -> None:
        from scripts.review_experience_audit import AuditError, validate_audit_output

        batch = {
            "targets": [
                {
                    "target_id": "experience:HG-EXP-COMMENT-CODE",
                    "target_kind": "experience",
                    "contexts": [
                        {
                            "sources": [
                                {
                                    "comments": [
                                        {
                                            "message": (
                                                "Please use exact_secret_helper before "
                                                "converting this value."
                                            )
                                        }
                                    ]
                                }
                            ]
                        }
                    ],
                }
            ]
        }
        verdict = {
            "target_id": "experience:HG-EXP-COMMENT-CODE",
            "source_agreement": "pass",
            "intent_quality": "pass",
            "scope_quality": "pass",
            "fabricated_evidence": [],
            "disposition": "accept",
            "issues": [],
            "rationale": "The exact_secret_helper requirement is supported.",
        }

        with self.assertRaisesRegex(AuditError, "private source text"):
            validate_audit_output(batch, {"audits": [verdict]})

    def test_audit_output_allows_generic_long_word_from_code_like_context(self) -> None:
        from scripts.review_experience_audit import validate_audit_output

        batch = {
            "targets": [
                {
                    "target_id": "experience:HG-EXP-GENERIC-WORD",
                    "target_kind": "experience",
                    "contexts": [
                        {
                            "sources": [],
                            "payload": {
                                "content": ["if (ready) perform transformation;"]
                            },
                        }
                    ],
                }
            ]
        }
        verdict = {
            "target_id": "experience:HG-EXP-GENERIC-WORD",
            "source_agreement": "pass",
            "intent_quality": "pass",
            "scope_quality": "pass",
            "fabricated_evidence": [],
            "disposition": "accept",
            "issues": [],
            "rationale": "The evidence supports the bounded transformation judgment.",
        }

        self.assertEqual(
            [verdict],
            validate_audit_output(batch, {"audits": [verdict]}),
        )

    def test_audit_output_allows_generic_two_word_engineering_term(self) -> None:
        from scripts.review_experience_audit import validate_audit_output

        batch = {
            "targets": [
                {
                    "target_id": "experience:HG-EXP-GENERIC-TERM",
                    "target_kind": "experience",
                    "contexts": [
                        {
                            "sources": [
                                {
                                    "comments": [
                                        {
                                            "message": (
                                                "The caller establishes an ownership "
                                                "contract before release."
                                            )
                                        }
                                    ]
                                }
                            ]
                        }
                    ],
                }
            ]
        }
        verdict = {
            "target_id": "experience:HG-EXP-GENERIC-TERM",
            "source_agreement": "pass",
            "intent_quality": "pass",
            "scope_quality": "pass",
            "fabricated_evidence": [],
            "disposition": "accept",
            "issues": [],
            "rationale": "The ownership contract is supported by the evidence.",
        }

        self.assertEqual(
            [verdict],
            validate_audit_output(batch, {"audits": [verdict]}),
        )

    def test_audit_output_allows_short_generic_line_fragment(self) -> None:
        from scripts.review_experience_audit import validate_audit_output

        batch = {
            "targets": [
                {
                    "target_id": "experience:HG-EXP-GENERIC-FRAGMENT",
                    "target_kind": "experience",
                    "contexts": [
                        {
                            "sources": [],
                            "payload": {"content": ["scope and"]},
                        }
                    ],
                }
            ]
        }
        verdict = {
            "target_id": "experience:HG-EXP-GENERIC-FRAGMENT",
            "source_agreement": "pass",
            "intent_quality": "pass",
            "scope_quality": "pass",
            "fabricated_evidence": [],
            "disposition": "accept",
            "issues": [],
            "rationale": "The scope and enforcement remain bounded.",
        }

        self.assertEqual(
            [verdict],
            validate_audit_output(batch, {"audits": [verdict]}),
        )

    def test_audit_output_allows_identifier_already_published_in_experience(self) -> None:
        from scripts.review_experience_audit import validate_audit_output

        batch = {
            "targets": [
                {
                    "target_id": "experience:HG-EXP-PUBLISHED-IDENTIFIER",
                    "target_kind": "experience",
                    "experience": {
                        "id": "HG-EXP-PUBLISHED-IDENTIFIER",
                        "checks": ["Compare the summary with the ChangeLog entry."],
                    },
                    "contexts": [
                        {
                            "sources": [],
                            "payload": {"content": ["Update ChangeLog entry"]},
                        }
                    ],
                }
            ]
        }
        verdict = {
            "target_id": "experience:HG-EXP-PUBLISHED-IDENTIFIER",
            "source_agreement": "pass",
            "intent_quality": "pass",
            "scope_quality": "overbroad",
            "fabricated_evidence": [],
            "disposition": "recurate",
            "issues": ["The ChangeLog comparison is not supported by the source."],
            "rationale": "The reusable judgment otherwise preserves the reviewer intent.",
        }

        self.assertEqual(
            [verdict],
            validate_audit_output(batch, {"audits": [verdict]}),
        )

    def test_audit_output_rejects_private_text_from_another_batch_target(self) -> None:
        from scripts.review_experience_audit import AuditError, validate_audit_output

        batch = {
            "targets": [
                {
                    "target_id": "experience:HG-EXP-FIRST",
                    "target_kind": "experience",
                    "contexts": [
                        {
                            "sources": [
                                {"comments": [{"message": "privatealpha"}]}
                            ]
                        }
                    ],
                },
                {
                    "target_id": "experience:HG-EXP-SECOND",
                    "target_kind": "experience",
                    "contexts": [
                        {
                            "sources": [
                                {"comments": [{"message": "privatebeta"}]}
                            ]
                        }
                    ],
                },
            ]
        }
        verdicts = [
            {
                "target_id": "experience:HG-EXP-FIRST",
                "source_agreement": "pass",
                "intent_quality": "pass",
                "scope_quality": "pass",
                "fabricated_evidence": [],
                "disposition": "accept",
                "issues": [],
                "rationale": "The source supports the bounded judgment.",
            },
            {
                "target_id": "experience:HG-EXP-SECOND",
                "source_agreement": "pass",
                "intent_quality": "pass",
                "scope_quality": "pass",
                "fabricated_evidence": [],
                "disposition": "accept",
                "issues": [],
                "rationale": "The source repeats privatealpha.",
            },
        ]

        with self.assertRaisesRegex(AuditError, "private source text"):
            validate_audit_output(batch, {"audits": verdicts})

    def test_audit_output_rejects_private_comment_tokens_and_embedded_email(self) -> None:
        from scripts.review_experience_audit import AuditError, validate_audit_output

        batch = {
            "targets": [
                {
                    "target_id": "experience:HG-EXP-TOKENS",
                    "target_kind": "experience",
                    "contexts": [
                        {
                            "sources": [
                                {"comments": [{"message": "privateword"}]}
                            ],
                            "payload": {
                                "header": "Author: Private Person <private@example.com>"
                            },
                        }
                    ],
                }
            ]
        }
        verdict = {
            "target_id": "experience:HG-EXP-TOKENS",
            "source_agreement": "pass",
            "intent_quality": "pass",
            "scope_quality": "pass",
            "fabricated_evidence": [],
            "disposition": "accept",
            "issues": [],
            "rationale": "The source repeats privateword without explanation.",
        }
        with self.assertRaisesRegex(AuditError, "private source text"):
            validate_audit_output(batch, {"audits": [verdict]})

        verdict["rationale"] = "The record identifies private@example.com as the author."
        with self.assertRaisesRegex(AuditError, "private identifier"):
            validate_audit_output(batch, {"audits": [verdict]})

    def test_two_session_score_enforces_source_and_fabrication_thresholds(self) -> None:
        from scripts.review_experience_audit import score_audit_sessions

        target_ids = [f"experience:HG-EXP-{index}" for index in range(20)]

        def records(*, fail: int = 0, fabricated: int = 0) -> list[dict[str, object]]:
            result = []
            for index, target_id in enumerate(target_ids):
                result.append(
                    {
                        "target_id": target_id,
                        "source_agreement": "fail" if index < fail else "pass",
                        "intent_quality": "pass",
                        "scope_quality": "pass",
                        "fabricated_evidence": (
                            ["invented:evidence"] if index < fabricated else []
                        ),
                        "disposition": "recurate" if index < max(fail, fabricated) else "accept",
                    }
                )
            return result

        passing = score_audit_sessions(
            target_ids,
            {"session-a": records(fail=1), "session-b": records()},
            minimum_source_agreement=0.95,
        )
        self.assertFalse(passing["accepted"])
        self.assertTrue(all(session["accepted"] for session in passing["sessions"]))
        self.assertEqual([target_ids[0]], passing["recurate_target_ids"])

        fully_passing = score_audit_sessions(
            target_ids,
            {"session-a": records(), "session-b": records()},
            minimum_source_agreement=0.95,
        )
        self.assertTrue(fully_passing["accepted"])

        failing = score_audit_sessions(
            target_ids,
            {"session-a": records(fabricated=1), "session-b": records()},
            minimum_source_agreement=0.95,
        )
        self.assertFalse(failing["accepted"])
        self.assertEqual(1, failing["fabricated_evidence_count"])

        distorted = records()
        distorted[0]["intent_quality"] = "distorted"
        distorted[0]["disposition"] = "recurate"
        invalid_quality = score_audit_sessions(
            target_ids,
            {"session-a": distorted, "session-b": records()},
            minimum_source_agreement=0.95,
        )
        self.assertFalse(invalid_quality["accepted"])
        self.assertEqual([target_ids[0]], invalid_quality["recurate_target_ids"])

        manual = records()
        manual[0].update(
            {
                "source_agreement": "uncertain",
                "intent_quality": "uncertain",
                "scope_quality": "uncertain",
                "disposition": "manual_review",
            }
        )
        manual_review = score_audit_sessions(
            target_ids,
            {"session-a": manual, "session-b": records()},
            minimum_source_agreement=0.95,
        )
        self.assertFalse(manual_review["accepted"])
        self.assertEqual([], manual_review["recurate_target_ids"])
        self.assertEqual([target_ids[0]], manual_review["manual_review_target_ids"])

    def test_audit_runtime_binds_raw_context_lineage_and_cited_evidence(self) -> None:
        from scripts.review_experience_audit import (
            prepare_audit_runtime,
            select_audit_targets,
        )

        intent = self.intents[0]
        card = self.normal
        draft = dict(card)
        draft["id"] = "DRAFT-CARD:CAND-0000000000000001:1"
        draft["status"] = "draft"
        group = {
            "canonical_id": card["id"],
            "draft_card_ids": [draft["id"]],
            "requires_merge": False,
        }
        targets = select_audit_targets(
            [intent],
            [card],
            singleton_ids=set(),
            seed="runtime-seed",
            sample_size=1,
        )
        verification = self._verification(
            "CAND-0000000000000001",
            current_source=[
                {
                    "evidence_id": "gcc/tree-ssa.cc",
                    "kind": "source_hit",
                    "excerpt": "current source excerpt",
                }
            ],
            authoritative_sources=[
                {
                    "evidence_id": "gccint-analysis-ssa",
                    "kind": "gccwiki_page",
                    "excerpt": "authoritative excerpt",
                }
            ],
        )

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            context_ref = Path(intent["context_ref"])
            context_path = root / context_ref
            context_path.parent.mkdir(parents=True)
            context_path.write_text(
                json.dumps(
                    {
                        "project": "hgcc",
                        "change_number": 1,
                        "patch_set": 1,
                        "file": "gcc/tree-ssa.cc",
                        "sources": [
                            {
                                "root_id": intent["root_id"],
                                "resolved": True,
                                "comments": [
                                    {
                                        "id": intent["root_id"],
                                        "message": "Check the SSA definition shape.",
                                    }
                                ],
                            }
                        ],
                        "payload": {"content": [{"b": ["gimple *stmt;"]}]},
                        "source_digest": "a" * 64,
                    }
                ),
                encoding="utf-8",
            )
            output = root / ".humanize" / "gerrit-review-curation" / "runtime"
            manifest = prepare_audit_runtime(
                targets=targets,
                intents=[intent],
                experiences=[card],
                groups=[group],
                draft_cards=[draft],
                source_root=root,
                verification_evidence=verification,
                session_id="session-a",
                session_seed="seed-a",
                output_dir=output,
                max_targets=1,
            )

            self.assertEqual(1, manifest["target_count"])
            batch = json.loads(
                (output / manifest["batches"][0]["path"]).read_text(encoding="utf-8")
            )
            evidence = batch["targets"][0]
            self.assertEqual(
                "Check the SSA definition shape.",
                evidence["contexts"][0]["sources"][0]["comments"][0]["message"],
            )
            mapped = evidence["mapped_experiences"][0]
            self.assertEqual([draft["id"]], mapped["lineage"]["draft_card_ids"])
            self.assertEqual(
                {"gcc/tree-ssa.cc", "gccint-analysis-ssa"},
                {
                    item["evidence_id"]
                    for candidate in mapped["verification_evidence"]
                    for field in ("current_source", "authoritative_sources")
                    for item in candidate[field]
                },
            )

    def test_target_evidence_preserves_all_roots_sharing_one_context(self) -> None:
        from scripts.review_experience_audit import _target_evidence

        first = dict(self.intents[0])
        second = dict(self.intents[0])
        second["intent_id"] = "hgcc:1:second-root"
        second["root_id"] = "second-root"
        card = dict(self.normal)
        card["source_intents"] = [first["intent_id"], second["intent_id"]]
        draft = dict(card)
        draft["id"] = "DRAFT-CARD:CAND-SHARED:1"
        draft["status"] = "draft"
        group = {
            "canonical_id": card["id"],
            "draft_card_ids": [draft["id"]],
            "requires_merge": False,
        }

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            context_path = root / first["context_ref"]
            context_path.parent.mkdir(parents=True)
            context_path.write_text(
                json.dumps(
                    {
                        "project": "hgcc",
                        "change_number": 1,
                        "patch_set": 1,
                        "file": "gcc/tree-ssa.cc",
                        "sources": [
                            {
                                "root_id": first["root_id"],
                                "comments": [{"message": "First thread."}],
                            },
                            {
                                "root_id": second["root_id"],
                                "comments": [{"message": "Second thread."}],
                            },
                        ],
                        "payload": {"content": [{"b": ["stmt one", "stmt two"]}]},
                    }
                ),
                encoding="utf-8",
            )
            target = _target_evidence(
                {
                    "target_id": f"experience:{card['id']}",
                    "target_kind": "experience",
                    "record_id": card["id"],
                },
                intents_by_id={first["intent_id"]: first, second["intent_id"]: second},
                experiences_by_id={card["id"]: card},
                groups_by_id={card["id"]: group},
                drafts_by_id={draft["id"]: draft},
                source_root=root,
                verification_by_candidate={
                    "CAND-SHARED": {
                        "candidate_id": "CAND-SHARED",
                        "current_source": [
                            {"evidence_id": "gcc/tree-ssa.cc"}
                        ],
                        "authoritative_sources": [
                            {"evidence_id": "gccint-analysis-ssa"}
                        ],
                        "limitations": [],
                    }
                },
            )

        self.assertEqual(1, len(target["contexts"]))
        self.assertEqual(
            {first["root_id"], second["root_id"]},
            {source["root_id"] for source in target["contexts"][0]["sources"]},
        )

    def test_target_evidence_preserves_source_views_for_shared_curation_context(self) -> None:
        from scripts.review_experience_audit import _target_evidence

        first = dict(self.intents[0])
        second = dict(first)
        second["intent_id"] = "hgcc:1:second-root"
        second["root_id"] = "second-root"
        card = dict(self.normal)
        card["source_intents"] = [first["intent_id"], second["intent_id"]]
        draft = dict(card)
        draft["id"] = "DRAFT-CARD:CAND-SHARED-CURATION:1"
        draft["status"] = "draft"
        group = {
            "canonical_id": card["id"],
            "draft_card_ids": [draft["id"]],
            "requires_merge": False,
        }

        def curation_source(
            intent: dict[str, object], source_digest: str, antecedent: str
        ) -> dict[str, object]:
            return {
                "schema_version": 1,
                "source_id": intent["intent_id"],
                "source_digest": source_digest,
                "root_id": intent["root_id"],
                "context_ref": intent["context_ref"],
                "context_kind": "file_diff",
                "project": intent["project"],
                "change_number": intent["change_number"],
                "patch_set": intent["patch_set"],
                "file": intent["file"],
                "line": intent["line"],
                "source_kind": intent["source_kind"],
                "comments": [{"message": f"Review {intent['root_id']}."}],
                "context": {
                    "related_review_roots": [
                        {
                            "root_id": antecedent,
                            "comments": [{"message": f"Antecedent {antecedent}."}],
                        }
                    ],
                    "review_event_roots": [],
                },
            }

        target = _target_evidence(
            {
                "target_id": f"experience:{card['id']}",
                "target_kind": "experience",
                "record_id": card["id"],
            },
            intents_by_id={first["intent_id"]: first, second["intent_id"]: second},
            experiences_by_id={card["id"]: card},
            groups_by_id={card["id"]: group},
            drafts_by_id={draft["id"]: draft},
            source_root=Path("."),
            curation_sources_by_id={
                first["intent_id"]: curation_source(first, "1" * 64, "first-prior"),
                second["intent_id"]: curation_source(
                    second, "2" * 64, "second-prior"
                ),
            },
            verification_by_candidate={
                "CAND-SHARED-CURATION": {
                    "candidate_id": "CAND-SHARED-CURATION",
                    "current_source": [{"evidence_id": "gcc/tree-ssa.cc"}],
                    "authoritative_sources": [
                        {"evidence_id": "gccint-analysis-ssa"}
                    ],
                    "limitations": [],
                }
            },
        )

        self.assertEqual(2, len(target["contexts"]))
        self.assertEqual(
            {first["root_id"], second["root_id"]},
            {
                context["sources"][0]["root_id"]
                for context in target["contexts"]
            },
        )
        self.assertEqual(
            {"1" * 64, "2" * 64},
            {context["curation_source_digest"] for context in target["contexts"]},
        )

    def test_target_evidence_preserves_shorthand_curation_antecedents(self) -> None:
        from scripts.review_experience_audit import _target_evidence

        intent = dict(self.intents[0])
        card = dict(self.normal)
        draft = dict(card)
        draft["id"] = "DRAFT-CARD:CAND-SHORTHAND:1"
        draft["status"] = "draft"
        group = {
            "canonical_id": card["id"],
            "draft_card_ids": [draft["id"]],
            "requires_merge": False,
        }
        curation_source = {
            "source_id": intent["intent_id"],
            "root_id": intent["root_id"],
            "context_ref": intent["context_ref"],
            "project": intent["project"],
            "change_number": intent["change_number"],
            "patch_set": intent["patch_set"],
            "file": intent["file"],
            "line": intent["line"],
            "source_kind": intent["source_kind"],
            "outcome": "accepted_acknowledged",
            "comments": [{"message": "ditto?"}],
            "context": {
                "related_review_roots": [
                    {
                        "root_id": "antecedent-root",
                        "comments": [
                            {"message": "Use the width required by the operation."}
                        ],
                    }
                ],
                "review_event_roots": [],
            },
        }

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            context_path = root / intent["context_ref"]
            context_path.parent.mkdir(parents=True)
            context_path.write_text(
                json.dumps(
                    {
                        "project": intent["project"],
                        "change_number": intent["change_number"],
                        "patch_set": intent["patch_set"],
                        "file": intent["file"],
                        "sources": [
                            {
                                "root_id": intent["root_id"],
                                "comments": [{"message": "ditto?"}],
                            }
                        ],
                        "payload": {"content": [{"b": ["operation (); "]}]},
                    }
                ),
                encoding="utf-8",
            )
            target = _target_evidence(
                {
                    "target_id": f"experience:{card['id']}",
                    "target_kind": "experience",
                    "record_id": card["id"],
                },
                intents_by_id={intent["intent_id"]: intent},
                experiences_by_id={card["id"]: card},
                groups_by_id={card["id"]: group},
                drafts_by_id={draft["id"]: draft},
                source_root=root,
                curation_sources_by_id={intent["intent_id"]: curation_source},
                verification_by_candidate={
                    "CAND-SHORTHAND": {
                        "candidate_id": "CAND-SHORTHAND",
                        "current_source": [{"evidence_id": "gcc/tree-ssa.cc"}],
                        "authoritative_sources": [
                            {"evidence_id": "gccint-analysis-ssa"}
                        ],
                        "limitations": [],
                    }
                },
            )

        self.assertEqual(
            "Use the width required by the operation.",
            target["contexts"][0]["curation_context"]["related_review_roots"][0][
                "comments"
            ][0]["message"],
        )
        self.assertNotIn("payload", target["contexts"][0])
        self.assertEqual(
            "ditto?",
            target["contexts"][0]["sources"][0]["comments"][0]["message"],
        )

    def test_conflicted_target_includes_linked_card_source_evidence(self) -> None:
        from scripts.review_experience_audit import _target_evidence

        first_intent = self.intents[0]
        second_intent = mapped_intent(
            "hgcc-plugin:2:conflict-peer",
            ["HG-EXP-CONFLICT-PEER"],
            change_number=2,
            root_id="conflict-peer",
        )
        first = dict(self.normal)
        first["status"] = "conflicted"
        first["conflicts"] = ["HG-EXP-CONFLICT-PEER"]
        second = active_experience(
            "HG-EXP-CONFLICT-PEER",
            source_intents=[second_intent["intent_id"]],
        )
        second["status"] = "conflicted"
        second["conflicts"] = [first["id"]]
        first_draft = dict(first)
        first_draft["id"] = "DRAFT-CARD:CAND-CONFLICT-A:1"
        first_draft["status"] = "draft"
        second_draft = dict(second)
        second_draft["id"] = "DRAFT-CARD:CAND-CONFLICT-B:1"
        second_draft["status"] = "draft"
        first_source = self._curation_source(first_intent)
        second_source = self._curation_source(second_intent)
        second_source["comments"] = [{"message": "Conflicting source evidence."}]

        target = _target_evidence(
            {
                "target_id": f"experience:{first['id']}",
                "target_kind": "experience",
                "record_id": first["id"],
            },
            intents_by_id={
                first_intent["intent_id"]: first_intent,
                second_intent["intent_id"]: second_intent,
            },
            experiences_by_id={first["id"]: first, second["id"]: second},
            groups_by_id={
                first["id"]: {
                    "canonical_id": first["id"],
                    "draft_card_ids": [first_draft["id"]],
                    "requires_merge": False,
                },
                second["id"]: {
                    "canonical_id": second["id"],
                    "draft_card_ids": [second_draft["id"]],
                    "requires_merge": False,
                },
            },
            drafts_by_id={
                first_draft["id"]: first_draft,
                second_draft["id"]: second_draft,
            },
            source_root=Path("."),
            curation_sources_by_id={
                first_intent["intent_id"]: first_source,
                second_intent["intent_id"]: second_source,
            },
            verification_by_candidate={
                candidate_id: {
                    "candidate_id": candidate_id,
                    "current_source": [{"evidence_id": "gcc/tree-ssa.cc"}],
                    "authoritative_sources": [
                        {"evidence_id": "gccint-analysis-ssa"}
                    ],
                    "limitations": [],
                }
                for candidate_id in ("CAND-CONFLICT-A", "CAND-CONFLICT-B")
            },
        )

        self.assertEqual(1, len(target["conflict_evidence"]))
        peer = target["conflict_evidence"][0]
        self.assertEqual(second["id"], peer["experience"]["id"])
        self.assertEqual(
            "Conflicting source evidence.",
            peer["contexts"][0]["sources"][0]["comments"][0]["message"],
        )

    def test_curation_context_binds_line_and_source_kind(self) -> None:
        from scripts.review_experience_audit import AuditError, _load_context

        intent = self.intents[0]
        for field, value in (("line", int(intent["line"]) + 1), ("source_kind", "patch_set_root")):
            with self.subTest(field=field):
                source = self._curation_source(intent)
                source[field] = value
                with self.assertRaisesRegex(AuditError, "frozen curation source"):
                    _load_context(
                        Path("."),
                        intent,
                        {str(intent["intent_id"]): source},
                    )

    def test_campaign_prepares_two_distinct_sessions_from_one_frozen_selection(self) -> None:
        from scripts.review_experience_audit import (
            _load_context,
            prepare_audit_campaign,
        )

        intent = self.intents[0]
        card = dict(self.normal)
        card["generality"] = "subsystem"
        draft = dict(card)
        draft["id"] = "DRAFT-CARD:CAND-0000000000000001:1"
        draft["status"] = "draft"
        group = {
            "canonical_id": card["id"],
            "draft_card_ids": [draft["id"]],
            "requires_merge": False,
        }
        verification = self._verification(
            "CAND-0000000000000001",
            current_source=[
                {
                    "evidence_id": "gcc/tree-ssa.cc",
                    "kind": "source_hit",
                    "excerpt": "current source excerpt",
                }
            ],
            authoritative_sources=[
                {
                    "evidence_id": "gccint-analysis-ssa",
                    "kind": "gccwiki_page",
                    "excerpt": "authoritative excerpt",
                }
            ],
        )

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            context_path = root / intent["context_ref"]
            context_path.parent.mkdir(parents=True)
            context_path.write_text(
                json.dumps(
                    {
                        "project": "hgcc",
                        "change_number": 1,
                        "patch_set": 1,
                        "file": "gcc/tree-ssa.cc",
                        "sources": [
                            {
                                "root_id": intent["root_id"],
                                "resolved": True,
                                "comments": [{"message": "Check the invariant."}],
                            }
                        ],
                        "payload": {"content": [{"b": ["gimple *stmt;"]}]},
                    }
                ),
                encoding="utf-8",
            )
            output = root / ".humanize" / "gerrit-review-curation" / "campaign"
            load_count = 0
            curation_sources = {
                str(intent["intent_id"]): self._curation_source(intent)
            }

            def changing_context(*args: object, **kwargs: object) -> dict[str, object]:
                nonlocal load_count
                context = _load_context(*args, **kwargs)
                load_count += 1
                context["snapshot_marker"] = load_count
                return context

            with mock.patch(
                "scripts.review_experience_audit._load_context",
                side_effect=changing_context,
            ):
                manifest = prepare_audit_campaign(
                    intents=[intent],
                    experiences=[card],
                    groups=[group],
                    draft_cards=[draft],
                    source_root=root,
                    verification_evidence=verification,
                    curation_sources_by_id=curation_sources,
                    intent_provenance=self._intent_provenance(
                        [intent],
                        curation_sources,
                        experiences=[card],
                        groups=[group],
                        draft_cards=[draft],
                    ),
                    campaign_seed="campaign-seed",
                    sessions=[("session-a", "seed-a"), ("session-b", "seed-b")],
                    output_dir=output,
                    sample_size=1,
                    max_targets=1,
                )

            self.assertEqual(1, manifest["target_count"])
            self.assertEqual(2, manifest["session_count"])
            self.assertEqual(1, load_count)
            self.assertEqual(
                {manifest["source_evidence_digest"]},
                {session["source_evidence_digest"] for session in manifest["sessions"]},
            )
            self.assertEqual(
                {"session-a", "session-b"},
                {session["session_id"] for session in manifest["sessions"]},
            )
            selections = [
                json.loads(
                    (output / session["path"] / "selection.json").read_text(
                        encoding="utf-8"
                    )
                )
                for session in manifest["sessions"]
            ]
            self.assertEqual(selections[0], selections[1])
            self.assertIn(
                "promoted_singleton", selections[0][0]["reasons"]
            )

    def test_campaign_rejects_nonindependent_sessions(self) -> None:
        from scripts.review_experience_audit import AuditError, prepare_audit_campaign

        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaisesRegex(AuditError, "independent"):
                prepare_audit_campaign(
                    intents=[],
                    experiences=[],
                    groups=[],
                    draft_cards=[],
                    source_root=Path(temporary),
                    verification_evidence={"candidate_evidence": []},
                    curation_sources_by_id={},
                    campaign_seed="campaign-seed",
                    sessions=[("session-a", "same"), ("session-b", "same")],
                    output_dir=Path(temporary) / "campaign",
                )

    def test_campaign_rejects_intent_provenance_from_another_source_snapshot(self) -> None:
        from scripts.build_review_knowledge import _digest_value
        from scripts.review_experience_audit import AuditError, prepare_audit_campaign

        intent = self.intents[0]
        source = self._curation_source(intent)
        curation_sources = {str(intent["intent_id"]): source}
        provenance = self._intent_provenance([intent], curation_sources)
        provenance["intent_source_set_digest"] = "0" * 64
        provenance["manifest_digest"] = _digest_value(
            {key: value for key, value in provenance.items() if key != "manifest_digest"}
        )

        with tempfile.TemporaryDirectory() as temporary:
            output = (
                Path(temporary)
                / ".humanize"
                / "gerrit-review-curation"
                / "campaign"
            )
            with self.assertRaisesRegex(AuditError, "source snapshot"):
                prepare_audit_campaign(
                    intents=[intent],
                    experiences=[self.normal],
                    groups=[],
                    draft_cards=[],
                    source_root=Path(temporary),
                    verification_evidence={"candidate_evidence": []},
                    curation_sources_by_id=curation_sources,
                    intent_provenance=provenance,
                    campaign_seed="campaign-seed",
                    sessions=[("session-a", "seed-a"), ("session-b", "seed-b")],
                    output_dir=output,
                )

    def test_campaign_rejects_artifacts_not_bound_to_snapshot_manifest(self) -> None:
        from copy import deepcopy

        from scripts.review_experience_audit import AuditError, prepare_audit_campaign

        intent = self.intents[0]
        card = deepcopy(self.normal)
        card["generality"] = "subsystem"
        draft = deepcopy(card)
        draft["id"] = "DRAFT-CARD:CAND-0000000000000001:1"
        draft["status"] = "draft"
        group = {
            "canonical_id": card["id"],
            "draft_card_ids": [draft["id"]],
            "requires_merge": False,
        }
        curation_sources = {
            str(intent["intent_id"]): self._curation_source(intent)
        }
        provenance = self._intent_provenance(
            [intent],
            curation_sources,
            experiences=[card],
            groups=[group],
            draft_cards=[draft],
        )
        altered_card = deepcopy(card)
        altered_card["title"] = "A different canonical judgment"
        altered_group = deepcopy(group)
        altered_group["draft_card_ids"] = [
            "DRAFT-CARD:CAND-0000000000000002:1"
        ]
        altered_draft = deepcopy(draft)
        altered_draft["title"] = "A different draft judgment"
        cases = {
            "experiences": ([altered_card], [group], [draft]),
            "groups": ([card], [altered_group], [draft]),
            "draft cards": ([card], [group], [altered_draft]),
        }

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for label, (experiences, groups, draft_cards) in cases.items():
                with self.subTest(label=label):
                    output = (
                        root
                        / ".humanize"
                        / "gerrit-review-curation"
                        / label.replace(" ", "-")
                    )
                    with self.assertRaisesRegex(AuditError, "snapshot artifacts"):
                        prepare_audit_campaign(
                            intents=[intent],
                            experiences=experiences,
                            groups=groups,
                            draft_cards=draft_cards,
                            source_root=root,
                            verification_evidence={"candidate_evidence": []},
                            curation_sources_by_id=curation_sources,
                            intent_provenance=provenance,
                            campaign_seed="campaign-seed",
                            sessions=[
                                ("session-a", "seed-a"),
                                ("session-b", "seed-b"),
                            ],
                            output_dir=output,
                        )

    def test_snapshot_provenance_preserves_canonical_group_manifest_order(self) -> None:
        from scripts.review_experience_audit import _validate_intent_provenance

        intent = self.intents[0]
        card = dict(self.normal)
        draft = dict(card)
        draft["id"] = "DRAFT-CARD:CAND-0000000000000001:1"
        draft["status"] = "draft"
        groups = [
            {
                "canonical_id": "HG-EXP-Z",
                "draft_card_ids": [draft["id"]],
                "requires_merge": False,
            },
            {
                "canonical_id": "HG-EXP-A",
                "draft_card_ids": [draft["id"]],
                "requires_merge": False,
            },
        ]
        curation_sources = {
            str(intent["intent_id"]): self._curation_source(intent)
        }
        provenance = self._intent_provenance(
            [intent],
            curation_sources,
            experiences=[card],
            groups=groups,
            draft_cards=[draft],
        )

        self.assertEqual(
            (
                provenance["manifest_digest"],
                provenance["intent_source_set_digest"],
            ),
            _validate_intent_provenance(
                [intent],
                curation_sources,
                provenance,
                experiences=[card],
                groups=groups,
                draft_cards=[draft],
            ),
        )

    def test_audit_runtime_rejects_output_outside_private_tree(self) -> None:
        from scripts.review_experience_audit import AuditError, prepare_audit_runtime

        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "audit-runtime"
            with self.assertRaisesRegex(AuditError, "private runtime"):
                prepare_audit_runtime(
                    targets=[],
                    intents=[],
                    experiences=[],
                    groups=[],
                    draft_cards=[],
                    source_root=Path(temporary),
                    verification_evidence={"candidate_evidence": []},
                    session_id="session-a",
                    session_seed="seed-a",
                    output_dir=output,
                )
            self.assertFalse(output.exists())

    def test_campaign_scoring_validates_session_identity_and_writes_report(self) -> None:
        from scripts.review_experience_audit import (
            AuditError,
            _digest,
            _json_bytes,
            _manifest_digest,
            score_audit_campaign,
        )

        target_id = "experience:HG-EXP-ONE"
        selection = [
            {
                "target_id": target_id,
                "target_kind": "experience",
                "record_id": "HG-EXP-ONE",
                "reasons": ["seeded_stratified_sample"],
                "stratum": "hgcc|correctness|case_lesson|case_specific",
            }
        ]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "selection.json").write_bytes(_json_bytes(selection))
            sessions = []
            ledger_paths = {}
            run_manifest_paths = {}
            contract = {
                "model": "gpt-5.6-sol",
                "effort": "max",
                "web_search_mode": "disabled",
                "disabled_features": ["apps", "browser_use"],
                "concurrency": 2,
                "max_attempts": 3,
                "timeout_seconds": 900,
                "isolation": "bubblewrap-v1",
                "runner_digest": "2" * 64,
                "builder_digest": "3" * 64,
                "shared_runner_digest": "4" * 64,
                "relation_runner_digest": "5" * 64,
                "command_policy_digest": "6" * 64,
                "event_policy_digest": "7" * 64,
                "codex_digest": "8" * 64,
                "bwrap_digest": "9" * 64,
                "network_config_digest": "a" * 64,
                "rubric_digest": "b" * 64,
                "schema_digest": "c" * 64,
                "prompt_digest": "d" * 64,
            }
            for session_id, session_seed in (
                ("session-a", "seed-a"),
                ("session-b", "seed-b"),
            ):
                session_dir = root / session_id
                session_dir.mkdir()
                batch = {
                    "schema_version": 1,
                    "batch_id": "audit-0001",
                    "session_id": session_id,
                    "selection_digest": _digest(selection),
                    "targets": [
                        {
                            **selection[0],
                            "contexts": [
                                {
                                    "sources": [
                                        {
                                            "comments": [
                                                {"message": "private exact phrase"}
                                            ]
                                        }
                                    ]
                                }
                            ],
                        }
                    ],
                }
                batch_bytes = _json_bytes(batch)
                (session_dir / "audit-0001.json").write_bytes(batch_bytes)
                runtime_entry = {
                    "batch_id": "audit-0001",
                    "path": "audit-0001.json",
                    "digest": hashlib.sha256(batch_bytes).hexdigest(),
                    "target_count": 1,
                    "target_ids_digest": _digest([target_id]),
                }
                runtime = {
                    "schema_version": 1,
                    "kind": "review_experience_audit",
                    "session_id": session_id,
                    "session_seed": session_seed,
                    "selection_digest": _digest(selection),
                    "intent_digest": "e" * 64,
                    "experience_digest": "f" * 64,
                    "group_digest": "1" * 64,
                    "draft_card_digest": "2" * 64,
                    "verification_evidence_digest": "3" * 64,
                    "source_evidence_digest": "4" * 64,
                    "target_count": 1,
                    "max_targets_per_batch": 1,
                    "batch_count": 1,
                    "batches": [runtime_entry],
                    "batch_set_digest": _digest([runtime_entry]),
                }
                runtime["manifest_digest"] = _manifest_digest(runtime)
                (session_dir / "manifest.json").write_bytes(_json_bytes(runtime))
                sessions.append(
                    {
                        "session_id": session_id,
                        "session_seed": session_seed,
                        "path": session_id,
                        "runtime_manifest_digest": runtime["manifest_digest"],
                        "source_evidence_digest": runtime["source_evidence_digest"],
                        "batch_set_digest": runtime["batch_set_digest"],
                    }
                )

                run_manifest = {
                    "schema_version": 1,
                    "kind": "review_experience_audit_run",
                    "session_id": session_id,
                    "session_seed": session_seed,
                    "selection_digest": _digest(selection),
                    "target_count": 1,
                    "source_evidence_digest": runtime["source_evidence_digest"],
                    **contract,
                    "runtime_manifest_digest": runtime["manifest_digest"],
                    "audit_ledger_digest": None,
                    "batches": [
                        {
                            "batch_id": "audit-0001",
                            "batch_digest": runtime_entry["digest"],
                            "target_count": 1,
                            "target_ids_digest": runtime_entry["target_ids_digest"],
                            "attempt_count": 1,
                            "failures": [],
                            "output_digest": "5" * 64,
                            "status": "accepted",
                            "tool_failure": None,
                        }
                    ],
                }
                run_manifest["manifest_digest"] = _manifest_digest(run_manifest)
                run_path = root / f"{session_id}-run.json"
                run_path.write_bytes(_json_bytes(run_manifest))
                run_manifest_paths[session_id] = run_path

                ledger_path = root / f"{session_id}.jsonl"
                record = {
                    "session_id": session_id,
                    "batch_id": "audit-0001",
                    "verdict": {
                        "target_id": target_id,
                        "source_agreement": "pass",
                        "intent_quality": "pass",
                        "scope_quality": "pass",
                        "fabricated_evidence": [],
                        "disposition": "accept",
                        "issues": [],
                        "rationale": "The source supports the bounded judgment.",
                    },
                }
                ledger_path.write_text(json.dumps(record) + "\n", encoding="utf-8")
                ledger_paths[session_id] = ledger_path
                run_manifest["audit_ledger_digest"] = hashlib.sha256(
                    ledger_path.read_bytes()
                ).hexdigest()
                run_manifest["manifest_digest"] = _manifest_digest(run_manifest)
                run_path.write_bytes(_json_bytes(run_manifest))
            manifest = {
                "schema_version": 1,
                "kind": "review_experience_audit_campaign",
                "campaign_seed": "campaign-seed",
                "intent_provenance_digest": "6" * 64,
                "intent_source_set_digest": "7" * 64,
                "selection_digest": _digest(selection),
                "source_evidence_digest": "4" * 64,
                "target_count": 1,
                "session_count": 2,
                "sessions": sessions,
            }
            manifest["manifest_digest"] = _manifest_digest(manifest)
            (root / "manifest.json").write_bytes(_json_bytes(manifest))

            report_path = root / "report.json"
            report = score_audit_campaign(
                campaign_dir=root,
                audit_ledgers=ledger_paths,
                run_manifests=run_manifest_paths,
                output_path=report_path,
            )
            self.assertTrue(report["accepted"])
            self.assertEqual(0, report["fabricated_evidence_count"])
            self.assertEqual(report, json.loads(report_path.read_text(encoding="utf-8")))

            for session_id in ("session-a", "session-b"):
                record = json.loads(ledger_paths[session_id].read_text(encoding="utf-8"))
                record["verdict"]["rationale"] = "private exact phrase"
                ledger_paths[session_id].write_text(
                    json.dumps(record) + "\n", encoding="utf-8"
                )
                run_manifest = json.loads(
                    run_manifest_paths[session_id].read_text(encoding="utf-8")
                )
                run_manifest["audit_ledger_digest"] = hashlib.sha256(
                    ledger_paths[session_id].read_bytes()
                ).hexdigest()
                run_manifest["manifest_digest"] = _manifest_digest(run_manifest)
                run_manifest_paths[session_id].write_bytes(_json_bytes(run_manifest))
            with self.assertRaisesRegex(AuditError, "private source text"):
                score_audit_campaign(
                    campaign_dir=root,
                    audit_ledgers=ledger_paths,
                    run_manifests=run_manifest_paths,
                    output_path=report_path,
                )

            for session_id in ("session-a", "session-b"):
                record = json.loads(ledger_paths[session_id].read_text(encoding="utf-8"))
                record["verdict"]["rationale"] = "The source supports the bounded judgment."
                ledger_paths[session_id].write_text(
                    json.dumps(record) + "\n", encoding="utf-8"
                )
                run_manifest = json.loads(
                    run_manifest_paths[session_id].read_text(encoding="utf-8")
                )
                run_manifest["audit_ledger_digest"] = hashlib.sha256(
                    ledger_paths[session_id].read_bytes()
                ).hexdigest()
                run_manifest["manifest_digest"] = _manifest_digest(run_manifest)
                run_manifest_paths[session_id].write_bytes(_json_bytes(run_manifest))

            changed_contract = json.loads(
                run_manifest_paths["session-b"].read_text(encoding="utf-8")
            )
            changed_contract["timeout_seconds"] += 1
            changed_contract["manifest_digest"] = _manifest_digest(changed_contract)
            changed_contract_path = root / "session-b-changed-contract.json"
            changed_contract_path.write_bytes(_json_bytes(changed_contract))
            changed_contract_runs = dict(run_manifest_paths)
            changed_contract_runs["session-b"] = changed_contract_path
            with self.assertRaisesRegex(AuditError, "different run contracts"):
                score_audit_campaign(
                    campaign_dir=root,
                    audit_ledgers=ledger_paths,
                    run_manifests=changed_contract_runs,
                    output_path=report_path,
                )

            mismatched_evidence = json.loads(
                (root / "manifest.json").read_text(encoding="utf-8")
            )
            mismatched_evidence["sessions"][1]["source_evidence_digest"] = "9" * 64
            mismatched_evidence["manifest_digest"] = _manifest_digest(
                mismatched_evidence
            )
            (root / "manifest.json").write_bytes(_json_bytes(mismatched_evidence))
            with self.assertRaisesRegex(AuditError, "same frozen evidence"):
                score_audit_campaign(
                    campaign_dir=root,
                    audit_ledgers=ledger_paths,
                    run_manifests=run_manifest_paths,
                    output_path=report_path,
                )
            (root / "manifest.json").write_bytes(_json_bytes(manifest))

            wrong = dict(ledger_paths)
            wrong["session-a"] = ledger_paths["session-b"]
            with self.assertRaisesRegex(AuditError, "session identity"):
                score_audit_campaign(
                    campaign_dir=root,
                    audit_ledgers=wrong,
                    run_manifests=run_manifest_paths,
                    output_path=report_path,
                )

            stale_run = json.loads(run_manifest_paths["session-a"].read_text())
            stale_run["runtime_manifest_digest"] = "0" * 64
            stale_run["manifest_digest"] = _manifest_digest(stale_run)
            stale_path = root / "stale-run.json"
            stale_path.write_bytes(_json_bytes(stale_run))
            stale_runs = dict(run_manifest_paths)
            stale_runs["session-a"] = stale_path
            with self.assertRaisesRegex(AuditError, "frozen runtime"):
                score_audit_campaign(
                    campaign_dir=root,
                    audit_ledgers=ledger_paths,
                    run_manifests=stale_runs,
                    output_path=report_path,
                )

    def test_cli_exposes_repeatable_session_and_ledger_specs(self) -> None:
        from scripts.review_experience_audit import _parser

        prepare = _parser().parse_args(
            [
                "prepare",
                "--intents",
                "intents.jsonl",
                "--experiences",
                "experiences.json",
                "--groups",
                "groups.json",
                "--draft-ledger",
                "drafts.jsonl",
                "--source-root",
                ".",
                "--source-set",
                "evaluation-train-sources.jsonl",
                "--intent-provenance",
                "repair-application-audit.json",
                "--split",
                "corpus-split.json",
                "--verification-evidence",
                "verification.json",
                "--campaign-seed",
                "campaign-seed",
                "--session",
                "session-a=seed-a",
                "--session",
                "session-b=seed-b",
                "--output-dir",
                "audit-runtime",
            ]
        )
        score = _parser().parse_args(
            [
                "score",
                "--campaign-dir",
                "audit-runtime",
                "--ledger",
                "session-a=audit-a.jsonl",
                "--ledger",
                "session-b=audit-b.jsonl",
                "--run-manifest",
                "session-a=run-a.json",
                "--run-manifest",
                "session-b=run-b.json",
                "--output",
                "audit-report.json",
            ]
        )

        self.assertEqual(
            ["session-a=seed-a", "session-b=seed-b"], prepare.session
        )
        self.assertEqual(
            ["session-a=audit-a.jsonl", "session-b=audit-b.jsonl"], score.ledger
        )
        self.assertEqual(
            ["session-a=run-a.json", "session-b=run-b.json"], score.run_manifest
        )

    def test_score_cli_returns_nonzero_for_rejected_campaign(self) -> None:
        from scripts.review_experience_audit import main

        with mock.patch(
            "scripts.review_experience_audit.score_audit_campaign",
            return_value={"accepted": False},
        ), mock.patch("builtins.print"):
            status = main(
                [
                    "score",
                    "--campaign-dir",
                    "campaign",
                    "--ledger",
                    "session-a=a.jsonl",
                    "--ledger",
                    "session-b=b.jsonl",
                    "--run-manifest",
                    "session-a=a-run.json",
                    "--run-manifest",
                    "session-b=b-run.json",
                    "--output",
                    "report.json",
                ]
            )

        self.assertNotEqual(0, status)


if __name__ == "__main__":
    unittest.main()
