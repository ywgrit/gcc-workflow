# GCC Value-Range Branch Proof Draft

## Goal

Use GCC value ranges to prove branch conditions and document the working
model for `irange`, `frange`, and `prange`.  This is a draft-only workflow:
do not edit compiler source files during this phase.  The default outcome is
no new pass unless dump evidence shows current GCC does not already prove the
target branch.

## Design

### Pattern Recognition Strategy

Start from existing GCC behavior before designing any source change.

Candidate branch forms:

- Integer branch proof, using `irange`: a `GIMPLE_COND` such as `x < C`,
  `x == C`, or `x != 0` where ranger can prove the statement range is the
  singleton boolean range `[0, 0]` or `[1, 1]`.
- Pointer branch proof, using `prange`: null and non-null checks such as
  `p == 0`, `p != 0`, and simple invariant points-to conditions.
- Floating branch proof, using `frange`: finite ordered comparisons where the
  NaN state is explicit enough that the condition can be proved.  NaN handling
  is part of the range, not an afterthought.

Existing coverage to check first:

- `gcc/tree-vrp.cc` already runs ranger-based VRP and calls
  `substitute_and_fold_engine`; `pass_data_vrp`, `pass_data_early_vrp`, and
  `pass_data_fast_vrp` require `PROP_ssa` and finish with
  `TODO_cleanup_cfg | TODO_update_ssa`.
- `gcc/vr-values.cc:simplify_using_ranges::fold_cond` queries
  `range_of_stmt` for a `GIMPLE_COND` and folds it when the condition range is
  a singleton.
- `gcc/tree-ssa-dom.cc` enables ranger, creates a `path_range_query`, and uses
  `simplify_using_ranges::fold_cond` during DOM.
- `gcc/tree-ssa-forwprop.cc` enables ranger for selected transformations and
  handles `GIMPLE_COND` in forward propagation.
- `gcc/match.pd` already uses `gimple_match_range_of_expr` in several patterns,
  so some range-assisted simplifications may belong in `match.pd` instead of a
  new pass.

Approaches considered:

1. Extend existing range-aware folding in VRP/DOM.  Recommended if a
   `GIMPLE_COND` has a singleton boolean range but is not folded, because this
   keeps the transformation in the subsystem that already owns branch proofs.
2. Add a `match.pd` pattern guarded by `gimple_match_range_of_expr`.  Use only
   for a local expression simplification that does not require CFG reasoning.
3. Add a new GIMPLE pass.  Last resort only.  A separate pass is hard to
   justify because VRP, DOM, forwprop, and `match.pd` already consume ranger
   information and fold conditions.

### Transformation Legality Checks

Do not fold a branch just because the expression looks obvious.  The proof
must come from a range query at the correct program point.

Required checks:

- Query the active range interface with `get_range_query (cfun)` or an enabled
  `gimple_ranger`; do not rely on stale global ranges when statement or edge
  context matters.
- For a `GIMPLE_COND`, prefer proving the condition directly via
  `range_of_stmt` and require `singleton_p`.
- Treat `undefined_p()` as unreachable evidence, not as an unknown range.
- Treat `varying_p()` as no useful proof.
- Use a range object compatible with the operand type:
  `int_range_max`/`irange` for integral types, `prange` for pointer types,
  `frange` for scalar non-decimal floating types, or `value_range` when the
  type is not known until runtime.
- For integer ranges, keep type precision and signedness in the proof.  Avoid
  manual wide-int comparisons unless they use the operand type precision and
  sign.
- For pointer ranges, preserve null/non-null semantics and do not infer object
  identity beyond `prange` points-to information.
- For floating ranges, account for NaNs and signed zero.  `frange` represents
  endpoints plus a NaN subset, so ordered comparison proofs must not discard
  possible NaNs.
- Preserve side effects and volatile behavior.  Folding the branch is allowed
  only when it changes control flow, not when it removes side-effecting code
  without the later CFG/DCE machinery proving it unreachable.
