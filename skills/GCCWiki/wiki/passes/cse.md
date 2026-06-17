---
id: pass-cse
title: Common Subexpression Elimination (CSE)
type: pass
ir_level: rtl
pass_category: rtl-opt
source_file: gcc/cse.cc
tags:
  - rtl-opt
  - rtl
confidence: verified
sources:
  - gccint-pass-manager
  - source-cse
related:
  - pass-gcse
  - pass-combine
  - pass-fwprop-rtl
---

## Overview

CSE eliminates redundant computations at the RTL level by finding expressions that
were previously computed with the same operands and replacing them with the earlier
result. It runs twice in the pipeline.

## Key Behaviors

- Hash-based lookup of previously computed RTL expressions
- Handles memory references with limited alias tracking
- Propagates constants through registers
- Runs early (`pass_cse`) and after loop opts (`pass_cse2`)

## Registration

```c
NEXT_PASS (pass_cse, false);
// ... later ...
NEXT_PASS (pass_cse2, false);
```

## Dump Flag

```bash
-fdump-rtl-cse
-fdump-rtl-cse-details
```

## Source Structure

- `gcc/cse.cc` — main CSE implementation
- Uses `cse_insn` for per-instruction processing
- Hash table keyed by (code, mode, operands)
