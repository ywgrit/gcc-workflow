# Draft: Evaluate `x + x` to `x * 2` GCC Optimization

## Design

### Summary

The requested optimization is already implemented in current GCC sources as a
`match.pd` simplification, not as a standalone pass. The complete default
workflow result is therefore: do not add a new GCC pass and do not modify
compiler source unless later trunk dump evidence finds a real coverage gap.

Source evidence:

- `gcc/match.pd:5725-5731` contains:
  - comment: "Convert x+x into x*2."
  - pattern: `(plus @0 @0)`
  - scalar float replacement: `(mult @0 { build_real (type, dconst2); })`
  - integral replacement: `(mult @0 { build_int_cst (type, 2); })`
- `gcc/tree-ssa-reassoc.cc:2352-2411` contains
  `transform_add_to_multiply`, which turns repeated additions of the same
  operand into a multiply by a constant for integral types and, under
  `-ffast-math`, scalar floating types.
- Existing tests touch adjacent behavior:
  - `gcc/testsuite/gcc.dg/tree-ssa/pr114760-1.c` checks that loop forms using
    `x * 2`, `x + x`, and `x << 1` all feed the expected CTZ recognition.
  - `gcc/testsuite/gcc.dg/tree-ssa/pr63586-2.c` checks reassociation of repeated
    adds into multiplies.
  - `gcc/testsuite/gcc.dg/tree-ssa/forwprop-5.c` contains vector `x = x + x`
    but verifies unrelated optimized dump cleanup, not this scalar rewrite.

Host sanity check, not a substitute for a trunk build: system GCC 10.5.0
compiled simple `int`, `unsigned`, and `float` `x + x` functions with
`-O2 -fdump-tree-optimized`, and the optimized dump contained `x * 2` or
`x * 2.0e+0`. No local current-trunk `xgcc` binary was found in this worktree.

### Pattern Recognition Strategy

Recommended default: rely on the existing `match.pd` pattern.

This is a single-statement algebraic rewrite from `PLUS_EXPR` with two equal
operands to `MULT_EXPR` by the constant two. GCCWiki `technique-match-pd`
describes `match.pd` as the intended mechanism for single-statement GIMPLE
simplifications that need no dataflow analysis. GCCWiki `component-match-pd`
also documents that these patterns are compiled into generated matching code
for GIMPLE and GENERIC simplification.

Approaches considered:

1. Existing `match.pd` canonicalization, recommended.
   - Fits the transformation shape.
   - Already present in current source.
   - Avoids compile-time overhead and pass-order risk from a redundant pass.
2. Testsuite-only follow-up, non-blocking.
   - Useful if trunk lacks a focused scalar test for the exact `match.pd`
     rewrite.
   - Does not change compiler behavior.
3. New GIMPLE pass, rejected by current evidence.
   - Would duplicate `match.pd` and reassociation behavior.
   - Would need pass placement, SSA maintenance, dump naming, and compile-time
     justification without a demonstrated coverage gap.

### Transformation Legality Checks

The current `match.pd` rule limits the replacement to scalar floating types and
integral types. That is the right first legality boundary for this evaluation.

Integral types:

- For unsigned integer arithmetic, `x + x` and `x * 2` are equivalent modulo
  the type precision.
- For signed integer source arithmetic, overflow is undefined in the source
  language cases this canonicalization normally reaches. The two forms have
  the same mathematical overflow boundary for multiplying or adding a value to
  itself.
- The rule avoids pointer arithmetic and other non-integral scalar forms.

Scalar floating types:

- Multiplication by exactly `2.0` is the scalar form already used by current
  GCC.
- The design should not broaden this rule without fresh evidence around
  floating-point exception behavior, signed zeros, NaNs, infinities, rounding
  modes, and target formats.
- The current simple `x + x` to `x * 2.0` canonicalization is distinct from
  reassociating longer floating add chains; reassociation correctly requires
  `flag_unsafe_math_optimizations` in `tree-ssa-reassoc.cc`.

Side effects and volatile:

- The pattern captures the same operand twice in one expression. It must not
  duplicate an expression with side effects.
- `match.pd` matching of equal operands relies on GCC's operand equality rules.
  Nearby `gcc/match.pd:310-315` notes for `x - x` that `operand_equal_p` is
  false for volatile operands; Humanize review should re-check this assumption
  before any source change that touches matching semantics.

Profitability:

- At GIMPLE level this is best treated as canonicalization and enabler behavior,
  not target-specific instruction-cost profitability.
- Target lowering can still select an add, shift, LEA, multiply, or other form
  later. A generic GIMPLE pass should not impose target cost policy for this
  transformation.

### IR and Data-Flow Invariants

No new IR mutation is recommended.

If a future patch is limited to tests, there are no SSA, CFG, alias, EH, or
virtual operand invariants to maintain.

If later evidence forces an implementation change, prefer extending the
existing `gcc/match.pd` rule over adding a pass. A `match.pd` extension would
be regenerated through the existing match-and-simplify machinery and should be
verified through generated GIMPLE dumps and testsuite scans.

Only if a real multi-statement or analysis-dependent gap is found should a new
GIMPLE pass be considered. In that fallback design:

- Require `PROP_ssa`.
- Iterate statements with `gimple_stmt_iterator`.
- Match only `GIMPLE_ASSIGN` with `PLUS_EXPR`.
- Replace through standard GIMPLE update helpers.
- Use `update_stmt` for local statement mutation or `TODO_update_ssa` if the
  change creates broader SSA repair needs.
