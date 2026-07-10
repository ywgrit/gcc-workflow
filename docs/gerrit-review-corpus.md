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

## Sanitized Guidance

Narrative analysis and agent review findings contain aggregate counts,
paraphrased rules, and Gerrit provenance rather than repeating private text or
identities. The explicitly versioned raw corpus is the source-of-record
exception. Historical review guidance remains a hypothesis until a reviewer
verifies it against the current checkout.

## Git Snapshot Policy

- Commit `export-manifest.json`, all `raw/<project>/<change>.json` bundles, and
  regenerated `derived/analysis.json`, `comments.jsonl`, `threads.jsonl`, and
  `replay.jsonl` together.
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
