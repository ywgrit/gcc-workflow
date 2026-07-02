---
id: pattern-compile-time-regression
title: Compile-Time Overhead Diagnosis
type: pattern
tags:
  - debug
aliases:
  - compile time overhead
  - compile-time overhead
  - compile time regression
  - -ftime-report
  - slow pass
intents:
  - diagnose compiler compile-time regression
  - find pass overhead
  - profile slow optimization pass
symptoms:
  - Compilation time increased after a change
  - Pass takes more than 5% of total compilation time
candidate_fixes:
  - technique-pass-gating
  - technique-dump-output
confidence: verified
sources:
  - gccint
related:
  - technique-pass-gating
---

## Diagnosis Flow

1. **Profile with -ftime-report**: `gcc -O2 -ftime-report test.c -o test 2>&1 | grep -E 'TOTAL|phase '`
2. **Identify slow passes**: Passes using > 5% of total time are optimization candidates
3. **Profile cc1 with perf**: `perf record gcc -O2 -c test.c; perf report`
4. **Check algorithmic complexity**: Is the pass O(n²) or worse on large functions?

## Key Commands

```bash
# Compile-time breakdown
gcc -O2 -ftime-report -c large-file.c 2>&1 | sort -t: -k2 -rn | head -20

# Perf profiling of cc1
perf record ./cc1 -O2 -fpreprocessed test.i -o /dev/null
perf report

# Memory profiling
valgrind --tool=massif ./cc1 -O2 -fpreprocessed test.i -o /dev/null
```

## Common Causes

- **No early exit**: Gate function returns true but execute() walks all BBs finding nothing to do
- **Redundant dataflow recomputation**: Recomputing dominators, SSA, or alias info that is already available
- **Excessive memory allocation**: Allocating and freeing in a hot loop
- **Iterator overhead**: Using a slow iteration pattern when a faster one exists
