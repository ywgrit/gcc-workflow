from __future__ import annotations

import json
from copy import deepcopy
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock


def source(
    change: int,
    root: str,
    updated: str,
    *,
    last_updated: str | None = None,
    category: str = "correctness_legality",
) -> dict[str, object]:
    source_id = f"hgcc:{change}:{root}"
    return {
        "schema_version": 1,
        "source_id": source_id,
        "source_digest": f"{change:064x}",
        "project": "hgcc",
        "change_number": change,
        "root_id": root,
        "file": "gcc/example.cc",
        "line": change,
        "updated": updated,
        "last_updated": last_updated or updated,
        "outcome": "accepted_acknowledged",
        "categories": [category],
        "comments": [{"message": f"PRIVATE COMMENT {change}"}],
    }


class HistoricalReplayTests(unittest.TestCase):
    def test_tasks_are_chronological_change_exclusive_and_text_free(self) -> None:
        from scripts.build_review_replay import (
            build_replay_tasks,
            resolve_replay_history,
        )

        sources = [
            source(10, "root-10", "2026-01-01 00:00:00.000000000"),
            source(
                11,
                "root-11",
                "2026-02-01 00:00:00.000000000",
                last_updated="2026-02-03 00:00:00.000000000",
                category="style_consistency",
            ),
            source(12, "root-12", "2026-03-01 00:00:00.000000000"),
        ]

        first = build_replay_tasks(sources, holdout_fraction=1 / 3)
        second = build_replay_tasks(list(reversed(sources)), holdout_fraction=1 / 3)

        self.assertEqual(first, second)
        task = next(item for item in first if item["change_number"] == 11)
        self.assertEqual(
            ["control", "structured_only", "raw_only", "hybrid"],
            [arm["name"] for arm in task["arms"]],
        )
        self.assertEqual(1, task["history_snapshot"]["source_count"])
        self.assertNotIn("source_refs", task["history_snapshot"])
        self.assertEqual(
            ["hgcc:10:root-10"],
            [
                item["source_id"]
                for item in resolve_replay_history(task, sources)
            ],
        )
        self.assertEqual(
            "2026-02-01 00:00:00.000000000",
            task["history_snapshot"]["cutoff_exclusive"],
        )
        self.assertTrue(task["history_snapshot"]["target_change_excluded"])
        self.assertFalse(task["contaminated"])
        rendered = json.dumps(first, sort_keys=True)
        self.assertNotIn("PRIVATE COMMENT", rendered)
        self.assertNotIn("comments", rendered)
        self.assertRegex(task["labels"][0]["label_id"], r"^LABEL-[0-9A-F]{16}$")
        self.assertEqual("holdout", first[-1]["split"])

    def test_full_corpus_diagnostic_is_explicitly_contaminated(self) -> None:
        from scripts.build_review_replay import build_replay_tasks

        tasks = build_replay_tasks(
            [
                source(10, "root-10", "2026-01-01 00:00:00.000000000"),
                source(11, "root-11", "2026-02-01 00:00:00.000000000"),
            ],
            holdout_fraction=0.5,
            knowledge_mode="full_corpus_diagnostic",
        )

        self.assertTrue(all(task["contaminated"] for task in tasks))
        self.assertTrue(
            all("full corpus" in task["contamination_reason"] for task in tasks)
        )

    def test_scoring_reports_recall_precision_actionability_and_context(self) -> None:
        from scripts.build_review_replay import build_replay_tasks
        from scripts.score_review_replay import score_replay

        tasks = build_replay_tasks(
            [
                source(10, "root-10", "2026-01-01 00:00:00.000000000"),
                source(
                    11,
                    "root-11",
                    "2026-02-01 00:00:00.000000000",
                    category="style_consistency",
                ),
            ],
            holdout_fraction=0.5,
        )
        task = tasks[1]
        label = task["labels"][0]["label_id"]
        runs = [
            {
                "task_id": task["task_id"],
                "arm": "hybrid",
                "context_bytes": 1200,
                "findings": [
                    {
                        "finding_id": "F-1",
                        "category": "style_consistency",
                        "behavior": "style",
                        "actionable": True,
                        "supported": True,
                        "matched_label_id": label,
                    },
                    {
                        "finding_id": "F-2",
                        "category": "correctness_legality",
                        "behavior": "behavioral",
                        "actionable": True,
                        "supported": False,
                        "matched_label_id": None,
                    },
                    {
                        "finding_id": "F-3",
                        "category": "maintainability_clarity",
                        "behavior": "behavioral",
                        "actionable": False,
                        "supported": True,
                        "matched_label_id": None,
                    },
                ],
            }
        ]

        report = score_replay(tasks, runs)
        hybrid = report["arms"]["hybrid"]
        self.assertEqual(1.0, hybrid["recall"])
        self.assertEqual(0.5, hybrid["supported_precision"])
        self.assertEqual(1.0, hybrid["unsupported_findings_per_change"])
        self.assertEqual(2.0, hybrid["actionable_findings_per_change"])
        self.assertEqual(1200.0, hybrid["average_context_bytes"])
        self.assertEqual(
            1.0, hybrid["categories"]["style_consistency"]["recall"]
        )
        self.assertEqual(1, hybrid["behavior"]["style"]["matched_labels"])
        self.assertEqual(0, hybrid["behavior"]["behavioral"]["matched_labels"])

    def test_scoring_rejects_unknown_or_multiply_matched_labels(self) -> None:
        from scripts.build_review_replay import build_replay_tasks
        from scripts.score_review_replay import ReplayScoreError, score_replay

        tasks = build_replay_tasks(
            [
                source(10, "root-10", "2026-01-01 00:00:00.000000000"),
                source(11, "root-11", "2026-02-01 00:00:00.000000000"),
            ],
            holdout_fraction=0.5,
        )
        task = tasks[1]
        label = task["labels"][0]["label_id"]

        def run(matches: list[str]) -> list[dict[str, object]]:
            return [
                {
                    "task_id": task["task_id"],
                    "arm": "hybrid",
                    "context_bytes": 1,
                    "findings": [
                        {
                            "finding_id": f"F-{index}",
                            "category": "correctness_legality",
                            "behavior": "behavioral",
                            "actionable": True,
                            "supported": True,
                            "matched_label_id": match,
                        }
                        for index, match in enumerate(matches, 1)
                    ],
                }
            ]

        with self.assertRaisesRegex(ReplayScoreError, "unknown label"):
            score_replay(tasks, run(["LABEL-0000000000000000"]))
        with self.assertRaisesRegex(ReplayScoreError, "matched more than once"):
            score_replay(tasks, run([label, label]))


