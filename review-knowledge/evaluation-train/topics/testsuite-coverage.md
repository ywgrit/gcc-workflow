# testsuite_coverage

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-DB12A0CE43C6A67D` - Consider VALUE coverage in Fortran promotion tests

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Optional, technically specific coverage question; do not block solely on this history or prescribe an outcome without evidence from the current contract and visible test.`.
- Judgment: When a patch adds reference-argument-promotion coverage using ordinary Fortran dummy arguments, ask whether a separate VALUE-attribute case is relevant without assuming that case's classification or expected result.
- Reviewer intent: Prompt explicit consideration of VALUE-attribute coverage when expanding Fortran reference-argument-promotion tests.
- Desired quality: Fortran promotion tests consciously address whether VALUE dummy arguments are a relevant separate input and use an oracle derived from the behavior claimed by the current change.
- Rationale: The visible test uses an ordinary dummy argument, and the reviewer optionally suggests considering the VALUE attribute. A reply reports another case, but that source and its oracle are not supplied. The evidence therefore supports a coverage question, not a negative eligibility rule, runtime requirement, or prescribed result.
- Scope: Fortran reference-argument-promotion test changes that add ordinary-dummy coverage without making the relevance of the VALUE attribute explicit.
- Applies by paths: `plugin/testsuite/gfortran.dg/hcc1/tree-reference-argument-promotion-*.f90`
- Applies by languages: `none`
- Applies by ir: `GIMPLE`, `TESTSUITE`
- Applies by keywords: `VALUE`, `value`
- Applies by change_kinds: `new_file`, `test`
- Checks:
  - Inspect the modified Fortran promotion tests and determine whether they cover only ordinary dummy declarations or also a declaration carrying VALUE.
  - Read the current patch's claimed behavior to decide whether VALUE is a relevant separate input; do not infer its expected classification from the historical discussion.
  - If VALUE coverage is claimed or added, verify that the test source is visible and that its DejaGnu oracle expresses the behavior intended by the current patch.
  - Do not credit a reply reporting added coverage unless the corresponding test source and assertions are reviewable.
- Counterexamples:
  - A visible VALUE-specific test already exercises the same behavior and oracle, so another case would be redundant.
  - The current change neither affects nor claims coverage of Fortran dummy-argument handling.
  - The current change intentionally gives VALUE and ordinary dummies the same supported result, so the test should encode that result rather than impose an unsupported negative oracle.
- Taste dimensions: `focused_patches`, `test_oracle_quality`, `language_semantics`
- Source intents: `hgcc:60155:0431c574_bf7af0fc`
- Related cards: `HG-EXP-7925C1CFE4FC2071`, `HG-EXP-FCF644925BA24077`
