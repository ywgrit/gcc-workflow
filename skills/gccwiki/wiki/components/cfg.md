---
id: component-cfg
title: Control Flow Graph
type: component
tags:
  - cfg
  - gimple
aliases:
  - CFG
  - control flow graph
  - basic block
  - basic blocks
  - CFG edges
intents:
  - iterate basic blocks and CFG edges
  - inspect GCC control flow graph
  - understand CFG structure
confidence: verified
sources:
  - gccint
  - gccint
related:
  - component-ssa
  - technique-dom-walk
---

## Overview

The Control Flow Graph (CFG) represents the flow of control between basic blocks. Every GIMPLE function has a CFG.

## Basic Block Access

```c
basic_block bb;
FOR_EACH_BB_FN (bb, fun)
{
    // Process each basic block
}

// Entry and exit
basic_block entry = ENTRY_BLOCK_PTR_FOR_FN (fun);
basic_block exit = EXIT_BLOCK_PTR_FOR_FN (fun);
```

## Edge Iteration

```c
edge e;
edge_iterator ei;

// Successor edges
FOR_EACH_EDGE (e, ei, bb->succs)
{
    basic_block dest = e->dest;
}

// Predecessor edges
FOR_EACH_EDGE (e, ei, bb->preds)
{
    basic_block src = e->src;
}
```

## CFG Modification

```c
// Create a new edge
make_edge (src_bb, dest_bb, flags);

// Remove an edge
remove_edge (e);

// Set todo flag for cleanup
// In pass_data:
todo_flags_finish = TODO_cleanup_cfg;
```

## Dominators

```c
// Dominator info
dominated_by_p (CDI_DOMINATORS, bb, potential_dominator);

// Immediate dominator
basic_block idom = get_immediate_dominator (CDI_DOMINATORS, bb);
```

## Edge Flags

- `EDGE_FALLTHRU` — normal fall-through
- `EDGE_TRUE_VALUE` / `EDGE_FALSE_VALUE` — conditional branches
- `EDGE_ABNORMAL` — setjmp, computed goto, exception