class EvaluationPolicyTests(unittest.TestCase):
    def test_committed_policies_freeze_model_thresholds_and_expansion(self) -> None:
        from scripts.evaluation_policy import load_evaluation_policy

        root = Path(__file__).resolve().parents[1]
        blind = load_evaluation_policy(
            root / "review-data" / "evaluation" / "policy.json",
            expected_kind="blind-evaluation",
        )
        confirmation = load_evaluation_policy(
            root / "review-data" / "evaluation" / "full-production-policy.json",
            expected_kind="full-production-confirmation",
        )

        self.assertEqual("gpt-5.6-sol", blind["model"]["name"])
        self.assertEqual("max", blind["model"]["reasoning_effort"])
        self.assertEqual(10, blind["hygon"]["recall_delta_min_points"])
        self.assertEqual(
            -2, blind["hygon"]["supported_precision_delta_floor_points"]
        )
        self.assertEqual(
            0,
            blind["hygon"]["unsupported_findings_per_task_delta_ceiling"],
        )
        self.assertEqual(30, blind["hygon"]["max_tasks"])
        self.assertEqual(16, blind["external_generalization"]["max_tasks"])
        self.assertEqual(
            -5,
            confirmation["external_confirmation"][
                "recall_paired_ci_lower_bound_points"
            ],
        )
        self.assertEqual(
            -2,
            confirmation["external_confirmation"][
                "supported_precision_paired_ci_lower_bound_points"
            ],
        )

    def test_policy_validator_rejects_posthoc_model_or_threshold_change(self) -> None:
        from scripts.evaluation_policy import (
            EvaluationPolicyError,
            load_evaluation_policy,
            validate_evaluation_policy,
        )

        root = Path(__file__).resolve().parents[1]
        policy = load_evaluation_policy(
            root / "review-data" / "evaluation" / "policy.json",
            expected_kind="blind-evaluation",
        )
        wrong_model = deepcopy(policy)
        wrong_model["model"]["name"] = "different-model"
        with self.assertRaisesRegex(EvaluationPolicyError, "model"):
            validate_evaluation_policy(
                wrong_model, expected_kind="blind-evaluation"
            )

        weakened = deepcopy(policy)
        weakened["hygon"]["unsupported_findings_per_task_delta_ceiling"] = 1
        with self.assertRaisesRegex(EvaluationPolicyError, "approved contract"):
            validate_evaluation_policy(
                weakened, expected_kind="blind-evaluation"
            )


