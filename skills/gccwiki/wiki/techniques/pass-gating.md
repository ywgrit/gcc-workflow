---
id: technique-pass-gating
title: Pass Gate Functions and Early Exit
type: technique
ir_level: gimple
tags:
  - pass-gating
confidence: verified
sources:
  - gccint-pass-manager
  - gccint-pass-manager
related:
  - component-passes
  - technique-dump-output
---

## Overview

Every GCC pass has a `gate()` function that determines whether the pass should run. A well-designed gate avoids wasted work when the pass cannot fire.

## Gate Function Pattern

```c
bool gate (function *) final override
{
    // Only run at -O1 and above
    return optimize >= 1;
}
```

## Common Gate Conditions

```c
// Optimization level
return optimize > 0;

// Flag check
return flag_tree_vrp && optimize > 0;

// Profile data available
return optimize > 0 && profile_info != NULL;

// Language check (GIMPLE passes only see C/C++)
// Use flag_strict_aliasing, flag_wrapv, etc.
```

## Early Exit in execute()

Beyond the gate, `execute()` should exit early when there is nothing to do:

```c
unsigned int execute (function *fun) final override
{
    bool changed = false;
    basic_block bb;

    FOR_EACH_BB_FN (bb, fun)
    {
        // Check if BB has relevant statements
        bool has_candidates = false;
        for (gimple_stmt_iterator gsi = gsi_start_bb (bb);
             !gsi_end_p (gsi); gsi_next (&gsi))
        {
            if (is_candidate (gsi_stmt (gsi)))
            {
                has_candidates = true;
                break;
            }
        }
        if (!has_candidates)
            continue;
        // Process candidates
    }
    return changed ? TODO_update_ssa : 0;
}
```

## Pass Ordering Considerations

The gate runs before `execute()`. If your pass depends on another pass having run (e.g., CCP for constant propagation), verify that ordering in `passes.def`.

## Gate + Param Tuning

Combine with `--param` for user control:

```c
bool gate (function *) final override
{
    return optimize >= param_my_pass_min_level;
}
```

Declare the param in `gcc/params.opt`.
