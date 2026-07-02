# Goal Tracker

<!--
This file tracks the ultimate goal, acceptance criteria, and plan evolution.
It prevents goal drift by maintaining a persistent anchor across all rounds.

RULES:
- IMMUTABLE SECTION: Do not modify after initialization
- MUTABLE SECTION: Update each round, but document all changes
- Every task must be in one of: Active, Completed, or Deferred
- Deferred items require explicit justification
-->

## IMMUTABLE SECTION
<!-- Do not modify after initialization -->

### Ultimate Goal

Generate a Humanize implementation-plan artifact from `docs/draft.md` that
preserves the draft's GCC evidence and default conclusion: current GCC already
implements `x + x` to `x * 2` through existing simplification machinery, so the
default result is no new GCC pass, no compiler source change, and no blocking
testsuite follow-up unless fresh current-trunk evidence proves a real coverage
gap.

The plan must carry forward the intended Humanize review base, the no-pass
default, the GCCWiki and gcc-skill evidence list, the dump and testsuite
strategy, and the rule that every Humanize RLCR implementation or review round
starts by re-opening the task-relevant GCCWiki pages and gcc-skill references.
Each round summary must name the refreshed page IDs and reference paths.

### Acceptance Criteria
<!-- Each criterion must be independently verifiable -->

- AC-1: Existing GCC implementation evidence is preserved.
  - `gcc/match.pd` still contains the `x + x` to `x * 2` simplification rule
    around the draft-cited location using `(plus @0 @0)` and constants built
    with `build_real` or `build_int_cst`.
  - `gcc/tree-ssa-reassoc.cc` still contains
    `transform_add_to_multiply` for repeated additions around the draft-cited
    location.
  - No plan or implementation claims the transformation is missing without new
    current-trunk dump evidence, and no standalone pass is added while existing
    evidence covers the requested behavior.
- AC-2: The default outcome is no pass and no compiler patch.
  - `git diff -- gcc/match.pd gcc/tree-ssa-reassoc.cc gcc/tree-ssa-forwprop.cc`
    shows no compiler source edits for the default workflow.
  - The workflow stops after preserving evidence if current-trunk sanity checks
    confirm the existing rewrite.
  - No default task modifies GCC source or requires a testsuite-only patch
    without fresh current-trunk gap evidence.
- AC-3: Per-round GCC context refresh is mandatory for Humanize RLCR.
  - Every implementation or review round begins by re-opening the
    task-relevant GCCWiki pages and gcc-skill references listed in the plan.
  - Every round summary names the refreshed GCCWiki page IDs, wiki paths, and
    gcc-skill reference paths.
  - No GCC internals decision is approved from a stale one-time context refresh.
- AC-4: Review base and verification gates are explicit.
  - The intended Humanize review base is recorded as
    `5b0da09f0ed5da80734c143d3ce2bacd78dc0c28`, identified in the draft as
    `HEAD`, `origin/trunk`, and local `trunk`.
  - The quick current-trunk `xgcc` optimized-dump sanity check and the
    Standard/Full validation gates remain explicit.
  - Review must not silently default to local `master`, and any compiler
    behavior change requires at least `make all-gcc` plus focused testsuite
    validation.
- AC-5: Optional follow-ups remain non-blocking.
  - A scalar tree-SSA testsuite-only patch remains optional and non-blocking
    unless the user explicitly requests it after this no-pass workflow.
  - Target-specific profitability work remains a separate investigation.
  - Optional boundary or target-cost tests are not converted into required
    acceptance criteria without new evidence.

---

## MUTABLE SECTION
<!-- Update each round with justification for changes -->

### Plan Version: 1 (Updated: Round 0)

#### Plan Evolution Log
<!-- Document any changes to the plan with justification -->
| Round | Change | Reason | Impact on AC |
|-------|--------|--------|--------------|
| 0 | Initial plan initialized from `docs/plan.md` | Start RLCR loop from the reviewed no-pass/no-code plan | Establishes AC-1 through AC-5 |

#### Active Tasks
<!-- Map each task to its target Acceptance Criterion and routing tag -->
| Task | Target AC | Status | Tag | Owner | Notes |
|------|-----------|--------|-----|-------|-------|
| task1: Re-open and record the task-relevant GCCWiki pages and gcc-skill references for the current round summary. | AC-3 | completed pending gate verification | analyze | codex | Local refresh completed; `ask-codex` was infrastructure-blocked and is recorded under Open Issues. |
| task2: Confirm the plan still preserves the existing `match.pd`, reassociation, testsuite, dump-strategy, no-pass, and review-base evidence from `docs/draft.md`. | AC-1, AC-4 | completed pending gate verification | analyze | codex | Source and draft/plan evidence still preserve the no-pass default. |
| task3: Locate or build current trunk `xgcc` and run the optimized-dump sanity check when feasible. | AC-2, AC-4 | completed pending gate verification | analyze | codex | Adjacent current-trunk build compiler at `/home/wx/Documents/github/compiler/gcc/build/gcc/xgcc` produced optimized `* 2` for int, unsigned, and float. |
| task4: If the current-trunk sanity check passes, stop with no compiler source or testsuite patch. | AC-2, AC-5 | completed pending gate verification | coding | claude | No GCC source or testsuite patch was made. |

