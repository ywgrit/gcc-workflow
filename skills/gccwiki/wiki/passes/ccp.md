---
id: pass-ccp
title: Conditional Constant Propagation (CCP)
type: pass
ir_level: gimple
pass_category: tree-ssa
source_file: gcc/tree-ssa-ccp.cc
tags:
  - tree-ssa
  - value-range
confidence: verified
sources:
  - gccint-analysis-ssa
  - gccint-analysis-ssa
related:
  - pass-vrp
  - pass-forwprop
  - technique-value-range
---

## Overview

CCP uses the SSA form to propagate constants and simplify conditionals. Unlike simple constant propagation, it evaluates conditional branches and only propagates values along executable edges.

## Key Behaviors

- Propagates constants through assignments
- Evaluates conditional branches with constant conditions
- Folds constant expressions
- Runs 3 times in the pass pipeline (ccp1, ccp2, ccp3)

## Registration

```c
NEXT_PASS (pass_ccp, false);
```

The `false` parameter means the pass does not destroy PROP_ssa.

## Dump Flag

```bash
-fdump-tree-ccp
-fdump-tree-ccp-details
```

## Source Structure

- `gcc/tree-ssa-ccp.cc` — main CCP implementation
- Uses `ssa_propagation_engine` for worklist-driven propagation
- `ccp_visit_stmt()` — evaluate each statement
- `ccp_visit_phi_node()` — evaluate PHI nodes

## Common Interactions

- CCP simplifies conditionals, enabling later passes (VRP, DOM) to do more
- CCP propagates constants that `pass_forwprop` can use for simplification
- CCP3 runs late and can expose opportunities for `pass_fold_builtins`
