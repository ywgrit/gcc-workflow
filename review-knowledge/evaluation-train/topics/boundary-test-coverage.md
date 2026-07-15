# boundary_test_coverage

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-4AF705F42D0F91F1` - Test established unsupported loop-bound shapes negatively

- Lifecycle: `active`; kind: `case_lesson`; generality: `subsystem`; enforcement: `Advisory coverage suggestion; a negative expectation is justified only while the exact form remains unsupported.`.
- Judgment: For pre-small-loop-unroll, treat a proposed multiplicative loop-bound shape as a negative case only after confirming it is unsupported; keep a supported simple-bound fixture as a positive control and do not generalize one shape to every complex expression.
- Reviewer intent: Probe a loop transformation with a more complex upper bound and, when that exact shape is confirmed unsupported, represent it as a negative test rather than a positive transformation case.
- Desired quality: Tests whose positive and negative expectations reflect demonstrated pass-eligibility boundaries.
- Rationale: The supplied diff is a positive simple-bound test with a transformation oracle. The discussion separately proposes a multiplicative bound, and the reply identifies that complex-bound transformation as unsupported and reports adding separate negative cases. Those negative files are not supplied, and the frozen current-source search found no exact candidate, so present support status remains unverified.
- Scope: Tests across the pre-small-loop-unroll subsystem when an exact loop-bound shape has independently been established as unsupported; the historical evidence demonstrates only a multiplicative inner-loop bound.
- Applies by paths: `testsuite/gcc.dg/hcc1/pre-small-loop-unroll*.c`, `testsuite/gcc.dg/hcc1/pre-small-loop-unroll_9.c`
- Applies by languages: `c`
- Applies by ir: `LOOP`, `TESTSUITE`
- Applies by keywords: `pre-small-loop-unroll`
- Applies by change_kinds: `test`
- Checks:
  - Confirm from the current implementation or maintained design evidence that the exact proposed bound shape is unsupported.
  - Verify that the supported simple-bound fixture enables the pass and retains a positive transformation oracle.
  - Review a separate negative fixture for the unsupported bound and confirm that its oracle fails if the pass performs the excluded transformation.
  - Run the focused positive and negative tests and inspect the relevant pass output to confirm their opposite expectations are active.
  - Require separate support evidence before classifying another complex bound as positive or negative.
- Counterexamples:
  - Use a positive expectation when current implementation and legality evidence establish support for the exact bound shape.
  - Do not classify a different complex expression from this single multiplicative example without checking its support status.
  - A purported negative case without an oracle capable of detecting the transformation does not preserve the boundary.
- Taste dimensions: `boundary_coverage`, `test_oracle_alignment`
- Source intents: `hgcc-plugin:64412:81b2e4d9_63d37f7b`
