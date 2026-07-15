# analysis_equivalence

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-94D559CF395C2D51` - Match grouping keys to the intended object equivalence

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Blocking when a key change alters the analysis equivalence relation; require targeted positive and negative evidence.`.
- Judgment: When repeated-load analysis is intended to group sibling component accesses over one SSA-backed object, its key must reduce them to the shared underlying identity; equality of separately produced reference nodes is not an adequate substitute without proof.
- Reviewer intent: Ensure that repeated-load grouping recognizes the intended common underlying object without accidentally collapsing field-sensitive distinctions.
- Desired quality: Semantically correct membership and grouping of related memory loads.
- Rationale: If sibling fields produce unequal temporary reference nodes, common-object loads become false negatives. Conversely, collapsing to the underlying object is wrong when field identity is part of the analysis. Current-source evidence confirms that MEM_REF-over-SSA is a meaningful shape in alias logic, but it does not prove the historical helper's behavior or the required grouping relation.
- Scope: Repeated-load grouping in IPA or GIMPLE analysis where component references are keyed by an SSA-backed underlying object.
- Applies by paths: `gcc/ipa-fnsummary.cc`, `gcc/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`, `SSA`
- Applies by keywords: `MEM_REF`, `get_base_address`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Write down the intended equivalence relation before choosing the key, including whether sibling fields over one SSA base should compare equal.
  - Inspect the extractor's returned tree nodes together with the caller's hash and equality operations; do not infer equality from similar printed expressions.
  - Test at least sibling fields over the same SSA base, the same field over different bases, and distinct objects that happen to have similar reference shapes.
- Counterexamples:
  - A field-sensitive analysis should retain component identity instead of grouping every access to the same containing object.
  - An extractor is suitable when its results are canonicalized or compared structurally in a way that has been shown to implement the intended relation.
- Taste dimensions: `explicit_invariants`, `semantic_precision`
- Source intents: `hgcc:60706:da8e1513_e65e7cef`
- Related cards: `HG-EXP-03D957580EB29C88`, `HG-EXP-8B2C04E2E10DE00C`, `HG-EXP-90A73A33342FF1BA`
