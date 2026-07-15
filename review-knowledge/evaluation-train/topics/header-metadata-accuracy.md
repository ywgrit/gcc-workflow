# header_metadata_accuracy

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-6CB809020FA93A9D` - Verify a suspected copy-paste error on a contributor line

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Tentative review question; require a correction only after the specific mismatch is established.`.
- Judgment: When a contributor line in a newly added definition fragment is questioned as a possible copy-paste typo, identify the questioned token and verify the proposed correction before changing the header.
- Reviewer intent: Prompt verification of a possible copy-paste mistake on a newly added contributor line without presuming which token or provenance claim is wrong.
- Desired quality: Accurate file-specific header metadata supported by an identified correction.
- Rationale: The comment's placement makes contributor metadata the plausible subject, but the terse question neither establishes a mismatch nor identifies a correction. The transferable lesson is therefore a verification question, not a general rule about authorship, templates, or licensing.
- Scope: New definition fragments with an added contributor line explicitly questioned as a possible copy-paste typo; limited to resolving that line's metadata.
- Applies by paths: `**/*.def`, `include/plugin_passes.def`
- Applies by languages: `text`
- Applies by ir: `NONE`
- Applies by keywords: `Contributed`
- Applies by change_kinds: `new_file`
- Checks:
  - Inspect the flagged contributor line and ask which token is believed to have been copied incorrectly.
  - Compare any proposed replacement with evidence supplied in the change or an explicit author clarification, and request correction only if that comparison establishes a mismatch.
- Counterexamples:
  - The same terse question could concern another token on the line; do not infer an authorship mismatch until the suspected error is identified.
  - If neither the diff nor clarification identifies an error, this pattern does not justify rewriting surrounding header text.
- Taste dimensions: `evidence_discipline`, `metadata_precision`
- Source intents: `hgcc-plugin:62861:78f63e7d_3e36d809`
- Related cards: `HG-EXP-0BB5776EC85853A6`, `HG-EXP-AA5E0561FBBC3117`
