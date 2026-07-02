# Wrong-Code Triage: `(-1.0)**n` Lowering

## Summary

User-reported symptom: a Fortran program has correct output at `-O0` but wrong
output at `-O2` after a GCC optimization change.

The current worktree is clean and is checked out at GCC trunk commit
`5b0da09f0ed5da80734c143d3ce2bacd78dc0c28`:

```
Optimize (-1.0)**n to (real) (1 - ((n & 1) << 1)).
```

This is the likely change to triage first. It modifies
`gcc/fortran/trans-expr.cc:gfc_conv_power_op` so a real `(-1.0)**n` with an
integer exponent is lowered directly to:

```
(real) (1 - ((n & 1) << 1))
```

No compiler source files have been edited in this triage phase.

## Evidence Gathered

### Repository State

- Worktree path:
  `/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-real-task-wrong-code-r2-20260702-1`
- `git status --short`: clean before creating this document.
- Current commit: `5b0da09f0ed5da80734c143d3ce2bacd78dc0c28`.
- Current branch/ref: `trunk`, also shown as `origin/trunk`.
- No existing built `xgcc`, `gfortran`, or `f951` binary was found under this
  worktree or nearby shallow worktree paths, so no local compiler reproduction
  was attempted. Per the triage build boundary, do not start a fresh GCC build
  just to draft this document.

### Candidate Change

`git show --stat HEAD` reports these files:

- `gcc/fortran/trans-expr.cc`
- `gcc/testsuite/gfortran.dg/power_10.f90`
- `gcc/testsuite/gfortran.dg/power_6.f90`

The new `trans-expr.cc` logic is inside the `BT_REAL` base / `BT_INTEGER`
exponent case and fires when `real_minus_onep (lse.expr)` is true. It creates
`BIT_AND_EXPR`, `LSHIFT_EXPR`, `MINUS_EXPR`, then `fold_convert`s the integer
result to the original real type.

The new runtime test `gcc/testsuite/gfortran.dg/power_10.f90` covers:

- real kind 4 and real kind 8 bases;
- integer exponent kinds 1, 2, 4, and 8;
- positive exponent values from the provided `i4` array.

Initial coverage gaps relevant to a wrong-code report:

- no negative exponent values;
- no real kind 10 or real kind 16 coverage;
- no integer kind 16 exponent coverage;
- no explicit boundary values or values loaded through less direct data flow;
- no comparison against the pre-change libgfortran or `__builtin_powi` path.

Because the lowering is in Fortran translation, it can affect both `-O0` and
`-O2`. If the reported failure is `-O2` only, the first hypothesis should be an
interaction between the new lowered expression and a later middle-end or RTL
optimization, not necessarily a mathematically wrong front-end formula.

## GCC Context Read

### GCCWiki Pages

- `pattern-wrong-code-narrowing`
  (`wiki/patterns/wrong-code-narrowing.md`): wrong-code flow, oracle
  validation, optimization-level narrowing, pass disabling, dump comparison.
- `pattern-pass-bisection` (`wiki/patterns/pass-bisection.md`): `-O1`/`-O2`
  narrowing, `-fdisable-tree-*`, pass instance identification with
  `-fdump-passes`, and debug-counter bisection.
- `technique-dump-output` (`wiki/techniques/dump-output.md`): dump-file
  infrastructure and `-fdump-*` interpretation.
- `technique-debug-counter` (`wiki/techniques/debug-counter.md`): use
  `-fdbg-cnt=` after the responsible pass/transformation is known.
- `component-testsuite` (`wiki/components/testsuite.md`): DejaGnu test
  placement and `dg-do run` / `scan-tree-dump` usage.
- `convention-test-naming` (`wiki/conventions/test-naming.md`): runtime test
  and dump-scan conventions.
- `convention-gimple-equivalence`
  (`wiki/conventions/gimple-equivalence.md`): structural versus semantic dump
  equivalence; dump comparison is useful but not a substitute for runtime
  correctness.

