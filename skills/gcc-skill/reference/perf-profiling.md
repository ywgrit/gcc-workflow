# Profiling cc1 with perf

## Quick Profile

```bash
# Profile cc1 on a single file
perf record -g ~/hgcc/build/gcc/cc1 -O2 -quiet test.c -o /dev/null
perf report

# Profile with call graph
perf record -g --call-graph dwarf ~/hgcc/build/gcc/cc1 -O2 -quiet test.c
perf report --stdio | head -40
```

## Common Workflows

### Find Hot Functions

```bash
perf record -g ~/hgcc/build/gcc/cc1 -O2 -quiet test-large.c
perf report --sort=symbol -n --stdio | head -30
```

### Compare Before/After a Change

```bash
# Before
perf record -o perf-before.data ~/hgcc/build/gcc/cc1 -O2 test.c
perf report -i perf-before.data --stdio > before.txt

# After
perf record -o perf-after.data ~/hgcc/build/gcc/cc1 -O2 test.c
perf report -i perf-after.data --stdio > after.txt

diff before.txt after.txt
```

### Flame Graph

```bash
perf record -g ~/hgcc/build/gcc/cc1 -O2 -quiet test.c
perf script | stackcollapse-perf.pl | flamegraph.pl > flame.svg
```

## What to Look For in cc1 Profiles

| Hot Function | Meaning |
|-------------|---------|
| `dom_walker::walk` | Dominator tree traversal — your pass or a dependent pass |
| `gimple_build_*` | Creating new GIMPLE statements — excessive allocation |
| `update_stmt` / `update_ssa` | SSA form maintenance — try to batch updates |
| `bitmap_*` functions | Bitmap operations — dataflow or liveness analysis |
| `ggc_*` / `ggc_internal_alloc` | GC allocations — excessive tree creation |
| `htab_*` | Hash table operations — your pass may have an inefficient hash |
| `walk_gimple_*` | GIMPLE traversal — check if you're walking more than needed |

## Using callgrind (More Detail, Slower)

```bash
valgrind --tool=callgrind --dump-instr=yes ~/hgcc/build/gcc/cc1 -O2 -quiet test.c
callgrind_annotate callgrind.out.* | head -50
```

Better for understanding exact instruction counts and cache behavior, but 10-50x slower than perf. Use only on small test files.

## Interpreting Results for Your Pass

1. If your pass's `execute()` function is in the top 20 hot functions → it's worth optimizing.
2. If hot functions are in GCC infrastructure (domwalk, SSA update, bitmap) → your pass may be triggering too much maintenance work.
3. If hot functions are in memory allocation → reduce temporary tree/node creation.
4. If nothing from your pass appears in top 50 → your pass is not a performance concern.
