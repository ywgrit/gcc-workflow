# GCC Bug Fix — Phase 1 Prompt

Triage and reproduce a GCC bug, then prepare a minimal test case for root-cause analysis. The target is **GCC trunk** (development branch) on **x86_64-linux-gnu**.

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

## Official Acceptance for Phase 1

- [ ] Bug confirmed on current GCC trunk.
- [ ] Triggering flags and pass identified.
- [ ] Minimal test case produced (≤50 lines, single function, no system headers).
- [ ] Test oracle validated: confirmed the symptom is a compiler bug, not undefined behavior, implementation-defined behavior, or environmental flakiness.
- [ ] (Optional) Introducing commit identified via bisect.

## Phase 1 Goal

Understand the bug precisely. Reproduce it on current GCC trunk, isolate the triggering pass and conditions, and produce a minimal test case (≤50 lines, no system headers except `<stddef.h>`). Do NOT attempt to fix the bug in this phase — focus entirely on characterization.

### 1. Reproduce

```bash
cd /path/to/gcc-build
# Confirm the bug
./xgcc -B. -O2 test.c -o test_O2 && ./test_O2; echo $?
./xgcc -B. -O0 test.c -o test_O0 && ./test_O0; echo $?
# Confirm: O2 output ≠ O0 output (for wrong-code) or O2 ICE (for ICE)
```

### 2. Identify the Triggering Pass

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

### 3. Create a Minimal Reproducer

**Manual reduction**: Remove unrelated functions, variables, includes. Simplify expressions. Replace complex types with `int`, `char`. Goal: under 50 lines, single function.

**Automated reduction** (for complex cases):

```bash
cat > interestingness.sh << 'EOF'
#!/bin/bash
set -e; ulimit -t 30
# For wrong-code: compile O2 and O0, compare outputs
/path/to/gcc-build/xgcc -B/path/to/gcc-build -O2 test.c -o test_O2
/path/to/gcc-build/xgcc -B/path/to/gcc-build -O0 test.c -o test_O0
test "$(./test_O2)" != "$(./test_O0)"
EOF
chmod +x interestingness.sh
cvise ./interestingness.sh test.c
```

### 4. Optional: Bisect

```bash
git bisect start
git bisect bad def5678  (example seed — replace with your commit)
git bisect good abc1234  (example seed — replace with your commit)
git bisect run ./test-for-bug.sh
```

## Workflow Requirements

- Record every analysis step in `triage-log.md`.
- Use GCCWiki for research on the suspected component's internals.
- Use creduce-skill for automated test case reduction workflows.
- Do not begin developing a fix in this phase.

Before beginning analysis, write a triage plan and save it to:

```text
docs/draft.md
```

Structure the draft:

```
## Bug Characterization
### Symptom: (describe: ICE, wrong-code, compile-time hang, rejects-valid, or accepts-invalid)
### Triggering flags
### Failing pass or component
### Affected configurations

## Reproduction Evidence
### Commit: record the tested GCC revision (example seed: abc1234)
### O0 behavior vs O2 behavior

## Minimal Test Case
```
paste the reduced source code here (under 50 lines, no system headers)
```

## Bisection Result (if applicable)
### First bad commit
### Last good commit

## Research Plan
### Source files to investigate
### Dump files to collect (-fdump-tree-*, -fdump-rtl-*)
### Related Bugzilla PRs
```

Prepare to run `/humanize:gen-plan` on that draft to generate the detailed investigation plan.
