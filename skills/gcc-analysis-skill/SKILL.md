---
name: gcc-analysis-skill
description: Use when interpreting GCC -ftime-report output, analyzing dump files, profiling cc1 with perf, diagnosing compile-time performance issues, or comparing compilation performance between versions. Do NOT use for general GCC questions — use GCCWiki for those.
argument-hint: "[natural-language-question]"
allowed-tools: "Bash Read Grep Glob"
---

# gcc-analysis-skill — GCC Compilation Performance Analysis

Analyze GCC compilation performance using `-ftime-report`, dump files, and perf profiling.

## Golden Rule

**Profile → Diagnose → Plan, in that order. Never guess.**

Most compile-time problems have a single dominant cause that `-ftime-report` or `perf` can tell you in 30 seconds. Don't invent hypotheses before you have the data. Don't start optimizing before you've matched the observed pattern to a known diagnosis. Don't write a wall of suggestions — rank them by evidence and expected impact.

## When To Use This Skill

- Interpreting `-ftime-report` output
- Comparing dump files between compiler versions
- Profiling cc1/cc1plus with perf
- Diagnosing compile-time regressions
- Identifying slow passes or memory-hungry passes
- Verifying that optimizations actually improved performance

Do NOT use for: GIMPLE/RTL IR questions (→ GCCWiki), GCC build issues, non-GCC compilers.

## Structured Workflow

### Step 1: Collect Data

```bash
# Always start with -ftime-report
gcc -ftime-report -O2 test.c -o test 2>ftime.txt

# For deeper analysis, profile with perf
perf record -g gcc -O2 -c test.c -o /dev/null
perf report --stdio | head -40
```

See [`reference/01-ftime-report.md`](reference/01-ftime-report.md) and [`reference/03-perf-profiling.md`](reference/03-perf-profiling.md).

### Step 2: Diagnose

Match what you see against the diagnosis playbook:

1. Read [`reference/04-diagnosis-playbook.md`](reference/04-diagnosis-playbook.md)
2. Find the pattern(s) that match your data
3. Rank by magnitude — fix the biggest one first

Use helpers to extract and compare data:
```bash
python3 helpers/extract_pass_times.py ftime.txt
python3 helpers/compare_ftime.py before.txt after.txt
```

### Step 3: Plan

For each diagnosis:
1. State the specific metric values that back your conclusion
2. Propose the first-line fix from the playbook
3. Estimate expected improvement
4. Plan how to verify (before/after measurement)

### Step 4: Verify

```bash
# Before
gcc -ftime-report -O2 test.c -o /dev/null 2>before.txt

# Apply your optimization

# After
gcc -ftime-report -O2 test.c -o /dev/null 2>after.txt

# Compare
python3 helpers/compare_ftime.py before.txt after.txt
```

## Reference Docs

| File | Purpose |
|------|---------|
| [`reference/01-ftime-report.md`](reference/01-ftime-report.md) | `-ftime-report` column meanings, quick analysis, what's "bad" |
| [`reference/02-dump-files.md`](reference/02-dump-files.md) | Tree/rtl dump interpretation, finding divergences |
| [`reference/03-perf-profiling.md`](reference/03-perf-profiling.md) | Profiling cc1 with perf, flame graphs, callgrind |
| [`reference/04-diagnosis-playbook.md`](reference/04-diagnosis-playbook.md) | **Read this first when diagnosing.** Signal → cause → fix playbook |
| [`reference/05-pass-interaction.md`](reference/05-pass-interaction.md) | `-fdisable-*` systematic testing matrix |
| [`reference/06-pass-insertion.md`](reference/06-pass-insertion.md) | **Determining where to insert a new pass** — anchor-pass GIMPLE matching |

## Helpers

| File | Purpose |
|------|---------|
| [`helpers/extract_pass_times.py`](helpers/extract_pass_times.py) | Extract pass times from `-ftime-report`, sort by overhead |
| [`helpers/compare_ftime.py`](helpers/compare_ftime.py) | Compare two `-ftime-report` outputs, highlight differences |
| [`helpers/find_first_divergence.sh`](helpers/find_first_divergence.sh) | Find the first pass where dump files diverge |
| [`helpers/compare_gimple_dumps.py`](helpers/compare_gimple_dumps.py) | Compare two GIMPLE dumps for structural equivalence |

## Output Pattern

When answering:
1. **Cite specific metrics** with values and units (not "it seems slow" — "the pass takes 3.2s, 8.4% of total")
2. **Match to playbook patterns** by name (Pattern A, Pattern B, etc.)
3. **Rank by magnitude** — fix the biggest one first
4. **Propose concrete fix** with code sketch
5. **Require before/after verification** — never claim improvement without measurements
