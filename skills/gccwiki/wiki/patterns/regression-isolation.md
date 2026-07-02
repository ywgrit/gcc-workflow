---
id: pattern-regression-isolation
title: Testsuite Regression Isolation
type: pattern
tags:
  - testsuite
  - debug
aliases:
  - make check-gcc
  - new failure
  - compare_tests
  - regression isolation
  - isolate regression
intents:
  - isolate new testsuite regression
  - reproduce one failing GCC test
  - compare baseline and new test results
symptoms:
  - Previously passing test now fails
  - make check-gcc shows new failures
candidate_fixes:
  - pattern-pass-bisection
  - technique-debug-counter
confidence: verified
sources:
  - gccint
related:
  - convention-test-naming
  - pattern-ice-diagnosis
---

## Diagnosis Flow

1. **Identify the failing test**: `make check-gcc` output lists which tests failed
2. **Reproduce in isolation**: `./xgcc -B. -O2 gcc/testsuite/gcc.dg/pr12345.c`
3. **Check if it's a pre-existing failure**: Compare against the baseline: `contrib/compare_tests baseline.sum new.sum`
4. **Narrow the trigger**: Follow the pass-bisection pattern

## Key Commands

```bash
# Run a single test
make check-gcc RUNTESTFLAGS="dg.exp=pr12345*"

# Run a test subdirectory
make check-gcc RUNTESTFLAGS="tree-ssa.exp"

# Compare results
contrib/compare_tests /path/to/baseline.sum /path/to/new.sum

# Run with verbose output
make check-gcc RUNTESTFLAGS="dg.exp=pr12345* -v -v"
```

## Interpreting Test Results

- `PASS` → test passed
- `FAIL` → test failed (output mismatch, unexpected ICE, etc.)
- `XPASS` → test unexpectedly passed (was expected to fail)
- `XFAIL` → test expectedly failed (known bug)
- `UNSUPPORTED` → test cannot run on this target

## Common Regression Causes

- **Pass ordering change**: Moving a pass in `passes.def` can change optimization results
- **Pass logic change**: A bug fix in one pass exposes a latent bug in a later pass
- **New pass**: A new pass transforms IR in ways that break assumptions in later passes
- **Target hook change**: A target-specific change affects code generation on some architectures
