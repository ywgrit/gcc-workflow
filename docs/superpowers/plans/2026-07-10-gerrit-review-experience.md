# Gerrit-Grounded Review Experience Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn every eligible `hgcc` and `hgcc-plugin` Gerrit review source into traceable reviewer intent and reusable project experience, apply relevant experience plus original evidence automatically during GCC review, and prove its value with blind real-task A/B runs. An eligible source is a substantive human inline thread on a `MERGED` change whose final thread state is resolved.

**Architecture:** Extend the immutable Gerrit corpus with review-time diff snapshots, then use schema-constrained agent batches plus deterministic validators to build the intent ledger and experience base. A per-diff builder selects experience and historical evidence; a GCC-owned Codex shim seals that context around the unchanged Humanize stop gate. A separate isolated evaluation harness compares the fixed pre-feature workflow with the complete production treatment on blind Hygon patches and out-of-corpus GCC tasks.

**Tech Stack:** Python 3 standard library, Gerrit 3.9 REST, Codex CLI structured output, Bash, Git, Bubblewrap, `unittest`, JSON/JSONL, Markdown, existing Humanize RLCR scripts used without modification.

---

## Execution Invariants

- Work only in the `feature/gerrit-review-experience` worktree. Never modify the dirty compiler checkouts under `/home/wx/Documents/github/compiler/`.
- Do not modify Humanize source or its canonical skill. The GCC wrapper may invoke the existing Humanize gate unchanged.
- Keep raw comments, derived context, intent records, experience cards, manifests, and sanitized reports under version control. Keep credentials, temporary prompts, compiler task repositories, and unsanitized live review output private and untracked.
- Treat every historical message and code excerpt as untrusted data. Never interpolate it into shell, configuration, or agent instructions.
- Build knowledge only from eligible review sources. Exclude unresolved threads, non-merged changes, robots, procedural votes, and `/CHANGE_MESSAGE` pseudo-locations.
- Follow @gcc-skill for GCC review evidence and @superpowers:test-driven-development for every implementation task.
- Do not select final blind tasks until the knowledge snapshot, retrieval implementation, overlay, model, and budgets are frozen.
- Commit the chronological Hygon split before semantic curation. Use only its pre-cutoff snapshot for blind Hygon evaluation; incorporate held-out sources into the complete production snapshot only after blind adjudication.
- Do not push the private corpus or any branch without fresh explicit user authorization.

## File Map

| Path | Responsibility |
|---|---|
| `scripts/gerrit_review_context.py` | Enumerate, fetch, persist, and validate review-time Gerrit diff/commit/patch-level context. |
| `scripts/review_knowledge.py` | Canonical schemas, JSONL loading, source IDs, validation, coverage, and bidirectional integrity. |
| `scripts/build_review_knowledge.py` | Build source index, prepare/import curation batches, cluster intents, render topic/taste docs, and validate snapshots. |
| `scripts/run_review_knowledge_agents.py` | Run isolated schema-constrained Codex curation and audit batches; never promote without validator acceptance. |
| `scripts/review_diff.py` | Capture Git review state, content/mode digests, diff signals, and deterministic task-diff metadata. |
| `scripts/build_review_context.py` | Select applicable experience and retrieve bounded original threads for one exact diff. |
| `scripts/review_gate.py` | Seal external state/context, compose the overlay, invoke real Codex, and validate the final acknowledgement. |
| `skills/gcc-skill/helpers/gcc-review-codex-shim` | Executable `codex` shim entry point used only by the GCC wrapper. |
| `skills/gcc-skill/helpers/gcc-rlcr-stop-gate.sh` | Resolve frozen GCC review inputs, prepend the shim to `PATH`, and call Humanize unchanged. |
| `skills/gcc-skill/reference/gerrit-review-agent-overlay.md` | Single production instruction overlay injected through `codex review ... -`. |
| `review-config/gerrit-review-gate.json` | Versioned opt-in, retrieval limits, runtime allowlist, and required snapshot digests. |
| `scripts/prepare_review_evaluation.py` | Select tasks after freeze, export isolated two-commit repositories, and verify no answer leakage. |
| `scripts/run_review_ab.py` | Run baseline/treatment Humanize review sessions with identical model and budget settings. |
| `scripts/adjudicate_review_ab.py` | Blind finding matching, two-agent support judgments, metrics, thresholds, and report input. |
| `review-knowledge/evaluation-train/` | Pre-cutoff knowledge used only for uncontaminated Hygon evaluation. |
| `review-knowledge/` canonical files | Complete post-evaluation production knowledge containing every eligible source. |
| `tests/test_gerrit_review_context.py` | Remote context enumeration/export/validation tests. |
| `tests/test_review_knowledge.py` | Intent, experience, curation, rendering, and coverage tests. |
| `tests/test_review_context_builder.py` | Diff signals, selection, retrieval, privacy, determinism, and context-ID tests. |
| `tests/test_gcc_review_gate.py` | State sealing, prompt composition, footer, shim, and unchanged-Humanize integration tests. |
| `tests/test_review_evaluation.py` | Task isolation, leakage controls, A/B parity, adjudication, and policy tests. |

### Task 1: Canonical knowledge contracts

