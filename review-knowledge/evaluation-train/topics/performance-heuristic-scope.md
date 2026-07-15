# performance_heuristic_scope

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-A047CB20B000D5B9` - Justify where a branch heuristic is tuned

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `For this patch shape, motivation, measured magnitude, motivating-platform regression evidence, and placement comparison are acceptance-critical; cross-platform protocols, repeated-run variance, generated-output inspection, and a backend experiment are not established as mandatory.`.
- Judgment: When changing a \`BRANCH_COST\` cutoff in generic branch expansion for performance, explain the motivating workload and measured magnitude, report regression and relevant benchmark results on the motivating platform, and compare that local cutoff with changing the target's branch-cost input before choosing the better-supported impact boundary.
- Reviewer intent: Require a clear motivation, measured benchmark magnitude, regression results on the motivating platform, and a comparison of the candidate tuning locations before accepting the chosen blast radius.
- Desired quality: A narrowly placed branch-heuristic adjustment justified by measurements for the motivating workload and platform.
- Rationale: The supplied source snapshot confirms that the generic expansion decision consults \`BRANCH_COST\` and that target headers provide different definitions. The review asked why the cutoff, rather than the backend cost input, was the appropriate tuning point and accepted the local change after receiving its motivation, benchmark magnitude, and motivating-platform regression evidence; changing the backend input remained an optional separate experiment.
- Scope: Performance-motivated edits to a \`BRANCH_COST\` cutoff at the GIMPLE-to-RTL conditional-expansion decision, with target branch cost considered as an alternative placement rather than a required companion change.
- Applies by paths: `gcc/cfg*.cc`, `gcc/cfgexpand.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `RTL`, `TARGET`
- Applies by keywords: `BRANCH_COST`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the exact branch-expansion decision and numeric cutoff changed by the diff.
  - Ask which workload motivates the new cutoff and record the measured baseline-to-patch magnitude on the motivating platform.
  - Review the reported compiler regression result and the relevant benchmark results used to characterize impact on that platform.
  - Compare the decision-level scope of the generic cutoff with the wider set of decisions that a target branch-cost change would influence, and document why the selected location is preferable.
- Counterexamples:
  - A mechanical refactor that preserves the cutoff and branch-expansion decisions does not require a new performance-tuning justification.
  - A correctness-driven generic fix with target-neutral evidence is not automatically a candidate for backend cost tuning.
  - A backend branch-cost experiment may be useful follow-up work, but this source does not make it mandatory after the narrower local change is justified.
- Taste dimensions: `evidence_for_cost_decisions`, `change_locality`
- Source intents: `hgcc:62539:344300d2_ca7f4834`
- Related cards: `HG-EXP-05F23406EFE247F8`, `HG-EXP-6A126871B931B2E0`, `HG-EXP-ED1740C4191B6A2C`
