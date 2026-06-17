---
id: pass-dce
title: Dead Code Elimination (DCE)
type: pass
ir_level: gimple
pass_category: tree-ssa
source_file: gcc/tree-ssa-dce.cc
tags:
  - tree-ssa
  - gimple
confidence: verified
sources:
  - gccint-pass-manager
  - source-tree-ssa-dce
related:
  - pass-dse
  - pass-ccp
---

## Overview

DCE scans the function for statements without side effects whose result is unused.
It does NOT do memory lifetime analysis — any value stored in memory is considered
used. The pass runs multiple times throughout the optimization pipeline.

## Key Behaviors

- Removes dead assignments (unused SSA names)
- Removes dead control flow (unreachable basic blocks)
- Marks inherently necessary statements (stores, calls, volatile)
- Propagates liveness backward through SSA use-def chains

## Registration

```c
NEXT_PASS (pass_dce, false);   // first run
// ... later ...
NEXT_PASS (pass_dce2, false);  // second run
```

## Dump Flag

```bash
-fdump-tree-dce
-fdump-tree-dce-details
```

## Source Structure

- `gcc/tree-ssa-dce.cc` — main DCE implementation
- Uses worklist-based backward propagation of "necessary" marks
- `mark_operand_necessary` — marks SSA names as live
