# GCCWiki

Structured knowledge base of GCC internals. Three layers: sources → wiki → queries.

**Start at `index.md`** for the curated topic map, or use scripts:

```bash
python3 scripts/query.py "gsi_replace" --type technique
python3 scripts/get_page.py pass-ccp --follow-sources
```

**Prefer `confidence: verified` pages.** Follow `sources:` to Layer 1 for gccint manual evidence. Follow `related:` to discover connected pages.

Wiki: 60 pages. See `index.md` for full catalog. Run `scripts/validate.py` before committing changes.
