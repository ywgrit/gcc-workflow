---
id: pass-gcse
title: Global Common Subexpression Elimination (GCSE)
type: pass
ir_level: rtl
pass_category: rtl-opt
source_file: gcc/gcse.cc
tags:
  - rtl-opt
  - rtl
  - dataflow
confidence: verified
sources:
  - gccint-pass-manager
  - source-gcse
related:
  - pass-cse
  - pass-combine
---

## Overview

GCSE performs global (cross-basic-block) common subexpression elimination and
partial redundancy elimination at the RTL level. It uses dataflow analysis to find
expressions available on all paths.

## Key Behaviors

- Global constant/copy propagation
- Partial Redundancy Elimination (PRE) via LCM (Lazy Code Motion)
- Expression hoisting out of loops
- Also includes `pass_rtl_pre` for RTL PRE

## Registration

```c
NEXT_PASS (pass_gcse, false);
NEXT_PASS (pass_rtl_pre, false);
```

## Dump Flag

```bash
-fdump-rtl-gcse
-fdump-rtl-gcse-details
```

## Source Structure

- `gcc/gcse.cc` — main GCSE and PRE implementation
- LCM (Lazy Code Motion) framework
- Edge placement for partial redundancies
