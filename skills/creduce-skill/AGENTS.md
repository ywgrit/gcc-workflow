# creduce-skill — Agent Instructions

Automated test case reduction for GCC bug fixing using C-Reduce and CVise.

## When to Use

- Reducing an ICE test case
- Reducing a wrong-code miscompilation test case
- Reducing a compiler timeout/hang test case
- Writing interestingness tests for C-Reduce/CVise

## Templates

Use the provided templates as starting points:

- `templates/interestingness-ice.sh` — for Internal Compiler Errors
- `templates/interestingness-wrong-code.sh` — for wrong-code miscompilations

Customize `GCC`, `GCC_BAD_FLAGS`, `GCC_GOOD_FLAGS` variables for the specific bug.

## Strategy

1. Start with C-Reduce for general reduction
2. If reduction stalls (>1 hour), switch to CVise with targeted passes (see `gcc-specific/reduction-strategies.md`)
3. Stop when the test case is ≤50 lines, single function, no system headers
4. Always verify the reduced test case still reproduces the bug

## Quality Rules

- Never reduce past the point where the bug disappears
- Check reduced test cases with `-fsanitize=undefined` to ensure no new UB was introduced
- The reduced test case should be suitable for `gcc/testsuite/`