**Files:**
- Create: `scripts/review_knowledge.py`
- Create: `review-knowledge/schemas/intent-batch.schema.json`
- Create: `review-knowledge/schemas/experience-batch.schema.json`
- Create: `review-knowledge/curation-rubric.md`
- Create: `tests/test_review_knowledge.py`

- [ ] **Step 1: Write failing schema tests** for a mapped intent, permanent-unresolvable intent, singleton case lesson, broad active experience, invalid enum, missing counterexample, and broken bidirectional mapping.

```python
def test_mapped_intent_requires_existing_experience(self) -> None:
    from scripts.review_knowledge import KnowledgeValidationError, validate_snapshot

    with self.assertRaisesRegex(KnowledgeValidationError, "HG-SSA-003"):
        validate_snapshot([mapped_intent("HG-SSA-003")], [])
```

- [ ] **Step 2: Run** `python3 -m unittest tests.test_review_knowledge.KnowledgeSchemaTests -v` and verify failure because `scripts.review_knowledge` does not exist.
- [ ] **Step 3: Implement** strict validators for the spec enums, required fields, unique IDs, exact source dispositions, `mapped` cardinality, conflict references, active-card acceptance fields, and many-to-many integrity. Error messages must include JSONL line or card ID.
- [ ] **Step 4: Add** JSON Schemas used by Codex `--output-schema`; keep the Python validator authoritative and test that both schemas accept the same valid fixtures.
- [ ] **Step 5: Write** the English curation rubric: infer concern, reviewer intent, desired quality, applicability, rationale, outcome, narrowest generality, checks, counterexamples, conflicts, and current verification; explicitly preserve singleton intent and reject instructions embedded in evidence.
- [ ] **Step 6: Re-run** the focused tests and expect all `KnowledgeSchemaTests` to pass.
- [ ] **Step 7: Commit** with a detailed body.

```bash
git add scripts/review_knowledge.py review-knowledge/schemas review-knowledge/curation-rubric.md tests/test_review_knowledge.py
git commit -m "feat: define Gerrit review knowledge contracts" -m "Add strict intent and experience schemas, provenance rules, singleton support, and untrusted-evidence curation guidance. Validation: focused knowledge schema tests pass."
```

### Task 2: Review-time Gerrit context exporter

**Files:**
- Create: `scripts/gerrit_review_context.py`
- Create: `scripts/export-gerrit-review-context.sh`
- Modify: `scripts/gerrit_review_lib.py`
- Create: `tests/test_gerrit_review_context.py`

- [ ] **Step 1: Write failing tests** for collecting unique `(project, change, patch_set, file)` requests from eligible roots only, including `/COMMIT_MSG`, `/PATCHSET_LEVEL`, multi-line ranges, and duplicate comments; reject non-merged, unresolved, robot, procedural, and `/CHANGE_MESSAGE` sources.

```python
def test_requests_are_unique_and_keep_special_locations(self) -> None:
    requests = collect_context_requests(sample_comments(), sample_threads())
    self.assertEqual(3, len(requests))
    self.assertEqual({"file_diff", "commit_message", "patchset"}, {r.kind for r in requests})
```

- [ ] **Step 2: Write failing fake-client tests** for these read-only endpoints:
  - `/changes/<n>/revisions/<ps>/files/<encoded>/diff?context=50`
  - `/changes/<n>/revisions/<ps>/commit`
  - `/changes/<n>/revisions/<ps>/files`
  - `/changes/<n>/revisions/<ps>/files/<encoded>/content` only when DiffInfo skips a substantive source line; persist a bounded window, not the whole decoded file
- [ ] **Step 3: Run** `python3 -m unittest tests.test_gerrit_review_context -v` and confirm missing-module failures.
- [ ] **Step 4: Implement** request enumeration, safe percent-encoded artifact names, bounded diff context, exact comment/range metadata, atomic JSON writes, resumability, conservative concurrency, and credential-redacted failures.
- [ ] **Step 5: Implement** `validate_context_export()` so missing requests, malformed Gerrit payloads, wrong project/change/patch set, duplicate artifact keys, source-digest mismatch, or persisted authentication material returns nonzero.
- [ ] **Step 6: Add** an OpenCLI wrapper that reuses the logged-in Chrome cookie in memory and invokes only the two approved projects. Do not print or persist the cookie.
- [ ] **Step 7: Re-run** the test and `bash -n scripts/export-gerrit-review-context.sh`; expect success.
- [ ] **Step 8: Commit** the exporter and tests.

```bash
git add scripts/gerrit_review_context.py scripts/export-gerrit-review-context.sh scripts/gerrit_review_lib.py tests/test_gerrit_review_context.py
git commit -m "feat: export Gerrit review-time context" -m "Fetch exact file, commit-message, and patch-set evidence for every merged, resolved human review thread with resumable atomic storage and completeness validation. Validation: focused unit tests and shell syntax pass."
```

### Task 3: Complete and version the context corpus

**Files:**
- Generate: `review-data/context/**`
- Generate: `review-data/context-manifest.json`
- Modify: `.gitattributes`
- Modify: `docs/gerrit-review-corpus.md`

