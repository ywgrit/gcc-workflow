# performance_complexity

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-A8E95557B49E3B8A` - Memoize recursive SSA graph walks

- Lifecycle: `active`; kind: `case_lesson`; generality: `subsystem`; enforcement: `A required complexity correction when shared or cyclic reachability is possible; the particular container is not prescribed if another mechanism proves equivalent bounds.`.
- Judgment: A recursive SSA-definition analysis that can revisit shared operands or PHI cycles should track visited states or memoize results; a recursion-depth limit alone does not prevent repeated expansion of an acyclic DAG.
- Reviewer intent: Bound traversal work by the number of distinct reachable analysis states while ensuring that shared definitions and cycles converge.
- Desired quality: Predictable compiler run time and termination for recursive loop and SSA analyses.
- Rationale: If each definition uses the preceding SSA value more than once, naive recursion can revisit the same subgraph along every operand path and perform exponential work even without a cycle. The frozen upstream search found no exact implementation or API match, so this is an algorithmic review boundary rather than a claim that current upstream GCC contains the historical defect.
- Scope: Recursive loop and SSA definition walks over graphs that may contain shared subexpressions or cycles; flat scans and already-memoized traversals are excluded.
- Applies by paths: `gcc/tree-loop-group-tile.cc`, `gcc/tree-*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `PHI`, `SSA`
- Applies by keywords: `PHI`, `SSA_NAME`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify recursive calls that follow SSA definitions or PHI operands and record whether the same node-and-analysis-state pair can be reached through multiple paths.
  - Exercise or instrument a shared acyclic chain in which each definition references its predecessor twice; compare visit counts as depth increases and require growth bounded by distinct states rather than paths.
  - Exercise a PHI cycle and verify termination, then confirm that visited-state insertion occurs before recursive expansion and that the key includes every context element affecting the result.
- Counterexamples:
  - The input is provably a tree with no shared nodes or cycles and has a separately enforced small bound.
  - An existing worklist or memoization table already processes each relevant state once, making an additional visited set redundant.
- Taste dimensions: `predictable_compile_time`
- Source intents: `hgcc:63074:fc6dbe1f_54813668`
- Related cards: `HG-EXP-114B913DBAFDF268`, `HG-EXP-368EC5E378F69255`, `HG-EXP-4F26EE860024A25B`
