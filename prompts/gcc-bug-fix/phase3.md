# GCC Bug Fix — Phase 3 Prompt

Start from the Phase 2 fix. Run comprehensive regression testing and prepare the patch for upstream submission. The target is **GCC trunk** on **x86_64-linux-gnu**.

## Bug Information

- **Bug report**: PR tree-optimization/118456 (wrong code at -O2 due to overly aggressive VRP range propagation)
- **Symptom**: **wrong code** — unsigned-to-signed conversion range incorrectly computed
- **Triggering flags**: `-O2 -ftree-vrp`
- **Failing pass**: `tree-vrp2`
- **Component**: `gcc/value-range.cc`
- **Fix from Phase 2**: corrected `operator_mult` to handle unsigned overflow semantics for mixed-sign operands

From Phase 2, the fix patch (summary):

```diff
--- a/gcc/value-range.cc
+++ b/gcc/value-range.cc
@@ -XXXX,XX +XXXX,XX @@ range_op_handler::operator_mult (const vrange &r1, const vrange &r2)
   // ... existing range multiplication logic ...
+  // Handle mixed-sign multiplication: when one operand is unsigned,
+  // the result range must account for wrap semantics, not UB.
+  if (r1.unsigned_p () != r2.unsigned_p ())
+    return range_for_mixed_sign_mult (r1, r2);
```

## Phase 3 Goal

Run comprehensive regression testing, cross-target validation, prepare the upstream patch, and integrate the test case into the GCC testsuite.

### 1. Full Testsuite Run

```bash
cd /tmp/gcc-build

# Quick check: VRP-specific tests
make check-gcc RUNTESTFLAGS="tree-ssa.exp=vrp*"

# Full GIMPLE optimization tests
make check-gcc RUNTESTFLAGS="tree-ssa.exp dg.exp gcc.dg/torture.exp"

# Full C testsuite (takes ~30 minutes)
make -j$(nproc) check-gcc RUNTESTFLAGS="dg.exp"

# Compare against pre-fix baseline
contrib/compare_tests /path/to/baseline/sumfiles /path/to/new/sumfiles
```

### 2. Target Cross-Testing

```bash
# aarch64 cross-compilation: verify no ICE
/path/to/aarch64-gcc/xgcc -B/path/to/aarch64-gcc/gcc \
  -O2 -c minimal.c -o minimal.o
# Must not ICE on the other target

# If aarch64 native testing is available:
# Run the minimal test case and VRP testsuite on aarch64
```

### 3. Search for Related Bugs

```bash
# Search GCC Bugzilla for related VRP range issues
# Check if the fix resolves any other open PRs

# Search for similar patterns in the codebase
git grep -l "operator_mult" gcc/
git grep -l "unsigned_p\|signed_p" gcc/value-range*
```

### 4. Test Case Integration

Add the minimal test case to the GCC testsuite:

```c
/* gcc/testsuite/gcc.dg/tree-ssa/pr118456.c */

/* { dg-do run } */
/* { dg-options "-O2" } */

/* PR tree-optimization/118456 */
/* VRP incorrectly eliminated a conditional branch due to
   mishandling of unsigned overflow in range multiplication
   with mixed signedness operands.  */

int compute(int x, int y) {
    if (x < 0) return 0;
    if (x > 100) return 100;
    unsigned ux = (unsigned)x;
    int result = ux * y;
    if (result < 0)
        return -1;
    return result;
}

int main() {
    if (compute(50, 50000000) != -1)
        __builtin_abort();
    if (compute(0, 0) != 0)
        __builtin_abort();
    if (compute(100, 1) != 100)
        __builtin_abort();
    return 0;
}
```

### 5. Upstream-Ready Patch

```text
0001-Fix-VRP-range-multiplication-for-mixed-sign-operands.patch
├── gcc/ChangeLog
│   └── PR tree-optimization/118456
│       * value-range.cc (range_op_handler::operator_mult):
│       Handle unsigned overflow for mixed-sign operand
│       multiplication. Add range_for_mixed_sign_mult helper.
│       * value-range.h (range_for_mixed_sign_mult): Declare.
├── gcc/value-range.cc
│   └── Fix in operator_mult (range_for_mixed_sign_mult helper)
├── gcc/value-range.h
│   └── Declaration of range_for_mixed_sign_mult
└── gcc/testsuite/ChangeLog
    └── PR tree-optimization/118456
        * gcc.dg/tree-ssa/pr118456.c: New test.
```

### 6. Final Checklist

- [ ] Full testsuite: zero regressions on x86_64.
- [ ] Cross-target: no ICE on aarch64.
- [ ] Patch follows GCC coding conventions.
- [ ] Changelog entry is in proper format.
- [ ] Test case is minimal, self-contained, and uses `dg-do run`.
- [ ] `patch-log.jsonl` contains full DAG from Phase 1 through Phase 3.
- [ ] Patch applies cleanly to GCC trunk (`git am 0001-*.patch`).

## Workflow Requirements

- Record every commit and its testsuite result in `benchmark.csv`.
- Update `patch-log.jsonl` with final status.
- Use gcc-analysis-skill when analyzing testsuite comparison results.
- Do not submit the patch to gcc-patches until all checklist items are confirmed.

Before implementing, update the plan:

```text
docs/draft.md
```

Structure the Phase 3 draft:

```
## Phase 2 Fix Summary
### Patch description
### Files changed: gcc/value-range.cc, gcc/value-range.h
### Fix approach: handle unsigned overflow in mixed-sign MULT_EXPR

## Testsuite Plan
### Baseline results (pre-fix): X pass, Y fail, Z unsupported
### Expected delta: +1 pass (new test), 0 regressions
### Full testsuite command and expected runtime

## Test Case for Integration
### gcc/testsuite/gcc.dg/tree-ssa/pr118456.c
### (dg-do run, dg-options "-O2")

## Risk Assessment
### Likelihood of regression: low (change is limited to one operator handler)
### Affected configurations: x86_64, aarch64
### Related Bugzilla PRs to monitor: PR XXXXX, PR YYYYY
```

Prepare to run `/humanize:gen-plan` on that draft.
