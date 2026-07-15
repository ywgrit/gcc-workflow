# local_reasoning

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-F7BBC5E6FBE0808E` - Keep a Repeated Loop-Property Check at Its Use

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Should-level simplification for this patch shape, contingent on preserving unavailable-value handling and the original legality decision.`.
- Judgment: When one loop-property query appears in an aggregate precondition and the same property is queried again immediately for a local restriction, remove the earlier query only after proving that the consumption-site check preserves all rejection behavior.
- Reviewer intent: Keep the induction-step lookup and the condition that consumes it together, eliminating an earlier duplicate lookup without changing legality decisions.
- Desired quality: Locally coherent loop-legality code with no redundant same-context lookup and with all rejection behavior preserved.
- Rationale: The supplied revision shows two lookups of the same loop step on one immediate legality path, and the review asks for the earlier lookup to be removed in favor of checking at the consumption site. This supports a locality and redundancy lesson, not a claim about analysis cost. The revision still contains both lookups despite the acknowledged follow-up, and the frozen current-source search found no exact API hit.
- Scope: Loop-form legality code where an induction-step query occurs in an aggregate precondition and the same loop's step is queried again immediately for a local restriction.
- Applies by paths: `gcc/tree-loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `get_iv_step`
- Applies by change_kinds: `implementation`
- Checks:
  - Within each changed loop-form function, enumerate calls to \`get_iv_step\` and pair only calls using the same loop on the same control-flow path.
  - For each candidate pair, inspect intervening statements and prove that neither the loop nor relevant query state changes between the calls.
  - Trace unavailable-value handling and the local admissibility condition to verify that removing the earlier call does not drop a rejection, alter evaluation order, or pass an invalid value onward.
  - After consolidation, verify that the aggregate precondition still checks its other required properties and that the retained result is the value consumed by the local restriction.
- Counterexamples:
  - Keep separate calls when they query different loops or occur after a relevant state change.
  - Do not remove the earlier call when it provides a distinct safety or unavailable-value guard that the later condition does not reproduce.
  - Separate evaluation may be intentional when the helper has relevant side effects or the later decision requires a fresh result.
- Taste dimensions: `locality`, `redundancy`, `semantic_preservation`
- Source intents: `hgcc:63074:0ff5b453_8a177ff6`
- Related cards: `HG-EXP-3EF1B4ACF2E740F8`
