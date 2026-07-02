---
name: gccwiki
description: "Use when working on GCC/compiler internals: GCC pass development, gcc/llvm bug triage, GIMPLE/RTL/IPA IR, pass manager behavior, gcc/llvm internal APIs, optimization legality, dump analysis, testsuite conventions, and compiler implementation evidence. Do not use for generic programming, non-compiler questions, product/workflow discussion, or unrelated software engineering tasks."
---

# GCCWiki — GCC Internals Knowledge Base

Use GCCWiki as evidence for GCC internals work. Do not answer implementation
details from memory when a GCCWiki page covers the topic.

## When To Use This Skill

Trigger this skill when the user asks about:

- **gcc/llvm pass development**
- **gcc/llvm bug triage/fix**
- **compiler internal knowledge such as GIMPLE/RTL/IPA IR**
- **pass manager behavior**
- **gcc/llvm internal APIs**
- **optimization legality**
- **dump analysis**
- **testsuite conventions**
- **gcc/llvm implementation evidence**

Do NOT use this skill for:

- generic programming
- non-compiler questions, product/workflow discussion, or unrelated software engineering tasks.

## Runtime Root

GCCWiki is installed as a Codex skill. 

```bash
GCCWIKI="${CODEX_HOME:-$HOME/.codex}/skills/gccwiki"
```

Use `$GCCWIKI` for all pages and scripts below.

## Retrieval Model

GCCWiki retrieval is agent-led and tool-assisted. It uses same-level retrieval
paths instead of a strict pipeline:

- navigation pages provide route-based candidates;
- `query.py` provides ranked natural-language candidates;
- `grep_wiki.py` provides exact symbol/API candidates;
- `get_page.py` reads selected page bodies. 

Use more than one path for non-trivial compiler questions, then merge the
candidate pages and read selected pages before answering. Compare page meaning,
then follow `related:` and `sources:` when relevant.

Do not read the whole wiki by default. Use navigation pages and scripts to keep
context focused.

Do not reduce retrieval to `query.py -> answer`. `query.py` returns candidates,
not enough evidence for implementation guidance.

## How To Retrieve

GCCWiki has several same-level retrieval paths. navigation, query.py, and grep_wiki.py are candidate sources. `get_page.py` is the evidence reader.

### Path 1: Navigation indices

Use navigation when the task type is clear and you need a route through the
wiki. Start with:


```bash
sed -n '1,220p' "$GCCWIKI/index.md"
```

Then read the relevant navigation index:

| Task | Navigation file |
|---|---|
| Design a GIMPLE, RTL, or IPA pass | `$GCCWIKI/queries/by-ir-level.md` |
| Study nearby or existing passes | `$GCCWIKI/queries/by-pass-type.md` |
| Diagnose ICE, wrong-code, or regression symptoms | `$GCCWIKI/queries/by-problem.md` |
| Find APIs, dumps, testsuite, or implementation techniques | `$GCCWIKI/queries/by-technique.md` |

### Path 2: Unified search with `query.py`

Use `query.py` as a standard retrieval signal for natural-language and keyword
lookup. For non-trivial compiler questions, run it even when navigation already
found likely pages.

```bash
python3 "$GCCWIKI/scripts/query.py" "gcc pass type" --compact --limit 10
python3 "$GCCWIKI/scripts/query.py" "how to update SSA after changing GIMPLE" --compact --limit 10
python3 "$GCCWIKI/scripts/query.py" "where do I register a pass" --compact --limit 10
python3 "$GCCWIKI/scripts/query.py" --tag ssa --type technique --compact --limit 10
python3 "$GCCWIKI/scripts/query.py" --ir-level gimple --type pass --compact --limit 10
python3 "$GCCWIKI/scripts/query.py" --confidence verified --paths-only
```

`query.py` scans all wiki pages locally, filters, scores, and prints candidate page
IDs/metadata. It searches `wiki/**/*.md` pages only; it does not search
`sources/` 

Filters:

- `--tag TAG`: keep pages whose `tags:` contains `TAG`.
- `--type TYPE`: keep pages by frontmatter type, such as `pass`, `technique`,
  `pattern`, `convention`, or `component`.
- `--ir-level LEVEL`: keep pages for `gimple`, `rtl`, or `ipa`.
- `--confidence LEVEL`: keep pages with `verified`, `source-reported`, or
  `inferred` confidence.

Output controls:

- `--limit N`: cap the number of candidate pages.
- `--compact`: compact output prints one candidate per line.
- `--paths-only`: `--paths-only` prints only wiki-relative paths.

`query.py` output is a ranked candidate list. full output includes id, type, ir_level, confidence, tags, related, sources, and file. Compact output includes page id, title, type, and IR level. Use the returned ids or paths with `get_page.py` before answering implementation details.

