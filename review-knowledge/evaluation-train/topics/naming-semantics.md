# naming_semantics

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-EF902F203411DA4B` - Keep Helper Verbs Aligned with Analysis Versus Mutation

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `tentative_naming_suggestion`.
- Judgment: When a helper no longer performs discovery or analysis and instead directly marks existing state, prefer a mutating verb that advertises that effect; retain an analysis-oriented name if substantive analysis still determines what to mark.
- Reviewer intent: Keep call sites truthful about side effects when a helper's implementation changes from discovering information to directly marking state.
- Desired quality: Intent-revealing names that distinguish analysis from state mutation.
- Rationale: An analysis-oriented verb can lead callers to expect computation or discovery while overlooking direct state mutation, particularly when a nearby inverse operation restores that state. Frozen upstream verification found no exact helper, while authoritative evidence supports consistent naming but does not verify the proposed replacement. This remains a narrow naming preference tied to the demonstrated behavior change.
- Scope: A C++ IPA helper whose implementation has been simplified from discovery or analysis to direct state marking, especially near an inverse restoration helper.
- Applies by paths: `plugin/hcc1/ipa-*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `analyze_member_copying`, `mark_member_copying`, `restore_member_copying`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Read the complete helper body and classify each operation as discovery, decision, or direct mutation.
  - Inspect all call sites to determine what behavior readers would infer from the current verb and whether that inference matches the body.
  - Compare the helper with any paired restoration operation and verify that the proposed verbs communicate the state transition symmetrically.
  - Search declarations, definitions, callers, comments, and tests to ensure a chosen rename is complete.
  - Reject the rename if the helper still performs substantive analysis that determines which state to modify.
- Counterexamples:
  - Keep an analysis-oriented name when the helper still discovers or computes the condition that determines what state should be marked.
- Taste dimensions: `intention_revealing_names`, `side_effect_visibility`
- Source intents: `hgcc:60174:af819146_76fadee5`
