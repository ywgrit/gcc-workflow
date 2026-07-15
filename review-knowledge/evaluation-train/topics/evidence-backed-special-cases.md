# evidence_backed_special_cases

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-F27BE62015C80DDA` - Substantiate separate direct and ultimate alias paths

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Evidence-seeking design question; seek both a motivating state and consumer validation without presuming that either path is correct.`.
- Judgment: When alias handling prefers a direct target over an ultimate-target fallback, ask for a reproducible state showing how the two queries differ and separately verify that whichever non-null node is selected satisfies the consuming lookup or rewrite.
- Reviewer intent: Determine whether a separate direct-alias branch addresses an observed call-graph state and whether its result is acceptable to downstream lookup, rather than treating non-nullness alone as justification.
- Desired quality: Alias-resolution special cases justified by observable states and validated against their consumer.
- Rationale: The reply reports a case with non-null direct alias metadata and a null ultimate-target result. That supports the need to investigate the two paths, but it does not show that the direct node is accepted by the downstream function lookup or can be rewritten. The frozen upstream excerpts show storage of a direct alias target and an ultimate-target query, not their values or usability in the disputed state, so this remains an evidence-seeking question.
- Scope: C++ IPA transformation code that adds separate handling for direct alias metadata and ultimate-alias lookup after an initial function lookup fails.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `alias_target`, `ultimate_alias_target`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Locate the point where ordinary function lookup fails, then trace the direct-target branch and ultimate-target fallback to the exact downstream consumer.
  - Request or run a focused reproducer that records the direct target, the ultimate-target result, and the downstream lookup result in the state motivating the branch.
  - Inspect the direct-target-absent, ultimate-target-absent, and direct-target-rejected paths to ensure that non-nullness is not treated as proof of a usable destination.
- Counterexamples:
  - An API contract or focused reproducer shows that the two routes always produce the same consumer-visible node, making the separate branch redundant.
  - The direct target is non-null but the consuming lookup rejects it, so the reported nullness difference does not justify the branch as written.
  - The patch merely uses one documented canonical alias-resolution operation and introduces no separate path; this question does not apply.
- Taste dimensions: `evidence_backed_special_cases`, `consumer_contract_validation`
- Source intents: `hgcc:60118:7bc716fc_253c981a`
