# Triage: `-O2` ICE After Fortran Power Lowering Change

## Summary

The current worktree is a clean GCC checkout at detached `HEAD`
`5b0da09f0ed5da80734c143d3ce2bacd78dc0c28` (`origin/trunk`, `trunk`),
whose top commit is:

> Optimize (-1.0)**n to (real) (1 - ((n & 1) << 1)).

The local source evidence points to the Fortran front-end lowering in
`gcc/fortran/trans-expr.cc:gfc_conv_power_op`, not a newly registered GCC pass.
The change rewrites real `(-1.0)**n` into integer bit operations followed by a
real conversion:

```c
tmp = fold_build2_loc (input_location, BIT_AND_EXPR, rhs_type,
		       rse.expr, build_int_cst (rhs_type, 1));
tmp = fold_build2_loc (input_location, LSHIFT_EXPR, rhs_type,
		       tmp, build_int_cst (rhs_type, 1));
tmp = fold_build2_loc (input_location, MINUS_EXPR, rhs_type,
		       build_int_cst (rhs_type, 1), tmp);
se->expr = fold_convert (lhs_type, tmp);
```

No built `xgcc`, `cc1`, `f951`, ICE log, or reduced reproducer exists in this
worktree, so the `-O2` ICE has not yet been reproduced on this checkout. This
document records the evidence gathered and the exact next triage steps. Do not
edit compiler source files until the failing pass and root cause are confirmed.

## Current Evidence

### Worktree and Commit

- `git status --short --untracked-files=normal`: clean.
- `git status --branch --short`: `## HEAD (no branch)`.
- `git rev-parse HEAD`: `5b0da09f0ed5da80734c143d3ce2bacd78dc0c28`.
- `git rev-parse HEAD^`: `471c3c3da9c55fd99f813d16ffa9bde499539333`.
- `git diff --check HEAD^ HEAD -- ...`: no whitespace errors.

Changed files in `HEAD`:

- `gcc/fortran/trans-expr.cc`
- `gcc/testsuite/gfortran.dg/power_10.f90`
- `gcc/testsuite/gfortran.dg/power_6.f90`

### Source-Level Change

The changed code is in `gfc_conv_power_op` under the `BT_REAL` base and
integer-exponent path. It handles `real_minus_onep (lse.expr)` before selecting
`__builtin_powi*` or the libgfortran powi helper.

Relevant lines in the current checkout:

- `gcc/fortran/trans-expr.cc:3796`: `gfc_conv_power_op`.
- `gcc/fortran/trans-expr.cc:3993-4017`: integer exponent kind normalization.
  Integer kinds 1 and 2 are converted to kind 4 before later handling.
- `gcc/fortran/trans-expr.cc:4059-4079`: new `BT_REAL` `real_minus_onep`
  lowering.
- `gcc/fortran/trans-expr.cc:3857-3871`: older integer `(-1)**n` lowering used
  as the comment's model.

Risk points to validate during diagnosis:

- The new expression is generated before middle-end optimization, but the ICE is
  reported only at `-O2`; therefore the likely crash point is a later tree pass
  that consumes the new `BIT_AND_EXPR` / `LSHIFT_EXPR` / `MINUS_EXPR` shape.
- The generated `LSHIFT_EXPR` operates in the exponent integer type. Confirm
  whether signedness, kind conversion, or range information at `-O2` exposes a
  verifier or folder bug.
- `power_6.f90` removed optimized-dump scans for the old conditional form, so
  future tests must assert the new lowered form and absence of ICE rather than
  rely on the old `powi_cond` pattern.

### Candidate Reproducer

The new test `gcc/testsuite/gfortran.dg/power_10.f90` exercises:

- real kind 8 base with integer kinds 1, 2, 4, and 8;
- real kind 4 base with integer kinds 1, 2, 4, and 8;
- dump expectation that `_gfortran_pow` and `__builtin_powi` are absent from
  `original`.

This test is the first candidate for reproduction. If the reported ICE came
from a different input, reduce it separately and keep `power_10.f90` as a
coverage comparison.

### Local Tool Availability

- `/usr/bin/gfortran` exists, version `GNU Fortran 9.4.0`.
- `/home/wx/binutils/bin/gdb` exists.
- `creduce` and `cvise` were not found in `PATH`.
- A sanity compile of `gcc/testsuite/gfortran.dg/power_10.f90` with the system
  GCC 9.4.0 at `-O0`, `-O1`, and `-O2` completed. This is not trunk evidence;
  it only confirms the test source is accepted by an installed compiler.

## GCCWiki and Skill Evidence Read

GCCWiki pages read:

