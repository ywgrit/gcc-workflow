# test_configuration

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-ECEC045B6516A673` - Explain and cover fixed branch-hoist test controls

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory nit, but the requested resolution consists of both an explanation and concrete opposite-side coverage for these controls; a reply alone does not verify the artifacts.`.
- Judgment: When an IPA branch-hoist test suite fixes \`lgroup-tile-cost-threshold\` to 1 and disables small-function and called-once inlining, explain those choices and add or identify concrete cases covering a non-1 threshold and enabled inlining.
- Reviewer intent: Make the specific threshold and inlining settings in branch-hoist tests understandable and cover the opposite sides of those settings with identifiable tests.
- Desired quality: For the three identified controls, a recorded rationale and concrete suite coverage using a non-1 threshold and enabled inlining.
- Rationale: The supplied review specifically asks for explanations of the fixed threshold and two no-inlining options, together with tests on their opposite settings. The author reported such coverage and a commit-log explanation, but those resulting artifacts are absent from the supplied context, and the frozen source lookup does not establish the controls' causal effects.
- Scope: C tests in an IPA branch-hoist suite that use a threshold value of 1 together with \`-fno-inline-small-functions\` and \`-fno-inline-functions-called-once\`.
- Applies by paths: `gcc/testsuite/gcc.dg/ipa/ipa-branch-hoist-*.c`, `gcc/testsuite/gcc.dg/ipa/ipa-branch-hoist-1.c`
- Applies by languages: `c`
- Applies by ir: `IPA`, `LTO`, `TESTSUITE`
- Applies by keywords: `dg-options`, `--param`, `lgroup-tile-cost-threshold`, `-fno-inline-small-functions`, `-fno-inline-functions-called-once`
- Applies by change_kinds: `test`, `option`
- Checks:
  - Inspect the affected branch-hoist test additions for a threshold value of 1 and the two identified no-inlining options.
  - Verify that the commit message or test documentation explains why those specific settings were selected.
  - Locate concrete suite cases using a non-1 threshold and enabled inlining; an existing case may satisfy the request when it is clearly identified.
  - Confirm that referenced opposite-side cases are present in reviewable artifacts rather than accepting a reply as proof, without requiring duplication in every positive test.
- Counterexamples:
  - The changed tests do not use the identified threshold or no-inlining controls.
  - A visible explanation and identifiable opposite-side suite cases already cover the requested boundaries, so another duplicate case is unnecessary.
  - An unrelated nondefault option is outside this evidenced lesson and should not be inventoried or removed under it.
- Taste dimensions: `deterministic_configuration`, `boundary_coverage`, `review_traceability`
- Source intents: `hgcc:61650:72357e0f_aac69470`
- Related cards: `HG-EXP-57847DF13DF08E0E`, `HG-EXP-6F38D2D61449E06B`, `HG-EXP-ADD5C3945F2D6441`, `HG-EXP-FDD6036F6610EDA9`
