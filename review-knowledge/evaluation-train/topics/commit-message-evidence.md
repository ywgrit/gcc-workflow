# commit_message_evidence

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-4057D41E494F138E` - Clarify subject-like patch-set notes before enforcing them

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Clarification only; the supplied record does not establish a blocking wording requirement.`.
- Judgment: When a standalone patch-set comment contains only subject-like wording, can its intended metadata field and normative role be established before treating it as a commit-subject correction or deriving rules about agreement with the diff?
- Reviewer intent: Raise concise subject-like wording for a dependency update while recognizing that the standalone record does not reveal whether it is a request, confirmation, or descriptive note.
- Desired quality: Commit-message feedback whose target and requested action are established before its wording is enforced.
- Rationale: A complete subject-like phrase accompanying a commit-message edit is consistent with a proposed replacement, but it is also consistent with a confirmation or descriptive note. Without an explicit request, reply, companion thread, or manifest contents, the evidence cannot support an operation-by-operation accuracy rule or a general patch-set-summary convention.
- Scope: Standalone subject-like text at patch-set level during a dependency-list and commit-message update, with no explicit request or reply establishing what should be changed.
- Applies by paths: `/PATCHSET_LEVEL`, `build-script/*requirements*.txt`
- Applies by languages: `commit-message`, `text`
- Applies by ir: `NONE`
- Applies by keywords: `subject`
- Applies by change_kinds: `commit_message`
- Checks:
  - Look for an explicit request, metadata-field anchor, reply, or subsequent patch-set change that identifies the standalone text as a commit-subject edit.
  - Before assessing the wording's factual accuracy, inspect the actual commit message and substantive manifest diff; changed-file metadata alone does not establish the named dependency operations.
  - If the comment's role remains ambiguous, ask for clarification and do not infer blocking enforcement or a retained-summary rule.
- Counterexamples:
  - A comment explicitly anchored to the commit subject and phrased as an edit request does not have this ambiguity.
  - A patch-set note explicitly identified as conversational status or a resolution marker should not be enforced as subject wording.
  - A complete manifest diff may establish the patch's operations, but it does not by itself establish the normative role of an unanchored standalone comment.
- Taste dimensions: `evidence_traceability`
- Source intents: `hgcc:62421:da334acd_0555593d`
- Related cards: `HG-EXP-431C9461B83BF087`, `HG-EXP-8103DB962B9227CE`, `HG-EXP-D15A856186E9E174`
