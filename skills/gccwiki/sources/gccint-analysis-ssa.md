---
id: gccint-analysis-ssa
title: "GIMPLE Analysis & SSA Reference (gccint Ch.14)"
type: source
source_category: gccint-manual
ir_levels: [gimple]
tags: [ssa-update, dom-walk, alias-analysis, value-range]
confidence: verified
gccint_sections: "14.1-14.5"
source_file: sources/gccint.md
retrieved_at: 2026-06-11
---

# Analysis & Optimization of GIMPLE — Extracted from gccint Chapter 14

## 14.1 Annotations

Attributes associated with variables during optimization are stored in annotations linked
to `ann` field in `struct tree_common`.

## 14.2 SSA Operands

Every GIMPLE statement's operands are organized into lists in the statement's annotation.
Each operand is a pointer to VAR_DECL, PARM_DECL or SSA_NAME.

**Real vs Virtual operands:**
- **Real**: `is_gimple_reg` returns true → unambiguous references (local scalars)
- **Virtual**: everything else → VDEF/VUSE for memory (arrays, structs, globals, aliased)

**Definitions:**
- **Killing definition**: overwrites the entire variable (real defs)
- **May definition**: partial or ambiguous write → VDEF with two copies of the variable

Operands updated via `update_stmt()`. SET_USE/SET_DEF update automatically;
bsi_insert/bsi_replace call update_stmt implicitly.

### 14.2.1 Operand Iterators

```c
// Access routines
SINGLE_SSA_TREE_OPERAND (stmt, flags)
SINGLE_SSA_USE_OPERAND (stmt, SSA_ALL_VIRTUAL_USES)
SINGLE_SSA_DEF_OPERAND (stmt, SSA_OP_ALL_DEFS)
ZERO_SSA_OPERANDS (stmt, SSA_OP_ALL_VIRTUALS)
NUM_SSA_OPERANDS (stmt, flags)

// Iterators
FOR_EACH_SSA_TREE_OPERAND (var, stmt, iter, SSA_OP_ALL_OPERANDS)
FOR_EACH_SSA_USE_OPERAND (use_p, stmt, iter, flags)
FOR_EACH_SSA_DEF_OPERAND (def_p, stmt, iter, flags)
```

### 14.2.2 Immediate Uses

```c
has_zero_uses (ssa_var)          // No uses
has_single_use (ssa_var)         // Exactly one use
single_imm_use (ssa_var, &use_p, &stmt)  // Get the single use
num_imm_uses (ssa_var)           // Count uses
PHI_ARG_INDEX_FROM_USE (use_p)   // PHI index from use
USE_STMT (use_p)                 // Statement containing the use

// Iteration
FOR_EACH_IMM_USE_STMT (stmt, iter, ssa_var)
FOR_EACH_IMM_USE_FAST (use_p, iter, ssa_var)
FOR_EACH_IMM_USE_ON_STMT (use_p, iter)
```

## 14.3 Static Single Assignment

### 14.3.1 Preserving SSA form

After transforming code, use these mechanisms to keep SSA form valid:

```c
// In pass_data:
todo_flags_finish = TODO_update_ssa  // Full SSA update

// Manual update:
update_stmt (stmt)                    // Rescan operands of one statement
mark_virtual_operands_for_renaming (cfun)  // Rename virtuals
```

### 14.3.2 Examining SSA_NAME nodes

```c
SSA_NAME_VAR (name)       // Underlying variable
SSA_NAME_VERSION (name)   // Version number
SSA_NAME_DEF_STMT (name)  // Defining statement
SSA_NAME_IS_DEFAULT_DEF (name)  // Is this the default def?
```

### 14.3.3 Walking the Dominator Tree

The dominator walker provides callbacks at each BB:

```c
struct dom_walk_data {
  void (*before_dom_children) (basic_block);
  void (*after_dom_children) (basic_block);
  // ...
};

// Walk dominator tree:
walk_dominator_tree (walk_data, ENTRY_BLOCK_PTR_FOR_FN (cfun));

// Per-statement callback inside before_dom_children:
for (gsi = gsi_start_bb (bb); !gsi_end_p (gsi); gsi_next (&gsi))
  { /* process stmt */ }
```

Walker callbacks are called in this order:
1. Initialize local data for bb and children
2. Before traversing all statements in bb
3. For every statement inside bb
4. After traversing all statements, before recursing into children
5. Recurse into dominator children
6. After recursing into all children (optional BB traversal again)
7. After walking bb's statements and children

## 14.4 Alias Analysis

Four levels:

1. **Memory SSA form** — VDEF/VUSE chains for memory references
2. **Points-to and escape analysis** — `tree-ssa-structalias.cc`, constraint-based
3. **Type-based alias analysis** — TBAA, uses TYPE_CANONICAL
4. **Tree alias-oracle** — `tree-ssa-alias.cc`, query interface

```c
// Alias query functions
alias_sets_conflict_p (set1, set2)
refs_may_alias_p (ref1, ref2)
stmt_may_clobber_ref_p (stmt, ref)
ptr_deref_may_alias_global_p (ptr)
```

## 14.5 Memory Model

GCC distinguishes between:
- **Non-addressable locals**: promoted to SSA registers
- **Addressable locals**: tracked via VDEF/VUSE
- **Globals / statics**: also via VDEF/VUSE
- **Heap / pointed-to memory**: indirect, tracked through points-to

The memory SSA form links VDEFs and VUSEs into a virtual SSA web, enabling
optimizers to track memory state changes across statements.
