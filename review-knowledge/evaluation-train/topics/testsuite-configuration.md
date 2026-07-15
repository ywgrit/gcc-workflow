# testsuite_configuration

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-57847DF13DF08E0E` - Review sibling worker settings per test

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `For the explicitly review-designated sibling tests, treat both the worker reductions and the inlining-driven oracle recalculation as required corrections, but verify each file individually. This record establishes no common starting or replacement value.`.
- Judgment: When review identifies a related set of loop-parallelization tests for lower worker counts, inspect and revise each test from its own configuration rather than assuming the siblings start from or need one common value. Recalculate transformation-hit assertions independently from the post-inlining dump for each affected test.
- Reviewer intent: For each review-designated sibling loop-parallelization test, lower its worker setting as requested without assuming one common value, and separately recompute transformation-hit assertions affected by inlining.
- Desired quality: Per-test option values and transformation-count oracles that are justified independently by each scenario and its optimized form.
- Rationale: The source requests lower worker settings for a narrowly named sibling group and separately attributes recalculation of dump-hit counts to inlining. Only one test's configuration is supplied, so the record establishes neither a shared starting value nor a common replacement for the siblings. It also supplies no replacement count or revised oracle values. The no-exact-hit record adds no conclusion about current option behavior.
- Scope: A narrow sibling family of Fortran loop-parallelization tests containing worker-count options and exact dump-hit assertions whose values may change after inlining; excludes unrelated tests and cases where worker scale is itself the test subject.
- Applies by paths: `plugin/testsuite/gfortran.dg/hcc1/auto-loop-parallelize-2[3-7].f90`, `plugin/testsuite/gfortran.dg/hcc1/auto-loop-parallelize-23.f90`
- Applies by languages: `gcc-option`, `none`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `dg-options`, `-ftree-parallelize-loops=128`, `scan-tree-dump-times`
- Applies by change_kinds: `new_file`, `option`, `test`
- Checks:
  - Enumerate the sibling tests identified by the review and inspect each file's actual worker option and dump-count oracle instead of assuming they match.
  - For each affected test, verify that the revised diff supplies an explicit supported lower worker value; do not propagate one replacement value without per-file evidence.
  - Inspect the relevant post-inlining pass dump for each test and derive its transformation-hit count from the optimized program rather than from source-level routine counts.
  - Review the worker-option change and the inlining-sensitive oracle change as separate corrections, then run each affected test with its revised expectations.
- Counterexamples:
  - A test that deliberately exercises worker scaling or an exact worker boundary should not have that value lowered without evidence that the scenario changed.
  - Sibling tests with different configurations do not need a common replacement merely because review grouped them together.
  - A test whose relevant code is not inlined and whose dump count is verified from actual pass output does not need an oracle change solely because a related test does.
- Taste dimensions: `configuration_intent`, `per_test_evidence`, `oracle_fidelity`, `evidence_bounded_scope`
- Source intents: `hgcc:60141:9583cdc8_1fba1e97`
- Related cards: `HG-EXP-6F38D2D61449E06B`, `HG-EXP-E01DD7A43767E587`, `HG-EXP-ECEC045B6516A673`