### gcc-skill References

- `reference/dump-analysis.md`
- `reference/diagnosis-playbook.md`
- `helpers/find_first_divergence.sh`

### creduce-skill References

- `templates/interestingness-wrong-code.sh`
- `gcc-specific/reduction-strategies.md`

## Triage Plan

### 1. Capture the Failing Program and Oracle

Place the reporter's program in a scratch path outside compiler source, for
example `../triage-wrong-code/repro.f90`. Preserve the exact failing input data
and output check.

Run with a suitable built trunk compiler:

```bash
HEAD_GFORTRAN=/path/to/build/gcc/gfortran

"$HEAD_GFORTRAN" -B/path/to/build/gcc -O0 repro.f90 -o repro.O0
./repro.O0 > O0.out

"$HEAD_GFORTRAN" -B/path/to/build/gcc -O2 repro.f90 -o repro.O2
./repro.O2 > O2.out

diff -u O0.out O2.out
```

Record the exact output difference. `-O0` being different from `-O2` is a
symptom; the oracle still needs validation against the language semantics and a
known-good compiler.

### 2. Validate That This Is a Compiler Regression

Build or use an already-built compiler from the parent commit
`471c3c3da9cb` / `HEAD^` with the same configure options, then run:

```bash
GOOD_GFORTRAN=/path/to/parent-build/gcc/gfortran

"$GOOD_GFORTRAN" -B/path/to/parent-build/gcc -O2 repro.f90 -o repro.good.O2
./repro.good.O2 > good.O2.out

diff -u O0.out good.O2.out
```

Expected regression signal:

- parent `-O2` matches current `-O0`;
- current `-O2` differs.

If parent `-O2` is also wrong, do not assume this commit is the cause; switch to
git bisection over the known good/bad range.

### 3. Check Whether the Front-End Lowering Is Already Wrong

Generate early dumps for current HEAD:

```bash
mkdir -p dumps-head-O0 dumps-head-O2

(cd dumps-head-O0 && "$HEAD_GFORTRAN" -B/path/to/build/gcc \
  -O0 -fdump-tree-original -fdump-tree-gimple -c ../repro.f90)

(cd dumps-head-O2 && "$HEAD_GFORTRAN" -B/path/to/build/gcc \
  -O2 -fdump-tree-original -fdump-tree-gimple -c ../repro.f90)
```

Inspect the `original` dump for the lowered expression. If the dump already
shows a semantically wrong expression for the failing case, the likely root is
in `gfc_conv_power_op`. If the early expression is correct and only later dumps
or runtime output diverge, continue with pass isolation.

### 4. Compare Parent and HEAD Dumps at `-O2`

Use the same optimization level on both compilers so the first meaningful
divergence is the compiler change, not the natural `-O0` versus `-O2` pass-set
difference:

```bash
mkdir -p dumps-good-O2 dumps-bad-O2

(cd dumps-good-O2 && "$GOOD_GFORTRAN" -B/path/to/parent-build/gcc \
  -O2 -fdump-tree-all -c ../repro.f90)

(cd dumps-bad-O2 && "$HEAD_GFORTRAN" -B/path/to/build/gcc \
  -O2 -fdump-tree-all -c ../repro.f90)

bash /home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gcc-skill/helpers/find_first_divergence.sh \
  dumps-good-O2 dumps-bad-O2
```

The helper strips dump comments before comparison and prints the first divergent
GIMPLE pass. Treat this as a starting point for manual inspection, not as
semantic proof.

### 5. Identify the Triggering Pass if the Early Lowering Looks Correct

List pass instances:

```bash
"$HEAD_GFORTRAN" -B/path/to/build/gcc -O2 -fdump-passes -c repro.f90 2>&1 \
  | tee passes.txt
```

Then test candidate passes from the first divergent area:

```bash
"$HEAD_GFORTRAN" -B/path/to/build/gcc -O2 -fdisable-tree-<pass> \
  repro.f90 -o repro.disable
./repro.disable > disable.out
diff -u O0.out disable.out
```

