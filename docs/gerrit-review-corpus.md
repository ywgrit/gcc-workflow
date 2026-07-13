# Gerrit Review Corpus

This repository contains a versioned internal corpus for `hgcc` and
`hgcc-plugin` and can refresh it from Gerrit.
The observable scope is all published comments visible to the authenticated account.
Deleted comments, other users' drafts, and inaccessible changes cannot be exported.

## Security Boundary

Everything below `review-data/` is internal. Raw bundles can contain source
excerpts, reviewer names, email addresses, usernames, Jira links, and discussion
text. At the user's explicit direction, the plain-text corpus is versioned in
this Git repository rather than ignored.

This repository currently has a public GitHub remote. A local commit does not
publish the data, but the corpus must never be pushed without explicit
authorization for that specific push. Clones, mirrors, CI uploads, archives,
and pull requests have the same disclosure risk as a direct push.

Authentication comes from an existing Chrome login through OpenCLI or from the
short-lived `GERRIT_COOKIE` environment variable. The corpus must never contain
authentication credentials. Cookies, authorization headers, HTTP passwords,
and access or refresh tokens must never be written to logs, manifests,
exceptions, or data files. Export validation rejects credential-shaped fields.

## Directory Layout

```text
review-data/
  export-manifest.json
  raw/
    hgcc/<change-number>.json
    hgcc-plugin/<change-number>.json
  derived/
    comments.jsonl
    threads.jsonl
    analysis.json
    replay.jsonl
  context/
    <project>/<change-number>/<patch-set>/<encoded-location>.json
  context-manifest.json
```

## Raw Bundle Schema

Each raw file represents one change and is written atomically only after all
required endpoints succeed.

```json
{
  "schema_version": 1,
  "exported_at": "2026-07-10T00:00:00Z",
  "change": {"_number": 123, "project": "hgcc", "updated": "..."},
  "detail": {"revisions": {}, "messages": []},
  "comments": {"gcc/example.cc": []},
  "robot_comments": {}
}
```

`comments` contains Gerrit's published inline and patch-level comments grouped
by file. `detail.messages` contains patch-level review messages and votes.
`robot_comments` is retained separately so automated feedback cannot be
mistaken for a human rule.

## Export Manifest Schema

The manifest records completeness without copying comment text.

```json
{
  "schema_version": 1,
  "base_url": "https://gerrit.example.invalid",
  "projects": ["hgcc", "hgcc-plugin"],
  "started_at": "...",
  "completed_at": "...",
  "expected_changes": 679,
  "completed_changes": 679,
  "failed_changes": [],
  "project_counts": {},
  "endpoint_counts": {}
}
```

The manifest must identify every failed or missing change. A partial run is not
complete merely because some bundles exist. Re-running in resume mode skips a
bundle only when its stored `updated` value matches the current Gerrit listing.

## Review Context Snapshot

The review-context export is deliberately narrower than the raw corpus. It
selects only substantive human inline threads from changes whose Gerrit status
is `MERGED` and whose thread state is resolved. Procedural vote messages,
automated feedback, unresolved threads, open or abandoned changes, and
`/CHANGE_MESSAGE` pseudo-locations are excluded.

Each context artifact is self-contained: `sources` stores the full root and
reply messages plus their exact Gerrit locations, while `payload` stores the
corresponding review-time material. File and `/COMMIT_MSG` comments use Gerrit's
revision diff endpoint with at most 50 context lines. If a valid comment points
to an unchanged line that DiffInfo represents only as a skip, the exporter uses
the read-only file-content endpoint and stores only the bounded source window
plus a full-content digest. `/PATCHSET_LEVEL` comments use the revision files
endpoint because no line-specific code location exists. Every artifact also
uses the revision commit endpoint to verify commit identity and record shared
commit metadata.

`context-manifest.json` records every expected logical request, its source
digest, artifact digest, and status. Validation recomputes eligibility from the
versioned raw corpus and fails on missing sources, malformed payloads, changed
comment text, identity mismatches, unexplained failures, or authentication
material. A `404` or `410` is complete only when deterministic permanent-failure
evidence is stored; authentication and transient failures remain incomplete.

Context artifacts contain private review text and source-code excerpts. They
have the same disclosure boundary as the raw corpus: commit locally, but never
push, upload, mirror, or attach them without explicit authorization for that
specific disclosure.

## Review Source Index and Evaluation Isolation

`derived/review-sources.jsonl` contains one record per eligible thread, not one
record per context artifact. Each record preserves the complete root/reply
sequence, stable source ID, source digest, and the path and digest of its exact
review-time context artifact. It omits reviewer/owner identity fields and does
not copy present-day change status. Multiple threads may reference the same
context artifact without duplicating its full diff in the index.