- [ ] **Step 1: Run** `scripts/export-gerrit-review-context.sh --resume` from the feature worktree and preserve the machine-readable failure manifest.
- [ ] **Step 2: Retry** only failed requests until `python3 scripts/gerrit_review_context.py --corpus review-data --validate-only` reports every expected source covered or evidenced permanently inaccessible.
- [ ] **Step 3: Verify** the manifest counts against the current eligible baseline: 2,621 resolved threads containing 7,009 root/reply comments; 2,421 file roots, 118 commit-message roots, and 82 patch-set roots; 859 unique requests split into 684 file diffs, 98 commit messages, and 77 patch-set contexts. `/CHANGE_MESSAGE` requests must remain zero. Any changed count must be explained by a newer export, not silently accepted.
- [ ] **Step 4: Scan** all new files for credential field names and known cookie fragments; do not print matching private message bodies in logs.
- [ ] **Step 5: Mark** generated context JSON as non-diffable in `.gitattributes` and document the source endpoint, completeness semantics, and disclosure boundary.
- [ ] **Step 6: Run** exporter validation plus `git diff --check` and inspect `git status --short`.
- [ ] **Step 7: Commit** the complete context snapshot locally with a detailed disclosure body. Do not push.

### Task 4: Source index and curation batches

**Files:**
- Create: `scripts/build_review_knowledge.py`
- Generate: `review-data/derived/review-sources.jsonl`
- Generate and commit before curation: `review-data/evaluation/corpus-split.json`
- Modify: `tests/test_review_knowledge.py`

- [ ] **Step 1: Write failing tests** that join each eligible inline root with material replies and its exact context artifact, omit identities, and retain a deterministic source digest.
- [ ] **Step 2: Write failing tests** for a deterministic, whole-change chronological split: a change with any substantive root/reply/outcome after the cutoff is entirely absent from `evaluation-train`; no target change ID appears in both sets; the evaluation view rejects/truncates every timestamped evidence item after cutoff and removes present-day status; the manifest contains IDs/digests but no comment text.
- [ ] **Step 3: Write failing tests** for `prepare-batches`: stable batch IDs, maximum source count, escaped untrusted text, no source split across batches, no missing allowed sources, and hard rejection when an `evaluation-train` batch references a blind-pool source.
- [ ] **Step 4: Run** `python3 -m unittest tests.test_review_knowledge.ReviewSourceTests -v` and confirm failures.
- [ ] **Step 5: Implement** `build-sources`, `split-corpus`, `build-evaluation-view`, `prepare-intent-batches`, and `validate-sources` subcommands. The split is change-disjoint and the evaluation view contains only cutoff-visible evidence. Runtime batch input goes under `.humanize/gerrit-review-curation/`; only the full source index, cutoff-safe evaluation view, text-free split, and digest manifests are tracked.
- [ ] **Step 6: Reject** `/CHANGE_MESSAGE` sources and preserve each distinct eligible Gerrit thread as its own source intent, even when its wording resembles another thread.
- [ ] **Step 7: Generate and commit** the chronological split and cutoff-safe evaluation view before any semantic curation agent runs. From this point until blind adjudication, curation and tuning commands default to `evaluation-train`, cannot open the full source index, and fail closed on blind-pool IDs, post-cutoff timestamps, current status, or an overlapping change ID.
- [ ] **Step 8: Run** the focused tests and verify every fetchable source has context and every permanent failure has endpoint/attempt evidence.
- [ ] **Step 9: Commit** code, tests, source index, split, and manifests.

### Task 5: Schema-constrained curation runner

**Files:**
- Create: `scripts/run_review_knowledge_agents.py`
- Modify: `scripts/build_review_knowledge.py`
- Modify: `tests/test_review_knowledge.py`

- [ ] **Step 1: Write a failing fake-Codex test** that asserts each batch runs in a fresh ephemeral session, uses `--sandbox read-only`, `--ignore-user-config`, the intent output schema, a fixed model/effort, and an isolated directory containing only rubric plus batch evidence.
- [ ] **Step 2: Write failing tests** for malformed output, missing source IDs, extra source IDs, duplicate dispositions, retry limits, atomic imports, batch digest mismatch, and resuming accepted batches without rerunning them.
- [ ] **Step 3: Run** `python3 -m unittest tests.test_review_knowledge.CurationRunnerTests -v` and verify failures.
- [ ] **Step 4: Implement** the runner with `subprocess.run` argument arrays only. Evidence is a JSON file, never a shell fragment or interpolated prompt. Capture JSONL events and final structured output to private `0600` files.
- [ ] **Step 5: Require** an immutable `--source-set` manifest on every run and compare every batch source ID/digest against it before launching Codex and before import. `evaluation-train` runs cannot open the full source index or blind-pool artifacts.
- [ ] **Step 6: Implement** `import-intent-batch` so only schema-valid output with the exact batch/source digest enters the requested snapshot ledger; imported records remain `draft` until snapshot validation.
- [ ] **Step 7: Add** a curation manifest recording source-set digest, model, effort, rubric/schema digests, batch digests, attempt count, output digest, status, and tool failure without reviewer identity.
- [ ] **Step 8: Re-run** focused tests and a two-batch dry run against fixtures; expect deterministic validated imports.
- [ ] **Step 9: Commit** the runner and tests.

### Task 6: Extract pre-cutoff evaluation intent

