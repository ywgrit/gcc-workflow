# control_flow

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-1900C314BFA99006` - Audit the neither-present case before using independent guards

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory, case-specific code-shape suggestion; the evidence does not support escalating it to a correctness requirement.`.
- Judgment: After a separately handled both-present path exits, independent per-side guards can replace a residual case split only when no action is intended for the neither-present case. Review that residual outcome as a behavior change rather than assuming the former operations were invalid.
- Reviewer intent: Consider expressing residual two-condition logic as one guard per corresponding action when that exact truth table is intended.
- Desired quality: Direct per-side control flow whose complete two-boolean behavior is deliberate and reviewable.
- Rationale: The supplied code-only suggestion preserves the two one-present outcomes, removes repeated call sites, and changes the neither-present outcome from two substitutions to none. The surrounding source describes substitutions for one-or-both-missing cases as a conservative approximation, while neither the thread nor the verification records establish that the neither-present operations are invalid. The reusable lesson is therefore the truth-table review boundary, not a correctness rule.
- Scope: Loop-analysis code with two optional loop dimensions, an earlier both-present exit, and a residual split covering two one-present states and a neither-present state.
- Applies by paths: `gcc/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `poev_instead`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the preceding both-present branch and verify that it exits before the proposed independent guards.
  - Tabulate which actions execute for both-present, first-only, second-only, and neither-present inputs before and after the rewrite.
  - Confirm that both one-present cases retain the same action, arguments, and evaluation order.
  - Treat a change in the neither-present case as intentional behavior that needs support from the surrounding contract, comments, or tests.
  - If the intended residual behavior cannot be established, request an explanation instead of classifying either form as a correctness requirement.
- Counterexamples:
  - Do not use independent presence guards when the neither-present branch intentionally applies both substitutions as a conservative approximation.
  - If the both-present path can reach the guards, both actions will execute and the rewrite has a different boundary from the supplied patch shape.
  - Retain the case split when its branches use different arguments, ordering, or coupled state that separate guards would obscure.
- Taste dimensions: `control_flow_clarity`
- Source intents: `hgcc:63074:eac466b2_41cf549f`
- Related cards: `HG-EXP-F28EE12A316D7523`
