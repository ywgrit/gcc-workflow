# GCC Pass Development — Phase 2 Prompt

Develop a new GCC GIMPLE optimization pass that minimizes the runtime of the generated code while preserving semantic correctness. The target host compiler is GCC trunk on **x86_64-linux-gnu**, with a secondary target of **aarch64-linux-gnu**. Implement the pass in C++ following GCC coding conventions.

## Pass Information

- **Pass name**: `tree-ssa-strength-reduce` (strength reduction for integer arithmetic)
- **IR level**: GIMPLE (tree SSA)
- **Baseline**: Phase 1 best candidate + `-O2`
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
3. Verify the transformation is legal: check types (`INTEGER_TYPE`), signedness, and value-range information.
4. If a constant operand is a power of two and the operation is `MULT_EXPR`, replace with `LSHIFT_EXPR` by `log2(constant)`.
5. If unsigned division/modulo by a power-of-two constant, replace with `RSHIFT_EXPR` / `BIT_AND_EXPR`.
6. Update the SSA form via `update_stmt()`.

## Official Acceptance

The pass must pass bootstrap, `make check-gcc` with zero regressions, and no miscompilations on the full 20-program test suite.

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

After any major performance improvement, run the full 20-program evaluation.

## Workflow Requirements

- Record every performance-related commit in `benchmark.csv`.
- Record every candidate in `patch-log.jsonl` and maintain parent links as a DAG.
- Keep profiling records (`-ftime-report`, `perf` on cc1, `callgrind`) for each major optimization direction.
- Actively evaluate and use relevant GCC APIs and infrastructure.
- Use gcc-internals-skill for research on GIMPLE IR, SSA form, dataflow, GCC pass internals.
- Use gcc-analysis-skill when interpreting `-ftime-report` output, profiling cc1, or analyzing dump files.
- Do not copy code from existing GCC passes.

## Phase 2 Goal

Start from the best correct Phase 1 implementation. Phase 2 is an exploration phase: use `-ftime-report`, `perf`, GCC dump files, and public documentation to identify as many plausible optimization directions as possible, then explore them systematically.

The draft must list the candidate optimization directions, rank them by expected benefit and implementation risk, and split each direction into concrete subtasks. Consider:

- **Pattern coverage**: signed multiplication by non-power-of-two constants (replace with shift+add sequences), division by constant (reciprocal multiplication), modulo by non-power-of-two, repeated addition-to-multiplication in loops, bitwise operation simplification.
- **Compile-time cost**: early exit when no candidates exist (fast bitmap check over statement kinds), avoid iterator invalidation, reuse existing SSA use-def information, minimize `update_stmt` calls by batching.
- **Memory behavior**: use GCC's `object_allocator` for temporary data structures, avoid heap allocation in the hot path, keep the pass's GC footprint small.
- **Interaction with other passes**: verify the pass's effect survives through CCP, VRP, and DOM. Check whether `match.pd` canonical forms undo or duplicate the pass's transformations. Test pass ordering: should this run before or after reassociation? Before or after loop optimizations?
- **Scalar evolution / loop knowledge**: exploit SCEV for induction variable strength reduction inside loops (this is the classic strength-reduction case).
- **Target sensitivity**: x86_64 `lea` can encode `x*5` in one instruction — avoid reducing when the replacement is worse. Use target cost hooks where available.
- **Debugging support**: add `-fdbg-cnt` support for bisecting pass-related failures. Add useful dump-file output at `-fdump-tree-strength-reduce`.
- **Tunability**: add `--param` knobs for the maximum number of transformations per function, and for the shift-add expansion depth.

Explore each optimization direction for at most five iterations. If a direction cannot be implemented cleanly, fails correctness, causes testsuite regressions, or does not show a credible path to improvement after those iterations, record the evidence and move to the next ranked direction.

For each explored direction, collect before/after data on the eight representative test programs:
- Compile-time delta (`-ftime-report`)
- Generated code performance delta (benchmark runtime)
- Tests affected (improved, unchanged, regressed)
- Dump-file evidence of correct transformation

Before implementing, write an implementation-plan draft and save it to:

```text
docs/draft.md
```

Structure the Phase 2 draft as:

```
## Phase 1 Baseline Summary
### Current compile-time overhead: X%
### Current code-quality improvement: Y%
### Correctness: N/N tests pass

## Candidate Optimization Directions
### Direction A: [name] (rank=1, risk=low, expected_benefit=high)
### Direction B: [name] (rank=2, risk=medium, expected_benefit=medium)
### ...

## Exploration Budget
### Per direction: 5 iterations max
### Total directions to explore: N

## Measurement Plan
### Benchmarks and profiling methodology
### Success criteria per direction
```

Prepare to run `/humanize:gen-plan` on that draft to generate the detailed implementation plan.
