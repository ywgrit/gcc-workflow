---
id: pass-ira
title: Integrated Register Allocator (IRA)
type: pass
ir_level: rtl
pass_category: rtl-opt
source_file: gcc/ira.cc
tags:
  - rtl-opt
  - register-allocation
  - rtl
confidence: verified
sources:
  - gccint-pass-manager
  - source-ira
related:
  - pass-lra
  - pass-reload
---

## Overview

IRA (Integrated Register Allocator) is GCC's primary register allocator. It performs
register allocation using a regional approach: it partitions the CFG into regions,
allocates each region separately, and then allocates across regions.

## Key Behaviors

- Builds conflict graph from live ranges
- Regional allocation: allocates loops separately from non-loop code
- Uses Chaitin-Briggs graph coloring
- Handles register pressure via spilling
- Integrates with reload for constraint satisfaction

## Registration

```c
NEXT_PASS (pass_ira, false);
```

## Dump Flag

```bash
-fdump-rtl-ira
-fdump-rtl-ira-details
```

## Source Structure

- `gcc/ira.cc` — main IRA driver
- `gcc/ira-build.cc` — builds allocno structures
- `gcc/ira-costs.cc` — cost computation
- `gcc/ira-conflicts.cc` — conflict graph
- `gcc/ira-color.cc` — graph coloring
- `gcc/ira-emit.cc` — code emission
- `gcc/ira-lives.cc` — liveness computation
