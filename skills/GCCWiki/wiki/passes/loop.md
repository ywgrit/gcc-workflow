---
id: pass-loop
title: Loop Optimization Passes (loop)
type: pass
ir_level: gimple
pass_category: tree-ssa
source_file: gcc/tree-ssa-loop.cc
tags:
  - tree-ssa
  - loop-optimization
  - scev
confidence: verified
sources:
  - gccint-pass-manager
  - source-loop
related:
  - pass-vect
  - pass-iv-optimize
  - technique-scev
---

## Overview

The loop optimization pipeline includes multiple sub-passes for loop analysis and
transformation: invariant motion, canonicalization, unswitching, distribution,
prefetch, and IV optimization.

## Sub-passes

| Pass | Description |
|------|-------------|
| `pass_lim` | Loop Invariant Motion — hoists loop-invariant computations |
| `pass_loop_ivcanon` | Loop canonicalization and complete unrolling |
| `pass_unswitch` | Loop unswitching (hoists invariant conditions) |
| `pass_loop_distribution` | Loop distribution (fission) |
| `pass_loop_prefetch` | Software prefetch insertion |
| `pass_iv_optimize` | Induction variable optimization |

## Dump Flags

```bash
-fdump-tree-lim
-fdump-tree-ivcanon
-fdump-tree-unswitch
-fdump-tree-ldist
-fdump-tree-prefetch
-fdump-tree-ivopts
```

## Source Structure

- `gcc/tree-ssa-loop.cc` — loop pass manager and utilities
- `gcc/tree-ssa-loop-im.cc` — loop invariant motion
- `gcc/tree-ssa-loop-ivcanon.cc` — IV canonicalization
- `gcc/tree-ssa-loop-unswitch.cc` — loop unswitching
- `gcc/tree-loop-distribution.cc` — loop distribution
- `gcc/tree-ssa-loop-prefetch.cc` — prefetch
- `gcc/tree-ssa-loop-ivopts.cc` — IV optimization
