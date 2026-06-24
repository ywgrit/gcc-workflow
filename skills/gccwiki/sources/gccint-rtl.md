---
id: gccint-rtl
title: "RTL Representation Reference (gccint Ch.15-16)"
type: source
source_category: gccint-manual
ir_levels: [rtl]
tags: [insn-combine, register-allocation, dataflow]
confidence: verified
gccint_sections: "15.1-16.5"
source_file: sources/gccint.md
retrieved_at: 2026-06-11
---

# RTL Representation — Extracted from gccint Chapters 15-16

## 15.1 RTL Object Types

Five kinds: expressions (RTX), integers, wide integers, strings, vectors.

- RTX codes defined in `rtl.def`
- Access: `GET_CODE(x)`, `PUT_CODE(x, newcode)`
- Written form: `(code mode operand1 operand2 ...)`
- Null pointer: `(nil)`

## 15.2 RTL Classes

| Class | Purpose |
|-------|---------|
| `RTX_OBJ` | Actual objects (REG, MEM, SYMBOL_REF) |
| `RTX_CONST_OBJ` | Constants (CONST_INT, HIGH) |
| `RTX_COMPARE` | Non-commutative comparisons (GEU, LT) |
| `RTX_COMM_COMPARE` | Commutative comparisons (EQ, ORDERED) |
| `RTX_UNARY` | Unary ops (NEG, NOT, ABS, SIGN_EXTEND) |
| `RTX_COMM_ARITH` | Commutative binary (PLUS, AND, IOR, XOR) |
| `RTX_BIN_ARITH` | Non-commutative binary (MINUS, DIV, ASHIFTRT) |
| `RTX_BITFIELD_OPS` | Bit-field ops (ZERO_EXTRACT, SIGN_EXTRACT) |
| `RTX_TERNARY` | Three-input (IF_THEN_ELSE, FMA) |
| `RTX_INSN` | Full instructions (INSN, JUMP_INSN, CALL_INSN) |
| `RTX_AUTOINC` | Auto-increment (POST_INC, PRE_DEC) |
| `RTX_EXTRA` | All others (SET, USE, CLOBBER, NOTE, BARRIER, etc.) |

Format characters: `e` (expression), `i` (int), `w` (wide int), `s` (string), `E` (vector of expressions)

## 15.19 Insns

Three insn types:
- `INSN` — non-jump, non-call instruction
- `JUMP_INSN` — jump instruction
- `CALL_INSN` — call instruction

Insn chain operations:
```c
PATTERN(insn)        // The SET or PARALLEL body
INSN_CODE(insn)      // Matched define_insn number
PREV_INSN(insn) / NEXT_INSN(insn)  // Chain navigation
BLOCK_FOR_INSN(insn) // Containing basic block
```

## 15.21 RTL SSA Form

On-the-side SSA for RTL, built on demand. Provides use-def chains, PHI nodes,
and access lists for RTL passes.

### Using RTL SSA in a pass:
```c
auto_rtl_ssa_initializer ssa;
// ssa.function_info() gives access to the RTL SSA form
```

Key types: `rtl_ssa::insn_info`, `rtl_ssa::bb_info`, `rtl_ssa::set_info`,
`rtl_ssa::use_info`, `rtl_ssa::phi_info`, `rtl_ssa::access_info`.

## Chapter 16: Control Flow Graph

### 16.1 Basic Blocks

```c
FOR_EACH_BB_FN (bb, cfun) { ... }
FOR_ALL_BB_FN (bb, cfun)   // includes ENTRY/EXIT

BASIC_BLOCK_FOR_FN (cfun, index)
ENTRY_BLOCK_PTR_FOR_FN (cfun)
EXIT_BLOCK_PTR_FOR_FN (cfun)
```

BB fields: `bb->index`, `bb->preds`, `bb->succs`, `bb->loop_father`

### 16.2 Edges

```c
FOR_EACH_EDGE (e, ei, bb->succs) { ... }

edge_flags: EDGE_FALLTHRU, EDGE_TRUE_VALUE, EDGE_FALSE_VALUE,
            EDGE_ABNORMAL, EDGE_EH, EDGE_DFS_BACK
```

### 16.4 Maintaining the CFG

```c
delete_basic_block (bb)
merge_blocks (bb1, bb2)
split_block (bb, stmt)
make_edge (src, dest, flags)
redirect_edge_and_branch (e, dest)
```

### 16.5 Liveness Information

```c
REGNO_REG_SET_P (reg_set, regno)  // Test membership
REG_SET_TO_HARD_REG_SET          // Convert to hard reg set
```
