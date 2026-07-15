# correctness_side_effects

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-072B58CC6DEA78A4` - Separate call-graph lookup from materialization

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `correctness_question_until_accessor_semantics_are_proven`.
- Judgment: For an operation that only queries an existing call-graph node's summary or property, verify that the chosen accessor does not materialize a missing node and handle absence explicitly; use a creating accessor only when materialization is part of the operation's contract.
- Reviewer intent: Ensure that a read-only graph query does not create shared compiler state merely to answer whether an existing node has a property.
- Desired quality: Call-graph queries have deliberate, explicit object-creation semantics and handle absence without unintended mutation.
- Rationale: Creating a graph node during a membership query can change shared state and expose later processing to an object the analysis otherwise did not require. Conversely, registration and graph-construction operations may legitimately require creation.
- Scope: Read-only membership or summary queries in IPA plugin code that convert declarations to call-graph nodes. Current exact hits show creating accessors in deliberate registration and alias-creation contexts, not a comparable read-only query, and the historical follow-up is unavailable; target-version accessor semantics must therefore be inspected.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-lap-dp.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `cgraph_node`, `get_create`, `former_clone_of`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the accessor declaration and implementation in the target compiler version and record its behavior when the declaration has no existing node.
  - Exercise the absent-node case and compare call-graph dumps or node counts before and after the query.
  - Trace the null or absent result through the membership test and verify that later passes cannot observe a newly created node unless creation was intended.
- Counterexamples:
  - The operation is explicitly registering a function, constructing an alias, or otherwise responsible for materializing graph state.
  - The selected accessor is proven non-creating for the target version despite an ambiguous name or wrapper.
- Taste dimensions: `side_effect_visibility`, `explicit_creation_semantics`
- Source intents: `hgcc:60121:b472626e_de82023f`
