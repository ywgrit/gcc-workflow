# code_clarity

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-B21BB1FAE566DE8F` - Explain nonobvious exits after destructive loop cleanup

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Require an explanatory clarification for this evidenced nonobvious control-flow shape; do not infer a requirement to add or alter the guard or to add a regression.`.
- Judgment: When loop-copying code performs CFG cleanup and then stops because a runtime-assumption path may have removed the retained original loop, explain that causal relationship in the changed routine.
- Reviewer intent: Keep an assumption-dependent post-cleanup exit from being mistaken for redundant code by explaining why the retained original loop may no longer be usable.
- Desired quality: A discoverable and accurate rationale for safety-sensitive control flow around loop copying and CFG cleanup.
- Rationale: The discussion supports documenting that an assumption outcome can allow cleanup to remove the original loop while retaining its copy, making subsequent processing inappropriate. It does not support mandating a new guard, a particular validity marker or comment location, or a checking regression. The current-source records mention general CFG cleanup effects but do not verify this specific loop-deletion path.
- Scope: Loop-copying or versioning routines that retain an original loop across CFG cleanup under runtime assumptions and contain an otherwise opaque post-cleanup exit. Available verification does not establish a general loop-deletion contract for CFG cleanup.
- Applies by paths: `gcc/tree-ssa-loop-manip.cc`, `gcc/tree-ssa-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`
- Applies by keywords: `cleanup_tree_cfg`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - In the changed loop transformation, locate any exit after CFG cleanup and determine whether the surrounding explanation makes the assumption-dependent loss of the retained loop and the reason for stopping understandable.
  - Compare the explanation with the local control-flow sequence shown by the diff, and request causal clarification if it only restates the condition.
  - Accept any discoverable wording or placement that accurately conveys the supported reason; do not impose a particular marker, guard form, or test requirement from this lesson.
- Counterexamples:
  - All relevant cleanup paths preserve the retained original loop, so an assumption-dependent deletion explanation would be unsupported.
  - Existing surrounding documentation already explains why cleanup can invalidate the retained loop and why processing stops, making another comment redundant.
  - The post-cleanup exit protects a different condition unrelated to loop copying or retained-loop invalidation and needs its own rationale.
- Taste dimensions: `explicit_invariants`, `documentation_completeness`
- Source intents: `hgcc:60324:04907a67_ca16a752`
- Related cards: `HG-EXP-3854A222DF37EFB0`, `HG-EXP-613CC1C445738116`
