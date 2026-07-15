# commit_message_precision

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-CC60C941782A6755` - Preserve the requested unroll qualifier in the subject

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Direct wording request for this subject-and-message shape, not evidence of a repository-wide terminology rule.`.
- Judgment: When a commit message presents loop work as preparation for the complete-unroll path, qualify a generic pre-unroll subject with complete rather than leaving the mode implicit.
- Reviewer intent: Make a pre-unroll subject carry the specific unroll-mode qualifier requested for the purpose stated in the same commit message.
- Desired quality: A commit subject whose unroll wording is as specific as the scope stated in its accompanying message.
- Rationale: The evidence establishes a direct request to add the qualifier and an acknowledgment of that request. It does not establish the implementation relationship independently or show an updated subject, so the lesson is limited to commit-message consistency and requires inspection of the actual patch-set subject.
- Scope: Commit-message-only review of loop changes with a generic pre-unroll subject and a message that identifies complete unrolling as the intended downstream mode.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `LOOP`
- Applies by keywords: `unroll`, `complete`, `cunroll`
- Applies by change_kinds: `commit_message`
- Checks:
  - Compare the subject with the explanatory body; when the body identifies the complete-unroll path, verify that the subject does not reduce it to generic pre-unroll wording.
  - Inspect the subject in the supplied patch set itself; do not treat an acknowledgment or resolved thread as proof that the wording changed.
- Counterexamples:
  - Do not insert complete when the commit message leaves the eventual unroll mode unspecified.
  - Mode-independent preparation or work described as serving multiple unroll modes should retain wording broad enough to cover that stated scope.
- Taste dimensions: `focused_patches`
- Source intents: `hgcc-plugin:63219:b60c9e91_c1102325`
- Related cards: `HG-EXP-5AE5E1923E6716CC`, `HG-EXP-F1A3E0055D038E85`