Before any semantic curation, the source index is partitioned at the fixed UTC
cutoff `2026-05-01T00:00:00Z`. The latest timestamp from every indexed source
and the exported change metadata, inline and robot comments, change messages,
revision creation records, and reviewer updates determines the assignment for
the whole Gerrit change. A change whose latest evidence is at or before the
cutoff belongs to `evaluation-train`; a change with any later evidence belongs
entirely to `blind-pool`. Threads from one change can never cross partitions.

`evaluation/corpus-split.json` contains only change IDs, source IDs, digests,
counts, and the cutoff. It contains no comment or code text. The committed
`evaluation/evaluation-train-sources.jsonl` projection contains exactly the
pre-cutoff partition, rejects post-cutoff timestamps, and omits current status.
The 2026-07-13 split contains 190 training changes with 2,113 sources and 58
blind changes with 508 sources. No semantic curation agent ran before this
boundary and its digests were generated.

Intent batch files are runtime inputs under
`.humanize/gerrit-review-curation/` and are never tracked. Each batch contains
an approved source once, a bounded 50-line context window on each diff side,
and digests pointing back to the complete artifact. Patch-set-level sources
receive a bounded file list. The batch builder refuses the full source index,
blind-pool IDs, stale source digests, missing allowed sources, and output paths
outside the runtime directory when preparing `evaluation-train` curation.

Comments such as `ditto`, `same issue`, `同上`, and `同理` receive additional
antecedent evidence. The builder first includes bounded roots from the same
context artifact. It may also use Gerrit's change-message grouping in memory to
find roots created in the same review event across files. Only sources approved
for the active partition can be included; reviewer identities and the private
change-message identifier are never written to the batch. Complete comments do
not receive this extra payload, which keeps unrelated history out of the model
input and bounds runtime size.

The curation runner starts a fresh ephemeral Codex session for every batch with
the fixed model and effort, a read-only Codex sandbox, ignored user config, and
an isolated working directory containing only `curation-rubric.md` and
`batch.json`. Historical messages remain JSON evidence and are never inserted
into the prompt or a shell command. The CLI output schema is outside that
working directory; private JSONL events and final output files are written with
mode `0600` under the untracked runtime directory.

Every mapped intent produced at this stage uses ordered temporary references
of the form `DRAFT:<source-id>:<positive-ordinal>`. These references identify
one or more candidate lessons in that source; they are not active project rules
or accepted experience cards. The later consolidation stage verifies and
merges compatible lessons, preserves unsupported singletons at the narrowest
defensible scope, and replaces temporary references with canonical experience
card IDs.

Before each model launch and again before import, the runner recomputes the
immutable source-set, source-content, batch-file, rubric, schema, and prompt
digests. Output is accepted only when the Python validator finds exactly one
schema-valid disposition for every batch source with unchanged provenance.
Malformed, missing, extra, duplicated, premature non-draft, blind-pool, or
unknown records reject the whole batch. Import is atomic, accepted batches are
resumable without another model call, and the tracked curation manifest records
digests, attempts, status, and sanitized tool failures without reviewer
identity.

Semantic audit failures are not repaired by editing an intent record. The
recuration selector validates the complete frozen ledger and batch inventory,
then places every whole batch containing pending context, an invalid strength,
or an explicitly requested audit source at the front of a new runtime. A new
schema-validated model result replaces all records from that batch together.
Replacement requires the caller's exact pre-write ledger digest and records the
old/new record and ledger digests, so a stale or partial repair cannot enter the
snapshot. In an intent record, `strength` describes enforcement or review
priority (for example correctness requirement, suggestion, or formatting nit);
`case_specific`, `subsystem`, and `gcc_domain` describe applicability and are
invalid strength values.

## Sanitized Guidance

Narrative analysis and agent review findings contain aggregate counts,
paraphrased rules, and Gerrit provenance rather than repeating private text or
identities. The explicitly versioned raw corpus is the source-of-record
exception. Historical review guidance remains a hypothesis until a reviewer
verifies it against the current checkout.

## Git Snapshot Policy

- Commit `export-manifest.json`, all `raw/<project>/<change>.json` bundles, and
  regenerated `derived/analysis.json`, `comments.jsonl`, `threads.jsonl`, and
  `replay.jsonl` together. Commit `context-manifest.json` and all generated
  `context/**` artifacts as one separate, validated snapshot.
- Commit `derived/review-sources.jsonl`, its digest manifest, the text-free
  chronological split, and the cutoff-safe evaluation view before semantic
  curation. Never commit runtime curation batches under `.humanize/`.
- Do not commit ad hoc query results, reconstructed patches, browser state, or
  credentials.
- Run export validation and analyzer/replay regeneration before staging data.
- Review aggregate counts and credential scans before every corpus commit.
- Do not push a corpus commit without a new explicit authorization.

## Commands

