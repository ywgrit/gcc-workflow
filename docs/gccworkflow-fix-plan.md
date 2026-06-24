# GCC Workflow Fix Plan

> **For agentic workers:** Implement this plan task by task. Keep normal workflow output clean; use audit artifacts only for testing this workflow.

**Goal:** Make gccworkflow transparently use `gccwiki` and `gcc-skill` during GCC pass and bug-fix work, and prove that `gccwiki` can quickly route agents to the right internals pages.

**Architecture:** Keep `AGENTS.md` focused on workflow-level obligations. Keep GCC internals details inside `gccwiki` and `gcc-skill`. Use a dedicated workflow test to determine whether failures come from draft generation, gen-plan, RLCR rounds, skill triggering, or `gccwiki` retrieval.

**Tech Stack:** Codex CLI, Codex skills, `gccwiki` Markdown knowledge base, `gcc-skill`, Humanize gen-plan/RLCR, real GCC worktree.

---

## Scope

This plan fixes the workflow and its test harness. It does not change the Humanize plugin implementation unless testing proves the failure is in Humanize prompts or plan propagation.

Normal user-facing GCC workflow must not be forced to emit a special `GCC Evidence Pack` section. Evidence-pack style checks are audit criteria for testing this workflow, not required output format for users.

## Files

- Modify: `AGENTS.md`
- Modify: `skills/gccwiki/SKILL.md`
- Modify: `skills/gccwiki/scripts/query.py`
- Modify: `skills/gccwiki/data/aliases.yaml`
- Modify: `skills/gcc-skill/SKILL.md`
- Create or modify: workflow test documentation or test script under `docs/` or `tests/`
- Use, not modify unless needed: `~/.codex-config/scripts/bootstrap.sh`

## Task 1: Clean Top-Level Workflow Instructions

- [ ] Remove `## Target` from `AGENTS.md`.
- [ ] Remove `## Quality Gates` from `AGENTS.md`.
- [ ] Remove API-level SSA wording such as `update_stmt()` and `TODO_update_ssa` from `AGENTS.md`.
- [ ] Replace API-level SSA wording with design-level wording such as `IR and Data-Flow Invariants`.
- [ ] Keep `AGENTS.md` focused on the staged workflow:
  - produce `docs/draft.md` for pass development or `docs/triage.md` for bug fixing
  - use `gccwiki` and `gcc-skill` as required GCC development references
  - prepare to run `/humanize:gen-plan`
  - generated plan is for user review before Humanize implementation

**Validation:**

```bash
rg "SSA update|update_stmt|TODO_update_ssa|## Target|Quality Gates|aarch64|benchmark.csv" AGENTS.md
```

Expected: no matches.

## Task 2: Fix Skill Trigger Conditions

- [ ] Keep `gccwiki` trigger conditions limited to real GCC development use cases:
  - GCC internals
  - pass development
  - bug triage
  - GIMPLE/RTL/IPA
  - pass manager behavior
  - GCC APIs
  - optimization legality
  - dump analysis
  - GCC conventions
- [ ] Do not add workflow-debugging terms such as `RLCR evidence audit` to the `gccwiki` description.
- [ ] Keep `gcc-skill` trigger conditions limited to real GCC development use cases:
  - pass insertion
  - dump comparison
  - pass interaction
  - compile-time diagnosis
  - GCC draft or plan development context
- [ ] Do not make audit-only concepts part of normal skill trigger text.

**Validation:**

```bash
sed -n '1,20p' skills/gccwiki/SKILL.md
sed -n '1,20p' skills/gcc-skill/SKILL.md
```

Expected: descriptions trigger on GCC development tasks, not on workflow test terminology.

## Task 3: Make GCCWiki Fast to Search

- [ ] Update `skills/gccwiki/scripts/query.py` so natural-language queries search:
  - page id
  - title
  - tags
  - related pages
  - sources
  - source file
  - path
  - body
- [ ] Rank id/title/tags above related/body matches.
- [ ] Keep alias expansion for common GCC phrases.
- [ ] Add aliases needed by real GCC workflow tasks, including:
  - `GIMPLE statement iterator`
  - `pass insertion`
  - `pass placement`
  - `passes.def`
  - `x + x`
  - `x * 2`
  - `match.pd`
- [ ] Keep `gccwiki/SKILL.md` Fast Paths for common routes:
  - GIMPLE pass design
  - pass placement
  - bug triage
  - existing pass lookup

**Validation:**

```bash
python3 -m py_compile skills/gccwiki/scripts/query.py
python3 skills/gccwiki/scripts/validate.py
python3 skills/gccwiki/scripts/query.py "GIMPLE statement iterator" --compact --limit 5
python3 skills/gccwiki/scripts/query.py "pass insertion" --compact --limit 5
python3 skills/gccwiki/scripts/query.py "x + x" --compact --limit 5
```

Expected first results:

- `technique-gsi-iteration`
- `component-passes`
- `technique-match-pd`

## Task 4: Keep Audit Criteria Out of Normal Output

- [ ] Do not require normal `docs/draft.md`, `docs/triage.md`, or Humanize plans to contain a literal `GCC Evidence Pack` section.
- [ ] Use evidence-pack style checks only in workflow tests.
- [ ] During tests, check whether draft and plan include enough concrete GCC evidence:
  - specific `gccwiki` page ids or paths
  - specific `gcc-skill` references
  - pass insertion or bug isolation basis
  - dump or testsuite strategy grounded in the referenced material

