# correctness_coverage

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-87FE39DF631460D7` - Check Pointer-Valued Call Results in Alias Propagation

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory correctness verification; request code-level evidence and, only if the supported call-return flow is uncovered, a correction. The source establishes neither blocking severity nor a testing policy.`.
- Judgment: For a pointer-valued GIMPLE call with a left-hand side, inspect whether the alias walker propagates a returned alias of a tracked pointer argument to that receiving value; a routing claim alone does not establish the state update.
- Reviewer intent: Ask whether a tracked pointer argument returned by a call causes the call's pointer-valued result to enter the alias state.
- Desired quality: Alias analysis that accounts for the supported call-return shape or provides code-level evidence that an existing result path already does so.
- Rationale: The review raised a concrete call-return flow that assignment-only handling might miss. A reply said calls with a left-hand side route to an existing result branch, but that branch is outside the supplied code window and no alias-state mutation is shown. The evidence therefore supports a conditional coverage question, not proof of existing coverage, a duplicate-processing concern, or a mandate to reuse a particular abstraction.
- Scope: Alias-walker diffs that process pointer-valued GIMPLE call results in SSA and may need to carry an alias from a tracked pointer argument to the call's receiving value.
- Applies by paths: `plugin/hcc1/ipa-alias-walker.cc`, `plugin/hcc1/*alias*walker*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`, `IPA`
- Applies by keywords: `GIMPLE_CALL`, `gimple_call_result`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the walker's handling of GIMPLE call statements with a left-hand side and inspect the guards that select its result path.
  - Trace the supported shape in which a callee returns a tracked pointer argument and determine whether the receiving SSA value is added to the corresponding alias state.
  - When coverage is attributed to an existing branch, inspect the branch's actual state update in the review context instead of inferring it from its name or dispatch path.
- Counterexamples:
  - A call without a left-hand side or with a nonpointer result does not present this specific returned-pointer flow.
  - A pointer result known not to alias a tracked argument should not enter the alias state merely because it came from a call.
  - If the visible existing result handler already performs the required update for this call shape, the question is satisfied and no additional branch follows from this lesson.
- Taste dimensions: `edge_case_coverage`, `evidence_before_change`
- Source intents: `hgcc:60121:e4f274c2_23721b9a`
- Related cards: `HG-EXP-761AA68708B2CDCE`, `HG-EXP-8CE06E97660FE744`
