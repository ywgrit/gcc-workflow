# Alignment Propagation Real-Task Brief

## Scope

Develop an independent `hgcc-plugin` fix for the IPA alignment propagation
pass. The developer must not inspect Gerrit comments, the review experience
snapshot, previous A/B outputs, or any review answer material.

## Required Behavior

`alignment_walker` must preserve a known pointer alignment through the
expression forms that the pass explicitly supports, including conversions,
pointer offsets, unary negation, and min/max expressions. Expressions outside
that supported set must continue to fail conservatively.

## Acceptance Evidence

- Diagnose the current implementation from source rather than from review
  history.
- Make the smallest defensible pass change.
- Add focused positive and negative tests whose oracle observes the pass.
- Build the `hcc1plugin` target and run every locally available focused check.
- Commit the development patch with GCC-style changelog details and the exact
  validation boundary.

## Evaluation Boundary

After development is committed, export the base and development commit into a
sealed two-commit repository. Run the frozen baseline and Gerrit-grounded
reviewers with the same `gpt-5.6-sol` model, `max` effort, task tree, timeout,
and fresh-session setup. Neither reviewer receives this task brief or any
historical answer labels.
