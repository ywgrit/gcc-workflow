# helper_placement

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-56FCBCA49D77D9AC` - Ask whether an external print helper belongs in utilities

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Tentative maintainability question only; the historical exchange does not establish a required utility placement or naming convention.`.
- Judgment: When a feature-specific plugin source file adds an externally declared print or debugging helper, ask whether it should instead live in the existing utility module and whether a rename would improve local consistency.
- Reviewer intent: Prompt a local ownership and naming review when a feature-specific plugin file introduces an external print helper.
- Desired quality: The placement and name of a newly exposed helper are chosen deliberately from the evidence available in the patch.
- Rationale: The frozen diff shows an external print-helper declaration in a new feature file, and the reviewer tentatively suggested utility placement and a different name. It does not show the helper's definition, a cross-pass caller set, the reported relocation, or a naming rationale, so the evidence supports a review question rather than a subsystem policy.
- Scope: New or externally declared print and debugging helpers in feature-specific plugin C++ files. The evidence does not establish cross-pass reuse, an external compatibility contract, semantic naming requirements, or a current upstream rule.
- Applies by paths: `plugin/**/*.cc`, `plugin/**/*.h`, `plugin/hcc1/tree-reference-argument-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`
- Applies by keywords: `print_hae`
- Applies by change_kinds: `new_file`, `interface`, `rename`
- Checks:
  - Locate the helper's declaration, definition, and in-scope call sites; do not infer shared use from an extern declaration alone.
  - Compare the helper's apparent role with the role of the existing plugin utility module and ask whether relocation would make ownership clearer.
  - If the author accepts a rename or move, inspect the touched declaration, definition, and shown uses for consistent placement and naming.
- Counterexamples:
  - The helper is used only by the feature and can remain a feature-local implementation detail.
  - The utility module does not own comparable helpers, so moving this one there would not clarify ownership.
  - A patch does not add, expose, move, or rename a helper; this placement question is then unrelated.
- Taste dimensions: `ownership_clarity`, `local_consistency`
- Source intents: `hgcc:59504:fe445244_4e42340c`
- Related cards: `HG-EXP-3ED87C1D8EB41B25`, `HG-EXP-9326FEE9ABEE5BF2`, `HG-EXP-B0496905AD09D80B`