- Respect exception and abnormal edges.  Do not delete or redirect CFG edges
  manually without verifying edge flags and cleanup requirements.

### IR and Data-Flow Invariants

The transformation target is Tree SSA GIMPLE.

Invariants to preserve in any later implementation:

- The pass or helper must require `PROP_ssa`.
- If a condition statement is rewritten with `gimple_cond_make_true` or
  `gimple_cond_make_false`, call `update_stmt`.
- If CFG reachability changes, finish with `TODO_cleanup_cfg`.
- If SSA operands or definitions may be changed more broadly than a single
  statement update, finish with `TODO_update_ssa`.
- Keep range-query lifetime paired: every `enable_ranger (fun)` must be paired
  with `disable_ranger (fun)`.
- If using DOM-sensitive information, process in dominator order or use the
  existing DOM/VRP infrastructure that already maintains the required context.
- Use dumps to verify both the local conditional rewrite and the downstream
  cleanup of unreachable blocks.

`irange`, `frange`, and `prange` working model:

- `vrange` is the abstract base for supported value subsets.  Its interface
  includes `set_varying`, `set_undefined`, `union_`, `intersect`,
  `singleton_p`, `contains_p`, `zero_p`, and `nonzero_p`.
- `irange` represents subsets of integral types; `int_range<N>` provides
  embedded storage for `N` subranges and `int_range_max` is the usual temporary
  for calculations that may need more range pairs.
- `prange` represents pointer ranges and can also carry points-to or
  points-away information for invariant objects.
- `frange` represents scalar non-decimal floating ranges as endpoints plus a
  NaN state, and exposes predicates such as `known_isfinite`,
  `maybe_isnan`, `known_isnan`, `known_isinf`, and signbit queries.
- `value_range` is the polymorphic wrapper that initializes the right concrete
  range class from a `tree` type and can be useful when the pass handles mixed
  operand classes.

### Pass Ordering (with evidence from anchor-pass matching)

Current evidence points to a no-new-pass default.

Observed pipeline context from `gcc/passes.def`:

- Early optimization runs `pass_ccp`, `pass_forwprop`, and `pass_early_vrp`.
- The main scalar pipeline later runs `pass_ccp`, loop passes, `pass_vrp`, DOM,
  another `pass_vrp` with `final_p = true`, late CCP, and late forwprop.
- Existing passes already have multiple chances to fold range-provable
  branches before final optimized GIMPLE.

Ordering methodology for a later source change:

- Use `gcc-skill/reference/pass-insertion.md`.
- First compile a baseline and a source-modified reference with
  `-O2 -fdump-tree-all`.
- Find the first divergence with
  `helpers/find_first_divergence.sh`.
- If existing GCC reaches the same final `optimized` dump, stop with a
  no-pass/no-code conclusion.
- If a change is needed, insert or modify code before the first pass where the
  source-modified reference diverges from baseline.
- Verify structural equivalence with
  `helpers/compare_gimple_dumps.py`, then verify semantics with the testsuite.

Likely placement conclusion:

- If the condition proof belongs to generic branch folding, enhance existing
  VRP/DOM simplification rather than inserting a new pass.
- If the condition proof is a single expression rewrite independent of CFG
  cleanup, consider `match.pd`.
- A new pass should require stronger evidence: the branch is not handled by
  VRP/DOM/forwprop/match.pd, and existing passes cannot be extended without
  mixing unrelated responsibilities.

### GCC Context to Refresh During Humanize

Every Humanize RLCR implementation or review round must re-open the
task-relevant GCCWiki pages and gcc-skill references before making or approving
GCC internals decisions.  Each round summary must name the refreshed page IDs
and paths.

GCCWiki pages read for this draft:

- `component-value-range` -
  `${CODEX_HOME:-$HOME/.codex}/skills/gccwiki/wiki/components/value-range.md`
- `technique-value-range` -
  `${CODEX_HOME:-$HOME/.codex}/skills/gccwiki/wiki/techniques/value-range.md`
