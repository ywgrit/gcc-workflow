---
id: component-target
title: Target Hooks and Machine Descriptions
type: component
tags:
  - target-hooks
  - machine-description
  - rtl
confidence: verified
sources:
  - gccint-pass-manager
  - gccint-target-hooks
related:
  - component-passes
  - pass-combine
  - pass-ira
---

## Overview

GCC's target system consists of target hooks (the `targetm` global) and machine
descriptions (`.md` files). Target hooks provide a C/C++ API for querying target
properties, while machine descriptions define instruction patterns in RTL.

## Target Hooks

```c
targetm.xxx — global variable of type `struct gcc_target`
```

Major hook categories:
- `targetm.asm_out` — assembler output
- `targetm.sched` — instruction scheduling
- `targetm.vectorize` — vectorization support
- `targetm.calls` — calling conventions
- `targetm.addr_space` — address spaces
- `targetm.scalar_mode` — scalar mode support

## Machine Descriptions

- `gcc/config/<arch>/<arch>.md` — instruction patterns (define_insn, define_expand, define_split)
- `gcc/config/<arch>/<arch>-modes.def` — machine modes
- `gcc/config/<arch>/<arch>-sched.md` — pipeline descriptions

## Key Macros

- `TARGET_<FEATURE>` — compile-time feature test
- `targetm.have_<pattern>()` — runtime pattern availability check

## Source Files

- `gcc/target.h` — target hook declarations
- `gcc/targhooks.cc` — default target hook implementations
- `gcc/config/<arch>/` — per-target configurations
