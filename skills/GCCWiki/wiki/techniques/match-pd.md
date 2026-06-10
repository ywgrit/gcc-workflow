---
id: technique-match-pd
title: match.pd Pattern Writing
type: technique
ir_level: gimple
tags:
  - match-pd
  - gimple-fold
confidence: verified
sources:
  - gccint-match-pd
  - source-match-pd
related:
  - technique-fold-const
  - component-match-pd
---

## Overview

`gcc/match.pd` is a declarative pattern-matching DSL for GIMPLE simplifications. Patterns written here are automatically applied by the generic simplification machinery — no new pass needed.

## Pattern Syntax

```c
/* x * 2  ->  x << 1 */
(simplify
 (mult @0 integer_pow2p@1)
 (lshift @0 { build_int_cst (TREE_TYPE (@0), tree_log2 (@1)); }))
```

## Key Operators

| Operator | Meaning |
|---|---|
| `simplify` | Top-level transformation rule |
| `match` | Named sub-pattern (no transformation) |
| `@0`, `@1` | Captured operands |
| `integer_onep`, `integer_pow2p` | Predicates |
| `{ ... }` | C++ code block |
| `if (condition)` | Guard clause |

## Common Predicates

```c
integer_onep       // is exactly 1
integer_pow2p      // is power of two
integer_nonzerop   // is non-zero
integer_all_onesp  // is all-ones (-1)
tree_expr_nonnegative_p  // expression is non-negative
single_use (@0)    // captured operand has single use
```

## Conditional Patterns

```c
(simplify
 (bit_and (lshift @0 @1) integer_pow2p@2)
 (if (tree_fits_uhwi_p (@1)
      && tree_to_uhwi (@1) < tree_log2 (@2))
  { build_zero_cst (type); }))
```

## Nested Matching

```c
/* (a > b) | (a < b)  ->  a != b */
(simplify
 (bit_ior (gt @0 @1) (lt @0 @1))
 (ne @0 @1))
```

## Testing match.pd Changes

```bash
make check-gcc RUNTESTFLAGS="dg.exp=match*"
```

Test cases use scan-tree-dump to verify transformations:

```c
/* { dg-do compile } */
/* { dg-options "-O2 -fdump-tree-optimized" } */

int f(int x) { return x * 2; }

/* { dg-final { scan-tree-dump "x << 1" "optimized" } } */
```

## When to Use match.pd vs a New Pass

- **match.pd**: single-statement simplifications, unconditional, no analysis needed
- **New pass**: multi-statement patterns, needs dataflow analysis (dominators, SCEV, VRP info), pass-ordering sensitive
