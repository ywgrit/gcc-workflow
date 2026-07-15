# Intent Recuration V2

This directory records the final audit-driven repair of four opaque Gerrit
sources that could not support a review rule. The prior records claimed remote
search counts and exhaustive inspection that were not present in the frozen
source evidence.

The repair used `gpt-5.6-sol` with `max` reasoning in the isolated runner. Four
selected source batches were accepted. Because the frozen batches contain 32
sources, `model-output.jsonl` contains 32 regenerated records. The effective
repair ledger deliberately retains the 28 unselected original records and
replaces only these four audit targets:

- `hgcc-plugin:63087:d33f20da_593e7530`
- `hgcc-plugin:63272:cb4917a8_2c0f4894`
- `hgcc:57907:50b173a7_71c79ad8`
- `hgcc:59504:a03f1ab1_3c7d0666`

`run-manifest.json` retains the complete 265-batch frozen inventory. Its four
accepted entries are the selected work; the other pending entries were not
launched because the run used the frozen four-batch selection limit.

`application-audit.json` binds the selection, effective repair ledger, previous
ledger, resulting ledger, and source-set digests. The resulting
`intent-ledger.jsonl` passed complete source validation with 2,113 sources,
2,109 mapped intents, four `unresolvable_context` records, and no pending
records.
