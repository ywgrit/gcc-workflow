# GCC Pass Development — Phase 1 Prompt

Develop a new GCC GIMPLE optimization pass that folds canonical patterns to simplify the IR while preserving semantic correctness. The target host compiler is GCC trunk on **x86_64-linux-gnu**, with a secondary target of **aarch64-linux-gnu**. Implement the pass in C++ following GCC coding conventions. Both in-tree pass development and GCC plugin mode are supported; the default seed assumes in-tree development.

## Pass Information

- **Pass name**: `tree-canon` (GIMPLE canonicalization — example seed, replace with your actual pass)
- **IR level**: GIMPLE (tree SSA)
- **Baseline**: GCC trunk at `-O2` without the new pass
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

1. **Multiply-by-two to addition**: `x * 2` → `x + x` (only when the constant is exactly 2)
2. **Redundant comparison pair**: `(x > y) || (x < y)` → `x != y` (when both comparisons share operands)

The reference transformation is:

1. Walk GIMPLE statements in each basic block via `gimple_stmt_iterator`.
2. For each assignment `lhs = op1 * 2`, verify the constant is exactly the integer literal `2`, the type is integral, and the transformation is safe (x*2→x+x is always safe for all integer types).
3. For each assignment `lhs = (a > b) | (a < b)`, verify both comparisons use the same SSA name operands via `operand_equal_p`, neither operand has side effects, and the result type is `boolean_type_node`.
4. Replace matched statements using `gimple_build_assign` with the new RHS and `gsi_replace`.
5. Update SSA form via `update_stmt()` and mark for folding.
6. Provide dump output at `-fdump-tree-canon` showing before/after for every transformation.

## Official Acceptance

The pass must:
1. **Bootstrap**: GCC builds itself with the pass enabled.
2. **Testsuite**: `make check-gcc` with zero regressions.
3. **Correctness**: No miscompilations on the 10 synthetic micro-tests and 3 open benchmarks.

Verify with:

```bash
# Quick verification
/path/to/build/gcc/xgcc -B/path/to/build/gcc -O2 -c test.c -o test.o
/path/to/build/gcc/xgcc -B/path/to/build/gcc -O2 -fdump-tree-canon -c test.c
grep "AFTER pass_canon" test.c.*.canon

# Testsuite subset
make check-gcc RUNTESTFLAGS="tree-ssa.exp dg.exp"
```

When working in this release repository:

```bash
bash scripts/verify-pass.sh --gcc /path/to/build/gcc/xgcc --test-file test.c
```

During development, use eight representative test programs before running all 13:

| Test | program_size | loop_nest_depth | operation_mix |
|---|---:|---:|---|
| `canon-mul2-1.c` (synthetic) | 15 | 0 | integer |
| `canon-mul2-2.c` (synthetic) | 30 | 1 | integer |
| `canon-cmp-1.c` (synthetic) | 25 | 0 | integer |
| `canon-cmp-2.c` (synthetic) | 40 | 2 | integer |
| `canon-mixed-1.c` (synthetic) | 60 | 2 | mixed |
| `canon-mixed-2.c` (synthetic) | 50 | 3 | mixed |
| `canon-nofold-1.c` (synthetic) | 20 | 0 | integer |
| `canon-nofold-2.c` (synthetic) | 35 | 1 | fp-heavy |
| `CoreMark` (open benchmark) | ~2,000 | 2 | mixed |
| `Embench/aes` (open benchmark) | ~500 | 2 | integer |

After any major pass logic change, run the full 13-program evaluation.

## Workflow Requirements

- Record every compile-time and benchmark measurement in `benchmark.csv`.
- Record every candidate patch in `patch-log.jsonl` and maintain parent links as a DAG.
- Keep profiling records (`-ftime-report`, `perf` on cc1, `callgrind`) for each major design iteration.
- Actively evaluate and use relevant GCC APIs: `gimple_stmt_iterator`, `gimple_assign_rhs_code`, `gimple_build_assign`, `gsi_replace`, `update_stmt`, `operand_equal_p`, `integer_onep`, `tree_to_uhwi`, `dump_printf_loc`.
- Use GCCWiki for research on GIMPLE IR, SSA form, pass manager, GIMPLE statement iteration, constant folding, integer type semantics, and GCC coding conventions. Consult `gcc/doc/gccint.texi` for authoritative reference.
- Use gcc-analysis-skill when interpreting `-ftime-report` output, profiling cc1, or analyzing dump files.
- Before implementing, verify the patterns are not already handled by `match.pd` or existing tree passes. Study `gcc/tree-ssa-math-opts.cc`, `gcc/match.pd`, and `gcc/tree-ssa-forwprop.cc` for patterns and idioms.
- For in-tree development: modify `gcc/passes.def` to register the pass. For plugin development: use `PLUGIN_PASS_MANAGER_SETUP` — see `docs/workflow-design.md` for details.
- Do not copy-paste large blocks of GPL code without understanding and attribution; reuse public GPL-compatible patterns from existing passes.

## Phase 1 Goal

Research existing GIMPLE passes for patterns and idioms. Understand the GIMPLE IR, SSA form, use-def chains, and the pass manager lifecycle. Produce the first correct implementation that:

1. Passes bootstrap and `make check-gcc` without regressions.
2. Correctly folds both seed patterns.
3. Emits dump output at `-fdump-tree-canon` for every transformation.
4. Does not transform when the pattern is not an exact match (wrong constant, different operands, side effects).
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
### Pass Ordering: why after pass_ccp and before pass_forwprop?

## Implementation Plan
### Files to create/modify (in-tree: gcc/tree-ssa-canon.cc, gcc/passes.def, gcc/Makefile.in; plugin: gcc-canon.c, Makefile)
### Key GCC APIs
### Testing Strategy — synthetic tests + open benchmarks
### Risks — match.pd interactions, signed integer nuances

## Open Questions
### Should this extend to `x * 4` → `x << 2` or leave that to match.pd?
### Should boolean pattern folding extend to `(x >= y) || (x < y)` → `true`?
```

Prepare to run `/humanize:gen-plan` on that draft to generate the detailed implementation plan.
