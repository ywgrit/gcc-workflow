# Writing a New GIMPLE Pass

## Step-by-Step Guide

### 1. Create the Pass Source File

`gcc/tree-ssa-mypass.cc`:

```c
#include "config.h"
#include "system.h"
#include "coretypes.h"
#include "backend.h"
#include "tree.h"
#include "gimple.h"
#include "tree-pass.h"
#include "gimple-iterator.h"
#include "gimple-fold.h"
#include "tree-dump.h"

namespace {

const pass_data pass_data_mypass = {
    GIMPLE_PASS,              // type
    "mypass",                 // name (used in -fdump-tree-<name>)
    OPTGROUP_NONE,            // optinfo_flags
    TV_NONE,                  // tv_id (timevar)
    PROP_ssa,                 // properties_required
    0,                        // properties_provided
    0,                        // properties_destroyed
    0,                        // todo_flags_start
    TODO_update_ssa           // todo_flags_finish
};

class pass_mypass : public gimple_opt_pass
{
public:
    pass_mypass (gcc::context *ctxt)
        : gimple_opt_pass (pass_data_mypass, ctxt)
    {}

    bool gate (function *) final override
    {
        return optimize >= 1;
    }

    unsigned int execute (function *fun) final override
    {
        basic_block bb;
        FOR_EACH_BB_FN (bb, fun)
        {
            gimple_stmt_iterator gsi;
            for (gsi = gsi_start_bb (bb); !gsi_end_p (gsi); gsi_next (&gsi))
            {
                gimple *stmt = gsi_stmt (gsi);
                // Match and transform
                if (is_gimple_assign (stmt))
                {
                    tree_code code = gimple_assign_rhs_code (stmt);
                    // ... pattern matching ...
                }
            }
        }
        return 0;  // 0 = nothing changed, TODO_update_ssa handles the rest
    }
};

} // anonymous namespace

gimple_opt_pass *
make_pass_mypass (gcc::context *ctxt)
{
    return new pass_mypass (ctxt);
}
```

### 2. Register in passes.def

Insert at the correct position in `gcc/passes.def`:

```
NEXT_PASS (pass_ccp);
NEXT_PASS (pass_mypass);      // <-- NEW
NEXT_PASS (pass_forwprop);
```

### 3. Add to Build System

In `gcc/Makefile.in`, add `tree-ssa-mypass.o` to `OBJS`.

### 4. Add Dump Support

```c
if (dump_file && (dump_flags & TDF_DETAILS))
{
    dump_printf_loc (MSG_NOTE, stmt_location (stmt),
                     "Folding pattern in mypass\n");
    dump_gimple_stmt (MSG_NOTE, TDF_SLIM, stmt, 0);
}
```

Dump flags:
- `-fdump-tree-mypass` — basic dump
- `-fdump-tree-mypass-details` — detailed dump (checks `TDF_DETAILS`)
- `-fdbg-cnt=mypass` — debug counter (requires `DEBUG_COUNTER` registration)

### 5. Add Tests

`gcc/testsuite/gcc.dg/tree-ssa/mypass-1.c`:

```c
/* { dg-do compile } */
/* { dg-options "-O2 -fdump-tree-mypass" } */

int f(int x) { return x * 2; }

/* { dg-final { scan-tree-dump "Folding pattern" "mypass" } } */
```

### 6. Run Tests

```bash
make check-gcc RUNTESTFLAGS="tree-ssa.exp=mypass*"
```

## Common Pitfalls

- **SSA update**: Set `todo_flags_finish = TODO_update_ssa` if you modify statements; use `update_stmt()` after each change.
- **Iterator invalidation**: `gsi_replace()` returns a new iterator — use it. Never use a stale iterator.
- **Side effects**: Check `gimple_has_side_effects()` before transforming — never remove volatile, asm, or calls.
- **Types**: Always verify types with `types_compatible_p()` or `useless_type_conversion_p()` before replacing operands.
- **Gate early**: If your pass has no work to do, return early from `execute()` — don't waste compile time walking empty BBs.
