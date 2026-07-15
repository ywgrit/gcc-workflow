# control_flow_correctness

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-525965FC4E45C107` - Keep retained impossible branches non-fallthrough

- Lifecycle: `conflicted`; kind: `invariant`; generality: `gcc_domain`; enforcement: `Required when an impossible branch remains; not applicable when the branch is removed or the state is handled as recoverable.`.
- Judgment: When a retained branch represents a semantically impossible state, terminate it with gcc_unreachable() rather than using gcc_assert(0) as its sole body. If the branch is removed, review the resulting control flow instead of retaining a terminal marker mechanically.
- Reviewer intent: Ensure that a branch deemed impossible cannot fall through when checking assertions are disabled.
- Desired quality: Impossible control-flow paths remain explicit and non-returning across checking and non-checking builds.
- Rationale: A checking assertion is diagnostic but does not by itself encode a non-fallthrough edge in a non-checking build. Allowing an impossible arm to continue can expose later code to a state for which it has no usable value. The reported deletion in the source thread neither proves why the path was redundant nor shows the final control-flow shape, so deletion is an alternative only when the visible revision safely removes the path.
- Scope: Retained GCC C++ conditional arms that denote semantically impossible alternatives and use a checking-only assertion as their sole action; excludes recoverable cases and paths removed by the visible revision.
- Applies by paths: `gcc/*.cc`, `gcc/**/*.cc`, `gcc/tree-ssa-loop-manip.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `gcc_assert`, `gcc_unreachable`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect modified conditional arms containing gcc_assert(0) and determine what executes after the assertion when checking is disabled.
  - Use the surrounding contract and control flow to classify the arm as impossible, recoverable, or a valid negative case.
  - If an impossible arm remains, verify that gcc_unreachable() terminates it and that no required cleanup, diagnostic, or recovery was omitted.
  - If the author removes the arm instead, inspect the revised diff to confirm that the condition and unsafe fallthrough are actually gone or otherwise handled; do not infer a dominating proof from the review reply.
- Counterexamples:
  - A recoverable failure requires explicit error handling, cleanup, or a normal result rather than gcc_unreachable().
  - A predicate assertion used as a checking-time invariant, but not as the sole terminator of an impossible branch, is not automatically a candidate for replacement.
  - A revision that visibly removes the impossible arm does not need an unreachable marker for that deleted path.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:62594:f8431213_1125b4f4`
- Related cards: `HG-EXP-26D142CF35EA666C`, `HG-EXP-3A31356F9C469F4D`, `HG-EXP-478D9C2E70D4D48A`, `HG-EXP-6D8E34C4DBA8D75F`, `HG-EXP-6ED99B312B6819F3`, `HG-EXP-714D9618AB3855BC`, `HG-EXP-8DE91BB2AD94B8B7`
- Conflicting cards: `HG-EXP-2AF873D82EFFBDA6`

## `HG-EXP-DBA6B314EC5CA5B8` - Check progress and grouping in fixed-point CFG loops

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Correctness-significant review question limited to progress and statement grouping; it does not establish a general SSA-repair placement or performance rule.`.
- Judgment: For a CFG transform that restarts traversal after a successful mutation, trace the progress flag and braces so the no-change path exits and adjacent follow-up work executes at the intended frequency.
- Reviewer intent: Verify that repeated CFG traversal has an effective progress condition and an unambiguous boundary around the repeated work.
- Desired quality: A readable fixed-point CFG transformation whose progress condition and adjacent statement grouping match its intended control flow.
- Rationale: The review questioned a do-while whose progress flag appeared ineffective and asked whether following statements belonged within the repeated region. The supplied revision initializes, resets, and sets the flag around successful mutation and places the following calls after the loop. This supports checking progress and grouping, but not a general SSA-repair, stale-state, cleanup-cost, or maintenance-frequency rule.
- Scope: Plugin IPA CFG transformations that repeatedly scan blocks, restart after a successful structural change, and use a boolean condition to request another full sweep.
- Applies by paths: `hcc1/ipa-branch-reorder.cc`, `hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`
- Applies by keywords: `cfg_changed`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the progress flag's initialization, per-sweep reset, and assignments, then trace both the successful-mutation and no-change paths to the loop condition.
  - Verify that a successful structural mutation requests another traversal and that the flag is not set when no transformation occurred.
  - Identify the finite-progress argument for repeated successful transformations; ask for justification if the code does not make convergence evident.
  - Read the braces and terminating loop syntax to label each adjacent statement as repeated or post-loop work, then compare that placement with the patch's stated intent.
- Counterexamples:
  - A deliberately single-pass transform does not need a fixed-point progress flag.
  - A worklist or iterator state, rather than a boolean change flag, explicitly controls repetition and termination.
  - Follow-up operations are intentionally required after every sweep and are visibly enclosed in the repeated body; post-convergence placement is not universal.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63087:6f301538_c91ca95f`
- Related cards: `HG-EXP-219D010980A0F8A5`, `HG-EXP-A9F73AF6D0F03D0A`
