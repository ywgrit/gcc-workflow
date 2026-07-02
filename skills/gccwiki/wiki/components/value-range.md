---
id: component-value-range
title: Value Range Infrastructure
type: component
tags:
  - value-range
  - tree-ssa
aliases:
  - value range types
  - value range kinds
  - irange
  - frange
  - prange
  - Value_Range
  - value range 类型
  - value range 分类
intents:
  - explain value range taxonomy
  - list value range core types
  - irange frange prange 是什么
confidence: verified
sources:
  - gccint-analysis-ssa
  - gccint-analysis-ssa
related:
  - pass-vrp
  - technique-value-range
---

## Overview

GCC's value-range infrastructure provides the types and APIs for tracking the possible values of SSA names. It is used by VRP, CCP, and any pass that wants to fold based on value constraints.

## Core Types

```c
// Modern typed ranges
int_range<N>     // Integer range (N = number of sub-ranges)
prange           // Pointer range
frange           // Floating-point range
Value_Range      // Polymorphic range (any type)

// Legacy
value_range      // Pre-GCC-14 API — prefer int_range
```

## Source Files

- `gcc/value-range.h` — range types and declarations
- `gcc/value-range.cc` — range implementation
- `gcc/range-op.cc` — range arithmetic operations
- `gcc/gimple-range.cc` — GIMPLE-level range queries

## Range Operations

```c
// Binary operation on ranges
range_op_handler handler (PLUS_EXPR);
int_range<2> r1, r2, result;
handler.fold_range (result, type, r1, r2);

// Unary operation
range_op_handler handler (NEGATE_EXPR);
handler.fold_range (result, type, r1);

// Relation operators
range_op_handler handler (LT_EXPR);
handler.fold_range (result, type, r1, r2);  // result is [0, 1]
```

## Range States

- `undefined_p()` — no possible values (unreachable code)
- `varying_p()` — all values possible (no useful range)
- `singleton_p()` — exactly one value
- `zero_p()` / `nonzero_p()` — common special cases
