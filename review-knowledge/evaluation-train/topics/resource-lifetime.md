# resource_lifetime

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-5524E1FD1FBB9765` - Close operation-scoped container lifetimes

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Treat a demonstrated unbounded operation-scoped allocation as a corrective defect; accept another ownership strategy only when all exits and the API lifetime contract are accounted for.`.
- Judgment: For a manually allocated container whose ownership and lifetime are confined to one pass operation, provide deterministic cleanup on every completion path or use an established RAII owner with matching semantics.
- Reviewer intent: Make ownership of a manually allocated pass container explicit and release it on every path after its operation finishes.
- Desired quality: Bounded memory use and unambiguous ownership during repeated compiler-pass execution.
- Rationale: Leaving an operation-scoped container allocated can accumulate memory across pass invocations and leave a stale owning pointer. Verification found no exact current-source API hit for the historical object, so this card does not assert that the same allocation exists upstream; authoritative guidance supports tracing ownership and following the current allocation contract rather than applying blanket \`new\` and \`delete\` rules.
- Scope: Manually allocated associative containers in plugin pass code whose documented lifetime ends with one transformation operation. It does not determine ownership of elements stored in the container.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `new`, `delete`, `hash_map`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate each allocation and identify the variable or object that owns the allocated container.
  - Enumerate normal completion, early return, and failure paths from allocation through the end of the operation and verify each transfers or releases ownership exactly once.
  - Check that cleanup cannot leave a reachable stale pointer and that later pass invocations cannot reuse freed state.
  - Run a representative repeated-pass workload under an available leak or allocation checker and compare retained allocations before and after cleanup.
- Counterexamples:
  - Do not add manual deletion for GCC garbage-collected, arena-owned, process-lifetime, or already RAII-managed objects without first following their ownership contract.
  - Destroying a container does not imply ownership of its pointed-to values; deleting those values without separate ownership evidence can be incorrect.
- Taste dimensions: `explicit_invariants`, `ownership_clarity`
- Source intents: `hgcc:60135:29fd335e_23547ef3`
- Related cards: `HG-EXP-62B379DBE35FFBBC`, `HG-EXP-7688B7AD80ADA1FD`, `HG-EXP-80773E776AC54F94`

## `HG-EXP-62B379DBE35FFBBC` - Tear down owning containers and their owned entries

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required_when_manual_ownership_is_established`.
- Judgment: When a temporary analysis container owns separately allocated entries, teardown must reclaim both the entries and the container on every exit path unless an established allocator or RAII owner supplies that lifetime.
- Reviewer intent: Make ownership explicit and ensure temporary analysis state is completely reclaimed on every exit path.
- Desired quality: Temporary graph-analysis state is leak-free, with unambiguous ownership of containers and separately allocated entries.
- Rationale: Destroying only a pointer container need not destroy its pointees, while destroying neither retains the complete working set. Repeated pass execution can amplify even traversal-local leaks.
- Scope: Temporary manually managed graph-analysis state in IPA plugin traversals, especially containers of pointers. Frozen upstream verification found no exact plugin API hit, and the captured follow-up does not demonstrate teardown; authoritative evidence supports lifetime review but does not select a destruction mechanism.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-alias-walker.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `delete`
- Applies by change_kinds: `implementation`
- Checks:
  - List every allocation site, identify the owner established by the relevant API contract, and pair it with its destruction mechanism.
  - Trace normal, early-return, and failure paths to confirm that each owned entry and the container are reclaimed exactly once.
  - Run the focused pass workload under an available leak detector or sanitizer, including repeated execution and an early-return case.
- Counterexamples:
  - The container stores borrowed pointers whose owners outlive the traversal.
  - Entries are managed by RAII, garbage collection, or an arena whose documented lifetime already covers the entire working set.
- Taste dimensions: `ownership_clarity`, `failure_path_completeness`
- Source intents: `hgcc:60121:9ecfbd86_5952d8d3`
- Related cards: `HG-EXP-5524E1FD1FBB9765`, `HG-EXP-7688B7AD80ADA1FD`, `HG-EXP-80773E776AC54F94`, `HG-EXP-C95E989B7D141F1F`, `HG-EXP-DD88F4A7BDC64693`

## `HG-EXP-7688B7AD80ADA1FD` - Give traversal scratch state path-complete cleanup