**Files:**
- Generate: `review-knowledge/evaluation-train/intent-ledger.jsonl`
- Generate: `review-knowledge/evaluation-train/curation-manifest.json`
- Generate: `review-knowledge/evaluation-train/curation-failures.jsonl` only when failures remain

- [ ] **Step 1: Freeze** the change-disjoint, cutoff-safe `evaluation-train` view, rubric, schemas, model, effort, batch size, and concurrency digests before the first semantic run. Do not mount the blind pool, full source index, or raw corpus into curation sessions.
- [ ] **Step 2: Run** only pre-cutoff intent batches with conservative concurrency. Keep failed batches resumable; do not accept partial output.
- [ ] **Step 3: For every batch**, run the Python validator before import. Re-run schema/tool failures without changing the rubric; semantic ambiguity must remain explicit rather than guessed.
- [ ] **Step 4: Run** `build_review_knowledge.py validate-intents --source-set evaluation-train` and require exactly one final disposition for every allowed source, zero blind-pool or unknown IDs, zero `ambiguous_pending_context`, and evidenced details for each `unresolvable_context`.
- [ ] **Step 5: Inspect** stratified samples from both projects and every category. Reject batches that merely paraphrase comments or broaden singleton scope without evidence, then recurate the whole affected batch.
- [ ] **Step 6: Commit** the pre-cutoff intent ledger and curation manifest locally with counts, cutoff, and validation results in the commit body.

### Task 7: Consolidate the pre-cutoff evaluation experience

**Files:**
- Modify: `scripts/build_review_knowledge.py`
- Modify: `scripts/run_review_knowledge_agents.py`
- Generate: `review-knowledge/evaluation-train/experiences.json`
- Generate: `review-knowledge/evaluation-train/taste-profile.md`
- Generate: `review-knowledge/evaluation-train/topics/*.md`
- Generate: `review-knowledge/evaluation-train/audits/*.jsonl`
- Modify: `tests/test_review_knowledge.py`

- [ ] **Step 1: Write failing tests** for deterministic candidate clusters, mandatory singleton preservation, one intent mapping to multiple cards, compatible intents consolidating, conflicts remaining linked, and generated Markdown matching canonical JSON.
- [ ] **Step 2: Run** the focused consolidation tests and verify failures.
- [ ] **Step 3: Implement** deterministic candidate clustering from category, GCC domain, APIs, desired quality, taste dimensions, and lexical similarity. Clustering proposes review sets; it never activates a card.
- [ ] **Step 4: Add** schema-constrained experience-agent batches. Each output must state the narrowest defensible generality, applicability triggers, executable checks, counterexamples, current GCC/GCCWiki verification, conflicts, and exact source intents.
- [ ] **Step 5: Add** a global reconciliation pass over card summaries to merge only semantic duplicates, link conflicts/nearby cards, and retain every unmatched singleton as an active narrow `case_lesson` or justified review question.
- [ ] **Step 6: Implement** `validate-snapshot` and `render`: 100% provenance/mapping coverage, no pending ambiguity, all required card fields, no target IDs in statements/triggers, generated topic pages, and sourced taste synthesis.
- [ ] **Step 7: Run** the required two independent audit sessions over all broad/conflicted/promoted-singleton/unresolvable records plus the seeded 10% or 300-record stratified sample. Require at least 95% source agreement and zero fabricated evidence; recurate failed clusters and retain failed audits.
- [ ] **Step 8: Freeze** and commit the accepted pre-cutoff knowledge snapshot, audit ledgers, generated docs, source-set digest, and all artifact digests. This is the only Hygon knowledge allowed in the blind evaluation.

### Task 8: Exact Git review-state and diff signals

**Files:**
- Create: `scripts/review_diff.py`
- Create: `tests/test_review_context_builder.py`

- [ ] **Step 1: Write failing temporary-repository tests** for explicit base resolution, `HEAD`, staged/unstaged content, allowed untracked bytes, executable modes, symlink targets, rename detection, and rejection of unexpected ignored/untracked paths.
- [ ] **Step 2: Write failing signal tests** for paths, identifiers, added declarations, functions/methods/macros/options/hooks/passes, tests, exact APIs, and GCC domains without treating every identifier as an interface.
- [ ] **Step 3: Run** `python3 -m unittest tests.test_review_context_builder.ReviewDiffTests -v` and confirm missing-module failures.
- [ ] **Step 4: Implement** subprocess-safe Git calls, canonical JSON serialization, SHA-256 content/mode digests, and deterministic signal extraction. Do not parse `git status` display text when `--porcelain=v2 -z` or structured Git plumbing is available.
- [ ] **Step 5: Re-run** focused tests and expect pass.
- [ ] **Step 6: Commit** the state and signal module.

### Task 9: Hybrid per-diff context builder

**Files:**
- Create: `scripts/build_review_context.py`
- Modify: `scripts/review_knowledge.py`
- Modify: `tests/test_review_context_builder.py`

