# prefetch_profitability

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-0C9859F0E4119368` - Does fallback preserve prefetch control dependence?

- Lifecycle: `active`; kind: `review_question`; generality: `subsystem`; enforcement: `Advisory performance-risk question; the observed review accepted deferring branch-aware restrictions.`.
- Judgment: Before moving a prefetch to a predecessor, establish that the replacement point preserves the relevant execution conditions; if the move crosses a branch, bound, justify, or decline the added speculation.
- Reviewer intent: Determine whether predecessor fallback makes a path-conditional prefetch execute on paths where it was previously absent.
- Desired quality: Legal prefetch placement that does not introduce unjustified speculative execution on unrelated paths.
- Rationale: A block with one predecessor can still have a predecessor with several successors, so moving the prefetch there may execute it on paths that never reach the original point and consume execution or cache resources. No exact current-source API was found for the downstream behavior, and the historical review accepted deferring mitigation, so this is an advisory profitability question rather than a correctness invariant.
- Scope: Recursive-prefetch fallback that walks to predecessors when the current conditional-only block cannot be used as an insertion point.
- Applies by paths: `gcc/tree-ssa-loop-*.cc`, `gcc/tree-ssa-loop-prefetch.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`, `SSA`
- Applies by keywords: `EDGE_FALLTHRU`, `prefetch`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every predecessor step in the fallback search and record the predecessor's successor count and edge conditions.
  - Compare the execution condition at the original and replacement insertion points; flag a replacement that executes on an additional successor path.
  - Run or add a CFG-shaped test with a branching predecessor and verify whether the generated prefetch appears on unrelated paths.
  - If speculation is retained, record cost-model or benchmark evidence that covers the additional executions.
- Counterexamples:
  - A predecessor with one successor that dominates the original point can be control-equivalent for this purpose.
  - Cross-branch placement may be defensible when an existing cost model explicitly accounts for the added executions and measurements support it.
  - A legality-preserving fallback need not be rejected solely because no profitability improvement has yet been demonstrated when the review explicitly accepts deferred tuning.
- Taste dimensions: `explicit_invariants`, `performance_cost_awareness`, `local_consistency`
- Source intents: `hgcc:65161:255ef24d_51753291`
- Related cards: `HG-EXP-030D9E1155FCB3DA`, `HG-EXP-8B277D6509845B77`

## `HG-EXP-8B277D6509845B77` - Could predecessor fallback alter prefetch timing?

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Non-blocking performance question; the evidence supports discussion or optional validation, not a required cap, benchmark, or rejection.`.
- Judgment: When a loop-prefetch insertion fallback can walk through multiple predecessors, ask whether the added displacement could affect prefetch effectiveness. The evidence does not establish a mandatory depth limit, benchmark, or reason to reject the walk.
- Reviewer intent: Surface a possible performance consequence when an insertion-legality fallback moves a loop prefetch earlier through a predecessor chain.
- Desired quality: A legal prefetch insertion fallback whose possible effect on prefetch effectiveness is considered without presuming a required mitigation.
- Rationale: The reviewed fallback can traverse successive predecessors, and the reviewer asked whether moving too far could affect prefetch effectiveness. The implementation was accepted with restrictions deferred. No source establishes a cache-displacement mechanism or required bound, and the current-source record is only a no-exact-hit limitation.
- Scope: Patches that add or extend a multi-step predecessor walk used as a fallback for loop-prefetch insertion placement.
- Applies by paths: `gcc/tree-ssa-loop-prefetch*.cc`, `gcc/tree-ssa-loop-prefetch.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`
- Applies by keywords: `BUILT_IN_PREFETCH`, `single_pred`, `single_pred_p`, `GIMPLE_COND`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the fallback in the new diff and determine whether one trigger can move the insertion point through more than one predecessor.
  - Use the pass dump or a focused CFG example to compare the ordinary and fallback insertion points.
  - If the patch claims unchanged or improved prefetch effectiveness, check whether its supplied measurement or model covers the fallback CFG; otherwise record the concern as an open performance question.
- Counterexamples:
  - A change that refines insertion legality without changing the prefetch insertion point has no displacement to review.
  - An explicit step limit is not itself evidence of useful prefetch timing, and this lesson does not justify requiring a universal limit.
- Taste dimensions: `performance_cost_awareness`, `review_proportionality`
- Source intents: `hgcc:65161:255ef24d_51753291`
- Related cards: `HG-EXP-0C9859F0E4119368`