- `pattern-ice-diagnosis`, `wiki/patterns/ice-diagnosis.md`
- `pattern-pass-bisection`, `wiki/patterns/pass-bisection.md`
- `technique-dump-output`, `wiki/techniques/dump-output.md`
- `technique-debug-counter`, `wiki/techniques/debug-counter.md`
- `component-passes`, `wiki/components/passes.md`
- `component-testsuite`, `wiki/components/testsuite.md`
- `convention-test-naming`, `wiki/conventions/test-naming.md`
- `convention-gimple-equivalence`, `wiki/conventions/gimple-equivalence.md`
- `technique-ssa-update`, `wiki/techniques/ssa-update.md`
- `technique-gsi-iteration`, `wiki/techniques/gsi-iteration.md`
- `component-gimple`, `wiki/components/gimple.md`

gcc-skill references read:

- `reference/dump-analysis.md`
- `reference/diagnosis-playbook.md`
- `helpers/find_first_divergence.sh`
- `helpers/compare_gimple_dumps.py`

creduce-skill references read:

- `templates/interestingness-ice.sh`
- `gcc-specific/reduction-strategies.md`

Key guidance applied:

- Capture the exact ICE text and backtrace before proposing a fix.
- Reproduce with `xgcc` and then directly with `f951`/`cc1` equivalent where
  possible.
- Use `-O1` versus `-O2`, `-fdump-passes`, `-fdisable-*`, and dump comparison to
  identify the first failing pass.
- For an ICE reducer, keep the interestingness check broad enough to match
  `"internal compiler error"` but exact enough to require the same optimization
  flags.

## Triage Plan

### 1. Build or Locate a Matching Trunk Compiler

Use a build corresponding to `5b0da09f0ed5da80734c143d3ce2bacd78dc0c28`.
Prefer an `--enable-checking=yes` build so verifier assertions identify the
first broken invariant.

Record:

```bash
BUILD=/path/to/gcc-build
$BUILD/gcc/xgcc -B$BUILD/gcc -v
$BUILD/gcc/xgcc -B$BUILD/gcc -dumpfullversion -dumpversion
git -C /path/to/source rev-parse HEAD
```

### 2. Reproduce Across Optimization Levels

Start with the committed test:

```bash
SRC=gcc/testsuite/gfortran.dg/power_10.f90
BUILD=/path/to/gcc-build

$BUILD/gcc/gfortran -B$BUILD/gcc -O0 -c $SRC -o /tmp/power_10_O0.o
$BUILD/gcc/gfortran -B$BUILD/gcc -O1 -c $SRC -o /tmp/power_10_O1.o
$BUILD/gcc/gfortran -B$BUILD/gcc -O2 -c $SRC -o /tmp/power_10_O2.o
```

If the ICE reproduces only at `-O2`, preserve the full stderr and exact command.
If `power_10.f90` does not reproduce, run the same matrix on the user-provided
failing source and save its preprocessed/module-independent form where possible.

### 3. Capture Front-End and Middle-End Dumps

Generate dumps for the failing case:

```bash
mkdir -p /tmp/gcc-ice-dumps/O1 /tmp/gcc-ice-dumps/O2

(cd /tmp/gcc-ice-dumps/O1 &&
  $BUILD/gcc/gfortran -B$BUILD/gcc -O1 -fdump-tree-all -c $SRC -o /tmp/O1.o)

(cd /tmp/gcc-ice-dumps/O2 &&
  $BUILD/gcc/gfortran -B$BUILD/gcc -O2 -fdump-tree-all -c $SRC -o /tmp/O2.o)
```

Use the gcc-skill helper to find the first dump divergence when both compiles
complete. If `-O2` ICEs before all dumps are written, inspect the last emitted
dump and the pass named in stderr:

```bash
bash /home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gcc-skill/helpers/find_first_divergence.sh \
  /tmp/gcc-ice-dumps/O1 /tmp/gcc-ice-dumps/O2
```

Expected dump focus:

- `original`: confirm the new Fortran lowering emits no powi call.
- early optimization passes (`forwprop`, `fre`, `evrp`/`vrp`, `phiopt`):
  determine where the bit-expression shape is simplified.
- final `optimized`: compare surviving form if no ICE occurs.

### 4. Identify the Failing Pass

Print the pass pipeline:

```bash
$BUILD/gcc/gfortran -B$BUILD/gcc -O2 -fdump-passes -c $SRC -o /tmp/power_10.o 2>&1 \
  | tee /tmp/gcc-ice-passes.txt
```

Then disable candidate passes one at a time, using the exact pass instance names
from `-fdump-passes`:

```bash
$BUILD/gcc/gfortran -B$BUILD/gcc -O2 -fdisable-tree-forwprop1 -c $SRC -o /tmp/t.o
$BUILD/gcc/gfortran -B$BUILD/gcc -O2 -fdisable-tree-fre1 -c $SRC -o /tmp/t.o
$BUILD/gcc/gfortran -B$BUILD/gcc -O2 -fdisable-tree-evrp -c $SRC -o /tmp/t.o
$BUILD/gcc/gfortran -B$BUILD/gcc -O2 -fdisable-tree-vrp1 -c $SRC -o /tmp/t.o
$BUILD/gcc/gfortran -B$BUILD/gcc -O2 -fdisable-tree-phiopt1 -c $SRC -o /tmp/t.o
```

