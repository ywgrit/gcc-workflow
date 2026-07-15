# pass_lifecycle

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-731DD8AC1EFA21F3` - Gate Pass-Wide Disabling Conditions Early

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `Accepted performance and structure recommendation; require early gating or a concrete lifecycle reason for retaining repeated per-function checks.`.
- Judgment: Reject a pass invocation in its gate when configuration available there makes every function ineligible; retain a check inside function processing when it depends on per-function or per-loop state or when execution has required side effects.
- Reviewer intent: Keep configuration-only pass eligibility in the lifecycle stage that can reject futile invocations before function processing.
- Desired quality: Clear pass responsibilities and avoidance of repeated work when configuration disables every transformation.
- Rationale: Repeating an invariant early return in per-function processing obscures that the pass is globally disabled and performs needless invocation work. Verification found no exact current-source API hit for the named configuration or processing function, so the precise gate placement remains an accepted historical design lesson rather than a claim about current GCC implementation.
- Scope: Loop-optimization passes with configuration values known before per-function execution and whose invalid values disable all transformations.
- Applies by paths: `**/*precunroll*.cc`, `hcc1/tree-small-loop-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `fixed_ite_num`, `loop_size_limit`, `process_function`, `gate`
- Applies by change_kinds: `implementation`, `option`
- Checks:
  - For each configuration-based early return in function processing, trace its inputs and determine whether they can vary by function or loop.
  - Confirm that the gate can read the values before any per-function analysis begins.
  - Set each disabling value in a targeted run and use pass dumps or instrumentation to verify that function processing is not entered.
  - Check that moving the condition does not suppress required initialization, diagnostics, cleanup, or other lifecycle side effects.
- Counterexamples:
  - Keep eligibility in function processing when it requires function IR, loop structure, target state, or another value unavailable to the gate.
  - Do not move a check when executing the pass is required to emit a diagnostic or perform lifecycle bookkeeping even if no transformation occurs.
  - A configuration value that can change between functions is not a pass-wide disabling condition.
- Taste dimensions: `deterministic_configuration`, `ownership_clarity`
- Source intents: `hgcc-plugin:63219:7939149c_037bcac7`
