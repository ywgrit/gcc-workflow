---
id: technique-dump-output
title: Dump File Output and Debugging
type: technique
ir_level: gimple
tags:
  - dump-output
  - debug
aliases:
  - dump_file
  - dump_printf
  - dump_printf_loc
  - dump output
  - -fdump-tree
  - -fdump-rtl
intents:
  - write diagnostics to a GCC dump file
  - add pass dump output
  - inspect pass behavior with fdump flags
confidence: verified
sources:
  - gccint
  - gccint
related:
  - technique-debug-counter
  - technique-pass-gating
---

## Overview

GCC provides a dump-file infrastructure that lets passes write before/after IR snapshots and diagnostic messages, controlled by `-fdump-*` flags.

## Pass Registration for Dumps

The pass name in `pass_data` determines the dump flag:

```c
const pass_data pass_data_my_pass = {
    GIMPLE_PASS,
    "my_pass",    // ← -fdump-tree-my_pass
    ...
};
```

Users invoke: `-fdump-tree-my_pass` (basic), `-fdump-tree-my_pass-details` (detailed).

## Writing to Dump Files

```c
// Basic dump (always written)
if (dump_file)
{
    fprintf (dump_file, "Processing function %s\n",
             function_name (fun));
}

// Detailed dump (-details flag)
if (dump_file && (dump_flags & TDF_DETAILS))
{
    dump_printf_loc (MSG_NOTE, stmt_location (stmt),
                     "Folding pattern: x * 2 -> x + x\n");
    dump_gimple_stmt (MSG_NOTE, TDF_SLIM, stmt, 0);
}
```

## Dump Flags

| Flag | Meaning | Enabled By |
|---|---|---|
| `TDF_DETAILS` | Verbose per-statement output | `-details` |
| `TDF_SLIM` | Compact statement representation | Always available |
| `TDF_ALIAS` | Alias information | `-details-alias` |
| `TDF_BLOCKS` | Basic block structure | `-details-blocks` |

## Dump Function Variants

```c
dump_printf (MSG_NOTE, "simple message\n");
dump_printf_loc (MSG_NOTE, location, "message at location\n");
dump_gimple_stmt (MSG_NOTE, TDF_SLIM, stmt, 0);
dump_generic_expr (MSG_NOTE, TDF_SLIM, tree_expr);
```

## Common Pattern

Every pass should dump a function header and per-transformation messages:

```c
unsigned int execute (function *fun) final override
{
    if (dump_file && (dump_flags & TDF_DETAILS))
        fprintf (dump_file, ";; Function %s\n",
                 function_name (fun));

    // ... transformations ...

    if (dump_file && (dump_flags & TDF_DETAILS))
        fprintf (dump_file, ";; Transformed %d statements\n", count);

    return 0;
}
```
