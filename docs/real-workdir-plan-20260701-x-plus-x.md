# Plan: Preserve `x + x` Existing GCC Optimization Evidence

## Goal Description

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

## Acceptance Criteria

Following TDD philosophy, each criterion includes positive and negative tests
for deterministic verification.

- AC-1: Existing GCC implementation evidence is preserved.
  - Positive Tests (expected to PASS):
    - Inspect `gcc/match.pd` and confirm the draft evidence remains represented:
      lines around `gcc/match.pd:5725-5731` contain the `x+x` to `x*2` rule
      using `(plus @0 @0)` and constants built with `build_real` or
      `build_int_cst`.
    - Inspect `gcc/tree-ssa-reassoc.cc` and confirm the draft evidence remains
      represented: lines around `2352-2411` contain
      `transform_add_to_multiply` for repeated additions.
  - Negative Tests (expected to FAIL):
    - A plan or implementation that claims this transformation is missing from
      GCC without new current-trunk dump evidence.
    - A plan or implementation that adds a standalone pass while the existing
      `match.pd` and reassociation evidence still covers the requested behavior.

- AC-2: The default outcome is no pass and no compiler patch.
  - Positive Tests (expected to PASS):
    - `git diff -- gcc/match.pd gcc/tree-ssa-reassoc.cc gcc/tree-ssa-forwprop.cc`
      shows no compiler source edits for the default workflow.
    - The plan says to stop after preserving evidence if current-trunk sanity
      checks confirm the existing rewrite.
  - Negative Tests (expected to FAIL):
    - Any default task that modifies GCC source files before proving a behavior
      gap on current trunk.
    - Any default acceptance criterion that requires adding a new pass or a
      testsuite-only patch.

- AC-3: Per-round GCC context refresh is mandatory for Humanize RLCR.
  - Positive Tests (expected to PASS):
    - Every Humanize implementation or review round begins by re-opening the
      task-relevant GCCWiki pages and gcc-skill references listed in this plan.
    - Every round summary names the refreshed GCCWiki page IDs, wiki paths, and
      gcc-skill reference paths.
  - Negative Tests (expected to FAIL):
    - Treating GCCWiki or gcc-skill refresh as a one-time setup task only.
    - Approving any GCC internals decision in a later round without naming the
      refreshed references used for that round.

- AC-4: Review base and verification gates are explicit.
  - Positive Tests (expected to PASS):
    - The Humanize review base is recorded as
      `5b0da09f0ed5da80734c143d3ce2bacd78dc0c28`, also identified in the draft
      as `HEAD`, `origin/trunk`, and local `trunk`.
    - The plan includes the quick current-trunk `xgcc` optimized-dump sanity
      check and the Standard/Full validation gates for any later explicitly
      requested testsuite or compiler behavior change.
  - Negative Tests (expected to FAIL):
    - A review run that defaults to local `master`.
    - A compiler behavior change without at least `make all-gcc` and focused
      testsuite validation.

- AC-5: Optional follow-ups remain non-blocking.
  - Positive Tests (expected to PASS):
    - A scalar tree-SSA testsuite-only patch is labeled optional and
      non-blocking unless the user explicitly requests it after reviewing this
      plan.
    - Target-specific profitability work is treated as a separate investigation,
      not part of this no-pass GIMPLE evaluation.
  - Negative Tests (expected to FAIL):
    - Listing a testsuite-only patch as a pending user decision that blocks the
      default workflow.
    - Converting optional boundary or target-cost tests into required
      acceptance criteria without new evidence.

## Path Boundaries

Path boundaries define the acceptable range of implementation quality and
choices.

### Upper Bound (Maximum Acceptable Scope)

The workflow preserves all GCC evidence from `docs/draft.md`, re-checks the
current-trunk sanity test if a working `xgcc` is available, records the exact
review base, and stops without a patch when the optimized dump confirms that
`x + x` already becomes multiply by two. If the user later explicitly requests
additional coverage, the maximum acceptable follow-up is a focused
testsuite-only patch with a GCC ChangeLog entry and focused `tree-ssa.exp`
validation.

### Lower Bound (Minimum Acceptable Scope)

The workflow produces the plan artifact, preserves the no-pass/no-code
conclusion, records the review base and GCC evidence refresh requirements, and
does not modify compiler source or testsuite files during the default handoff.

