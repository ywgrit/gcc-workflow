# GCC Internals Knowledge Base

> Comprehensive knowledge base for GCC pass development and bug fixing.
> Optimized for LLM agent retrieval. Start from this file, then follow the
> query indexes and page cross-references.

## Quick Navigation

| I want to...               | Go to                                              |
| -------------------------- | -------------------------------------------------- |
| Write a GIMPLE pass        | [queries/by-ir-level.md](queries/by-ir-level.md)   |
| Debug an ICE               | [queries/by-problem.md](queries/by-problem.md)     |
| Learn a specific technique | [queries/by-technique.md](queries/by-technique.md) |
| Study an existing pass     | [queries/by-pass-type.md](queries/by-pass-type.md) |

## IR Levels

### GIMPLE (Tree SSA)

- [component-gimple](wiki/components/gimple.md) — GIMPLE IR overview, statement kinds
- [component-ssa](wiki/components/ssa.md) — Static Single Assignment form
- [component-cfg](wiki/components/cfg.md) — Control Flow Graph, basic blocks, edges
- [component-tree-ssa](wiki/components/tree-ssa.md) — Tree SSA optimization framework

### RTL

- [component-rtl-ssa](wiki/components/rtl-ssa.md) — RTL IR and SSA on RTL
- [component-df](wiki/components/df.md) — Dataflow analysis framework

### IPA

- [component-ipa](wiki/components/ipa.md) — Inter-procedural analysis framework
- [component-cgraph](wiki/components/cgraph.md) — Call graph

## Optimization Passes

### GIMPLE Passes

- [pass-ccp](wiki/passes/ccp.md) — Conditional Constant Propagation
- [pass-forwprop](wiki/passes/forwprop.md) — Forward Propagation
- [pass-dom](wiki/passes/dom.md) — Dominator Optimizations
- [pass-vrp](wiki/passes/vrp.md) — Value Range Propagation
- [pass-reassoc](wiki/passes/reassoc.md) — Reassociation
- [pass-dse](wiki/passes/dse.md) — Dead Store Elimination
- [pass-dce](wiki/passes/dce.md) — Dead Code Elimination
- [pass-phiopt](wiki/passes/phiopt.md) — PHI node optimization
- [pass-scev-cprop](wiki/passes/scev-cprop.md) — Scalar evolution-based copy propagation
- [pass-loop](wiki/passes/loop.md) — Loop optimization passes
- [pass-vect](wiki/passes/vect.md) — Tree vectorization

### RTL Passes

- [pass-combine](wiki/passes/combine.md) — Instruction combination
- [pass-cse](wiki/passes/cse.md) — Common Subexpression Elimination
- [pass-fwprop](wiki/passes/fwprop-rtl.md) — RTL Forward Propagation
- [pass-gcse](wiki/passes/gcse.md) — Global CSE
- [pass-ira](wiki/passes/ira.md) — Integrated Register Allocator
- [pass-lra](wiki/passes/lra.md) — Local Register Allocator
- [pass-sched](wiki/passes/sched.md) — Instruction scheduling

### IPA Passes

- [pass-ipa-cp](wiki/passes/ipa-cp.md) — IPA Constant Propagation
- [pass-ipa-inline](wiki/passes/ipa-inline.md) — IPA Inlining
- [pass-ipa-sra](wiki/passes/ipa-sra.md) — IPA Scalar Replacement of Aggregates

## Implementation Techniques

- [technique-gsi-iteration](wiki/techniques/gsi-iteration.md) — GIMPLE statement iteration patterns
- [technique-ssa-update](wiki/techniques/ssa-update.md) — SSA form update after transformations
- [technique-dump-output](wiki/techniques/dump-output.md) — Dump file output and debugging
- [technique-debug-counter](wiki/techniques/debug-counter.md) — Debug counters for pass bisection
- [technique-pass-gating](wiki/techniques/pass-gating.md) — Pass gate functions and early exit
- [technique-value-range](wiki/techniques/value-range.md) — Value range queries and folding
- [technique-match-pd](wiki/techniques/match-pd.md) — match.pd pattern writing
- [technique-fold-const](wiki/techniques/fold-const.md) — Constant folding APIs
- [technique-dom-walk](wiki/techniques/dom-walk.md) — Dominator tree walkers
- [technique-scev](wiki/techniques/scev.md) — Scalar evolution and induction variables

## Problem → Solution Patterns

- [pattern-ice-diagnosis](wiki/patterns/ice-diagnosis.md) — Internal Compiler Error diagnosis
- [pattern-wrong-code-narrowing](wiki/patterns/wrong-code-narrowing.md) — Wrong-code bug narrowing
- [pattern-pass-bisection](wiki/patterns/pass-bisection.md) — Identifying the failing pass
- [pattern-regression-isolation](wiki/patterns/regression-isolation.md) — Testsuite regression isolation
- [pattern-compile-time-regression](wiki/patterns/compile-time-regression.md) — Compile-time overhead diagnosis

## Conventions

- [convention-coding-style](wiki/conventions/coding-style.md) — GCC coding style guide
- [convention-gimple-equivalence](wiki/conventions/gimple-equivalence.md) — GIMPLE dump structural and semantic equivalence
- [convention-changelog](wiki/conventions/changelog.md) — ChangeLog format and requirements
- [convention-test-naming](wiki/conventions/test-naming.md) — Testsuite naming and directives
- [convention-patch-format](wiki/conventions/patch-format.md) — Patch formatting for submission
- [convention-review-checklist](wiki/conventions/review-checklist.md) — Upstream patch review checklist

## Migration Guides

- [migration-pass-api](wiki/migration/pass-api.md) — Pass API changes across GCC versions
- [migration-gimple-api](wiki/migration/gimple-api.md) — GIMPLE API deprecations and replacements
- [migration-value-range](wiki/migration/value-range.md) — Value range infrastructure changes

## Key Components

- [component-passes](wiki/components/passes.md) — Pass manager architecture
- [component-gimple](wiki/components/gimple.md) — GIMPLE IR implementation
- [component-value-range](wiki/components/value-range.md) — Value range infrastructure
- [component-alias](wiki/components/alias.md) — Alias analysis
- [component-fold-const](wiki/components/fold-const.md) — Constant folding
- [component-match-pd](wiki/components/match-pd.md) — match.pd pattern matching
- [component-builtins](wiki/components/builtins.md) — Builtin function handling
- [component-target](wiki/components/target.md) — Target hooks and machine descriptions
- [component-testsuite](wiki/components/testsuite.md) — DejaGnu testsuite infrastructure
