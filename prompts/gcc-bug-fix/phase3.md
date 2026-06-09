# GCC Bug Fix — Phase 3 Prompt

Start from the Phase 2 fix. Run comprehensive regression testing and prepare the patch for upstream submission. The target is **GCC trunk** on **x86_64-linux-gnu**.

## Bug Information

- **Bug report**: Example seed — replace with your actual bug
- **Symptom**: **wrong code** (example seed)
- **Triggering flags**: `-O2 -ftree-vrp` (example seed)
- **Failing pass**: `tree-vrp2` (example seed)
- **Component**: `gcc/value-range.cc` (example seed)
- **Fix from Phase 2**: (example) corrected range multiplication for mixed-sign operands

## Phase 3 Goal

Run comprehensive regression testing, cross-target validation, prepare the upstream patch, and integrate the test case into the GCC testsuite.

### 1. Full Testsuite Run

```bash
cd /path/to/gcc-build

# Quick check: component-specific tests
make check-gcc RUNTESTFLAGS="tree-ssa.exp=vrp*"

# Full GIMPLE optimization tests
make check-gcc RUNTESTFLAGS="tree-ssa.exp dg.exp gcc.dg/torture.exp"

# Full C testsuite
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
```

### 3. Search for Related Bugs

```bash
# Search for similar patterns in the codebase
git grep -l "operator_mult" gcc/
git grep -l "unsigned_p\|signed_p" gcc/value-range*

# Check GCC Bugzilla for related PRs — does this fix resolve others?
```

### 4. Test Case Integration

Add the minimal test case to the GCC testsuite:

```c
/* gcc/testsuite/gcc.dg/tree-ssa/vrp-mixed-sign-mul.c  (example seed — replace with your test path) */
/* { dg-do run } */
/* { dg-options "-O2" } */

/* PR tree-optimization/99999 (example seed — replace with your actual PR)
   Brief description of the bug and how the test verifies the fix. */

/* Minimal test case from Phase 1 — insert your actual reproducer here */
int main() {
    /* Verification that the bug no longer triggers */
    return 0;
}
```

### 5. Upstream-Ready Patch (Dry-Run Only)

Prepare the patch for review. Do NOT submit unattended to gcc-patches or Bugzilla.

```text
0001-Fix-value-range-mixed-sign-multiplication.patch   (example seed — replace with your patch name)
├── gcc/ChangeLog
│   └── PR tree-optimization/99999   (example seed)
│       * tree-vrp.cc (range_op_handler::operator_mult): Handle unsigned
│         overflow for mixed-sign operand multiplication.
├── gcc/value-range.cc
│   └── The actual fix
└── gcc/testsuite/ChangeLog
    └── PR tree-optimization/99999   (example seed)
        * gcc.dg/tree-ssa/vrp-mixed-sign-mul.c: New test.
```

### 6. Final Checklist

- [ ] Full testsuite: zero regressions on x86_64.
- [ ] Cross-target: no ICE on aarch64.
- [ ] Patch follows GCC coding conventions.
- [ ] Changelog entry is in proper format.
- [ ] Test case is minimal and self-contained.
- [ ] `patch-log.jsonl` contains full DAG from Phase 1 through Phase 3.
- [ ] Patch applies cleanly to GCC trunk (`git am 0001-*.patch`).
- [ ] **Dry-run only**: patch prepared but NOT submitted to gcc-patches or Bugzilla.
- [ ] Test oracle re-validated: confirmed the fix addresses a real compiler bug and does not mask undefined behavior.

## Official Acceptance

The fix must pass:
1. **Full testsuite**: zero regressions on x86_64.
2. **Cross-target**: no ICE on aarch64.
3. **Test case**: integrated into `gcc/testsuite/`, self-contained, uses `dg-do run`.
4. **Patch**: follows GCC conventions, applies cleanly to trunk.
5. **Safety**: dry-run only — no unattended submission.

## Workflow Requirements

- Record every commit and its testsuite result in `benchmark.csv`.
- Update `patch-log.jsonl` with final status.
- Use gcc-analysis-skill when analyzing testsuite comparison results.
- Do NOT submit the patch unattended — upstream submission requires explicit human approval.

Before implementing, update the plan:

```text
docs/draft.md
```

Structure the Phase 3 draft:

```
## Phase 2 Fix Summary
### Patch description
### Files changed
### Fix approach

## Testsuite Plan
### Baseline results (pre-fix)
### Expected delta: +1 new test, 0 regressions

## Test Case for Integration
### gcc/testsuite/gcc.dg/tree-ssa/vrp-mixed-sign-mul.c

## Risk Assessment
### Likelihood of regression
### Affected configurations

## Upstream Readiness
### Changelog
### Patch formatting
### Dry-run: not submitted
```

Prepare to run `/humanize:gen-plan` on that draft.
