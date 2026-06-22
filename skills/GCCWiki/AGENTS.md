# GCCWiki — Agent Instructions

This skill provides a structured knowledge base of GCC internals for compiler pass development and bug fixing.

## How to Use This Knowledge Base

### Navigation (preferred)

1. Start at `index.md` for the curated topic map
2. Jump to the appropriate query index:
   - `queries/by-ir-level.md` — find content by GIMPLE/RTL/IPA level
   - `queries/by-pass-type.md` — find pass reference pages
   - `queries/by-problem.md` — find diagnosis patterns by symptom
   - `queries/by-technique.md` — find implementation techniques
3. Follow `related:` links between wiki pages
4. Follow `sources:` links from wiki pages to Layer 1 reference material

### Script-based Search

```bash
python3 scripts/query.py "gsi_replace" --type technique --ir-level gimple
python3 scripts/get_page.py pass-ccp --follow-sources
python3 scripts/grep_wiki.py "gimple_build_assign"
```

### Quality Rules

- Prefer pages with `confidence: verified` over `source-reported` or `inferred`
- Use code examples from technique pages — they are guaranteed compilable
- Trace claims through `sources:` fields to the gccint manual

## Page Types

- **passes/** — individual GCC optimization passes (20 pages)
- **techniques/** — implementation techniques with code examples (10 pages)
- **patterns/** — problem → solution diagnosis flows (5 pages)
- **conventions/** — GCC coding standards and patch requirements (5 pages)
- **components/** — GCC subsystem overviews (16 pages)
- **migration/** — API change guides across GCC versions (3 pages)

## Tooling

- `scripts/validate.py` — validate all frontmatter before committing changes
- `scripts/generate-indices.py` — regenerate query indices after adding pages
