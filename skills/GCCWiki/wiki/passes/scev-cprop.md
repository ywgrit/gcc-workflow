---
id: pass-scev-cprop
title: Scalar Evolution Copy Propagation (scev-cprop)
type: pass
ir_level: gimple
pass_category: tree-ssa
source_file: gcc/tree-scalar-evolution.cc
tags:
  - tree-ssa
  - scev
confidence: verified
sources:
  - gccint-pass-manager
  - source-scev
related:
  - technique-scev
  - pass-iv-optimize
---

## Overview

SCEV-based copy propagation uses scalar evolution analysis to prove that two SSA
names always hold the same value, then replaces one with the other. It catches
cases that simple copy propagation misses, particularly induction variables.

## Key Behaviors

- Uses SCEV analyzer to compute symbolic values
- Proves equality of loop-variant expressions
- Propagates IV values to reduce register pressure
- Enables further simplification by later passes

## Dump Flag

```bash
-fdump-tree-scev-cprop
```

## Source Structure

- `gcc/tree-scalar-evolution.cc` — SCEV analysis engine
- `gcc/tree-ssa-scev-cprop.cc` — copy propagation using SCEV
