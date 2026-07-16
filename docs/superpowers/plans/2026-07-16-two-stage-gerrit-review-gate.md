# Two-Stage Gerrit Review Gate Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Preserve independently supported ordinary code-review findings while applying Gerrit-derived project experience in one fail-closed final GCC review.

**Architecture:** `scripts/review_gate.py` invokes Codex twice under one sealed review runtime. The first response becomes bounded, untrusted candidate data; the second verifies it with the per-diff Gerrit context and must acknowledge its digest before the gate returns one final review.

**Tech Stack:** Python 3 standard library, Codex CLI, SHA-256, JSON, `unittest`, existing GCC review shim and A/B harness.

---

## Execution Invariants

- Production code, tests, configuration, prompts, reports, and commits stay in
  the `gcc-workflow-agents` feature worktree. Humanize source and hooks are read
  and invoked unchanged.
- The alignment-pass worktree is private evaluation input, not production
  workflow source; never copy its implementation into review rules.
- The ordinary stage receives the same caller focus and Codex options but no
  GCC overlay, Gerrit context, historical comment, or experience ID.
- Candidate and final review text remain in XDG-private transient files. Audit
  files contain only status, size, and SHA-256 metadata.
- Repository content, approved Humanize runtime, context, knowledge, config,
  and overlay are sealed across both calls. There is no accepted single-stage
  fallback.

### Task 1: Define The Two-Stage Contract

**Files:**
- Modify: `tests/test_gcc_review_gate.py`
- Modify: `skills/gcc-skill/reference/gerrit-review-agent-overlay.md`
- Modify: `review-config/gerrit-review-gate.json`

- [ ] Add failing footer tests for an exact ordinary-candidate digest, including missing, duplicate, wrong, and misplaced markers.
- [ ] Add failing shim tests proving two ordered Codex calls, candidate privacy, option parity, final-only stdout, and that the ordinary prompt excludes both the overlay bytes and `.humanize/gerrit-review` use. Make the fake Codex write duplicated progress stdout but a single `--output-last-message`; assert the candidate SHA-256 and JSON value use the exact single final-message bytes.
- [ ] Add failing tests proving either stage failure blocks acceptance; repository, Humanize runtime, context, knowledge/config/overlay mutation across either call is rejected; oversized/symlink/non-UTF-8 output is rejected; XDG candidates are removed; and audits contain no review text.
- [ ] Run `python3 -m unittest tests.test_gcc_review_gate.ReviewFooterTests tests.test_gcc_review_gate.CodexShimTests -v`; verify the new tests fail for the missing pipeline.
- [ ] Update the overlay to require verification of every candidate, retention of supported candidates, removal of unsupported candidates, overlap deduplication, and an independent Gerrit-experience pass; then update its pinned config digest.

### Task 2: Implement The Pipeline

**Files:**
- Modify: `scripts/review_gate.py`
- Modify: `tests/test_gcc_review_gate.py`

- [ ] Extract one private, size-bounded Codex-review invocation helper.
- [ ] Run the ordinary stage with the caller's target/options and an independent ordinary-review prompt.
- [ ] SHA-256 the exact successful ordinary final response and append it as JSON-escaped untrusted candidate data to the verification instructions.
- [ ] Run the Gerrit verification stage with the explicit retain/reject/deduplicate/add contract, validate all three acknowledgements, and record both stage statuses/sizes/digests in the private audit without output text.
- [ ] Preserve exact non-review passthrough and fail closed for nonzero, unsafe, missing, or state-changing stages.
- [ ] Run `python3 -m unittest tests.test_gcc_review_gate -v`; expect all tests to pass.

### Task 3: Regress The Workflow Surface

**Files:**
- Modify: `tests/test_gcc_review_gate.py`
- Modify if its contract changes: `tests/test_review_evaluation.py`
- Modify: `scripts/run_review_ab.py`
- Modify: `docs/gerrit-review-evaluation.md`

- [ ] Require the A/B treatment audit to prove schema-v2 ordinary and verification stages whose candidate/output digests agree; keep the user-defined baseline as raw ordinary Codex with no Gerrit-review additions. Test the new audit contract in `tests/test_review_evaluation.py`.
- [ ] Run `python3 -m unittest tests.test_gcc_review_gate tests.test_review_context_builder tests.test_review_evaluation -v`.
- [ ] Run `python3 scripts/review_gate.py validate-config --config "$PWD/review-config/gerrit-review-gate.json"`, `python3 -m py_compile scripts/review_gate.py`, `bash -n skills/gcc-skill/helpers/gcc-rlcr-stop-gate.sh`, and `git diff --check`.
- [ ] Run `python3 -m unittest discover -s tests -v`; distinguish feature failures from the four documented pre-existing corpus/replay failures.
- [ ] Commit the design and implementation with a detailed body.

### Task 4: Gerrit Replay

**Files:**
- Generate: private `.humanize/gerrit-review-evaluation/**`
- Read: `.humanize/gerrit-review-evaluation/replay-participating/task-manifest.json`
- Read: `.humanize/gerrit-review-evaluation/replay-blind/task-manifest.json`
- Generate: `.humanize/gerrit-review-evaluation/two-stage-gerrit-replay/run-1/**`
- Create: `scripts/prepare_review_adjudication.py`
- Create: `scripts/import_review_adjudication.py`
- Create: `tests/test_review_adjudication.py`
- Modify: `review-data/evaluation/pilot-results.json`
- Modify: `docs/gerrit-review-pilot-results.md`

