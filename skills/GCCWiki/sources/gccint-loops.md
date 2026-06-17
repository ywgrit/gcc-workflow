---
id: gccint-loops
title: "Loop Analysis & SCEV Reference (gccint Ch.17)"
type: source
source_category: gccint-manual
ir_levels: [gimple, rtl]
tags: [scev, loop-optimization, dataflow]
confidence: verified
gccint_sections: "17.1-17.8"
source_file: sources/gccint.md
retrieved_at: 2026-06-11
---

# Loop Analysis & SCEV — Extracted from gccint Chapter 17

## 17.1 Loop Representation

Loops are strongly connected CFG components with one entry block (header).
GCC allows only loops with a single latch — headers of multi-latch loops are split
during analysis.

### Loop tree
- `struct loops` — contains all loops in a function
- `struct loop` — per-loop descriptor with `num` (index), `header`, `latch`
- `loop_father` field on each basic block → innermost containing loop
- Loop containment is a tree: `outer`, `inner`, `next`

### Loop discovery
```c
loop_optimizer_init (flags)     // Analyze loops
loop_optimizer_finalize ()      // Free loop structures
```

Flags:
- `LOOPS_MAY_HAVE_MULTIPLE_LATCHES` — no CFG changes
- `LOOPS_HAVE_PREHEADERS` — single entry edge per loop
- `LOOPS_HAVE_SIMPLE_LATCHES` — single latch successor
- `LOOPS_HAVE_MARKED_IRREDUCIBLE_REGIONS`
- `LOOPS_HAVE_RECORDED_EXITS`

### Iteration
```c
for (auto loop : loops_list (cfun, LI_FROM_INNERMOST))
  { ... }

// Per-BB loop info
bb->loop_father     // Innermost loop
```

## 17.2 Loop Querying

```c
loop_depth (loop)
flow_loop_nested_p (outer, inner)
flow_bb_inside_loop_p (loop, bb)
find_common_loop (loop1, loop2)
superloop_at_depth (loop, depth)
loop_exit_edge_p (edge)
single_exit (loop)                     // NULL if >1 exit
get_loop_exit_edges (loop, &exits)     // All exits
get_loop_body (loop)                   // BBs in DFS order
get_loop_body_in_dom_order (loop)      // BBs in dom order
just_once_each_iteration_p (loop, bb)  // Executed exactly once per iteration
tree_num_loop_insns (loop)             // Estimated insn count (GIMPLE)
```

## 17.3 Loop Manipulation

```c
add_bb_to_loop (bb, loop)
remove_bb_from_loops (bb)
remove_path (edge)                     // Remove edge + dominated blocks
split_loop_exit_edge (edge)            // Preserves LCSSA

// Transformations
create_iv (base, step, var, loop, &gsi, ...)       // Create new IV (GIMPLE)
duplicate_loop_body_to_header_edge (loop, ...)      // Unroll/peel (RTL)
tree_duplicate_loop_body_to_header_edge (loop, ...) // Unroll/peel (GIMPLE)
loop_version (loop, cond, ...)                      // Version a loop
tree_unroll_loop (loop, factor, ...)                // Full unroll (GIMPLE)
```

## 17.4 Loop-Closed SSA Form (LCSSA)

No SSA name is used outside the loop in which it is defined. PHI nodes at loop exits
for values used outside. Only real operands (not virtuals) are kept in LCSSA.

```c
rewrite_into_loop_closed_ssa ()       // Enter LCSSA
verify_loop_closed_ssa ()             // Check LCSSA invariant
```

## 17.5 Scalar Evolutions (SCEV)

Represents results of induction variable analysis on GIMPLE. Declared in
`tree-scalar-evolution.h`.

```c
scev_initialize ()                     // Setup SCEV analysis
scev_finalize ()                       // Cleanup
scev_reset ()                          // Invalidate caches after CFG changes

analyze_scalar_evolution (loop, name)  // Get SCEV for SSA name
instantiate_parameters (loop, chrec)   // Resolve SSA refs in outer loops
resolve_mixers (loop, chrec)           // Resolve only in current loop

simple_iv (loop, loop, name, &base, &step, true)  // Affine IV analysis
```

### SCEV tree nodes
- `SCEV_NOT_KNOWN` — cannot be expressed
- `POLYNOMIAL_CHREC` — `{base, +, step}_loop` (chrec with 3 args: base, step, loop)
- `CHREC_LEFT`, `CHREC_RIGHT`, `CHREC_VARIABLE`

### SCEV predicates
```c
tree_contains_chrecs (expr, &size)
evolution_function_is_affine_p (chrec)
no_evolution_in_loop_p (chrec, loop_num)
```

## 17.6 IV Analysis on RTL

```c
iv_analysis_loop_init (loop)           // Init analysis for a loop
iv_analysis_done ()                    // Cleanup

iv_analyze (insn, reg, &iv)            // Analyze register use
iv_analyze_result (insn, dest, &iv)    // Analyze assignment result
iv_analyze_expr (insn, expr, mode, &iv) // Analyze expression

get_iv_value (&iv, iteration)          // Value at given iteration
```

`struct rtx_iv`: `base`, `step`, `mode`, `extend`, `extend_mode`, `delta`, `mult`,
`first_special`

## 17.7 Number of Iterations Analysis

```c
// GIMPLE
number_of_iterations_exit (loop, exit, &niter_desc, ...)
number_of_latch_executions (loop)      // Single-exit only
find_loop_niter (loop, &exit)

// RTL
check_simple_exit (loop, exit, &desc)
find_simple_exit (loop, &desc)
get_simple_loop_desc (loop)            // Cached version
```

Result structure (`tree_niter_desc` / `niter_desc`):
- `assumptions` — must be true for result to be valid
- `may_be_zero` (GIMPLE) / `noloop_assumptions` (RTL) — loop may exit in first iteration
- `niter` (GIMPLE) / `niter_expr` (RTL) — expression for number of iterations
- `infinite` (RTL only) — loop is infinite

### Constraint flags
- `LOOP_C_INFINITE` — loop known infinite
- `LOOP_C_FINITE` — loop known finite (set by consumers like vectorizer)

## 17.8 Data Dependency Analysis

Located in `tree-data-ref.cc` / `tree-data-ref.h`.

```c
compute_data_dependences_for_loop (loop, compute_self_read,
                                    &datarefs, &dependences)
```

Result types: `data_reference` (with `base_object_info`, `first_location_in_loop`,
aliasing, alignment info) and `data_dependence_relation` (with `are_dependent`,
`subscripts`, `dir_vects`, `dist_vects`, `loop_nest`).

Three handled reference types: ARRAY_REF, INDIRECT_REF, COMPONENT_REF.
