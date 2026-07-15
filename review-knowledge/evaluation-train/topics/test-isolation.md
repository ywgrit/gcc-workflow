# test_isolation

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-EC27C9249694D3ED` - Question noinline when constant propagation must be excluded

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory in the supplied thread; request the attribute change only for the named constant-propagation isolation goal and after checking current semantics.`.
- Judgment: When a C loop-optimization test marks a helper \`noinline\` but also intends to exclude interprocedural constant propagation, review whether \`noipa\` is appropriate for that specific goal and verify the current compiler's attribute semantics before requesting the change.
- Reviewer intent: Ensure that a focused loop-optimization test addresses its explicitly named concern about interprocedural constant propagation.
- Desired quality: A test setup whose isolation mechanism is matched to the specific interprocedural behavior the test intends to exclude.
- Rationale: The source shows a helper called with fixed arguments and a loop-pass oracle; the reviewer named interprocedural constant propagation and preferred \`noipa\`, and the author reported accepting that edit. The thread supplies no basis for claims about cloning, specialization, or complete IPA isolation, while the frozen source lookup found no exact API evidence.
- Scope: Focused C tests of a non-IPA loop optimization that mark a helper \`noinline\` while explicitly seeking to exclude interprocedural constant propagation.
- Applies by paths: `testsuite/gcc.dg/hcc1/pre-small-loop-unroll*.c`, `testsuite/gcc.dg/hcc1/pre-small-loop-unroll_1.c`
- Applies by languages: `c`
- Applies by ir: `IPA`, `LOOP`, `TESTSUITE`
- Applies by keywords: `noinline`, `noipa`
- Applies by change_kinds: `test`
- Checks:
  - Read the test description, compiler options, helper call sites, and oracle to determine whether excluding interprocedural constant propagation is an explicit part of the setup.
  - If the helper is marked \`noinline\`, distinguish an inlining-only concern from the separately stated constant-propagation concern.
  - Before recommending \`noipa\`, verify its semantics for the compiler version under review; do not infer them from this historical thread or the no-exact-hit record.
  - If the author accepts the request, confirm that the resulting patch contains the attribute change rather than relying on the reply alone.
- Counterexamples:
  - The test only needs to prevent inlining and supplies no reason to exclude interprocedural constant propagation.
  - Interprocedural constant propagation is itself part of the behavior being tested.
  - The current compiler's supported attributes or semantics have not been established, so the historical preference alone cannot justify a prescriptive edit.
- Taste dimensions: `test_oracle_quality`, `transformation_isolation`
- Source intents: `hgcc-plugin:64412:251c1f61_68021f56`
