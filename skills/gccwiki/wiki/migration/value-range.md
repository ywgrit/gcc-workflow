---
id: migration-value-range
title: Value Range Infrastructure Changes
type: migration
tags:
  - value-range
  - gimple
aliases:
  - old value_range
  - vrange
  - irange migration
  - frange migration
  - value range migration
intents:
  - migrate old value_range code to modern range classes
  - replace value_range with irange frange or prange
  - understand value range API changes
confidence: inferred
sources:
  - gccint-pass-manager
  - gccint-analysis-ssa
related:
  - technique-value-range
  - pass-vrp
  - component-value-range
---

## Overview

GCC's value range infrastructure has been significantly reworked. The old `value_range`
class has been replaced with a class hierarchy.

## Key Changes

### Old → New Type Hierarchy

| Old | New |
|-----|-----|
| `value_range` (single type) | `vrange` (abstract base) |
| — | `irange` (integer ranges) |
| — | `frange` (floating-point ranges) |
| — | `prange` (pointer ranges) |

### Key API Changes

| Old API | New API |
|---------|---------|
| `value_range vr;` | `int_range<1> r;` or `int_range<2> r;` |
| `vr.set (min, max)` | `r.set (type, min, max)` |
| `vr.varying_p ()` | `r.varying_p ()` |
| `vr.undefined_p ()` | `r.undefined_p ()` |
| `vr.singleton_p (&cst)` | `r.singleton_p (&cst)` |
| `vr.contains_p (cst)` | `r.contains_p (cst)` |
| `vr.union_ (other)` | `r.union_ (other)` |
| `vr.intersect (other)` | `r.intersect (other)` |

### VRP Pass Changes

| Old | New |
|-----|-----|
| `pass_vrp` (single pass) | `pass_vrp` + `pass_vrp2` (two runs) |
| `vrp_prop` in `tree-vrp.cc` | `tree-vrp.cc` still main file, uses new API |
| `get_value_range (name)` | `get_range_query(cfun)->range_of_expr(r, name, stmt)` |

## Source Files

- `gcc/value-range.h` — vrange/irange/frange declarations
- `gcc/value-range.cc` — value range operations
- `gcc/tree-vrp.cc` — VRP pass
- `gcc/gimple-range*.cc` — GIMPLE range analysis (ranger)
