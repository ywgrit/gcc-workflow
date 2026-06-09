# GCC Pass Development — Phase 1 Prompt

Develop a new GCC GIMPLE optimization pass that minimizes the runtime of the generated code while preserving semantic correctness. The target host compiler is GCC trunk on **x86_64-linux-gnu**, with a secondary target of **aarch64-linux-gnu**. Implement the pass in C++ following GCC coding conventions.

## Pass Information

- **Pass name**: `tree-ssa-strength-reduce` (example: strength reduction for integer arithmetic)
- **IR level**: GIMPLE (tree SSA)
- **Baseline**: `-O2` without the new pass
- **Pass type**: GIMPLE optimization (registered in `passes.def` under the `all_passes` list)
- **Test program count**: 15 synthetic micro-tests + 5 real-world benchmarks
- **Variable axes**:
  - `program_size` (lines of code: 10 to 50,000+)
  - `loop_nest_depth` (1 to 4)
  - `operation_mix` (integer-heavy, floating-point-heavy, mixed)
- **Constant axes**:
  - `target = x86_64-linux-gnu`
  - `optimization_level = -O2`
  - `language = C`

The pass scans GIMPLE basic blocks for strength-reducible expressions (e.g., `x * 16` → `x << 4`, `x / 8` → `x >> 3` for unsigned, modulus by power-of-two, repeated addition patterns in loops). It must return transformed GIMPLE that preserves the original program semantics for all legal inputs.

The reference transformation is:

1. Walk GIMPLE statements in each basic block via `gimple_stmt_iterator`.
2. For each assignment `lhs = op1 CODE op2`, check whether `CODE` and operands match a reducible pattern.
3. Verify the transformation is legal: check types (`INTEGER_TYPE`), signedness (unsigned for division/modulo reduction), and value-range information when available.
4. If a constant operand is a power of two and the operation is `MULT_EXPR`, replace with `LSHIFT_EXPR` by `log2(constant)`.
5. If unsigned division/modulo by a power-of-two constant, replace with `RSHIFT_EXPR` / `BIT_AND_EXPR`.
6. Update the SSA form via `update_stmt()` and mark the statement for folding.

## Official Acceptance

The pass must pass:
1. **Bootstrap**: GCC builds itself with the pass enabled.
2. **Testsuite**: `make check-gcc` with zero regressions.
3. **Correctness**: No miscompilations on SPEC CPU2017, CoreMark, and the 15 synthetic micro-tests.

Use the official GCC testsuite infrastructure:

```bash
make check-gcc RUNTESTFLAGS="tree-ssa.exp"
```

When working in this release repository, a quick correctness check can be launched with:

```bash
bash scripts/verify-pass.sh --gcc /tmp/gcc-install/bin/gcc --test-file gcc/testsuite/gcc.dg/tree-ssa/strength-reduce-1.c
```

During development, use eight representative test programs before running the full 15+5 suite:

| Test | program_size | loop_nest_depth | operation_mix |
|---|---:|---:|---|
| `str-red-1.c` (`synthetic`) | 15 | 0 | integer |
| `str-red-2.c` (`synthetic`) | 30 | 1 | integer |
| `str-red-3.c` (`synthetic`) | 45 | 1 | integer-heavy |
| `str-red-4.c` (`synthetic`) | 25 | 2 | integer |
| `str-red-5.c` (`synthetic`) | 60 | 2 | mixed |
| `str-red-6.c` (`synthetic`) | 40 | 3 | integer |
| `str-red-7.c` (`synthetic`) | 80 | 3 | fp-heavy |
| `str-red-8.c` (`synthetic`) | 50 | 4 | mixed |
| `CoreMark` (`real`) | ~2,000 | 2 | mixed |
| `SPEC-625.x264_s` (`real`) | ~50,000 | 3 | integer-heavy |

After any major correctness improvement or pass logic change, run the full 20-program evaluation.

## Workflow Requirements

- Record every compile-time and benchmark measurement in `benchmark.csv`.
- Record every candidate patch in `patch-log.jsonl` and maintain parent links as a DAG.
- Keep profiling records (`-ftime-report`, `perf` on cc1, `callgrind`) for each major design iteration.
- Actively evaluate and use relevant GCC APIs and infrastructure: `gimple_stmt_iterator`, `fold_build2`, `update_stmt`, `integer_pow2p`, `tree_log2`, SSA value-range info, dominator info when helpful, and the GCC pass manager lifecycle.
- Use gcc-internals-skill for research on GIMPLE IR, SSA form, pass manager, GIMPLE statement iteration, constant folding, integer type semantics, and GCC coding conventions.
- Use gcc-analysis-skill when interpreting `-ftime-report` output, profiling cc1, or analyzing dump files.
- Do not copy code from existing GCC passes that implement similar functionality; study them for patterns only.

## Phase 1 Goal

Research existing GIMPLE optimization passes (especially `tree-ssa-math-opts.cc`, `tree-ssa-reassoc.cc`, and the match.pd pattern matching infrastructure). Understand the GIMPLE IR, SSA form, use-def chains, and the pass manager lifecycle. Produce the first correct implementation that:

1. Passes bootstrap and `make check-gcc` without regressions.
2. Correctly reduces strength of integer multiplication/division by power-of-two constants.
3. Handles unsigned division/modulo correctly.
4. Does not transform when the optimization is not legal (signed division, non-power-of-two).
5. Integrates cleanly into the pass pipeline with an appropriate gate function.
6. Respects GCC coding conventions.

Before implementing, write an implementation-plan draft and save it to:

```text
docs/draft.md
```

Structure the draft as:

```
## Design
### Pattern Recognition Strategy
### Transformation Legality Checks
### SSA Update Strategy
### Pass Ordering: why this position in passes.def?

## Implementation Plan
### Files to create/modify
### Key GCC APIs (gimple_stmt_iterator, fold_build2, update_stmt, etc.)
### Testing Strategy
### Risks (signed integer corner cases, interactions with CCP, VRP)

## Open Questions
### Should this handle floating-point multiplication?
### Should this integrate with match.pd instead of being a standalone pass?
```

Prepare to run `/humanize:gen-plan` on that draft to generate the detailed implementation plan.
