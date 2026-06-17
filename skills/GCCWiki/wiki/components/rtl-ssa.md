---
id: component-rtl-ssa
title: RTL SSA Framework
type: component
tags:
  - rtl-ssa
  - rtl
  - ssa
confidence: verified
sources:
  - gccint-rtl
  - source-rtl-ssa
related:
  - component-ssa
  - component-df
  - pass-fwprop-rtl
---

## Overview

The RTL SSA framework provides an on-the-side SSA form for RTL, enabling SSA-based
analysis and transformation at the RTL level. It is used by passes like `fwprop` and
`combine`.

## Key Concepts

- **On-demand construction**: built from RTL insn chain when a pass needs it
- **Insn info** (`rtl_ssa::insn_info`) — SSA-level view of each RTL insn
- **Access lists**: uses and definitions tracked per resource
- **PHI nodes**: virtual PHIs for memory at join points
- **Resources**: registers, memory, and their access types

## Using RTL SSA

```c
// In a pass:
auto_rtl_ssa_initializer ssa;
auto *fn_info = ssa.function_info();

// Iterate over instructions
for (auto *insn : fn_info->insns ())
  for (auto *use : insn->uses ())
    // examine use
```

## Key Types

- `rtl_ssa::function_info` — top-level SSA info for a function
- `rtl_ssa::insn_info` — per-instruction SSA data
- `rtl_ssa::bb_info` — per-BB SSA data
- `rtl_ssa::set_info` — a register/memory definition
- `rtl_ssa::use_info` — a register/memory use
- `rtl_ssa::phi_info` — a PHI node

## Source Files

- `gcc/rtl-ssa.h` — public API
- `gcc/rtl-ssa/*.cc` — implementation
