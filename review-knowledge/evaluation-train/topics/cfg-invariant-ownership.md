# cfg_invariant_ownership

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-7393D242CCA2E27A` - Keep loop-CFG repair with the edge rewrite

- Lifecycle: `active`; kind: `case_lesson`; generality: `subsystem`; enforcement: `required corrective direction when the diff identifies the responsible edge rewrite; otherwise request causal analysis before prescribing a repair location`.
- Judgment: When an identifiable loop-fusion edge rewrite leaves a GIMPLE_COND block with one successor, repair that block at the edge-changing operation or through the explicit set of blocks it changed; do not discover candidates with a loop-wide scan or attach mutating repair to membership-only maintenance.
- Reviewer intent: Have the edge-changing loop transformation repair the conditional blocks it makes malformed instead of discovering them through a broad scan or placing repair in membership-only maintenance.
- Desired quality: CFG repair whose placement and work are tied to the successor-changing loop transformation and its identifiable affected blocks.
- Rationale: A loop-wide scan discovers the malformed shape after the fact, while a traversal that only changes loop membership is not the operation shown to change successors. Using the edge-changing operation or its known affected-block set makes ownership and repair scope reviewable. The evidence does not establish an immediate-before-any-observer requirement or claims about masking unrelated corruption.
- Scope: Loop-fusion or group-tiling implementation changes that identify blocks affected by exit-edge rewrites and add mutating repair for a one-successor conditional.
- Applies by paths: `gcc/tree-loop-group-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `LOOP`
- Applies by keywords: `GIMPLE_COND`, `fuse_loops`, `merge_loop_tree`
- Applies by change_kinds: `implementation`
- Checks:
  - In the changed loop transformation, trace the edited exit-edge redirects or removals and record the basic blocks whose successor count can change.
  - For each identified block, inspect whether the patch repairs a remaining conditional terminator through the edge-changing code or an explicit affected-block set rather than by scanning the surrounding loop.
  - When a repair call is placed in loop-tree membership maintenance, verify from the diff whether that routine changes the relevant successors; if it only changes membership, request placement with the identified edge rewrite.
- Counterexamples:
  - A centralized helper performs every relevant successor rewrite, so placing the repair in that helper preserves causal ownership.
  - The loop-tree routine itself performs the relevant edge redirect, so it may legitimately own the repair.
  - A traversal only diagnoses malformed CFG and does not mutate it; this lesson about mutating repair placement does not require localizing that diagnostic scan.
  - The diff does not attribute the malformed shape to an identifiable local rewrite; this lesson alone does not justify removing a separately owned broader repair.
- Taste dimensions: `explicit_invariants`, `focused_patches`, `ownership_clarity`
- Source intents: `hgcc:65009:0d705274_42ad1286`, `hgcc:65009:1b6efa39_df4f342b`
- Related cards: `HG-EXP-0F934105C0293E19`, `HG-EXP-4DCE46C050BF5382`, `HG-EXP-518E25DD330EAD55`, `HG-EXP-CAF9866935B9B448`, `HG-EXP-D88FB2597154BBA3`, `HG-EXP-E9CB48C6C0663DBB`, `HG-EXP-E9E3F7836A466432`
