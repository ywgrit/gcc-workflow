# maintainability_api_reuse

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-80C6AB13D3116849` - Check the shared SSA reset helper before adding a local range reset

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory API-reuse question; request substitution only when inspection shows that the current helper matches the intended operation.`.
- Judgment: When a GIMPLE change adds a local helper or block walk solely to clear range metadata from assignment-result SSA names, check whether the current \`reset_flow_sensitive_info\` contract matches that operation and prefer it if it does.
- Reviewer intent: Avoid duplicating SSA range-reset logic when the existing reset helper has matching semantics.
- Desired quality: Use established SSA metadata facilities where they fit, without assuming an unverified helper contract.
- Rationale: The reviewed patch shape contained a local walk that directly cleared \`SSA_NAME_RANGE_INFO\`, and the reviewer suggested the existing helper. Supplied current-source excerpts confirm that the helper is used on SSA definitions in other transformations, but they do not define its complete effects or show that the reviewed revision adopted it. The transferable lesson is therefore an API-reuse question, not a universal invalidation rule.
- Scope: GIMPLE and SSA implementation changes that introduce a local walk or helper solely to clear range metadata from assignment-result SSA names.
- Applies by paths: `gcc/tree-*.cc`, `gcc/gimple*.cc`, `plugin/**/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `SSA_NAME_RANGE_INFO`, `reset_flow_sensitive_info`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate new direct writes to SSA metadata or local helpers whose only job is to clear it.
  - Inspect the current declaration and representative callers of \`reset_flow_sensitive_info\`; compare its accepted operands, preconditions, and effects with the proposed local operation.
  - If the contracts match, request reuse of the existing helper; if they differ, require the narrower purpose of the local operation to be explicit and review each difference.
  - Confirm that the actual diff contains the chosen implementation rather than inferring it from a resolved thread or author reply.
- Counterexamples:
  - The current shared helper clears additional facts that the transformation deliberately needs to preserve.
  - The local operation handles operands or preconditions outside the current helper's documented contract.
  - The diff introduces no direct or locally duplicated SSA metadata reset.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc:59834:a1e23620_bd253b16`
- Related cards: `HG-EXP-36FC18895B1A2E10`, `HG-EXP-A9F73AF6D0F03D0A`
