---
id: component-df
title: Dataflow Analysis Framework (DF)
type: component
tags:
  - dataflow
  - rtl
confidence: verified
sources:
  - gccint-rtl
  - gccint-rtl
related:
  - component-rtl-ssa
  - pass-ira
  - pass-gcse
---

## Overview

The DF (Dataflow) framework provides incremental dataflow analysis at the RTL level.
It computes and maintains liveness, reaching definitions, use-def/def-use chains, and
register pressure information.

## Key Problems Solved

| Problem | Description |
|---------|-------------|
| `DF_LR` | Live registers (backward) |
| `DF_LIVE` | Live registers (backward, includes partial defs) |
| `DF_RD` | Reaching definitions |
| `DF_CHAIN` | Def-use and use-def chains |
| `DF_BYTE_LR` | Byte-level liveness for subreg tracking |
| `DF_NOTE` | REG_DEAD/REG_UNUSED note computation |

## Key APIs

```c
df_analyze ()                  // Full dataflow solve
df_scan_blocks ()              // Scan all blocks
df_get_live_in (bb)            // Live-in set for BB
df_get_live_out (bb)           // Live-out set for BB
DF_REF_REGNO (ref)             // Register number from a df_ref
DF_REF_REAL_REG (ref)          // Real register (after subreg stripping)
```

## Source Files

- `gcc/df.h` — public API
- `gcc/df-core.cc` — core framework
- `gcc/df-problems.cc` — problem definitions
- `gcc/df-scan.cc` — insn scanning
