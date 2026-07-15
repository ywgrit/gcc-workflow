# reproducibility

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-0B1C86458B1A92DF` - Keep Observable Transformation Order Independent of Pointer Hashes

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Strong reproducibility recommendation when traversal order is observable; require a stable order when it can change transformation decisions or emitted-code semantics, and treat the issue as advisory when unobservability or stable normalization is demonstrated.`.
- Judgment: When traversal order determines statement, block, CFG-edge, diagnostic, or emitted-code order, drive the traversal from an insertion-stable sequence or a stable semantic sort key and use pointer- or address-keyed hash storage only for lookup.
- Reviewer intent: Prevent allocator-dependent addresses and unordered-container layout from determining observable compiler transformation order.
- Desired quality: Reproducible transformation decisions, generated output, diagnostics, and normalized dumps across equivalent compilations.
- Rationale: Object addresses and hash-table placement can vary across processes, allocation layouts, and benign build-option changes. If that incidental order controls construction or another observable choice, equivalent compilations can diverge even though container membership is identical. No exact current-source implementation was verified, so this remains a narrow pattern-level lesson.
- Scope: Loop, GIMPLE, CFG, or SSA compiler transformations in which traversal of pointer- or address-keyed unordered storage directly determines an observable construction or decision order. Excludes lookup-only storage and order erased by proven stable canonicalization.
- Applies by paths: `**/*loop*.cc`, `gcc/tree-loop-tile.cc`, `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-tensor-hoist.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `hash_map`, `vec`
- Applies by change_kinds: `implementation`
- Checks:
  - Find traversals of pointer- or address-keyed unordered storage and trace whether iteration order controls statement insertion, block or edge creation, worklist priority, transformation decisions, diagnostics, serialized output, or emitted instruction order.
  - Compile the same input repeatedly with identical options and under allocation-affecting configurations such as changed debug information, then compare normalized GIMPLE dumps and generated assembly.
  - Distinguish meaningful ordering changes from documented cosmetic differences such as normalized SSA versions, UIDs, or source locations.
  - Where order is observable, drive creation from insertion or discovery order, or sort by a stable semantic key; retain the hash table only for membership or lookup and rerun the comparisons.
  - When a stable sequence is indexed through the hash table, verify that insertion occurs at first discovery and that the stored index continues to identify that sequence entry.
  - Verify that any claimed order independence is guaranteed by commutative work or a later canonicalization step rather than assumed.
  - Confirm that lookup-only uses retain appropriate complexity and are not converted when their traversal order cannot reach an observable consumer.
- Counterexamples:
  - The container is used only for membership or keyed lookup and is never traversed to construct or emit observable results.
  - A stable array or ordered sequence drives emission while a pointer-keyed map only retrieves associated data.
  - All operations are commutative or otherwise order-independent and a downstream canonicalization guarantees a stable observable result.
  - Entries are sorted by a stable semantic key before any order-sensitive consumer runs.
  - The only differences are explicitly ignorable dump artifacts that are normalized before comparison.
- Taste dimensions: `deterministic_configuration`, `explicit_ordering`, `reproducible_codegen`, `reproducible_output`, `stable_debug_output`
- Source intents: `hgcc-plugin:63331:be03df8b_5c84591c`, `hgcc:59832:77e1bc7a_0bc93a3a`, `hgcc:63074:a693d2ad_e4fbd056`
