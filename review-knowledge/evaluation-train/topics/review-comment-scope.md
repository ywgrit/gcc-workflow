# review_comment_scope

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-91641639795A5EC3` - Keep Whole-Change Scheduling at Patch-Set Scope

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Informational scope and evidence guidance; it does not require a schedule note or prescribe its wording, acknowledgment, or maintenance.`.
- Judgment: When an anticipated submission date applies to the whole change, handle it in patch-set-level discussion as coordination context; do not treat the note, its acknowledgment, or its resolution as a file-specific finding or proof of readiness, approval, or submission.
- Reviewer intent: Keep whole-change delivery coordination at the scope it governs and distinguish it from file- or line-specific technical review.
- Desired quality: Review discussions whose placement makes clear whether a comment coordinates the change as a whole or identifies a technical problem in particular code.
- Rationale: The supplied roots are attached to patch sets rather than changed files or lines across unrelated implementation areas, and their text provides scheduling information rather than a code failure. Replies and resolution state do not unambiguously establish delivery. The cited review checklist separately requires current file-and-line evidence and a concrete failure mode for findings. This supports a narrow comment-scope distinction, but not a duty to publish dates, prescribed phrasing, an update cadence, or a general scheduling process.
- Scope: Patch-set-level discussion of an anticipated submission date for an implementation change as a whole. It excludes timing tied to a specific code defect or prerequisite, reviewer sequencing, binding deadlines, explicit workflow outcomes, and requests to create or maintain a forecast.
- Applies by paths: `/PATCHSET_LEVEL`, `**/PATCHSET_LEVEL`
- Applies by languages: `none`, `text`
- Applies by ir: `NONE`
- Applies by keywords: `submit`, `submission`, `estimate`, `estimated`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the attachment point and text of a timing comment, and determine whether it governs the whole change or a particular code location.
  - When the timing governs the whole change and states no technical failure, verify that it remains at patch-set scope and is classified as coordination context.
  - Read the complete thread before inferring status; require a current diff location and concrete failure mode for a technical finding, or an explicit workflow event for completed submission.
  - If timing is mixed with reviewer sequencing or a technical blocker, separate those assertions and review each using its own evidence.
- Counterexamples:
  - A comment identifies a reproducible defect at a specific changed line; review that technical finding at the relevant code location even if it affects delivery timing.
  - An explicit workflow event records completed submission; it is evidence of an actual state rather than an estimate.
  - A change has no anticipated submission date in its discussion; this experience provides no reason to request one.
- Taste dimensions: `review_coordination_clarity`, `scope_alignment`
- Source intents: `hgcc-plugin:63087:61df5628_c95d314e`, `hgcc-plugin:63219:b4a3adaf_179db632`, `hgcc-plugin:63228:f6d99873_f75e6b51`, `hgcc-plugin:63281:f4b6ce51_47611b74`, `hgcc-plugin:63331:18661274_ad2f94fc`, `hgcc-plugin:63796:8fca4e52_4b56c5f6`, `hgcc:63698:1461c9d1_a00a2eb7`
- Related cards: `HG-EXP-025EE33122B68A40`, `HG-EXP-9ABA39FC4BC4E394`, `HG-EXP-BDCE178D4E45C8A2`, `HG-EXP-C5F9F4948A5D65B7`, `HG-EXP-D48A71D5EED4A1BA`
