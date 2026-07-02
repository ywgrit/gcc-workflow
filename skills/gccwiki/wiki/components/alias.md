---
id: component-alias
title: Alias Analysis Framework
type: component
tags:
  - alias
  - gimple
  - rtl
aliases:
  - may alias
  - memory refs
  - refs_may_alias_p
  - alias oracle
  - points-to
  - TBAA
intents:
  - check whether two memory references may alias
  - use GCC alias analysis APIs
  - understand tree alias oracle and points-to analysis
confidence: verified
sources:
  - gccint-analysis-ssa
  - gccint-analysis-ssa
related:
  - component-gimple
  - component-ssa
  - technique-value-range
---

## Overview

GCC's alias analysis determines whether two memory references may refer to the same
location. It combines multiple analysis levels: type-based (TBAA), points-to analysis,
and the tree alias oracle.

## Analysis Levels

1. **Memory SSA form** — VDEF/VUSE chains track memory state per statement
2. **Points-to analysis** — constraint-based, in `tree-ssa-structalias.cc`
3. **Type-based alias analysis (TBAA)** — uses TYPE_CANONICAL for type compatibility
4. **Tree alias-oracle** — unified query interface in `tree-ssa-alias.cc`

## Key APIs

```c
alias_sets_conflict_p (set1, set2)          // TBAA conflict check
refs_may_alias_p (ref1, ref2)               // Do two refs alias?
stmt_may_clobber_ref_p (stmt, ref)          // Does stmt clobber ref?
ptr_deref_may_alias_global_p (ptr)          // May ptr alias globals?
ao_ref_init_from_ptr_and_size (&ref, ptr, size)  // Build alias ref
```

## Source Files

- `gcc/tree-ssa-alias.cc` — tree alias oracle
- `gcc/tree-ssa-structalias.cc` — points-to analysis
- `gcc/alias.cc` — RTL alias analysis