**Validation:**

Inspect `AGENTS.md`, `skills/gccwiki/SKILL.md`, and `skills/gcc-skill/SKILL.md`.

Expected: no mandatory user-facing `GCC Evidence Pack` output format.

## Task 5: Sync Shared Codex Configuration

- [ ] Confirm `~/.codex-config/agents/skills/gccwiki` and `~/.codex-config/agents/skills/gcc-skill` point to this repository's skill directories.
- [ ] Run the shared config bootstrap after modifying canonical files:

```bash
~/.codex-config/scripts/bootstrap.sh
```

- [ ] Check generated links under `~/.codex/skills` and relevant `~/.codex*` homes.
- [ ] Check repository status after bootstrap.

```bash
git status --short
```

Expected: changed files are tracked in the canonical repository; no accidental generated artifacts are staged.

## Task 6: Build the Workflow Test

- [ ] Create a fresh GCC worktree from the real GCC repository at `~/Documents/github/compiler/gcc`.
- [ ] Do not run the test directly in `~/Documents/github/compiler/gcc`.
- [ ] Put the adjusted `AGENTS.md` into the test worktree.
- [ ] Ensure `gccwiki` and `gcc-skill` are available through the correct Codex skill directory symlinks.
- [ ] Start a separate Codex session for the test.
- [ ] Give the session a plain GCC pass or bug-fix task.
- [ ] Do not tell the session to use `gccworkflow`, `gccwiki`, `gcc-skill`, evidence packs, or the expected answer.

The test task must verify three things:

1. `docs/draft.md` generation references and uses `gccwiki` and `gcc-skill`.
2. `/humanize:gen-plan` generated from that draft preserves the GCC development basis.
3. Humanize RLCR rounds continue to consult the relevant `gccwiki` and `gcc-skill` material.

## Task 7: Verify GCCWiki Is Actually Fast Enough

- [ ] In the test session logs or transcript, inspect whether the agent used `gccwiki` through:
  - `index.md`
  - `queries/*`
  - `scripts/query.py`
  - direct wiki pages reached from Fast Paths
- [ ] Confirm it reached concrete pages needed by the task, not only generic `GCCWiki` mentions.
- [ ] Confirm lookup is short and directed. It should not require broad manual browsing across unrelated pages.
- [ ] Run direct query tests from Task 3 as a baseline.

**Hard acceptance criterion:** `gccwiki` must quickly locate the needed pages for the task. If it does not, the workflow is not accepted.

## Task 8: Diagnose Failures by Layer

If any acceptance criterion fails, identify the failing layer and fix it before accepting the workflow.

### Draft Problem

Symptoms:

- `docs/draft.md` does not cite or use specific `gccwiki` pages.
- `docs/draft.md` does not use relevant `gcc-skill` references.
- The draft is too generic for gen-plan or RLCR to continue from.

Fix:

- Adjust `AGENTS.md` draft requirements.
- Adjust `gcc-skill` draft guidance.
- Adjust `gccwiki` Fast Paths if the draft agent could not find the right route.

### Gen-Plan Problem

Symptoms:

- Draft contains concrete GCC evidence, but generated plan drops it.
- Plan tasks no longer mention required GCC references, pass placement basis, dump strategy, or testsuite basis.

Fix:

- Adjust the gen-plan input expectations or plan schema guidance.
- Ensure plan tasks preserve the GCC development basis from draft without forcing a special user-facing evidence-pack format.

### RLCR Problem

Symptoms:

- Plan contains GCC references, but implementation or review rounds do not re-read or use them.
- Later rounds rely on memory or generic compiler assumptions.

Fix:

- Adjust the plan so implementation and review tasks naturally require reading the relevant GCC references.
- Only consider Humanize prompt changes if the plan is correct but RLCR still drops the references.

### GCCWiki Retrieval Problem

Symptoms:

- Agent tries to search `gccwiki`, but cannot find the needed page.
- `query.py` returns no result or wrong top result.
- Navigation requires broad manual scanning instead of a direct route.

Fix:

- Improve `query.py` ranking.
- Add aliases.
- Add or adjust Fast Paths.
- Add or improve query index entries.
- Add missing wiki pages if the knowledge does not exist.

### Skill Trigger Problem

Symptoms:

- Task is clearly GCC pass or GCC bug work, but `gccwiki` or `gcc-skill` does not trigger.

Fix:

- Adjust skill descriptions with real GCC development trigger words.
- Do not add test-only or audit-only terminology to trigger descriptions.

## Final Acceptance Criteria

- [ ] `AGENTS.md` does not contain `Target`, `Quality Gates`, `update_stmt`, or `TODO_update_ssa`.
- [ ] `gccwiki` and `gcc-skill` trigger descriptions describe real GCC development tasks only.
- [ ] `gccwiki` validation passes.
- [ ] `query.py` syntax check passes.
- [ ] Natural-language `gccwiki` queries quickly find the needed pages, with the expected page as the first result for the baseline queries.
- [ ] A separate test session, given only a plain GCC task, uses `gccwiki` and `gcc-skill` when generating `docs/draft.md`.
- [ ] The plan generated from `docs/draft.md` keeps the GCC development basis from the draft.
- [ ] Humanize RLCR rounds continue to consult relevant `gccwiki` and `gcc-skill` material.
- [ ] If fast `gccwiki` lookup fails, the failure is diagnosed as draft, gen-plan, RLCR, skill trigger, or `gccwiki` retrieval, then fixed and re-tested.
