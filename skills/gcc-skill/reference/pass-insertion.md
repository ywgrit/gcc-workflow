# Pass Insertion Position — Anchor-Pass GIMPLE Matching

## Problem

Where in the 200+ pass pipeline should a new pass be inserted?

Wrong position → wrong results:
- Too early: IR not simplified enough, target pattern doesn't exist yet
- Too late: other passes consumed the opportunity, IR diverged
- Wrong phase: GIMPLE pass for RTL-level transformation

## Core Principle

```
Source-modified version (S):
  source.c → gimplify → ... → pass_D-1 → pass_D → ... → optimized
                                  ↑
                          transformation visible here

Compiler-pass version (C):
  source.c → gimplify → ... → pass_D-1 → pass_NEW → pass_D → ... → optimized
                                                       ↑
                                               dump here must match S @ pass_D
```

The **anchor pass** is the first pass where S diverges from baseline. Insert BEFORE it. Verify by comparing `C.dump[after pass_NEW]` against `S.dump[after pass_D]`.

## Methodology

### Case A: You have a source-modified reference (preferred)

This is when you've already implemented the optimization at source level and want to move it into the compiler.

**Step 1: Establish baseline**
```bash
mkdir dumps-baseline dumps-modified
cd dumps-baseline && gcc -O2 -fdump-tree-all -c ../original.c
cd ../dumps-modified && gcc -O2 -fdump-tree-all -c ../modified.c
```

**Step 2: Find first divergence**
```bash
bash helpers/find_first_divergence.sh dumps-baseline/ dumps-modified/
```

Let pass_D = first pass where dumps differ. Insert before pass_D.

**Step 3: Verify structural equivalence**
```bash
# After implementing pass_NEW:
gcc -O2 -fdump-tree-pass_D -c modified.c    # S @ pass_D
gcc -O2 -fdump-tree-pass_NEW -c original.c  # C @ pass_NEW
python3 helpers/compare_gimple_dumps.py \
  modified.c.*t.pass_D original.c.*t.pass_NEW
```

**Step 4: Verify final consistency**
```bash
gcc -O2 -fdump-tree-optimized -c modified.c
gcc -O2 -fdump-tree-optimized -c original.c
python3 helpers/compare_gimple_dumps.py \
  modified.c.*t.optimized original.c.*t.optimized
```

If final optimized matches → position confirmed.
If not → check pass interaction (run `reference/pass-interaction.md` diagnostics).

### Case B: No source-modified reference (from-scratch design)

When designing a pass from scratch with no reference implementation:

**Step 1: Study the pass pipeline around candidate positions.**
Read GCCWiki: `sources/gccint-pass-manager.md` and wiki pages for passes near your candidate position.

**Step 2: Evaluate each candidate position against these criteria:**

| Criterion | Question |
|-----------|----------|
| **IR form** | Does the IR at this point have the form your pass needs to match? |
| **Information availability** | Is all needed info (SSA, alias, range) computed by earlier passes? |
| **Downstream impact** | Will later passes benefit from your transformation? |
| **Conflict risk** | Does your pass undo or interfere with a nearby pass? |

**Step 3: Pick the position, implement, then verify with testsuite — not dump comparison.**

### Case C: Compound transformation (pass spans multiple points)

If the source modification changes IR gradually across multiple passes:
- Consider splitting into multiple smaller passes, one per transformation point
- Or insert at the **earliest** divergence point and let later passes clean up

## Decision Matrix

| Observation | Conclusion | Action |
|------------|-----------|--------|
| No divergence at any pass | Transformation already handled by existing passes | No new pass needed |
| First divergence at pass_X | Insert before pass_X | `NEXT_PASS(pass_X-1); NEXT_PASS(pass_new); NEXT_PASS(pass_X)` |
| Divergence only at RTL passes | May need RTL pass, not GIMPLE | Reconsider IR level |
| Divergence at gimplify | Transformation changes gimplification itself | Insert after `pass_build_cfg` |
| Gradual divergence over N passes | Compound transformation | Split into N passes or insert at earliest point |
| Final optimized matches but intermediate don't | Path-dependent transformation | Insert earlier, verify all anchor points |

## Documenting in draft.md

Your `docs/draft.md` Pass Ordering section must include:

```markdown
### Pass Ordering

**Methodology**: Anchor-pass GIMPLE matching (gcc-skill: reference/pass-insertion.md)

**Insertion point**: Before pass_XXX (because ...)

**Evidence**:
- First divergence at pass_XXX (see dumps/)
- Structural equivalence verified at anchor pass (compare_gimple_dumps.py: PASS)
- Final optimized matches (compare_gimple_dumps.py: PASS)

**Alternatives considered**:
- Before pass_YYY: rejected because ...
- After pass_ZZZ: rejected because ...
```

## Common Pitfalls

| Pitfall | Symptom | Fix |
|---------|---------|-----|
| Inserted too early | Pass can't find patterns (IR not simplified yet) | Move later, after relevant simplification passes |
| Inserted too late | Patterns already consumed by other passes | Move earlier |
| Pass breaks later pass | Tests fail in pass after yours | Check pass interaction (`reference/pass-interaction.md`) |
| Multiple passes do the same thing | Redundant work, compile time increase | Check match.pd and existing passes first |
| Anchor matches but semantics differ | compare_gimple_dumps.py passes but tests fail | Structural ≠ semantic — verify with testsuite |

## References

- GCCWiki: `wiki/conventions/gimple-equivalence.md` — structural vs semantic equivalence
- GCCWiki: `sources/gccint-pass-manager.md` — full pass list and pipeline order
- GCCWiki: `wiki/components/passes.md` — pass registration and lifecycle
- `reference/pass-interaction.md` — diagnosing pass conflicts
- `helpers/find_first_divergence.sh` — automated divergence detection
- `helpers/compare_gimple_dumps.py` — structural equivalence checker
