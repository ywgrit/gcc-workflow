# Event-Policy Intent Calibration

This interrupted calibration verified disabled web search plus deterministic
event-log enforcement. Its records are not part of the accepted
`evaluation-train` snapshot.

## Run State At Stop

- Accepted batches: 4
- Accepted intents: 32
- Started batches: 8
- Recorded attempts: 9
- Recorded policy failures: 1
- Manifest SHA-256:
  `e30dee575ccc234e0291177a6301af4fddf33ac361a999efc9186286a1f61924`
- Ledger SHA-256:
  `83b94077fbe964a6c61e6548e10835864ee8a47e756e2eed9e20bfc9d1f5e1e4`

No attempt called web search, browser, MCP, or the network. The accepted output
remained source-complete and semantically usable.

## Rejection Reason

The initial event policy allowed semicolon-separated `sed` and `jq` reads but
treated `&&` as categorically unsafe. Batch
`intent-evaluation-train-0002-5ea462147e13` used only
`sed ... curation-rubric.md && sed ... batch.json`; both operands were valid
allowlisted reads, but the attempt was rejected as `forbidden_command`. Its
private event log has SHA-256
`884439b21c71691c720c56be128b27d7a74aa82ac764dc66cd13f8000edd66dc`.

The next policy parses every shell segment independently and permits `;` or
`&&` only between segments that each invoke `sed` or `jq` on the two mounted
input files. Other executables, paths, redirections, pipelines, substitutions,
and URLs remain forbidden. The runner and event-policy digests are also frozen
in the curation manifest so a later policy change cannot silently share a
snapshot.
