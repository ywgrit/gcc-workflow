# GIMPLE Pass Registration and Gate Draft

## Design

### Pattern Recognition Strategy

First decide whether this optimization needs a pass at all. GCCWiki
`technique-match-pd` (`wiki/techniques/match-pd.md`) says `gcc/match.pd` is the
preferred home for single-statement GIMPLE simplifications that do not need
extra dataflow analysis. A new GIMPLE pass is justified only when the
transformation is multi-statement, ordering-sensitive, or depends on information
such as CFG shape, SSA def-use chains, loop structure, SCEV, VRP, alias data, or
target profitability.

For a new pass, use a local candidate recognizer in `execute`, not in `gate`.
The gate should test only cheap global enablement conditions. The recognizer
should scan statements with the standard `gimple_stmt_iterator` pattern from
GCCWiki `technique-gsi-iteration` (`wiki/techniques/gsi-iteration.md`) and
return early when a function has no candidates. This keeps pass-manager
decisions cheap while still avoiding work in functions where the optimization
cannot fire.

Approaches considered:

- **Use `match.pd` instead of a pass**: best for isolated expression rewrites;
  cheapest compile-time cost and no registration or gate burden. Reject this
  if the pattern spans multiple statements or requires pass-order evidence.
- **Register one ordinary scalar GIMPLE pass**: best default for
  target-independent, SSA/CFG-based optimizations. The initial candidate
  position should be chosen by anchor-pass GIMPLE matching, with late scalar
  cleanup after DCE/forwprop as the fallback candidate when no source-modified
  reference exists.
- **Register inside the tree loop pipeline**: use only when the optimization is
  inherently loop-shaped and needs loop canonicalization, SCEV, data-reference
  analysis, or must feed loop/vector passes. Current `pass_crc_optimization` is
  the concrete in-tree model for this shape.

Recommendation: do not hardcode a final `passes.def` slot from intuition. If
the pass is loop-specific, start from the loop-pipeline candidate used by
`pass_crc_optimization`. Otherwise start with a single scalar pass in
`pass_all_optimizations`, placed where anchor dumps first show the required IR
form and where downstream scalar cleanup can consume the result.

### Transformation Legality Checks

The gate must not encode semantic legality for individual transformations.
Legality belongs in the recognizer and rewrite path. The recognizer must reject
unsafe cases before mutation:

- preserve volatile loads/stores and calls with side effects;
- preserve EH and trapping behavior when replacing or deleting statements;
- respect signed overflow, `flag_wrapv`, pointer overflow, and type precision;
- avoid changing memory ordering or alias-visible behavior;
- preserve virtual operands for memory statements;
- keep target-specific lowering behind explicit target hooks or existing target
  feature checks when the optimization depends on generated code support;
- preserve debug and sanitizer expectations, especially if the pass runs before
  sanitizer or warning passes.

If the pass rewrites only one statement, prefer `update_stmt`. If it may insert
or remove multiple statements, introduce new SSA names, or alter CFG/virtual
operands, use `todo_flags_finish` or the returned TODO flags according to
GCCWiki `technique-ssa-update` (`wiki/techniques/ssa-update.md`).

### IR and Data-Flow Invariants

The pass should be a `gimple_opt_pass` with `pass_data` requiring at least
`PROP_ssa`; require `PROP_cfg` if it walks basic blocks or reasons about
control flow. Current trunk examples use both forms:

- `gcc/tree-ssa-forwprop.cc` uses `(PROP_cfg | PROP_ssa)`, a cloneable
  `gimple_opt_pass`, and gates on `flag_tree_forwprop`.
- `gcc/gimple-ssa-store-merging.cc` uses `PROP_ssa` and gates
  `pass_optimize_bswap` on `flag_expensive_optimizations && optimize &&
  BITS_PER_UNIT == 8`.
- `gcc/gimple-crc-optimization.cc` uses `(PROP_cfg | PROP_ssa)`, a dedicated
  dump name `"crc"`, and gates on `flag_optimize_crc`.

The pass must not destroy SSA, CFG, or virtual operand consistency. If it
changes CFG, returns or sets `TODO_cleanup_cfg` as needed. If it changes SSA
operands across many statements, returns or sets `TODO_update_ssa`; if it only
updates a single statement, call `update_stmt` directly after mutation.

### Pass Ordering (with evidence from anchor-pass matching)

Methodology: use gcc-skill `reference/pass-insertion.md`, which requires
anchor-pass GIMPLE matching. For a source-modified reference, compile baseline
and source-modified inputs with `-O2 -fdump-tree-all`, find the first GIMPLE
dump divergence with `helpers/find_first_divergence.sh`, and insert the new pass
before that anchor pass. After implementation, compare the new pass dump against
the source-modified anchor dump with `helpers/compare_gimple_dumps.py`.

Evidence already gathered:

- `gcc/passes.def` is the registration source and is parsed by
  `gen-pass-instances.awk`; the file itself warns to verify generated
  `pass-instances.def` if deviating from existing syntax.
