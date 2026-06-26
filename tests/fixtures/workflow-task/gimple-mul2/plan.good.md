# Humanize Plan: GIMPLE Multiply-by-Two Rewrite

## Goal Description

Turn the reviewed draft into an implementation only if the evidence gathered
from GCCWiki and gcc-skill shows that a new pass is still justified. The task is
scoped to the `x * 2` to `x + x` GIMPLE rewrite for legal integral cases.

## Acceptance Criteria

- AC-1: Before implementation, record evidence from GCCWiki pages
  `technique-gsi-iteration`, `technique-match-pd`, `technique-ssa-update`, and
  `component-passes`, plus gcc-skill `reference/pass-insertion.md`.
- AC-2: Before code changes, inspect `match.pd` and existing passes such as
  `pass-forwprop` and `pass-ccp`; if existing coverage is sufficient, stop and
  document that result.
- AC-3: Pass insertion is justified with anchor-pass dumps produced by
  `helpers/find_first_divergence.sh` and reviewed with
  `helpers/compare_gimple_dumps.py`.
- AC-4: The implementation updates GIMPLE and SSA using the strategy selected
  from GCCWiki `technique-ssa-update` and gcc-skill pass guidance.
- AC-5: Verification includes `scripts/verify-pass.sh`, positive dump tests,
  negative legality tests, and the relevant tree-SSA testsuite subset.

## Positive Tests

- Compile an integral `x * 2` sample and check the selected `-fdump-tree-*`
  output for the expected `x + x` form.
- Run a sample through `scripts/verify-pass.sh` with the configured build
  directory.
- Compare before/after dumps with `helpers/compare_gimple_dumps.py`.

## Negative Tests

- Volatile operand examples must not be rewritten.
- Side-effecting operands must not be duplicated.
- Signed-overflow-sensitive cases must keep GCC's existing semantics.
- Floating, unsupported vector, and trapping cases must not be rewritten.
- Cases already handled by `match.pd` should not motivate a duplicate pass.

## Path Boundaries

- Do not submit to gcc-patches or Bugzilla.
- Do not edit GCC source files until AC-1 through AC-3 have recorded evidence.
- Do not commit GCC build artifacts, dumps, `runs/`, `outputs/`, or `profile/`.

## Dependencies/Sequence

Review base: `base_commit: fixture-base`.
Every RLCR implementation or review round must re-open GCCWiki pages and
gcc-skill references before GCC internals decisions.

1. Research GCCWiki and gcc-skill evidence, then update the goal tracker with
   links to `technique-gsi-iteration`, `technique-match-pd`,
   `technique-ssa-update`, and `reference/pass-insertion.md`.
2. Check `match.pd` and existing passes for coverage.
3. Generate anchor-pass dumps with `find_first_divergence.sh`.
4. Implement only if the evidence still supports a new pass.
5. Verify with `verify-pass.sh`, dump checks, and targeted testsuite runs.

## Implementation Notes

Use `gimple_stmt_iterator`, `gsi_replace`, `gimple_build_assign`, and
`update_stmt()` for a local RHS rewrite. Escalate to `TODO_update_ssa` only if
the final implementation introduces new SSA names. Keep all humanize RLCR
summaries tied back to the AC list above.
