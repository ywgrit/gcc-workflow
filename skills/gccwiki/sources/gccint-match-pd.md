---
id: gccint-match-pd
title: "Match-and-Simplify Reference (gccint Ch.27)"
type: source
source_category: gccint-manual
ir_levels: [gimple]
tags: [match-pd, fold-const]
confidence: verified
gccint_sections: "27.1-27.2"
source_file: sources/gccint.md
retrieved_at: 2026-06-11
---

# Match and Simplify — Extracted from gccint Chapter 27

## Purpose

The match-and-simplify framework (in `match.pd`) provides a declarative way to:
1. Unify expression simplifications spread over separate files
2. Allow cheap building and simplifying of non-trivial GIMPLE expressions

## 27.1 GIMPLE API

```c
// Build and fold — returns simplified result
gimple_build (ctx, ...)     // Build + fold, may return larger sequence
gimple_simplify (code, type, op0, op1, ...)  // Try simplification

// Match a pattern
gimple_match (t, code, type, op0, op1)  // Returns true if pattern matches
```

## 27.2 The Language (match.pd syntax)

### Simplification rule:
```
(simplify
  (pattern)
  (replacement))
```

### Match expressions:

| Expression | Meaning |
|-----------|---------|
| `(plus @0 @1)` | Match PLUS_EXPR with operands @0, @1 |
| `(plus:c @0 @1)` | Commutative match |
| `(negate (negate @0))` | Nested pattern |
| `(bit_and @0 integer_onep)` | Match specific constant |
| `(cond @0 @1 @2)` | COND_EXPR |
| `(nop_convert @0)` | Type conversion |

### Conditionals:
```
(simplify
  (plus @0 integer_zerop)
  (if (!HONOR_SIGNED_ZEROS (type)))
  @0)
```

### Captures:
- `@0`, `@1`, ... — operand captures
- `@0` — the first occurrence captures; subsequent references match the same value
- `integer_onep`, `integer_zerop` — predicate-based constant matching

### for iterators:
```
(for op (plus minus)
  (simplify
    (op @0 integer_zerop)
    @0))
```

### With expressions:
```
(with {
  tree t = ...;  // C++ helper code
}
(simplify ...))
```

### match patterns (predicate definition):
```
(match (negate_expr_p @0)
  (negate @0))
(match (negate_expr_p @0)
  (minus @1 @0))
```

### GIMPLE-specific predicates:
- `single_use (@0)` — value used exactly once
- `has_single_use (@0)` — same as above
- `types_match (@0, @1)` — types are compatible