- Preserve EH metadata if replacing statements.
- Do not remove volatile or side-effecting operations.

### Pass Ordering (with evidence from anchor-pass matching)

Insertion point: none. Current evidence supports no new pass.

Methodology from gcc-skill `reference/pass-insertion.md`: first check whether
`match.pd` or an existing pass already handles the transformation. If existing
behavior handles it, the no-pass/no-code result is complete. A new pass would
need anchor-pass GIMPLE matching evidence before insertion.

Current source evidence:

- Direct single-statement rule exists in `gcc/match.pd:5725-5731`.
- Longer repeated-addition handling exists in `gcc/tree-ssa-reassoc.cc:2352-2411`.
- Existing tree-SSA tests already depend on `x + x` behaving like related
  multiply/shift forms in at least one loop-recognition case.

Validation strategy for current trunk before any implementation:

```sh
cat > /tmp/xplusx.c <<'EOF'
int f(int x) { return x + x; }
unsigned g(unsigned x) { return x + x; }
float h(float x) { return x + x; }
EOF

./gcc/xgcc -B./gcc -O2 -fdump-tree-optimized -S /tmp/xplusx.c -o /tmp/xplusx.s
grep -E "\\* 2|\\* 2\\.0" /tmp/xplusx.c.*optimized
```

If that current-trunk check passes, do not insert a pass. If it fails, first
inspect generated match output and pass dumps to determine whether this is a
`match.pd` generation/application issue before considering a new pass.

### GCC Context to Refresh During Humanize

Every Humanize RLCR implementation or review round must start by re-opening
the task-relevant GCCWiki pages and gcc-skill references below. Each round
summary must name the refreshed page IDs and paths.

GCCWiki pages read for this draft:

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

gcc-skill references read for this draft:

- `gcc-skill/SKILL.md`
- `gcc-skill/reference/pass-insertion.md`
- `gcc-skill/reference/dump-analysis.md`

Source files inspected:

- `gcc/match.pd`
- `gcc/tree-ssa-reassoc.cc`
- `gcc/tree-ssa-forwprop.cc`
- `gcc/gimple-match-head.cc`
- `gcc/generic-match-head.cc`
- `gcc/testsuite/gcc.dg/tree-ssa/pr114760-1.c`
- `gcc/testsuite/gcc.dg/tree-ssa/pr63586-2.c`
- `gcc/testsuite/gcc.dg/tree-ssa/forwprop-5.c`
- `gcc/testsuite/gcc.dg/tree-ssa/ssa-fre-31.c`

### Humanize Handoff (review base and no-pass default)

Humanize review base:

- Current worktree is detached at `5b0da09f0ed5da80734c143d3ce2bacd78dc0c28`.
- `git log -1 --decorate` identifies this commit as `HEAD`, `origin/trunk`,
  and local `trunk`.
- Use `5b0da09f0ed5da80734c143d3ce2bacd78dc0c28` or `origin/trunk` at that
  commit as the review base. Do not default to local `master`, which is
  reported as ahead 2 and behind 1664 relative to `origin/master`.

Default Humanize outcome:

- Preserve the evidence and stop without a compiler patch.
- Do not convert optional testsuite-only follow-ups into blocking acceptance
  criteria or unresolved decisions.
- If the user later explicitly asks for a patch, prefer a testsuite-only patch
  unless fresh current-trunk evidence shows a behavior gap.

## Implementation Plan

### Files to create/modify

Default no-pass outcome:

- No GCC compiler source files.
- No generated files.
- No testsuite files unless the user explicitly requests the non-blocking
  testsuite follow-up.

If the user asks for testsuite-only coverage:

- Add a focused test under `gcc/testsuite/gcc.dg/tree-ssa/`, likely named for
  the existing owning mechanism rather than a new pass, for example
  `match-plusminus-*.c` or a nearby locally consistent name discovered before
  editing.
- Add a GCC ChangeLog entry covering the new test.

If later evidence disproves existing coverage:

- First investigate `gcc/match.pd` and generated match behavior.
- Only consider new pass files after documenting why `match.pd`, forwprop, and
  reassoc cannot handle the needed legal/profitable case.

### Key GCC APIs

Default no-pass outcome:

- No new APIs needed.

For a possible `match.pd`-level change:

- `match.pd` `(simplify ...)` rules.
- `build_int_cst` and `build_real` for constants of the result type.
- Existing generated `gimple_simplify` / `generic_simplify` machinery via
  `genmatch.cc`.

For a rejected new-pass fallback:

- `is_gimple_assign`
- `gimple_assign_rhs_code`
- `gimple_assign_rhs1`
- `gimple_assign_rhs2`
- `gimple_assign_lhs`
- `gimple_build_assign`
- `gsi_replace`
- `update_stmt`
- `TODO_update_ssa`

### Testing Strategy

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

## Non-Blocking Follow-Ups

- Add a focused scalar tree-SSA compile test that directly asserts `x + x`
  becomes multiply by two in optimized GIMPLE for integral and scalar floating
  cases. This is useful coverage but not required to complete the requested
  evaluation.
- Add negative or boundary tests only if a real uncovered legality boundary is
  found; do not invent broad target-cost policy tests for a generic GIMPLE
  canonicalization.
- If target-specific profitability is the real goal, start a separate RTL or
  target-lowering investigation. That is outside this no-pass GIMPLE draft.

## Open Questions

None blocking. Current GCC source evidence supports the no-pass/no-code
conclusion for this requested optimization.
