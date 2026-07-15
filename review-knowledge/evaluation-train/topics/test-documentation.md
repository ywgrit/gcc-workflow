# test_documentation

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-D04F9425C620335C` - Describe what each affected test exercises

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Review-requested maintainability change for affected descriptions; no universal format, mandatory result sentence, or execution workflow is established.`.
- Judgment: When an affected test's prose description only says how dg-do, dg-options, or dg-final operate, revise that prose to name the concrete aspect the case exercises.
- Reviewer intent: Replace generic harness prose in affected loop tests with a concrete description of the aspect each case is meant to exercise.
- Desired quality: A maintainer can identify the specific focus of each affected test without treating directive mechanics as the test's purpose.
- Rationale: The displayed header describes only how the harness runs and checks the test. The reviewer requested a concrete test-specific focus and extended that request to other affected tests. The final wording and later formatting correction are not supplied, so the evidence establishes neither a mandatory expected-result sentence nor a detailed formatting convention.
- Scope: Prose description blocks in the affected family of loop-tiling Tree-SSA tests when their text merely describes harness mechanics.
- Applies by paths: `gcc/testsuite/gcc.dg/tree-ssa/ltile-*.c`, `gcc/testsuite/gcc.dg/tree-ssa/ltile-38.c`
- Applies by languages: `c`
- Applies by ir: `TESTSUITE`, `LOOP`
- Applies by keywords: `Description:`, `dg-do`, `dg-options`, `dg-final`
- Applies by change_kinds: `test`
- Checks:
  - Inspect every prose description added or changed in the affected test group and determine whether it identifies a concrete test focus.
  - Treat text that only paraphrases dg-do, dg-options, or dg-final as generic and request a case-specific description of what is exercised.
  - Keep the request within tests touched or explicitly grouped by the patch; do not infer formatting details or a suite-wide rewrite from the unavailable final revision.
- Counterexamples:
  - A description that already names the case's concrete focus need not also contain a separately phrased expected result.
  - A test containing required DejaGnu directives but no prose-description block is not, from this evidence alone, required to gain a new header.
  - Untouched tests outside the explicitly affected group do not justify unrelated documentation churn.
- Taste dimensions: `test_intent_clarity`
- Source intents: `hgcc:63074:b743f804_5c6bae09`
- Related cards: `HG-EXP-1D33E521BDE2B315`, `HG-EXP-71A62B5137CC7209`, `HG-EXP-EFE808397F7FA399`