class EncryptedEvaluationPoolTests(unittest.TestCase):
    def test_locator_and_answer_payloads_use_separate_external_keys(self) -> None:
        from scripts.evaluation_seal import (
            EvaluationSealError,
            decrypt_json_payload,
            seal_json_payload,
        )

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repository = root / "repository"
            repository.mkdir()
            private = root / "private"
            private.mkdir()
            ciphertext_dir = repository / "review-data" / "evaluation"
            ciphertext_dir.mkdir(parents=True)
            locators = {"tasks": [{"opaque_id": "EXT-1", "commit": "a" * 40}]}
            answers = {"tasks": [{"opaque_id": "EXT-1", "issue": "known bug"}]}
            locator_ciphertext = ciphertext_dir / "external-locators.gpg"
            answer_ciphertext = ciphertext_dir / "external-answers.gpg"
            locator_key = private / "locator.key"
            answer_key = private / "answer.key"

            locator_seal = seal_json_payload(
                locators,
                ciphertext_path=locator_ciphertext,
                key_path=locator_key,
                forbidden_root=repository,
            )
            answer_seal = seal_json_payload(
                answers,
                ciphertext_path=answer_ciphertext,
                key_path=answer_key,
                forbidden_root=repository,
            )

            self.assertEqual(0o600, locator_key.stat().st_mode & 0o777)
            self.assertEqual(0o600, answer_key.stat().st_mode & 0o777)
            self.assertNotEqual(locator_key.read_bytes(), answer_key.read_bytes())
            self.assertNotIn(b"known bug", answer_ciphertext.read_bytes())
            self.assertEqual(
                locators,
                decrypt_json_payload(locator_ciphertext, key_path=locator_key),
            )
            self.assertEqual(
                answers,
                decrypt_json_payload(answer_ciphertext, key_path=answer_key),
            )
            with self.assertRaisesRegex(EvaluationSealError, "gpg failed"):
                decrypt_json_payload(locator_ciphertext, key_path=answer_key)
            self.assertEqual(locator_ciphertext.name, locator_seal["ciphertext"])
            self.assertEqual(answer_ciphertext.name, answer_seal["ciphertext"])
            self.assertRegex(locator_seal["ciphertext_sha256"], r"^[0-9a-f]{64}$")
            self.assertRegex(answer_seal["ciphertext_sha256"], r"^[0-9a-f]{64}$")
            self.assertEqual(
                {"ciphertext", "ciphertext_sha256", "encryption"},
                set(answer_seal),
            )
            self.assertEqual([], list(repository.rglob("*.key")))
            self.assertEqual([], list(repository.rglob("*.json.tmp")))

    def test_seal_rejects_a_key_inside_the_repository(self) -> None:
        from scripts.evaluation_seal import EvaluationSealError, seal_json_payload

        with tempfile.TemporaryDirectory() as tmp:
            repository = Path(tmp) / "repository"
            repository.mkdir()
            with self.assertRaisesRegex(EvaluationSealError, "outside"):
                seal_json_payload(
                    {"tasks": []},
                    ciphertext_path=repository / "pool.gpg",
                    key_path=repository / "pool.key",
                    forbidden_root=repository,
                )
            self.assertFalse((repository / "pool.gpg").exists())
            self.assertFalse((repository / "pool.key").exists())