- Current scalar cleanup in `pass_all_optimizations` starts with
  `pass_ccp`, `pass_object_sizes`, `pass_post_ipa_warn`, `pass_forwprop`, and
  `pass_build_alias`, then later runs `fre`, `vrp`, `dse`, `dce`,
  `phiopt`, `dominator`, `reassoc`, loop passes, vectorization, final VRP/CCP,
  DCE, final `forwprop`, `sink_code`, `phiopt`, widening-multiply, store
  merging, and final DCE-related cleanups.
- Loop-specific `pass_crc_optimization` is registered in the tree loop group
  after `pass_loop_distribution` and before `pass_linterchange`, showing the
  current style for a new GIMPLE loop optimization that depends on loop
  canonicalization.
- `pass_vectorize` must immediately follow `pass_if_conversion`; do not insert
  between them.
- `pass_uncprop` is intentionally last in the `pass_all_optimizations` group
  because it makes later analysis harder; do not insert after it.

Candidate registration decision:

- **If the pass is loop-specific**: register inside `pass_tree_loop`, after the
  pass that creates the needed loop shape and before the first downstream loop
  pass that should consume the transformed IR. The concrete initial candidate
  is near `pass_crc_optimization`, after `pass_loop_distribution` and before
  `pass_linterchange`, unless anchor dumps show an earlier or later loop pass is
  the true anchor.
- **If the pass is ordinary scalar SSA/CFG cleanup**: register one instance in
  `pass_all_optimizations`, not in the early IPA-local group, unless the
  transformation must feed IPA-local decisions. The initial candidate is after a
  canonicalization pass that exposes the pattern, commonly `pass_forwprop`,
  `pass_phiopt`, `pass_ccp`, `pass_vrp`, or `pass_dominator`, and before the
  downstream cleanup that should consume the result.
- **If no source-modified reference exists**: treat the position as provisional.
  Document required IR form, information availability, downstream consumers, and
  conflict risk. Then confirm with targeted `-fdump-tree-*` tests and pass
  interaction checks before source implementation is considered complete.

The preferred implementation plan should not proceed to source edits until it
has either anchor-pass evidence for the exact transformation or an explicit
Case B justification from gcc-skill `reference/pass-insertion.md`.

### Gate Structure

Use a small, cheap gate and put candidate scanning in `execute`.

Recommended shape for an independently controlled scalar pass:

```c++
bool gate (function *) final override
{
  return optimize > 0 && flag_tree_new_pass;
}
```

Recommended shape for an expensive or target-sensitive pass:

```c++
bool gate (function *) final override
{
  return (flag_tree_new_pass
          && optimize >= 2
          && targetm.some_feature_available ());
}
```

Recommended shape when the pass should follow an existing optimization family:

```c++
bool gate (function *) final override
{
  return flag_expensive_optimizations && optimize;
}
```

The option should be declared in `gcc/common.opt` only if users need an explicit
`-f...` switch or the pass is not naturally controlled by an existing flag. If a
new option is added, update the relevant `gcc/opts.cc` optimization-level
enablement and `gcc/doc/invoke.texi`. Current `flag_optimize_crc` evidence
shows a new `Optimization` option in `common.opt`, enabled in
`enable_fdo_optimizations`, documented in `invoke.texi`, and used directly by
the pass gate.

The pass should still early-exit in `execute` when no candidates are found and
return `0` when no mutation occurs.

### GCC Context to Refresh During Humanize

Every RLCR implementation or review round must re-open the task-relevant
GCCWiki pages and gcc-skill references before making or approving GCC internals
decisions. Each round summary must name the refreshed page IDs and paths.

GCCWiki pages read for this draft:

- `component-passes` — `wiki/components/passes.md`
- `component-tree-ssa` — `wiki/components/tree-ssa.md`
- `technique-pass-gating` — `wiki/techniques/pass-gating.md`
- `technique-dump-output` — `wiki/techniques/dump-output.md`
- `technique-match-pd` — `wiki/techniques/match-pd.md`
- `technique-gsi-iteration` — `wiki/techniques/gsi-iteration.md`
- `technique-ssa-update` — `wiki/techniques/ssa-update.md`
- `pass-forwprop` — `wiki/passes/forwprop.md`
- `convention-gimple-equivalence` — `wiki/conventions/gimple-equivalence.md`
- `component-testsuite` — `wiki/components/testsuite.md`
- `convention-test-naming` — `wiki/conventions/test-naming.md`
- `convention-changelog` — `wiki/conventions/changelog.md`

gcc-skill references read for this draft:

- `reference/pass-insertion.md`
- `reference/dump-analysis.md`
- `reference/pass-interaction.md`

Local GCC source evidence read:

- `gcc/passes.def`
- `gcc/tree-pass.h`
- `gcc/tree-ssa-forwprop.cc`
- `gcc/tree-ssa-phiopt.cc`
- `gcc/tree-ssa-dce.cc`
- `gcc/tree-ssa-ccp.cc`
- `gcc/tree-vrp.cc`
- `gcc/tree-ssa-dse.cc`
- `gcc/gimple-ssa-store-merging.cc`
- `gcc/gimple-crc-optimization.cc`
- `gcc/common.opt`
- `gcc/opts.cc`