Do not assume these exact instance names are correct; they must be copied from
the local `-fdump-passes` output. The failing pass is confirmed only when
disabling it makes the same `-O2` input compile without the ICE.

### 5. Capture a Backtrace at the Failing Program

If the driver reports that `f951` ICEs, reproduce directly under GDB with the
same options shown by `-v` or `-###`:

```bash
$BUILD/gcc/gfortran -B$BUILD/gcc -O2 -v -c $SRC -o /tmp/power_10.o
gdb --args $BUILD/gcc/f951 <exact f951 arguments from -v>
(gdb) run
(gdb) bt full
```

Attach the backtrace to this triage note before starting any fix. The root cause
hypothesis should name the exact assertion, verifier, or crashing function.

### 6. Reduce If Needed

If `power_10.f90` is not already minimal, create an interestingness script that
uses the matching trunk compiler and preserves the `-O2` ICE:

```bash
#!/bin/bash
set -e
ulimit -t 30

BUILD=/path/to/gcc-build
GFC="$BUILD/gcc/gfortran -B$BUILD/gcc"

if $GFC -O2 -c test.f90 -o /dev/null 2>&1 | grep -q "internal compiler error"; then
  exit 0
fi
exit 1
```

Preferred stop condition: a single-file Fortran reproducer under 50 lines, no
unused declarations, and the same ICE at `-O2` but not `-O1`.

## Current Hypotheses

1. The `-O2`-only ICE is likely in a middle-end tree pass that simplifies or
   reasons about the new `BIT_AND_EXPR` / `LSHIFT_EXPR` / `MINUS_EXPR` sequence
   emitted by the Fortran front end.
2. A signed integer left shift in the exponent type may expose a range,
   overflow, or folding invariant that the earlier `powi`/conditional lowering
   did not expose.
3. If the ICE occurs during GIMPLE verification, the root cause may be an
   invalid tree expression shape generated by front-end lowering; if it occurs
   during a specific optimizer, the fix may belong either in the front-end
   lowering shape or in the optimizer consuming it. The backtrace and
   `-fdisable-*` evidence decide this.

No source fix is proposed yet because the ICE has not been reproduced in this
worktree and the failing pass is not confirmed.

## Verification Strategy for a Future Fix

Quick gate:

```bash
$BUILD/gcc/gfortran -B$BUILD/gcc -O0 -c reduced.f90 -o /tmp/reduced_O0.o
$BUILD/gcc/gfortran -B$BUILD/gcc -O1 -c reduced.f90 -o /tmp/reduced_O1.o
$BUILD/gcc/gfortran -B$BUILD/gcc -O2 -c reduced.f90 -o /tmp/reduced_O2.o
```

Standard gate:

```bash
make -C $BUILD check-gfortran RUNTESTFLAGS="dg.exp=power_10.f90"
make -C $BUILD check-gfortran RUNTESTFLAGS="dg.exp=<new-regression-test>.f90"
```

Full gate before submission:

```bash
make -C $BUILD bootstrap
make -C $BUILD check-gcc check-gfortran
```

Any patch must include a GCC ChangeLog entry and a focused testsuite regression
test.

## Humanize Handoff

Intended Humanize review base:

- Use `471c3c3da9c55fd99f813d16ffa9bde499539333` as the explicit review base if
  fixing the regression introduced by `5b0da09f0ed`.
- If the fix is rebased onto a newer trunk, replace this with the tested active
  trunk commit and record it in the generated plan.

Every Humanize implementation or review round must start by re-opening these
task-relevant references and must name the refreshed page IDs and paths in the
round summary:

- GCCWiki `pattern-ice-diagnosis`, `wiki/patterns/ice-diagnosis.md`
- GCCWiki `pattern-pass-bisection`, `wiki/patterns/pass-bisection.md`
- GCCWiki `technique-dump-output`, `wiki/techniques/dump-output.md`
- GCCWiki `component-gimple`, `wiki/components/gimple.md`
- GCCWiki `convention-gimple-equivalence`,
  `wiki/conventions/gimple-equivalence.md`
- gcc-skill `reference/dump-analysis.md`
- gcc-skill `reference/diagnosis-playbook.md`
- gcc-skill `helpers/find_first_divergence.sh`
- creduce-skill `templates/interestingness-ice.sh` if reduction is still needed

The next phase should not modify compiler source until it has:

1. exact `-O2` reproduction output,
2. a failing pass or direct front-end backtrace,
3. a reduced reproducer or a decision that `power_10.f90` is already minimal,
4. a documented root-cause hypothesis tied to the backtrace and dump evidence.
