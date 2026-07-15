# workflow_evidence_interpretation

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-26035AF2FEC5C08B` - Distinguish workflow plans from observed outcomes

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Descriptive only. It constrains interpretation of an observed note but does not require creating or maintaining scheduling metadata or impose any workflow deadline.`.
- Judgment: When a patch-set note explicitly presents a submission estimate or reviewer order, record only that prospective plan unless later evidence shows what occurred. Do not infer a deadline, completed review, approval, submission, or a requirement to maintain such notes.
- Reviewer intent: Record an explicitly stated submission estimate or reviewer sequence as prospective metadata without treating it as evidence of later workflow events.
- Desired quality: Faithful workflow records that separate stated plans from review, approval, and submission events the thread actually demonstrates.
- Rationale: Both supplied notes state an estimated submission date, and one also lists a reviewer order followed by an acknowledgment. Neither source shows that the sequence occurred or the estimate was met, and neither explains why the metadata was needed. The supported lesson is therefore limited to evidence-bounded interpretation, not a scheduling policy or a claimed coordination benefit.
- Scope: Patch-set-level planning notes accompanying tree-pass or target-description implementation changes when the note explicitly states a submission estimate or reviewer order.
- Applies by paths: `/PATCHSET_LEVEL`, `gcc/tree-*.cc`, `gcc/config/**/*.md`
- Applies by languages: `none`
- Applies by ir: `NONE`
- Applies by keywords: `submit`, `estimate`, `estimated`, `reviewer`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect a new patch-set-level note for explicit prospective qualifiers and any stated reviewer sequence.
  - Check subsequent messages and recorded workflow state before describing a planned review, approval, or submission as completed.
  - Treat thread resolution without a reply as no evidence of execution, and treat an acknowledgment only as evidence that the note was received.
  - Do not demand, update, or enforce timing or reviewer-order metadata on the strength of this lesson alone; require separate process evidence for such a rule.
- Counterexamples:
  - A later status entry explicitly records completed review or submission; report that observed event rather than leaving it characterized only as a plan.
  - An authoritative process rule establishes a binding deadline or required reviewer order; apply that separately instead of inferring it from an isolated planning note.
  - A code change has no patch-set note containing prospective timing or reviewer-order metadata, so this lesson does not apply.
- Taste dimensions: `epistemic_precision`, `workflow_record_fidelity`, `evidence_boundaries`
- Source intents: `hgcc:63740:f0ed2f4f_897c8d78`, `hgcc:63745:5e56c4c8_9ba4703a`
- Related cards: `HG-EXP-D48A71D5EED4A1BA`
