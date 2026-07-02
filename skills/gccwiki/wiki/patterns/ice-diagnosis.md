---
id: pattern-ice-diagnosis
title: Internal Compiler Error Diagnosis
type: pattern
tags:
  - debug
  - testsuite
aliases:
  - ICE
  - internal compiler error
  - compiler crash
  - segmentation fault
  - diagnose ICE
intents:
  - diagnose internal compiler error
  - reproduce ICE with preprocessed source
  - identify failing compiler pass after crash
symptoms:
  - "ICE message in compiler output"
  - "internal compiler error in build log"
  - "segmentation fault during compilation"
candidate_fixes:
  - technique-dump-output
  - technique-debug-counter
  - pattern-pass-bisection
confidence: verified
sources:
  - gccint
related:
  - pattern-pass-bisection
  - pattern-wrong-code-narrowing
---

## Diagnosis Flow

1. **Capture the ICE message**: The backtrace in the ICE output points to the failing file and line
2. **Get a preprocessed source**: `gcc -E -O2 bug.c > bug.i` — this freezes the include state
3. **Reproduce with cc1 directly**: `./cc1 -O2 -fpreprocessed bug.i -o /dev/null` — faster iteration than going through the driver
4. **Get a GDB backtrace**: `gdb --args ./cc1 -O2 -fpreprocessed bug.i -o /dev/null`, then `run`, then `bt full`
5. **Identify the failing pass**: The backtrace function name usually indicates which pass crashed
6. **Bisect with -fdisable-***: Confirm the pass by disabling it

## Key Commands

```bash
# Preprocess
gcc -E -O2 test.c > test.i

# Reproduce with cc1
./xgcc -B. -O2 -fpreprocessed test.i -o /dev/null

# GDB backtrace
gdb --args ./cc1 -O2 -fpreprocessed test.i -o /dev/null
(gdb) run
(gdb) bt full

# Pass bisection
./xgcc -B. -O2 -fdisable-tree-ccp3 -c test.c  # Disable CCP (3rd instance)
```

## Common ICE Causes

- **NULL pointer dereference**: A tree/gimple node is NULL when expected
- **Assertion failure**: `gcc_assert()` fires — check the condition
- **Iterator invalidation**: Using a stale `gimple_stmt_iterator` after modification
- **Type mismatch**: Building a GIMPLE statement with incompatible types
- **Missing SSA update**: `update_stmt()` not called after modification
