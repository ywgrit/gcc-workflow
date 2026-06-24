---
id: technique-fold-const
title: Constant Folding APIs
type: technique
ir_level: gimple
tags:
  - fold-const
confidence: verified
sources:
  - gccint-generic
  - gccint-generic
related:
  - component-fold-const
  - technique-match-pd
  - technique-value-range
---

## Overview

GCC's constant folding infrastructure evaluates expressions at compile time when operands are known constants. Passes should use `fold_build2` and friends instead of manually simplifying arithmetic.

## Core Functions

```c
// Binary operation folding
tree result = fold_build2 (PLUS_EXPR, type, op0, op1);
tree result = fold_build2 (MULT_EXPR, type, op0, op1);

// Unary operation folding
tree result = fold_build1 (NEGATE_EXPR, type, op0);

// Ternary
tree result = fold_build3 (COND_EXPR, type, cond, true_val, false_val);

// Convert
tree result = fold_convert (target_type, expr);
```

## With GIMPLE Statements

```c
gimple *stmt = gsi_stmt (gsi);
tree rhs = fold_build2 (gimple_assign_rhs_code (stmt),
                        TREE_TYPE (gimple_assign_lhs (stmt)),
                        gimple_assign_rhs1 (stmt),
                        gimple_assign_rhs2 (stmt));
if (TREE_CODE (rhs) != gimple_assign_rhs_code (stmt))
{
    // The operation folded — replace the statement
    gimple_assign_set_rhs_from_tree (&gsi, rhs);
    update_stmt (gsi_stmt (gsi));
}
```

## Folding with Value Ranges

Combine fold with range information:

```c
int_range<2> r;
if (get_range_query (cfun)->range_of_expr (r, op0)
    && r.singleton_p ())
{
    // op0 is constant — fold
    tree folded = fold_build2 (code, type,
                               wide_int_to_tree (type, r.lower_bound ()),
                               op1);
    // Replace if simplified
}
```

## fold_convert vs build1

- `fold_convert (type, expr)` — tries to simplify the conversion
- `build1 (NOP_EXPR, type, expr)` — just builds the conversion node, no simplification

Always prefer `fold_convert` unless you specifically need an unfolded node.

## Common Fold Patterns

```c
// x + 0 → x
fold_build2 (PLUS_EXPR, type, x, integer_zero_node);

// x * 1 → x
fold_build2 (MULT_EXPR, type, x, integer_one_node);

// x & 0 → 0
fold_build2 (BIT_AND_EXPR, type, x, integer_zero_node);
```

These are handled automatically by `fold_build2` — no manual check needed.
