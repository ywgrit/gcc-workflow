---
id: technique-scev
title: Scalar Evolution and Induction Variables
type: technique
ir_level: gimple
tags:
  - scev
  - loop-optimization
confidence: verified
sources:
  - gccint-scev
  - source-tree-scalar-evolution
related:
  - pass-scev-cprop
  - component-cfg
---

## Overview

Scalar Evolution (SCEV) analyzes how SSA names evolve across loop iterations. It is the foundation for induction variable optimization, loop bound analysis, and strength reduction.

## Querying SCEV

```c
#include "tree-scalar-evolution.h"

// Analyze a variable's evolution in a loop
tree chrec = analyze_scalar_evolution (loop, ssa_name);

// Get the number of iterations for a loop
tree niter = number_of_latch_executions (loop);
```

## CHREC Types

```c
// Constant (does not change): {5, +, 0}_1
// Linear: {0, +, 1}_1          (i = 0, increments by 1)
// Polynomial: {0, +, 1, +, 2}_1 (quadratic)

if (tree_does_not_contain_chrecs (chrec))
{
    // The value is loop-invariant
}
else if (evolution_function_is_affine_p (chrec))
{
    tree base = CHREC_LEFT (chrec);    // Initial value
    tree step = CHREC_RIGHT (chrec);   // Per-iteration increment
    unsigned loop_num = CHREC_VARIABLE (chrec);  // Loop number
}
```

## Induction Variable Substitution

When you find an affine evolution, you can compute the value at any iteration:

```c
// For {base, +, step}_loop: value_at_iteration = base + step * n
tree value = chrec_apply (CHREC_VARIABLE (chrec), chrec,
                          build_int_cst (sizetype, iteration));
```

## Loop Bound Analysis

```c
loop_p loop = ...;
tree niter = number_of_latch_executions (loop);
if (niter && TREE_CODE (niter) == INTEGER_CST)
{
    // The loop has a known trip count
    unsigned HOST_WIDE_INT count = tree_to_uhwi (niter);
}
```

## Using SCEV in a Pass

```c
#include "tree-scalar-evolution.h"
#include "tree-ssa-loop-niter.h"

// In gate:
return optimize >= 1 && flag_tree_scev_cprop;

// In execute:
loop_optimizer_init (LOOPS_NORMAL);
scev_initialize ();

for (auto loop : loops_list (cfun, 0))
{
    // Query SCEV for variables in this loop
}

scev_finalize ();
loop_optimizer_finalize ();
```

## Common Pitfalls

- **SCEV needs loop info**: Call `loop_optimizer_init()` before `scev_initialize()`
- **Unanalyzable loops**: `chrec_dont_know` means SCEV cannot analyze — don't force a transformation
- **Overflow**: SCEV analysis respects `-fwrapv` and `-fno-strict-overflow`; unsigned IVs are always safe
