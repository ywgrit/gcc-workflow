# performance_heuristic_placement

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-05F23406EFE247F8` - Justify branch-heuristic placement by measured reach

- Lifecycle: `active`; kind: `case_lesson`; generality: `subsystem`; enforcement: `Motivation, measured impact, regression coverage, and a reasoned scope comparison are acceptance-critical; implementing the alternative backend experiment is optional when those adequately support the chosen placement.`.
- Judgment: For a target- or workload-motivated adjustment to generic branch-expansion logic, require measured benefit and a reasoned scope comparison with target branch-cost tuning; do not require implementing and benchmarking both placements when the chosen control point is already adequately justified.
- Reviewer intent: Require motivation, benchmark magnitude, regression coverage, and a reasoned comparison with target branch-cost tuning before accepting the chosen control point, while leaving a second implementation experiment optional when the local choice is adequately justified.
- Desired quality: A branch-performance heuristic placed at a control point whose behavioral reach is supported by measurements and the intended optimization decision.
- Rationale: The thread accepted the local threshold change after the author explained the affected expansion decision, reported benchmark and regression evidence, and argued that changing the backend cost would affect more decisions. The reviewer left the backend experiment as an optional follow-up. Supplied current-source records locate the generic comparison and backend BRANCH_COST uses but do not enumerate all consumers or validate either placement.
- Scope: Placement decisions between generic branch-expansion conditions and backend branch-cost controls for architecture- or workload-motivated performance tuning.
- Applies by paths: `gcc/cfgexpand.cc`, `gcc/cfg*.cc`, `gcc/config/**/*.cc`, `gcc/config/**/*.h`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `TARGET`
- Applies by keywords: `BRANCH_COST`, `branch_cost`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the changed condition far enough to identify the specific branch-expansion decision it controls and the behavior the patch intends to preserve.
  - Ask for the motivating workload, measured effect, and relevant regression coverage for the chosen heuristic change.
  - Inspect enough relevant uses of the local threshold and backend branch cost to substantiate the claimed difference in behavioral reach; an exhaustive consumer inventory is not required by this lesson.
  - Treat an experiment at the alternative backend control point as optional when the chosen local placement already has adequate scope and measurement support.
- Counterexamples:
  - Backend placement is appropriate when the intended policy applies to its broader set of consumers and measurements support that reach.
  - A target-neutral correctness fix is not governed by this performance-heuristic placement lesson.
  - Do not waive further investigation when the supplied explanation and measurements fail to establish either the intended effect or the relative scope of the proposed control point.
- Taste dimensions: `evidence_for_cost_decisions`, `scope_control`
- Source intents: `hgcc:62539:344300d2_ca7f4834`
- Related cards: `HG-EXP-2CF12BE356BE9B12`, `HG-EXP-A047CB20B000D5B9`, `HG-EXP-A2F52DAA8456A03A`
