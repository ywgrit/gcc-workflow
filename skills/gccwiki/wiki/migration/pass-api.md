---
id: migration-pass-api
title: Pass API Changes Across GCC Versions
type: migration
tags:
  - pass-gating
  - tree-ssa
  - rtl-opt
aliases:
  - tree_opt_pass
  - opt_pass
  - pass API migration
  - execute signature
  - deprecated pass API
intents:
  - migrate old tree_opt_pass code
  - update pass execute signature
  - understand pass API changes across GCC versions
confidence: inferred
sources:
  - gccint-pass-manager
related:
  - component-passes
  - technique-pass-gating
---

## Overview

The GCC pass registration API has evolved across versions. This page tracks key
changes that affect pass development.

## Pass Structure Evolution

### GCC 4.8 → 5.x
- `struct tree_opt_pass` / `struct rtl_opt_pass` → unified `opt_pass` base
- `execute` function signature changed: `unsigned int execute(void)` (was `unsigned int execute(function *)`)

### GCC 8.x → 9.x
- `gimple_opt_pass` / `rtl_opt_pass` / `simple_ipa_opt_pass` / `ipa_opt_pass_d` hierarchy formalized
- `todo_flags_start` / `todo_flags_finish` in `pass_data`

### GCC 12.x → trunk
- RTL SSA framework added for use-def chains at RTL level
- `match.pd` patterns preferred over hand-written fold-const code
- Value range infrastructure migrated from `value_range` to `vrange`/`irange`/`frange`

## Common Changes Needed

| Old API | New API |
|---------|---------|
| `TODO_verify_ssa` | `TODO_update_ssa` (use `update_stmt` instead) |
| `gimple_stmt_iterator` (bsi) | still GSI, but prefer `gsi` prefix |
| `is_gimple_min_invariant` | `is_gimple_min_invariant` (unchanged) |
| `fold_build1/2/3` | prefer `gimple_simplify` for GIMPLE passes |
