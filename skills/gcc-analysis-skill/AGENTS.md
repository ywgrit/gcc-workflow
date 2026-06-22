# gcc-analysis-skill — Agent Instructions

Analyze GCC compilation performance using `-ftime-report`, dump files, and perf profiling.

## Golden Rule

**Profile → Diagnose → Plan, in that order. Never guess.**

Most compile-time problems have a single dominant cause. Don't invent hypotheses before you have the data. Match observations to the diagnosis playbook before proposing fixes.

## Workflow

### 1. Collect Data
```bash
gcc -ftime-report -O2 test.c -o test 2>ftime.txt
perf record -g gcc -O2 -c test.c -o /dev/null
```

### 2. Diagnose
Read `reference/04-diagnosis-playbook.md` — it maps specific signals to causes and fixes (7 patterns: A through G). Match your data against the patterns. Rank by magnitude.

### 3. Plan
State specific metric values. Propose the first-line fix. Estimate expected improvement.

### 4. Verify
Always measure before/after. Use `helpers/compare_ftime.py` for comparison.

## Key Reference Docs

| Doc | When to Read |
|-----|-------------|
| `reference/01-ftime-report.md` | Interpreting -ftime-report columns and thresholds |
| `reference/02-dump-files.md` | Reading tree/rtl dumps, finding patterns |
| `reference/03-perf-profiling.md` | Profiling cc1 with perf |
| `reference/04-diagnosis-playbook.md` | **Primary diagnostic tool** — Signal → Cause → Fix |
| `reference/05-pass-interaction.md` | Finding pass interaction issues |
| `reference/06-pass-insertion.md` | **Determining where to insert a new pass** — anchor-pass GIMPLE matching |

## Helpers

| Script | Purpose |
|--------|---------|
| `helpers/extract_pass_times.py` | Extract and sort pass times from -ftime-report |
| `helpers/compare_ftime.py` | Before/after -ftime-report comparison |
| `helpers/find_first_divergence.sh` | Find first pass where two dumps diverge |
| `helpers/compare_gimple_dumps.py` | Structural GIMPLE equivalence check |
