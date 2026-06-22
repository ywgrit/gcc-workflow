# GCC Bug Fix — Triage & Diagnose Prompt

Triage and diagnose a GCC bug. The target is **GCC trunk** (development branch) on **x86_64-linux-gnu**. The goal is to understand the bug precisely — **do NOT attempt to fix it in this phase**.

## Bug Information

- **Bug report**: Example seed — replace with your actual bug. (Example: wrong-code at `-O2` due to incorrect range propagation in VRP)
- **GCC version**: trunk at commit abc1234 (example seed — replace with your actual commit)
- **Symptom**: **wrong code** — program produces incorrect output at `-O2`, correct at `-O0` (example seed — replace with your actual symptom: ICE / wrong-code / compile-time hang / rejects-valid / accepts-invalid)
- **Triggering flags**: `-O2` (example — narrow to specific flag)
- **Reported test case**: provided inline or as attachment
- **Reported target**: x86_64-linux-gnu
- **Suspected component**: (example seed) `gcc/tree-vrp.cc` — Value Range Propagation

Example minimal reproducer (seed — replace with your actual test case):

```c
/* Example seed — replace with your actual bug reproducer */
int compute(int x, int y) {
    if (x < 0) return 0;
    if (x > 100) return 100;
    unsigned ux = (unsigned)x;
    int result = ux * y;
    if (result < 0)  /* This branch is eliminated at -O2 */
        return -1;
    return result;
}
```

## Step 1: Reproduce

```bash
cd /path/to/gcc-build
# Confirm the bug
./xgcc -B. -O2 test.c -o test_O2 && ./test_O2; echo $?
./xgcc -B. -O0 test.c -o test_O0 && ./test_O0; echo $?
# Confirm: O2 output ≠ O0 output (for wrong-code) or O2 ICE (for ICE)
```

## Step 2: Validate the Test Oracle

**Before proceeding, confirm this is a compiler bug**, not:
- Undefined behavior in the test case (check with `-fsanitize=undefined`)
- Implementation-defined behavior
- Environmental flakiness (run 10+ times, check consistency)
- A bug already fixed on trunk (test the latest commit)

## Step 3: Identify the Triggering Pass

```bash
# Binary search over individual passes using -fdisable-*
./xgcc -B. -O2 -fdisable-tree-vrp2 test.c -o test
# If disabling VRP2 fixes it → bug is in VRP2
# Otherwise continue binary search over other passes

# Use dump files to find the exact transformation
./xgcc -B. -O2 -fdump-tree-all -c test.c
# Compare dump files between correct (-O0) and wrong (-O2)
diff -u <(./xgcc -B. -O0 -fdump-tree-optimized test.c 2>&1) \
        <(./xgcc -B. -O2 -fdump-tree-optimized test.c 2>&1)
```

Use GCCWiki: `wiki/patterns/pass-bisection.md`, `wiki/techniques/debug-counter.md`

## Step 4: Create a Minimal Reproducer

**Manual reduction**: Remove unrelated functions, variables, includes. Simplify expressions. Replace complex types with `int`, `char`. Goal: under 50 lines, single function.

**Automated reduction** (for complex cases, use `creduce-skill`):

```bash
cat > interestingness.sh << 'EOF'
#!/bin/bash
set -e; ulimit -t 30
/path/to/gcc-build/xgcc -B/path/to/gcc-build -O2 test.c -o test_O2
/path/to/gcc-build/xgcc -B/path/to/gcc-build -O0 test.c -o test_O0
test "$(./test_O2)" != "$(./test_O0)"
EOF
chmod +x interestingness.sh
creduce ./interestingness.sh test.c
```

## Step 5: (Optional) Bisect to Find the Introducing Commit

```bash
git bisect start
git bisect bad <current-commit>
git bisect good <known-good-commit>
# At each step: rebuild cc1, test
git bisect run ~/scripts/test-bug.sh
```

## Step 6: Root Cause Analysis

### Analyze with GDB

```bash
gdb --args ./xgcc -B. -O2 -c test-min.c
(gdb) break tree-vrp.cc:1234    # at suspected location
(gdb) run
(gdb) print value_range
```

### Trace Through Dump Files

Compare dump files at each pass boundary between correct and wrong compilation:

```bash
./xgcc -B. -O0 -fdump-tree-all -c test-min.c
./xgcc -B. -O2 -fdump-tree-all -c test-min.c
# Find the first pass where the IR diverges
```

Use `gcc-analysis-skill`: `dump-files/diffing-dumps.md`

### Classify the Root Cause

Common root cause categories:
- **Logic error in optimization**: incorrect condition, missing legality check
- **Missing bounds check**: null pointer, out-of-bounds access
- **Missing case in switch**: unhandled tree code or rtx code
- **Incorrect assumption**: the pass assumes something that isn't guaranteed
- **Interaction with another pass**: the pass doesn't handle IR modified by a previous pass

## Acceptance Criteria

- [ ] Bug confirmed on current GCC trunk.
- [ ] Test oracle validated (confirmed compiler bug, not UB).
- [ ] Triggering pass identified.
- [ ] Minimal test case produced (≤50 lines, single function, no system headers).
- [ ] Root cause identified and clearly documented.
- [ ] (Optional) Introducing commit found via bisect.

## Workflow Requirements

- Use GCCWiki for research on pass behavior, dump file interpretation, and debugging techniques.
- Use `creduce-skill` for automated test case reduction when the initial reproducer is large.
- Use `gcc-analysis-skill` for dump file comparison and analysis.
- Record findings — but do NOT make code changes.

## Deliverable

Write the triage and diagnosis report to `docs/triage.md`:

```
## Bug Characterization
### Symptom & Triggering Conditions
### Identified Failing Pass
### Minimal Reproducer

## Root Cause Analysis
### What the Pass Is Doing Wrong
### Why the Existing Code Fails for This Case
### Relevant Source Files and Functions

## Next Steps
### Proposed Fix Direction (conceptual only)
### Regression Risks to Watch For
```

After this phase, the diagnosis report serves as input to `fix.md` for implementing the fix.