### Path 3: Exact text search with `grep_wiki.py`

Use `grep_wiki.py` as an additional retrieval signal when the question contains
a concrete GCC API, macro, dump flag, testsuite directive, pass name, source
identifier, or other exact string.

```bash
python3 "$GCCWIKI/scripts/grep_wiki.py" "update_stmt" --only wiki
python3 "$GCCWIKI/scripts/grep_wiki.py" "gsi_replace" --only wiki
python3 "$GCCWIKI/scripts/grep_wiki.py" "scan-tree-dump" --only wiki
python3 "$GCCWIKI/scripts/grep_wiki.py" "TODO_update_ssa" --only wiki
```

`grep_wiki.py` prints matching files, line numbers, and short line snippets. It
does not rank pages and does not replace reading the relevant page.
`grep_wiki.py` output is exact-match evidence for locating pages. grep output prints matching files, line numbers, and matching line snippets. grep output is not semantic ranking; use it to find where an API, macro, pass name, dump flag, or directive appears, then read the relevant page with `get_page.py`.

### Path 4: Fetch selected pages with `get_page.py`

Use `get_page.py` after Path 1, Path 2, or Path 3 identifies candidate pages.

```bash
python3 "$GCCWIKI/scripts/get_page.py" component-passes
python3 "$GCCWIKI/scripts/get_page.py" technique-ssa-update
python3 "$GCCWIKI/scripts/get_page.py" technique-ssa-update --follow-sources
```

Read selected page bodies before answering. Only get_page.py output or direct file reads count as evidence. Use `--follow-sources` when a claim needs source evidence.

## Candidate Merge Policy

For non-trivial questions:

1. Collect navigation candidates from Path 1.
2. Collect ranked candidates from Path 2.
3. If exact strings appear, collect exact-hit candidates from Path 3.
4. Merge and deduplicate candidates.
5. Prioritize pages in this order:
   - pages found by both navigation and `query.py`;
   - exact `grep_wiki.py` hits for symbols in the user question;
   - navigation-only pages needed to preserve the route;
   - query-only pages that may fill gaps.
6. Read a bounded set with Path 4 before answering.

Default reading budget: 10-15 primary pages and at most 10-15 secondary pages. Read
more only when `related:` or `sources:` is needed to answer accurately.

## Common Fast Paths

For GIMPLE pass design, read these page IDs before drafting:
`technique-match-pd`, `pass-forwprop`, `technique-gsi-iteration`,
`technique-ssa-update`, `component-passes`, `component-testsuite`,
`convention-test-naming`, and `convention-changelog`.

```bash
python3 "$GCCWIKI/scripts/get_page.py" technique-match-pd
python3 "$GCCWIKI/scripts/get_page.py" pass-forwprop
python3 "$GCCWIKI/scripts/get_page.py" technique-gsi-iteration
python3 "$GCCWIKI/scripts/get_page.py" technique-ssa-update
python3 "$GCCWIKI/scripts/get_page.py" component-passes
python3 "$GCCWIKI/scripts/get_page.py" component-testsuite
python3 "$GCCWIKI/scripts/get_page.py" convention-test-naming
python3 "$GCCWIKI/scripts/get_page.py" convention-changelog
```

For pass placement, read `component-passes`, then use `gcc-skill` and read its
pass insertion reference.

For bug triage, start from `$GCCWIKI/queries/by-problem.md`; for pass isolation
include `pattern-pass-bisection` and `technique-dump-output`.

## Retrieval Examples

- `gcc pass type`: read `index.md` and `queries/by-pass-type.md`, run
  `query.py "gcc pass type"`, merge candidates, then read `component-passes`.
- `update_stmt when changing operands`: read `queries/by-technique.md`, run
  `query.py` for SSA update, run `grep_wiki.py "update_stmt"`, then read
  `technique-ssa-update`.
- `scan-tree-dump directive`: read `queries/by-technique.md`, run `query.py`
  for testsuite directives, run `grep_wiki.py "scan-tree-dump"`, then read
  `convention-test-naming` and `component-testsuite`.
- `write a GIMPLE pass`: use the fast path instead of relying only on query.

## Output Rules

- Cite page IDs and paths, not only filenames.
- Prefer `confidence: verified` pages.
- If using inferred guidance, say it is inferred from the cited pages.
- For `docs/draft.md`, `docs/triage.md`, and Humanize handoff, record:
  - GCCWiki page IDs and paths read;
  - gcc-skill references read;
  - pass insertion or bug-isolation evidence;
  - dump and testsuite strategy;
  - the GCCWiki/gcc-skill pages that later Humanize rounds must re-open.
- Later implementation/review rounds should re-open task-relevant GCCWiki pages;
  do not treat GCC internals context as a one-time setup step.
