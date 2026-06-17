---
id: component-testsuite
title: DejaGnu Testsuite Infrastructure
type: component
tags:
  - testsuite
  - test-naming
confidence: verified
sources:
  - gccint-pass-manager
  - source-testsuite
related:
  - convention-test-naming
  - convention-patch-format
  - convention-review-checklist
---

## Overview

GCC uses DejaGnu as its testsuite framework. Tests are organized under `gcc/testsuite/`
with per-language and per-feature subdirectories.

## Test Directory Structure

| Directory | Purpose |
|-----------|---------|
| `gcc/testsuite/gcc.c-torture/` | C compile/execute torture tests |
| `gcc/testsuite/gcc.dg/` | General C tests with dg directives |
| `gcc/testsuite/g++.dg/` | General C++ tests |
| `gcc/testsuite/gcc.target/<arch>/` | Target-specific tests |
| `gcc/testsuite/gcc.dg/torture/` | Torture tests with options |

## Key dg Directives

```c
/* { dg-do compile } */       // Test type: compile, run, assemble, link
/* { dg-options "-O2" } */    // Compiler flags
/* { dg-require-effective-target vect_int } */  // Feature guard
/* { dg-final { scan-tree-dump "optimized" "ccp1" } } */  // Dump scan
/* { dg-final { scan-assembler "vaddps" } } */  // Assembly scan
```

## Running Tests

```bash
make check-gcc                    # All GCC tests
make check-gcc RUNTESTFLAGS="tree-ssa.exp=ccp*"  # Specific test
```

## Source Files

- `gcc/testsuite/lib/` — DejaGnu support libraries
- `gcc/doc/sourcebuild.texi` — testsuite documentation
