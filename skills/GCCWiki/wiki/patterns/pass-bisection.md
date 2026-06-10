---
id: pattern-pass-bisection
title: Identifying the Failing Pass
type: pattern
tags:
  - debug
symptoms:
  - Bug triggered at -O2 but not at -O1
  - Bug depends on specific optimization flags
candidate_fixes:
  - technique-debug-counter
  - technique-dump-output
confidence: verified
sources:
  - gccint-debugging
related:
  - pattern-ice-diagnosis
  - pattern-wrong-code-narrowing
---

## Overview

When a bug appears at a specific optimization level, the fastest path to a fix is identifying exactly which pass triggers it.

## Method 1: Optimization Level Bisection

```bash
# Narrow between -O0 and -O2
./xgcc -B. -O1 -c test.c  # Does it fail?
# If yes: bug is in -O1 pass set
# If no: bug is in -O2-only pass set
```

## Method 2: Flag-Based Bisection

```bash
# -O1 enables specific flags. Test each:
./xgcc -B. -O1 -fdisable-tree-ccp -c test.c
./xgcc -B. -O1 -fdisable-tree-forwprop -c test.c
# ... continue through all -O1 flags
```

## Method 3: Pass Instance Identification

Some passes run multiple times (e.g., CCP runs 3 times). Use dump files to identify instances:

```bash
./xgcc -B. -O2 -fdump-passes -c test.c 2>&1 | grep ccp
# ccp              :  ON
# ccp2             :  ON
# ccp3             :  ON
```

Then disable specific instances:

```bash
./xgcc -B. -O2 -fdisable-tree-ccp3 -c test.c
```

## Method 4: Git Bisection (for regressions)

```bash
git bisect start
git bisect bad <broken-commit>
git bisect good <last-known-good-commit>
git bisect run ./test-for-bug.sh
```

## Method 5: Debug Counter Bisection (for specific transformations)

Once the pass is identified, use debug counters to find which specific transformation:

```bash
# 0 transformations → should pass
./xgcc -B. -O2 -fdbg-cnt=ccp:0 -c test.c
# N transformations → find the threshold
./xgcc -B. -O2 -fdbg-cnt=ccp:10 -c test.c
./xgcc -B. -O2 -fdbg-cnt=ccp:20 -c test.c
# Continue until the bug reproduces
```
