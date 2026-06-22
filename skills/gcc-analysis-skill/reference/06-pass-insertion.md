# Pass Insertion Position — Anchor-Pass GIMPLE Matching

## Problem

You have a source-code-level optimization that you want to implement as a GCC pass instead of modifying the source code. The question: **where in the 200+ pass pipeline should this new pass be inserted?**

The wrong position means:
- Too early: the IR hasn't been simplified enough, the pattern you want to match doesn't exist yet
- Too late: other passes have already consumed the opportunity, or the IR has diverged too far
- Wrong phase: the pass runs at GIMPLE level but the transformation needs RTL-level information

## Core Principle: Anchor-Pass GIMPLE Matching

```
Source-code-modified version (S):
  source.c → gimplify → pass_1 → pass_2 → ... → pass_N → ... → optimized

Compiler-pass version (C):
  source.c → gimplify → pass_1 → pass_2 → pass_NEW → pass_N → ... → optimized

Requirement:
  S.dump[after pass_N] ≈ C.dump[after pass_NEW]
                                     ↑
                              "anchor pass" — the GIMPLE here must match
```

The **anchor pass** is the first existing pass after which the GIMPLE IR should be identical (structurally and semantically) between the source-modified and compiler-pass versions.

## Methodology

### Step 1: Establish the Baseline

Compile the **unmodified** source code and dump all GIMPLE passes:

```bash
gcc -O2 -fdump-tree-all -c original.c
ls -1 original.c.*t.* | sort -t. -k2 -n > baseline-pass-list.txt
```

### Step 2: Compile the Source-Modified Version

Apply your optimization at the source level, compile, and dump:

```bash
gcc -O2 -fdump-tree-all -c modified.c
ls -1 modified.c.*t.* | sort -t. -k2 -n > modified-pass-list.txt
```

### Step 3: Find the First Divergent Pass

Compare dumps pass-by-pass to find where the source modification first changes the GIMPLE IR:

```bash
bash helpers/find_first_divergence.sh original-dumps/ modified-dumps/
```

Let's call the first divergent pass **pass_D**. This is the point where the source modification takes effect in the compiler's view.

### Step 4: Determine the Insertion Point

The new pass should be inserted **before pass_D**, because:

- Before pass_D, the IR from both versions is identical — the new pass has all the context it needs
- pass_D is where the transformation becomes visible — the new pass should produce this transformation before pass_D runs
- After pass_D, other passes may have already consumed or altered the opportunity

```c
// In passes.def:
NEXT_PASS (pass_predecessor_of_D);
NEXT_PASS (pass_new);          // ← Insert here
NEXT_PASS (pass_D);
```

### Step 5: Verify with Anchor-Pass Matching

After implementing the new pass:

```bash
# Compile source-modified version, dump after pass_D
gcc -O2 -fdump-tree-pass_D-original -c modified.c

# Compile with new pass, dump after pass_new
gcc -O2 -fdump-tree-pass_new -c original.c

# Compare: they should be structurally equivalent
diff -u <(gcc -O2 -fdump-tree-pass_D -c modified.c 2>&1) \
        <(gcc -O2 -fdump-tree-pass_new -c original.c 2>&1)
```

### Step 6: Verify Final Output Consistency

The final optimized IR (at `-fdump-tree-optimized`) should also match:

```bash
diff -u <(gcc -O2 -fdump-tree-optimized -c modified.c 2>&1) \
        <(gcc -O2 -fdump-tree-optimized -c original.c 2>&1)
```

If these don't match, the pass is at the wrong position, or the transformation is interacting incorrectly with subsequent passes.

## Decision Matrix

| Observation | Conclusion | Action |
|------------|-----------|--------|
| Dumps identical at all passes | No divergence exists | Pass may not be needed, or transformation is already handled |
| First divergence at pass_ccp | The pass should go before CCP | Insert before pass_ccp |
| First divergence at pass_forwprop | The pass should go before forwprop | Insert before pass_forwprop |
| Divergence appears gradually over multiple passes | The transformation is compound | Consider splitting into multiple passes |
| Dumps diverge immediately at gimplify | The source change changes gimplification | Insert right after pass_build_cfg |
| Dumps diverge only at RTL passes | The optimization is RTL-level | Pass should be RTL, not GIMPLE |

## Special Cases

### Case 1: Pass Before Any Optimization

If the transformation should be visible immediately after gimplification (before any optimization pass):

```c
NEXT_PASS (pass_build_cfg);    // After CFG is built, before optimizations
NEXT_PASS (pass_new);
```

### Case 2: Pass After Full Optimization but Before RTL

If the transformation should happen on fully optimized GIMPLE:

```c
NEXT_PASS (pass_cleanup_eh);   // Near the end of GIMPLE pipeline
NEXT_PASS (pass_new);
```

### Case 3: Multiple Anchor Points

If the pass transforms IR in a way that should be verified at multiple checkpoints, identify all anchor passes and verify each:

```
Anchor 1: after pass_ccp (must match dump after pass_ccp in modified version)
Anchor 2: after pass_forwprop (must match dump after pass_forwprop in modified version)
Anchor 3: final optimized (must match)
```

## Integration with main.md

When the prompt does NOT specify an insertion position, the Agent should:

1. Compile the source-modified version with `-fdump-tree-all`
2. Use `find_first_divergence.sh` to find pass_D
3. Read `gccint-pass-manager` (GCCWiki sources) to understand the pass pipeline around pass_D
4. Read wiki pages for passes adjacent to the candidate insertion point
5. Propose the insertion point in `docs/draft.md` with justification
6. Verify using the anchor-pass matching methodology

See GCCWiki: `wiki/conventions/gimple-equivalence.md` for the definition of GIMPLE structural and semantic equivalence.
