---
id: gccint-lto
title: "Link Time Optimization Reference (gccint Ch.26)"
type: source
source_category: gccint-manual
ir_levels: [ipa, gimple]
tags: [ipa, cgraph]
confidence: verified
gccint_sections: "26.1-26.5"
source_file: sources/gccint.md
retrieved_at: 2026-06-11
---

# LTO — Extracted from gccint Chapter 26

## Overview

LTO dumps GIMPLE bytecode to disk so all compilation units in an executable can be
optimized as a single module. Implemented as a GCC front end for bytecode in ELF sections.

## Modes

### LTO mode
Whole program read into compiler at link time, optimized as single unit.

### WHOPR (partitioned mode)
Three stages:
1. **LGEN** (Local Generation) — per-file, parallel, emit GIMPLE + summaries
2. **WPA** (Whole Program Analysis) — sequential, global call-graph, partitioning decisions
3. **LTRANS** (Local Transformations) — per-partition, parallel, final code gen

## LTO File Sections (in .o ELF)

| Section | Contents |
|---------|----------|
| `.gnu.lto_.opts` | Command-line options |
| `.gnu.lto_.symtab` | Symbol table |
| `.gnu.lto_.decls` | Declarations and types |
| `.gnu.lto_.cgraph` | Call graph |
| `.gnu.lto_.refs` | IPA references |
| `.gnu.lto_.function_body.<name>` | Per-function GIMPLE bodies |
| `.gnu.lto_.vars` | Static variable initializers |
| `.gnu.lto_.<xxx>` | IPA pass summaries (jmpfuncs, pureconst, reference) |

## IPA Pass Stages for LTO

```c
struct ipa_opt_pass_d {
  void (*generate_summary) (void);           // LGEN stage
  void (*write_summary) (void);              // LGEN → WPA
  void (*read_summary) (void);               // WPA stage
  void (*execute) (void);                    // WPA stage
  void (*write_optimization_summary) (void); // WPA → LTRANS
  void (*read_optimization_summary) (void);  // LTRANS stage
  void (*function_transform) (cgraph_node *); // LTRANS stage
  void (*variable_transform) (varpool_node *);
};
```

## Virtual Clones

IPA passes create virtual clones of functions with modified properties (e.g., constant
arguments). Materialized in LTRANS by `materialize_all_clones`.

## Jump Functions

Describe how callers pass values to callee parameters. Used by IPA-CP for
inter-procedural constant/value propagation.

## Key Files

- `gcc/lto-streamer.h` — section format definitions
- `gcc/lto-streamer-out.cc` — writer
- `gcc/lto-streamer-in.cc` — reader
- `gcc/lto/lto.cc` — LTO front end (lto1)
- `gcc/lto-wrapper.cc` — driver wrapper
