# review_status_communication

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-D48A71D5EED4A1BA` - State the announced review order and submission estimate

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Informational coordination guidance only; it is not a code-change requirement, technical approval, or general sequencing policy.`.
- Judgment: When a patch-set status note announces a case-specific review round, state the intended reviewer order and estimated submission timing explicitly, and treat both as a plan until separate evidence shows completion.
- Reviewer intent: Preserve visibility of an announced review sequence and estimated submission timing without treating the coordination note or its acknowledgment as evidence of completion.
- Desired quality: A clear, evidence-calibrated patch-set coordination note that distinguishes an intended sequence and estimate from completed review or submission.
- Rationale: The supplied threads contain ordered reviewer lists paired with estimated submission dates. Their replies range from acknowledgment to an ambiguous completion report, so they support visibility of the announced plan but not a dependency policy, proof that the sequence ran, or proof that submission met the estimate.
- Scope: Patch-set-level coordination for compiler implementation changes that explicitly announce an ordered review round and estimated submission timing. It does not establish why the order was chosen, require specialist roles or sequential dependencies, mandate acknowledgment or plan maintenance, or prove execution.
- Applies by paths: `/PATCHSET_LEVEL`
- Applies by languages: `none`
- Applies by ir: `NONE`
- Applies by keywords: `submit`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the patch-set status note and verify that any announced review order and submission estimate are explicit rather than inferred.
  - Compare later replies with available review and submission state; do not count acknowledgment of the plan alone as evidence that either occurred.
  - If the thread reports completion, identify what completed before recording the reviews or submission as done.
  - If the note does not announce an ordered review plan and submission estimate, do not invoke this lesson to require them.
- Counterexamples:
  - The patch-set note announces no review order or submission estimate; this lesson does not justify inventing either.
  - The remaining reviews are explicitly planned in parallel; the historical ordered-plan shape does not establish that they must be serialized.
  - Independent review or submission state already proves completion; continuing to describe the event only as a plan would ignore stronger current evidence.
- Taste dimensions: `coordination_visibility`, `evidence_calibration`
- Source intents: `hgcc-plugin:63087:61df5628_c95d314e`, `hgcc:63698:1461c9d1_a00a2eb7`, `hgcc:63745:5e56c4c8_9ba4703a`
- Related cards: `HG-EXP-26035AF2FEC5C08B`, `HG-EXP-2C4D0233DCF9291B`, `HG-EXP-91641639795A5EC3`, `HG-EXP-9ABA39FC4BC4E394`, `HG-EXP-B929D986F713C793`, `HG-EXP-C5F9F4948A5D65B7`
