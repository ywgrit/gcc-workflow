# GCC Upstream Patch Checklist

This checklist covers the requirements for a GCC patch submission. Use it before preparing a final patch. **Do NOT submit patches unattended** — upstream submission requires explicit human approval.

## Coding Standards

- [ ] Code follows GCC formatting conventions (2-space indent, 80-char lines, correct brace placement)
- [ ] Function and variable naming consistent with surrounding code
- [ ] No trailing whitespace, no tab characters in new code
- [ ] Uses GCC idioms: `gcc_assert()`, `gcc_unreachable()`, `sorry()`, `error()`, `fatal_error()` appropriately
- [ ] Memory: uses `new`/`delete` or `ggc_alloc` as appropriate, no bare `malloc`/`free`
- [ ] Passes `-Wall -Wextra` without new warnings

## Changelog

- [ ] Entry follows the exact GCC format:
  ```
  YYYY-MM-DD  Author Name  <email>
  
      PR <component>/<number>
      * <file1>: (<function>): <description>.
      * <file2>: Likewise.
  ```
- [ ] Describes what changed, not why (the commit message or PR description covers the why)
- [ ] Lists every modified file, new files marked "New file"
- [ ] Functions listed in parentheses after the filename

## Testsuite

- [ ] New test cases follow naming conventions:
  - `gcc.dg/tree-ssa/<pass>-<num>.c` for GIMPLE pass tests
  - `gcc.dg/rtl/<pass>-<num>.c` for RTL pass tests
  - `gcc.c-torture/execute/pr<NUM>.c` for runtime bug fix tests
- [ ] Each test has appropriate `dg-do` and `dg-options` directives
- [ ] Positive tests verify the optimization fires (`scan-tree-dump`, `scan-rtl-dump`)
- [ ] Negative tests verify the optimization does NOT fire when it shouldn't
- [ ] Bug fix tests include a `main()` that returns 0 on success, calls `__builtin_abort()` on failure
- [ ] Tests pass on x86_64-linux-gnu at minimum

## Documentation

- [ ] New `-f` flag documented in `gcc/doc/invoke.texi`
- [ ] New `--param` knobs documented in `gcc/doc/invoke.texi`
- [ ] New pass mentioned in `gcc/doc/passes.texi` if it is a significant optimization

## Patch Formatting

- [ ] Generated with `git format-patch` against current trunk
- [ ] Patch applies cleanly: `git am 0001-*.patch`
- [ ] Commit message is descriptive (50-char subject, blank line, body wrapped at 72 chars)
- [ ] Signed-off-by present if required by the project

## Testing Before Submission

- [ ] Bootstrap completes on x86_64-linux-gnu
- [ ] `make check-gcc` passes with zero regressions
- [ ] Cross-target smoke test on aarch64 (no ICE)
- [ ] Relevant benchmark suite shows no performance regression

## Submission (Human-Only Step)

- [ ] **Human reviews and approves the patch**
- [ ] Patch sent to `gcc-patches@gcc.gnu.org` (requires subscription)
- [ ] Or attached to the relevant Bugzilla PR
- [ ] Reply to reviewer feedback within the review thread