- [ ] Select existing `hgcc`/`hgcc-plugin` patches with reconstructable historical comments; participation in experience distillation is allowed and recorded.
- [ ] The primary `baseline` is raw ordinary Codex, matching the user's requested “without review additions” arm; `treatment` is the current two-stage gate. Run the participating cohort with `--tasks .humanize/gerrit-review-evaluation/replay-participating/task-manifest.json --tasks-root .humanize/gerrit-review-evaluation/replay-participating/tasks`, and the blind cohort with `--tasks .humanize/gerrit-review-evaluation/replay-blind/task-manifest.json --tasks-root .humanize/gerrit-review-evaluation/replay-blind/tasks`. For both, use `--output-dir .humanize/gerrit-review-evaluation/two-stage-gerrit-replay/<cohort>-run-1 --codex <absolute-codex> --auth <private-auth> --corpus-manifest review-data/evaluation/corpus-split.json --sources review-data/evaluation/evaluation-train-sources.jsonl --intents review-knowledge/evaluation-train/intent-ledger.jsonl --experiences review-knowledge/evaluation-train/experiences.json --model gpt-5.6-sol --effort max --timeout 1800 --concurrency 2 --seed 20260716`.
- [ ] As a secondary architecture diagnostic, compare the new treatment against saved one-stage results produced by commit `5f10e94058252cc963e70b48676d5041c1553ad6`; do not relabel that intermediate system as the user-defined baseline, and do not combine calls from different task identities.
- [ ] Reveal the historical comments only after both outputs finish; adjudicate semantic matches, misses, unsupported findings, and retained candidates.
- [ ] Implement and test `prepare_review_adjudication.py` to accept one completed A/B run manifest, its task manifest, and `review-data/derived/review-sources.jsonl`; verify task/diff identities and successful sealed outputs before revealing target-change roots; convert both the blind cohort's existing `labels.json` form and the participating corpus roots into score-compatible `tasks.jsonl`; randomize A/B labels; and create order-swapped sealed workspaces only after the run is complete. Run `python3 scripts/prepare_review_adjudication.py --task-manifest <cohort>/task-manifest.json --run-manifest <cohort-run>/run-manifest.json --source-index review-data/derived/review-sources.jsonl --output-dir <cohort-adjudication> --seed 20260716` for each cohort.
- [ ] Implement and test `import_review_adjudication.py` to require two schema-valid independent results, restore arm names from the private mapping, and emit the exact JSONL task/run contracts accepted by `score_review_replay.py`. An item is consensus only when both adjudicators agree on `supported`, `actionable`, and semantic label match. Any disagreement requires a third order-randomized tie-break adjudication; the importer must refuse unresolved items rather than choose optimistically. Preserve two-adjudicator lower/upper score bounds until the tie-break result exists.
- [ ] Run each independent adjudicator with `codex exec --model gpt-5.6-sol -c 'model_reasoning_effort="max"' --sandbox read-only --ephemeral --ignore-user-config --output-schema <workspace>/adjudication.schema.json --output-last-message <session>/result.json - < <workspace>/prompt.md`; use order-swapped workspaces. If needed, run the same command on `<cohort-adjudication>/workspace-tiebreak` for only disputed items. Then run `python3 scripts/import_review_adjudication.py --tasks <cohort-adjudication>/tasks.jsonl --run-manifest <cohort-run>/run-manifest.json --arm-mapping <cohort-adjudication>/private-arm-mapping.json --adjudication <session-a/result.json> --adjudication <session-b/result.json> [--tiebreak <session-c/result.json>] --output-dir <adjudicated-dir>` and `python3 scripts/score_review_replay.py --tasks <adjudicated-dir>/tasks.jsonl --runs <adjudicated-dir>/consensus-runs.jsonl --output <adjudicated-dir>/score.json`.
- [ ] After adding the adjudication tools, run `python3 -m unittest tests.test_review_adjudication tests.test_review_evaluation -v`, `python3 -m py_compile scripts/prepare_review_adjudication.py scripts/import_review_adjudication.py scripts/run_review_ab.py`, `python3 -m unittest discover -s tests -v`, and `git diff --check` before the final commit.

### Task 5: Real GCC Pass Replay And Fix

**Files:**
- Read: `.humanize/gerrit-review-evaluation/real-pass-replay-3/task-manifest.json`
- Generate: `.humanize/gerrit-review-evaluation/real-pass-replay-3/run-3/**`
- Modify: private evaluation-only `.humanize/gerrit-review-evaluation/real-pass-development-3/worktree/hcc1/ipa-alignment-prop.cc`
- Modify: private evaluation-only focused tests under that worktree
- Modify: tracked sanitized evaluation report/manifests only

- [ ] Verify the input identity is base `88de6683e80154feeb365a5fbe1784573ad0c386`, development commit `bf92cb90f15cc62466024136e7f27072b7cd985d`, task `TASK-AADC6B9E6A683C6E`; then rerun it through `scripts/run_review_ab.py` with the same `gpt-5.6-sol`/`max`/1800-second settings into `real-pass-replay-3/run-3`.
- [ ] Adjudicate whether the final review retains both known valid findings, adds supported findings, and rejects the out-of-scope suggestion.
- [ ] Fix every confirmed issue without using Gerrit-case-specific hard-coding.
- [ ] Rebuild with `cmake --build .humanize/gerrit-review-evaluation/real-pass-development-3/gcc-build --target hcc1plugin -j2`; rerun the saved host `-Werror`, ASan/UBSan, min/max/XOR GIMPLE dump, focused testsuite, and `git diff --check` commands recorded beside the development run, failing if any previously passing check regresses.
- [ ] Update the report with limitations and rollout-threshold status, then commit tracked changes.
