# Gerrit Review Corpus

This repository can build a private local corpus for `hgcc` and `hgcc-plugin`.
The observable scope is all published comments visible to the authenticated account.
Deleted comments, other users' drafts, and inaccessible changes cannot be exported.

## Security Boundary

Everything below `review-data/` is internal and must never be committed. Raw
bundles can contain source excerpts, reviewer names, email addresses, usernames,
Jira links, and discussion text. The directory is ignored by git and is not a
source for repository-facing documentation without manual sanitization.

Authentication comes from an existing Chrome login through OpenCLI or from the
short-lived `GERRIT_COOKIE` environment variable. Cookies and authorization
headers must never be written to logs, manifests, exceptions, or data files.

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

## Sanitized Outputs

Repository-facing analysis may contain aggregate counts and paraphrased rules.
It must not contain verbatim internal comments, identities, Jira URLs, browser
cookies, or internal source excerpts. Historical review guidance remains a
hypothesis until a reviewer verifies it against the current checkout.
