---
id: migration-gimple-api
title: GIMPLE API Deprecations and Replacements
type: migration
tags:
  - gimple
  - gsi-iteration
  - ssa-update
aliases:
  - bsi_start
  - block_stmt_iterator
  - deprecated GIMPLE API
  - GIMPLE API migration
  - old GIMPLE API
intents:
  - replace bsi APIs with gsi APIs
  - migrate deprecated GIMPLE statement iteration APIs
  - update old GIMPLE API usage
confidence: inferred
sources:
  - gccint-gimple
  - gccint-analysis-ssa
related:
  - technique-gsi-iteration
  - technique-ssa-update
  - component-gimple
---

## Overview

The GIMPLE API has evolved across GCC versions. This page tracks key deprecations
and their replacements.

## Key API Changes

### Statement Iteration

| Old (deprecated) | New |
|---|---|
| `block_stmt_iterator` (bsi) | `gimple_stmt_iterator` (gsi) |
| `bsi_start (bb)` | `gsi_start_bb (bb)` |
| `bsi_stmt (i)` | `gsi_stmt (i)` |
| `bsi_next (&i)` | `gsi_next (&i)` |
| `bsi_remove (&i)` | `gsi_remove (&i, true)` |
| `bsi_replace (&i, stmt)` | `gsi_replace (&i, stmt, true)` |

### SSA Update

| Old | New |
|-----|-----|
| `mark_sym_for_renaming (var)` | Use `update_stmt()` + `TODO_update_ssa` |
| `mark_new_vars_to_rename ()` | `mark_virtual_operands_for_renaming (cfun)` |
| `SSA_NAME_DEF_STMT (name)` | unchanged (still valid) |

### GIMPLE Statement Construction

| Old | New |
|-----|-----|
| `build_gimple_modify_stmt` | `gimple_build_assign` |
| `fold_stmt (&gsi)` | `fold_stmt (&gsi, valueize)` with match.pd integration |
| Direct tree manipulation | Use `gimple_build_*` family |

### GIMPLE Operands

| Old | New |
|-----|-----|
| `GIMPLE_STMT_OPERAND` | `gimple_op (stmt, i)` |
| `get_stmt_operands` | `update_stmt (stmt)` |
| `FOR_EACH_SSA_*_OPERAND` | unchanged (still valid) |

## Source Files

- `gcc/gimple.h` — GIMPLE statement API
- `gcc/gimple-iterator.h` — GSI iterator API
- `gcc/gimple-fold.h` — GIMPLE folding API
