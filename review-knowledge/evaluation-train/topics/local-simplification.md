# local_simplification

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-C0DB21EA9A6D33DE` - Question an aggregate local used only to dump and append

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory maintainability simplification; request it only after the one-use shape and ordering equivalence are established.`.
- Judgment: When an aggregate local is assigned once and then used only for an optional dump and one unconditional append, consider passing its initializer directly to the append operation and reading the appended element for the dump, provided the required reordering is equivalent.
- Reviewer intent: Remove a local aggregate and repeated type spelling that serve only as a bridge between initialization, an optional dump, and unconditional append.
- Desired quality: Straight-line aggregate insertion code without a named local that has no independent role.
- Rationale: The supplied code declares and assigns a local aggregate, optionally dumps it, and then appends it without another use; the reviewer explicitly proposed direct braced insertion followed by dumping the last element. That supports a mechanical simplification preference only. The evidence does not establish diagnostic divergence, an avoidable value copy, sole ownership, or the final implementation. The current-source records concern a pointer-valued reduction container and therefore provide a near-miss rather than proof of the reviewed value semantics.
- Scope: The specific C++ reduction-analysis shape in which an aggregate local is assigned once, optionally dumped, and unconditionally passed to an append operation, and direct braced insertion plus last-element access is equivalent.
- Applies by paths: `hcc1/tree-*unroll*.cc`, `hcc1/tree-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `safe_push`, `last`, `dump_reduction`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the local from declaration through its last use and confirm that it is only assigned once, optionally dumped, and unconditionally appended.
  - Verify from the aggregate and append types that the same initializer can be supplied directly without relying on the local's address, lifetime, mutation, or type annotation.
  - If the dump moves after the append, inspect the append and last-element operations and confirm that the new ordering and selected element preserve the existing behavior.
  - Check analogous blocks in the changed region separately; do not assume every similarly named local has the same use pattern.
- Counterexamples:
  - Keep the local when it is validated, normalized, modified, reused, conditionally appended, or referenced by address.
  - Do not move a dump after insertion when the diagnostic must precede container mutation or when insertion changes observable failure behavior.
  - A pointer handle appended unchanged to a pointer-valued container does not demonstrate redundant aggregate construction or a removable value copy.
- Taste dimensions: `local_simplicity`, `minimal_state`
- Source intents: `hgcc-plugin:63219:7aa3f8ec_14c9a27b`
- Related cards: `HG-EXP-2A39B5E79583AF10`, `HG-EXP-7D0E1327704EA291`