Refresh both allowed projects through the existing Chrome login, validate the
export, normalize it, and build the private replay manifest:

```bash
./scripts/export-gerrit-reviews.sh
python3 scripts/export_gerrit_reviews.py --output review-data --validate-only
python3 scripts/analyze_gerrit_reviews.py --corpus review-data
python3 scripts/build_review_replay.py --corpus review-data
```

Export and validate the merged, resolved review-context snapshot:

```bash
./scripts/export-gerrit-review-context.sh --resume
python3 scripts/gerrit_review_context.py \
  --corpus review-data --project hgcc --project hgcc-plugin --validate-only
```

Build the source index, freeze the chronological split, and validate the
cutoff-safe training projection:

```bash
python3 scripts/build_review_knowledge.py build-sources --corpus review-data
python3 scripts/build_review_knowledge.py split-corpus \
  --corpus review-data --cutoff 2026-05-01T00:00:00Z
python3 scripts/build_review_knowledge.py build-evaluation-view \
  --corpus review-data
python3 scripts/build_review_knowledge.py validate-sources \
  --corpus review-data \
  --sources review-data/derived/review-sources.jsonl \
  --split review-data/evaluation/corpus-split.json \
  --evaluation-view review-data/evaluation/evaluation-train-sources.jsonl
```

Prepare the untracked evaluation-training batches and run schema-constrained
intent extraction with `gpt-5.6-sol` at `max` reasoning effort:

```bash
python3 scripts/build_review_knowledge.py prepare-intent-batches \
  --corpus review-data \
  --sources review-data/evaluation/evaluation-train-sources.jsonl \
  --split review-data/evaluation/corpus-split.json \
  --partition evaluation-train --max-sources 8 \
  --output-dir .humanize/gerrit-review-curation/intent-batches
python3 scripts/run_review_knowledge_agents.py \
  --batches-dir .humanize/gerrit-review-curation/intent-batches \
  --source-set review-data/evaluation/corpus-split.json \
  --partition evaluation-train \
  --model gpt-5.6-sol --effort max --concurrency 4 \
  --ledger review-knowledge/evaluation-train/intent-ledger.jsonl \
  --manifest review-knowledge/evaluation-train/curation-manifest.json
python3 scripts/build_review_knowledge.py validate-intents \
  --source-set review-data/evaluation/corpus-split.json \
  --partition evaluation-train \
  --sources review-data/evaluation/evaluation-train-sources.jsonl \
  --ledger review-knowledge/evaluation-train/intent-ledger.jsonl
```

The runner starts one fresh ephemeral Codex session per batch. Its default
outer Bubblewrap sandbox mounts only the current batch, curation rubric,
structured-output schema, output directory, native Codex package, and a
temporary minimal `CODEX_HOME`; it does not mount the repository, raw corpus,
full source index, user home, or blind pool. Codex also runs with its read-only
sandbox, user configuration and rules disabled, and the default `apps` feature
disabled. Browser/computer features and web search are also disabled. A second
event-log gate rejects any web, browser, or MCP call and any shell command that
is not a read-only `sed` or `jq` access to the mounted rubric or batch. Only
`zsh -c` and `zsh -lc` wrappers are accepted, and every inner command segment
is parsed against the same file and operator allowlist. Only credential-free
HTTP proxy settings may cross the outer
boundary, and the tracked manifest records their digest rather than their
value. Model, effort, concurrency, batch size, prompt, rubric, schema,
executable, isolation, network, and source-set controls are frozen in that
manifest. An accepted batch is imported atomically, so retrying cannot expose a
partial semantic result. The manifest retains every failed attempt even if a
later retry succeeds.

`validate-intents` requires one and only one disposition for every source in
the immutable partition. It rejects missing, duplicated, blind-pool, or unknown
IDs; changed source locators; source-view digest drift; and every remaining
`ambiguous_pending_context` record. Permanent missing-context records remain
valid only with schema-checked endpoint, attempt, and failure evidence.

Query by exact API name and IR concept. Optional project, file-prefix, and
category filters narrow the result:

```bash
python3 scripts/query_gerrit_reviews.py \
  'stmt_dominates_stmt_p dominance helper' \
  --corpus review-data --project hgcc \
  --category reuse_redundancy --limit 10
```

The verified 2026-07-10 snapshot contains 679 complete change bundles, 8,236
published inline comments, 30,356 change-level messages, and zero export
failures. See `docs/gerrit-review-analysis.md` for sanitized conclusions.

The verified 2026-07-13 eligible context snapshot contains 859 artifacts for
2,621 merged, resolved threads and their 7,009 root/reply comments: 684 file
diffs, 98 commit-message diffs, and 77 patch-set contexts. It has zero failed or
permanently unavailable requests and zero `/CHANGE_MESSAGE` artifacts.