- Lifecycle: `active`; kind: `invariant`; generality: `subsystem`; enforcement: `required`.
- Judgment: Locally owned heap-allocated traversal state must be released on every success, early-return, and failure path, or placed under automatic ownership that guarantees equivalent cleanup.
- Reviewer intent: Prevent repeated or recursive analysis from accumulating locally owned heap storage by making ownership and cleanup complete on every exit path.
- Desired quality: Leak-free traversal code with explicit ownership and mechanically reliable cleanup.
- Rationale: Two separate review intents identify manually allocated scratch sets in traversal code, including an early-return risk. The authoritative checklist independently requires ownership tracing across all exits and recommends established RAII containers. Frozen current-source verification found no exact project-specific symbol, so it does not establish whether either historical allocation still exists upstream.
- Scope: Manually allocated scratch sets and comparable traversal-owned containers in plugin CFG, IPA, or loop analysis.
- Applies by paths: `plugin/hcc1/**/*.cc`, `plugin/hcc1/ipa-alias-walker.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `IPA`, `LOOP`
- Applies by keywords: `bb_walked`, `hash_set`, `new`
- Applies by change_kinds: `implementation`
- Checks:
  - Pair every manual allocation in the changed traversal with an owner, an ownership-transfer point, or a destruction mechanism.
  - Enumerate normal returns, early returns, and failure exits reachable after allocation and verify cleanup on each path.
  - Prefer a stack object or established RAII owner when its lifetime and container semantics match the traversal; otherwise route all exits through one proven cleanup strategy.
  - Compile the affected plugin and run existing tests that repeatedly exercise the traversal; use an available leak checker when the test environment provides one.
- Counterexamples:
  - Garbage-collected storage, a documented process-lifetime object, or an allocation whose ownership is explicitly transferred does not require local deletion.
  - Adding manual deletion to a container already governed by automatic ownership would create double cleanup rather than fix a leak.
- Taste dimensions: `ownership_clarity`, `resource_discipline`
- Source intents: `hgcc:60121:3288a09f_ab905ea9`, `hgcc:60121:783fb802_e02b9141`
- Related cards: `HG-EXP-07F36DD07BF06687`, `HG-EXP-5524E1FD1FBB9765`, `HG-EXP-62B379DBE35FFBBC`, `HG-EXP-80773E776AC54F94`, `HG-EXP-C95E989B7D141F1F`

## `HG-EXP-80773E776AC54F94` - Close Owned Traversal-Array Lifetimes on Every Exit

- Lifecycle: `active`; kind: `invariant`; generality: `gcc_domain`; enforcement: `Treat a demonstrated missing release or transfer for caller-owned storage as a required resource-correctness fix. When ownership is not established, require contract clarification rather than a speculative release; require removal only when complete tracing also proves the acquisition unnecessary.`.
- Judgment: When the current allocator or API contract makes a temporary traversal array caller-owned, every post-acquisition path must reach one contract-matching release or explicit ownership transfer after the array's final semantic use. If complete use and contract tracing shows that both the result and the acquisition are unnecessary, remove the acquisition instead.
- Reviewer intent: Prevent compiler-pass leaks and fragile cleanup by making ownership of temporary traversal arrays explicit, completing their lifetime on every post-acquisition path, and avoiding acquisitions that serve no semantic purpose.
- Desired quality: Contract-correct, auditable lifetime management across normal completion, early returns, failure paths, and loop continues, without unnecessary allocations.
- Rationale: Temporary arrays in compiler passes commonly drive scans, ordering, predicates, or copying, so missing cleanup is not evidence that an acquisition is dead. A release on the fallthrough path does not cover a successful early return, failure return, or loop continue; repeated execution of such paths can accumulate retained storage during compilation. Conversely, an acquisition with no semantic use adds work and a misleading ownership obligation. The supplied current-source excerpts identify traversal helpers but do not establish every ownership contract, so the required remedy depends on the current API or allocator contract.
- Scope: GCC and plugin C++ pass helpers that acquire raw, function- or iteration-lifetime arrays for loop-body, CFG, call-graph, or comparable traversal and contain normal, early-return, or loop-continue exits. The removal branch applies only after full use and helper-contract tracing proves the acquisition unnecessary.
- Applies by paths: `gcc/**/*.cc`, `plugin/**/*.cc`, `hcc1/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `CFG`, `IPA`
- Applies by keywords: `get_loop_body`, `get_loop_body_in_dom_order`, `get_loop_body_in_bfs_order`, `single_pred_before_succ_order`, `XNEWVEC`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect every added or modified raw-array acquisition in the complete changed function, including the current helper or allocator declaration and definition, and classify the result as caller-owned, borrowed, transferred, arena-managed, or automatically managed.
  - Trace the pointer and its aliases through indexing, iteration, calls, copies, stores, and returns to identify its final semantic use and any ownership transfer.
  - Enumerate normal completion, successful and failing early returns, loop continues, and cleanup jumps reachable after acquisition; for caller-owned storage, verify that each path releases or transfers it after final use and that no path releases it twice.
  - If ownership is centralized in a state object or scope-bound wrapper, verify that acquisition and reset occur at the correct iteration or function boundary and that the owner covers every exit without freeing borrowed or transferred storage.
  - If the result is copied, verify that the original caller-owned buffer is released after the copy; if it is never consumed and the acquisition has no required behavior, remove the acquisition and cleanup rather than preserving dead lifetime bookkeeping.
  - When avoiding an allocation by substituting another API, verify that the substitute's preconditions and effects match the changed path.
