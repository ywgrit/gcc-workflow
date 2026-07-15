# commit_message_clarity

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-00C1E707E7960A4A` - Name the affected component and target concisely

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `A concrete correction may be requested when this patch shape's subject omits its salient component or target; exact phrasing and secondary detail are non-blocking.`.
- Judgment: For a narrowly targeted change, prefer a concise subject that names the affected component and any material target; a stated length constraint may justify omitting secondary wording.
- Reviewer intent: Make the subject identify the component and target that distinguish a narrowly scoped change while accepting equivalent shorter wording.
- Desired quality: A concise commit subject whose primary component and material target are clear without imposing one exact phrase.
- Rationale: Naming the salient component and target communicates the requested focus, while less important wording can be dropped for length. The evidence supports this narrow wording preference, not a patch-repurposing history, a general revision-staleness rule, or a history-searchability claim.
- Scope: Commit-subject wording for narrowly scoped changes whose component and target are the salient distinguishing details, particularly when length constrains secondary wording.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `Subject:`
- Applies by change_kinds: `commit_message`
- Checks:
  - Read the subject and commit body; for a narrowly targeted change, identify the primary component and any material target and check whether the subject conveys them concisely.
  - When length is a constraint, check that shortening removes secondary wording rather than the component or target that distinguishes the change.
  - Accept alternative wording that communicates the same primary information instead of requiring the reviewer's exact phrase.
- Counterexamples:
  - A change is not target-specific, so adding a target label would be misleading.
  - An alternative concise subject already conveys the primary component and target while omitting secondary detail.
  - A multi-component change has no single component-and-target pair that accurately summarizes it.
- Taste dimensions: `metadata_clarity`, `concision`
- Source intents: `hgcc:60743:17b78356_d2b570cc`
- Related cards: `HG-EXP-25C64EB860A66D50`, `HG-EXP-442BF5C9F54FDE03`, `HG-EXP-5AE5E1923E6716CC`

## `HG-EXP-2EBDF57FBCF515E7` - Verify tentative terminology substitutions

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Tentative terminology nit only. The source does not establish that the proposed replacement was technically correct or that it appeared in the final commit message.`.
- Judgment: When proposing a standard-looking replacement for unfamiliar compiler terminology in a commit message, first map both terms to the concept implemented by the patch; if exact equivalence is unclear, request a plain-language explanation rather than mandate the substitution.
- Reviewer intent: Improve an unclear compiler term in the commit message without mandating a familiar-looking replacement whose meaning has not been shown to match the patch.
- Desired quality: Commit-message terminology that is understandable, searchable, and supported by the implementation being described.
- Rationale: The supplied context contains only a terse title. The reviewer phrased the replacement tentatively and separately requested explanatory commit-log content; a later acknowledgment does not reveal the final wording. Neither the no-hit source record nor the supplied general review guidance validates either term, so the reusable judgment is a terminology question rather than an endorsed vocabulary rule.
- Scope: Commit-message wording that uses unfamiliar shorthand for a compiler-analysis state and receives a tentative replacement suggestion.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `no-def`, `undef`
- Applies by change_kinds: `commit_message`
- Checks:
  - Identify from the new diff the compiler state or behavior that the disputed commit-message term is intended to name, and summarize it in plain language.
  - Check whether the existing or proposed term is defined or used with the same meaning in the touched code or supplied project documentation.
  - If exact equivalence cannot be established, ask the author to spell out the concept and avoid requiring the proposed replacement as project terminology.
- Counterexamples:
  - If the project already defines one term with exactly the meaning implemented by the patch, using that established term does not require continued uncertainty.
  - Ordinary prose that does not name a compiler-analysis state is outside this terminology question.
  - A request for missing design rationale is distinct from deciding which technical label is correct; do not infer a terminology rule from the rationale concern.
- Taste dimensions: `terminology_precision`, `evidence_proportionality`
- Source intents: `hgcc:60467:0858ca6e_9dc66ddd`
- Related cards: `HG-EXP-34C69E7D8BE89C6E`

## `HG-EXP-6C3DAB136B01237F` - Clarify a suspected typo without guessing

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory clarification request; require a correction only when the author or directly relevant patch evidence establishes that the term is mistaken.`.
- Judgment: When a specific commit-message term appears to be a typo, ask the author to confirm the intended wording. Unfamiliarity or a failed exact search alone does not prove that the term is wrong.
- Reviewer intent: Ensure that a questioned commit-message term is accurate while avoiding an unsupported correction.
- Desired quality: An understandable change description whose terminology is confirmed rather than guessed.
- Rationale: The thread records a question about one term and an acknowledgment, but the supplied commit-message context still contains the questioned wording and does not reveal an intended replacement. The available no-exact-match result is a limitation, not proof of a typo or absence from relevant vocabulary.
- Scope: A commit-message patch shape in which one mechanism name is questioned as a possible typo and the intended replacement is not established. It is not a general requirement to prove every term against the complete patch or domain vocabulary.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `apdot`
- Applies by change_kinds: `commit_message`
- Checks:
  - Read the questioned term in its immediate commit-message context and compare it with any directly relevant identifier visible in the diff.
  - If the intended meaning remains unclear, ask whether the term is intentional and what wording was intended.
  - Inspect the revised commit message before recording a corrected spelling; an acknowledgment alone does not show what changed.
- Counterexamples:
  - The term is a newly introduced identifier that is clearly defined and used by the patch; unfamiliarity is not evidence of a typo.
  - The message intentionally quotes malformed input, a diagnostic, or a test token whose spelling must remain exact.
- Taste dimensions: `history_clarity`, `terminology_precision`
- Source intents: `hgcc-plugin:62861:ad7521d4_9430d2ce`
- Related cards: `HG-EXP-3ACA3919C7D32AB8`
