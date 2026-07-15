# performance_lifecycle

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-F8B1EBC3E9640823` - Coalesce compatible SSA updates at a safe pass boundary

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `Strong but conditional performance guidance: ask for one deferred request when repeated compatible updates are shown, and gate it when the pass has a no-change path. Accept retained earlier calls or partial consolidation when their timing or restructuring cost is not resolved by the diff.`.
- Judgment: Where one pass invocation can perform several SSA-affecting edits, first establish that multiple explicit update_ssa calls can execute and that no intervening operation requires updated SSA; then prefer one TODO_update_ssa request at pass completion for that compatible group. If execution may make no covered edit, gate the request on an actual change, and retain any call that needs earlier timing.
- Reviewer intent: Make pass-level SSA maintenance proportional to actual edits and coalesce compatible requests without delaying an update past a consumer that needs current SSA.
- Desired quality: Efficient SSA maintenance aligned with the latest boundary proven safe for the affected transformation sequence.
- Rationale: Explicit update_ssa and TODO_update_ssa are both documented mechanisms for applying SSA changes. Coalescing calls may avoid repeated maintenance, but the mechanism alone does not establish that deferral is safe or that more than one update runs. The decision therefore depends on local control flow and intervening SSA consumers; safely consolidating only a subset still preserves the performance goal.
- Scope: C++ GIMPLE loop or Tree-SSA pass changes where one invocation may perform several SSA-affecting edits and can pass a deferred SSA-maintenance request to the pass manager. CFG cleanup, memory-SSA maintenance, dominance repair, and other analysis updates are outside this experience unless independently justified.
- Applies by paths: `**/tree-loop-*.cc`, `**/tree-ssa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `update_ssa`, `TODO_update_ssa`
- Applies by change_kinds: `implementation`
- Checks:
  - Search the changed pass for update_ssa calls and TODO_update_ssa results or finish flags, and identify which can execute during the same function invocation.
  - For each call proposed for deferral, trace control flow to the pass boundary and identify any intervening operation that requires updated SSA; keep the update before the first such consumer.
  - If the pass can perform no covered mutation, verify that the deferred maintenance request is gated by an actual change or an equivalent condition.
  - Compare reachable control flow before and after the patch to confirm that the change consolidates an actually repeatable update rather than merely relocating a single call.
  - Inspect each retained earlier update and verify that it has a distinct timing requirement or lies outside the compatible group being consolidated.
- Counterexamples:
  - An analysis or transformation between a mutation and pass completion requires current SSA, so its preceding update cannot be deferred to the boundary.
  - Only one update can execute during a function invocation, so adding change tracking and result propagation does not demonstrate the repeated-work benefit.
  - Some updates can be deferred while others have earlier consumers or would require substantial restructuring; retaining those calls while consolidating the compatible subset is reasonable.
  - The pass is guaranteed to perform a covered mutation whenever it executes, so a separate change flag solely to suppress the maintenance request adds no value.
- Taste dimensions: `centralized_maintenance`, `compile_time_efficiency`, `lifecycle_alignment`
- Source intents: `hgcc-plugin:63331:994d3d55_21b50cfb`, `hgcc:59832:e791c8b3_f2a7ad09`
- Related cards: `HG-EXP-4578FDC426BA543E`, `HG-EXP-7BC93CFC4B6D5D09`, `HG-EXP-82E8A9614965E77B`, `HG-EXP-A942192C6DD41380`, `HG-EXP-BF30AC2A98991FEE`, `HG-EXP-D031F19A20C92379`, `HG-EXP-E79B2AB6DFC8120A`
