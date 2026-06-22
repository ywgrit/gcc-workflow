# GCC Pass Development

Develop a new GCC optimization pass. The user will describe their specific pass requirements conversationally. This document defines the workflow structure and standards.

## Task Definition

The user will specify:
- Pass name
- IR level (GIMPLE, RTL, IPA)
- Transformation patterns to match and replace
- Test cases or benchmark programs

## Workflow

1. **Determine insertion position** — use `gcc-analysis-skill` for anchor-pass GIMPLE matching. Never hardcode.
2. **Check existing coverage** — verify the pattern is not already handled by `match.pd` or existing passes.
3. **Study similar passes** — use GCCWiki to find and read relevant pass pages.
4. **Research implementation techniques** — use GCCWiki (start at `index.md`).
5. **Write `docs/draft.md`** — design, implementation plan, open questions.
6. **Implement** — following the plan, verify at each tier.
7. **Record** — `patch-log.jsonl` (DAG), `benchmark.csv` (compile times).

## Verification

Tiered (never skip):
- **Quick** (every change): compile + run + check dump
- **Standard** (when stable): testsuite subset
- **Full** (final only): bootstrap + full testsuite + aarch64 smoke

## Standards

- Follow GCC coding conventions (see GCCWiki conventions)
- Include proper changelog entry
- No new warnings with `-Wall -Wextra`
- If compile-time overhead exceeds 5%, use `optimize.md`
