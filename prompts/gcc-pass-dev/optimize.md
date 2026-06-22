# GCC Pass Development — Compile-Time Optimization

Reduce compile-time overhead of an existing pass. Only use this when the pass takes >5% of total compile time.

## Context

You have a correct pass from `main.md`. Record its current overhead from `benchmark.csv`.

## Diagnosis

Use `gcc-analysis-skill` to find the bottleneck:
1. Run `-ftime-report` → `reference/01-ftime-report.md`
2. Match against diagnosis patterns → `reference/04-diagnosis-playbook.md`
3. Use `helpers/extract_pass_times.py` to quantify

## Optimization Directions (try in order)

1. **Gate tightening** — can the pass skip more often? → GCCWiki: `wiki/techniques/pass-gating.md`
2. **Early exit** — skip BBs without relevant statement kinds
3. **Reduce redundant analysis** — check for recomputed results
4. **Perf hotspots** → `reference/03-perf-profiling.md`

## Verify

Measure before/after with `helpers/compare_ftime.py`. Record in `benchmark.csv`. Stop when overhead <2% or all directions exhausted with evidence.
