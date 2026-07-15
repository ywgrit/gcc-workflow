# api_contracts

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-16DDB23CC09044EC` - Separate declaration kind from nullability at accessor-fed helpers

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Nit-level contract and simplification suggestion, conditional on proving the kind of non-null results; no non-nullness requirement is implied.`.
- Judgment: When an internal helper receives a value from gimple_call_fndecl, assess independently whether the value may be null and what kind every non-null value has. A proven FUNCTION_DECL kind invariant can justify removing the kind branch or expressing it through a checked access or assertion; it does not justify removing null handling.
- Reviewer intent: Align a helper's defensive checks with the guarantees of the value-producing accessor while treating declaration kind and nullability as separate questions.
- Desired quality: A small builtin classifier avoids a redundant node-kind branch while preserving every input case that its caller and accessor contracts permit.
- Rationale: A node-kind check can be redundant when an accessor guarantees the kind of every non-null result, but that guarantee says nothing about nullability. The review identified two accessor-fed call sites, while the supplied context does not show those callers or specify null-result behavior, so only the conditional kind-check simplification transfers.
- Scope: File-local builtin-code helpers in narrowly related plugin GIMPLE code when their inputs come from gimple_call_fndecl. The evidence supports reconsidering a declaration-kind check, not asserting a non-null direct-callee contract or imposing a general helper-boundary rule.
- Applies by paths: `hcc1/tree-split-function-*.cc`, `hcc1/tree-split-function-arg.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `gimple_call_fndecl`, `FUNCTION_DECL`, `fndecl_built_in_p`, `END_BUILTINS`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate the helper's call sites in the reviewed revision and identify the exact value passed at each one, distinguishing accessor results from arbitrary tree values.
  - Inspect the targeted implementation or contract of gimple_call_fndecl and establish separately whether it may return null and whether every non-null result is a FUNCTION_DECL.
  - Trace the helper's handling of null values, wrong node kinds, non-normal builtins, and supported no-match results; remove only the branch made unreachable by a proven contract.
  - If the non-null result kind is proven, confirm that the chosen checked access or assertion does not erase required null handling; otherwise retain explicit validation.
- Counterexamples:
  - A call site passes an arbitrary tree value rather than the accessor result, so the helper remains a genuine node-kind boundary.
  - The accessor contract permits a null result; knowing the kind of non-null results does not make the null guard redundant.
  - The helper intentionally accepts wrong-kind nodes as supported no-match inputs, so replacing validation with an assertion would change its interface.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63796:d4492928_5b285b87`
- Related cards: `HG-EXP-2E113C61D233E0FA`, `HG-EXP-778A9A7A42FB2994`, `HG-EXP-C1308962DED83B20`
