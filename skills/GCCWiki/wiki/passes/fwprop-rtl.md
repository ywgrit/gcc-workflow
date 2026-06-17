---
id: pass-fwprop-rtl
title: RTL Forward Propagation (fwprop)
type: pass
ir_level: rtl
pass_category: rtl-opt
source_file: gcc/fwprop.cc
tags:
  - rtl-opt
  - rtl
confidence: verified
sources:
  - gccint-pass-manager
  - source-fwprop
related:
  - pass-combine
  - pass-forwprop
  - pass-cse
---

## Overview

RTL Forward Propagation substitutes the definition of a register into its single use,
if doing so enables simplification. It is similar to combine but operates on single-use
register definitions rather than multi-instruction patterns.

## Key Behaviors

- Forward propagates register definitions to their uses
- Uses the RTL SSA framework (`rtl_ssa::function_info`)
- Can propagate through PHI nodes
- Enables simplification and dead code opportunities
- Simpler and faster than combine (single-use only)

## Registration

```c
NEXT_PASS (pass_fwprop, false);
```

## Dump Flag

```bash
-fdump-rtl-fwprop
-fdump-rtl-fwprop-details
```

## Source Structure

- `gcc/fwprop.cc` — main fwprop implementation
- Uses RTL SSA on-the-side form for use-def chains
