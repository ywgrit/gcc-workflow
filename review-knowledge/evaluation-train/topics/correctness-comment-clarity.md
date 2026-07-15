# correctness_comment_clarity

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-4A4502CD0C945E9F` - State correctness-sensitive comment invariants unambiguously

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Non-blocking prose nit unless comparison with the predicate reveals a separate semantic mismatch.`.
- Judgment: When a loop-transformation comment justifies accepting a remapped data reference, state the conditional invariant as a complete sentence with an unambiguous subject and antecedent.
- Reviewer intent: Make the precondition behind accepting a remapped loop data reference understandable without implying an executable defect.
- Desired quality: Complete, grammatical comments that identify the subject and condition of a transformation invariant precisely.
- Rationale: Broken clauses and duplicated words can obscure whether consecutiveness follows from remapping, the statement, or the reference itself. The current-source evidence is only a no-exact-API result, so it cannot confirm the comment or the underlying predicate in current GCC.
- Scope: Explanatory comments for loop-strip-mining data-reference filtering where remapping and consecutiveness form a correctness-sensitive acceptance condition.
- Applies by paths: `plugin/**/tree-loop-strip-mining.cc`, `plugin/hcc1/tree-loop-strip-mining.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `DR_STEP`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the grammatical subject, antecedent, condition, and required property in the changed comment.
  - Compare the prose with the adjacent filtering predicate and data-reference operations to verify that it describes the implemented precondition without strengthening it.
  - Rewrite the comment as a complete sentence and reread it without surrounding review context to check that the accepted case remains clear.
  - Confirm that the patch changes only prose unless a separate executable mismatch is demonstrated.
- Counterexamples:
  - Do not rewrite quoted external text, identifiers, or generated comments under this lesson.
  - If the adjacent predicate fails to enforce the claimed invariant, grammar cleanup alone is insufficient and the executable correctness issue requires separate review.
- Taste dimensions: `explicit_invariants`, `comment_clarity`
- Source intents: `hgcc:59381:08697e38_49fe2233`
- Related cards: `HG-EXP-19D427126D3F3A1C`
