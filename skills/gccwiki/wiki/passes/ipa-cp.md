---
id: pass-ipa-cp
title: IPA Constant Propagation (IPA-CP)
type: pass
ir_level: ipa
pass_category: ipa-opt
source_file: gcc/ipa-cp.cc
tags:
  - ipa-opt
  - ipa
  - value-range
confidence: verified
sources:
  - gccint-pass-manager
  - gccint-pass-manager
related:
  - pass-ipa-inline
  - pass-ccp
---

## Overview

IPA-CP propagates constant and known values across function call boundaries. It
performs inter-procedural analysis to determine which function parameters are always
called with the same (or a small set of) values, then creates specialized clones.

## Key Behaviors

- Jump function analysis: tracks how callers pass values to callees
- Lattice-based propagation of known values across the call graph
- Creates specialized clones for frequently-observed constant arguments
- Handles aggregate parameters (IPA-SRA handles scalars)
- Integrates with inlining decisions

## Registration

```c
NEXT_PASS (pass_ipa_cp, false);
```

## Dump Flag

```bash
-fdump-ipa-cp
-fdump-ipa-cp-details
```

## Source Structure

- `gcc/ipa-cp.cc` — main IPA-CP implementation
- `gcc/ipa-prop.cc` — jump functions and propagation engine
- `gcc/ipa-prop.h` — IPA propagation interfaces
