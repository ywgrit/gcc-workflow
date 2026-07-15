# ssa_dependency_analysis

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-6466C662DE57EE5D` - Verify call operand roles before reusing a PHI fallback

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Request an explicit call path or evidence that the shared accessor returns only inputs; treat operand skipping as a required correction only when the API contract in the reviewed tree identifies a result or left-hand-side entry.`.
- Judgment: When a tensor-hoist SSA dependency walk routes all non-assignment definitions through a PHI-style argument loop, inspect call definitions separately; if the reviewed API exposes the call result in that loop, skip that entry or stop at the call without setting dependency.
- Reviewer intent: Separate calls from PHIs in the tensor-hoist dependency walk so an operand identified as a call result by the applicable API is not recursively treated as an input; stopping at the call is also acceptable.
- Desired quality: Statement-kind-aware operand traversal whose definition and input roles are justified from the API used by the reviewed code.
- Rationale: The demonstrated walk explicitly skips an assignment's left-hand side but shares one fallback loop among other defining statements. That asymmetry supports checking call and PHI operand roles separately. Its visited set already blocks revisiting the same value, and the supplied verification does not confirm the asserted call-operand layout, so this evidence does not establish false self-dependence or a changed legality decision.
- Scope: C++ changes to the tensor-hoist recursive SSA dependency walk where assignments are special-cased and calls and PHIs may share a non-assignment operand loop.
- Applies by paths: `gcc/tree-ssa-tensor-hoist*.cc`, `gcc/tree-ssa-tensor-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `PHI`, `SSA`
- Applies by keywords: `SSA_NAME_DEF_STMT`, `is_gimple_assign`, `gimple_num_args`, `gimple_arg`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the non-assignment fallback in the recursive dependency walk and enumerate the defining-statement kinds that can reach it under the surrounding control flow.
  - For call and PHI definitions, inspect the operand-accessor contract in the tree being reviewed and classify every returned entry as a definition or an input.
  - If a returned call entry is the result or left-hand side, confirm that call-specific handling skips it or terminates without setting dependency.
  - Trace the visited-set check before claiming that enumerating the result creates recursion or changes the dependency answer.
- Counterexamples:
  - If the accessor used by the reviewed tree returns only true call arguments, skipping its first entry would omit a real input.
  - If calls are handled before the fallback and only PHIs can reach the loop, no additional call branch is needed there.
  - A walk that already stops at calls without traversing their operands satisfies the local concern.
  - A visited guard that discards immediate re-entry does not support a claim of demonstrated false self-dependence by itself.
- Taste dimensions: `semantic_operand_roles`, `explicit_statement_dispatch`, `evidence_bounded_scope`
- Source intents: `hgcc:59832:8aad5f97_4ae925a9`
- Related cards: `HG-EXP-0D7CEC8EEDEF3FF9`, `HG-EXP-1A2F55340D01CAB4`, `HG-EXP-70C131FC4F41F73D`, `HG-EXP-D0B036E3B2C826F7`, `HG-EXP-D82FEC6D022E2805`
