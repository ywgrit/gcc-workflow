# ir_invariant_cleanup

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-53AA26744FEFA526` - Question minimum-shape guards on known MEM_REF values

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Explicit maintainability cleanup in the reviewed thread; advisory elsewhere and conditional on confirming the local MEM_REF assumption.`.
- Judgment: When a code path has established that a tree is MEM_REF, a guard rejecting fewer than two operands is a candidate for removal; this does not establish exact arity or remove the need to validate the node kind where that is not already known.
- Reviewer intent: Keep a MEM_REF-specific operand check focused on properties that may vary, without assuming that every incoming tree has already been validated.
- Desired quality: Local IR guards correspond to states that remain possible under the code path's established node-kind assumptions.
- Rationale: The reviewed guard preceded accesses to operands zero and one, and the reviewer objected to that minimum-shape check conditionally on the value being MEM_REF. Frozen upstream snippets also show individual operand accesses after a MEM_REF check, but they do not prove a representation-wide exact operand count or the entry contract of every helper.
- Scope: GCC and plugin C++ helpers that access operands zero and one of a value intended to be MEM_REF and add a minimum-operand-count guard. This lesson does not cover generic tree entry points or establish an exact operand count.
- Applies by paths: `hcc1/*.cc`, `hcc1/ipa-branch-reorder.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`
- Applies by keywords: `MEM_REF`, `TREE_OPERAND_LENGTH`, `TREE_OPERAND`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the minimum-operand-count branch and the operand indexes subsequently accessed.
  - Trace the helper's callers and surrounding control flow to determine whether the value is known to be MEM_REF at that access; retain a node-kind guard if it is not.
  - Remove the count branch only when the local representation assumption makes its rejecting case impossible, while preserving checks on operand kinds and values that can vary.
- Counterexamples:
  - The helper accepts a generic tree and no preceding condition establishes MEM_REF before operand access.
  - The supported representation or compatibility layer does not establish that operands zero and one are present.
  - The branch checks an operand's kind, value, or another property that can vary rather than merely rejecting a short operand shape.
- Taste dimensions: `explicit_invariants`, `guard_relevance`
- Source intents: `hgcc-plugin:63087:a0958cbd_5d9d09e7`
- Related cards: `HG-EXP-1E799B339CAA5E47`, `HG-EXP-8DFA025A8AE7939C`, `HG-EXP-FE270D9B148A7C16`
