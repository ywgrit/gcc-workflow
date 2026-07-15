# commit_metadata_conformance

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-A64AF824D3B4E574` - Correct duplicate Change-Id trailers under local policy

- Lifecycle: `active`; kind: `case_lesson`; generality: `cross_cutting`; enforcement: `Required metadata correction only where the applicable local workflow disallows duplicate Change-Id trailers.`.
- Judgment: When the applicable review workflow disallows duplicate Change-Id trailers, flag a single commit message containing more than one and require the duplicate metadata to be corrected according to that workflow.
- Reviewer intent: Have the author correct duplicate Change-Id footer entries so the commit message conforms to the applicable local review convention.
- Desired quality: Commit metadata without duplicate review-identity trailers where the repository workflow treats duplicates as nonconforming.
- Rationale: The source directly identifies two Change-Id entries in one commit message as nonconforming. It does not establish how to choose a remaining value, any particular rejection or misassociation failure, or a universal GCC Change-Id policy.
- Scope: Individual commit messages submitted through a repository workflow that treats multiple Change-Id footer entries in one commit as nonconforming.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `Change-Id:`
- Applies by change_kinds: `commit_message`
- Checks:
  - Inspect the footer of each changed commit message and count its Change-Id trailer entries.
  - When one commit contains multiple entries, confirm that the repository's local convention treats them as duplicates requiring correction.
  - Ask the author to reconcile duplicate entries under that workflow without inferring from this lesson which value should remain.
  - Inspect the revised commit message to confirm that the reported duplicate is no longer present.
- Counterexamples:
  - Separate commits in a series each contain their own Change-Id trailer; that is not a duplicate within one commit.
  - The commit body refers to another change in ordinary prose but contains only one Change-Id footer entry.
  - A repository workflow explicitly permits a different identity layout, so this singleton does not establish a universal one-trailer rule.
- Taste dimensions: `workflow_conformance`, `metadata_hygiene`
- Source intents: `hgcc:62332:4b2d244d_15bc2623`
