# heuristic_scope

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-3D24E8501E7A87D3` - Clarify the consumer boundary of an inlining move-cost variant

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Clarifying review question with a conditional design recommendation, not an unconditional request to change other call sites.`.
- Judgment: When adding an inlining-specific move-cost variant beside a helper known to have other IPA consumers, ask whether the new behavior is inlining-only or intended for those consumers as well; use the answer to choose pass-local or shared target placement.
- Reviewer intent: Clarify whether a proposed move-cost variant is intended only for inlining or for the other IPA consumers of the existing helper, so its placement matches that boundary.
- Desired quality: A cost-policy placement whose affected consumers match the author's stated intent.
- Rationale: A formula placed in a shared cost helper can reach other IPA consumers, while a pass-local variant confines it to the inlining path. The source supports clarifying that boundary, but not requiring exhaustive caller accounting, impact tables, tests, or other validation artifacts.
- Scope: Patches that introduce a distinct move-cost formula for IPA inlining beside an existing move-cost helper with other IPA consumers.
- Applies by paths: `gcc/*inline*.cc`, `gcc/tree-inline.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `estimate_move_cost`, `MOVE_MAX`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the diff to determine whether it changes the existing move-cost helper or adds an inlining-specific variant.
  - Ask whether the other known users of the existing helper are intended to retain their current behavior.
  - For an inlining-only answer, confirm that this policy does not change the shared helper; for a shared answer, review whether target-level MOVE_MAX placement matches the stated scope.
- Counterexamples:
  - A mechanical rename or relocation that leaves the cost policy and consumer behavior unchanged does not present this boundary question.
  - If the behavior is explicitly inlining-only and confined to the inlining path, requiring every user of the existing helper to adopt it would be wrong.
  - If the behavior is explicitly intended for all relevant consumers on the target, insisting on a pass-local duplicate would also be wrong.
- Taste dimensions: `focused_patches`, `policy_locality`
- Source intents: `hgcc:59319:2ce6d7f3_708ae4a9`
- Related cards: `HG-EXP-545DE9CB7D145DBB`, `HG-EXP-5817300C95C6622C`
