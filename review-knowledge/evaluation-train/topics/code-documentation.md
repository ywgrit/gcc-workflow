# code_documentation

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-DF59DF76B8164B64` - Match the local function-comment pattern for a new helper

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Direct minor documentation request, limited to a demonstrated local pattern; the evidence does not support a blocking or repository-wide rule.`.
- Judgment: When a new named helper is inserted between comparable functions that have brief leading summaries, give the new helper a corresponding concise comment.
- Reviewer intent: Keep a newly introduced named helper consistent with adjacent documented functions by adding a concise leading comment.
- Desired quality: A new helper documented at the same function-level granularity as comparable neighboring functions.
- Rationale: The frozen diff places an uncommented new helper between functions with brief leading comments, and the review directly requests a function comment. This supports a narrow local-consistency lesson, but not a detailed Boolean contract or a repository-wide documentation rule.
- Scope: New named helpers in C++ IPA plugin sources where immediately adjacent comparable functions use brief leading summaries.
- Applies by paths: `plugin/hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `ref_type_unsupported`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect newly added named helpers and their immediately adjacent comparable functions for a local leading-comment pattern.
  - When the surrounding functions establish that pattern and the new helper alone lacks a summary, request a concise comment directly before it.
  - Check that the comment accurately summarizes the helper at the same level of detail as its neighbors; do not require an exhaustive result or node-kind table without independent evidence.
- Counterexamples:
  - The new helper already has a leading summary consistent with comparable neighboring functions.
  - Comparable surrounding functions do not consistently use leading comments, so this singleton does not establish a blanket requirement for that context.
- Taste dimensions: `documentation_clarity`, `local_consistency`
- Source intents: `hgcc:60174:8cf97f61_fb09cb31`
- Related cards: `HG-EXP-08929729C8F93E2B`, `HG-EXP-C02587DAD5C5F3E3`, `HG-EXP-E4C2929678EF6F21`
