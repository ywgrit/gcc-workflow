# maintainability_simplicity

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-EE78055EAAD05C6D` - Match Function-Local State to an Existence-Only Decision

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Direct maintainability recommendation for the evidenced local data-flow pattern; no broader interface or field-removal requirement is established.`.
- Judgment: When a function-local scan populates a set but subsequently asks only whether the set is empty, use direct existence state if element identity, count, and uniqueness have no semantic role.
- Reviewer intent: Simplify a function-local reduction scan so it records only whether a qualifying reduction exists, while leaving broader type-field questions to their actual consumers.
- Desired quality: Minimal local state that represents exactly the distinction used by the enclosing decision.
- Rationale: A set records distinctions that the evidenced local decision does not inspect. A boolean or direct existential test makes that decision explicit, but the supplied evidence does not establish allocation savings, a caller-facing collection contract, or safe removal of discriminator state still used by diagnostics.
- Scope: Function-local reduction scans in loop-unrolling C++ implementations where a temporary set is populated and then queried only for emptiness. Excludes returned or shared collections and removal of discriminator state used elsewhere.
- Applies by paths: `hcc1/tree-precunroll.cc`, `hcc1/tree-*unroll*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `hash_set`, `is_empty`
- Applies by change_kinds: `implementation`
- Checks:
  - Within the changed function, trace the temporary set from declaration through every insertion and read; confirm that only its empty versus nonempty state affects control flow.
  - Confirm that no insertion result is consumed and that element identity, count, uniqueness, iteration, transfer, or later diagnostic output is unused.
  - Compare the zero-match and one-or-more-match paths after substituting existence state, ensuring that the same qualifying predicate controls the same return or branch.
  - Before also removing a type test or field, inspect its producer and every remaining diagnostic or dump use; do not treat the local accumulator simplification as proof that those distinctions are redundant.
- Counterexamples:
  - The collected elements are later iterated, passed onward, counted, or inspected by identity.
  - Duplicate suppression or the number of distinct elements affects the decision.
  - A discriminator filters values that the producer can still emit, or the discriminator remains part of required diagnostic output.
- Taste dimensions: `minimal_state`, `explicit_invariants`
- Source intents: `hgcc-plugin:63219:fa9b9d93_54c0b492`
- Related cards: `HG-EXP-17869E1B1751AA00`, `HG-EXP-46061212D2325856`, `HG-EXP-C642BDEF46D17048`, `HG-EXP-CAAF6BA5B91C31FD`
