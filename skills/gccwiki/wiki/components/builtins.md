---
id: component-builtins
title: Builtin Function Handling
type: component
tags:
  - builtins
  - gimple
aliases:
  - __builtin
  - __builtin_memcpy
  - BUILT_IN
  - builtin function
  - builtin folding
intents:
  - fold GCC builtin calls
  - recognize builtin functions in GIMPLE
  - understand builtin expansion and folding
confidence: verified
sources:
  - gccint-pass-manager
  - gccint-generic
related:
  - component-fold-const
  - pass-ccp
---

## Overview

GCC provides built-in functions for common operations that benefit from compiler
knowledge (e.g., `__builtin_memcpy`, `__builtin_expect`, math builtins). The builtins
framework handles recognition, folding, and expansion of these functions.

## Key Behaviors

- Front end recognizes `__builtin_*` calls and creates `BUILT_IN_*` function codes
- GIMPLE passes can fold builtin calls to simpler forms
- Target-specific builtins for intrinsics (e.g., `__builtin_ia32_*`)
- `-fno-builtin` disables builtin recognition

## Key APIs

```c
gimple_call_builtin_p (stmt, fcode)       // Check if call is a specific builtin
gimple_call_fndecl (stmt)                  // Get callee FUNCTION_DECL
fold_builtin_n (fndecl, args, nargs, type) // Fold builtin call
expand_builtin (exp, target, subtarget, mode, ignore)  // RTL expansion
```

## Source Files

- `gcc/builtins.cc` — main builtins implementation
- `gcc/builtins.def` — builtin function definitions
- `gcc/gimple-fold.cc` — GIMPLE-level builtin folding