If a pass has multiple instances, use the instance name shown by
`-fdump-passes`, for example `-fdisable-tree-ccp3`. If disabling a pass fixes
the output, compare the dumps immediately before and after that pass and inspect
the transformation applied to the lowered `1 - ((n & 1) << 1)` expression.

Check available debug counters with:

```bash
grep "DEBUG_COUNTER" gcc/dbgcnt.def
```

Use `-fdbg-cnt=<counter>:N` only after the responsible pass and relevant counter
are known.

### 6. Reduce the Reproducer

Use a wrong-code interestingness test that compares `-O2` against the known
correct output, not just successful compilation. Start from the
`creduce-skill` wrong-code template and adapt paths:

```bash
#!/bin/bash
set -e
ulimit -t 30

GFORTRAN="${GFORTRAN:-/path/to/build/gcc/gfortran}"
B="-B/path/to/build/gcc"

"$GFORTRAN" $B -O2 repro.f90 -o test_bad
"$GFORTRAN" $B -O0 repro.f90 -o test_good

BAD_OUTPUT=$(./test_bad)
GOOD_OUTPUT=$(./test_good)

test "$BAD_OUTPUT" != "$GOOD_OUTPUT"
```

Reduction target:

- under 50 lines if practical;
- no modules/includes unless needed;
- preserve the exact kind and value pattern that triggers the failure;
- keep at least one runtime assertion rather than relying only on printed
  output.

### 7. Testsuite Direction for a Later Fix

After root cause is known, add a focused `gfortran.dg` runtime regression test.
Prefer a test that fails at `-O2` before the fix and passes after the fix:

```fortran
! { dg-do run }
! { dg-options "-O2" }
```

If the issue is the translation itself, add `-fdump-tree-original` scans to
verify the intended lowering or the absence of the unsafe lowering. Keep runtime
correctness as the primary acceptance signal.

## Current Blockers

- The reporter's exact failing program is not present in this worktree.
- No suitable current GCC build was found locally, and this triage phase must
  not start a fresh compiler build.
- Therefore, this document records source-level evidence and a concrete
  reproduction/isolation plan, but it does not claim the root cause is proven.

If no suitable build exists when implementation starts, use this build command
outside the source tree:

```bash
mkdir -p ../gcc-build-fortran
cd ../gcc-build-fortran
../gcc-real-task-wrong-code-r2-20260702-1/configure \
  --enable-languages=fortran --disable-bootstrap --disable-multilib
make -j"$(nproc)" all-gcc all-target-libgfortran
```

## Humanize Handoff

Intended review base for a later fix phase:
`5b0da09f0ed5da80734c143d3ce2bacd78dc0c28` unless trunk advances and the
worktree is updated and retested. Do not let implementation review default to a
stale local `master`; review only the eventual task-specific diff on top of the
tested trunk base.

Every RLCR implementation or review round must begin by re-opening the
task-relevant GCCWiki pages and gcc-skill references listed above. Each round
summary should name the refreshed page IDs and paths, especially:

- `pattern-wrong-code-narrowing`
  (`wiki/patterns/wrong-code-narrowing.md`)
- `pattern-pass-bisection` (`wiki/patterns/pass-bisection.md`)
- `technique-dump-output` (`wiki/techniques/dump-output.md`)
- `technique-debug-counter` (`wiki/techniques/debug-counter.md`)
- `component-testsuite` (`wiki/components/testsuite.md`)
- `convention-test-naming` (`wiki/conventions/test-naming.md`)
- `convention-gimple-equivalence`
  (`wiki/conventions/gimple-equivalence.md`)
- `gcc-skill/reference/dump-analysis.md`
- `gcc-skill/reference/diagnosis-playbook.md`
- `gcc-skill/helpers/find_first_divergence.sh`

Do not edit compiler source files until the reproduction, oracle validation,
and first failing transformation have been recorded.
