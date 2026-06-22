# GCC Pass Development

Develop a new GCC optimization pass.

## Task

- **Pass name**: `tree-canon` (example seed — replace with your actual pass)
- **IR level**: GIMPLE (tree SSA)
- **Transformation**: `x * 2` → `x + x` (integral type, constant exactly 2. Example seed — replace with your actual patterns)

## Before Implementing

1. **Determine insertion position** — use `gcc-analysis-skill`: `reference/06-pass-insertion.md`. Never hardcode.
2. **Check existing coverage** — verify the pattern is not already handled by `match.pd` or existing passes.
3. **Study similar passes** — read their GCCWiki pages (`wiki/passes/`) and source files.
4. **Research how to write GIMPLE passes** — GCCWiki: `wiki/techniques/gsi-iteration.md`, `wiki/techniques/ssa-update.md`, `wiki/components/passes.md`.
5. **Write `docs/draft.md`** — design, implementation plan, open questions.
6. Run `/humanize:gen-plan`.

## Verification

Follow tiered verification (see AGENTS.md for details):
- **Quick** (every change): compile single file + run + check dump
- **Standard** (when stable): relevant testsuite subset
- **Full** (final only): bootstrap + full testsuite + aarch64 smoke test

Record measurements in `benchmark.csv` and patches in `patch-log.jsonl`.
