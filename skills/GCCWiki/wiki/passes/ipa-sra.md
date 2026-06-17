---
id: pass-ipa-sra
title: IPA Scalar Replacement of Aggregates (IPA-SRA)
type: pass
ir_level: ipa
pass_category: ipa-opt
source_file: gcc/ipa-sra.cc
tags:
  - ipa-opt
  - ipa
confidence: verified
sources:
  - gccint-pass-manager
  - source-ipa-sra
related:
  - pass-ipa-cp
  - pass-sra
---

## Overview

IPA-SRA extends Scalar Replacement of Aggregates across function boundaries. It
identifies function parameters that are aggregates but are only partially used by
the callee, and splits them into individual scalar parameters.

## Key Behaviors

- Analyzes which fields/indices of aggregate parameters are accessed
- Creates new function clones with scalar-split parameters
- Updates callers to pass individual scalars
- Reduces memory traffic and enables further scalar optimizations

## Registration

```c
NEXT_PASS (pass_ipa_sra, false);
```

## Dump Flag

```bash
-fdump-ipa-sra
-fdump-ipa-sra-details
```

## Source Structure

- `gcc/ipa-sra.cc` — main IPA-SRA implementation
- `gcc/tree-sra.cc` — shared SRA infrastructure
