# transformation_assumptions

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-322827282F2E51BC` - Ask How Fixed-Width Tiling Handles a Shorter Loop

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Clarifying review question; the evidence establishes neither a mandatory code change nor a particular remedy.`.
- Judgment: When a loop transformation introduces a fixed tile width, ask whether the total trip count can be smaller than that width and inspect how the resulting single short-tile case is handled.
- Reviewer intent: Surface the possibility that a loop's entire trip count is below a newly introduced fixed tile width.
- Desired quality: An explicit, evidence-backed account of the transformation's below-width behavior without assuming either a failure or a particular remedy.
- Rationale: The captured patch supplies a fixed width to a tiling operation and uses the same constant as a nearby temporary extent. The reviewer asked only whether a smaller total iteration count was possible, and the reply confirmed that possibility before the thread was resolved without showing the final change. The evidence does not demonstrate an out-of-bounds access, an incorrect result, a mandatory guard, general remainder-tile behavior, or a distinction between latch executions and iterations. The current-source record also reports no exact API hit, so the transferable result is a narrowly scoped review question.
- Scope: Loop-optimization changes that introduce a constant tile width when the whole loop may execute fewer iterations; this lesson does not extend to general remainder handling.
- Applies by paths: `gcc/tree-loop-distribution.cc`, `gcc/tree-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `tile_loop`, `number_of_latch_executions`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the selected tile width and determine whether an explicit precondition or available loop analysis establishes a total trip count at least that large.
  - Inspect the tiling operation's implementation, contract, or focused tests to determine its behavior when the whole loop has fewer iterations than the width.
  - Trace nearby values derived from the same width, such as a temporary extent, and ask how they participate in the single short-tile case without presuming a failure mode.
  - If testing is used as evidence, exercise a total count below the width that reaches the changed transformation and check the behavior claimed by the patch.
- Counterexamples:
  - An explicit and valid precondition proving that the total trip count is at least the tile width already answers this review question.
  - An established tiling contract and applicable test may demonstrate that a smaller total count is handled correctly; this lesson does not independently require another guard.
  - A non-divisible final tile after one or more full tiles is a separate case and is not established by this source.
- Taste dimensions: `boundary_case_awareness`, `explicit_preconditions`, `evidence_proportionality`
- Source intents: `hgcc:62809:5bd38dfa_fdf6cab2`
- Related cards: `HG-EXP-B3A568EF23AB301E`, `HG-EXP-BD5A3ADA96BD7325`
