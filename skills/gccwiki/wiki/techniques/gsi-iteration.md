---
id: technique-gsi-iteration
title: GIMPLE Statement Iteration Patterns
type: technique
ir_level: gimple
tags:
  - gsi-iteration
  - gimple
aliases:
  - gimple_stmt_iterator
  - GSI
  - statement iterator
  - iterate GIMPLE statements
  - walk statements
  - 遍历 gimple
  - 遍历 statement
  - 遍历 basic block
  - 语句迭代
intents:
  - traverse GIMPLE statements in a basic block
  - walk statements in a basic block
  - modify GIMPLE statement sequence
confidence: verified
sources:
  - gccint-gimple
  - gccint-gimple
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

When replacing a statement, use `gsi_replace()` to keep the statement sequence
consistent and, when requested, move exception-handling metadata from the old
statement to the new one:

```c
gimple *new_stmt = gimple_build_assign (lhs, new_rhs);
gsi_replace (&gsi, new_stmt, true);  // true = move EH information
update_stmt (new_stmt);
```

`gsi_replace()` returns `void`; it updates the statement at the iterator's
current position. Use `update_stmt()` after changing SSA operands, or return a
TODO flag such as `TODO_update_ssa` when the pass needs a broader SSA update.

## Conditional Removal

```c
if (should_remove (stmt))
{
    gsi_remove (&gsi, true);  // true = remove EH information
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

- **Iterator position**: `gsi_remove()` updates the iterator to the next statement. `gsi_replace()` keeps the iterator at the replacement statement.
- **SSA update**: Call `update_stmt()` after modifying one statement's operands, or set `todo_flags_finish = TODO_update_ssa` in pass_data when broader SSA repair is required.
- **Side effects**: Check `gimple_has_side_effects()` before removing statements.
- **Volatile**: Never optimize away volatile-qualified accesses.
