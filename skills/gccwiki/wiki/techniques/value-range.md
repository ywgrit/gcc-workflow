---
id: technique-value-range
title: Value Range Queries and Folding
type: technique
ir_level: gimple
tags:
  - value-range
  - fold-const
aliases:
  - get_range_query
  - range_of_expr
  - get_global_range_query
  - value range query
  - range folding
intents:
  - use value ranges to fold conditions
  - prove branch condition with ranges
  - 判断条件恒真
  - get_range_query 怎么用
confidence: verified
sources:
  - gccint-analysis-ssa
  - gccint-analysis-ssa
  - gccint-analysis-ssa
related:
  - pass-vrp
  - component-value-range
  - technique-fold-const
---

## Overview

GCC's value-range infrastructure tracks the possible values of SSA names. Passes can query ranges to simplify conditionals, eliminate bounds checks, and fold arithmetic.

## Core Types

```c
// Integer range
value_range vr;
get_range_query (cfun)->range_of_expr (vr, expr);

// Modern API (irange / prange / frange)
int_range<2> r;
get_global_range_query ()->range_of_expr (r, ssa_name);
```

## Querying Ranges

```c
value_range vr;
if (get_range_query (cfun)->range_of_expr (vr, ssa_name))
{
    if (vr.undefined_p ())
        ;  // No possible values
    else if (vr.varying_p ())
        ;  // All values possible
    else
    {
        wide_int lo = vr.lower_bound ();
        wide_int hi = vr.upper_bound ();
        // Use the range
    }
}
```

## Using Ranges to Simplify

```c
// If the range of x is [0, 10], then x < 100 is always true
int_range<2> r;
if (get_range_query (cfun)->range_of_expr (r, x)
    && !r.undefined_p () && !r.varying_p ())
{
    if (wi::ltu_p (r.upper_bound (), wi::uhwi (100, TYPE_PRECISION (type))))
    {
        // x < 100 is always true — fold to 1
        replace_with_true ();
    }
}
```

## Range Arithmetic

```c
// Range of a + b given ranges of a and b
int_range<2> r_a, r_b, r_result;
get_range_query (cfun)->range_of_expr (r_a, a);
get_range_query (cfun)->range_of_expr (r_b, b);
range_op_handler (PLUS_EXPR).fold_range (r_result, type, r_a, r_b);
```

## Common Pitfalls

- **Signed overflow is UB**: VRP assumes signed arithmetic does not overflow. If overflow is possible, use unsigned types.
- **Undefined values**: `vr.undefined_p()` means the value is provably unreachable — not the same as unknown.
- **Varying ranges**: `vr.varying_p()` means no useful range information — don't attempt to fold.
- **Range precision**: Ranges are type-precision-aware. A `signed char` range `[0, 127]` is narrower than `int` range `[0, 127]`.
