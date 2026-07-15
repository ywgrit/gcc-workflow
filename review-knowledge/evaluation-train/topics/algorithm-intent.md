# algorithm_intent

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-CA26CC53C121B251` - Ask whether reordered CFG traversal preserves its result

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Clarification-level design question; an explanation of intended behavior may resolve it, and this lesson alone does not require a formal proof, test matrix, or efficiency justification.`.
- Judgment: When a broad CFG walk is replaced by staged walks between post-dominator boundaries and the patch appears to retain similar stopping conditions, ask whether the result is intended to remain the same despite a different visit order.
- Reviewer intent: Clarify whether a segmented post-dominator traversal is intended to produce the same result as the prior broad walk despite possible ordering differences.
- Desired quality: A review exchange that makes the intended relationship between the old and new traversal results, and the relevance of changed visit order, explicit.
- Rationale: A changed visit order can matter when a traversal stops after encountering one of several conditions, so the intended relationship between the old and new results is worth clarifying. The resolved exchange does not prove result equivalence, single-visit behavior, or an efficiency benefit.
- Scope: Tree-SSA analysis rewrites that replace a broad CFG walk with staged walks between post-dominator boundaries while retaining apparently similar stopping conditions.
- Applies by paths: `gcc/tree-ssa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `SSA`
- Applies by keywords: `CDI_POST_DOMINATORS`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare the visible old and new traversal shapes to determine whether the patch reorders visits while apparently retaining similar result-producing stop conditions.
  - Ask whether the new traversal is intended to return the same result and whether the changed visit order can affect which stopping condition is encountered.
  - If the patch intentionally changes the search domain or termination behavior, record that as a different contract; do not demand domain enumeration, asymptotic analysis, a CFG-shape test matrix, or an independent efficiency benefit from this lesson alone.
- Counterexamples:
  - The patch explicitly changes the traversal boundary or termination contract, so review the intended new behavior instead of presuming equivalence.
  - The patch only renames or extracts traversal code without changing visit order, search boundaries, or result selection, making the ordering question redundant.
- Taste dimensions: `behavioral_intent_clarity`
- Source intents: `hgcc:62896:cc83d83d_7c9cd46f`
- Related cards: `HG-EXP-06E729607D129E2C`, `HG-EXP-6D3550608BC5305C`, `HG-EXP-A32C0419D242DC4B`
