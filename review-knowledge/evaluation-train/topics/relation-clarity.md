# relation_clarity

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-DF22E0305A57AB91` - Compare loop pointers for a same-object test

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Direct implementation correction for the targeted equality clause; not evidence of a GCC-wide correctness invariant.`.
- Judgment: When a condition asks whether two available loop pointers denote the same object, compare the pointers directly; keep any ancestor-or-descendant relation in its separate structural predicate.
- Reviewer intent: Replace the numeric-member comparison in the targeted equality clause with direct pointer equality while retaining the separate nesting test.
- Desired quality: A condition whose equality and nesting clauses express their distinct relations directly.
- Rationale: In the reviewed condition, both operands are available as loop pointers and a separate clause handles nesting. Direct pointer comparison expresses the requested same-object relation without relying on equality of numeric members. This case does not establish that numeric loop identifiers are invalid elsewhere or that the correction prevents a demonstrated failure.
- Scope: Tree-SSA loop-transformation conditions that combine an exact same-loop clause with a separate nesting clause.
- Applies by paths: `gcc/tree-ssa-tensor-hoist.cc`, `gcc/tree-ssa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`
- Applies by keywords: `flow_loop_nested_p`, `loop_father`, `num`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify whether the equality clause is intended to recognize the exact same loop object or a structural nesting relation.
  - Confirm that both equality operands are available as loop pointers at the comparison site.
  - For the same-object clause, compare the pointers directly while preserving any separate nesting predicate and its Boolean relationship.
  - Do not infer from this patch shape that every comparison involving a loop's numeric member should be replaced.
- Counterexamples:
  - One operand is only a stored numeric value, so the diff does not present two loop pointers that can be compared directly.
  - The intended relation is nesting between distinct loops; pointer equality cannot replace the structural predicate.
- Taste dimensions: `direct_expression`, `relation_clarity`
- Source intents: `hgcc:59832:0ff7a4a7_54047d72`
- Related cards: `HG-EXP-2425E4FCDBCF87FA`, `HG-EXP-8B2C04E2E10DE00C`, `HG-EXP-B187CE1550E611DD`
