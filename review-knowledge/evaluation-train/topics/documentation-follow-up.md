# documentation_follow_up

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-1578C423D18CC735` - Track explicitly requested companion-document updates

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `An explicit companion-deliverable request only when the reviewer identifies the document. The evidence establishes no general documentation requirement and no content-level verification from acknowledgment alone.`.
- Judgment: When a reviewer explicitly names a companion document for update during a repository migration, treat it as a requested companion deliverable. Verify the document and resulting edit before claiming that any particular path, command, or instruction was stale or corrected.
- Reviewer intent: Keep a specifically identified companion document in scope when a repository migration prompts a direct request to update it.
- Desired quality: A documentation follow-up that is tracked as requested and is not described as synchronized until the document and resulting edit have been inspected.
- Rationale: The supplied patch context establishes a submodule-related repository migration, while the thread establishes only a direct document-update request and an author acknowledgment. The document and resulting edit are unavailable, so the evidence supports tracking the follow-up but not identifying affected references or asserting that the document was correctly synchronized.
- Scope: Repository migrations signaled by a submodule-manifest change together with a patch-set-level request to update a specifically identified companion document.
- Applies by paths: `**/.gitmodules`, `.gitmodules`, `/PATCHSET_LEVEL`
- Applies by languages: `text`, `none`
- Applies by ir: `NONE`
- Applies by keywords: `submodule`
- Applies by change_kinds: `build`, `documentation`
- Checks:
  - Identify whether a new migration diff has a patch-set comment that explicitly names a companion document and requests an update.
  - Inspect the named document and the final documentation change before identifying a stale path, command, setup step, or other affected text.
  - Compare every claimed stale reference with a concrete surface changed by the diff; do not infer affected content from the migration label or touched filenames alone.
  - Distinguish an author acknowledgment from independent confirmation that the requested document edit exists and is correct.
- Counterexamples:
  - A migration has no explicit companion-document request, and inspection finds no document referring to a changed surface; this lesson alone does not justify documentation churn.
  - The named document is inspected and contains no reference affected by the diff; do not invent a stale reference merely to force an edit.
  - A reply acknowledges the request but the resulting document edit is unavailable; record the follow-up as acknowledged rather than verified.
- Taste dimensions: `documentation_follow_through`, `change_scope_traceability`, `evidence_boundaries`
- Source intents: `hgcc:62872:6120d78d_23ce6f66`
- Related cards: `HG-EXP-19F458E526B92E5E`, `HG-EXP-A0AEDAEE2772EB4D`, `HG-EXP-FA4FB8332A5D7B1F`
