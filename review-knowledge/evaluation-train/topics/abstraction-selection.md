# abstraction_selection

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-DB126CF58CC9A82B` - Query properties at their representing abstraction

- Lifecycle: `active`; kind: `heuristic`; generality: `gcc_domain`; enforcement: `Conditional implementation preference requiring proof that the representation and pass stage match the predicate.`.
- Judgment: When an IPA decision asks whether a function node references global-variable symbols, prefer the callgraph or IPA reference relation and classify referenced variable-pool nodes directly. Retain SSA traversal when statement-level use details are required or valid IPA reference data is unavailable.
- Reviewer intent: Use the compiler representation that directly models a function-to-symbol relationship instead of an incidental operand-level proxy.
- Desired quality: Reliable and idiomatic detection of global-variable references with explicit lifecycle assumptions.
- Rationale: A selected-SSA-name scan can depend on incidental name creation and filtering, while the symbol-reference relation expresses the queried property directly. Current evidence confirms cgraph_node and varpool_node usage and the IPA framework, but it does not show the exact reference iterator or prove equivalence with the historical SSA scan; the recommendation therefore remains conditional.
- Scope: IPA analyses with valid reference data and a function-to-global-symbol predicate. Current-source hits establish the relevant node types only; they do not verify the historical query pattern or its completeness relative to SSA traversal.
- Applies by paths: `hcc1/ipa-struct-reorg.cc`, `**/ipa*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `cgraph_node`, `varpool_node`, `SSA_NAME`
- Applies by change_kinds: `implementation`
- Checks:
  - State the required predicate precisely: any function-to-symbol reference, a possible alias to global memory, or a particular statement-level access.
  - Inspect current headers and implementation to identify the supported reference-iteration API and the node type used for referenced variables.
  - Verify that reference data has been built and remains valid at the pass stage, including any relevant LTO stage.
  - Compare the old and proposed decisions on cases whose global relationship is not represented by the selected nonvirtual SSA uses.
  - If the predicate concerns possible aliasing rather than explicit symbol references, evaluate the current alias-analysis query instead of substituting callgraph iteration.
- Counterexamples:
  - The analysis needs the exact statement, operand position, use count, or virtual-operand detail, so symbol-reference iteration is too coarse.
  - IPA references have not yet been built, were invalidated, or are unavailable at the relevant LTO stage.
  - The real question is whether a pointer may alias global storage rather than whether the function explicitly references a global symbol.
- Taste dimensions: `abstraction_alignment`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:64289:a7148d2b_d022f1a1`
- Related cards: `HG-EXP-114B913DBAFDF268`, `HG-EXP-96629704C6E19DDD`
