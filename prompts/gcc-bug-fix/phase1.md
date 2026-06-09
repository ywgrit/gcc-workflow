# GCC Bug Fix — Phase 1 Prompt

Triage and reproduce a GCC bug, then prepare a minimal test case for root-cause analysis. The target is **GCC trunk** (development branch) on **x86_64-linux-gnu**.

## Bug Information

- **Bug report**: PR tree-optimization/118456 (example: wrong code at -O2 due to overly aggressive VRP range propagation)
- **GCC version**: trunk at commit `a1b2c3d`
- **Symptom**: **wrong code** — program produces incorrect output at `-O2`, correct at `-O0`
- **Triggering flags**: `-O2` (narrows to `-O2 -ftree-vrp`)
- **Reported test case**: a ~200-line C file extracted from a larger project
- **Reported target**: x86_64-linux-gnu
- **Component**: `tree-vrp.cc` (Value Range Propagation)

The original test case (reduced from the project):

```c
/* Reported test case — ~200 lines, includes multiple functions */
/* The bug reporter observes: output is 42 at -O0, but 0 at -O2 */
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

## Phase 1 Goal

Understand the bug precisely. Reproduce it on current GCC trunk, isolate the triggering pass and conditions, and produce a minimal test case (≤50 lines, no system headers except `<stddef.h>`). Do NOT attempt to fix the bug in this phase — focus entirely on characterization.

### 1. Reproduce

```bash
cd /tmp/gcc-build
# Confirm the bug with the reported test case
./xgcc -B. -O2 /path/to/reported.c -o reported_O2 && ./reported_O2; echo $?
./xgcc -B. -O0 /path/to/reported.c -o reported_O0 && ./reported_O0; echo $?
# Confirm: O2 output ≠ O0 output
```

### 2. Identify the Triggering Pass

```bash
# Binary search over individual passes
./xgcc -B. -O2 -fdisable-tree-vrp2 reported.c -o test
# Check whether disabling VRP2 fixes the output
# If yes: the bug is in VRP2
# If no: continue binary search over other passes

# Use dump files to find the exact transformation point
./xgcc -B. -O2 -fdump-tree-all -c reported.c
# Compare dump files between correct (-O0) and wrong (-O2) compilation
```

### 3. Create a Minimal Reproducer

**Manual reduction:**
- Remove unrelated functions, variables, includes
- Simplify expressions, types
- Replace complex logic with equivalent simpler forms
- Goal: under 50 lines, single function

**Automated reduction (for complex cases):**
```bash
# Write interestingness test
cat > interestingness.sh << 'EOF'
#!/bin/bash
set -e
ulimit -t 30
/tmp/gcc-build/xgcc -B/tmp/gcc-build -O2 -c test.c -o /tmp/test.o 2>&1
# For wrong-code: compile to executable, run, check output
/tmp/gcc-build/xgcc -B/tmp/gcc-build -O2 test.c -o /tmp/test_O2
/tmp/gcc-build/xgcc -B/tmp/gcc-build -O0 test.c -o /tmp/test_O0
test "$(/tmp/test_O2)" != "$(/tmp/test_O0)"  # Interesting if outputs differ
EOF
chmod +x interestingness.sh

# Run CVise
cvise ./interestingness.sh reported.c
```

### 4. Optional: Bisect

```bash
git bisect start
git bisect bad a1b2c3d   # current trunk
git bisect good <last-known-good-commit>
git bisect run ./test-for-bug.sh
```

## Official Acceptance for Phase 1

- [ ] Bug confirmed on current GCC trunk.
- [ ] Triggering flags and pass identified.
- [ ] Minimal test case produced (≤50 lines, single function, no system headers).
- [ ] (Optional) Introducing commit identified.
- [ ] (Optional) Dump-file evidence showing the exact transformation that causes the wrong output.

## Workflow Requirements

- Record every analysis step in `triage-log.md`.
- Use gcc-internals-skill for research on VRP internals, range propagation, and SSA value-range semantics.
- Use creduce-skill for automated test case reduction.
- Do not begin developing a fix in this phase.

Before beginning analysis, write a triage plan and save it to:

```text
docs/draft.md
```

Structure the draft:

```
## Bug Characterization
### Symptom: wrong code (O2 output ≠ O0 output)
### Triggering flags: -O2 -ftree-vrp
### Failing pass: tree-vrp2
### Affected configurations: x86_64, confirmed; aarch64 TBD

## Reproduction Evidence
### Commit: <hash>
### O0 output vs O2 output

## Minimal Test Case
```
<reduced source code — under 50 lines>
```

## Bisection Result (if applicable)
### First bad commit: <hash>
### Last good commit: <hash>

## Research Plan
### VRP source files to investigate: gcc/tree-vrp.cc, gcc/value-range.h
### Dump files to collect: -fdump-tree-vrp2
### Related Bugzilla PRs: PR XXXXX, PR YYYYY
```

Prepare to run `/humanize:gen-plan` on that draft to generate the detailed investigation plan.