- Counterexamples:
  - The current contract makes the storage borrowed, static, garbage-collected, or arena-owned, so a caller-side release would be invalid.
  - Ownership is explicitly transferred to an object or matching automatic owner whose lifetime demonstrably covers every relevant exit, so an additional release would duplicate cleanup.
  - An exit occurs before acquisition and therefore has no cleanup obligation for that resource.
  - The array participates in traversal, copying, ordering, or an eligibility predicate; removing it as dead would change behavior, so preserve the work and repair its lifetime.
  - A proposed replacement helper does not satisfy its preconditions on the changed path; retaining the necessary traversal and closing its ownership is the valid remedy.
- Taste dimensions: `ownership_clarity`, `lifecycle_completeness`, `minimality`
- Source intents: `hgcc-plugin:63331:101ff2b8_dba56c2a`, `hgcc-plugin:63331:3f823420_a8093c73`, `hgcc-plugin:63331:fc9894c9_7326c3c5`, `hgcc-plugin:64289:7dc1089a_c7bb2ee5`, `hgcc:59464:d46f7d30_27f54ce8`, `hgcc:59832:14fcec0e_52c5a202`, `hgcc:59832:3e2ceefd_2f0315e3`, `hgcc:59832:8e542225_8abb3c58`, `hgcc:59832:f58deeaa_1324aeff`, `hgcc:60135:e2bd42f1_d2c4eeb4`, `hgcc:60194:d2f3a2a9_6c7b0d2d`, `hgcc:60324:0385d795_7753d9cd`, `hgcc:60324:f1d63769_46285155`, `hgcc:60493:61d11d0d_c3896c25`, `hgcc:61073:d041779e_a2a897c2`, `hgcc:62809:149c9503_2691619c`, `hgcc:62809:556ade67_3be92138`, `hgcc:62809:6c0c73c6_67212235`, `hgcc:62809:b5a3e592_99baf505`
- Related cards: `HG-EXP-14155D6C06C71ABF`, `HG-EXP-1CF00CD9E655F017`, `HG-EXP-44B13CAB6942B3DC`, `HG-EXP-46B0277A6973FF50`, `HG-EXP-4D73A042BEFAB1E7`, `HG-EXP-5524E1FD1FBB9765`, `HG-EXP-62B379DBE35FFBBC`, `HG-EXP-69D30EB9D6E0084B`, `HG-EXP-7688B7AD80ADA1FD`, `HG-EXP-86F5E43628460DD7`, `HG-EXP-875BCD39BF99BD63`, `HG-EXP-980C71BD57760FC1`, `HG-EXP-9C46AE1275993641`, `HG-EXP-AF8BB805EDC23096`, `HG-EXP-B4BCF030BF766F5C`, `HG-EXP-C24457C8D9E74827`, `HG-EXP-C71523A1F92AFBD9`, `HG-EXP-C95E989B7D141F1F`, `HG-EXP-DA16D910EBF7AB1D`

## `HG-EXP-980C71BD57760FC1` - Ask whether shared-lifetime resources need one cleanup owner

