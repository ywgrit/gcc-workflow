---
id: pass-phiopt
title: PHI Node Optimization (phiopt)
type: pass
ir_level: gimple
pass_category: tree-ssa
source_file: gcc/tree-ssa-phiopt.cc
tags:
  - tree-ssa
  - phi-opt
  - gimple
aliases:
  - diamond CFG
  - conditional expression
  - conditional move
  - pass_phiopt
intents:
  - convert diamond control flow to conditional expressions
  - optimize PHI nodes
  - recognize MIN MAX ABS PHI patterns
confidence: verified
sources:
  - gccint-pass-manager
  - gccint-analysis-ssa
related:
  - pass-dom
  - pass-forwprop
---

## Overview

PHI optimization recognizes PHI input patterns that can be rewritten as straight-line
conditional expressions. It converts diamond-shaped control flow into conditional moves
or min/max operations.

## Key Behaviors

- `if (cond) a = x; else a = y;` → `a = cond ? x : y`
- Replaces branches with conditional moves when beneficial
- Recognizes MIN_EXPR/MAX_EXPR patterns
- Recognizes ABS_EXPR patterns
- Also merges identical PHI nodes (`pass_merge_phi`)

## Registration

```c
NEXT_PASS (pass_phiopt, false);   // first run
// ... later ...
NEXT_PASS (pass_phiopt2, false);  // second run
```

## Dump Flag

```bash
-fdump-tree-phiopt
-fdump-tree-phiopt-details
```

## Source Structure

- `gcc/tree-ssa-phiopt.cc` — main phiopt implementation
- `gimple_simplify_phiopt` — early simplification entry
- `match-simplify` integration for pattern recognition
