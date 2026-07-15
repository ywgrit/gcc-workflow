# interface_api

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-01CBA371D0B86721` - Centralize zero-divisor rejection at the shared exact-division boundary

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `conditional correctness recommendation after verifying the helper contract`.
- Judgment: If all relevant exact constant divisions delegate to one shared helper, that helper should reject a zero divisor before division and callers should not duplicate the identical guard.
- Reviewer intent: Give one shared exact-division abstraction ownership of its safety precondition so callers cannot drift or omit the same validation.
- Desired quality: A single, conservative, and consistently enforced zero-divisor contract for delegated constant division.
- Rationale: Central validation protects every caller and keeps failure behavior consistent, while duplicate caller checks create multiple contracts that can diverge. The condition is essential: the helper must demonstrably validate before dividing. The frozen current-source snapshot has no exact API hit, so the helper and its current contract are not independently verified.
- Scope: Coefficient extraction and analogous loop-analysis code in which every relevant constant exact-division operation is delegated to the same shared helper.
- Applies by paths: `gcc/tree-loop*.cc`, `gcc/tree-loop-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `integer_zerop`
- Applies by change_kinds: `implementation`, `interface`, `test`
- Checks:
  - Inspect the helper's control flow and verify that it rejects a zero divisor before every division operation.
  - Enumerate all call sites and confirm that each relevant division reaches the shared helper without performing an earlier unchecked division.
  - Remove only caller guards that duplicate the helper's exact precondition, then run zero, exact nonzero, and inexact-division tests through each affected entry path.
  - Compare fallback values or diagnostics before and after consolidation to ensure that moving ownership does not change externally required failure behavior.
- Counterexamples:
  - A caller performs an independent division before invoking the helper, so it still needs its own zero-divisor guard.
  - The helper does not own zero validation, or a caller requires a distinct earlier diagnostic or recovery path rather than the helper's generic failure behavior.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`, `local_consistency`
- Source intents: `hgcc:63074:f2441d6f_a816bd34`
- Related cards: `HG-EXP-DDCE4FACADEB4CA9`

## `HG-EXP-03933C91D09B3F86` - Establish tree-equality coverage before removing a fallback

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Conditional advisory question: suggest simplification only after overlap is demonstrated; do not block the change merely because the fallback appears redundant.`.
- Judgment: When a general tree-equality predicate is followed by a narrower constant-specific comparison, ask whether the predicate's contract and selected flags cover that case; simplify only if semantic overlap is established.
- Reviewer intent: Determine whether a canonical equality predicate already supplies the semantics of a narrower constant-specific comparison before suggesting that the parallel logic be removed.
- Desired quality: One clear tree-equality decision without redundant branches or the accidental loss of distinct comparison semantics.
- Rationale: Parallel comparison paths may duplicate one decision, but the supplied evidence does not establish that the general predicate covers the narrower case. Removing the fallback without checking types and flags could therefore change behavior.
- Scope: Tree-comparison sites in plugin pass code that combine operand_equal_p with an INTEGER_CST-specific fallback whose semantics may overlap.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `operand_equal_p`, `INTEGER_CST`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the predicate's declaration, implementation, and available documentation at the review base, including the meaning of the flags passed by the caller.
  - Compare the predicate and fallback for reachable equal and unequal constant operands, including relevant type combinations.
  - If their behavior and side conditions match, consider removing the fallback and run the affected transformation tests; otherwise retain the distinct path.
- Counterexamples:
  - The fallback implements a required equality policy that the general predicate or selected flags do not cover.
  - A reachable representation or type case produces a demonstrably different result in the two paths.
  - The apparent overlap has not been established at the review base, so deletion would rest only on the predicate's name.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:60135:05c58167_51abdff2`
- Related cards: `HG-EXP-93CC820E23FDE63A`, `HG-EXP-CF98DD6B5F3859B0`

## `HG-EXP-042467DAA1962993` - Synchronize Helper Contracts with Behavior Controls

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Normally a non-blocking documentation correction; escalate only when the missing contract prevents safe use or legality review.`.
- Judgment: When introducing or changing a non-obvious loop-analysis helper or adding a behavior-shaping parameter, update the relevant contract comments to explain each input's semantic role, applicable constraints, outputs, side effects, and caller obligations.
- Reviewer intent: Keep non-obvious loop-analysis helper contracts synchronized with signature and interface changes that alter caller-visible behavior.
- Desired quality: Self-describing loop-transformation interfaces whose comments explain semantic inputs, constraints, outputs, side effects, and conservative behavior.
- Rationale: Names and types often do not reveal exclusions, mode distinctions, preconditions, state effects, or conservative fallback behavior. Stale contracts force callers to reconstruct semantics from implementations and call sites and can preserve assumptions from an older signature. The evidence supports this narrow interface-change lesson rather than a requirement to narrate every internal helper.
- Scope: Introduced or modified loop-distribution helper declarations with non-obvious behavioral parameters or contracts, including Boolean decisions, exclusion sets, enum-like modes, and dependence controls.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `excluded_arrays`, `false_indirect_dependencies`, `fuse_type`, `partition_merge_into`, `share_memory_accesses`, `slp_scc_num`
- Applies by change_kinds: `documentation`, `implementation`, `interface`
- Checks:
  - Compare the interface before and after the patch and list every added, removed, or renamed parameter and every new helper declaration.
  - Identify each behavior-bearing input and derive its effect, validity constraints, preconditions, outputs, side effects, and conservative fallback from the implementation and callers.
  - Inspect callers that pass different control values and verify that the adjacent declaration or definition contract explains the observed distinctions.
  - Search declarations, definitions, function names, and old parameter names for stale or mismatched copies of the contract.
  - Reject comments that only repeat names, types, or implementation mechanics, and record no finding when an existing semantic contract remains complete.
  - Confirm that comments, implementation, and callers agree, then compile the affected unit.
- Counterexamples:
  - A rename or type-only refactoring leaves the caller-visible contract unchanged and the existing comment remains complete.
  - A bookkeeping, cache, or scratch parameter introduces no new decision boundary and is already covered by the contract.
  - A small file-local helper has no hidden precondition, side effect, or non-obvious behavior and is fully described by its name and types.
  - A proposed comment would merely restate parameter syntax or obvious type information.
- Taste dimensions: `documentation_synchronization`, `explicit_invariants`, `interface_contract_clarity`, `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:62809:0ba70fa4_622dbbfb`, `hgcc:62809:a2558c4e_0782f7e0`, `hgcc:62809:e1eafe20_89e9e5df`
- Related cards: `HG-EXP-39817160A6BBBFBE`, `HG-EXP-4813D6512F24C456`, `HG-EXP-5639AFDECBDCCE79`, `HG-EXP-64C0125B49ADD9B8`, `HG-EXP-714A83243FC9D7F9`, `HG-EXP-D28AE448CEBB73E1`, `HG-EXP-DDCE4FACADEB4CA9`, `HG-EXP-F025C5BC45E6684C`

## `HG-EXP-063A963B6EFF422D` - Keep fresh recursion bookkeeping behind the query interface

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `An adopted interface-design recommendation; exposing the state requires a demonstrated caller-visible purpose.`.
- Judgment: When recursive bookkeeping must start empty for every top-level query and callers neither seed nor inspect it, retain a state-free caller interface and pass the bookkeeping only through an internal recursive helper.
- Reviewer intent: Keep traversal mechanics private when they have no caller-visible semantics and must be freshly initialized for each query.
- Desired quality: A stable, minimal interface that guarantees independent recursive queries cannot share stale cycle-detection state.
- Rationale: Exposing a mutable visited set forces every caller to understand an implementation detail and permits accidental reuse across independent queries. A wrapper centralizes initialization and preserves the caller contract. The frozen source search found no exact current occurrence of the query identifier, so this card does not assert that the current interface still has this shape.
- Scope: Recursive loop-analysis queries whose cycle-detection state is private to one top-level invocation.
- Applies by paths: `gcc/tree-loop*.h`, `gcc/tree-loop*.cc`, `gcc/tree-loop-group-tile.h`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `is_loop_invariant_p`
- Applies by change_kinds: `interface`, `implementation`
- Checks:
  - Enumerate all callers and record whether any caller intentionally seeds, shares, or reads the proposed traversal state.
  - Verify that the caller-facing wrapper constructs a fresh empty state for every invocation and that only the internal helper receives it.
  - Trace recursive calls to ensure they call the stateful helper rather than re-entering the wrapper and resetting cycle detection.
  - Exercise two independent queries over cyclic or shared expression graphs and confirm that the first query cannot affect the second.
- Counterexamples:
  - Callers intentionally share memoized results across queries as a documented performance and semantic contract.
  - A caller must seed known nodes or inspect the visited set as part of the operation's result.
  - The state already belongs to an explicit caller-owned analysis context whose lifetime spans the recursive operation.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:63074:b0ca7deb_c7d756ba`
- Related cards: `HG-EXP-3BB9F487E24295BA`, `HG-EXP-B30FA438EBFA5CED`, `HG-EXP-C2EFFB3A5755CF56`

## `HG-EXP-092812250ECACC14` - Validate SSA operands before definition queries

- Lifecycle: `active`; kind: `invariant`; generality: `case_specific`; enforcement: `blocking correctness requirement when operand type is not otherwise proven`.
- Judgment: Before querying an operand's SSA definition, prove that the operand is an SSA_NAME; condition forms outside the recognizer's supported shape must produce a conservative no-match result.
- Reviewer intent: Prevent SSA-only APIs from receiving arbitrary trees and make unsupported condition forms reject optimization safely.
- Desired quality: Type-safe GIMPLE matching that returns no match rather than crashing on unsupported operands.
- Rationale: SSA definition access assumes an SSA name. Passing a constant or another tree kind can violate the API precondition and turn an unsupported condition into a compiler failure. No exact current-source implementation hit was found for this recognizer, so the card does not assert that current GCC contains the defect.
- Scope: GIMPLE condition recognizers that pass general tree operands to SSA-only definition queries. The missing exact current-source hit limits the judgment to the evidenced matcher shape.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-tensor-hoist.cc`, `gcc/testsuite/gcc.dg/tree-ssa/**`
- Applies by languages: `c`, `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `SSA_NAME`, `SSA_NAME_DEF_STMT`, `TREE_CODE`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Enumerate every operand form accepted by the condition matcher, including SSA-versus-constant, constant-versus-SSA, constant-versus-constant, and compound expressions.
  - At each SSA definition query, verify a dominating TREE_CODE check or an equivalent typed API contract proves the operand is an SSA_NAME.
  - Compile negative cases for every unsupported operand shape under a checking build and confirm the matcher returns false without an ICE.
  - Verify supported SSA-versus-constant forms still reach the intended legality analysis and optimization.
- Counterexamples:
  - A typed helper or dominating caller contract already proves the argument is an SSA name on every path.
  - Rejecting all non-SSA operands is too broad when another explicitly implemented and independently safe condition form exists.
- Taste dimensions: `explicit_invariants`, `conservative_optimization`
- Source intents: `hgcc:59832:7af6271a_60ec0a44`
- Related cards: `HG-EXP-18BDA412BB0842CC`, `HG-EXP-2D6651C70FFE6911`, `HG-EXP-4F076BC4F94133AD`, `HG-EXP-5139EEB5583C0E19`, `HG-EXP-65DC96CB8D04E038`

## `HG-EXP-09A3AFD58682B3EB` - Honor boolean statement-replacement contracts

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required correctness fix once caller behavior establishes the replacement contract.`.
- Judgment: When a rewrite helper's boolean result tells its caller whether to remove the original GIMPLE statement, return true exactly after creating a replacement and false when the original must remain.
- Reviewer intent: Prevent stale or duplicate GIMPLE statements by keeping a rewrite helper's return value synchronized with the caller's removal protocol.
- Desired quality: A correct and explicit contract between statement-producing helpers and callers that remove superseded statements.
- Rationale: Reporting no replacement after inserting a new statement can cause the caller to retain both old and new statements, while reporting replacement without creating one can remove required IR.
- Scope: Struct-reorganization helpers whose boolean result is consumed as a signal to remove an old GIMPLE return after inserting its replacement.
- Applies by paths: `plugin/**/ipa-struct-reorg.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`
- Applies by keywords: `rewrite_return`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every caller of the rewrite helper and record the action taken for true and false before assessing the callee's returns.
  - Enumerate each helper path that creates a new statement, mutates in place, or makes no change, and match its return value to the caller's removal behavior.
  - Inspect a GIMPLE dump or targeted structural test for a successful replacement and verify that exactly one replacement remains and the original is absent.
  - Exercise a nonreplacement path and verify that the original statement remains and no replacement is inserted.
- Counterexamples:
  - An in-place edit intentionally preserves the same statement object, so false is correct under a replacement-only contract.
  - The boolean has a different documented meaning, such as whether analysis succeeded, and the caller does not use it to remove the original.
  - A helper returns the replacement object directly rather than communicating replacement through a boolean.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:61074:c68b0460_0ec71622`
- Related cards: `HG-EXP-5F869A7DE6D0C9DE`, `HG-EXP-725A68BE2B162758`, `HG-EXP-DBAD5161BDF8B1DC`

## `HG-EXP-0DB507B7A41D7E47` - Reconcile Role-Specific Outputs With Their Actual Data Flow

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `advisory review question; escalate to a correctness blocker only when tracing cannot establish valid routing and SSA dominance.`.
- Judgment: When a transformation helper exposes parallel outputs for distinct insertion regions, trace every produced statement and remapping to the matching output; an unused role-specific output must be justified as optional or removed, not silently bypassed.
- Reviewer intent: Detect helper interfaces whose role-specific output collections do not match the artifacts the implementation actually produces.
- Desired quality: An interface in which every output parameter has a demonstrated CFG role and every produced artifact and SSA remapping is routed to that role.
- Rationale: Same-typed collections make accidental interchange difficult to see. An interface that promises an output for one region while the implementation fills only another region can omit a required dominating definition or preserve a stale contract.
- Scope: Loop transformations that clone GIMPLE definitions and return parallel statement and remapping collections for distinct CFG insertion regions.
- Applies by paths: `plugin/hcc1/tree-loop-*.cc`, `plugin/hcc1/tree-loop-distribute-math-patterns.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `iv_exit_map`, `iv_exit_stmts`, `iv_preheader_map`, `iv_preheader_stmts`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Enumerate every role-specific output parameter in the changed declaration and definition, then record all writes and reads; flag any output with no demonstrated use.
  - For each cloned statement, pair its new SSA definition with its insertion block, output collection, remapping table, and consumers; verify that the insertion region dominates those consumers.
  - Inspect every changed call site and confirm that each actual argument represents the role named by its formal parameter.
  - If an output remains unused, require either a documented optional mode with a reachable caller or removal of the stale parameter.
  - Inspect a checking GIMPLE dump for the affected path and verify that the expected definitions and uses appear in each promised region.
- Counterexamples:
  - A helper with one output collection whose insertion role is evident from its type and use does not need parallel-output tracing.
  - A role-specific output that is intentionally unused in a documented mode, with callers demonstrating that mode and no missing consumers, is not by itself evidence of misrouting.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:60584:7d9a1aa1_a3f9ba70`
- Related cards: `HG-EXP-700FA0FD8CA386DD`, `HG-EXP-95169585C1ACF06C`, `HG-EXP-B6244CC0DA9FB380`, `HG-EXP-F567F942EB8DE874`

## `HG-EXP-0F4B5609F1F10570` - Name retrieval accessors by their actual semantics

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory naming suggestion; accept a different name when its local semantics are demonstrated clearly.`.
- Judgment: If an accessor merely retrieves stored escape-reason state, prefer the getter convention used by neighboring accessors; retain return-oriented wording only when it denotes return-path semantics or a distinct operation rather than retrieval.
- Reviewer intent: Make a small accessor's operation and return-path meaning distinguishable at call sites.
- Desired quality: Self-explanatory accessor names consistent with neighboring APIs and the value actually retrieved.
- Rationale: A name that can mean either returning a value or describing a return-path property makes callers harder to interpret. Naming must follow demonstrated semantics and local convention, not a blanket requirement to add a get prefix.
- Scope: Naming of a proposed escape-reason accessor in the plugin's struct-reorganization interface; no exact current-source hit confirms that the accessor still exists.
- Applies by paths: `plugin/hcc1/include/*.h`, `plugin/hcc1/include/ipa-struct-reorg.h`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `return_escape_reason`
- Applies by change_kinds: `interface`, `rename`
- Checks:
  - Read the accessor implementation and classify it as stored-value retrieval, computation, mutation, or return-path analysis.
  - Compare its name with neighboring accessors that perform the same kind of operation.
  - Inspect prospective call sites to determine whether return refers to the language-level return path or merely to the C++ function result.
  - If renamed, update declaration, definition, and all call sites together and rebuild the affected plugin.
- Counterexamples:
  - The accessor specifically reports escape behavior of a function's return path, so return-oriented wording carries domain meaning.
  - The surrounding API uses another unambiguous convention consistently; introducing a lone get prefix would reduce local consistency.
- Taste dimensions: `semantic_naming`, `local_consistency`
- Source intents: `hgcc:61074:14285764_da97a53d`
- Related cards: `HG-EXP-246229525D3240AD`, `HG-EXP-78FD0B18D96B34E2`, `HG-EXP-9EE565DCDD0B95AF`, `HG-EXP-F0FCC1C31BC09791`

## `HG-EXP-1297B1B5D9A1C42E` - Match pointer parameter indirection to actual mutation

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `moderate API-clarity question; request a signature change when no caller-visible replacement path exists`.
- Judgment: A helper that reads an object through a pointer but never assigns, frees, clears, or replaces the pointer itself should take an ordinary pointer input. Reserve reference-to-pointer or pointer-to-pointer forms for intentional updates to caller-visible pointer state.
- Reviewer intent: Keep a helper's signature from presenting caller-owned pointer state as replaceable when the implementation only reads through it.
- Desired quality: A minimal C++ interface whose indirection accurately communicates caller-visible mutation and ownership effects.
- Rationale: Extra pointer indirection presents a query as an in/out operation, broadens the apparent mutation surface, and makes ownership harder to audit. The later corrected signature is absent from the historical snapshot, and current-source verification found no exact API match, so reviewers must inspect the actual body and callees.
- Scope: C++ query helpers in loop-analysis implementations whose pointer parameter appears to be in/out while the shown body is read-only. Current upstream implementation details were not confirmed by an exact source hit.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `RDG`
- Applies by change_kinds: `interface`
- Checks:
  - Inspect assignments to the parameter itself separately from mutations through the pointee; include all directly called helpers in that trace.
  - Check every caller for reliance on the pointer being cleared, freed, or replaced after the call.
  - Change the signature to an ordinary pointer in a focused build and compile every caller; confirm overload resolution and caller-visible state remain unchanged.
  - If indirect calls can replace the pointer, add or locate a test that observes the caller's updated pointer and retain an explicit in/out form.
- Counterexamples:
  - A rebuilding helper that frees the old graph and stores a replacement into the caller's pointer requires an in/out pointer form.
  - An established callback or template interface may require a reference-to-pointer even when one implementation is read-only; changing only that implementation would break the contract.
- Taste dimensions: `ownership_clarity`
- Source intents: `hgcc:62809:72290980_a2b0bbd8`
- Related cards: `HG-EXP-6845C1C482EA25EC`, `HG-EXP-8E3507ED309C13D8`, `HG-EXP-CD86E36DB2BAE4FD`

## `HG-EXP-14BE3F25780D79E6` - Treat unused shared definitions as speculative interface growth

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `low-priority recommendation`.
- Judgment: New shared convenience macros or constants with no current consumer are a review smell. Introduce them with their first use unless an existing interface, generated contract, or documented external consumer requires them now.
- Reviewer intent: Keep shared utility interfaces minimal and make each new definition's purpose traceable to a concrete consumer or contract.
- Desired quality: A minimal, explainable interface without unmotivated preemptive abstractions.
- Rationale: Unused definitions enlarge the shared namespace and may become stale before their intended use appears. Adding them with a consumer exposes the required type and semantics during review. The frozen-source search found no exact upstream hit, which does not prove absence from the plugin or external consumers; authoritative guidance does support documenting current callers for expanded interfaces. Historical retention after discussion limits this to a low-priority recommendation.
- Scope: New convenience macros and constants added to shared C++ utility headers without an accompanying in-tree use.
- Applies by paths: `hcc1/include/aremap-utils.h`, `**/*utils.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `NULL_`
- Applies by change_kinds: `interface`, `new_file`
- Checks:
  - List every new macro or constant in the shared header and search the patch and repository for exact identifier uses.
  - For an identifier with no in-tree use, require a concrete existing interface obligation or documented external consumer before retaining it.
  - Search for an existing constant, typed value, helper, or language construct that already provides the intended operation.
  - When retaining an externally consumed definition, document its consumer and verify that its name, type, and visibility form the required contract.
  - When deferring a definition, verify that no declaration, generated file, or build interface in the same patch depends on it.
- Counterexamples:
  - A definition used by implementation or tests in the same patch has a concrete reviewable motivation.
  - A public or plugin interface with a documented out-of-tree consumer may require a definition even when an in-tree search is empty.
  - Generated constants required to keep a generated interface complete should be reviewed with the generator and contract rather than deleted as unused.
- Taste dimensions: `minimal_interfaces`, `traceable_motivation`, `avoid_speculation`
- Source intents: `hgcc-plugin:63087:b07f9e06_a4b0a471`
- Related cards: `HG-EXP-78FD0B18D96B34E2`

## `HG-EXP-16B6E68963A169AE` - Match helper generality to real edge-flag variation

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `review_question`.
- Judgment: Before generalizing an edge-normalization helper, determine whether callers genuinely require more than one target flag; keep a specialized interface when transformation semantics canonicalize every supported case to one flag.
- Reviewer intent: Ensure that an edge-adjustment helper exposes exactly the variation its callers need while preserving any canonical transformation invariant.
- Desired quality: A focused helper interface that supports independently meaningful edge targets without obscuring a deliberately canonicalized postcondition.
- Rationale: Hard-coding one flag can duplicate or mis-handle logic if other targets are meaningful, while an unnecessary flag parameter can hide a stronger transformation invariant. Current evidence confirms that true and false CFG-edge flags are semantically distinct and may be constrained to exactly one, but it does not establish the historical helper's current caller set.
- Scope: CFG helper changes in C++ IPA transformations where edge flags are rewritten after branch-condition normalization.
- Applies by paths: `gcc/ipa*.cc`, `gcc/ipa-branch-outline.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `IPA`
- Applies by keywords: `EDGE_TRUE_VALUE`, `EDGE_FALSE_VALUE`
- Applies by change_kinds: `interface`, `implementation`
- Checks:
  - Enumerate every changed helper call and record the required edge-flag postcondition at each call site.
  - Trace condition inversion or other normalization before each call and prove whether all supported paths reach the same canonical flag.
  - If multiple targets remain meaningful, verify that a generalized interface preserves unrelated edge flags and produces the intended flag for each path.
  - If the helper remains specialized, verify that its name, contract, and assertions expose the single supported postcondition.
- Counterexamples:
  - All supported callers invert or normalize their conditions so the selected edge must be the true edge; a caller-supplied flag would add a misleading degree of freedom.
  - Callers legitimately normalize different edge kinds independently; hard-coding the true-edge flag would force duplication or incorrect behavior.
- Taste dimensions: `explicit_invariants`, `focused_patches`, `reuse_existing_abstractions`
- Source intents: `hgcc:59464:c0b28afc_46673baf`
- Related cards: `HG-EXP-9B51D088C15293D7`, `HG-EXP-B13294C2B32AE6E4`, `HG-EXP-F0FCC1C31BC09791`, `HG-EXP-F5953C9D9FC84B37`

## `HG-EXP-179C76FA0AC2F118` - Express enforced subtype preconditions once

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `advisory_after_precondition_is_proven`.
- Judgment: When subtype mismatch is an established invariant violation, express that contract once through a concrete parameter type or an asserting cast; do not combine a null-returning cast with an immediate non-null assertion.
- Reviewer intent: Choose one cast and parameter contract that clearly represents a guaranteed subtype instead of mixing optional failure handling with an assertion.
- Desired quality: A concise helper precondition whose cast behavior and failure policy agree.
- Rationale: A null-returning cast advertises mismatch as a supported result, while an immediate assertion rejects it as a bug. After the precondition is proved, one mechanism communicates the contract more clearly and avoids redundant defensive machinery.
- Scope: Limited to helpers whose complete call path proves a concrete GIMPLE subtype and treats violation as a programming error. Current source shows asserting casts within proven kind branches but does not prove the reviewed helper's historical caller contract.
- Applies by paths: `**/*.cc`, `hcc1/ipa-linked-list-mempool-opt.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `as_a`, `dyn_cast`, `safe_dyn_cast`, `gcc_assert`, `gcall`, `gimple`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Inspect every caller and any preceding kind switch to prove that the required subtype is established on all entry paths.
  - Decide explicitly whether mismatch is a supported false result or a programming error; reject the simplification if that decision is unresolved.
  - If mismatch is an invariant violation, replace the safe-cast-plus-assert sequence with a concrete parameter type or the established asserting-cast idiom.
  - Run the focused tests under checking and non-checking builds, including a misuse test where the interface permits one.
- Counterexamples:
  - The helper is a public or reusable classifier whose generic input may legitimately have another statement kind.
  - Null is a documented input representing absence.
  - The subtype guarantee follows only from current callers and is not enforced by the interface or surrounding control flow.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc-plugin:63925:0c03e08e_cd69e419`
- Related cards: `HG-EXP-2E113C61D233E0FA`, `HG-EXP-322D3D280EEFD444`, `HG-EXP-49E026008595ABF1`, `HG-EXP-50CCEB5857434233`, `HG-EXP-7EAB7162C9D4906D`, `HG-EXP-951AC6E4C776CF0A`, `HG-EXP-9C3C7841FB565163`, `HG-EXP-E2D557208C1FCEC0`, `HG-EXP-EAD40DF4AE06F851`

## `HG-EXP-1878CEA2224B0C6F` - Name Predicates for Exactly the Category They Recognize

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory review question; request a rename only after exhaustive implementation and caller inspection proves that the current name misstates the accepted category.`.
- Judgment: After enumerating a predicate's accepted codes and caller-visible distinctions, ask whether its name denotes exactly that category; remove misleading qualifiers or sibling-code terminology only when no real distinction requires them.
- Reviewer intent: Ensure a classifier's name accurately communicates the operation codes and structural category accepted by its implementation and relied upon by callers.
- Desired quality: Predicate names whose apparent contract matches the complete accepted-input category without inventing or concealing semantic distinctions.
- Rationale: Callers use predicate names as abstractions over code enumeration. A name that suggests an unsupported representation or a distinction absent from behavior can encourage invalid reuse, duplicate checks, or incorrect extensions. Available evidence does not verify the exact historical predicate bodies, so any rename remains contingent on inspecting the implementation and callers.
- Scope: Tree-code classification predicates in C++ plugin IPA or loop transformations where a name may misstate the representations or semantic category accepted by the implementation.
- Applies by paths: `plugin/hcc1/*.cc`, `plugin/hcc1/ipa_ifcombine.cc`, `plugin/hcc1/tree-loop-distribute-math-patterns.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`, `LOOP`
- Applies by keywords: `ARRAY_REF`, `MEM_REF`, `is_array_ref`, `is_convert_or_fix_expr`, `or_fix`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - Trace every return path and enumerate all accepted operation codes, structural shapes, and any accepted subsets that receive different treatment.
  - Inspect changed callers for assumptions or logic tied to the representation or distinction advertised by the current name, including assumptions that would affect a behavioral extension.
  - Compare the current and proposed names with the complete accepted set; flag names that are narrower, broader, or suggest a distinct sibling code unsupported by the implementation.
  - Search declarations, definitions, comments, and call sites to ensure an approved rename is complete.
  - Retain a qualifier or representation-neutral name when implementation, legality checks, documentation, or callers establish a real semantic partition.
- Counterexamples:
  - A predicate that explicitly accepts both \`MEM_REF\` and \`ARRAY_REF\` does not need a \`MEM_REF\`-only name.
  - A documented representation-neutral abstraction should not be renamed merely because one current caller supplies a single representation.
  - A qualifier is informative when the qualified operations have separate legality, conversion, or caller behavior.
  - Do not collapse established categories merely because their current implementations share some operations; first verify the full contract and callers.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:60493:8c3c59b2_1d3f7bc6`, `hgcc:60584:c0062ddb_335c39b6`
- Related cards: `HG-EXP-2B92AD713B1B4F6E`, `HG-EXP-2ED78E0B29BF4029`, `HG-EXP-2F09ADD1C127C567`, `HG-EXP-315C0D0246285E4A`, `HG-EXP-45A60C9283A39085`, `HG-EXP-47F3CA4770D64212`, `HG-EXP-954387891102E0C4`, `HG-EXP-D28AE448CEBB73E1`, `HG-EXP-E5A4D0A959527D31`, `HG-EXP-FE270D9B148A7C16`

## `HG-EXP-18BDA412BB0842CC` - Prefer the SSA default-definition predicate for classification

- Lifecycle: `active`; kind: `heuristic`; generality: `gcc_domain`; enforcement: `Advisory recurring API-use preference; request the substitution only after confirming the local predicate contract and SSA preconditions.`.
- Judgment: When an established \`SSA_NAME\` is classified as a default definition through a \`GIMPLE_NOP\` check on its defining statement, consider using \`SSA_NAME_IS_DEFAULT_DEF\` for that condition. Keep or reuse the defining statement when surrounding logic needs other statement properties.
- Reviewer intent: Express an SSA name's default-definition test with the API named for that property without forbidding separate inspection of its defining statement.
- Desired quality: Concise, intention-revealing SSA classification that preserves access to other statement properties when needed.
- Rationale: Repeated resolved review threads requested the same predicate-based classification. One supplied context continued to use the defining statement for basic-block and PHI-related work, so the transferable boundary is the classification condition, not the absence of every other statement use. The supplied verification records do not document the predicate or prove equivalence, so this remains an advisory heuristic whose preconditions must be checked locally.
- Scope: Default-definition classification of established SSA names in compiler SSA analysis; this lesson governs the classification condition, not whether the defining statement may be inspected for other work.
- Applies by paths: `**/ipa-*.cc`, `gcc/tree-ssa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `GIMPLE_NOP`, `SSA_NAME_DEF_STMT`, `SSA_NAME_IS_DEFAULT_DEF`
- Applies by change_kinds: `implementation`
- Checks:
  - Search changed SSA-analysis conditions for the combined use of \`SSA_NAME_DEF_STMT\`, \`gimple_code\`, and \`GIMPLE_NOP\`.
  - Confirm that the operand is already established as an \`SSA_NAME\` and that the condition is asking about default-definition status rather than arbitrary no-op handling.
  - Evaluate replacing only the classification condition; retain any defining-statement lookup needed for basic-block, statement-kind, or other analysis.
  - Inspect the local predicate contract and compare short-circuit and branch behavior before treating the substitution as semantics-preserving.
- Counterexamples:
  - A handler for arbitrary \`GIMPLE_NOP\` statements is not an SSA default-definition classification.
  - A dispatch that must distinguish assignments, calls, PHIs, and other statement kinds still requires the defining statement and its kind information.
  - Do not request the predicate when the operand is not known to be an \`SSA_NAME\` or when the local API contract does not establish the condition needed by the branch.
- Taste dimensions: `reuse_existing_abstractions`, `intention_revealing_api`
- Source intents: `hgcc-plugin:63925:12cf864b_a55eaf7a`, `hgcc-plugin:63925:72649d7b_e9de3161`, `hgcc-plugin:64107:5d48db27_f4e42d1c`, `hgcc:59832:c4eede97_5eacb49a`
- Related cards: `HG-EXP-092812250ECACC14`, `HG-EXP-368EC5E378F69255`, `HG-EXP-5139EEB5583C0E19`, `HG-EXP-65DC96CB8D04E038`

## `HG-EXP-1B1B9EEA18E27895` - Use block dominance directly when blocks are already known

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required_simplification`.
- Judgment: When a caller already holds two valid basic blocks and needs only their dominance relation, use the current block-to-block dominance primitive; use an SSA-aware helper when a block still must be derived or its missing-block semantics are required.
- Reviewer intent: Avoid redundant SSA-definition lookup and make the exact CFG relation under review visible at the call site.
- Desired quality: Explicit and economical dominance checks that use the lowest-level valid abstraction.
- Rationale: Passing an SSA value through a higher-level helper can repeat lookup work and hide the relation being tested. Current verification found no exact candidate API hit, so reviewers must establish the helper contracts in the patch base rather than assuming a current replacement.
- Scope: Tree-SSA loop callers that have already recovered and validated an SSA definition block before performing a dominance test.
- Applies by paths: `gcc/tree-ssa-loop-manip.cc`, `gcc/tree-ssa-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `SSA`
- Applies by keywords: `basic_block`
- Applies by change_kinds: `implementation`
- Checks:
  - Verify that both basic blocks are already computed, non-null, and valid at the point of the check.
  - Inspect the SSA-aware helper for default-definition, missing-block, or other semantic handling that a direct CFG query would bypass.
  - Confirm the argument order and dominance direction required by the current block-to-block primitive.
  - Exercise same-block, dominating-block, non-dominating-block, and applicable blockless-definition cases after changing the call.
- Counterexamples:
  - Keep the SSA-aware helper when it must derive the definition block or handle a default definition with no ordinary block.
  - Do not substitute a direct dominance query when the higher-level helper enforces additional validity conditions beyond block lookup.
  - A cached block invalidated by intervening CFG mutation is not a valid basis for the direct query.
- Taste dimensions: `reuse_existing_abstractions`, `explicit_invariants`
- Source intents: `hgcc:62594:84d8dd50_75458e44`
- Related cards: `HG-EXP-2A7157F98EAFAE11`, `HG-EXP-66E3CC91A77D93F2`, `HG-EXP-BEBCEB27537E5133`

## `HG-EXP-1B45798509B8DD40` - Preserve Intentional Symmetry in Vendor Helper Signatures

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Explicit interface-shape change request; the unused annotation was a suggested implementation mechanism.`.
- Judgment: When x86 vendor-identification helpers deliberately share a calling shape, retain a shared parameter that one helper does not yet consume and use the project's unused-parameter annotation instead of creating a vendor-specific signature.
- Reviewer intent: Preserve an intentionally parallel vendor-helper interface when one implementation temporarily ignores a shared argument, while suppressing the resulting warning precisely.
- Desired quality: A uniform, warning-clean x86 CPU-detection interface with an explicit reason for every unused parameter.
- Rationale: Intentional signature symmetry keeps declarations and call sites uniform and avoids special-case maintenance, while a targeted annotation prevents an unused-parameter warning. Current evidence shows \`cpu_features2\` in an analogous AMD helper but supplies no verified hit for the sibling helper, so it corroborates the interface context rather than current parity. The authoritative checklist also requires unused parameters to have a demonstrated purpose.
- Scope: Signature edits to intentionally parallel x86 vendor-identification helpers when one implementation temporarily does not consume a shared argument.
- Applies by paths: `gcc/common/config/i386/*.h`, `gcc/common/config/i386/cpuinfo.h`
- Applies by languages: `c`, `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `cpu_features2`, `get_hygon_cpu`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Enumerate the sibling vendor-helper declarations, definitions, and call sites and verify whether they intentionally use the same parameter positions and types.
  - Document the shared-interface purpose of any unused parameter; if no such purpose exists, do not retain it merely for visual symmetry.
  - Build the affected host-side object with its normal warning flags and require that the chosen annotation removes only the intended unused-parameter diagnostic.
  - Verify that retaining the parameter does not change its type, ordering, or meaning relative to the parallel helpers.
- Counterexamples:
  - A standalone helper with no shared calling contract may remove a genuinely unused parameter and update its callers.
  - Helpers whose parameters have different semantics should not be forced into superficial signature symmetry.
- Taste dimensions: `diagnostic_precision`, `reuse_existing_abstractions`
- Source intents: `hgcc:59959:6f65388a_060e6362`

## `HG-EXP-1C209B1CB7D4E1B8` - Document the semantic domain of primitive helper returns

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory-to-required readability clarification when callers cannot determine the return contract from the signature.`.
- Judgment: For an analysis helper whose primitive return type does not reveal its domain meaning, document what the returned value denotes and any sentinel or failure meaning; omit comments that merely restate a self-evident signature.
- Reviewer intent: Clarify a non-obvious analysis helper by documenting what its primitive return value denotes, not merely repeating its name.
- Desired quality: Accurate helper contracts that distinguish indices, identifiers, counts, sentinels, and Boolean-like results.
- Rationale: An integral return can plausibly be a field index, access count, identifier, status, or sentinel. Without a precise contract, callers must reverse-engineer the implementation and may use the value incorrectly.
- Scope: Declarations of compiler-analysis helpers returning primitive integral values whose names and types do not fully express their contracts. The current-source search yielded no exact hit, and the review checklist supports interface scrutiny but does not verify this helper or prescribe its comment wording.
- Applies by paths: `hcc1/include/ipa-struct-reorg.h`, `**/*.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `get_most_frequent_field`
- Applies by change_kinds: `documentation`, `interface`
- Checks:
  - Enumerate every return statement and record the domain meaning of each returned value, including exceptional or sentinel cases.
  - Inspect callers to determine whether they consume the value as an index, identifier, count, status, or Boolean-like result.
  - Compare the proposed comment with the implementation and callers, and reject wording that omits or contradicts the value's semantic domain.
  - Check whether the function name and a stronger return type already make the contract self-evident; if so, avoid a tautological comment.
  - When a sentinel exists, verify that the comment states it and that callers handle it consistently.
- Counterexamples:
  - A clearly named Boolean predicate returning \`bool\` ordinarily does not need a comment that merely says it returns true or false.
  - A strongly typed enum or domain-specific wrapper may already communicate the return domain without additional prose.
  - A comment that calls the result a count is harmful when callers use it as a field index, even if the sentence is grammatically clear.
- Taste dimensions: `api_contract_clarity`, `avoid_redundant_comments`
- Source intents: `hgcc-plugin:63210:17a69ccf_8183601d`

## `HG-EXP-246229525D3240AD` - Name boolean helpers for the condition they report

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor naming suggestion; require semantic accuracy and complete caller updates if the rename is made.`.
- Judgment: Name a boolean helper for the condition its result reports in caller vocabulary; name the implementation mechanism only when that mechanism is itself the externally meaningful operation.
- Reviewer intent: Make a boolean helper's meaning apparent at its call sites and keep an incidental traversal strategy from becoming the apparent API contract.
- Desired quality: Semantic helper names that express the proposition represented by a true result.
- Rationale: A mechanism-oriented name obscures the boolean proposition, makes call sites harder to read, and can become false when implementation strategy changes. Verification found no exact current upstream helper, so this remains a narrow naming judgment rather than a claim about a current GCC interface.
- Scope: File-local boolean helpers in IPA plugin code whose result describes a callee property while their current name emphasizes recursion or traversal.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-alias-walker.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `alias_recursion`
- Applies by change_kinds: `rename`, `interface`
- Checks:
  - Inspect the declaration and every caller, substitute the returned proposition for the call, and verify that the name makes each condition readable.
  - Trace all return paths and confirm that a proposed semantic name neither overstates nor omits cases represented by the result.
  - After a rename, search declarations, callers, comments, and tests for the old identifier and build the affected plugin target.
- Counterexamples:
  - A helper whose public operation is to initiate or control recursion may correctly retain a recursion-oriented name.
  - A name change is unsupported when it would describe a narrower condition than some existing true return paths.
- Taste dimensions: `semantic_naming`, `call_site_clarity`
- Source intents: `hgcc:60121:53d2b1e2_e7100c86`
- Related cards: `HG-EXP-0F4B5609F1F10570`, `HG-EXP-4556E129C3BDAB9E`, `HG-EXP-9EE565DCDD0B95AF`, `HG-EXP-D9F07FA35496141F`, `HG-EXP-FA14FC2999725EB0`

## `HG-EXP-25F0342E46C84488` - Expose correctness-relevant modes at sibling entry points

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required semantic clarification for a correctness-relevant mode distinction.`.
- Judgment: When sibling transformation entry points accept materially different legality modes, make the distinguishing precondition visible through their names, types, or an adjacent contract at the call boundary.
- Reviewer intent: Prevent callers and maintainers from confusing sibling transformation variants that have different legality preconditions.
- Desired quality: Clear transformation contracts and maintainable dispatch between behaviorally distinct modes.
- Rationale: If mode-defining assumptions are visible only inside function bodies, callers can select the wrong path and maintainers can modify one variant under assumptions belonging to another.
- Scope: Sibling loop-fusion or loop-transformation entry points selected under different bound relationships or legality preconditions. Variants differing only in implementation strategy are excluded. Frozen upstream verification found no exact analogous API, so this is not a claim about a current upstream interface.
- Applies by paths: `gcc/tree-loop-group-tile.cc`, `gcc/tree-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `execute_fuse_loops`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - List each changed sibling entry point and derive its accepted bound relationship or other legality mode from guards, assertions, parameters, and callers.
  - Compare the names, signatures, and adjacent contracts; flag a boundary that requires reading the bodies to distinguish a correctness-relevant mode.
  - Trace at least one input for each supported mode through dispatch and verify that it reaches only the matching entry point.
  - If a typed mode parameter carries the distinction, verify that all values are handled explicitly and that invalid combinations are rejected.
- Counterexamples:
  - Sibling routines that share identical preconditions and differ only in an internal scheduling strategy need not encode that detail in their names.
  - A strongly typed mode parameter validated at the entry point can make separate mode-specific names redundant.
  - An immediately visible and unambiguous contract can be sufficient when a longer name would merely duplicate it.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59470:b65fae0e_ac98dd40`
- Related cards: `HG-EXP-5639AFDECBDCCE79`, `HG-EXP-93CC820E23FDE63A`, `HG-EXP-B1CF06BC89E91DF8`

## `HG-EXP-264428B53B71D3DD` - Query target capabilities at the shared-code boundary

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Suggestion: request a target-neutral capability when its semantics match, but do not mandate MOVE_MAX without proving that match.`.
- Judgment: Shared target-neutral transformation code should derive an operation width from a target capability abstraction whose documented semantics match that operation, rather than directly from backend-family feature macros.
- Reviewer intent: Prevent otherwise shared transformation logic from acquiring accidental backend-family assumptions.
- Desired quality: Portable target adaptation through a capability whose semantics match the operation being selected.
- Rationale: Backend feature macros can be unavailable on other targets and may encode a different property from the width the transformation needs. Current source defines MOVE_MAX for multiple targets and consumes it in common code, but those hits do not prove that it represents every required vector-width decision.
- Scope: Target-neutral memory-specialization code choosing move or vector widths. Current evidence establishes that MOVE_MAX exists across targets, not that it is semantically correct for the historical transformation.
- Applies by paths: `hcc1/specialize-mem.cc`, `**/*mem*.cc`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `MOVE_MAX`, `TARGET_AVX`
- Applies by change_kinds: `build`, `implementation`, `interface`, `test`
- Checks:
  - Locate backend-family feature macros used outside explicitly target-specific source and list every supported target that compiles the affected code.
  - Write down the required semantic property, then compare it with MOVE_MAX or the proposed target hook on every supported target; do not approve a name-only substitution.
  - Compile or smoke-test the affected plugin on x86 and at least one supported non-x86 target.
  - Add tests around the minimum and maximum selected widths and verify the lowering is legal on each tested target.
- Counterexamples:
  - An explicitly x86-only translation unit whose public contract exposes AVX behavior may legitimately use TARGET_AVX-family macros.
  - MOVE_MAX is not a suitable replacement when the transformation needs supported vector-mode width rather than the maximum reasonably fast move; a capability matching the actual operation is required.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc-plugin:63281:1aec5d2e_9baa96c2`
- Related cards: `HG-EXP-04C44990BCB467FC`

## `HG-EXP-2A7157F98EAFAE11` - Use the block terminator for a known exit branch

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `recommended`.
- Judgment: When a known GIMPLE exit edge is governed by the final condition in its basic block, retrieve the block's final statement directly and validate that it is the expected conditional branch instead of scanning every statement.
- Reviewer intent: Make a loop-exit lookup express the CFG fact that the governing branch is the exiting block's terminator.
- Desired quality: Precise and economical GIMPLE code that validates the relevant terminator instead of obscuring it behind a general statement scan.
- Rationale: A whole-block scan performs unnecessary work and weakens the visible relationship between the selected condition and the branch that owns the exit edge. Direct retrieval is justified only after establishing the terminator invariant and still requires a kind check. Current-source verification found no exact API hit for this lookup pattern, so the lesson remains limited to the evidenced CFG shape.
- Scope: Lookup of a condition governing a known GIMPLE loop-exit edge when the CFG contract places that condition at the end of the exiting block.
- Applies by paths: `gcc/tree-ssa-loop-*.cc`, `gcc/tree-ssa-loop-manip.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `LOOP`
- Applies by keywords: `GIMPLE_COND`
- Applies by change_kinds: `implementation`
- Checks:
  - Establish that the edge under analysis is a known loop-exit edge and that the relevant IR contract places its governing branch at the end of the source basic block.
  - Inspect the implementation for a traversal over all statements; if no nonterminal information is consumed, replace it with final-statement retrieval and validate the result as a conditional branch.
  - Compare focused dumps or tests before and after the simplification to confirm that the same exit condition is selected and that blocks without the expected terminator are rejected safely.
- Counterexamples:
  - An analysis intentionally collecting assignments, calls, or multiple candidate statements from the block still needs a traversal.
  - A block whose exit is represented by a switch, abnormal edge, or otherwise unproved terminator shape must not be treated as if its final statement were the required condition.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:63979:32910bda_62040003`
- Related cards: `HG-EXP-1B1B9EEA18E27895`, `HG-EXP-66E3CC91A77D93F2`, `HG-EXP-951AC6E4C776CF0A`, `HG-EXP-9C3C7841FB565163`

## `HG-EXP-2B92AD713B1B4F6E` - Name transformation options for their real operation

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `actionable_interface_quality`.
- Judgment: A new transformation option and its related identifiers should use the established term for the operation the pass actually performs; a name that denotes a different transformation should be corrected before it becomes public vocabulary.
- Reviewer intent: Make a public transformation option and its related identifiers communicate the operation that the pass actually performs.
- Desired quality: Semantically precise and consistent terminology that lets users and maintainers infer behavior from names.
- Rationale: Misnaming movement as extraction impairs discoverability and propagates a false mental model through options, diagnostics, dumps, and implementation identifiers. Coding guidance supports short, descriptive pass names, but the frozen upstream snapshot has no exact match for this feature, so the specific terminology judgment remains narrow.
- Scope: A new or newly exposed option for an IPA branch-movement transformation; no exact current upstream implementation was verified.
- Applies by paths: `gcc/common.opt`, `gcc/*.opt`
- Applies by languages: `gcc-option`
- Applies by ir: `IPA`
- Applies by keywords: `fipa-branch-outline`
- Applies by change_kinds: `option`, `interface`, `rename`
- Checks:
  - Trace what code or conditions the pass moves and classify the operation using established compiler terminology before reviewing the option name.
  - Compare the option spelling and help text with the transformation's actual source and destination.
  - Search option tables, pass identifiers, dump names, documentation, and tests for the superseded term and verify that an accepted rename is propagated consistently.
  - Build the option tables and inspect the optimizer-help output to confirm that the exposed spelling and description agree.
- Counterexamples:
  - A transformation that genuinely extracts code into an out-of-line region should retain outline terminology.
  - A compatibility spelling may remain as a documented alias when removing it would break an established user interface.
- Taste dimensions: `local_consistency`, `semantic_precision`
- Source intents: `hgcc:59464:f1cf7177_7b854e62`
- Related cards: `HG-EXP-1878CEA2224B0C6F`, `HG-EXP-4556E129C3BDAB9E`, `HG-EXP-45A60C9283A39085`, `HG-EXP-B71F1A2C1C24D207`

## `HG-EXP-2D6651C70FFE6911` - Validate tree kind before SSA definition access

- Lifecycle: `active`; kind: `invariant`; generality: `gcc_domain`; enforcement: `correctness-critical`.
- Judgment: Query SSA_NAME_DEF_STMT only after control flow proves that its operand is an SSA_NAME; do not rely on a checking build to catch or sanitize a wrong-kind call.
- Reviewer intent: Ensure IR inspection obeys accessor preconditions in both checking and release configurations.
- Desired quality: Type-correct, configuration-independent use of GCC tree and SSA accessors.
- Rationale: A wrong-kind accessor can fail immediately with checking enabled yet expose layout-derived garbage in a release build, allowing invalid data to influence transformation decisions. The frozen current-source hits only show generic tree-code checks and an address-expression definition, not the historical accessor pattern, so they do not establish a present upstream misuse or its absence.
- Scope: GCC tree and GIMPLE code that obtains a defining statement from a dynamically typed tree operand.
- Applies by paths: `gcc/**/*.cc`, `gcc/**/*.h`, `gcc/tree-ssa-loop-manip.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `ADDR_EXPR`, `SSA_NAME`, `SSA_NAME_DEF_STMT`, `TREE_CODE`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Locate each added or modified SSA_NAME_DEF_STMT call and verify that an SSA_NAME tree-code proof dominates it on every control-flow path.
  - Exercise a non-SSA operand such as an address expression and confirm that execution rejects or bypasses the definition query before using its result.
  - Run affected tests in both checking and release configurations and require the same transformation decision for the same valid IR.
  - If the proof is supplied by a caller or typed wrapper, trace every entry path and make that precondition locally reviewable.
- Counterexamples:
  - A helper with a typed parameter and an explicit, audited caller invariant need not repeat the same tree-code test immediately before every access.
  - An accessor whose authoritative contract accepts multiple tree kinds must be reviewed against that broader contract rather than this SSA-specific rule.
- Taste dimensions: `deterministic_configuration`, `explicit_invariants`
- Source intents: `hgcc:62594:bd2e96d4_ffee88a3`
- Related cards: `HG-EXP-092812250ECACC14`, `HG-EXP-368EC5E378F69255`, `HG-EXP-4F076BC4F94133AD`, `HG-EXP-5139EEB5583C0E19`, `HG-EXP-65DC96CB8D04E038`, `HG-EXP-BDAF7CC295873125`

## `HG-EXP-2E113C61D233E0FA` - Name inferred GIMPLE values by representation when APIs are confusable

- Lifecycle: `active`; kind: `taste`; generality: `subsystem`; enforcement: `Readability correction expected when a concrete representation ambiguity is present; not a blanket restriction on short names or type inference.`.
- Judgment: When type inference hides which of several nearby GIMPLE accessor result representations a local holds, use a role- or representation-revealing name; retain a short name when the representation is already unambiguous.
- Reviewer intent: Prevent accidental interchange of nearby GCC IR representations by making an inferred local's semantic role visible at each use.
- Desired quality: Concise local names that reveal a non-obvious GIMPLE result representation without mechanically encoding every type.
- Rationale: A vague inferred name can make a declaration tree look interchangeable with a callee expression or function object and invite use of the wrong accessor. Authoritative evidence confirms that \`gimple_call_fndecl\` yields a \`FUNCTION_DECL\`; frozen current-source hits confirm that \`FUNCTION_DECL\` is a distinct node representation but do not show the accessor pair or establish a universal naming rule.
- Scope: Auto-inferred locals in C++ GIMPLE call analysis where adjacent APIs expose distinct but plausibly confusable callee representations.
- Applies by paths: `hcc1/ipa-linked-list-mempool-opt.cc`, `hcc1/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `FUNCTION_DECL`, `gimple_call_fn`, `gimple_call_fndecl`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Inspect the initializer and API declaration to identify the local's actual GCC representation rather than relying on \`auto\`.
  - List nearby accessors and locals with plausibly confusable results, then verify that the chosen name distinguishes a declaration tree from a callee expression or function object.
  - Compile the renamed code and search the touched scope for stale uses of the old name or comments that now describe the wrong representation.
- Counterexamples:
  - An explicit type, unique accessor, or immediately obvious use already makes the representation clear.
  - A short conventional name is consistently used by the surrounding subsystem and cannot plausibly be mistaken for another nearby value.
  - Renaming every inferred local to encode its full static type, adding noise without resolving an actual ambiguity.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:63925:f4d3cdd5_4357055b`
- Related cards: `HG-EXP-16DDB23CC09044EC`, `HG-EXP-179C76FA0AC2F118`, `HG-EXP-45A60C9283A39085`, `HG-EXP-C1308962DED83B20`

## `HG-EXP-2ED78E0B29BF4029` - Name bit-index results as positions, not values

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: A helper returning the ordinal position of the highest set bit should be named as a position or index rather than a bit value; verify the return semantics before requesting a rename.
- Reviewer intent: Derive the quantity returned by a bit helper and require its name to distinguish an ordinal position from a numeric bit value or mask.
- Desired quality: A helper contract whose name lets callers interpret its result correctly without re-deriving the implementation.
- Rationale: For a power-of-two input, the ordinal index and numeric bit value differ, so an imprecise name can lead callers to use the result as the wrong quantity. The frozen upstream search found no exact helper API and therefore does not establish a current implementation or defect; the historical arithmetic supports only this narrow semantic-naming lesson.
- Scope: Bit helpers in analogous plugin C++ code whose implementations return a highest-set-bit ordinal; helpers returning masks, values, or counts are excluded.
- Applies by paths: `plugin/hcc1/ipa-struct-reorg.cc`, `plugin/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `highest_bit_position`, `highest_bit_value`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - Evaluate the helper for representative inputs such as 1, 2, and 8; results 0, 1, and 3 indicate positions, while results 1, 2, and 8 indicate values or masks.
  - Inspect callers to determine whether the return is used as an index or shift count, as a bit count, or as a mask/value.
  - If a rename is warranted, verify that declarations and call sites change consistently while the signature, body, and runtime behavior remain unchanged.
- Counterexamples:
  - A helper that returns the highest set-bit mask may validly use value or mask terminology.
  - A helper returning a count rather than a zero-based position should not be renamed to position without checking its documented and caller-visible contract.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:61074:7aef9580_a30e0f88`
- Related cards: `HG-EXP-1878CEA2224B0C6F`

## `HG-EXP-315C0D0246285E4A` - Name callbacks for their semantic coverage

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Tentative naming suggestion; do not treat it as a behavioral blocker without proving the routine's coverage.`.
- Judgment: Name walkers and callbacks for the full semantic class they process, and reserve concrete IR node names for routines restricted to that node kind.
- Reviewer intent: Keep callback names from implying a narrower concrete IR node kind than the implementation actually processes.
- Desired quality: Names that preserve the distinction between semantic memory-reference classes and concrete GCC tree codes.
- Rationale: A concrete-node name can conceal supported forms and mislead future callers into narrowing the routine incorrectly. Current GCC evidence confirms that \`ARRAY_REF\` is a concrete tree code used alongside other reference codes, but it does not verify the historical callback's complete coverage or prescribe a particular replacement name.
- Scope: Walker and callback identifiers in an IPA plugin when one routine handles multiple array-shaped memory-reference forms.
- Applies by paths: `plugin/hcc1/ipa*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`
- Applies by keywords: `ARRAY_REF`, `array_ref`, `record_array_ref_info`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - Enumerate every tree code and semantic reference form accepted by the callback, including paths reached through helper predicates.
  - Inspect every caller and record whether any caller relies on forms other than the concrete node named by the callback.
  - If coverage is broader, choose a semantic name and update its declaration, definition, callers, comments, and tests consistently.
  - If coverage is restricted to one node kind, verify that the implementation enforces that restriction before retaining the concrete-node name.
- Counterexamples:
  - A callback that explicitly validates and exclusively handles \`ARRAY_REF\` nodes may accurately retain \`array_ref\` in its name.
  - A semantic umbrella name is not an improvement if it suggests support for reference forms the implementation rejects.
- Taste dimensions: `semantic_precision`
- Source intents: `hgcc:60493:935e7c42_10fd741d`
- Related cards: `HG-EXP-1878CEA2224B0C6F`, `HG-EXP-4556E129C3BDAB9E`, `HG-EXP-45A60C9283A39085`, `HG-EXP-CFEC35269DD53A92`

## `HG-EXP-33EB2BFB975DB5E3` - Remove Transit-Only Result Plumbing

- Lifecycle: `active`; kind: `smell`; generality: `subsystem`; enforcement: `Recommended interface simplification after proving the collection has no independent role.`.
- Judgment: A result collection threaded through helpers solely to feed one already-known merge point is a coupling smell; consume the results locally and remove the collection parameters when no independent batch use exists.
- Reviewer intent: Keep helper interfaces limited to state they genuinely consume or transform.
- Desired quality: Small, cohesive helper signatures without transient bookkeeping collections.
- Rationale: Transit-only state enlarges multiple interfaces, obscures ownership, and permits the result and its CFG origin to diverge. Removing it is justified only after establishing that no later consumer or batch operation depends on the collection. The frozen source search found no exact implementation hit, so this remains a narrow architectural lesson rather than a claim about current upstream code.
- Scope: Helper chains in memory-comparison specialization that carry exit-and-result records to a single merge PHI.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `PHI`, `SSA`
- Applies by keywords: `memcmp_exit`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Build a write/read map for the result collection and identify every helper parameter through which it passes.
  - If its only ultimate use is populating one known PHI, verify that local attachment can replace every write before removing the collection and dependent parameters.
  - Rebuild all callers after simplifying the signatures, then run SSA checking and the affected specialization tests.
- Counterexamples:
  - Keep the collection when multiple consumers need it or when later sorting, filtering, deduplication, or diagnostics require the complete batch.
  - Passing results forward is not transit-only when the merge point is unavailable to producers or deliberately owned by a later construction phase.
- Taste dimensions: `interface_minimalism`, `ownership_clarity`
- Source intents: `hgcc-plugin:63281:becade8c_1cbb39cc`
- Related cards: `HG-EXP-725A68BE2B162758`, `HG-EXP-8DF0F8A018807B83`, `HG-EXP-8E3507ED309C13D8`, `HG-EXP-CAAF6BA5B91C31FD`, `HG-EXP-F8AAF05F18DF597B`

## `HG-EXP-35D4868C94B33778` - Question Helper Parameters That Do Not Affect Behavior

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Normal-priority interface cleanup, conditional on confirming that no declaration, call site, or signature constraint uses the parameter.`.
- Judgment: Treat an unread parameter on a file-local loop matcher as a cleanup candidate; remove it only after declarations, call sites, and signature constraints confirm that it has no effect.
- Reviewer intent: Keep internal helper signatures truthful about the inputs that actually control their behavior.
- Desired quality: Minimal file-local helper signatures that expose real dependencies without implying nonexistent traversal constraints.
- Rationale: An unread root-like parameter adds call-site noise and can imply that traversal is constrained by caller-provided state. The supplied helper body supports raising that concern, but the context does not show a post-change signature or a complete call graph. The current-source no-hit likewise does not establish the helper's present existence or confirm that removal occurred.
- Scope: File-local loop matchers that accept a root-like input while obtaining traversal state elsewhere; public interfaces and fixed callback signatures are excluded.
- Applies by paths: `hcc1/tree-precunroll.cc`, `**/*precunroll*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `match_loops_tree_shape`, `root`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Inspect the helper body and record every read, validation, or forwarding of the parameter.
  - Inspect its declarations and all visible call sites for uses that may be outside the supplied function body.
  - Check callbacks, overrides, overloads, macros, assertions, and conditional compilation for signature constraints or hidden uses.
  - If the parameter is demonstrably irrelevant, request coordinated removal from the signature and calls, then build and run the affected loop-pass tests.
- Counterexamples:
  - A callback, override, or externally fixed signature may require an otherwise unread parameter.
  - A parameter used only in another build configuration is not demonstrably unused.
  - A root that limits traversal, is forwarded to another helper, or participates in validation remains part of the contract.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63219:c66f1132_554d41fd`
- Related cards: `HG-EXP-46061212D2325856`, `HG-EXP-E57FC2938DA33D72`, `HG-EXP-F025C5BC45E6684C`

## `HG-EXP-368EC5E378F69255` - Do not null-check SSA definitions after validating the name

- Lifecycle: `active`; kind: `invariant`; generality: `gcc_domain`; enforcement: `Required factual correction once the non-null SSA_NAME precondition is established.`.
- Judgment: Once a non-null value has been validated as an \`SSA_NAME\`, \`SSA_NAME_DEF_STMT\` supplies its defining statement; do not add a null branch for a missing definition.
- Reviewer intent: Make traversal control flow reflect the SSA definition contract rather than a nonexistent missing-definition state.
- Desired quality: Accurate, branch-minimal use of GCC's SSA APIs.
- Rationale: The authoritative SSA reference states that each SSA name has exactly one definition, and current source contains a validated SSA-name path that obtains the definition and immediately dispatches on its statement kind. A null branch after the accessor is therefore misleading; termination and rejection should instead follow the actual definition-statement kinds.
- Scope: GCC C++ code that calls \`SSA_NAME_DEF_STMT\` only after establishing a non-null \`SSA_NAME\`. The invariant does not extend to optional statement queries or unvalidated trees.
- Applies by paths: `gcc/*.cc`, `gcc/**/*.cc`, `gcc/tree-loop-group-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `SSA_NAME`, `SSA_NAME_DEF_STMT`
- Applies by change_kinds: `implementation`
- Checks:
  - Prove on every incoming path that the accessor argument is non-null and has \`TREE_CODE\` equal to \`SSA_NAME\`.
  - Confirm against the current SSA API contract that the accessor returns the name's definition rather than an optional result.
  - Remove only the missing-definition guard; retain handling for unsupported or terminating GIMPLE statement kinds.
  - Compile a focused testcase with \`./xgcc -B. -O2 --param=verify-ssa=1 -c test.c\` and confirm that SSA verification and the affected traversal tests pass.
- Counterexamples:
  - A guard on the value itself remains necessary when an incoming path can supply \`NULL_TREE\` or an arbitrary tree before the \`SSA_NAME\` check.
  - This invariant does not apply to a different query API whose documented contract permits an absent statement, nor does it make checks for unsupported definition kinds redundant.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:63074:7a5e7b02_055c765b`
- Related cards: `HG-EXP-18BDA412BB0842CC`, `HG-EXP-2D6651C70FFE6911`, `HG-EXP-4F076BC4F94133AD`, `HG-EXP-65DC96CB8D04E038`, `HG-EXP-97E30A78725D0A5E`, `HG-EXP-A8E95557B49E3B8A`, `HG-EXP-C1308962DED83B20`

## `HG-EXP-371EB1D943A01A83` - Make Search Success Certify All Companion Outputs

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required`.
- Judgment: A nonnull success value returned by a search must certify that all required companion outputs were assigned by the same successful match; exhaustion must return the documented failure sentinel.
- Reviewer intent: Make the helper's success sentinel and required output parameters describe one atomic match rather than residual traversal state.
- Desired quality: A coherent postcondition in which success guarantees that every required result was established by the same match.
- Rationale: A loop iterator can retain the last visited object after an unsuccessful search. Returning that residual value can manufacture false success and expose callers to unset or unrelated outputs. Current source confirms a control-IV representation but does not show the reviewed edge-returning helper or its loop-bound output contract.
- Scope: Loop-analysis search helpers that return an edge-like success sentinel while populating required controlling-IV and bound outputs. The frozen current evidence does not establish that this exact helper contract exists upstream.
- Applies by paths: `gcc/tree-ssa-loop-manip.cc`, `gcc/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`, `SSA`
- Applies by keywords: `control_iv`, `loop_ub`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Trace every return path and verify that assignments to all required outputs dominate each success return.
  - Force a no-match traversal that still visits at least one candidate and confirm that the helper returns its failure sentinel rather than the last visited object.
  - For each success case, verify that the returned edge, controlling IV, and loop bound originate from the same matched condition.
- Counterexamples:
  - The API explicitly permits partial results and separately documents which outputs are valid for each return state.
  - A distinct found-state variable is set only on a complete match and the final return consults that state rather than the loop iterator.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:63979:e1a1235f_8674049e`
- Related cards: `HG-EXP-46061212D2325856`, `HG-EXP-6F22D8F571D331A3`

## `HG-EXP-38FF58E020FCDB4D` - Consider the one-constant builder for literal typed one

- Lifecycle: `active`; kind: `heuristic`; generality: `subsystem`; enforcement: `Advisory style and simplification heuristic. The reviewed requests do not establish a mandatory subsystem or project convention; require the replacement only if an independently verified local rule applies.`.
- Judgment: In loop and scalar-evolution tree-building code, consider using the one-constant builder when a general integer-constant call constructs literal one and the specialized builder's current contract produces the required representation; choose the intended integral coefficient type before using it for pointer-related coefficients.
- Reviewer intent: Make an exact-one invariant obvious and remove redundant construction branches when the purpose-specific builder is compatible with the required type.
- Desired quality: Concise, intention-revealing construction of exact-one trees with the required type and representation preserved.
- Rationale: Resolved reviews in related loop and SSA code favored the specialized builder because its name exposes the exact-one invariant and can replace hand-written construction branches. Their strength ranged from a nit or simplification suggestion to an unqualified replacement request. Supplied current-source excerpts also retain the general builder for literal one elsewhere, so the evidence supports a contextual subsystem heuristic, not a mandatory or GCC-wide convention.
- Scope: Loop-optimization and scalar-evolution C++ code that constructs a literal typed one through GCC tree-building APIs.
- Applies by paths: `hcc1/tree-loop-type-promotion.cc`, `hcc1/tree-loop-strip-mining.cc`, `gcc/tree-ssa-poev.cc`, `hcc1/tree-loop-*.cc`, `gcc/tree-ssa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `build_int_cst`, `build_one_cst`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify changed general-builder calls whose value argument is exactly literal one, rather than an arbitrary or computed integer.
  - Inspect the current declaration and nearby uses of the one-constant builder to confirm that it supports the required type and representation.
  - For pointer-related coefficients, verify that the selected type represents the coefficient or offset rather than mechanically passing an address type.
  - Compare the surrounding subsystem's construction idiom and confirm that specializing this call improves clarity without disrupting a uniform generic construction path.
- Counterexamples:
  - The general builder receives a variable or supports values other than one, even if one caller currently passes one.
  - The specialized builder's current contract does not preserve the required type or representation.
  - The value is an address-valued pointer constant rather than a coefficient that can be represented using the intended integral type.
  - The call belongs to a uniform generic construction path where special-casing literal one would obscure rather than clarify the operation.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63331:718120d6_bb1e2cec`, `hgcc-plugin:64799:34feed14_9f211fc9`, `hgcc:62443:59cae06f_e18cab58`
- Related cards: `HG-EXP-8D99E700251B7B9F`, `HG-EXP-9B81D09E49C55CF5`

## `HG-EXP-39817160A6BBBFBE` - Keep traversal-helper parameters behaviorally meaningful

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `nit-level interface cleanup`.
- Judgment: A recursive helper parameter should affect output, a return value, or a state transition; do not retain a presentation-depth argument in a state-only traversal merely because a related dumping traversal uses one.
- Reviewer intent: Make helper signatures accurately communicate behavior by removing presentation state from recursive traversals that neither format nor otherwise consume it.
- Desired quality: Minimal helper interfaces in which every parameter affects an observable result or state transition.
- Rationale: Incrementing and forwarding a value that is never consumed adds call-site noise, invites unused-parameter diagnostics, and falsely suggests that hierarchy depth changes behavior. The current-source record is only a no-exact-hit limitation and does not independently confirm the historical helper signatures.
- Scope: Recursive plugin pass-tree helpers that mutate hiding or dump state but emit no depth-sensitive output; excludes formatting traversals, callback consumers, and externally fixed signatures.
- Applies by paths: `plugin/hcc1/passes-plugin-utils.cc`, `plugin/**/passes-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `indent`
- Applies by change_kinds: `interface`, `implementation`
- Checks:
  - Trace the parameter through the complete recursive call graph and identify every read that can influence output, return values, or mutated state.
  - If the value is only incremented or forwarded, remove it from declarations, definitions, and every call site, then rebuild the affected target.
  - Compare related formatting helpers separately and retain depth only where changing it demonstrably changes emitted presentation.
- Counterexamples:
  - A traversal depth consumed by an output callback or supported conditional logger remains behaviorally meaningful even if the wrapper itself does not print.
  - A callback signature imposed by an external interface may require an unused parameter that a local helper cannot remove.
- Taste dimensions: `interface_minimality`, `local_consistency`
- Source intents: `hgcc:61250:dc8c1289_26603347`
- Related cards: `HG-EXP-042467DAA1962993`

## `HG-EXP-3A09E3FA6CE5D5C8` - Give file-local helpers internal linkage

- Lifecycle: `active`; kind: `invariant`; generality: `gcc_domain`; enforcement: `Required after the consumer and ABI search establishes file-local ownership.`.
- Judgment: A helper used only within one translation unit should have internal linkage; external linkage requires a documented cross-unit consumer and an appropriate shared declaration.
- Reviewer intent: Keep symbol visibility no broader than the helper's demonstrated ownership and consumer set.
- Desired quality: Minimal, explicit linkage in which external symbols represent genuine cross-translation-unit contracts.
- Rationale: Unnecessary external linkage enlarges the interface, permits accidental coupling, and suggests a cross-unit contract that the implementation does not support.
- Scope: GCC-style C++ helpers added or changed where all demonstrated consumers reside in one translation unit.
- Applies by paths: `hcc1/tree-small-loop-precunroll.cc`, `**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `single_use_in_loop`
- Applies by change_kinds: `implementation`, `interface`, `new_file`
- Checks:
  - Search the repository and headers for declarations, direct calls, address-taking uses, registrations, and ABI references to the helper.
  - When every consumer is in one translation unit, verify that the declaration and definition have internal linkage and that no exported header declaration remains.
  - When a cross-unit consumer exists, verify that the declaration is owned by an appropriate header and that the external contract is intentional.
  - Build the affected configurations, including LTO where relevant, to detect unresolved or duplicate symbol consequences.
- Counterexamples:
  - Another translation unit has a legitimate caller through a shared header.
  - The symbol is part of a documented plugin ABI, runtime lookup contract, or externally consumed interface.
  - The implementation is a header-defined inline or template facility whose ownership is intentionally shared.
- Taste dimensions: `explicit_invariants`, `minimal_symbol_visibility`
- Source intents: `hgcc-plugin:63219:fec04145_46b9bfcd`
- Related cards: `HG-EXP-97D57BB733C26ED8`

## `HG-EXP-3A3AE97A71B0E34D` - Couple map lookup and first-time initialization

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Concrete API-usage suggestion, not a correctness blocker unless duplicate access causes an observed semantic problem.`.
- Judgment: When a map operation returns both a writable value slot and whether the key already existed, use that result to initialize only a new entry instead of performing lookup, insertion, and a second lookup.
- Reviewer intent: Use a map's combined lookup-or-insert result to make existence testing, allocation, and slot initialization one coherent path when the API contract permits it.
- Desired quality: One efficient map access with explicit ownership and exactly-once initialization for missing records.
- Rationale: A single operation removes redundant work and keeps the absence decision, allocation, and stored value coupled, reducing the chance of overwriting an existing value or using a different slot. No exact current-source API hit was found, so the card requires inspection of the actual map contract and does not assert that a particular get-or-insert API is currently available.
- Scope: Single-threaded plugin pass-timing maps where a missing key owns exactly one new value and the current map API exposes a stable slot plus existence state.
- Applies by paths: `hcc1/passes-plugin-utils.cc`, `hcc1/*plugin*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `get`, `put`
- Applies by change_kinds: `implementation`
- Checks:
  - Find lookup-insert-lookup sequences that use the same map and key without an intervening operation requiring a fresh lookup.
  - Inspect the current map declaration to verify the combined operation returns a stable writable slot and an unambiguous existence indication.
  - Trace ownership of the allocated value and confirm initialization occurs only on the absent-key branch while an existing value remains untouched.
  - Test both present and absent keys; assert one allocation and one stored value for the absent case and no replacement for the present case.
  - Check error paths and cleanup to ensure eliminating the second lookup does not change lifetime or failure behavior.
- Counterexamples:
  - Do not apply the rewrite when insertion has distinct required side effects, replacement is intentional, or the returned slot is not stable.
  - Use the map's concurrency-safe protocol when atomic insertion or synchronization is required; a non-atomic combined-looking API is not a substitute.
  - Keep separate operations when allocation ownership must be resolved before the map can expose a writable slot.
- Taste dimensions: `ownership_clarity`, `reuse_existing_abstractions`, `test_oracle_quality`
- Source intents: `hgcc-plugin:64139:770a4a8d_a87592e2`
- Related cards: `HG-EXP-07F36DD07BF06687`, `HG-EXP-F975940166416056`

## `HG-EXP-3BB9F487E24295BA` - Hide recursive traversal bookkeeping behind a query

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Design recommendation with a boolean wrapper or a clearly action-named private worker offered as alternatives.`.
- Judgment: For a recursive yes-or-no analysis, expose a boolean query that initializes and owns its traversal state; keep any void recursive worker private and name it as an action rather than a predicate.
- Reviewer intent: Make a yes-or-no analysis read as a query while centralizing correct initialization of its recursive traversal state.
- Desired quality: A self-describing query interface with visited-state and result bookkeeping encapsulated behind it.
- Rationale: Predicate naming promises a direct truth value. Requiring each caller to allocate and initialize a visited set or output accumulator weakens that promise and spreads algorithm invariants across call sites. Frozen-source verification found no exact API hit, and the available authoritative material does not mandate this precise interface shape, so this remains a narrow design preference.
- Scope: Recursive dependency predicates in SSA transformation code whose visited set and result accumulator are implementation details.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-tensor-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `is_dependent`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Inspect the externally used signature and every call site; verify that callers are not required to initialize implementation-only visited or result state.
  - Confirm that each top-level query starts with fresh state and returns the accumulated truth value directly.
  - If a recursive worker remains, verify that it is private, action-named, and reachable through the query wrapper.
  - Run positive, negative, repeated-call, and cyclic-dependency cases to confirm unchanged results and termination.
- Counterexamples:
  - A private void worker is already called only by a boolean wrapper that owns all initialization and presents the public query.
  - The operation intentionally produces several outputs or performs a mutation, so a boolean predicate interface would conceal rather than clarify its contract.
- Taste dimensions: `reuse_existing_abstractions`, `self_describing_interfaces`, `encapsulated_bookkeeping`
- Source intents: `hgcc:59832:d3c44e9d_fe67414e`
- Related cards: `HG-EXP-063A963B6EFF422D`

## `HG-EXP-3C60ECF2C32D1E1F` - Check generic updates after PHI-aware changes

- Lifecycle: `active`; kind: `review_question`; generality: `gcc_domain`; enforcement: `Conditional technical review question; request removal only after confirming the current contracts for the exact operations in the diff.`.
- Judgment: When \`update_stmt\` follows \`add_phi_arg\` or \`SET_PHI_ARG_DEF\` on a PHI, check the current API contracts before retaining or removing it. Treat the call as redundant only if those operations already perform every required operand and def-use update and no other mutation requires repair.
- Reviewer intent: Avoid mechanically treating a PHI like an ordinary GIMPLE statement when deciding whether its argument changes require \`update_stmt\`.
- Desired quality: SSA maintenance decisions grounded in the current contracts of the exact PHI operations used by the patch.
- Rationale: Two source threads flag \`update_stmt\` immediately after PHI-aware argument operations and describe a PHI-specific bookkeeping boundary. Their supplied revisions still contain the questioned calls, so replies reporting a change do not demonstrate an applied result. None of the supplied verification records documents the relevant PHI operations or PHI handling in \`update_stmt\`; this is therefore a contract-checking question, not a verified current API rule.
- Scope: GIMPLE PHI construction or argument mutation followed by \`update_stmt\`, specifically where PHI-aware operations may already cover the required bookkeeping; ordinary statements and broader SSA repair are excluded.
- Applies by paths: `gcc/tree-ssa-*.cc`, `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `PHI`, `SSA`
- Applies by keywords: `SET_PHI_ARG_DEF`, `add_phi_arg`, `update_stmt`
- Applies by change_kinds: `implementation`
- Checks:
  - Find calls to \`update_stmt\` on a PHI immediately after \`add_phi_arg\`, \`SET_PHI_ARG_DEF\`, or another PHI-specific argument operation.
  - Inspect the current declarations or implementations of every operation in that sequence, including PHI handling in \`update_stmt\`, rather than inferring behavior from historical comments or API names.
  - Check for raw operand writes, CFG or edge changes, ordinary GIMPLE mutations, or broader SSA invalidation that may require additional maintenance.
  - Request removal only when the current contracts establish redundancy; then verify the transformation with the applicable SSA checks and tests already used by the patch.
- Counterexamples:
  - Retain the required update for an ordinary non-PHI GIMPLE statement whose operands were changed.
  - Do not remove maintenance when a PHI was modified outside the confirmed PHI-aware contracts or when accompanying CFG or SSA changes require broader repair.
  - Retain the call if the current implementation shows that it performs bookkeeping not covered by the preceding PHI operations.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`, `evidence_calibration`
- Source intents: `hgcc-plugin:63087:0677c889_e298035c`, `hgcc:59832:02be9a0f_0183c7fe`
- Related cards: `HG-EXP-D17F542A0FFCE920`, `HG-EXP-E5AE7EB52BA7AAAA`

## `HG-EXP-41C40CD9C1F1ED70` - Make unbounded resource responsibility explicit

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required contract clarity; an upper cap is required only when supported by a real constraint`.
- Judgment: For a user-controlled size threshold with no defensible maximum, do not invent an arbitrary cap; either enforce a limit derived from a real constraint or document that larger accepted values require adequate resources and identify who bears that responsibility.
- Reviewer intent: Make the resource boundary of a user-controlled size threshold explicit without introducing an unsupported maximum.
- Desired quality: A configuration contract that distinguishes real resource constraints from arbitrary policy limits.
- Rationale: An unexplained cap can reject valid workloads while an undocumented unbounded value hides memory risk. The available current-source record has no exact API hit, and the authoritative checklist supports evidence-based limits generally rather than proving this option's present behavior.
- Scope: User-configurable thresholds in plugin IPA passes where accepted values can materially increase allocation or analysis cost.
- Applies by paths: `hcc1/ipa-linked-list-mempool-opt.cc`, `hcc1/*mempool*.cc`
- Applies by languages: `c++`, `gcc-option`
- Applies by ir: `IPA`
- Applies by keywords: `arr_size`
- Applies by change_kinds: `documentation`, `implementation`, `option`
- Checks:
  - Identify every upper-bound check and tie its value to a type, format, allocation API, platform constraint, or measured policy rather than an unexplained constant.
  - Inspect the user-facing option documentation and confirm that it states the resource implication and responsibility for large accepted values when no maximum is enforced.
  - Trace allocation or work growth as the threshold increases and verify that failures remain controlled rather than becoming overflow or undefined behavior.
- Counterexamples:
  - A fixed-width representation, hardware limit, or allocation API maximum is a real constraint and should be enforced rather than replaced by documentation alone.
  - For an internal value whose producer proves a finite bound and which users cannot configure, user-facing resource-responsibility documentation may be redundant.
- Taste dimensions: `deterministic_configuration`, `explicit_invariants`
- Source intents: `hgcc-plugin:63925:2b6e0d46_97bee6f1`
- Related cards: `HG-EXP-181FAC661F6AE10F`, `HG-EXP-527024425E0999B7`

## `HG-EXP-4556E129C3BDAB9E` - Name single-interface matchers for the exact allocation API

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Raise as a non-blocking naming question and request a rename when the one-interface boundary is demonstrated.`.
- Judgment: When a constant or matcher identifies exactly one allocation interface, name it for that interface rather than for a neighboring allocation family; retain a broader name only when the abstraction intentionally covers multiple APIs.
- Reviewer intent: Make allocation-matching code reveal exactly which compiler-visible routine it recognizes so maintainers do not extend it under the wrong API assumptions.
- Desired quality: Precise terminology for identifiers representing a single allocation interface.
- Rationale: Conflating malloc and operator new in an identifier obscures the matcher's actual contract. Current GCC source confirms that OPERATOR_NEW is distinct terminology, but it does not verify the historical matcher or establish a repository-wide naming rule.
- Scope: Constants in C++ plugin IPA matchers that recognize one allocation routine by name or function identity; excludes abstractions deliberately spanning multiple allocation APIs.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `MALLOC_NAME`, `OPERATOR_NEW`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Trace the constant's initializer, comparisons, and all uses; list every allocation routine the matcher can recognize.
  - Compare the identifier with the compiler-visible routine or declaration actually tested, and verify that a proposed narrow name covers every use.
  - After renaming, build the affected plugin and search the changed class of files for stale uses of the old identifier.
- Counterexamples:
  - A shared matcher deliberately recognizes malloc, operator new, and other allocation APIs, so a single-routine name would be misleading.
  - An identifier names a higher-level allocation abstraction rather than a concrete runtime entry point, and its callers consistently use that broader meaning.
- Taste dimensions: `semantic_precision`, `ownership_clarity`
- Source intents: `hgcc:60135:8cd3c2d3_8e06772c`
- Related cards: `HG-EXP-246229525D3240AD`, `HG-EXP-2B92AD713B1B4F6E`, `HG-EXP-315C0D0246285E4A`

## `HG-EXP-45A60C9283A39085` - Use representation-specific terminology across a narrow IR abstraction

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Expected domain-clarity correction, though not presented as a functional blocker.`.
- Judgment: When a family of structures, helpers, and comments handles only MEM_REF-based array accesses, use MEM_REF-specific terminology consistently across that family; use ARRAY_REF terminology only where ARRAY_REF is actually accepted or deliberately abstracted together with other forms.
- Reviewer intent: Keep an abstraction's identifiers and comments aligned with the concrete tree representation it actually supports.
- Desired quality: Consistent IR terminology that prevents maintainers from inferring support for an unhandled sibling tree code.
- Rationale: A broad or sibling-code name can cause callers to assume unsupported inputs, overlook necessary extension work, or reuse the abstraction outside its valid domain. Current evidence confirms that ARRAY_REF is a concrete tree code, but it does not establish the historical abstraction's MEM_REF-only implementation.
- Scope: A related identifier and comment family within a GIMPLE or IPA pass that models only MEM_REF-based array-access patterns; excludes multi-representation abstractions.
- Applies by paths: `plugin/**/*.cc`, `gcc/ipa*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`
- Applies by keywords: `MEM_REF`, `ARRAY_REF`, `array_ref`, `array_memref`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - Enumerate the tree codes accepted by every predicate, constructor, and consumer in the affected abstraction.
  - Search affected identifiers and comments for ARRAY_REF-oriented names and compare each occurrence with the implementation's accepted tree-code set.
  - Review all callers after a terminology change and verify that no caller was relying on the broader meaning suggested by the old name.
  - Build the affected component after updating declarations, definitions, type names, comments, and references consistently.
- Counterexamples:
  - An abstraction that validates and handles both MEM_REF and ARRAY_REF may use a documented representation-neutral name.
  - A comment explicitly discussing the difference between MEM_REF and ARRAY_REF should retain both concrete terms.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:60493:7ea19891_90943bca`
- Related cards: `HG-EXP-1878CEA2224B0C6F`, `HG-EXP-2B92AD713B1B4F6E`, `HG-EXP-2E113C61D233E0FA`, `HG-EXP-315C0D0246285E4A`, `HG-EXP-47F3CA4770D64212`, `HG-EXP-954387891102E0C4`

## `HG-EXP-46061212D2325856` - Remove Status Results That Cannot Vary

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Require API cleanup once the constant-outcome and unobserved-result premises are proven; treat the finding as contract clarity rather than, by itself, a runtime-correctness defect.`.
- Judgment: When every supported normal path of an internal helper has the same status outcome and callers cannot act on distinct results, make the operation unconditional and remove meaningless status handling; retain a result when an imposed interface or genuine information-carrying outcome requires it.
- Reviewer intent: Keep internal helper signatures aligned with the outcomes callers can actually observe, especially after validation has been separated from mutation.
- Desired quality: Truthful, minimal function contracts that distinguish validation from unconditional work and contain no dead failure propagation.
- Rationale: A constant success result advertises a failure mode that does not exist, obscures where rejection occurs, and encourages dead branching or propagation. Assertions and unreachable states do not create recoverable outcomes. The exact historical helper contracts are not verified in current source, so this remains a narrowly conditioned review smell.
- Scope: Internal C++ helpers in loop-transformation code whose complete reachable behavior and caller set establish a constant status outcome, including post-validation mutation helpers and PHI-update helpers.
- Applies by paths: `**/*loop*.cc`, `gcc/tree-ssa-loop*.cc`, `gcc/tree-ssa-loop-manip.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `NONE`, `PHI`, `SSA`
- Applies by keywords: `bool`, `create_bufs`, `update_phi_nodes_for_epilog_loop_guard`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Enumerate every return site and exceptional exit, classifying each as normal completion, recoverable failure, assertion, or unreachable state and recording every distinct returned value.
  - Prove that all paths entering mutation complete successfully and that every recoverable prerequisite rejection occurs before helper entry.
  - Inspect every direct, indirect, and nested caller for branching, propagation, logging, cleanup, assertions, or ignored results that depend on the returned value.
  - Remove the status result only after the proof covers the complete helper and caller set, then update declarations, definitions, and all caller-side status handling consistently.
  - If the result is retained, identify the imposed interface constraint, reachable alternate outcome, or information such as whether IR changed that gives it meaning.
  - If a future failure mode is offered as justification, require an implemented branch and a test that exercises it rather than a speculative possibility.
  - Build and run targeted rejection and success tests; where mutation is involved, inspect dumps to confirm rejected inputs remain unmodified.
- Counterexamples:
  - A callback, override, ABI, or other externally imposed interface mandates the status-bearing signature.
  - A supported input can encounter a recoverable error after helper entry, and a caller performs fallback, rollback, cleanup, or propagation based on it.
  - The result communicates information beyond success, such as whether the IR changed.
  - A stable externally consumed interface deliberately represents failure even though one implementation currently returns only success.
  - Tests observing only success do not prove that another supported outcome is unreachable.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63331:0dcf3f9b_ea577e1f`, `hgcc:62594:024f9542_2b8a3848`, `hgcc:62594:6f4b61b7_5342c268`
- Related cards: `HG-EXP-35D4868C94B33778`, `HG-EXP-371EB1D943A01A83`, `HG-EXP-5639AFDECBDCCE79`, `HG-EXP-66E3CC91A77D93F2`, `HG-EXP-9559D73298C82BF6`, `HG-EXP-BEBCEB27537E5133`, `HG-EXP-EC8EF25D8610A669`, `HG-EXP-EE78055EAAD05C6D`

## `HG-EXP-46B6F2BC8AE73CE7` - Constrain file-scope state to its actual consumers

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory encapsulation request, conditional on proving that no external user requires the symbol.`.
- Judgment: For newly introduced or touched file-scope variables, determine whether another translation unit consumes them; if not, give them internal linkage.
- Reviewer intent: Make translation-unit ownership explicit without breaking legitimate external consumers.
- Desired quality: Minimal symbol visibility and clear ownership of mutable file-scope state.
- Rationale: Restricting genuinely local state reduces accidental coupling and symbol exposure. The authoritative checklist supports static linkage for file-local declarations, but the frozen source search found no exact hit establishing whether the reviewed variables have external consumers, so the decision must remain conditional on a reference audit.
- Scope: File-scope plugin settings or mutable state introduced in a C++ implementation unit and suspected to have no external consumers.
- Applies by paths: `hcc1/ipa-struct-reorg.cc`, `hcc1/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `static`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Search the repository for every declaration and use of each affected symbol, including plugin entry points and generated references.
  - If all uses are local, add internal linkage and rebuild and link the plugin.
  - Inspect the resulting symbol table or visibility diagnostics to confirm that the symbol is no longer exported.
  - If cross-unit users exist, place the shared declaration in the appropriate header and document its ownership.
- Counterexamples:
  - Do not add internal linkage to a symbol referenced by another translation unit or looked up by name through a plugin or ABI boundary.
  - Do not hide state that is intentionally shared through a declared subsystem interface.
- Taste dimensions: `ownership_clarity`, `minimal_visibility`, `explicit_invariants`
- Source intents: `hgcc-plugin:63210:518cd368_d1a57bcb`
- Related cards: `HG-EXP-4CC4A78F658EBD5E`

## `HG-EXP-46E524EBA2B25C83` - Make Required-but-Unused Callback Parameters Unambiguous

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `small likely-omission correction`.
- Judgment: For adjacent no-op callback lambdas using ATTRIBUTE_UNUSED, prefer a named required parameter when that is the surrounding form and clarifies attribute attachment; accept an intentionally unnamed parameter when its syntax and local convention are equally clear.
- Reviewer intent: Make no-op callback signatures and unused-attribute attachment clear and locally consistent when the callback interface requires an argument.
- Desired quality: An unmistakable parameter declarator that shows both the required argument and its intentional non-use.
- Rationale: A missing identifier beside an otherwise analogous named declaration can look accidental and obscure what the unused attribute annotates. C++ permits unnamed parameters, so this is a local clarity judgment rather than a universal syntax rule.
- Scope: No-op GCC C++ callbacks with adjacent analogous declarations and a required unused parameter. Current-source evidence demonstrates the named-parameter form in C functions, but does not establish a universal lambda requirement or verify the historical correction.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-poev.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `ATTRIBUTE_UNUSED`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Compare the adjacent callback declarators token by token and identify whether the missing name is the only unexplained difference.
  - Confirm that the callback type requires the parameter and that the lambda body intentionally does not use it.
  - Verify by parsing or compiling the touched translation unit that ATTRIBUTE_UNUSED attaches to the intended parameter.
  - Inspect nearby callbacks to determine whether named or intentionally unnamed parameters are the established local form.
  - If a name is restored, confirm that it remains unused and accurately describes the callback argument.
- Counterexamples:
  - An intentionally unnamed parameter is acceptable when the declarator is unambiguous and neighboring callbacks use the same form.
  - Do not add ATTRIBUTE_UNUSED to a parameter that the callback body actually uses.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:59959:20abb1c7_4c8c2cd6`

## `HG-EXP-47F3CA4770D64212` - Name IR Helpers for Their Demonstrated Semantic Effect

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking, tentative naming direction: request a verb consistent with the demonstrated effect, but do not prescribe an exact replacement or stronger semantic guarantee.`.
- Judgment: Raise a naming concern when a helper's verb suggests formatting or presentation but its body normalizes, constructs, rewrites, or inserts IR; choose a transformation-oriented verb that describes the demonstrated effect without prescribing an unsupported exact name.
- Reviewer intent: Keep helper names aligned with whether their implementations merely present data or semantically transform compiler IR.
- Desired quality: Discoverable helper names whose verbs communicate demonstrated effects without promising an unsupported canonical form or exact replacement.
- Rationale: A presentation-oriented verb can conceal mutation and cause callers or reviewers to underestimate side effects and legality constraints. A transformation-oriented direction is supported, but neither a mandatory replacement verb nor a current naming defect is established by the available evidence.
- Scope: Loop-oriented GIMPLE and SSA helpers whose names imply presentation while their bodies modify PHI-related IR; the evidence does not establish a current defect or one mandatory replacement identifier.
- Applies by paths: `gcc/tree-iv-*.cc`, `gcc/tree-iv-reduce.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `PHI`, `SSA`
- Applies by keywords: `format_phi_nodes`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - Read the complete helper body and classify its behavior as presentation-only, representation normalization, construction, mutation, or a combination of those operations.
  - Compare that classification with the verb in the declaration and at every modified call site.
  - Verify that the selected verb communicates the effect callers must anticipate without promising stronger canonicalization or normalization guarantees than the body provides.
  - Check that the noun phrase still identifies the affected PHI scope and does not overstate operations the helper does not perform.
  - When renaming, update declarations, definitions, calls, function comments, and affected dump labels, then search the touched translation unit for stale uses.
- Counterexamples:
  - A helper that only serializes, prints, lays out, or rearranges presentation data may accurately use a formatting-oriented name.
  - A helper that canonicalizes textual presentation should not be renamed to imply GIMPLE construction or mutation.
  - A transformation with several effects need not use a canonicalization-oriented name when no stable canonical form is established.
  - The evidence supports a semantic naming direction, not a requirement to use one exact replacement verb.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:59933:859111a8_3f2a6fa8`
- Related cards: `HG-EXP-1878CEA2224B0C6F`, `HG-EXP-2F09ADD1C127C567`, `HG-EXP-45A60C9283A39085`, `HG-EXP-714A83243FC9D7F9`, `HG-EXP-D28AE448CEBB73E1`, `HG-EXP-E57FC2938DA33D72`

## `HG-EXP-4813D6512F24C456` - Remove Unused Parameters from Locally Controlled Helpers

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory, non-blocking maintainability cleanup for a locally controlled interface after complete-use analysis establishes that the parameter is unused.`.
- Judgment: Remove an unused formal parameter and its caller arguments from a locally controlled internal helper when the complete implementation does not consume the value and no callback, ABI, generated, or other fixed interface requires the signature.
- Reviewer intent: Keep private helper signatures aligned with their actual data dependencies while respecting imposed calling conventions and hidden uses.
- Desired quality: Minimal, truthful internal interfaces without needless caller obligations or abandoned dependencies.
- Rationale: An unused formal advertises a dependency the implementation does not have, burdens call sites, can conceal incomplete refactoring, and may generate warnings. A reduced current signature is consistent with one historical cleanup but does not prove why it changed or establish that analogous parameters are unused.
- Scope: Private or static C++ helpers whose complete definitions, declarations, and caller sets are available for inspection; exported, ABI-bound, callback, generated, and framework-prescribed signatures are excluded.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-distribution.cc`, `hcc1/**/*.cc`, `hcc1/ipa-linked-list-mempool-opt.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `NONE`
- Applies by keywords: `analyze_data_item_pass_by_addr`, `llnp_def`, `rdg_build_partitions`, `slp_scc_num`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Search the complete helper body, including conditional and macro-expanded branches and forwarded calls, for reads, writes, or address escapes of each questioned formal.
  - Enumerate every declaration, direct call, address-taken use, function-type constraint, callback registration, generated reference, and externally imposed signature before classifying the parameter as removable.
  - Determine whether an override, ABI, function-pointer conversion, callback type, generated interface, or concrete implementation contract fixes the parameter list.
  - When removal is justified, update every declaration and definition and remove the corresponding argument from every caller.
  - Compile the affected target or compiler component so stale declarations and caller arguments become build failures.
- Counterexamples:
  - A callback, override, ABI, function-pointer type, generated interface, or framework contract requires the exact signature even though this implementation ignores one argument.
  - A parameter is consumed only in a conditional configuration or generated body omitted from the reviewed excerpt.
  - A concrete near-term contract can justify retaining a currently unused parameter, but speculative future use cannot.
  - Do not remove a parameter whose value is forwarded, written, or allowed to escape even when it is not read directly in the visible body.
- Taste dimensions: `minimal_dependencies`, `minimal_interfaces`, `truthful_interfaces`
- Source intents: `hgcc-plugin:63925:6eb3b8cf_e6c4e667`, `hgcc-plugin:63925:827d428c_2955720f`, `hgcc:62809:bc2c5f23_990c2c9d`
- Related cards: `HG-EXP-042467DAA1962993`, `HG-EXP-78FD0B18D96B34E2`, `HG-EXP-F025C5BC45E6684C`

## `HG-EXP-49E026008595ABF1` - Enforce caller-initialized output-state preconditions

- Lifecycle: `active`; kind: `invariant`; generality: `case_specific`; enforcement: `Advisory contract hardening; do not require this exact assertion when total assignment or a valid true-input contract removes the hazard.`.
- Judgment: When a helper conditionally changes a caller-supplied flag but relies on a particular default at entry, either enforce that precondition at the boundary or assign the flag on every return path.
- Reviewer intent: Prevent stale caller state from changing semantic interpretation by making a conditionally written output parameter's required entry value enforceable at the helper boundary.
- Desired quality: Helper contracts whose required input state is checked or whose outputs are assigned completely on every path.
- Rationale: If ordinary branches leave a stale flag unchanged, downstream code can interpret a byte count as an element count or otherwise select the wrong semantics. Frozen current source and authoritative guidance confirm \`gcc_assert\` as an invariant check, but they do not verify this helper or identifier; the judgment remains specific to the conditional-output contract shape.
- Scope: IPA helper calls where a reference boolean enters false, exceptional recognition changes it to true, and ordinary allocation branches otherwise leave it unchanged.
- Applies by paths: `hcc1/ipa-linked-list-mempool-opt.cc`, `hcc1/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `gcc_assert`, `is_arg_element_count`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Enumerate every caller and verify the value assigned to the flag immediately before each invocation.
  - Build a branch-and-exit table for the helper showing which paths set the flag true, set it false, or leave it unchanged.
  - Under a checking-enabled build, run focused byte-count and element-count allocation-recognition tests and confirm that valid callers satisfy the asserted entry state.
  - Compare enforcing the precondition with assigning the output on every path, and choose the form that matches the intended caller/callee ownership contract.
- Counterexamples:
  - True is a valid input state that the helper intentionally preserves or refines.
  - The helper assigns the output flag on every normal and exceptional exit, so stale caller state cannot affect interpretation.
  - The condition represents recoverable user input at a public boundary, where a diagnostic or error return is appropriate instead of an internal assertion.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63925:f00538b3_277dacb9`
- Related cards: `HG-EXP-179C76FA0AC2F118`, `HG-EXP-5139EEB5583C0E19`, `HG-EXP-EAD40DF4AE06F851`, `HG-EXP-FE7BDF0028BC094F`

## `HG-EXP-4CC4A78F658EBD5E` - Review Effective File-Scope Linkage Without Redundant Syntax

- Lifecycle: `active`; kind: `review_question`; generality: `gcc_domain`; enforcement: `Require an evidenced file-local-or-shared outcome for matching declarations. When locality is established, require effective internal linkage but not an additional specifier if the enclosing scope already provides it; when sharing is intended, require interface evidence. Treat inline, ownership refactoring, and cleanup as separate review questions unless the new diff independently supports them.`.
- Judgment: For each added or changed mutable namespace-scope variable or ordinary free-function definition in a matching C++ implementation diff, determine its effective linkage and intended consumer boundary. If it is file-local, require internal linkage, accepting an enclosing anonymous namespace as already sufficient and otherwise applying the cited \`static\` convention. If it is shared, require an appropriate header declaration and a concrete cross-translation-unit need. Evaluate \`inline\` and broader state-ownership or lifetime changes separately.
- Reviewer intent: Make the file-local-versus-shared boundary deliberate for new C++ implementation declarations, while accepting an enclosing internal-linkage scope and keeping inlining, state ownership, and lifetime questions separate.
- Desired quality: Implementation-only namespace-scope definitions have effective internal linkage without redundant specifiers; shared definitions have an evidenced header interface; unrelated qualifiers and ownership decisions are justified independently.
- Rationale: Several supplied review threads request \`static\` for unqualified namespace-scope state or free helpers, and the cited checklist distinguishes file-local declarations from shared declarations in headers. One complete context places the questioned helper inside an anonymous namespace, so the evidence supports an effective-linkage outcome rather than an additional specifier in every case. The isolated request that combined linkage and inlining qualifiers gives neither a rationale for \`inline\` nor a resulting declaration, and linkage evidence alone does not establish a general inlining, ownership-refactoring, or cleanup rule.
- Scope: Added or changed mutable namespace-scope variables and ordinary free-function definitions in GCC and GCC-plugin C++ implementation files. The card applies when the reviewer can inspect effective lexical linkage and investigate whether consumers cross the translation-unit boundary; it does not supply a general rule for inlining, state representation, or cleanup timing.
- Applies by paths: `gcc/*.cc`, `gcc/**/*.cc`, `hcc1/*.cc`, `hcc1/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `static`, `inline`, `extern`, `namespace`
- Applies by change_kinds: `implementation`, `interface`, `new_file`
- Checks:
  - Identify every added or changed mutable namespace-scope variable and ordinary free-function definition in the affected implementation files; inspect its lexical scope, explicit specifiers, and any matching declaration to determine effective linkage.
  - Search relevant headers and implementation files for declarations, references, calls, and address uses that could establish a cross-translation-unit consumer; state only what the search establishes.
  - For a file-local definition, verify that internal linkage is already supplied by an enclosing anonymous namespace or by the project's file-local \`static\` convention, and keep any forward declaration consistent.
  - For retained external linkage, verify an appropriate header declaration and a concrete shared consumer or documented external-interface requirement.
  - Review \`inline\`, global-state redesign, and cleanup or lifetime independently; do not infer any of them solely from a linkage finding.
- Counterexamples:
  - A free helper is already enclosed by an anonymous namespace; adding \`static\` solely to obtain internal linkage would be redundant.
  - A variable or function is intentionally declared in an appropriate header and used by another translation unit or documented external interface; making it file-local would break that interface.
  - The available diff does not show enough lexical or reference context to establish the boundary; ask for evidence rather than prescribe a linkage spelling.
  - The declaration is not an ordinary namespace-scope variable or free-function definition, so this linkage judgment does not directly apply.
  - A new diff supplies independent evidence for an inlining, ownership, or lifetime change; evaluate that concern on its own evidence rather than deriving it from linkage.
- Taste dimensions: `bounded_linkage`, `explicit_interfaces`, `effective_semantics_over_spelling`, `evidence_bounded_judgment`, `qualifier_separation`
- Source intents: `hgcc-plugin:63087:9aff5a73_6c1ff19f`, `hgcc-plugin:63210:07c41d18_1405b7aa`, `hgcc-plugin:63210:6c94d862_dda12810`, `hgcc-plugin:63281:0b0ec245_1ac1df7c`, `hgcc-plugin:63281:6858a2d7_62f0bfcb`, `hgcc-plugin:63331:37238ccc_3bd5da7a`, `hgcc:59832:dcaf8770_9abe3cd5`, `hgcc:59832:f93a5a14_e5e8fdca`
- Related cards: `HG-EXP-22FDE816C105DA21`, `HG-EXP-2A3593FCF3863CC3`, `HG-EXP-340094E1713ADDE3`, `HG-EXP-374493C58B79366A`, `HG-EXP-46B6F2BC8AE73CE7`, `HG-EXP-7BD99ED389ACBFB9`, `HG-EXP-DD88F4A7BDC64693`

## `HG-EXP-4ECE4CF1F959F0B4` - Prefer a semantic tree predicate for a single tested property

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Concrete cleanup request treated as required in the source review.`.
- Judgment: When the sole question is whether a valid GCC type node is void, use VOID_TYPE_P rather than spelling the property as TREE_CODE(node) == VOID_TYPE.
- Reviewer intent: Express a void-type query through the GCC predicate that names that property directly.
- Desired quality: Idiomatic, readable tree queries that use the narrowest established semantic abstraction.
- Rationale: The named predicate communicates the tested property and avoids duplicating its representation-level spelling. Frozen current-source evidence shows that direct TREE_CODE comparisons remain appropriate for other compound type classifications, but it does not verify VOID_TYPE_P availability or the reviewed expression, so the preference remains narrow and must be checked against the active headers.
- Scope: GCC-facing plugin code performing a single voidness test on an already valid type node; the evidence does not disallow general TREE_CODE dispatch.
- Applies by paths: `hcc1/*.cc`, `hcc1/ipa-array-remap.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `TREE_CODE`, `VOID_TYPE`, `VOID_TYPE_P`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm that the expression asks only about voidness and is not part of multi-code dispatch.
  - Verify VOID_TYPE_P in the active GCC headers and check its operand requirements before replacing the comparison.
  - Preserve any required null validation and ensure a macro substitution does not introduce repeated evaluation of a side-effecting expression.
  - Build the affected plugin and run its existing type-handling tests after the replacement.
- Counterexamples:
  - A switch or compound condition distinguishes several tree codes; TREE_CODE is the appropriate representation-level dispatch.
  - The node can be null or is not established to be a type; the semantic predicate must not replace required validation.
  - The supported GCC version does not provide a compatible VOID_TYPE_P predicate; historical wording alone is insufficient authority.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63087:66b37fd3_d28f925e`
- Related cards: `HG-EXP-9DBF5B0072E40FA7`

## `HG-EXP-4F076BC4F94133AD` - Validate generic tree values at SSA-only consumption boundaries

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Correctness-protecting nit; require an explicit check unless the interface itself enforces the value kind.`.
- Judgment: At the first boundary where a generic tree value enters SSA-name-only traversal or lifetime APIs, prove that it is an \`SSA_NAME\` through a structural type guarantee or a checking assertion.
- Reviewer intent: Make a generic mapping's value-kind contract explicit where its result first enters operations that accept only SSA names.
- Desired quality: Fail-fast internal diagnostics and a locally visible representation invariant around SSA traversal and lifetime manipulation.
- Rationale: Immediate-use traversal and SSA-name lifetime operations rely on representation-specific invariants; checking at consumption localizes a bad mapping and documents the boundary. Current source demonstrates the general practice of asserting an \`SSA_NAME\` kind, but it does not establish the reviewed map's contract or show the reported post-review assertion.
- Scope: Consumption sites where a generic tree map supplies values to immediate-use traversal or SSA-name lifetime operations.
- Applies by paths: `plugin/hcc1/ipa-lu-data-layout.cc`, `plugin/**/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `SSA_NAME`, `decl_map`, `release_ssa_name`, `TREE_CODE`, `gcc_assert`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every insertion into the generic map and record which tree kinds can be retrieved at the changed consumption site.
  - Locate the first immediate-use, release, cast, or other SSA-only operation and verify a dominating \`SSA_NAME\` check or a type-level guarantee.
  - Exercise a missing or wrong-kind mapping in a checking-enabled targeted test and confirm that failure occurs at the consumption boundary rather than inside a later SSA API.
- Counterexamples:
  - The mapped tree remains generic and never enters an SSA-name-only operation.
  - A typed wrapper makes non-SSA values unrepresentable and validates the kind before map insertion.
- Taste dimensions: `diagnostic_precision`, `explicit_invariants`
- Source intents: `hgcc:60135:0181cdc9_1aa5d38a`
- Related cards: `HG-EXP-092812250ECACC14`, `HG-EXP-2D6651C70FFE6911`, `HG-EXP-368EC5E378F69255`, `HG-EXP-9B3162535E6AED62`, `HG-EXP-AAF5A12318F1E645`

## `HG-EXP-50CCEB5857434233` - Enforce statement kind before kind-specific GIMPLE access

- Lifecycle: `active`; kind: `invariant`; generality: `subsystem`; enforcement: `Correctness-sensitive review request: require local validation or an explicit kind-enforcing contract before assignment-specific access, without asserting an unevidenced failure consequence.`.
- Judgment: A helper that accepts a generic GIMPLE statement and accesses assignment-specific operands should reject non-assignment input at its own boundary unless an explicit typed or asserted contract already establishes the statement kind.
- Reviewer intent: Keep statement-kind preconditions at the helper boundary so reuse or refactoring cannot bypass a caller-only guard.
- Desired quality: Robust GIMPLE helpers whose generic inputs are validated before assignment-specific operand access.
- Rationale: The shown caller checks for an assignment before invoking the helper, but the helper's generic signature does not encode that condition and the helper accesses an assignment operand after only a null check. Keeping the kind guard only at a caller makes the helper boundary depend on current call ordering or future reuse. The evidence supports local precondition enforcement but does not establish a specific failure mode if the condition is violated.
- Scope: Helpers in GIMPLE loop plugin code that accept generic statements and invoke assignment-specific operand accessors.
- Applies by paths: `plugin/**/tree-ssa-loop-*.cc`, `plugin/hcc1/tree-ssa-loop-array-widen-compare.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `gimple`, `GIMPLE_ASSIGN`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Locate the first assignment-specific accessor and determine the statement kind it expects.
  - Inspect the helper entry and confirm that a kind test, checked conversion, or explicit assertion dominates the assignment-specific access.
  - Trace callers to understand the current inputs, but do not treat one caller's short-circuit guard as the contract of a helper that still accepts generic statements.
- Counterexamples:
  - No redundant runtime test is needed when the helper accepts an assignment-specific type whose construction or checked conversion already enforces the kind.
  - An explicit assertion at the helper boundary can be appropriate when fail-fast behavior is deliberately part of the internal contract.
  - The lesson does not apply to an accessor that is valid for every statement kind accepted by the helper.
- Taste dimensions: `explicit_invariants`, `robust_api_boundaries`
- Source intents: `hgcc:60670:5e4dab75_3d4f5c39`
- Related cards: `HG-EXP-0751705CEB5A175A`, `HG-EXP-179C76FA0AC2F118`, `HG-EXP-7EAB7162C9D4906D`, `HG-EXP-83CF83997A730476`, `HG-EXP-9C3C7841FB565163`

## `HG-EXP-5139EEB5583C0E19` - Expose violations of internal SSA helper contracts

- Lifecycle: `active`; kind: `invariant`; generality: `gcc_domain`; enforcement: `Conditional requirement: once the precondition is established, a violation must fail fast; otherwise preserve normal handling for the supported state.`.
- Judgment: When an internal SSA helper's callers or pass ordering establish a node-kind or definition-state precondition, do not convert a violation into an ordinary negative result; expose it with an explicit assertion or an assertion-backed accessor.
- Reviewer intent: Keep internal SSA analysis results truthful by exposing violations of established argument and IR preconditions instead of converting them into ordinary negative answers.
- Desired quality: Truthful analysis results and prompt diagnosis when internal SSA preconditions are violated.
- Rationale: An invalid node kind or missing required definition is not equivalent to a legitimate negative analysis result. Returning normally for both can hide a faulty caller or malformed IR. Apply fail-fast handling only after the visible callers or pipeline establish the state as impossible; the supplied acknowledgments do not establish which final edits were made.
- Scope: Internal GCC SSA analysis helpers with caller- or pipeline-established node-kind and definition-state preconditions; excludes tolerant boundary or recovery APIs.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-tensor-hoist.cc`, `gcc/tree-ssa-loop-manip.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `SSA_NAME`, `SSA_NAME_DEF_STMT`, `gcc_assert`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Enumerate the helper's callers and verify whether each supplies an SSA name and the required definition state.
  - Trace pass ordering or IR construction to determine whether the rejected state is impossible or part of the helper's supported input domain.
  - Classify each early false, null, or unchanged-result return near SSA checks as either a legitimate analysis answer or a precondition violation.
  - Where the state is impossible, verify that an explicit assertion or assertion-backed accessor exposes it; where it is supported, verify that normal handling remains available.
- Counterexamples:
  - A boundary helper explicitly accepts arbitrary trees and returns false for non-SSA input as part of its result domain.
  - An API explicitly supports an absent definition or incomplete-IR state and provides normal recovery for it.
- Taste dimensions: `explicit_invariants`, `truthful_internal_contracts`
- Source intents: `hgcc:59832:c74ace16_9dd3778e`, `hgcc:62594:3023db16_a26f03b8`
- Related cards: `HG-EXP-092812250ECACC14`, `HG-EXP-18BDA412BB0842CC`, `HG-EXP-2D6651C70FFE6911`, `HG-EXP-49E026008595ABF1`, `HG-EXP-65DC96CB8D04E038`, `HG-EXP-9B3162535E6AED62`, `HG-EXP-AAF5A12318F1E645`, `HG-EXP-BDAF7CC295873125`

## `HG-EXP-527024425E0999B7` - Explain an optimization option's transformation boundary

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: Help text for an interprocedural optimization option should identify the relevant computation, its source and destination, and the context used to specialize the transformation, while avoiding claims that all such computations move or that performance necessarily improves.
- Reviewer intent: Let users understand what an optimization pass moves, where it moves it, and which context enables the transformation without reading the implementation.
- Desired quality: Accurate, discoverable option help that describes the pass's defining interprocedural behavior without unsupported guarantees.
- Rationale: A vague transformation label can create mistaken expectations about both behavior and benefit. Naming the callee-to-call-site movement and the context that enables it gives users a useful decision boundary. The frozen upstream search found no exact candidate API and does not independently establish the current option wording.
- Scope: User-facing help for an IPA option whose defining behavior moves qualifying global-dependent checks from callees to call sites.
- Applies by paths: `gcc/*.opt`, `gcc/common.opt`
- Applies by languages: `gcc-option`
- Applies by ir: `IPA`
- Applies by keywords: `Common`, `Optimization`
- Applies by change_kinds: `documentation`, `option`
- Checks:
  - Read the option gate and transformation code and record the computation moved, its original location, its destination, and the qualifying context.
  - Compare each factual claim in the short help text with the implementation and longer documentation; remove claims that apply only to some paths or lack evidence.
  - Build the option-help output and verify that a user can distinguish this pass from generic branch outlining without inspecting source code.
- Counterexamples:
  - Do not require one-line help to describe internal algorithms, cost models, or implementation details that do not change the user-visible transformation boundary.
  - Do not say that every condition is hoisted or promise a performance improvement when eligibility and profitability checks can prevent the transformation.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59464:b0ab6d3f_2632f13b`
- Related cards: `HG-EXP-41C40CD9C1F1ED70`, `HG-EXP-B13294C2B32AE6E4`, `HG-EXP-B71F1A2C1C24D207`

## `HG-EXP-527B8C51563FE679` - Verify who owns log-line termination

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Clarifying correctness question; require a code change only when the current contract or an output test demonstrates malformed separation.`.
- Judgment: For a complete-record logging call, establish whether the API or the format string supplies line termination, then ensure exactly one of them does.
- Reviewer intent: Establish the logging interface's newline contract before changing complete-record call sites.
- Desired quality: Exactly one line terminator per complete log record.
- Rationale: No line terminator can concatenate adjacent records, while two can introduce blank lines. A historical reply asserted that the macro supplies a newline, but frozen upstream verification found no exact API hit, so the current definition or an output test must re-establish the contract.
- Scope: \`HCLOG_LOC\` calls in GCC C++ sources that emit complete log records; raw and incremental output interfaces are excluded.
- Applies by paths: `gcc/bb-reorder.cc`, `gcc/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `HCLOG_LOC`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the current definition and expansion of \`HCLOG_LOC\` in the same revision as the call-site change and determine whether it appends a line terminator.
  - Capture output from two consecutive complete-record calls and assert that it contains exactly two records on two lines with no blank line between them.
  - Inspect the format argument and macro behavior together, confirming that exactly one layer supplies termination.
  - If the current macro definition or an equivalent test is unavailable, leave the contract unresolved rather than requiring a speculative call-site edit.
- Counterexamples:
  - A raw \`fprintf\` call has its own format-string contract and cannot inherit the macro's behavior.
  - An incremental logging API that intentionally assembles one record across calls should not be forced to terminate every call.
  - If the macro already appends a newline, adding \`\\n\` at the call site can create an unwanted blank line.
- Taste dimensions: `api_contract_clarity`, `explicit_invariants`
- Source intents: `hgcc:63642:1dd36167_6bd0fe0b`
- Related cards: `HG-EXP-87F72C75E7C4F8F6`

## `HG-EXP-54ACF757927EFBEF` - Justify constant-valued policy parameters

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Ask for design rationale rather than demanding removal; accept retained parameters when the broader semantic contract is demonstrated.`.
- Judgment: When every evidenced caller passes the same constants to Boolean policy parameters, determine whether they encode a deliberate compatibility or extension contract; collapse them only when no such contract exists.
- Reviewer intent: Distinguish accidental interface generality from deliberate compatibility or extension points when all current callers pass fixed Boolean values.
- Desired quality: A deliberately shaped helper interface whose supported modes and relationship to established behavior are understandable.
- Rationale: Constant-valued parameters can add cognitive and testing surface without serving current behavior, but caller frequency alone does not settle the interface contract. Current GCC source confirms that \`gimple_could_trap_p_1\` exposes \`include_mem\` and \`include_stores\` and that both affect its behavior. That evidence supports retaining analogous switches when compatibility is intentional; the historical concern was resolved by rationale rather than a code change, so it must not become a blanket parameter-removal rule.
- Scope: GIMPLE trap-check helper interfaces in plugin code whose current callers pass fixed Boolean policies and whose design may mirror an established helper.
- Applies by paths: `plugin/hcc1/ipa*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `gimple_could_trap_p_1`, `include_mem`, `include_stores`
- Applies by change_kinds: `implementation`, `interface`, `test`
- Checks:
  - Enumerate all current callers at the review base and record the actual Boolean combinations supplied.
  - Trace each parameter through the helper and identify the distinct behavior controlled by every value.
  - Search current helpers and APIs by symbol and operation to determine whether the interface intentionally mirrors an established semantic contract.
  - Request a concrete compatibility, extension, or testing rationale for unsupported local combinations.
  - If parameters are retained, verify documentation or tests cover the claimed modes; if collapsed, verify that fixing the values preserves every supported caller's behavior.
- Counterexamples:
  - A helper intentionally mirroring an established API whose flags select distinct behavior is not accidental generality merely because one local caller fixes both values.
  - Parameters used by multiple demonstrated call modes do not need a single-caller generality challenge.
  - An anticipated extension without a concrete contract or validation plan does not by itself justify permanent policy switches.
- Taste dimensions: `reuse_existing_abstractions`, `test_oracle_quality`
- Source intents: `hgcc:60493:b19b8205_ab71f7c9`

## `HG-EXP-54EECF975ADBA9EF` - Declare Intentional Debug Helpers with the Dedicated Convention

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory convention request with an explicit request to inspect analogous functions.`.
- Judgment: For a function added specifically as a debugging helper, prefer \`DEBUG_FUNCTION\` over an \`ATTRIBUTE_UNUSED\`-only declaration when current analogous helpers establish that dedicated convention.
- Reviewer intent: Make intentionally debug-only functions recognizable through the project's dedicated declaration convention and apply that choice consistently to genuine analogues.
- Desired quality: Debug helpers whose role and attribute handling are explicit, consistent, and warning-clean.
- Rationale: A dedicated declaration communicates the function's debugging role and centralizes the attributes associated with that role; an unused-only attribute suppresses a diagnostic without conveying intent. Supplied current hits show that \`ATTRIBUTE_UNUSED\` remains legitimate for ordinary unused parameters, but they do not verify current \`DEBUG_FUNCTION\` availability or justify replacing every unused annotation.
- Scope: New or edited static functions whose explicit purpose is interactive or developer debugging in GCC tree-optimization C++ code.
- Applies by paths: `gcc/tree-*.cc`, `gcc/tree-loop-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `ATTRIBUTE_UNUSED`, `DEBUG_FUNCTION`, `add_print_of_loop`
- Applies by change_kinds: `implementation`
- Checks:
  - Search the current tree and affected diff for \`DEBUG_FUNCTION\`, \`ATTRIBUTE_UNUSED\`, and sibling debug helpers; verify that the dedicated convention exists in the applicable C++ area before requesting it.
  - Confirm from callers, comments, or usage that the function is intentionally a debugging entry point rather than an ordinary function that happens to be unused.
  - Inspect analogous debug-only functions in the matched files and require consistent declaration treatment only where their roles match.
  - Build the affected object with warnings enabled and require no unused-function diagnostic or unintended linkage change.
- Counterexamples:
  - An ordinary unused parameter may legitimately use \`ATTRIBUTE_UNUSED\`; it is not a debug function.
  - A helper used during normal compiler execution should not be labeled as a debugging entry point merely to silence a warning.
- Taste dimensions: `diagnostic_precision`, `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:59959:71d54c39_54abe7b1`
- Related cards: `HG-EXP-51570A85CF4D42AF`

## `HG-EXP-5639AFDECBDCCE79` - Align Boolean Analysis-Predicate Names with True-Case Semantics

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Require semantic clarification when a misleading name or polarity can mask an unsupported legality conclusion; otherwise treat additional naming precision as advisory feedback.`.
- Judgment: For a Boolean data-reference helper in loop analysis, name the exact relation that makes it true—including subject, access direction, comparison set, and region—and keep its implementation and every caller aligned with that polarity.
- Reviewer intent: Keep legality-sensitive analysis interfaces trustworthy by making a Boolean helper's name, implementation, and callers express the same true-case relation and polarity.
- Desired quality: Precise, self-explanatory, and reviewable predicate contracts whose names, implementations, and callers agree.
- Rationale: A predicate name is part of its interface. Broad, directionally inaccurate, or polarity-obscuring wording can cause callers to invert a result or assume a stronger legality fact than the implementation proves, particularly for memory-sensitive read-versus-write and statement-versus-loop relationships. No exact current-source analogue was found, so this is limited to the evidenced predicate shape rather than asserted as a universal naming convention.
- Scope: Boolean data-reference helpers in C++ loop-pass code whose names communicate overlap, invariance, modification, or read/write relationships used in transformation decisions. The boundary excludes implementation details that do not affect the observable Boolean contract and helpers whose true case is already unambiguous from a local or established interface.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-group-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `bool`, `is_stmt_read_dr_written_in_loop`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - Write a one-line truth table for the predicate from its name or contract, identifying the subject, access direction, comparison set, region, and true/false meaning.
  - Write the implemented true-case condition in one sentence and compare it with the identifier's grammatical polarity.
  - Trace the implementation and verify that it distinguishes the named access kinds and compares the same objects over the same region.
  - Search every call site, record what each true and false branch assumes, and flag any interpretation broader than the implemented relation.
  - If the contract and implementation differ, rename the helper to its actual result or change the implementation and add a test that distinguishes the competing meanings.
  - After a rename or polarity change, verify that every call site and focused test is updated and that negation does not obscure the contract.
- Counterexamples:
  - A helper name need not encode an implementation detail that cannot affect its observable Boolean contract.
  - A typed interface or adjacent contract that makes the relationship unambiguous can avoid an excessively long function name.
  - A general data-reference enumerator need not use a predicate name implying a read-versus-write decision.
  - A conventional predicate name is acceptable when it has a project-established polarity and every caller follows it, even if a longer name could be more descriptive.
  - A one-use local lambda directly beside its condition has no separate interface that could mislead distant callers.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:59470:6c111cea_0e9ad2f5`, `hgcc:59470:aba8fc19_c2b16671`
- Related cards: `HG-EXP-042467DAA1962993`, `HG-EXP-25F0342E46C84488`, `HG-EXP-46061212D2325856`, `HG-EXP-95169585C1ACF06C`, `HG-EXP-B30FA438EBFA5CED`, `HG-EXP-E8A929FB490BCC6C`, `HG-EXP-EAC37DF6BF3E43A7`

## `HG-EXP-589823F9D41F2123` - Separate an option's value domain from consumer saturation

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `advisory extensibility cleanup`.
- Judgment: For a numeric size-estimate option whose consumers safely saturate or cap their calculations, do not make one consumer's saturation point the parser's maximum; derive the accepted range from the represented quantity and all downstream safety limits.
- Reviewer intent: Review numeric option ranges against the represented quantity and every consumer's safety constraints rather than one calculation's current cutoff.
- Desired quality: A realistic, extensible option contract that accepts all safely representable useful inputs.
- Rationale: Binding the interface range to one current consumer's point of diminishing effect rejects otherwise representable inputs and unnecessarily constrains future consumers. Widening is justified only after auditing storage and arithmetic safety. Frozen verification found no exact current API, and the revised historical upper bound is unavailable, so this is a conditional lesson rather than a claim about a current option.
- Scope: Numeric x86 target-option bounds for size estimates consumed by saturating or capping backend calculations.
- Applies by paths: `gcc/config/i386/*.opt`, `gcc/config/i386/i386.opt`
- Applies by languages: `gcc-option`
- Applies by ir: `TARGET`
- Applies by keywords: `IntegerRange`
- Applies by change_kinds: `option`, `interface`, `documentation`
- Checks:
  - From the option declaration, record the storage type, parser minimum and maximum, default, documentation, and every consumer of the value.
  - For each consumer, calculate overflow, indexing, allocation, and conversion limits and verify that any saturation or cap handles the full proposed accepted range safely.
  - Test values immediately below, at, and above the current effect cutoff, plus the proposed maximum and first rejected value.
  - Confirm that documentation describes the represented quantity rather than implying that the current consumer's saturation point is a physical maximum.
- Counterexamples:
  - Retain a narrower bound when a downstream array index, allocation, conversion, or arithmetic expression cannot safely handle larger values.
  - A cutoff is defensible when the option's documented semantic domain is itself the capped utility rather than an estimate of a potentially larger quantity.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:62082:ec6ace2e_56e5360a`

## `HG-EXP-58D19D67B0B5272E` - Do not force unused operation-specific outputs

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Maintainability request conditional on a complete caller and dereference audit; nullability must not be introduced speculatively.`.
- Judgment: When a shared memory-operation helper produces exit records for only one guarded operation variant, model that output as optional instead of forcing other variants to pass dummy storage, and guard every access in the callee.
- Reviewer intent: Make a shared helper's signature reflect which operation variants actually produce data, avoiding dummy mutable objects while preserving safe access.
- Desired quality: Truthful optional-output contracts, minimal caller state, and consistently guarded dereferences.
- Rationale: A mandatory reference communicates that every caller supplies meaningful output storage, while dummy vectors hide the actual data flow and create unrelated mutable state. Optionality is safe only when every dereference is dominated by the matching operation guard. No exact current signature or caller set was found in the frozen source, so the caller audit is a prerequisite.
- Scope: Shared memory-specialization helpers whose exit-record output is consumed only by a guarded operation variant.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `SSA`
- Applies by keywords: `memcmp`, `memcpy`, `memset`
- Applies by change_kinds: `interface`, `implementation`
- Checks:
  - Enumerate every caller and create a table showing the selected operation variant, the argument supplied, and whether exit records are consumed.
  - Trace every read, write, and dereference of the output in the callee and verify that a guard excluding null-producing variants dominates it.
  - Compile and exercise copy, set, and compare variants, including the real-output and absent-output paths, and confirm that no placeholder collection remains.
- Counterexamples:
  - Keep a required reference when every valid caller must receive the output and absence would violate the helper's contract.
  - Do not make the parameter nullable when any unguarded path can dereference it or when a value object with explicit optional state is the established local abstraction.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`, `local_consistency`
- Source intents: `hgcc-plugin:63281:35915487_29fc3781`
- Related cards: `HG-EXP-8DF0F8A018807B83`, `HG-EXP-8E3507ED309C13D8`, `HG-EXP-9C8F0E03C79979D7`, `HG-EXP-B934E8D5426CCD28`

## `HG-EXP-5CEE648AFACE916E` - Prove predicate implication before removing a disjunct

- Lifecycle: `active`; kind: `review_question`; generality: `gcc_domain`; enforcement: `Advisory cleanup gated on current API-contract evidence.`.
- Judgment: When gimple_has_side_effects is OR-ed with gimple_has_volatile_ops, verify the current contract; remove the volatility disjunct only if the aggregate predicate covers every relevant volatile case and volatility is not needed separately.
- Reviewer intent: Keep GIMPLE inspection logic aligned with current API semantics without encoding a false distinction between aggregate and narrower predicates.
- Desired quality: Minimal predicates whose logical relationships are verified against the current GIMPLE contract.
- Rationale: A redundant disjunct can imply that the aggregate predicate misses a case and can mislead later maintenance. The supplied current source documents gimple_has_volatile_ops and shows uses of gimple_has_side_effects, but its excerpts do not define the implication between them; this card is therefore a verification question, not an assertion about current GCC semantics.
- Scope: GIMPLE inspection conditions combining the aggregate side-effect predicate with the volatility predicate.
- Applies by paths: `gcc/**/*.cc`, `gcc/tree-ssa-abortinsert.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `gimple_has_side_effects`, `gimple_has_volatile_ops`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the current declarations, implementations, and documentation for both predicates and record their behavior for volatile statements.
  - Use a focused selftest or checking-build probe with representative volatile GIMPLE statements to establish the predicate truth table.
  - Search current callers for places that use the predicates together or separately and determine whether separate volatility classification is intentional.
  - Simplify the condition only after proving the implication for every statement kind accepted at that call site, then run the affected pass tests.
- Counterexamples:
  - The aggregate predicate excludes a volatile statement class relevant to the caller.
  - The caller needs to classify, report, or handle volatility separately even when both predicates return true.
  - A different, narrower aggregate predicate is used whose contract does not cover volatile operations.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:62896:834028c4_9da7ab47`
- Related cards: `HG-EXP-810989380C5C7B5A`

## `HG-EXP-5DDC6822ED3C3A22` - Expose printf-style variadic contracts at the declaration

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required`.
- Judgment: For a free or static variadic diagnostic whose second formal parameter is the printf-style format and whose variadic arguments begin at the third, place an equivalent \`format(printf, 2, 3)\` contract on the visible declaration; recalculate the indices for any other signature.
- Reviewer intent: Expose a printf-style helper's argument contract to the compiler so mismatched calls are diagnosed at compile time.
- Desired quality: Statically checked diagnostic formatting with parameter indices that match the visible variadic declaration.
- Rationale: Without a compiler-visible format contract, mismatched specifiers and argument types can compile unnoticed and later produce incorrect output or undefined behavior. The declaration is outside the supplied context, and the frozen upstream search found no exact API hit, so this draft does not claim that the current declaration is missing or that one annotation spelling is canonical.
- Scope: GCC-compatible C or C++ free or static diagnostic helpers whose second formal parameter is a printf-style format and whose ellipsis begins after it; other signatures require separate index calculation.
- Applies by paths: `hcc1/*.c`, `hcc1/*.cc`, `hcc1/*.h`, `hcc1/ipa-array-remap.cc`
- Applies by languages: `c`, `c++`
- Applies by ir: `DIAGNOSTICS`
- Applies by keywords: `format`, `printf`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Locate every visible declaration and definition and confirm that call sites see one effective compiler-recognized format annotation.
  - Count formal parameters and verify that index 2 denotes the format string and index 3 denotes the first variadic argument for the scoped signature.
  - Build a focused compile-only test with format warnings enabled and a deliberately mismatched specifier and argument; confirm that the call is diagnosed.
  - Check for an existing macro or equivalent annotation before adding a duplicate, and recalculate indices for members, wrappers, or different signatures.
- Counterexamples:
  - The function is variadic but does not interpret any argument as a printf-style format string.
  - The declaration already carries an equivalent compiler-visible contract.
  - The format parameter or first variadic argument occupies a different position, so indices 2 and 3 would be incorrect.
- Taste dimensions: `diagnostic_precision`, `explicit_invariants`
- Source intents: `hgcc-plugin:64799:c14af191_8122b0d2`

## `HG-EXP-60F175A4083B0000` - Keep extensible masks wide enough end to end

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: When an execution-resource mask passes through casts, containers, or arithmetic, every intermediate type should represent all bits permitted by the mask's growth contract; use a narrower type only with an enforced range bound.
- Reviewer intent: Detect representation choices that could silently lose execution-resource bits as a target cost model grows.
- Desired quality: An extensible, non-truncating mask representation with explicit bounds when width is intentionally fixed.
- Rationale: A container element or cast narrower than its producer can discard high-order bits. A small current domain shows that values presently fit, but does not establish a durable bound. The frozen upstream snapshot returned no exact API hit, so this card identifies a narrow review question for analogous mask pipelines rather than claiming that current GCC contains or forbids the historical representation.
- Scope: Changes to x86 throughput-model code in which execution-port masks pass through vector elements, casts, or intermediate integer representations.
- Applies by paths: `gcc/config/i386/*.cc`, `gcc/config/i386/i386-features.cc`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `port_mask`, `auto_vec`
- Applies by change_kinds: `implementation`
- Checks:
  - List every producer, cast, container element type, arithmetic operation, and consumer in the mask's data flow; compare each width with the highest bit permitted by the model.
  - For every narrowing step, require either an end-to-end widening or a range check, static assertion, or external-format contract proving that excluded bits are impossible.
  - Run or add a boundary test that sets the highest supported bit, including a bit above 7 when expansion is supported, and verify that it survives collection and consumption.
- Counterexamples:
  - An externally specified eight-bit format is an acceptable narrow representation when all inputs are validated before storage.
  - A temporary intentionally masking out unsupported bits is not accidental truncation when the supported domain and masking operation are explicit.
- Taste dimensions: `explicit_invariants`, `future_extensibility`, `representation_safety`
- Source intents: `hgcc:62082:2fdabbf7_071f0a27`

## `HG-EXP-61D66B0072E9BC37` - Verify loop-trip-count result states before simplifying guards

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `minor contract correction only after the current result-state contract is established`.
- Judgment: Before adding or removing a NULL_TREE guard around number_of_latch_executions, verify the current declaration and every return path. Distinguish a permitted null result from chrec_dont_know and route each documented unavailable or unknown state to the intended fallback.
- Reviewer intent: Make fallback control flow match the current loop-analysis API contract without advertising impossible states or removing a real failure state.
- Desired quality: Contract-accurate and minimal control flow around loop-iteration analysis.
- Rationale: A redundant guard misdocuments an API, but removing a possible-result guard can break fallback behavior. The historical judgment says this API is non-null and uses chrec_dont_know for unknown results, while the available authoritative SCEV page shows a null test around the call and separately identifies chrec_dont_know as unanalyzable. Captured current-source hits concern NULL_TREE returns from unrelated APIs and do not expose the target declaration or implementation. The contract conflict is therefore unresolved and supports a review question rather than automatic guard removal.
- Scope: C++ callers of number_of_latch_executions that select a manual fallback based on unavailable or unknown loop-trip-count results.
- Applies by paths: `hcc1/aremap-utils.cc`, `**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `number_of_latch_executions`, `chrec_dont_know`, `NULL_TREE`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the current declaration and implementation of number_of_latch_executions and enumerate every possible return state.
  - Search current callers of number_of_latch_executions and compare how they distinguish NULL_TREE, chrec_dont_know, constants, and other symbolic results.
  - Trace the changed fallback and verify which documented state is intended to enter it.
  - Add or identify tests for a known trip count and an unanalyzable loop, and add a null-result case only if the current contract permits one.
  - Remove or retain the null guard only after the declaration, implementation, callers, and tests give consistent evidence.
- Counterexamples:
  - A different tree-returning API that explicitly documents NULL_TREE does not establish the contract of number_of_latch_executions.
  - If the current implementation can return NULL_TREE, the guard is not redundant even though chrec_dont_know also represents an unknown analysis result.
  - If the current contract proves a non-null return and identifies chrec_dont_know as the sole unknown state, retaining a null-only fallback obscures the real condition.
- Taste dimensions: `contract_accuracy`, `minimal_control_flow`, `evidence_before_simplification`
- Source intents: `hgcc-plugin:63087:b1d1e1dc_9d04cd5b`
- Related cards: `HG-EXP-3499A521A3A9C608`, `HG-EXP-B3A568EF23AB301E`

## `HG-EXP-62653AD48CB1531E` - Document Positional Results and Failure Sentinels

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Nit-level documentation request when callers can plausibly confuse index and status categories.`.
- Judgment: When an integer-returning helper combines valid positional indexes with a negative failure or not-applicable sentinel, document each result category near the declaration and require callers to handle the sentinel before using the index.
- Reviewer intent: Make a helper's positional results and negative failure sentinel discoverable at its declaration.
- Desired quality: A return contract that callers cannot plausibly confuse with Boolean status or an unchecked index.
- Rationale: Without an explicit contract, maintainers can mistake zero and one for Boolean status values or overlook the negative sentinel, leading to incorrect branching or index use.
- Scope: Locally controlled helpers returning positional indexes plus a negative failure or not-applicable sentinel. The current-source search found no exact API hit, so first prove that these result categories exist in the diff.
- Applies by paths: `hcc1/**/*.cc`, `hcc1/ipa-linked-list-mempool-opt.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `-1`
- Applies by change_kinds: `interface`, `implementation`, `documentation`
- Checks:
  - Enumerate every return expression in the helper and assign a semantic label to each positional and negative result.
  - Inspect the declaration's nearby comment and verify that it states the meaning of every result category rather than merely restating the return type.
  - Inspect every caller and verify that it tests the negative sentinel before treating a nonnegative result as a position.
- Counterexamples:
  - Do not add a redundant numeric-result comment when an enum, optional-like type, or other strong return type already names and enforces every state.
  - A single-purpose Boolean or success/failure return whose semantics are unambiguous from its type and established name does not need a positional-index explanation.
- Taste dimensions: `explicit_invariants`, `discoverable_contracts`
- Source intents: `hgcc-plugin:63925:9a1c18b1_2b267ccb`
- Related cards: `HG-EXP-FE7BDF0028BC094F`

## `HG-EXP-64C0125B49ADD9B8` - Synchronize interface comments with operand roles

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required`.
- Judgment: After a function parameter is renamed or its role changes, update the adjacent contract so every parameter-like name resolves to the implemented interface; retain different conceptual terms only when their distinction is intentional and explained.
- Reviewer intent: Prevent interface changes from leaving comments that name obsolete formal parameters or misstate which operand an analysis consumes.
- Desired quality: Interface-adjacent documentation names real parameters and makes any distinct conceptual terminology explicit.
- Rationale: Stale names send readers looking for nonexistent inputs and can misdescribe the computation being analyzed. The frozen current-source search found no exact API hit, so this card does not claim that the historical function or defect remains present; the authoritative evidence supports only the broader preference for locally consistent naming.
- Scope: Function-leading comments in Tree-SSA loop-optimization C++ changes that rename a formal parameter or change an operand's semantic role.
- Applies by paths: `gcc/tree-ssa-loop-prefetch.cc`, `gcc/tree-ssa-loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `collect_vars_in_computation`
- Applies by change_kinds: `implementation`, `interface`, `documentation`
- Checks:
  - Compare each changed function signature with its leading comment and identify renamed, removed, or role-changed parameters.
  - Search the touched comment for former parameter identifiers and verify that every parameter-like token maps to a current formal parameter or an explicitly defined concept.
  - Trace the described operand through its first substantive uses and confirm that the documented role matches the implementation.
  - Confirm that any intentionally different conceptual term explains its relationship to the actual parameter.
- Counterexamples:
  - A comment may say “base address” while the formal parameter is an expression when the comment clearly defines that conceptual relationship.
  - A terminology difference that is intentional, stable, and explained is not evidence that documentation must mechanically copy an identifier.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:60706:ee3ca2f8_ea8a1c4b`
- Related cards: `HG-EXP-042467DAA1962993`

## `HG-EXP-65DC96CB8D04E038` - Stop nullable operands at recursive traversal boundaries

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `blocking correctness requirement when the current operand contract permits null`.
- Judgment: At the boundary of a recursive dependency walker, validate every operand returned by a nullable generic accessor before tree-code inspection, SSA queries, or recursion; omit the guard only when the current accessor contract and caller prove non-nullness.
- Reviewer intent: Prevent a recursive GIMPLE dependency walk from applying tree or SSA operations to an absent operand.
- Desired quality: Robust traversal of heterogeneous legal statements, with unsupported nullable operands handled conservatively rather than causing an ICE.
- Rationale: Propagating NULL_TREE into tree-code or definition queries can turn an unsupported statement shape into a compiler crash. Current-source evidence confirms that NULL_TREE remains an active sentinel in unrelated Ada frontend code, but it does not verify the current nullability contract of gimple_arg, so that contract must be checked at the touched call site.
- Scope: Recursive GIMPLE dependency walkers using generic argument access across heterogeneous statement kinds. Existing current-source hits demonstrate only generic NULL_TREE usage and do not establish gimple_arg nullability.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-tensor-hoist.cc`, `gcc/testsuite/gcc.dg/tree-ssa/**`
- Applies by languages: `c`, `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `NULL_TREE`, `gimple_arg`, `do_dependent`, `SSA_NAME_DEF_STMT`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Inspect the current gimple_arg declaration, definition, and relevant statement-kind contracts to determine which indices can yield NULL_TREE.
  - Trace every recursive call and verify a non-null check dominates TREE_CODE, SSA_NAME_DEF_STMT, and further operand traversal.
  - Create negative tests with each legal statement shape that can expose an absent argument; confirm the walker rejects it without an ICE under a checking build.
  - Where a guard is omitted, document the typed accessor or dominating statement-kind proof that guarantees a non-null operand.
- Counterexamples:
  - A typed accessor and validated statement kind guarantee a non-null operand for the queried index, making another runtime check redundant.
  - NULL_TREE can arise only from malformed IR that an established checking assertion is specifically intended to diagnose rather than tolerate.
- Taste dimensions: `explicit_invariants`, `defensive_api_boundaries`, `graceful_unsupported_ir_handling`
- Source intents: `hgcc:59832:81f871a9_59e66565`
- Related cards: `HG-EXP-092812250ECACC14`, `HG-EXP-18BDA412BB0842CC`, `HG-EXP-2D6651C70FFE6911`, `HG-EXP-368EC5E378F69255`, `HG-EXP-5139EEB5583C0E19`

## `HG-EXP-66E3CC91A77D93F2` - Pass a prederived SSA operand only when the caller owns it

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory clarity and minor-efficiency refactoring; do not require an interface change when a local pre-loop hoist preserves clearer ownership.`.
- Judgment: When a PHI-search helper recomputes and revalidates the same SSA operand for every candidate, pass a prederived operand from the caller only if every caller can establish the identical value and validity at a dominating point; otherwise hoist the preparation within the helper.
- Reviewer intent: Keep a per-PHI search focused on candidate-dependent work by deriving and validating its invariant operand once at an appropriate boundary.
- Desired quality: A clear helper contract that avoids repeating invocation-invariant SSA preparation inside a candidate loop.
- Rationale: Moving candidate-independent extraction out of a search loop can remove repeated work and expose a precondition. Moving it across the helper boundary is justified only when doing so does not duplicate extraction policy among callers or change validation and failure behavior.
- Scope: File-local C++ helpers that scan guard-block PHIs while deriving the same SSA operand from invocation-fixed LCSSA inputs for every candidate.
- Applies by paths: `gcc/tree-ssa-loop-manip.cc`, `gcc/tree-ssa-loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `PHI`, `SSA`
- Applies by keywords: `PHI_ARG_DEF`, `SSA_NAME`, `LCSSA`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Trace the operand's data dependencies and confirm that its extraction and validity checks depend only on invocation-fixed inputs, not on the current PHI candidate or state mutated by the loop.
  - Enumerate all call sites and determine whether each can derive and validate the identical operand once at a dominating program point.
  - Compare the old and proposed control flow to ensure invalid operands are rejected with the same failure behavior and that candidate-dependent checks remain inside the search loop.
  - Verify that parameters used only to derive the operand can be removed from the callee; if the broader inputs remain necessary, assess whether a local pre-loop hoist is the clearer change.
- Counterexamples:
  - The operand or its validity depends on the current PHI candidate or on state changed during the search, so it must remain candidate-local.
  - Different callers require different extraction or validation policies, making the helper the appropriate owner of that policy.
  - The callee still needs the broader inputs for other work, and passing an additional derived value would widen rather than clarify the interface.
- Taste dimensions: `explicit_invariants`, `minimal_recomputation`, `interface_ownership`
- Source intents: `hgcc:62594:6a9ec19b_c3de68cb`
- Related cards: `HG-EXP-1B1B9EEA18E27895`, `HG-EXP-2A7157F98EAFAE11`, `HG-EXP-46061212D2325856`, `HG-EXP-8A01EA388C39C316`, `HG-EXP-8F2B9906E0A04718`, `HG-EXP-F52718932CB13E34`

## `HG-EXP-6845C1C482EA25EC` - Avoid Duplicate Channels for Owned Loop State

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory interface cleanup unless divergent inputs can cause incorrect analysis.`.
- Judgment: When an analysis object owns the loop state a helper must use, avoid passing that same loop separately unless operating on a distinct loop is intentional and enforced by the interface.
- Reviewer intent: Keep one authoritative channel for related analysis state so a helper cannot receive inconsistent views of the same loop.
- Desired quality: A minimal helper interface with explicit ownership and no redundant state that can diverge.
- Rationale: Passing one logical value through an owning object and a separate parameter creates an unnecessary consistency obligation and permits contradictory inputs. The review checklist supports questioning redundant parameters and repeated ownership logic, but current verification found no exact upstream API hit for this interface, so the judgment is not a universal ban on explicit loop parameters.
- Scope: Plugin loop-analysis helpers receiving both an owning detector object and a loop already stored in that object.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `LOOP`
- Applies by keywords: `loop`
- Applies by change_kinds: `interface`, `implementation`
- Checks:
  - Trace construction of the analysis object and prove whether its loop field is initialized before every relevant helper call.
  - Compare the explicit loop argument with the object's stored loop at every call site, including error and early-return paths.
  - Remove the redundant parameter in a review experiment and verify that every caller can obtain the required loop from the owning object without changing behavior.
  - Identify any call that intentionally supplies a different loop; if one exists, make that relationship explicit in naming, types, or assertions instead of assuming equivalence.
- Counterexamples:
  - The analysis object may legitimately have no associated loop when the helper is called.
  - The helper intentionally relates two different loops, so removing the explicit second loop would erase necessary information.
- Taste dimensions: `ownership_clarity`, `explicit_invariants`
- Source intents: `hgcc:60135:44bc8d70_0fb0c18e`
- Related cards: `HG-EXP-1297B1B5D9A1C42E`, `HG-EXP-741064F1493FD444`, `HG-EXP-C2EFFB3A5755CF56`

## `HG-EXP-697B947B83473099` - Avoid split function context in helpers

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `nit-level interface simplification`.
- Judgment: Mixing an explicit function parameter with cfun or current_function_decl is a review smell: either use the initialized current-function context consistently or make every function-sensitive operation derive from the explicit argument.
- Reviewer intent: Prevent a helper interface from advertising arbitrary-function support while its analysis and bookkeeping depend on GCC's implicit current-function state.
- Desired quality: Every function-sensitive operation in a helper is anchored to one authoritative context.
- Rationale: Traversing one function while range queries or bookkeeping use another context can produce inconsistent analysis, and even identical values make the parameter advertise unsupported flexibility. Current GCC excerpts confirm active use of current_function_decl but do not show the reviewed helper or prove that its explicit argument always equals cfun.
- Scope: IPA helpers invoked under an initialized current-function context whose explicit function argument is used for only part of their work. The supplied current evidence demonstrates the global mechanism, not this helper's consistency.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-linked-list-mempool-opt.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `adjust_value_range`, `cfun`, `current_function_decl`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Inventory basic-block traversal, range queries, declaration lookup, and bookkeeping in the helper, and record which function source each operation uses.
  - Trace all callers; if each passes cfun, remove the redundant parameter and use the initialized context consistently.
  - If arbitrary-function support is required, replace every implicit current-function dependency or establish a scoped context switch, then test a call where the explicit function differs from the prior current context.
- Counterexamples:
  - The helper genuinely operates on an arbitrary function and every query, traversal, and update is keyed from the explicit argument.
  - The API establishes a scoped current-function context from the explicit function before any implicit query and restores it reliably afterward.
- Taste dimensions: `explicit_invariants`, `local_consistency`, `ownership_clarity`
- Source intents: `hgcc-plugin:63925:042e533e_f6faea92`
- Related cards: `HG-EXP-0AED83EC41D9CD26`, `HG-EXP-1A74AA8B4C2BAABA`, `HG-EXP-57283B5D2907B425`, `HG-EXP-9B51D088C15293D7`, `HG-EXP-A5D7279A70AC6A2E`, `HG-EXP-FEBF765146391126`

## `HG-EXP-6C4B91D327B9D189` - Represent Missing Locations with One Typed Sentinel

- Lifecycle: `active`; kind: `case_lesson`; generality: `subsystem`; enforcement: `advisory design preference; require consolidation only after a single absence state and sound equality are demonstrated`.
- Judgment: When one semantic state means that no usable source location exists and value equality is well-defined, represent it with one named typed sentinel and use that sentinel consistently at production and comparison sites.
- Reviewer intent: Centralize a logging adapter's single missing-location state so producers and consumers do not independently encode absence with magic fields or rendered strings.
- Desired quality: Consistent, readable, and type-safe missing-location semantics throughout the adapter subsystem.
- Rationale: Predicates based independently on empty filenames, zero coordinates, or rendered text can drift, disagree, and couple semantic decisions to presentation; a typed sentinel makes the absence contract explicit.
- Scope: Applies to a logging adapter's location-producing and location-testing paths when exactly one state denotes no usable location. Current source confirms direct use of GCC's scalar \`UNKNOWN_LOCATION\`, but it does not verify a custom aggregate representation or its equality semantics.
- Applies by paths: `hclog/hygon-logger-gcc.h`, `hclog/*.h`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`
- Applies by keywords: `Location`, `UNKNOWN_LOCATION`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Enumerate every location-producing and location-testing path in the adapter and classify all magic values, field predicates, and string comparisons currently used to mean absence.
  - Verify that the location type has sound value construction and equality semantics before introducing or comparing a typed sentinel.
  - Search for an existing canonical sentinel or conversion API and reuse it when its type and semantics match instead of adding a parallel abstraction.
  - Exercise the sentinel, valid locations resembling default field values, and every intentionally distinct failure state; verify that rendering occurs only at the presentation boundary.
- Counterexamples:
  - Unavailable, synthesized, invalid, and deliberately suppressed locations carry distinct behavior and must not be collapsed into one value.
  - The location type lacks stable value equality or contains incidental fields that make direct sentinel comparison unsound.
  - The surrounding API already uses a canonical scalar \`UNKNOWN_LOCATION\`; wrapping it in a second sentinel would duplicate rather than centralize the contract.
- Taste dimensions: `explicit_invariants`, `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:62519:1e64003c_3aa93529`

## `HG-EXP-6F22D8F571D331A3` - State contracts for new CFG-recognition helpers

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Direct documentation request covering the newly introduced helper group; require contracts for non-obvious interfaces while excluding trivial accessors.`.
- Judgment: Give newly introduced nontrivial CFG or pattern-recognition helpers function-level contracts that identify their purpose, accepted structural cases, preconditions, return meaning, and unsupported or missing-condition sentinel.
- Reviewer intent: Make the accepted CFG and PHI shapes, preconditions, and sentinel failures of newly introduced recognition helpers visible at their interfaces.
- Desired quality: Understandable and auditable helper interfaces for loop-pattern recognition.
- Rationale: Helpers that traverse loop structure and encode failure with a sentinel are easy to misuse when callers must reconstruct accepted cases from implementation details. Interface-level contracts expose the boundary that recognition code is intended to enforce.
- Scope: Groups of newly added private helpers in plugin loop-pattern recognition where at least one traverses CFG or PHI state or encodes unsupported conditions with a sentinel. Current exact ERROR_MARK hits are from other subsystems and do not verify this plugin's present code or sentinel contract.
- Applies by paths: `plugin/hcc1/tree-loop-distribute-math-patterns.cc`, `plugin/**/tree-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`, `PHI`, `SSA`
- Applies by keywords: `ERROR_MARK`
- Applies by change_kinds: `implementation`, `interface`, `documentation`
- Checks:
  - Identify every newly added nontrivial helper in the affected recognition group and verify that each has a function-level contract rather than relying on a comment for the group as a whole.
  - For helpers inspecting predecessors, successors, PHIs, or loop membership, enumerate the accepted structural cases and compare them with the documented preconditions.
  - Trace every sentinel-producing return and every caller check; verify that the documented return contract distinguishes unsupported input, missing structure, and successful recognition where the implementation does.
  - Reject comments that merely restate the signature or narrate individual lines without defining the callable contract.
- Counterexamples:
  - A private helper that performs an obvious field access with no structural preconditions or exceptional result does not require a redundant function comment.
  - The existence of ERROR_MARK elsewhere in GCC does not establish what a particular plugin helper means by returning it.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:60584:27382bb8_eb9c23a3`
- Related cards: `HG-EXP-328C9C2388FD476F`, `HG-EXP-371EB1D943A01A83`

## `HG-EXP-6FF5DA42E0974CA7` - Changed CFG helper contracts make adjacent comments suspect

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Require a correction once a concrete comment-to-code mismatch is shown; do not request documentation churn when the stated contract remains accurate.`.
- Judgment: Treat an unchanged adjacent contract comment as suspect when a CFG-analysis helper changes parameters, traversed region, rejection conditions, or return semantics; update only the claims invalidated by the implementation.
- Reviewer intent: Keep a CFG-analysis helper's local documentation aligned with its current inputs, traversal boundaries, rejection conditions, and return meaning.
- Desired quality: Accurate local API documentation that describes the behavior maintainers must preserve.
- Rationale: A stale comment can misstate which CFG region is examined, which facts reject a candidate, and what a successful result proves, causing later callers or maintainers to rely on a nonexistent contract.
- Scope: Adjacent contract comments for file-local C++ CFG/SSA analysis helpers. Current upstream evidence contains generic target_bb and true_bb uses but not the historical find_use_p contract or its corrected comment, so the mismatch is not independently verified.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-abortinsert.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `SSA`
- Applies by keywords: `find_use_p`, `target_bb`, `true_bb`
- Applies by change_kinds: `documentation`, `interface`, `implementation`
- Checks:
  - Diff the helper signature against every named parameter and boundary in the adjacent comment.
  - Trace all true and false exits and compare their required dereference, redefinition, side-effect, and path facts with the documented return condition.
  - Inspect callers to determine whether the comment describes the current input roles and analysis region.
  - Verify that the final patch actually contains the corrected comment rather than relying on a review-thread acknowledgement.
- Counterexamples:
  - An internal refactor changes local variable names but leaves the helper's externally relevant contract unchanged.
  - The adjacent comment already describes behavior abstractly and remains accurate after a signature-preserving implementation change.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:62896:e6d6a914_6832db37`
- Related cards: `HG-EXP-7951FCE9F94927FC`, `HG-EXP-E57FC2938DA33D72`

## `HG-EXP-703D035C8362BAC1` - Keep helper names aligned with accepted input shapes

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking naming and interface suggestion; the advertised restriction must agree with implementation.`.
- Judgment: A helper name that advertises a constant-only offset must be backed by an \`INTEGER_CST\` check; if nonconstant integral offsets are accepted, use a name that does not claim constancy.
- Reviewer intent: Let callers infer a decomposition helper's true rejection boundary from its name and implementation.
- Desired quality: Contract-revealing helper names that neither hide nor overstate input restrictions.
- Rationale: A name that hides a real restriction encourages unsupported calls, while a name that claims a narrower contract than the implementation misleads callers in the opposite direction.
- Scope: Tree-expression decomposition helpers in loop-transformation code where the API name distinguishes constant offsets from general integral expressions.
- Applies by paths: `gcc/tree-loop-tile.cc`, `gcc/tree-loop*-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `split_base_and_offset`, `INTEGER_CST`, `INTEGRAL_TYPE_P`
- Applies by change_kinds: `interface`, `rename`, `implementation`, `test`
- Checks:
  - Inspect every acceptance and rejection condition and distinguish \`TREE_CODE == INTEGER_CST\` from the broader \`INTEGRAL_TYPE_P\` test.
  - Enumerate callers and record whether any pass nonconstant integral expressions.
  - Add or run one constant-offset case and one nonconstant integral-offset case to expose the actual boundary.
  - If the contract changes, update the declaration, definition, callers, and tests together; otherwise choose a name matching existing behavior.
- Counterexamples:
  - A generic base-and-offset name is appropriate when all supported integral offset expressions are accepted.
  - An integer-constant-specific name is unsupported when the implementation checks only the offset's integral type.
- Taste dimensions: `contract_revealing_names`
- Source intents: `hgcc:63074:9fcb824d_a84a12e2`
- Related cards: `HG-EXP-8E7391F8AFB3A680`, `HG-EXP-93CC820E23FDE63A`, `HG-EXP-B30FA438EBFA5CED`

## `HG-EXP-714A83243FC9D7F9` - Name Same-Typed Rewrite Operands by Direction

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: A rewrite helper with same-typed source and replacement operands should give those parameters directional names that make the mutation order clear at every call site.
- Reviewer intent: Expose the old-to-new direction of a substitution at the helper interface so callers can verify argument order.
- Desired quality: A self-documenting rewrite API that resists reversal of same-typed operands.
- Rationale: When both operands have the same IR type, type checking cannot catch reversal. Directional names let reviewers validate the operation without reconstructing the helper body. The frozen upstream search found no exact API hit, so this card does not claim a current upstream naming rule.
- Scope: IR substitution helpers in loop-transformation code whose source and replacement operands share the same static type.
- Applies by paths: `**/*loop*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `tree`
- Applies by change_kinds: `interface`, `rename`, `implementation`
- Checks:
  - Read the declaration and implementation and identify which parameter supplies the value being replaced and which supplies the replacement.
  - Inspect every call site and map each argument to that direction without relying on positional memory.
  - Rename the parameters and any stale local documentation consistently, then search the patch for the superseded ambiguous names.
  - Add or inspect a test whose result would differ if the two operands were reversed.
- Counterexamples:
  - Distinct operand types or wrapper types that make reversal impossible can already communicate direction without longer parameter names.
  - A commutative comparison helper has no old-to-new mutation direction and should not be forced into substitution terminology.
- Taste dimensions: `self_documenting_interfaces`, `complete_migrations`
- Source intents: `hgcc-plugin:63331:e441722b_31f8b19a`
- Related cards: `HG-EXP-042467DAA1962993`, `HG-EXP-47F3CA4770D64212`

## `HG-EXP-725A68BE2B162758` - Align deferred-maintenance signaling with actual ownership

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Conditional but substantive correction after the complete maintenance dataflow has been traced: request exact signaling for deferred work or removal of a dead result channel, without prescribing a void contract before that proof.`.
- Judgment: A transformation helper that completes all required CFG and SSA maintenance synchronously should expose no deferred-maintenance result; when work is deliberately deferred, it should return the exact TODO flags that its caller or the pass manager will consume.
- Reviewer intent: Make CFG and SSA maintenance ownership explicit at transformation-helper boundaries so a result represents only work genuinely deferred to a caller or the pass manager.
- Desired quality: One explicit owner for CFG and SSA maintenance, with helper contracts exposing exactly the work still outstanding.
- Rationale: A dead or manufactured TODO result implies pending work where none exists, obscures ownership, and can request redundant cleanup, while an imprecise or removed result can omit maintenance that was genuinely deferred. The available evidence demonstrates the maintenance mechanisms but not every affected helper, so all paths must be traced before changing the contract.
- Scope: GCC-family IPA transformation helpers that mutate CFG or SSA state, perform or delegate repair, and communicate pass-manager TODO maintenance through their callers.
- Applies by paths: `gcc/ipa*.cc`, `gcc/ipa-branch-outline.cc`, `plugin/hcc1/ipa*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `IPA`, `SSA`
- Applies by keywords: `TODO_cleanup_cfg`, `TODO_update_ssa`, `cleanup_tree_cfg`, `execute_lu_layout`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Identify changed helpers that mutate CFG or SSA state and return, accumulate, or expose TODO bits.
  - List every CFG or SSA mutation performed by each helper, the operation that repairs it, and the behavior of every return path.
  - Compare those repairs with pass metadata, execute results, caller accumulation, and pass-manager processing to determine what work remains deferred.
  - Inspect every caller to verify whether cleanup is performed directly or delegated and whether any returned flags are actually consumed.
  - If all relevant paths complete maintenance locally, remove dead status state and unnecessary caller accumulation and prefer a void helper contract; if any path defers work, return its precise TODO bits.
  - Confirm that a shared pass-callback signature or a domain-data result does not independently require the result channel before removing it.
  - Run checking-enabled tests or inspect post-pass dumps to confirm that CFG cleanup and required SSA updates complete without missing or duplicate maintenance.
- Counterexamples:
  - A helper that deliberately defers SSA or CFG repair should return the exact TODO bits required by the caller rather than become void.
  - A helper result used as domain data and never interpreted as pass-manager work is outside this ownership boundary.
  - A pass callback must retain a shared return signature and legitimately returns zero because that implementation performs no transformation requiring maintenance.
  - A helper performs direct cleanup on some paths but intentionally returns accurate TODO flags for other paths; removing the result channel would lose real obligations.
- Taste dimensions: `explicit_invariants`, `ownership_clarity`, `reuse_existing_abstractions`
- Source intents: `hgcc:59464:271ffcd3_fbfb18e3`, `hgcc:60135:6b45db66_6e4840ac`
- Related cards: `HG-EXP-09A3AFD58682B3EB`, `HG-EXP-33EB2BFB975DB5E3`, `HG-EXP-87E7E84E00A0CF3D`, `HG-EXP-9D5A3E19E82C739F`, `HG-EXP-A942192C6DD41380`, `HG-EXP-B13294C2B32AE6E4`, `HG-EXP-CE4AF0B3E581D326`, `HG-EXP-D7DFE614BA7E545A`

## `HG-EXP-72915F9CFC8C87C2` - Prefer established loop traversal facilities

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory_preference`.
- Judgment: Before adding recursive loop-tree walking, search for an established traversal facility and use it when it enumerates the required loop class and order; retain custom traversal when the standard facility cannot express those semantics.
- Reviewer intent: Reuse maintained loop infrastructure when it represents the required traversal semantics.
- Desired quality: Short, conventional loop-pass traversal code with one authoritative implementation of iteration order.
- Rationale: Reusing traversal infrastructure avoids duplicating tree-walking behavior and lets reviewers focus on candidate selection. The frozen source search found no exact candidate API, so the evidence supports a conditional preference to search and compare semantics, not a claim that a particular current iterator is mandatory.
- Scope: Loop-pass candidate discovery that seeks innermost loops in nested loop trees.
- Applies by paths: `hcc1/tree-small-loop-precunroll.cc`, `**/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `loop`
- Applies by change_kinds: `implementation`
- Checks:
  - Search current loop infrastructure by both symbol and operation for iterators or walkers that enumerate innermost loops.
  - Compare the custom and established traversals on a single loop, a two-level nest, a deeper nest, and nests with sibling branches; record any difference in visited loops or order.
  - Verify that replacing recursion preserves iterator lifetime, mutation safety, and candidate ordering required by the pass.
  - Run focused tests covering every loop-tree shape that can distinguish the two traversals.
- Counterexamples:
  - The analysis must visit non-innermost loops or preserve an order the established iterator does not provide.
  - The traversal mutates the loop tree in a way the established iterator's validity contract does not support.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63219:2f133cca_47c32ba9`

## `HG-EXP-741064F1493FD444` - Resolve required-input contracts before analysis initialization

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Blocking when a late nullable exit can strand initialized state; otherwise require an explicit contract decision before demanding removal of the check.`.
- Judgment: For an internal helper whose input is required, express that precondition instead of retaining a late null return; if null is supported, reject it before initializing analysis state or perform matching cleanup on that exit.
- Reviewer intent: Determine whether an internal analysis parameter is truly optional, and ensure the chosen contract cannot leave compiler-analysis state unbalanced.
- Desired quality: Honest internal interfaces and balanced analysis state on every supported exit path.
- Rationale: A late defensive return can falsely advertise optionality and bypass cleanup for analysis state initialized earlier in the function. Resolving nullability at the interface boundary makes both caller obligations and state lifetime auditable.
- Scope: Internal loop-analysis helpers in the compiler-plugin subsystem where a pointer-like loop argument and analysis initialization occur in the same control-flow region.
- Applies by paths: `hcc1/awc-utils.cc`, `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `loop`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Enumerate every call site and declaration comment for the helper, and determine whether a null loop can reach it.
  - Trace control flow from each analysis-state initialization to every return, verifying that each initialized facility is cleaned up on every exit.
  - If null is supported, exercise the null path and verify that it precedes state initialization; if null is forbidden, verify that callers and the interface encode the precondition.
- Counterexamples:
  - An externally supplied optional input is rejected before any analysis state changes.
  - A shared cleanup mechanism provably balances all initialized state on the nullable exit and the interface explicitly documents null as supported.
- Taste dimensions: `explicit_invariants`, `balanced_resource_lifetime`
- Source intents: `hgcc-plugin:63087:183e9df6_acfba322`
- Related cards: `HG-EXP-6845C1C482EA25EC`, `HG-EXP-B934E8D5426CCD28`, `HG-EXP-C2EFFB3A5755CF56`

## `HG-EXP-762AC9D9248BD466` - Encode required vector borrowing with references

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory interface recommendation`.
- Judgment: Prefer a reference parameter for a required \`auto_vec\` input that is borrowed only during the call and is never reseated.
- Reviewer intent: Make required, call-scoped borrowing explicit in a helper's C++ type contract.
- Desired quality: A precise helper interface with minimal pointer ceremony and visible non-null requirements.
- Rationale: A reference encodes required presence and removes repeated dereferencing while leaving ownership with the caller. Current source confirms \`auto_vec\` use and direct argument passing, but it does not establish the historical helper's nullability or lifetime contract.
- Scope: A helper-local \`auto_vec\` borrowing interface in x86 target analysis with required inputs used only during the call.
- Applies by paths: `gcc/config/i386/*.cc`, `gcc/config/i386/i386-features.cc`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `auto_vec`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Inspect every caller and prove that the argument is always present and outlives the call.
  - Inspect the callee for pointer reseating, null checks, ownership transfer, deletion, or storage beyond the call.
  - Choose const qualification from actual mutation behavior, convert the signature and callers, and build every affected call site.
- Counterexamples:
  - Keep a pointer when the input is optional, may be reseated, transfers ownership, or is retained beyond the call.
- Taste dimensions: `ownership_clarity`, `reuse_existing_abstractions`
- Source intents: `hgcc:62082:ba8fcae4_9c3cc240`
- Related cards: `HG-EXP-7C86A0CF71BD98F9`, `HG-EXP-FEDEA885AB74D255`

## `HG-EXP-778A9A7A42FB2994` - Verify Alignment Sentinels Before Removing Guards

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `contract_verification_required_before_simplification`.
- Judgment: Before deleting a zero-result guard after pointer-type checks, verify the current get_pointer_alignment contract and every incoming precondition; remove the guard only if zero cannot occur.
- Reviewer intent: Distinguish a genuinely unreachable zero-alignment branch from a guard that represents unknown alignment or invalid input under the current API contract.
- Desired quality: Validation branches that correspond to reachable API states and make established invariants clear.
- Rationale: Current upstream call sites associate a zero result with the absence of a pointer type, which suggests that a dominating pointer-type proof may make the guard redundant. The excerpted definition and callers do not establish an exhaustive contract for every pointer expression, so the evidence supports a contract-checking question rather than an unconditional removal rule.
- Scope: Memory-operation transformations that query pointer alignment after separately validating operand types.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `get_pointer_alignment`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the definition of get_pointer_alignment at the review base and record every condition under which it can return zero.
  - Trace all incoming paths to the call and verify that the relevant operands are pointer-typed before the alignment query.
  - Compare current callers that test zero with callers that rely on a positive value, including their preconditions.
  - If the guard is removed, run boundary tests using pointer-typed expressions with weak or unknown provenance and confirm unchanged behavior under a checking build.
- Counterexamples:
  - Keep the guard when zero can mean unknown alignment for a valid pointer expression in the relevant API version.
  - Keep the guard when a non-pointer operand can reach the call despite an apparent local type check.
  - Remove it as redundant when the current implementation guarantees a positive bit alignment for every operand admitted by proven preconditions.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc-plugin:63281:ebb07464_8219857c`
- Related cards: `HG-EXP-16DDB23CC09044EC`

## `HG-EXP-78FD0B18D96B34E2` - Require demonstrated consumers for new internal helpers

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory, conditional API-surface challenge: remove or omit the helper only after a complete usage and obligation check, or retain it with a demonstrated consumer and contract.`.
- Judgment: For a newly declared internal helper or accessor with no visible use, perform a complete consumer and interface-obligation search; omit or remove its declaration and dead definition only when no direct, indirect, conditional, coupled, generated, or externally required consumer exists.
- Reviewer intent: Keep plugin-local interfaces no larger than their demonstrated consumers and semantic obligations require.
- Desired quality: A minimal internal API whose helpers and accessors have documented callers, indirect consumers, or required extension contracts.
- Rationale: Even a small unused declaration expands the interface reviewers must preserve and can freeze abandoned or premature semantics. Absence from a local diff or ordinary text search does not prove non-use because callbacks, overrides, generated code, conditional builds, and external obligations can supply consumers.
- Scope: New plugin-local IPA helpers and data-model accessors whose reviewed diff shows no visible consumer.
- Applies by paths: `plugin/hcc1/*.cc`, `plugin/hcc1/include/*.h`, `plugin/hcc1/include/ipa-struct-reorg.h`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `get_base_offset`, `return_escape_reason`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Search the complete patch and affected project's compiled sources and headers for the exact symbol, distinguishing declarations, definitions, direct calls, address-taking, overrides, and registrations.
  - Inspect macro expansions, generated consumers, conditional-compilation branches, and supported build configurations for uses absent from a default search view.
  - Determine whether the helper satisfies a virtual interface, callback table, exported ABI, or documented extension-point obligation.
  - Verify whether the declaration has a definition and whether its visibility is broader than its demonstrated consumer requires.
  - If a consumer is introduced by another explicitly coupled patch in the same atomic series, document that coupling and why the interface cannot be reviewed independently.
  - If no consumer or obligation exists, remove both declaration and dead definition, rebuild the affected plugin, and run its tests; if retained, document the caller and semantic contract.
- Counterexamples:
  - The method implements a required virtual override or callback even though no ordinary call expression names it.
  - A supported conditional build has a caller absent from the reviewed configuration.
  - The declaration is an externally consumed or deliberately retained extension point with a documented contract and consumer.
  - A caller is introduced in another explicitly coupled patch in the same atomic series and the interface cannot be reviewed independently.
- Taste dimensions: `demonstrated_need`, `minimal_api_surface`, `minimal_interfaces`, `reuse_existing_abstractions`
- Source intents: `hgcc:60174:2586fea4_91a44c71`, `hgcc:61074:14285764_da97a53d`
- Related cards: `HG-EXP-08929729C8F93E2B`, `HG-EXP-0F4B5609F1F10570`, `HG-EXP-14BE3F25780D79E6`, `HG-EXP-4813D6512F24C456`, `HG-EXP-B0496905AD09D80B`, `HG-EXP-DDCE4FACADEB4CA9`, `HG-EXP-F0FCC1C31BC09791`

## `HG-EXP-7AA8AA858013045B` - Simplify Fixed Poly-Integer Thresholds Only When Overloads Preserve Intent

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `minor compatibility and style suggestion`.
- Judgment: For a fixed nonnegative threshold passed to known_eq, known_gt, or known_lt, prefer an unsigned literal over an explicit C-style poly_uint64 construction only when the current overload set accepts the literal without ambiguity, narrowing, or semantic change.
- Reviewer intent: Express fixed nonnegative comparison thresholds directly while preserving overload resolution and the intended poly-integer domain.
- Desired quality: Concise, type-clear constant expressions with no unnecessary cast and no change in comparison semantics.
- Rationale: An unsigned suffix can state the threshold's domain directly and remove cast noise, but explicit poly-integer construction remains necessary when the interface or source value requires that representation.
- Scope: Fixed 128- and analogous 256-bit thresholds in vector-loop known comparisons where an unsigned scalar literal may be accepted. The current-source hit shows explicit poly_uint64 construction for a runtime value, so it confirms the API's continued use but not the literal overload assumed by this lesson.
- Applies by paths: `gcc/tree-vect-*.cc`, `gcc/tree-vect-loop-multi-exit-condition.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `known_eq`, `known_gt`, `known_lt`, `poly_uint64`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the current declarations and overloads for the known-comparison function used by the changed expression.
  - Resolve or compile the call with the proposed unsigned literal and verify that it selects the intended overload without ambiguity or narrowing.
  - Confirm that the threshold is fixed, nonnegative, and representable by the chosen unsigned literal type.
  - Check analogous modified fixed thresholds in the same decision block for consistent expression form.
  - Verify that runtime values or representation-changing conversions were not mechanically replaced along with fixed literals.
- Counterexamples:
  - A poly_uint64 construction from a runtime offset is not an unnecessary cast of a fixed literal.
  - Keep explicit construction when overload resolution, range, or representation requirements make the unsigned scalar form invalid or ambiguous.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59959:03e9b853_60600e66`
- Related cards: `HG-EXP-E41ED1220C637714`

## `HG-EXP-7C86A0CF71BD98F9` - Bind temporary GCC vector ownership to lexical scope

- Lifecycle: `active`; kind: `invariant`; generality: `gcc_domain`; enforcement: `required when owned storage otherwise lacks complete cleanup`.
- Judgment: When a local GCC vec acquires backing storage that remains owned by one lexical scope, use a matching RAII container such as auto_vec or demonstrate explicit release on every exit; after conversion, remove only lifecycle operations that RAII actually supersedes.
- Reviewer intent: Make ownership of temporary vector storage explicit and guarantee reclamation across normal, early-return, and repeated-iteration paths.
- Desired quality: Leak-resistant, idiomatic lifetime management with cleanup coupled to the scope that owns the storage.
- Rationale: Operations such as safe_push can allocate storage for a plain vec. In functions with returns, continues, or repeated traversal, manual cleanup is easy to omit and allocations can accumulate. A matching RAII container records the owner and runs cleanup on every scope exit.
- Scope: Scope-owned temporary GCC vectors across compiler and plugin C++ code. Current source demonstrates auto_vec used with safe_push, and the authoritative guidance prefers RAII when lifetimes match; neither fact proves that a particular plain vec leaks without path and ownership analysis.
- Applies by paths: `gcc/*.cc`, `gcc/**/*.cc`, `hcc1/*.cc`, `gcc/tree-loop-tile.cc`, `hcc1/ipa-branch-reorder.cc`, `hcc1/tree-small-loop-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `auto_vec`, `safe_push`
- Applies by change_kinds: `implementation`
- Checks:
  - Classify each changed vector as owning, borrowing, garbage-collected, or transferring its backing storage; do not infer ownership from the declaration alone.
  - Search the vector's uses for safe_push, reserve, or another allocating operation, then enumerate return, continue, break, failure, and normal-exit paths for release or RAII destruction.
  - If converting to auto_vec, verify that storage does not escape and remove redundant initialization or release calls only when the auto_vec contract supplies the same lifecycle.
  - For code executed repeatedly, run a representative repeated-input case under an available leak detector or allocator accounting and confirm that retained storage does not grow per invocation or iteration.
- Counterexamples:
  - The vec is a borrowed view and never owns its backing storage.
  - Ownership is deliberately transferred to a caller or longer-lived object whose contract requires a plain vec.
  - The storage has GCC garbage-collected lifetime or another external owner.
  - A plain vec is required by an interface and explicit release is demonstrably present on every exit path.
- Taste dimensions: `ownership_clarity`, `explicit_invariants`, `local_consistency`
- Source intents: `hgcc-plugin:63087:0e523fb1_9f8957aa`, `hgcc-plugin:63087:50e3aa54_2a47ef7e`, `hgcc-plugin:63087:5191a4d7_c23a2392`, `hgcc-plugin:63219:d9929e2c_81f1ff6f`, `hgcc:63074:986eee0e_0c9221e4`, `hgcc:63074:9d7fa1df_942c224e`, `hgcc:63074:b69493e4_96a8430e`
- Related cards: `HG-EXP-5A172EB2FAE98B72`, `HG-EXP-63904281D232A8DA`, `HG-EXP-63B4F4112510BF53`, `HG-EXP-762AC9D9248BD466`, `HG-EXP-EEC2A53CB5A02691`, `HG-EXP-FEDEA885AB74D255`

## `HG-EXP-877D45D117B475F2` - Avoid round-trip temporaries for in-place tree normalization

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Request simplification when the temporary is a proven pure round trip; do not reject distinct-destination value uses by analogy.`.
- Judgment: When \`STRIP_NOPS\` is used only to update a mutable local and a temporary merely carries the stripped value back into that same local, invoke the macro on the local directly and remove the round trip.
- Reviewer intent: Match the invocation shape to the actual dataflow: update the existing lvalue directly when no separate result is needed, without assuming that every value-context use is invalid.
- Desired quality: Minimal, warning-free, idiomatic tree normalization with no redundant copy.
- Rationale: A temporary used only to copy the normalized value back creates false dataflow and obscures the direct update. Current source contains several standalone invocations and at least one value-initialization invocation, so the evidence supports eliminating a pure round trip but not a blanket ban on value-context use or a universal claim that such use warns.
- Scope: Changed \`STRIP_NOPS\` uses in GCC C++ code where the source and final destination are the same mutable lvalue. Current excerpts do not include the macro definition or diagnostic output and show mixed standalone and value-initialization forms.
- Applies by paths: `gcc/*.cc`, `gcc/tree-loop-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `STRIP_NOPS`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the temporary's definitions and uses and confirm that its only purpose is to receive the stripped value and assign it back to the original local.
  - Inspect the current macro definition and verify that the original local is a mutable lvalue accepted by the macro.
  - Replace the round trip with a standalone invocation on the destination local and compile the changed translation unit with the project's warning settings.
  - Confirm that no later code needs both the original and stripped values and that evaluation count, sequencing, and lifetime are unchanged.
  - Compare the exact proposed form with both standalone and value-initialization uses in the verified source before making any warning claim.
- Counterexamples:
  - Retain a separate result when later code needs both the original tree and a stripped copy.
  - An initialization such as \`tree stripped = STRIP_NOPS (arg);\` has a distinct destination and cannot be rejected solely by this round-trip rule; current source contains that form.
  - Do not apply the lesson to an immutable operand or to a different helper whose contract is purely value-returning.
- Taste dimensions: `reuse_existing_abstractions`, `diagnostic_precision`
- Source intents: `hgcc:63074:81b06db1_9e38d4ac`
- Related cards: `HG-EXP-9B3162535E6AED62`

## `HG-EXP-87E7E84E00A0CF3D` - Return the post-pass work that mutations require

- Lifecycle: `active`; kind: `invariant`; generality: `gcc_domain`; enforcement: `Required once the return-as-flags contract and the mutation's invalidation effects are confirmed.`.
- Judgment: When an unsigned GIMPLE-pass result is consumed as a TODO bitmask, each successful mutation path must return the maintenance flags its IR changes require; zero is appropriate only when no requested post-processing is needed.
- Reviewer intent: Ensure mutation paths communicate required pass-manager maintenance through the callback contract.
- Desired quality: Accurate post-transformation SSA and CFG maintenance.
- Rationale: The pass manager cannot schedule dynamic repair that a consumed result fails to advertise, so an unconditional zero can conceal SSA or CFG mutations. Current evidence confirms the meaning and current use of TODO_update_ssa, but does not establish an out-of-tree helper's caller contract; reviewers must trace that contract before enforcing this judgment.
- Scope: GIMPLE pass callbacks and propagated helper results that the pass manager interprets as TODO flags; ordinary unsigned status APIs and maintenance supplied unconditionally elsewhere are excluded.
- Applies by paths: `hcc1/tree-small-loop-precunroll.cc`, `hcc1/tree-*.cc`, `gcc/gimple-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`, `CFG`
- Applies by keywords: `TODO_update_ssa`, `todo_flags_finish`, `process_function`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Trace the result from the transforming helper through its callers and confirm that it is interpreted as pass-manager TODO flags rather than as an ordinary status value.
  - Enumerate every mutation, no-change, and failure return path; map each mutation to the SSA, CFG, or other analysis state it invalidates.
  - Verify that each mutation path returns or otherwise configures the required maintenance flags, and that no-change paths return zero when no fixed finish flags are needed.
  - Run the affected pass in a checking-enabled compiler and inspect its dump or structural checks for valid SSA and CFG after both transforming and non-transforming inputs.
- Counterexamples:
  - An unsigned helper uses zero as its documented success status and its caller never interprets the result as TODO flags.
  - Fixed pass finish flags already request all required maintenance independently of the helper result, making an additional dynamic flag redundant.
  - The successful path changes only private bookkeeping and does not mutate IR or invalidate pass-manager state.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63219:ca7c0299_505129fa`
- Related cards: `HG-EXP-725A68BE2B162758`, `HG-EXP-9D5A3E19E82C739F`, `HG-EXP-A942192C6DD41380`, `HG-EXP-D7DFE614BA7E545A`

## `HG-EXP-87F72C75E7C4F8F6` - Do Not Force Stream Values Through an Unneeded Wider Type

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `minor cleanup unless the conversion changes observable width or signedness`.
- Judgment: For C++ diagnostic stream insertion, keep an expression's native return type when an existing overload already provides the required representation; add an explicit named conversion only when overload selection or the output contract requires it.
- Reviewer intent: Preserve the expression's native type and make diagnostic conversions carry an actual output-contract purpose.
- Desired quality: Clear, type-preserving C++ diagnostic formatting without redundant or platform-sensitive width conversions.
- Rationale: A redundant cast obscures the source type and can introduce platform-dependent width or signedness behavior without changing intended output. The frozen current-source search found no exact API hit, so this card does not assert that any current cast is redundant; reviewers must resolve the actual return type and overload set first.
- Scope: C++ diagnostic stream insertions whose returned numeric type may already be supported; excludes conversions required by overload resolution or a specified external representation.
- Applies by paths: `gcc/**/*.cc`, `gcc/bb-reorder.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`
- Applies by keywords: `value`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the inserted expression to its declaration and record its exact return type, width, and signedness.
  - List the viable stream insertion overloads for that type and confirm whether removing the conversion changes overload resolution.
  - Compile the affected translation unit with the conversion removed and compare warnings and representative boundary-value output on supported hosts.
  - If conversion is required, use an explicit C++ conversion and verify that its target type follows a documented formatting or interface contract.
- Counterexamples:
  - A fixed-width external output contract can require an explicit conversion even when native insertion compiles.
  - An explicit conversion that resolves a genuine overload ambiguity is not redundant.
  - Removing a cast is unsupported when it intentionally defines truncation, sign handling, or another visible representation change.
- Taste dimensions: `diagnostic_precision`, `explicit_invariants`
- Source intents: `hgcc:63642:98a129c0_7fb50ae9`
- Related cards: `HG-EXP-527B8C51563FE679`

## `HG-EXP-8D16E5A5D28C51C1` - Make specialized build entry points identifiable by filename

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Request a rename when the implementation demonstrably contradicts the filename's generic contract.`.
- Judgment: A build entry point whose configuration or behavior is product-specific should not use a filename that promises a generic upstream build.
- Reviewer intent: Prevent callers from mistaking a product-specific build wrapper for a generic compiler build entry point.
- Desired quality: Consistent and unambiguous naming of build-script interfaces.
- Rationale: A falsely generic filename obscures behavior, invites incorrect callers, and consumes the natural name needed by a genuinely generic entry point.
- Scope: Shell build entry points specialized through product-specific configuration or behavior. The frozen upstream tree contains no exact API hit for this local wrapper, and the general naming guidance does not independently establish the repository's filename convention.
- Applies by paths: `build-script/**/*.sh`, `build-script/build-gcc.sh`
- Applies by languages: `shell`
- Applies by ir: `NONE`
- Applies by keywords: `build-gcc.sh`, `build-hgcc.sh`
- Applies by change_kinds: `build`, `interface`, `rename`, `script`
- Checks:
  - Trace the wrapper's sourced configuration, environment variables, defaults, and invoked compiler to determine whether its behavior is generic or product-specific.
  - Enumerate every caller, documentation reference, and generated command that uses the filename before proposing a rename.
  - Compare sibling entry-point names and verify that the proposed name follows their product-identification convention.
  - After a rename, verify that all callers resolve the new path and that the generic filename remains available for genuinely generic behavior.
- Counterexamples:
  - Keep a generic filename when the wrapper builds unmodified upstream compiler sources without product-specific defaults or behavior.
  - A compatibility alias may retain an old generic name when its deprecation and forwarding behavior are explicit and collision-free.
- Taste dimensions: `deterministic_configuration`, `local_consistency`
- Source intents: `hgcc:57907:dbe1c514_7c96d55c`

## `HG-EXP-8D99E700251B7B9F` - Match a precision bucket with its width query

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Direct correction for this patch shape when the immediate consumer demonstrably requires precision; otherwise treat the accessor choice as a local contract question.`.
- Judgment: When a changed GIMPLE analysis expression feeds a bucket explicitly defined as type precision, use TYPE_PRECISION at that site. Review other width queries independently rather than treating the edit as a general replacement for TYPE_SIZE.
- Reviewer intent: Make the targeted type-width query match the precision property named and consumed by its immediate analysis bucket.
- Desired quality: A width-counting site queries the same type property that its local bucket and downstream calculation claim to represent.
- Rationale: The source window shows one TYPE_SIZE result used as a key in a precision-count map, and the reviewer requested TYPE_PRECISION for that occurrence. The supplied verification contains isolated uses of both accessors but does not establish a GCC-wide contract, special type cases, or a demonstrated cost or legality failure.
- Scope: C++ GIMPLE loop type-promotion analysis in which a changed type-width query immediately keys a precision-counting bucket. It does not establish rules for unrelated width, layout, legality, allocation, or cost consumers.
- Applies by paths: `hcc1/*type-promotion*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `TYPE_PRECISION`, `TYPE_SIZE`, `precision_count_map`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the changed width query to the bucket, comparison, or arithmetic that immediately consumes it.
  - Confirm from local names, comments, and uses that the consumer represents type precision before requesting TYPE_PRECISION.
  - Evaluate the targeted occurrence separately from adjacent TYPE_SIZE uses; do not assume that neighboring queries share its contract.
  - Check that the resulting key type and downstream arithmetic remain consistent with the selected accessor.
- Counterexamples:
  - The width query feeds a consumer that is not defined as a precision bucket, so this singleton does not justify changing it.
  - An adjacent TYPE_SIZE occurrence has a different consumer and was not part of the reviewed query.
  - The bucket name and its consumers disagree about the intended width notion; clarify that local contract before swapping accessors.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc-plugin:63331:6d1eb4c1_d949e756`
- Related cards: `HG-EXP-15234A8EA9FA4008`, `HG-EXP-38FF58E020FCDB4D`, `HG-EXP-6C12A78271769EBD`

## `HG-EXP-8DE6112687106F99` - Localize cohesive optional target-cost data

- Lifecycle: `conflicted`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory design recommendation. Group only after establishing cohesion, and do not prescribe a default or absence representation without auditing consumer semantics.`.
- Judgment: When several new target-cost fields belong to one optional feature and flat placement would make unrelated processor initializers carry placeholders, consider a nested feature block. Choose the representation of nonparticipation only after determining whether consumers must distinguish absent data from an inert or default value.
- Reviewer intent: Localize evolving feature-specific tuning data so unrelated processor definitions do not absorb repeated initializer churn, while preserving the meaning of nonparticipation.
- Desired quality: Extensible target-cost configuration whose structure follows feature ownership and represents unsupported configurations unambiguously.
- Rationale: The reviewed change added a cluster of feature-specific fields to a shared cost aggregate, and the reviewer proposed grouping them to contain later initializer edits. Current-source evidence independently notes that adding a processor-cost field can require changing every table entry. Neither record establishes the final nested structure or whether a shared value or explicit absence is the correct representation for nonparticipants.
- Scope: Target-backend cost aggregates gaining a cohesive cluster of feature-specific parameters used by only some processor descriptions, particularly when aggregate initializers are repeated.
- Applies by paths: `gcc/config/i386/i386.h`, `gcc/config/*/*.h`, `gcc/config/*/*.cc`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `processor_costs`
- Applies by change_kinds: `interface`, `implementation`
- Checks:
  - List the proposed fields, their consumers, and the affected processor initializers; identify which processors actually provide feature-specific data.
  - Verify that the fields share ownership and evolve as one feature rather than merely being adjacent independent costs.
  - Inspect every consumer to determine whether missing feature data must be distinguishable from supported data containing zero or default values.
  - Compare the initializer touch set for flat and grouped representations, including what a later field addition would require.
  - After choosing the representation, verify that participating processors retain their values and that nonparticipating processors cannot be mistaken for supported ones.
- Counterexamples:
  - The fields have independent consumers or lifecycles, so nesting would create artificial coupling.
  - The fields are meaningful for nearly every processor and grouping would not localize initializer churn.
  - A shared default would erase a distinction that consumers use to detect unsupported feature data.
  - Explicit absence is not automatically beneficial when an independent capability gate makes an inert value unambiguous and nullable handling would be redundant.
- Taste dimensions: `deterministic_configuration`, `focused_patches`, `explicit_invariants`
- Source intents: `hgcc:62082:14ae342a_8ce5ad64`
- Conflicting cards: `HG-EXP-948E4F3A157684CD`

## `HG-EXP-8DF0F8A018807B83` - Question iterator parameters reconstructible from a statement

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Raise as a direct but evidence-limited interface simplification request and resolve it by inspecting the callee and mutation order; the source establishes neither mandatory removal for all handlers nor a blanket positional exception.`.
- Judgment: When a plugin transformation passes a statement iterator to a handler even though the associated statement is already available and the caller does not use the cursor afterward, ask whether the handler can derive the iterator locally. Inspect the handler and mutation order before keeping or removing the parameter; an insertion use alone does not prove that local reconstruction is insufficient.
- Reviewer intent: Minimize a GIMPLE transformation handler's interface by deriving its iterator from an available statement when the caller does not need the cursor after the transformation.
- Desired quality: Transformation interfaces carry only positional state whose need cannot be satisfied from values already available at the helper boundary.
- Rationale: The reviewer proposed local iterator reconstruction and identified the lack of a later caller use. The reply reported eliminating an iterator-to-statement round trip but retained the parameter for insertion. The supplied diff window does not include the handler body or the reported revision, and no reviewer response confirms that retention. The record therefore supports a focused interface question, not a proven exception for exact cursor identity or a claim that the parameter was removed.
- Scope: Plugin C++ GIMPLE transformation call paths where a caller has an associated statement, passes a statement iterator into a handler, and does not otherwise consume that cursor after the call.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`
- Applies by keywords: `gimple_stmt_iterator`, `gsi_for_stmt`, `gsi_stmt`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Trace every use of the iterator at the call site and inside the handler, including uses before and after GIMPLE or CFG mutation.
  - Identify the associated statement already available at the boundary and check the local API contract for whether an iterator can be derived from it at the actual point of use.
  - When insertion is offered as justification, compare the incoming and locally derived iterator at that point and require a concrete validity or behavior difference.
  - Check whether a preceding split, move, or removal changes the statement before reconstruction could occur.
  - Inspect all call sites and determine whether any caller observes iterator state after the handler returns.
- Counterexamples:
  - The associated statement is unavailable or no longer valid when the iterator is needed.
  - The local API contract and mutation order demonstrate that reconstruction from the statement cannot identify the required operation point.
  - The iterator is an in/out value whose updated state is observed by the caller.
- Taste dimensions: `interface_minimality`, `reuse_existing_abstractions`, `evidence_discipline`
- Source intents: `hgcc-plugin:63281:f53df090_4448d3a5`
- Related cards: `HG-EXP-33EB2BFB975DB5E3`, `HG-EXP-58D19D67B0B5272E`, `HG-EXP-D17F542A0FFCE920`

## `HG-EXP-8E3507ED309C13D8` - Match collection type to proven uniqueness semantics

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Require an explicit container-semantics and ownership justification; the exact representation remains negotiable.`.
- Judgment: When a collection producer guarantees unique elements and callers only consume the collection, prefer a return-friendly sequence over paying for set semantics; retain a set when deduplication or hashed membership belongs to the contract.
- Reviewer intent: Choose a collection interface whose representation, return behavior, and ownership correspond to the producer's actual uniqueness contract.
- Desired quality: A clear and efficient collection API without unnecessary hashing or misleading set semantics.
- Rationale: Hashing adds no semantic value when duplicates cannot occur, while a sequence can make by-value ownership and traversal clearer. A caller-owned set remains valid when membership semantics or container return constraints require it. Current source confirms that auto_vec is established GCC practice, but it does not verify this helper's uniqueness proof or by-value return requirements.
- Scope: Loop-analysis helpers that collect induction variables from loop-header PHIs and expose the collection to callers.
- Applies by paths: `hcc1/*.cc`, `hcc1/awc-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `PHI`, `SSA`, `LOOP`
- Applies by keywords: `auto_vec`, `hash_set`, `GIMPLE_PHI`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Derive the uniqueness proof from the producer, including whether each distinct loop-header PHI can yield the same logical induction variable.
  - Audit every caller for duplicate suppression, membership queries, ordering assumptions, and random-access needs.
  - Check the target tree's copy, move, and return contracts for each candidate container before selecting a by-value result or output parameter.
  - Exercise multiple-PHI and potential-duplicate cases and verify that the chosen interface preserves the documented result contract.
  - If uniqueness is an invariant, make it visible through documentation, assertions, or tests rather than relying only on the selected container.
- Counterexamples:
  - Keep a hash set when duplicate suppression or fast membership testing is part of observable behavior.
  - Use a caller-owned set when hashed membership is required but returning that set by value conflicts with the container's ownership contract.
  - Do not select a sequence merely because current examples happen not to contain duplicates when the producer cannot guarantee uniqueness.
- Taste dimensions: `explicit_invariants`, `ownership_clarity`, `reuse_existing_abstractions`, `test_oracle_quality`
- Source intents: `hgcc-plugin:63087:52caada0_4995a42f`
- Related cards: `HG-EXP-1297B1B5D9A1C42E`, `HG-EXP-33EB2BFB975DB5E3`, `HG-EXP-58D19D67B0B5272E`, `HG-EXP-5A172EB2FAE98B72`, `HG-EXP-7660710CAAC0A325`, `HG-EXP-B934E8D5426CCD28`, `HG-EXP-C6600435317136A5`, `HG-EXP-D8FDD04284C6589E`, `HG-EXP-ED7CD88313F5B06F`, `HG-EXP-EEC2A53CB5A02691`, `HG-EXP-F52718932CB13E34`, `HG-EXP-F859C68301A8572B`, `HG-EXP-F975940166416056`

## `HG-EXP-8E7391F8AFB3A680` - Make pointer-decomposition contracts explicit

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Resolve the input contract and require coherent successful outputs; broader nesting support is required only when the interface admits nested forms.`.
- Judgment: A pointer-decomposition helper must either validate and document a canonical input precondition or correctly traverse every nested POINTER_PLUS_EXPR form admitted by its interface; on successful return, all requested outputs must describe one coherent decomposition.
- Reviewer intent: Prevent a reusable pointer helper from silently relying on current caller canonicalization and require coherent outputs for every form it claims to support.
- Desired quality: A predictable decomposition interface with explicit input boundaries and well-defined outputs after successful return.
- Rationale: A helper that silently assumes flattened SSA input can fail unexpectedly when reused with a nested tree expression. General traversal avoids that fragility when the interface admits such expressions, while an explicit validated precondition is sufficient for a deliberately narrow helper. The evidence does not establish that outputs must be initialized after failure. Frozen current-source hits demonstrate POINTER_PLUS_EXPR only in an unrelated front-end area and do not verify the decomposition helper or its loop callers.
- Scope: Loop-analysis helpers that split tree pointer expressions into base and offset outputs.
- Applies by paths: `gcc/tree-loop*.cc`, `gcc/tree-loop-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`, `GIMPLE`
- Applies by keywords: `POINTER_PLUS_EXPR`, `split_base_and_offset`
- Applies by change_kinds: `interface`, `implementation`, `test`
- Checks:
  - Enumerate current callers and the tree shapes they can supply, including whether SSA canonicalization is guaranteed at the call boundary.
  - Inspect the traversal to confirm that supported nested pointer additions are fully consumed and their offsets are combined before outputs are assigned.
  - Add a successful nested-expression test and verify the returned base and combined offset, alongside a simple canonical-input test.
  - For every failure return, verify that callers ignore outputs unless the documented contract promises initialization; if it does, test each early-return path.
  - Check that the declaration, implementation, and caller assumptions describe the same accepted input set.
- Counterexamples:
  - A file-local helper explicitly accepts only canonical SSA pointers, validates that precondition, and all callers satisfy it.
  - The contract declares outputs undefined after a false return and every caller branches on the result before reading them.
  - Broader expression support is unnecessary when it would exceed the helper's deliberately validated subsystem boundary.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`, `test_oracle_quality`
- Source intents: `hgcc:63074:b98146f8_97cf4fb7`
- Related cards: `HG-EXP-23425B34F908475B`, `HG-EXP-703D035C8362BAC1`, `HG-EXP-C2EFFB3A5755CF56`, `HG-EXP-CAAF6BA5B91C31FD`, `HG-EXP-EAC37DF6BF3E43A7`

## `HG-EXP-8F2B9906E0A04718` - Keep shared legality helpers free of caller-specific bypass flags

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Accepted design suggestion; require a demonstrated semantic need before expanding the helper contract.`.
- Judgment: Before adding a Boolean that lets one caller bypass a size guard in a shared loop-legality helper, require a distinct semantic contract that cannot be expressed through existing policy inputs.
- Reviewer intent: Protect a shared loop-legality contract from caller-specific modes that merely bypass an existing policy check.
- Desired quality: A stable legality interface whose modes represent distinct semantics rather than individual callers.
- Rationale: A caller-specific bypass expands the behavior matrix for every caller and mixes structural legality with cost policy. Current source confirms a shared three-argument helper with multiple callers and a direct configurable size check, but that snapshot does not forbid a future mode with genuinely distinct semantics.
- Scope: Shared Tree-SSA loop-unroll legality helpers whose proposed new mode only changes enforcement of the existing instruction-size guard.
- Applies by paths: `gcc/tree-ssa-loop-*.cc`, `gcc/tree-ssa-loop-*.h`, `gcc/tree-ssa-loop-manip.cc`, `gcc/params.opt`
- Applies by languages: `c++`, `gcc-option`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `can_unroll_loop_p`, `no_cost_model`, `param_max_unrolled_insns`
- Applies by change_kinds: `interface`, `implementation`, `option`
- Checks:
  - Inspect the helper declaration, definition, and every caller; record the value each caller would pass and which checks that value changes.
  - Separate structural legality checks from the size-policy check and verify that any proposed bypass cannot skip unrelated safety conditions.
  - Demonstrate why existing parameters or an explicit policy input cannot represent the requirement before expanding the shared signature, then compile all affected callers.
- Counterexamples:
  - A new mode has documented operands or invariants that change structural legality rather than only the permitted unrolled size.
  - The existing parameter cannot safely express per-invocation policy and a typed policy object with tested semantics is introduced instead of an opaque caller flag.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:62809:86e1fb75_52496b5c`
- Related cards: `HG-EXP-650DFCDDD3B1AFE5`, `HG-EXP-66E3CC91A77D93F2`

## `HG-EXP-91606FC0AFEB14E9` - Reuse induction facts across a helper boundary

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `request_refactor`.
- Judgment: When a loop helper derives an iterator step while locating an exit iterator and its caller immediately re-derives that step while filling the same metadata record, extend the helper to return or populate the needed facts, or otherwise pass the derived result forward, instead of repeating equivalent analysis.
- Reviewer intent: Pass already-derived iterator facts through the helper boundary so its caller does not recompute the same step while assembling related loop metadata.
- Desired quality: A focused helper interface that reuses induction facts already derived for the same loop and iterator.
- Rationale: The source identifies three overlapping derivations of the same iterator step and proposes collecting the iterator, bound, initial value, and step through the existing discovery helper. That supports removing redundant analysis and caller plumbing, but it does not demonstrate the final refactoring, inconsistent metadata, or failure-atomic output semantics.
- Scope: Plugin loop-analysis code where one decision assembles iterator, bound, initial value, and step for the same loop while overlapping helper calls derive the same step.
- Applies by paths: `hcc1/*precunroll*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `simple_iv`, `get_iv_step`, `iv_info`
- Applies by change_kinds: `implementation`, `interface`, `new_file`
- Checks:
  - Trace the helper call chain for the same loop and iterator, recording which invocations derive the step; require consolidation only when their inputs and requested fact are equivalent.
  - Check whether the discovery helper already has the iterator, bound, initial value, or step that its immediate caller needs, and pass those results forward when doing so removes an equivalent analysis.
  - After the refactor, count equivalent step derivations on that decision path and verify that subsequent checks consume the reused result.
  - If the helper reports success through a boolean and an output record, verify that callers read the record only after success; do not require the record to remain untouched on failure without a separate contract.
- Counterexamples:
  - Calls that analyze different loops or different iterator values are not duplicate merely because they use the same analysis API.
  - Repeated analysis calls that use materially different inputs or request different facts should not be consolidated solely by symbol name.
  - Partial assignment before a helper returns failure is not prohibited by this lesson when callers do not consume the failed result.
- Taste dimensions: `analysis_reuse`, `focused_helper_contract`, `reduced_caller_plumbing`
- Source intents: `hgcc-plugin:63219:698cf25d_1edb9bd8`
- Related cards: `HG-EXP-349D9B53D7088BD9`, `HG-EXP-C6600435317136A5`, `HG-EXP-D3F2E5F5829DDC94`, `HG-EXP-E3577AB02AF8E2B8`

## `HG-EXP-9326FEE9ABEE5BF2` - Expose a dump helper's actual gate

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Clarifying, non-blocking naming question; no prescribed replacement spelling.`.
- Judgment: For a conditional dump helper, ask whether its name identifies the state tested by its predicate; a generic existence word is ambiguous when callers could reasonably infer argument presence, file presence, or dump-output enablement.
- Reviewer intent: Let callers understand the condition guarding diagnostic output without opening a helper or macro to discover what is tested.
- Desired quality: Diagnostic helper names that state their gating condition unambiguously.
- Rationale: Vague predicate names obscure preconditions and invite incorrect reuse. Current-source hits show \`dump_enabled_p\` directly guarding dump operations, and authoritative material distinguishes dump-file and dump-flag conditions, but the evidence does not show the historically reviewed wrapper or establish one mandatory replacement name. The reusable judgment is therefore to align name and gate explicitly.
- Scope: Local wrappers or macros around GCC dump-output calls whose predicate wording can refer to more than one object or state.
- Applies by paths: `gcc/tree-vect*.cc`, `gcc/tree-vect-loop-multi-exit-condition.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`
- Applies by keywords: `dump_enabled_p`, `dump_printf`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - Expand or inspect the helper body and record the exact predicate that controls output.
  - List the plausible subjects of any word such as \`exists\`, \`available\`, or \`enabled\` from a caller's perspective.
  - Compare the helper name with the predicate and request a more explicit name only when multiple interpretations remain plausible.
  - Verify that a proposed rename does not say \`file\` when the implementation actually tests broader dump-output enablement, or vice versa.
  - Inspect callers after renaming to ensure their control-flow reading matches the helper's real condition.
- Counterexamples:
  - The helper is named directly for its enabled-state predicate and has only one plausible interpretation in its local API.
  - A type-specific \`exists\` method has an explicit receiver object, making the subject unambiguous without a longer name.
- Taste dimensions: `diagnostic_precision`, `explicit_invariants`
- Source intents: `hgcc:60290:9890ea35_4d89ef77`
- Related cards: `HG-EXP-56FCBCA49D77D9AC`, `HG-EXP-E4F4990E4B216EC6`

## `HG-EXP-932E05C13C4537E2` - Question Immediate-Length Metadata on Non-Immediate Patterns

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory review question; do not require adding, retaining, or removing the attribute until the local encoding and cited template contract are demonstrated.`.
- Judgment: When a machine-description pattern with no visible immediate operand adds length_immediate, ask what encoding or template contract requires the value; a consumer merely accessing the attribute does not establish that the proposed value is correct.
- Reviewer intent: Challenge an added immediate-length attribute that appears inconsistent with the pattern's operands while checking the specific template dependency offered as justification before deciding.
- Desired quality: Machine-description metadata whose explicit value is justified by the local instruction encoding and directly relevant template contract.
- Rationale: The reviewed variable-count rotate pattern adds an immediate-length value despite having no literal immediate operand. A later reply says a testsuite use of the template accesses the attribute, but the supplied record contains neither that consumer nor the required value semantics, and it contains no subsequent reviewer response. Current-source excerpts show only that other scheduling predicates query length_immediate; they do not establish this pattern's contract.
- Scope: Changes that add or retain length_immediate on x86 variable-count rotate patterns when the explicit value is justified only by an asserted template or test dependency.
- Applies by paths: `gcc/config/i386/*.md`, `gcc/config/i386/sse.md`
- Applies by languages: `text`
- Applies by ir: `RTL`, `TARGET`
- Applies by keywords: `length_immediate`, `nonimmediate_operand`, `set_attr`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the changed pattern's operand constraints and output template and determine whether each alternative encodes an immediate byte.
  - Locate the exact template or test dependency cited in the review and determine how it reads length_immediate and why an explicit value is required instead of the default.
  - Compare the variable-count pattern with its immediate-count sibling and nearby analogous patterns, treating similarity as a review lead rather than proof of the contract.
  - If the encoding or cited consumer is not shown, leave the issue as an open question rather than requiring either retention or removal.
- Counterexamples:
  - A pattern with an explicit immediate whose encoded byte count matches the attribute does not trigger this concern.
  - A supplied template or encoding analysis may justify an immediate-length value even when the visible count operand is non-immediate.
  - A patch that does not alter length_immediate should not be challenged merely because unrelated scheduling descriptions query that attribute.
- Taste dimensions: `metadata_semantics`, `local_consistency`, `evidence_before_assumption`
- Source intents: `hgcc:60123:c10f5a1d_997e3a4a`
- Related cards: `HG-EXP-8187B7040DDAC04F`

## `HG-EXP-9395E4C3BFAEF1B6` - Keep integer-tree conversion guards with the consuming helper

- Lifecycle: `active`; kind: `heuristic`; generality: `gcc_domain`; enforcement: `Advisory contract refactoring; require a correctness fix only when an unguarded reachable conversion or unenforced precondition is demonstrated.`.
- Judgment: When a helper may receive arbitrary GCC integer trees and calls tree_to_shwi, establish tree_fits_shwi_p on the same value inside that helper or make an equivalent representability guarantee explicit and enforced at its boundary.
- Reviewer intent: Make the helper that interprets a potentially arbitrary integer tree own its signed-host representability check unless its interface already enforces that precondition.
- Desired quality: Self-contained conversion safety and cohesive helper contracts.
- Rationale: Keeping the guard beside the conversion prevents a new caller from silently omitting a hidden precondition and lets callers express the requested operation rather than its internal safety mechanics. Contexts with stronger construction invariants may legitimately establish the precondition elsewhere.
- Scope: C++ GCC or plugin helpers that interpret potentially unconstrained integer trees as signed host-wide integers. Current evidence shows an adjacent tree_fits_shwi_p and tree_to_shwi pattern, but it does not establish a universal requirement or verify the historical helper revision.
- Applies by paths: `gcc/**/*.cc`, `plugin/**/*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `tree_to_shwi`, `tree_fits_shwi_p`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - For each affected tree_to_shwi call, trace the possible input trees and determine whether signed-host representability is already an explicit, enforced interface invariant.
  - Verify that tree_fits_shwi_p or an equivalent proof dominates the conversion on the same value and handles the non-representable path.
  - Inspect every caller after moving the guard and remove redundant caller-side checks only when the helper now owns the full decision.
  - Exercise or reason through an out-of-range integer-tree input and confirm that no conversion occurs before rejection.
- Counterexamples:
  - A helper whose input is constructed under a documented and asserted representability invariant need not duplicate the same guard internally.
  - A caller-specific policy check that is semantically distinct from conversion safety should remain at the caller even if the conversion guard moves.
  - Checking only that a tree is an INTEGER_CST is not necessarily a substitute for proving that it fits a signed host-wide integer.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:60135:e04265f6_a981b944`

## `HG-EXP-93CC820E23FDE63A` - Give comparison failure a distinct result

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required for ambiguous result encodings; the particular failure representation is discretionary`.
- Judgment: A comparison helper that can reject or decline unsupported operands must represent that state separately from every valid ordering outcome.
- Reviewer intent: Keep callers from treating an unsupported comparison as a valid ordering when making a loop-legality decision.
- Desired quality: A comparison-helper contract in which failure is distinguishable from less-than, equality, and greater-than.
- Rationale: If the same integer denotes both failure and less-than, callers cannot know whether an ordering was established and may take an unsafe legality path. No exact current-source API was found, so this card does not claim that current upstream GCC has the helper or encoding and remains limited to the evidenced integer-coded comparison shape.
- Scope: Integer-coded comparison helpers used by loop-fusion legality logic when nonconstant or unsupported operands can reach the helper.
- Applies by paths: `gcc/tree-loop-group-tile.cc`, `gcc/*loop*.cc`, `gcc/*data-ref*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `compare_integer_cst`, `INTEGER_CST`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Enumerate the helper's outcomes for less-than, equality, greater-than, unsupported operands, and internal failure; verify that every semantically distinct outcome has a disjoint representation.
  - Inspect every caller's branch or switch over the result and confirm that unsupported inputs reach a conservative failure path rather than a valid-ordering path.
  - Test valid constants in all three orderings plus a nonconstant or unsupported operand, and assert that the latter cannot be observed as less-than, equality, or greater-than.
- Counterexamples:
  - A helper whose enforced parameter types make comparison total does not need a failure value.
  - A separate boolean, optional value, status object, or out-parameter already distinguishes failure and satisfies the boundary without a new integer sentinel.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:63074:c820cc99_3879bd4a`
- Related cards: `HG-EXP-03933C91D09B3F86`, `HG-EXP-25F0342E46C84488`, `HG-EXP-703D035C8362BAC1`

## `HG-EXP-948E4F3A157684CD` - Model optional processor cost blocks with explicit absence

- Lifecycle: `conflicted`; kind: `case_lesson`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: When a cost-model sub-block is meaningful for only some processor models, use an absence-capable interface and require consumers to handle absence instead of populating meaningless data solely to satisfy every initializer.
- Reviewer intent: Represent optional target cost data so consumers cannot mistake placeholder values for actual support.
- Desired quality: An explicit, auditable support boundary for processor-specific cost data.
- Rationale: Always-present storage blurs whether a processor supports the model and creates dummy initialization work; explicit absence makes the support decision visible at use sites. Current source confirms pointer-based processor-cost interfaces and nullable global cost pointers, but it does not verify the historical optional sub-block or its consumer behavior, so every dereference still requires review.
- Scope: Optional substructures added to x86 processor cost configuration when only a subset of processor models has meaningful values.
- Applies by paths: `gcc/config/i386/i386.h`, `gcc/config/i386/*.h`, `gcc/config/i386/*.cc`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `processor_costs`
- Applies by change_kinds: `interface`, `implementation`
- Checks:
  - Enumerate processor initializers and document which models genuinely provide the cost data and which do not.
  - Trace every producer, stored pointer, and dereference; require an explicit absence check or documented fallback before use.
  - Verify lifetime, constness, and table initialization, then exercise at least one model with data and one model without it.
- Counterexamples:
  - The data is mandatory for every processor model and a shared non-null default has defined semantics.
  - Consumers cannot safely continue without the data, making nullable representation an avoidable source of failure rather than a truthful capability boundary.
- Taste dimensions: `explicit_invariants`, `deterministic_configuration`
- Source intents: `hgcc:62082:4fb5b328_89b7e150`
- Conflicting cards: `HG-EXP-8DE6112687106F99`

## `HG-EXP-95169585C1ACF06C` - Carry Control-Flow Roles Through Helper Parameter Names

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory consistency nit.`.
- Judgment: For same-typed transformation inputs that belong to different CFG regions, use role-revealing parameter names consistently in declarations, definitions, and call sites; avoid generic or misspelled names that erase the distinction.
- Reviewer intent: Keep role-based naming consistent across a transformation helper so same-typed inputs cannot be confused at its interface.
- Desired quality: Semantically precise and searchable parameter names that reveal the CFG region served by each collection.
- Rationale: Compatible vectors and maps can be interchanged without a type error. Consistent region-based names expose that mistake during review and let readers follow each collection across helper boundaries.
- Scope: Loop-transformation helper interfaces that thread same-typed statement and SSA-remapping collections for distinct CFG regions.
- Applies by paths: `plugin/hcc1/tree-loop-*.cc`, `plugin/hcc1/tree-loop-distribute-math-patterns.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `control_loop_check`, `iv_exit_map`, `iv_exit_stmts`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - Compare each changed parameter name across declarations, definitions, comments, and every call site; require one consistent spelling.
  - Map every actual argument to its source collection and verify that its CFG role agrees with the formal parameter name.
  - Search the surrounding file for stale spellings after the rename and inspect each hit rather than assuming a mechanical replacement was complete.
  - Verify that the implementation writes or consumes the region named by the parameter.
- Counterexamples:
  - A helper with only one unambiguous collection need not use a verbose region qualifier.
  - Do not rename unrelated dependency data merely because it uses a shorter name when its role is already unambiguous from the local interface.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:60584:9c685fcf_670b5718`
- Related cards: `HG-EXP-0DB507B7A41D7E47`, `HG-EXP-5639AFDECBDCCE79`, `HG-EXP-B6244CC0DA9FB380`, `HG-EXP-F567F942EB8DE874`

## `HG-EXP-951AC6E4C776CF0A` - Trust successful typed safe casts

- Lifecycle: `active`; kind: `heuristic`; generality: `gcc_domain`; enforcement: `Low-priority, review-requested maintainability cleanup; redundant checks are not by themselves a correctness blocker.`.
- Judgment: After \`safe_dyn_cast\<T \*\>\` returns non-null, do not repeat a tag or code test whose sole purpose is to prove that the object is a \`T\`; retain checks for independent operand, CFG, state, or semantic requirements.
- Reviewer intent: Let typed GCC casting APIs carry the invariants they guarantee so guards express only real failure conditions.
- Desired quality: Casting guards are concise, idiomatic, and retain checks only for facts not established by the cast result.
- Rationale: A successful typed dynamic cast already establishes the requested runtime type, so repeating its type tag adds no protection and can obscure the null failure path. Current upstream examples consume \`safe_dyn_cast\` results after null checks without repeating a kind test, although the historical simplified guard itself is not present in the supplied revision evidence.
- Scope: GCC C++ code using \`safe_dyn_cast\` where a following guard repeats the requested dynamic type's discriminator.
- Applies by paths: `hccx/elunswitch.cc`, `**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `safe_dyn_cast`, `GIMPLE_COND`, `gcond`
- Applies by change_kinds: `implementation`
- Checks:
  - For each changed \`safe_dyn_cast\` guard, identify every conjunct and state which invariant it establishes.
  - Remove a conjunct when it merely repeats the target type's tag, then compile with checking enabled and run the focused pass tests.
  - Retain and test predicates that validate operands, edge shape, ownership, pass state, or another property not implied by the target type.
  - Confirm that the null path still prevents every dereference of a failed cast.
- Counterexamples:
  - A raw \`gimple \*\` is inspected without a typed cast, so a \`gimple_code\` test is the operation that establishes the statement kind.
  - A predicate checks an operand form, CFG relationship, or pass-specific state that a successful cast does not guarantee.
  - The cast result can become invalid through an intervening mutation before it is consumed.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63272:f284ec69_c71f9fcd`
- Related cards: `HG-EXP-179C76FA0AC2F118`, `HG-EXP-2A7157F98EAFAE11`, `HG-EXP-9C3C7841FB565163`, `HG-EXP-E14C068AFF669350`

## `HG-EXP-954387891102E0C4` - Use semantic zero predicates for tree offsets

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Correctness-oriented but narrowly evidenced request; require the idiom when the operand is demonstrably an integer offset.`.
- Judgment: After confirming that a memory-reference offset has integer-tree semantics, test zero with \`integer_zerop\` rather than comparing it with a hand-selected zero node.
- Reviewer intent: Express an integer-zero requirement through the established semantic predicate instead of coupling recognition to a manually selected zero node.
- Desired quality: Idiomatic and explicit validation of integer-valued zero offsets.
- Rationale: The semantic predicate states the actual requirement and avoids coupling recognition to a particular zero-node choice. It also keeps the zero check separate from the positional proof that the tested operand is the offset.
- Scope: Zero-offset \`MEM_REF\` recognizers in plugin C++ code after the offset operand's role and integer semantics are established.
- Applies by paths: `plugin/hcc1/ipa_ifcombine.cc`, `plugin/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `MEM_REF`, `integer_zerop`
- Applies by change_kinds: `implementation`
- Checks:
  - First verify from the IR contract that the tested operand is the integer-valued offset rather than the pointer base.
  - Locate comparisons against a manually chosen zero node and determine whether they are intended to test numeric integer zero.
  - Use \`integer_zerop\` only after the operand kind and position are validated.
  - Exercise canonical zero, nonzero, and wrong-shape operands so the predicate change cannot hide an operand-role error.
- Counterexamples:
  - A check that intentionally requires exact node identity rather than numeric zero should not be replaced without preserving that requirement.
  - Pointer-null, floating-point-zero, or non-integer predicates require their own semantic APIs and are outside this lesson.
- Taste dimensions: `explicit_invariants`, `idiomatic_api_use`
- Source intents: `hgcc:60493:588180a5_1ade690c`
- Related cards: `HG-EXP-1878CEA2224B0C6F`, `HG-EXP-45A60C9283A39085`, `HG-EXP-635DF7A3F553070D`, `HG-EXP-7E7B46230A7AA3FD`

## `HG-EXP-9559D73298C82BF6` - Keep documented return sets aligned with reachable control flow

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Documentation-correctness request contingent on a proved unreachable fallback.`.
- Judgment: A function's documented return set should contain only values reachable under its current control flow; remove a fallback result once unexpected states are deliberately made unreachable.
- Reviewer intent: Reconcile a helper's documented result set with its implementation whenever a control-flow change makes a former fallback unreachable.
- Desired quality: Interface documentation that accurately exposes reachable results and the invalid-state boundary.
- Rationale: Advertising an impossible result misleads callers and obscures the stronger invariant enforced by the implementation. No exact current-source hit for the helper was found, so this card does not assert that the historical mismatch remains in current GCC-related code.
- Scope: Documented result sets for plugin pass-type conversion helpers after their default control-flow behavior changes.
- Applies by paths: `hcc1/passes-plugin-utils.cc`, `hcc1/*plugin*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `get_pass_type_str`
- Applies by change_kinds: `documentation`, `implementation`, `interface`
- Checks:
  - Enumerate every return statement and reachable switch branch in the changed helper, then compare that set with each documented return value.
  - Exercise every valid input variant and verify the observed strings match the documented set.
  - Search callers and tests for dependence on the former fallback before removing it from the contract.
  - Review the implementation, documentation, and expected-output tests in the same patch so none retain a contradictory result set.
- Counterexamples:
  - Retain and document an unknown result when unrecognized values are valid inputs and the fallback remains executable.
  - Do not infer impossibility merely from current test coverage when values can arrive from an external, versioned, or forward-compatible interface.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc-plugin:64139:1d338a8b_1a4bc1c5`
- Related cards: `HG-EXP-46061212D2325856`

## `HG-EXP-97E30A78725D0A5E` - Prefer the PHI-specific accessor for an immediate PHI result

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Direct local API-use correction for the reviewed patch shape, not a domain-wide correctness invariant.`.
- Judgment: When code immediately reads the result of a node known to be a \`gphi\`, prefer \`gimple_phi_result\` to make the PHI-specific operation explicit; treat this as a local API-clarity choice, not proof that generic left-hand-side access is invalid.
- Reviewer intent: Express an immediate read of a known PHI node's result with \`gimple_phi_result\`.
- Desired quality: Clear local API usage that names the PHI-result operation without asserting an unsupported correctness difference.
- Rationale: The review requested replacing a generic left-hand-side read immediately after creating a PHI node, and the author accepted the substitution. Supplied documentation defines \`gimple_phi_result\` as returning the SSA name created by a PHI, and a current-source excerpt demonstrates that accessor on a \`gphi\`. Neither the thread nor the verification evidence shows that generic result access is unsafe or that the typed accessor is mandatory outside this direct pattern.
- Scope: Direct result extraction from a known or just-created \`gphi\` in plugin loop-transformation code; generic GIMPLE utilities are outside the evidenced boundary.
- Applies by paths: `hcc1/tree-loop-*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `PHI`, `SSA`
- Applies by keywords: `create_phi_node`, `gimple_get_lhs`, `gimple_phi_result`, `gphi`
- Applies by change_kinds: `implementation`, `new_file`
- Checks:
  - Look for an immediate result extraction from \`create_phi_node\` or from a value whose type or local precondition establishes that it is a \`gphi\`.
  - Confirm that the desired value is the PHI node's SSA result and that the targeted revision provides \`gimple_phi_result\` for that operand.
  - For that direct pattern, prefer the PHI-specific accessor while leaving the surrounding data flow unchanged.
  - Retain a generic accessor when the code intentionally handles several GIMPLE statement kinds or has not established a PHI-node precondition.
- Counterexamples:
  - A shared helper accepts assignments, calls, PHIs, and other GIMPLE statements, so a PHI-only accessor would not express its contract.
  - The operand is not known to be a \`gphi\`, or the targeted API does not provide the typed accessor for the available representation.
- Taste dimensions: `precise_api_usage`
- Source intents: `hgcc-plugin:63331:a67c52c2_0f4869ab`
- Related cards: `HG-EXP-368EC5E378F69255`, `HG-EXP-C1308962DED83B20`, `HG-EXP-E14C068AFF669350`

## `HG-EXP-9B3162535E6AED62` - Question redundant no-op stripping in SSA traversal

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory localized simplification only after caller, representation, and recursion audits establish redundancy; no behavioral failure is presumed.`.
- Judgment: A STRIP_NOPS call at the entry to an SSA-chain helper is suspect when every caller already supplies an SSA_NAME in normalized GIMPLE form and recursion explicitly follows conversion definitions; remove it only after proving both conditions.
- Reviewer intent: Avoid entry normalization that obscures an SSA helper's actual input contract and duplicates explicit traversal of conversion definitions.
- Desired quality: A lean, predictable, representation-aware SSA def-use traversal with one explicit input contract and tested conversion behavior.
- Rationale: Entry stripping adds no supported behavior under those invariants and can blur which representations the helper accepts. The available current-source evidence concerns unrelated uses rather than this traversal contract, so the judgment remains a cautious, localized simplification rather than a general prohibition.
- Scope: IPA helpers that start from an SSA name in normalized GIMPLE assignment form and recursively traverse defining statements with explicit handling of conversion definitions.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `CONVERT_EXPR`, `NOP_EXPR`, `SSA_NAME`, `STRIP_NOPS`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect every caller and prove that each entry value satisfies the helper's SSA_NAME precondition in the relevant normalized GIMPLE form.
  - Trace the operand's producer and establish whether nested no-op or conversion wrappers can still occur at that program point.
  - Enumerate recursive cases and subsequent RHS-code dispatch, confirming that every intended NOP_EXPR and CONVERT_EXPR definition is followed explicitly.
  - Remove only the entry-level STRIP_NOPS operation, then compare pass dumps or focused results for direct SSA values and representative NOP_EXPR and CONVERT_EXPR definition chains.
  - If any caller supplies a wrapper tree, retain normalization or explicitly revise the helper contract and add a test for that representation.
- Counterexamples:
  - A generic tree helper that intentionally accepts nested NOP_EXPR or conversion wrappers before SSA construction may require STRIP_NOPS.
  - Entry normalization is not redundant when recursion does not explicitly traverse the corresponding conversion definitions.
  - Do not remove stripping when a wrapper changes the type or otherwise carries semantics that later traversal does not preserve.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`, `test_oracle_quality`
- Source intents: `hgcc-plugin:63228:27224f33_346df575`, `hgcc-plugin:63228:d47e2704_904ac9b3`
- Related cards: `HG-EXP-10A1059D8DDC8CD5`, `HG-EXP-1B4B49412CAC44A9`, `HG-EXP-23CB7CD41C135596`, `HG-EXP-4F076BC4F94133AD`, `HG-EXP-5139EEB5583C0E19`, `HG-EXP-77D8F4D4C1009D10`, `HG-EXP-877D45D117B475F2`, `HG-EXP-97304F5AEE4E8AD6`, `HG-EXP-AAF5A12318F1E645`, `HG-EXP-FBF27423119F771E`

## `HG-EXP-9B51D088C15293D7` - Contain specialized declaration support instead of weakening a shared precondition

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Strong scope-containment challenge; require a caller audit or an explicitly restricted companion path before broadening the precondition.`.
- Judgment: When one optimization needs a declaration kind excluded by a shared helper's asserted contract, preserve the existing precondition unless all callers are audited for the broader kind; otherwise provide a narrowly scoped companion path with an explicit contract.
- Reviewer intent: Prevent a specialized optimization requirement from silently broadening a shared core helper's contract.
- Desired quality: Stable shared invariants with exceptional declaration support isolated behind an explicit, narrowly scoped interface.
- Rationale: Relaxing a shared assertion for one consumer can mask misuse by every other caller and expands the core interface's behavioral surface. Current-source excerpts confirm that VAR_P and RESULT_DECL remain meaningful GCC concepts, but they do not establish the current add_local_decl contract or the reported companion interface.
- Scope: Core declaration-registration helper changes made to support a specialized IPA transformation; supplied current-source evidence does not verify the exact shared-helper contract.
- Applies by paths: `gcc/*.cc`, `gcc/function.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `RESULT_DECL`, `VAR_P`, `add_local_decl`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Inspect the shared helper's assertion and document the declaration kinds its existing contract accepts.
  - Enumerate all callers and audit downstream assumptions before allowing an additional declaration kind globally.
  - Compare a dedicated pass-scoped companion path with a shared contract change, ensuring the original validation remains for unaffected callers.
  - Build with checking enabled and run tests that exercise both ordinary VAR_P callers and the specialized RESULT_DECL path.
- Counterexamples:
  - A complete caller audit demonstrates that the old assertion was stale, every caller and downstream operation supports both kinds, and checking tests cover the broadened contract.
  - A shared interface can represent the distinction explicitly without weakening validation, such as through a separately named entry point or a checked discriminated operation.
- Taste dimensions: `stable_shared_invariants`, `scope_containment`, `explicit_contracts`
- Source intents: `hgcc:61074:24d05009_4962466b`
- Related cards: `HG-EXP-08929729C8F93E2B`, `HG-EXP-16B6E68963A169AE`, `HG-EXP-697B947B83473099`

## `HG-EXP-9B81D09E49C55CF5` - Normalize pointer coefficients before building unit constants

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `non-blocking simplification and maintainability suggestion`.
- Judgment: In scalar-evolution coefficient helpers, treat a pointer offset as a numeric coefficient and normalize its type to \`sizetype\` before constructing one; do not confuse that coefficient with an address-valued pointer constant.
- Reviewer intent: Simplify coefficient-one helpers while keeping the numeric type of pointer offsets explicit.
- Desired quality: One concise constant-construction path with correct numeric coefficient typing for floating, integral, and pointer-offset cases.
- Rationale: Normalizing the coefficient type can remove duplicated type branches while retaining the semantic distinction between an address and a numeric offset. The final historical implementation is unavailable, and the supplied current-source evidence verifies general constant construction rather than this specialized helper's present contract, so the lesson remains case-specific and requires fresh API validation.
- Scope: Scalar-evolution or loop-analysis helpers that construct the multiplicative identity for typed coefficients, including pointer offsets.
- Applies by paths: `gcc/tree-ssa-poev.cc`, `gcc/tree-ssa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `build_coef_one`, `build_one_cst`, `sizetype`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify whether the value being built is a numeric coefficient, an offset, or an address-valued pointer constant.
  - Trace the coefficient's consumers and prove that pointer cases require \`sizetype\` rather than the pointed-to or pointer type.
  - Inspect the current builder contracts before consolidating branches, including support for floating and integral coefficient types.
  - Exercise floating, integral, and pointer-offset cases and inspect the resulting tree types or GIMPLE dump for unchanged semantics.
- Counterexamples:
  - The value represents an actual pointer address rather than the numeric multiplicative identity of an offset expression.
  - A non-unit coefficient is required.
  - A current type-specific builder performs normalization or validation that would be lost by consolidating the branches.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:62443:59cae06f_e18cab58`
- Related cards: `HG-EXP-38FF58E020FCDB4D`, `HG-EXP-7D26E774A52440FE`, `HG-EXP-E9B1BE4A7EDF9288`

## `HG-EXP-9B847DA6F0998A0C` - Verify literal option names before normalizing a list

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-priority advisory readability judgment; confirmed interface spelling overrides a request for visual normalization.`.
- Judgment: Treat an inconsistent-looking entry in a list of option names as a possible typo, but verify it against the interface definition before normalizing it; literal identifier fidelity takes precedence over visual symmetry.
- Reviewer intent: Keep related identifiers easy to scan while protecting the exact spelling of real configuration interfaces.
- Desired quality: A coherent enumeration that distinguishes genuine inconsistencies from accurate literal identifiers.
- Rationale: Visual inconsistency is a useful typo signal, but changing a real identifier can document a nonexistent interface. General naming guidance supports checking consistency, while current verification found no exact identifier hit and does not establish any particular spelling.
- Scope: Commit-message enumerations of literal option or configuration identifiers where prefix differences could represent either a typo or the true interface spelling.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `256_unaligned_store_optimal`
- Applies by change_kinds: `commit_message`
- Checks:
  - Classify each list entry as either a literal configuration identifier or an editorial label before proposing alignment.
  - Compare every purported literal identifier byte-for-byte with its declaration or definition in the reviewed revision.
  - If differently prefixed entries are all exact identifiers, retain their spelling and improve grouping, punctuation, or explanatory prose instead; if an entry has no matching definition, investigate it as a typo.
- Counterexamples:
  - Editorial labels that do not name interfaces may be normalized for consistent presentation.
  - A listed token that differs from its actual option definition is a documentation error, not an instance where literal fidelity protects the current text.
- Taste dimensions: `local_consistency`, `identifier_fidelity`
- Source intents: `hgcc:61492:3d90da5f_fcb5662f`

## `HG-EXP-9C3C7841FB565163` - Express optional GIMPLE kinds with typed nullable values

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `recommendation; no demonstrated runtime failure`.
- Judgment: When a path expects one optional GIMPLE statement subclass and the supported API provides a nullable checked cast, bind the retrieval directly to that typed result and branch on it instead of maintaining a generic pointer plus a separate opcode test.
- Reviewer intent: Expose a single expected optional GIMPLE statement kind through a nullable typed value so reviewers can audit kind-dependent access.
- Desired quality: Type-expressive, fail-safe access to an optional GIMPLE subclass.
- Rationale: A typed nullable result keeps the kind proof adjacent to retrieval and makes the no-match case explicit. The review checklist supports validating GIMPLE kinds before kind-specific access, but verification found no exact current upstream cast API hit; the API spelling and availability must therefore be confirmed for the supported compiler version.
- Scope: Optional retrieval in plugin code that immediately consumes one concrete GIMPLE statement subclass.
- Applies by paths: `hccx/*.cc`, `hccx/elunswitch.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `dyn_cast`, `gcond`, `GIMPLE_COND`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every path from generic statement retrieval to subclass-only access and confirm that exactly one statement kind is expected there.
  - Confirm that the supported compiler version provides a nullable checked cast for the expected subclass before recommending a particular cast API.
  - Exercise a matching condition statement and a non-condition statement; verify that the latter follows the existing no-match path without a subclass dereference.
  - If the code intentionally handles multiple statement kinds, retain explicit kind dispatch and do not apply this refactoring.
- Counterexamples:
  - A dispatcher that deliberately handles several GIMPLE statement kinds needs a generic value and explicit kind cases.
  - A supported compiler version without a compatible nullable checked cast does not justify inventing or assuming that API.
- Taste dimensions: `explicit_invariants`, `type_expressive_code`
- Source intents: `hgcc-plugin:63272:51bb6776_608e66d7`
- Related cards: `HG-EXP-179C76FA0AC2F118`, `HG-EXP-2A7157F98EAFAE11`, `HG-EXP-50CCEB5857434233`, `HG-EXP-951AC6E4C776CF0A`

## `HG-EXP-9D5A3E19E82C739F` - Keep helper returns aligned with pass TODO masks

- Lifecycle: `active`; kind: `invariant`; generality: `gcc_domain`; enforcement: `Required once the diff demonstrates propagation to the pass TODO-mask boundary; advisory until that dataflow is established.`.
- Judgment: When a helper return is returned or accumulated by a GCC pass's \`execute\` method, zero must mean that no pass-manager work is requested and every nonzero value must be an intentional combination of \`TODO_\*\` flags. If the helper completes the required maintenance itself and has no flags to report, do not propagate a Boolean status through that boundary.
- Reviewer intent: Ensure that a helper value reaching a GCC pass result communicates requested pass-manager maintenance, not Boolean success.
- Desired quality: Pass interfaces with explicit maintenance ownership and mask-valued results that compose without accidental status-to-flag conversion.
- Rationale: At a TODO-mask boundary, a Boolean or arbitrary status value does not name the maintenance requested and may be consumed as flag bits. A helper that already updates SSA and cleans the CFG has no remaining action mask to report; a helper that delegates maintenance should report only the corresponding TODO bits. Because one supplied context does not expose the caller, boundary membership must be demonstrated from the new diff rather than inferred from the helper's name or type.
- Scope: GCC GIMPLE and IPA pass implementations where a helper result is demonstrably returned or accumulated into \`execute\`; local predicates and unpropagated status values are outside scope.
- Applies by paths: `gcc/**/*.cc`, `plugin/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`, `SSA`, `CFG`
- Applies by keywords: `opt_pass`, `execute`, `TODO_update_ssa`, `TODO_cleanup_cfg`
- Applies by change_kinds: `interface`, `implementation`
- Checks:
  - Trace every changed helper return through assignments, bitwise combinations, and callers to confirm whether it reaches the value returned by a pass \`execute\` method.
  - Enumerate all return paths reaching that boundary; classify each expression as zero or a deliberate combination of named \`TODO_\*\` constants, and flag Boolean values or unexplained integer literals.
  - Inspect whether SSA or CFG maintenance is performed inside the helper, declared in pass data, or requested by the returned mask, and verify that the return contract matches that ownership.
  - Exercise transformed and no-change paths with affected pass tests or a checking build, and verify that required maintenance is requested only on paths that need it.
- Counterexamples:
  - A helper whose value is used only as a local condition and never reaches the pass result can correctly return \`bool\`.
  - A helper that intentionally returns zero or a documented combination of TODO constants already satisfies this contract.
  - A helper may return no value when it completes all required maintenance internally and no caller expects a mask.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:60135:6b45db66_6e4840ac`, `hgcc:60493:0d7ca82e_b43921be`
- Related cards: `HG-EXP-725A68BE2B162758`, `HG-EXP-87E7E84E00A0CF3D`, `HG-EXP-D7DFE614BA7E545A`

## `HG-EXP-9EE565DCDD0B95AF` - Name boolean helpers for both result and scope

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: For a boolean basic-block helper, determine what true denotes and whether the call mutates caller-visible state before choosing predicate wording; use a predicate name only when it accurately exposes that observable contract.
- Reviewer intent: Make call sites reveal the basic-block scope and semantic meaning of a returned boolean without concealing caller-visible mutation.
- Desired quality: Self-documenting helper contracts whose names accurately describe results and side effects.
- Rationale: An opaque noun-like name forces readers to inspect the implementation, but a superficially clearer presence predicate can also mislead when true actually means that an output set changed. Frozen current-source verification found no exact helper API, so this is a narrow contract-review question rather than a claim about current upstream practice.
- Scope: Boolean alias-walker helpers whose result concerns a basic block and whose implementation may update an output set.
- Applies by paths: `plugin/hcc1/**/*.cc`, `plugin/hcc1/ipa-alias-walker.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `IPA`
- Applies by keywords: `bb_alias`, `has_alias_in_bb`, `alias_comb`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - Enumerate every return statement and record the condition represented by true and false.
  - Inspect parameter, field, and global writes to determine whether the helper is a pure predicate, a mutator, or a mutator reporting whether it changed state.
  - Search every call site and verify that branches, negations, and result uses agree with the proposed name before completing a rename.
  - Compile the affected translation unit after renaming the declaration, definition, and all callers.
- Counterexamples:
  - A pure helper that returns true exactly when an alias exists in the supplied basic block can legitimately use a positive presence-predicate name.
  - A helper that adds aliases and returns whether the destination set changed should not be named solely as though it tests pre-existing alias presence.
- Taste dimensions: `semantic_naming`, `contract_clarity`
- Source intents: `hgcc:60121:00a3c6cd_1c929c3e`
- Related cards: `HG-EXP-0F4B5609F1F10570`, `HG-EXP-246229525D3240AD`, `HG-EXP-FA14FC2999725EB0`

## `HG-EXP-A5D7279A70AC6A2E` - Forward Explicit Function Context Through Loop-Pass Helpers

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory or minor substitution request when the explicit parameter and ambient context are intended to denote the same function; treat it as correctness-significant only when an actual target mismatch is possible.`.
- Judgment: When a loop-pass callback or helper receives the function it is meant to analyze, pass that object to function-specific APIs that accept it instead of substituting cfun; retain ambient current-function state only when the callee contract intentionally requires it or no equivalent explicit context exists.
- Reviewer intent: Keep the function being processed visible and consistent across callback and helper boundaries instead of coupling the work accidentally to ambient compiler state.
- Desired quality: Clear function-context dataflow, consistent parameter use, and resilient callback-to-helper wiring.
- Rationale: Using ambient state beside an explicit function parameter obscures the helper's contract and can become incorrect if the helper is reused for a non-current function. Ambient state remains legitimate for APIs explicitly defined around the current function. No exact current-source implementation was verified, so this is a narrow consistency lesson rather than a universal prohibition on cfun.
- Scope: Loop-pass callbacks and helpers that already receive the function being analyzed and invoke function-specific estimation or target-sensitive APIs.
- Applies by paths: `hcc1/tree-*precunroll.cc`, `hcc1/tree-small-loop-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `cfun`, `fun`, `function`, `process_function`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the callback signature and the called helper's contract, then verify that both designate the same processing target.
  - Review every touched call to \`process_function\` and record whether a suitable explicit function argument is already in scope.
  - Trace uses of \`cfun\` inside the callback and helper to distinguish required current-function semantics from incidental argument substitution.
  - After forwarding the explicit argument, build the translation unit and run a focused pass test to confirm unchanged behavior for the normal current-function case.
  - Identify the explicit function parameter and every function-specific call in the helper that still uses cfun.
  - Inspect each callee signature and contract to determine whether it accepts the analyzed function or intentionally binds to current-function state.
  - For substitutable calls, pass the explicit parameter and compile the affected pass.
  - Run tests that process multiple functions and any target-sensitive iteration-estimation cases reached by the helper.
  - If cfun remains, document why the explicit parameter is not the correct context and verify the required current-function precondition at callers.
- Counterexamples:
  - The helper is explicitly defined in terms of compiler current-function state rather than the callback argument, so replacing the global would change its contract.
  - The callback receives no suitable processing target; inventing or forwarding an unrelated parameter would reduce rather than improve ownership clarity.
  - The callee intentionally queries pass-manager state for the current function and exposes no explicit-context form.
  - The in-scope function object represents a different semantic subject from the callee's required current function.
  - No explicit function parameter exists in the helper.
- Taste dimensions: `explicit_invariants`, `local_consistency`, `ownership_clarity`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63219:15ab745f_8a8c834c`, `hgcc-plugin:63219:224d16ac_621b1d08`
- Related cards: `HG-EXP-57283B5D2907B425`, `HG-EXP-697B947B83473099`, `HG-EXP-FEBF765146391126`

## `HG-EXP-A73126F048E95A80` - Justify compatibility options for narrowed heuristics

- Lifecycle: `active`; kind: `review_question`; generality: `subsystem`; enforcement: `Exploratory design gate requiring an explicit evidence-backed decision, not an unconditional requirement to add an option.`.
- Judgment: When eligibility changes remove a former optimization mode, ask whether a credible workload needs that mode before adding a compatibility option; preserve it only when benefit or reliance outweighs interface, documentation, and testing cost.
- Reviewer intent: Make the user-control decision explicit when a performance heuristic removes a previously available transformation mode.
- Desired quality: Evidence-based compatibility with minimal user-facing configuration.
- Rationale: Silently narrowing behavior can affect users, but an option for a mode with no demonstrated value creates lasting interface burden. The review checklist supports evidence-backed heuristics, options, and discriminating tests; the frozen source search found no exact hit proving that current upstream GCC has this mode.
- Scope: Structure-reorganization eligibility changes that replace unconditional splitting with loop-access-based filtering and alter observable optimization behavior.
- Applies by paths: `testsuite/gcc.dg/hcc1/struct/struct_reorg-3.c`, `testsuite/gcc.dg/hcc1/struct/*.c`, `hcc1/**/*.cc`
- Applies by languages: `c`, `c++`, `gcc-option`
- Applies by ir: `LOOP`, `TESTSUITE`
- Applies by keywords: `dg-options`, `struct_reorg`
- Applies by change_kinds: `implementation`, `interface`, `option`, `test`
- Checks:
  - Compare the old and new eligibility conditions and enumerate every transformation case removed by the change.
  - Search documentation, options, tests, and downstream usage for evidence that users rely on the former mode.
  - Provide workload or benchmark evidence for any claimed benefit outside the new eligibility boundary.
  - If an option is added, document its default and test both modes with an oracle that distinguishes splitting from non-splitting.
  - If no option is added, retain a negative test for the intentionally excluded case and record the decision rationale.
- Counterexamples:
  - Do not provide an option that re-enables behavior disabled because it is incorrect or illegal.
  - Do not add a new switch when an existing option or parameter already expresses the same policy.
  - An internal, unpromised behavior with no demonstrated benefit or users does not by itself justify permanent compatibility surface.
- Taste dimensions: `deterministic_configuration`, `evidence_for_cost_decisions`, `interface_minimalism`, `test_oracle_quality`
- Source intents: `hgcc-plugin:63210:5ec147c1_3e8b93fb`

## `HG-EXP-A7F94BA3A9A756BB` - Remove obsolete whole-loop materialization after analysis narrows

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Request removal only after proving that the body collection has no remaining consumer beyond the known block.`.
- Judgment: A full loop-body collection retained only to recover one already-known block is a cleanup smell; audit its consumers and remove the collection when the narrowed algorithm no longer traverses it.
- Reviewer intent: Keep implementation state and API work aligned with the current algorithm after a broader traversal has been removed.
- Desired quality: Header-focused loop analysis without an unused body collection, unnecessary allocation, or leftover traversal scaffolding.
- Rationale: Obsolete collection setup obscures the algorithm and carries avoidable construction and lifetime work. Current GCC evidence also shows legitimate get_loop_body callers iterating all loop nodes, so this is not a ban on that API and applies only after a no-other-consumer audit.
- Scope: Loop analyses narrowed to one known block where get_loop_body remains solely as scaffolding from an earlier all-block traversal.
- Applies by paths: `**/tree-ssa-*.cc`, `hcc1/tree-ssa-loop-matrix-exp.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`, `PHI`, `SSA`
- Applies by keywords: `get_loop_body`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every use of the get_loop_body result and verify that no operation iterates, indexes, frees, or passes the collection except to obtain the already-known block.
  - Identify the semantic block required by the remaining algorithm and verify that it is directly available from the loop representation.
  - Remove the collection, its temporary variable, and its associated cleanup as one diff, then check for dangling references.
  - Build and run the affected loop-analysis tests to confirm that the narrowed code still examines the same PHI block.
- Counterexamples:
  - The algorithm inspects multiple body blocks or relies on a documented traversal order.
  - The body array is passed to another operation or reused enough to justify materialization.
  - The desired block is not semantically fixed and must be selected by examining the body.
- Taste dimensions: `focused_patches`, `state_minimality`
- Source intents: `hgcc-plugin:63090:7837bc65_45fb2209`
- Related cards: `HG-EXP-9C46AE1275993641`

## `HG-EXP-A89533C0E2C13E9D` - Place resource ownership where cleanup is complete

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory design choice; require the selected owner to provide complete and nonduplicated cleanup.`.
- Judgment: Place temporary output-buffer ownership at the narrowest scope that can prove cleanup on every path; caller ownership is preferable when it enables one unconditional cleanup after a helper with many exits.
- Reviewer intent: Keep temporary resource lifetime local and understandable without moving ownership into a multi-exit helper that cannot guarantee cleanup cleanly.
- Desired quality: A single, auditable owner and one cleanup strategy that covers success, failure, and early-return paths.
- Rationale: Moving storage into the function that populates it improves locality only if that function can clean it on every exit. A caller can be the safer owner when it provides unified post-call cleanup. Current-source evidence confirms similarly named helper definitions and calls, but it does not establish the historical distance-vector signature, ownership contract, or cleanup behavior.
- Scope: Temporary dependence or analysis buffers populated by a loop helper and destroyed immediately after the call.
- Applies by paths: `gcc/*loop*.cc`, `gcc/tree-loop-group-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `prepare_perfect_loop_nest`, `distance_vectors`, `free_distance_vectors`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Trace allocation, population, transfer, and destruction of every output buffer through all helper returns and caller exits.
  - Verify that exactly one scope owns each resource and that callee cleanup cannot combine with caller cleanup to double-free it.
  - Test whether an established RAII container can make callee ownership complete without duplicating cleanup at each return.
  - If caller ownership is retained, verify that its cleanup runs after both successful and failed helper calls and before every subsequent exit.
  - Inspect the current helper signature and call sites rather than inferring ownership from an exact-name source hit.
- Counterexamples:
  - Callee ownership is preferable when the data never escapes the helper and a lexical RAII object covers every return.
  - Caller ownership is necessary when the caller consumes the populated result after the helper returns.
  - Moving a buffer into a multi-exit callee is unsupported when doing so would duplicate or omit cleanup.
- Taste dimensions: `ownership_clarity`, `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:63074:d5a51ba1_45acc2da`

## `HG-EXP-AAF5A12318F1E645` - Choose an assertion or null path from the helper contract

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `review required: the contract must be established; assertion versus guard is conditional on that result`.
- Judgment: Before adding gcc_assert for a nullable-looking tree input, determine whether non-null is a genuine caller invariant; assert at the boundary when it is, but preserve a normal guarded path when null is valid input.
- Reviewer intent: Make helper nullability explicit without turning valid absence into an internal compiler failure or hiding a broken caller invariant.
- Desired quality: An explicit, enforceable input contract with the appropriate failure behavior.
- Rationale: An assertion gives prompt diagnostics for an invariant violation, while a normal guard implements an API case. The available historical context did not establish caller nullability independently, and current verification shows assertion idioms but not this helper's contract, so the assertion-versus-guard choice remains an explicit review question.
- Scope: Nullability decisions at tree-helper boundaries in loop and SSA implementation code.
- Applies by paths: `gcc/tree-loop-group-tile.cc`, `gcc/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `LOOP`, `SSA`
- Applies by keywords: `STRIP_NOPS`, `gcc_assert`, `get_ssa_initial_value`
- Applies by change_kinds: `implementation`, `interface`, `test`
- Checks:
  - Inspect all callers, declarations, comments, and tests to classify null as forbidden, valid, or unresolved.
  - If non-null is invariant, place gcc_assert at the helper boundary before normalization and verify the checking-build failure points to the caller violation.
  - If null is valid, add or retain a guard and verify the documented null result without triggering an internal assertion.
  - Treat an unresolved contract as a blocker to choosing assertion behavior; document or test the contract first.
- Counterexamples:
  - An assertion is unnecessary when a dominating condition already proves non-null and the proof is clear at the operation.
  - A null sentinel documented as normal input must not be converted into an assertion failure.
  - A user-facing invalid input requiring a diagnostic is not automatically an internal gcc_assert invariant.
- Taste dimensions: `diagnostic_precision`, `explicit_invariants`
- Source intents: `hgcc:63074:2ea5aad8_c7520fe7`
- Related cards: `HG-EXP-4F076BC4F94133AD`, `HG-EXP-5139EEB5583C0E19`, `HG-EXP-9B3162535E6AED62`, `HG-EXP-EAD40DF4AE06F851`

## `HG-EXP-B0496905AD09D80B` - Own shared utility declarations in one header

- Lifecycle: `active`; kind: `invariant`; generality: `subsystem`; enforcement: `Should-level interface convention supported by complementary producer and consumer cases and authoritative coding guidance. It does not require evidence of an existing runtime failure, and the no-exact-hit record limits claims about the current symbol.`.
- Judgment: An intentionally shared non-static utility must be declared once in its owning header; its implementation and consumer translation units should include that header instead of repeating declarations.
- Reviewer intent: Give a cross-translation-unit utility one discoverable declaration and make every consumer use that authoritative interface.
- Desired quality: Single-source, compile-time-checked ownership of shared utility signatures and dependencies.
- Rationale: Repeated prototypes and default arguments can drift, while local extern declarations hide dependencies from readers and the compiler's normal interface checks. Two complementary review intents and authoritative coding guidance establish the ownership boundary. The current-source search found no exact utility hit, so the card does not claim that the historical symbol exists upstream today.
- Scope: Non-static utilities intentionally shared by multiple translation units in a plugin subsystem.
- Applies by paths: `plugin/hcc1/plugin-utils.cc`, `plugin/hcc1/tree-heap-array-elimination.cc`, `plugin/hcc1/plugin-utils.h`, `plugin/hcc1/*.cc`, `plugin/hcc1/*.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `print_info`, `plugin-utils.h`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Search the subsystem for every declaration, definition, and caller of the touched utility.
  - Verify that there is one non-defining declaration in the owning header, one matching definition, and no consumer-local redeclarations; keep default arguments only on the authoritative declaration.
  - Verify that each consumer directly includes the owning header, then compile the affected translation units so signature or type drift is diagnosed.
  - Confirm that the utility is intentionally shared; if it has only file-local use, make it private instead of expanding the header interface.
- Counterexamples:
  - A helper is genuinely file-local and declared static, so exposing it in a shared header would enlarge the interface unnecessarily.
  - A different dedicated header already owns the interface, so moving or duplicating its declaration in a generic utility header would weaken ownership clarity.
- Taste dimensions: `ownership_clarity`, `reuse_existing_abstractions`, `local_consistency`
- Source intents: `hgcc:59504:1087c9f4_c916998c`, `hgcc:59504:71dce64c_27a12f78`
- Related cards: `HG-EXP-340094E1713ADDE3`, `HG-EXP-3ED87C1D8EB41B25`, `HG-EXP-56FCBCA49D77D9AC`, `HG-EXP-78FD0B18D96B34E2`, `HG-EXP-D9F07FA35496141F`

## `HG-EXP-B13294C2B32AE6E4` - Name predicates for their weakest guaranteed postcondition

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `required_companion_change`.
- Judgment: Name an eligibility predicate for the weakest property guaranteed by every successful path, and establish any stronger control-flow property separately at callers that need it.
- Reviewer intent: Keep a helper's name aligned with what every successful path actually proves so callers do not infer stronger CFG facts from suggestive terminology.
- Desired quality: Predicate names that expose their real eligibility contract and make stronger caller requirements visible as separate checks.
- Rationale: A name implying a return path can cause callers to rely on termination even when success means only that no prohibited statement was found. Renaming the helper exposes the weaker contract and makes missing property checks easier to see. No exact branch-specific API was found in the frozen upstream source, so this naming lesson does not establish a current helper name or contract.
- Scope: Internal CFG eligibility predicates in an IPA branch transformation whose successful result may include empty or non-terminating blocks.
- Applies by paths: `gcc/ipa-branch-*.cc`, `gcc/ipa-branch-outline.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `IPA`
- Applies by keywords: `GIMPLE_RETURN`
- Applies by change_kinds: `interface`, `rename`
- Checks:
  - Enumerate all successful predicate exits and state the weakest property common to them without relying on the existing name.
  - Compare that postcondition with the identifier, comments, and declarations; rename the helper if the current name promises a stronger CFG fact.
  - Search every call site after a rename and add an explicit property check wherever the caller consumes more than the predicate guarantees.
- Counterexamples:
  - Do not replace an established concise term with a longer name when its documented subsystem meaning precisely matches every successful path.
  - Do not weaken a predicate's name when its implementation truly establishes the stronger property on all success paths; verify the implementation first.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59464:be64c730_4be34b48`
- Related cards: `HG-EXP-16B6E68963A169AE`, `HG-EXP-427361B441874401`, `HG-EXP-527024425E0999B7`, `HG-EXP-725A68BE2B162758`

## `HG-EXP-B1CF06BC89E91DF8` - Make operation-state cardinality explicit before choosing its representation

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `advisory review question that becomes a correctness concern if the representation can lose or mix multiple values`.
- Judgment: Before treating a scalar analysis value as the sole operation-wide SLP component, confirm that the algorithm permits exactly one such value. If multiple values are possible, use a collection or per-item interface that cannot silently discard or conflate them.
- Reviewer intent: Determine whether a helper pipeline owns exactly one shared analysis value or may process several, and make its representation encode that cardinality.
- Desired quality: State representation and helper contracts express the algorithm's actual supported cardinality.
- Rationale: An accidental scalar representation can hide unsupported multi-item inputs, while prematurely designing for multiple values can add needless complexity. The historical author confirmed current singleton support but mentioned possible expansion; the selected upstream snapshot contains no exact API hit, so the cardinality must be re-established in any matching diff.
- Scope: Helper pipelines in a GIMPLE loop operation that appear to share one SLP SCC. The verification set has no exact upstream API hit, so this remains a design question for analogous diffs rather than a claim about current code.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `SLP`, `SCC`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Enumerate every creation, assignment, and consumption site for the shared value and demonstrate that at most one value can be live during an operation.
  - Inspect loops, callbacks, nested invocations, and concurrent entry points for paths that can discover or process more than one value.
  - Exercise an input that exposes multiple candidate components and verify that the implementation either rejects it explicitly or processes every component without overwriting state.
  - Check that assertions, comments, and container choice agree on whether the supported cardinality is zero-or-one or many.
- Counterexamples:
  - An implementation that deliberately supports multiple components through a collection and iterates each one does not have a singleton invariant.
  - A helper that computes an independent value for each call does not need operation-wide cardinality state.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:62809:6d8f657e_d2ddc54f`
- Related cards: `HG-EXP-25F0342E46C84488`, `HG-EXP-BD5A3ADA96BD7325`

## `HG-EXP-B30FA438EBFA5CED` - Expose address-only invariance contracts

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Strong correctness warning, but not a categorical interface-change requirement: verify the caller-side proof; a TODO may record accepted debt but is not evidence that the proof occurs.`.
- Judgment: When a loop-invariance helper accepts memory reads after proving only address invariance, expose that limited contract and verify a separate loop write or clobber proof before callers use the result to authorize a transformation.
- Reviewer intent: Prevent callers from treating a memory reference's invariant address as proof that its loaded value is loop invariant.
- Desired quality: Loop-analysis contracts that expose memory-read preconditions and callers that establish them before authorizing transformations.
- Rationale: An invariant address can still produce changing values when the relevant loop writes that location. A generic invariance name can hide the caller-side obligation from unfamiliar users. A comment can record the limitation as debt, but it does not itself prove that callers discharge the obligation.
- Scope: Loop-tiling or fusion analysis helpers that may accept memory-reading expressions after proving their address operands loop invariant and rely on a separate caller-side write or clobber check.
- Applies by paths: `gcc/tree-loop*-tile.cc`, `gcc/tree-loop-group-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`, `LOOP`
- Applies by keywords: `is_loop_invariant_p`, `MEM_REF`
- Applies by change_kinds: `interface`, `implementation`
- Checks:
  - Read the memory-reference branch and record whether it proves address stability, loaded-value stability, or both.
  - Find callers that can pass memory-reading expressions and locate the no-write or no-clobber proof for the relevant loop before each transformation relies on the result.
  - Compare the helper name and declaration comment with its implemented guarantee; flag generic value-invariance wording when only address invariance is established.
  - If a patch adds only a TODO or explanatory comment, verify that existing call sites already discharge the memory obligation and do not count the comment as a functional safeguard.
- Counterexamples:
  - A helper restricted to expressions that do not read memory has no caller-side memory-clobber precondition.
  - A clearly address-only helper is not misleading when every transformation caller performs an explicit, reviewed no-write or no-clobber check.
  - A call site proven to pass only non-memory expressions does not need a memory-clobber check for that call.
- Taste dimensions: `explicit_invariants`, `contract_clarity`
- Source intents: `hgcc:63074:a0fb3d2b_4a126a0a`
- Related cards: `HG-EXP-063A963B6EFF422D`, `HG-EXP-5639AFDECBDCCE79`, `HG-EXP-703D035C8362BAC1`

## `HG-EXP-B71F1A2C1C24D207` - Name a new parameter for its actual loop-pass owner

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `should: use feature-qualified naming when current consumer analysis shows single-pass ownership`.
- Judgment: When a new public --param is consumed by one loop transformation, include that feature or pass identity in its name; use a broad loop-wide name only when ownership is genuinely shared.
- Reviewer intent: Make a public tuning parameter's consumer apparent to users and maintainers from its name.
- Desired quality: Unambiguous, discoverable, and consistently namespaced optimization parameters.
- Rationale: GCC has multiple loop transformations and related tuning controls, so a broad prefix can obscure which pass owns a knob and create future namespace ambiguity. Verification found no exact current-source hit for the proposed parameter or naming pattern; authoritative evidence supports descriptive naming and option review generally, so the feature-qualified preference remains a narrow project-taste draft.
- Scope: Introduction or rename of a public GCC parameter controlling one loop transformation.
- Applies by paths: `gcc/params.opt`, `gcc/*.opt`
- Applies by languages: `gcc-option`
- Applies by ir: `LOOP`
- Applies by keywords: `--param`
- Applies by change_kinds: `interface`, `option`, `rename`
- Checks:
  - Enumerate every reader of the new parameter and identify the owning pass or shared consumers.
  - If one transformation owns it, verify that the option name contains a stable, recognizable feature qualifier rather than only a generic loop prefix.
  - Compare neighboring parameter names and documentation for namespace consistency and ambiguity.
  - For a rename, update and search the option definition, generated accessor references, documentation, and tests for the old spelling.
- Counterexamples:
  - A parameter intentionally consumed by several loop transformations may retain a broader loop-wide name.
  - An internal local variable that is not a public tuning interface does not need public option namespacing.
  - A feature qualifier that is unstable or less recognizable than an established shared namespace may reduce discoverability rather than improve it.
- Taste dimensions: `explicit_invariants`, `local_consistency`, `ownership_clarity`
- Source intents: `hgcc:63074:3dd4b6b7_5be5f166`
- Related cards: `HG-EXP-2B92AD713B1B4F6E`, `HG-EXP-527024425E0999B7`, `HG-EXP-A7112479B4670E71`

## `HG-EXP-B934E8D5426CCD28` - Question helpers that hide narrow IR contracts

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory on helper shape, but any retained broad contract must be made safe and explicit.`.
- Judgment: Review a single-caller helper when it accepts a broader IR type than it can safely handle or recomputes loop context already held by the caller; either narrow or inline it, or retain it with an explicit validated broader contract.
- Reviewer intent: Avoid needless helper indirection or context recomputation without discarding a helper that genuinely centralizes support for broader loop shapes.
- Desired quality: A small, understandable interface whose accepted IR forms and retained abstraction value are explicit.
- Rationale: A broad signature can hide preconditions and duplicate caller knowledge, but caller count alone does not make an abstraction unnecessary. Retention is justified when the helper safely centralizes noncanonical loop handling. Current source contains loop_preheader_edge but not the project-specific helper, so it does not settle this interface choice.
- Scope: Small PHI-base extraction helpers used by loop transformations, especially those with one caller and a generic GIMPLE parameter.
- Applies by paths: `hcc1/*.cc`, `hcc1/aremap-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `PHI`, `SSA`, `LOOP`, `CFG`
- Applies by keywords: `get_loop_phi_base`, `loop_preheader_edge`, `GIMPLE_PHI`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Count current callers and compare the data each caller already has with the context recomputed inside the helper.
  - Compare the helper's parameter type with the narrower IR kind its implementation actually requires.
  - If retaining the helper, document or assert its broader contract and exercise the noncanonical loop forms that justify it.
  - If inlining or narrowing it, verify that irregular-loop support and null handling are not lost or duplicated inconsistently.
- Counterexamples:
  - A helper with multiple callers or a documented and tested broader loop contract is not needless merely because one current call site appears simple.
  - Inlining is a regression when it duplicates validated irregular-loop handling or forces use of a canonical-preheader API that is unavailable for supported forms.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63087:4149c066_b1794127`
- Related cards: `HG-EXP-58D19D67B0B5272E`, `HG-EXP-741064F1493FD444`, `HG-EXP-8E3507ED309C13D8`, `HG-EXP-A64F8482151587EC`, `HG-EXP-C1308962DED83B20`, `HG-EXP-C6600435317136A5`, `HG-EXP-C762104B7C837500`, `HG-EXP-E2D557208C1FCEC0`

## `HG-EXP-BDAF7CC295873125` - Prefer SSA_NAME_VAR for backing-variable reads

- Lifecycle: `active`; kind: `taste`; generality: `subsystem`; enforcement: `advisory style preference; the evidenced requests were tentative or explicitly marked as nits`.
- Judgment: In GCC-plugin C++ code where a tree is already established to be an SSA name and only its associated variable is needed, prefer SSA_NAME_VAR over direct access to the ssa_name variable field.
- Reviewer intent: Use the named SSA-name accessor for associated-variable reads instead of spelling the structure field directly.
- Desired quality: Consistent use of the SSA-name access idiom when the node kind and requested information already match it.
- Rationale: The dedicated accessor is the spelling requested in repeated reviews and is also used in the supplied current-source examples once a value is known to be an SSA name. Those records do not establish representation or checking guarantees, so the lesson is limited to an idiomatic accessor choice for this read.
- Scope: GCC-plugin C++ implementation that iterates or otherwise establishes SSA-name operands and reads their associated variable; excludes arbitrary tree nodes, other SSA-name fields, and accessor implementation.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/ipa-lap.cc`, `plugin/hcc1/ipa-lap-dp.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `SSA_NAME_VAR`, `ssa_name`, `FOR_EACH_SSA_NAME`
- Applies by change_kinds: `implementation`
- Checks:
  - Search changed plugin C++ code for direct reads of the ssa_name variable field and identify whether each read only requests the associated variable.
  - For a candidate replacement, establish from an SSA-name iterator, node-kind check, or equivalent control flow that the operand is an SSA name.
  - Compare the surrounding expression before and after using SSA_NAME_VAR and preserve its comparison and value-handling behavior; do not impose new null-case tests or checking-build requirements solely because of this style substitution.
- Counterexamples:
  - Code implementing SSA_NAME_VAR itself may need direct access to the representation it exposes.
  - Calling SSA_NAME_VAR on an arbitrary tree is unsupported when the surrounding code has not established that it is an SSA name.
  - The preference does not apply to a different SSA-name field when SSA_NAME_VAR does not supply the requested information.
- Taste dimensions: `reuse_existing_abstractions`, `local_consistency`
- Source intents: `hgcc:62332:48057310_bdc0ada8`, `hgcc:62332:91cadf99_7ca95ae3`, `hgcc:62443:f17c2199_598dc103`
- Related cards: `HG-EXP-2D6651C70FFE6911`, `HG-EXP-5139EEB5583C0E19`

## `HG-EXP-BEBCEB27537E5133` - Gate success-only IR repair on speculative transformation success

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Substantive failure-path and compile-time-efficiency recommendation.`.
- Judgment: When a speculative loop helper reports failure without leaving live mutations, gate dominator and SSA repair on success; retain repair on failure when the rejected path leaves observable IR that requires repair or rollback.
- Reviewer intent: Make the point at which a speculative loop transformation commits IR state explicit, so caller-managed fallback does not pay for or obscure maintenance that belongs only to a successful result.
- Desired quality: Outcome-sensitive IR maintenance with a clear boundary between committed transformation state and mutation-free fallback.
- Rationale: Dominator and SSA repair can be expensive and misleading when no changed IR survives. A current loop-versioning example returns before update_ssa when no attempt succeeded, but that analogy does not establish that every failing transformation is mutation-free; reviewers must verify the specific failure contract.
- Scope: Speculative GIMPLE loop transformations whose result selects caller-managed fallback and whose failure path can be shown to leave no committed IR mutation.
- Applies by paths: `gcc/tree-ssa-loop-manip.cc`, `gcc/tree-ssa-loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `insert_skip_epilog_loop`, `fixup_cfun_dominators`, `update_ssa`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every helper exit and list any CFG, dominator, or SSA mutations still visible to the caller.
  - Inspect each false-result branch at every caller and determine whether it abandons the attempt, reads changed IR, retries, or performs rollback.
  - Verify repair calls execute only for outcomes that invalidate their analyses, then exercise both successful and rejected transformations with checking or IR dumps.
- Counterexamples:
  - A helper redirects an edge or changes a PHI before returning failure and the caller continues using that function; repair or rollback remains necessary.
  - The helper contract guarantees valid SSA and dominance information on every return, so moving maintenance exclusively to the success path would violate the interface.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:62594:55419f22_1d628d06`
- Related cards: `HG-EXP-1B1B9EEA18E27895`, `HG-EXP-46061212D2325856`, `HG-EXP-BF30AC2A98991FEE`

## `HG-EXP-C1308962DED83B20` - Use assignment-specific GIMPLE access after kind narrowing

- Lifecycle: `active`; kind: `taste`; generality: `gcc_domain`; enforcement: `Minor API-specificity and clarity correction; no separate runtime defect or checking-build requirement is established.`.
- Judgment: Once a statement is proven to be a GIMPLE assignment, prefer the assignment-specific accessor for its left-hand side; do not make that substitution where assignment kind has not been established.
- Reviewer intent: Use the assignment-specific left-hand-side accessor when control flow or typing has already established that a GIMPLE statement is an assignment.
- Desired quality: Precise GIMPLE API use that exposes an established statement-kind precondition and remains consistent with nearby assignment handling.
- Rationale: The reviewed branch first proves that the statement is an assignment, then uses the generic accessor, while another assignment path in the same function uses the specialized accessor. The supplied GIMPLE reference lists the specialized operation as assignment access. Frozen current-source evidence contains one specialized use after a checked cast and one generic-accessor use; it does not establish multiple examples, a universal policy, the kinds intended by the generic use, or checking-build behavior.
- Scope: GIMPLE C++ code in which a dominating kind check, checked cast, or assignment-typed interface establishes assignment before left-hand-side access. Calls without that proof remain outside the preference.
- Applies by paths: `hcc1/*.cc`, `gcc/**/*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `gimple_assign_lhs`, `gimple_get_lhs`, `is_gimple_assign`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every path to the LHS access and confirm that a dominating kind check, checked cast, or assignment-typed interface establishes the statement as an assignment.
  - When assignment kind is established, compare the access with nearby assignment handling and use the assignment-specific accessor unless an evidenced API constraint prevents it.
  - When assignment kind is not established, retain an accessor valid for the actual input boundary rather than introducing an assignment-specific precondition for style alone.
  - Verify the replacement is limited to accessor specificity; do not add a checking-build requirement or claim a separate runtime defect without evidence.
- Counterexamples:
  - A helper receiving an unnarrowed generic statement is outside this lesson until the accepted statement kinds and accessor validity are established.
  - A generic accessor occurrence is not by itself evidence that the surrounding utility intentionally handles several statement kinds.
- Taste dimensions: `explicit_invariants`, `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63331:4e2e82b6_bc387104`
- Related cards: `HG-EXP-16DDB23CC09044EC`, `HG-EXP-2E113C61D233E0FA`, `HG-EXP-368EC5E378F69255`, `HG-EXP-97E30A78725D0A5E`, `HG-EXP-B934E8D5426CCD28`, `HG-EXP-D36A6ABDF56A9BC4`, `HG-EXP-E14C068AFF669350`, `HG-EXP-E2D557208C1FCEC0`

## `HG-EXP-C2EFFB3A5755CF56` - Contain predicates whose validity depends on caller context

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Correctness-critical visibility restriction; do not expose the predicate while its validity depends on undocumented or unchecked caller context.`.
- Judgment: Keep a scenario-specific invariance shortcut file-local unless its interface supplies enough context to validate the relevant loop, definition position, and control-flow preconditions.
- Reviewer intent: Prevent a scenario-specific invariance shortcut from becoming a misleading general interface that unrelated callers can use without its hidden proofs.
- Desired quality: An interface whose visibility and parameters match the assumptions required for a correct answer.
- Rationale: Publishing a predicate under caller-only assumptions lets another caller query a different loop or PHI position and receive an unjustifiably strong answer. The historical outcome does not confirm whether localization occurred, and frozen-source verification found no exact helper hit.
- Scope: Loop and SSA helper interfaces whose result is valid only under scenario-specific PHI, loop-nesting, or definition-position assumptions.
- Applies by paths: `gcc/tree-loop-group-tile.cc`, `gcc/tree-loop*.cc`, `gcc/tree-ssa-loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`, `PHI`, `SSA`
- Applies by keywords: `gphi`, `loop`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Enumerate every caller and record which loop, definition-position, dominance, and edge-selection facts each caller establishes.
  - Check whether the helper validates those facts internally or merely assumes them from its original call site.
  - For a visibility expansion or new caller, exercise a PHI relative to an outer loop and a PHI controlled inside the queried loop.
  - If the preconditions cannot be expressed and checked by the interface, keep the helper local and place it next to the scenario that proves them.
- Counterexamples:
  - A shared predicate that accepts the queried loop and verifies all control-flow and definition-position preconditions internally can safely serve multiple callers.
  - A file-local helper whose complete caller set is mechanically constrained to one proven scenario does not need a general-purpose interface.
- Taste dimensions: `explicit_invariants`, `focused_patches`, `reuse_existing_abstractions`
- Source intents: `hgcc:63074:4de364a6_5febb658`
- Related cards: `HG-EXP-063A963B6EFF422D`, `HG-EXP-6845C1C482EA25EC`, `HG-EXP-741064F1493FD444`, `HG-EXP-8E7391F8AFB3A680`, `HG-EXP-EAC37DF6BF3E43A7`, `HG-EXP-F52718932CB13E34`

## `HG-EXP-C508E089DE7D335B` - Give accepted defaults explicit semantics

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Require clarification and a test before accepting an ambiguous default; do not prescribe which platform the default must select without project evidence.`.
- Judgment: If a configuration selector accepts DEFAULT or chooses it when omitted, the build should document and test what that state selects; otherwise the value should be rejected or removed from the advertised choices.
- Reviewer intent: Prevent an accepted default selector value from acquiring accidental behavior through fall-through.
- Desired quality: A documented and tested default whose selected build behavior is deterministic.
- Rationale: An implicit fall-through default can change meaning when branches are reordered and can conceal the absence of a required platform selection.
- Scope: CMake selectors that accept an explicit default token or use that token when the option is omitted.
- Applies by paths: `CMakeLists.txt`, `**/CMakeLists.txt`
- Applies by languages: `cmake`
- Applies by ir: `CONFIGURE`
- Applies by keywords: `PLUGIN_TARGET`, `DEFAULT`
- Applies by change_kinds: `build`, `interface`, `option`
- Checks:
  - Configure once with the selector omitted and once with it explicitly set to DEFAULT, then compare cache values, selected sources, and compile definitions.
  - Trace the default state through normalization and dispatch to a named behavior rather than assuming the final else branch is intentional.
  - Verify that user-facing help describes the default's behavior and any environment detection it performs.
  - Exercise the default in every supported environment whose detected behavior can differ.
- Counterexamples:
  - DEFAULT intentionally means a generic build with no platform definitions, and that behavior is documented and tested.
  - The omitted value is deterministically resolved by explicit environment detection before closed-set validation and the resolved value is reported.
- Taste dimensions: `configuration_determinism`, `explicit_defaults`, `testable_interfaces`
- Source intents: `hgcc-plugin:62861:04dd2d22_37ab8306`
- Related cards: `HG-EXP-BA5B9FFA975471A4`, `HG-EXP-CFC5661DFF0511F6`

## `HG-EXP-C65155E5526BB350` - Keep plugin option names aligned and coordinated

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory_suggestion`.
- Judgment: Name a plugin configuration key with the subsystem's established feature prefix and a suffix that states the parameter's meaning; apply any rename across parsing, help, documentation, tests, and consumers as one interface change, addressing compatibility before removing the old key.
- Reviewer intent: Make related configuration discoverable by aligning the option name with the feature and parameter semantics without leaving stale references.
- Desired quality: A concise, coherent configuration interface with an atomic and compatibility-aware rename path.
- Rationale: Verbose or stale terminology makes related controls hard to recognize and lets configuration drift from implementation naming. General naming guidance supports local consistency, but frozen upstream verification found no exact matching option, so it does not establish the proposed spelling or whether compatibility is required.
- Scope: A plugin argument renamed while its loop-pre-unroll feature terminology is being coordinated.
- Applies by paths: `hcc1/*plugin*.cc`, `hcc1/plugin-with-passes.cc`
- Applies by languages: `c++`, `gcc-option`
- Applies by ir: `NONE`
- Applies by keywords: `tree-small-loop-precunroll-size-limit`, `tree-precunroll-maxsize`
- Applies by change_kinds: `implementation`, `interface`, `option`
- Checks:
  - Search for the exact old key in parsers, help text, documentation, tests, scripts, and callers and account for every reference in the rename plan.
  - Compare the proposed prefix with neighboring options for the same feature and verify that the suffix distinguishes the parameter's actual semantics.
  - Verify that parsing the new key reaches the same internal setting and that diagnostics or help report the intended spelling.
  - Determine whether the old key is externally consumed; if so, require an alias, deprecation path, or explicit compatibility decision.
- Counterexamples:
  - Do not rename a stable externally consumed key in isolation merely to shorten it.
  - A longer name is justified when it distinguishes two parameters that a shorter shared prefix would make ambiguous.
- Taste dimensions: `semantic_naming`, `interface_coherence`, `compatibility_awareness`
- Source intents: `hgcc-plugin:63219:726d6f06_ce6633e0`

## `HG-EXP-C762104B7C837500` - Challenge one-caller helper boundaries

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory design challenge; retain the boundary when a concrete purpose is documented.`.
- Judgment: A helper used by one call site is an interface smell when it adds no reusable policy, callback boundary, or test seam; consider folding it into the caller after a complete caller search.
- Reviewer intent: Avoid growing an abstraction surface that merely relocates one caller's logic without supplying reusable policy, a required callback boundary, or an independent test seam.
- Desired quality: A minimal interface surface with helpers justified by concrete structure or reuse.
- Rationale: Unjustified helpers enlarge the interface and force readers to cross boundaries without gaining abstraction. The current source also contains small wrappers and callbacks around walk_tree, demonstrating that caller count alone is insufficient; semantic purpose remains the decision boundary.
- Scope: New or retained local helpers in a tree-rewrite utility with one demonstrated caller. It does not treat single-caller status by itself as proof that a helper should be removed.
- Applies by paths: `hcc1/aremap-utils.cc`, `hcc1/*-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `walk_tree`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Search all declarations and references to establish the actual caller count and linkage visibility.
  - Identify the policy, callback signature, lifetime boundary, reuse plan, or test seam that the helper owns independently of its caller.
  - Inline the helper experimentally and compare readability and duplication; retain it when the boundary remains clearer or is required by an API.
- Counterexamples:
  - A walk_tree callback is justified by the callback contract even when one operation supplies it.
  - A single-caller helper that isolates complex policy, resource lifetime, recursion, or a stable test seam can remain a useful abstraction.
- Taste dimensions: `reuse_existing_abstractions`, `focused_patches`
- Source intents: `hgcc-plugin:63087:d42dde8c_2b110917`
- Related cards: `HG-EXP-197AB2300B5A46AE`, `HG-EXP-29CA45D03A2834C1`, `HG-EXP-B934E8D5426CCD28`, `HG-EXP-D8FDD04284C6589E`

## `HG-EXP-C7A374440CF46D5B` - Prefer function-scoped CFG sentinel accessors

- Lifecycle: `active`; kind: `heuristic`; generality: `gcc_domain`; enforcement: `Advisory, non-blocking API-idiom preference.`.
- Judgment: In ordinary GCC or plugin CFG clients, prefer \`ENTRY_BLOCK_PTR_FOR_FN\` or \`EXIT_BLOCK_PTR_FOR_FN\` for a selected function's synthetic sentinel block instead of traversing \`x_entry_block_ptr\` or \`x_exit_block_ptr\` directly.
- Reviewer intent: Express synthetic entry- and exit-block retrieval through the established function-scoped CFG accessors while preserving which function owns the CFG.
- Desired quality: Idiomatic and readable CFG access that makes function ownership explicit and limits ordinary callers' dependence on representation fields.
- Rationale: The CFG guidance presents the accessors as the entry- and exit-block interface, and current-source examples use them with both current and explicitly selected functions. They name the sentinel operation directly and avoid unnecessary field-layout coupling. This supports an advisory preference in ordinary clients, not a prohibition on direct representation access inside CFG construction or maintenance.
- Scope: GCC and plugin C++ code that retrieves a particular function's synthetic CFG entry or exit block, excluding low-level CFG representation construction, initialization, repair, and maintenance.
- Applies by paths: `gcc/**/*.cc`, `gcc/**/*.h`, `hccx/*.cc`, `hccx/elunswitch.cc`, `plugin/**/*.cc`, `plugin/hcc1/ipa-alias-walker.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`
- Applies by keywords: `ENTRY_BLOCK_PTR_FOR_FN`, `EXIT_BLOCK_PTR_FOR_FN`, `x_entry_block_ptr`, `x_exit_block_ptr`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Search added and modified C++ CFG clients for direct access to \`x_entry_block_ptr\` or \`x_exit_block_ptr\`.
  - For each hit, identify whether it retrieves the entry or exit sentinel and which function owns the CFG.
  - For ordinary retrieval, verify that the corresponding accessor receives that same function; do not substitute \`cfun\` when the code intentionally selects another function.
  - Classify representation construction, initialization, repair, and accessor implementation separately before requesting a replacement.
  - When traversal continues from the sentinel to an adjacent block, confirm that replacing the field access preserves the subsequent traversal.
- Counterexamples:
  - CFG construction, initialization, repair, or accessor implementation may legitimately manipulate the representation fields directly.
  - Passing \`cfun\` to an accessor is incorrect when the original expression intentionally refers to another function.
  - An operation on a different CFG field or representation detail is not sentinel retrieval merely because an accessor name is available.
- Taste dimensions: `canonical_api_usage`, `representation_encapsulation`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63272:614f93f2_4573bcd0`, `hgcc-plugin:63272:c6874e5b_f50e16d2`, `hgcc:60121:19848fff_38ca8039`
- Related cards: `HG-EXP-878A98B412159443`, `HG-EXP-A34C85287BD525BC`

## `HG-EXP-C8A64AAE7BBC7E8A` - Require a real consumer before adding a header boundary

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `direct structural cleanup request`.
- Judgment: Do not introduce or retain a dedicated header for declarations used by only one implementation translation unit; keep them file-local unless an independent consumer or stable interface requirement is demonstrated.
- Reviewer intent: Require a demonstrated multi-translation-unit consumer or stable interface need before exposing implementation-local pass declarations through a dedicated header.
- Desired quality: A minimal, justified interface surface with private declarations kept close to their implementation.
- Rationale: A single-consumer header adds include dependencies, visibility, file ownership, and synchronization work without providing a useful interface boundary. Colocation keeps private declarations and their only implementation together.
- Scope: A dedicated C++ header containing declarations that appear to serve one implementation translation unit. Independent consumers, generation rules, install or export requirements, and stable external interfaces end the applicability boundary. Frozen upstream verification found no exact API and therefore does not establish the historical header's current consumer set or removal.
- Applies by paths: `hcc1/include/*.h`, `hcc1/*.cc`, `hcc1/include/specialize-mem.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `#include`
- Applies by change_kinds: `delete_file`, `implementation`, `interface`, `new_file`
- Checks:
  - Enumerate repository-wide include sites and symbol references for every declaration in the dedicated header, recording each independent translation-unit consumer.
  - Inspect build, install, export, generated-header, and plugin-interface rules before classifying the header as private.
  - If there is only one implementation consumer, verify the declarations can be moved to implementation scope, made file-local where applicable, and removed from the include graph; then build the affected target.
- Counterexamples:
  - A declaration used by multiple translation units has a real shared-interface role even if the header is small.
  - Installed, generated, externally consumed, or deliberately stable plugin interfaces should not be collapsed into one implementation file.
- Taste dimensions: `minimal_interface_surface`
- Source intents: `hgcc-plugin:63281:4f5659c1_cdf47118`

## `HG-EXP-CAAF6BA5B91C31FD` - Question String-Keyed Bags Used as Loop State

- Lifecycle: `active`; kind: `heuristic`; generality: `subsystem`; enforcement: `Advisory interface-design question; the evidence permits several explicit representations and does not mandate one form.`.
- Judgment: When changed loop helpers use a string-keyed map only to exchange a small set of code-defined IR values, consider a structure, explicit outputs, or structural indexing that exposes that contract directly.
- Reviewer intent: Make code-defined state exchanged among loop-transformation helpers explicit when a map is serving only as a record.
- Desired quality: Readable helper interfaces whose exchanged values and roles are visible without reconstructing a private set of textual keys.
- Rationale: Textual keys require readers to reconstruct the relationship between producers and consumers from individual insertions and lookups. An explicit representation can make the roles of exchanged values clearer, but the evidence supports an advisory design choice rather than a general prohibition on maps.
- Scope: Loop-transformation helper interfaces where review of the changed producers and consumers shows that a string-keyed container is being used as a closed exchange of code-defined IR values.
- Applies by paths: `hcc1/lblock-utils.cc`, `gcc/tree-loop-tile.cc`, `**/*lblock*.cc`, `**/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `hash_map`, `block_info`, `infos`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - List the key expressions used by the changed producers and consumers and identify the value associated with each one.
  - Determine whether the keys come from runtime data or extensions, or are a small set of literals chosen solely by the cooperating helpers.
  - Compare the map interface with a structure, explicit output, or indexed container and assess which representation makes the exchanged roles clearest.
  - If the representation changes, inspect every changed producer and consumer to confirm that each former keyed exchange has an explicit counterpart.
- Counterexamples:
  - A map whose keys are derived from identifiers or other runtime input is performing genuine lookup rather than acting as a fixed record.
  - An extensible registry populated by independent components does not have the closed helper-owned shape addressed by this lesson.
  - A keyed container can remain appropriate when reviewing the changed producers and consumers does not establish a small code-defined contract.
- Taste dimensions: `explicit_invariants`, `readability`
- Source intents: `hgcc-plugin:63087:f28e1c19_4abe64ac`, `hgcc:62809:043e08d1_806f824e`
- Related cards: `HG-EXP-33EB2BFB975DB5E3`, `HG-EXP-8E7391F8AFB3A680`, `HG-EXP-EE78055EAAD05C6D`

## `HG-EXP-CAB5E43D3774EBB3` - Put backend policy behind a target-facing boundary

- Lifecycle: `active`; kind: `heuristic`; generality: `subsystem`; enforcement: `Architecture review plus representative target builds; strong when backend policy appears directly in a generic utility.`.
- Judgment: Route backend-specific decisions in generic plugin code through a target-facing interface or dedicated target adapter.
- Reviewer intent: Keep selection of backend-specific types and builtins out of generic plugin utilities by routing it through an established target interface or a dedicated target adapter.
- Desired quality: Clear separation between generic plugin logic and backend policy.
- Rationale: A target boundary keeps generic utilities independent of backend-specific types, builtins, and selection rules. It also gives target variation one identifiable owner instead of scattering policy through otherwise generic code.
- Scope: Target-sensitive plugin utilities that choose backend-specific vector types, builtins, modes, or capabilities.
- Applies by paths: `hcc1/plugin-utils.cc`, `hcc1/*.cc`, `hcc1/*.h`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `targetm`
- Applies by change_kinds: `build`, `implementation`, `interface`, `new_file`
- Checks:
  - Identify each decision that selects a target-specific vector type, builtin, mode, or capability.
  - Search the supported compiler interface for an existing target hook and inspect its default and per-target semantics.
  - When no stable common hook exists, verify that a dedicated adapter owns the backend-specific implementation and that generic callers depend only on that boundary.
  - Build or smoke-test representative supported targets and confirm that generic utilities contain no remaining backend-specific selection policy.
- Counterexamples:
  - Target-independent logic that consumes an already-selected type or builtin does not need another adapter layer.
  - A stable common interface that already encapsulates the policy should be reused rather than wrapped without a demonstrated compatibility or ownership benefit.
- Taste dimensions: `separation_of_concerns`, `target_abstraction`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63281:744dda39_cd050594`
- Related cards: `HG-EXP-D9F07FA35496141F`, `HG-EXP-E11385B2550C2E53`

## `HG-EXP-CCD6D9795012F174` - Use named emptiness predicates for boolean tests

- Lifecycle: `active`; kind: `heuristic`; generality: `gcc_domain`; enforcement: `Minor API-idiom suggestion conditional on an equivalent named predicate; do not require it when count semantics matter.`.
- Judgment: When a GCC container provides is_empty() and only zero-versus-nonzero state matters, prefer that predicate to using length() as a boolean.
- Reviewer intent: Express an empty-versus-nonempty condition directly through the container API instead of making readers interpret a numeric count as a boolean.
- Desired quality: Idiomatic, self-explanatory GCC container code that states the property actually being tested.
- Rationale: A numeric length in boolean context suggests the count may matter and requires a mental conversion, while a named predicate communicates the intended condition directly.
- Scope: GCC C++ code using vec-like or other containers that provide side-effect-free is_empty() and require only empty/nonempty state. Current hits demonstrate predicate use across several container-like types, not equivalence for every receiver, so the concrete type and contract must be checked.
- Applies by paths: `gcc/**/*.cc`, `gcc/tree-ssa-abortinsert.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `is_empty`, `length`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the receiver's current type and confirm that it provides an is_empty method with semantics equivalent to the proposed length test.
  - Verify that the surrounding logic needs only empty-versus-nonempty state and does not reuse or compare the exact count.
  - Check the negation direction carefully so a nonempty length condition becomes !is_empty() and an empty condition becomes is_empty().
  - Build and run the focused tests after replacement to catch overload, constness, or API-version differences.
- Counterexamples:
  - The exact length is compared, stored, logged, or otherwise participates in subsequent logic.
  - The container type lacks is_empty(), or its predicate has semantics or evaluation costs different from the length operation.
  - A numeric threshold other than zero is part of the decision.
- Taste dimensions: `intent_revealing_api_use`
- Source intents: `hgcc:61991:2865ef44_1b8a0794`

## `HG-EXP-CD86E36DB2BAE4FD` - State element ownership for raw-pointer container results

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory documentation nit; a demonstrated leak is a separate required correctness finding.`.
- Judgment: An interface returning a container of caller-owned raw-pointer elements should document ownership and cleanup separately for the outer container and for each pointed-to object.
- Reviewer intent: Expose element-level ownership and cleanup obligations where callers receive a container of separately allocated raw pointers.
- Desired quality: An explicit lifetime contract that lets every caller release returned resources correctly.
- Rationale: Destroying an outer container does not necessarily release separately allocated pointees, so an omitted element-level contract can cause leaks or invalid lifetime assumptions. No exact current upstream API was found; the cited conventions support explicit ownership contracts but do not verify the historical helper's present implementation.
- Scope: Loop utility interfaces with the same ownership shape: a returned container holds separately allocated raw-pointer elements intended for caller cleanup.
- Applies by paths: `plugin/hcc1/lsm-utils.cc`, `plugin/hcc1/*-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `collect_loop_all_paths`
- Applies by change_kinds: `documentation`, `interface`, `implementation`
- Checks:
  - Trace allocation sites for the outer container and every returned element, then identify the corresponding release operation required for each layer.
  - Inspect the interface comment and require it to state who owns the elements, who owns the container, and which cleanup operation applies.
  - Inspect every caller, including early-return and failure paths, and verify that each caller performs the documented element and container cleanup.
- Counterexamples:
  - The container stores values rather than pointers, so destroying the container destroys its elements.
  - The return type uses ownership-aware pointers or the interface explicitly guarantees callee-managed or arena-managed element lifetime.
- Taste dimensions: `explicit_invariants`, `ownership_clarity`
- Source intents: `hgcc:59381:9b2f944f_08482b3b`
- Related cards: `HG-EXP-1297B1B5D9A1C42E`, `HG-EXP-CE4AF0B3E581D326`

## `HG-EXP-CE4AF0B3E581D326` - Trace returned-buffer ownership before releasing it

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `question: require corrective cleanup only after caller ownership is established; require evidence of the alternative owner otherwise`.
- Judgment: When a helper returns a buffer that remains live across a transformation, establish its ownership contract and ensure caller-owned storage is released with the contract-compatible mechanism after its last use on every exit; do not release borrowed, arena-managed, garbage-collected, or transferred storage.
- Reviewer intent: Prevent both leaks and invalid deallocation by establishing the returned array's actual lifetime contract before changing cleanup behavior.
- Desired quality: Explicit resource ownership and exactly-once cleanup for caller-owned storage across every transformation exit path.
- Rationale: If the caller owns the array, omitting cleanup leaks memory on each transformation invocation; if it does not, adding cleanup can cause a double free or use-after-free. The frozen upstream snapshot contained no exact helper, so the allocation and deallocation contract remains unverified and the concern must stay a question until traced.
- Scope: A C++ loop transformation call site where a helper returns a basic-block array and the ownership contract is not visible at the call site.
- Applies by paths: `plugin/hcc1/ipa-lu-data-layout.cc`, `plugin/hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `LOOP`
- Applies by keywords: `get_loop_body_info`, `insert_loop_body`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the helper declaration, definition, and any contract documentation, then identify the allocation or storage provider used for the returned array.
  - Trace the returned pointer through its last use, ownership transfers, success paths, early returns, and failure paths in the caller.
  - If the caller owns the storage, use the matching deallocator or an established RAII owner and verify exactly one cleanup on every path; otherwise document the non-owning lifetime and add no cleanup.
  - Run the affected transformation repeatedly under an available leak and invalid-free detector, or an equivalent checking build, and execute the focused plugin tests.
- Counterexamples:
  - The helper returns a borrowed view whose lifetime is owned by another object or ends with an enclosing analysis context.
  - The storage is arena-managed, garbage-collected, or explicitly transferred to another owner that performs cleanup.
- Taste dimensions: `explicit_invariants`, `ownership_clarity`, `reuse_existing_abstractions`
- Source intents: `hgcc:60135:f40ef4ef_8dbdcf24`
- Related cards: `HG-EXP-725A68BE2B162758`, `HG-EXP-CD86E36DB2BAE4FD`

## `HG-EXP-CFC5661DFF0511F6` - Question advertised configuration aliases with no distinct contract

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Low-priority review requirement once equivalence and the absence of a compatibility purpose are demonstrated.`.
- Judgment: Treat an advertised selection value that reaches exactly the same fallback as the default as redundant unless compatibility, documentation, or observable behavior gives the alias an independent contract.
- Reviewer intent: Keep the user-facing configuration surface concise and ensure each advertised selection communicates a distinct supported behavior.
- Desired quality: A truthful option list in which every value has an understandable semantic or compatibility purpose.
- Rationale: Two names for one undocumented fallback confuse users and create another interface value to maintain. Equivalence alone is not enough to remove a deliberate compatibility alias, so its contract must be checked first.
- Scope: User-facing CMake value lists in the evidenced fallback shape: an advertised value and the default follow the same branch and produce identical settings. No exact current upstream counterpart was found.
- Applies by paths: `CMakeLists.txt`, `**/CMakeLists.txt`
- Applies by languages: `cmake`
- Applies by ir: `CONFIGURE`, `TARGET`
- Applies by keywords: `HGCC`, `DEFAULT`
- Applies by change_kinds: `build`, `interface`, `option`
- Checks:
  - Enumerate every advertised value and trace it through all conditionals to the final definitions, sources, flags, and generated settings.
  - Configure with the default and suspected alias, then compare the resulting cache entries and build commands for an observable difference.
  - Search documentation and callers for a compatibility promise, deprecation path, or external use of the alias.
- Counterexamples:
  - Retain an alias required by an explicitly documented compatibility contract, even when it currently produces the default settings.
  - An alias that emits a deprecation diagnostic or selects distinct metadata has observable semantics and is not merely redundant.
- Taste dimensions: `deterministic_configuration`, `interface_truthfulness`
- Source intents: `hgcc-plugin:62861:b82aa2be_4166f304`
- Related cards: `HG-EXP-B740C5229AC86BE4`, `HG-EXP-C508E089DE7D335B`

## `HG-EXP-D17F542A0FFCE920` - Prove duplicate SSA bookkeeping before removing it

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Conditional cleanup request; remove the update only after confirming the exact insertion contract and unchanged-statement sequence.`.
- Judgment: Omit an immediate \`update_stmt\` on an otherwise unchanged GIMPLE statement only when the exact insertion helper, mode, and compiler-version contract prove that insertion already performs the required initial registration and operand rescan. Retain an explicit update for later mutation, raw manipulation, replacement, or a helper with a different contract.
- Reviewer intent: Make the insertion API the clear owner of initial statement bookkeeping without removing an update that has a distinct correctness role.
- Desired quality: Minimal, contract-driven GIMPLE insertion sequences with verified operand and SSA consistency.
- Rationale: A duplicate update wastes compiler work and obscures bookkeeping ownership, while removing a required update can leave operand caches or SSA links inconsistent. Available guidance supports implicit updating for some insertion lifecycles but does not establish every helper, mode, replacement operation, version, or intervening mutation sequence, so proximity to an insertion call is insufficient proof.
- Scope: GIMPLE pass sequences that insert a fresh or otherwise finalized statement and immediately update that same otherwise-unchanged statement; replacement and later-mutation sequences remain outside the cleanup unless their exact contracts prove redundancy.
- Applies by paths: `gcc/tree-*.cc`, `gcc/tree-vpinsr.cc`, `hcc1/*.cc`, `hcc1/ipa-struct-reorg.cc`, `hcc1/tree-loop-type-promotion.cc`, `hccx/*.cc`, `hccx/elunswitch.cc`, `plugin/hcc1/tree-*.cc`, `plugin/hcc1/tree-loop-strip-mining.cc`, `plugin/hcc1/tree-reference-argument-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `gimple_build_assign`, `gsi_insert_after`, `gsi_insert_before`, `gsi_replace`, `update_stmt`
- Applies by change_kinds: `implementation`
- Checks:
  - Find every sequence that builds or finalizes a statement, inserts it, and immediately calls \`update_stmt\` on the same statement.
  - Pair each explicit update with the preceding insertion or mutation and inspect the exact helper implementation or version-matched contract, including its mode, for initial registration and operand rescanning.
  - Trace operand, annotation, tree, and relevant metadata changes around insertion, distinguishing a fresh finalized statement from an existing, replaced, or subsequently mutated statement.
  - Remove only an update proven to duplicate the inserter's work.
  - After removal, run a checking build, the SSA verifier, affected tests, and a dump comparison for the transformed path; compare behavior before and after the change.
- Counterexamples:
  - Changing operands or annotations after insertion makes the insertion-time scan stale and can require \`update_stmt\`.
  - Directly manipulating an existing statement still requires explicit maintenance when no mutator or pass-level mechanism owns the update.
  - A nearby \`gsi_replace\` call, replacement helper, or custom or delayed inserter does not by itself establish the same insertion-time contract.
  - An insertion API or mode that does not perform the required operand registration still needs an explicit update.
- Taste dimensions: `explicit_invariants`, `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63228:4e398b6d_69ca8019`, `hgcc-plugin:63228:76540994_2e2d9fa8`, `hgcc-plugin:63228:bcf87988_b48dc760`, `hgcc-plugin:63228:f5815008_4a57db4c`, `hgcc-plugin:63272:78ac1546_d5bfd1b0`, `hgcc-plugin:63331:c7fc721c_53afe627`, `hgcc:59381:6ec3832a_6dbad5ca`, `hgcc:59504:51377409_4edeeb3a`, `hgcc:62758:0e4d9d2d_c7f9942f`, `hgcc:62758:2ee84dbb_fe1389eb`
- Related cards: `HG-EXP-3C60ECF2C32D1E1F`, `HG-EXP-7BC93CFC4B6D5D09`, `HG-EXP-8DF0F8A018807B83`, `HG-EXP-A33F6C38B151E0B1`, `HG-EXP-E5AE7EB52BA7AAAA`

## `HG-EXP-D28AE448CEBB73E1` - Name a Boolean call filter for its true case

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Nit-level semantic naming suggestion, not a mandatory predicate-suffix rule or a subsystem-wide convention.`.
- Judgment: When a Boolean helper filters statements down to calls accepted for further transformation processing, prefer a name describing that accepted-call role if a generic check name leaves the true result unclear.
- Reviewer intent: Make the helper's true result recognizable as acceptance of a call for further transformation processing.
- Desired quality: A local helper name that conveys the semantic role of a true return without overstating what the helper proves.
- Rationale: The supplied helper returns a Boolean, rejects noncalls and several call shapes, and otherwise returns true; the reviewer suggested a call-role name as a nit. Nearby Boolean helpers use the same generic check-style naming pattern, so the evidence establishes neither inconsistent local naming nor a mandatory predicate suffix convention. It supports only a narrow preference for making this helper's true case more apparent.
- Scope: File-local Boolean helpers in GIMPLE argument-promotion implementations that distinguish transformation-relevant calls from other statements; broader validators and mutators are excluded.
- Applies by paths: `plugin/hcc1/tree-reference-argument-promotion.cc`, `plugin/**/tree-*argument-promotion*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `stmt_check`, `is_gimple_call`, `target_call_p`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - Read the return type, side effects, rejection conditions, and call sites, then state the precise true-result postcondition.
  - Compare the current and proposed names with that postcondition; reject a name that implies final transformation eligibility when the helper checks only preliminary conditions.
  - Inspect neighboring helper names as a local-consistency tradeoff without inferring a project-wide suffix rule from this singleton.
  - If renamed, verify that every touched declaration, definition, and use changes consistently.
- Counterexamples:
  - A generic validator accepts several statement kinds, so naming it solely for calls would misdescribe its domain.
  - The helper checks only one preliminary condition, making a target-call name stronger than the result it establishes.
  - The routine mutates statements or returns detailed status rather than providing a Boolean classification.
  - A demonstrated local naming scheme favors generic check-style names and the proposed semantic name adds no meaningful clarity.
- Taste dimensions: `semantic_precision`, `local_consistency`
- Source intents: `hgcc:59504:694f5ebe_378f894d`
- Related cards: `HG-EXP-042467DAA1962993`, `HG-EXP-1878CEA2224B0C6F`, `HG-EXP-47F3CA4770D64212`, `HG-EXP-EBF9A103C9761622`

## `HG-EXP-D36A6ABDF56A9BC4` - Use the established data-reference statement accessor

- Lifecycle: `active`; kind: `taste`; generality: `subsystem`; enforcement: `Advisory interface convention unless direct access violates a documented API contract.`.
- Judgment: When code needs the statement associated with a \`data_reference\`, prefer the established \`DR_STMT\` interface over a direct representation-field read unless the current API contract requires direct access.
- Reviewer intent: Preserve representation boundaries by using the supported interface for retrieving a statement from a data reference.
- Desired quality: Consistent use of established GCC data-reference abstractions.
- Rationale: Centralizing representation access makes code consistent with existing consumers and reduces coupling to structure layout. Current upstream examples corroborate use of \`DR_STMT\`, but they do not establish a blanket prohibition on every direct field access.
- Scope: C++ plugin IPA or GIMPLE code that retrieves the statement associated with a GCC data-reference object.
- Applies by paths: `plugin/hcc1/*.cc`, `plugin/hcc1/ipa-array-data-relayout.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`
- Applies by keywords: `DR_STMT`, `data_reference`, `stmt`
- Applies by change_kinds: `implementation`
- Checks:
  - For each added read of a statement from a \`data_reference\`, inspect the current declaration and representative callers to determine whether \`DR_STMT\` is the supported interface.
  - Compare the direct field and accessor results for the reviewed object; use the accessor when they represent the same value and no contract requires representation access.
  - If direct access remains, identify the concrete semantic or API distinction that makes the accessor unsuitable and verify it against current declarations.
- Counterexamples:
  - A different structure publicly exposes a \`stmt\` field and has no established accessor.
  - Current declarations have removed or replaced \`DR_STMT\`, or the direct field intentionally denotes a value different from the accessor result.
- Taste dimensions: `reuse_existing_abstractions`, `local_consistency`, `representation_encapsulation`
- Source intents: `hgcc:60743:6c6e69ef_11330faa`
- Related cards: `HG-EXP-11D45CF12266752D`, `HG-EXP-421690FE6E065785`, `HG-EXP-C1308962DED83B20`

## `HG-EXP-D39C7488F5C8984C` - Check FAST Iteration for Read-Only Immediate-Use Walks

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory API-idiom and compile-time cleanup; require a safer iterator whenever mutation is possible.`.
- Judgment: For a read-only, once-per-use SSA walk, verify whether the FAST immediate-use iterator is the contract-matching form; reject that substitution if the body can mutate uses or requires once-per-statement grouping.
- Reviewer intent: Match an SSA-use iterator's contract and overhead to a collection phase that only observes individual uses.
- Desired quality: An idiomatic SSA-use walk with no unnecessary iterator machinery and no mutation-safety mismatch.
- Rationale: A read-only collection phase may not need statement-oriented or mutation-safe machinery, but choosing a fast iterator without proving nonmutation can invalidate the walk. The frozen current-source scan found no exact candidate API hit, and the authoritative evidence supports only the broader concerns of iterator overhead and API-contract matching, so macro-specific advice remains a narrow review question.
- Scope: Read-only immediate-use collection loops in tree-SSA transformations that process individual uses.
- Applies by paths: `gcc/tree-vpinsr.cc`, `gcc/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `FOR_EACH_IMM_USE_FAST`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect every operation in the loop body and called helpers for operand replacement, statement removal, or immediate-use-chain mutation.
  - Determine whether processing is once per individual use or once per containing statement.
  - Verify the selected iterator's current contract against those mutation and grouping requirements.
  - Run the affected tests with checking enabled and include a case with multiple uses in one statement.
- Counterexamples:
  - The loop rewrites operands, removes statements, or otherwise changes the immediate-use chain.
  - The algorithm must process each containing statement once even when it contains multiple uses.
  - A callback invoked by the loop has an unproven mutation effect.
- Taste dimensions: `api_contract_fidelity`, `evidence_for_cost_decisions`
- Source intents: `hgcc:62758:07be758d_eb1e683a`

## `HG-EXP-D7A5A68D4B891AC6` - Preserve positional duplicates in function-signature metadata

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Require an arity-and-order explanation; request removal or correction only when an entry does not correspond to a distinct formal parameter.`.
- Judgment: Repeated adjacent types in an ordered function-signature vector are not duplicates to remove by default; verify that each entry maps one-for-one to a distinct formal parameter and that order and arity match the declaration and call.
- Reviewer intent: Distinguish accidental duplication from repeated types that represent separate formal-parameter positions.
- Desired quality: Function-signature metadata whose arity, ordering, and types exactly match the intended runtime call boundary.
- Rationale: An ordered signature needs one type entry per position even when parameters share a type. Deduplication would shift or reduce the signature, while unexplained repetition can conceal a genuine arity error.
- Scope: Ordered argument-type vectors used to construct runtime-library function declarations in compiler-plugin code.
- Applies by paths: `hcc1/tree-loop-strip-mining.cc`, `hcc1/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `const_char_type_node`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Write down the intended callee prototype and index each type-vector entry against its formal-parameter position.
  - Compare the vector's length and order with both the constructed declaration and the operands supplied at each call site.
  - Run or add a boundary test that would expose shifted argument positions or an incorrect arity.
- Counterexamples:
  - The collection is a set whose documented contract requires unique types rather than positional entries.
  - A repeated entry has no corresponding formal parameter and therefore is an actual construction error.
- Taste dimensions: `explicit_interface_contract`, `metadata_fidelity`
- Source intents: `hgcc-plugin:63087:1b5d739a_427f127c`

## `HG-EXP-D7DFE614BA7E545A` - Return Pass Maintenance Work Only for Actual Mutations

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required`.
- Judgment: When a pass can reject every candidate without changing IR, derive its returned maintenance flags from the mutations and invalidations that actually occurred rather than returning cleanup work as a generic success value.
- Reviewer intent: Make a pass report the SSA and CFG maintenance that its execution actually requires, including a genuine no-op path.
- Desired quality: Accurate pass-manager signaling without avoidable SSA or CFG work.
- Rationale: Maintenance flags are an operational contract. Reporting SSA updates or CFG cleanup on an unchanged function wastes compiler time and obscures whether the pass mutated its input. Authoritative material documents the maintenance flags, but the frozen source search found no exact candidate API and therefore does not verify the current execute-return protocol for this patch shape.
- Scope: Compiler passes whose execution may complete after rejecting every loop and whose return value controls mutation-dependent SSA or CFG maintenance.
- Applies by paths: `**/*loop*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `SSA`
- Applies by keywords: `execute`, `TODO_update_ssa`, `TODO_cleanup_cfg`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Trace a mutation indicator from every transformation site through every return path of the pass.
  - For a function in which all loops are rejected, verify that the returned value requests no mutation-dependent maintenance.
  - For each mutation kind, map the invalidated property to the corresponding maintenance flag and verify that unrelated flags remain clear.
  - Run checking-enabled before-and-after dumps for both a no-op input and a transformed input; confirm that the no-op path preserves structure and the transformed path passes SSA and CFG verification.
- Counterexamples:
  - A pass that is guaranteed by construction to mutate every accepted invocation may return the required maintenance flags unconditionally.
  - A framework-mandated verification or cleanup action that is required independently of mutation should remain unconditional.
- Taste dimensions: `accurate_framework_contracts`, `avoid_unnecessary_work`
- Source intents: `hgcc-plugin:63331:e753d8a2_b15e103d`
- Related cards: `HG-EXP-725A68BE2B162758`, `HG-EXP-87E7E84E00A0CF3D`, `HG-EXP-9D5A3E19E82C739F`

## `HG-EXP-D8FDD04284C6589E` - Question output-collection interfaces in tree walkers

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Review question with an explicit local recommendation for parameter passing and walk_tree; require evidence before generalizing it to other callers or containers.`.
- Judgment: When a new helper manually walks tree operands and returns a \`hash_set\` by value, review whether it should instead use \`walk_tree\` and populate a collection passed by the caller. Treat this as a local interface question, not a general rule against return-by-value collections.
- Reviewer intent: Keep a new tree-collection helper aligned with the established traversal mechanism and make its result-passing choice deliberate.
- Desired quality: A tree-collection helper whose traversal and result interface are justified by its actual callers and local conventions.
- Rationale: The reviewed helper combines manual operand traversal with a returned set, and the reviewer recommended parameter passing and \`walk_tree\`. No supplied caller or replacement context establishes an accumulation contract, performance benefit, or blanket ownership rule; the cited current-source snippets only show these mechanisms in other code.
- Scope: New C++ helpers in plugin utility implementations that manually traverse GCC tree operands and return a \`hash_set\`; limited to choosing between the reviewed traversal and result-passing shapes, not collection APIs generally.
- Applies by paths: `hcc1/aremap-utils.cc`, `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `hash_set`, `walk_tree`, `TREE_OPERAND`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Inspect the new helper and callers visible in the patch to determine whether the result is self-contained or supplied state; do not assume accumulation.
  - Compare the manual operand traversal with a \`walk_tree\` formulation for the exact nodes and stopping conditions the helper needs.
  - If an output parameter is proposed, verify its initialization, mutation, and lifetime from the actual interface.
  - If return by value is retained, check whether it is clear and consistent with nearby helpers; the evidence does not make that form categorically wrong.
- Counterexamples:
  - The helper does not traverse GCC trees, so \`walk_tree\` is irrelevant.
  - The helper produces a self-contained value with a clear local return-by-value contract and no caller or surrounding convention favors mutation through an output parameter.
- Taste dimensions: `reuse_existing_abstractions`, `interface_clarity`
- Source intents: `hgcc-plugin:64799:a9490621_d34162d1`
- Related cards: `HG-EXP-8E3507ED309C13D8`, `HG-EXP-C762104B7C837500`, `HG-EXP-ED7CD88313F5B06F`

## `HG-EXP-D9F07FA35496141F` - Question architecture qualifiers on shared utility names

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Recommendation to reconsider the platform qualifier; the exact replacement name and any namespace prefix require separate evidence.`.
- Judgment: When a new shared utility declaration uses an architecture qualifier, check whether that qualifier describes the interface contract. Prefer a semantic, platform-neutral name when the contract is neutral, and retain the qualifier when architecture-specific behavior is part of the interface.
- Reviewer intent: Make a new shared utility name communicate whether the operation itself is target-specific.
- Desired quality: Utility names whose platform scope matches the contract visible to callers.
- Rationale: The supplied header adds two architecture-qualified declarations, and the reviewer suggested platform-independent names. The context does not include their implementations or callers and describes one operation as target-specific, so it does not prove cross-target implementability. The responder's proposed namespace prefix also lacks explicit reviewer endorsement, and the current-source lookup found no exact API match.
- Scope: New shared C++ utility declarations in plugin include headers whose identifiers contain an architecture name; this judgment concerns naming and does not establish cross-target implementability or a namespace-prefix convention.
- Applies by paths: `hcc1/include/plugin-utils.h`, `hcc1/include/*.h`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `x86`, `preferred_x86_truth_type`, `builtin_x86_movmsk_vectorized_function`
- Applies by change_kinds: `interface`, `rename`
- Checks:
  - Inspect the declaration, documentation, and any implementation or callers in the patch for architecture-specific built-ins, modes, registers, or ABI behavior.
  - Determine whether the architecture qualifier describes the public contract or only the current implementation; if the context is insufficient, raise the naming issue as a question.
  - If a platform-neutral rename is made, verify that changed declarations, definitions, and call sites use the same semantic name.
  - Evaluate any namespace prefix separately and require evidence of a local naming convention or concrete ambiguity.
- Counterexamples:
  - Keep an architecture qualifier when the interface exposes an architecture-specific built-in, mode, register, or ABI requirement.
  - Do not require a cross-target implementation or stub when the supplied patch does not establish that the operation is portable.
  - A responder's proposed prefix alone does not establish a project-wide ownership-prefix convention.
- Taste dimensions: `semantic_naming`, `abstraction_boundary`
- Source intents: `hgcc-plugin:63281:269657f7_83cec127`
- Related cards: `HG-EXP-0ED49CB6566DFC4C`, `HG-EXP-246229525D3240AD`, `HG-EXP-B0496905AD09D80B`, `HG-EXP-CAB5E43D3774EBB3`

## `HG-EXP-DD04CF4753980B8C` - Request only constructor state the loop consumes

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `Advisory readability and API-idiom cleanup; require a change only after index irrelevance and a suitable current iterator are established.`.
- Judgment: Choose the narrowest established traversal interface: when a constructor loop consumes values but no explicit indices, prefer a value-only iterator such as FOR_EACH_CONSTRUCTOR_VALUE; retain index-bearing traversal when index semantics affect the result.
- Reviewer intent: Keep traversal contracts semantically minimal so unused index state does not imply dependence on sparse or designated positions.
- Desired quality: Intention-revealing constructor analysis with no unused semantic outputs.
- Rationale: An index-bearing iterator paired with ATTRIBUTE_UNUSED broadens the apparent contract and obscures whether positions matter. Review must first prove that explicit indices cannot affect the analysis. The available current-source evidence shows legitimate ATTRIBUTE_UNUSED function parameters but neither the value-only iterator nor the affected optimizer loop, so it does not support blanket removal or establish that the historical iterator remains current.
- Scope: Tree-optimizer constructor loops that inspect element values, and possibly a traversal cursor, while having no semantic dependence on explicit element indices.
- Applies by paths: `gcc/tree-vpinsr.cc`, `gcc/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `FOR_EACH_CONSTRUCTOR_VALUE`, `ATTRIBUTE_UNUSED`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every iterator output through the loop body and called helpers; confirm that no decision depends on the explicit constructor index.
  - Exercise or inspect sparse and designated constructors to verify that traversal order alone supplies all required semantics.
  - Confirm that the review base provides a value-only iterator with the required cursor behavior, then build the changed compiler with checking enabled.
  - Verify that removing the index declaration does not remove state needed after the loop or change early-exit behavior.
- Counterexamples:
  - Sparse or designated element indices determine offsets, positions, or legality.
  - A callback or platform-dependent function signature requires an unused parameter even though a particular configuration does not consume it.
  - The loop needs the explicit index after an early exit even if most iterations do not otherwise use it.
- Taste dimensions: `semantic_minimalism`, `explicit_invariants`
- Source intents: `hgcc:62758:7955649a_01e57f2b`, `hgcc:62758:be1e5015_e2fd79e5`

## `HG-EXP-DDCE4FACADEB4CA9` - Extend a superseded helper in place

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory API-design nit; cleanup is expected when a caller audit proves that the predecessor is dead and the contracts are equivalent.`.
- Judgment: If an enhanced helper fully subsumes an existing helper and the old entry point has no callers, extend the existing helper in place or consolidate the implementations instead of retaining parallel names with no contract distinction.
- Reviewer intent: Keep helper APIs minimal and avoid parallel names that imply a contract distinction when one enhanced helper fully replaces the other.
- Desired quality: A coherent helper interface without dead predecessors, duplicate entry points, or unnecessary naming churn.
- Rationale: Parallel helpers increase maintenance surface and suggest semantic differences that callers cannot observe when one has completely superseded the other. No exact helper symbol was found in the current upstream snapshot, so current callers and contracts are unknown; the available review guidance supports auditing callers and redundant interfaces.
- Scope: Loop-header helper refactors that add reduction-aware CFG and PHI behavior while potentially superseding an existing entry point.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`, `PHI`, `SSA`
- Applies by keywords: `create_new_loop_header`, `create_new_loop_header_with_reductions`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - Search definitions, direct callers, function-pointer uses, and conditional-build references for both helper names.
  - Compare preconditions, postconditions, side effects, and supported loop forms; merge only if the enhanced contract fully subsumes the old one.
  - If the helpers are consolidated, remove the dead implementation, update callers, build the affected sources, and run loop-tiling tests.
  - If both helpers remain, identify active callers and document or test the distinct contracts that justify separate names.
- Counterexamples:
  - Keep separate helpers when both have active callers and materially different preconditions, side effects, cost, or supported CFG forms.
  - Do not rename an established helper merely for novelty when extending its existing contract remains clear and compatible.
  - A wrapper required by an external interface or function-pointer type is not a dead predecessor solely because it has one caller.
- Taste dimensions: `reuse_existing_abstractions`, `minimal_api_surface`, `semantic_naming`
- Source intents: `hgcc:62809:b7ad0170_9986a189`
- Related cards: `HG-EXP-01CBA371D0B86721`, `HG-EXP-042467DAA1962993`, `HG-EXP-78FD0B18D96B34E2`, `HG-EXP-F025C5BC45E6684C`

## `HG-EXP-DF4978F2A43DB39F` - Match exit APIs to proven cardinality

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Ask as a non-blocking correctness question; require no change once the multi-exit path is demonstrated and the proposed simplification's precondition is disproved.`.
- Judgment: Before replacing exit enumeration with a single-exit accessor, prove that the cleanup path guarantees exactly one exit. Retain enumeration when single-exit loops are deliberately skipped and the operation must locate guard-created exits among multiple edges.
- Reviewer intent: Test proposed API simplifications against the control-flow path's actual exit cardinality and withdraw them when they would remove necessary multi-exit handling.
- Desired quality: Loop cleanup whose exit-edge API expresses the cardinality guaranteed on the reachable path.
- Rationale: A superficially simpler accessor can be inapplicable precisely where cleanup is needed, causing relevant guard exits to be missed. Current source verifies that single_exit and get_loop_exit_edges have distinct cardinality roles and shows code falling back from the former to enumeration, but it does not verify the reviewed cleanup path.
- Scope: Post-fusion guard cleanup that bypasses single-exit loops and searches multiple exits. Current evidence confirms the APIs but not the historical cleanup implementation.
- Applies by paths: `gcc/tree-loop-group-tile.cc`, `gcc/tree-loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`
- Applies by keywords: `get_loop_exit_edges`, `single_exit`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace reachability from cleanup entry through every early return and record whether zero, one, or multiple exits can reach the edge-processing code.
  - For each reachable cardinality, compare the selected API's return contract with the operation's need to find one edge or inspect all edges.
  - Exercise zero-, one-, and multiple-exit loop shapes and verify that guard-created exits are found without dereferencing a null single-exit result.
  - If proposing single_exit, point to the dominating condition that proves exactly one exit; withdraw the simplification if that proof does not hold.
- Counterexamples:
  - When a dominating condition proves exactly one exit and the operation needs only that edge, single_exit is clearer than allocating and scanning an exit vector.
  - The resolved inquiry does not establish a general preference for exit enumeration over the single-exit API.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59470:55961f74_173c43da`

## `HG-EXP-E14C068AFF669350` - Prefer kind-specific GIMPLE access after kind proof

- Lifecycle: `active`; kind: `heuristic`; generality: `gcc_domain`; enforcement: `Advisory API-clarity preference; do not block solely on generic access when no verified narrower interface is available.`.
- Judgment: When an iterator or dominating guard proves a specific GIMPLE node kind, prefer a semantically matching kind-specific accessor that is confirmed in the target revision. Keep generic access when several kinds can reach the operation or no suitable narrow interface has been verified.
- Reviewer intent: Expose an already-established GIMPLE node kind at the access site instead of discarding that information through a generic getter.
- Desired quality: Type-aware, self-documenting GIMPLE access that reflects established IR invariants without assuming unavailable APIs.
- Rationale: The supplied contexts show PHI iteration and an assignment guard establishing narrower node kinds before generic access. Cited evidence confirms typed PHI iteration, PHI-result access, and a legitimate generic left-hand-side use, but it does not establish a current assignment-specific left-hand-side accessor; that variant must therefore remain conditional on target-revision verification.
- Scope: GCC and GCC-plugin C++ implementation code where a PHI iterator or dominating guard establishes the concrete GIMPLE kind before value access; assignment-specific substitutions are conditional on verified target-revision interfaces.
- Applies by paths: `**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`, `PHI`
- Applies by keywords: `gphi_iterator`, `gsi_start_nonvirtual_phis`, `gsi_stmt`, `gimple_get_lhs`, `PHI_RESULT`, `gimple_phi_result`, `is_gimple_assign`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the iterator type or surrounding guard to the access and confirm that it establishes one concrete GIMPLE kind on every reaching path.
  - For a PHI iterator, confirm that the target revision's typed PHI extraction and result accessor preserve the required value before suggesting them.
  - For an assignment, do not name or require a narrower left-hand-side API until its declaration and operand contract are confirmed in the target revision.
  - Retain generic access when the operation intentionally accepts multiple statement kinds.
- Counterexamples:
  - A helper that accepts calls, assignments, and PHIs may legitimately use a generic left-hand-side query.
  - A kind test that does not dominate the access on every path is insufficient justification for a narrow accessor.
  - Do not request an assignment-specific substitution when no suitable accessor has been verified in the target revision.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63219:07a1e7d8_9634ce0d`, `hgcc-plugin:63219:b7f85c26_a220c466`, `hgcc:59832:8d57dafe_77f26eac`
- Related cards: `HG-EXP-951AC6E4C776CF0A`, `HG-EXP-97E30A78725D0A5E`, `HG-EXP-C1308962DED83B20`

## `HG-EXP-E16A4DA35D8CD413` - Evaluate fallbacks only on the default path

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `non_blocking_nit`.
- Judgment: When a caller-provided override makes a fallback irrelevant, evaluate the fallback only on the no-override path unless its evaluation is required for validation, correctness, or side effects.
- Reviewer intent: Make an explicit caller override select its result before computing a fallback that the override renders irrelevant.
- Desired quality: Intention-revealing selection logic that avoids unnecessary work and coupling on the override path.
- Rationale: Eagerly computing a discarded fallback performs unnecessary work and can couple the override path to metadata or preconditions it does not need. Frozen current-source evidence contains unrelated type-precision uses but does not contain the historical helper or verify its override semantics, so the judgment remains limited to analogous selection code.
- Scope: Precision-selection helpers in GCC plugins where zero denotes deriving a default and a nonzero argument is a complete caller override.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/ipa-lap.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `get_addr_operand`, `type_precision`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the value-selection control flow and confirm whether the fallback expression executes when the override is nonzero.
  - Inspect every operation in the fallback for calls, assertions, volatile access, trapping behavior, validation, or other side effects before making evaluation lazy.
  - Exercise both the zero-override and nonzero-override cases; verify identical selected values and, using instrumentation or a debugger, confirm that the metadata query is skipped only on the nonzero path.
- Counterexamples:
  - Both candidate expressions must be evaluated to validate their consistency or reject an invalid override.
  - The fallback performs a required side effect or establishes state used after selection.
  - The supposed override is only a hint and later logic still needs the derived value, so lazy evaluation would not remove the dependency.
- Taste dimensions: `intention_revealing_control_flow`, `avoid_unnecessary_work`, `explicit_invariants`
- Source intents: `hgcc:62332:00f9d1ea_e080a073`

## `HG-EXP-E2D557208C1FCEC0` - Use hierarchy-aware casts for GIMPLE downcasts

- Lifecycle: `active`; kind: `invariant`; generality: `gcc_domain`; enforcement: `Strong GCC API convention; normally request correction, though an existing kind guard means a raw cast is not by itself evidence of immediate wrong-code behavior.`.
- Judgment: When converting a generic GIMPLE pointer to an expected concrete subtype, use the GCC hierarchy helper that expresses the required behavior, such as as_a for an asserted downcast, rather than a raw static_cast.
- Reviewer intent: Make concrete GIMPLE subtype assumptions explicit and checking-aware at the conversion site.
- Desired quality: Idiomatic use of GCC's internal type hierarchy with cast behavior matched to the caller's proof and failure mode.
- Rationale: Hierarchy helpers document the IR-kind contract and can diagnose a violated assumption in checking configurations. The authoritative coding-style evidence explicitly identifies as_a as a checked downcast. The current-source excerpt contains only an ordinary numeric static_cast in unrelated code, so it neither verifies nor contradicts the GIMPLE rule and demonstrates why the trigger must remain type-hierarchy-specific.
- Scope: Conversions within GCC's GIMPLE class hierarchy in compiler and plugin C++ sources; ordinary C++ conversions are excluded.
- Applies by paths: `gcc/**/*.cc`, `hcc1/*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `as_a`, `gcall`, `static_cast`
- Applies by change_kinds: `implementation`
- Checks:
  - For each changed static_cast involving a GIMPLE pointer, identify the source static type, destination subtype, and the dominating proof of the statement kind.
  - Use as_a when the subtype is required, dyn_cast when mismatch is an expected branch, and isa when only a test is needed.
  - Build with checking enabled and exercise the affected path so a broken kind assumption would be diagnosed.
  - Confirm that an API already returning the concrete subtype is not wrapped in a redundant cast.
- Counterexamples:
  - Ordinary numeric, enum, qualifier, or unrelated C++ casts are outside this judgment.
  - Do not add a downcast when the called API already returns the concrete GIMPLE subtype.
  - Use dyn_cast rather than as_a when a subtype mismatch is valid control flow rather than an invariant violation.
- Taste dimensions: `reuse_existing_abstractions`, `test_oracle_quality`
- Source intents: `hgcc-plugin:63228:c12e4462_0e241b56`
- Related cards: `HG-EXP-179C76FA0AC2F118`, `HG-EXP-B934E8D5426CCD28`, `HG-EXP-C1308962DED83B20`

## `HG-EXP-E404C46BA97BC0D5` - Choose migration or removal after checking effective-target consumers

- Lifecycle: `active`; kind: `case_lesson`; generality: `subsystem`; enforcement: `conditional cleanup request: account for live consumers during review; removal of a predicate found unused may be deferred to a follow-up`.
- Judgment: When renaming or replacing an effective-target predicate, search the testsuite areas in scope for consumers of the old name. Account for live uses in the migration; if no consumer remains, consider removing the unused predicate, while allowing that cleanup to be deferred to an explicit follow-up.
- Reviewer intent: Determine whether an effective-target predicate still has consumers before deciding to rename it, migrate its uses, or remove it as unused.
- Desired quality: Testsuite target-selection helpers whose definitions remain aligned with their known consumers without retaining unnecessary replacement probes.
- Rationale: Effective-target procedures participate in test eligibility through DejaGnu directives. Renaming only a definition can leave live consumers stale, while replacing a predicate with no consumers preserves dead infrastructure. The source explicitly allowed removal of the reportedly unused predicate in a later patch, so immediate deletion and a before-and-after test-selection comparison are not supported acceptance requirements.
- Scope: Architecture-related effective-target predicate changes in GCC or companion testsuite support files and their directly in-scope consumers.
- Applies by paths: `gcc/testsuite/lib/target-supports.exp`, `**/testsuite/lib/target-supports.exp`, `**/testsuite/**/*`
- Applies by languages: `text`, `c`, `c++`
- Applies by ir: `TARGET`, `TESTSUITE`
- Applies by keywords: `dg-require-effective-target`
- Applies by change_kinds: `rename`, `interface`, `test`
- Checks:
  - Search for the exact old predicate name in the testsuite trees actually in scope, including a companion testsuite when the change identifies one.
  - Classify each hit as a definition or consumer and determine whether every live consumer has already migrated, still needs migration, or intentionally retains the old interface.
  - If no live consumer remains, question whether a replacement predicate is needed or whether the obsolete definition should be removed.
  - If unused-predicate removal is deferred, preserve it as follow-up cleanup rather than treating its absence from the current change as a consumer-migration failure.
- Counterexamples:
  - A live old-name consumer makes deletion unsupported until that consumer is migrated or the interface is intentionally retained.
  - A rename confined to a local implementation variable does not trigger consumer-wide effective-target migration.
  - An accepted deferral of a proven-unused predicate's removal is not, by itself, grounds to reject the current architecture-name change.
- Taste dimensions: `consumer_inventory`, `complete_migrations`, `dead_infrastructure`
- Source intents: `hgcc:64039:6e1cd51d_df6969c1`
- Related cards: `HG-EXP-769E78D08302251B`, `HG-EXP-F51874AD72DD0B40`

## `HG-EXP-E4D83D5C3BF3FF6B` - Use a Typed Null for an Empty-Block Split Point

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required when both the empty-block invariant and the overloaded API shape are confirmed.`.
- Judgment: When a preceding CFG operation guarantees that a newly created block is still empty and it must be split at its beginning, pass a GIMPLE-typed null split point instead of searching for a statement that cannot exist.
- Reviewer intent: Express a proven empty-block invariant directly while selecting the intended C++ CFG API overload unambiguously.
- Desired quality: CFG construction whose call arguments state the structural precondition and compile against the intended IR-specific overload.
- Rationale: Looking up a nonexistent last statement adds misleading work and hides the empty-block invariant. Current source confirms distinct split_block overloads for gimple pointers and RTL values, which supports the need for a typed null, but it does not prove that every block returned by split_edge remains empty; that precondition must be established locally.
- Scope: C++ GIMPLE CFG construction where split_edge is immediately followed by splitting its guaranteed-empty result block.
- Applies by paths: `hcc1/tree-loop-type-promotion.cc`, `**/*cfg*.cc`, `**/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`
- Applies by keywords: `split_edge`, `split_block`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Trace the block from split_edge to split_block and verify that no statement insertion or callback can populate it between the two calls.
  - Inspect the current split_block overload set and confirm that the null expression has the GIMPLE pointer type rather than relying on an untyped zero or ambiguous nullptr conversion.
  - Compile the affected C++ source to exercise overload resolution and run a checking build that verifies the resulting CFG.
  - Inspect the CFG dump to confirm that the split occurs at the beginning and preserves the expected predecessor and successor edges.
- Counterexamples:
  - Statements may have been inserted into the new block before the second split; use the actual required statement as the split point.
  - An RTL CFG transformation intentionally selects the rtx overload, so a GIMPLE-typed null would express the wrong domain.
  - The current API has a single unambiguous overload or a dedicated split-at-beginning helper; an explicit cast may then be redundant.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63331:f8e5cbdd_b7fd65b6`

## `HG-EXP-E4F4990E4B216EC6` - Verify dump guards against the current output API

- Lifecycle: `active`; kind: `review_question`; generality: `gcc_domain`; enforcement: `Non-blocking API-convention question; require a guard change only after current contract, caller, or multi-mode evidence demonstrates the mismatch.`.
- Judgment: When a patch adds or changes an external guard around \`dump_printf\`, verify the current API contract and comparable calls: use \`dump_enabled_p()\` instead of testing \`dump_file\` only when current implementation or mode evidence shows that the pointer test is too narrow.
- Reviewer intent: Prevent an external guard from suppressing framework-managed dump modes while preserving pointer checks required by direct file writes.
- Desired quality: Dump diagnostics whose enablement follows the current API contract consistently across supported modes.
- Rationale: A raw pointer guard would be incorrect if the framework can enable a \`dump_printf\` destination not represented by that pointer. However, the available dump reference shows unguarded \`dump_printf\` calls and \`dump_file\` guards for direct writes, while the supplied current-source excerpts show only \`fprintf\` guarded by \`dump_file\`. None verifies the claimed \`dump_printf\` and \`dump_enabled_p\` pairing, so the historical request remains a contract question rather than a reusable invariant.
- Scope: GCC and plugin C++ pass-output blocks that add or modify an external guard around \`dump_printf\`. Direct file writes are comparison cases rather than positive matches, and the supplied current source does not establish the historical guard convention.
- Applies by paths: `gcc/**/*.cc`, `plugin/**/*.cc`, `plugin/hcc1/tree-auto-loop-parallelize.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`
- Applies by keywords: `dump_enabled_p`, `dump_file`, `dump_printf`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Classify every edited output operation as a framework call such as \`dump_printf\` or a direct \`FILE \*\` write such as \`fprintf (dump_file, ...)\`.
  - Inspect the current declarations, implementation, and same-category callers of \`dump_printf\` and \`dump_enabled_p\` to determine whether enablement is internal or requires an external predicate.
  - Exercise each currently documented dump mode relevant to the pass and verify that the message appears when enabled and remains absent when disabled.
  - After any guard change, confirm that direct writes cannot dereference a null file pointer and that framework calls do not emit duplicate messages.
- Counterexamples:
  - A direct \`fprintf\` to \`dump_file\` inherently requires a valid file pointer; replacing that check solely for visual consistency would be unsafe.
  - An unguarded \`dump_printf\` can be correct when the current API performs its own enablement check; the mere absence of \`dump_enabled_p()\` is not proof of a defect.
- Taste dimensions: `deterministic_configuration`, `diagnostic_precision`, `local_consistency`
- Source intents: `hgcc:61199:fe1ebc65_c4d16ff8`
- Related cards: `HG-EXP-9326FEE9ABEE5BF2`, `HG-EXP-C247DF7692156A35`, `HG-EXP-E13323110BEE3698`

## `HG-EXP-E57FC2938DA33D72` - Document behavior-changing helper parameters

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `explicit low-severity documentation-completeness request`.
- Judgment: When a helper parameter changes which values are traversed, classified, or treated specially, its leading contract should state that behavioral role rather than merely name the parameter.
- Reviewer intent: Make a helper contract self-contained when a non-obvious argument changes traversal or classification behavior.
- Desired quality: Callers and maintainers can predict a helper's behavior from its signature-adjacent documentation.
- Rationale: A set or context parameter can materially change results while its type reveals little about the policy it carries. Omitting that role makes calls, reviews, and later modifications less safe.
- Scope: Leading documentation for plugin loop/SSA helpers whose set-like argument changes traversal or classification. It does not require prose for self-evident parameters. The acknowledged rewrite is absent, and the no-exact-hit current-source record does not confirm the project-specific helper API upstream.
- Applies by paths: `plugin/**/tree-ssa-loop-*.cc`, `plugin/hcc1/tree-ssa-loop-matrix-exp.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `iter_tree_set`
- Applies by change_kinds: `documentation`, `interface`, `implementation`
- Checks:
  - Trace every read of the non-obvious parameter through the helper and enumerate the traversal, classification, or special-case decisions it affects.
  - Check that the leading documentation describes the helper's operation and the caller-visible effect of the parameter, not only its type or name.
  - Inspect all call sites, including materially different argument states when present, and verify that the documented contract explains their expected behavior.
  - Compare the final signature, implementation, and leading documentation after the patch and flag stale parameter names or effects.
- Counterexamples:
  - A conventional parameter whose meaning and effect are already self-evident from its name, type, and surrounding contract does not need redundant prose.
  - Pure implementation mechanics that impose no caller-visible behavior or obligation should not be copied into the interface contract.
- Taste dimensions: `reuse_existing_abstractions`, `explicit_invariants`
- Source intents: `hgcc:61073:67d322a2_09f3d79e`
- Related cards: `HG-EXP-35D4868C94B33778`, `HG-EXP-47F3CA4770D64212`, `HG-EXP-6FF5DA42E0974CA7`, `HG-EXP-A251971D2D33385F`, `HG-EXP-F86D77C8B9FCDF19`

## `HG-EXP-E586E5B1DB600F2D` - Make void-return handling deliberate in signature classifiers

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Direct correctness question: require evidence of safe deliberate handling, but request a code change only if that proof fails or the behavior is unclear.`.
- Judgment: When a signature classifier may receive void-returning functions, verify a deliberate safe path before applying pointer- or integer-value predicates; safe generic rejection can satisfy the requirement without a redundant special case.
- Reviewer intent: Ensure a classifier that inspects arbitrary function signatures safely handles the valid void-return case before applying value-type assumptions.
- Desired quality: Candidate filtering is total across valid return categories and admits or rejects void-returning declarations intentionally.
- Rationale: Void cannot satisfy a value-returning selector or comparator contract, but the historical snippet may already reject it safely. The frozen upstream search found no exact implementation hit, so this is a request to prove total handling rather than an assertion of a current crash.
- Scope: Plugin IPA selector or comparator classifiers that inspect arbitrary function signatures and reason about return-value properties.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `void`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Enumerate every valid return-type category and trace the classifier's path for a void-returning declaration.
  - Verify that void reaches rejection or an explicitly supported path before any cast, dereference, or property query that requires a value type.
  - Add or run a boundary test with a void-returning declaration and confirm safe rejection unless the classifier contract intentionally accepts it.
- Counterexamples:
  - No new branch is needed when existing total type predicates already reject void before any unsafe operation and the behavior is clear.
  - A helper whose validated caller contract excludes void-returning functions does not need duplicate handling if that precondition is enforced and documented.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:64289:00cc5b2b_a8d2352b`
- Related cards: `HG-EXP-EAD40DF4AE06F851`

## `HG-EXP-E5A4D0A959527D31` - Expand non-obvious interface abbreviations near their declarations

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory maintainability nit; request an expansion or clearer name only after confirming that local context does not already make the meaning reliable.`.
- Judgment: A retained domain-specific abbreviation in an interface name should be expanded near its declaration when readers cannot recover its meaning reliably from local context.
- Reviewer intent: Keep interface contracts understandable without forcing readers to guess a domain-specific abbreviation.
- Desired quality: Self-explanatory declarations whose retained local abbreviations have an authoritative nearby definition.
- Rationale: An unexplained abbreviation obscures the contract and makes correct maintenance or reuse harder; guessing its expansion in documentation can compound the problem, so the actual meaning must be established first.
- Scope: Alias-walker interface declarations in C++ plugin headers that retain a locally non-obvious abbreviation; excludes universally established domain acronyms and abbreviations already defined nearby.
- Applies by paths: `plugin/hcc1/ipa-*.h`, `plugin/hcc1/ipa-alias-walker.h`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `builtin_dist`, `dist`
- Applies by change_kinds: `interface`, `documentation`
- Checks:
  - Search the declaration, implementation, adjacent interfaces, and governing documentation for an authoritative expansion of the abbreviation.
  - If no authoritative expansion is recoverable, obtain it from the interface owner or prefer a clear rename rather than inventing documentation.
  - Verify that the chosen comment or name appears near the declaration and consistently describes the method's actual contract.
  - Search the component for other uses of the abbreviation and flag contradictory expansions.
- Counterexamples:
  - Established GCC-domain abbreviations such as CFG, SSA, or IPA when the intended audience and local conventions make them unambiguous.
  - An identifier whose nearby type, full-name alias, or existing comment already defines the abbreviation.
  - A private temporary whose meaning is immediately evident and does not form part of a reusable interface.
- Taste dimensions: `interface_clarity`, `local_consistency`
- Source intents: `hgcc:60121:ef891779_1deefb03`
- Related cards: `HG-EXP-1878CEA2224B0C6F`

## `HG-EXP-E5AE7EB52BA7AAAA` - Avoid rescanning after SSA-aware use replacement

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required_in_the_evidenced_lifecycle`.
- Judgment: After an SSA-aware replacement operation, omit a generic statement refresh only when every affected use and inserted statement was maintained by the APIs used and no raw mutation remains.
- Reviewer intent: Avoid obscuring metadata ownership when a narrowly evidenced use-replacement path already maintains the affected statement.
- Desired quality: Statement updates justified by an actual unregistered operand mutation.
- Rationale: The historical case supports this narrow lifecycle, but the selected current-source hits do not cover its use-replacement API. Reviewers must therefore trace the complete mutation sequence rather than generalizing that existing statements never require update_stmt.
- Scope: Existing statements affected by an SSA-aware use replacement followed by insertion of a related assignment.
- Applies by paths: `**/*unswitch*.cc`, `hccx/elunswitch.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `update_stmt`
- Applies by change_kinds: `implementation`
- Checks:
  - List every operand and use changed by the replacement sequence and identify the API responsible for each metadata update.
  - Confirm that the affected existing statement is not also modified through a raw setter or operand slot.
  - Check the inserted assignment's registration separately from the existing statement's use replacement.
  - Run the SSA verifier and a test that exercises the replaced use and return path.
- Counterexamples:
  - Any affected operand was changed directly without an SSA-aware helper.
  - The replacement invalidates memory SSA or another analysis requiring broader repair.
  - The current replacement API does not maintain all metadata assumed by the historical sequence.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63272:3790fdf6_cf66e544`
- Related cards: `HG-EXP-3C60ECF2C32D1E1F`, `HG-EXP-D17F542A0FFCE920`

## `HG-EXP-E8A929FB490BCC6C` - Match discriminator names to their actual semantic domain

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `ask_then_require_rename_only_on_demonstrated_mismatch`.
- Judgment: When an enum kind or discriminator is reused for objects beyond the concept named by its identifier, require a name that describes the broadened semantic domain; keep the existing name when its original invariant still holds.
- Reviewer intent: Prevent an internal discriminator from carrying a narrower name than the objects and invariants it now represents.
- Desired quality: Semantically precise SLP identifiers that expose rather than obscure caller-visible invariants.
- Rationale: Readers and callers infer admissible objects from discriminator names, so a stale narrow name can propagate invalid assumptions. The frozen upstream snapshot has no exact identifier hit and therefore does not establish either that the discriminator still exists or that its domain actually broadened.
- Scope: SLP changes that reuse an instance-kind discriminator while broadening the roots or objects accepted by a generalized vectorization feature. This is a diff-level semantic question, not a claim about the identifier in current upstream source.
- Applies by paths: `gcc/tree-vect-slp.cc`, `gcc/tree-vect-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `slp_inst_kind_loop_exit_group`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - Enumerate every writer that assigns the discriminator and classify the objects assigned before and after the change.
  - Inspect every reader, switch arm, assertion, and guard for assumptions tied to the old name's domain.
  - Produce at least one accepted object outside the old concept before requesting a broadened name.
  - If a rename is justified, search all references and update associated dumps, diagnostics, comments, and tests consistently.
- Counterexamples:
  - If every object carrying the discriminator remains a loop-exit group, generalized surrounding behavior alone does not justify renaming it.
  - A purely aesthetic alternative name without a demonstrated semantic-domain mismatch is insufficient grounds for interface churn.
- Taste dimensions: `explicit_invariants`, `ownership_clarity`
- Source intents: `hgcc:60290:f4286546_7574adc9`
- Related cards: `HG-EXP-5639AFDECBDCCE79`

## `HG-EXP-EAC37DF6BF3E43A7` - Document broadened predicate semantics

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Require the contract documentation for the non-obvious helper, while treating the missing comment alone as a maintainability defect rather than proof of functional failure.`.
- Judgment: When a loop-bound predicate recognizes more than ordinary equality or changes behavior through a mode flag, document the accepted equivalences and the flag's meaning at the declaration before callers rely on it.
- Reviewer intent: Expose semantic differences from ordinary equality at the predicate boundary so reviewers and callers can validate loop-bound assumptions without reconstructing the implementation.
- Desired quality: Reviewable loop-bound predicates with explicit caller-facing contracts.
- Rationale: Undocumented semantic broadening can make callers assume strict equality, misuse a boolean mode, or reason inconsistently about guards and boundaries. Frozen-source matches for the same token are only an unrelated target-machine local variable, so they do not verify the reviewed helper or establish a wider current-source convention.
- Scope: New or modified non-obvious predicate helpers in loop-optimization C++ sources. Current-source verification found only same-spelled local variables in an unrelated target machine description, not the loop helper shape at issue.
- Applies by paths: `gcc/tree-loop-group-tile.cc`, `gcc/tree-loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `op_equal_p`
- Applies by change_kinds: `implementation`, `interface`, `documentation`
- Checks:
  - Enumerate every implementation branch that makes the predicate succeed, including operand unwrapping and non-strict equivalences, and compare that list with the declaration comment.
  - Trace every changed call site and verify that each literal or variable passed as the mode maps unambiguously to documented behavior.
  - Exercise or inspect focused cases for strict equality, every broadened equivalence, and adjacent near-misses, and confirm the observed result matches the contract.
- Counterexamples:
  - A thin predicate whose name and signature unambiguously express ordinary equality, with no mode or hidden normalization, does not need a comment that merely repeats its code.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:59470:471df4d1_0b970ce6`
- Related cards: `HG-EXP-5639AFDECBDCCE79`, `HG-EXP-8E7391F8AFB3A680`, `HG-EXP-C2EFFB3A5755CF56`

## `HG-EXP-EAD40DF4AE06F851` - Place assertions where the phase contract guarantees presence

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required_correctness_boundary`.
- Judgment: Do not assert inside a shared lookup when absence is valid during any supported phase; assert at a caller only after that caller's phase contract guarantees the entry exists.
- Reviewer intent: Keep shared lookups nullable while placing assertions only at layers that own a genuine presence precondition.
- Desired quality: Phase-aware invariants that expose impossible states without aborting legitimate early-analysis paths.
- Rationale: Turning an expected no-match result into an internal compiler failure breaks valid staged analysis. A caller-local assertion remains useful when registration has already been guaranteed there.
- Scope: Applies to nullable type-registry lookups reused across staged IPA analysis. Current upstream matches are unrelated uses of the local identifier access_type and do not verify the plugin lookup contract.
- Applies by paths: `**/ipa-struct-reorg.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `access_type`, `find_type`, `gcc_assert`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Enumerate all callers of the lookup and classify the analysis phase and expected no-match behavior of each call.
  - Trace the lookup contract and every null branch; reject an internal assertion if any supported caller can legitimately receive null.
  - Where one caller guarantees prior registration, place the assertion after that lookup and exercise both an early no-match path and the guaranteed-match path.
- Counterexamples:
  - A lookup specified as total after a registry is sealed may assert internally if every caller is constrained to that phase.
  - Recoverable malformed input should follow an error or fallback path rather than being reclassified as an internal invariant.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc-plugin:63210:80f39e55_24fe792c`
- Related cards: `HG-EXP-179C76FA0AC2F118`, `HG-EXP-49E026008595ABF1`, `HG-EXP-72EF10E39B37B969`, `HG-EXP-AAF5A12318F1E645`, `HG-EXP-E586E5B1DB600F2D`

## `HG-EXP-EB155453B0A919DC` - Use subtraction only for representable sign-only tie-breaks

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Non-blocking simplification nit; request the change only after the range and sign-only contract are demonstrated.`.
- Judgment: A sign-only comparator over bounded nonnegative indices may use direct subtraction only when the result type represents every possible difference; retain explicit comparisons when overflow, wrapping, or normalized return values matter.
- Reviewer intent: Reduce comparator ceremony while protecting the sign contract and overflow safety.
- Desired quality: Concise comparator code with provably preserved ordering semantics.
- Rationale: A branch chain can obscure a simple qsort sign contract, while direct subtraction can overflow or wrap and can violate callers that require normalized results. Frozen-source verification yielded no exact API hit, so the simplification remains limited to the evidenced patch shape.
- Scope: Comparator tie-breakers in vectorizer C++ code where bounded basic-block indices share a type and only the return sign is consumed.
- Applies by paths: `gcc/tree-vect-isomorphic-branches-slp.cc`, `gcc/tree-vect-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `SSA`
- Applies by keywords: `qsort`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect both operand types, the comparator return type, and their bounds; calculate whether the minimum and maximum possible differences are representable.
  - Trace every consumer of the comparator result and confirm it distinguishes only negative, zero, and positive values rather than requiring exactly -1, 0, or 1.
  - Exercise equal, ascending, descending, minimum-index, and maximum-index pairs and verify the ordering result without signed overflow or unsigned wrapping.
- Counterexamples:
  - Unsigned subtraction that wraps before conversion is not a safe replacement for explicit comparisons.
  - A narrower comparator return type may not represent the difference between the largest and smallest valid indices.
  - A consumer that persists or tests exact -1 and 1 values does not have a sign-only contract.
- Taste dimensions: `conciseness`, `explicit_invariants`
- Source intents: `hgcc:63443:7ca9e318_f118f5be`
- Related cards: `HG-EXP-02CBF96190724B9E`, `HG-EXP-683FF191536F1154`

## `HG-EXP-EC8EF25D8610A669` - Express required output parameters as references

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `recommendation`.
- Judgment: For a C++ helper output parameter that must always bind to caller storage and is never reseated, use a reference rather than a nullable pointer.
- Reviewer intent: Make a helper's required-output contract explicit in its C++ type and remove an unsupported null-use path.
- Desired quality: An idiomatic, minimal interface that distinguishes required output storage from genuinely optional or nullable values.
- Rationale: A pointer advertises nullability and adds dereference noise even when the implementation requires an object on every path. Verification found no exact current-source API hit for the historical helper, so this remains a narrow interface lesson rather than evidence about a current GCC declaration.
- Scope: C++ IPA helper changes where a scalar output is passed by pointer, every caller supplies storage, and the callee treats the pointer as non-null.
- Applies by paths: `gcc/ipa*.cc`, `gcc/ipa-branch-outline.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `bool`
- Applies by change_kinds: `interface`, `implementation`
- Checks:
  - Enumerate all declarations and callers of the changed helper and verify that every caller supplies an object rather than null.
  - Trace assignments to the parameter itself and confirm that the helper never reseats it or uses null as a distinct state.
  - Check every control-flow path for unconditional dereferences or writes that establish a required-output precondition.
  - After a reference conversion, verify that declarations, definitions, calls, reads, and writes consistently use reference syntax.
- Counterexamples:
  - The output is optional and null explicitly means that the caller does not request it.
  - The callee must reseat the pointer, return nullable storage, preserve a C ABI, or follow an externally constrained pointer-based interface.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59464:ce59dea8_62566edc`
- Related cards: `HG-EXP-46061212D2325856`

## `HG-EXP-EEC2A53CB5A02691` - Prefer RAII Vectors Only When Their Contract Fits

- Lifecycle: `active`; kind: `heuristic`; generality: `gcc_domain`; enforcement: `Conditional project preference; request the substitution only after the relevant lifetime, API, and evidenced build-configuration requirements are shown compatible.`.
- Judgment: Prefer auto_vec for a function-local growable collection when it satisfies the required storage, ownership, capacity, and API contract; do not treat it as an automatic substitute for every raw vec declaration.
- Reviewer intent: Use an established self-initializing vector for local storage when its lifetime, capacity, ownership, and API semantics match the collection's needs.
- Desired quality: Idiomatic local container ownership with initialization and cleanup encoded by the type.
- Rationale: Authoritative guidance conditionally prefers established RAII containers, and the current-source records demonstrate local auto_vec declarations without proving equivalence for the historical collection. The reported configuration-sensitive compile failure makes validation substantive, while the supplied thread does not establish which representation was ultimately adopted.
- Scope: GCC C++ implementation code selecting a representation for a function-local growable collection.
- Applies by paths: `gcc/**/*.cc`, `gcc/tree-ssa-loop-precomp-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `auto_vec`, `vNULL`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the collection through construction, mutation, escape, transfer, and destruction, and list the vector operations the changed code requires.
  - Compare its capacity, ownership, storage, escape, and transfer requirements with the proposed auto_vec form rather than inferring equivalence from the type name.
  - Verify that no callee retains raw storage and that no operation depends on the raw vec's explicitly initialized representation.
  - Compile the changed translation unit in any build configuration specifically implicated by the diff or review evidence, and run the nearest affected test when behavior may change; expand the matrix only when the patch identifies additional configuration-sensitive paths.
- Counterexamples:
  - The collection transfers ownership or exposes raw storage through semantics the proposed auto_vec form does not provide.
  - The code requires an explicitly initialized raw-vec representation as part of an API contract.
  - The proposed declaration fails in the configuration implicated by the change or alters an observably required destruction point.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59832:4123683e_4d43be0d`
- Related cards: `HG-EXP-5A172EB2FAE98B72`, `HG-EXP-7C86A0CF71BD98F9`, `HG-EXP-8E3507ED309C13D8`, `HG-EXP-B95320DFFCFE87FA`, `HG-EXP-C4FD4B2BC32C9A7F`

## `HG-EXP-F025C5BC45E6684C` - Keep Partition Metadata Parameters Semantically Aligned

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required`.
- Judgment: When a helper accepts both a partition selector and an SCC identifier, verify that the identifier selects, validates, or otherwise corresponds to that partition; remove it if it is unused and no compatibility contract requires it.
- Reviewer intent: Ensure that adjacent partition metadata parameters describe and control the same selected entity.
- Desired quality: A minimal helper interface whose SLP partition and SCC inputs have an implemented, auditable relationship.
- Rationale: An ignored SCC identifier beside a partition flag implies a relationship that the callee does not enforce, concealing incorrect caller assumptions and inviting later misuse. Verification found no exact current-source API hit, which neither proves the historical mismatch nor establishes that such a parameter is forbidden in a correctly implemented design.
- Scope: Loop-distribution helpers that combine an SLP partition selection with SCC metadata during partition code generation.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `GIMPLE`
- Applies by keywords: `slp_partition`, `slp_scc_num`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Trace the SCC formal through the entire helper and identify every selection, validation, or data-access decision it controls.
  - At each call site, prove that the supplied SCC is the one represented by the selected SLP partition.
  - If the value controls nothing, verify that the patch removes the formal and every corresponding caller argument.
  - If the value is retained, add or inspect a multiple-partition test whose result distinguishes a correctly aligned SCC from a mismatched one.
- Counterexamples:
  - Retain the SCC parameter when it is used to select or validate the exact partition being generated.
  - A required callback or compatibility signature can justify a locally unused parameter when that contract is explicit.
  - Do not infer a mismatch merely from parameter adjacency when the body establishes the relationship through a documented mapping.
- Taste dimensions: `truthful_interfaces`, `reuse_existing_abstractions`
- Source intents: `hgcc:62809:e17860bd_08b512dd`
- Related cards: `HG-EXP-042467DAA1962993`, `HG-EXP-35D4868C94B33778`, `HG-EXP-4813D6512F24C456`, `HG-EXP-AA7F3DA852D9FE09`, `HG-EXP-DDCE4FACADEB4CA9`

## `HG-EXP-F0FCC1C31BC09791` - Keep typed flag interfaces coherent for demonstrated operations

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory and conditional on demonstrated intersection use; the historical request was explicitly forward-looking.`.
- Judgment: When a typed enum is deliberately used as a combinable bitmask and changed or documented callers need intersection or masking, provide a type-preserving intersection operation or an equally clear typed helper.
- Reviewer intent: Protect a typed combinable-flag abstraction from being bypassed when callers need to test intersections or mask individual reasons.
- Desired quality: A type-safe, readable flag interface whose operations match demonstrated caller needs without adding a speculative full operator set.
- Rationale: An OR-only abstraction can force intersection consumers to cast to the underlying integer or introduce ad hoc masking helpers. The frozen upstream search found no exact API hit, so this remains a narrow interface lesson rather than evidence that current GCC requires this operator pattern generally.
- Scope: Typed escape-reason bitmasks in plugin headers where OR is exposed and intersection is required by changed or documented callers.
- Applies by paths: `plugin/**/*.h`, `plugin/hcc1/include/ipa-struct-reorg.h`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `escape_type`, `operator|`, `operator&`
- Applies by change_kinds: `interface`, `implementation`
- Checks:
  - Inspect the changed type declaration and every changed caller to confirm that values are combined and that intersection or masking is actually required.
  - Search changed callers for underlying-integer casts, raw masking, or one-off helpers that bypass the typed abstraction.
  - Verify that the proposed operation preserves the wrapper type and handles zero, single-bit, and multi-bit values in the relevant compile or test target.
  - If no intersection consumer or documented near-term use exists, record the addition as optional rather than requiring a complete speculative operator family.
- Counterexamples:
  - A mutually exclusive enum whose values are never combined does not need bitmask operators.
  - An existing typed contains-or-has-flag helper can make an AND overload redundant.
  - Providing every arithmetic and bitwise operator merely for symmetry is unsupported when callers do not need those operations.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`, `test_oracle_quality`
- Source intents: `hgcc:61074:25f1fbb7_122b2de7`
- Related cards: `HG-EXP-0F4B5609F1F10570`, `HG-EXP-16B6E68963A169AE`, `HG-EXP-78FD0B18D96B34E2`, `HG-EXP-F5953C9D9FC84B37`

## `HG-EXP-F1F7B500F3FB927B` - Keep per-invocation depth budgets private

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: Pass a traversal depth budget by value when it is only a fresh per-invocation countdown; expose mutable budget state only when callers intentionally share it or must observe the remainder.
- Reviewer intent: Prevent reset omissions and accidental coupling by making a traversal helper own state that has no meaning outside one invocation.
- Desired quality: A small, self-contained API with an independent recursion or expansion budget for each call.
- Rationale: Caller-managed counters require repetitive initialization and can be reused accidentally after depletion, causing later traversals to terminate early. A value-owned countdown encodes independence in the interface and permits literal limits. No exact helper exists in the frozen upstream snapshot, so this remains a narrow design preference rather than a current GCC-wide rule.
- Scope: IPA or plugin traversal helpers whose depth parameter is only an internal countdown for a single expansion call.
- Applies by paths: `**/ipa-*.cc`, `plugin/hcc1/ipa-lap-dp.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `generate_poev_1`, `depth`, `limit`
- Applies by change_kinds: `implementation`, `interface`, `test`
- Checks:
  - List all callers and verify whether each initializes the same budget immediately before the call and ignores its remaining value afterward.
  - Trace reads and writes through any pointer or reference parameter to determine whether state is genuinely shared across invocations.
  - Compare two consecutive invocations in a focused test; verify the second receives a full budget regardless of how deeply the first traversed.
  - After changing ownership, compile the affected callers and run traversal tests at zero, boundary, and exhausted depth.
- Counterexamples:
  - Mutually recursive traversals intentionally consuming one shared global budget need shared mutable state.
  - A caller that reports or adapts behavior from the remaining budget requires an observable result or reference contract.
  - A state object carrying cancellation, diagnostics, or aggregate work limits is not merely a private countdown.
- Taste dimensions: `state_ownership`, `api_surface_minimization`
- Source intents: `hgcc:62443:ad57cb52_fc03be5d`
- Related cards: `HG-EXP-C142DD7F15B95C1E`

## `HG-EXP-F52718932CB13E34` - Pass loop objects when helper semantics require loop identity

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory_interface_simplification`.
- Judgment: When every caller already holds a live loop object and the helper operation is defined by object identity, pass that object and compare it directly instead of converting identity to a loop number.
- Reviewer intent: Express loop identity directly in helper interfaces when callers already hold the relevant live object.
- Desired quality: A type-aligned helper interface with less coupling to incidental numeric loop identifiers.
- Rationale: A numeric surrogate adds an opportunity to pass an unrelated identifier and couples the helper to loop numbering. Current source confirms that \`loop_p\` remains a GCC type and is used for live loop objects, but the evidence does not locate the historical helper, enumerate its callers, or prove that numeric identity is inappropriate in other interfaces.
- Scope: Loop-analysis helpers whose existing callers already possess a live loop object and locate a recurrence by identity.
- Applies by paths: `gcc/*loop*.cc`, `gcc/*loop*.h`, `gcc/tree-loop-group-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `loop_p`, `num`
- Applies by change_kinds: `interface`, `implementation`
- Checks:
  - Use symbol search on the changed helper to enumerate every caller and record whether each caller already has the exact live loop object.
  - Inspect the helper comparison and confirm that it seeks object identity rather than a stable numeric key.
  - Check object lifetime across every call; do not pass a pointer when the object may be unavailable or invalid at the interface boundary.
  - Build the affected compiler component and run the relevant loop tests after changing the parameter type and comparisons.
- Counterexamples:
  - A serialized format, diagnostic record, or external boundary may intentionally expose only a numeric loop identifier.
  - A numeric value may be the actual semantic key rather than a surrogate for object identity.
  - Passing a loop pointer is unsupported when callers do not possess a live object with a valid lifetime.
- Taste dimensions: `reuse_existing_abstractions`, `focused_patches`
- Source intents: `hgcc:63074:06f88411_41e67d1a`
- Related cards: `HG-EXP-66E3CC91A77D93F2`, `HG-EXP-8E3507ED309C13D8`, `HG-EXP-C2EFFB3A5755CF56`

## `HG-EXP-F5953C9D9FC84B37` - Ask Whether a Single-Reason Mask Predicate Should Be Parameterized

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory design question; do not require parameterization without evidence of callers sharing the exact-equality semantics.`.
- Judgment: When a new predicate's only apparent specialization is an exact comparison against \`does_not_escape\` combined with one escape reason, ask whether a parameterized helper would serve actual analogous callers; do not require generalization without reuse evidence.
- Reviewer intent: Before fixing one escape reason into a new exact-mask helper, check whether actual callers for other reasons need the same operation.
- Desired quality: A deliberate choice between a specialized predicate and a parameterized exact-mask query, based on the semantics of actual callers.
- Rationale: The reviewed helper encoded an exact comparison for one escape reason, and the reviewer tentatively proposed a parameterized operation while asking whether other reasons could use it. The supplied context does not demonstrate multiple callers requiring identical semantics, and the acknowledgement does not show whether the design suggestion was implemented. The checklist supports documenting callers and the purpose of reusable interfaces, while the no-exact-hit record does not establish an upstream API precedent. The question therefore remains advisory and case-specific.
- Scope: C++ escape-state interfaces in an IPA plugin where a new predicate compares the complete stored state with a baseline plus one escape reason.
- Applies by paths: `hcc1/include/*.h`, `hcc1/include/ipa-struct-reorg.h`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `only_escape_return`, `only_escape_by`, `does_not_escape`, `escape_return`, `escape_type`
- Applies by change_kinds: `interface`
- Checks:
  - Inspect the predicate expression and determine whether it tests exact equality with a baseline plus one reason, rather than bit inclusion or acceptance of several reasons.
  - Search the local subsystem for other reason-specific escape queries and inventory the semantics and callers of each one.
  - If actual callers share the same exact-single-reason operation, verify that a proposed parameterized helper accepts the selected reason and rejects masks containing additional reasons.
  - If the specialized helper is retained, identify whether its name communicates domain meaning beyond substituting one reason value.
- Counterexamples:
  - A caller tests whether a reason bit is present while allowing additional reasons; that is not the same operation as exact equality.
  - A specialized predicate carries distinct domain meaning that would be obscured by exposing a generic mask query.
  - Only one stable use needs the operation and no analogous caller is found, so parameterization would add an unsupported abstraction.
- Taste dimensions: `reuse_existing_abstractions`, `local_consistency`
- Source intents: `hgcc-plugin:64107:e80e6428_f534da2b`
- Related cards: `HG-EXP-0B7810B726F62287`, `HG-EXP-16B6E68963A169AE`, `HG-EXP-F0FCC1C31BC09791`

## `HG-EXP-F9555F156A98C795` - Prefer the canonical RTX handle when its abstraction applies

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `non_blocking_nit`.
- Judgment: Use the canonical \`rtx\` alias for generic RTL handles when it is in scope and matches surrounding interfaces; keep \`rtx_def\` where declaration order or type-level machinery requires the underlying type.
- Reviewer intent: Use GCC's established generic RTL-handle abstraction consistently while respecting declaration-order and type-level constraints that require the underlying type.
- Desired quality: Idiomatic, locally consistent RTL interfaces.
- Rationale: The alias communicates generic RTX-handle semantics and avoids exposing representation detail without purpose. Current GCC contains legitimate \`rtx_def\` spellings, including a declaration before \`rtx\` is defined and type-oriented hasher interfaces, so the evidence rules out a blanket replacement policy.
- Scope: GCC-facing C++ declarations and definitions that represent generic RTL object handles and have the canonical alias available.
- Applies by paths: `hclog/hygon-logger-gcc.h`, `**/*.h`, `**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `RTL`
- Applies by keywords: `rtx`, `rtx_def`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - At each generic pointer declaration, verify that the \`rtx\` alias is visible at that point in include and declaration order.
  - Compare the declaration with adjacent RTL APIs and use their spelling when the semantic role is the same.
  - Search the affected diff for other generic \`rtx_def \*\` spellings and classify each as an alias candidate or a documented exception.
  - Preserve a more specific RTX subtype when its type conveys constraints that generic \`rtx\` would erase.
- Counterexamples:
  - The declaration appears before the \`rtx\` typedef is available.
  - A hash or template interface intentionally names \`rtx_def\` as its underlying key type.
  - The value has a more specific type such as an instruction subtype, so replacing it with generic \`rtx\` would lose information.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:62519:6b2ff9da_0f4a6954`

## `HG-EXP-F975940166416056` - Use insertion results to couple membership and mutation

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `advisory after verifying the current API contract`.
- Judgment: When a set insertion API reports whether an element was already present, use that result as the membership-and-mutation decision instead of a separate contains-then-add sequence, after verifying the return polarity.
- Reviewer intent: Avoid duplicate lookup and state drift by using a set mutation operation's verified result as the decision about whether insertion occurred.
- Desired quality: Concise set-growth logic with membership testing and mutation reporting performed by one API operation.
- Rationale: A separate lookup repeats work and can diverge from the mutation it is meant to predict. The sampled current source confirms hash_set and contains usage but does not establish hash_set::add's current return contract, so reviewers must recheck that contract rather than inherit the historical polarity uncritically.
- Scope: hash_set-backed closure or worklist code that checks membership only to insert the same value and report whether the set grew.
- Applies by paths: `**/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`, `IPA`
- Applies by keywords: `hash_set`, `contains`, `add`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the current hash_set::add contract and record whether its return value means already present or newly inserted.
  - Search the changed loop for contains followed by add on the same set and value, and verify that insertion is intended on every path reaching the pair.
  - Replace the pair conceptually with one add call and confirm that no behavior depended on the interval between lookup and mutation.
  - Test both a new element and a duplicate element, checking the set contents and the reported growth result.
- Counterexamples:
  - Keep a membership-only query when the code must not mutate the set.
  - Do not fold the operations when insertion is conditional on work performed after the membership test.
  - An insertion API with different return semantics cannot be substituted without adapting its polarity.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63228:7a0c9109_2f2a4300`
- Related cards: `HG-EXP-3A3AE97A71B0E34D`, `HG-EXP-8E3507ED309C13D8`, `HG-EXP-96629704C6E19DDD`

## `HG-EXP-FA14FC2999725EB0` - Consider predicate-style names for block conflict queries

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Optional naming suggestion; do not infer or require a behavior change from it.`.
- Judgment: For a terse Boolean helper name in basic-block conflict analysis, ask whether a predicate-style name would be clearer at call sites; choose polarity-bearing wording only after reading the complete return contract.
- Reviewer intent: Improve the readability of a Boolean helper that checks one basic block by considering a predicate-style name whose queried condition and scope read naturally.
- Desired quality: A concise Boolean helper name that reads clearly at call sites without implying an unverified return contract.
- Rationale: The source contains a tentative naming suggestion, not a request to change behavior. The existing name already contains a basic-block marker, while the supplied implementation window ends before the helper and its callers are complete; visible false returns on detected conflicts therefore do not establish the full result polarity. No contract inversion, caller-wide behavior change, or testing obligation follows from the naming suggestion. The no-exact-hit record does not resolve the current API.
- Scope: Naming of Boolean helpers in C++ IPA or CFG code that query conflicts within one basic block; excludes return-contract changes and conclusions drawn from incomplete helper bodies.
- Applies by paths: `plugin/hcc1/**/*.cc`, `plugin/hcc1/ipa-alias-walker.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `IPA`
- Applies by keywords: `bb_conflict`, `basic_block`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - Read the helper's complete declaration, comment, and body and describe what its true and false results mean before evaluating a polarity-bearing name.
  - Inspect representative call-site expressions and nearby Boolean helper names to determine whether the proposed predicate form and placement of the block scope read naturally.
  - If a proposed predicate prefix implies a result polarity that the complete implementation does not establish, request clarification or a different name rather than a behavior change.
- Counterexamples:
  - Leave the name unchanged when it already follows the local convention and reads clearly at its call sites.
  - Do not require a particular predicate spelling from a partial function window that omits remaining returns and callers.
  - A naming suggestion does not justify inverting the helper or rewriting callers merely to make the suggested spelling fit.
- Taste dimensions: `semantic_naming`, `local_consistency`
- Source intents: `hgcc:60121:0f632284_dfe55a8b`
- Related cards: `HG-EXP-08929729C8F93E2B`, `HG-EXP-246229525D3240AD`, `HG-EXP-9EE565DCDD0B95AF`

## `HG-EXP-FAAB2514DB0521E4` - Treat const_cast in an observer as a const-correctness signal

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `correctness_oriented_suggestion`.
- Judgment: A \`const_cast\` inside a read-only accessor is a review signal: if the callee only observes state, make the callee const; if mutation or a legacy boundary is real, keep and justify the exception.
- Reviewer intent: Express read-only behavior in the type system and require an explicit justification when an observer crosses a non-const boundary.
- Desired quality: Const-correct observer interfaces without casts that hide mutation.
- Rationale: Casting away constness weakens the observer contract and can conceal accidental mutation. Current GCC contains both casts accompanied by questions about missing const qualification and casts used at other API boundaries, so occurrence alone does not prove a defect; the callee's behavior must be traced.
- Scope: C++ observer accessors whose const call path casts away object constness solely to invoke another member or legacy API.
- Applies by paths: `hclog/hygon-logger.h`, `**/*.h`, `**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `const_cast`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Trace the callee and all functions it invokes, including lazy caches, and identify every possible state mutation.
  - Add const qualification to a genuinely observing helper, remove the cast, and compile all affected callers to test whether the interface supports the stronger contract.
  - If a non-const legacy API forces the cast, verify its contract forbids mutation through the passed object and document the boundary.
  - If the operation genuinely mutates state, reconsider whether the outer accessor should be const instead of casting around the mutation.
- Counterexamples:
  - The operation intentionally updates observable state and therefore should not be exposed as a const accessor.
  - A legacy API lacks a const overload but has a documented no-mutation contract, making a localized cast an explicit compatibility bridge.
  - The helper maintains a deliberate mutable cache whose const semantics and synchronization are separately established.
- Taste dimensions: `const_correctness`, `interface_honesty`
- Source intents: `hgcc:62519:6fc62889_b60341ca`

## `HG-EXP-FB0721BC7DA6DB5C` - Use the highest-level alias query that preserves semantics

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Substantive API recommendation: require equivalence evidence before changing the query, and require justification for duplicated preparation when the higher-level interface fully covers the contract.`.
- Judgment: When both tree memory references remain available and \`refs_may_alias_p\` supplies the required semantics, prefer it over manually building \`ao_ref\` state and calling a lower-level query.
- Reviewer intent: Avoid duplicating alias-reference preparation when the original memory trees can be passed to an authoritative higher-level query with equivalent filtering semantics.
- Desired quality: Correct alias decisions expressed through the simplest GCC interface suitable for the available inputs.
- Rationale: Manual reference initialization and premature alias-set calculation duplicate analysis work and expose implementation details. Current sources confirm both the higher-level tree query and legitimate lower-level interfaces, but they do not prove equivalence for an arbitrary call site; replacement therefore requires input- and result-level comparison.
- Scope: GIMPLE or IPA pass code comparing two available tree memory references where the higher- and lower-level alias queries can be shown equivalent for the required filtering.
- Applies by paths: `gcc/**/*.cc`, `plugin/**/*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`, `SSA`
- Applies by keywords: `refs_may_alias_p`, `refs_may_alias_p_1`, `ao_ref`, `ao_ref_init`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify whether both original tree references remain available or whether the caller only has prebuilt \`ao_ref\` state.
  - List every flag, alias set, offset, size, and conservatism choice passed to the lower-level query and map it to the higher-level query's behavior.
  - Compare results on representative must-alias, may-alias, disjoint, offset, and type-based-alias cases before removing manual preparation.
  - Run alias-sensitive transformation tests and confirm that the replacement never turns an unknown or may-alias result into an unsafe no-alias decision.
- Counterexamples:
  - Keep the lower-level interface when the caller already owns specialized \`ao_ref\` objects or requires a control not exposed by the higher-level query.
  - Do not remove preparation merely because both calls share an alias-related name; a different TBAA or conservatism contract is a semantic boundary.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:60135:3fd13405_52893423`

## `HG-EXP-FB488E7EDAC2BA12` - Make placeholder legality predicates honest about their role

- Lifecycle: `active`; kind: `smell`; generality: `subsystem`; enforcement: `advisory`.
- Judgment: Treat a transformation-legality predicate that unconditionally accepts inputs as incomplete until its contract identifies its consumers, decision point, and unimplemented conditions, or until the placeholder is removed or renamed.
- Reviewer intent: Clarify where shared loop-transformation legality is enforced and connect any placeholder predicate to real optimization decision points.
- Desired quality: A loop-transformation interface whose consumers, ownership, and implemented legality guarantees are explicit.
- Rationale: An always-accepting predicate can be mistaken for implemented validation, remain disconnected from callers, or become a permanent ineffective interface. No exact upstream API hit was found, so current GCC source neither confirms nor forbids the historical design; the concern is limited to shared loop-legality interfaces with this patch shape.
- Scope: Shared legality predicates used or proposed for loop blocking, strip-mining, or tiling decision points.
- Applies by paths: `hcc1/lblock-utils.cc`, `hcc1/*-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `can_block_loop`, `should_do_strip_mining`
- Applies by change_kinds: `interface`, `implementation`
- Checks:
  - Search the changed tree for every declaration, definition, and call of the predicate, and enumerate the current transformation consumers.
  - Trace each caller to the optimization decision it gates; verify whether a constant result currently permits all inputs or is merely a documented default.
  - Check that the interface comment or TODO names the unimplemented legality conditions, responsible subsystem, and intended integration point; otherwise remove or narrow the interface.
  - When the predicate claims implemented validation, add a negative test for an unsupported loop form and confirm that the transformation is rejected.
- Counterexamples:
  - A documented default hook that intentionally accepts every input and already has real callers may be coherent when its extension semantics are explicit.
  - A shared predicate may legitimately serve several strip-mining or tiling passes; the review should not require a single caller when multiple consumers are intended.
- Taste dimensions: `explicit_invariants`, `ownership_clarity`
- Source intents: `hgcc-plugin:63087:95d39290_a877cfbe`
- Related cards: `HG-EXP-6D49A16B1CACB073`

## `HG-EXP-FBF27423119F771E` - Name the owner of documented tree properties

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `non_blocking`.
- Judgment: When a function comment says that an input object has a TREE_CODE or similar property, use wording that clearly identifies the owner and matches the implementation's recursion-stopping conditions.
- Reviewer intent: Make recursive tree-processing contracts clear about which object owns each tested property and where traversal stops.
- Desired quality: Function documentation states input properties and recursive-expansion boundaries with grammatically and technically unambiguous ownership.
- Rationale: Recursive tree routines depend on precise input and stopping predicates. Ambiguous ownership grammar can make readers attach a property to the routine or traversal rather than the input tree. Current TREE_CODE examples confirm property testing is used in upstream source, but they neither verify the historical recursion contract nor mandate a particular pronoun, so the judgment stays narrow.
- Scope: Function comments for recursive SSA-expression expansion in plugin tree utilities.
- Applies by paths: `plugin/hcc1/adr-utils.cc`, `plugin/hcc1/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `TREE_CODE`, `SSA_NAME`
- Applies by change_kinds: `documentation`
- Checks:
  - Locate changed function comments containing TREE_CODE, SSA_NAME, or another property predicate.
  - Identify the grammatical subject of each property clause and verify that it is the same object tested by the implementation.
  - Compare the documented expansion and stopping conditions with the implementation's branches and recursive calls.
  - Check that a wording correction is local to ambiguous possession and does not replace grammatically valid uses mechanically.
- Counterexamples:
  - A clause in which “which” correctly acts as the subject of a verb rather than expressing possession.
  - Implementation code that directly tests TREE_CODE and contains no associated ambiguous prose.
  - A high-level comment that intentionally omits internal stopping predicates and makes no contradictory contract claim.
- Taste dimensions: `ownership_clarity`
- Source intents: `hgcc:59381:b6ceb472_5235c80e`
- Related cards: `HG-EXP-9B3162535E6AED62`

## `HG-EXP-FC39248ADF007D4C` - Keep a growing logger configuration surface cohesive

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory architectural expectation; request a design justification or consolidation plan, but do not treat separate variables as inherently incorrect.`.
- Judgment: When one logger is gaining multiple environment-backed settings, prefer a single extensible configuration entry and parser over adding one process-global variable per setting, unless compatibility or independent ownership requires separate variables.
- Reviewer intent: Limit process-global configuration sprawl while leaving room for compatible, independently owned settings.
- Desired quality: A cohesive, extensible logger configuration interface with controlled environment-variable growth.
- Rationale: A variable-per-setting design expands the public parsing, documentation, and compatibility surface for every new option. No exact upstream implementation was found, and the available authoritative evidence supports auditing interface expansion rather than this particular consolidation choice, so the preference remains a narrow project taste.
- Scope: Environment-backed configuration growth in a single logger subsystem.
- Applies by paths: `hclog/*.h`, `hclog/hygon-logger.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `HCLOG_CONF`, `HCLOG_FILE`
- Applies by change_kinds: `implementation`, `interface`, `option`
- Checks:
  - Inventory every environment-variable name read or introduced by the logger and map each name to the setting it controls.
  - Compare the proposed variable-per-setting design with a single-entry grammar, including parsing, error reporting, documentation, and forward-compatible extension.
  - Add tests that parse multiple settings from the consolidated entry and define precedence or compatibility behavior for any retained legacy variable.
  - Require an explicit ownership or compatibility reason for each setting that remains outside the consolidated entry.
- Counterexamples:
  - A solitary stable compatibility variable does not by itself justify inventing a configuration grammar.
  - Settings owned by unrelated components or separated by security and deployment boundaries may require distinct environment variables.
- Taste dimensions: `deterministic_configuration`, `public_interface_cohesion`
- Source intents: `hgcc:62519:8daea3ae_f8712708`

## `HG-EXP-FE7BDF0028BC094F` - Commit auxiliary outputs only on successful classification

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `nit-level readability and state-consistency suggestion`.
- Judgment: For a result-plus-output classifier, initialize an auxiliary flag to its failure value and assign a success-specific value only inside the branch whose successful return makes that value valid.
- Reviewer intent: Keep a classifier's primary result and auxiliary output state semantically coherent on every return path.
- Desired quality: Success-specific output values become observable only when the classification that gives them meaning succeeds.
- Rationale: A success-specific flag left set on a failure return obscures branch semantics and can be misused by a caller that reads the flag before validating the primary result. The frozen upstream snapshot contains no exact classifier API hit, so the lesson remains limited to analogous result-plus-output shapes.
- Scope: Allocator-like classifiers that return a primary status or index plus a success-specific output flag. Current verification found no exact upstream implementation of the historical API.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-linked-list-mempool-opt.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `calloc`, `is_arg_element_count`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Enumerate every return path and tabulate the primary result and auxiliary flag value that each exposes.
  - Confirm that the flag defaults to false and becomes true only in the branch that recognizes the classification for which true is meaningful.
  - Test the successful calloc case, another recognized allocator case, and an unrecognized call; assert both the primary result and auxiliary flag in each case.
  - Inspect every caller and verify that it checks the primary result before consuming the auxiliary output.
- Counterexamples:
  - The auxiliary value has documented, independent meaning on failure and callers are expected to consume it even when classification fails.
  - The API returns a structured tagged result whose inactive alternatives cannot be observed, making a separate failure default redundant.
- Taste dimensions: `explicit_invariants`, `state_consistency`
- Source intents: `hgcc-plugin:63925:01515b99_ca57f547`
- Related cards: `HG-EXP-49E026008595ABF1`, `HG-EXP-62653AD48CB1531E`

## `HG-EXP-FEBF765146391126` - Prefer the pass parameter in diagnostic-location setup

- Lifecycle: `active`; kind: `taste`; generality: `subsystem`; enforcement: `Treat as a non-blocking local-consistency correction. Do not claim a correctness defect or block solely on cfun without independent API or call-path evidence.`.
- Judgment: When a GIMPLE loop-pass routine receives the processed function as \`fun\`, prefer that parameter in \`HCLOG_SET_LOCATION\` over \`cfun\`, unless the surrounding API or established call pattern specifically requires ambient state.
- Reviewer intent: Keep diagnostic-location setup consistent with the explicit function parameter already present in a pass routine.
- Desired quality: A clear, locally consistent argument choice at per-function location setup.
- Rationale: The supplied call sites and review comments repeat this one-argument correction in routines that already receive and use \`fun\`. They support a narrow local convention, but do not establish the macro's context contract, a path where \`fun\` and \`cfun\` diverge, or a diagnostic-attribution failure.
- Scope: Calls to the project-specific diagnostic-location macro in GCC-derived C++ GIMPLE loop-pass routines that already receive and use an explicit \`function \*fun\` parameter.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-multi-exit-liim.cc`, `hcc1/tree-*.cc`, `hcc1/tree-loop-distribute-math-patterns.cc`, `hcc1/tree-ssa-loop-eliminate-condition-branch.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `GIMPLE`, `LOOP`
- Applies by keywords: `HCLOG_SET_LOCATION`, `cfun`, `fun`
- Applies by change_kinds: `implementation`
- Checks:
  - At each added or changed \`HCLOG_SET_LOCATION\` call, read the enclosing routine signature and identify any explicit function parameter.
  - If the call passes \`cfun\` while surrounding per-function operations use \`fun\`, compare equivalent location-setup calls in the same pass family and raise the substitution as a local-consistency question.
  - Verify that the suggested argument is the same function parameter used by the enclosing routine, rather than a nullable or related-function value.
  - Inspect the macro declaration or established project call pattern for evidence that ambient state is specifically required; do not infer that contract from the macro name.
- Counterexamples:
  - The enclosing routine has no explicit function parameter.
  - The available parameter denotes a different or optional function rather than the object used by the surrounding per-function operations.
  - The macro declaration or established call convention specifically requires ambient current-function state.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:64082:718a1cd2_077f07b2`, `hgcc-plugin:64101:3ed371d7_90cb91d5`, `hgcc:64108:563c2735_2b02be45`
- Related cards: `HG-EXP-1A74AA8B4C2BAABA`, `HG-EXP-57283B5D2907B425`, `HG-EXP-697B947B83473099`, `HG-EXP-A5D7279A70AC6A2E`

## `HG-EXP-FEDEA885AB74D255` - Separate borrowed vector interfaces from owning storage

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Explicit but non-blocking API-style request; require evidence of borrowing before suggesting the narrower interface.`.
- Judgment: For a helper parameter that only borrows and mutates a caller-owned GCC vector, prefer the non-owning vector interface unless the helper's contract depends on automatic-storage wrapper semantics.
- Reviewer intent: Keep helper interfaces independent of a caller's owning vector wrapper when the helper only borrows and mutates the vector.
- Desired quality: Vector interfaces with explicit ownership boundaries and no unnecessary representation coupling.
- Rationale: Putting an owning RAII wrapper in a borrowed parameter type exposes caller representation and can unnecessarily constrain reuse. Frozen-source evidence shows auto_vec used as local or member storage, and authoritative guidance recommends it when its lifetime semantics match; neither source proves that every auto_vec reference is wrong, so the judgment remains limited to demonstrably borrowed helper parameters.
- Scope: Borrowed mutable vector parameters in loop-distribution helper signatures; excludes local owners and interfaces with demonstrated wrapper-specific storage requirements.
- Applies by paths: `plugin/hcc1/tree-loop-distribute-math-patterns.cc`, `plugin/hcc1/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `auto_vec`, `vec`
- Applies by change_kinds: `interface`, `implementation`
- Checks:
  - Inspect the parameter's complete body and verify that it neither creates, destroys, retains, nor transfers ownership and uses only operations available through the non-owning vector interface.
  - Enumerate all callers and confirm that caller-owned storage outlives the call and that the proposed base-vector reference preserves required mutability.
  - Identify any reliance on inline capacity, RAII destruction, or another wrapper-specific operation before requesting a signature change.
  - Check that declarations, definitions, and every call site agree after changing the parameter type.
- Counterexamples:
  - A local vector whose storage must be released automatically is an appropriate auto_vec owner.
  - A helper that genuinely relies on wrapper-specific storage or lifetime behavior should retain the wrapper-specific type and document that dependency.
- Taste dimensions: `ownership_clarity`, `interface_minimality`, `reuse_existing_abstractions`
- Source intents: `hgcc:60584:c6462c0d_4fa27892`
- Related cards: `HG-EXP-5A172EB2FAE98B72`, `HG-EXP-762AC9D9248BD466`, `HG-EXP-7C86A0CF71BD98F9`