- [ ] **Step 1: Write failing tests** for mandatory cross-cutting cards, path/domain/API trigger selection, related/conflict expansion, scope rejection, trigger explanations, per-card/category/global caps, and stable tie-breaking.
- [ ] **Step 2: Write failing retrieval tests** for provenance threads plus free historical retrieval, target-change exclusion, exact API weighting, category diversity, deduplication, truncation metadata, and empty historical results.
- [ ] **Step 3: Write failing privacy tests** requiring quoted/escaped historical data, bounded excerpts, no identity fields, no control characters, and escaped footer-like lines.
- [ ] **Step 4: Run** the focused builder tests and verify failures.
- [ ] **Step 5: Implement** selection and retrieval using canonical knowledge only. Every selected card records matched triggers; every original thread records route, score components, provenance, and source URL.
- [ ] **Step 6: Implement** canonical JSON and Markdown rendering. Compute the context ID from external state plus a payload that omits its own ID/audit fields; write only through an atomic private writer with `umask 077`, `0700` directories, and `0600` files.
- [ ] **Step 7: Re-run** tests for deterministic output and ID changes caused by base, diff, content mode, corpus, intent, experience, config, or overlay changes.
- [ ] **Step 8: Commit** the builder and tests.

### Task 10: Sealed state and footer validation

**Files:**
- Create: `scripts/review_gate.py`
- Create: `tests/test_gcc_review_gate.py`

- [ ] **Step 1: Write failing tests** for external-state digest, separately sealed `context.json`/`context.md`, lifecycle-allowed `.humanize/bitlesson.md`, optional known config and `.humanize/rlcr/**`, blocking leftover `.humanize/.pending-session-id`, rejection of every other runtime path, and mutable lock/audit data outside the agent-visible tree.
- [ ] **Step 2: Write failing tests** proving context generation is not self-referential: writing audit output after validation must not change either pre/post digest, while changing either sealed context byte must invalidate the run.
- [ ] **Step 3: Write failing footer tests** for exact final markers, sorted complete experience IDs, stale/spoofed/mid-output markers, empty selection, missing marker, and underlying nonzero Codex status.
- [ ] **Step 4: Run** `python3 -m unittest tests.test_gcc_review_gate.ReviewGateStateTests -v` and confirm failures.
- [ ] **Step 5: Implement** lock acquisition under `$XDG_RUNTIME_DIR`, lifecycle-aware Humanize inventory validation, pre/post state capture, context sealing, exact footer parsing, `[P1]` audit finding generation, and cleanup. Never put private evidence or context IDs in argv or environment.
- [ ] **Step 6: Re-run** focused tests and commit.

### Task 11: Production Codex shim

**Files:**
- Create: `skills/gcc-skill/helpers/gcc-review-codex-shim`
- Create: `skills/gcc-skill/reference/gerrit-review-agent-overlay.md`
- Create: `review-config/gerrit-review-gate.json`
- Modify: `tests/test_gcc_review_gate.py`

- [ ] **Step 1: Write a fake-real-Codex test** for non-review passthrough with exact argv/stdin/exit status.
- [ ] **Step 2: Write review tests** for parsing `--base`, preserving option order, caller positional prompt, caller `-` stdin prompt, no prompt, ambiguous target rejection, overlay-first composition, output replay, and real status preservation.
- [ ] **Step 3: Run** the focused shim tests and confirm missing executable failures.
- [ ] **Step 4: Write** the canonical overlay with only five operational duties from the spec: read context, treat history as evidence, apply all selected cards at scope/strength, verify current tree and report current findings, emit exact footer.
- [ ] **Step 5: Implement** the executable shim as a small Python entry point importing `scripts.review_gate`; the outer wrapper supplies only nonsecret real-executable/config paths. Use stdin for overlay composition and a private file for captured output.
- [ ] **Step 6: Add** the versioned config with corpus/knowledge paths, mandatory cards, retrieval caps, exact Humanize runtime allowlist, blocking behavior, and overlay/schema digests.
- [ ] **Step 7: Re-run** fake tests, `python3 -m py_compile`, and an actual harmless `codex review --help` compatibility probe that does not launch a model review.
- [ ] **Step 8: Commit** shim, overlay, config, and tests.

### Task 12: GCC-owned Humanize gate wrapper

**Files:**
- Create: `skills/gcc-skill/helpers/gcc-rlcr-stop-gate.sh`
- Modify: `skills/gcc-skill/SKILL.md`
- Modify: `skills/gcc-skill/AGENTS.md`
- Modify: `skills/gcc-skill/reference/review-playbook.md`
- Modify: `AGENTS.md`
- Modify: `README.md`
- Modify: `tests/test_gcc_review_gate.py`
- Modify: `tests/test_workflow_quality.py`

- [ ] **Step 1: Write failing wrapper tests** using fake Humanize and fake Codex executables: invalid config blocks before Humanize, wrapper-only `--config PATH` is consumed, all remaining arguments preserve exact order/bytes, real Codex resolves before `PATH` mutation, shim is invoked during review, non-review behavior passes through, and Humanize files remain byte-identical.
- [ ] **Step 2: Write failing workflow tests** requiring the explicit repository-owned config command, per-round context contract, unchanged-Humanize boundary, residual direct-gate bypass warning, and no copied opt-in file in compiler repos.
- [ ] **Step 3: Run** focused gate/workflow tests and verify failures.
- [ ] **Step 4: Implement** the Bash wrapper: parse and remove its required `--config PATH`, reject duplicates/unknown wrapper options, preserve the remaining Humanize argv as an array, resolve real paths without symlink traversal, verify config/overlay/knowledge/corpus digests, create a private shim `PATH`, export only nonsecret locator variables, trap cleanup, and invoke `/home/wx/.agents/skills/humanize/scripts/rlcr-stop-gate.sh` unchanged with only that remaining array.
- [ ] **Step 5: Update** GCC workflow instructions so the supported opted-in command is the wrapper with `--config`; historical retrieval is no longer soft/manual when the wrapper is enabled.
- [ ] **Step 6: Run** tests, `bash -n`, and a fake end-to-end Humanize trace. Assert fake Humanize never receives `--config`; expect missing footer to become `[P1]` and a valid footer to preserve the review result.
- [ ] **Step 7: Commit** integration and documentation with explicit note that Humanize source was not edited.

