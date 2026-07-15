# rtl_expression_clarity

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-4099299D52972379` - Question exact-one wrappers around SSE_REG_P conditions

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Expected local readability cleanup when equivalence is demonstrated; otherwise treat it as a review question and do not block the explicit comparison.`.
- Judgment: When an x86 machine-description attribute condition wraps an SSE_REG_P symbol reference in a comparison with one, ask whether direct use is equivalent; simplify only when the predicate's possible values and the containing condition's semantics establish that equivalence.
- Reviewer intent: Keep newly added x86 machine-description attribute conditions concise by considering direct use of an embedded SSE_REG_P predicate without assuming that exact-one comparison and truth testing are interchangeable.
- Desired quality: A minimal condition whose form matches the predicate's demonstrated value semantics.
- Rationale: The review requested the same direct-symbol-reference cleanup at two additions involving the same predicate in one patch, which supports a reusable question for that specific patch shape. The supplied context contains neither the predicate definition nor the post-cleanup form, and no supplied verification establishes equivalence, so it does not support a rule for other predicates or target descriptions.
- Scope: New x86 machine-description attribute conditions that compare an SSE_REG_P symbol reference with one; excludes other predicates, other target families, and conditions whose exact-value semantics are not established.
- Applies by paths: `gcc/config/i386/*.md`, `gcc/config/i386/i386.md`
- Applies by languages: `text`
- Applies by ir: `RTL`, `TARGET`
- Applies by keywords: `SSE_REG_P`, `symbol_ref`, `const_int`, `if_then_else`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify changed x86 machine-description attribute conditions where an SSE_REG_P symbol reference is compared with a const_int value of one.
  - Inspect the predicate's definition or expansion available to the patch and determine every value it can produce; do not infer a zero-or-one domain from its name or from a nearby truth test.
  - Confirm how a direct symbol reference is interpreted by the containing condition and compare that behavior with exact equality for every possible predicate value.
  - If the forms are equivalent, request the direct form consistently for changed occurrences of this pattern; if evidence is absent or the exact value matters, retain the comparison and ask for clarification.
- Counterexamples:
  - A predicate that can produce a nonzero value other than one may make direct truth testing differ from equality with one.
  - An equality comparison should remain when the condition intentionally recognizes the exact value one rather than general truth.
  - A wrapper around a different predicate or in another target description is outside this lesson unless its semantics are independently established.
- Taste dimensions: `semantic_equivalence`, `idiomatic_rtl`, `local_consistency`
- Source intents: `hgcc:60130:8ce26ee7_17a89ebe`, `hgcc:60130:90136a0b_a4cbf866`
- Related cards: `HG-EXP-87B7830C8C8F17DF`