### Completed and Verified
<!-- Only move tasks here after Codex verification -->
| AC | Task | Completed Round | Verified Round | Evidence |
|----|------|-----------------|----------------|----------|
| AC-3 | task1: GCCWiki and gcc-skill refresh | Round 0 | pending gate verification | Re-opened all plan-listed GCCWiki page IDs and `gcc-skill/SKILL.md`, `gcc-skill/reference/pass-insertion.md`, and `gcc-skill/reference/dump-analysis.md`; exact IDs and paths will be listed in `round-0-summary.md`. |
| AC-1, AC-4 | task2: Evidence preservation | Round 0 | pending gate verification | `gcc/match.pd` contains the `(plus @0 @0)` to `mult` rule with `build_real`/`build_int_cst`; `gcc/tree-ssa-reassoc.cc` contains `transform_add_to_multiply`; `docs/draft.md` and `docs/plan.md` record review base `5b0da09f0ed5da80734c143d3ce2bacd78dc0c28`. |
| AC-2, AC-4 | task3: Optimized dump sanity check | Round 0 | pending gate verification | `/home/wx/Documents/github/compiler/gcc/build/gcc/xgcc -B/home/wx/Documents/github/compiler/gcc/build/gcc -O2 -fdump-tree-optimized -S /tmp/xplusx.c -o /tmp/xplusx.s`; optimized dump contains `* 2` for signed and unsigned int and `* 2.0e+0` for float. |
| AC-2, AC-5 | task4: Stop without patch | Round 0 | pending gate verification | `git diff -- gcc/match.pd gcc/tree-ssa-reassoc.cc gcc/tree-ssa-forwprop.cc` is empty; no testsuite-only patch was made. |

### Explicitly Deferred
<!-- Items here require strong justification -->
| Task | Original AC | Deferred Since | Justification | When to Reconsider |
|------|-------------|----------------|---------------|-------------------|
| task5: Prepare a focused testsuite-only patch and GCC ChangeLog entry. | AC-5 | Round 0 | The user explicitly requested the no-pass/no-code evaluation plan, and `docs/plan.md` makes this follow-up optional only after a later explicit user request. | Reconsider only if the user explicitly asks for testsuite coverage after this workflow, or if fresh current-trunk evidence proves a real coverage gap. |

### Open Issues
<!-- Issues discovered during implementation -->
| Issue | Discovered Round | Blocking AC | Resolution Path |
|-------|------------------|-------------|-----------------|
| RLCR setup auto-selected `master` as `Base Branch` and captured base commit `494e0e49d38e96ffe8985d87575ac0b7128ed45f`, while the plan requires review base `5b0da09f0ed5da80734c143d3ce2bacd78dc0c28`. | Round 0 | AC-4 | Preserve the intended review base explicitly in this tracker and round summary; do not let review conclusions rely on local `master`. |
| `ask-codex.sh` could not complete analyze-tagged task execution. It first failed because Codex tried to read `/home/wx/Documents/github/compiler/gcc/.codex/config.toml`, but `/home/wx/Documents/github/compiler/gcc/.codex` is a zero-byte file. With a temporary writable `CODEX_HOME` and `/tmp` workdir, Codex started but network access to the OpenAI API was denied with `Operation not permitted`. | Round 0 | Gate/review infrastructure | Record the failed attempts and root cause in `round-0-summary.md`; rely on the required stop gate for final disposition, and do not claim Codex analyze verification succeeded. |
| Git commit could not be created from this sandbox because Git needs to create `/home/wx/Documents/github/compiler/gcc/.git/worktrees/gcc-real-workdir-trace-20260701-1/index.lock`, and that real gitdir is outside the writable roots. | Round 0 | Loop completion infrastructure | Record the failed commit attempt in `round-0-summary.md` and run the required stop gate; do not claim the commit step succeeded. |
| Stop gate could not complete Codex review. The first run exited `20` because `/home/wx/.cache/humanize` is read-only. A retry with cache and Codex home redirected to `/tmp` reached the review command but blocked with exit `10` because internal `codex exec -C <project>` failed on the canonical GCC `.codex/config.toml` path issue. | Round 0 | Gate/review infrastructure | Do not manually edit loop state or fake completion; report the gate block and required environment fixes. |