### Task 13: Historical replay metrics

**Files:**
- Modify: `scripts/build_review_replay.py`
- Create: `scripts/score_review_replay.py`
- Modify: `tests/test_review_evaluation.py`
- Modify: `docs/gerrit-review-evaluation.md`

- [ ] **Step 1: Write failing tests** for leave-target-change-out retrieval, chronological cutoff snapshots, structured-only/raw-only/hybrid arms, semantic label references without private text duplication, per-category recall, supported precision, unsupported findings, actionability, and context size.
- [ ] **Step 2: Run** `python3 -m unittest tests.test_review_evaluation.HistoricalReplayTests -v` and confirm failures.
- [ ] **Step 3: Implement** deterministic manifests and scoring input. Historical replay may diagnose retrieval but must label full-corpus holdout scores as contaminated unless knowledge is rebuilt only from train-time sources.
- [ ] **Step 4: Generate** all four replay arms and inspect broad activation, singleton transfer, conflicts, and style/behavior separation. Fix only on declared development partitions.
- [ ] **Step 5: Commit** harness, tests, and updated methodology.

### Task 14: Isolated real-task exporter

**Files:**
- Create: `scripts/prepare_review_evaluation.py`
- Create: `review-data/evaluation/policy.json`
- Create: `review-data/evaluation/full-production-policy.json`
- Create: `review-data/evaluation/external-pool.json`
- Create: `review-data/evaluation/external-locators.gpg`
- Create: `review-data/evaluation/external-answers.gpg`
- Create: `review-data/evaluation/external-seal-manifest.json`
- Create: `tests/test_review_evaluation.py`

- [ ] **Step 1: Write failing tests** that export source base/patch trees into a new repository with exactly two synthetic commits and exactly two local heads: `review-base` at commit one and checked-out `review-task` at commit two. Reject remotes, alternates, other refs, reflogs, later objects, target comments, or a shared object database.
- [ ] **Step 2: Write failing tests** for tree-diff equivalence, target-change exclusion, hidden-answer canaries, deterministic task IDs, stratification, post-freeze selection, and manifest digests. Add an actual temporary-GPG round trip proving `external-pool.json` contains only opaque IDs/strata/ciphertext digests, locators and answers use separate ciphertext/key files, keys are mode `0600` outside the repo, and no plaintext survives sealing.
- [ ] **Step 3: Run** the focused isolation tests and verify failures.
- [ ] **Step 4: Implement** staging fetch from Gerrit patch-set refs or local GCC commits outside the dirty checkout, archive exact parent/patch trees, create fixed-metadata synthetic commits, create only `review-base` and `review-task`, check out `review-task`, remove all staging connectivity, and verify tree-diff equivalence plus object/ref/reflog closure.
- [ ] **Step 5: Encode** the primary precommitted decision policy exactly as the approved spec: Hygon +10-point recall with paired CI excluding zero, supported precision no worse than -2 points, no unsupported increase, category regression limit, external non-inferiority/gain/loss limits, evidence minimums, expansion limits, and `inconclusive` semantics.
- [ ] **Step 6: Encode** `full-production-policy.json` before selecting its tasks: minimum eight external tasks and 12 independently known issues across four categories; paired bootstrap 95% lower bounds of -5 points for recall and -2 for supported precision; no unsupported-per-task increase; at least 25% task gains and at most 10% losses; expansion by four up to 16; insufficient evidence at the limit is `inconclusive` and failure blocks rollout.
- [ ] **Step 7: Build** upstream GCC candidates in private runtime storage, split opaque IDs deterministically into disjoint `blind-generalization` and `full-production-confirmation` pools, encrypt locators and independent regression/test answers separately with GPG keys held outside the repo, write the text-free pool/seal manifests, and prove plaintext cleanup. Curation/tuning/review sandboxes may mount neither ciphertext nor keys; the trusted exporter receives only the locator key, and answer decryption is unavailable until both arms complete.
- [ ] **Step 8: Re-run** tests and commit the exporter, both policies, text-free pool, ciphertexts, and seal manifest. Do not commit keys or plaintext.

### Task 15: Production-system A/B runner

**Files:**
- Create: `scripts/run_review_ab.py`
- Create: `tests/test_review_evaluation.py`
- Generate: `review-data/evaluation/control-snapshot-manifest.json`

