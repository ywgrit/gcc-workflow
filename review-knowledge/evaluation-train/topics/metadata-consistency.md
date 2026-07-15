# metadata_consistency

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-618C7F228607384C` - Check gate alignment when commit-message policy is disputed

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Convention-compliance recommendation with an advisory gate-alignment check; do not require documentation, fixtures, coordinated rollout, or gate completion unless independently present in the change's scope.`.
- Judgment: When a commit-message convention concern is answered by proposing a gate change, inspect the actual project rule and the gate change before concluding that they align; a handoff to another owner is not evidence of gate behavior.
- Reviewer intent: Keep a proposed commit-message gate change tied to the same repository convention that prompted the review concern.
- Desired quality: Commit-message compliance judged from the actual repository convention, with gate work treated as verified only when its rule is shown.
- Rationale: A plan to update a validator does not reveal what it accepts or rejects. The source supplies a convention recommendation and a reported gate-owner contact, but no exact required syntax, corrected subject, resulting gate rule, documentation update, fixtures, or rollout policy.
- Scope: Commit-subject reviews where a convention concern leads to a proposed or separately owned commit-message gate change; limited to validating the alignment claim.
- Applies by paths: `/COMMIT_MSG`, `**/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `subject`
- Applies by change_kinds: `commit_message`
- Checks:
  - Locate the repository convention or reviewer-supplied rule governing the disputed subject and identify its actual boundary; if it is unavailable, do not infer an exact correction.
  - If a gate change is in scope or supplied as evidence, inspect its rule and compare its accepted and rejected subject forms with that convention.
  - Review the current subject independently from any separately owned gate work, and do not treat reported contact or thread resolution as proof that validator behavior changed.
- Counterexamples:
  - The individual subject is corrected while no gate change is part of the diff; review can assess the subject without claiming automation was updated.
  - A gate deliberately enforces only a machine-checkable subset of broader advisory style, so full parity is not an established requirement.
  - When the project-specific convention is unavailable, a generic external format must not be substituted as the exact required syntax.
- Taste dimensions: `human_tool_alignment`, `metadata_consistency`, `evidence_calibration`
- Source intents: `hgcc-plugin:62760:bbcd7934_f148acf9`
- Related cards: `HG-EXP-09951C56FEE66980`
