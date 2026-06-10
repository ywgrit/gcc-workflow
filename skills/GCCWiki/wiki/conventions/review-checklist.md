---
id: convention-review-checklist
title: GCC Upstream Patch Review Checklist
type: convention
convention_type: review-checklist
tags:
  - changelog
confidence: verified
sources:
  - gccint-contribute
related:
  - convention-patch-format
  - convention-changelog
---

## Coding Standards

- Code follows GCC formatting conventions
- Function and variable naming is consistent with surrounding code
- No trailing whitespace or tab characters
- Uses GCC idioms: `gcc_assert()`, `gcc_unreachable()`

## Changelog

- Entry follows the exact GCC format
- Describes what changed (not why)
- Lists every modified file
- Functions listed in parentheses

## Testsuite

- New tests follow naming conventions
- Each test has appropriate `dg-do` and `dg-options`
- Positive tests verify the optimization fires
- Negative tests verify it does NOT fire incorrectly
- Bug fix tests include a `main()` returning 0 on success

## Testing

- Bootstrap completes on x86_64-linux-gnu
- `make check-gcc` passes with zero regressions
- Cross-target smoke test on aarch64 (no ICE)

## Documentation

- New flags documented in `gcc/doc/invoke.texi`
- New params documented in `gcc/doc/invoke.texi`
