# configuration_api_design

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-73D0380DFA841D9A` - Expose caller-varying limits in estimation interfaces

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory, forward-looking API-design request.`.
- Judgment: When a loop-estimation helper depends on a maximum-thread assumption that can vary by caller or configuration, accept that limit as an input instead of reading a fixed internal constant.
- Reviewer intent: Avoid coupling a reusable loop estimate to one execution configuration when callers may need different supported limits.
- Desired quality: Explicit, configurable estimation inputs with backward-compatible default behavior.
- Rationale: An internal thread cap makes the estimate silently depend on one execution policy and forces invasive edits when supported counts change. No exact API was found in the frozen upstream source, so the evidence does not establish that current GCC contains or forbids this design.
- Scope: Loop-strip-mining utility changes where an iteration estimate divides by a maximum-thread value that may vary among supported callers.
- Applies by paths: `plugin/**/lsm-utils.cc`, `plugin/hcc1/lsm-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `MAX_THREADS`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Trace every caller of the estimator and identify whether the maximum thread count can differ by target, configuration, or call context.
  - Verify that the interface accepts the limit explicitly and that omitting it, if permitted, preserves the existing default result.
  - Test the estimator with the default, a smaller supported value, and the maximum supported value; check division and boundary behavior.
  - Search the helper body for remaining direct uses of the fixed thread-cap constant that bypass the parameter.
- Counterexamples:
  - Keep the value internal when it is a proven invariant of every supported caller and the helper's documented contract intentionally depends on that invariant.
  - Do not add a parameter solely for speculative variability when no caller or supported configuration can supply a different value.
- Taste dimensions: `deterministic_configuration`, `explicit_invariants`, `api_flexibility`
- Source intents: `hgcc:59381:00954507_60043958`
