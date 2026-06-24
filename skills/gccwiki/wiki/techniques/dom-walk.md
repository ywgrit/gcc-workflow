---
id: technique-dom-walk
title: Dominator Tree Walkers
type: technique
ir_level: gimple
tags:
  - dom-walk
  - tree-ssa
confidence: verified
sources:
  - gccint-analysis-ssa
  - gccint-analysis-ssa
related:
  - pass-dom
  - component-cfg
---

## Overview

The dominator tree walker visits basic blocks in dominator order, maintaining a stack of "avail" information that can be queried at each block.

## Basic Pattern

```c
class my_dom_walker : public dom_walker
{
public:
    my_dom_walker (cdi_direction direction)
        : dom_walker (direction) {}

    edge before_dom_children (basic_block bb) final override
    {
        // Push BB-specific info onto the avail stack
        // Process statements in this BB
        return NULL;  // Continue to children
    }

    void after_dom_children (basic_block bb) final override
    {
        // Pop BB-specific info from the avail stack
    }
};
```

## Usage

```c
// Walk in dominator order (forward)
my_dom_walker (CDI_DOMINATORS).walk (fun->cfg->x_entry_block_ptr);

// Walk in post-dominator order (backward)
my_dom_walker (CDI_POST_DOMINATORS).walk (fun->cfg->x_exit_block_ptr);
```

## When to Use dom_walker

Use `dom_walker` when your pass needs to:
- Maintain state that accumulates along dominator paths (e.g., available expressions)
- Query information from dominating blocks
- Invalidate information when leaving a dominator subtree

## Example: Available Expression Tracking

```c
class avail_expr_walker : public dom_walker
{
    vec<expr_info> avail_stack;

    edge before_dom_children (basic_block bb) final override
    {
        // Record stack depth for this block
        unsigned depth = avail_stack.length ();

        for (gsi = gsi_start_bb (bb); !gsi_end_p (gsi); gsi_next (&gsi))
        {
            // Check if expression is available
            if (expr_is_available (stmt, avail_stack))
                simplify (stmt);

            // Add new expressions to the stack
            avail_stack.safe_push (extract_expr (stmt));
        }

        // Return to caller — it will visit children, then call after_dom_children
        return NULL;
    }

    void after_dom_children (basic_block bb) final override
    {
        // Pop expressions added in this block
        avail_stack.truncate (depth);
    }
};
```

## Passes Using dom_walker

- `pass_dominator` (`gcc/tree-ssa-dom.cc`) — jump threading, const/copy propagation, simplification
- `pass_phiopt` — PHI node optimization using dominator info
- `pass_vrp` — value range propagation along dominator paths
