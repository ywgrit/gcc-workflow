# commit_message_conventions

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-09951C56FEE66980` - Apply the Repository's Commit-Subject Convention

- Lifecycle: `active`; kind: `case_lesson`; generality: `cross_cutting`; enforcement: `Convention-compliance recommendation with gate-related follow-up; require only what the applicable repository rule establishes, and do not claim rejection or validator failure without evidence.`.
- Judgment: For commit messages governed by a repository convention, review the subject for compliance and request a convention-compliant revision when the applicable rule is known.
- Reviewer intent: Keep commit subjects consistent with the repository's convention and align any commit-message gate with that expectation.
- Desired quality: Commit subjects that follow the applicable repository convention and are treated consistently by review and automated gating.
- Rationale: Consistent commit subjects keep review expectations, repository history, and any automated gate aligned. The evidence does not supply the convention's syntax or a validator result, so this lesson cannot require a particular prefix, grammar, or validation workflow.
- Scope: Commit-message subject lines across a repository where a project convention applies; this lesson does not define that convention's syntax or extend to message bodies and trailers.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `subject`
- Applies by change_kinds: `commit_message`
- Checks:
  - Compare the changed subject with the commit-message convention currently applicable to the repository.
  - If the subject does not conform, identify the applicable requirement when it is available and request a compliant revision; ask for clarification rather than inventing an exact format when it is not available.
  - When gate behavior is discussed, assess alignment only from gate evidence present in the review and flag any mismatch without assuming unseen validator behavior.
  - Inspect the latest subject before resolving the concern; an acknowledgement or gate-related follow-up alone does not demonstrate that the subject changed.
- Counterexamples:
  - No applicable repository subject convention or gate rule can be identified, so this lesson cannot supply a format by analogy.
  - The subject already conforms to the applicable convention; a reviewer's personal preference does not establish another requirement.
  - The concern is about message-body wrapping or trailers rather than the subject line and therefore requires separate evidence.
- Taste dimensions: `metadata_consistency`, `predictable_history`, `human_gate_alignment`
- Source intents: `hgcc-plugin:62760:bbcd7934_f148acf9`
- Related cards: `HG-EXP-58D0E7D3B8104611`, `HG-EXP-618C7F228607384C`

## `HG-EXP-4E361E7D091EFFBE` - Question Unexplained Commit-Subject Labels

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Review question by default; require correction only when supplied repository guidance or concrete patch evidence establishes a mismatch.`.
- Judgment: When a multi-label commit subject contains a label whose purpose is unclear, ask the author to justify it and inspect the applicable local template before deciding whether the subject should change.
- Reviewer intent: Clarify why an extra subject label is present and use the actual local template, if available, to decide whether a rewrite is needed.
- Desired quality: Each commit-subject label has a clear role, and any requested rewrite is grounded in applicable repository guidance.
- Rationale: The supplied exchange establishes only that one label was questioned and that the author reported revising the commit according to a local template. It does not supply that template's contents, the modified paths, or the revised subject. The transferable action is therefore an evidence-seeking review question, not a rule about allowed vocabulary, label ordering, component-to-path mapping, or subject-processing tooling.
- Scope: Bracketed multi-label commit subjects where one label's role is questioned and local commit guidance must be inspected before requesting a rewrite.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `validation`
- Applies by change_kinds: `commit_message`
- Checks:
  - Read the complete subject and identify what each bracketed label appears to contribute; ask for justification when one label's role is not evident.
  - Inspect the actual repository template or other governing guidance before proposing a specific replacement, ordering, or removal.
  - Cite the relevant guidance or concrete patch evidence if escalating the question into a required correction.
  - Inspect the updated commit message before recording that a reported rewrite resolved the concern.
- Counterexamples:
  - The supplied governing template explicitly documents the label and the subject conforms to that guidance.
  - The patch evidence clearly explains a distinct role for the questioned label, leaving no unresolved classification concern.
  - The matching word appears in the commit body, source code, or documentation rather than as subject metadata.
- Taste dimensions: `evidence_discipline`, `local_consistency`
- Source intents: `hgcc:59607:8c2e9850_f65ea600`
- Related cards: `HG-EXP-3ADEDC0F0A20C20E`, `HG-EXP-5AE5E1923E6716CC`, `HG-EXP-82C68B3049C30A3E`, `HG-EXP-E58D37E46E7024FF`