### Allowed Choices

- Can use: existing `match.pd` simplification evidence, existing
  `tree-ssa-reassoc.cc` repeated-add evidence, optimized GIMPLE dump checks,
  focused tree-SSA tests only if explicitly requested later, and GCCWiki plus
  gcc-skill references listed below.
- Cannot use: a new standalone GCC pass by default, local `master` as the
  Humanize review base, source changes without fresh current-trunk gap
  evidence, or optional testsuite follow-ups as blocking tasks.

## Feasibility Hints and Suggestions

### Conceptual Approach

First preserve the existing-source evidence. Then, if a current trunk `xgcc` is
available, run the quick optimized-dump sanity check from the draft:

```sh
cat > /tmp/xplusx.c <<'EOF'
int f(int x) { return x + x; }
unsigned g(unsigned x) { return x + x; }
float h(float x) { return x + x; }
EOF

./gcc/xgcc -B./gcc -O2 -fdump-tree-optimized -S /tmp/xplusx.c -o /tmp/xplusx.s
grep -E "\\* 2|\\* 2\\.0" /tmp/xplusx.c.*optimized
```

If the check passes, preserve the evidence and stop without a patch. If it
fails on current trunk, inspect generated match output and pass dumps before
considering any implementation work.

### Relevant References

- `gcc/match.pd` - existing `x+x` to `x*2` simplification rule.
- `gcc/tree-ssa-reassoc.cc` - existing repeated-addition to multiplication
  handling through `transform_add_to_multiply`.
- `gcc/testsuite/gcc.dg/tree-ssa/pr114760-1.c` - adjacent loop recognition
  behavior involving `x * 2`, `x + x`, and `x << 1`.
- `gcc/testsuite/gcc.dg/tree-ssa/pr63586-2.c` - reassociation of repeated adds
  into multiplies.
- `gcc/testsuite/gcc.dg/tree-ssa/forwprop-5.c` - adjacent vector `x = x + x`
  coverage for unrelated optimized dump cleanup.

### GCC Context to Refresh Every Humanize Round

Every Humanize RLCR implementation or review round must re-open these
task-relevant GCCWiki pages and gcc-skill references before making or approving
GCC internals decisions. Each round summary must name the refreshed page IDs
and paths.

GCCWiki pages:

- `technique-match-pd`, path `wiki/techniques/match-pd.md`
- `component-match-pd`, path `wiki/components/match-pd.md`
- `pass-forwprop`, path `wiki/passes/forwprop.md`
- `pass-reassoc`, path `wiki/passes/reassoc.md`
- `component-gimple`, path `wiki/components/gimple.md`
- `technique-gsi-iteration`, path `wiki/techniques/gsi-iteration.md`
- `technique-ssa-update`, path `wiki/techniques/ssa-update.md`
- `technique-fold-const`, path `wiki/techniques/fold-const.md`
- `technique-dump-output`, path `wiki/techniques/dump-output.md`
- `component-passes`, path `wiki/components/passes.md`
- `component-testsuite`, path `wiki/components/testsuite.md`
- `convention-test-naming`, path `wiki/conventions/test-naming.md`
- `convention-changelog`, path `wiki/conventions/changelog.md`

gcc-skill references:

- `gcc-skill/SKILL.md`
- `gcc-skill/reference/pass-insertion.md`
- `gcc-skill/reference/dump-analysis.md`

## Dependencies and Sequence

### Milestones

1. Evidence Preservation: Confirm that the plan carries forward the source,
   GCCWiki, gcc-skill, review-base, dump-strategy, and testsuite-strategy
   evidence from `docs/draft.md`.
   - Phase A: Re-open the GCCWiki and gcc-skill references listed above.
   - Phase B: Re-check the source locations named in the draft if a later round
     is about to make or approve a GCC internals decision.
2. Default No-Pass Verification: Verify whether current trunk already emits the
   expected optimized GIMPLE for signed int, unsigned int, and scalar float
   `x + x`.
   - Phase A: Build or locate current trunk `xgcc`.
   - Phase B: Run the `-O2 -fdump-tree-optimized` sanity check.
   - Phase C: If it passes, stop without a patch.
