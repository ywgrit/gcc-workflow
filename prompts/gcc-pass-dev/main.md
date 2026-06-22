# GCC Pass Development

Develop a new GCC optimization pass.

## Task

- **Pass name**: `tree-canon` (example seed — replace with your actual pass)
- **IR level**: GIMPLE (tree SSA)
- **Transformation**: `x * 2` → `x + x` (integral type, constant exactly 2. Example seed — replace with your actual patterns)

## Before Implementing

1. **Determine insertion position** — use `gcc-analysis-skill` for anchor-pass GIMPLE matching. Never hardcode.
2. **Check existing coverage** — verify the pattern is not already handled by `match.pd` or existing passes.
3. **Study similar passes** — use GCCWiki to find and read relevant pass pages.
4. **Research how to write passes at this IR level** — use GCCWiki (start at `index.md`).
5. **Write `docs/draft.md`** — design, implementation plan, open questions.
6. Run `/humanize:gen-plan`.

## Verification

Follow tiered verification (see AGENTS.md):
- **Quick** (every change): compile + run + check dump
- **Standard** (when stable): testsuite subset
- **Full** (final only): bootstrap + full testsuite + aarch64 smoke

Record in `benchmark.csv` and `patch-log.jsonl`.
