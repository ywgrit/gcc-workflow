---
id: convention-gimple-equivalence
title: GIMPLE IR Structural and Semantic Equivalence
type: convention
convention_type: coding-style
tags:
  - gimple
  - ssa
  - cfg
aliases:
  - compare gimple dumps
  - gimple dump equivalence
  - structural equivalence
  - semantic equivalence
  - structurally equivalent
intents:
  - compare GIMPLE dumps structurally
  - verify two GIMPLE dumps are equivalent
  - check semantic equivalence after optimization
confidence: verified
sources:
  - gccint-gimple
  - gccint-analysis-ssa
related:
  - component-gimple
  - component-ssa
  - component-cfg
---

## Overview

When comparing two GIMPLE IR dumps (e.g., to verify a new pass produces the same IR as a source-level optimization), two kinds of equivalence matter:

- **Structural equivalence**: the GIMPLE statements, basic blocks, and CFG edges are the same up to SSA name renaming
- **Semantic equivalence**: the program behavior, value flow, and aliasing relationships are preserved

Neither requires the dumps to be byte-for-byte identical — SSA version numbers, UIDs, and source locations will always differ between compilations.

## Structural Equivalence

Two GIMPLE function dumps are structurally equivalent when:

### 1. Basic Block Structure

- Same number of basic blocks
- Same BB indices (relative ordering, not absolute numbers)
- Same predecessor/successor edge counts per BB
- Same edge flags (EDGE_FALLTHRU, EDGE_TRUE_VALUE, EDGE_FALSE_VALUE, etc.)

```
✓ Equivalent:
  <bb 2>:              <bb 2>:
    statements...         statements...
  <bb 3>:              <bb 3>:
    statements...         statements...

✗ Not equivalent:
  <bb 2>:              <bb 2>:
    statements...         statements...
                         <bb 3>:           ← extra BB
                           statements...
  <bb 3>:
    statements...
```

### 2. Statement Count and Kind

- Same number of GIMPLE statements per basic block
- Same GIMPLE codes in the same order (GIMPLE_ASSIGN, GIMPLE_COND, GIMPLE_CALL, etc.)
- Same operation codes for assignments (PLUS_EXPR, MULT_EXPR, etc.)
- Same number of PHI nodes per BB with same number of arguments

```
✓ Equivalent:
  _1 = a_2 + b_3;       _4 = x_5 + y_6;    ← same code (PLUS_EXPR), different SSA names
  if (_1 > 0)           if (_4 > 0)         ← same code (GT_EXPR)

✗ Not equivalent:
  _1 = a_2 + b_3;       _4 = x_5 * y_6;    ← different code (PLUS vs MULT)
```

### 3. SSA Def-Use Chains

- The graph of SSA def-use relationships is isomorphic
- Each SSA definition has the same number of uses in the same statement positions
- PHI arguments correspond to the same incoming edges
- SSA name version numbers may differ (this is expected and acceptable)

```
✓ Equivalent (SSA names differ but def-use structure matches):
  _1 = a_2(D) + 3;        _5 = x_6(D) + 3;
  _3 = _1 * 2;            _7 = _5 * 2;

✗ Not equivalent (different def-use structure):
  _1 = a_2(D) + 3;        _5 = x_6(D) + 3;
  _3 = a_2(D) * 2;        _7 = x_6(D) * 2;  ← uses a_2 not _1
```

### 4. Memory SSA (VDEF/VUSE)

- The virtual SSA web has the same structure
- VDEF/VUSE annotations appear on the same statements
- Virtual operands may have different version numbers

### 5. Acceptable Differences

The following differences do NOT break structural equivalence:

| Difference | Reason |
|-----------|--------|
| SSA name version numbers differ | Artifact of SSA construction order |
| Statement UIDs differ | Internal numbering, not semantically meaningful |
| Source locations differ | Line numbers from original vs generated code |
| Basic block indices differ | Internal numbering |
| Debug statements (GIMPLE_DEBUG) differ | Debug info, not optimization-relevant |
| GIMPLE_NOP presence differs | Can be added/removed by CFG cleanup |

