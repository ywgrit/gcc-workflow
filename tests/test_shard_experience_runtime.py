from __future__ import annotations

from copy import deepcopy
import hashlib
import tempfile
import unittest
from pathlib import Path


class ShardExperienceRuntimeTests(unittest.TestCase):
    def test_weighted_partition_is_deterministic_and_exhaustive(self) -> None:
        from scripts.shard_experience_runtime import partition_entries

        entries = [
            {"batch_id": "batch-a"},
            {"batch_id": "batch-b"},
            {"batch_id": "batch-c"},
            {"batch_id": "batch-d"},
            {"batch_id": "batch-e"},
        ]
        weights = {
            "batch-a": 100,
            "batch-b": 90,
            "batch-c": 50,
            "batch-d": 40,
            "batch-e": 10,
        }

        first = partition_entries(entries, shard_count=3, weights=weights)
        second = partition_entries(list(reversed(entries)), shard_count=3, weights=weights)

        self.assertEqual(first, second)
        flattened = [entry["batch_id"] for shard in first for entry in shard]
        self.assertEqual(sorted(weights), sorted(flattened))
        self.assertEqual(len(flattened), len(set(flattened)))
        loads = [sum(weights[item["batch_id"]] for item in shard) for shard in first]
        self.assertLessEqual(max(loads) - min(loads), 30)

    def test_shard_contract_allows_runtime_changes_but_rejects_rubric_changes(self) -> None:
        from scripts.shard_experience_runtime import (
            ShardError,
            validate_matching_curation_contract,
        )

        base = {
            "schema_version": 1,
            "kind": "experience_curation",
            "model": "gpt-5.6-sol",
            "effort": "max",
            "rubric_digest": "a" * 64,
            "schema_digest": "b" * 64,
            "runner_digest": "c" * 64,
            "runtime_manifest_digest": "d" * 64,
            "batches": [{"batch_id": "base"}],
            "manifest_digest": "e" * 64,
        }
        shard = deepcopy(base)
        shard["runtime_manifest_digest"] = "f" * 64
        shard["batches"] = [{"batch_id": "shard"}]
        shard["manifest_digest"] = "1" * 64

        validate_matching_curation_contract(base, shard, shard_id="shard-01")

        shard["rubric_digest"] = "2" * 64
        with self.assertRaisesRegex(ShardError, "frozen curation contract"):
            validate_matching_curation_contract(base, shard, shard_id="shard-01")

    def test_create_shards_rejects_entry_paths_outside_runtime(self) -> None:
        from scripts.build_review_knowledge import (
            _digest_value,
            _manifest_digest,
            write_json,
        )
        from scripts.shard_experience_runtime import ShardError, create_shards

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            batches = root / "source" / "deep" / "batches"
            batches.mkdir(parents=True)
            source_batch = root / "source" / "secret-batch.json"
            source_evidence = root / "source" / "secret-evidence.json"
            source_batch.write_bytes(b"batch secret")
            source_evidence.write_bytes(b"evidence secret")
            entry = {
                "batch_id": "experience-0001-fixture",
                "path": "../../secret-batch.json",
                "digest": hashlib.sha256(source_batch.read_bytes()).hexdigest(),
                "evidence_path": "../../secret-evidence.json",
                "evidence_digest": hashlib.sha256(
                    source_evidence.read_bytes()
                ).hexdigest(),
                "candidate_ids": ["CAND-FIXTURE"],
                "candidate_ids_digest": _digest_value(["CAND-FIXTURE"]),
            }
            runtime = {
                "schema_version": 1,
                "kind": "experience_curation",
                "intent_digest": "1" * 64,
                "candidate_set_digest": "2" * 64,
                "verification_evidence_digest": "3" * 64,
                "candidate_count": 1,
                "max_candidates_per_batch": 1,
                "batch_count": 1,
                "batches": [entry],
                "batch_set_digest": _digest_value([entry]),
            }
            runtime["manifest_digest"] = _manifest_digest(runtime)
            write_json(batches / "manifest.json", runtime)
            curation = {
                "schema_version": 1,
                "kind": "experience_curation",
                "runtime_manifest_digest": runtime["manifest_digest"],
                "model": "gpt-5.6-sol",
                "effort": "max",
                "batches": [
                    {"batch_id": entry["batch_id"], "status": "pending"}
                ],
            }
            curation["manifest_digest"] = _manifest_digest(curation)
            curation_path = root / "curation-manifest.json"
            write_json(curation_path, curation)

            escaped_output = root / "secret-batch.json"
            with self.assertRaisesRegex(ShardError, "unsafe path"):
                create_shards(
                    batches_dir=batches,
                    curation_manifest_path=curation_path,
                    draft_ledger_path=root / "draft-ledger.jsonl",
                    output_root=(
                        root / ".humanize" / "gerrit-review-curation" / "shards"
                    ),
                    shard_count=1,
                )
            self.assertFalse(escaped_output.exists())

    def test_create_shards_rejects_output_outside_private_tree(self) -> None:
        from scripts.shard_experience_runtime import ShardError, create_shards

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            output = root / "shards"
            with self.assertRaisesRegex(ShardError, "private runtime"):
                create_shards(
                    batches_dir=root / "missing-batches",
                    curation_manifest_path=root / "missing-curation.json",
                    draft_ledger_path=root / "missing-ledger.jsonl",
                    output_root=output,
                    shard_count=1,
                )
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
