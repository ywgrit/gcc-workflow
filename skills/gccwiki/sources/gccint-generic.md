---
id: gccint-generic
title: "GENERIC Tree Representation Reference (gccint Ch.11)"
type: source
source_category: gccint-manual
ir_levels: [gimple]
tags: [gimple]
confidence: verified
gccint_sections: "11.1-11.10"
source_file: sources/gccint.md
retrieved_at: 2026-06-11
---

# GENERIC — Extracted from gccint Chapter 11

## Overview

GENERIC provides a language-independent way of representing an entire function in trees.
If you can express it with codes in `gcc/tree.def`, it's GENERIC.

A **statement** in GENERIC is any expression whose value is ignored. It always has
`TREE_SIDE_EFFECTS` set. Non-statement expressions may also have side effects.

## 11.2 Key Concepts

### The `tree` type
- All internal representation uses `tree` nodes (pointer type)
- `TREE_CODE` macro identifies node kind
- `error_mark_node` — special tree for error states, compare with pointer equality
- Predicate macros end in `_P`; don't rely on their return type being `int`

### Common tree fields
- `TREE_CHAIN` — singly-linked list pointer
- `TREE_TYPE` — type of expression/declaration

### Tree constructors
```c
build0 (code, type)
build1 (code, type, op0)
build2 (code, type, op0, op1)
build3 (code, type, op0, op1, op2)
```

### Identifiers
- `IDENTIFIER_NODE` — unique per string, use pointer equality
- `get_identifier (str)` → obtain the unique IDENTIFIER_NODE
- `IDENTIFIER_POINTER`, `IDENTIFIER_LENGTH`

### Containers
- `TREE_LIST` — singly linked list, `TREE_PURPOSE` + `TREE_VALUE` per node
- `TREE_VEC` — vector, `TREE_VEC_LENGTH` + `TREE_VEC_ELT`

## 11.3 Types

### Key type macros
| Macro | Description |
|-------|-------------|
| `TYPE_MAIN_VARIANT` | Unqualified version of type |
| `TYPE_SIZE` | Size in bits (INTEGER_CST) |
| `TYPE_ALIGN` | Alignment in bits (int) |
| `TYPE_NAME` | TYPE_DECL for the type |
| `TYPE_CANONICAL` | Canonical type for fast comparison |
| `TYPE_PRECISION` | Number of bits (may differ from TYPE_SIZE) |

### Type comparison
```c
same_type_p (t1, t2)  // Structural type equality — always use this, not ==
```

### Common type codes
- `VOID_TYPE` — void
- `INTEGER_TYPE` — integral types (char, short, int, long, long long)
  - `TYPE_UNSIGNED`, `TYPE_PRECISION`, `TYPE_MIN_VALUE`, `TYPE_MAX_VALUE`
- `BITINT_TYPE` — `_BitInt(N)` types
- `REAL_TYPE` — floating point
- `POINTER_TYPE` — `TREE_TYPE` gives pointed-to type
- `REFERENCE_TYPE` — like pointer but represents C++ references
- `ARRAY_TYPE` — `TREE_TYPE` (element type), `TYPE_DOMAIN` (index range)
- `RECORD_TYPE` — structs/classes
- `UNION_TYPE`, `QUAL_UNION_TYPE` — unions
- `ENUMERAL_TYPE` — enumerations
- `BOOLEAN_TYPE` — bool
- `COMPLEX_TYPE` — complex numbers
- `VECTOR_TYPE` — SIMD vectors
- `FUNCTION_TYPE` — function types
- `METHOD_TYPE` — method types (has implicit `this`)

## 11.4 Declarations

### Working with declarations
- `DECL_NAME` — IDENTIFIER_NODE for the name
- `DECL_SOURCE_LOCATION` — source location
- `DECL_ARTIFICIAL` — compiler-generated
- `DECL_EXTERNAL` — defined elsewhere
- `DECL_INITIAL` — initial value

### Key declaration types
- `FUNCTION_DECL` — functions
- `VAR_DECL` — variables
- `PARM_DECL` — parameters
- `FIELD_DECL` — struct/union fields
- `TYPE_DECL` — type declarations
- `LABEL_DECL` — labels

## 11.6 Expressions

### Constants
```c
integer_zero_node, integer_one_node      // Common integer constants
integer_type_node, unsigned_type_node    // Common types
size_zero_node, size_one_node            // size_t constants
build_int_cst (type, low)                // Build INTEGER_CST
```

### Unary and Binary Expressions
Standard tree codes: `PLUS_EXPR`, `MINUS_EXPR`, `MULT_EXPR`, `TRUNC_DIV_EXPR`,
`TRUNC_MOD_EXPR`, `LSHIFT_EXPR`, `RSHIFT_EXPR`, `BIT_IOR_EXPR`, `BIT_XOR_EXPR`,
`BIT_AND_EXPR`, `TRUTH_ANDIF_EXPR`, `TRUTH_ORIF_EXPR`, `EQ_EXPR`, `NE_EXPR`,
`LT_EXPR`, `LE_EXPR`, `GT_EXPR`, `GE_EXPR`, `NEGATE_EXPR`, `BIT_NOT_EXPR`,
`TRUTH_NOT_EXPR`, `NOP_EXPR`, `CONVERT_EXPR`, `ADDR_EXPR`, `INDIRECT_REF`

## 11.7 Statements

- `BIND_EXPR` — lexical scope (block)
- `COND_EXPR` — if/then/else
- `SWITCH_EXPR` — switch
- `RETURN_EXPR` — return
- `GOTO_EXPR` — goto
- `LABEL_EXPR` — label
- `LOOP_EXPR` — infinite loop
- `EXIT_EXPR` — loop exit condition
- `TRY_FINALLY_EXPR`, `TRY_CATCH_EXPR` — exception handling
- `STATEMENT_LIST` — sequence of statements

## 11.8 Functions

- `DECL_SAVED_TREE` — function body in GENERIC form
- `DECL_ARGUMENTS` — parameter list
- `DECL_RESULT` — result declaration
- `DECL_INITIAL` — for variables

## Source Files

- `gcc/tree.def` — tree code definitions
- `gcc/tree.h` — tree macros and declarations
- `gcc/tree-core.h` — core tree structures
