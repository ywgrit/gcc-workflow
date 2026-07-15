# patch_scope_traceability

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-6582D5D9F0C18F96` - Confirm provenance and isolation of prior target fixes

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `confirmation_request`.
- Judgment: When an output-template edit in a target machine description may be a correction from earlier work, ask whether it is that prior fix and whether it has been isolated from the broader adaptation change.
- Reviewer intent: Confirm whether a target output-template edit is a previously discussed fix and whether it has been isolated from broader adaptation work.
- Desired quality: A target change whose carried-over fix has clear provenance and a clear boundary from surrounding adaptation work.
- Rationale: Confirming origin and isolation lets reviewers understand why the edit is present and whether it belongs with surrounding work. Because the earlier problem is unspecified, the judgment stops at provenance and patch scope and makes no behavioral or testing claim.
- Scope: Target machine-description output-template edits included in broader architecture-adaptation work when their relationship to a previously discussed fix is unclear.
- Applies by paths: `gcc/config/**/*.md`
- Applies by languages: `text`
- Applies by ir: `TARGET`
- Applies by keywords: `define_insn`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect an added target output template and its change description or review context for a reference to earlier corrective work.
  - If that relationship is unclear, ask the author to confirm whether the edit is the earlier fix and whether it has been isolated from the surrounding adaptation work.
- Counterexamples:
  - A new target pattern with no claim or review context tying it to earlier corrective work does not require prior-fix provenance confirmation.
  - When the patch or series already makes both the prior-fix relationship and its isolation clear, repeating the confirmation question adds no value.
- Taste dimensions: `patch_scope_clarity`, `provenance_traceability`
- Source intents: `hgcc:60130:7cb9ba22_7e3cf3f8`
- Related cards: `HG-EXP-4EDB228AB70C9362`
