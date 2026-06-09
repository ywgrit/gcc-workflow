# RTL Pattern Example

## What RTL Looks Like

RTL (Register Transfer Language) is GCC's low-level IR used after GIMPLE optimization. Each insn is a nested list expression.

## Example: A Simple Add Instruction

```c
// GIMPLE input:
//   _1 = x_2(D) + y_3(D);

// RTL output (x86_64):
(insn 10 9 11 (set (reg:SI 85)
                   (plus:SI (reg:SI 86 [ x ])
                            (reg:SI 87 [ y ]))) "test.c":5:10)
```

## Key RTL Codes

| Code | Meaning |
|---|---|
| `set` | Assignment: `(set <dest> <src>)` |
| `plus`, `minus`, `mult`, `div`, `mod` | Arithmetic |
| `and`, `ior`, `xor`, `not`, `ashift`, `lshiftrt` | Bitwise |
| `eq`, `ne`, `lt`, `gt`, `le`, `ge` | Comparison |
| `if_then_else` | Conditional: `(if_then_else <cond> <true> <false>)` |
| `mem` | Memory reference: `(mem:SI (reg:SI 88))` |
| `reg` | Register: `(reg:SI 85)` |
| `const_int` | Integer constant: `(const_int 42)` |
| `parallel` | Parallel operations (e.g., multiple sets in one insn) |
| `clobber` | Register clobber: `(clobber (reg:CC 17 flags))` |

## Defining an RTL Pass

```c
const pass_data pass_data_myrtl = {
    RTL_PASS,               // type
    "myrtl",                // name
    OPTGROUP_NONE,
    TV_NONE,
    0, 0, 0, 0, 0
};

class pass_myrtl : public rtl_opt_pass
{
public:
    pass_myrtl (gcc::context *ctxt) : rtl_opt_pass (pass_data_myrtl, ctxt) {}

    bool gate (function *) final override { return optimize >= 1; }

    unsigned int execute (function *fun) final override
    {
        rtx_insn *insn;
        for (insn = get_insns (); insn; insn = NEXT_INSN (insn))
        {
            if (!NONDEBUG_INSN_P (insn))
                continue;
            rtx pat = PATTERN (insn);
            // Inspect and transform
        }
        return 0;
    }
};
```

## Dump Flags for RTL

- `-fdump-rtl-myrtl` — dump after the pass
- `-fdump-rtl-all` — dump after every RTL pass
- `-da` — equivalent to `-fdump-rtl-all`

## Key Differences from GIMPLE Passes

- RTL passes operate after register allocation (or before, depending on placement)
- RTL is target-specific; GIMPLE is target-independent
- RTL transformations must respect target constraints (register classes, addressing modes, instruction patterns)
- Use `validate_change()` to verify a proposed change is legal before applying it
- Use `recog()` to verify an insn matches a machine description pattern
