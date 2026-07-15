# expression_clarity

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-F26790A36A7FBFC0` - Write exact boolean metadata mappings directly

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Concrete should-level simplification after API and truth-table equivalence are verified; it is not mandatory when prior-state or side-effect semantics differ.`.
- Judgment: When a boolean metadata bit must exactly mirror a source predicate, write that predicate once through the setter instead of clearing and then conditionally setting the bit, provided the branches have no other behavior and prior state need not be preserved.
- Reviewer intent: Express an exact correspondence between a source flag and a destination metadata bit with one explicit boolean write.
- Desired quality: Concise control-flow metadata updates with an obvious source-to-destination mapping and a single write.
- Rationale: A direct boolean write exposes both true and false results in one expression and removes a branch and overwrite. The historical suggestion contains a likely setter-name typo, while current-source hits corroborate the source flag's boolean use but not the specific destination setter or flag; reviewers must therefore verify the actual API before applying the simplification.
- Scope: GIMPLE metadata writes where one destination bit is the exact boolean projection of a CFG edge flag.
- Applies by paths: `gcc/tree-ssa-*hoist*.cc`, `gcc/tree-ssa-loop-precomp-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`
- Applies by keywords: `EDGE_TRUE_VALUE`, `GF_PLF_1`, `gimple_set_plf`
- Applies by change_kinds: `implementation`
- Checks:
  - Build a two-row truth table for the original clear-and-conditionally-set sequence and the proposed direct expression; require identical destination state for both source predicate values.
  - Inspect the setter declaration and callers to confirm that passing false clears the destination bit and passing true sets it rather than preserving prior state.
  - Check both original branches for side effects, ordering constraints, or writes to other metadata before replacing them.
  - Resolve the setter spelling against the current declaration instead of copying an unverified suggested fragment.
- Counterexamples:
  - A false branch that intentionally preserves the previous destination bit cannot be replaced by an unconditional overwrite.
  - Branches with additional side effects or a mapping involving multiple source bits are not equivalent to a single boolean projection.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59832:5cb9149e_5eb4ff7f`
- Related cards: `HG-EXP-115A73D23A46C90A`, `HG-EXP-9F2ED07F1ACFA972`
