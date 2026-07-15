# commit_message_format

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-58D0E7D3B8104611` - Confirm local trailer order before enforcing it

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Conditional local-style correction: request the observed order only when current project evidence supports it, and do not infer a tooling requirement from this experience alone.`.
- Judgment: When both trailers appear in a commit footer, check the current project’s convention or tooling for their relative order. Request Change-Id before Signed-off-by only when that local evidence supports it; this singleton does not establish a general trailer-order rule.
- Reviewer intent: Preserve the observed request to place Change-Id before Signed-off-by while requiring current local support before applying that order to another commit footer.
- Desired quality: Commit footers that follow a currently evidenced local metadata convention rather than an assumed universal order.
- Rationale: The source contains one direct request to reverse the two trailer lines but gives no engineering or tooling reason. The supplied revision still shows the opposite order, and the verification records establish no current ordering convention or parser behavior. The transferable lesson is therefore to confirm the local convention before enforcing the observed preference, not to impose that preference on similarly shaped footers generally.
- Scope: Commit-message footer changes containing both trailers, solely as a prompt to verify the current project’s local ordering convention; the observed order is not transferable without independent local support.
- Applies by paths: `/COMMIT_MSG`, `**/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `Change-Id`, `Signed-off-by`
- Applies by change_kinds: `commit_message`
- Checks:
  - Locate actual Change-Id and Signed-off-by trailer lines in the footer, distinguishing them from mentions in explanatory prose.
  - Inspect current project documentation, hook or linter tests, and accepted commit examples for evidence of a relative-order convention.
  - If current local evidence confirms the order, request reordering without changing either trailer’s value or breaking the footer block.
  - If no local rule is established, treat the order as a convention question rather than reporting a blocking or tooling failure.
- Counterexamples:
  - Only one trailer is present, or either token appears only in the message body.
  - The current project explicitly requires the opposite order or documents the order as insignificant.
  - No parser, hook, or validator failure should be claimed solely from this historical ordering request.
- Taste dimensions: `local_conventions`, `metadata_consistency`, `evidence_bounded_enforcement`
- Source intents: `hgcc-plugin:62861:1214c5ba_a2a561a7`
- Related cards: `HG-EXP-09951C56FEE66980`

## `HG-EXP-5B0A9AFD22EF18B9` - Shorten subjects using the 50-character format target

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Case-level formatting request: ask for shortening, but do not present it as an automated submission gate or universal blocker without current project evidence.`.
- Judgment: When a commit-message subject exceeds 50 characters, request a shorter subject that preserves the central change. Treat 50 characters as the supplied formatting target, not as evidence of an implemented validator or submission gate.
- Reviewer intent: Shorten an over-50-character subject while retaining the change's central distinguishing purpose.
- Desired quality: A concise commit subject consistent with the cited 50-character patch-format guidance.
- Rationale: The review identified an over-50-character subject and suggested a shorter formulation, and the cited patch-format record describes a 50-character subject with separately wrapped body text. Neither the thread nor current-source record establishes a validator, mandatory gating, or a history-scanning outcome, and the final shortened subject is not shown.
- Scope: Commit-message diffs with a subject over 50 characters that are reviewed under the supplied GCC-style patch-format guidance; body lines are outside the subject boundary.
- Applies by paths: `/COMMIT_MSG`, `**/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `subject`
- Applies by change_kinds: `commit_message`
- Checks:
  - Identify the actual subject line in the changed commit message and count its characters.
  - When it exceeds 50 characters, check that a proposed shortening retains the component and central purpose needed to distinguish the change.
  - Move necessary explanation to the body rather than applying the 50-character target to body lines.
  - Do not report validator failure or submission blocking unless current project evidence independently establishes such enforcement.
- Counterexamples:
  - A body line exceeds 50 characters but the subject does not; the subject target does not apply to that body line.
  - The subject already contains at most 50 characters, so this lesson supplies no shortening finding.
  - A different governing format explicitly sets another subject boundary; apply that current local rule instead.
- Taste dimensions: `subject_concision`, `format_conformance`, `evidence_bounded_enforcement`
- Source intents: `hgcc:63226:5adf700b_2fa63c0d`
- Related cards: `HG-EXP-81042DC1BAF0BC1E`, `HG-EXP-9768FB54594F03D0`, `HG-EXP-EB08C96B59B8B69D`
