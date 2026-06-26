# Draft: GIMPLE Multiply-by-Two Rewrite

## Design

### Pattern Recognition Strategy

Research starts with GCCWiki pages `technique-gsi-iteration`,
`technique-match-pd`, `technique-ssa-update`, `component-passes`, and
`pass-forwprop`. Existing coverage must be checked in `match.pd` and in nearby
existing passes before proposing a new pass. If `match.pd` already canonicalizes
the target form under the relevant optimization options, this task should become
a documentation or test-only change instead of a new pass.

The recognizer should look for a GIMPLE assign whose RHS is an integral
multiply by constant two. The draft should compare this with existing coverage
in forward propagation and simplification passes so the pass does not duplicate
work already handled by GCC.

### Transformation Legality Checks

The transformation is only legal for suitable integral operations where
`x + x` preserves the same observable behavior as `x * 2`. The design must
reject volatile operands, expressions with side effects, unsupported vector or
floating types, cases where overflow semantics differ, and cases that could
change exception or trapping behavior. The draft should cite GCCWiki legality
guidance from `technique-match-pd` and GIMPLE statement handling from
`technique-gsi-iteration`.

### SSA Update Strategy

Use gcc-skill guidance in `skills/gcc-skill/reference/pass-insertion.md` and
GCCWiki `technique-ssa-update` before choosing between local `update_stmt()`
and a pass-level `TODO_update_ssa`. A simple in-place RHS replacement should
prefer `update_stmt()` after building the new RHS; a rewrite that creates new
SSA names must explicitly request `TODO_update_ssa` and verify the result.

### IR and Data-Flow Invariants

The draft must preserve GIMPLE SSA form, avoid duplicating side effects, and
record whether the rewrite changes data-flow facts or requires pass-level SSA
maintenance. The default local RHS rewrite should keep existing SSA names unless
the implementation evidence proves new names are required.

### Pass Ordering

Do not hardcode insertion by intuition. Use
`skills/gcc-skill/helpers/find_first_divergence.sh` and
`skills/gcc-skill/helpers/compare_gimple_dumps.py` to compare anchor-pass dumps
around `pass-forwprop`, `pass-ccp`, and the optimized dump. The draft should
record the anchor pass, dump command, and whether `x * 2` is still present
before the proposed insertion point.

### GCC Context to Refresh During Humanize

Every RLCR implementation or review round must re-open GCCWiki page IDs
`technique-gsi-iteration`, `technique-match-pd`, `technique-ssa-update`,
`component-passes`, and gcc-skill `reference/pass-insertion.md` before GCC
internals decisions.

### Humanize Handoff (review base and no-pass default)

Review base: `base_commit: fixture-base`.
If `match.pd` or existing passes already cover the requested transformation,
the no-pass/no-code result is complete and optional testsuite-only work remains
non-blocking.

## Implementation Plan

### Files to create/modify

- `gcc/tree-pass.h` or existing pass registration files, depending on the
  selected insertion point.
- A new GIMPLE pass file only if existing `match.pd` and passes do not already
  cover the case.
- `gcc/testsuite/gcc.dg/tree-ssa/` tests with dump checks.
- GCC changelog entry if implementation proceeds after human review.

### Key GCC APIs

- `gimple_assign_rhs_code`, `gimple_assign_rhs1`, and `gimple_assign_rhs2`.
- `gimple_build_assign` for the replacement statement or RHS.
- `gimple_stmt_iterator`, `gsi_replace`, and `update_stmt()` as documented by
  GCCWiki `technique-gsi-iteration`.
- `TODO_update_ssa` only if new SSA names are introduced.

### Testing Strategy

Positive tests should compile integral examples and verify the relevant
`-fdump-tree-*` output contains the intended `x + x` form after the anchor pass.
Negative tests should cover volatile operands, side effects, signed-overflow
sensitive cases, unsupported types, and cases already simplified by
`match.pd`. Quick verification should use `scripts/verify-pass.sh`; dump
comparison should use `compare_gimple_dumps.py`; standard verification should
run the relevant tree-SSA testsuite subset.

## Open Questions

- Does `match.pd` or an existing pass already perform the desired rewrite for
  the optimization levels in scope?
- Which anchor pass leaves the pattern present and gives the smallest legal
  insertion surface?
- Is this rewrite profitable on the primary target `x86_64-linux-gnu`, or is it
  only useful as a pass-development exercise?

## Non-Blocking Follow-Ups

- If existing GCC coverage is sufficient, consider a testsuite-only patch only
  when explicitly requested.
