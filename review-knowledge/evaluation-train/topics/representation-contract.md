# representation_contract

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-D02DA9883FBB7F35` - Keep width-keyed type selection explicit

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Direct local request for the three displayed branches; advisory for a new diff until the same width-keyed selector shape is shown.`.
- Judgment: When promotion code selects an unsigned tree type from explicit 16-, 32-, and 64-bit keys, prefer the corresponding fixed-width node in each branch unless the selector is intentionally preserving a language or ABI type identity.
- Reviewer intent: Make a promotion selector's chosen unsigned type express the same numeric width used to choose it.
- Desired quality: A locally auditable representation choice in which each explicit width branch and its selected type node describe the same width.
- Rationale: The supplied selector computes a destination width and branches on those three values, while the reviewer named the three correspondingly named fixed-width nodes. This supports an explicit key-to-node alignment lesson. It does not establish that the original nodes have different precision on any target or that the substitutions change layout, portability, or correctness. The cited frozen source confirms only that the requested node identifiers exist.
- Scope: Plugin loop-promotion selectors whose destination type is chosen directly from explicit 16-, 32-, or 64-bit keys; selectors driven by language-type identity are excluded.
- Applies by paths: `hcc1/tree-loop-type-promotion.cc`, `hcc1/*type-promotion*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `TYPE_PRECISION`, `uint16_type_node`, `uint32_type_node`, `uint64_type_node`
- Applies by change_kinds: `implementation`
- Checks:
  - Determine whether the selector key denotes an exact bit width or instead denotes a language or ABI type identity.
  - Enumerate the explicit width branches and compare each branch value with the width named by its selected unsigned type node.
  - Inspect nearby comments and consumers for evidence that primitive-type identity is intentional before requesting fixed-width nodes.
  - Do not extrapolate the three evidenced mappings to other widths without an explicit supported branch and type choice.
- Counterexamples:
  - The selector preserves a source-language or ABI primitive type rather than choosing a representation from a numeric width.
  - The dispatch value is a rank, threshold, or category rather than a bit count.
  - A different width has no evidenced corresponding node or is intentionally unsupported.
- Taste dimensions: `explicit_invariants`, `semantic_precision`
- Source intents: `hgcc-plugin:63331:1fe55210_16ad314a`
- Related cards: `HG-EXP-03D957580EB29C88`, `HG-EXP-15234A8EA9FA4008`, `HG-EXP-998EC49352578EEF`
