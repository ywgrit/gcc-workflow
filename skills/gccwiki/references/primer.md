# GCCWiki Primer — Topic Map

For agents starting a new GCC pass development or bug fix task.

## Before You Start: Pass vs match.pd Decision

Before writing a new pass, check whether the optimization fits in `gcc/match.pd`:
- **match.pd**: single-statement, unconditional, no analysis needed → see [technique-match-pd](../wiki/techniques/match-pd.md)
- **New pass**: multi-statement, needs dataflow analysis, pass-ordering sensitive → see [component-passes](../wiki/components/passes.md)

## Writing a GIMPLE Pass

1. Study existing similar passes: [pass-ccp](../wiki/passes/ccp.md), [pass-forwprop](../wiki/passes/forwprop.md)
2. Understand the GIMPLE IR: [component-gimple](../wiki/components/gimple.md)
3. Learn iteration patterns: [technique-gsi-iteration](../wiki/techniques/gsi-iteration.md)
4. Handle SSA updates: [technique-ssa-update](../wiki/techniques/ssa-update.md)
5. Register the pass: [component-passes](../wiki/components/passes.md)
6. Add dump output: [technique-dump-output](../wiki/techniques/dump-output.md)
7. Add debug counters: [technique-debug-counter](../wiki/techniques/debug-counter.md)

## Debugging an ICE

1. Capture the backtrace: [pattern-ice-diagnosis](../wiki/patterns/ice-diagnosis.md)
2. Identify the failing pass: [pattern-pass-bisection](../wiki/patterns/pass-bisection.md)
3. Narrow with debug counters: [technique-debug-counter](../wiki/techniques/debug-counter.md)

## Narrowing Wrong-Code

1. Confirm compiler bug (not UB): [pattern-wrong-code-narrowing](../wiki/patterns/wrong-code-narrowing.md)
2. Binary search over passes: [pattern-pass-bisection](../wiki/patterns/pass-bisection.md)
3. Compare dump files at pass boundary: [technique-dump-output](../wiki/techniques/dump-output.md)

## Upstreaming a Patch

1. Follow coding style: [convention-coding-style](../wiki/conventions/coding-style.md)
2. Write the ChangeLog: [convention-changelog](../wiki/conventions/changelog.md)
3. Add tests: [convention-test-naming](../wiki/conventions/test-naming.md)
4. Format the patch: [convention-patch-format](../wiki/conventions/patch-format.md)
5. Review checklist: [convention-review-checklist](../wiki/conventions/review-checklist.md)
