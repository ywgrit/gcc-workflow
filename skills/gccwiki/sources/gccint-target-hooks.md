---
id: gccint-target-hooks
title: "Target Hooks Quick Reference (gccint Ch.19)"
type: source
source_category: gccint-manual
ir_levels: [rtl]
tags: [target-hooks, register-allocation, machine-description]
confidence: verified
gccint_sections: "19.1-19.35"
source_file: sources/gccint.md
retrieved_at: 2026-06-11
---

# Target Hooks — Extracted from gccint Chapter 19

## 19.1 The Global `targetm` Variable

```c
struct gcc_target targetm;  // Defined in target .c file, declared in target.h
// Initializer macro: TARGET_INITIALIZER (from target-def.h)
```

Also: `targetcm` (C-family), `targetm_common` (driver + compilers), `targetdm` (D),
`targetrustm` (Rust), `targetjitm` (JIT).

## Key Target Hook Categories

### 19.5 Storage Layout

| Macro | Meaning |
|-------|---------|
| `BITS_BIG_ENDIAN` | MSB has lowest number? |
| `BYTES_BIG_ENDIAN` | MS byte has lowest address? |
| `WORDS_BIG_ENDIAN` | MS word has lowest address? |
| `BITS_PER_WORD` | Bits in a word |
| `UNITS_PER_WORD` | Storage units per word |
| `POINTER_SIZE` | Pointer width in bits |
| `PROMOTE_MODE (m, unsignedp, type)` | Promote narrow ints for registers |

### 19.7 Register Usage

| Hook | Purpose |
|------|---------|
| `FIRST_PSEUDO_REGISTER` | Number of hard registers |
| `FIXED_REGISTERS` | Registers never allocated |
| `CALL_USED_REGISTERS` | Clobbered by calls |
| `HARD_REGNO_NREGS (regno, mode)` | Regs needed for mode |
| `HARD_REGNO_MODE_OK (regno, mode)` | Can reg hold mode? |
| `MODES_TIEABLE_P (mode1, mode2)` | Can modes share a reg? |

### 19.8 Register Classes

| Hook | Purpose |
|------|---------|
| `REG_CLASS_CONTENTS` | Bitmask of regs per class |
| `REG_CLASS_NAMES` | Class name strings |
| `REGNO_REG_CLASS (regno)` | Class of a register |
| `IRA_HARD_REGNO_ADD_COST (regno, mode, add_cost)` | Additional allocation cost |
| `CLASS_LIKELY_SPILLED_P (rclass)` | Class mostly used for spilling |

### 19.9 Stack & Calling Conventions

| Hook | Purpose |
|------|---------|
| `STACK_GROWS_DOWNWARD` | Stack direction |
| `FRAME_GROWS_DOWNWARD` | Frame pointer direction |
| `STARTING_FRAME_OFFSET` | Offset from frame pointer to first local |
| `STACK_POINTER_OFFSET` | Offset from SP to first local |
| `ACCUMULATE_OUTGOING_ARGS` | Pre-allocate outgoing arg area |
| `FUNCTION_ARG (cum, mode, type, named)` | Where to put argument |
| `FUNCTION_ARG_ADVANCE (cum, mode, type, named)` | Advance to next arg |
| `FUNCTION_VALUE (valtype, func)` | Return value location (rtx) |
| `LIBCALL_VALUE (mode)` | Return value from library call |
| `EPILOGUE_USES (regno)` | Regs used in epilogue |
| `TARGET_FUNCTION_ATTRIBUTE_INLINABLE_P (fndecl)` | Can inline attributed function? |

### 19.13 Addressing Modes

| Macro | Purpose |
|-------|---------|
| `GO_IF_LEGITIMATE_ADDRESS (mode, x, label)` | Valid memory address? |
| `LEGITIMIZE_ADDRESS (x, oldx, mode, win)` | Make address valid |
| `TARGET_LEGITIMATE_ADDRESS_P (mode, x, strict)` | Target hook version |
| `TARGET_LEGITIMIZE_ADDRESS (x, oldx, mode)` | Target hook version |
| `TARGET_DELEGITIMIZE_ADDRESS (x)` | Reverse legitimization |

### 19.14 Vectorization

| Hook | Purpose |
|------|---------|
| `TARGET_VECTORIZE_BUILTIN_VECTORIZED_FUNCTION (fndecl, ...)` | Vectorized math function |
| `TARGET_VECTORIZE_PREFERRED_SIMD_MODE (mode)` | Preferred vector mode |
| `TARGET_VECTORIZE_SUPPORT_VECTOR_MISALIGNMENT (mode, type, misalign, ...)` | Misaligned support |
| `TARGET_VECTORIZE_RELATED_MODE (mode, ...)` | Related vector mode |

### 19.18 Relative Costs

| Hook | Purpose |
|------|---------|
| `TARGET_RTX_COSTS (x, code, outer_code, opno, total, speed)` | RTX cost |
| `TARGET_REGISTER_MOVE_COST (mode, from, to)` | Register move cost |
| `TARGET_MEMORY_MOVE_COST (mode, regclass, in)` | Memory access cost |
| `BRANCH_COST (speed_p, predictable_p)` | Branch cost (0 = cheap, 3 = expensive) |

### 19.19 Instruction Scheduler

| Hook | Purpose |
|------|---------|
| `TARGET_SCHED_ISSUE_RATE ()` | Max insns per cycle |
| `TARGET_SCHED_ADJUST_COST (insn, dep_type, dep_insn, cost, ...)` | Adjust latency |
| `TARGET_SCHED_REORDER (file, verbose, ready, n_ready, ...)` | Reorder ready queue |
| `TARGET_SCHED_INIT / TARGET_SCHED_FINISH` | Init/finalize scheduling |

### 19.22 Assembler Output

| Hook | Purpose |
|------|---------|
| `TARGET_ASM_FILE_START (file)` / `TARGET_ASM_FILE_END (file)` | File prologue/epilogue |
| `TARGET_ASM_FUNCTION_PROLOGUE (file, size)` | Function prologue |
| `TARGET_ASM_FUNCTION_EPILOGUE (file, size)` | Function epilogue |
| `TARGET_ASM_OUTPUT_MI_THUNK (file, thunk_fndecl, delta, ...)` | Method thunk |
| `TARGET_ASM_INTEGER (rtx, size, aligned_p)` | Output integer constant |
| `TARGET_ASM_ALIGNED_HI_OP / SI_OP / DI_OP` | Data directive names |
| `TARGET_ASM_GLOBALIZE_LABEL (file, name)` | Make label global |
| `ASM_OUTPUT_LABEL (file, name)` | Output label definition |

## Source Files

- `gcc/target.h` — target hook declarations
- `gcc/target-def.h` — default definitions (TARGET_INITIALIZER)
- `gcc/targhooks.cc` — default implementations
- `gcc/config/<arch>/<arch>.h` — target macros
- `gcc/config/<arch>/<arch>.cc` — target hook overrides
