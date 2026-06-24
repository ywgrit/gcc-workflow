---
id: component-cgraph
title: Call Graph
type: component
tags:
  - cgraph
  - ipa
confidence: verified
sources:
  - gccint-pass-manager
  - gccint-pass-manager
related:
  - component-ipa
  - pass-ipa-inline
  - pass-ipa-cp
---

## Overview

The call graph (cgraph) represents the relationships between functions in a compilation
unit. It tracks call sites, indirect calls, aliases, thunks, and clones created during
IPA optimization.

## Key Data Structures

```c
struct cgraph_node      // A function in the call graph
struct cgraph_edge      // A call site (caller → callee)
struct varpool_node     // A variable in the varpool
```

## Key APIs

```c
// Iteration
FOR_EACH_FUNCTION (node)            // All functions
FOR_EACH_DEFINED_FUNCTION (node)    // Defined functions only

// Call graph navigation
cgraph_node::get (decl)             // Get/create node for decl
node->callees                       // Direct callees
node->callers                       // Callers
edge->caller / edge->callee         // Edge endpoints

// Clones
node->create_clone (decl, count, freq, ...)
node->create_virtual_clone (redirect_callers, tree_map, ...)
```

## Source Files

- `gcc/cgraph.h` — public API
- `gcc/cgraph.cc` — core call graph
- `gcc/cgraphunit.cc` — compilation unit management
- `gcc/cgraphclones.cc` — clone creation and management
- `gcc/cgraphbuild.cc` — call graph construction
