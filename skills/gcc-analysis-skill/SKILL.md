---
name: gcc-analysis-skill
description: Use when interpreting GCC -ftime-report output, analyzing dump files, profiling cc1 with perf, or diagnosing compile-time performance issues. Do NOT use for general GCC questions — use GCCWiki for those.
argument-hint: "[natural-language-question]"
allowed-tools: "Bash Read Grep Glob"
---

# gcc-analysis-skill — GCC Compilation Performance Analysis

Analyze GCC compilation performance using `-ftime-report`, dump files, and perf profiling.

## When To Use This Skill

- Interpreting `-ftime-report` output
- Comparing dump files between compiler versions
- Profiling cc1/cc1plus with perf or callgrind
- Diagnosing compile-time regressions
- Identifying slow passes or memory-hungry passes

Do NOT use for: GIMPLE/RTL IR questions (→ GCCWiki), GCC build issues, non-GCC compilers.

## How To Query

### Path 1: -ftime-report analysis

Read `ftime-report/key-metrics.md` for:
- Column meanings and what to watch
- Quick analysis one-liners
- Cross-version comparison workflow

### Path 2: Dump file analysis

Read `dump-files/tree-dumps.md` for tree dump interpretation.
Read `dump-files/diffing-dumps.md` for comparing dumps between versions.

### Path 3: Perf profiling

Read `perf-profiling/profiling-cc1.md` for profiling cc1 with perf.

## Output Pattern

1. Cite specific metrics with values and units
2. Compare against baseline when available
3. Identify the top 3 time/memory consumers
4. Suggest actionable optimization directions
