---
id: convention-coding-style
title: GCC Coding Style Guide
type: convention
convention_type: coding-style
tags:
  - coding-style
confidence: verified
sources:
  - gccint-coding-conventions
related:
  - convention-changelog
  - convention-patch-format
---

## Formatting

- **Indent**: 2 spaces (no tabs in new code)
- **Line length**: 80 characters
- **Braces**: Opening brace on the same line as function/if/for/while
- **Function calls**: Space before opening paren: `foo (x)`, not `foo(x)`
- **Casts**: Space after cast: `(tree) x`, not `(tree)x`

## Naming

- Functions: `lower_case_with_underscores`
- Structs/classes: `snake_case` or `camelCase` (follow existing code in the file)
- Macros: `UPPER_CASE_WITH_UNDERSCORES`
- Pass names: short, lowercase, descriptive

## Patterns

- `gcc_assert()` — invariants (enabled in `--enable-checking=yes`)
- `gcc_unreachable()` — impossible code paths
- `sorry()` — unimplemented features
- `error()` — user-facing errors
- `fatal_error()` — fatal internal errors

## Memory

- Prefer `new`/`delete` over `malloc`/`free`
- Use `ggc_alloc` for GC-managed memory
- Use `object_allocator` for per-pass temporary allocations

## Type Casts

- `as_a <gassign *> (stmt)` — checked downcast (asserts on wrong type)
- `isa <gassign *> (stmt)` — type test (returns bool)
- `dyn_cast <gassign *> (stmt)` — checked cast returning NULL on mismatch
