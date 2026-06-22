# Diagnosis Playbook — Signal → Cause → Fix

For each observed performance signal, what does it typically mean, and what's the first fix to try?

## How to use this doc

For each *pattern* below:

- **Signals** — specific metric values or observations that flag this pattern.
- **Why** — the underlying cause.
- **First-line fix** — the cheapest change to try.
- **Deeper fixes** — when first-line isn't enough.
- **Exceptions** — cases where this pattern is expected and should be left alone.

Most optimization problems match 2-4 patterns simultaneously. **Rank by magnitude** — fix the biggest one first.

---

## Pattern A — Pass Consumes >5% of Total Compile Time

**Signals:**
- `-ftime-report` shows a single pass at >5% of `TOTAL` wall time
- Pass appears in top 5 entries when sorted by time

**Why:** the pass is doing too much work. Either its algorithm is inefficient, or it runs when it doesn't need to.

**First-line fix:** tighten the gate function.
```c
bool gate() {
  // Only run when the pass can actually do something
  return optimize > 0 && !seen_errors ();
}
```
Use GCCWiki: `wiki/techniques/pass-gating.md`

**Deeper fixes:**
- Add early-exit heuristics (e.g., skip BBs without relevant statement kinds)
- Reduce the scope of analysis (e.g., only analyze hot BBs when profiling data available)
- Cache intermediate results that are recomputed

**Exceptions:**
- `expand` pass is always large — this is normal for -O0
- IPA passes at LTO time are inherently expensive
- First run of a pass may be slower than subsequent runs if caches are cold

---

## Pattern B — SSA Update Dominates

**Signals:**
- `tree SSA incremental` takes >10% of total time
- OR `update_ssa` / `update_stmt` appears in top 10 of `perf report`

**Why:** your pass is triggering full SSA form rebuilds. Either you're using `TODO_update_ssa` when `update_stmt()` would suffice, or you're modifying many statements without batching the update.

**First-line fix:** use `update_stmt()` for individual statement changes instead of `TODO_update_ssa`.
```c
// Instead of:
todo_flags_finish = TODO_update_ssa;

// Use:
gsi_replace (&gsi, new_stmt, true);
update_stmt (new_stmt);
// todo_flags_finish = 0;
```
Use GCCWiki: `wiki/techniques/ssa-update.md`

**Deeper fixes:**
- If you must do wholesale changes, use `TODO_update_ssa_only_virtuals` for memory-only updates
- Batch all modifications within a single BB before triggering SSA update

**Exceptions:**
- Passes that fundamentally change the CFG (loop unrolling, inlining) genuinely need full SSA rebuild
- The first run of `update_ssa` after CFG changes is always expensive

---

## Pattern C — GC Memory Spike

**Signals:**
- `-ftime-report` shows `ggc` memory for a single pass >50% of total GGC allocation
- OR `ggc_internal_alloc` appears in top 10 of `perf report`

**Why:** your pass is allocating many temporary tree/GIMPLE nodes that trigger frequent GC. This is often from creating intermediate expressions that are immediately consumed.

**First-line fix:** reuse existing tree nodes where possible.
```c
// Instead of:
tree tmp = fold_build2 (PLUS_EXPR, type, a, b);
result = fold_build2 (MULT_EXPR, type, tmp, c);

// Check if gimple_simplify can fold the whole expression at once
```
Use GCCWiki: `wiki/techniques/fold-const.md`

**Deeper fixes:**
- Pre-allocate temporary arrays instead of building chains of tree nodes
- Use `gimple_build` with a `gimple_seq` to accumulate and fold in one pass
- Check whether match.pd already handles your pattern (no allocation needed)

**Exceptions:**
- LTO streaming is inherently GC-heavy
- Some passes (PRE, SCCVN) naturally allocate many temporary expressions

---

## Pattern D — Infrastructure Functions Dominate

**Signals:**
- `perf report` shows top functions are NOT in your pass but in GCC infrastructure:
  - `dom_walker::walk` >20%
  - `bitmap_*` functions >15%
  - `htab_find*` >10%

**Why:** your pass is using expensive infrastructure unnecessarily, or using it in an inefficient way.

**First-line fix:** evaluate whether you need the infrastructure at all.
```c
// Do you really need a dominator walk?
// A simple FOR_EACH_BB_FN + GSI walk might suffice.

// If you need a hash table, check your hash function:
// A bad hash causes excessive collisions → expensive lookups.
```

**Deeper fixes:**
- Switch from `dom_walker` to `FOR_EACH_BB_FN` if you don't need dominator ordering
- Use `bitmap_set_bit` only when the bit isn't already set
- Pre-size hash tables when you know the approximate element count

**Exceptions:**
- Some passes (DOM, VRP) inherently need dominator information
- Dataflow passes need bitmaps — this is unavoidable

---

## Pattern E — Your Pass Is Not in the Hot List

**Signals:**
- Your pass doesn't appear in the top 50 functions of `perf report`
- OR your pass is <1% of `-ftime-report` total

**Why:** your pass is not a performance concern. **Don't optimize it.**

**Action:** record the measurement in `benchmark.csv` and move on. Premature optimization of a fast pass wastes time and risks introducing bugs.

**Exceptions:**
- None. If it's not in the hot list, leave it alone.

---

## Pattern F — Compile Time Regression (Before/After)

**Signals:**
- After adding your pass, total compile time increased by >2%
- But your pass itself is not the direct cause (not in hot list)

**Why:** your pass is changing the IR in ways that make *subsequent* passes slower. Common causes:
- Creating complex expressions that later passes spend time simplifying
- Expanding small functions that then get inlined excessively
- Adding new PHI nodes that increase SSA complexity

**First-line fix:** compare the IR just before RTL expand (`-fdump-tree-optimized`) with and without your pass.
```bash
diff -u <(xgcc -O2 -fdisable-tree-yourpass -fdump-tree-optimized test.c) \
        <(xgcc -O2 -fdump-tree-optimized test.c)
```
Use GCCWiki: `wiki/techniques/dump-output.md`

**Deeper fixes:**
- Simplify your pass's output (don't leave redundant expressions for later passes to clean up)
- Check whether your pass interacts badly with a specific subsequent pass — use `-fdisable-*` to find which one

---

## Pattern G — Wrong-Code or ICE After a Specific Pass

**Signals:**
- Program produces wrong output at `-O2` but correct at `-O0`
- OR compiler crashes at `-O2` with ICE
- Disabling a specific pass with `-fdisable-*` fixes it

**Why:** the pass has a correctness bug — it's applying an optimization that is not always safe.

**First-line fix:** this is a correctness issue, not a performance issue. Switch to the bug-fix workflow.
Use GCCWiki: `wiki/patterns/wrong-code-narrowing.md`, `wiki/patterns/ice-diagnosis.md`

**Exceptions:**
- None. Correctness always takes priority over performance.
