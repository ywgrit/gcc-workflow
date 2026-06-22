# Tree Dump Interpretation

GCC's `-fdump-tree-*` flags produce dump files showing the IR state before/after each pass.

## Dump File Naming

```
test.c.034t.ccp1      ← pass number + 't' (tree) + pass name + subpass number
test.c.035t.forwprop1
test.c.265t.optimized  ← final GIMPLE before RTL expand
```

Format: `<source>.<number><type>.<pass-name>`

- `t` = tree (GIMPLE) dump
- `r` = RTL dump
- `i` = IPA dump

## Key Dump Flags

```bash
-fdump-tree-all           # All GIMPLE pass dumps (many files!)
-fdump-tree-ccp           # Only CCP pass
-fdump-tree-ccp-details   # CCP with detailed info
-fdump-tree-optimized     # Final optimized GIMPLE
-fdump-tree-original      # GIMPLE before any optimization
-fdump-tree-gimple        # GIMPLE right after gimplification
```

## Reading a Dump File

```
;; Function foo (foo, funcdef_no=0, decl_uid=1234)

foo (int x)
{
  int _1;

  <bb 2> :
  _1 = x_2(D) * 2;        ← GIMPLE statement
  return _1;
}
```

Key elements:
- `;; Function` header — function name
- `<bb N> :` — basic block N
- `name_version` — SSA names (e.g., `x_2(D)` — D = default definition)
- `# .MEM_N` — virtual SSA for memory

## With -details

Adds:
- Basic block frequency/count
- Value range info: `# RANGE [irange] int [-INF, 100]`
- Points-to info
- Alias info

## Common Uses

### Find where a transformation happened

```bash
# Dump before and after a specific pass
-fdump-tree-ccp1 -fdump-tree-ccp2
diff test.c.*.ccp1 test.c.*.ccp2
```

### Compare -O0 vs -O2 IR

```bash
gcc -O0 -fdump-tree-optimized -c test.c
gcc -O2 -fdump-tree-optimized -c test.c
diff test.c.*t.optimized.*
```

### Check if your pass fired

```bash
gcc -O2 -fdump-tree-yourpass -c test.c
grep "Applying pattern" test.c.*.yourpass
```
