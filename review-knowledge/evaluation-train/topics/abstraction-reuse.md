# abstraction_reuse

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-4F0343E6840AC71A` - Question whether a local repair wrapper has a distinct purpose

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Non-blocking review question; request removal only after caller evidence shows that the wrapper's checks, result, and policy are redundant.`.
- Judgment: When a patch adds one local helper that validates a CFG shape and then delegates the mutation to another local helper, inspect its callers and ask whether the wrapper's checks or result justify the extra boundary before suggesting a direct call.
- Reviewer intent: Keep a local CFG repair direct when an added wrapper provides no distinct validation, result, reuse, or policy.
- Desired quality: A repair path with no extra helper boundary unless that boundary carries behavior or meaning its callers need.
- Rationale: The shown wrapper performed validation and returned repair status, so its redundancy cannot be established from its body alone. The supplied context did not show its callers or the post-review code, which supports a conditional abstraction-economy question rather than a finding that direct invocation is safe or that either helper is canonical.
- Scope: New file-local helper pairs in tree-loop CFG repair code where one helper validates a conditional-block shape and delegates the mutation to the other.
- Applies by paths: `gcc/tree-loop-group-*.cc`, `gcc/tree-loop-group-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `LOOP`
- Applies by keywords: `GIMPLE_COND`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare the wrapper with the delegated helper and list each behavior the wrapper adds, including validation, diagnostics, return status, policy, and state changes.
  - Locate the wrapper's call sites and determine whether they already establish its preconditions and whether they consume its result.
  - Suggest a direct call only if it preserves every needed check and result-handling behavior without duplicating logic.
- Counterexamples:
  - Retain the wrapper when callers rely on its rejection of nonmatching CFG shapes or consume its indication that a repair occurred.
  - Retain the wrapper when multiple callers reuse its validation or when it expresses transformation-specific policy beyond the delegated mutation.
- Taste dimensions: `abstraction_economy`
- Source intents: `hgcc:65009:8f772764_40c92672`
- Related cards: `HG-EXP-E9E3F7836A466432`

## `HG-EXP-90A73A33342FF1BA` - Question bespoke load-base classification

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Review question and refactoring request; do not require replacement until semantic equivalence is demonstrated.`.
- Judgment: A bespoke tree walk whose sole job is classifying load bases is a reuse smell: search established tree or GIMPLE queries, but replace it only after comparing their returned-node and equality semantics.
- Reviewer intent: Expose avoidable classification logic while ensuring that a proposed standard helper actually preserves the analysis contract.
- Desired quality: Concise, maintainable analysis code built on established abstractions without semantic regression.
- Rationale: Duplicated classification code is harder to audit as tree forms evolve. However, a standard extractor can return distinct reference nodes for sibling fields and thereby change set membership, so familiarity alone does not make it substitutable. Current-source evidence shows alias logic recognizing MEM_REF roots over SSA names, but it does not expose the reviewed grouping helper or prove get_base_address equality behavior.
- Scope: IPA and GIMPLE analysis helpers that classify loads by an underlying object before set-membership or repeated-load checks.
- Applies by paths: `gcc/ipa-fnsummary.cc`, `gcc/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`, `SSA`
- Applies by keywords: `MEM_REF`, `get_base_address`
- Applies by change_kinds: `implementation`
- Checks:
  - Search the current tree by both symbol and operation for helpers that classify or extract load bases.
  - Construct a table of relevant input shapes, including declarations, sibling component references, and MEM_REF nodes over SSA names, and compare the bespoke and proposed helper results.
  - Inspect the set or hash equality used by the caller and retain the bespoke path unless the replacement preserves every intended positive and negative grouping case.
- Counterexamples:
  - Keep specialized logic when an existing helper deliberately preserves field identity but the analysis needs shared-object identity, or vice versa.
  - Do not retain an ad hoc traversal merely because its spelling differs when an established helper has demonstrably identical outputs and equality behavior for the supported forms.
- Taste dimensions: `reuse_existing_abstractions`, `semantic_precision`
- Source intents: `hgcc:60706:da8e1513_e65e7cef`
- Related cards: `HG-EXP-94D559CF395C2D51`, `HG-EXP-FE270D9B148A7C16`
