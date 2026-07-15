# defensive_ir_inspection

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-D5A7996EE8FC396D` - Review Fixed-Index GIMPLE Arguments for an Arity Guard

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory defensive-review question matching the historical nit; request a guard or explanation only when the count is not evident, and do not claim a concrete failure without separate evidence.`.
- Judgment: When changed GIMPLE-matching code reads a fixed call-argument index without an evident count check, ask whether every accepted call has that argument and request a guard or local justification if the diff does not establish it.
- Reviewer intent: Prompt a defensive argument-count check before a fixed GIMPLE call argument is read when the surrounding matcher does not show that the argument exists.
- Desired quality: Fixed-index GIMPLE call inspection whose arity assumption is visible in the changed control flow or explicitly justified.
- Rationale: In the reviewed patch shape, callee-name matching led directly to reading argument zero, and the reviewer requested an argument-count check as a low-priority precaution. The supplied usage excerpts show count-aware patterns but do not establish a formal accessor precondition or any particular failure from a shorter call.
- Scope: C++ GIMPLE call matchers that add or modify a fixed-index gimple_call_arg read after callee or shape matching, with no count proof visible in the reviewed context.
- Applies by paths: `**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `gimple_call_arg`, `gimple_call_num_args`
- Applies by change_kinds: `implementation`
- Checks:
  - Find each fixed-index gimple_call_arg added or modified by the diff and record the largest index read.
  - Trace every path that reaches each read and identify a preceding gimple_call_num_args comparison, a count-bounded loop, or another visible control-flow condition that establishes the required count.
  - Where the count is not established in the supplied context, ask for a guard or explanation; keep the finding advisory unless the patch demonstrates that a shorter call can reach the read.
- Counterexamples:
  - An access indexed by a loop variable whose loop condition is bounded by gimple_call_num_args already has a visible count check.
  - A dominating branch that compares gimple_call_num_args with the required count makes a duplicate guard unnecessary.
- Taste dimensions: `explicit_invariants`, `defensive_ir_access`
- Source intents: `hgcc-plugin:63925:663b8179_a614a034`
- Related cards: `HG-EXP-4D3DF93F486053BA`, `HG-EXP-68FC925A7BFDCC11`, `HG-EXP-8DF607A9006940A7`, `HG-EXP-F5B40EDBC84CAD13`
