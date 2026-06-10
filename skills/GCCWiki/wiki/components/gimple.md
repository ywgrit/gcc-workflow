---
id: component-gimple
title: GIMPLE IR Implementation
type: component
tags:
  - gimple
  - tree-ssa
confidence: verified
sources:
  - gccint-gimple
  - source-gimple
related:
  - component-ssa
  - component-cfg
  - technique-gsi-iteration
---

## Overview

GIMPLE is GCC's high-level intermediate representation. It is a three-address code with a simplified expression structure.

## Statement Kinds

| Kind | Description |
|---|---|
| `GIMPLE_ASSIGN` | `lhs = rhs1 OP rhs2` |
| `GIMPLE_CALL` | Function call |
| `GIMPLE_COND` | Conditional branch |
| `GIMPLE_RETURN` | Return statement |
| `GIMPLE_SWITCH` | Switch statement |
| `GIMPLE_PHI` | PHI node (SSA merge point) |

## Key APIs

```c
// Statement kind checks
is_gimple_assign (stmt);
is_gimple_call (stmt);

// Assignment access
gimple_assign_rhs_code (stmt);   // MULT_EXPR, PLUS_EXPR, etc.
gimple_assign_rhs1 (stmt);       // First operand
gimple_assign_rhs2 (stmt);       // Second operand
gimple_assign_lhs (stmt);        // Left-hand side

// Statement construction
gimple_build_assign (lhs, rhs);
gimple_build_call (fndecl, nargs, ...);

// Modification
gimple_assign_set_rhs1 (stmt, new_rhs);
gimple_assign_set_rhs_code (stmt, new_code);
```

## Operand Access

```c
// SSA use/def iteration
use_operand_p use_p;
ssa_op_iter iter;
FOR_EACH_SSA_USE_OPERAND (use_p, stmt, iter, SSA_OP_USE)
{
    tree use = USE_FROM_PTR (use_p);
}
```

## Source Files

- `gcc/gimple.h` — GIMPLE data structures
- `gcc/gimple.cc` — GIMPLE construction and manipulation
- `gcc/gimple-iterator.h` — gimple_stmt_iterator
- `gcc/gimple-fold.h` — GIMPLE folding utilities
- `gcc/gimple-pretty-print.cc` — dump output
