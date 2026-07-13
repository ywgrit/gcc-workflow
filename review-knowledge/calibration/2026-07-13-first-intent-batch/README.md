# First Intent-Batch Calibration

This directory preserves the first real schema-constrained curation result. It
is calibration evidence, not part of the accepted `evaluation-train` knowledge
snapshot.

## Frozen Inputs

- Batch: `intent-evaluation-train-0001-e2072d9b7ca0`
- Sources: 8
- Model: `gpt-5.6-sol`
- Reasoning effort: `max`
- Final-output SHA-256:
  `9fb5507b735c20a0d3336964a3b719d91367c5954ce116eabe719f8888c26df2`
- Private event-log SHA-256:
  `5e3a524ae7250945947475c015c1889cfadf1e4e70aca2890dba7884858cba94`

The exact accepted records and original curation manifest are retained beside
this note. The private event log remains under the ignored runtime directory
because it contains service and environment diagnostics; its digest binds this
record to that log.

## Inspection Result

All eight records preserved the historical concern and inferred a distinct
reviewer intent, desired quality, rationale, applicability boundary, strength,
and evidence-bounded outcome. The sample included correctness, build contract,
repository migration, commit policy, formatting, and shell-style judgments.
No record merely copied the root comment.

The calibration is excluded from the production snapshot because the Codex
session exposed the default `apps` MCP surface and made an unrelated resource
listing call. That call did not expose blind or out-of-sandbox review data, but
it added irrelevant context and cost. Production curation explicitly disables
`apps`, freezes that feature control in its manifest, and starts from a fresh
ledger. The rubric also avoids propagating incidental personal names from
historical messages into derived experience.
