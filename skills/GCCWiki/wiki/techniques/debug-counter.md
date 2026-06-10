---
id: technique-debug-counter
title: Debug Counters for Pass Bisection
type: technique
ir_level: gimple
tags:
  - debug-counter
  - debug
confidence: verified
sources:
  - gccint-debug-counters
  - source-dbgcnt
related:
  - pattern-pass-bisection
  - technique-dump-output
---

## Overview

Debug counters (`-fdbg-cnt=`) let you limit how many times a specific transformation fires. This is essential for bisecting pass-related failures: when a pass miscompiles one of many statements, debug counters narrow the search.

## Registration

In your pass source file, register a counter:

```c
#include "dbgcnt.h"

// In pass_data or a static variable:
DEBUG_COUNTER (my_pass_counter);
```

## Using the Counter

Guard each transformation with the counter:

```c
if (!dbg_cnt (my_pass_counter))
    continue;  // Skip this transformation

// Perform the transformation
```

## Usage from Command Line

```bash
# Limit to 100 transformations
gcc -O2 -fdbg-cnt=my_pass_counter:100 test.c

# Start counting at 50 (skip first 49)
gcc -O2 -fdbg-cnt=my_pass_counter:50:100 test.c
```

## Bisection Workflow

1. Run the pass without limits → confirm the failure
2. Set `-fdbg-cnt=my_pass_counter:0` → should pass (no transformations)
3. Set `-fdbg-cnt=my_pass_counter:N` with increasing N until failure reproduces
4. The failing count `N` identifies which transformation triggers the bug
5. Use dump files to inspect the N-th transformation

## Pre-registered Counters

GCC has built-in counters for common operations. Check `gcc/dbgcnt.def` for the full list:

```bash
grep "DEBUG_COUNTER" gcc/dbgcnt.def
```
