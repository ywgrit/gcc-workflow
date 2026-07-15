# local_expression_choice

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-0586CBD706F9B898` - Consider a minimum expression for a pure two-value selection

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory local style suggestion, contingent on demonstrated semantic equivalence.`.
- Judgment: When a C++ branch only assigns the lesser of two already-computed compatible values, consider replacing it with a single MIN expression after verifying semantic equivalence.
- Reviewer intent: Suggest a single MIN expression for a branch whose only effect is assigning the smaller of two integer values.
- Desired quality: Faithful application of a localized preference for expressing a pure two-value selection in one expression.
- Rationale: The code-only review suggestion demonstrates a preference for the one-expression form in this narrow patch shape. It does not establish that the form is canonical across the subsystem or support a general readability, maintenance, or performance claim.
- Scope: Branch-only assignments selecting the lesser of two already-computed compatible values in local plugin C++ code.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `MIN`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm that both branch arms assign the same destination and differ only in which of two values they select.
  - Verify that both candidate values are already available and compatible, and that the substitution does not change side effects, evaluation, conversions, or result type.
  - Compare the original and proposed results for the less-than, equal, and greater-than cases.
- Counterexamples:
  - Keep the branch when either arm performs logging, validation, mutation, or any operation beyond selecting a value.
  - Do not apply the substitution when an operand has side effects or differing conversions make equivalence uncertain.
- Taste dimensions: `concision`, `semantic_equivalence`
- Source intents: `hgcc-plugin:63281:61ddbbf5_f6afda7e`
- Related cards: `HG-EXP-BE8174E721674616`
