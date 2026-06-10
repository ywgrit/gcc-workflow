# By Problem

Symptom → pattern page → candidate fixes.

## ICE (Internal Compiler Error)

- [pattern-ice-diagnosis](../wiki/patterns/ice-diagnosis.md) — ICE diagnosis workflow
  - Candidate fixes: dump file inspection, GDB backtrace, pass bisection with `-fdisable-*`

## Wrong Code at Optimization

- [pattern-wrong-code-narrowing](../wiki/patterns/wrong-code-narrowing.md) — Wrong-code narrowing
  - Candidate fixes: optimization-level bisection, pass identification, dump comparison

## Unknown Failing Pass

- [pattern-pass-bisection](../wiki/patterns/pass-bisection.md) — Pass identification
  - Candidate fixes: `-fdisable-*` binary search, dump pass listing, debug counters

## Testsuite Regression

- [pattern-regression-isolation](../wiki/patterns/regression-isolation.md) — Regression isolation
  - Candidate fixes: baseline comparison, test isolation, pass identification

## Compile-Time Regression

- [pattern-compile-time-regression](../wiki/patterns/compile-time-regression.md) — Compile-time diagnosis
  - Candidate fixes: `-ftime-report` profiling, perf analysis, gate tightening
