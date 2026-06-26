---
name: gccwiki
description: Use when researching GCC internals for GCC pass development, bug triage, GIMPLE/RTL/IPA IR, pass manager behavior, GCC APIs, optimization legality, dump analysis, or GCC conventions.
---

# GCCWiki — GCC Internals Knowledge Base

GCCWiki is a structured GCC internals reference. Use it as evidence, not as a
prompt template.

## Navigation

Start with `index.md`, then choose the first query index that matches the task:

| Task | First file |
|---|---|
| Design a GIMPLE, RTL, or IPA pass | `queries/by-ir-level.md` |
| Study nearby or existing passes | `queries/by-pass-type.md` |
| Diagnose ICE, wrong-code, or regression symptoms | `queries/by-problem.md` |
| Find API or debugging technique guidance | `queries/by-technique.md` |

After opening a wiki page, follow its `related:` pages when they affect the
task and follow its `sources:` pages when a claim needs manual evidence.

Use `scripts/query.py` when the right page is not obvious:

```bash
python3 skills/gccwiki/scripts/query.py "GIMPLE statement iterator" --compact
python3 skills/gccwiki/scripts/query.py "pass insertion" --compact
python3 skills/gccwiki/scripts/query.py --type pass --ir-level gimple --compact
```

## Fast Paths

For GIMPLE pass design, read these pages before drafting implementation work:

- `wiki/techniques/match-pd.md`
- the closest existing pass page, such as `wiki/passes/forwprop.md`
- `wiki/techniques/gsi-iteration.md`
- `wiki/techniques/ssa-update.md`
- `wiki/components/passes.md`
- `wiki/components/testsuite.md`
- `wiki/conventions/test-naming.md`
- `wiki/conventions/changelog.md`

For pass placement, use `wiki/components/passes.md`, then use `gcc-skill` and
read `reference/pass-insertion.md`.

For GCC bug triage, start from `queries/by-problem.md`, then include
`wiki/patterns/pass-bisection.md` and `wiki/techniques/dump-output.md` when
pass isolation or dump comparison is involved.

## Pass-Design Retrieval Rules

For GCC pass design, gather evidence in this order:

1. Check existing coverage before proposing a new pass: read
   `wiki/techniques/match-pd.md`, relevant pass pages such as
   `wiki/passes/forwprop.md`, and nearby component pages.
2. For GIMPLE transformations, read `wiki/techniques/gsi-iteration.md` and
   `wiki/techniques/ssa-update.md` before choosing replacement and SSA-update
   APIs.
3. For pass placement, read `wiki/components/passes.md`, then use
   `gcc-skill` for anchor-pass dump methodology.
4. For tests and upstream expectations, read `wiki/components/testsuite.md`,
   `wiki/conventions/test-naming.md`, and `wiki/conventions/changelog.md`.

## Bug-Triage Retrieval Rules

For GCC bug triage, start from `queries/by-problem.md`. Follow the matching
pattern page first, then load component or technique pages named by that
pattern. For pass bisection, include `wiki/patterns/pass-bisection.md` and
`wiki/techniques/dump-output.md`.

## Output Rules

- Cite page IDs such as `technique-gsi-iteration`, `technique-ssa-update`, and
  `pass-forwprop`; do not cite only filenames.
- Prefer `confidence: verified` pages. If using inferred guidance, say it is
  inferred from the cited pages.
- Preserve concrete GCC evidence in `docs/draft.md`, `docs/triage.md`, and
  Humanize plans without requiring a fixed section title:
  - GCCWiki page IDs and paths read
  - gcc-skill references read
  - pass insertion or bug-isolation evidence
  - dump and testsuite strategy
- For work that will continue in Humanize RLCR, include a concise context
  refresh list naming the GCCWiki pages and gcc-skill references that should be
  re-opened at the start of every later implementation or review round. Do not
  describe this as a one-time setup step; later round summaries should name the
  refreshed page IDs and paths.
- Do not answer from memory when a GCCWiki page covers the topic; read the page.