## Semantic Equivalence

Two GIMPLE function dumps are semantically equivalent when:

### 1. Value Flow

- For any given input, the same values flow through the same computation paths
- The set of live variables at each program point is the same (up to SSA renaming)

### 2. Control Flow

- The same branches are taken under the same conditions
- The same edges are executable
- Loop structure is preserved (same number of loops, same nesting)

### 3. Aliasing

- The same memory references may-alias or must-alias
- Points-to sets are equivalent
- TBAA relationships are preserved

### 4. Side Effects

- The same statements have side effects
- Function calls appear in the same positions
- Volatile accesses are preserved

## Verification Procedure

### Automated Check: compare_gimple_dumps.py

```bash
python3 helpers/compare_gimple_dumps.py dump1.c.*t.ccp1 dump2.c.*t.mypass
```

This script automates the structural checks:
- BB count, statement count per BB
- GIMPLE code sequence (normalizing SSA names _N → _X)
- PHI node count and argument count per BB
- VDEF/VUSE presence

Exit codes: 0 = structurally equivalent or needs agent review, 1 = structural issues found.

**What the script CAN reliably check:**
- Same number of BBs and statements
- Same GIMPLE codes in same order
- Same PHI node structure
- Obvious structural mismatches

**What still requires Agent judgment (the script flags these):**
- Whether two different but semantically equivalent GIMPLE sequences are acceptable
- Whether SSA def-use chain differences are cosmetic or significant
- Whether a code difference (PLUS vs NEGATE) is a bug or intentional
- Whether aliasing relationships are preserved
- Whether control flow is semantically equivalent with different structure

### Detailed Check: Manual Inspection

When the script reports issues or flags for agent review, inspect:

1. **BB structure**: are there extra/missing blocks?
2. **Statement kinds**: are the GIMPLE codes different?
3. **PHI nodes**: are there extra/missing PHI arguments?
4. **CFG edges**: have edge flags changed?

### Full Verification: Bootstrap + Tests

Structural equivalence in dumps is necessary but not sufficient. Always verify semantic equivalence via:

```bash
make bootstrap
make check-gcc
```

## Common Causes of Non-Equivalence

| Symptom | Likely Cause |
|---------|-------------|
| Extra BB in compiler-pass version | Pass didn't clean up after itself; add CFG cleanup |
| Missing PHI argument | SSA update incomplete after transformation |
| Different number of statements | Pass created/deleted statements that don't match the source modification |
| Different CFG edge flag | Pass altered control flow |
| VDEF/VUSE on different statements | Memory ordering changed — potential correctness bug |
| GIMPLE_NOP present in one version | CFG cleanup difference; usually harmless to ignore |

## Use in Pass Development

When developing a pass that replicates a source-level optimization:

1. The pass should be inserted at a position where, after the pass runs, the GIMPLE IR matches the source-modified version at some **anchor pass** downstream
2. Structural equivalence at the anchor pass is the primary correctness criterion for pass insertion position
3. Semantic equivalence (verified via testsuite) is the primary correctness criterion for the pass implementation

## Script Automation

`helpers/compare_gimple_dumps.py` automates ~70% of structural checks:
- SSA normalization (`_N → _X`)
- Commutative operation normalization (`a+b` ↔ `b+a` for +, *, &, |, ^)
- BB count, statement count, GIMPLE code sequence comparison
- PHI node structure comparison

The remaining ~30% requires Agent judgment:
- Whether a code difference (PLUS vs NEGATE) is semantically valid
- SSA def-use chain isomorphism
- Memory model (VDEF/VUSE) equivalence
- Control flow equivalence with different structure

See `docs/gimple-equivalence-implementation.md` for full analysis.
