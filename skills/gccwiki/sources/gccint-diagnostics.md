---
id: gccint-diagnostics
title: "Diagnostics & UX Guidelines (gccint Ch.29)"
type: source
source_category: gccint-manual
ir_levels: [gimple]
tags: [dump-output]
confidence: verified
gccint_sections: "29.1-29.2"
source_file: sources/gccint.md
retrieved_at: 2026-06-11
---

# Diagnostics & UX Guidelines — Extracted from gccint Chapter 29

## Core Principles

"Compilers should be assistants, not adversaries."

## 29.1 Diagnostic Guidelines

### 1. Talk in terms of the user's code
Diagnostics in terms of source language, not GCC internals.

### 2. Diagnostics are actionable
A good diagnostic helps answer: "How do I fix this?"

### 3. Signal-to-noise ratio
Few false positives, few false negatives.

### 4. Consider two usage modes
- Semi-interactive: edit-compile-debug cycle
- Batch rebuilds: recompiling existing packages

### 5. Precision of Wording
Provide specific details. Use notes (`inform`) to avoid message explosion.

### 6. Test on real-world code
Test new warnings on real projects.

### 7. Make mismatches clear
Use `auto_diagnostic_group` + `inform` for multi-location diagnostics:
```c
auto_diagnostic_group d;
if (warning_at (loc, OPT_Wduplicated_cond, "duplicated %<if%> condition"))
  inform (EXPR_LOCATION (t), "previously used here");
```

### 8. Location Information
Use precise locations: `input_location`, `EXPR_LOCATION`, `DECL_SOURCE_LOCATION`.
`gcc_rich_location::add_location_if_nearby` for nearby locations.

### 9. Coding Conventions
- Use `%<>` for quoting C/C++ identifiers
- Use `%qs` for arbitrary strings
- Use `auto_diagnostic_group` for multi-part diagnostics
- `warning_at` / `error_at` take explicit locations

### 10. Fix-it hints
```c
richloc.add_fixit_replace ("signed")  // Suggest replacement
richloc.add_fixit_insert_before (...) // Suggest insertion
richloc.add_fixit_remove (...)        // Suggest removal
```

## 29.2 Option Guidelines

### Option Names
- Descriptive, lowercase, hyphen-separated
- `-W*` for warnings, `-f*` for flags
- Use `.opt` files for option definitions

### Developer Options
- `-fdump-*` for dump output
- `--param=name=value` for tunable parameters
- `-fdbg-cnt=name:N-M` for debug counters

### Documentation Requirements
Every option must be documented in `gcc/doc/invoke.texi`.

## Key Diagnostic APIs

```c
warning_at (location, option, format, ...)
error_at (location, format, ...)
inform (location, format, ...)
pedwarn (location, option, format, ...)
sorry (format, ...)           // Unimplemented feature
sorry_at (location, format, ...)
```

## Source Files

- `gcc/diagnostic.h` — diagnostic API
- `gcc/diagnostic.cc` — diagnostic engine
- `gcc/pretty-print.h` — formatted output
- `gcc/input.h` — location handling
