---
name: gcc-skill
description: Use when developing GCC passes, fixing GCC bugs, analyzing compilation performance, determining pass insertion position, comparing GIMPLE dumps, or diagnosing compile-time issues. Covers pass development methodology, bug fixing workflow, performance analysis, and GIMPLE equivalence verification.
argument-hint: "[natural-language-question]"
allowed-tools: "Bash Read Grep Glob"
---

# gcc-skill — GCC Development Skills

Methodologies for GCC pass development, bug fixing, and performance analysis.

## Pass Development

| Task | Reference |
|------|-----------|
| Pass insertion position | `reference/pass-insertion.md` — anchor-pass GIMPLE matching |
| GIMPLE equivalence | `reference/gimple-equivalence.md` — structural vs semantic |
| Writing GIMPLE passes | GCCWiki: `wiki/techniques/gsi-iteration.md`, `wiki/techniques/ssa-update.md` |

## Bug Fixing

| Task | Reference |
|------|-----------|
| Dump file analysis | `reference/dump-analysis.md` |
| Finding divergences | `helpers/find_first_divergence.sh` |

## Performance Analysis

| Task | Reference |
|------|-----------|
| `-ftime-report` interpretation | `reference/ftime-report.md` |
| Diagnosis playbook | `reference/diagnosis-playbook.md` — Signal→Cause→Fix |
| Profiling with perf | `reference/perf-profiling.md` |
| Pass interaction testing | `reference/pass-interaction.md` |

## Helpers

| Script | Purpose |
|--------|---------|
| `helpers/extract_pass_times.py` | Sort pass times from -ftime-report |
| `helpers/compare_ftime.py` | Before/after -ftime-report comparison |
| `helpers/compare_gimple_dumps.py` | Structural GIMPLE equivalence check |
| `helpers/find_first_divergence.sh` | Find first pass where dumps diverge |
