---
id: pass-sched
title: Instruction Scheduling (sched)
type: pass
ir_level: rtl
pass_category: rtl-opt
source_file: gcc/sched-rgn.cc gcc/haifa-sched.cc
tags:
  - rtl-opt
  - rtl
confidence: verified
sources:
  - gccint-pass-manager
  - source-sched
related:
  - pass-ira
  - pass-combine
---

## Overview

Instruction scheduling reorders RTL instructions to improve instruction-level parallelism.
It runs twice: region-based scheduling before register allocation, and a second pass
after register allocation.

## Key Behaviors

- Region-based scheduling (`pass_sched`) — schedules across extended basic blocks
- Post-reload scheduling (`pass_sched2`) — schedules after register allocation
- Uses target-specific pipeline descriptions (DFA automata)
- Respects data dependencies and resource constraints
- Can speculate loads for better schedule

## Registration

```c
NEXT_PASS (pass_sched, false);
// ... after reload ...
NEXT_PASS (pass_sched2, false);
```

## Dump Flag

```bash
-fdump-rtl-sched
-fdump-rtl-sched-details
-fdump-rtl-sched2
```

## Source Structure

- `gcc/sched-rgn.cc` — region-based scheduling
- `gcc/haifa-sched.cc` — Haifa scheduler (used for post-reload)
- `gcc/sched-ebb.cc` — extended basic block scheduling
- `gcc/sched-deps.cc` — dependency analysis
