---
id: gccint-machine-desc
title: "Machine Descriptions Reference (gccint Ch.18)"
type: source
source_category: gccint-manual
ir_levels: [rtl]
tags: [machine-description, insn-combine, register-allocation]
confidence: verified
gccint_sections: "18.1-18.24"
source_file: sources/gccint.md
retrieved_at: 2026-06-11
---

# Machine Descriptions — Extracted from gccint Chapter 18

## 18.1 How Machine Descriptions Are Used

Three conversions in the compiler:
1. Front end reads source → builds parse tree
2. Parse tree → RTL insn list using **named instruction patterns**
3. RTL insn list → matched against RTL templates → assembler output

`define_insn` — inserts the template into insn list
`define_expand` — may emit custom insns (emit_insn + DONE), invoke FAIL for
alternate path, or fall through to insert the template.

## 18.2 define_insn Structure

A `define_insn` has 4-5 operands:
1. **Name** (optional): `"movsi"` → generates `gen_movsi()` function + `CODE_FOR_movsi`
   - Empty string = unnamed (never used for RTL generation)
   - `*name` = debugging only (appears in dumps)
   - `@name` = parameterized name
2. **RTL template**: vector of incomplete RTL with `match_operand`, `match_operator`, `match_dup`
3. **Condition**: C expression string; true → match allowed; must not become more restrictive over time
4. **Output template/statement**: string or C code returning string
5. **Insn attributes**: optional vector

## 18.4 RTL Template Expressions

### match_operand
```
(match_operand:m n predicate constraint)
```
- `m` — machine mode
- `n` — operand number (consecutive from 0)
- `predicate` — function name (e.g., `"register_operand"`, `"general_operand"`)
- `constraint` — controls reload/register class choice

### match_scratch
```
(match_scratch:m n constraint)
```
Placeholder for a scratch register.

### match_dup
```
(match_dup n)
```
Matches an already-determined operand — used when operand appears multiple times.

### match_operator
```
(match_operator:m n predicate [operands...])
```
Matches a variable RTL expression code (e.g., any commutative arithmetic operator).

## 18.8 Predicates

### Machine-Independent Predicates

| Predicate | Matches |
|-----------|---------|
| `immediate_operand` | Any constant fitting mode |
| `const_int_operand` | CONST_INT fitting mode |
| `const_double_operand` | CONST_DOUBLE or CONST_INT |
| `register_operand` | REG or SUBREG valid for mode |
| `scratch_operand` | Hard regs + SCRATCH (not pseudos) |
| `memory_operand` | Valid memory reference |
| `address_operand` | Valid address expression |
| `indirect_operand` | Memory with general_operand address |
| `push_operand` / `pop_operand` | Stack push/pop memory refs |
| `nonmemory_operand` | Immediate or register |
| `nonimmediate_operand` | Register or memory |
| `general_operand` | Immediate, register, or memory |
| `comparison_operator` | Any comparison expression |
| `ordered_comparison_operator` | eq/ne/lt/le/gt/ge (integer modes) |

### Defining Machine-Specific Predicates

```lisp
(define_predicate "name"
  (and (match_code "symbol_ref")
       (match_test "SYMBOL_REF_SMALL_ADDR_P (op)")))

(define_special_predicate "name" ...)  ;; No automatic mode checks
```

Predicate RTL can use: `MATCH_OPERAND`, `MATCH_CODE`, `MATCH_TEST`, `AND`, `IOR`,
`NOT`, `IF_THEN_ELSE`.

## 18.9 Operand Constraints

Constraints control reload and register class selection. Key constraint characters:

| Char | Meaning |
|------|---------|
| `r` | General register |
| `m` | Memory operand |
| `i` | Immediate integer constant |
| `n` | Known-range immediate integer |
| `I,J,K,L,M,N,O,P` | Machine-specific immediate ranges |
| `g` | General operand (register, memory, immediate) |
| `X` | Any operand |
| `0-9` | Matching constraint (same as operand n) |
| `p` | Address operand |
| `E` | Immediate floating point |
| `F` | Const_double |

Constraint modifiers:
- `=` — write-only output
- `+` — read-write output
- `&` — earlyclobber
- `%` — commutative operand
- `?` — discouraged (higher cost)
- `!` — very discouraged
- `*` — ignores next char for reload preference
- `#` — comment (rest of line ignored)

## 18.10 Standard Pattern Names

Key standard names (for RTL generation pass):

| Name | Purpose |
|------|---------|
| `movM` | Move data |
| `addM3` | Addition |
| `subM3` | Subtraction |
| `mulM3` | Multiplication |
| `divM3` | Division |
| `andM3`, `iorM3`, `xorM3` | Bitwise operations |
| `ashlM3`, `ashrM3`, `lshrM3` | Shifts |
| `negM2` | Negation |
| `cmpM` | Comparison |
| `jump` | Unconditional jump |
| `indirect_jump` | Indirect jump |
| `call` | Function call |
| `call_value` | Call with return value |
| `return` | Return from function |
| `prologue`, `epilogue` | Function entry/exit |
| `nop` | No-op |
| `cbranchM4` | Conditional branch |

## 18.20 Instruction Attributes

```lisp
(define_attr name list-of-values default)

;; Example:
(define_attr "type" "load,store,alu,mult,branch" (const_string "alu"))
(define_attr "length" "" (const_int 4))
```

Key standard attributes:
- `length` — instruction length in bytes
- `type` — for pipeline description
- `enabled` — whether alternative is available

## 18.24 Iterators

### Mode Iterators
```lisp
(define_mode_iterator V [V2SI V4SI V8SI])
;; Use: (plus:V (match_operand:V ...) ...)
```

### Code Iterators
```lisp
(define_code_iterator any_plus [plus ss_plus us_plus])
```

### Int Iterators
```lisp
(define_int_iterator UNSPEC [UNSPEC_FOO UNSPEC_BAR])
```

### Parameterized Names
`@name` pattern → generates `gen_name_N` functions for each iterator expansion.

## Source Files

- `gcc/config/<arch>/<arch>.md` — instruction patterns
- `gcc/config/<arch>/<arch>-sched.md` — pipeline descriptions
- `gcc/config/<arch>/predicates.md` — machine-specific predicates
- `gcc/config/<arch>/constraints.md` — machine-specific constraints
- `gcc/recog.cc` — recognition engine (matching)
- `gcc/genrecog.cc` — recognition code generator
- `gcc/genemit.cc` — emit code generator
