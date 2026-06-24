---
id: gccint-gimple
title: "GIMPLE IR Reference (gccint Ch.12)"
type: source
source_category: gccint-manual
ir_levels: [gimple]
tags: [gimple, gsi-iteration, ssa-update]
confidence: verified
gccint_sections: "12.1-12.12"
source_file: sources/gccint.md
retrieved_at: 2026-06-11
---

# GIMPLE IR — Extracted from gccint Chapter 12

## Overview

GIMPLE is a three-address representation derived from GENERIC. Expressions are broken
into tuples of ≤3 operands (function calls excepted). Temporaries hold intermediate values.
Control structures are lowered to conditional jumps; lexical scopes and exception regions
are converted to on-the-side EH region tree.

The gimplifier converts GENERIC → GIMPLE. Entry: `gimplify_function_tree`.

"High GIMPLE" = before `pass_lower_cf` (has BIND_EXPR, TRY, nested expressions).
"Low GIMPLE" = after `pass_lower_cf` (implicit jumps exposed, EH region trees).

Dump: `-fdump-tree-gimple`.

## 12.1 Tuple Representation

Three main classes:
- `gimple` (gsbase) — 32 bytes: code(8b), subcode(16b), flags(no_warning, visited,
  nontemporal_move, plf(2b), modified, has_volatile_ops, references_memory_p),
  uid(32b), location(32b), num_ops(32b), bb(64b), block(63b)
- `gimple_statement_with_ops` — adds def_ops, use_ops, op[] array (48+8*num_ops bytes)
- `gimple_statement_with_memory_ops` — adds vdef/vuse for memory operands

## 12.2 GIMPLE Statement Class Hierarchy

Key statement types and their accessors:

| Statement | Purpose |
|-----------|---------|
| `GIMPLE_ASSIGN` | Assignment with tree code subcode (PLUS_EXPR, etc.) |
| `GIMPLE_CALL` | Function call |
| `GIMPLE_COND` | Conditional branch (if) |
| `GIMPLE_GOTO` | Unconditional jump |
| `GIMPLE_LABEL` | Label definition |
| `GIMPLE_SWITCH` | Switch statement |
| `GIMPLE_RETURN` | Return statement |
| `GIMPLE_BIND` | Lexical scope (High GIMPLE only) |
| `GIMPLE_TRY` | Try/catch/finally (High GIMPLE only) |
| `GIMPLE_PHI` | PHI node |
| `GIMPLE_ASM` | Inline assembly |
| `GIMPLE_DEBUG` | Debug info |
| `GIMPLE_NOP` | No-op placeholder |
| `GIMPLE_EH_FILTER` | EH filter |
| `GIMPLE_RESX` | Resume exception |
| `GIMPLE_OMP_*` | OpenMP constructs (12 variants) |

## 12.3 GIMPLE Instruction Set

Valid RHS of GIMPLE_ASSIGN:
- Unary: NOP_EXPR, CONVERT_EXPR, FIX_TRUNC_EXPR, NEGATE_EXPR, ABS_EXPR, BIT_NOT_EXPR, etc.
- Binary: PLUS_EXPR, MINUS_EXPR, MULT_EXPR, RDIV_EXPR, TRUNC_DIV_EXPR, TRUNC_MOD_EXPR, LSHIFT_EXPR, RSHIFT_EXPR, BIT_IOR_EXPR, BIT_XOR_EXPR, BIT_AND_EXPR, etc.
- Ternary: COND_EXPR, VEC_COND_EXPR, VEC_PERM_EXPR
- Memory: MEM_REF, TARGET_MEM_REF, ARRAY_REF, COMPONENT_REF, etc.

## 12.5 Temporaries

GIMPLE temporaries are introduced during gimplification. They are local variables with
DECL_ARTIFICIAL flag set. Their lifetimes are managed by the SSA form.

## 12.6 Operands

GIMPLE operands follow strict rules:
- No compound expressions (no COMPOUND_EXPR)
- No compound lvalues
- No conditional expressions in operands
- No logical operators (&&, ||) — lowered to control flow

### 12.6.5 Manipulating operands

```c
gimple_op (stmt, index)        // Get operand by index
gimple_num_ops (stmt)          // Number of operands
gimple_assign_lhs (stmt)       // LHS of assignment
gimple_assign_rhs1 (stmt)      // RHS operand 1
gimple_assign_rhs2 (stmt)      // RHS operand 2
gimple_assign_rhs3 (stmt)      // RHS operand 3
```

## 12.8 Tuple-Specific Accessors (Key types)

### GIMPLE_ASSIGN
- `gimple_assign_lhs`, `gimple_assign_rhs1/2/3`
- `gimple_assign_rhs_code` — the tree code of the operation
- `gimple_assign_subcode` — subcode flags

### GIMPLE_CALL
- `gimple_call_fn` — callee
- `gimple_call_arg (stmt, i)` — arguments
- `gimple_call_num_args` — arg count
- `gimple_call_lhs` — return value destination
- `gimple_call_fndecl` — direct call target (NULL if indirect)
- `gimple_call_internal_p` — internal function call?

### GIMPLE_COND
- `gimple_cond_lhs`, `gimple_cond_rhs` — comparison operands
- `gimple_cond_code` — comparison code
- `gimple_cond_true_label`, `gimple_cond_false_label`

### GIMPLE_PHI
- `gimple_phi_result` — the SSA name defined
- `gimple_phi_num_args` — number of incoming edges
- `gimple_phi_arg_def (phi, i)` — value from edge i
- `gimple_phi_arg_edge (phi, i)` — source edge

## 12.9 GIMPLE Sequences

```c
gimple_seq — linked list of GIMPLE statements
gimple_seq_empty_p — test for emptiness
gimple_seq_first, gimple_seq_last — iteration
gimple_seq_add_stmt — append
```

## 12.10 Sequence Iterators (GSI)

```c
gimple_stmt_iterator gsi;

// Forward walk
for (gsi = gsi_start_bb (bb); !gsi_end_p (gsi); gsi_next (&gsi))
  { gimple *stmt = gsi_stmt (gsi); ... }

// Backward walk
for (gsi = gsi_last_bb (bb); !gsi_end_p (gsi); gsi_prev (&gsi))
  { ... }

// Modification
gsi_insert_before (&gsi, stmt, GSI_SAME_STMT);
gsi_insert_after (&gsi, stmt, GSI_SAME_STMT);
gsi_replace (&gsi, new_stmt, true);  // true = move EH information
gsi_remove (&gsi, true);             // true = remove EH information

// Edge iterator
for (gsi = gsi_start_edge (e); !gsi_end_p (gsi); gsi_next (&gsi))
```

Key pitfall: `gsi_remove` updates the iterator to the next statement. `gsi_replace`
returns `void` and leaves the iterator at the replacement statement.

## 12.12 Statement and Operand Traversals

```c
walk_gimple_stmt (stmt, callback, wi)    // Walk statement operands
walk_gimple_seq (seq, callback, wi)      // Walk sequence
walk_gimple_op (stmt, callback, wi)      // Walk operands only
```

Callback receives each tree operand and returns NULL (continue) or a replacement tree.