- Lifecycle: `active`; kind: `review_question`; generality: `subsystem`; enforcement: `should`.
- Judgment: When several manually managed analysis resources share a lifetime and cross multiple exits, ask whether one owner or an established RAII mechanism can make cleanup complete by construction.
- Reviewer intent: Make cleanup complete by construction across evolving success, failure, and early-return paths while preserving readable ownership boundaries.
- Desired quality: Omission-resistant, maintainable ownership of loop-analysis resources.
- Rationale: Branch-specific release logic is easy to leave incomplete as control flow evolves. Central ownership or RAII can reduce that risk, but aggregation can also obscure responsibilities or lengthen lifetimes. Current loop_info matches refer to generic, unrelated types and do not validate a particular owner, while the recorded resolution does not establish which cleanup design was adopted; the reusable lesson is therefore a review question, not a mandate to add fields to one structure.
- Scope: Loop-analysis routines that acquire several owned resources with a shared lifetime and can exit through multiple paths; excludes borrowed values and resources already covered by suitable independent RAII.
- Applies by paths: `gcc/*loop*.cc`, `gcc/**/*loop*.cc`, `hcc1/*loop*.cc`, `hcc1/**/*loop*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `loop_info`
- Applies by change_kinds: `implementation`
- Checks:
  - Inventory every acquired analysis resource, its owning API contract, its intended lifetime, and its release operation.
  - Enumerate all success, failure, and early-return edges and verify that each owned resource is released exactly once on every edge.
  - Compare a single owner, an established RAII container, and a centralized cleanup block; verify destruction order, lifetime, and readability for the selected design.
  - Exercise each reachable early-exit path under available leak or checking instrumentation, and ensure future exits inherit cleanup automatically where possible.
- Counterexamples:
  - The values are borrowed and must not be released by the enclosing analysis.
  - Each resource is already held by an independent RAII object whose destructor covers every exit.
  - Aggregation would unnecessarily extend lifetimes or couple unrelated resources, while an equally complete centralized cleanup mechanism remains clearer.
  - A generic current-source class with the same name is not evidence that the reviewed resources belong in that class.
- Taste dimensions: `explicit_invariants`, `ownership_clarity`
- Source intents: `hgcc-plugin:63331:4a241487_8cef54e0`
- Related cards: `HG-EXP-18386B9D03934620`, `HG-EXP-7BD99ED389ACBFB9`, `HG-EXP-80773E776AC54F94`, `HG-EXP-BA0E5CD5BD746385`

## `HG-EXP-A40EB3F4E9827B87` - Gate observable logger setup when logging is disabled

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Require the no-effects-while-disabled behavior, while allowing lazy construction, guarded effects, or another demonstrably equivalent implementation.`.
- Judgment: In a logger subsystem with an explicit disabled mode, every disabled path should avoid observable setup such as file creation, output, or effectful resource initialization; eager shared coordination state is acceptable only when it is inert and all effects remain gated.
- Reviewer intent: Ensure that merely reaching shared logger code cannot create output artifacts or initialize effectful resources while logging is disabled.
- Desired quality: A disabled logging mode with no unwanted output, files, or effectful logger initialization.
- Rationale: Guarding message emission alone is insufficient if singleton construction opens an output path or performs setup. Verification found no exact current-source implementation, while the authoritative checklist supplies only general resource-lifetime guidance, so the card preserves the accepted behavioral outcome without prescribing lazy construction.
- Scope: Singleton or shared logger initialization reached while the same subsystem's output mode is disabled.
- Applies by paths: `hclog/*.h`, `hclog/hygon-logger.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `getInstance`, `HCLOG`
- Applies by change_kinds: `implementation`, `option`
- Checks:
  - Trace every disabled-mode entry path through singleton access, static initialization, and the logger constructor, recording each file, output, allocation, or external setup effect.
  - Run with logging disabled in a clean temporary directory and verify that no log artifact or output is produced and no effectful initialization hook is reached.
  - Verify that an activation guard dominates every observable setup operation, or prove that construction is inert and effects are guarded separately.
  - Exercise the enabled path and confirm that required setup still occurs once and output remains functional.
- Counterexamples:
  - Eager creation of a shared flag or lock is acceptable when it performs no I/O, creates no external artifact, and is needed to coordinate enablement.
  - A resource initialized for an independent subsystem is outside this judgment merely because logging code can reference it.
- Taste dimensions: `side_effect_control`, `deterministic_configuration`
- Source intents: `hgcc:62519:9f20e66a_8dd55221`

## `HG-EXP-C71523A1F92AFBD9` - Destroy owned GCC vectors with the owning cleanup

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Correctness-level resource-management issue expected to be fixed before acceptance once ownership is confirmed.`.
- Judgment: When a cleanup path discards a map entry whose value is an owned, heap-created GCC vec pointer, use vec_free before losing the owning reference; releasing storage or clearing a loop-local pointer alone does not complete that ownership cleanup.
- Reviewer intent: Ensure that discarding a container entry also destroys a heap-created GCC vector value with the cleanup operation appropriate to its ownership model.
- Desired quality: Complete, idiomatic cleanup of both vector storage and its heap-allocated wrapper without leaks or double destruction.
- Rationale: Losing the final owning reference after releasing only backing storage can leave the vector wrapper allocated. Current upstream excerpts confirm that vec_free remains in active use, but they do not reconstruct the historical map's allocation-to-cleanup chain, so reviewers must still establish ownership at the specific site.
- Scope: Map-cleanup paths in GCC C++ code that own heap-created vec pointers as stored values.
- Applies by paths: `gcc/**/*.cc`, `gcc/fortran/trans-array.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `vec`, `vec_free`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every map value to its allocation and confirm whether it was created as an owned heap vec, borrowed, or managed by another object.
  - For every erase, clear, early-return, and failure path, verify that the owner invokes vec_free exactly once before the last owning reference is discarded.
  - Search the cleanup for release-only calls or assignments that merely null a loop-local copy and verify that they are not being mistaken for destruction.
  - Run a focused path that populates and clears the map under leak and address sanitizers when available, requiring no leak, double-free, or use-after-free report.
- Counterexamples:
  - A borrowed vec owned by another object must not be freed when a non-owning map entry is removed.
  - An automatic or RAII-managed vector follows its enclosing object's lifetime and should not receive an additional vec_free call.
  - A transfer of ownership to another live container is not a leak merely because the original map no longer performs cleanup.
- Taste dimensions: `ownership_clarity`, `reuse_existing_abstractions`
- Source intents: `hgcc:61300:bc70ba11_db723731`
- Related cards: `HG-EXP-5A172EB2FAE98B72`, `HG-EXP-80773E776AC54F94`, `HG-EXP-C24457C8D9E74827`, `HG-EXP-C95E989B7D141F1F`

## `HG-EXP-C95E989B7D141F1F` - Release owned data-reference collections after their last use

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `direct lifecycle requirement when ownership is established`.
- Judgment: When a pass retains data-reference objects produced by a collection API, release the owning collection exactly once with its designated cleanup routine after all aliases and maps have stopped using it.
- Reviewer intent: Make ownership and cleanup ordering explicit for data-reference objects retained across pass processing.
- Desired quality: Every owning collection is released exactly once without leaking objects or invalidating borrowers.
- Rationale: Current source declares free_data_refs for vectors of data references and shows it used at cleanup sites. It does not establish the ownership or final-use point of every collector, so reviewers must reconstruct those facts for the changed lifecycle.
- Scope: Data-reference vectors retained by C++ IPA processing across multiple analysis stages.
- Applies by paths: `hcc1/ipa-array-remap.cc`, `hcc1/*ipa*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `LOOP`
- Applies by keywords: `collect_cfun_drs`, `free_data_refs`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate every collection call and identify the vector that owns each returned data-reference object.
  - Trace success, early-return, and failure paths from collection through the final consumer, including aliases stored in maps or secondary vectors.
  - Verify that free_data_refs is called once on each owning vector after its last use and is not called independently on borrowed aliases.
  - Run the affected pass under an available leak or address sanitizer and exercise both normal and early-exit paths.
- Counterexamples:
  - The inspected vector only borrows data references owned and released by another object.
  - An established RAII container already releases the same objects at the correct lifetime boundary.
  - Cleanup occurs before an alias or map's last access, which would replace a leak with a use-after-free.
- Taste dimensions: `explicit_invariants`, `ownership_clarity`
- Source intents: `hgcc-plugin:63087:b538d82b_bc63c1a5`
- Related cards: `HG-EXP-62B379DBE35FFBBC`, `HG-EXP-7688B7AD80ADA1FD`, `HG-EXP-80773E776AC54F94`, `HG-EXP-C71523A1F92AFBD9`
