# commit_message_fidelity

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-4353D19B0CB1298A` - Correct a specifically stale platform entry in a commit message

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required targeted commit-message correction or justification before acceptance; not an exhaustive audit of every claim.`.
- Judgment: When review identifies a platform entry in a commit-message support list as stale, update that entry or clarify why it remains relevant before acceptance.
- Reviewer intent: Correct a current-support list when review identifies one named platform entry as stale.
- Desired quality: A commit-message support list that does not present the specifically challenged platform as current without clarification.
- Rationale: The source supports correcting one challenged platform entry and records an acknowledgment. It does not independently establish when or where the platform was removed, demonstrate the final edit, or justify auditing every feature and behavior claim in the message.
- Scope: Commit-message support lists for plugin platform patches when review identifies one named entry as stale. The supplied evidence does not establish the entry's implementation history.
- Applies by paths: `/COMMIT_MSG`, `**/*plugin*`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `support`, `targets`
- Applies by change_kinds: `commit_message`
- Checks:
  - Locate the platform or target entry specifically challenged by review and identify whether its sentence presents that entry as currently supported.
  - Ask whether the challenged entry denotes retained support, a removal, or historical context; do not infer a removal history from the stale message alone.
  - After the edit, reread the affected support list and confirm that the challenged entry is either absent from the current-support claim or explicitly contextualized.
  - Keep the review targeted to the challenged entry unless separate evidence raises another claim.
- Counterexamples:
  - Retain a platform name when the sentence explicitly describes removing its support.
  - Retain the name when it supplies clearly marked historical context rather than claiming current support.
  - Do not remove an entry when available patch evidence shows that its support remains part of the change.
- Taste dimensions: `commit_message_fidelity`, `patch_scope_accuracy`
- Source intents: `hgcc-plugin:62861:e26de2b6_2e1785d2`
- Related cards: `HG-EXP-7681F83F56D6F7BE`, `HG-EXP-E10A42E98CD0C07C`

## `HG-EXP-442BF5C9F54FDE03` - Remove a specifically stale cost-model description

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required targeted commit-message correction or clarification; no implied implementation-validation or performance-remeasurement requirement.`.
- Judgment: When review reports that a cost-model component described in the commit message was removed or replaced, revise the affected paragraph so it does not continue to present that component as part of the retained design.
- Reviewer intent: Stop presenting a specifically challenged heuristic component as retained when review reports that it was removed or replaced.
- Desired quality: A commit rationale that accurately characterizes the status of the specifically challenged heuristic component.
- Rationale: The evidence supports treating the current-tense description of the specifically challenged component as stale. It does not independently demonstrate the final code or wording, prove the component generally inaccurate, validate the replacement, or show that an aggregate trigger-count reduction represents better decisions.
- Scope: Commit-message descriptions for target alignment heuristics when review specifically challenges one cost-model component as no longer retained. This card does not judge model correctness or replacement equivalence.
- Applies by paths: `/COMMIT_MSG`, `gcc/config/**`
- Applies by languages: `commit-message`
- Applies by ir: `TARGET`, `LOOP`
- Applies by keywords: `alignment`
- Applies by change_kinds: `commit_message`
- Checks:
  - Find the model paragraph specifically challenged in review and determine whether it presents the component as part of the current design.
  - Ask the author to classify the component as retained, removed, replaced, or historical; do not treat the review comment as independent proof of the final implementation.
  - If it is reported removed or replaced, revise only the affected description so it no longer presents the component as retained.
  - Treat an aggregate trigger count only as the reported observation; do not infer accuracy, replacement equivalence, code-size improvement, or performance improvement without separate evidence.
- Counterexamples:
  - A component may remain named when the message clearly identifies it as discarded historical context.
  - Do not delete the description when the component remains part of the retained design.
  - A lower aggregate trigger count alone does not establish fewer incorrect or unprofitable decisions.
- Taste dimensions: `commit_message_fidelity`, `evidence_boundaries`
- Source intents: `hgcc:62082:77ccbde7_35e62379`
- Related cards: `HG-EXP-00C1E707E7960A4A`, `HG-EXP-2CF12BE356BE9B12`, `HG-EXP-DC2EE2287B3E8F94`, `HG-EXP-E45D99888E604A3C`, `HG-EXP-F4105F8ECE258DDE`, `HG-EXP-F93D00FE19B180A2`