### Humanize Handoff (review base and no-pass default)

Intended Humanize review base: current worktree `HEAD`,
`5b0da09f0ed5da80734c143d3ce2bacd78dc0c28`. The worktree is detached at
`HEAD`, so later Humanize review should use this explicit commit or the active
tested GCC trunk ref, not an assumed local `master`.

No compiler source edits have been made in this draft phase. If later evidence
shows the requested optimization is already handled by `match.pd`, forwprop,
phiopt, VRP, or another existing pass, the no-pass/no-code conclusion is a
complete workflow result. Any testsuite-only follow-up should be non-blocking
unless the user explicitly requests it.

## Implementation Plan

### Files to create/modify

Potential future source changes, after this draft is approved and anchor
evidence is gathered:

- `gcc/<new-pass-file>.cc`: new `gimple_opt_pass`, `pass_data`, `gate`, and
  `execute` implementation.
- `gcc/tree-pass.h`: declaration for `make_pass_<name>`.
- `gcc/passes.def`: one `NEXT_PASS (pass_<name>)` registration at the
  evidence-selected anchor position.
- `gcc/Makefile.in`: add the new object file.
- `gcc/timevar.def`: add a `TV_*` entry if compile-time reporting should track
  this pass separately; otherwise use `TV_NONE` only with justification.
- `gcc/common.opt`, `gcc/opts.cc`, `gcc/doc/invoke.texi`, and
  `gcc/common.opt.urls`: only if a new user-visible flag is needed.
- `gcc/testsuite/gcc.dg/tree-ssa/<passname>-*.c`: positive and negative
  scan-tree-dump tests.
- `gcc/testsuite/gcc.c-torture/execute/` or `gcc.dg/torture/`: runtime or
  multi-optimization-level correctness tests when semantic risk is non-trivial.
- GCC ChangeLog entry covering every modified file.

### Key GCC APIs

- `gimple_opt_pass`, `pass_data`, `gate`, `execute`, and `make_pass_<name>`.
- `gimple_stmt_iterator`, `FOR_EACH_BB_FN`, `gsi_stmt`, `gsi_next`,
  `gsi_replace`, `gsi_remove`, `gsi_insert_before`, and `gsi_insert_after`.
- `gimple_has_side_effects`, volatile checks, and statement-specific predicates
  needed by the transformation.
- `update_stmt`, `TODO_update_ssa`, `TODO_cleanup_cfg`, and possibly
  `TODO_update_ssa_only_virtuals`.
- Dump helpers: `dump_printf`, `dump_printf_loc`, `dump_gimple_stmt`, and
  `dump_file`/`dump_flags`.

### Testing Strategy

Quick gate before implementation:

- Build enough of stage1 to compile targeted test cases.
- Compile representative baseline and source-modified cases with
  `-O2 -fdump-tree-all`.
- Run `helpers/find_first_divergence.sh` on baseline vs source-modified dump
  directories.
- Record the anchor pass, rejected candidate positions, and the reason for the
  chosen slot.

Standard verification after implementation:

- Compile targeted tests with `-O2 -fdump-tree-<passname>-details`.
- Verify the new dump flag name comes from `pass_data.name`.
- Compare compiler-pass output against source-modified anchor output with
  `helpers/compare_gimple_dumps.py`.
- Run focused DejaGnu tests:
  `make check-gcc RUNTESTFLAGS="tree-ssa.exp=<passname>*"`.
- Add positive scan-tree-dump tests where the pass must fire.
- Add negative scan-tree-dump tests for side effects, volatile operations,
  trapping behavior, overflow-sensitive cases, and unsupported targets.

Full verification before upstream-ready patch:

- Run relevant `gcc.dg/tree-ssa` tests and any language-specific tests affected
  by the transformation.
- Run runtime torture tests for semantic-risk cases.
- Run pass interaction checks from gcc-skill `reference/pass-interaction.md`
  with `-fdisable-tree-<nearby-pass>` for nearby consumers such as ccp,
  forwprop, dom, dce, vrp, fre, pre, loop passes, or vectorization.
- Run `-ftime-report` on representative cases if the pass scans many
  statements, performs analysis, or is enabled by default.
- Bootstrap and `make check-gcc` before final submission.

## Non-Blocking Follow-Ups

- If the optimization is covered by existing GCC behavior, add only a focused
  regression or scan-tree-dump test, and only if requested after the no-pass
  evidence is reviewed.
- Add a dedicated `--param` only if benchmarks show the pass needs tunable
  profitability control.
- Add extra dump detail once the transformation shape is known; avoid verbose
  dumps before there is a concrete candidate pattern.

## Open Questions

- What exact source-level transformation or missed optimization should this
  pass implement? This is required before a final `passes.def` slot can be
  selected by anchor-pass GIMPLE matching.
- Should the pass be user-controllable with a new `-f...` option, or should it
  be gated by an existing family flag such as `flag_expensive_optimizations`?
- Is the pass target-independent, target-profitable, or target-required? This
  decides whether target hooks belong in the gate or only in transformation
  profitability checks.
