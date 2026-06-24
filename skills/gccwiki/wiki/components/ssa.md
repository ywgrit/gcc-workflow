---
id: component-ssa
title: Static Single Assignment (SSA) Form
type: component
tags:
  - ssa
  - gimple
confidence: verified
sources:
  - gccint-analysis-ssa
  - gccint-analysis-ssa
related:
  - component-gimple
  - technique-ssa-update
---

## Overview

GCC's GIMPLE IR uses SSA form: each variable is defined exactly once. PHI nodes merge values at control flow join points.

## SSA Name Properties

- Each SSA name has exactly one definition
- SSA names are versioned: `x_1`, `x_2`, `x_3`
- PHI nodes provide the version at CFG join points
- Use-def chains link uses to their single definition

## Key APIs

```c
// SSA name creation
tree ssa_name = make_ssa_name (type);

// Definition query
gimple *def_stmt = SSA_NAME_DEF_STMT (ssa_name);

// Use iteration
use_operand_p use;
imm_use_iterator iter;
FOR_EACH_IMM_USE_FAST (use, &iter, ssa_name)
{
    gimple *use_stmt = USE_STMT (use);
}

// Single-use check
has_single_use (ssa_name);
single_imm_use (ssa_name, &use_p, &use_stmt);
```

## PHI Nodes

```c
// PHI node access
gphi *phi = ...;
tree result = gimple_phi_result (phi);

// Iterate over PHI arguments
for (unsigned i = 0; i < gimple_phi_num_args (phi); i++)
{
    tree arg = gimple_phi_arg_def (phi, i);
    edge e = gimple_phi_arg_edge (phi, i);
}
```

## SSA Verification

```bash
# Verify SSA after your pass
./xgcc -B. -O2 --param=verify-ssa=1 -c test.c
```

Or in `pass_data`:

```c
todo_flags_start = TODO_verify_ssa  // Verify before the pass
todo_flags_finish = TODO_verify_ssa  // Verify after the pass
```
