# GCCWiki Query Examples

Worked query patterns mapping user questions to page sequences.

## Example 1: "How do I write a new GIMPLE optimization pass?"

1. Read [references/primer.md](primer.md) — "Writing a GIMPLE Pass" section
2. Read [component-passes](../wiki/components/passes.md) — pass registration
3. Read [technique-gsi-iteration](../wiki/techniques/gsi-iteration.md) — statement iteration
4. Read [technique-ssa-update](../wiki/techniques/ssa-update.md) — SSA form handling
5. Study [pass-forwprop](../wiki/passes/forwprop.md) — a simple GIMPLE pass example

## Example 2: "GCC ICEs when compiling my code at -O2"

1. Read [pattern-ice-diagnosis](../wiki/patterns/ice-diagnosis.md) — ICE workflow
2. Read [pattern-pass-bisection](../wiki/patterns/pass-bisection.md) — identify failing pass
3. Use [technique-debug-counter](../wiki/techniques/debug-counter.md) — narrow to specific transformation
4. Use [technique-dump-output](../wiki/techniques/dump-output.md) — inspect IR before crash

## Example 3: "My optimization produces wrong code"

1. Read [pattern-wrong-code-narrowing](../wiki/patterns/wrong-code-narrowing.md) — test oracle validation
2. Read [pattern-pass-bisection](../wiki/patterns/pass-bisection.md) — binary search over passes
3. Read [technique-dump-output](../wiki/techniques/dump-output.md) — compare dumps at pass boundary

## Example 4: "How do I use value ranges in my pass?"

1. Read [technique-value-range](../wiki/techniques/value-range.md) — range query APIs
2. Read [component-value-range](../wiki/components/value-range.md) — infrastructure overview
3. Study [pass-vrp](../wiki/passes/vrp.md) — how VRP uses ranges

## Example 5: "What's the right format for a GCC patch?"

1. Read [convention-coding-style](../wiki/conventions/coding-style.md) — formatting rules
2. Read [convention-changelog](../wiki/conventions/changelog.md) — ChangeLog format
3. Read [convention-test-naming](../wiki/conventions/test-naming.md) — test naming
4. Read [convention-patch-format](../wiki/conventions/patch-format.md) — patch generation
5. Read [convention-review-checklist](../wiki/conventions/review-checklist.md) — final checklist

## Example 6: "Should I use match.pd or write a new pass?"

1. Read [technique-match-pd](../wiki/techniques/match-pd.md) — what match.pd can do
2. Read [component-passes](../wiki/components/passes.md) — when a full pass is needed
3. Decision: match.pd for single-statement unconditional simplifications; new pass for multi-statement patterns needing dataflow analysis
