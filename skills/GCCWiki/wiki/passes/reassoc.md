---
id: pass-reassoc
title: Reassociation (reassoc)
type: pass
ir_level: gimple
pass_category: tree-ssa
source_file: gcc/tree-ssa-reassoc.cc
tags:
  - tree-ssa
  - reassociation
  - gimple
confidence: verified
sources:
  - gccint-pass-manager
  - source-tree-ssa-reassoc
related:
  - pass-forwprop
  - technique-fold-const
---

## Overview

The reassociation pass rewrites chains of associative operations (+, *, &, |, ^) to
optimize for constant folding, CSE, and canonical form. It also performs expression
ranking to minimize instruction count for multi-operand expressions.

## Key Behaviors

- Rewrites `(a + C1) + C2` → `a + (C1 + C2)` to enable constant folding
- Exposes common subexpressions by putting operands in canonical order
- Handles signed integer overflow correctly (uses unsigned arithmetic internally)
- Recognizes opportunities for `-ffast-math` reassociation of FP
- Distributes multiplication over addition: `a*b + a*c` → `a*(b+c)`

## Registration

```c
NEXT_PASS (pass_reassoc, false);
```

## Dump Flag

```bash
-fdump-tree-reassoc
-fdump-tree-reassoc-details
```

## Source Structure

- `gcc/tree-ssa-reassoc.cc` — main reassociation implementation
- Uses operand rank system to determine canonical ordering
- `reassociate_bb` — per-basic-block entry point
- `optimize_ops_list` — rewrites chains of operations
