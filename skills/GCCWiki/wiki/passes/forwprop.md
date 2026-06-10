---
id: pass-forwprop
title: Forward Propagation
type: pass
ir_level: gimple
pass_category: tree-ssa
source_file: gcc/tree-ssa-forwprop.cc
tags:
  - tree-ssa
  - gimple-fold
confidence: verified
sources:
  - source-tree-ssa-forwprop
related:
  - pass-ccp
  - technique-gsi-iteration
---

## Overview

Forward propagation substitutes the RHS of a single-use definition into its use site. This enables further simplifications when the definition context is known.

## Key Behaviors

- Substitutes single-use SSA names into their use sites
- Simplifies resulting expressions (e.g., `(a + 0)` → `a`)
- Combines chains of bitwise operations
- Propagates into PHI node arguments

## Registration

```c
NEXT_PASS (pass_forwprop, false);
```

Runs as `forwprop1` through `forwprop4` at multiple pipeline points.

## Dump Flag

```bash
-fdump-tree-forwprop
```

## Source Structure

- `gcc/tree-ssa-forwprop.cc` — main implementation
- `simplify_gimple_switch()` — switch simplification
- `simplify_mult()` — multiply simplification patterns
- `simplify_bitwise_binary()` — bitwise operation folding

## Common Interactions

- Consumes constants propagated by CCP
- Simplifies patterns that `match.pd` may not catch (context-dependent)
- Runs multiple times to cascade simplifications
