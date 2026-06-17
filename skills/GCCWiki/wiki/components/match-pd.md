---
id: component-match-pd
title: Match-and-Simplify Pattern Engine
type: component
tags:
  - match-pd
  - gimple
  - fold-const
confidence: verified
sources:
  - gccint-match-pd
  - source-match-pd
related:
  - technique-match-pd
  - component-fold-const
  - pass-forwprop
---

## Overview

The match-and-simplify framework (`match.pd`) provides a declarative pattern-matching
language for writing GIMPLE-to-GIMPLE transformations. It generates C++ code at build
time from pattern definitions.

## Architecture

- `match.pd` — pattern definitions (simplify rules)
- `genmatch.cc` — code generator, produces `gimple-match.cc` and `generic-match.cc`
- Patterns are compiled into decision trees for efficient matching

## Key APIs

```c
gimple_simplify (code, type, op0, op1, seq, valueize)
gimple_match (t, code, type, op0, op1)
gimple_build (ctx, ...)
```

## Pattern Categories

| Category | Example |
|----------|---------|
| Algebraic | `(negate (negate @0))` → `@0` |
| Bitwise | `(bit_and @0 integer_all_onesp)` → `@0` |
| Comparison | `(eq @0 @0)` → `true` |
| Conditional | `(cond @0 @1 @1)` → `@1` |
| Conversion | `(convert (convert @0))` when no-op |

## Source Files

- `gcc/match.pd` — pattern definitions
- `gcc/genmatch.cc` — pattern compiler
- `gcc/gimple-match-head.cc` — GIMPLE match header
- `gcc/generic-match-head.cc` — GENERIC match header
