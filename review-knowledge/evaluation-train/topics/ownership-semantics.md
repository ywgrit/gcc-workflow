# ownership_semantics

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-13E70533B57B019C` - Place tree unsharing at the operation that needs a private node

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Review recommendation framed as a justification question, not a universal prohibition on tree unsharing.`.
- Judgment: In a helper that only walks operands, rebinds local tree handles, and builds separate results, do not assume that unsharing is needed at entry; justify it at the first operation that mutates a reachable input node or explicitly requires unshared input.
- Reviewer intent: Make the need for an independently mutable tree explicit at the operation or API boundary that requires it.
- Desired quality: Tree-sharing decisions tied to an identifiable mutation, ownership transfer, or no-sharing contract.
- Rationale: Rebinding a local tree handle or peeling conversions does not by itself modify the node referenced by the caller. Deferring the copy until a justified boundary makes the ownership requirement visible without claiming that every use of the copying operation is unnecessary.
- Scope: Read-only pointer-expression decomposition in loop-transformation helpers; it excludes paths with in-place node mutation, independently mutable output ownership, or an explicit no-sharing contract.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `unshare_expr`, `TREE_OPERAND`
- Applies by change_kinds: `implementation`
- Checks:
  - For each added unsharing call, follow the copied value to the first mutation, ownership transfer, or callee that may require an unshared tree.
  - Distinguish changes to a local tree handle from writes to fields or operands of a node reachable through the input.
  - Inspect any callee invoked before the first visible mutation for an explicit no-sharing or mutable-input contract.
  - If the helper returns a tree intended for independent mutation, verify that its output contract actually requires isolation before return.
- Counterexamples:
  - A compilation phase or called API explicitly forbids shared trees before the operation begins.
  - The helper mutates a field or operand reachable from the caller's input and therefore needs isolation before that mutation.
  - The helper transfers an output that its caller is contractually allowed to mutate independently.
- Taste dimensions: `ownership_clarity`, `explicit_boundaries`
- Source intents: `hgcc:63074:ed8d6d92_ccd1bc77`
- Related cards: `HG-EXP-336B3A14609490B1`, `HG-EXP-A9744B8B0FDC921C`, `HG-EXP-DE1F11E6EC2771EF`
