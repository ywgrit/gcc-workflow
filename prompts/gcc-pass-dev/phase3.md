# GCC Pass Development — Phase 3 Prompt

Develop a new GCC GIMPLE optimization pass that minimizes the runtime of the generated code while preserving semantic correctness. The target host compiler is GCC trunk on **x86_64-linux-gnu**, with a secondary target of **aarch64-linux-gnu**. Implement the pass in C++ following GCC coding conventions.

## Pass Information

- **Pass name**: `tree-ssa-strength-reduce` (strength reduction for integer arithmetic)
- **IR level**: GIMPLE (tree SSA)
- **Baseline**: Phase 2 best candidate + `-O2`
- **Pass type**: GIMPLE optimization
- **Test program count**: 15 synthetic micro-tests + 5 real-world benchmarks
- **Variable axes**:
  - `program_size` (lines of code: 10 to 50,000+)
  - `loop_nest_depth` (1 to 4)
  - `operation_mix` (integer-heavy, floating-point-heavy, mixed)
- **Constant axes**:
  - `target = x86_64-linux-gnu`
  - `optimization_level = -O2`
  - `language = C`

The pass scans GIMPLE basic blocks for strength-reducible expressions. It must return transformed GIMPLE that preserves the original program semantics for all legal inputs.

The reference transformation is:

1. Walk GIMPLE statements in each basic block via `gimple_stmt_iterator`.
2. For each assignment `lhs = op1 CODE op2`, check whether `CODE` and operands match a reducible pattern.
3. Verify the transformation is legal: check types, signedness, and value-range information.
4. Replace matched patterns with strength-reduced equivalents.
5. Update SSA form via `update_stmt()`.

## Official Acceptance

The pass must pass bootstrap, `make check-gcc` with zero regressions, and no miscompilations on the full 20-program test suite. Additionally, the pass must not regress any SPEC CPU2017 benchmark.

When working in this release repository, a quick correctness check:

```bash
bash scripts/verify-pass.sh --gcc /tmp/gcc-install/bin/gcc --test-file gcc/testsuite/gcc.dg/tree-ssa/strength-reduce-1.c
```

During development, use eight representative test programs before running all 20:

| Test | program_size | loop_nest_depth | operation_mix |
|---|---:|---:|---|
| `str-red-1.c` | 15 | 0 | integer |
| `str-red-2.c` | 30 | 1 | integer |
| `str-red-3.c` | 45 | 1 | integer-heavy |
| `str-red-4.c` | 25 | 2 | integer |
| `str-red-5.c` | 60 | 2 | mixed |
| `str-red-6.c` | 40 | 3 | integer |
| `str-red-7.c` | 80 | 3 | fp-heavy |
| `str-red-8.c` | 50 | 4 | mixed |

After any major performance improvement, run the full 20-program + SPEC CPU2017 evaluation.

## Workflow Requirements

- Record every performance-related commit in `benchmark.csv`.
- Record every candidate in `patch-log.jsonl` and maintain parent links as a DAG.
- Keep profiling records for each major optimization direction.
- Actively evaluate and use relevant GCC APIs and infrastructure.
- Use gcc-internals-skill for research on GIMPLE IR, target hooks, pass ordering, and GCC pass internals.
- Use gcc-analysis-skill when interpreting `-ftime-report` output, profiling cc1, or analyzing dump files.
- Do not copy code from existing GCC passes.

## Phase 3 Goal

Start from the best correct Phase 2 implementation. Phase 3 has two objectives — run additional Phase 2-style exploration for any remaining optimization opportunities, then analyze the workload distribution and specialize the pass for different program categories.

### Part A: Additional Exploration

If Phase 2 left any unexplored directions, or if profiling of the Phase 2 best candidate reveals new bottlenecks, run another exploration pass. Follow the same Phase 2 discipline: list directions, rank by expected benefit and risk, explore each for at most five iterations, and collect before/after data.

### Part B: Program-Category Specialization

Analyze the full 20-program test suite and identify distinct program categories based on the variable axes:

- **Straight-line code** (`loop_nest_depth = 0`): Small functions with no loops. The pass may have negligible benefit here — consider gating the pass to skip these functions entirely if there are no reducible patterns.
- **Simple loop bodies** (`loop_nest_depth = 1`): The sweet spot for strength reduction. Focus on detecting induction variables and replacing them.
- **Moderately nested loops** (`loop_nest_depth = 2-3`): Higher register pressure. Ensure the pass doesn't increase register pressure through excessive address computation expansion.
- **Deeply nested loops** (`loop_nest_depth = 4`): Small inner-loop bodies. Transformation cost is amortized. Aggressively apply all safe reductions.
- **Integer-heavy code**: All patterns fire. Full coverage.
- **Floating-point-heavy code**: Integer strength reduction has no benefit. Gate the pass early to avoid walking statements.
- **Mixed code**: Partial coverage — apply only to integer sub-expressions.

Design dispatch logic and specialized behavior only where the measured win justifies the added complexity. The final candidate should be evaluated on the full 20-program set, not only on the eight development programs, plus SPEC CPU2017 to verify no real-world regressions.

### Part C: Target and Tuning Specialization

Consider target-specific behavior:

- **x86_64**: The `lea` instruction can compute `x*5`, `x*9`, etc. in one cycle. Avoid replacing multiplication by small constants that map to single `lea` instructions. Use x86_64 cost model information.
- **aarch64**: Different addressing modes and shift constraints. Verify the pass's transformations do not generate worse code on aarch64.
- **`-Os` vs `-O3`**: Under `-Os` (optimize for size), strength reduction may increase code size (shift+add sequences can be longer than a single multiply instruction). Consider adding a size check.

### Part D: Upstream-Ready Patch

The final deliverable:

```
0001-Add-tree-ssa-strength-reduce-pass.patch
├── gcc/ChangeLog
├── gcc/tree-ssa-strength-reduce.h
├── gcc/tree-ssa-strength-reduce.cc
├── gcc/passes.def
├── gcc/common.opt (if new -f flag)
├── gcc/doc/invoke.texi
├── gcc/testsuite/gcc.dg/tree-ssa/strength-reduce-*.c
└── gcc/testsuite/ChangeLog
```

Before implementing, write an implementation-plan draft and save it to:

```text
docs/draft.md
```

Structure the Phase 3 draft as:

```
## Phase 2 Best Candidate Summary
### Current compile-time overhead: X%
### Current code-quality improvement: Y%
### Remaining unexplored directions

## Part A: Additional Exploration
### New direction A: [name] (rank, risk, expected_benefit)
### ...

## Part B: Program-Category Specialization
### Category analysis of 20-program suite
### Dispatch / gate design per category
### Measured benefit per category

## Part C: Target Tuning
### x86_64 cost model integration
### aarch64 cross-validation
### -Os vs -O3 behavior

## Part D: Upstream Checklist
### Changelog format
### Testsuite additions
### Documentation
```

Prepare to run `/humanize:gen-plan` on that draft to generate the detailed implementation plan.
