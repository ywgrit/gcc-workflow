# cfg_mutation_correctness

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-4DCE46C050BF5382` - Normalize Pruned Conditional Blocks Before Observation

- Lifecycle: `active`; kind: `invariant`; generality: `subsystem`; enforcement: `Correctness-blocking when a one-successor conditional block can escape the bounded rewrite; otherwise require a concrete trace showing normalization before observation.`.
- Judgment: When a GIMPLE loop rewrite removes one branch from a conditional block, it must restore a matching terminator and successor shape before later transformation logic can observe the block.
- Reviewer intent: Keep conditional terminators and successor topology coherent at edge-pruning sites, or prove that a bounded rewrite restores coherence before the block is observed.
- Desired quality: No observable GIMPLE block combines a two-way conditional terminator with a one-way fallthrough successor shape.
- Rationale: The supplied cases both concern loop rewrites that remove a conditional edge and retain a surviving edge. A conditional terminator left visible after the successor shape becomes one-way gives later code conflicting control-flow representations. The evidence supports this narrow mutation shape but does not establish a general helper contract, PHI or SSA repair requirements, or coverage of unrelated CFG transformations.
- Scope: GIMPLE loop transformations that prune one branch from a conditional guard or copied block and continue operating before general CFG cleanup.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-ssa-loop-*.cc`, `gcc/tree-loop-group-tile.cc`, `gcc/tree-ssa-loop-prefetch.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `LOOP`
- Applies by keywords: `remove_edge`, `EDGE_FALLTHRU`
- Applies by change_kinds: `implementation`
- Checks:
  - For each changed edge-removal path, inspect the source block's terminating statement, successor count, and successor flags immediately before and after the mutation.
  - If pruning leaves one successor, trace every path to the next transformation step, call, iteration boundary, or return and verify that the conditional terminator is removed or replaced and the surviving edge is normalized first.
  - Inspect the guards or assertions controlling the rewrite and verify that switches and other unsupported multi-successor terminators cannot reach conditional-specific pruning logic.
  - Exercise the changed path with a CFG or GIMPLE dump, or a checking verifier, and inspect the resulting block for agreement between its terminator and successors.
- Counterexamples:
  - The removed edge originates from a nonconditional block, or the conditional block still has two valid successors.
  - A mutation primitive restores the terminator and edge representation atomically.
  - Temporary staging occurs entirely within one bounded rewrite, and control-flow tracing proves that no caller, analysis, or verifier can observe it before normalization.
  - The source has a different multi-successor terminator; applying conditional-specific removal would be unsupported and requires separate handling.
- Taste dimensions: `causal_repair`, `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:65009:b21a23d1_17e96d26`, `hgcc:65161:9881dec9_92492d55`
- Related cards: `HG-EXP-030D9E1155FCB3DA`, `HG-EXP-0F934105C0293E19`, `HG-EXP-36FC18895B1A2E10`, `HG-EXP-4578FDC426BA543E`, `HG-EXP-7393D242CCA2E27A`, `HG-EXP-B3922DC53937E560`, `HG-EXP-D88FB2597154BBA3`, `HG-EXP-E9CB48C6C0663DBB`
