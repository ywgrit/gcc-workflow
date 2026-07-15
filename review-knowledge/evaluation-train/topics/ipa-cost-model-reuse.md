# ipa_cost_model_reuse

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-545DE9CB7D145DBB` - Consider sharing near-identical move-cost calculations

- Lifecycle: `active`; kind: `heuristic`; generality: `subsystem`; enforcement: `Tentative, advisory refactoring suggestion; it is not a prerequisite for acceptance and does not require a formal divergence proof or new testing burden.`.
- Judgment: When an IPA or inlining cost helper mirrors estimate_move_cost apart from a small context-specific choice, consider representing that choice as an argument to the shared estimator.
- Reviewer intent: Encourage one implementation for near-identical move-cost calculations, with a small inlining-specific choice visible at its call site.
- Desired quality: Common cost arithmetic remains in one maintainable implementation while exceptional policy is selected explicitly.
- Rationale: The reviewed helper copied the established estimator's vector handling, size calculation, threshold, and fallback cost while changing the final divisor. Parameterizing that isolated choice can reduce drift between copies. Frozen current-source evidence shows estimate_move_cost used by multiple IPA calculations, but it does not demonstrate the historical copy or its reported later refactor.
- Scope: IPA and inlining cost code where a proposed helper is structurally equivalent to the established move-cost estimator apart from a small call-context choice.
- Applies by paths: `gcc/*inline*.cc`, `gcc/ipa-*.cc`, `gcc/tree-inline.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `estimate_move_cost`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Search the changed cost-model code for a new estimator alongside estimate_move_cost.
  - Compare their inputs, branches, arithmetic, units, and type handling to identify whether the difference is limited to one context-specific value.
  - If the calculations are otherwise equivalent, suggest a parameter or similarly small policy input and inspect whether the exceptional call site selects it explicitly.
  - If the exceptional value is described as a workaround, ask for a nearby comment that limits its meaning to that context.
- Counterexamples:
  - Keep a separate estimator when its inputs, units, control flow, or intended cost semantics are materially different.
  - Do not force many unrelated policy branches into one helper when separation makes genuinely different algorithms clearer.
- Taste dimensions: `reuse_existing_abstractions`, `explicit_policy_selection`
- Source intents: `hgcc:59319:a5419e6d_68df477d`
- Related cards: `HG-EXP-1516C3B06A9C08C6`, `HG-EXP-3D24E8501E7A87D3`
