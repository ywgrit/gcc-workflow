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
            supplemental_evidence_id = (
                "upstream-gcc:0123456789ab:gcc/tree-ssa-loop-ch.cc:138"
            )
            rewritten["verification"]["current_source"].append(
                supplemental_evidence_id
            )
            recuration_provenance = {
                "schema_version": 1,
                "kind": "experience_recuration_application",
                "source_experience_digest": _digest_value(base_cards),
                "recurated_experience_ids": [rewritten["id"]],
                "recurated_experience_digest": _digest_value([rewritten]),
                "run_manifest_digest": "c" * 64,
                "verification_evidence_by_experience": {
                    rewritten["id"]: {
                        "current_source": [supplemental_evidence_id],
                        "authoritative_sources": [],
                    }
                },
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

    def test_apply_recuration_cli_writes_a_digest_bound_candidate_ledger(self) -> None:
        from scripts.build_review_knowledge import _digest_value, write_json, write_jsonl
        from scripts.finalize_review_experience import main

        base = active_experience("HG-EXP-0000000000000001")
        rewritten = json.loads(json.dumps(base))
        rewritten["statement"] = "Keep only the judgment supported by evidence."
        provenance = {
            "schema_version": 1,
            "kind": "experience_recuration_application",
            "source_experience_digest": _digest_value([base]),
            "recurated_experience_ids": [rewritten["id"]],
            "recurated_experience_digest": _digest_value([rewritten]),
            "run_manifest_digest": "a" * 64,
            "verification_evidence_by_experience": {
                rewritten["id"]: {
                    "current_source": [],
                    "authoritative_sources": [],
                }
            },
        }
        provenance["application_digest"] = _digest_value(provenance)

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            base_path = root / "base.json"
            ledger_path = root / "recurated.jsonl"
            provenance_path = root / "provenance.json"
            output_path = root / "candidate.json"
            write_json(base_path, [base])
            write_jsonl(ledger_path, [rewritten])
            write_json(provenance_path, provenance)

            self.assertEqual(
                0,
                main(
                    [
                        "apply-recuration",
                        "--base-experiences",
                        str(base_path),
                        "--recurated-ledger",
                        str(ledger_path),
                        "--recuration-provenance",
                        str(provenance_path),
                        "--output",
                        str(output_path),
                    ]
                ),
            )
            self.assertEqual(
                [rewritten],
                json.loads(output_path.read_text(encoding="utf-8")),
            )

    def test_revise_snapshot_layers_recuration_over_a_valid_source_snapshot(self) -> None:
        from scripts.build_review_knowledge import (
            _digest_value,
            build_experience_candidates,
            validate_rendered_experience_knowledge,
            write_json,
            write_jsonl,
        )
        from scripts.finalize_review_experience import (
            finalize_experience_snapshot,
            main,
            revise_experience_snapshot,
        )

        intent = mapped_intent(
            "hgcc:30:root-revision",
            ["DRAFT:hgcc:30:root-revision:1"],
            change_number=30,
            root_id="root-revision",
        )
        candidates = build_experience_candidates([intent])
        candidate_id = candidates["clusters"][0]["candidate_id"]
        draft = active_experience(
            f"DRAFT-CARD:{candidate_id}:1",
            source_intents=[intent["intent_id"]],
        )
        draft["status"] = "draft"
        intent_provenance = {
            "schema_version": 1,
            "kind": "intent_recuration_application",
            "ledger_digest": "a" * 64,
            "ledger_records_digest": _digest_value([intent]),
            "source_set_digest": "b" * 64,
        }
        intent_provenance["audit_digest"] = _digest_value(intent_provenance)

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source"
            output = root / "revised"
            finalize_experience_snapshot(
                intents=[intent],
                candidates=candidates,
                draft_cards=[draft],
                relations=[],
                merged_cards=[],
                intent_provenance=intent_provenance,
                output_dir=source,
            )
            base_cards = json.loads(
                (source / "experiences.json").read_text(encoding="utf-8")
            )
            rewritten = json.loads(json.dumps(base_cards[0]))
            rewritten["statement"] = "Keep this revised, evidence-bound judgment."
            provenance = {
                "schema_version": 1,
                "kind": "experience_recuration_application",
                "source_experience_digest": _digest_value(base_cards),
                "recurated_experience_ids": [rewritten["id"]],
                "recurated_experience_digest": _digest_value([rewritten]),
                "run_manifest_digest": "c" * 64,
                "verification_evidence_by_experience": {
                    rewritten["id"]: {
                        "current_source": [],
                        "authoritative_sources": [],
                    }
                },
            }
            provenance["application_digest"] = _digest_value(provenance)

            manifest = revise_experience_snapshot(
                source_snapshot=source,
                draft_cards=[draft],
                recurated_cards=[rewritten],
                recuration_provenance=provenance,
                output_dir=output,
            )

            source_manifest = json.loads(
                (source / "snapshot-manifest.json").read_text(encoding="utf-8")
            )
            revised_cards = json.loads(
                (output / "experiences.json").read_text(encoding="utf-8")
            )
            revised_intents = [
                json.loads(line)
                for line in (output / "intent-ledger.jsonl")
                .read_text(encoding="utf-8")
                .splitlines()
                if line
            ]
            self.assertEqual([rewritten], revised_cards)
            self.assertEqual(
                source_manifest["manifest_digest"],
                manifest["source_snapshot_manifest_digest"],
            )
            self.assertEqual(1, manifest["snapshot_revision"])
            self.assertEqual(1, manifest["cumulative_recurated_experience_count"])
            self.assertEqual(
                provenance["application_digest"],
                manifest["recuration_application_digest"],
            )
            self.assertEqual(
                _digest_value(
                    {
                        key: value
                        for key, value in manifest.items()
                        if key != "manifest_digest"
                    }
                ),
                manifest["manifest_digest"],
            )
            validate_rendered_experience_knowledge(
                revised_intents,
                revised_cards,
                output,
            )

            draft_path = root / "draft.jsonl"
            recurated_path = root / "recurated.jsonl"
            provenance_path = root / "recuration-provenance.json"
            cli_output = root / "revised-cli"
            write_jsonl(draft_path, [draft])
            write_jsonl(recurated_path, [rewritten])
            write_json(provenance_path, provenance)
            self.assertEqual(
                0,
                main(
                    [
                        "revise",
                        "--source-snapshot",
                        str(source),
                        "--draft-ledger",
                        str(draft_path),
                        "--recurated-ledger",
                        str(recurated_path),
                        "--recuration-provenance",
                        str(provenance_path),
                        "--output-dir",
                        str(cli_output),
                    ]
                ),
            )
            self.assertEqual(
                revised_cards,
                json.loads(
                    (cli_output / "experiences.json").read_text(encoding="utf-8")
                ),
            )

            rewritten_again = json.loads(json.dumps(revised_cards[0]))
            rewritten_again["statement"] = "Keep the second evidence-bound revision."
            second_provenance = {
                "schema_version": 1,
                "kind": "experience_recuration_application",
                "source_experience_digest": _digest_value(revised_cards),
                "recurated_experience_ids": [rewritten_again["id"]],
                "recurated_experience_digest": _digest_value([rewritten_again]),
                "run_manifest_digest": "d" * 64,
                "verification_evidence_by_experience": {
                    rewritten_again["id"]: {
                        "current_source": [],
                        "authoritative_sources": [],
                    }
                },
            }
            second_provenance["application_digest"] = _digest_value(
                second_provenance
            )
            second_output = root / "revised-twice"
            second_manifest = revise_experience_snapshot(
                source_snapshot=output,
                draft_cards=[draft],
                recurated_cards=[rewritten_again],
                recuration_provenance=second_provenance,
                output_dir=second_output,
            )
            self.assertEqual(2, second_manifest["snapshot_revision"])
            self.assertEqual(1, second_manifest["cumulative_recurated_experience_count"])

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
        from scripts.review_experience_audit import _digest, _manifest_digest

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
                "experience_ids_digest": _digest([base["id"]]),
                "oversized_singleton": False,
            }
            runtime_manifest = {
                "schema_version": 1,
                "kind": "review_experience_recuration",
                "source_experience_digest": _digest([base]),
                "experience_count": 1,
                "batch_count": 1,
                "batches": [entry],
            }
            runtime_manifest["manifest_digest"] = _manifest_digest(runtime_manifest)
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
            run_manifest["manifest_digest"] = _manifest_digest(run_manifest)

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
            run_manifest["manifest_digest"] = _manifest_digest(run_manifest)
            with self.assertRaisesRegex(ReconciliationError, "not fully accepted"):
                build_experience_recuration_provenance(
                    base_experiences=[base],
                    recurated_cards=[rewritten],
                    batches_dir=root,
                    runtime_manifest=runtime_manifest,
                    run_manifest=run_manifest,
                    recurated_ledger_digest=_digest_file(ledger_path),
                )

    def test_recuration_provenance_combines_primary_and_supplemental_runs(self) -> None:
        from scripts.build_review_knowledge import (
            _digest_file,
            _digest_value,
            write_json,
            write_jsonl,
        )
        from scripts.finalize_review_experience import (
            _snapshot_manifest,
            apply_recurated_cards,
            build_experience_recuration_provenance,
            main,
        )
        from scripts.review_experience_audit import _digest, _manifest_digest

        first = active_experience("HG-EXP-0000000000000011")
        second = active_experience("HG-EXP-0000000000000012")
        rewritten_first = json.loads(json.dumps(first))
        rewritten_second = json.loads(json.dumps(second))
        rewritten_first["statement"] = "Primary accepted rewrite."
        rewritten_second["statement"] = "Supplemental accepted rewrite."

        def run_bundle(
            root: Path,
            name: str,
            source_cards: list[dict[str, object]],
            accepted_ids: set[str],
            output_cards: list[dict[str, object]],
        ) -> dict[str, object]:
            directory = root / name
            directory.mkdir()
            entries = []
            states = []
            for ordinal, card in enumerate(source_cards, 1):
                card_id = str(card["id"])
                batch_id = f"recurate-{ordinal:04d}-{name}"
                batch_path = directory / f"{batch_id}.json"
                batch = {
                    "schema_version": 1,
                    "batch_id": batch_id,
                    "source_campaign_manifest_digest": "a" * 64,
                    "targets": [
                        {
                            "canonical_id": card_id,
                            "current_evidence": {"experience": card},
                            "audit_feedback": [],
                        }
                    ],
                }
                write_json(batch_path, batch)
                ids_digest = _digest([card_id])
                batch_digest = _digest_file(batch_path)
                entries.append(
                    {
                        "batch_id": batch_id,
                        "path": batch_path.name,
                        "digest": batch_digest,
                        "bytes": batch_path.stat().st_size,
                        "experience_count": 1,
                        "experience_ids_digest": ids_digest,
                        "oversized_singleton": False,
                    }
                )
                accepted = card_id in accepted_ids
                states.append(
                    {
                        "batch_id": batch_id,
                        "batch_digest": batch_digest,
                        "experience_count": 1,
                        "experience_ids_digest": ids_digest,
                        "attempt_count": 1,
                        "failures": [] if accepted else [{"attempt": 1, "failure": "failed"}],
                        "output_digest": "b" * 64 if accepted else None,
                        "status": "accepted" if accepted else "failed",
                        "tool_failure": None if accepted else "failed",
                    }
                )
            runtime = {
                "schema_version": 1,
                "kind": "review_experience_recuration",
                "source_experience_digest": _digest(source_cards),
                "experience_count": len(source_cards),
                "batch_count": len(entries),
                "batches": entries,
            }
            runtime["manifest_digest"] = _manifest_digest(runtime)
            write_json(directory / "manifest.json", runtime)
            ledger_path = directory / "recurated-experiences.jsonl"
            write_jsonl(ledger_path, output_cards)
            run = {
                "schema_version": 1,
                "kind": "review_experience_recuration_run",
                "runtime_manifest_digest": runtime["manifest_digest"],
                "experience_count": len(source_cards),
                "model": "gpt-5.6-sol",
                "effort": "max",
                "recurated_ledger_digest": _digest_file(ledger_path),
                "batches": states,
            }
            run["manifest_digest"] = _manifest_digest(run)
            write_json(directory / "run-manifest.json", run)
            return {
                "batches_dir": directory,
                "runtime_manifest": runtime,
                "run_manifest": run,
                "recurated_cards": output_cards,
                "recurated_ledger_digest": _digest_file(ledger_path),
            }

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            primary = run_bundle(
                root,
                "primary",
                [first, second],
                {first["id"]},
                [rewritten_first],
            )
            supplemental = run_bundle(
                root,
                "supplemental",
                [second],
                {second["id"]},
                [rewritten_second],
            )
            provenance = build_experience_recuration_provenance(
                base_experiences=[first, second],
                recurated_cards=[rewritten_first, rewritten_second],
                run_bundles=[primary, supplemental],
            )

            self.assertEqual(
                [
                    primary["run_manifest"]["manifest_digest"],
                    supplemental["run_manifest"]["manifest_digest"],
                ],
                provenance["run_manifest_digests"],
            )
            self.assertEqual(
                [rewritten_first, rewritten_second],
                apply_recurated_cards(
                    [first, second],
                    [rewritten_first, rewritten_second],
                    provenance,
                ),
            )
            snapshot = _snapshot_manifest(
                input_intents=[],
                candidates={},
                draft_cards=[],
                relations=[],
                merged_cards=[],
                historical_conflicts=[],
                groups=[],
                result={
                    "intent_digest": "a" * 64,
                    "experience_digest": "b" * 64,
                    "lineage_digest": "c" * 64,
                    "intents": [],
                    "experiences": [],
                },
                render_manifest={"manifest_digest": "d" * 64},
                intent_provenance={
                    "audit_digest": "e" * 64,
                    "source_set_digest": "f" * 64,
                },
                intent_ledger_digest="1" * 64,
                base_experience_digest=provenance["source_experience_digest"],
                recuration_provenance=provenance,
            )
            self.assertEqual(
                provenance["run_manifest_digests"],
                snapshot["recuration_run_manifest_digests"],
            )

            base_path = root / "base-experiences.json"
            aggregate_path = root / "aggregate-recurated.jsonl"
            output_path = root / "recuration-provenance.json"
            write_json(base_path, [first, second])
            write_jsonl(aggregate_path, [rewritten_first, rewritten_second])
            self.assertEqual(
                0,
                main(
                    [
                        "build-recuration-provenance",
                        "--base-experiences",
                        str(base_path),
                        "--batches-dir",
                        str(primary["batches_dir"]),
                        "--primary-recurated-ledger",
                        str(Path(primary["batches_dir"]) / "recurated-experiences.jsonl"),
                        "--recurated-ledger",
                        str(aggregate_path),
                        "--run-manifest",
                        str(Path(primary["batches_dir"]) / "run-manifest.json"),
                        "--supplemental-batches-dir",
                        str(supplemental["batches_dir"]),
                        "--supplemental-recurated-ledger",
                        str(
                            Path(supplemental["batches_dir"])
                            / "recurated-experiences.jsonl"
                        ),
                        "--supplemental-run-manifest",
                        str(Path(supplemental["batches_dir"]) / "run-manifest.json"),
                        "--output",
                        str(output_path),
                    ]
                ),
            )
            self.assertEqual(
                provenance,
                json.loads(output_path.read_text(encoding="utf-8")),
            )


if __name__ == "__main__":
    unittest.main()
