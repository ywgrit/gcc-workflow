# GCC Pass Development — Phase 2 Prompt

Develop a new GCC GIMPLE optimization pass that folds canonical patterns to simplify the IR while preserving semantic correctness. Start from the best correct Phase 1 implementation and explore optimization directions systematically.

## Pass Information

- **Pass name**: `tree-canon` (GIMPLE canonicalization — example seed, replace with your actual pass)
- **IR level**: GIMPLE (tree SSA)
- **Baseline**: Phase 1 best candidate + `-O2`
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

Same as Phase 1 — bootstrap, testsuite, no miscompilations. Additionally, compile-time overhead must be measured and documented.

Verify with:

```bash
bash scripts/verify-pass.sh --gcc /path/to/build/gcc/xgcc --test-file test.c
```

During development, use the eight representative test programs before running all 13:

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

After any major performance improvement, run the full 13-program evaluation.

## Workflow Requirements

- Record every performance-related commit in `benchmark.csv`.
- Record every candidate in `patch-log.jsonl` and maintain parent links as a DAG.
- Keep profiling records (`-ftime-report`, `perf` on cc1, `callgrind`) for each major optimization direction.
- Actively evaluate and use relevant GCC APIs and infrastructure.
- Use GCCWiki for research on GIMPLE IR, SSA form, dataflow, GCC pass internals.
- Use gcc-analysis-skill when interpreting `-ftime-report` output, profiling cc1, or analyzing dump files.

## Phase 2 Goal

Start from the best correct Phase 1 implementation. Phase 2 is an exploration phase: use `-ftime-report`, `perf`, GCC dump files, KernelWiki/GCCWiki, and public documentation to identify as many plausible optimization directions as possible, then explore them systematically.

The draft must list the candidate optimization directions, rank them by expected benefit and implementation risk, and split each direction into concrete subtasks. Consider:

- **Pattern coverage**: extend `x * 2` to `x * (2^k)` → `x << k` (but check `match.pd` — GCC may already do this for shifts); add the `(x >= y) || (x < y)` → `true` tautology fold; add `(x > y) && (x < y)` → `false` contradiction fold; handle swapped operand order `(y > x) || (x > y)` → `x != y`.
- **Compile-time cost**: early exit via fast bitmap check over GIMPLE statement kinds (skip BBs with no `MULT_EXPR` or `BIT_IOR_EXPR`); avoid iterator invalidation during replacement; batch `update_stmt` calls; measure pass wall time at `-O2` on large translation units.
- **Memory behavior**: use GCC's `object_allocator` for any temporary data structures; avoid heap allocation in the hot walk path; keep GC memory footprint low.
- **Interaction with other passes**: verify transformed IR survives through `pass_ccp`, `pass_vrp`, `pass_dominator` without being undone. Check that `match.pd` does not canonicalize `x+x` back to `x*2` before code generation. Test pass ordering: does moving the pass before `pass_reassoc` enable more simplifications?
- **SCEV and loop knowledge**: inside loops, `x*2` may be an induction variable step — check that SCEV can still analyze the loop after the pass transforms the step expression.
- **Target sensitivity**: x86_64 `lea` can encode `x*2` as `(x,x,1)` in one instruction — the pass's transformation to `x+x` may not improve final code. Test the compiled output, not just the GIMPLE. On aarch64, `add x, x, x` is equally cheap — verify no regression.
- **Debugging support**: add `-fdbg-cnt=tree_canon` support for bisecting pass-related failures. Add detailed dump output at `-fdump-tree-canon-details` showing each BB scanned, each pattern tested, and each decision.
- **Tunability**: add `--param=tree-canon-max-transforms=N` to limit the number of transformations per function. Add `--param=tree-canon-enable-mul2-fold` and `--param=tree-canon-enable-cmp-fold` for independent toggling.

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
### Current compile-time overhead: 0.3% on the eight representative micro-tests (example — record your measured overhead)
### Current code-quality improvement: 1.02x on CoreMark (example — record your measured improvement)
### Correctness: 13/13 tests pass

## Candidate Optimization Directions
### Early-exit bitmap check (rank=1, risk=low, expected_benefit=medium)
### Pattern coverage expansion (rank=2, risk=medium, expected_benefit=high)
### Pass ordering experiment (rank=3, risk=low, expected_benefit=low)
### Target cost-model integration (rank=4, risk=high, expected_benefit=medium)
### Continue listing and ranking additional directions...

## Exploration Budget
### Per direction: 5 iterations max
### Total directions to explore: 8

## Measurement Plan
### Benchmarks and profiling methodology
### Success criteria per direction
```

Prepare to run `/humanize:gen-plan` on that draft to generate the detailed implementation plan.
