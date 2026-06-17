# GCC-Specific Reduction Strategies

## When to Use C-Reduce vs CVise

| Tool | Best For | Speed |
|------|----------|-------|
| **C-Reduce** | General C reduction, simple ICE | Slower but more thorough |
| **CVise** | Large files, complex types, C++ | Faster, more passes |

Start with C-Reduce. If reduction stalls (>1 hour with no progress), switch to CVise with targeted passes.

## CVise Passes for GCC Bugs

### ICE Reduction

Enable these passes:
```
pass_comments          # Remove comments
pass_blank             # Remove blank lines
pass_include_includes  # Try to remove #includes
pass_unused_function   # Remove unused functions
pass_unused_var        # Remove unused variables
pass_unused_typedef    # Remove unused typedefs
pass_simplify_typedef  # Expand typedefs
pass_simplify_if       # Simplify conditionals
pass_simplify_comma    # Remove comma operators
pass_simplify_array    # Simplify array usage
```

Disable these (may break GCC-specific patterns):
```
pass_clang_binary_search  # Uses clang, not GCC
```

### Wrong-Code Reduction

Same as ICE, plus:
```
pass_inline             # Inline functions (preserves behavior)
pass_simplify_fncall    # Simplify function calls
```

## Manual Reduction Checklist

When automated reduction stalls, manually:

1. **Remove includes**: Replace `#include <stdio.h>` with declarations of only the used functions.
2. **Simplify types**: `struct { int a; double b; char c[100]; }` → `struct { int a; }`
3. **Inline called functions**: If a called function is not part of the bug, inline it.
4. **Remove dead code**: Delete code after `return` or in unreachable branches.
5. **Replace complex expressions**: `a * b + c / d` → try removing terms one at a time.
6. **Reduce array sizes**: `int arr[1000]` → `int arr[2]` if only first elements matter.
7. **Remove `__attribute__`**: Try removing `__attribute__((aligned))`, `__attribute__((packed))` etc.

## When to Stop

The test case is "minimal enough" when:
- ≤50 lines, single function
- No `#include` except possibly `<stddef.h>`
- No unused variables, typedefs, or functions
- The bug still reproduces reliably
- Further reduction makes the bug disappear

## Common Pitfalls

| Problem | Solution |
|---------|----------|
| Bug disappears with `-O0` | Wrong interestingness test — compare `-O2` vs `-O0`, not `-O2` vs no compilation |
| Bug depends on struct layout | Keep the struct as-is, reduce other parts |
| Bug depends on specific optimization sequence | Use exact optimization flags, not just `-O2` |
| ICE message changes after reduction | Check for "internal compiler error" substring, not exact message |
| Reduction produces UB | Check with `-fsanitize=undefined` — if new UB appears, the reduction is invalid |
