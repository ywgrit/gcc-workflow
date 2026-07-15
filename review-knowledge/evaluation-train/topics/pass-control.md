# pass_control

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-405760617EA0C6AB` - Prefer a dedicated control for a new vectorization-related loop pass

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory for the dedicated option; prerequisite-dependent gating is the separate necessary concern.`.
- Judgment: For a newly introduced vectorization-related loop pass, prefer a dedicated option in addition to the vectorization prerequisite gate, while treating the separate option as an advisory control improvement rather than the prerequisite itself.
- Reviewer intent: Recommend a pass-specific option for a new vectorization-related loop pass while keeping its activation conditioned on vectorization being enabled.
- Desired quality: An explicitly controllable vectorization-related pass whose dedicated control cannot bypass its activation prerequisite.
- Rationale: The source distinguishes two strengths: gating the pass on vectorization is necessary, while adding a dedicated option is an additional recommendation. It does not establish a diagnosis or cost-isolation requirement, nor a policy for optional loop transformations generally. The available checklist supports validating an option that is added, but does not make the recommendation universal.
- Scope: A newly introduced vectorization-related GIMPLE loop pass whose class lacks activation logic; the dedicated option is a recommendation subordinate to the required vectorization gate.
- Applies by paths: `hcc1/*loop*.cc`
- Applies by languages: `c++`, `gcc-option`
- Applies by ir: `LOOP`
- Applies by keywords: `gimple_opt_pass`, `analyzing_vect`, `gate`
- Applies by change_kinds: `implementation`, `option`
- Checks:
  - For a new vectorization-related loop pass, inspect its activation logic for both the required vectorization condition and the separately recommended pass-specific control.
  - Trace any dedicated option into the activation predicate and confirm that enabling it cannot make the pass run while vectorization is disabled.
  - If the option is added, verify that its declaration and documentation identify the controlled pass and that enabled and disabled test configurations reach the activation decision.
  - If prerequisite gating is correct but the dedicated option is omitted, report that omission with advisory rather than correctness-critical strength.
- Counterexamples:
  - An existing option already controls the same pass boundary, so another dedicated option would be redundant.
  - An internal helper that is not a separately activated pass does not need its own pass option on this evidence.
  - A pass that remains intended to operate when vectorization is disabled falls outside this vectorization-dependent patch shape.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63331:f8ff3e28_b658660e`
- Related cards: `HG-EXP-6FEC0BF52BFCF8D2`, `HG-EXP-A7112479B4670E71`
