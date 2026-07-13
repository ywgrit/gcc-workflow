# Disabled-Apps Intent Calibration

This interrupted run tested the first production-style control after disabling
the default `apps` feature. Its records are calibration evidence and are not
part of the accepted `evaluation-train` snapshot.

## Run State At Stop

- Accepted batches: 5
- Accepted intents: 40
- Started batches: 13
- Recorded attempts: 18
- Manifest SHA-256:
  `c73d3f8a9e777c825b4589a80b95aae44b9e62068b41231a0cc51f9da4003379`
- Ledger SHA-256:
  `24594c99b8ee07c30ff561f03b6c15b40c8538688120bb290a02c50553c7097c`

The five accepted batches passed the exact schema, source-locator, source-set,
and atomic-import gates. Their semantic output was also materially cleaner than
the first calibration: no MCP resource enumeration, lower token use, no
incidental personal names, and transferable applicability boundaries.

## Rejection Reason

Batch `intent-evaluation-train-0006-fd2ea5458611` demonstrated an avoidable
tool-selection failure. Its first attempt did not read the two mounted files;
it called web search with `file:///workspace/curation-rubric.md` and returned an
empty intent array. The private event log for that attempt has SHA-256
`4cfe029df1a5350e2575c31f1d50cd1d88f0070d14ed8aa1f79a773f307dda46`.

The static prompt simultaneously required reading local files and prohibited
all commands, leaving the model without an explicitly permitted local-read
path. The next control explicitly permits read-only `sed`/`jq` access to only
the mounted rubric and batch, prohibits web/MCP/network use, and disables the
browser/search feature surface. The formal ledger therefore restarts cleanly
instead of mixing records produced under two tool contracts.

Some manifest entries are `failed` or `pending` because the process was stopped
after this failure mode was identified. The private per-attempt files remain in
the runtime directory and are bound here by the representative failure digest.