3. Optional Follow-Up Only After Explicit User Request: If the user asks for
   coverage after reviewing this plan, add a focused scalar tree-SSA test and
   ChangeLog entry without changing compiler behavior.
   - Phase A: Discover nearby naming conventions before choosing the test name.
   - Phase B: Add the focused test.
   - Phase C: Run `make check-gcc RUNTESTFLAGS="tree-ssa.exp=<new-test-name>.c"`.

## Task Breakdown

Each task includes exactly one routing tag:
- `coding`: implemented by Claude
- `analyze`: executed via Codex (`/humanize:ask-codex`)

| Task ID | Description | Target AC | Tag (`coding`/`analyze`) | Depends On |
|---------|-------------|-----------|----------------------------|------------|
| task1 | Re-open and record the task-relevant GCCWiki pages and gcc-skill references for the current round summary. | AC-3 | analyze | - |
| task2 | Confirm the plan still preserves the existing `match.pd`, reassociation, testsuite, dump-strategy, no-pass, and review-base evidence from `docs/draft.md`. | AC-1, AC-4 | analyze | task1 |
| task3 | Locate or build current trunk `xgcc` and run the optimized-dump sanity check when feasible. | AC-2, AC-4 | analyze | task2 |
| task4 | If the current-trunk sanity check passes, stop with no compiler source or testsuite patch. | AC-2, AC-5 | coding | task3 |
| task5 | If and only if the user later explicitly requests optional coverage, prepare a focused testsuite-only patch and GCC ChangeLog entry. | AC-5 | coding | task4 |

## Claude-Codex Deliberation

### Agreements

- Current draft evidence supports the no-pass/no-code default.
- `match.pd` is the right existing mechanism for this single-statement
  canonicalization.
- A new standalone pass is unjustified without fresh current-trunk evidence of
  a real coverage gap.
- Humanize review must use the active trunk base recorded in the draft, not
  stale local `master`.
- GCCWiki and gcc-skill context refresh must happen every RLCR round, not only
  once at setup.

### Resolved Disagreements

- Testsuite-only coverage: Treat it as useful but non-blocking. The chosen
  resolution is to preserve it as an optional follow-up only after explicit user
  request, because current source evidence already satisfies the requested
  optimization evaluation.

### Convergence Status

- Final Status: `converged`

## Pending User Decisions

None. The default workflow is complete when the evidence is preserved and no
current-trunk coverage gap is found. Optional testsuite-only work is
non-blocking and should not be represented as a pending decision.

## Implementation Notes

### Humanize Review Base

Use `5b0da09f0ed5da80734c143d3ce2bacd78dc0c28` as the review base, identified
in `docs/draft.md` as `HEAD`, `origin/trunk`, and local `trunk`. Do not default
to local `master`, which the draft reports as ahead 2 and behind 1664 relative
to `origin/master`.

### Validation Gates

Quick validation:

- Build or locate current trunk `xgcc`.
- Compile the scalar sanity test with `-O2 -fdump-tree-optimized`.
- Confirm optimized GIMPLE contains multiply by two for signed int, unsigned
  int, and scalar float cases.

Standard validation for a testsuite-only follow-up:

```sh
make check-gcc RUNTESTFLAGS="tree-ssa.exp=<new-test-name>.c"
```

Standard validation for any `match.pd` change:

```sh
make all-gcc
make check-gcc RUNTESTFLAGS="tree-ssa.exp=<new-test-name>.c"
make check-gcc RUNTESTFLAGS="dg.exp=match*"
```

Full validation if compiler behavior changes:

```sh
make check-gcc
```

Dump strategy:

- Use `-fdump-tree-optimized` for final GIMPLE evidence.
- Use `-fdump-tree-forwprop` and `-fdump-tree-reassoc-details` if a failure
  suggests the rewrite is delayed, missed, or subsumed by another pass.
- If a new pass is ever proposed despite current evidence, use gcc-skill
  `helpers/find_first_divergence.sh` and
  `helpers/compare_gimple_dumps.py` before selecting an insertion point.

### Code Style Requirements

- Implementation code and comments must not contain plan-specific terminology
  such as `AC-`, `Milestone`, `Step`, `Phase`, or similar workflow markers.
- These terms are for plan documentation only, not for the resulting codebase.
- Use descriptive, domain-appropriate naming in code instead.
