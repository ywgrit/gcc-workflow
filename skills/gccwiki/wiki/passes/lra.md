---
id: pass-lra
title: Local Register Allocator (LRA)
type: pass
ir_level: rtl
pass_category: rtl-opt
source_file: gcc/lra.cc
tags:
  - rtl-opt
  - register-allocation
  - rtl
aliases:
  - reload
  - constraints
  - constraint satisfaction
  - pass_lra
intents:
  - handle reload and register constraints after IRA
  - understand local register allocator behavior
confidence: verified
sources:
  - gccint-pass-manager
  - gccint-rtl
related:
  - pass-ira
---

## Overview

LRA (Local Register Allocator) is a simpler alternative to reload, used on most modern
targets. It handles register allocation, spilling, and constraint satisfaction in a single
pass rather than the separate allocator+reload architecture.

## Key Behaviors

- Handles hard register assignments directly
- Deals with register constraints (matching, earlyclobber, etc.)
- Spills and reloads as needed for constraint satisfaction
- Supports secondary reloads for complex constraints
- Incrementally refines assignments

## Registration

```c
NEXT_PASS (pass_lra, false);
```

## Dump Flag

```bash
-fdump-rtl-lra
-fdump-rtl-lra-details
```

## Source Structure

- `gcc/lra.cc` — main LRA driver
- `gcc/lra-assigns.cc` — register assignment
- `gcc/lra-coalesce.cc` — coalescing
- `gcc/lra-constraints.cc` — constraint handling
- `gcc/lra-eliminations.cc` — frame pointer elimination
- `gcc/lra-lives.cc` — liveness
- `gcc/lra-spills.cc` — spilling