- `migration-value-range` -
  `${CODEX_HOME:-$HOME/.codex}/skills/gccwiki/wiki/migration/value-range.md`
- `pass-vrp` -
  `${CODEX_HOME:-$HOME/.codex}/skills/gccwiki/wiki/passes/vrp.md`
- `pass-ccp` -
  `${CODEX_HOME:-$HOME/.codex}/skills/gccwiki/wiki/passes/ccp.md`
- `pass-dom` -
  `${CODEX_HOME:-$HOME/.codex}/skills/gccwiki/wiki/passes/dom.md`
- `pass-forwprop` -
  `${CODEX_HOME:-$HOME/.codex}/skills/gccwiki/wiki/passes/forwprop.md`
- `pass-dce` -
  `${CODEX_HOME:-$HOME/.codex}/skills/gccwiki/wiki/passes/dce.md`
- `component-passes` -
  `${CODEX_HOME:-$HOME/.codex}/skills/gccwiki/wiki/components/passes.md`
- `component-gimple` -
  `${CODEX_HOME:-$HOME/.codex}/skills/gccwiki/wiki/components/gimple.md`
- `component-ssa` -
  `${CODEX_HOME:-$HOME/.codex}/skills/gccwiki/wiki/components/ssa.md`
- `component-cfg` -
  `${CODEX_HOME:-$HOME/.codex}/skills/gccwiki/wiki/components/cfg.md`
- `component-tree-ssa` -
  `${CODEX_HOME:-$HOME/.codex}/skills/gccwiki/wiki/components/tree-ssa.md`
- `technique-gsi-iteration` -
  `${CODEX_HOME:-$HOME/.codex}/skills/gccwiki/wiki/techniques/gsi-iteration.md`
- `technique-ssa-update` -
  `${CODEX_HOME:-$HOME/.codex}/skills/gccwiki/wiki/techniques/ssa-update.md`
- `technique-dump-output` -
  `${CODEX_HOME:-$HOME/.codex}/skills/gccwiki/wiki/techniques/dump-output.md`
- `technique-fold-const` -
  `${CODEX_HOME:-$HOME/.codex}/skills/gccwiki/wiki/techniques/fold-const.md`
- `technique-match-pd` -
  `${CODEX_HOME:-$HOME/.codex}/skills/gccwiki/wiki/techniques/match-pd.md`
- `convention-gimple-equivalence` -
  `${CODEX_HOME:-$HOME/.codex}/skills/gccwiki/wiki/conventions/gimple-equivalence.md`
- `component-testsuite` -
  `${CODEX_HOME:-$HOME/.codex}/skills/gccwiki/wiki/components/testsuite.md`
- `convention-test-naming` -
  `${CODEX_HOME:-$HOME/.codex}/skills/gccwiki/wiki/conventions/test-naming.md`
- `convention-changelog` -
  `${CODEX_HOME:-$HOME/.codex}/skills/gccwiki/wiki/conventions/changelog.md`

gcc-skill references read for this draft:

- `/home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gcc-skill/reference/pass-insertion.md`
- `/home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gcc-skill/reference/dump-analysis.md`
- `/home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gcc-skill/reference/pass-interaction.md`

Task-relevant GCC source files inspected:

- `gcc/value-range.h`
- `gcc/value-query.h`
- `gcc/gimple-range.h`
- `gcc/gimple-range.cc`
- `gcc/vr-values.h`
- `gcc/vr-values.cc`
- `gcc/tree-vrp.cc`
- `gcc/tree-ssa-dom.cc`
- `gcc/tree-ssa-forwprop.cc`
- `gcc/gimple-match-head.cc`
- `gcc/match.pd`
- `gcc/passes.def`

### Humanize Handoff (review base and no-pass default)

Intended Humanize review base:

- Use `origin/trunk` at `5b0da09f0ed` as the review base for this worktree.
- The worktree is detached at the same commit as local `trunk` and
  `origin/trunk` during drafting.
- Do not let review default to stale local `master`; this checkout has a
  separate `master` that does not match the active trunk ref.

