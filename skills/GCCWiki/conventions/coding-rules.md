# GCC Coding Conventions (Summary)

## Formatting
- Indent: 2 spaces (no tabs in new code)
- Line length: 80 characters preferred
- Opening brace on the same line as function/if/for/while
- Space before opening parenthesis in function calls: `foo (x)`, not `foo(x)`
- Space after cast: `(tree) x`, not `(tree)x`

## Naming
- Functions: `lower_case_with_underscores`
- Types (structs, classes): prefer `snake_case` or `camelCase` depending on existing code in the file
- Macros: `UPPER_CASE_WITH_UNDERSCORES`
- Pass names: short, lowercase, descriptive (`mypass`, not `my_optimization_pass`)

## Changelog Format

```
YYYY-MM-DD  Author Name  <email>

    PR <component>/<number>
    * <file1>: (<function>): <description>.
    * <file2>: Likewise.
```

Example:
```
2026-06-09  Author Name  <author@example.com>

    PR tree-optimization/12345
    * tree-ssa-mypass.cc: New file.
    (pass_data_mypass): New pass data.
    (pass_mypass::gate): New.
    (pass_mypass::execute): New.
    (make_pass_mypass): New.
    * passes.def: Add pass_mypass after pass_ccp.
    * Makefile.in (OBJS): Add tree-ssa-mypass.o.
```

## Test Naming

- `gcc.dg/tree-ssa/<passname>-<number>.c` for GIMPLE pass tests
- `gcc.dg/rtl/<passname>-<number>.c` for RTL pass tests
- `gcc.c-torture/execute/pr<NUMBER>.c` for runtime bug fix tests

## Common Patterns

- Use `gcc_assert()` for invariants (enabled in `--enable-checking=yes` builds)
- Use `gcc_unreachable()` for impossible code paths
- Use `sorry()` for unimplemented features, `error()` for user errors, `fatal_error()` for internal errors
- Memory: prefer `new`/`delete` over `malloc`/`free`; use `ggc_alloc` for GC-managed memory
- Cast trees with: `as_a <gassign *> (stmt)`, `isa <gassign *> (stmt)` for checked casts
