# GCC Pass Development — Compile-Time Optimization (Optional)

This is an **optional** follow-up to `main.md`. Only use this prompt if your pass introduces measurable compile-time overhead (>5% of total compilation time in `-ftime-report`) that you want to reduce.

## Context

You already have a correct pass implementation from the main prompt. The pass passes bootstrap and testsuite. Now the goal is to reduce its compile-time cost.

## Current State

- Pass name, IR level, and insertion position: same as defined in your `main.md` prompt.
- Baseline compile time: record from `benchmark.csv`.
- Target: reduce pass overhead to <2% of total compilation time, or explain why this is infeasible.

## Optimization Directions

Evaluate each of these in order. Stop when the target is reached or all directions are exhausted:

### 1. Gate Function Tightening

Can the pass skip entire functions where the pattern cannot possibly appear?

```c
bool gate() {
  // Example: skip if no MULT_EXPR or BIT_IOR_EXPR in function
  return optimize > 0;
}
```

Use GCCWiki: `wiki/techniques/pass-gating.md`

### 2. Early Exit Heuristics

Can the pass exit early per basic block or per statement?

- Check statement kind before attempting full pattern match
- Skip blocks with no assignments
- Skip types where the transformation is not applicable

### 3. Reduce Redundant Analysis

- Are you scanning operands the pass manager already scanned?
- Can you cache results that are recomputed?
- Are you building data structures you don't need?

### 4. Profile-Guided Hotspot Fixes

```bash
# Build cc1 with -pg, run on a representative file, analyze with gprof
# Or use perf:
perf record ~/hgcc/build/gcc/cc1 -O2 -quiet test.c
perf report
```

Use `gcc-analysis-skill` for interpreting `-ftime-report` and perf output.

## Verification

Same tiered approach as main prompt:

```bash
# Quick: measure compile time on representative files
time ~/hgcc/build/gcc/xgcc -B~/hgcc/build/gcc -O2 -c test-large.c

# Standard: compare -ftime-report before/after
~/hgcc/build/gcc/xgcc -B~/hgcc/build/gcc -O2 -c test-large.c -ftime-report 2>after.txt
diff before.txt after.txt

# Full: bootstrap + full testsuite (run once when done)
make bootstrap && make check-gcc
```

## Workflow

1. Measure baseline compile time → record in `benchmark.csv`
2. Apply one optimization direction
3. Quick tier verify (correctness + timing)
4. Record result in `benchmark.csv` and `patch-log.jsonl`
5. If target reached → done. Otherwise → try next direction.
6. If all directions exhausted without reaching target → document why in `benchmark.csv`

## Goal

Reduce pass compile-time overhead to an acceptable level (<2% of total) or produce concrete evidence explaining why further reduction is infeasible without sacrificing correctness. The agent should not silently give up — every optimization attempt should be recorded with before/after measurements.
