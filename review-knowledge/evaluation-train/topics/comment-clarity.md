# comment_clarity

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-05831747330B05AD` - Correct objective grammar errors in edited comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory_nit`.
- Judgment: Correct a clear agreement or verb-form error in a newly edited implementation comment, keeping the correction local to the erroneous wording and preserving the comment's technical meaning.
- Reviewer intent: Request a minor correction to clear agreement or verb-form errors in an edited implementation comment without changing its technical meaning.
- Desired quality: Edited implementation comments with objectively correct grammar and unchanged technical predicates.
- Rationale: The source establishes only a local, explicitly minor grammar correction. It does not establish a project-wide comment grammar rule, a broader prose rewrite, or a requirement that the rest of the patch contain comment changes only.
- Scope: Clear agreement or verb-form errors in newly added or edited English comments within plugin C++ implementation hunks.
- Applies by paths: `plugin/hcc1/**/*.cc`, `plugin/hcc1/ipa-array-data-relayout.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `comment`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify a concrete subject-verb agreement or verb-form error in the added or edited comment before requesting a correction.
  - Compare the proposed wording with the surrounding condition and operation to ensure the technical assertion remains unchanged.
  - Verify that the requested correction is confined to the erroneous wording; do not require unrelated hunks in the patch to be comment-only.
- Counterexamples:
  - A grammatically valid comment that merely uses a different stylistic voice does not meet this lesson's objective-error boundary.
  - A rewrite that changes which state, condition, or operation the comment describes is a semantic change rather than this grammar nit.
  - Unrelated implementation or comment changes elsewhere in the patch do not invalidate an otherwise supported local correction.
- Taste dimensions: `comment_clarity`, `semantic_fidelity`
- Source intents: `hgcc:61656:a31aad50_a33c5bf2`
- Related cards: `HG-EXP-4638750BFDFA25F6`, `HG-EXP-EBEB915D790C7E41`
