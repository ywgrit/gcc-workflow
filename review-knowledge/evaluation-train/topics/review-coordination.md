# review_coordination

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-9ABA39FC4BC4E394` - Coordinate an overdue backend patch with an ordered review and date

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `urgent case-specific coordination directive`.
- Judgment: When expediting an already-overdue backend feature through an ordered review, state the named reviewer sequence and the calendar date sought for submission.
- Reviewer intent: Make the requested review order and calendar-date submission cutoff explicit when expediting an already-overdue feature patch.
- Desired quality: Concrete, time-bounded coordination for an overdue patch without inventing workflow details that the record does not state.
- Rationale: The source supplies an ordered pair of reviewers, a submission date, and an explicit statement that the feature is overdue. It does not identify a submitter, enumerate every approval actor, specify a time or timezone, establish a general escalation policy, or prove that the schedule was completed. The generic checklist and no-hit source record do not establish those additional claims.
- Scope: Patch-set-level coordination for an overdue x86 backend feature when the record itself calls for ordered review and dated submission; not a general review, approval, or escalation policy.
- Applies by paths: `/PATCHSET_LEVEL`, `gcc/config/i386/**`
- Applies by languages: `none`
- Applies by ir: `NONE`
- Applies by keywords: `submit`
- Applies by change_kinds: `implementation`
- Checks:
  - Read the patch-set-level coordination record and verify that it explicitly describes the feature as already overdue before applying this lesson.
  - Identify only the reviewers named in the record, preserve their stated order, and verify that a calendar-date submission cutoff is present.
  - Check that the conclusion does not add a submission owner, unlisted approval actors, or time-of-day precision absent from the new record.
  - Treat the sequence and date as requested coordination, not as evidence that review or submission occurred.
- Counterexamples:
  - A patch still within its delivery schedule does not support importing this urgent coordination pattern.
  - An unordered or parallel review plan does not justify inventing a sequential dependency.
  - A stated cutoff does not demonstrate that review or submission happened.
- Taste dimensions: `workflow_predictability`, `schedule_specificity`
- Source intents: `hgcc:62082:3dca122c_c37e6863`
- Related cards: `HG-EXP-91641639795A5EC3`, `HG-EXP-BDCE178D4E45C8A2`, `HG-EXP-C5F9F4948A5D65B7`, `HG-EXP-D48A71D5EED4A1BA`