No-pass default:

- If dump evidence shows current GCC already folds the target branch, the
  complete workflow result is `docs/draft.md` plus the recorded evidence.
- Optional testsuite-only coverage may be proposed, but it is non-blocking and
  must not become a required RLCR implementation task unless explicitly
  requested later.

## Implementation Plan

### Files to create/modify

Draft phase:

- `docs/draft.md` only.

Possible later implementation phase, only if evidence shows a real GCC gap:

- Prefer one of:
  - `gcc/vr-values.cc` / `gcc/vr-values.h` for generic range-based condition
    simplification.
  - `gcc/tree-vrp.cc` if the change belongs specifically in VRP execution,
    removal of unreachable paths, or export of global ranges.
  - `gcc/tree-ssa-dom.cc` if the proof requires DOM/path-sensitive context.
  - `gcc/match.pd` if the change is a local pattern guarded by range queries.
- Add tests under `gcc/testsuite/gcc.dg/tree-ssa/`.
- Add a GCC ChangeLog entry for any submitted patch.

### Key GCC APIs

- `value_range::supports_type_p (tree type)`
- `irange::supports_p`, `prange::supports_p`, `frange::supports_p`
- `int_range<N>`, `int_range_max`, `value_range`
- `range_query::range_of_expr`, `range_query::range_of_stmt`,
  `range_query::range_on_edge`
- `get_range_query (cfun)`, `get_global_range_query ()`
- `enable_ranger (fun)`, `disable_ranger (fun)`
- `gimple_ranger::fold_stmt`, `gimple_ranger::register_inferred_ranges`
- `simplify_using_ranges::fold_cond`
- `gimple_match_range_of_expr`
- `gimple_cond_make_true`, `gimple_cond_make_false`, `update_stmt`
- `TODO_cleanup_cfg`, `TODO_update_ssa`, `TODO_verify_ssa`

### Testing Strategy

Evidence-gathering commands for the next phase:

```sh
./xgcc -B. -O2 -fdump-tree-evrp-details -fdump-tree-vrp-details \
  -fdump-tree-dom-details -fdump-tree-optimized -c testcase.c
```

Use three small source cases:

- `irange`: a dominating integer range check that should make a nested
  comparison constant.
- `prange`: a non-null or null pointer condition that should make a later
  pointer branch constant.
- `frange`: a floating comparison whose proof remains valid with the recorded
  NaN state, plus a negative test where possible NaN prevents folding.

Positive checks:

- Look for a dump message from range folding, such as `Folding predicate`.
- Confirm the dead branch disappears from `optimized`.
- Add `scan-tree-dump` tests under `gcc.dg/tree-ssa/` if a later patch is
  requested.

Negative checks:

- Integer cases where overflow, signedness, or type precision prevents the
  proof.
- Pointer cases where the points-to or nullability information is not strong
  enough.
- Floating cases where possible NaN or signed-zero semantics prevent the proof.

Verification gates for any later source change:

- Quick: targeted compile-only tests with `-fdump-tree-*-details`, plus
  `--param=verify-ssa=1` on the reproducer when available.
- Standard: `make check-gcc RUNTESTFLAGS="tree-ssa.exp=<new-test-pattern>*"`.
- Full: bootstrap and broader `make check-gcc` if the change touches shared
  ranger, VRP, DOM, or match simplification paths.

## Non-Blocking Follow-Ups

- Add a testsuite-only patch if existing GCC already proves the branch but lacks
  focused coverage for the `irange`, `prange`, or `frange` case.
- Write a short developer note explaining how `range_of_expr`,
  `range_of_stmt`, and `range_on_edge` differ in statement, block, and edge
  context.
- Add dump comments or diagnostics only if reviewers request better visibility
  into the proof; avoid noisy default dumps.

## Open Questions

None for draft generation.  The next blocker is empirical: run the dump
commands on concrete `irange`, `prange`, and `frange` branch examples and
decide whether current GCC already proves the target branches.
