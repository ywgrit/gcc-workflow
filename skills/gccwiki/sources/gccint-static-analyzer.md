---
id: gccint-static-analyzer
title: "Static Analyzer Internals (gccint Ch.28)"
type: source
source_category: gccint-manual
ir_levels: [gimple]
tags: [analysis]
confidence: verified
gccint_sections: "28.1-28.2"
source_file: sources/gccint.md
retrieved_at: 2026-06-11
---

# Static Analyzer — Extracted from gccint Chapter 28

## Overview

Coverage-guided symbolic execution on GIMPLE SSA. Read-only: emits warnings,
doesn't change code. Works with LTO for whole-program analysis.

## Architecture

### Supergraph
Directed graph of user's code. Nodes ("supernodes") before each gimple statement,
edges ("superedges") for transitions. Fine-grained: one node/edge per statement.

### Exploded Graph
Worklist-based exploration of `<point, state>` pairs in the supergraph.
Each node is a `<program_point, state>`.

### State Tracking
Strategies to prevent exponential blowup:
- **State pruning**: discard irrelevant state (`-fno-analyzer-state-purge`)
- **State merging**: merge similar states at join points

### Call Strings
Inter-procedural analysis via call strings identifying the call stack.
Recursion depth limited by `--param=analyzer-max-recursion-depth` (default 2).

### Region Model
Tracks memory regions and their values. Handles pointers, heap allocation,
stack frames, and string operations.

## Key Parameters

| Param | Purpose |
|-------|---------|
| `analyzer-max-recursion-depth` | Max callstring depth (default 2) |
| `analyzer-supernode-explosion-factor` | Bail out threshold (0 = after 1st BB) |
| `analyzer-bb-explosion-factor` | Per-BB node limit |
| `analyzer-max-constraints` | Constraint solver limit |

## Debugging

```bash
-fdump-ipa-analyzer                # GIMPLE seen by analyzer
-fdump-analyzer-supergraph         # Supergraph (GraphViz .dot)
-fdump-analyzer-exploded-graph     # Exploded graph
-fdump-analyzer-state-purge        # State purge info
-fdump-analyzer-feasibility        # Path feasibility
```

## Key Files

- `gcc/analyzer/` — entire analyzer subsystem
- `gcc/analyzer/supergraph.cc` — supergraph construction
- `gcc/analyzer/engine.cc` — worklist-based exploration
- `gcc/analyzer/region-model.cc` — memory region modeling
- `gcc/analyzer/program-state.cc` — program state tracking
- `gcc/analyzer/checker-path.cc` — diagnostic path generation
