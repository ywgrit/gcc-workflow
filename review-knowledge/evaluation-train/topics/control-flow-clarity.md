# control_flow_clarity

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-662F26C34FCA0F29` - Return unchanged Boolean call results directly

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Direct requested style correction for this immediate-forwarding shape; apply it when the equivalence checks find no distinct role for the local.`.
- Judgment: Return a Boolean call expression directly when a newly introduced local only stores its result for the immediately following return, unless the local has a distinct conversion, lifetime, cleanup, diagnostic, or instrumentation role.
- Reviewer intent: Remove a local whose only role is to forward an unchanged Boolean call result into an immediate return.
- Desired quality: Return paths express the operation directly without unnecessary local state.
- Rationale: The source shows a Boolean local initialized from a call and immediately returned without another use, and the reviewer directly requested returning the call expression instead. That supports an expected cleanup for this specific forwarding-local shape, while the supplied snapshot and current-source no-hit do not establish either that the acknowledged edit landed or that the preference is a project-wide rule.
- Scope: C++ compiler-plugin functions where a Boolean call result is assigned to a new local and immediately returned unchanged.
- Applies by paths: `hcc1/ipa-struct-reorg.cc`, `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `bool`, `return`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the local's definition and references in the changed function; confirm that it is initialized once from the call and used only by the immediately following return.
  - Compare the call-expression type, local type, and function return type to determine whether direct return would remove an intentional conversion.
  - Inspect the interval and enclosing scope for cleanup, diagnostics, assertions, instrumentation, mutation, or lifetime behavior that depends on the local.
  - Confirm that the simplification preserves the call, its arguments, evaluation point, and surrounding branch structure.
- Counterexamples:
  - Retain the local when its declared type performs an intentional conversion not preserved by the proposed direct return.
  - Retain the local when it is logged, asserted, transformed, conditionally returned, reused, or needed for cleanup or lifetime management.
  - A named intermediate representing a distinct algorithmic step is not merely a forwarding temporary.
- Taste dimensions: `minimal_state`, `intention_revealing_control_flow`
- Source intents: `hgcc-plugin:64289:841d8838_706f9895`

## `HG-EXP-F28EE12A316D7523` - Audit the presence table before replacing a case split

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory simplification; acceptance depends on confirming the semantic change in the neither-present row.`.
- Judgment: After a separately handled both-present case exits, a residual three-way split for two independent per-side substitutions can be written as one guard per side, but only after confirming that performing no substitution in the neither-present row is intended.
- Reviewer intent: Express two symmetric substitutions with one guard per side while exposing the neither-present behavior changed by the simplification.
- Desired quality: Compact, auditable control flow whose behavior for every presence combination is explicit.
- Rationale: The suggested edit preserves the shown one-present actions and removes duplicated calls, while changing the neither-present row from two substitutions to none. The thread records acceptance but gives no reason establishing whether the change was for clarity, deduplication, or semantics, and the supplied evidence does not establish either behavior as a correctness requirement. The transferable lesson is therefore to validate this simplification with a presence table rather than declaring absent-side substitutions invalid.
- Scope: Loop-analysis patches with two optional aligned-loop handles, a separately completed both-present case, and symmetric residual subscript substitutions.
- Applies by paths: `gcc/*loop*.cc`, `gcc/tree-loop-group-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `poev_instead`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm that the separately handled both-present branch exits before the residual logic.
  - Enumerate all four presence combinations and list the substitutions performed before and after the proposed independent guards, highlighting the neither-present row.
  - For each one-present row, compare the target index, induction value, and replacement bound to confirm that the shorter form preserves the existing operands.
  - Find the comment, caller invariant, or focused test that defines the intended neither-present behavior; if it is unclear, ask the author to state it before accepting the semantic change.
  - Check whether the two substitutions have an ordering, atomicity, or shared-invariant requirement that prevents treating them as independent actions.
- Counterexamples:
  - The both-present path falls through or performs distinct canonicalization that independent guards would not preserve.
  - The neither-present substitutions are an intentional conservative approximation; removing them changes the algorithm and needs separate justification.
  - The two substitutions depend on a shared invariant or ordering, so independent guards are not equivalent to the original branch.
- Taste dimensions: `auditable_control_flow`, `semantic_delta_visibility`
- Source intents: `hgcc:63074:eac466b2_41cf549f`
- Related cards: `HG-EXP-1900C314BFA99006`, `HG-EXP-2E1CE7B6DBDBFE9E`, `HG-EXP-36D3BD43B32A202C`, `HG-EXP-402C064C3C4C8303`, `HG-EXP-E268FB386DD8F2D5`
