# optimization_effectiveness

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-88897A7F94DE73F3` - Match the trip-limiting endpoint, not any outer-IV use

- Lifecycle: `active`; kind: `case_lesson`; generality: `subsystem`; enforcement: `Required optimization-effectiveness gate; rejection is warranted, but the evidence does not establish a wrong-code defect.`.
- Judgment: When a nested-loop transformation relies on specializing an enclosing induction value to expose an inner trip count, candidate matching must relate the cross-loop dependency to the inner induction direction and its trip-limiting endpoint.
- Reviewer intent: Reject nested-loop candidates when specializing an enclosing induction value would not make the inner loop's trip-limiting endpoint known.
- Desired quality: Direction-aware candidate matching that selects only loop relationships capable of exposing the trip count required by the transformation.
- Rationale: An outer induction value can appear in an inner loop without controlling its trip count. For example, a positively advancing inner loop may start from the outer value but stop at an unrelated runtime bound; specializing the start leaves the limiting bound dynamic. Scalar-evolution evidence supports reasoning from base, step, and trip count, but no exact current upstream matcher was found, so this remains transformation-specific.
- Scope: Nested-loop candidate matching for versioning followed by complete-unroll-style transformations that require the inner trip count to become known; not a rule for every loop bound.
- Applies by paths: `hcc1/tree-*.cc`, `hcc1/tree-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `affine_iv`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the inner induction variable's initial value, step sign, exit comparison, and endpoint that limits its iterations.
  - Trace which exit operand depends on the enclosing induction value and prove that it is the limiting endpoint for the observed induction direction.
  - Add a negative test with a positive-step inner loop initialized from an enclosing induction value but bounded by an unrelated runtime value; verify that the transformation is not selected.
  - Add the complementary reversed-induction case and verify that matching follows its limiting endpoint rather than a fixed operand position.
- Counterexamples:
  - Do not require an enclosing-IV dependency when both inner endpoints already yield a proven constant trip count or when the transformation's contract does not depend on exposing the inner trip count.
- Taste dimensions: `explicit_invariants`, `focused_patches`
- Source intents: `hgcc-plugin:63219:8721e05c_3839571a`
- Related cards: `HG-EXP-4E96A857B3D0F88C`, `HG-EXP-7641D835D3A35DCE`, `HG-EXP-CA06C191ACCEC3DF`
