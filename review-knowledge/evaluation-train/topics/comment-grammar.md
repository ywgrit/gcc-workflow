# comment_grammar

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-2C13916EEF491155` - Correct article choice in new loop-helper comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking one-word copyediting suggestion.`.
- Judgment: When a newly added loop-helper comment contains an incorrect indefinite article, suggest only the necessary article replacement as a non-blocking prose nit.
- Reviewer intent: Remove a distracting indefinite-article error from a newly added explanatory comment.
- Desired quality: A loop-helper summary that reads cleanly after a minimal copyedit.
- Rationale: The source supports only a one-word article correction in ordinary comment prose. The no-exact-hit record is a limitation, not evidence of a project-wide prose rule, so this lesson does not extend to number agreement, semantic accuracy, or formatting.
- Scope: New explanatory comments immediately preceding loop-optimization helper functions in C++ plugin code, only when the defect is an incorrect indefinite article.
- Applies by paths: `plugin/hcc1/tree-loop-*.cc`, `plugin/hcc1/tree-loop-strip-mining.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `optimizable`
- Applies by change_kinds: `implementation`
- Checks:
  - Read the flagged article together with the immediately following word in the changed explanatory comment and confirm that article choice is the actual defect.
  - Verify that the token is ordinary comment prose and that the proposed edit changes only the article.
- Counterexamples:
  - The article is already correct but another part of the sentence is awkward; this lesson does not support a broader rewrite.
  - The token occurs in an identifier, string literal, generated text, or quotation rather than explanatory comment prose.
- Taste dimensions: `comment_readability`, `minimal_copyediting`
- Source intents: `hgcc:59381:130af8ac_392f20d3`
