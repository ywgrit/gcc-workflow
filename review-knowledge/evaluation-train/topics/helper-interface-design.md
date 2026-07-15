# helper_interface_design

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-CF98DD6B5F3859B0` - Clarify extra semantics before simplifying a comparison helper

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory: request a concise comment for non-obvious retained behavior, and pose fallback removal or inlining only as a conditional question after equivalence is established.`.
- Judgment: For a new local tree-comparison helper that adds normalization or a special-case fallback around an existing predicate, make the added behavior clear. Verify the predicate's exact coverage before removing the fallback, and consider inlining only if the remaining helper adds neither behavior nor useful meaning; otherwise retain it with a concise purpose comment.
- Reviewer intent: Keep local tree comparisons understandable and single-sourced without discarding unverified normalization behavior or a useful named boundary.
- Desired quality: Explicit, nonduplicated local comparison semantics, with any retained helper's purpose easy to understand.
- Rationale: Normalization inside a wrapper can affect what is compared and therefore merit explanation. A type-specific fallback may instead duplicate an existing predicate, but the supplied evidence does not establish that predicate's full contract. The review threads support advisory questions and reported edits only: the supplied revisions still show the reviewed forms, so removal or inlining is not treated as verified. Current-source evidence shows a direct use of the predicate elsewhere but does not prove coverage of these operand forms. The cited checklist supports examining existing APIs and whether wrappers have a demonstrated purpose, not a blanket helper-comment rule.
- Scope: New or changed file-local tree-comparison helpers in loop and IPA transformation sources that wrap an existing equality predicate with operand normalization or a type-specific fallback.
- Applies by paths: `gcc/tree-loop-group-tile.cc`, `gcc/tree-loop-*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`, `plugin/**/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `LOOP`, `SSA`
- Applies by keywords: `DR_BASE_OBJECT`, `INTEGER_CST`, `operand_equal_p`, `tree_int_cst_equal`
- Applies by change_kinds: `implementation`, `interface`, `documentation`
- Checks:
  - Read the changed helper and its changed call sites; identify each normalization step, special-case fallback, and semantic name layered around the existing predicate.
  - Inspect the predicate's definition or documented contract at the review base for the exact operand forms and flags involved; do not infer equivalence from its name or from an unrelated direct call.
  - If the predicate is shown to cover the fallback, compare the helper call with a direct predicate call at the changed site and suggest inlining only when no behavior or useful meaning would be lost.
  - If the helper remains and its comparison or normalization purpose is not evident from its signature, check that a concise leading comment explains that purpose without narrating control flow.
- Counterexamples:
  - The predicate's available contract does not establish that a type-specific fallback is equivalent, so removing the fallback would be unsupported.
  - The helper normalizes base objects before comparing them; replacing it with a direct predicate call would change or obscure the reviewed behavior.
  - A short helper supplies a useful domain name, while a self-evident helper needs no comment that merely repeats its body.
- Taste dimensions: `explicit_invariants`, `local_understandability`, `minimal_abstraction`, `reuse_existing_abstractions`
- Source intents: `hgcc:59470:1756b659_8412ec9f`, `hgcc:59470:353e7a26_dac42821`, `hgcc:60135:05c58167_51abdff2`
- Related cards: `HG-EXP-03933C91D09B3F86`, `HG-EXP-06B31A2AD33600A9`, `HG-EXP-0770F61793DFFE8E`, `HG-EXP-0937D826473A6383`, `HG-EXP-48C38652440C89F4`, `HG-EXP-4B42A74442860DED`, `HG-EXP-5F176C6987527E1D`, `HG-EXP-630461CAF1F90965`, `HG-EXP-9DBF5B0072E40FA7`, `HG-EXP-D690E4C1845960A7`