class IsolatedTaskExporterTests(unittest.TestCase):
    @staticmethod
    def _git(repo: Path, *arguments: str) -> str:
        completed = subprocess.run(
            ["git", "-C", str(repo), *arguments],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        return completed.stdout.strip()

    def _commit(self, repo: Path, message: str) -> str:
        self._git(repo, "add", "-A")
        environment = {
            **os.environ,
            "GIT_AUTHOR_NAME": "Fixture",
            "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
            "GIT_AUTHOR_DATE": "2026-01-01T00:00:00Z",
            "GIT_COMMITTER_NAME": "Fixture",
            "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
            "GIT_COMMITTER_DATE": "2026-01-01T00:00:00Z",
        }
        subprocess.run(
            ["git", "-C", str(repo), "commit", "-q", "-m", message],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=environment,
        )
        return self._git(repo, "rev-parse", "HEAD")

    def test_export_creates_closed_two_commit_repository_with_equivalent_trees(
        self,
    ) -> None:
        from scripts.prepare_review_evaluation import export_isolated_task

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source_repo = root / "source"
            source_repo.mkdir()
            self._git(source_repo, "init", "-q")
            self._git(source_repo, "symbolic-ref", "HEAD", "refs/heads/main")
            (source_repo / "src").mkdir()
            (source_repo / "src" / "value.c").write_text(
                "int value = 1;\n", encoding="utf-8"
            )
            script = source_repo / "run.sh"
            script.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            script.chmod(0o755)
            (source_repo / "value-link").symlink_to("src/value.c")
            (source_repo / "removed.txt").write_text("base only\n", encoding="utf-8")
            base = self._commit(source_repo, "base")

            (source_repo / "src" / "value.c").write_text(
                "int value = 2;\n", encoding="utf-8"
            )
            (source_repo / "removed.txt").unlink()
            (source_repo / "new.txt").write_text("target only\n", encoding="utf-8")
            target = self._commit(source_repo, "target")

            (source_repo / "later-secret.txt").write_text(
                "must not be exported\n", encoding="utf-8"
            )
            self._commit(source_repo, "later")
            output_repo = root / "isolated-task"

            result = export_isolated_task(
                source_repo=source_repo,
                base_revision=base,
                target_revision=target,
                output_repo=output_repo,
                task_namespace="external-gcc-fixture",
            )
            with mock.patch.dict(
                os.environ,
                {
                    "GIT_DIR": str(source_repo / ".git"),
                    "GIT_WORK_TREE": str(source_repo),
                    "GIT_ALTERNATE_OBJECT_DIRECTORIES": str(
                        source_repo / ".git" / "objects"
                    ),
                },
            ):
                repeated = export_isolated_task(
                    source_repo=source_repo,
                    base_revision=base,
                    target_revision=target,
                    output_repo=root / "isolated-task-repeat",
                    task_namespace="external-gcc-fixture",
                )

            self.assertRegex(result["task_id"], r"^TASK-[0-9A-F]{16}$")
            self.assertEqual(result, repeated)
            self.assertEqual(
                ["review-base", "review-task"],
                self._git(
                    output_repo,
                    "for-each-ref",
                    "--format=%(refname:short)",
                    "refs/heads",
                ).splitlines(),
            )
            self.assertEqual(
                "review-task",
                self._git(output_repo, "symbolic-ref", "--short", "HEAD"),
            )
            self.assertEqual(
                2,
                int(self._git(output_repo, "rev-list", "--all", "--count")),
            )
            self.assertEqual([], self._git(output_repo, "remote").splitlines())
            self.assertFalse(
                (
                    output_repo / ".git" / "objects" / "info" / "alternates"
                ).exists()
            )
            self.assertFalse((output_repo / ".git" / "logs").exists())
            self.assertFalse((output_repo / "later-secret.txt").exists())
            self.assertFalse((output_repo / "removed.txt").exists())
            self.assertTrue((output_repo / "value-link").is_symlink())
            self.assertTrue((output_repo / "run.sh").stat().st_mode & 0o111)
            self.assertEqual(
                self._git(source_repo, "rev-parse", f"{base}^{{tree}}"),
                self._git(output_repo, "rev-parse", "review-base^{tree}"),
            )
            self.assertEqual(
                self._git(source_repo, "rev-parse", f"{target}^{{tree}}"),
                self._git(output_repo, "rev-parse", "review-task^{tree}"),
            )
            fsck = self._git(
                output_repo,
                "fsck",
                "--full",
                "--no-reflogs",
                "--unreachable",
            )
            self.assertEqual("", fsck)

    def test_export_rejects_symlink_escape_and_removes_partial_output(self) -> None:
        from scripts.prepare_review_evaluation import (
            ReviewEvaluationError,
            export_isolated_task,
        )

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source_repo = root / "source"
            source_repo.mkdir()
            self._git(source_repo, "init", "-q")
            (source_repo / "base.txt").write_text("base\n", encoding="utf-8")
            base = self._commit(source_repo, "base")
            (source_repo / "escape").symlink_to("../outside")
            target = self._commit(source_repo, "target")
            output_repo = root / "isolated-task"

            with self.assertRaisesRegex(ReviewEvaluationError, "symlink.*escapes"):
                export_isolated_task(
                    source_repo=source_repo,
                    base_revision=base,
                    target_revision=target,
                    output_repo=output_repo,
                    task_namespace="unsafe-fixture",
                )

            self.assertFalse(output_repo.exists())

    def test_fetches_only_named_gerrit_patch_set_then_removes_staging(self) -> None:
        from scripts.prepare_review_evaluation import (
            ReviewEvaluationError,
            fetch_gerrit_patch_set_task,
        )

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source_repo = root / "source"
            source_repo.mkdir()
            self._git(source_repo, "init", "-q")
            (source_repo / "value.c").write_text("int value = 1;\n", encoding="utf-8")
            base = self._commit(source_repo, "base")
            (source_repo / "value.c").write_text("int value = 2;\n", encoding="utf-8")
            target = self._commit(source_repo, "review target")
            (source_repo / "revealed-answer.txt").write_text(
                "later review answer\n", encoding="utf-8"
            )
            self._commit(source_repo, "later answer")

            remote = root / "gerrit.git"
            subprocess.run(
                ["git", "clone", "--bare", "-q", str(source_repo), str(remote)],
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            patch_set_ref = "refs/changes/21/64121/13"
            self._git(remote, "update-ref", patch_set_ref, target)
            staging_root = root / "staging"
            staging_root.mkdir()
            output_repo = root / "isolated-task"

            result = fetch_gerrit_patch_set_task(
                remote_url=remote.as_uri(),
                patch_set_ref=patch_set_ref,
                expected_target_commit=target,
                output_repo=output_repo,
                task_namespace="hygon-blind-fixture",
                staging_root=staging_root,
            )

            self.assertRegex(result["task_id"], r"^TASK-[0-9A-F]{16}$")
            self.assertEqual([], list(staging_root.iterdir()))
            self.assertEqual([], self._git(output_repo, "remote").splitlines())
            self.assertFalse((output_repo / "revealed-answer.txt").exists())
            self.assertEqual(
                self._git(source_repo, "rev-parse", f"{base}^{{tree}}"),
                self._git(output_repo, "rev-parse", "review-base^{tree}"),
            )
            self.assertEqual(
                self._git(source_repo, "rev-parse", f"{target}^{{tree}}"),
                self._git(output_repo, "rev-parse", "review-task^{tree}"),
            )
            self.assertEqual(
                2, int(self._git(output_repo, "rev-list", "--all", "--count"))
            )
            with self.assertRaisesRegex(ReviewEvaluationError, "expected commit"):
                fetch_gerrit_patch_set_task(
                    remote_url=remote.as_uri(),
                    patch_set_ref=patch_set_ref,
                    expected_target_commit="0" * 40,
                    output_repo=root / "wrong-target-task",
                    task_namespace="hygon-blind-fixture",
                    staging_root=staging_root,
                )
            self.assertEqual([], list(staging_root.iterdir()))
            self.assertFalse((root / "wrong-target-task").exists())


class ReviewABRunnerTests(unittest.TestCase):
    @staticmethod
    def _accepted_gate_audit() -> dict[str, object]:
        return {
            "schema_version": 2,
            "result": "accepted",
            "review_exit_status": 0,
            "review_stage": "verification",
            "context_id": "a" * 64,
            "snapshot_digest": "b" * 64,
            "pre_external_state_digest": "c" * 64,
            "post_external_state_digest": "c" * 64,
            "pre_sealed_context_digest": "d" * 64,
            "post_sealed_context_digest": "d" * 64,
            "required_experience_ids": ["HG-EXP-ONE"],
            "output_sha256": "e" * 64,
            "ordinary_candidate_digest": "f" * 64,
            "ordinary_review": {
                "exit_status": 0,
                "output_size": 10,
                "output_sha256": "f" * 64,
            },
            "verification_review": {
                "exit_status": 0,
                "output_size": 20,
                "output_sha256": "e" * 64,
            },
            "failure_reason": None,
        }

    @staticmethod
    def _git(repository: Path, *arguments: str) -> str:
        completed = subprocess.run(
            ["git", "-C", str(repository), *arguments],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        return completed.stdout.strip()

    def _task_repo(self, root: Path) -> Path:
        repository = root / "task"
        repository.mkdir()
        self._git(repository, "init", "-q")
        self._git(repository, "config", "user.name", "A/B Test")
        self._git(repository, "config", "user.email", "ab@example.invalid")
        (repository / "value.c").write_text("int value = 1;\n", encoding="utf-8")
        self._git(repository, "add", "value.c")
        self._git(repository, "commit", "-q", "-m", "base")
        self._git(repository, "branch", "review-base")
        (repository / "value.c").write_text("int value = 2;\n", encoding="utf-8")
        self._git(repository, "commit", "-q", "-am", "task")
        self._git(repository, "branch", "-M", "review-task")
        return repository

    def test_review_arguments_freeze_model_effort_and_target(self) -> None:
        from scripts.run_review_ab import DISABLED_CODEX_FEATURES, review_arguments

        arguments = review_arguments("gpt-5.6-sol", "max")

        self.assertEqual(["exec", "review"], arguments[:2])
        self.assertIn('model="gpt-5.6-sol"', arguments)
        self.assertIn('model_reasoning_effort="max"', arguments)
        self.assertIn('web_search="disabled"', arguments)
        self.assertIn("--ephemeral", arguments)
        self.assertIn("--ignore-user-config", arguments)
        self.assertIn("--ignore-rules", arguments)
        for feature in DISABLED_CODEX_FEATURES:
            pairs = [arguments[i : i + 2] for i in range(len(arguments) - 1)]
            self.assertIn(["--disable", feature], pairs)
        self.assertEqual(["--base", "review-base"], arguments[-2:])

    def test_timeout_kills_descendants_that_start_a_new_session(self) -> None:
        from scripts.run_review_ab import _run_process

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            child_pid_path = root / "child.pid"
            script = """
import os
from pathlib import Path
import signal
import subprocess
import sys

child = subprocess.Popen(
    [sys.executable, "-c", "import signal,time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(60)"],
    start_new_session=True,
)
Path(sys.argv[1]).write_text(str(child.pid), encoding="ascii")
child.wait()
"""
            started = time.monotonic()
            returncode, _stdout, _stderr, timed_out = _run_process(
                [sys.executable, "-c", script, str(child_pid_path)],
                cwd=root,
                environment=dict(os.environ),
                timeout=1,
            )

            self.assertTrue(timed_out)
            self.assertEqual(124, returncode)
            self.assertLess(time.monotonic() - started, 8)
            child_pid = int(child_pid_path.read_text(encoding="ascii"))
            deadline = time.monotonic() + 2
            while Path(f"/proc/{child_pid}").exists() and time.monotonic() < deadline:
                time.sleep(0.05)
            self.assertFalse(Path(f"/proc/{child_pid}").exists())

    def test_task_identity_allows_only_generated_review_context_after_run(self) -> None:
        from scripts.run_review_ab import ReviewABError, task_tree_identity

        with tempfile.TemporaryDirectory() as temporary:
            repository = self._task_repo(Path(temporary))
            expected = task_tree_identity(repository)
            context = repository / ".humanize/gerrit-review/context.json"
            context.parent.mkdir(parents=True)
            context.write_text("{}\n", encoding="utf-8")

            self.assertEqual(
                expected,
                task_tree_identity(repository, allow_review_runtime=True),
            )
            with self.assertRaisesRegex(ReviewABError, "not clean"):
                task_tree_identity(repository)
            (repository / "unexpected.txt").write_text("leak\n", encoding="utf-8")
            with self.assertRaisesRegex(ReviewABError, "unexpected runtime"):
                task_tree_identity(repository, allow_review_runtime=True)

    def test_task_copy_does_not_mutate_or_hardlink_git_metadata(self) -> None:
        from scripts.run_review_ab import _copy_task_tree

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            repository = self._task_repo(root)
            source_exclude = repository / ".git/info/exclude"
            original = source_exclude.read_bytes()
            destination = root / "copy"

            _copy_task_tree(repository, destination)

            self.assertEqual(original, source_exclude.read_bytes())
            self.assertIn(".humanize/", (destination / ".git/info/exclude").read_text())
            self.assertNotEqual(
                source_exclude.stat().st_ino,
                (destination / ".git/info/exclude").stat().st_ino,
            )

    def test_task_manifest_cannot_escape_the_frozen_task_root(self) -> None:
        from scripts.run_review_ab import ReviewABError, load_tasks

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            tasks = root / "tasks"
            tasks.mkdir()
            manifest = root / "manifest.json"
            manifest.write_text(
                json.dumps(
                    {
                        "schema_version": 1,
                        "kind": "review_ab_tasks",
                        "tasks": [
                            {
                                "task_id": "TASK-ONE",
                                "project": "hgcc",
                                "change_number": 1,
                                "repository": "../outside",
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )

            with self.assertRaisesRegex(ReviewABError, "unsafe"):
                load_tasks(manifest, tasks)

    def test_review_sandbox_exposes_only_declared_baseline_inputs(self) -> None:
        from scripts.run_review_ab import review_sandbox_arguments

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            package = root / "codex-package"
            binary = package / "vendor/arch/bin/codex"
            binary.parent.mkdir(parents=True)
            binary.write_bytes(b"codex")
            repository = root / "task"
            repository.mkdir()
            codex_home = root / "codex-home"
            codex_home.mkdir()
            runtime = root / "runtime"
            runtime.mkdir()

            arguments = review_sandbox_arguments(
                bwrap=Path("/usr/bin/bwrap"),
                package_root=package,
                package_binary=binary,
                repository=repository,
                codex_home=codex_home,
                runtime_directory=runtime,
                review_arguments=("exec", "review", "--base", "review-base"),
                treatment_control=None,
                proxy_environment={},
            )

        self.assertIn("--unshare-all", arguments)
        self.assertIn("--share-net", arguments)
        self.assertNotIn("--clearenv", arguments)
        self.assertIn(
            ["--ro-bind", str(package.resolve()), "/opt/codex-package"],
            [arguments[index : index + 3] for index in range(len(arguments) - 2)],
        )
        self.assertIn(
            ["--ro-bind", "/etc/alternatives", "/etc/alternatives"],
            [arguments[index : index + 3] for index in range(len(arguments) - 2)],
        )
        self.assertIn(
            ["--bind", str(repository.resolve()), "/workspace"],
            [arguments[index : index + 3] for index in range(len(arguments) - 2)],
        )
        self.assertIn(
            ["--bind", str(runtime.resolve()), "/runtime"],
            [arguments[index : index + 3] for index in range(len(arguments) - 2)],
        )
        self.assertIn(
            ["--setenv", "XDG_RUNTIME_DIR", "/runtime"],
            [arguments[index : index + 3] for index in range(len(arguments) - 2)],
        )
        self.assertIn(
            ["--setenv", "GIT_CONFIG_NOSYSTEM", "1"],
            [arguments[index : index + 3] for index in range(len(arguments) - 2)],
        )
        self.assertIn(
            ["--setenv", "GIT_CONFIG_GLOBAL", "/dev/null"],
            [arguments[index : index + 3] for index in range(len(arguments) - 2)],
        )
        self.assertNotIn("/control", arguments)
        separator = arguments.index("--")
        self.assertEqual(
            [
                "/opt/codex-package/vendor/arch/bin/codex",
                "exec",
                "review",
                "--base",
                "review-base",
            ],
            arguments[separator + 1 :],
        )

    def test_review_sandbox_mounts_treatment_control_read_only(self) -> None:
        from scripts.run_review_ab import review_sandbox_arguments

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            package = root / "codex-package"
            binary = package / "vendor/arch/bin/codex"
            binary.parent.mkdir(parents=True)
            binary.write_bytes(b"codex")
            repository = root / "task"
            repository.mkdir()
            codex_home = root / "codex-home"
            codex_home.mkdir()
            runtime = root / "runtime"
            runtime.mkdir()
            control = root / "control"
            control.mkdir()

            arguments = review_sandbox_arguments(
                bwrap=Path("/usr/bin/bwrap"),
                package_root=package,
                package_binary=binary,
                repository=repository,
                codex_home=codex_home,
                runtime_directory=runtime,
                review_arguments=("exec", "review", "--base", "review-base"),
                treatment_control={"root": control},
                proxy_environment={"https_proxy": "http://proxy.invalid:8080"},
            )

        triples = [arguments[index : index + 3] for index in range(len(arguments) - 2)]
        self.assertIn(["--ro-bind", str(control.resolve()), "/control"], triples)
        self.assertIn(
            ["--setenv", "GCC_REVIEW_GATE_CONFIG", "/control/review-config/gerrit-review-gate.json"],
            triples,
        )
        self.assertIn(
            ["--setenv", "https_proxy", "http://proxy.invalid:8080"], triples
        )
        separator = arguments.index("--")
        self.assertEqual(
            "/control/skills/gcc-skill/helpers/gcc-review-codex-shim",
            arguments[separator + 1],
        )

    def test_run_review_ab_executes_both_arms_through_the_sandbox(self) -> None:
        from scripts.run_review_ab import run_review_ab

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            repository = self._task_repo(root)
            package = root / "node_modules/@openai/codex-linux-x64"
            codex = package / "vendor/arch/bin/codex"
            codex.parent.mkdir(parents=True)
            codex.write_bytes(b"fake codex")
            codex.chmod(0o755)
            auth = root / "auth.json"
            auth.write_text("{}\n", encoding="utf-8")
            inputs = []
            for name in ("corpus.json", "sources.jsonl", "intents.jsonl", "experiences.json"):
                path = root / name
                path.write_text("[]\n", encoding="utf-8")
                inputs.append(path)

            def fake_run(**job: object) -> dict[str, object]:
                task = job["task"]
                return {"task_id": task["task_id"], "arm": job["arm"]}

            with mock.patch(
                "scripts.run_review_ab._run_arm", side_effect=fake_run
            ) as run_arm:
                run_review_ab(
                    tasks=(
                        {
                            "task_id": "TASK-ONE",
                            "project": "hgcc-plugin",
                            "change_number": 1,
                            "repository": repository,
                        },
                    ),
                    repository_root=Path(__file__).resolve().parents[1],
                    output_dir=root / "run",
                    codex=codex,
                    auth_source=auth,
                    corpus_manifest=inputs[0],
                    sources=inputs[1],
                    intents=inputs[2],
                    experiences=inputs[3],
                    model="gpt-5.6-sol",
                    effort="max",
                    timeout=1800,
                    concurrency=2,
                    seed="sandbox-test",
                    bwrap=Path("/usr/bin/bwrap"),
                )

        jobs = [call.kwargs for call in run_arm.call_args_list]
        self.assertEqual(2, len(jobs))
        for job in jobs:
            self.assertEqual("/usr/bin/bwrap", job["command"][0])
        baseline = next(job for job in jobs if job["arm"] == "baseline")
        treatment = next(job for job in jobs if job["arm"] == "treatment")
        self.assertNotIn("/control", baseline["command"])
        self.assertIn("/control", treatment["command"])
        self.assertIsNone(baseline["gate_runtime"])
        self.assertIsInstance(treatment["gate_runtime"], Path)

    def test_treatment_audit_rejects_a_gate_finding(self) -> None:
        from scripts.run_review_ab import ReviewABError, validate_treatment_audit

        with tempfile.TemporaryDirectory() as temporary:
            runtime = Path(temporary)
            audits = runtime / "gcc-workflow-agents-review-gate/audits"
            audits.mkdir(parents=True)
            audit = {
                "schema_version": 2,
                "result": "gate_finding",
                "review_exit_status": 0,
                "review_stage": "verification",
                "context_id": "a" * 64,
                "snapshot_digest": "b" * 64,
                "pre_external_state_digest": "c" * 64,
                "post_external_state_digest": "c" * 64,
                "pre_sealed_context_digest": "d" * 64,
                "post_sealed_context_digest": "d" * 64,
                "required_experience_ids": ["HG-EXP-ONE"],
                "output_sha256": "e" * 64,
                "ordinary_candidate_digest": "f" * 64,
                "ordinary_review": {
                    "exit_status": 0,
                    "output_size": 10,
                    "output_sha256": "f" * 64,
                },
                "verification_review": {
                    "exit_status": 0,
                    "output_size": 10,
                    "output_sha256": "e" * 64,
                },
                "failure_reason": "duplicate footer",
            }
            (audits / "audit-test.json").write_text(json.dumps(audit) + "\n")

            with self.assertRaisesRegex(ReviewABError, "did not accept"):
                validate_treatment_audit(
                    runtime,
                    expected_context_id="a" * 64,
                    expected_experience_ids=["HG-EXP-ONE"],
                )

    def test_treatment_audit_requires_a_bound_two_stage_pipeline(self) -> None:
        from scripts.run_review_ab import ReviewABError, validate_treatment_audit

        with tempfile.TemporaryDirectory() as temporary:
            runtime = Path(temporary)
            audits = runtime / "gcc-workflow-agents-review-gate/audits"
            audits.mkdir(parents=True)
            audit = self._accepted_gate_audit()
            audit_path = audits / "audit-test.json"
            audit_path.write_text(json.dumps(audit) + "\n")

            validated = validate_treatment_audit(
                runtime,
                expected_context_id="a" * 64,
                expected_experience_ids=["HG-EXP-ONE"],
            )
            self.assertEqual(audit, validated["audit"])

            audit["ordinary_candidate_digest"] = "9" * 64
            audit_path.write_text(json.dumps(audit) + "\n")
            with self.assertRaisesRegex(ReviewABError, "both review stages"):
                validate_treatment_audit(
                    runtime,
                    expected_context_id="a" * 64,
                    expected_experience_ids=["HG-EXP-ONE"],
                )


if __name__ == "__main__":
    unittest.main()
