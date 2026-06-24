---
id: component-ipa
title: Inter-Procedural Analysis Framework
type: component
tags:
  - ipa
  - cgraph
confidence: verified
sources:
  - gccint-pass-manager
  - gccint-pass-manager
related:
  - component-cgraph
  - pass-ipa-cp
  - pass-ipa-inline
---

## Overview

The IPA framework enables optimizations across function boundaries. It uses the call
graph to propagate information between callers and callees, and supports LTO/WHOPR
compilation models.

## IPA Pass Types

| Type | Base Class | Stages |
|------|-----------|--------|
| Small IPA | `simple_ipa_opt_pass` | Execute only (single stage) |
| Regular IPA | `ipa_opt_pass_d` | generate_summary → write_summary → read_summary → execute |
| Late IPA | `simple_ipa_opt_pass` | Execute after regular IPA (post-partitioning in WHOPR) |

## LTO/WHOPR Stages

1. **LGEN** (Local Generation) — per-file, parallel
2. **WPA** (Whole Program Analysis) — sequential, all summaries
3. **LTRANS** (Local Transformations) — per-partition, parallel

## Key Structures

```c
struct ipa_opt_pass_d {
  void (*generate_summary) (void);
  void (*write_summary) (void);
  void (*read_summary) (void);
  void (*write_optimization_summary) (void);
  void (*read_optimization_summary) (void);
  void (*function_transform) (struct cgraph_node *);
  void (*variable_transform) (varpool_node *);
};
```

## Source Files

- `gcc/ipa*.cc` — IPA pass implementations
- `gcc/cgraph.cc` — call graph
- `gcc/ipa-ref.cc` — IPA references
- `gcc/ipa-prop.cc` — jump functions and propagation
- `gcc/ipa-fnsummary.cc` — function summaries
