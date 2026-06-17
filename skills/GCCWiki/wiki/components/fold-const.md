---
id: component-fold-const
title: Constant Folding Framework
type: component
tags:
  - fold-const
  - gimple
confidence: verified
sources:
  - gccint-pass-manager
  - source-fold-const
related:
  - technique-fold-const
  - component-match-pd
  - pass-ccp
---

## Overview

The constant folding framework evaluates expressions with constant operands at compile
time. It operates at both GENERIC and GIMPLE levels and is used extensively by
optimization passes and the front end.

## Key APIs

```c
// Tree-level folding
fold_build1 (code, type, op0)
fold_build2 (code, type, op0, op1)
fold_build3 (code, type, op0, op1, op2)

// Expression conversion
fold_convert (type, expr)       // Convert with folding
fold_unary (code, type, op0)    // Fold unary operation
fold_binary (code, type, op0, op1)  // Fold binary operation

// GIMPLE-level folding (uses match.pd)
gimple_simplify (code, type, op0, op1, seq, valueize)
```

## Source Files

- `gcc/fold-const.cc` — main constant folding engine
- `gcc/fold-const-call.cc` — folding of builtin function calls
- `gcc/gimple-fold.cc` — GIMPLE-level folding using match.pd
