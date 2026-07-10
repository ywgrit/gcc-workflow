# Hygon Gerrit Review Mining Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Export and analyze every visible published review comment for `hgcc` and `hgcc-plugin`, then enforce evidence-backed project review guidance in GCC Workflow Agents.

**Architecture:** A resumable standard-library Gerrit exporter writes versioned
per-change bundles under `review-data/`. Separate normalizer, analyzer, and
query commands derive review threads and searchable categories without
modifying raw records. `gcc-skill` consumes a committed review playbook while
runtime retrieval uses the corpus only as non-authoritative evidence.

**Tech Stack:** Python 3 standard library, Gerrit 3.9 REST API, OpenCLI browser bridge, `unittest`, Markdown skills and references.

---

### Task 1: Versioned storage and schema contract

**Files:**
- Modify: `.gitignore`
- Create: `docs/gerrit-review-corpus.md`
- Test: `tests/test_gerrit_review_tools.py`

- [ ] **Step 1: Write a failing test** that requires `review-data/` to be Git-managed and the corpus documentation to state the disclosure and observable-data boundaries.
- [ ] **Step 2: Run** `python3 -m unittest tests.test_gerrit_review_tools.GerritReviewRepositoryTests -v` and confirm failure because the paths and documentation do not exist.
- [ ] **Step 3: Add** corpus attributes and documentation, including the raw bundle and manifest schemas.
- [ ] **Step 4: Re-run** the focused test and confirm it passes.

### Task 2: Gerrit REST client and XSSI parsing

**Files:**
- Create: `scripts/gerrit_review_lib.py`
- Test: `tests/test_gerrit_review_tools.py`

- [ ] **Step 1: Write failing tests** for XSSI-prefixed JSON, authentication failures, transient retry decisions, and URL encoding.
- [ ] **Step 2: Run** the focused client tests and confirm failures for missing imports/functions.
- [ ] **Step 3: Implement** `GerritClient`, `parse_gerrit_json`, bounded retry policy, and credential-redacting errors using only the standard library.
- [ ] **Step 4: Re-run** the focused client tests and confirm they pass.

### Task 3: Resumable project exporter

**Files:**
- Create: `scripts/export_gerrit_reviews.py`
- Create: `scripts/export-gerrit-reviews.sh`
- Test: `tests/test_gerrit_review_tools.py`

- [ ] **Step 1: Write failing tests** using a local fake HTTP server for pagination, exact-project filtering, per-change endpoint collection, atomic writes, resume behavior, manifest failures, and cookie redaction.
- [ ] **Step 2: Run** the exporter tests and confirm expected failures.
- [ ] **Step 3: Implement** paginated listing, change detail, published comments, robot comments, atomic bundles, checkpoints, bounded parallelism, and manifest generation.
- [ ] **Step 4: Implement** the OpenCLI wrapper that captures `document.cookie` in memory and invokes the Python exporter without printing it.
- [ ] **Step 5: Run** exporter tests plus `bash -n scripts/export-gerrit-reviews.sh` and confirm they pass.

### Task 4: Completeness validator

**Files:**
- Modify: `scripts/export_gerrit_reviews.py`
- Test: `tests/test_gerrit_review_tools.py`

- [ ] **Step 1: Write failing tests** for missing bundles, failed endpoints, malformed JSON, duplicate change numbers, and inline-comment count mismatches.
- [ ] **Step 2: Run** the validator tests and confirm failures.
- [ ] **Step 3: Implement** `--validate-only` with nonzero exit status for incomplete exports and a machine-readable validation summary.
- [ ] **Step 4: Re-run** validator tests and confirm they pass.

### Task 5: Thread normalization and classification

**Files:**
- Create: `scripts/analyze_gerrit_reviews.py`
- Test: `tests/test_gerrit_review_tools.py`

- [ ] **Step 1: Write failing tests** for flattening file comments, building reply threads, detecting closed threads, separating human/robot/acknowledgement records, and multi-label review categories.
- [ ] **Step 2: Run** analyzer tests and confirm failures.
- [ ] **Step 3: Implement** immutable normalization, transparent category matchers, aggregate counts, and uncategorized output under `review-data/derived/`.
- [ ] **Step 4: Re-run** analyzer tests and confirm they pass.

### Task 6: Local review retrieval

