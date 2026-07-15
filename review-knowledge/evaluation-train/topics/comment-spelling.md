# comment_spelling

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-788ACC3930ED45E0` - Correct obvious typos in loop-state comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking prose nit only.`.
- Judgment: Correct an obvious spelling error in a newly added loop-state summary comment, keeping the edit confined to prose.
- Reviewer intent: Correct an obvious spelling mistake in a newly added summary comment while leaving the represented code unchanged.
- Desired quality: Readable source comments without obvious ordinary-word spelling errors.
- Rationale: The diff contains an ordinary word misspelled in a summary comment, and the reviewer explicitly treated its correction as a nit. This supports a readability cleanup only; it does not establish a searchability, semantic, or runtime defect.
- Scope: New or modified summary comments beside loop-optimization state declarations in plugin C++ sources when the diff contains an obvious ordinary-word typo.
- Applies by paths: `plugin/**/tree-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `Infomation`
- Applies by change_kinds: `implementation`
- Checks:
  - Read the touched comment in sentence context and confirm that the proposed replacement is the standard spelling of the intended ordinary word.
  - Verify that the correction changes only comment prose and does not rename a type, field, identifier, or executable use.
- Counterexamples:
  - A misspelled identifier is outside this prose-only lesson because changing it can affect interfaces and callers.
  - Do not replace a domain-specific, quoted, or intentionally preserved spelling merely because a general-purpose spelling suggestion differs.
  - A correctly spelled but inaccurate comment requires a separate documentation review.
- Taste dimensions: `prose_quality`
- Source intents: `hgcc:59381:1e6b0c7f_92184942`
