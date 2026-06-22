# GCC Pass Development — Compile-Time Optimization

Reduce compile-time overhead. Only use when pass >5% total time.

## Context

You have a correct pass from `main.md`. Record its overhead from `benchmark.csv`.

## Diagnosis

Use `gcc-analysis-skill` to find the bottleneck:
- Profile with `-ftime-report` and `perf`
- Match against the diagnosis playbook
- Use helpers to quantify

## Optimization Directions (try in order)

1. **Gate tightening** — skip when pass can't apply → GCCWiki techniques
2. **Early exit** — skip BBs without relevant statement kinds
3. **Reduce redundant analysis** — check for recomputed results
4. **Perf hotspots** — `gcc-analysis-skill` for profiling methodology

## Verify

Measure before/after. Record in `benchmark.csv`. Stop when overhead <2% or all directions exhausted.
