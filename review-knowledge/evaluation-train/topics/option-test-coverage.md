# option_test_coverage

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-DAF1ED00D7E382FE` - Include omitted controls in feature-test expansions

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required correction for the specifically identified omitted control unless equivalent focused coverage is demonstrated.`.
- Judgment: When expanding tests for a configurable pass, check whether an available control for the same feature has been omitted. Add a focused case for the identified control unless equivalent relevant coverage already exists.
- Reviewer intent: Keep an available control for a tested feature from being omitted when that feature's regression tests are expanded.
- Desired quality: Focused regression coverage for the specific selectable control identified as missing from a feature-test expansion.
- Rationale: The supplied test addition varies one plugin parameter, while the reviewer identifies another provided parameter that also needs coverage. This supports checking test-only expansions for an omitted control, but not baseline-versus-value matrices, coverage in every language suite, or a claim that the control was newly introduced or changed. The checklist supports pass reachability and meaningful oracles; the unsuccessful current-source API lookup does not confirm the historical option or test inventory.
- Scope: Additions or expansions of C feature tests for pre-small-loop-unroll that already vary plugin controls and specifically omit another control for the same feature; this is not a mandate for every value or language suite.
- Applies by paths: `testsuite/gcc.dg/hcc1/pre-small-loop-unroll_8.c`, `testsuite/gcc.dg/hcc1/pre-small-loop-unroll_*.c`
- Applies by languages: `c`
- Applies by ir: `LOOP`, `TESTSUITE`
- Applies by keywords: `tree-precunroll-niters`, `tree-precunroll-maxsize`
- Applies by change_kinds: `test`, `new_file`
- Checks:
  - For a feature-test addition, list the exact control tokens varied by the new or changed cases and compare them with controls for the same feature visible in the patch or referenced interface.
  - Search the matching test class for an existing focused case containing the specifically omitted control before requesting another case.
  - For an added case, verify that the exact control appears in the test options and that the oracle distinguishes whether the intended pass behavior occurred.
  - Limit the request to the identified omission; do not infer a value matrix or parallel language-suite requirement without additional evidence.
- Counterexamples:
  - Equivalent focused coverage for the same control and feature already exists in the matching test class.
  - The identified option is not selectable in the tested interface or does not control the feature under test.
  - A parallel test in another language suite is unsupported when that suite is outside the patch and no separate evidence requires it.
  - Additional values or unrelated option combinations provide no distinct regression signal for the identified omission.
- Taste dimensions: `control_coverage_completeness`, `test_oracle_quality`
- Source intents: `hgcc-plugin:64412:3b3c58cd_2bc7d8fd`
