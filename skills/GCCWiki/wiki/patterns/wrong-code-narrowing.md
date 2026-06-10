---
id: pattern-wrong-code-narrowing
title: Wrong-Code Bug Narrowing
type: pattern
tags:
  - debug
  - testsuite
symptoms:
  - Correct output at -O0, wrong at -O1 or higher
  - Correct with some -f flags, wrong with others
  - Correct with GCC version X, wrong with version Y
candidate_fixes:
  - pattern-pass-bisection
  - technique-dump-output
  - technique-debug-counter
confidence: verified
sources:
  - gccint-debugging
related:
  - pattern-ice-diagnosis
  - pattern-pass-bisection
---

## Diagnosis Flow

1. **Confirm it's a compiler bug**: Compare `-O0` and `-O2` output — they must differ. Verify the test case has no undefined behavior.
2. **Narrow the optimization level**: Test `-O1`. If it fails, narrow further.
3. **Identify the triggering pass**: Use `-fdisable-tree-*` and `-fdisable-rtl-*` to binary-search for the pass that causes the miscompilation.
4. **Compare dump files**: Generate `-fdump-tree-all` dumps at the last good and first bad pass. Diff them to find the incorrect transformation.
5. **Minimize the test case**: Reduce to under 50 lines, no system headers.

## Key Commands

```bash
# Binary search over passes
for pass in ccp forwprop dom vrp reassoc dse dce phiopt; do
    ./xgcc -B. -O2 -fdisable-tree-${pass} -c test.c
    # Check if output is now correct
done

# Compare dumps at the boundary
diff -u <(./xgcc -B. -O2 -fdump-tree-ccp2 test.c 2>&1) \
        <(./xgcc -B. -O2 -fdump-tree-forwprop2 test.c 2>&1)

# Narrow to a specific transformation with debug counters
./xgcc -B. -O2 -fdbg-cnt=ccp:50 test.c
```

## Test Oracle Validation

Before spending time on root cause, verify the bug is real:
- Check that the test case has no undefined behavior (`-fsanitize=undefined`)
- Check that the test case has no implementation-defined behavior that differs between optimization levels
- Check that `-O0` output is the expected correct output (not just different from `-O2`)
