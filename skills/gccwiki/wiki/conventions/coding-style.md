---
id: convention-coding-style
title: GCC Coding Style Guide
type: convention
convention_type: coding-style
tags:
  - coding-style
confidence: verified
sources:
  - gccint
related:
  - convention-changelog
  - convention-patch-format
---

## Formatting

- **Indent**: Use GNU two-space indentation and follow the surrounding GCC code
- **Line length**: GCC source lines must not exceed 80 characters
- **Function definitions**: Function definitions start in column one. Put the
  function name at column one and its opening brace starts in column one on the
  following line
- **Control blocks**: Put a multi-line block's opening brace on the following
  line at the GNU indentation level, not on the control statement line
- **Function calls**: Space before opening paren: `foo (x)`, not `foo(x)`
- **Casts**: Space after cast: `(tree) x`, not `(tree)x`

## Naming

- Functions: `lower_case_with_underscores`
- Types and identifiers: use lower-case words separated by underscores unless a
  language or subsystem convention requires otherwise
- Macros: `UPPER_CASE_WITH_UNDERSCORES`
- Pass names: short, lowercase, descriptive
- External function prototypes belong in headers; do not duplicate them in
  implementation files

## Patterns

- `gcc_assert()` — invariants (enabled in `--enable-checking=yes`)
- `gcc_unreachable()` — impossible code paths
- `sorry()` — unimplemented features
- `error()` — user-facing errors
- `fatal_error()` — fatal internal errors

## Ownership

- Follow the current API's ownership contract rather than applying a blanket
  `new`/`delete` or `malloc`/`free` preference
- Prefer established RAII containers such as `auto_vec`, `auto_delete_vec`, and
  `auto_bitmap` when they match the required lifetime
- Use `ggc_alloc` only for objects intended to have GCC garbage-collected lifetime
- Use `object_allocator` when the surrounding subsystem uses it for the same
  allocation pattern

## Type Casts

- `as_a <gassign *> (stmt)` — checked downcast (asserts on wrong type)
- `isa <gassign *> (stmt)` — type test (returns bool)
- `dyn_cast <gassign *> (stmt)` — checked cast returning NULL on mismatch

## Authoritative References

- [GCC Coding Conventions](https://gcc.gnu.org/codingconventions.html)
- [GNU Coding Standards: Formatting](https://www.gnu.org/prep/standards/html_node/Formatting.html)
