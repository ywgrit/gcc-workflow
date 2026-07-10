---
id: convention-review-checklist
title: GCC Upstream Patch Review Checklist
type: convention
convention_type: review-checklist
tags:
  - changelog
confidence: verified
sources:
  - gccint
related:
  - convention-patch-format
  - convention-changelog
---

## Scope and Evidence

- The review base is explicit, current, and limited to the task diff
- Every finding cites current file and line evidence and a concrete failure mode
- Historical review comments are search leads, not proof about current code

## Existing API and Redundancy

- Every new or visibility-expanded interface has current callers documented
- Existing helpers, passes, `match.pd`, shared utilities, target hooks, and
  history were searched by both symbol and operation
- Single-caller wrappers, unused or constant-valued parameters, duplicate
  checks, and repeated ownership logic have a demonstrated purpose
- File-local declarations are `static`; shared declarations are in a header

## Transformation Legality

- Tree, GIMPLE, RTL, and SSA kinds are validated before casts or dereferences
- Side effects, volatile accesses, trapping, overflow, aliasing, control
  dependence, and loop-carried dependence are preserved
- Virtual PHIs, VDEF/VUSE, EH and abnormal edges, LTO stages, target modes, and
  unsupported loop or CFG forms are handled where applicable

## SSA, CFG, and memory SSA

- CFG mutations preserve iterator and edge validity
- SSA and memory SSA updates use current pass-manager mechanisms where possible
- Invalidated analyses are identified, recomputed, or conservatively discarded
- Dumps or checking builds validate structural assumptions

## Resource lifetime

- Ownership is traced through success, early-return, and failure paths
- Loop-body arrays, data references, vectors, bitmaps, hashes, and allocated
  objects follow their current API contracts
- Established RAII containers are used when their semantics match the lifetime

## Performance

- The patch avoids repeated whole-function scans and needless analysis
  recomputation in hot compiler paths
- Compile-time cost and generated-code performance are both considered
- Heuristics have evidence and use existing hooks, cost models, options, or
  `--param` rather than unexplained target-independent constants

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
- Positive, negative, boundary, and unsupported cases are covered as applicable
- Test options reach the changed pass and the oracle distinguishes over- and
  under-optimization
- Dump counts are used when pattern presence alone is insufficient
- Runtime oracles avoid undefined behavior, dead computations, and unstable data
- Runtime bug-fix tests include a `main()` returning 0 on success

## Testing

- Bootstrap completes on x86_64-linux-gnu
- `make check-gcc` passes with zero regressions
- Cross-target smoke test on aarch64 (no ICE)

## Documentation

- New flags documented in `gcc/doc/invoke.texi`
- New params documented in `gcc/doc/invoke.texi`
