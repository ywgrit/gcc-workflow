# GCC Bug Fix — Triage & Diagnose

Diagnose a GCC bug. The user will describe the bug conversationally. This document defines the triage structure. **Do NOT modify code in this phase.**

## Workflow

1. **Reproduce** on GCC trunk. Validate oracle: confirm compiler bug (not UB — check with `-fsanitize=undefined`).
2. **Identify failing pass** — `-fdisable-*` binary search. Use GCCWiki patterns.
3. **Create minimal reproducer** — ≤50 lines, single function. Use `creduce-skill`.
4. **Root cause analysis** — GDB, dump comparison. Use `gcc-analysis-skill`.
5. **Write `docs/triage.md`** — symptom, failing pass, root cause, reproducer, conceptual fix direction.

## Deliverable

`docs/triage.md` — serves as input to `fix.md`. No code changes in this phase.
