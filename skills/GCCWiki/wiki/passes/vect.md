---
id: pass-vect
title: Tree Vectorization (vect)
type: pass
ir_level: gimple
pass_category: tree-ssa
source_file: gcc/tree-vect-loop.cc gcc/tree-vect-slp.cc
tags:
  - tree-ssa
  - vectorization
  - loop-optimization
confidence: verified
sources:
  - gccint-pass-manager
  - source-tree-vect
related:
  - pass-if-conversion
  - pass-iv-optimize
---

## Overview

The vectorization pass transforms scalar loops into SIMD vector operations. It has two
main components: loop-based vectorization (tree-vect-loop.cc) and basic-block SLP
vectorization (tree-vect-slp.cc).

## Key Behaviors

- Analyzes loops for vectorizable memory access patterns
- Performs dependence analysis to verify legality
- Supports multiple vector sizes via target hooks
- Handles reductions, inductions, and conditional stores
- SLP vectorization groups isomorphic scalar ops into vector ops
- Cost-model driven — uses target-specific costs

## Registration

```c
NEXT_PASS (pass_vect, false);
NEXT_PASS (pass_slp_vectorize, false);
```

## Dump Flag

```bash
-fdump-tree-vect
-fdump-tree-vect-details
-fdump-tree-slp
-fdump-tree-slp-details
```

## Source Structure

- `gcc/tree-vect-loop.cc` — loop vectorization
- `gcc/tree-vect-slp.cc` — SLP (Superword Level Parallelism) vectorization
- `gcc/tree-vect-stmts.cc` — statement vectorization
- `gcc/tree-vect-data-refs.cc` — data reference analysis
- `gcc/tree-vect-patterns.cc` — pattern recognition (dot product, etc.)
- `gcc/tree-vectorizer.cc` — main vectorizer driver
