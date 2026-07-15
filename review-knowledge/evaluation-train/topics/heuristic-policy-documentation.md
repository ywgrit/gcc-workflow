# heuristic_policy_documentation

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-1516C3B06A9C08C6` - Explain exceptional heuristic policy at its selection point

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory documentation request accompanying an exceptional heuristic choice.`.
- Judgment: When an IPA or inlining caller selects an exceptional fixed cost mode or divisor, make the selection explicit and document why it differs from the default, especially when the value is a temporary workaround.
- Reviewer intent: Make an exceptional cost-policy choice visibly intentional and distinguish temporary workaround values from general cost-model policy.
- Desired quality: Traceable heuristic decisions whose exceptional values, scope, and expected lifetime are clear to maintainers.
- Rationale: An unexplained fixed value can be mistaken for permanent or generally applicable policy and later spread to unrelated callers. Current evidence shows boolean policy selection at existing estimate_move_cost call sites but does not verify any current temporary divisor or its documentation.
- Scope: IPA and inlining cost changes that introduce a fixed exceptional policy selection as a narrowly scoped workaround.
- Applies by paths: `gcc/*inline*.cc`, `gcc/ipa-*.cc`, `gcc/tree-inline.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `estimate_move_cost`
- Applies by change_kinds: `documentation`, `implementation`, `interface`
- Checks:
  - Locate every call site that selects the exceptional policy and verify that the choice is visible in the call rather than hidden inside a copied helper.
  - Inspect the adjacent comment for the reason, intended scope, and temporary status of any workaround value.
  - Verify that default call sites remain unchanged and that tests or dumps exercise both the default and exceptional selections.
  - Check whether an existing option, parameter, target hook, or cost-model input should carry the policy instead of a new unexplained constant.
- Counterexamples:
  - A stable choice directly derived from a named option, target hook, or established cost-model input does not need to be described as temporary, although its non-obvious semantics may still merit documentation.
- Taste dimensions: `explicit_invariants`, `heuristic_traceability`, `evidence_for_cost_decisions`
- Source intents: `hgcc:59319:a5419e6d_68df477d`
- Related cards: `HG-EXP-545DE9CB7D145DBB`
