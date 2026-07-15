# heuristic_configuration

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-A7112479B4670E71` - Parameterize both terms of the reviewed promotion gate

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `Strong maintainability request for both terms of this particular gate, not a correctness invariant or a mandate to parameterize every literal in the pass.`.
- Judgment: When retuning this loop type-promotion gate, expose both its absolute-count cutoff and its relative new-count-to-old-count cutoff through configurable parameters rather than leaving either term as an implementation literal.
- Reviewer intent: Make both the absolute cutoff and relative-count cutoff in a retuned loop-promotion gate adjustable without another source edit.
- Desired quality: Both tunable terms of the reviewed gate are configurable for future case-driven adjustment.
- Rationale: The review explicitly anticipated future cases and requested parameterization of both predicate terms so further tuning would not require editing source. The captured diff retunes the absolute cutoff while still showing both terms as literals, so the reported resolution does not demonstrate the implementation. Generic parameter guidance supports the direction but does not establish mandatory ranges, defaults, boundary tests, overflow analysis, or a rule for every threshold in the subsystem.
- Scope: Retuning a loop type-promotion predicate that combines an absolute count cutoff with a relative new-count-to-old-count cutoff encoded as literals.
- Applies by paths: `hcc1/tree-loop-type-promotion.cc`, `**/*type*promotion*.cc`
- Applies by languages: `c++`, `gcc-option`
- Applies by ir: `LOOP`
- Applies by keywords: `old_count`, `new_count`
- Applies by change_kinds: `implementation`, `option`
- Checks:
  - In a retune of the loop type-promotion predicate, identify the absolute-count comparison and the relative new-count-to-old-count comparison addressed by the review.
  - Trace both reviewed terms to configurable values in the patch; parameterizing only the changed absolute cutoff leaves the stated request incomplete.
  - Inspect the actual patch-set definitions and uses rather than treating a closure acknowledgement as proof that parameterization was implemented.
- Counterexamples:
  - Nearby fixed type widths that determine supported representations are not among the two tuning terms identified by this review.
  - An unrelated threshold in the same function does not inherit a parameterization requirement from this single reviewed gate.
  - A constant that defines legality or representation rather than adjustable policy should not be made configurable solely by analogy.
- Taste dimensions: `tunable_heuristics`, `evidence_discipline`
- Source intents: `hgcc-plugin:64836:87adeaad_2d5c6e6f`
- Related cards: `HG-EXP-405760617EA0C6AB`, `HG-EXP-6FEC0BF52BFCF8D2`, `HG-EXP-ADD5C3945F2D6441`, `HG-EXP-B71F1A2C1C24D207`
