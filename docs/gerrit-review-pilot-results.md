# Gerrit-Grounded Review Pilot Results

## Outcome

The pilot is positive but is not a rollout decision. On two blind Gerrit
changes, the treatment found three additional historical reviewer concerns out
of 19 roots (`+15.8` recall points) while both independent adjudicators judged
all eight baseline and all eleven treatment findings supported and actionable.
The sample is still below the predeclared minimum of 12 Hygon tasks and 40
behavioral roots.

## Real Development Tasks

Two out-of-corpus `hgcc-plugin` changes were developed before review and then
exported as sealed two-commit repositories. Baseline and treatment used the
same `gpt-5.6-sol` model, `max` effort, diff, timeout, and fresh-session setup.

The genscev `auto_vec` change produced no findings in either arm. This is useful
negative evidence: loading eight experiences and enforcing the context footer
did not create a spurious review comment.

The POEV overflow change produced one supported baseline finding and two
supported treatment findings. Both arms found that the new bailout stopped
analysis of all later loops in the function. The treatment additionally found
that `-fdump-tree-loop-matrix-exp` cannot request a plugin-registered dump;
neighboring matrix-exp tests confirm that `-fdump-tree-all` is required. Both
issues were fixed, the regression was extended to prove later-loop processing,
and the `hcc1plugin` target rebuilt successfully.

## Interpretation

The participating Gerrit replay improved from `1/4` to `3/4`, but it is a
contaminated diagnostic because those cases contributed to experience
formation. The blind replay and real development tasks provide the useful
generalization evidence. Together they show that the context changes review
behavior toward real reviewer concerns without yet showing an unsupported-
finding increase.

The next decision point is statistical, not architectural: expand the sealed
blind cohort to the policy minimum and run the same protocol without changing
the knowledge snapshot, retrieval code, prompt, model, or budget. The machine-
readable evidence and exact run digests are in
`review-data/evaluation/pilot-results.json`.
