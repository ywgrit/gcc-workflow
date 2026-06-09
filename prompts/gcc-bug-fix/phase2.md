# GCC Bug Fix — Phase 2 Prompt

Start from the Phase 1 triage results. Analyze the root cause and develop a correct fix. The target is **GCC trunk** on **x86_64-linux-gnu**.

## Bug Information

- **Bug report**: Example seed — replace with your actual bug. (Example: wrong-code at `-O2` due to incorrect range propagation)
- **GCC version**: trunk at commit abc1234 (example seed — replace with your actual commit)
- **Symptom**: **wrong code** (example seed)
- **Triggering flags**: `-O2 -ftree-vrp` (example seed)
- **Failing pass**: `tree-vrp2` (example seed)
- **Component**: `gcc/tree-vrp.cc` / `gcc/value-range.cc` (example seed)

From Phase 1, the minimal test case (example seed):

```c
/* Example seed — replace with your actual minimal reproducer */
int compute(int x, int y) {
    if (x < 0) return 0;
    if (x > 100) return 100;
    unsigned ux = (unsigned)x;
    int result = ux * y;
    if (result < 0)
        return -1;
    return result;
}
```

## Phase 2 Goal

Identify the root cause (specific code path, transformation, or data structure). Develop a fix that resolves the bug on the minimal test case, with no obvious regressions on related tests.

### 1. Collect Diagnostic Data

```bash
# Full dump trail around the failing pass
./xgcc -B. -O2 -fdump-tree-vrp2-details -c minimal.c -o minimal.o 2>&1 | tee vrp2-dump.log

# For ICE: get a backtrace
./xgcc -B. -O2 -c minimal.c 2>&1
gdb --args ./cc1 -O2 -fpreprocessed minimal.i -o /dev/null
# (gdb) run
# (gdb) bt full

# For wrong code: compare dump files
diff -u <(gcc_good -O2 -fdump-tree-optimized minimal.c) \
        <(gcc_bad  -O2 -fdump-tree-optimized minimal.c)
```

### 2. Source Code Analysis

Based on the failing function identified by the backtrace or dump-file comparison:

1. Read the failing source file at the reported location.
2. Understand the data structures involved (GIMPLE stmts, RTL insns, trees, value ranges, etc.).
3. Trace backwards: how did we arrive at the invalid state?
4. Check assertions or predicates that should have caught this earlier.
5. Look for recent changes in `git log -- <file>` that might relate.

Categories of typical fixes:

| Category | Example |
|---|---|
| Missing check | Add a precondition guard before an unsafe transformation |
| Pattern match error | Fix a `match.pd` pattern that matches when it shouldn't |
| Type/sign error | Fix integer overflow, incorrect sign extension, type mismatch |
| Alias analysis | Tighten or loosen alias constraints |
| Pass ordering | Move a transformation relative to another pass |
| Verification gap | Fix the verifier to catch invalid IR earlier |
| Memory corruption | Fix use-after-free, double-free, missing `ggc_free` |

### 3. Develop the Fix

Based on root cause analysis, develop a fix. Ensure the fix:
- Resolves the bug on the minimal test case
- Does not introduce obvious regressions on related test files
- Follows GCC coding conventions

### 4. Verify the Fix

```bash
# The minimal test case must now pass
./xgcc -B. -O2 minimal.c -o minimal && ./minimal; echo $?  # Must exit 0

# Re-validate the test oracle: confirm the fix addresses a real compiler bug, not UB
# For wrong-code: verify O2 output now matches O0 output
./xgcc -B. -O0 minimal.c -o minimal_O0
diff <(./minimal_O0) <(./minimal)  # Must be identical for wrong-code fixes

# Quick testsuite check
make check-gcc RUNTESTFLAGS="tree-ssa.exp=vrp*"
```

## Official Acceptance for Phase 2

- [ ] Root cause identified and documented (specific function + line + logic error).
- [ ] Fix developed and verified on the minimal test case.
- [ ] Fix does not introduce obvious regressions on related testsuite subset.
- [ ] Fix rationale documented clearly.

## Workflow Requirements

- Record every fix attempt in `patch-log.jsonl` with parent links as a DAG.
- Use GCCWiki for research on the failing component's internals.
- Use gcc-analysis-skill when comparing dump files between broken and fixed versions.

Record every fix attempt:

```jsonl
{"id":"fix001","parent":null,"phase":2,"description":"Fix signed overflow in range computation","commit":"abc1234def5678","status":"correct","testsuite_delta":0}
```

Before fixing, write an analysis and fix plan:

```text
docs/draft.md
```

Structure the Phase 2 draft:

```
## Root Cause Analysis
### Failing function: record the source file and function name (example: gcc/value-range.cc:operator_mult)
### Incorrect state / transformation
### Why the current code produces this state

## Fix Design
### Approach (guard / correct-match / type-fix / reorder / ...)
### Files modified
### Potential side effects: other passes consuming this data

## Verification
### Minimal test: PASS / FAIL
### Related testsuite: N tests, 0 regressions
```

Prepare to run `/humanize:gen-plan` on that draft.
