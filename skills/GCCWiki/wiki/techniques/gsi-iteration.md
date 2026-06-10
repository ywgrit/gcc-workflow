---
id: technique-gsi-iteration
title: GIMPLE Statement Iteration Patterns
type: technique
ir_level: gimple
tags:
  - gsi-iteration
  - gimple
confidence: verified
sources:
  - gccint-gimple-api
  - source-tree-ssa-math-opts
related:
  - technique-ssa-update
  - component-gimple
  - pass-forwprop
---

## Overview

`gimple_stmt_iterator` (GSI) is the standard mechanism for traversing and modifying GIMPLE statement sequences within a basic block. Every GIMPLE pass uses GSI iteration.

## Forward Iteration

```c
basic_block bb;
FOR_EACH_BB_FN (bb, fun)
{
    gimple_stmt_iterator gsi;
    for (gsi = gsi_start_bb (bb); !gsi_end_p (gsi); gsi_next (&gsi))
    {
        gimple *stmt = gsi_stmt (gsi);
        // Inspect or transform stmt
    }
}
```

## Statement Replacement

When replacing a statement, always use `gsi_replace()` — it handles SSA bookkeeping:

```c
gimple *new_stmt = gimple_build_assign (lhs, new_rhs);
gsi_replace (&gsi, new_stmt, true);  // true = update SSA
update_stmt (new_stmt);
```

The `gsi_replace` return value is a new iterator — use it, don't keep the old one.

## Conditional Removal

```c
if (should_remove (stmt))
{
    gsi_remove (&gsi, true);  // true = release SSA operands
    // gsi now points to the next statement
}
```

## Inserting Before/After

```c
gsi_insert_before (&gsi, new_stmt, GSI_SAME_STMT);
gsi_insert_after (&gsi, new_stmt, GSI_SAME_STMT);
```

## Edge Iterator Variant

For walking statements in edge order:

```c
gimple_stmt_iterator gsi;
for (gsi = gsi_start_edge (e); !gsi_end_p (gsi); gsi_next (&gsi))
```

## Common Pitfalls

- **Iterator invalidation**: `gsi_replace()` and `gsi_remove()` return a new iterator position. Never continue using the old iterator.
- **SSA update**: Always call `update_stmt()` after modifying a statement, or set `todo_flags_finish = TODO_update_ssa` in pass_data.
- **Side effects**: Check `gimple_has_side_effects()` before removing statements.
- **Volatile**: Never optimize away volatile-qualified accesses.
