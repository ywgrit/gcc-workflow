Use the GSI API for the structural replacement, then make operand/SSA maintenance explicit.

Typical pattern:

```c
gimple_stmt_iterator gsi = ...;
gimple *old_stmt = gsi_stmt (gsi);

tree lhs = gimple_assign_lhs (old_stmt);
gimple *new_stmt = gimple_build_assign (lhs, new_rhs);

gsi_replace (&gsi, new_stmt, true);  /* true: move EH info */
update_stmt (new_stmt);
```

Rules of thumb:

- If you only changed one statement’s operands or replaced it with an equivalent single statement, call `update_stmt(new_stmt)` after `gsi_replace`.
- If the pass changes many statements, creates new SSA names, touches virtual operands, or may require broader repair, arrange for `TODO_update_ssa` in `todo_flags_finish` or as the pass result.
- If CFG changed, also use the relevant CFG cleanup TODO, usually `TODO_cleanup_cfg`.
- Do not invent SSA names casually. Each SSA name must have one defining statement. If you keep the same LHS SSA name, `update_stmt` should rescan the new defining statement. If you create a new SSA name with `make_ssa_name`, you still need to intentionally wire affected uses; `TODO_update_ssa` is not a semantic replacement for deciding which uses should now refer to the new value.
- For removals, use `gsi_remove(&gsi, true)` and let later SSA/TODO handling update operands as needed.
- Verify with a checking build using SSA verification, for example `--param=verify-ssa=1`, and inspect the pass dump around your transformation.

Evidence to rely on:

- `technique-gsi-iteration`, `wiki/techniques/gsi-iteration.md`: says replacement should use `gsi_replace(&gsi, new_stmt, true)`, then `update_stmt`, and notes iterator behavior.
- `technique-ssa-update`, `wiki/techniques/ssa-update.md`: distinguishes per-statement `update_stmt()` from batch `TODO_update_ssa`.
- `component-ssa`, `wiki/components/ssa.md`: SSA invariants, single definitions, SSA names, PHIs, use-def chains, and verification.
- `component-gimple`, `wiki/components/gimple.md`: GIMPLE statement kinds and construction/modification APIs.
- `component-tree-ssa`, `wiki/components/tree-ssa.md`: operand scanner and Tree SSA infrastructure.
- `component-passes`, `wiki/components/passes.md`: pass lifecycle and `todo_flags_finish`.
- `gcc-skill/reference/pass-insertion.md`: for pass placement evidence and dump comparison if this replacement is part of a new or moved pass.

The shortest correct answer is: replace with `gsi_replace`, rescan with `update_stmt`, use `TODO_update_ssa` when the transformation is broader than one clean local statement, and prove it with SSA verification plus before/after GIMPLE dumps.