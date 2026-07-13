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
