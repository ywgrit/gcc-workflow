# Hygon Gerrit Review Mining Design

**Date:** 2026-07-10
**Status:** Implemented; storage policy revised by explicit user direction
**Scope:** `hgcc` and `hgcc-plugin`

## Goal

Build a private, reproducible corpus of every published review comment visible
to the current Gerrit account for `hgcc` and `hgcc-plugin`, analyze the corpus
into evidence-backed review guidance, and make that guidance mandatory during
GCC Workflow Agents review rounds.

The implementation must improve detection of redundant interfaces and missed
reuse opportunities without treating historical comments as proof about the
current source tree.

## Observed Corpus Size

The Gerrit 3.9.5 REST API reported the following visible changes on 2026-07-10:

| Project | Changes | Changes with inline comments | Reported inline comments |
|---|---:|---:|---:|
| `hgcc` | 476 | 267 | 5,270 |
| `hgcc-plugin` | 203 | 90 | 2,966 |
| **Total** | **679** | **357** | **8,236** |

Patch-level review messages are additional to the inline-comment count. The
export must therefore be resumable, rate limited, and independently verifiable.

## Security Boundary

Raw Gerrit data is company-internal. It can include source excerpts, names,
email addresses, usernames, Jira links, and review discussions.

- Version all raw and normalized review data under `review-data/` so corpus
  revisions are reproducible through Git.
- Never persist browser cookies, HTTP passwords, or authorization headers.
- Obtain the current Gerrit cookie from OpenCLI/Chrome in memory, or accept it
  through a short-lived environment variable.
- The plain-text corpus includes verbatim comments, identities, Jira URLs, and
  internal source excerpts. The configured GitHub remote is public, so corpus
  commits require a separate explicit authorization before any push.
- Keep narrative guidance sanitized even though the source corpus is versioned.
- Keep Hygon-specific rules separate from generally verified GCC conventions.

"All comments" means all published comments and review messages visible to the
authenticated account. Deleted comments, other users' drafts, and changes that
the account cannot see are outside the API's observable boundary.

## Architecture

### 1. Exporter

`scripts/export_gerrit_reviews.py` will use the Gerrit REST API with standard
library HTTP clients. A small shell wrapper will obtain the Chrome login cookie
through the already installed OpenCLI bridge and pass it only in the child
process environment.

The exporter will:

1. Page through exact `project:hgcc` and `project:hgcc-plugin` queries.
2. Fetch change detail with all revisions and change messages.
3. Fetch published inline comments and robot comments.
4. Write one atomic JSON bundle per change.
5. Record an export manifest with expected changes, successes, failures,
   endpoint counts, and timestamps.
6. Skip unchanged complete bundles on resume and refetch changed changes.
7. Retry rate limits and transient server errors with bounded backoff.

The one-change-per-file layout limits failure blast radius and allows a stopped
export to resume without repeating completed requests.

### 2. Normalizer and Analyzer

`scripts/analyze_gerrit_reviews.py` will flatten bundles into comment and
thread records while preserving provenance:

- project, change number, status, subject, branch, and patch set;
- file, line/range, comment ID, parent comment ID, and resolution state;
- root comment, replies, and final thread disposition;
- human, robot, patch-level, acknowledgement, and substantive-review signals.

Raw records remain immutable. The analyzer writes derived JSONL and aggregate
JSON under `review-data/derived/`.

Substantive root comments are assigned transparent multi-label categories:

- reuse and redundant interface;
- correctness and GCC IR legality;
- pass placement and architectural scope;
- tests and coverage;
- performance and cost models;
- style, naming, comments, and formatting;
- commit message, documentation, and patch decomposition;
- uncategorized for later human inspection.

Replies such as "done", Jira-only messages, and automated votes remain in the
corpus but do not become review rules.

### 3. Review Corpus Query

`scripts/query_gerrit_reviews.py` will provide local, read-only retrieval over
normalized comments. It will support query text plus project, file prefix, and
category filters. Results will include the historical comment, its thread
outcome, and Gerrit provenance.

This query is a source of hypotheses. A reviewer must verify every retrieved
suggestion against the current checkout before reporting a finding.

### 4. Agent Review Contract

Add a GCC review playbook and wire it into `gcc-skill`. Every GCC/Hygon review
round must:

1. Establish the correct review base and task-only diff.
2. Inventory new or visibility-expanded functions, methods, macros, options,
   parameters, passes, and hooks.
3. Search the current tree for existing APIs, helpers, transformations, and
   callers.
4. Query task-relevant GCCWiki pages and the local Gerrit review corpus.
5. Check GCC IR legality, pass interaction, tests, performance, and style.
6. Report only findings backed by current file/line evidence.

Every new interface requires a novelty record:

| New interface | Current callers | Existing candidates searched | Why reuse is insufficient |
|---|---|---|---|

A review without this evidence is incomplete. Particular suspicion applies to
single-caller wrappers, parameters with one constant value at all call sites,
logic duplicating an existing helper, transformations already covered by an
existing pass or `match.pd`, and target hooks expressible through an existing
hook or cost model.

## Knowledge Promotion

Historical comments are not automatically inserted into GCCWiki. A candidate
rule can be promoted only when at least one of these is true:

- it recurs across independent changes;
- later patch sets demonstrate that reviewers and authors adopted it;
- current GCC source or authoritative GCC documentation verifies it.

General GCC rules belong in GCCWiki. Hygon-only practices belong in the local
review playbook or a private overlay. Conflicting or obsolete comments remain
searchable evidence but are explicitly marked non-authoritative.

## Evaluation

Build a historical replay set from commented patch sets. Hide the real review
thread, run the agent on the pre-comment patch, and compare its findings with
substantive accepted root comments.

Track at least:

- reuse/redundant-interface recall;
- correctness/legality recall;
- actionable findings per change;
- unsupported findings per change;
- checklist-only versus retrieval-only versus hybrid performance.

Use a chronological holdout so rules mined from newer reviews cannot leak into
older replay labels. Establish the baseline before setting a numeric promotion
threshold.

## Failure Handling

- Authentication failure stops immediately without writing partial secrets.
- A failed change remains in the manifest and is retried on resume.
- JSON is written to a temporary file and atomically renamed only after all
  required endpoints for that change succeed.
- Validation reports missing changes and endpoint/count mismatches rather than
  silently treating a partial export as complete.
- Analyzer errors identify the source bundle and continue only when the error
  cannot invalidate aggregate completeness.

## Non-Goals

- Fine-tuning a model in the first version.
- Publishing or replying to Gerrit reviews.
- Exporting projects other than `hgcc` and `hgcc-plugin`.
- Treating comment frequency as correctness.
- Automatically pushing or otherwise publishing the internal corpus.
