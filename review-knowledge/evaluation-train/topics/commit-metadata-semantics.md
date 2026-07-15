# commit_metadata_semantics

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-7AFB264FDB630847` - Correct provenance wording without changing its scope claim

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Low-priority advisory spelling correction; changing the provenance scope requires separate evidence.`.
- Judgment: When a misspelling affects a backport provenance qualifier, make a spelling-only correction unless an independent comparison supports changing the qualifier's scope claim.
- Reviewer intent: Keep a backport's provenance qualifier readable without turning an editorial correction into an unsupported change to the recorded import scope.
- Desired quality: Precise provenance metadata in which textual cleanup preserves the stated relationship to the referenced upstream change.
- Rationale: A provenance qualifier records whether the patch claims a partial or complete import, not merely decorative prose. A spelling finding establishes that the token is malformed; it does not establish that the underlying scope claim is wrong.
- Scope: Backport commit messages for compiler changes where a misspelled provenance token qualifies an import relative to a referenced upstream change; this lesson does not determine whether that import is partial or complete.
- Applies by paths: `/COMMIT_MSG`, `gcc/**`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `Paritial`
- Applies by change_kinds: `commit_message`
- Checks:
  - Identify whether the misspelled token qualifies the scope of an import relative to a referenced upstream change.
  - Verify that the correction changes only the spelling and preserves both the upstream reference and the existing partial-versus-complete claim.
  - If a proposed edit also changes the scope qualifier, compare the imported diff with the referenced upstream change and review that semantic change separately.
- Counterexamples:
  - The provenance qualifier is already spelled correctly, so this spelling lesson does not apply.
  - An independent comparison shows that the existing scope qualifier is factually wrong, so a separately justified semantic correction may change it.
- Taste dimensions: `provenance_integrity`, `semantic_edit_discipline`
- Source intents: `hgcc:63154:0f0c9f7e_0a5c9eeb`
- Related cards: `HG-EXP-27EC0B872653CDA6`, `HG-EXP-8EF3C9256DD25145`
