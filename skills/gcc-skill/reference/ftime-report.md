# Key Metrics in -ftime-report

## Quick Analysis

```bash
# Compile with time report
gcc -ftime-report -O2 test.c -o test 2>&1 | tee ftime.txt

# Sort passes by wall time (descending)
grep 'Execution' ftime.txt | sort -t':' -k2 -rn | head -20

# Show only passes taking >1% of total
awk '/TOTAL/ {total=$3} /Execution/ {if ($2/total > 0.01) print}' ftime.txt
```

## Columns

| Column | Meaning | What to Watch |
|--------|---------|---------------|
| `phase name` | Which pass or compiler phase | e.g., `tree SSA incremental`, `expand`, `integrate` |
| `usertime` | CPU seconds (user mode) | Primary metric for compute-bound passes |
| `sys time` | CPU seconds (kernel mode) | High → I/O or page faults |
| `wall time` | Elapsed real time | Includes I/O wait |
| `mem (ggc)` | Garbage-collected memory in kB | Spikes → excessive IR allocation |
| `overhead` | % of total compilation time | Passes >5% are optimization candidates |

## What's "Bad"

- **Any pass >5% of total time**: optimization candidate. Most passes should be <2%.
- **GGC memory spike**: if a single pass allocates >50% of total GGC memory, it may be creating too many temporary trees.
- **Wall time >> CPU time**: the pass may be I/O bound (unusual for GIMPLE passes, common for LTO streaming).

## Cross-Version Comparison

```bash
# Before change
gcc-old -O2 -ftime-report test.c -o /dev/null 2>before.txt

# After change
gcc-new -O2 -ftime-report test.c -o /dev/null 2>after.txt

# Compare pass times
diff -u <(grep 'Execution' before.txt | sort) \
        <(grep 'Execution' after.txt | sort)
```

## Common Patterns

| Symptom | Likely Cause |
|---------|-------------|
| `tree SSA incremental` takes >10% | Your pass is triggering full SSA updates; use `update_stmt()` instead of `TODO_update_ssa` |
| `expand` time increased | Your pass creates complex RTL patterns; simplify GIMPLE before expand |
| `integrate` time increased | Your pass creates large functions that inline poorly |
| `dfinish` time high | Your pass invalidates dataflow too often |
