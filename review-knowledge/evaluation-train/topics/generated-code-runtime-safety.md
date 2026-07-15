# generated_code_runtime_safety

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-552478F8AA181182` - Flag runtime-sized stack buffers for guarded follow-up

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory follow-up in the evidenced review; accepting a TODO was explicitly permitted, so this experience does not establish a blocking rule.`.
- Judgment: When a loop transformation emits alloca storage proportional to a runtime trip count that may be very large, recommend considering a size guard and retaining the original loop as a fallback.
- Reviewer intent: Call attention to a potentially very large target-program stack allocation and suggest a guarded transformed path with the original loop available as fallback.
- Desired quality: A loop optimization does not unexpectedly request stack storage proportional to an unchecked, potentially large runtime count.
- Rationale: The reviewed transformation multiplied an element size by a runtime value and used the result for a stack allocation. The reviewer identified possible runtime stack exhaustion and proposed guarding the promoted path. The thread explicitly allowed this work to be deferred, and the supplied evidence does not show that a guard was implemented.
- Scope: Plugin loop transformations that synthesize stack storage proportional to a potentially large runtime count. This card addresses stack sizing only and does not establish that existing source storage can be reused. Frozen current-source verification found no exact upstream match.
- Applies by paths: `hcc1/*loop*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `alloca`
- Applies by change_kinds: `implementation`
- Checks:
  - For each synthesized alloca in a loop transformation, trace whether its byte size depends on a runtime trip count and whether the diff establishes an upper bound.
  - Inspect the transformed control flow for a size check and an unchanged-loop fallback before the allocation.
  - If neither a bound nor a fallback is shown, record the stack-exhaustion concern and ask whether guarded loop versioning should be handled now or as explicit follow-up.
- Counterexamples:
  - The temporary has a compile-time maximum already shown to be acceptably small for the transformation.
  - The transformation uses non-stack storage and handles allocation failure, so the reviewed stack-exhaustion concern does not apply.
  - The transformation declines before allocation whenever the runtime count is not safely bounded.
- Taste dimensions: `bounded_resource_use`, `explicit_invariants`
- Source intents: `hgcc-plugin:63331:5e340179_c114aaf0`
- Related cards: `HG-EXP-194C259C0466ED6D`, `HG-EXP-982031DB3AF77FFC`, `HG-EXP-C7066BA907385A8F`
