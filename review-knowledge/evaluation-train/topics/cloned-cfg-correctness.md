# cloned_cfg_correctness

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-030D9E1155FCB3DA` - Prove unmatched-successor cardinality

- Lifecycle: `active`; kind: `review_question`; generality: `subsystem`; enforcement: `Correctness-level challenge; require proof or exhaustive handling when the diff does not enforce the bound, while recognizing that the historical review accepted an explanatory response.`.
- Judgment: When reconstruction stores only one unmatched successor, prove and enforce that at most one can exist; otherwise process all unmatched successors before converting any remaining edge to fallthrough.
- Reviewer intent: Make the bound on unmatched cloned-CFG successors explicit or handle every unmatched edge before selecting a fallthrough edge.
- Desired quality: An internally consistent cloned CFG in which every successor is deliberately redirected, removed, or retained under a proven invariant.
- Rationale: A loop that overwrites a single saved unmatched edge can leave earlier unmatched edges connected to the wrong graph, and blindly retagging a remaining edge can create invalid control flow. Verification found no exact current-source implementation hit, while the historical explanation was accepted without demonstrating the cardinality bound, so this remains a correctness-level review question rather than a verified current defect.
- Scope: Cloned-CFG reconstruction for recursive prefetching when some successor destinations may lack copied blocks.
- Applies by paths: `gcc/tree-ssa-loop-*.cc`, `gcc/tree-ssa-loop-prefetch.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`, `PHI`, `SSA`
- Applies by keywords: `EDGE_FALLTHRU`, `PHI`, `prefetch`
- Applies by change_kinds: `implementation`
- Checks:
  - For each copied block, enumerate all original successors and classify whether each destination has a corresponding clone.
  - Count unmatched successors before any candidate variable is overwritten and verify an enforced condition or assertion limits the count to one.
  - Exercise zero-, one-, and multiple-unmatched-successor shapes allowed by the transformation and verify every edge is redirected or removed exactly once.
  - Before setting EDGE_FALLTHRU, verify that exactly one valid remaining edge exists and that its other branch flags and PHI relationships are consistent.
  - Run a checking build with CFG and SSA verification on the targeted reconstruction cases.
- Counterexamples:
  - A statically enforced filter plus an assertion proving at most one unmatched successor makes single-candidate storage defensible.
  - No unmatched-edge handling is needed when every successor destination has a valid clone.
  - An implementation that collects and processes every unmatched edge does not need a single-unmatched cardinality invariant.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:65161:3a6d5abf_67519e7d`
- Related cards: `HG-EXP-0C9859F0E4119368`, `HG-EXP-0F934105C0293E19`, `HG-EXP-4DCE46C050BF5382`
