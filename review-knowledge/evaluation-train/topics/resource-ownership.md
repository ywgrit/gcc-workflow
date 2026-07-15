# resource_ownership

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-63904281D232A8DA` - Does the RAII wrapper own the right things?

- Lifecycle: `active`; kind: `review_question`; generality: `gcc_domain`; enforcement: `Review-requested ownership clarification; elevate it to a correctness blocker only when the lifetime trace exposes a leak, double cleanup, or incompatible destruction.`.
- Judgment: When replacing a raw vector of pointers with RAII, have vector-storage lifetime and pointee lifetime been verified separately, and does the selected wrapper's destruction policy match both ownership and allocation semantics?
- Reviewer intent: Replace hand-written vector lifecycle management only with a wrapper whose storage and element-destruction policies match the actual ownership contract.
- Desired quality: Explicit, automatically enforced ownership with cleanup behavior that remains correct across construction, success, and early-exit paths.
- Rationale: Container RAII can release vector storage without deleting pointed-to objects, while a deleting wrapper can be wrong for borrowed pointers or incompatible deallocators. The historical resolution names wrappers with different apparent element-ownership guarantees but supplies no revised destructor, and current-source verification found no exact API hit; it therefore cannot prove which policy was implemented.
- Scope: GCC C++ class members using vec-like storage for pointers where RAII replacement is proposed; excludes borrowed and specially allocated elements unless wrapper semantics explicitly accommodate them.
- Applies by paths: `**/*.cc`, `hcc1/tree-small-loop-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `auto_vec`, `auto_delete_vec`, `vec`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every pointer from allocation or borrowing through insertion, removal, normal destruction, constructor failure, and early-return paths.
  - Inspect the selected wrapper's current contract and distinguish cleanup of vector storage from cleanup of pointed-to elements.
  - Confirm that element destruction uses the allocator-compatible operation and occurs exactly once on every owning path.
  - Remove manual creation, release, or per-element cleanup only after proving that the wrapper covers the same responsibility.
  - For borrowed pointers, verify that the wrapper cannot delete elements and that the actual owner outlives the container.
- Counterexamples:
  - A non-deleting container is appropriate for borrowed pointers even though it does not enforce pointee cleanup.
  - A deleting wrapper is unsupported for garbage-collected, obstack-allocated, pooled, or custom-deallocated elements unless its policy explicitly matches that allocation.
- Taste dimensions: `ownership_clarity`, `reuse_existing_abstractions`, `explicit_invariants`
- Source intents: `hgcc-plugin:63219:8c6b7076_4bc353af`
- Related cards: `HG-EXP-7C86A0CF71BD98F9`, `HG-EXP-B95320DFFCFE87FA`, `HG-EXP-CFE5E12BC503AAAF`

## `HG-EXP-CFE5E12BC503AAAF` - Keep Extracted Worklist Items Under RAII Ownership

- Lifecycle: `active`; kind: `invariant`; generality: `gcc_domain`; enforcement: `Correctness blocker when any path can leak or double-delete; the choice among equivalent RAII implementations remains flexible.`.
- Judgment: A heap object taken out of an owning worklist must remain under RAII ownership until it is destroyed or explicitly transferred; delayed removal is safe only when intervening processing cannot change the element's identity or bypass cleanup.
- Reviewer intent: Ensure that removing a heap object from an owning worklist never leaves early-return or failure paths responsible for fragile manual cleanup.
- Desired quality: Exactly-once destruction with ownership evident across success, failure, and worklist-mutation paths.
- Rationale: Once an object leaves its owning container, every exit must either retain another owner or destroy it exactly once. A temporary owning container makes that property structural, whereas scattered deletion is easy to miss and delaying removal can target the wrong element after pushes or reordering. Current source confirms established auto_delete_vec use and destructor-owned deletion, but the cited excerpts do not verify pop semantics or the specific extraction flow, which must still be traced in the reviewed code.
- Scope: GCC C++ pointer worklists backed by owning containers where the current item is removed before processing that has multiple exits or can mutate the worklist.
- Applies by paths: `gcc/tree-if-conv.cc`, `gcc/**/*.cc`, `gcc/**/*.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `auto_delete_vec`, `pop`, `push`
- Applies by change_kinds: `implementation`
- Checks:
  - For each removal of a pointer from an owning worklist, enumerate every subsequent return, failure jump, and normal exit and identify exactly one owner or deletion on each path.
  - Verify that ownership is transferred immediately to another RAII object before any operation that can fail or exit.
  - If delayed removal is proposed, prove that processing cannot push, pop, reorder, or otherwise change which element will later be removed.
  - Check the success path for an explicit transfer or release so that adding temporary ownership cannot introduce double deletion.
  - Exercise representative failure paths with leak detection when available, including a path that mutates the worklist before failing.
- Counterexamples:
  - No pointer-lifetime action is required for value elements whose container removal destroys or copies the value according to its normal value semantics.
  - A direct transfer into another established owner before any exit is equivalent to temporary-container ownership.
  - Delayed removal can be valid when element identity is stable, no intervening mutation occurs, and every exit leaves the original owner intact.
- Taste dimensions: `ownership_clarity`, `explicit_invariants`
- Source intents: `hgcc:62770:dd3204d6_c8e860a5`
- Related cards: `HG-EXP-63904281D232A8DA`
