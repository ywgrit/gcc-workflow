# GCC Pass Development — Main Prompt

Develop a new GCC GIMPLE optimization pass that folds canonical patterns to simplify the IR while preserving semantic correctness. The target host compiler is GCC trunk on **x86_64-linux-gnu**, with a secondary target of **aarch64-linux-gnu**. Implement the pass in C++ following GCC coding conventions. Both in-tree pass development and GCC plugin mode are supported; the default seed assumes in-tree development.

## Pass Information

- **Pass name**: `tree-canon` (GIMPLE canonicalization — example seed, replace with your actual pass)
- **IR level**: GIMPLE (tree SSA)
- **Pass type**: `GIMPLE_PASS`
- **Insertion position**: **Determine using the anchor-pass GIMPLE matching methodology.** Do NOT hardcode an insertion position. Use `gcc-analysis-skill`: `reference/06-pass-insertion.md` to find the correct position. The pass should be placed where, after it runs, the GIMPLE IR matches the source-modified version at the first downstream anchor pass.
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

## Acceptance Criteria

The pass must:

1. **Bootstrap**: GCC builds itself with the pass enabled.
2. **Testsuite**: `make check-gcc` with zero regressions.
3. **Correctness**: No miscompilations on the test suite.
4. **Dump output**: Every transformation logged at `-fdump-tree-canon`.

## Verification (Tiered — Must Follow This Order)

### Quick Tier (run after every code change)

```bash
# Compile and run a single test file
/path/to/build/gcc/xgcc -B/path/to/build/gcc -O2 -c test.c -o test.o

# Check dump output
/path/to/build/gcc/xgcc -B/path/to/build/gcc -O2 -fdump-tree-canon -c test.c
grep "AFTER pass_canon" test.c.*.canon

# Or use the verification script
bash scripts/verify-pass.sh --gcc /path/to/build/gcc/xgcc --test-file test.c
bash scripts/verify-pass.sh --gcc /path/to/build/gcc/xgcc --test-file test.c \
  --dump-flag "-fdump-tree-canon" --dump-must-contain "Replaced"
```

### Standard Tier (run when feature is stable)

```bash
# Run relevant testsuite subsets
make check-gcc RUNTESTFLAGS="tree-ssa.exp dg.exp"
```

### Full Tier (run once before declaring done)

```bash
# Bootstrap GCC with the pass enabled
make bootstrap

# Full testsuite
make check-gcc

# aarch64 cross-compilation smoke test
/path/to/aarch64-gcc/xgcc -B/path/to/aarch64-gcc/gcc -O2 -c test.c
```

**Important**: Do NOT skip from Quick to Full. The Quick tier catches most bugs in seconds. Full bootstrap (2-4 hours) is only for final validation.

## Test Programs

During development, use representative test programs before running the full suite:

| Test | program_size | loop_nest_depth | operation_mix |
|---|---:|---:|---|
| `test-mul2-1.c` (synthetic) | 15 | 0 | integer |
| `test-mul2-2.c` (synthetic) | 30 | 1 | integer |
| `test-cmp-1.c` (synthetic) | 25 | 0 | integer |
| `test-cmp-2.c` (synthetic) | 40 | 2 | integer |
| `test-mixed-1.c` (synthetic) | 60 | 2 | mixed |
| `test-mixed-2.c` (synthetic) | 50 | 3 | mixed |
| `test-nofold-1.c` (synthetic) | 20 | 0 | integer |
| `test-nofold-2.c` (synthetic) | 35 | 1 | fp-heavy |

## Workflow Requirements

- Record every compile-time measurement in `benchmark.csv`.
- Record every candidate patch in `patch-log.jsonl` and maintain parent links as a DAG.
- Actively evaluate and use relevant GCC APIs: `gimple_stmt_iterator`, `gimple_assign_rhs_code`, `gimple_build_assign`, `gsi_replace`, `update_stmt`, `operand_equal_p`, `integer_onep`, `tree_to_uhwi`, `dump_printf_loc`.
- Use GCCWiki for research on GIMPLE IR, SSA form, pass manager, GIMPLE statement iteration, constant folding, integer type semantics, and GCC coding conventions. Consult `gcc/doc/gccint.texi` for authoritative reference.
- Before implementing, verify the patterns are not already handled by `match.pd` or existing tree passes. Study `gcc/tree-ssa-math-opts.cc`, `gcc/match.pd`, and `gcc/tree-ssa-forwprop.cc` for patterns and idioms.
- For in-tree development: modify `gcc/passes.def` to register the pass. For plugin development: use `PLUGIN_PASS_MANAGER_SETUP`.
- Do not copy-paste large blocks of GPL code without understanding and attribution; reuse public GPL-compatible patterns from existing passes.

## Goal

Research existing GIMPLE passes for patterns and idioms. Understand the GIMPLE IR, SSA form, use-def chains, and the pass manager lifecycle. Produce a correct implementation that:

1. Passes bootstrap and `make check-gcc` without regressions.
2. Correctly applies the target transformations.
3. Emits dump output for every transformation.
4. Does not transform when the pattern is not an exact match.
5. Integrates cleanly into the pass pipeline with an appropriate gate function.
6. Respects GCC coding conventions.

This prompt focuses on **correctness only**. If compile-time overhead becomes a concern (pass takes >5% of total compilation time), use the separate `optimize.md` prompt afterward.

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
### Pass Ordering: determined via anchor-pass GIMPLE matching (see gcc-analysis-skill: reference/06-pass-insertion.md)

## Implementation Plan
### Files to create/modify
### Key GCC APIs
### Testing Strategy
### Risks — match.pd interactions, signed integer nuances

## Open Questions
```

The draft serves as the implementation blueprint. Proceed to implement following the draft, verifying at each tier before advancing.
