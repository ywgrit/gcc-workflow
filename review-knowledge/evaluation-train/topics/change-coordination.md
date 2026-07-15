# change_coordination

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-FCDD7452FE8FA010` - Ask whether a repository move has companion source and build work

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory coordination clarification. Do not block solely because no companion identifier, dependency metadata, landing-order analysis, or proof of the final repository state is supplied.`.
- Judgment: When a change appears to cover one side of moving plugin work between repositories, ask whether separate work is expected to move the plugin source and build integration out of the previous repository.
- Reviewer intent: Surface whether a one-sided plugin repository move has companion work for the previous repository's source and build integration.
- Desired quality: The coordination scope of a plugin repository move is explicit without treating unshown companion work as completed.
- Rationale: A destination-facing change may not show what will happen to the previous repository's source and build responsibilities. Asking about companion work exposes that scope boundary, but neither the question nor a coordination reply establishes a companion change, duplicate active copies, landing order, or completed removal.
- Scope: Commit-message, build, or implementation changes presented as one side of moving plugin work between repositories when treatment of the previous repository's plugin source and build integration is outside the diff.
- Applies by paths: `/COMMIT_MSG`, `**/plugin/**`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `plugin`
- Applies by change_kinds: `commit_message`, `build`, `implementation`
- Checks:
  - Read the subject, commit message, and changed files to determine whether the change is presented as one side of moving a plugin between repositories.
  - Check whether the diff itself addresses the previous repository's plugin source and build integration; if it does not, ask whether separate work is planned for that side of the move.
  - Treat a reply only as the coordination information it actually supplies; inspect companion work if it is provided, but do not infer its identity, contents, ordering, or completion when it is not shown.
- Counterexamples:
  - A plugin change confined to one repository that does not alter or claim to alter repository ownership does not imply companion migration work.
  - The reviewed diff already includes the previous repository's source and build changes, making a question about an unshown companion patch redundant.
- Taste dimensions: `migration_scope`, `coordination_clarity`
- Source intents: `hgcc-plugin:62760:a355a69a_0f87e1d2`
- Related cards: `HG-EXP-A0AEDAEE2772EB4D`, `HG-EXP-F0042FBB1AAE9A17`
