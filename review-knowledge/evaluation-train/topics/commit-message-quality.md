# commit_message_quality

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-13E508B8EA414ED5` - Name the benchmarks associated with an optimization's improvement

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Requested documentation for this patch shape: name the affected benchmarks when improvement is claimed, without requiring unmentioned measurement details.`.
- Judgment: When an optimization commit message reports benchmark improvement, name the benchmarks or workloads for which the improvement was observed.
- Reviewer intent: Tie an optimization's reported improvement to the benchmarks on which that improvement was observed.
- Desired quality: A commit record that identifies the workload boundary of an observed optimization benefit without implying unsupported results.
- Rationale: A performance statement without a named workload leaves the observed scope unclear. Naming the affected benchmarks preserves useful context without imposing an unsupported protocol for recording baselines, configurations, or metrics.
- Scope: Commit messages for newly introduced IPA optimizations when benchmark improvement forms part of the stated motivation or result; this lesson does not prescribe a complete measurement-report format.
- Applies by paths: `/COMMIT_MSG`, `**/ipa-*.cc`
- Applies by languages: `commit-message`
- Applies by ir: `IPA`
- Applies by keywords: `benchmark`
- Applies by change_kinds: `commit_message`
- Checks:
  - Read the commit-message body for any statement that benchmark results motivated the optimization or showed an improvement.
  - When such a statement is present, confirm that it names the benchmarks or workloads associated with the reported improvement.
  - Check that the wording does not generalize the observation beyond the named workloads.
  - Do not require baseline, configuration, or metric fields solely from this lesson; request them only when another evidenced review concern makes them necessary.
- Counterexamples:
  - A message that makes no measured-performance claim need not invent benchmark results.
  - A message may describe an expected optimization mechanism without presenting the expectation as an observed improvement.
  - A purely mechanical change without a performance motivation is outside this patch shape.
- Taste dimensions: `documentation_precision`, `evidence_for_cost_decisions`
- Source intents: `hgcc:60135:0a8f2b41_2bdad6b1`
- Related cards: `HG-EXP-4BB5507217D1F9B8`, `HG-EXP-6B160A4B14D54E07`, `HG-EXP-ED1740C4191B6A2C`, `HG-EXP-F7D7DF4913DD4C2D`

## `HG-EXP-FC6F718A9556D746` - Record the target scenario and any known benchmark gain

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory documentation request for information already available; measurement and quantification remain optional when no result exists.`.
- Judgment: For a performance-motivated compiler change, name the principal target scenario in the commit body and include any already-known beneficial benchmark and approximate observed gain; if no measurement is known, do not invent one.
- Reviewer intent: Encourage the commit body for a performance-motivated compiler change to identify its target scenario and any benchmark benefit already known to the author.
- Desired quality: A commit record that states the performance motivation and available result without inventing measurements.
- Rationale: The scenario and any known result help reviewers understand why the change is proposed. The request was optional, and the supplied commit-message context does not show the requested update or verify an implementation or benchmark, so it establishes no benchmark protocol or subsystem-specific rule.
- Scope: Commit-message bodies for performance-motivated compiler changes whose target scenario or already-known benefit is otherwise unstated; no implementation path or SSA-family scope is established.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `volatile`
- Applies by change_kinds: `commit_message`
- Checks:
  - Check whether the commit body names the principal scenario the change is intended to improve.
  - If the review material provides a benchmark already known to benefit, check that the body names it and gives the approximate observed gain.
  - If no benchmark result is available, keep the request qualitative and do not require or infer a number.
- Counterexamples:
  - A correctness-only change that makes no performance claim does not need a benchmark result added to its commit message.
  - When no benchmark result is known, documenting the intended scenario without a quantified gain is preferable to unsupported precision.
- Taste dimensions: `evidence_for_cost_decisions`, `reviewability`
- Source intents: `hgcc:63352:89c217eb_faf71b15`
- Related cards: `HG-EXP-329E02C836F11108`, `HG-EXP-4E01EB5B547B1422`, `HG-EXP-6B160A4B14D54E07`, `HG-EXP-EC1EF5847495A6C2`
