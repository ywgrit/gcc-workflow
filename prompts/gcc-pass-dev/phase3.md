# GCC Pass Development — Phase 3 Prompt

Develop a new GCC GIMPLE optimization pass that folds canonical patterns to simplify the IR while preserving semantic correctness. Start from the best correct Phase 2 implementation.

## Pass Information

- **Pass name**: `tree-canon` (GIMPLE canonicalization — example seed, replace with your actual pass)
- **IR level**: GIMPLE (tree SSA)
- **Baseline**: Phase 2 best candidate + `-O2`
- **Pass type**: `GIMPLE_PASS`, inserted after `pass_ccp` and before `pass_forwprop`
- **Test program count**: 10 synthetic micro-tests + 3 open-source benchmarks
- **Variable axes**:
  - `program_size` (lines of code: 15 to 50,000+)
  - `loop_nest_depth` (0 to 4)
  - `operation_mix` (integer-heavy, floating-point-heavy, mixed)
- **Constant axes**:
  - `target = x86_64-linux-gnu`
  - `optimization_level = -O1` and above
  - `language = C`

The pass scans GIMPLE basic blocks for two foldable patterns and replaces them with simpler equivalents:

1. **Multiply-by-two to addition**: `x * 2` → `x + x`
2. **Redundant comparison pair**: `(x > y) || (x < y)` → `x != y`

## Official Acceptance

Same as Phase 1 & 2 — bootstrap, testsuite, no miscompilations. Additionally, the final candidate must pass on the full 13-program suite plus aarch64 cross-compilation smoke test.

Verify with:

```bash
bash scripts/verify-pass.sh --gcc /path/to/build/gcc/xgcc --test-file test.c
make check-gcc RUNTESTFLAGS="tree-ssa.exp dg.exp"
/path/to/aarch64-gcc/xgcc -B/path/to/aarch64-gcc/gcc -O2 -c test.c
```

During development, use the eight representative test programs:

| Test | program_size | loop_nest_depth | operation_mix |
|---|---:|---:|---|
| `canon-mul2-1.c` | 15 | 0 | integer |
| `canon-mul2-2.c` | 30 | 1 | integer |
| `canon-cmp-1.c` | 25 | 0 | integer |
| `canon-cmp-2.c` | 40 | 2 | integer |
| `canon-mixed-1.c` | 60 | 2 | mixed |
| `canon-mixed-2.c` | 50 | 3 | mixed |
| `canon-nofold-1.c` | 20 | 0 | integer |
| `canon-nofold-2.c` | 35 | 1 | fp-heavy |

After any major change, run the full 13-program + cross-target evaluation.

## Workflow Requirements

- Record every performance-related commit in `benchmark.csv`.
- Record every candidate in `patch-log.jsonl` and maintain parent links as a DAG.
- Keep profiling records for each major optimization direction.
- Actively evaluate and use relevant GCC APIs and infrastructure.
- Use GCCWiki for research on GIMPLE IR, target hooks, pass ordering, and GCC pass internals.
- Use gcc-analysis-skill when interpreting `-ftime-report` output, profiling cc1, or analyzing dump files.

## Phase 3 Goal

Start from the best correct Phase 2 implementation. Phase 3 has four objectives:

### Part A: Additional Exploration

If Phase 2 left any unexplored directions, or if profiling of the Phase 2 best candidate reveals new bottlenecks, run another exploration pass. Follow the same Phase 2 discipline: list directions, rank by expected benefit and risk, explore each for at most five iterations, and collect before/after data.

### Part B: Program-Category Specialization

Analyze the full 13-program test suite and identify distinct program categories based on the variable axes. The primary variable is `loop_nest_depth`, with programs clustering at depth 0-1 (straight-line), depth 2-3 (moderate loops), and depth 4 (deeply nested). Consider:

- **Straight-line code** (`loop_nest_depth = 0`): Both patterns fire on scalar code. Ensure the pass does not add overhead to tiny functions that already compile in microseconds.
- **Simple loop bodies** (`loop_nest_depth = 1`): The sweet spot — transformation cost is amortized across loop iterations. Apply all safe patterns aggressively.
- **Moderately nested loops** (`loop_nest_depth = 2-3`): Higher register pressure. Check that `x+x` does not increase register pressure vs `x*2` (which may use `lea`).
- **Deeply nested loops** (`loop_nest_depth = 4`): Every instruction counts — measure generated code performance carefully.
- **Integer-heavy code**: Both patterns fire. Full coverage.
- **Floating-point-heavy code**: Neither pattern fires. Gate the pass early.

Design dispatch logic and specialized behavior only where the measured win justifies the added complexity.

### Part C: Pass Interaction and Target Sensitivity

Systematically test interactions with neighboring passes:

```bash
for pass in ccp forwprop vrp dom reassoc; do
    gcc -fdisable-tree-${pass} -O2 test.c -o test_${pass}
done
```

Target-specific considerations:
- **x86_64**: `lea` can compute `x*2` as `(x,x,1)` in one cycle. Verify `x+x` is not worse in generated assembly.
- **aarch64**: Different addressing modes. Verify no regression.
- **`-Os` vs `-O3`**: Under `-Os`, `x+x` and `x*2` are both small. Under `-O3`, check the transformation does not block further optimizations.

### Part D: Upstream-Ready Patch

The final deliverable:

```
0001-Add-tree-canon-GIMPLE-canonicalization-pass.patch
├── gcc/ChangeLog          # Changelog entry
├── gcc/tree-ssa-canon.h   # Pass header
├── gcc/tree-ssa-canon.cc  # Pass implementation
├── gcc/passes.def         # Pass registration
├── gcc/Makefile.in        # Build system
├── gcc/common.opt         # Flag registration
├── gcc/doc/invoke.texi    # Documentation
├── gcc/testsuite/gcc.dg/tree-ssa/canon-*.c     # Positive tests
└── gcc/testsuite/gcc.dg/tree-ssa/canon-nofold-*.c  # Negative tests
```

Before implementing, write an implementation-plan draft and save it to:

```text
docs/draft.md
```

Prepare to run `/humanize:gen-plan` on that draft to generate the detailed implementation plan.
