---
id: component-passes
title: Pass Manager Architecture
type: component
tags:
  - passes
  - tree-ssa
  - rtl-opt
  - ipa-opt
aliases:
  - gcc pass type
  - gcc pass types
  - GIMPLE_PASS
  - RTL_PASS
  - IPA_PASS
  - passes.def
  - NEXT_PASS
  - pass 类型
  - pass 分几类
  - pass 注册
intents:
  - list GCC pass kinds
  - register a GCC pass
  - add new pass to passes.def
confidence: verified
sources:
  - gccint-pass-manager
  - gccint-pass-manager
related:
  - technique-pass-gating
  - pass-ccp
---

## Overview

The GCC pass manager orchestrates the execution of optimization passes. Passes are registered in `gcc/passes.def` and executed in order.

## Pass Types

| Type | Description | IR Level |
|---|---|---|
| `GIMPLE_PASS` | Tree SSA optimization | GIMPLE |
| `RTL_PASS` | RTL optimization | RTL |
| `SIMPLE_IPA_PASS` | Simple inter-procedural | IPA |
| `IPA_PASS` | Full inter-procedural | IPA |

## Pass Registration

In `gcc/passes.def`:

```c
INSERT_PASSES_AFTER (all_passes)
  NEXT_PASS (pass_ccp, false);
  NEXT_PASS (pass_forwprop, false);
  NEXT_PASS (pass_new_pass);      // <-- New pass
```

## Pass Data Structure

```c
const pass_data pass_data_my_pass = {
    GIMPLE_PASS,           // type
    "my_pass",             // name (used for -fdump-tree-my_pass)
    OPTGROUP_NONE,         // optinfo_flags
    TV_NONE,               // timevar id
    PROP_ssa,              // properties_required
    0,                      // properties_provided
    0,                      // properties_destroyed
    0,                      // todo_flags_start
    TODO_update_ssa        // todo_flags_finish
};
```

## Pass Lifecycle

1. `gate()` — should the pass run on this function?
2. `execute()` — the pass implementation
3. Post-execute — todo_flags_finish actions (SSA update, CFG cleanup, verification)

## Build System

Add new pass source files to `gcc/Makefile.in`:

```makefile
OBJS = ... tree-ssa-my-pass.o ...
```
