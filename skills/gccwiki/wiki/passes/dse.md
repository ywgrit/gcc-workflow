---
id: pass-dse
title: Dead Store Elimination (DSE)
type: pass
ir_level: gimple
pass_category: tree-ssa
source_file: gcc/tree-ssa-dse.cc
tags:
  - tree-ssa
  - gimple
confidence: verified
sources:
  - gccint-pass-manager
  - gccint-analysis-ssa
related:
  - pass-dce
  - pass-forwprop
---

## Overview

Dead Store Elimination removes stores to memory that are overwritten by a later store
without any intervening loads. It operates on GIMPLE.

## Key Behaviors

- Eliminates dead memory stores (not just dead register assignments)
- Tracks memory references through VDEF/VUSE chains
- Handles partial overlaps between stores
- Runs twice: once early (`pass_dse`) and once after DCE (`pass_dse2`)

## Registration

```c
NEXT_PASS (pass_dse, false);
```

## Dump Flag

```bash
-fdump-tree-dse
-fdump-tree-dse-details
```

## Source Structure

- `gcc/tree-ssa-dse.cc` — main DSE implementation
- Uses the alias oracle to determine if stores may overlap
- `dse_dom_walker` — dominator-tree based analysis
