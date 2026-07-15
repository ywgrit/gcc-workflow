# graph_boundary_correctness

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-BD5A3ADA96BD7325` - Distinguish Incoming Component Edges from Internal Edges

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required correctness guard when the operation is boundary-specific`.
- Judgment: When a graph transformation is defined for edges entering a selected strongly connected component, test both endpoints: the destination must belong to the component and the source must not, unless internal edges are intentionally part of the operation.
- Reviewer intent: Restrict boundary-specific transformation work to edges whose destination is inside the selected component and whose source is outside it.
- Desired quality: Correct component-boundary classification without treating internal dependencies as incoming transitions.
- Rationale: A destination-only test admits internal edges and can apply buffering or other boundary work where its external-source assumption is false, causing redundant or incorrect transformation. The authoritative material supports explicit CFG and transformation invariants, but the frozen source search found no exact API hit and does not establish a current occurrence or the historical resolution.
- Scope: RDG or SCC traversals in loop transformations that perform buffering or partition work only on component-entry edges.
- Applies by paths: `gcc/tree-loop-distribution.cc`, `gcc/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`, `SSA`
- Applies by keywords: `scc`, `SCC`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - For each processed edge, compute or inspect the source and destination component identifiers and verify the exact boundary predicate expected by the transformation.
  - Construct a focused graph containing outside-to-inside, inside-to-inside, and inside-to-outside edges and assert that only the intended class receives boundary processing.
  - Trace any temporary-buffer or partition action performed after the filter and verify that its assumptions remain valid for every admitted edge.
  - If an earlier iterator or invariant allegedly excludes internal edges, verify that property on every path and make it executable with an assertion or focused test before treating a second guard as redundant.
- Counterexamples:
  - The operation deliberately processes all edges whose destination is in the component, including internal edges, and its contract and tests say so.
  - A verified upstream iterator can only yield cross-component edges and that restriction is enforced independently of the local destination test.
- Taste dimensions: `explicit_graph_boundaries`, `explicit_invariants`, `transformation_legality`
- Source intents: `hgcc:62809:5fe5bb1c_03c5141e`
- Related cards: `HG-EXP-06B31A2AD33600A9`, `HG-EXP-322827282F2E51BC`, `HG-EXP-B1CF06BC89E91DF8`