**Files:**
- Create: `scripts/query_gerrit_reviews.py`
- Test: `tests/test_gerrit_review_tools.py`

- [ ] **Step 1: Write failing tests** for text ranking, category filters, project filters, file-prefix filters, deterministic ordering, and missing-corpus errors.
- [ ] **Step 2: Run** query tests and confirm failures.
- [ ] **Step 3: Implement** a dependency-free token scorer that returns bounded comment/thread evidence with Gerrit provenance.
- [ ] **Step 4: Re-run** query tests and confirm they pass.

### Task 7: Full private export and analysis

**Files:**
- Generate and track: `review-data/raw/**`
- Generate and track: `review-data/derived/**`
- Generate and track: `review-data/export-manifest.json`
- Create sanitized: `docs/gerrit-review-analysis.md`

- [ ] **Step 1: Open** the Gerrit dashboard through OpenCLI and verify the authenticated account without printing credentials.
- [ ] **Step 2: Run** the exporter for exact projects `hgcc` and `hgcc-plugin` with conservative concurrency and resume enabled.
- [ ] **Step 3: Run** `--validate-only`; retry failed changes until the observable export is complete.
- [ ] **Step 4: Run** the analyzer and inspect every category, every uncategorized cluster, high-frequency API names, and contradictory guidance.
- [ ] **Step 5: Write** a sanitized aggregate report with counts, recurrent review patterns, confidence levels, obsolete/conflicting patterns, and representative paraphrases rather than verbatim private comments.

### Task 8: GCC review playbook and skill wiring

**Files:**
- Create: `skills/gcc-skill/reference/review-playbook.md`
- Modify: `skills/gcc-skill/SKILL.md`
- Modify: `skills/gccwiki/wiki/conventions/review-checklist.md`
- Modify: `skills/gccwiki/wiki/conventions/coding-style.md`
- Modify: `AGENTS.md`
- Modify: `README.md`
- Test: `tests/test_workflow_quality.py`

- [ ] **Step 1: Write failing repository tests** requiring the review flow, novelty-evidence table, current-tree verification rule, review corpus query, and disclosure boundary.
- [ ] **Step 2: Run** the focused workflow tests and confirm failures.
- [ ] **Step 3: Add** the review playbook based on promoted corpus findings and authoritative current GCC evidence.
- [ ] **Step 4: Wire** the playbook and per-round retrieval requirement into `gcc-skill`, `AGENTS.md`, and operational documentation.
- [ ] **Step 5: Correct** existing review/style pages only where current GCC source or authoritative sources support the correction.
- [ ] **Step 6: Re-run** focused workflow and GCCWiki validation tests.

### Task 9: Historical replay evaluation scaffold

**Files:**
- Create: `scripts/build_review_replay.py`
- Create: `docs/gerrit-review-evaluation.md`
- Test: `tests/test_gerrit_review_tools.py`

- [ ] **Step 1: Write failing tests** for chronological splits, root-comment labels, accepted/resolved thread signals, and leakage prevention.
- [ ] **Step 2: Run** replay tests and confirm failures.
- [ ] **Step 3: Implement** a replay manifest generator that references raw bundles without duplicating comments in the label rows.
- [ ] **Step 4: Document** baseline, checklist-only, retrieval-only, and hybrid evaluation commands and metrics.
- [ ] **Step 5: Re-run** replay tests and confirm they pass.

### Task 10: End-to-end verification and shared skill refresh

**Files:**
- Modify as required by verified failures only.

- [ ] **Step 1: Run** `python3 -m unittest discover -s tests -p 'test_*.py' -v`.
- [ ] **Step 2: Run** `python3 skills/gccwiki/scripts/validate.py`.
- [ ] **Step 3: Run** exporter validation and analyzer/query smoke tests against the private corpus.
- [ ] **Step 4: Inspect** `git diff --check`, `git status --short`, and confirm the complete `review-data/` snapshot is tracked without authentication material.
- [ ] **Step 5: Run** `/home/wx/.codex-config/scripts/bootstrap.sh` because `gcc-skill` is shared across Codex accounts, then inspect `/home/wx/.codex-config` git status without reverting pre-existing user changes.
- [ ] **Step 6: Commit** tooling, guidance, and corpus changes with English titles and detailed bodies covering behavior, rationale, disclosure boundaries, and verification results. Do not push without explicit user approval for the corpus.
