# Shell-Mode Intent Calibration

This interrupted production candidate exposed a false rejection in the
command-event policy. Its records are calibration evidence and are not part of
the accepted `evaluation-train` snapshot.

## Run State At Stop

- Accepted batches: 13
- Accepted intents: 104
- Recorded attempts: 27
- Manifest SHA-256:
  `e03f9588225ea029a70edeaabba982625e12bb09c65b42e883e3e59912b53c55`
- Ledger SHA-256:
  `79ff47354a549f17572c16ce847c79c355d241ff8637e04d8043170910b85002`
- Runner SHA-256:
  `663885d7adf5e2e85629c85bd8013af2cfb8051d2c1ee7f6c0d336e3b88865f5`
- Event-policy SHA-256:
  `27c37c5d5957db7880c24d7260859859370da3d7b077f842c83397107cbb5938`

The accepted records passed the schema, exact source-locator, immutable
source-set, event, and atomic-import gates. They are excluded so the formal
snapshot uses one event policy for every record.

## Rejection Reason

Both attempts for batch `intent-evaluation-train-0012-49c2d11ec49a` used
`zsh -c` to run only allowlisted `sed` and `jq` reads against
`curation-rubric.md` and `batch.json`. The old event policy accepted only the
equivalent `zsh -lc` wrapper, so it rejected both attempts as
`forbidden_command:line_3`. The second private event log has SHA-256
`5c32a8f8191e7b62ab9b17d4567cd7c422c886b57b49a5b0c366bd3f70ea5c01`.

The corrected policy accepts either shell mode and still independently parses
every inner command. Executable, file, operator, path, substitution, URL, web,
browser, and MCP restrictions are unchanged. Four other batches show
`exit_status:-2` only because the concurrent candidate was deliberately
interrupted after this defect was confirmed.
