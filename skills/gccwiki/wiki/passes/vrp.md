---
id: pass-vrp
title: Value Range Propagation (VRP)
type: pass
ir_level: gimple
pass_category: tree-ssa
source_file: gcc/tree-vrp.cc
tags:
  - tree-ssa
  - value-range
confidence: verified
sources:
  - gccint-analysis-ssa
  - gccint-analysis-ssa
related:
  - pass-ccp
  - technique-value-range
  - component-value-range
---

## Overview

VRP tracks the possible value ranges of SSA names and uses them to simplify comparisons, eliminate unreachable code, and remove bounds checks.

## Key Behaviors

- Tracks integer ranges for SSA names
- Simplifies conditionals when the range proves the branch is constant
- Removes unreachable basic blocks
- Eliminates redundant bounds checks
- Folds expressions using range information

## Registration

```c
NEXT_PASS (pass_vrp, false);
```

Runs as `vrp1` (early) and `vrp2` (late) in the pipeline.

## Dump Flag

```bash
-fdump-tree-vrp
-fdump-tree-vrp-details
```

## Source Structure

- `gcc/tree-vrp.cc` — main VRP implementation
- `gcc/value-range.h` / `gcc/value-range.cc` — range infrastructure
- Uses `dom_walker` for dominator-order propagation

## Common Pitfalls

- **Signed overflow assumption**: VRP assumes signed overflow is UB and may optimize accordingly
- **Range precision**: Ranges are type-precision-aware; an `unsigned char` range differs from `unsigned int`
- **Mixed sign arithmetic**: Range arithmetic with mixed signed/unsigned operands can produce unexpected results
