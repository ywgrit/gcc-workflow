# documentation_correctness

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-D81316E12FF97269` - Keep Transformation Pseudocode Topologically Consistent

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Direct documentation correction; blocking when the example materially misstates the implemented data flow.`.
- Judgment: In staged SSA pseudocode, each ordinary assignment should consume inputs or values defined at an earlier stage; update every related before-and-after expression and variable description when correcting the recurrence.
- Reviewer intent: Ensure explanatory SSA examples reproduce the implemented data-flow recurrence without impossible same-definition references.
- Desired quality: Self-consistent, mechanically checkable documentation for SSA transformations.
- Rationale: A same-stage self-reference in an ordinary SSA assignment depicts an impossible or unintended def-use edge and can mislead reviewers about the transformation. The cited current source illustrates a nested COND_EXPR construction that carries the preceding result into the next stage, but it is in another frontend and does not verify the historical comment or executable transformation.
- Scope: Inline comments or documentation that present a staged chain of conditional SSA values for a tree transformation.
- Applies by paths: `gcc/tree-if-conv.cc`, `gcc/tree-*conv*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `COND_EXPR`
- Applies by change_kinds: `documentation`
- Checks:
  - Read the pseudocode assignments in definition order and verify that every right-hand-side name is an input, a prior definition, or an explicitly marked previous-iteration value.
  - Draw or trace the documented def-use chain and compare each conditional arm with the corresponding executable builder or rewrite operand.
  - Search the surrounding before-section, after-section, and variable descriptions for every corrected temporary and update all representations consistently.
  - If executable logic changed with the documentation, inspect an SSA dump or targeted test to verify that the resulting value flow matches the corrected example.
- Counterexamples:
  - A PHI or explicitly subscripted previous-iteration recurrence may legitimately refer to the logical variable being defined; do not treat that notation as an ordinary same-version SSA self-reference.
  - A documentation-only edit is insufficient when the executable transformation contains the same incorrect def-use edge.
- Taste dimensions: `local_consistency`, `explicit_invariants`
- Source intents: `hgcc:62770:afc87687_98dc9878`
- Related cards: `HG-EXP-4F26EE860024A25B`, `HG-EXP-849580B4ED1EB5EE`, `HG-EXP-B297FD2D4927A653`
