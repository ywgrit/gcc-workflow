---
id: component-tree-ssa
title: Tree SSA Optimization Framework
type: component
tags:
  - tree-ssa
  - gimple
  - ssa
confidence: verified
sources:
  - gccint-analysis-ssa
  - gccint-analysis-ssa
related:
  - component-gimple
  - component-ssa
  - component-passes
---

## Overview

The Tree SSA framework provides the infrastructure for GIMPLE-level optimization:
SSA form construction, operand scanning, use-def chains, value ranges, and the
optimization pass pipeline.

## Key Subsystems

- **SSA builder** (`tree-into-ssa.cc`) — converts GIMPLE to SSA form
- **Operand scanner** (`tree-ssa-operands.cc`) — tracks USE/DEF per statement
- **SSA propagator** (`tree-ssa-propagate.cc`) — worklist-based value propagation
- **DOM walker** (`domwalk.cc`) — dominator tree walkers for passes
- **PHI node management** (`tree-phinodes.cc`) — PHI node creation/removal

## Pass Pipeline

Tree SSA passes run in `passes.def` order after gimplification:
1. Early opts (ccp, forwprop, dom, dce)
2. Loop opts (lim, ivcanon, unswitch, ivopts)
3. Late opts (reassoc, vrp, pre, fre, phiprop)
4. Vectorization (ifcvt, vect, slp)
5. Cleanup (dce, forwprop, phiopt — repeat)

## Source Files

- `gcc/tree-ssa*.cc` — optimization passes
- `gcc/tree-into-ssa.cc` — SSA construction
- `gcc/tree-ssa-operands.cc` — operand scanning
- `gcc/tree-ssa-propagate.cc` — propagation engine
- `gcc/tree-ssa-loop*.cc` — loop optimization passes
- `gcc/domwalk.cc` — dominator walker