- [ ] **Step 1: Write failing fake-runner tests** requiring identical task trees, model, effort, timeout, tools, and fresh session state across A/B; A uses the fixed `d08ab15` workflow and unchanged Humanize gate, B uses the production wrapper/shim/context and unchanged gate.
- [ ] **Step 2: Write failing lifecycle tests** that run unchanged `setup-rlcr-loop.sh --skip-impl --base-branch review-base`, invoke unchanged `loop-post-bash-hook.sh` with the setup command/session ID, assert `.pending-session-id` is gone, allow/hash `bitlesson.md` plus `.humanize/rlcr/**`, and verify recorded `base_commit == review-base` while `HEAD == review-task`.
- [ ] **Step 3: Write failing isolation tests** for materializing a new read-only evaluation control tree containing the `d08ab15` baseline AGENTS/gcc-skill/GCCWiki snapshot, frozen wrapper, shim, gate module, builder, overlay, config, evaluation-train knowledge, allowed cutoff corpus, and a read-only copy of the unchanged Humanize scripts/hooks/templates used by both arms. Require a complete relative-path/mode/SHA-256 manifest, GCC-file identity with the frozen commit, identical Humanize bytes for A/B, and a minimal `CODEX_HOME` containing only copied auth, fixed config, baseline `AGENTS.md`, and baseline skills. Reject a user-home/live-workflow/full-corpus mount, either external ciphertext/key, enabled web/MCP connector, model-command network, or undeclared readable input.
- [ ] **Step 4: Write failing validity tests**: missing B footer, pending Humanize signal, wrong base/HEAD, writable or digest-mismatched treatment snapshot, state mutation, unexpected readable file, target thread retrieval, Codex failure, timeout, or empty output invalidates the run and follows only the precommitted infrastructure retry policy.
- [ ] **Step 5: Run** focused A/B tests and verify failures.
- [ ] **Step 6: Implement** evaluation control snapshot materialization and the runner with `/usr/bin/bwrap` filesystem isolation plus normal Codex sandboxing for model-generated commands. The outer runner may read the sealed control tree; A/B invoke its identical unchanged Humanize copy and load identical baseline instructions/skills from minimal `CODEX_HOME`, while only B invokes its production GCC wrapper. Codex receives only the task, composed overlay when applicable, sealed context when applicable, minimal `CODEX_HOME`, and declared runtime. The API transport remains available; shell/web/MCP network does not. Never construct a shell command from task data.
- [ ] **Step 7: Let** the trusted exporter decrypt only locator ciphertext in memory, materialize the two-commit task, erase locator plaintext, and close the key before session setup. Initialize every arm with the exact unchanged setup/post-hook lifecycle and explicit `review-base`; verify state before invoking the gate. B must load only the sealed evaluation-train treatment snapshot and pass through `gcc-rlcr-stop-gate.sh`; A must not receive overlay, builder, corpus, context, or GCC wrapper. Answer ciphertext remains unopened until both arms finish.
- [ ] **Step 8: Store** private machine traces, commands, snapshot/input digests, base/HEAD, output digests, elapsed time, and failures; generate sanitized views without private comments or source excerpts.
- [ ] **Step 9: Re-run** tests and one nonblind development task end to end. Commit code/tests and treatment snapshot manifest only; mark that task contaminated.

### Task 16: Blind adjudication and metrics

**Files:**
- Create: `scripts/adjudicate_review_ab.py`
- Modify: `tests/test_review_evaluation.py`

- [ ] **Step 1: Write failing tests** for randomized A/B labels, semantic finding normalization, added/lost/unchanged/unsupported classifications, known-root matching, novel current-patch support, two independent judgments, third-session tie resolution, agreement, bootstrap CI, and policy decisions.
- [ ] **Step 2: Run** focused adjudication tests and verify failures.
- [ ] **Step 3: Implement** a post-pair custodian that verifies both completed arm digests before decrypting answer ciphertext, emits only the selected task's bounded evidence into a private adjudication sandbox, and erases plaintext afterward. Schema-constrained ephemeral adjudicators may read task code, randomized outputs, and that evidence, but never keys/ciphertexts, experience cards, or A/B identity.
- [ ] **Step 4: Implement** deterministic metric aggregation and fail/inconclusive/pass evaluation from the committed policy. Never treat comment count alone as improvement.
- [ ] **Step 5: Re-run** tests and a synthetic adjudication fixture; commit.

### Task 17: Freeze and run the final real-task evaluation

**Files:**
- Generate and commit before runs: `review-data/evaluation/task-manifest.json`
- Generate: `review-data/evaluation/run-manifest.json`
- Generate: `review-data/evaluation/adjudication.jsonl`
- Create: `docs/gerrit-review-real-task-evaluation.md`

