---
id: pass-ipa-inline
title: IPA Inlining (ipa-inline)
type: pass
ir_level: ipa
pass_category: ipa-opt
source_file: gcc/ipa-inline.cc
tags:
  - ipa-opt
  - ipa
  - cgraph
confidence: verified
sources:
  - gccint-pass-manager
  - gccint-pass-manager
related:
  - pass-ipa-cp
  - pass-ipa-sra
---

## Overview

IPA Inlining decides which call sites should be inlined based on inter-procedural
analysis of function sizes, call frequencies, and expected benefits. It uses the
call graph and profile data to make inlining decisions.

## Key Behaviors

- Badness metric: estimates benefit/cost ratio for each candidate
- Growth limits: respects `--param inline-unit-growth` and per-function limits
- Early inlining: small functions inlined before SSA optimization
- Late inlining: larger functions inlined after IPA analysis
- Recursive inlining with depth limits
- Profile-guided inlining with hot/cold distinction

## Registration

```c
NEXT_PASS (pass_ipa_inline, false);
```

## Dump Flag

```bash
-fdump-ipa-inline
-fdump-ipa-inline-details
```

## Source Structure

- `gcc/ipa-inline.cc` — main inlining implementation
- `gcc/ipa-fnsummary.cc` — function body summaries for size estimation
- `gcc/ipa-inline.h` — inline heuristics and interfaces
