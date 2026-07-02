---
id: pass-combine
title: Instruction Combination (Combine)
type: pass
ir_level: rtl
pass_category: rtl-opt
source_file: gcc/combine.cc
tags:
  - rtl-opt
  - insn-combine
aliases:
  - combine pass
  - pass_combine
  - define_insn
  - machine description patterns
intents:
  - combine pass uses machine description
  - combine pass uses define_insn
confidence: verified
sources:
  - gccint-rtl
  - gccint-rtl
related:
  - pass-cse
  - pass-fwprop-rtl
---

## Overview

Combine is the most important RTL optimization pass. It attempts to combine two or three adjacent instructions into a single instruction, using the machine description's define_insn patterns.

## Key Behaviors

- Combines 2-3 adjacent RTL insns into one
- Matches against machine description patterns
- Simplifies logical combinations of arithmetic
- Propagates constants through combined insns

## Registration

```c
NEXT_PASS (pass_combine);
```

## Dump Flag

```bash
-fdump-rtl-combine
```

## Source Structure

- `gcc/combine.cc` — main implementation (~14,000 lines)
- `try_combine()` — attempts to combine i2 and i3
- `combine_simplify_rtx()` — RTL simplification
- `recog_for_combine()` — checks if combined insn is valid

## Common Interactions

- Depends on CSE and fwprop to prepare clean insn chains
- Produces insns that later passes (sched, regmove) optimize further
- Machine description patterns determine what combinations are possible