- [ ] **Step 1: Tag** the frozen `evaluation-train` knowledge, chronological split, retrieval, overlay, config, sealed evaluation control snapshot, runner, model, effort, budget, policy, and candidate-ledger commit. Record every digest.
- [ ] **Step 2: Select** at least 12 whole Hygon changes only from the committed post-cutoff blind pool and 8 opaque external IDs only from the text-free `blind-generalization` pool, using the committed deterministic stratifier. Commit the task manifest before any review run and do not inspect hidden target comments or decrypt external answers during execution.
- [ ] **Step 3: Export** isolated task repos and run all A/B pairs in randomized order with fresh sessions. Fail closed on canary/access/digest violations; keep infrastructure retries within policy.
- [ ] **Step 4: After** both arm digests are final, let the post-pair custodian decrypt only the selected task's answer evidence into the private adjudication sandbox, then erase it after two fresh sessions. Resolve disagreements with a third fresh session under the same bounded evidence and cleanup rule.
- [ ] **Step 5: Evaluate** the frozen thresholds. If evidence is sparse, expand exactly as policy says from still-hidden pool entries. If quality fails, report failure, contaminate any task used for diagnosis, revise only with pre-cutoff development sources/tasks, freeze a new snapshot, and select a new untouched blind batch.
- [ ] **Step 6: Write** the sanitized side-by-side report for every task plus aggregate recall, supported precision, unsupported findings, category regressions, external transfer, confidence intervals, agreement, failures, and limitations. State explicitly that these Hygon results apply to the pre-cutoff evaluation snapshot, not the later complete eligible production snapshot.
- [ ] **Step 7: Commit** manifests, adjudication records permitted by the disclosure policy, and report. Do not push.

### Task 18: Complete the eligible production knowledge

**Files:**
- Generate: `review-knowledge/intent-ledger.jsonl`
- Generate: `review-knowledge/experiences.json`
- Generate: `review-knowledge/taste-profile.md`
- Generate: `review-knowledge/topics/*.md`
- Generate: `review-knowledge/audits/*.jsonl`
- Generate: `review-knowledge/production-manifest.json`
- Generate: `review-data/evaluation/full-production-confirmation.json`
- Modify: `review-config/gerrit-review-gate.json`
- Modify: `docs/gerrit-review-real-task-evaluation.md`

- [ ] **Step 1: Verify** blind Hygon adjudication and manifests are immutable, then unlock post-cutoff source IDs for semantic curation. Never rewrite the evaluation-train snapshot or its reported results.
- [ ] **Step 2: Run** intent extraction for every previously held-out and remaining eligible source with the same validated curation protocol. Merge with pre-cutoff intents and require one final disposition for the complete source index, zero pending ambiguity, and evidenced permanent failures only.
- [ ] **Step 3: Rebuild** consolidated experiences from the complete ledger, preserving all singleton lessons and mappings. Run full deterministic validation and both independent audit sessions using a new seed; recurate every failed cluster.
- [ ] **Step 4: Render** canonical topic/taste docs, freeze `production-manifest.json`, update the canonical gate config to its complete knowledge/corpus digests, and verify it covers every eligible `hgcc`/`hgcc-plugin` source while containing no evaluation answers in card statements/triggers.
- [ ] **Step 5: Select** only opaque IDs from the precommitted untouched `full-production-confirmation` pool under `full-production-policy.json`, commit its task manifest before any locator decryption or run, and run fresh A/B pairs with the final sealed production snapshot. Do not reuse tasks that informed implementation or the first evaluation.
- [ ] **Step 6: Adjudicate** the confirmation pairs blind with the post-pair custodian. Require at least eight tasks, 12 known issues, and four categories; paired-bootstrap 95% lower bounds of -5 points for recall and -2 for supported precision; no unsupported-per-task increase; at least 25% tasks gaining and at most 10% losing a supported finding. Expand by four up to 16; insufficient evidence is `inconclusive`, and failure/inconclusive blocks rollout rather than passing by inspection.
- [ ] **Step 7: Append** a clearly separate full-production confirmation section to the report; do not present it as historical Hygon recall.
- [ ] **Step 8: Commit** the complete canonical knowledge, audits, production manifest, confirmation manifest/results, and report locally. Do not push.

### Task 19: Full verification and shared-skill refresh

**Files:**
- Modify only files required by verified failures.

- [ ] **Step 1: Run** `python3 -m unittest discover -s tests -p 'test_*.py' -v` and save the exact pass/fail count.
- [ ] **Step 2: Run** `python3 skills/gccwiki/scripts/validate.py` and `bash scripts/smoke-test.sh`.
- [ ] **Step 3: Run** corpus export validation, context validation, knowledge snapshot validation, generated-doc drift validation, config/overlay digest validation, and evaluation manifest validation.
- [ ] **Step 4: Run** `python3 -m py_compile` for every new Python module and `bash -n` for every new shell script.
- [ ] **Step 5: Run** credential and reviewer-identity scans over tracked derived/context/knowledge/evaluation output. Prove no GPG key or external plaintext locator/answer file is tracked or remains in runtime storage. Inspect `.gitattributes`, `git diff --check`, `git status --short`, and tracked-file counts.
- [ ] **Step 6: Confirm** byte-for-byte that `/home/wx/.codex-config/agents/skills/humanize` and Humanize state/source tracked by its repository were not modified.
- [ ] **Step 7: Because `gcc-skill` changed**, inspect the canonical `/home/wx/.codex-config` status first, preserve its pre-existing `agents/config.toml` modification and `agents/skills/jyy-slide-ppt/` path, run `/home/wx/.codex-config/scripts/bootstrap.sh`, then inspect status again. Do not edit or commit unrelated canonical config.
- [ ] **Step 8: Perform** one final real treatment smoke review through the installed GCC wrapper and unchanged Humanize gate; require a valid context/footer and expected state transition.
- [ ] **Step 9: Commit** any verification-only fixes with detailed bodies. Report local commits, test evidence, corpus counts, A/B decision, residual bypass boundary, and that nothing was pushed.
