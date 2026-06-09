# GCC Bug Fix — Phase 2 Prompt

Start from the Phase 1 triage results. Analyze the root cause and develop a correct fix. The target is **GCC trunk** on **x86_64-linux-gnu**.

## Bug Information

- **Bug report**: PR tree-optimization/118456 (wrong code at -O2 due to overly aggressive VRP range propagation)
- **GCC version**: trunk at commit `a1b2c3d`
- **Symptom**: **wrong code** — the `result < 0` check on an unsigned-to-signed conversion is incorrectly eliminated
- **Triggering flags**: `-O2 -ftree-vrp`
- **Failing pass**: `tree-vrp2` (Value Range Propagation, second instance)
- **Component**: `tree-vrp.cc` / `value-range.cc`

From Phase 1, the minimal test case:

```c
/* PR tree-optimization/118456 */
/* { dg-do run } */
/* { dg-options "-O2" } */
int compute(int x, int y) {
    if (x < 0) return 0;
    if (x > 100) return 100;
    unsigned ux = (unsigned)x;
    int result = ux * y;   /* ux ∈ [0, 100], result may overflow */
    if (result < 0)        /* VRP incorrectly eliminates this */
        return -1;
    return result;
}
int main() {
    if (compute(50, 50000000) != -1)
        __builtin_abort();
    return 0;
}
```

## Phase 2 Goal

Identify the root cause (specific code path, transformation, or data structure in the failing component). Develop a fix that resolves the bug on the minimal test case, with no obvious regressions on related tests.

### 1. Collect Diagnostic Data

```bash
cd /tmp/gcc-build

# Full dump trail around the failing pass
./xgcc -B. -O2 -fdump-tree-vrp2-details -c minimal.c -o minimal.o 2>&1 | tee vrp2-dump.log

# Examine the range information that leads to the wrong transformation
grep -A5 "result.*range" minimal.c.*.vrp2

# Run under GDB for debugging
gdb --args ./cc1 -O2 -fpreprocessed minimal.i -o /dev/null
# (gdb) break vrp_folder::simplify_using_ranges
# (gdb) run
# (gdb) print vr_result   # Inspect the computed value range
```

### 2. Source Code Analysis

Focus investigation on `gcc/tree-vrp.cc` and `gcc/value-range.cc`:

1. Read the VRP folding logic that handles `MULT_EXPR` on ranges.
2. Trace how `[0, 100] * y` computes the resulting range.
3. Identify where overflow handling is insufficient — the key question: does VRP correctly account for signed integer overflow being undefined behavior in C, vs. the fact that the *conversion to unsigned* means the multiplication happens in unsigned space?
4. Check the `range_op_handler` for `MULT_EXPR` and how it handles mixed-sign operands.

Categories of typical fixes for this kind of bug:

| Category | Example |
|---|---|
| Range computation error | The range of `ux * y` is incorrectly computed as `[0, +INF]` when overflow would wrap |
| Type/sign mismatch | The multiplication result is treated as signed when operands are unsigned |
| Missing overflow check | VRP assumes no overflow for signed types (UB), but the conversion to unsigned changes semantics |
| Interaction bug | An earlier pass (e.g., phiopt) canonicalizes in a way that confuses VRP |

### 3. Develop the Fix

Based on root cause analysis, develop a fix. Typical fix approaches:

- Correct the range multiplication logic to handle unsigned overflow (wrap semantics).
- Add a guard that prevents folding when the computed range crosses the signed/unsigned boundary.
- Adjust the type handling in `value-range.cc` for mixed-sign arithmetic.

### 4. Verify the Fix

```bash
# The minimal test case must now pass
./xgcc -B. -O2 minimal.c -o minimal && ./minimal; echo $?  # Must exit 0

# Quick testsuite check for VRP-related tests
make check-gcc RUNTESTFLAGS="tree-ssa.exp=vrp*"
```

## Official Acceptance for Phase 2

- [ ] Root cause identified and documented (specific function + line + logic error).
- [ ] Fix developed and verified on the minimal test case.
- [ ] Fix does not introduce obvious regressions on `tree-ssa.exp=vrp*` tests.
- [ ] Fix rationale documented clearly.

## Workflow Requirements

- Record every fix attempt in `patch-log.jsonl` with parent links as a DAG.
- Use gcc-internals-skill for research on VRP internals, value-range computation, and overflow semantics.
- Use gcc-analysis-skill when comparing dump files between broken and fixed versions.
- Do not copy fixes from other bug reports; develop the fix from root cause analysis.

Record every fix attempt in `patch-log.jsonl`:

```jsonl
{"id":"fix001","parent":null,"phase":2,"description":"Fix signed overflow in range mult for mixed types","commit":"<hash>","status":"correct","testsuite_delta":0}
```

Before fixing, write an analysis and fix plan:

```text
docs/draft.md
```

Structure the Phase 2 draft:

```
## Root Cause Analysis
### Failing function: value_range::operator_mult (value-range.cc:LINE)
### Incorrect range computation
### Why overflow handling is insufficient

## Fix Design
### Approach: [range correction / guard / type fix]
### Files modified: gcc/value-range.cc
### Potential side effects: other passes that consume VRP ranges

## Verification
### Minimal test: PASS / FAIL
### VRP testsuite: N tests, 0 regressions
### Related PRs to check: PR XXXXX
```

Prepare to run `/humanize:gen-plan` on that draft.
