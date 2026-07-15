# pass_scheduling

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-25A866DBAFF1491B` - Question Worklist-Only Feature Activation in Transform Gates

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory defensive review. Request an explicit feature condition or a code-backed explanation for its omission; do not require textual gate parity or claim a scheduling defect from worklist emptiness alone.`.
- Judgment: When a transform consumes a producer-filled worklist and the feature can be disabled, ask whether the transform gate should include feature enablement explicitly instead of relying on an empty-worklist fast path. Accept an omitted feature check only when the reviewed code demonstrates why disabled execution cannot receive consumable state.
- Reviewer intent: Make feature activation visible at a transform boundary, or obtain code-backed evidence that omitting the feature check is intentional and safe, rather than treating an empty worklist as the implicit gate.
- Desired quality: Explicit, evidence-backed activation semantics for a producer-transform pass pair without requiring textually identical gates.
- Rationale: An empty-worklist fast path can make an inapplicable execution harmless, but it does not itself make feature activation policy visible. The supplied evidence does not verify the reported gate rewrite or establish exclusive producer ownership of the feature condition. The transferable lesson is therefore to ask for proof in the reviewed diff, not to mandate identical gates or claim a verified historical resolution.
- Scope: Changes to plugin IPA transform gates where execution consumes producer-created work and feature activation may otherwise be represented only by empty state.
- Applies by paths: `plugin/**/ipa*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `LTO`
- Applies by keywords: `gate`, `in_lto_p`, `optimize`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the changed transform gate and the empty-state check used by its execution path; identify the feature, compilation-mode, and optimization conditions actually present in the diff.
  - Follow the producer-to-transform state flow far enough to determine whether disabling the feature can prevent or clear all consumable work.
  - For each activation condition omitted from the transform gate, ask for a code-backed ownership or stage explanation rather than assuming either that the gates must match or that worklist emptiness is sufficient.
  - Verify any claimed gate update in the patch itself or other supplied execution evidence; do not treat a proposed expression in review discussion as an applied change.
- Counterexamples:
  - The transform has no independently disableable feature and does not consume producer-created state.
  - The transform gate already states the relevant feature and mode prerequisites, leaving the empty-worklist check as an ordinary execution fast path.
  - The reviewed code demonstrates that a feature-gated producer is the only source of the consumed state and that disabled operation cannot leave stale work, making a duplicate transform-side feature check unnecessary.
- Taste dimensions: `explicit_invariants`, `ownership_clarity`
- Source intents: `hgcc:60493:1a404677_5f4beeaf`
- Related cards: `HG-EXP-2882A7C59F90BA5F`, `HG-EXP-367ED0D833A3628E`
