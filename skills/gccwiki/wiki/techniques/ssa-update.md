---
id: technique-ssa-update
title: SSA Form Update After Transformations
type: technique
ir_level: gimple
tags:
  - ssa-update
  - gimple
aliases:
  - update_stmt
  - TODO_update_ssa
  - SSA update
  - SSA repair
  - repair SSA
  - 更新 SSA
  - 修复 SSA
  - 维护 SSA
  - 替换后更新
intents:
  - after changing GIMPLE operands
  - after replacing GIMPLE statement
  - after gsi_replace
  - modified GIMPLE operands need SSA repair
confidence: verified
sources:
  - gccint-analysis-ssa
  - gccint-analysis-ssa
related:
  - technique-gsi-iteration
  - component-ssa
---

## Overview

After modifying GIMPLE statements, the SSA form must be kept consistent. GCC provides three mechanisms:

## Per-Statement Update

Call `update_stmt()` after modifying a single statement:

```c
gimple_assign_set_rhs1 (stmt, new_rhs);
update_stmt (stmt);
```

This re-computes SSA use/def links and operand caches for the statement.

## Batch Update via TODO Flags

For passes that modify many statements, use the pass_data `todo_flags_finish`:

```c
const pass_data pass_data_my_pass = {
    GIMPLE_PASS,
    "mypass",
    OPTGROUP_NONE,
    TV_NONE,
    PROP_ssa,           // properties_required
    0,                   // properties_provided
    0,                   // properties_destroyed
    0,                   // todo_flags_start
    TODO_update_ssa      // todo_flags_finish — batch update
};
```

Common TODO flags:
- `TODO_update_ssa` — update SSA form after transformation
- `TODO_cleanup_cfg` — cleanup unreachable blocks
- `TODO_verify_ssa` — verify SSA consistency (expensive, use only with `--enable-checking`)

## Creating New SSA Names

When introducing new variables:

```c
tree new_var = create_tmp_reg (TREE_TYPE (old_var), "new");
// Or for SSA names:
tree new_ssa = make_ssa_name (TREE_TYPE (old_var));
```

## Releasing SSA Names

When removing statements that define SSA names:

```c
gsi_remove (&gsi, true);  // true = remove EH information
```

The `true` flag removes exception-handling information associated with the
statement. Use `update_stmt()` or a pass TODO flag for SSA operand maintenance.

## Verification

In `--enable-checking=yes` builds, GCC verifies SSA consistency after each pass. Add:

```c
// In pass_data:
0,                   // todo_flags_start — can set TODO_verify_ssa here
```

This catches SSA inconsistencies early at the cost of compilation time.
