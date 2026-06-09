# Walkthrough: tree-ssa-math-opts.cc

## Purpose

Performs arithmetic simplification on GIMPLE: reciprocal expansion, sincos optimization, pow expansion, and basic arithmetic folding that `match.pd` does not catch.

## Pass Metadata

- Source: `gcc/tree-ssa-math-opts.cc`
- Pass name: `pass_optimize_bswap` (bswap), `pass_cse_sincos` (sincos), `pass_cse_reciprocals` (reciprocals), `pass_optimize_widening_mul` (widening multiply)
- Gate: `optimize` flag enabled
- LTO: runs at LTO time via `pass_early_math_opts`

## Key API Usage

```c
// Iterate over GIMPLE statements
gimple_stmt_iterator gsi;
for (gsi = gsi_start_bb (bb); !gsi_end_p (gsi); gsi_next (&gsi))
{
    gimple *stmt = gsi_stmt (gsi);

    // Detect builtin calls
    if (is_gimple_call (stmt))
    {
        tree fndecl = gimple_call_fndecl (stmt);
        if (fndecl && fndecl_built_in_p (fndecl, BUILT_IN_SINCOS))
        {
            // Transform
        }
    }
}

// Replace a statement
gimple *new_stmt = gimple_build_assign (lhs, new_rhs);
gsi_replace (&gsi, new_stmt, true);  // true = update SSA
update_stmt (new_stmt);
```

## Pass Registration (from passes.def)

```
NEXT_PASS (pass_cse_sincos);
NEXT_PASS (pass_optimize_bswap);
NEXT_PASS (pass_late_math_opts);
```

## Execution Flow

1. Gate: check `optimize` flag
2. Execute: `execute_cse_sincos()` → walk BBs, match `sincos()` calls, rewrite as separate `sin()` + `cos()` calls
3. Dump: use `-fdump-tree-sincos` for before/after output
4. Verify: the verifier checks SSA form consistency after each pass

## Pattern to Follow for New Passes

1. Define a `pass_data` struct with the pass name, type, and properties
2. Create a class inheriting from `gimple_opt_pass`
3. Implement `gate()` — return true when the pass should run
4. Implement `execute()` — the main transformation logic
5. Register in `passes.def` at the correct position
6. Add dump support via `dump_printf_loc` with `MSG_NOTE | MSG_OPTIMIZED_LOCATIONS`
