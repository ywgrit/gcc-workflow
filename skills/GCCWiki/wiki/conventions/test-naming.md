---
id: convention-test-naming
title: GCC Testsuite Naming and Directives
type: convention
convention_type: test-naming
tags:
  - testsuite
confidence: verified
sources:
  - gccint-testsuite
related:
  - convention-changelog
  - pattern-regression-isolation
---

## Test File Naming

| Directory | Purpose |
|---|---|
| `gcc.dg/tree-ssa/` | GIMPLE pass tests (scan-tree-dump) |
| `gcc.dg/rtl/` | RTL pass tests |
| `gcc.c-torture/execute/` | Runtime correctness tests |
| `gcc.dg/torture/` | Tests at multiple optimization levels |
| `g++.dg/` | C++ specific tests |

## Naming Convention

- `gcc.dg/tree-ssa/<passname>-<number>.c` for GIMPLE pass tests
- `gcc.c-torture/execute/pr<NUMBER>.c` for bug fix runtime tests

## DejaGnu Directives

```c
/* { dg-do compile } */       // Compile-only test
/* { dg-do run } */           // Compile and run
/* { dg-options "-O2" } */    // Specific options
/* { dg-require-effective-target int32plus } */  // Target requirement

// Positive: transformation expected
/* { dg-final { scan-tree-dump "x << 1" "optimized" } } */

// Negative: transformation NOT expected
/* { dg-final { scan-tree-dump-not "x \\* 2" "original" } } */
```

## Runtime Tests

```c
/* { dg-do run } */
/* { dg-options "-O2" } */

int main() {
    if (some_condition_that_should_be_true())
        __builtin_abort ();  // Test fails if this is reached
    return 0;
}
```

## Common Patterns

- Positive tests verify the optimization fires
- Negative tests verify the optimization does NOT fire when it shouldn't
- Runtime tests verify the compiled program produces correct output
