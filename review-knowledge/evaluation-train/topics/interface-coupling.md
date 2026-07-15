# interface_coupling

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-F8AAF05F18DF597B` - Eliminate Pass-Through Exit Records at a Known Merge

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Recommended structural simplification after proving that the collection is pass-through bookkeeping and that the destination PHI and incoming edges are available.`.
- Judgment: When a family of result-producing helpers only appends producer/value pairs for later insertion into one already available merge PHI, add each value at its producer and remove the pass-through collection and its dependent parameters.
- Reviewer intent: Eliminate transient producer/result records and dependent helper parameters when each producer can add its result directly to a known merge PHI.
- Desired quality: Smaller helper interfaces with merge bookkeeping performed where the result, producer block, and destination PHI are already available.
- Rationale: The supplied helper creates a comparison result and its edge, then appends the producer block and result to a temporary exit collection. The review observes that direct PHI insertion would avoid threading that collection through multiple comparison helpers. This supports interface simplification and elimination of pass-through state; it does not establish an existing edge-mismatch defect or show the completed refactor. The cited SSA material explains PHI merging and verification, but the frozen source search found no exact implementation hit for this specialization pattern.
- Scope: Families of memory-comparison specialization helpers that collect producer/result pairs solely for later insertion into one known merge PHI.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `PHI`, `SSA`
- Applies by keywords: `memcmp_exit`
- Applies by change_kinds: `implementation`
- Checks:
  - Find the exit-record type and collection, then enumerate every helper that appends to it, consumes it, or merely forwards it through a signature.
  - For each producer, verify that the produced value, its final incoming edge, and the intended merge PHI are all available before replacing deferred collection with local insertion.
  - Compare the merge PHI's incoming values and edges before and after the refactor for every result-producing branch; use the applicable SSA verifier or IR dump to confirm preservation.
  - After local insertion, search all helper declarations, definitions, and call sites and remove only collection parameters that have no remaining ordering, filtering, or multi-consumer purpose.
- Counterexamples:
  - Keep deferred records when the merge PHI is created only after all producers are known or when producer edges are still provisional.
  - A collection remains justified when it performs ordering, deduplication, filtering, or distribution to multiple merge destinations.
  - Do not force local insertion when a producer lacks the destination PHI or stable incoming edge and exposing them would merely replace one pass-through dependency with another.
- Taste dimensions: `interface_minimality`, `locality`, `transient_state_elimination`
- Source intents: `hgcc-plugin:63281:becade8c_1cbb39cc`
- Related cards: `HG-EXP-33EB2BFB975DB5E3`
