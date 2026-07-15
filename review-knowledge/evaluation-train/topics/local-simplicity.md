# local_simplicity

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-7349365C3395FF7F` - Remove Dead Sentinel Initialization Before Immediate Assignment

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `advisory simplification`.
- Judgment: A local pointer initialized to a sentinel and then unconditionally assigned its first meaningful value in the next statement should normally be declared directly from that value.
- Reviewer intent: Keep a local variable's initialization tied to its first meaningful value when no temporary sentinel state is observable.
- Desired quality: Concise, intention-revealing initialization with no dead write or misleading intermediate state.
- Rationale: The dead sentinel write adds visual state and can imply that nullness has cleanup or control-flow significance when it does not. The frozen evidence reports no exact API hit and cannot establish that the pattern remains in current source; the authoritative material supplies only broad coding-review context, so this remains a narrow style judgment.
- Scope: Local pointer declarations in GCC C++ implementation code with an unconditional next-statement assignment.
- Applies by paths: `gcc/tree-vectorizer.cc`, `gcc/tree-vect*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `NULL`, `nullptr`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the control flow and def-use chain between declaration and assignment; confirm that there is no read, address escape, cleanup action, assertion, or branch observing the sentinel.
  - Verify that the meaningful assignment executes on every path that reaches any later use of the variable.
  - Combine the declaration and meaningful initializer, then compile the affected translation unit and confirm that warnings and behavior are unchanged.
- Counterexamples:
  - The meaningful assignment is conditional and later code intentionally distinguishes the sentinel state.
  - The sentinel participates in cleanup, error handling, a jump target, or another observable action before the later assignment.
- Taste dimensions: `minimal_state`, `intention_revealing_initialization`, `local_clarity`
- Source intents: `hgcc:62809:5c65cead_bbe02dfb`
