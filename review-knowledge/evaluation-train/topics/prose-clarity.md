# prose_clarity

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-5CF42DB5B47828CA` - Validate article edits in source comments

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Non-blocking prose-quality nit; request the substitution only after validating it in the complete sentence.`.
- Judgment: When proposing a one-word indefinite-article substitution in a changed source comment, compare the original and replacement in the complete sentence and request the edit only when the replacement improves the prose without changing its technical meaning.
- Reviewer intent: Improve the grammar of a changed source comment through a narrowly scoped article edit.
- Desired quality: Changed comments remain clear and technically faithful, and grammar nits do not introduce unverified wording corrections.
- Rationale: The source contains a one-token substitution marked as a nit, but the supplied snapshot does not show that substitution and the verification records establish no rule for choosing between the two articles. The transferable lesson is therefore to validate this kind of micro-edit in context, not to infer either that the requested wording is generally correct or that acknowledgment proves it was applied.
- Scope: One-token indefinite-article edits in changed English explanatory comments in C++ implementation files.
- Applies by paths: `gcc/bb-reorder.cc`, `gcc/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `a`, `an`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Read the complete changed comment and the nearby code it describes before evaluating the proposed article substitution.
  - Compare the original and proposed one-word forms in the complete sentence; confirm that the replacement improves the phrasing rather than relying on a mechanical rule unsupported by the review evidence.
  - Verify that the substitution preserves the comment's technical meaning and terminology.
  - Inspect the resulting patch content to confirm whether the wording changed; do not treat an acknowledgment or resolved thread as proof.
- Counterexamples:
  - A comment change with no indefinite-article edit is outside this narrow patch shape.
  - A rewrite concerning factual accuracy or technical terminology needs substantive review beyond this one-word prose check.
  - A proposed article substitution that has not been validated in the complete sentence should remain a question rather than become a reusable correction rule.
- Taste dimensions: `prose_clarity`, `review_precision`
- Source intents: `hgcc:63642:0699ba34_d81e5ad8`
