---
id: pass-dom
title: Dominator Optimizations (DOM)
type: pass
ir_level: gimple
pass_category: tree-ssa
source_file: gcc/tree-ssa-dom.cc
tags:
  - tree-ssa
  - dom-walk
confidence: verified
sources:
  - source-tree-ssa-dom
related:
  - technique-dom-walk
  - pass-ccp
---

## Overview

DOM walks the dominator tree, maintaining a table of available expressions. At each block, it uses the available expressions to simplify statements and performs jump threading.

## Key Behaviors

- Copy propagation using dominator-based availability
- Constant propagation along dominator paths
- Jump threading (redirecting edges to bypass intermediate blocks)
- Simplification using known truth values from dominating conditions

## Registration

```c
NEXT_PASS (pass_dominator, true);
```

The `true` parameter means DOM may produce irreducible loops (jump threading can create them).

## Dump Flag

```bash
-fdump-tree-dom
-fdump-tree-dom-details
```

## Source Structure

- `gcc/tree-ssa-dom.cc` — DOM implementation
- Uses `dom_walker` for dominator-order traversal
- Maintains `avail_exprs_stack` for available expressions
- `dom_opt_dom_walker::before_dom_children()` — main optimization logic

## Common Interactions

- DOM benefits from constants propagated by CCP
- Jump threading creates opportunities for later passes
- Runs as `dom2` and `dom3` at different pipeline stages
