# comment_formatting

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-FA7ED2080CBB9651` - Verify local style before adjusting ambiguous comment layout

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Ask for local evidence first; any resulting request is advisory because no exact formatting rule is established.`.
- Judgment: When an edited multiline comment's final content line or closing delimiter appears inconsistent, compare nearby comments of the same form before requesting a formatting-only adjustment.
- Reviewer intent: Surface local comment-format drift without guessing an unsupported global wrapping or delimiter rule.
- Desired quality: Readable, locally consistent comments with minimal formatting churn.
- Rationale: Consistent wrapping and delimiter placement improve scanning and avoid later diff churn, but the historical request does not identify whether wrapping, spacing, or delimiter placement was wrong. The frozen-source record has no exact API hit, and the available authoritative evidence supports general GCC formatting rather than a specific closing-line rule.
- Scope: New or edited multiline function comments in tree-SSA loop C++ sources where the exact local closing-line convention is uncertain.
- Applies by paths: `gcc/tree-ssa-loop-prefetch.cc`, `gcc/tree-ssa-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `*/`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Compare the edited comment with several nearby multiline function comments of the same form and record the locally repeated wrapping and delimiter pattern.
  - Check the final content line's length, indentation, trailing spacing, and delimiter placement against that local pattern.
  - Review the resulting diff to ensure it changes layout only and preserves the comment's meaning.
- Counterexamples:
  - Do not request a change when nearby comments consistently use the same final-line layout as the edited comment.
  - A comment with inaccurate or ambiguous content needs a semantic documentation review, not merely a formatting adjustment.
- Taste dimensions: `local_consistency`, `minimal_diff_noise`
- Source intents: `hgcc:60706:de73917c_4db333f8`
- Related cards: `HG-EXP-5C7ED52A1F0456A9`, `HG-EXP-D5AE70EC5783E4B5`, `HG-EXP-E21149B0D72AA601`
