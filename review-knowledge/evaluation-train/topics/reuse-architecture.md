# reuse_architecture

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-00BE5B90A07ED678` - Classify operand roles before expensive symmetric verification

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Nit-level refactoring and efficiency suggestion, conditional on proving unique classification and behavioral equivalence.`.
- Judgment: For two symmetric-looking operands, when a cheap and reliable predicate uniquely determines the roles required by a full verifier, classify the operands first and invoke the full verifier once in the selected ordering.
- Reviewer intent: Expose the invariant that distinguishes apparently symmetric operands and avoid repeating full validation when a cheaper predicate can orient them reliably.
- Desired quality: Role-oriented control flow that preserves accepted operand orderings while performing expensive verification only once.
- Rationale: Trying both complete orderings duplicates analysis and hides the role invariant that makes one ordering meaningful. Frozen current-source verification found no exact upstream API, so it does not establish that the classifier is complete or that the verifier is expensive; both properties must be demonstrated in the reviewed implementation.
- Scope: HCC1 loop-pattern verification code where two operands appear symmetric but one can be identified as a zero-initialized inner-loop value before full array-access validation.
- Applies by paths: `plugin/hcc1/ipa*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`, `PHI`
- Applies by keywords: `verify_inner_loop_zero_init_phi`
- Applies by change_kinds: `implementation`
- Checks:
  - Prove that exactly one operand satisfies the cheap role predicate for every input sent to the full verifier, and handle the zero-match and two-match cases explicitly.
  - Trace the refactored control flow and verify that at most one full-verifier call occurs for each candidate pair.
  - Test the original and swapped valid orientations plus neither-matches and both-match boundary cases, comparing acceptance results and GIMPLE dumps before and after the refactor.
- Counterexamples:
  - Explore both orderings when neither operand can be uniquely classified before full verification.
  - Do not use the shortcut when the cheap predicate is weaker than the full role requirement and could reject a valid swapped ordering or misclassify an ambiguous pair.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:60135:88dc77ea_d27fcc14`
- Related cards: `HG-EXP-B9CCD13D76D84057`

## `HG-EXP-01C524682E8828B0` - Use canonical declarations for compiler-known builtins

- Lifecycle: `active`; kind: `heuristic`; generality: `gcc_domain`; enforcement: `Scoped implementation recommendation: ask for justification when code synthesizes a declaration despite an available canonical builtin, while accepting deliberate non-builtin semantics or an unavailable declaration.`.
- Judgment: When generated GIMPLE intentionally represents a registered GCC builtin and canonical builtin semantics are required, use the declaration returned by builtin_decl_explicit rather than synthesizing a same-named declaration.
- Reviewer intent: Preserve compiler-maintained builtin identity and type information when generated GIMPLE intentionally calls a registered builtin.
- Desired quality: Canonical, type-correct generated GIMPLE for compiler-known runtime calls.
- Rationale: Using the registered declaration avoids independently reconstructing compiler-maintained builtin identity and type information. The accepted replies report a change but do not expose the revised calls or establish how their argument and result types were reconciled.
- Scope: GCC and plugin C++ code constructing GIMPLE calls where a registered builtin declaration is available and canonical builtin semantics are intentional.
- Applies by paths: `gcc/**/*.cc`, `plugin/**/*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `BUILT_IN_FREE`, `BUILT_IN_MALLOC`, `builtin_decl_explicit`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm that the intended callee is a registered GCC builtin and that builtin rather than custom or interposable semantics are intended.
  - At the call-construction phase, verify that builtin_decl_explicit yields an available declaration and compare its function type with every generated argument and result value.
  - Inspect the resulting GIMPLE call and relevant checking or targeted test output; add justified conversions when the canonical declaration's types do not directly match generated values.
- Counterexamples:
  - The generated call targets a custom allocator or another function with no registered builtin declaration.
  - The transformation deliberately requires interposable, non-builtin, or target-specific call semantics.
  - The canonical declaration is appropriate, but its argument or result types require explicit reconciliation; replacing only the callee is not a complete change.
- Taste dimensions: `reuse_existing_abstractions`, `semantic_precision`, `type_safety`
- Source intents: `hgcc:60135:b3f244d6_3c325a8d`, `hgcc:60135:d5757843_cca3083b`
- Related cards: `HG-EXP-F65ED59027D9F208`, `HG-EXP-FE270D9B148A7C16`

## `HG-EXP-0279AEF21F8215E3` - Use loop-object identity for exact membership

- Lifecycle: `active`; kind: `taste`; generality: `subsystem`; enforcement: `recommended`.
- Judgment: When a CFG decision asks whether two basic blocks belong to the exact same in-memory loop, compare their \`loop_father\` objects directly rather than comparing derived loop numbers.
- Reviewer intent: Express exact loop ownership directly and avoid coupling a local membership test to incidental numbering.
- Desired quality: Clear, idiomatic CFG ownership checks whose representation matches the relation being tested.
- Rationale: Current source defines \`loop_father\` as a loop-object pointer and contains direct equality checks for same-loop decisions. Pointer equality states object identity without requiring readers to infer meaning from internal numbering. The evidence supports this idiom but does not show that a numeric comparison necessarily causes a behavioral defect.
- Scope: Exact same-loop membership checks between in-memory GCC basic blocks while the containing loop objects are live.
- Applies by paths: `gcc/**/*.cc`, `gcc/tree-ssa-loop-manip.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`
- Applies by keywords: `loop_father`
- Applies by change_kinds: `implementation`
- Checks:
  - State the required relation explicitly: exact object identity, nesting ancestry, or structural equivalence; apply direct pointer equality only for the first.
  - For a changed numeric comparison, verify that both blocks refer to live loop objects in the same loop forest, then compare their \`loop_father\` pointers and remove dependence on the numeric field.
  - Exercise same-loop and different-loop blocks, including nested loops, to confirm that the check distinguishes identity from ancestry.
- Counterexamples:
  - Determining whether one loop is nested inside another requires an ancestry query; \`loop_father\` pointer equality would answer a different question.
  - Persisted identifiers or comparisons across compiler runs cannot use pointer identity and need a stable serialization-level identifier.
- Taste dimensions: `ownership_clarity`
- Source intents: `hgcc:63979:3ddc52bb_688d0b54`
- Related cards: `HG-EXP-EB3290B46B0F53A9`

## `HG-EXP-02CBF96190724B9E` - Route matching comparators through the established helper

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Moderate consistency refactoring request; its severity and current applicability remain unestablished.`.
- Judgment: After a shared ordering helper exists, an adjacent inline copy with the same complete contract should use it; retain local logic only when a documented semantic difference makes the helper inapplicable.
- Reviewer intent: Apply an existing shared abstraction consistently to every comparator with the same contract.
- Desired quality: Consistent use of shared ordering logic without semantic over-generalization.
- Rationale: Leaving a matching copy outside an established helper allows later total-order and edge-case fixes to be applied inconsistently. The referenced earlier request and completed follow-up were not fully evidenced, and current verification found no exact API hit, so reviewers must first confirm that the helper and duplicate still exist.
- Scope: Additional vector SLP comparators encountered after an exact shared basic-block ordering helper has been established.
- Applies by paths: `gcc/tree-vect-isomorphic-branches-slp.cc`, `gcc/tree-vect-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `SSA`
- Applies by keywords: `qsort`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the current shared helper and search the transferable source class for remaining inline copies of its ordering sequence.
  - Compare each copy with the helper across dominance direction, equality, index tie-break, return normalization, and any caller-specific fallback.
  - Replace only semantically identical copies; otherwise document the differing contract next to the local implementation or refine the abstraction.
  - Re-run the relevant checking build or comparator-focused tests and verify pairwise and triple ordering properties.
- Counterexamples:
  - A local comparator with an additional statement-level tie-break is not necessarily a duplicate of a block-only helper.
  - A helper whose equality contract differs from the caller must not be adopted solely for visual consistency.
  - If no current helper exists, a historical request to use one cannot justify calling an invented interface.
- Taste dimensions: `explicit_invariants`, `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:63443:c9c0550c_1da9e184`
- Related cards: `HG-EXP-2958D5452105C28D`, `HG-EXP-683FF191536F1154`, `HG-EXP-6E50FE9ACD12A82F`, `HG-EXP-7CF3DB7E13D07F9D`, `HG-EXP-EB155453B0A919DC`

## `HG-EXP-049E7531BD129319` - Isolate microarchitecture-specific pass behavior

- Lifecycle: `active`; kind: `case_lesson`; generality: `subsystem`; enforcement: `required`.
- Judgment: When pass behavior is intended for selected x86 microarchitectures, preserve the established baseline path and select the specialization through target tuning or dispatch; replace the baseline globally only when validated global retirement is the explicit design.
- Reviewer intent: Prevent a specialized target optimization from silently replacing established behavior for unaffected targets.
- Desired quality: Target-isolated specialization that preserves the baseline path and remains compatible with upstream architecture.
- Rationale: A global registration replacement changes pass behavior for every x86 target and enlarges the regression and upstream-integration surface. Existing-pass reuse and target selection confine that risk. Authoritative guidance supports checking existing passes, target hooks, pass ordering, and target modes, but the frozen source snapshot has no exact API hit and therefore does not establish the current registration arrangement.
- Scope: Pass registration and dispatch changes in the x86 backend for optimizations intended only for selected microarchitectures.
- Applies by paths: `gcc/config/i386/**`, `gcc/config/i386/i386-passes.def`
- Applies by languages: `c++`, `text`, `gcc-option`
- Applies by ir: `TARGET`
- Applies by keywords: `-march`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the pass registry and target-selection code and map which implementation runs for each affected baseline and specialized target.
  - Search for an existing hook, tune predicate, or dispatch point before introducing a replacement registration.
  - Compile the same input for at least one baseline target and one intended specialized target, inspect pass dumps, and verify that only the intended target selects the specialized behavior.
  - Run baseline and specialized target tests plus a cross-target smoke test, checking pass order and generated-code regressions.
  - Confirm that the original pass remains reachable and maintained unless a reviewed global-retirement decision and cross-target validation are present.
- Counterexamples:
  - A globally obsolete pass may be replaced when retirement is an explicit reviewed design and cross-target behavior has been validated.
  - No separate dispatch is needed when the new implementation is intentionally target-independent and is proven to preserve the baseline contract for all affected targets.
- Taste dimensions: `target_isolation`, `reuse_existing_abstractions`, `upstream_compatibility`
- Source intents: `hgcc:62082:3429b411_1f1cd72d`
- Related cards: `HG-EXP-5817300C95C6622C`

## `HG-EXP-04C44990BCB467FC` - Use canonical target limits only for matching semantics

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Tentative reuse suggestion, conditional on proving semantic and unit equivalence.`.
- Judgment: Before encoding feature-specific width constants in target-sensitive pass logic, compare the operation's constraint with the canonical target limit and reuse that limit only when their meanings and units coincide.
- Reviewer intent: Challenge local feature-to-width tables by checking whether a canonical GCC target limit already expresses the operation's constraint.
- Desired quality: Target-aware width selection with one policy source and explicit exceptions where operation semantics differ.
- Rationale: Current upstream definitions show that MOVE_MAX varies by target and is consumed by generic compiler code, supporting its role as a centralized target property. Its documented move-width meaning does not by itself prove that it models movmask support or every narrower algorithmic constraint, so substitution requires a semantic check rather than name matching.
- Scope: Target-sensitive width selection in compiler-pass code where a local feature table may duplicate a target-defined move limit.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `MOVE_MAX`
- Applies by change_kinds: `implementation`
- Checks:
  - Write down the operation's required capability, width units, and supported instruction forms, then compare each property with the applicable MOVE_MAX definition.
  - Enumerate supported targets and feature combinations and identify configurations where the local width and MOVE_MAX differ.
  - Run target-specific positive and boundary tests for widths below, at, and above the selected limit, including any deliberately narrower operation.
- Counterexamples:
  - An operation whose instruction support is narrower than the target's general move capability must not adopt MOVE_MAX merely because both values are widths.
  - A local cap imposed for algorithmic correctness or profitability is not duplicate target policy when MOVE_MAX represents only general move efficiency.
- Taste dimensions: `reuse_existing_abstractions`, `deterministic_configuration`, `explicit_invariants`
- Source intents: `hgcc-plugin:63281:f571b40f_cbc47768`
- Related cards: `HG-EXP-264428B53B71D3DD`, `HG-EXP-5817300C95C6622C`, `HG-EXP-703B11B6F2433781`

## `HG-EXP-06B31A2AD33600A9` - Own operation-wide singleton state at its cohesive lifetime

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `exploratory design suggestion, conditional on singleton cardinality and non-reentrant lifetime`.
- Judgment: When several helpers in one operation must observe the same singleton value, prefer ownership by the operation context over repeatedly threading that value through every helper, provided doing so does not create hidden mutable, reentrant, or concurrent state.
- Reviewer intent: Reduce repeated parameter plumbing when every helper in one operation observes the same singleton state, without introducing hidden reentrant or concurrent state.
- Desired quality: Shared state has clear ownership, an appropriately bounded lifetime, and helper interfaces containing only genuine per-call inputs.
- Rationale: Repeatedly passing an unchanged shared value obscures the requirement that all helpers observe the same state and permits inconsistent arguments. Context ownership can make that invariant visible, but it is harmful when calls require independent values or overlap. No exact upstream API match was found, so the ownership pattern must be confirmed from the changed call graph.
- Scope: One operation's shared singleton analysis state threaded unchanged through several helpers in a loop-pass class. Current-source verification found no exact upstream API match.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `SLP`, `SCC`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - List every helper receiving the value and verify that each call passes the same unchanged object for the full operation.
  - Compare the value's lifetime with the owning context's lifetime and reject context ownership if it would retain stale state between operations.
  - Trace recursive, nested, and concurrent call paths; retain explicit per-call parameters if two invocations can require different values simultaneously.
  - After any ownership change, compile all affected callers and verify that removed parameters were not serving a distinct value, lifetime, or test seam.
- Counterexamples:
  - Helpers that process different components concurrently or recursively need explicit per-call state rather than one context member.
  - Planned multi-component support may require a collection or iteration context instead of a singleton member.
  - A value used by only one helper does not justify expanding the owning context.
- Taste dimensions: `ownership_clarity`, `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:62809:6d8f657e_d2ddc54f`
- Related cards: `HG-EXP-18386B9D03934620`, `HG-EXP-7BD99ED389ACBFB9`, `HG-EXP-BD5A3ADA96BD7325`, `HG-EXP-CF98DD6B5F3859B0`

## `HG-EXP-06EAEF9F3A1B68EA` - Use a canonical idiom only for semantically safe saturating subtraction

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: Prefer the established maximum-with-zero form for a signed subtraction intentionally saturated at zero only after confirming that conversions, overflow, and operand evaluation make it equivalent to the conditional form.
- Reviewer intent: Make clamped signed subtraction recognizable without obscuring or changing its evaluation semantics.
- Desired quality: Concise, idiomatic floor-at-zero arithmetic with explicit semantic safety boundaries.
- Rationale: A canonical form makes the resource rule easier to recognize and audit, but unsigned wraparound or repeated side effects can make a superficially similar rewrite incorrect. The frozen current-source search found no exact corresponding API or final rewrite, so the preference remains limited to the evidenced arithmetic shape.
- Scope: Signed floor-at-zero updates of immediate or slot capacity inside x86 target cost simulations.
- Applies by paths: `gcc/config/i386/i386-features.cc`, `gcc/config/i386/*.cc`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `MAX`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect both operand types and usual arithmetic conversions; prove that subtraction occurs in a signed domain and cannot wrap before clamping.
  - Confirm that both operands are side-effect-free and that the maximum idiom evaluates them compatibly with the expression it replaces.
  - Evaluate remaining-less-than-needed, equal, and greater boundary cases and run the targeted cost-model tests or checking build.
- Counterexamples:
  - Unsigned subtraction wraps before the maximum operation can clamp it to zero.
  - Either operand has side effects, or the conditional branches intentionally perform different work.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc:62082:4df4892a_daf34505`
- Related cards: `HG-EXP-1E15013E1DFF9DAE`, `HG-EXP-C6A00CD6B901FB5E`

## `HG-EXP-0770F61793DFFE8E` - Use canonical base normalization for global-root tests

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `targeted review requirement: reuse a verified matching abstraction or justify and test the specialized traversal`.
- Judgment: When loop analysis genuinely needs a reference's root declaration, search for a current canonical base-address normalizer and use it when its contract matches; a selective hand-written tree walk needs an explicit semantic reason and coverage for unsupported shapes.
- Reviewer intent: Keep reference-root classification aligned with GCC's current expression-base semantics instead of duplicating selected tree-shape traversal.
- Desired quality: Simple, idiomatic, and semantically consistent classification of references rooted in global declarations.
- Rationale: A bespoke walk over declarations, SSA names, and reference operands can omit valid shapes and drift as tree forms evolve. Verification reported no exact current-source API hit, so this card does not assert that a particular helper currently exists or has a matching contract; locating and comparing the current abstraction is part of the review.
- Scope: Global-root classification for references examined by GCC tree and SSA loop transformations.
- Applies by paths: `gcc/tree-loop-group-tile.cc`, `gcc/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `global`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Search current source by both symbol and operation for helpers that normalize an expression to its base declaration.
  - Compare any helper's documented inputs, outputs, and stopping rules with the classification required by the patch.
  - Enumerate every tree shape handled by the manual walk and test representative declaration, SSA-derived, nested-reference, and unsupported cases against the chosen approach.
  - If no matching helper exists, document why the specialized walk is necessary and add tests that expose its intended semantic boundary.
- Counterexamples:
  - A specialized analysis may retain a custom walk when canonical normalization deliberately erases a distinction that the analysis must preserve.
  - If the global-reference distinction is no longer needed, deleting the check is preferable to rewriting it around a helper.
  - A similarly named helper whose ownership or semantic contract differs is not reusable merely because it returns a tree.
- Taste dimensions: `reuse_existing_abstractions`, `test_oracle_quality`
- Source intents: `hgcc:63074:31bbbd53_96cedd7e`
- Related cards: `HG-EXP-4B42A74442860DED`, `HG-EXP-5F176C6987527E1D`, `HG-EXP-CF98DD6B5F3859B0`, `HG-EXP-D254F2AF73564425`, `HG-EXP-DE1F11E6EC2771EF`

## `HG-EXP-07C3ED51382B5BFD` - Keep trivial aggregate initialization visible at the declaration

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: For a local plain aggregate whose initial state is only zero initialization plus a few explicit field values, initialize it completely at the declaration rather than routing the call site through a helper that performs no validation or other invariant-preserving work.
- Reviewer intent: Make a simple local starting state complete and visible without an initializer helper that carries no additional invariant.
- Desired quality: Simple, visibly complete initialization with minimal indirection.
- Rationale: Declaration-site initialization makes the starting state auditable and prevents omitted fields from remaining indeterminate. Current source shows direct initialization and later use of the nearby padding state, but it does not establish that every aggregate initializer helper is redundant; the helper body and all callers must be inspected first.
- Scope: Local result aggregates in x86 target implementation code when a one-call initializer only zeroes fields and establishes one simple default.
- Applies by paths: `gcc/config/i386/i386-features.cc`, `gcc/config/i386/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `padding_p`
- Applies by change_kinds: `implementation`
- Checks:
  - Read the aggregate definition and initializer helper, list every field effect, and prove that value initialization plus explicit assignments is equivalent.
  - Search all helper callers before removing it and verify that none rely on validation, resource acquisition, ordering, or centralized evolving defaults.
  - Compile with warnings and checking enabled, and exercise paths that read each field before any later assignment.
- Counterexamples:
  - The helper enforces a nontrivial invariant, validates inputs, acquires resources, or centralizes defaults shared by several callers.
  - Value initialization would select different constructor or member-initializer behavior from the existing helper.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:62082:54f39c8d_193baf8b`
- Related cards: `HG-EXP-19A20F12645B81C3`, `HG-EXP-F280CBD5B7F4D4D3`

## `HG-EXP-0937D826473A6383` - Reuse an internal operation only after proving contract equivalence

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `API-reuse question; request contract comparison before accepting the new operation.`.
- Judgment: Before adding a new internal operation for a loop-to-vectorizer handoff, compare its operands, folding behavior, result meaning, and consumers with existing operations; reuse an existing operation when those contracts are equivalent.
- Reviewer intent: Avoid redundant internal operations by comparing their complete producer-to-consumer contracts before introducing a new vocabulary item.
- Desired quality: A coherent internal-function vocabulary with explicit semantic distinctions.
- Rationale: A new internal operation creates definition, folding, lowering, and consumer obligations and implies a semantic distinction. The frozen source search found no exact hit for the compared operations, so equivalence is not established and must be reviewed as a question rather than asserted.
- Scope: Loop-distribution and vectorizer handoffs that propose a second internal operation for an apparently similar vectorization-result guard. No exact current-source API hit verifies either historical operation.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `IFN_SUBLOOP_VECTORIZED`, `IFN_VECTORIZED`
- Applies by change_kinds: `interface`, `implementation`
- Checks:
  - Search definitions, folders, producers, and consumers of both operations in the review base and compare operand count, operand meaning, result type, folding, and side effects.
  - Compile representative vectorized and non-vectorized subloop cases and inspect the relevant GIMPLE dump to confirm the selected operation carries the required guard.
  - If the new operation is retained, add a case demonstrating behavior that the existing operation cannot express and verify that every required handler recognizes it.
- Counterexamples:
  - The new operation has materially different operands, folding rules, phase availability, or consumer semantics that are documented and tested.
  - The established operation cannot represent the required state without changing its existing callers' behavior.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc:62809:889a0795_40043119`
- Related cards: `HG-EXP-0B9318BFCACE33FC`, `HG-EXP-CF98DD6B5F3859B0`

## `HG-EXP-0AC3FAF83DEA1967` - Ask whether compatible loop buffers can share storage

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `suggestion`.
- Judgment: When one function transforms multiple loops whose temporary-buffer lifetimes do not overlap, consider provisioning reusable storage once and sharing it only when runtime sizing, growth, and isolation are explicit.
- Reviewer intent: Challenge per-loop temporary-buffer allocation when several transformations in one function could safely share capacity.
- Desired quality: Bounded allocation work and temporary storage without violating capacity, lifetime, or isolation requirements.
- Rationale: Separate buffers can duplicate allocation work and reserve unnecessary temporary storage, but sharing is safe only with proven nonoverlapping lifetimes and a sound capacity policy. The frozen current-source search yielded no exact API hit, and the authoritative checklist supports avoiding needless allocation rather than mandating pooling, so this remains a narrow performance question.
- Scope: Function-level loop transformations that allocate distinct runtime-sized temporary buffers for multiple otherwise compatible loops.
- Applies by paths: `hcc1/tree-loop-type-promotion.cc`, `hcc1/tree-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `buffer`
- Applies by change_kinds: `implementation`
- Checks:
  - For each changed function, list every temporary-buffer allocation, its owning loop, its live interval on the CFG, and its maximum requested runtime capacity.
  - Prove that candidate buffers cannot be live simultaneously, including through nested loops, re-entry, early exits, and failure paths.
  - Exercise a multi-loop case in which a later transformation requires more capacity; verify checked growth before every write and no dependence on stale contents.
  - Compare allocation count and peak temporary storage before and after sharing; mark the question inapplicable when transformed paths reuse original storage and allocate no buffer.
- Counterexamples:
  - Two transformed loops can be nested, re-entered, or otherwise require their buffers simultaneously.
  - Required capacity is unbounded or no checked growth policy can preserve all writes.
  - The transformation directly reuses the original array, so adding pooling machinery would create overhead without eliminating an allocation.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63331:6eb52017_6cade3d6`
- Related cards: `HG-EXP-18386B9D03934620`, `HG-EXP-194C259C0466ED6D`, `HG-EXP-E135E1D9935FA1B5`

## `HG-EXP-0B6C8CF37F82606D` - Place incompatible public and variant builders by source ownership

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `A project-organization decision is required before adding the incompatible public-source workflow; the exact name of the existing variant wrapper remains negotiable.`.
- Judgment: When a variant branch's existing build wrapper is incompatible with a planned public-source wrapper, place the public wrapper on the branch designated to keep synchronizing that public source rather than assuming both wrappers belong together.
- Reviewer intent: Keep an incompatible planned public-source build workflow out of a variant branch that is not intended to maintain the public source.
- Desired quality: Unambiguous separation of incompatible public and variant build workflows, with the public builder located where its source is maintained.
- Rationale: The reviewed wrapper was variant-specific, and the discussion reported that the planned public workflow was incompatible with it. The accepted organization decision placed the planned public builder on the branch expected to continue public-source synchronization, without establishing a mandatory rename or a repository-wide branch policy.
- Scope: Build-script patches involving a planned public-source builder and an existing vendor-specific shell wrapper when the workflows are incompatible and candidate branches have different source-tracking roles.
- Applies by paths: `build-script/build-*.sh`, `build-script/build-gcc.sh`
- Applies by languages: `shell`
- Applies by ir: `NONE`
- Applies by keywords: `extra_configure_option`, `--with-arch=dhyana`
- Applies by change_kinds: `build`, `new_file`, `script`
- Checks:
  - Inspect the wrapper's comments and configure arguments to determine whether it is specific to one compiler variant.
  - If the patch also proposes a public-source wrapper, determine whether the two workflows are reported compatible and which candidate branch is intended to maintain the public source.
  - Verify that an incompatible public wrapper is assigned to the source-tracking branch; do not require renaming the variant wrapper when separate placement already resolves the ambiguity.
- Counterexamples:
  - A patch that adds only the variant-specific wrapper and does not propose a public workflow needs no public-workflow placement decision.
  - Builders shown to be compatible, with one branch explicitly owning both source lines, do not require separation under this lesson.
  - The variant-specific wrapper may remain on its corresponding variant branch.
- Taste dimensions: `ownership_clarity`, `sustainable_maintenance`
- Source intents: `hgcc:57561:f6d01c30_11120a21`
- Related cards: `HG-EXP-F0042FBB1AAE9A17`

## `HG-EXP-0B9318BFCACE33FC` - Reuse Semantic Markers When Only Lookup Depth Changes

- Lifecycle: `active`; kind: `taste`; generality: `subsystem`; enforcement: `advisory`.
- Judgment: When nesting depth changes only where a loop-vectorization state marker must be found, reuse the existing marker and adapt the consuming search; introduce another internal function only when its contract, effects, operands, or lowering behavior is genuinely distinct.
- Reviewer intent: Prefer adapting traversal or lookup over expanding the internal IR vocabulary for an unchanged semantic concept.
- Desired quality: A coherent internal-function vocabulary with one representation for one semantic contract.
- Rationale: Duplicate markers expand recognition, folding, testing, and maintenance paths and can drift despite representing the same state. Current source shows LOOP_VECTORIZED used in nested-loop guards and vectorizer logic, supporting reuse as a design option, but those examples do not prove that every future marker proposal is redundant.
- Scope: Internal-function markers and consumers representing vectorization state across nested loop structures.
- Applies by paths: `gcc/internal-fn.def`, `gcc/tree-vect-*.cc`, `gcc/tree-vectorizer.cc`, `gcc/tree-if-conv.cc`
- Applies by languages: `c++`, `text`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `LOOP_VECTORIZED`, `SUBLOOP_VECTORIZED`, `DEF_INTERNAL_FN`
- Applies by change_kinds: `implementation`, `interface`, `test`
- Checks:
  - Compare the proposed marker's operands, effect flags, folding rules, lowering, and observable semantics with the existing marker.
  - Search definitions, recognizers, folders, vectorizer consumers, and tests for the existing marker before adding another representation.
  - Demonstrate whether walking to the required enclosing or nested loop supplies the needed marker without changing semantics.
  - If a new marker remains necessary, document the distinct contract and add tests that fail if the two markers are treated interchangeably.
- Counterexamples:
  - A marker with different effects, operands, folding behavior, or lowering semantics warrants a separate internal function.
  - Two simultaneously meaningful states that consumers must distinguish cannot be collapsed merely because both concern vectorization.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:62809:df852418_8f016c7b`
- Related cards: `HG-EXP-0937D826473A6383`, `HG-EXP-8F9A16A5F2D7946C`

## `HG-EXP-115A73D23A46C90A` - Canonicalize guard comparisons before validation

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `recommended`.
- Judgment: Where the comparison domain supports semantics-preserving swap and inversion operations, orient the bound consistently and normalize the loop-entering branch to one polarity before validating a single canonical guard predicate.
- Reviewer intent: Reduce a duplicated operand-and-branch matrix to one auditable predicate without changing comparison semantics.
- Desired quality: Compact and locally consistent guard logic that handles symmetric operand placement and branch polarity through validated normalization.
- Rationale: Duplicating validation across operand orders and true/false edge orientations increases the chance that one combination is omitted or reversed. Canonicalization can remove that matrix, but only after proving that swap and inversion preserve the comparison's semantics and that the entering successor is unambiguous. Current-source verification found no exact API hit for this implementation pattern.
- Scope: Maintainability normalization for a loop-entry guard whose supported comparison domain and unique entering successor have already been established.
- Applies by paths: `gcc/tree-ssa-loop-*.cc`, `gcc/tree-ssa-loop-manip.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `EDGE_TRUE_VALUE`, `EDGE_FALSE_VALUE`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Enumerate the accepted operand-order and edge-polarity combinations before normalization, then map each one to the proposed canonical predicate and compare the resulting truth conditions.
  - Verify that the selected comparison swap and inversion operations are valid for every admitted comparison code and type, explicitly checking exceptional or unordered semantics.
  - Require exactly one loop-entering successor and test reversed operands with both true-edge and false-edge entry, confirming that all supported forms produce the same validation result.
- Counterexamples:
  - A comparison domain with exceptional unordered behavior is a negative near-miss when logical negation is not equivalent to the proposed inversion.
  - A CFG whose entering successor is ambiguous cannot be normalized by simply choosing a true or false polarity.
- Taste dimensions: `explicit_invariants`, `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:63979:9c521bd1_62108f6c`
- Related cards: `HG-EXP-8D8605389FB8B5BB`, `HG-EXP-9F2ED07F1ACFA972`, `HG-EXP-B9CCD13D76D84057`, `HG-EXP-CB5F44315D6B23C5`, `HG-EXP-F26790A36A7FBFC0`

## `HG-EXP-135826E0EEB8489D` - Parameterize equivalent transformation branches

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory maintainability refactor; require semantic-equivalence evidence before accepting consolidation.`.
- Judgment: When matcher branches differ only in derivable constants, consolidate their shared guards and rewrite steps and compute those constants explicitly; keep branches separate when signedness, trapping, overflow, control flow, or replacement semantics differ.
- Reviewer intent: Detect matcher branches whose guards and rewrites are semantically equivalent, then express their varying constants as explicit parameters without erasing legality distinctions.
- Desired quality: One auditable transformation path for equivalent offset variants, with variant-specific constants and legality conditions explicit.
- Rationale: Repeated matcher bodies can drift when one variant is corrected without the others, while explicit parameterization exposes the relationship among offsets and replacement values. The frozen upstream search returned no exact API hit, and the consolidated implementation was not supplied, so this remains a narrow refactoring lesson rather than evidence of current upstream duplication.
- Scope: Structurally equivalent modulo-elimination matcher branches in C++ compiler plugins whose only demonstrated differences are derivable constants.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/tree-mod-elimination.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `modulo`
- Applies by change_kinds: `implementation`
- Checks:
  - Normalize constant expressions in the candidate branches and compare guard order, matched operands, side-effect conditions, and replacement operations before proposing consolidation.
  - Trace each variant's input-offset-to-replacement-constant relationship and verify that the shared computation produces the same values at boundary inputs.
  - Run or add one focused transformation test per variant and compare the relevant dump and observable oracle before and after consolidation.
  - Inspect signedness, overflow, trapping, aliasing, and control-dependence guards independently; leave any branch with a distinct legality requirement separate.
- Counterexamples:
  - Two syntactically similar branches accept different trapping or overflow-sensitive forms, so a shared guard would weaken transformation legality.
  - The proposed common path needs enough mode flags and internal conditionals that it hides genuinely distinct rewrites rather than clarifying a parameterized relationship.
- Taste dimensions: `reuse_existing_abstractions`, `explicit_invariants`, `evidence_for_cost_decisions`
- Source intents: `hgcc:61273:2e102625_57cec1bd`
- Related cards: `HG-EXP-CB5F44315D6B23C5`

## `HG-EXP-13AA45CA09B2478F` - Co-Locate a Feature Test Family with Its Selective Driver

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `recommended`.
- Judgment: When a feature test family needs independent selection or setup, keep its DejaGNU driver with the family and make that driver select exactly the owned cases.
- Reviewer intent: Give a feature-specific test family a single, local execution entry point rather than scattering its selection behavior through a broader harness.
- Desired quality: Scoped, predictable execution of a feature test family through a co-located DejaGNU driver.
- Rationale: A local driver makes scoped execution discoverable and prevents feature-specific harness behavior from leaking into a general driver. Current-source verification found no exact matching upstream arrangement, so creating a new driver is not justified outside the matching family shape without further evidence.
- Scope: Feature-specific Fortran loop-parallelization families that are being grouped and require scoped execution. The available current-source record is a limitation rather than proof of current upstream driver structure.
- Applies by paths: `plugin/testsuite/gfortran.dg/hcc1/auto-loop-parallelize-1.f90`, `plugin/testsuite/gfortran.dg/hcc1/**/auto-loop-parallelize-*.f90`, `plugin/testsuite/gfortran.dg/hcc1/**/*.exp`
- Applies by languages: `none`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `auto-loop-parallelize`
- Applies by change_kinds: `new_file`, `script`, `test`
- Checks:
  - Inspect the feature driver's selection pattern and verify that it includes every owned test and excludes unrelated siblings.
  - Run the feature driver alone and through the parent suite, then compare discovered test names and outcomes for missing or duplicate execution.
  - Verify that feature-specific setup is contained in the local driver and that general support remains in shared testsuite libraries.
- Counterexamples:
  - Do not create a new driver when the existing broad driver already provides clean selective execution and the family needs no feature-specific setup.
  - A local driver should not duplicate generic DejaGNU support that is already correctly shared by neighboring suites.
- Taste dimensions: `ownership_clarity`, `test_oracle_quality`
- Source intents: `hgcc:60141:86df83f9_8c04351f`
- Related cards: `HG-EXP-6F129093E182F8F7`

## `HG-EXP-13D092EEB3F7EC73` - Prefer canonical type predicates over duplicate recognizers

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Request reuse only after current API availability and semantic equivalence are demonstrated.`.
- Judgment: If a local type recognizer asks exactly the question answered by a current GCC predicate, use that predicate and remove the duplicate recognizer.
- Reviewer intent: Let established compiler predicates define standard type classifications and avoid parallel local definitions.
- Desired quality: Idiomatic type inspection with one maintained source of classification semantics.
- Rationale: Duplicated pointer and pointee inspection can drift from the established classification and gives a local helper apparent semantics it does not own. The returned current-source evidence shows lower-level \`POINTER_TYPE_P\` and \`TREE_TYPE\` composition, but not the named function-pointer predicate or the historical helper; it supports a search obligation, not a claim that a particular replacement exists in the verified revision.
- Scope: Function-pointer classification introduced in C++ loop-transformation code using \`POINTER_TYPE_P\` and \`TREE_TYPE\`. Current verification did not expose the proposed canonical predicate, so availability and equivalence must be rechecked in the reviewed revision.
- Applies by paths: `gcc/*loop*.cc`, `gcc/tree-loop-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `FUNCTION_POINTER_TYPE_P`, `POINTER_TYPE_P`, `TREE_TYPE`, `function_pointer_p`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Locate the current canonical predicate definition and verify whether it expects a type, an expression, or another representation.
  - Compare the local helper and canonical predicate over null inputs, pointer kinds, pointee kinds, qualifiers, and every additional constraint visible in the helper.
  - Inventory all callers of the local helper and confirm that none relies on semantics narrower or broader than the canonical predicate.
  - Replace the helper only after equivalence is established, then compile the affected translation unit and run tests that exercise accepted and rejected type categories.
- Counterexamples:
  - Keep a local predicate when it intentionally adds constraints such as address-space, language, calling-convention, or representation requirements.
  - Do not replace the helper when the purported canonical predicate is absent from the current revision or accepts a different input representation.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc:63074:6f099908_ba74eaaf`
- Related cards: `HG-EXP-833EF49BF223B6F6`, `HG-EXP-B841857CE644E18F`, `HG-EXP-D5C85DF41E94A50E`

## `HG-EXP-18386B9D03934620` - Align Per-Loop Mutable State with Its Lifetime

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory ownership recommendation; treat it as blocking only when stale cross-loop state can affect analysis or generated IR.`.
- Judgment: When several mutable analysis or transformation artifacts share one-loop semantics, own them in an explicitly initialized per-loop context passed to helpers instead of storage that remains visible across loops.
- Reviewer intent: Prevent one processed loop from influencing another by making the ownership, initialization, and reset boundary of related per-loop state explicit.
- Desired quality: Cohesive, deterministic per-loop processing with auditable ownership, initialization, use, and cleanup.
- Rationale: Scattered or long-lived mutable state hides dependencies and can retain collections, counters, blocks, or references from an earlier loop, making results order-dependent. A per-loop context exposes the shared lifetime without absorbing immutable constants or genuinely shared facilities. No exact current-source match establishes the historical layout, so this remains a narrow design smell.
- Scope: Loop-optimization implementations that process multiple loops sequentially and use several mutable analysis or transformation artifacts with one-loop lifetimes; excludes immutable, unrelated, deliberately aggregated, or explicitly compiler-wide state.
- Applies by paths: `hcc1/*loop*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `loop`, `loop_info`
- Applies by change_kinds: `implementation`
- Checks:
  - Inventory mutable file-scope or static objects used by the per-loop workflow, assign each a semantic owner and lifetime, and group objects sharing initialization and reset points.
  - Trace construction, initialization, reset, destruction, early-return, and failure paths for every collection, table, counter, pointer, and block list across two consecutive loops.
  - Verify that helpers receive the per-loop context explicitly and cannot retain references to it after processing ends.
  - Confirm that immutable constants, unrelated utilities, intentionally shared caches, compiler-wide services, and deliberately cumulative statistics remain outside the context when their longer lifetime is explicit.
  - Exercise multiple eligible and ineligible loops with different metadata under checking, verify that later loops cannot observe earlier state, and compare a different processing order when the harness permits.
- Counterexamples:
  - A file-scope immutable constant, read-only option, or intentionally process-wide cache does not acquire per-loop ownership merely because loop code reads it.
  - A local temporary already bounded by one helper does not justify introducing a context type.
  - Deliberately cumulative whole-compilation statistics may outlive a loop when their aggregation, initialization, and synchronization semantics are explicit.
  - A compiler-wide service with a documented lifetime and isolation contract is not merely per-loop helper-transport state.
- Taste dimensions: `deterministic_configuration`, `explicit_invariants`, `focused_patches`, `ownership_clarity`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63331:0b111631_11678b48`, `hgcc-plugin:63331:dfb9bde7_fd6b958b`
- Related cards: `HG-EXP-06B31A2AD33600A9`, `HG-EXP-0AC3FAF83DEA1967`, `HG-EXP-273F0766548EBA3C`, `HG-EXP-7BD99ED389ACBFB9`, `HG-EXP-980C71BD57760FC1`, `HG-EXP-BA0E5CD5BD746385`, `HG-EXP-E135E1D9935FA1B5`, `HG-EXP-F280CBD5B7F4D4D3`, `HG-EXP-F2B00E6EE3EA8F31`

## `HG-EXP-18C773F0419B8010` - Prefer project-native hash containers when their semantics fit

- Lifecycle: `active`; kind: `heuristic`; generality: `gcc_domain`; enforcement: `conditional_preference`.
- Judgment: Before introducing a standard-library hash container in GCC-owned compiler code, check whether the project-native hash container provides the required lookup, mutation, iteration, allocation, and lifetime semantics; use it when equivalent and document any material mismatch when it is not.
- Reviewer intent: Avoid an unnecessary standard-library container dependency when GCC's established hash infrastructure satisfies the same requirements.
- Desired quality: Idiomatic GCC integration using established containers without sacrificing required semantics or lifetime behavior.
- Rationale: Reusing the native abstraction reduces dependency and ownership inconsistency. Current-source evidence demonstrates active native hash-container use, but it does not prove equivalence for any proposed map's complete requirements, so the preference remains conditional.
- Scope: GCC-owned C++ compiler implementation code adding or replacing an associative container. Current examples establish that native hash containers exist, not that they are interchangeable with every proposed map.
- Applies by paths: `gcc/tree-vect-stmts.cc`, `gcc/*.cc`, `gcc/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `hash_map`, `unordered_map`
- Applies by change_kinds: `implementation`
- Checks:
  - Inventory every operation the proposed map performs, including lookup, insertion, erasure, iteration, allocation, and destruction.
  - Search the current GCC tree for native hash-container users with comparable key, value, and lifetime requirements and record the closest matches.
  - Compare the native and standard containers for observable semantics required by callers, including ownership and invalid-key handling.
  - If the standard container remains necessary, require a concrete semantic or lifetime reason rather than a general familiarity preference.
- Counterexamples:
  - Code that requires semantics unavailable from the native container can legitimately retain a standard-library container with a documented reason.
  - Usage inside a component whose own established abstraction is the standard-library container is not evidence that GCC compiler implementation code should be converted mechanically.
- Taste dimensions: `reuse_existing_abstractions`, `local_consistency`
- Source intents: `hgcc:60290:dae2ca07_d819ed7f`
- Related cards: `HG-EXP-2142B705ED28C302`, `HG-EXP-763573D2F13F1695`, `HG-EXP-BA0E5CD5BD746385`

## `HG-EXP-194C259C0466ED6D` - Ask Whether a Promoted-Loop Temporary Can Reuse Existing Storage

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory design question that may be deferred to follow-up; do not block on reuse unless the patch itself demonstrates a legal and beneficial reuse design.`.
- Judgment: When a loop transformation creates and initializes a temporary buffer for promoted values, ask whether existing array storage can serve the same purpose, but retain the separate buffer unless the diff establishes that reuse is legal.
- Reviewer intent: Surface a possible opportunity to avoid a newly allocated and initialized buffer in a loop transformation without assuming that in-place reuse is legal.
- Desired quality: Generated code avoids demonstrably unnecessary temporary storage while preserving the original storage's required values and the transformation's data representation and semantics.
- Rationale: The source raises storage reuse as a design question and explicitly allows it to be deferred. The supplied context shows a new temporary for promoted values, but it does not establish that the original storage has a compatible representation or may safely be overwritten; reuse is therefore an investigation rather than a requirement.
- Scope: Loop-transformation diffs that add an initialized temporary buffer for promoted data while existing array storage appears to be a possible alternative. This card addresses reuse only, not the separate safety question posed by runtime-sized stack allocation, and it does not claim that reuse is implemented or legal in current GCC.
- Applies by paths: `**/*loop*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `alloca`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the temporary's allocation, initialization, reads, and writes, and identify the existing storage proposed for reuse.
  - Trace whether the existing storage remains needed or observable during and after the transformed region, and verify that it can hold the promoted representation before proposing overwrite-based reuse.
  - Compare the alternatives in the diff to identify which allocation, initialization, or copying operations reuse would actually remove.
  - If reuse is not proved or is outside the patch's scope, treat it as a non-blocking follow-up rather than a required rewrite.
- Counterexamples:
  - The original array must retain its values or cannot hold the promoted representation, so a separate buffer is necessary.
  - The transformation creates no temporary or has no existing storage that could serve the same purpose, so the reuse question does not apply.
- Taste dimensions: `evidence_for_cost_decisions`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63331:5e340179_c114aaf0`
- Related cards: `HG-EXP-0AC3FAF83DEA1967`, `HG-EXP-552478F8AA181182`

## `HG-EXP-197AB2300B5A46AE` - Prefer walk_tree for collection-only operand walks

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `Recommended simplification when no distinct traversal behavior is demonstrated.`.
- Judgment: When a helper manually walks tree operands only to collect matching nodes, prefer a walk_tree callback if it preserves the collection behavior that callers rely on.
- Reviewer intent: Replace a local operand-stack traversal with GCC's established tree walker when the task is only to collect matching nodes.
- Desired quality: Compact, maintainable tree-node collection that reuses established traversal infrastructure without changing observable results.
- Rationale: The reviewed patch shape implemented a local operand worklist around a simple collection predicate, and the reviewers consistently recommended walk_tree as the more compact established mechanism. The available current-source snippets confirm purpose-specific walk_tree callbacks, but they do not establish equivalence for arbitrary custom traversals, so replacement remains conditional on the concrete collection behavior.
- Scope: C++ plugin utility and IPA changes that add or retain a manual walk over GCC tree operands solely to collect matching tree nodes.
- Applies by paths: `hcc1/*-utils.cc`, `hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `NONE`
- Applies by keywords: `walk_tree`, `TREE_OPERAND`, `TREE_OPERAND_LENGTH`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect a new recursive or worklist-based tree walk and determine whether its only observable result is a collection of nodes matching a predicate.
  - Search the changed subsystem for walk_tree and existing callbacks that perform the same collection.
  - Compare the behavior relied on by callers with a walk_tree callback, including any explicitly documented traversal constraint.
  - Request the established walker when the behaviors match; otherwise require the distinct traversal requirement to be stated and tested.
- Counterexamples:
  - A custom traversal follows relationships beyond the ordinary tree walk or relies on documented traversal behavior that has not been shown equivalent.
  - A helper already delegates traversal to walk_tree; whether it returns a collection or fills one through an argument is a separate interface decision.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63087:73b4f0d7_49ccbf9a`, `hgcc-plugin:63087:b7693ae9_30b2c777`, `hgcc-plugin:64799:a9490621_d34162d1`
- Related cards: `HG-EXP-16AFA3485D5508F4`, `HG-EXP-C762104B7C837500`, `HG-EXP-DA69C50061454E68`

## `HG-EXP-19A20F12645B81C3` - Keep traversal progression with its decision logic

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `strong structural recommendation`.
- Judgment: Co-locate adjacent analysis and emission stages when they share only ephemeral state and jointly determine cursor progression; return the next or last-inspected block directly instead of routing it through a one-use result carrier.
- Reviewer intent: Give one local unit clear ownership of tightly coupled analysis, emission, and scan progression.
- Desired quality: Compact control flow in which profitable and unprofitable paths expose exactly which basic block is inspected next.
- Rationale: Splitting a single traversal decision across helpers and transient state can hide skipped-block behavior and make progression difficult to verify. The frozen current-source search found no exact implementation hit, so this is a narrow structural judgment, not a general preference for larger functions.
- Scope: Adjacent x86 alignment-analysis and emission helpers that share ephemeral state and jointly determine the scan cursor.
- Applies by paths: `gcc/config/i386/*.cc`, `gcc/config/i386/i386-features.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`, `TARGET`
- Applies by keywords: `basic_block`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Count callers of the analysis and emission helpers and uses of the intermediate result; identify any independent consumer or stable reusable contract.
  - Trace profitable and unprofitable paths and record the block each path consumes, returns, and visits next.
  - Compare before and after behavior on regions with one block, several profitable blocks, and an unprofitable boundary to detect skipped or repeated blocks.
- Counterexamples:
  - Preserve separation when the analysis has independent callers, a stable reusable result, meaningful isolated tests, or a lifecycle distinct from emission.
- Taste dimensions: `ownership_clarity`, `explicit_invariants`
- Source intents: `hgcc:62082:cded9c38_0814d0c0`
- Related cards: `HG-EXP-00A1C0066573AADE`, `HG-EXP-07C3ED51382B5BFD`, `HG-EXP-273F0766548EBA3C`

## `HG-EXP-1A8A8E9ABEAC3F16` - Verify Bitmap Test-and-Set Semantics Before Combining Operations

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory conditional simplification after API-contract, mutation-timing, and exactly-once behavior verification.`.
- Judgment: Use a mutating bitmap operation's result to gate first-visit enqueueing only when the current API is verified to report a clear-to-set transition, the same bit would otherwise be tested and set, and no separate old-state behavior or later mutation point is required.
- Reviewer intent: Determine whether first-visit detection and marking can use one authoritative bitmap transition without changing mutation timing or worklist behavior.
- Desired quality: Idiomatic visited-set handling with synchronized check-and-mark logic and an explicit exactly-once processing invariant.
- Rationale: Combining duplicate detection with marking can remove a redundant lookup and localize the exactly-once invariant. Assuming an unverified return contract, replacing a richer predicate, or moving mutation earlier can silently change traversal behavior. Supplied current-source call sites do not establish the required return semantics, so this remains a conditional review question.
- Scope: Bitmap-backed first-visit worklists in Tree-SSA or IPA C++ code where membership testing is immediately followed by marking the same key.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-abortinsert.cc`, `hcc1/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `NONE`, `SSA`
- Applies by keywords: `bitmap_bit_p`, `bitmap_set_bit`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the declaration and implementation used by the reviewed revision and record exactly what \`bitmap_set_bit\` returns for an already-set bit and a newly set bit.
  - Verify that the old membership query and proposed mutating test use the same bitmap and bit index with no intervening mutation, and confirm that the removed predicate encodes no richer state.
  - Trace seed insertion and every predecessor or successor enqueue site to confirm that marking is intended whenever the combined operation executes and that later code observes no changed timing.
  - Check whether callers need distinct behavior for both newly set and already-set states before collapsing the branch.
  - Exercise repeated insertion plus diamond and cycle control flow, using a dump or counter to verify that every first insertion is processed and each key is processed exactly once.
- Counterexamples:
  - A pure membership probe must remain nonmutating.
  - A reachability or caching predicate may represent richer state than one bitmap bit and is not redundant without proof of equivalence.
  - A traversal that marks only after another condition succeeds cannot replace an earlier membership query with a mutating operation.
  - An explicit branch may be clearer when callers require behavior for both newly set and already-set states.
  - Do not combine the operations until the target revision's return-value contract has been verified.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63228:636714f0_75184d87`, `hgcc:62896:b4b50a5f_0ebf4859`

## `HG-EXP-1C5FBB9A260EC76F` - Prefer scoped bitmap ownership when lifetimes match

- Lifecycle: `active`; kind: `taste`; generality: `gcc_domain`; enforcement: `Preferred GCC idiom; retaining a manual lifecycle should be justified when the scoped lifetime matches exactly.`.
- Judgment: Prefer auto_bitmap for a temporary locally owned bitmap when its required lifetime is exactly the enclosing C++ scope.
- Reviewer intent: Use the established bitmap owner when a temporary bitmap has a lexical lifetime, reducing manual lifecycle bookkeeping and future cleanup hazards.
- Desired quality: Idiomatic, scope-safe bitmap ownership with minimal allocation and cleanup boilerplate.
- Rationale: Scope ownership keeps cleanup synchronized with control flow and remains safe when later edits add early returns. Current-source hits demonstrate established auto_bitmap use, but do not establish that every raw bitmap can be converted; borrowing, transfer, allocator choice, and required lifetime must still be checked.
- Scope: Temporary GCC bitmaps with local lexical ownership in C++ implementation code.
- Applies by paths: `gcc/**/*.cc`, `gcc/tree-ssa-abortinsert.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `auto_bitmap`, `BITMAP_ALLOC`, `BITMAP_FREE`
- Applies by change_kinds: `implementation`
- Checks:
  - Verify that the bitmap is created locally, is not borrowed or transferred, and need not outlive the enclosing scope.
  - Confirm that auto_bitmap provides the allocation and ownership semantics required by the existing operations.
  - After conversion, search the owning scope for obsolete allocation, initialization, release, or conditional-cleanup operations.
  - Compile the affected translation unit and exercise paths that leave the scope both normally and early.
- Counterexamples:
  - The bitmap is returned, stored in a longer-lived object, or otherwise transferred beyond the scope.
  - The bitmap is borrowed from another owner and must not be released locally.
  - The surrounding subsystem requires a different allocator or lifetime mechanism that auto_bitmap does not provide.
- Taste dimensions: `ownership_clarity`, `reuse_existing_abstractions`
- Source intents: `hgcc:62896:dd24db32_3e5cef70`, `hgcc:62896:f5c31722_785539f2`
- Related cards: `HG-EXP-4D73A042BEFAB1E7`, `HG-EXP-86F5E43628460DD7`

## `HG-EXP-1D703336456ADD64` - Reuse the downstream consumer's canonical data-reference discovery

- Lifecycle: `active`; kind: `case_lesson`; generality: `subsystem`; enforcement: `strong_recommendation`.
- Judgment: When a pre-vectorization transformation depends on the vectorizer's view of loop memory, obtain data references through the established consumer-compatible discovery abstraction instead of reconstructing the set from selected statement and operand forms.
- Reviewer intent: Use the established vectorizer-compatible discovery path when a pre-vectorization transformation is intended to analyze the same memory-reference universe as the downstream vectorizer.
- Desired quality: Complete, maintainable analysis aligned with the downstream consumer's memory abstraction.
- Rationale: A hand-written scan can omit memory forms recognized by the downstream consumer and allow legality or profitability decisions to use a different universe. Current source confirms that MEM_REF and TARGET_MEM_REF coexist in memory-analysis logic, but it does not verify the historical discovery helper or prove the vectorizer's complete reference set; the lesson is therefore limited to consumer-aligned transformations.
- Scope: Pre-vectorization loop transformations whose assumptions or profitability are deliberately tied to the vectorizer's memory-reference universe. General loop analyses with a different documented abstraction are excluded; current evidence does not establish one universally interchangeable helper.
- Applies by paths: `**/*loop*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `MEM_REF`
- Applies by change_kinds: `implementation`
- Checks:
  - Search the current subsystem by symbol and operation for an established loop data-reference discovery abstraction before accepting a new statement scan.
  - Compare the manually collected set with the consumer-compatible set on loads, stores, indirect forms, and at least one memory form outside the direct pattern used by the new scan.
  - Trace every legality and profitability consumer to confirm that it receives the canonical discovered set rather than a parallel partial collection.
  - Verify the current helper's ownership and invalidation contract before replacing the manual collection.
- Counterexamples:
  - An analysis intentionally covering non-vectorizable loops may require a broader or different memory abstraction than the vectorizer uses.
  - A transformation needing information absent from the established discovery result may retain additional analysis when the difference and reconciliation are explicit.
- Taste dimensions: `reuse_existing_abstractions`, `explicit_invariants`
- Source intents: `hgcc-plugin:63331:554f0f58_af848ed7`
- Related cards: `HG-EXP-86CA5D291138F79C`, `HG-EXP-BF8BC305B8C8E3F5`, `HG-EXP-FE270D9B148A7C16`

## `HG-EXP-2142B705ED28C302` - Use one map abstraction for equivalent roles

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory file-level consistency request after semantic equivalence is demonstrated; do not require replacement across a real container-contract boundary.`.
- Judgment: Within one pass, use the surrounding associative-container abstraction consistently for equivalent roles unless a different map type provides semantics the code demonstrably needs.
- Reviewer intent: Reduce unnecessary container-API variation by following the surrounding GCC map abstraction when all required semantics are equivalent.
- Desired quality: Consistent container choices without sacrificing ordering, iterator, ownership, or complexity requirements.
- Rationale: Mixing map APIs for equivalent tasks increases conceptual and maintenance overhead. Current evidence confirms that \`hash_map\` is a live GCC abstraction, but it does not prove that it should replace every \`std::map\` or that the current source contains the historical mixture.
- Scope: Associative containers serving equivalent roles within one C++ plugin pass. The judgment does not establish a repository-wide ban on standard-library maps.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `hash_map`, `std::map`, `<map>`
- Applies by change_kinds: `implementation`
- Checks:
  - Inventory associative containers in the changed pass and group them by semantic role.
  - For each differing type, check ordering, iterator stability, key ownership, lookup behavior, and any API-specific operation actually consumed.
  - When semantics are equivalent, convert the related uses uniformly rather than leaving adapters or duplicated idioms.
  - Compile the pass and run behavior-sensitive tests, including any traversal whose output could reveal an unintended ordering dependency.
- Counterexamples:
  - Retain an ordered map when deterministic key-order traversal or another ordered-container guarantee is part of the behavior.
  - Different container types are justified when their ownership, allocation, iterator, or lookup contracts serve materially different roles.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:60135:3ba2039f_e250625f`
- Related cards: `HG-EXP-18C773F0419B8010`, `HG-EXP-64932F1C0EE9129C`, `HG-EXP-BA0E5CD5BD746385`

## `HG-EXP-225B1EAE0E2F26AC` - Prefer Structurally Separate Returned Tree Fragments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory precaution: prefer separate per-fragment unsharing for this patch shape, but do not present it as a demonstrated correctness defect without additional evidence.`.
- Judgment: When a decomposition helper returns multiple tree fragments extracted from one expression, prefer unsharing each fragment separately instead of relying only on a copy of the input expression.
- Reviewer intent: Keep separately returned expression fragments from remaining sibling subtrees of one copied aggregate.
- Desired quality: Clear structural separation between separately returned GCC tree fragments.
- Rationale: Copying an input tree once can still leave separately returned results as subtrees of that copy. The source frames separate per-fragment copies as a precautionary structural preference, not as a demonstrated sharing defect. It does not establish a universal tree API rule or verify the completed implementation, so the lesson remains advisory and specific to this decomposition shape.
- Scope: GCC loop-transformation helpers that decompose one tree expression into multiple separately returned tree fragments.
- Applies by paths: `gcc/tree-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `unshare_expr`, `TREE_OPERAND`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify helpers that return multiple tree fragments obtained by walking one input expression.
  - Trace each output from the input copy through operand extraction to its output parameter, noting whether the results can remain subtrees of the same aggregate.
  - For this patch shape, verify that each returned fragment receives its own unsharing or copy step rather than relying only on an initial copy of the aggregate.
  - Inspect the actual revised diff after an author response; do not infer structural separation from thread resolution alone.
  - Record whether the diff demonstrates a concrete sharing failure, and classify the finding as precautionary when it does not.
- Counterexamples:
  - Each returned fragment is already constructed as a structurally independent tree, so another copy would be redundant.
  - The helper returns one aggregate rather than exposing multiple fragments as separate results.
  - The returned values are not tree structures derived as subtrees of a common expression.
- Taste dimensions: `ownership_clarity`, `structural_separation`, `evidence_calibration`
- Source intents: `hgcc:63074:3e69de44_42d3ddb2`
- Related cards: `HG-EXP-DE1F11E6EC2771EF`

## `HG-EXP-22FDE816C105DA21` - Put mutable transformation state under explicit ownership

- Lifecycle: `active`; kind: `taste`; generality: `subsystem`; enforcement: `Preferred design; internal linkage is the accepted minimum but is not equivalent to explicit ownership.`.
- Judgment: Prefer carrying mutable per-transformation state in a context object or explicit parameters shared by the helpers that need it rather than in file-scope variables, even when those variables have internal linkage.
- Reviewer intent: Make the lifetime and consumers of per-transformation state visible instead of coupling helpers through a hidden file-scope channel.
- Desired quality: Explicit state ownership, visible helper dependencies, and reliably initialized transformation lifetimes.
- Rationale: Internal linkage limits visibility but does not reveal lifetime, initialization, or data dependencies. A context object or parameters can group related state with its operations and make repeated invocations easier to reason about. The frozen source search found no exact API hit, and the authoritative evidence supports bounded linkage rather than a universal context-object requirement, so this stronger ownership preference remains limited to analogous transformation state.
- Scope: Mutable per-transformation state shared by related tree-SSA helpers within one implementation; excludes immutable constants and deliberately shared services.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-tensor-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `static`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Enumerate every helper that reads or writes the state and identify the operation that owns its lifetime.
  - Trace initialization, reuse, and cleanup through success and early-return paths, including repeated pass invocations.
  - Compare a context-object or parameter design and verify that it makes dependencies explicit without creating a wider interface.
  - Run repeated-invocation tests and, where supported, nested or reentrant use cases to detect stale shared state.
- Counterexamples:
  - The value is an immutable program-wide constant with no per-transformation lifetime.
  - The state belongs to an intentionally shared service or cache with a documented architectural owner, lifetime, and access contract.
- Taste dimensions: `ownership_clarity`, `reuse_existing_abstractions`, `explicit_dependencies`
- Source intents: `hgcc:59832:dcaf8770_9abe3cd5`
- Related cards: `HG-EXP-4CC4A78F658EBD5E`, `HG-EXP-7BD99ED389ACBFB9`

## `HG-EXP-273F0766548EBA3C` - Keep Shared Transformation Context Cohesive

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory design review consistent with a tentative nit.`.
- Judgment: When several transformation stages repeatedly consume stable facts that share one owner and lifetime, pass a focused context object initialized once; do not turn unrelated or one-use locals into a generic state bag.
- Reviewer intent: Identify stable facts repeatedly consumed by related transformation stages and give those facts one focused owner and initialization point.
- Desired quality: Cohesive transformation state with explicit ownership, consistent initialization, and focused helper interfaces.
- Rationale: Parallel parameters and repeated reconstruction can give consumers inconsistent views and make required state difficult to audit. The frozen current-source search found no exact API, while the available convention evidence supports explicit ownership only indirectly, so this remains narrow advisory design guidance.
- Scope: Loop-transformation changes in which several tightly related helpers repeatedly consume stable facts about the same source loop.
- Applies by paths: `hcc1/lblock-utils.cc`, `**/*loop*.cc`, `**/*lblock*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `CFG`
- Applies by keywords: `loop`, `edge`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - List each value passed among the changed helpers, its producer, consumers, owner, and lifetime; group only values whose ownership and lifetime coincide.
  - Search the diff for repeated reconstruction and parallel parameter lists, then verify every required context field is initialized before its first consumer.
  - Compare the resulting helper signatures with the original data flow to ensure unrelated values and one-use locals were not swept into the context.
  - Run the affected loop-transformation tests and inspect relevant dumps for unchanged control flow and induction information.
- Counterexamples:
  - A value consumed by only one helper is clearer as a local or direct parameter.
  - Facts with different owners or lifetimes should not be combined merely because they participate in the same pass.
  - Runtime-extensible heterogeneous state may require a registry rather than a fixed context record.
- Taste dimensions: `ownership_clarity`, `explicit_invariants`, `focused_patches`
- Source intents: `hgcc-plugin:63087:ed6225aa_482e22ba`
- Related cards: `HG-EXP-18386B9D03934620`, `HG-EXP-19A20F12645B81C3`, `HG-EXP-3F2C58E76037E5C5`, `HG-EXP-E135E1D9935FA1B5`, `HG-EXP-EB5897DEF6EB96D6`

## `HG-EXP-2958D5452105C28D` - Extract a helper only for identical comparator contracts

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Direct actionable refactoring request, but not established as a correctness blocker or current implementation requirement.`.
- Judgment: Repeated comparator branches are a helper-extraction smell only when the functions have identical dominance, tie-break, equality, direction, and return-value contracts.
- Reviewer intent: Centralize identical comparator policy to prevent copied edge cases from drifting.
- Desired quality: A single maintainable source of truth for genuinely shared ordering policy.
- Rationale: Centralizing identical total-order-sensitive logic lets fixes reach every caller, but extracting merely similar logic can hide meaningful differences. The historical snapshot did not demonstrate the completed helper, and frozen-source verification found no exact API hit, so current code must be inspected before applying the judgment.
- Scope: Adjacent vector SLP comparator functions with identical basic-block dominance, index tie-break, equality, and direction contracts.
- Applies by paths: `gcc/tree-vect-isomorphic-branches-slp.cc`, `gcc/tree-vect-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `SSA`
- Applies by keywords: `qsort`
- Applies by change_kinds: `implementation`
- Checks:
  - Search the affected source class for repeated comparator branch sequences and list every prospective caller.
  - For each caller, compare behavior for dominance in both directions, equal blocks, equal indices, and any final tie-break before extracting a helper.
  - Keep the helper at the narrowest required visibility and confirm that it does not acquire flags solely to reconcile materially different contracts.
  - Run the relevant checking build or tests and exercise pair and triple comparisons to detect equality, antisymmetry, or transitivity regressions.
- Counterexamples:
  - A single occurrence does not justify a wrapper unless another concrete benefit is demonstrated.
  - Comparators with different equality or ordering direction contracts should not share one opaque helper.
  - Factoring common syntax while leaving many mode flags can be less maintainable than explicit local code.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:63443:bc9a9193_3ba15473`
- Related cards: `HG-EXP-02CBF96190724B9E`, `HG-EXP-683FF191536F1154`, `HG-EXP-6E50FE9ACD12A82F`, `HG-EXP-7CF3DB7E13D07F9D`

## `HG-EXP-2A1275DD0096392D` - Can the caller own analysis repair?

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Conditional refactoring request: consolidate only after a caller/callee contract audit proves that no intermediate or standalone use requires valid analysis.`.
- Judgment: When one caller coordinates several CFG mutations, ask whether dominator and post-dominator repair can occur once after the last mutation; keep repair inside a helper when standalone callers or intermediate consumers require valid analysis.
- Reviewer intent: Place invalidated-analysis ownership at the common orchestration boundary when that avoids scattered or repeated recomputation without weakening helper contracts.
- Desired quality: A clear analysis lifecycle with the minimum safe number of dominance refreshes.
- Rationale: Repeated analysis reconstruction inside lower-level helpers can obscure ownership and add compile-time cost. Consolidation is safe only if no path observes stale analysis and every helper is covered by the caller's contract. No exact current-source helper match was found, so the caller topology and safe extraction point remain unverified.
- Scope: The patch shape in which a plugin loop-transformation caller coordinates multiple CFG-mutating helpers and may be able to own their dominance-state repair.
- Applies by paths: `plugin/hcc1/tree-ssa-loop-eliminate-condition-branch.cc`, `plugin/**/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`, `SSA`
- Applies by keywords: `hoist_loop_condition`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate every caller and exit path of each CFG-mutating helper, including error and early-return paths.
  - Mark each CFG mutation and every subsequent dominance or post-dominance query; identify the earliest point at which valid analysis is required.
  - If no query occurs between coordinated mutations, place one repair after the final mutation and verify that all exits pass through it.
  - Run checking builds and relevant dumps after the refactor, and compare the number of full analysis recomputations before and after.
  - If a helper has independent callers, document its analysis-state precondition and postcondition before moving repair out of it.
- Counterexamples:
  - A helper callable independently may need to return with analyses valid.
  - An intermediate transformation that queries dominance requires repair before that query, even if more CFG changes follow.
  - An established incremental update may be preferable to deferring a necessary repair or replacing it with a full recomputation.
- Taste dimensions: `ownership_clarity`, `reuse_existing_abstractions`
- Source intents: `hgcc:61210:e1cd9b2d_27d0d523`
- Related cards: `HG-EXP-D031F19A20C92379`

## `HG-EXP-2A3593FCF3863CC3` - Consolidate equivalent mappings into one authority

- Lifecycle: `active`; kind: `smell`; generality: `subsystem`; enforcement: `required when identical contents, population, lifetime, and consumer semantics are demonstrated`.
- Judgment: Treat parallel containers as duplicate state when they hold the same key-value relation, are populated together, share a lifetime, and support no distinct consumer semantics; retain one authoritative representation.
- Reviewer intent: Prevent synchronized duplicate containers from becoming divergent representations of the same relation.
- Desired quality: Minimal, coherent state with one authoritative mapping for shared key-value data.
- Rationale: Equivalent containers consume storage, require synchronized updates, and create ambiguity about which representation is authoritative. A consumer needing only an emptiness query does not by itself justify a duplicate map. The frozen-source search found no exact hit, so the equivalence and consolidation must be re-established from the reviewed diff rather than assumed about current upstream code.
- Scope: IPA array-remap state in which parallel maps appear to encode the same variable-to-element-type relation.
- Applies by paths: `hcc1/ipa-array-remap.cc`, `hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `arr2ele_type`, `possible_arr_global_vardecls`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate each container's key and value types, insertion and deletion sites, clear points, and lifetime; verify whether they are identical.
  - List every consumer query, including lookup, iteration, and emptiness tests, and identify any semantic result one container cannot provide.
  - If no distinction remains, route consumers to one container and verify that every write to the removed representation disappears.
  - Exercise empty, single-entry, and multiple-entry states and compare all observable remap decisions before and after consolidation.
- Counterexamples:
  - Separate containers are justified when they implement different indexes, ownership models, lifetimes, snapshots, or lookup guarantees and those differences are documented and tested.
  - A derived cache is not duplicate authority when its invalidation protocol and performance purpose are explicit.
- Taste dimensions: `ownership_clarity`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63087:e4cc6288_4575ad04`
- Related cards: `HG-EXP-4CC4A78F658EBD5E`, `HG-EXP-B1F2990E600CE6BC`, `HG-EXP-BB376910B0DC4D84`, `HG-EXP-DD88F4A7BDC64693`, `HG-EXP-E620885F97BA8B66`

## `HG-EXP-2D324783BB162671` - Compare helper contracts before enforcing reuse

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Exploratory reuse question; require consolidation only after semantic equivalence is established.`.
- Judgment: Before replacing a new tree-base helper with an existing helper, compare their accepted node forms, traversal depth, and stopping conditions; require reuse only when they return the same base for every required expression shape.
- Reviewer intent: Avoid duplicated tree traversal while preserving materially different traversal-depth semantics.
- Desired quality: Reusable tree utilities with explicit, non-overlapping contracts and correct behavior for nested references.
- Rationale: Equivalent helpers can drift if duplicated, but a one-layer peel is not a substitute for recursive traversal through an arbitrarily nested COMPONENT_REF chain. Supplied current-source excerpts show COMPONENT_REF uses but do not establish either helper's contract.
- Scope: Base extraction for tree expressions in plugin IPA struct-reorganization code; current evidence does not verify the present definitions of the named helpers.
- Applies by paths: `plugin/hcc1/*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `COMPONENT_REF`, `get_base`, `get_ref_base`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect both helper definitions and record the node kinds they accept, how many layers they peel, and where they stop.
  - Compare results for a direct COMPONENT_REF, a nested COMPONENT_REF chain, and a non-component leaf.
  - Search all proposed call sites and determine which traversal depth each caller requires.
  - If behavior is equivalent, consolidate and run affected tests; if it differs, name or document the distinction and add coverage for the nested case.
- Counterexamples:
  - The existing helper removes only one layer while the new caller must reach the underlying base of an arbitrary nested chain.
  - The existing helper has already been extended and tests demonstrate equivalent results for every required shape; a second helper would then be redundant.
- Taste dimensions: `reuse_existing_abstractions`, `semantic_contract_fidelity`
- Source intents: `hgcc:61074:14291233_783e8ba9`
- Related cards: `HG-EXP-CF72D350E0DA0D77`, `HG-EXP-F97519339155F450`

## `HG-EXP-2D8A833A3D0398A6` - Prefer GCC vector member sorting when semantics match

- Lifecycle: `active`; kind: `heuristic`; generality: `gcc_domain`; enforcement: `API-usage refinement when all semantic preconditions hold, not a correctness blocker by itself.`.
- Judgment: When a GCC vec or auto_vec owns the elements and its member qsort accepts the required comparator, use the member operation instead of calling raw qsort with an address, length, and element size.
- Reviewer intent: Recognize when a GCC vector already owns the sorting operation and remove raw pointer, count, and element-size plumbing after validating comparator compatibility.
- Desired quality: Idiomatic, type-aware use of GCC containers with less manually synchronized boilerplate and unchanged ordering.
- Rationale: The container already knows its storage, length, and element type, eliminating arguments that can drift out of sync during maintenance. Independent review instances establish the same boundary, and current source contains an auto_vec sorted through its member qsort; that example does not remove the need to verify each comparator's exact signature and ordering contract.
- Scope: GCC C++ code sorting complete vec or auto_vec instances with a compatible comparator; excludes raw arrays, incompatible overloads, subrange contracts, and stability-sensitive ordering.
- Applies by paths: `hcc1/passes-plugin-utils.cc`, `hcc1/ipa-array-remap.cc`, `**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `auto_vec`, `qsort`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify raw qsort calls whose base pointer and count come from the same vec or auto_vec instance.
  - Inspect the current container declaration and member overload to confirm it supports the comparator's exact element and indirection type.
  - Compare the comparator, tie behavior, and ordering direction before and after replacing the raw call.
  - Compile with warnings enabled and run the relevant dump or report test twice to verify content and deterministic ordering are unchanged.
  - Check whether callers require stable sorting; neither a similarly named member nor historical acceptance proves stability.
- Counterexamples:
  - Keep raw qsort for a raw array or an interface that specifically requires the C API.
  - Use another algorithm when the container lacks a compatible member operation or the required ordering must be stable.
  - Do not force member sorting when the pointer covers only a deliberate subrange not representable by the container operation.
- Taste dimensions: `reuse_existing_abstractions`, `local_consistency`, `deterministic_configuration`
- Source intents: `hgcc-plugin:64139:29073bdf_c390705d`, `hgcc-plugin:64799:75df347c_fab047f3`
- Related cards: `HG-EXP-7CF3DB7E13D07F9D`

## `HG-EXP-2DF4466648635AE9` - Propagate Applicable Fixes Across Maintained Mirrors

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required for corrections applicable to an established mirror; intentional divergence must be justified`.
- Judgment: When two source files are maintained as behavioral mirrors, review each correction against both copies and either apply it to both or record why it is implementation-specific.
- Reviewer intent: Prevent a duplicated algorithm from silently diverging when review corrections are applied to only one maintained copy.
- Desired quality: Behavioral and maintenance parity across source files that the project intentionally maintains as mirrors.
- Rationale: Fixing only one copy can leave representation, type, or invariant behavior inconsistent and makes later maintenance unreliable because neither copy is predictably authoritative.
- Scope: Limited to duplicated POEV-style implementation files whose current maintenance contract establishes mirroring. The available evidence does not enumerate the referenced corrections, and the frozen upstream snapshot has no exact API hit, so this card can detect synchronization gaps but cannot prescribe particular hunks.
- Applies by paths: `plugin/hcc1/tree-ssa-poev.cc`, `**/tree-ssa-poev.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `tree-ssa-poev`
- Applies by change_kinds: `implementation`
- Checks:
  - Find current generated-from or mirrored-file markers, maintenance documentation, or an explicit file mapping; do not infer mirroring from similar names alone.
  - Pair each reviewed correction in one implementation with the corresponding code in the other and classify it as applied, inapplicable, or an intentional divergence.
  - For every omitted correction, verify a concrete API, representation, or environment difference that makes it implementation-specific.
  - Run the same representative inputs or compare corresponding IR and observable behavior after both copies are built.
- Counterexamples:
  - The files began from common code but are now explicitly maintained as separate implementations with different contracts.
  - One copy is generated from the other, so regeneration rather than a parallel manual edit is the correct synchronization mechanism.
  - A correction depends on an API or representation available to only one implementation and applying it mechanically would be incorrect.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`, `explicit_invariants`
- Source intents: `hgcc:62443:e8fbeb0a_67aad2c4`
- Related cards: `HG-EXP-CB5F44315D6B23C5`

## `HG-EXP-3499A521A3A9C608` - Use canonical loop-count analysis before a guarded fallback

- Lifecycle: `active`; kind: `heuristic`; generality: `subsystem`; enforcement: `A reviewer may challenge any custom fallback; retaining it needs a concrete justification, and claiming correctness needs focused evidence.`.
- Judgment: Query number_of_latch_executions first and enter custom count logic only when it returns null or chrec_dont_know. Do not treat fallback support as established without a reproducer and validation of its loop-form assumptions.
- Reviewer intent: Keep custom latch-count computation subordinate to established compiler analysis and require evidence for any claimed fallback case.
- Desired quality: Canonical-first latch-count analysis, with any custom fallback treated as unproven until its supported loop forms are demonstrated.
- Rationale: Reimplementing latch-count analysis can diverge on assumptions, overflow, exits, or latch-versus-condition semantics. Current-source records establish that the canonical helper computes and caches latch executions, is restricted to single-exit loops, and can yield an unavailable result. The review thread reports such a result but supplies no reproducer or test demonstrating that the custom fallback is correct.
- Scope: GIMPLE loop transformations that need latch-execution counts and contemplate manual handling after canonical analysis cannot determine a result.
- Applies by paths: `hcc1/*-utils.cc`, `hcc1/aremap-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `number_of_latch_executions`, `chrec_dont_know`, `NULL_TREE`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace control flow and verify that a usable canonical result returns before any manual computation executes.
  - Confirm that fallback entry is guarded by a null or chrec_dont_know result rather than by a merely inconvenient canonical expression.
  - Validate the manual formula only for the loop structures and metric it actually handles, including single-exit and latch-versus-condition semantics.
  - Before treating fallback support as established, look for a reproducer or focused test that makes the canonical query return an unavailable result and checks the fallback result.
  - Inspect fallback arithmetic for step direction, inclusive comparisons, zero iterations, and overflow assumptions.
- Counterexamples:
  - The canonical helper returns a usable expression; running an independent calculation as well adds unsupported duplication.
  - The transformation needs a different metric, such as exit-condition executions, so its custom calculation is not a fallback equivalent to latch executions.
  - A reported unavailable result without a reproducer may justify investigating a fallback, but it does not demonstrate the fallback's correctness.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63087:70f57c48_2db237fd`
- Related cards: `HG-EXP-57283B5D2907B425`, `HG-EXP-61D66B0072E9BC37`, `HG-EXP-EB3290B46B0F53A9`

## `HG-EXP-3854A222DF37EFB0` - Use one verified path to restore loop and CFG invariants

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `required_only_after_cleanup_contract_is_verified`.
- Judgment: After a transformation invalidates loop or CFG metadata, use one authoritative restoration path. Mark loop state for fixup and rely on an immediately following cleanup only after confirming that it consumes the state before any metadata user; otherwise repair explicitly where validity is required.
- Reviewer intent: Avoid duplicate dominance and loop-structure repairs by delegating them to an immediately following cleanup only when its current contract and sequencing make that safe.
- Desired quality: A single authoritative invariant-restoration path with correct sequencing and no redundant analysis.
- Rationale: Duplicating restoration work wastes compiler time and couples callers to the ordering of individual repairs, while deferring repair too far creates a correctness hazard. Current source confirms the fixup flag, state-setting API, and removal marker, but the supplied snippets do not show the cleanup operation consuming that flag, so delegation must be reverified at the call site.
- Scope: The patch shape in which loop or CFG transformation code performs direct dominance and loop repairs immediately before cleanup. Current evidence establishes the marker APIs but not the complete cleanup contract.
- Applies by paths: `gcc/tree-ssa-loop-manip.cc`, `gcc/tree-ssa-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`, `SSA`
- Applies by keywords: `LOOPS_NEED_FIXUP`, `loops_state_set`, `cleanup_tree_cfg`, `calculate_dominance_info`, `fix_loop_structure`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect every path from the transformation to cleanup and confirm that cleanup executes before any exit or bypass that would leave metadata invalid.
  - Search the intervening statements for dominance or loop-structure queries and retain explicit repair if any require valid metadata before cleanup.
  - Inspect the current cleanup implementation and call flags to verify that it performs the repairs represented by the fixup state.
  - When replacing direct repairs, confirm that the fixup marker is set on every path that previously performed them.
  - Run the focused regression under a checking build and verify loop structure, CFG, and SSA after cleanup.
- Counterexamples:
  - Keep explicit repair when valid dominance or loop metadata is needed before cleanup.
  - Do not delegate when cleanup is conditional, bypassable, delayed, or no longer consumes the relevant fixup state.
  - An explicit repair for an invariant not covered by cleanup is not redundant merely because cleanup follows.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`, `ownership_clarity`
- Source intents: `hgcc:60324:463c424d_55e8cca4`
- Related cards: `HG-EXP-613CC1C445738116`, `HG-EXP-B21BB1FAE566DE8F`, `HG-EXP-B9CCD13D76D84057`, `HG-EXP-D4294DCDFB3DC817`

## `HG-EXP-38C5E234BA7064A5` - Reuse PHI lookup helpers only when selection semantics match

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory: prefer helper reuse only under a demonstrated semantic match.`.
- Judgment: Replace manual virtual-PHI iteration with an existing lookup helper only after proving that the helper selects the same PHI; retain explicit traversal when first-match, last-match, or order-dependent selection is intentional.
- Reviewer intent: Reuse an existing virtual-PHI lookup abstraction without changing which virtual definition the algorithm selects.
- Desired quality: Concise virtual-SSA manipulation with explicit and preserved PHI-selection semantics.
- Rationale: A helper can remove duplicated iteration and virtual-operand tests, but a helper with different selection semantics can wire the wrong incoming virtual definition and corrupt memory SSA. Current-source verification found no exact API hit, so this card is conditional on a matching helper being present in the reviewed tree and does not assert a current get_virtual_phi contract.
- Scope: Virtual SSA PHI lookup in loop transformations where the selected definition may depend on traversal semantics.
- Applies by paths: `gcc/tree-ssa-loop-precomp-hoist.cc`, `gcc/tree-ssa-loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `PHI`, `SSA`
- Applies by keywords: `get_virtual_phi`
- Applies by change_kinds: `implementation`
- Checks:
  - Document what the manual scan returns for zero, one, and multiple matching virtual PHIs, including traversal order.
  - Inspect the current helper implementation or contract and compare its result with the scan for each structurally possible case.
  - If uniqueness is required, identify the invariant or assertion that proves it; otherwise retain the selection logic explicitly.
  - After replacement, inspect PHI arguments and VUSE/VDEF flow in checking dumps to confirm that the same virtual definition is selected.
- Counterexamples:
  - Do not replace a scan that deliberately retains the last matching PHI with a helper that returns a canonical or first match.
  - Do not invent or assume a helper when current-source inspection cannot locate one.
  - A manual scan can remain appropriate when traversal order is part of the algorithm rather than incidental boilerplate.
- Taste dimensions: `reuse_existing_abstractions`, `explicit_invariants`
- Source intents: `hgcc:59832:368843bb_e7afde13`
- Related cards: `HG-EXP-AB528700F680487E`, `HG-EXP-CB5F44315D6B23C5`

## `HG-EXP-3A8A3A4D0D372182` - Test Whether Repeated Diagnostic Dispatch Is Truly Uniform

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Tentative refactoring suggestion; require no extraction unless uniformity and a net clarity benefit are demonstrated.`.
- Judgment: Consider a shared helper for repeated diagnostic dispatch only after the call signatures, outputs, and object-existence preconditions are shown equivalent.
- Reviewer intent: Explore whether repeated selection between location-aware and location-free logging can be centralized without making call sites less explicit.
- Desired quality: Concise, maintainable diagnostic code whose shared abstraction represents genuinely uniform behavior.
- Rationale: Centralizing a stable pattern can prevent duplicated edits and inconsistent wording, while a helper that merely relocates heterogeneous branching adds indirection. The frozen current-source search found no exact API hit, so the present helper inventory and degree of repetition remain unverified.
- Scope: Repeated location-aware versus location-free logging dispatch in IPA inlining-failure branches with comparable call signatures.
- Applies by paths: `gcc/ipa-inline.cc`, `gcc/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `DIAGNOSTICS`
- Applies by keywords: `HCLOG`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate the repeated logging sites and tabulate their arguments, selected output form, and callee and declaration preconditions.
  - Prototype the smallest helper interface and compare the resulting call sites with the original branches for statement count, explicitness, and duplicated conditions.
  - Build the touched translation unit and exercise both location-aware and location-free outcomes before accepting the extraction.
  - Reject the helper if it requires per-site mode flags or reproduces the original conditional structure internally without reducing update risk.
- Counterexamples:
  - The visually repeated sites require different null guards or different attribution behavior; leaving explicit branches can be clearer and safer.
  - An existing helper already centralizes the behavior and the patch only changes message text; proposing another abstraction is redundant.
- Taste dimensions: `reuse_existing_abstractions`, `local_consistency`
- Source intents: `hgcc:64095:a1abca91_6dd34a3e`
- Related cards: `HG-EXP-F82700F233EF1561`

## `HG-EXP-3E69E9B88AC2B892` - Bound copied compiler helpers by a real compatibility need

- Lifecycle: `active`; kind: `heuristic`; generality: `subsystem`; enforcement: `Maintainability recommendation bounded by an explicit host-compatibility constraint.`.
- Judgment: Prefer an existing host compiler helper; keep a local adaptation only when the helper is unavailable to supported unmodified hosts and every behavioral difference is necessary and reviewable.
- Reviewer intent: Avoid maintaining a fork of host compiler logic unless supported unmodified hosts cannot expose the needed behavior.
- Desired quality: One maintainable source of behavior with explicit, minimal compatibility adaptations.
- Rationale: Copied internal logic can drift from the host implementation, but requiring a host patch can defeat a plugin's compatibility contract. The current-source search found no exact helper match, so visibility, version availability, and semantic equivalence must be rechecked against the supported host matrix rather than inferred.
- Scope: Plugin loop or vectorization code that locally adapts file-local or otherwise unavailable host compiler helpers.
- Applies by paths: `hcc1/tree-loop-*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `static`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Search supported host source and public headers by symbol and operation to identify an existing helper, its visibility, and version availability.
  - Compare the local adaptation with the closest host implementation and account for every semantic and interface difference.
  - Determine whether exposing or reusing the host helper would require a patched compiler and test that conclusion against each supported unmodified host version.
  - Verify that comments or compatibility guards state the supported-host constraint without claiming equivalence that has not been tested.
- Counterexamples:
  - The host helper is public and available with the required behavior throughout the supported version range.
  - The local routine implements materially different semantics rather than adapting an inaccessible host helper.
  - Reusing the helper would require modifying the host compiler distributed to users, and the minimal local adapter is tested against those unmodified builds.
- Taste dimensions: `evidence_for_cost_decisions`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63331:a2383e94_c8233486`
- Related cards: `HG-EXP-579DF880F6E270C2`, `HG-EXP-DB09E67A7E22C795`

## `HG-EXP-3ED87C1D8EB41B25` - Ask whether a pass-local plugin helper belongs in shared utilities

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory ownership question; relocation is not required merely because reuse is possible.`.
- Judgment: For a helper added inside a plugin pass, ask whether its operation is sufficiently pass-independent to belong in an existing plugin utility module, while treating future reuse as a possibility rather than an established fact.
- Reviewer intent: Surface a possible shared owner for a pass-local helper that appears potentially reusable without treating possible future reuse as established demand.
- Desired quality: Deliberate, discoverable ownership of potentially reusable plugin helpers without speculative interface expansion.
- Rationale: Potentially reusable behavior can be easier to find under utility ownership, but generic-looking syntax does not establish current consumers or a stable shared contract. The supplied no-hit searches likewise do not establish a current upstream counterpart, so the evidence supports an ownership question rather than a relocation rule.
- Scope: C++ helper additions in plugin pass implementation files when the helper appears pass-independent and shared utility ownership is being considered.
- Applies by paths: `hcc1/*.cc`, `hcc1/*.h`, `plugin/hcc1/*.cc`, `plugin/hcc1/*.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `plugin-utils`
- Applies by change_kinds: `implementation`, `interface`, `new_file`
- Checks:
  - Inspect the helper's parameters and references to surrounding state to determine whether its behavior is tied to the current pass.
  - Search the relevant plugin utility files and nearby pass implementations by symbol and operation for an existing owner or analogous helper.
  - Identify whether reuse is current, explicitly proposed, or merely possible, and match the strength of the placement suggestion to that evidence.
  - If a revision relocates the helper, inspect the revised declaration, definition, and shown call sites rather than relying only on an acknowledgment.
- Counterexamples:
  - Keep the helper pass-local when its behavior depends on state or invariants specific to that pass and no shared responsibility is shown.
  - Do not require extraction merely because the implementation is a template or a diagnostic routine.
  - The existence of a broad utility module does not justify moving behavior that does not match that module's responsibility.
- Taste dimensions: `ownership_clarity`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63087:2d7495da_4f5eba4d`, `hgcc-plugin:63219:2f8bf98b_1076c95c`, `hgcc:59504:fe445244_4e42340c`
- Related cards: `HG-EXP-56FCBCA49D77D9AC`, `HG-EXP-6D306BFC9CEFB77F`, `HG-EXP-97D57BB733C26ED8`, `HG-EXP-98C468EC439A9E8A`, `HG-EXP-AF9227B9A12233F7`, `HG-EXP-B0496905AD09D80B`, `HG-EXP-CB5F44315D6B23C5`

## `HG-EXP-3F2C58E76037E5C5` - Keep index-coupled predicate fields in one record

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory design refactor; the historical concern was accepted after the representation changed.`.
- Judgment: When several fields form one predicate and are always indexed, copied, and updated together, represent each predicate as one record rather than as parallel containers.
- Reviewer intent: Expose one branch predicate as one value so indexing and updates cannot silently desynchronize its components.
- Desired quality: Cohesive pass state with structural alignment of every predicate component.
- Rationale: Parallel containers encode alignment only by convention; a missed insertion, deletion, or reorder can pair an operand with the wrong comparison and corrupt later transformation decisions.
- Scope: IPA pass-state declarations where one predicate is represented by multiple index-coupled containers. Verification supplied only a no-exact-hit limitation, so this is not evidence of a current GCC-wide representation rule.
- Applies by paths: `gcc/ipa-*.h`, `gcc/ipa-branch-outline.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `operator_code`
- Applies by change_kinds: `implementation`
- Checks:
  - List every container participating in the logical predicate and compare all size-changing operations; flag any operation that does not update every component at the same index.
  - Trace every read, write, copy, erase, and reorder of the predicate through the changed pass; verify callers consume one record instead of reconstructing alignment by index.
  - Build the affected compiler and run a case with multiple predicate entries, checking the pass result or dump for preserved operand and comparison pairing.
- Counterexamples:
  - Neighboring containers with independent lifecycles or indexing are not one record merely because their current lengths happen to match.
  - A structure-of-arrays layout justified by measured performance and protected by one encapsulated mutation interface does not automatically require conversion to an array of records.
- Taste dimensions: `local_consistency`, `explicit_invariants`
- Source intents: `hgcc:59464:57dc8083_703dd95d`
- Related cards: `HG-EXP-273F0766548EBA3C`, `HG-EXP-EB5897DEF6EB96D6`, `HG-EXP-F5570AA6911F0C3D`

## `HG-EXP-421690FE6E065785` - Reuse a dominating equivalent local instead of rereading an accessor

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `Advisory simplification only after dominance, stability, and semantic equivalence are demonstrated.`.
- Judgment: Within one control-flow region, prefer an existing local over a repeated accessor read only when the local dominates every replacement use, was derived from the same object, remains unchanged, and is semantically identical at each use.
- Reviewer intent: Make a shared value's local data flow explicit by reusing an already-bound representation only after proving dominance and semantic identity.
- Desired quality: Locally consistent construction and analysis code with one evident source for values already obtained or checked.
- Rationale: Reusing a proven local makes intended equivalence visible and avoids expressions drifting apart during later edits. Accessor availability or apparent repetition alone does not prove identity, stability, or meaningful cost, so substitution remains conditional on data-flow evidence.
- Scope: Repeated tree or statement accessor reads in a plugin C++ control-flow region where an existing local may already represent the same unchanged value.
- Applies by paths: `plugin/hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`
- Applies by keywords: `DR_STMT`, `TREE_TYPE`
- Applies by change_kinds: `implementation`
- Checks:
  - For each cluster of repeated accessor calls, identify any earlier local initialized from the same operand or object and verify that its definition dominates every proposed replacement use.
  - Trace all assignments, conversions, normalization, aliasing, object replacement, and other intervening mutations that could make the local differ from a fresh accessor result.
  - Compare the required tree identity, statement identity, and type at each use; substitute the local only where equivalence holds on every incoming path.
  - Build the affected component and run focused pass tests after substitution to detect type, construction, or behavioral differences.
- Counterexamples:
  - Keep the accessor when the earlier local does not dominate the use or was derived from a different operand or object.
  - Do not reuse a local that can be reassigned, converted, normalized, or made stale by an intervening mutation or object replacement.
  - Neighboring constructors may intentionally derive types from different operands.
  - A single accessor occurrence with no existing equivalent local does not justify introducing a new variable.
- Taste dimensions: `avoid_redundant_access`, `data_flow_clarity`, `explicit_invariants`, `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:60743:6c6e69ef_11330faa`, `hgcc:61656:4f862a68_a12f6ce1`
- Related cards: `HG-EXP-71A1AE139AAA2988`, `HG-EXP-7BD7E184C3934012`, `HG-EXP-7F2CFA93ECF4AEB8`, `HG-EXP-833EF49BF223B6F6`, `HG-EXP-D36A6ABDF56A9BC4`

## `HG-EXP-4B42A74442860DED` - Require semantic equivalence before reusing a PHI helper

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory simplification only; semantic equivalence is a prerequisite, and specialized logic may remain when equivalence is not demonstrated.`.
- Judgment: Before replacing recursive per-argument PHI normalization with degenerate_phi_result, does the helper accept the same value-equivalence cases and terminate under the same conditions?
- Reviewer intent: Prefer an established PHI helper when it eliminates duplicate logic, but retain specialized analysis when the helper would recognize a narrower set of equivalent incoming values.
- Desired quality: Conservative and terminating SSA analysis with appropriate abstraction reuse and no loss of provable value equality.
- Rationale: Established helpers reduce duplication and divergence, but directly identical PHI arguments are not necessarily the same decision boundary as distinct SSA names that recursively normalize to one value. Current source confirms that degenerate_phi_result exists and has multiple callers, but the cited excerpts do not establish equivalence with specialized recursive normalization.
- Scope: Loop-oriented SSA initial-value analysis considering direct helper substitution for recursive PHI normalization; this is not a blanket requirement to use the helper at every PHI consumer.
- Applies by paths: `gcc/tree-loop-group-tile.cc`, `gcc/tree-*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `PHI`, `SSA`
- Applies by keywords: `degenerate_phi_result`, `GIMPLE_PHI`, `SSA_NAME_DEF_STMT`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the current degenerate_phi_result implementation and the proposed replacement site, then enumerate the accepted inputs and failure results of each path.
  - Test directly identical PHI arguments, distinct SSA names that resolve to the same value, genuinely different incoming values, and a recursive PHI cycle.
  - Replace the specialized logic only if the result and termination behavior match for every relevant case; otherwise retain it and document the semantic difference that prevents reuse.
- Counterexamples:
  - Further PHI following is disabled and every accepted case consists only of directly identical incoming values, so the established helper fully matches the required behavior.
  - Distinct SSA arguments become equal only after following their definitions; a helper limited to direct equality would make a superficially attractive substitution too conservative.
- Taste dimensions: `reuse_existing_abstractions`, `semantic_equivalence`
- Source intents: `hgcc:63074:fd418c46_b15761c5`
- Related cards: `HG-EXP-0770F61793DFFE8E`, `HG-EXP-790E5A99F8B0365F`, `HG-EXP-CF98DD6B5F3859B0`, `HG-EXP-D690E4C1845960A7`

## `HG-EXP-4D73A042BEFAB1E7` - Prefer scope-bound ownership in branching pass code

- Lifecycle: `active`; kind: `taste`; generality: `gcc_domain`; enforcement: `Strong design preference; it becomes a must-fix only when manual ownership leaves an uncovered or ambiguous exit.`.
- Judgment: When a pass-local owned resource spans several early exits or loop iterations, prefer a scope-bound owner with deterministic cleanup; manual releases remain acceptable when they are local, exhaustive, and easy to audit.
- Reviewer intent: Give resources crossing multiple branches or loop iterations a single, auditable cleanup owner.
- Desired quality: Deterministic cleanup whose correctness does not depend on scattered manual deallocation.
- Rationale: Scattered cleanup is fragile as control flow evolves, while a correctly scoped owner makes the lifetime boundary explicit. Current upstream excerpts do not establish a required wrapper type or universal ownership mechanism, so this is an architectural preference rather than a mandate to introduce a particular abstraction.
- Scope: C++ pass-state objects and local analysis resources whose owned storage crosses branching control flow or repeated loop processing.
- Applies by paths: `gcc/tree-ssa-tensor-hoist.cc`, `gcc/**/*.cc`, `plugin/**/*.cc`, `hcc1/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`
- Applies by keywords: `get_loop_body`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the single object or scope responsible for cleanup and verify its constructor, destructor, move, and reset behavior as applicable.
  - Trace every early return and continue to confirm that automatic destruction occurs after acquisition.
  - When the owner is reused per loop, verify release before reassignment and test consecutive accepted and rejected iterations.
  - Check that introducing an owner neither double-frees transferred storage nor extends the resource lifetime beyond its final use.
- Counterexamples:
  - A borrowed pointer has no ownership to encode.
  - A straight-line helper has one acquisition, one nearby final use, and one unambiguous release with no intervening exits.
  - An established enclosing owner already provides the required deterministic lifetime.
- Taste dimensions: `ownership_clarity`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63331:101ff2b8_dba56c2a`, `hgcc-plugin:63331:3f823420_a8093c73`, `hgcc-plugin:63331:fc9894c9_7326c3c5`, `hgcc:59832:14fcec0e_52c5a202`
- Related cards: `HG-EXP-1C5FBB9A260EC76F`, `HG-EXP-6D2DE53EF645CE14`, `HG-EXP-7945D4E14B88D7C6`, `HG-EXP-80773E776AC54F94`, `HG-EXP-EC77FCC248EE56BC`

## `HG-EXP-4E2F710E8EF50522` - Unify duplicated limit rules only after proving equivalence

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `recommendation contingent on demonstrated equivalence`.
- Judgment: When closely related pointer-compression paths repeat the same width-to-limit mapping and allocation eligibility checks, first prove their inputs, boundaries, outputs, and side effects equivalent; if they match, centralize the complete rule in one helper.
- Reviewer intent: Establish one ownership point for a repeated allocation-limit rule when both implementations have identical semantics.
- Desired quality: A single maintainable implementation of equivalent width mapping, eligibility, and allocation-limit checks.
- Rationale: Separate copies of a limit rule can drift and produce inconsistent transformation decisions. The referenced second implementation was absent from the historical context, and frozen upstream verification found no exact project API hit, so extraction remains conditional on a fresh semantic comparison.
- Scope: Repeated allocation-size and compression-width eligibility logic within a plugin IPA transformation.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `pointer_compression`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate both alleged copies by searching for their constants and operations, then tabulate inputs, supported widths, comparison inclusivity, output limits, failure behavior, and side effects.
  - Run or add boundary tests immediately below, at, and above every supported allocation limit; require both implementations to produce identical decisions before extracting a helper.
  - After extraction, inspect all callers to confirm the helper owns the entire shared rule while genuinely target-specific behavior remains explicit at the call sites.
- Counterexamples:
  - Branches share numeric constants but use different inclusive boundaries, target modes, input units, failure handling, or side effects.
  - Only a small arithmetic fragment matches while each surrounding eligibility rule intentionally differs.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63210:d755fd63_9a4b3090`
- Related cards: `HG-EXP-87BFFE1CE331FFF8`, `HG-EXP-BB376910B0DC4D84`

## `HG-EXP-4E936D336403B7D0` - Use the call-graph edge predicate for direct recursion

- Lifecycle: `active`; kind: `heuristic`; generality: `subsystem`; enforcement: `Request the existing predicate when its current contract matches the intended classification; accept open-coded logic only with a concrete semantic difference documented in the review.`.
- Judgment: When classifying an existing cgraph_edge as direct recursion, prefer cgraph_edge::recursive_p() over reconstructing the result from caller and callee relationships.
- Reviewer intent: Keep direct-recursion classification aligned with the call-graph abstraction instead of duplicating its evolving semantics in individual IPA scans.
- Desired quality: Canonical, intention-revealing direct-recursion detection through the existing call-graph API.
- Rationale: The predicate centralizes the definition of direct recursion and accounts for call-graph representation details that a local endpoint comparison can miss. Current source declares that contract and demonstrates use of the predicate in IPA analysis.
- Scope: IPA code that already has a call-graph edge and needs the API's direct-recursion classification. It excludes indirect recursion and intentionally different node-level relations.
- Applies by paths: `gcc/ipa-fnsummary.cc`, `gcc/ipa-*.cc`, `gcc/cgraph.h`, `gcc/cgraph*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `recursive_p`, `cgraph_edge`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Search changed IPA scans for manual comparisons between an edge's caller, callee, aliases, or enclosing nodes that are intended only to detect direct recursion.
  - Confirm that the value being classified is a cgraph_edge and that direct self-recursion, rather than SCC membership or other indirect recursion, is the required concept.
  - Inspect the current recursive_p contract and implementation before replacing code, then compare its behavior with the open-coded condition for aliases, clones, and inlining contexts relevant to the caller.
  - Exercise an existing IPA test or focused dump with a direct self-call and a nonrecursive edge; add an alias or clone case when that representation motivated the manual comparison.
- Counterexamples:
  - Detecting mutual or indirect recursion requires SCC-based or other graph analysis rather than a direct-edge predicate.
  - The code intentionally asks a different question, such as whether two nodes share an SCC or resolve to the same ultimate target.
  - No cgraph_edge exists at the decision point, so using the edge predicate would require changing the surrounding representation without demonstrated benefit.
- Taste dimensions: `reuse_existing_abstractions`, `test_oracle_quality`
- Source intents: `hgcc:64211:d61bfc9d_e3cff22d`
- Related cards: `HG-EXP-16AFA3485D5508F4`, `HG-EXP-761AA68708B2CDCE`

## `HG-EXP-4F253EAE7FAF6C76` - Use executable-statement iterators for block-entry work

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `recommendation`.
- Judgment: When block-entry logic needs the first executable GIMPLE statement, use an established iterator or helper with the required skip semantics instead of treating the raw first statement as executable.
- Reviewer intent: Prefer an established GIMPLE iterator abstraction when a transformation needs the first executable statement, after verifying that the abstraction skips entry-only metadata without passing real work.
- Desired quality: Legal, conventional, and stable block-entry inspection and insertion that preserves labels and debug metadata.
- Rationale: Labels and debug statements can precede executable work. Treating them as the first executable statement can misclassify a block or place synthesized computations at an invalid or unstable position.
- Scope: GIMPLE loop transformations that inspect or insert at basic-block entry. The frozen upstream snapshot yielded no exact API hit, so helper availability and semantics must be re-established from the current source rather than assumed.
- Applies by paths: `gcc/tree-ssa-loop-*.cc`, `gcc/tree-ssa-loop-prefetch.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `CFG`
- Applies by keywords: `GIMPLE_DEBUG`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect each changed block-entry scan or insertion and identify every statement kind its initial iterator can return.
  - Search the touched subsystem for an existing iterator or helper with matching label- and debug-skipping semantics, then verify its preconditions at the call site.
  - Run a checking build and inspect the relevant GIMPLE dump to confirm synthesized statements occur after entry-only metadata and before the intended executable statement.
- Counterexamples:
  - The scan intentionally processes labels or debug statements, so skipping them would omit required work.
  - No existing helper has the required semantics, and explicit iteration documents and tests the exceptional placement rule more clearly.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc:65161:488dfe15_17695d55`
- Related cards: `HG-EXP-E21AFF7424B4068C`, `HG-EXP-E9F068CDFBA72E33`

## `HG-EXP-5378BF1A4BDBEB99` - Bound locally owned vector storage on every path

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Resource-lifetime correctness requirement once local ownership and an uncovered allocation path are established.`.
- Judgment: A locally owned vector that may allocate backing storage during repeated pass processing should use a matching RAII container or be explicitly released on every exit.
- Reviewer intent: Prevent temporary analysis storage from accumulating across repeated compiler-pass processing while keeping ownership explicit.
- Desired quality: Leak-free temporary storage whose lifetime and cleanup are evident from its declaration and all exits from the repeated region.
- Rationale: Repeated processing can allocate new backing storage on each iteration and retain it for the rest of compilation if the local owner never releases it. The frozen upstream search found no exact API match, so it cannot establish a current leak or current container contract; ownership must be checked against the API visible in the reviewed code.
- Scope: Locally created \`vec\`-like buffers inside repeated loop-pass analysis when the local scope owns any allocated backing storage.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `vec`, `auto_vec`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate every operation that can allocate backing storage for the local vector and identify the API-defined owner.
  - Enumerate normal completion, continue, break, and return paths from the repeated region and verify that destruction or release covers each one.
  - If replacing \`vec\` with \`auto_vec\`, verify that the element and allocation semantics match the required lifetime.
  - Separately trace ownership of objects stored in the vector; freeing vector storage must not be assumed to destroy borrowed elements.
  - Run a stress case with many repeated analysis iterations under an available leak or allocation checker and confirm that retained storage does not grow per iteration.
- Counterexamples:
  - A borrowed vector owned and released by the caller must not be released by the local borrower.
  - No additional release is needed when an established RAII container already owns the backing storage for exactly the lexical scope.
  - Cleanup of vector backing storage does not imply ownership of the pointed-to elements.
- Taste dimensions: `ownership_clarity`, `explicit_invariants`
- Source intents: `hgcc:63074:ceb6e5c7_db6f45aa`
- Related cards: `HG-EXP-63B4F4112510BF53`, `HG-EXP-7BD99ED389ACBFB9`, `HG-EXP-B95320DFFCFE87FA`, `HG-EXP-BA0E5CD5BD746385`, `HG-EXP-EC77FCC248EE56BC`

## `HG-EXP-54DBE0414B8B6164` - Condition canonical loop API reuse on pass phase

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Conditional simplification suggestion; accept a demonstrated unmet precondition, but require the exception to be explicit.`.
- Judgment: Before replacing a local loop-entry lookup with the canonical preheader accessor, establish that canonical preheaders exist at that point in the pass. If they do not, use a phase-appropriate lookup and document the unmet precondition.
- Reviewer intent: Prefer an established loop abstraction over local CFG scanning only after proving that the current pass phase satisfies the abstraction's structural preconditions.
- Desired quality: Phase-correct, recognizable loop code that reuses shared APIs without asserting on an unavailable canonical loop shape.
- Rationale: Shared accessors centralize loop invariants and communicate intent, while duplicate predecessor scans can drift from canonical semantics. Premature reuse can nevertheless violate a phase invariant and assert. The frozen source confirms that the accessor exists and is used, but its excerpts do not establish the historical pass timing or the full precondition, so this remains a narrow conditional lesson.
- Scope: Loop-aware IPA transformations that select an entry edge near the boundary between non-canonical and canonical loop form. Current-source evidence verifies the shared symbol, not that every pass phase may call it.
- Applies by paths: `gcc/ipa-*.cc`, `gcc/ipa-branch-outline.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`, `IPA`
- Applies by keywords: `loop_preheader_edge`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Read the canonical accessor's declaration and definition, including assertions and documented loop-shape requirements.
  - Trace pass initialization and preceding transformations to determine whether a preheader has been formed before the proposed call.
  - Compare the local lookup's selected edge and supported CFG shapes with the canonical accessor rather than assuming equivalent behavior from their return types.
  - Exercise the relevant early-phase loop shape in a checking build and confirm that edge selection neither asserts nor changes the intended transformation.
- Counterexamples:
  - A phase that has not formed canonical preheaders cannot safely adopt the accessor merely to remove local code.
  - A later phase that guarantees canonical preheaders should not retain a duplicate scan unless it demonstrably implements different required semantics.
  - A lookup intentionally supporting a non-canonical or multiple-entry shape is not redundant until that broader contract is compared explicitly.
- Taste dimensions: `reuse_existing_abstractions`, `explicit_invariants`
- Source intents: `hgcc:59464:84ca84ac_38ab6980`
- Related cards: `HG-EXP-761AA68708B2CDCE`

## `HG-EXP-57283B5D2907B425` - Prefer the Canonical SSA Default-Definition Query

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Require canonical API reuse when the operation is lookup-only, the function-aware API is available, ownership is correct, and null and declaration semantics are equivalent; retain an adapter for a demonstrated semantic, compatibility, or type-contract need.`.
- Judgment: When a lookup needs exactly an existing declaration's default SSA definition and its owning function is known, use \`ssa_default_def(function, decl)\`, directly or through a justified adapter, instead of maintaining a parallel SSA-name search.
- Reviewer intent: Reuse the compiler's function-aware SSA lookup when it expresses the exact query, while preserving wrappers that provide a demonstrated semantic, compatibility, or type-contract adaptation.
- Desired quality: Authoritative SSA lookup semantics, explicit function ownership, clear intent, and no redundant search implementation.
- Rationale: A local search can diverge from the compiler's definition of a default SSA value and obscure both the intended query and declaration ownership. Current source demonstrates direct use of the function-aware API and a narrow const-correctness adapter, so wrapper removal depends on semantic equivalence rather than wrapper count alone. This judgment does not establish behavior for older compiler versions, creation of missing definitions, arbitrary SSA-version lookup, or declarations owned by another function.
- Scope: C++ SSA transformations in GCC-integrating code that retrieve an existing default definition for a declaration with a known owning function. The current source establishes the canonical API, but the local helper's complete behavior must still be shown equivalent before replacement.
- Applies by paths: `hccx/*.cc`, `hccx/elunswitch.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `cfun`, `find_ssa_name`, `ssa_default_def`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Search the changed file and surrounding code for local SSA-name lookup helpers, the canonical declaration, and current callers; compare their signatures and semantics.
  - Classify every local helper caller according to whether it requests a default definition or broader matching semantics.
  - Compare null behavior, function context, declaration handling, and const requirements with \`ssa_default_def\`; retain a wrapper only when a documented semantic gap remains.
  - Confirm that the operation only retrieves an existing default definition and preserves handling of a missing result.
  - Verify that the supplied function actually owns the declaration; do not substitute \`cfun\` in cross-function code without proving ownership.
  - Exercise cases with a present default definition, an absent definition, and additional non-default SSA versions, confirming that replacement preserves behavior.
  - If a wrapper remains, identify the concrete const-correctness, version-compatibility, or contract adaptation that it provides.
- Counterexamples:
  - A thin adapter that delegates to \`ssa_default_def\` solely to bridge a documented const-correctness or type-contract constraint has a demonstrated purpose.
  - Code that must create a missing definition, or supports a compiler version without the function-aware API, is outside this lookup-only judgment.
  - A lookup that intentionally selects an arbitrary SSA version or applies different matching semantics cannot be replaced by \`ssa_default_def\`.
  - Using \`cfun\` is incorrect when the declaration belongs to another function; canonical API reuse does not excuse passing the wrong owner.
- Taste dimensions: `explicit_invariants`, `ownership_clarity`, `reuse_existing_abstractions`, `semantic_precision`
- Source intents: `hgcc-plugin:63272:1437603b_bcf81339`, `hgcc-plugin:63272:7768e4f6_27539ceb`
- Related cards: `HG-EXP-3499A521A3A9C608`, `HG-EXP-697B947B83473099`, `HG-EXP-7F2CFA93ECF4AEB8`, `HG-EXP-A5D7279A70AC6A2E`, `HG-EXP-D254F2AF73564425`, `HG-EXP-FEBF765146391126`

## `HG-EXP-5817300C95C6622C` - Place move-cost policy at the layer that owns its semantics

- Lifecycle: `active`; kind: `heuristic`; generality: `subsystem`; enforcement: `Conditional design recommendation: mechanism follows the demonstrated semantic scope rather than the location of the motivating failure.`.
- Judgment: Use pass-local machinery for pass-specific cost behavior, and use established target configuration only when the same move-cost semantics should govern consumers across the compiler.
- Reviewer intent: Keep an inliner-only workaround local, while expressing a genuinely architecture-wide move property through established target configuration.
- Desired quality: Cost policy implemented at the layer matching its pass and target scope.
- Rationale: The ownership layer determines which consumers change: target configuration intentionally has broad reach, whereas a local optimization workaround should not redefine an architecture-wide property.
- Scope: The placement decision between IPA-inlining implementation and target move configuration. Current source confirms that MOVE_MAX is defined by targets and consumed outside inlining; it does not prove that any historical vendor policy should be target-wide.
- Applies by paths: `gcc/*inline*.cc`, `gcc/config/**/*.h`, `gcc/tree-inline.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `TARGET`
- Applies by keywords: `MOVE_MAX`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Write a one-sentence semantic definition of the proposed policy and classify it as pass-specific or target-wide.
  - Inspect current target definitions and non-inlining uses of MOVE_MAX to determine the consequences of changing it.
  - Compare the affected targets' architectural move capability with the optimization-specific scenario that motivated the patch.
  - For a target-wide change, test representative non-inlining consumers; for a pass-local change, verify that those consumers remain unchanged.
  - Reject a new abstraction when an existing hook expresses the same semantics, but reject reuse when the existing hook's semantics are broader than the policy.
- Counterexamples:
  - Do not change an architecture-wide move limit merely to encode a temporary inliner workaround.
  - A genuine hardware move-width property shared by multiple compiler components belongs in target configuration even if an inlining case first exposed it.
- Taste dimensions: `deterministic_configuration`, `reuse_existing_abstractions`
- Source intents: `hgcc:59319:2ce6d7f3_708ae4a9`
- Related cards: `HG-EXP-049E7531BD129319`, `HG-EXP-04C44990BCB467FC`, `HG-EXP-3D24E8501E7A87D3`

## `HG-EXP-5F176C6987527E1D` - Check for an existing integer-constant comparator

- Lifecycle: `active`; kind: `review_question`; generality: `gcc_domain`; enforcement: `Conditional should: request reuse only after current contract equivalence is demonstrated.`.
- Judgment: When a patch constructs a three-way comparison for integer-constant trees, search the current GCC APIs for an equivalent helper and reuse it only after confirming that its operand and result contracts match; retain any distinct handling for nonconstant operands.
- Reviewer intent: Avoid duplicating standard integer-tree comparison logic when an equivalent maintained helper is available.
- Desired quality: Consistent integer-tree comparison semantics with caller-specific nonconstant handling preserved.
- Rationale: The diff adds a local routine that combines separate less-than and equality predicates into a three-way result while reserving a distinct result for nonconstant operands. The reviewer pointed to a possible existing comparator, but no supplied verification establishes that comparator's current availability or contract. Reuse is therefore conditional on a current-source contract check.
- Scope: GCC C++ code that combines integer-tree less-than and equality operations into a local three-way result while also handling operands that are not integer constants.
- Applies by paths: `gcc/tree-loop-group-tile.cc`, `gcc/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `INTEGER_CST`, `tree_int_cst_lt`, `tree_int_cst_equal`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every changed caller of the local comparison and record the possible operand kinds and meaning of each result, including the nonconstant result.
  - Search current GCC declarations and callers by both identifier and operation for an existing integer-tree comparator.
  - Compare the candidate helper's accepted operands and ordering result with the local less-than, equal, greater-than, and nonconstant paths.
  - If the contracts match, replace only the duplicate constant-ordering logic and retain a wrapper when callers still require separate nonconstant classification.
- Counterexamples:
  - Do not force reuse when no current helper can be found or its operand or result contract differs from the local operation.
  - A caller-specific nonconstant classification can justify retaining a wrapper even when its constant-only comparison delegates to an existing helper.
  - This lesson does not apply to non-integer trees or domain-specific orderings that are not conventional three-way comparisons.
- Taste dimensions: `reuse_existing_abstractions`, `local_consistency`
- Source intents: `hgcc:63074:15f23bef_4d49eec5`
- Related cards: `HG-EXP-0770F61793DFFE8E`, `HG-EXP-9DBF5B0072E40FA7`, `HG-EXP-CF98DD6B5F3859B0`, `HG-EXP-F65ED59027D9F208`

## `HG-EXP-630461CAF1F90965` - Resolve unused duplicate helper ownership

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `should-fix by use, removal, or demonstrated semantic distinction`.
- Judgment: A newly introduced helper should either serve a demonstrated distinct contract and caller or be removed; speculative future reuse does not justify an unused duplicate of an existing utility.
- Reviewer intent: Make the intended arithmetic dependency explicit and avoid maintaining a speculative duplicate interface.
- Desired quality: One authoritative helper per demonstrated semantic contract, with real callers and appropriate visibility.
- Rationale: Parallel helper implementations obscure which semantics and ownership are authoritative, while an unused interface expands maintenance surface without present value. Frozen current-source verification found no exact API hit, so it does not establish the current existence or absence of this particular duplicate-helper pattern.
- Scope: Changes that add an arithmetic utility beside an existing helper while nearby code continues to call the existing implementation.
- Applies by paths: `hcc1/*-utils.cc`, `hcc1/aremap-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `get_gcd`, `get_lcm`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Search all definitions and callers of the new and existing helpers, including the nearby utility that should expose the intended dependency.
  - Compare parameter types, edge-case behavior, overflow handling, and visibility to determine whether the implementations are genuinely equivalent.
  - If no distinct contract or caller exists, remove the duplicate and compile all affected translation units; otherwise add tests and documentation that demonstrate the distinction.
  - Check that a file-local helper is static and that a genuinely shared helper has a declared consumer and an appropriate header declaration.
- Counterexamples:
  - Both helpers have materially different numeric domains or error contracts, and each has real tested callers.
  - A compatibility wrapper is required at an external interface boundary and delegates to the single authoritative implementation.
- Taste dimensions: `reuse_existing_abstractions`, `ownership_clarity`, `local_consistency`
- Source intents: `hgcc-plugin:63087:720c1dce_051b151f`
- Related cards: `HG-EXP-87BFFE1CE331FFF8`, `HG-EXP-98C468EC439A9E8A`, `HG-EXP-CF98DD6B5F3859B0`, `HG-EXP-F65ED59027D9F208`

## `HG-EXP-64932F1C0EE9129C` - Share Equivalent CFG-Construction Helpers Across Valid Boundaries

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory maintainability suggestion conditioned on semantic equivalence and valid layering.`.
- Judgment: When separate passes contain semantically equivalent CFG-construction helpers, extract one implementation into the nearest dependency-safe common layer; keep them separate when their invariants or component constraints materially differ.
- Reviewer intent: Centralize truly equivalent CFG construction without violating component dependency boundaries.
- Desired quality: One maintainable implementation of shared block, edge, profile, and update behavior used consistently by all eligible passes.
- Rationale: Duplicated CFG manipulation can diverge in edge flags, profile handling, SSA maintenance, or later fixes. Current verification found no exact create_condition_edge hit; the available CFG sources establish relevant invariants but do not prove that two historical helpers are equivalent or identify the correct shared layer, so extraction remains conditional on direct comparison.
- Scope: CFG-construction helpers duplicated across plugin passes that may share a dependency-safe utility layer.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`
- Applies by keywords: `create_condition_edge`
- Applies by change_kinds: `interface`, `implementation`
- Checks:
  - Search all plugin components for the helper name and equivalent block-and-edge construction sequences, then enumerate every call site.
  - Compare candidate implementations statement by statement for block creation, edge direction and flags, profile counts, EH handling, iterator validity, and required SSA or CFG updates.
  - Map component dependencies and confirm that the proposed common layer is accessible to every caller without introducing a cycle or an invalid dependency direction.
  - After extraction, compare CFG dumps or checking-build results at representative call sites to verify unchanged structure and profile behavior.
  - If differences are intentional, retain separate helpers or expose the difference through an explicit parameter and documented contract.
- Counterexamples:
  - Two helpers look similar but enforce different edge flags, profile semantics, abnormal-edge handling, or SSA-update responsibilities.
  - Moving the helper would create an invalid dependency from a lower-level component to a pass-specific layer.
- Taste dimensions: `reuse_existing_abstractions`, `local_consistency`, `explicit_invariants`
- Source intents: `hgcc:60135:6afb6250_ae5aa0b6`
- Related cards: `HG-EXP-2142B705ED28C302`, `HG-EXP-98C468EC439A9E8A`, `HG-EXP-C59DBF8BEF1BEC7D`, `HG-EXP-CB5F44315D6B23C5`

## `HG-EXP-683FF191536F1154` - Share block ordering without erasing statement semantics

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Moderate refactoring request; the evidence does not establish it as a correctness-blocking requirement.`.
- Judgment: When a statement-order comparator shares only its basic-block ordering layer with neighboring comparators, route that layer through common logic while keeping statement-dominance, equality, and fallback behavior local and explicit.
- Reviewer intent: Reuse common basic-block ordering while keeping statement-level rules visible at the caller.
- Desired quality: One common block-order implementation with explicit comparator-specific behavior.
- Rationale: Duplicated basic-block ordering can drift, but a statement-order comparator may have additional semantics that do not belong in a general helper. The accepted follow-up implementation was not demonstrated, and frozen-source verification found no exact API hit, so this remains a narrow reuse smell rather than a mandatory architecture.
- Scope: Vector SLP statement-order comparators that share basic-block ordering but retain statement-specific ordering rules.
- Applies by paths: `gcc/tree-vect-isomorphic-branches-slp.cc`, `gcc/tree-vect-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `SSA`
- Applies by keywords: `qsort`
- Applies by change_kinds: `implementation`
- Checks:
  - Write a comparison table for different blocks, equal blocks, dominance in each direction, equal indices, and statement-level ties for the affected comparator.
  - Compare that table with the proposed shared helper and identify which rows are common and which require caller-specific handling.
  - Search the transferable source class for the same basic-block fallback and verify that each matching occurrence has the same ordering direction and equality contract.
  - Test representative pairs and triples for equality consistency, antisymmetry, and transitivity after the refactor.
- Counterexamples:
  - Two comparators that use opposite dominance directions must not share an unparameterized helper.
  - Statement ordering within one basic block is not interchangeable with ordering the blocks themselves.
  - Similar branch syntax does not justify reuse when one comparator treats equivalent statements as equal and another adds a tie-break.
- Taste dimensions: `explicit_invariants`, `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:63443:b5f0382e_d0d32400`
- Related cards: `HG-EXP-02CBF96190724B9E`, `HG-EXP-2958D5452105C28D`, `HG-EXP-7CF3DB7E13D07F9D`, `HG-EXP-EB155453B0A919DC`

## `HG-EXP-6D306BFC9CEFB77F` - Keep equivalent declaration builders at one maintenance point

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Non-blocking maintainability recommendation; explicit deferral is acceptable`.
- Judgment: When declaration builders are semantically equivalent and differ only at a vector or container boundary, adapt ownership or parameter shape so they share one implementation, or explicitly record why consolidation is deferred.
- Reviewer intent: Prevent semantically equivalent declaration-building implementations from drifting because their callers use different container representations.
- Desired quality: A consistent helper interface and one maintainable source of truth for declaration construction.
- Rationale: Duplicated builders can diverge in attributes, declaration flags, lifecycle handling, or ownership fixes even when their intended results are identical.
- Scope: GCC-plugin C++ utilities with duplicate function-declaration builders introduced to accommodate different vec ownership or parameter shapes. The frozen upstream search found no exact matching API, so no current upstream duplication is asserted.
- Applies by paths: `**/*-utils.cc`, `hcc1/lsm-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `vec`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Compare the builders side by side for declaration type, attributes, flags, lifecycle calls, ownership, and caller-visible results.
  - List every actual semantic difference; if only container representation differs, introduce an adapter or shared core and remove duplicate behavior.
  - Construct equivalent declarations through both entry points before consolidation and compare their types, flags, attributes, and registration effects.
  - If consolidation is deferred, verify that the recorded follow-up identifies the real ownership or lifecycle blocker and that the copies cannot silently diverge in the current change.
- Counterexamples:
  - Separate implementations are justified when garbage-collection ownership, lifecycle phase, or caller contracts differ materially and those differences are documented and tested.
  - Two public wrappers with different parameter shapes are not duplicate implementations when both delegate all declaration construction to one shared core.
- Taste dimensions: `local_consistency`, `ownership_clarity`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63087:780b4217_594e0c6a`
- Related cards: `HG-EXP-3ED87C1D8EB41B25`, `HG-EXP-B65DDA38F1F14C66`, `HG-EXP-C59DBF8BEF1BEC7D`, `HG-EXP-CB5F44315D6B23C5`

## `HG-EXP-6E50FE9ACD12A82F` - Factor a repeated destination guard around pointer-info alternatives

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Non-blocking refactoring nit; apply it only after confirming the common terms are equivalent and preserve branch-specific effects and diagnostic truthfulness.`.
- Judgment: When adjacent pointer-information alternatives repeat the same destination-SSA eligibility terms, evaluate those terms once outside the source-information branch; preserve branch-specific work and use diagnostic wording only where it truthfully describes the operation.
- Reviewer intent: Expose the destination-SSA eligibility condition once around two adjacent pointer-information paths while preserving what each path actually does and reports.
- Desired quality: A single shared destination gate with duplication and synthesis behavior, including their diagnostics, kept semantically accurate.
- Rationale: The two alternatives shared the same newly created SSA destination test but differed in whether pointer information was copied or constructed. Repeating the gate obscured that common boundary, while duplication-specific wording in the construction branch misdescribed that branch. The captured diff does not show the proposed result, and current-source verification found no exact match.
- Scope: Adjacent vectorizer pointer-information paths that repeat the same destination-SSA gate while differing on whether existing pointer information is copied or new information is constructed.
- Applies by paths: `gcc/tree-vect-*.cc`, `gcc/tree-vect-data-refs.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `SSA_NAME`, `DR_PTR_INFO`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare adjacent branch conditions and separate destination-eligibility terms repeated in both from the source-information term that distinguishes them.
  - Confirm that both paths operate on the same destination under the same repeated eligibility terms before forming one outer guard and an inner source-information branch.
  - Trace the source-information-present, source-information-absent, and unavailable-declaration paths through assertions and updates to ensure the restructuring does not broaden either operation.
  - Inspect each dump message at its actual branch location; if moving it to shared code, use wording true for both operations rather than claiming the message was already shared.
- Counterexamples:
  - The paths update different destinations or intentionally have different eligibility, failure, or short-circuit behavior.
  - Hoisting the apparent common terms would change evaluation order, assertion reachability, or a branch-specific side effect.
  - A diagnostic that truthfully applies to only one operation should remain branch-local; a common eligibility guard does not make the output common.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:62809:9e54c91f_b1861cec`
- Related cards: `HG-EXP-02CBF96190724B9E`, `HG-EXP-2958D5452105C28D`

## `HG-EXP-6EE07E3C7E0759E7` - Unify repeated declaration-name matching semantics

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `required robustness refactoring when the diff repeats the same nontrivial matching policy; advisory for a single simple comparison`.
- Judgment: When the same declaration set is repeatedly matched by exact names and prefixes, use one local helper that defines null handling and exact-versus-prefix semantics instead of duplicating raw \`strcmp\` and fixed-length expressions.
- Reviewer intent: Give repeated declaration-name checks one implementation of null handling and exact-versus-prefix semantics.
- Desired quality: Uniform, auditable name matching without duplicated comparison details.
- Rationale: Repeated full-name and prefix expressions can drift in length handling, null handling, and the meaning of a successful comparison. The frozen current-source token hits do not demonstrate the repeated patch shape or an existing suitable helper, so this judgment is limited to diffs that actually duplicate the same matching policy.
- Scope: Repeated exact and prefix comparisons of GCC declaration identifiers within one compiler or plugin implementation area.
- Applies by paths: `hccx/elunswitch.cc`, `hccx/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `DECL_NAME`, `IDENTIFIER_POINTER`, `strcmp`
- Applies by change_kinds: `implementation`
- Checks:
  - Search the diff and nearby implementation for repeated exact-name or prefix comparisons over the same declaration class.
  - Compare each occurrence's null behavior, prefix length, termination assumptions, and expected match result before consolidating it.
  - Verify that the helper visibly distinguishes exact matching from prefix matching and test exact hits, prefix hits, near-collisions, and absent names.
  - Keep a file-local helper private and confirm that every duplicated occurrence is migrated consistently.
- Counterexamples:
  - A single straightforward comparison does not justify introducing a helper solely for abstraction's sake.
  - Checks with intentionally different normalization or prefix semantics should not be forced into one helper.
  - Textual matching must not replace semantic identity when two declarations can share or synthesize the same spelling.
- Taste dimensions: `reuse_existing_abstractions`, `local_consistency`, `test_oracle_quality`
- Source intents: `hgcc-plugin:63272:1b1872b1_8f71427d`
- Related cards: `HG-EXP-48BEA1A67458C5E1`

## `HG-EXP-6F3B254EDC0DB35F` - Remove dormant transformation helpers with latent assumptions

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Require a demonstrated use and contract; when none exists, deletion is preferred to preserving or defensively extending dormant code.`.
- Judgment: Treat an uncalled transformation helper containing unchecked CFG assumptions as dormant risk: demonstrate a real activation path and its contract, or remove the helper.
- Reviewer intent: Avoid retaining an unused transformation path whose unchecked structural assumptions could become a future correctness hazard.
- Desired quality: Compiler code with demonstrated activation paths and no purposeless dormant transformations carrying fragile contracts.
- Rationale: Dead transformation code adds maintenance surface without current benefit, and a later caller may mistake its unchecked assumptions for validated behavior. Adding defensive machinery to a helper with no demonstrated purpose can entrench that risk instead of eliminating it.
- Scope: Newly added or retained loop-transformation helpers with no verified callers and at least one unchecked singleton-predecessor query. Current-source evidence confirms the query API but neither locates the historical helper nor proves that any current helper is unused.
- Applies by paths: `gcc/tree-loop-distribution.cc`, `**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`
- Applies by keywords: `single_pred`
- Applies by change_kinds: `implementation`
- Checks:
  - Search for direct calls, address-taken uses, callback-table entries, pass registrations, generated references, and macro-mediated uses of the helper.
  - Determine whether linkage permits consumers outside the searched translation unit before declaring the helper unused.
  - If the helper is retained, identify and enforce every structural precondition at each activation path.
  - Remove the helper when no consumer or near-term in-scope purpose is demonstrated, then build and run the focused tests to confirm that no registration or indirect use was missed.
- Counterexamples:
  - A helper referenced through a callback table, generated registration, or address-taken function pointer is not unused merely because there is no textual direct call.
  - A shared helper with documented callers in other translation units requires interface review rather than file-local deletion.
  - A helper introduced in an explicitly reviewed atomic patch series may have a demonstrated activation path in the same submitted series.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:62809:0116596b_4c48cf3d`
- Related cards: `HG-EXP-97D57BB733C26ED8`, `HG-EXP-B6F8C131561863E0`

## `HG-EXP-703AE1E2DA071FDB` - Remove templates caused only by duplicated record layouts

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Actionable design recommendation rather than a demonstrated correctness defect.`.
- Judgment: If a helper is generic only because two pass-local records duplicate the same conceptual payload, consolidate that payload into a shared representation and make the helper operate on it directly.
- Reviewer intent: Replace accidental genericity with a direct shared model for one conceptual payload.
- Desired quality: A coherent single source of truth with simpler helpers and less layout drift.
- Rationale: A template that merely bridges duplicated field layouts advertises flexibility the algorithm does not have, while allowing the records and their copy logic to drift independently.
- Scope: Pass-local copy helpers made generic solely to accommodate duplicate metadata records. Verification found no exact upstream helper hit, and the available authoritative page establishes only the surrounding pass architecture.
- Applies by paths: `gcc/ipa-*.cc`, `gcc/ipa-branch-outline.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `template`
- Applies by change_kinds: `implementation`
- Checks:
  - List every instantiated operand type and every field or operation used by the helper; determine whether the algorithm and payload semantics are actually identical.
  - Compare the duplicated record layouts, ownership, and lifetime; extract only the genuinely common payload into one shared representation.
  - Remove the accidental template, compile every former call site, and run focused pass tests that exercise copying in both owning contexts.
- Counterexamples:
  - A template supporting genuinely different representations, operations, or policies is not accidental genericity.
  - Structurally similar records with different ownership, normalization, or lifetime should not be unified solely to remove template syntax.
- Taste dimensions: `reuse_existing_abstractions`, `local_consistency`
- Source intents: `hgcc:59464:67860e96_786d9381`
- Related cards: `HG-EXP-E929C0567DFE3D7C`, `HG-EXP-EB5897DEF6EB96D6`

## `HG-EXP-703B11B6F2433781` - Derive vector modes through target-aware APIs

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Substantive portability and maintainability recommendation; the precise scalar-mode source remained unresolved.`.
- Judgment: When vectorizer code knows the scalar element mode and lane count, prefer the canonical vector-mode query over a fixed enumeration of concrete modes unless ABI or instruction semantics require a specific mode.
- Reviewer intent: Avoid encoding a target's vector-mode inventory in vectorizer control flow when the scalar element mode and lane count already describe the requested mode.
- Desired quality: Target-independent mode construction that stays aligned with GCC's canonical target and machine-mode knowledge.
- Rationale: A fixed mode table duplicates target knowledge, requires scattered availability guards, and can omit supported combinations. The frozen current-source retrieval found only unrelated group_size uses for this candidate, not mode_for_vector or the historical SLP construction, so the API-specific recommendation remains supported primarily by the historical intent and subsystem-level sources.
- Scope: SLP vectorizer code deriving an internal vector mode from a known scalar mode and group size, with no independently mandated concrete mode.
- Applies by paths: `gcc/tree-vect-*.cc`, `gcc/tree-vect-slp.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`, `TARGET`
- Applies by keywords: `mode_for_vector`, `group_size`, `V2SImode`, `V4SImode`, `V8SImode`, `V16SImode`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the scalar element mode and lane count already available at the construction site.
  - Search the changed code for chains or tables that enumerate concrete vector modes or conditionally compile individual mode constants.
  - Verify that the canonical query represents the same semantic mode on each relevant target and does not silently alter the element type.
  - Check whether an ABI rule or instruction contract genuinely requires a concrete mode before replacing the enumeration.
- Counterexamples:
  - An ABI or instruction pattern mandates one concrete vector mode independently of the available lane-count information.
  - The values being selected are semantic categories rather than machine modes, so a vector-mode query would not represent the decision.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`, `target_portability`
- Source intents: `hgcc:60895:9f4cad8e_fefb309f`
- Related cards: `HG-EXP-04C44990BCB467FC`, `HG-EXP-22542A049EFE4684`

## `HG-EXP-74FFDF54549B11C2` - Encapsulate cohesive pass state in an execution object

- Lifecycle: `active`; kind: `heuristic`; generality: `gcc_domain`; enforcement: `Cleanup at the pass boundary is required by the source review; the execution-object form is preferred, with alternatives acceptable when they provide equivalent ownership clarity and cover every exit.`.
- Judgment: When several mutable containers and their helper operations belong to one pass execution, prefer an execution-local owner over file-scope state plus manual finalization; accept another design when it demonstrates equally clear ownership and cleanup.
- Reviewer intent: Make ownership and cleanup evident by co-locating invocation-local pass containers with the transformation operations that use them.
- Desired quality: A visible ownership boundary for mutable pass state, deterministic cleanup on every exit, and cohesion between the state and its operations.
- Rationale: The review directly required file-scope hash containers to be released when the pass ends and proposed an object constructed at the execution boundary as the preferred organization. That design can expose ownership and align cleanup with object lifetime when the state is truly invocation-local. The supplied diff still shows file-scope state, and the reported later encapsulation does not establish the final implementation or exact lifetime.
- Scope: GCC-style C++ passes with several mutable containers and related transformation helpers that appear to form one execution-local unit.
- Applies by paths: `hcc1/ipa-array-remap.cc`, `**/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`, `LOOP`
- Applies by keywords: `execute`
- Applies by change_kinds: `implementation`
- Checks:
  - List the mutable file-scope containers and related helpers changed by the pass, then trace their uses to determine whether they are confined to one execution.
  - Trace initialization and cleanup through successful completion, early returns, and failure paths.
  - Check whether an execution-local owner would match the required lifetime without shortening state needed across executions or broadening ownership.
  - If file-scope state and manual finalization remain, inspect every exit and subsequent invocation for retained storage or stale state.
- Counterexamples:
  - An immutable lookup table or stateless helper does not require an execution object.
  - An intentional cross-execution cache needs explicit cache ownership and invalidation rather than an invocation-local lifetime.
  - State whose actual lifetime is one loop or the entire compiler process should use that lifetime instead of being forced into a pass-execution owner.
- Taste dimensions: `ownership_clarity`, `cohesive_design`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63087:c9d82ff4_bce457b3`
- Related cards: `HG-EXP-1CF00CD9E655F017`, `HG-EXP-BA0E5CD5BD746385`, `HG-EXP-EC77FCC248EE56BC`, `HG-EXP-F2B00E6EE3EA8F31`

## `HG-EXP-751554A57F72A9B7` - Use semantic operand equivalence for hoisting matchers

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Raise as a targeted API and correctness question; require the ad hoc comparison to be justified, and block only when its contract can omit or misclassify relevant operands.`.
- Judgment: Before common-expression hoisting, compare GIMPLE RHS trees with the established operand-equivalence abstraction when the contract is semantic equality; do not infer equality solely from selected child-node addresses.
- Reviewer intent: Challenge ad hoc child-node identity comparisons when a hoisting decision actually requires expression equivalence, and prefer the established comparison abstraction when its contract matches.
- Desired quality: Reliable, idiomatic expression matching that does not conflate incidental tree sharing with semantic equality.
- Rationale: Equivalent expressions need not share child-node addresses, while comparisons of selected children can omit relevant operands. A canonical helper can encode the intended comparison and reduce coupling to tree representation. No exact current-source API hit was found, so the existence and contract of a suitable current helper must be re-established during review.
- Scope: Loop-hoisting matchers that compare two GIMPLE array-reference right-hand-side trees to decide whether they represent a common expression.
- Applies by paths: `gcc/tree-ssa-loop-*.cc`, `gcc/tree-ssa-loop-manip.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `ARRAY_REF`, `TREE_OPERAND`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Write down whether the matcher requires exact node identity, structural equality, or semantic operand equivalence before assessing its comparisons.
  - Search the touched subsystem by both symbol and operation for existing tree or operand equivalence helpers, then compare the helper's documented contract with the ad hoc checks.
  - Exercise a case with separately built but equivalent RHS trees and a case where trees share selected children but differ in another operand; verify acceptance and rejection respectively.
  - Audit hoist safety separately for side effects, volatile accesses, trapping, aliasing, and control dependence; equivalence alone is not a legality proof.
- Counterexamples:
  - Keep an identity comparison when the contract genuinely requires the exact same tree node rather than equivalent operands.
  - Do not hoist an expression merely because it is equivalent when either occurrence has unsafe effects, volatile behavior, trapping, or different control dependence.
- Taste dimensions: `reuse_existing_abstractions`, `semantic_matching`
- Source intents: `hgcc:63979:0f977291_4514bcae`
- Related cards: `HG-EXP-CB5F44315D6B23C5`, `HG-EXP-CF72D350E0DA0D77`, `HG-EXP-EB3290B46B0F53A9`

## `HG-EXP-761AA68708B2CDCE` - Check helper preconditions before replacing graph rebuild logic

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `review_question`.
- Judgment: Prefer a canonical call-graph rebuild helper only when the target node satisfies its documented preconditions; retain focused custom reconstruction when the helper would assert or encode different semantics.
- Reviewer intent: Reuse canonical call-graph reconstruction only when its state assumptions match the node being transformed.
- Desired quality: Call-graph rebuilding that avoids duplicate logic without violating helper assertions or transformation semantics.
- Rationale: Existing helpers can reduce duplicate reconstruction logic, but substituting one mechanically can turn an unusual inlined-node state into an assertion failure or rebuild the wrong graph relationships. The cited current evidence establishes call-graph and loop APIs but does not verify rebuild_edges or its inlined_to precondition, so both must be inspected at the review base.
- Scope: IPA pruning changes that reconstruct call-graph edges for an inlined node and consider replacing custom logic with a standard rebuild helper.
- Applies by paths: `gcc/ipa*.cc`, `gcc/ipa-branch-outline.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `IPA`, `LOOP`
- Applies by keywords: `cgraph_edge`, `rebuild_edges`, `inlined_to`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the current canonical helper's declaration and definition and list each assertion and documented state precondition.
  - At the proposed call site, prove the target node's inlining, ownership, and graph state against every listed precondition.
  - If the helper is used, exercise an inlined pruning case under checking and compare the resulting caller, callee, and edge relationships with the required postcondition.
  - If custom reconstruction remains, compare its resulting edge set with the canonical behavior where their valid domains overlap and document why the exceptional state differs.
- Counterexamples:
  - The node satisfies every current helper precondition and needs the same postcondition; retaining a manual rebuild would duplicate established logic.
  - The target node is still marked as inlined and the canonical helper rejects that state; reuse is not justified merely because the operations have similar names.
- Taste dimensions: `reuse_existing_abstractions`, `explicit_invariants`
- Source intents: `hgcc:59464:d46f7d30_27f54ce8`
- Related cards: `HG-EXP-4E936D336403B7D0`, `HG-EXP-54DBE0414B8B6164`, `HG-EXP-87FE39DF631460D7`

## `HG-EXP-769E78D08302251B` - Keep Deferred Effective-Target Cleanup Provisional

- Lifecycle: `active`; kind: `review_question`; generality: `subsystem`; enforcement: `conditional cleanup; deferral permitted but not completion`.
- Judgment: If a complete consumer inventory shows an effective-target predicate is unused, removal is the clean endpoint; when removal is deferred, keep the cleanup judgment provisional until a later diff demonstrates it.
- Reviewer intent: Determine whether a target-selection probe still has consumers and distinguish permitted deferral from demonstrated removal.
- Desired quality: No misleading dead target probe and no review record that treats promised cleanup as completed evidence.
- Rationale: An unused target probe looks like a supported testsuite interface and can mislead future maintainers. Schedule pressure may justify deferral, but a promise is not evidence of deletion. The frozen source search found no exact hit and therefore neither confirms a live consumer nor proves the follow-up removal.
- Scope: Conditional cleanup of GCC testsuite effective-target predicates after consumer inventory. Historical evidence allowed deferral but did not show the deletion, and current evidence provides no exact predicate hit.
- Applies by paths: `gcc/testsuite/lib/target-supports.exp`, `gcc/testsuite/lib/*.exp`
- Applies by languages: `text`
- Applies by ir: `TARGET`, `TESTSUITE`
- Applies by keywords: `dg-require-effective-target`
- Applies by change_kinds: `implementation`, `interface`, `test`
- Checks:
  - Search all in-scope testsuites for direct, aliased, and generated references to the predicate and require a documented zero-consumer result before deletion.
  - Inspect the cleanup diff and verify that it removes the complete unused procedure and any stale comments without deleting shared support used by another predicate.
  - If cleanup is deferred, leave it unresolved or separately tracked and require a later patch diff before recording completion.
  - After deletion, run the relevant target-selection tests and check for changes in unsupported or unexpectedly executed cases.
- Counterexamples:
  - A companion testsuite or alias still consumes the predicate, so deletion would break test selection and the consumer must instead be migrated.
  - The predicate name is constructed dynamically, making a plain textual zero-hit search insufficient proof that it is unused.
- Taste dimensions: `complete_migrations`, `reuse_existing_abstractions`
- Source intents: `hgcc:64039:6e1cd51d_df6969c1`
- Related cards: `HG-EXP-E404C46BA97BC0D5`

## `HG-EXP-7708A4EF39DC56DE` - Name preparatory passes for owned responsibility

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory design-naming preference with flexibility over the exact replacement.`.
- Judgment: Name a preparatory optimization pass and its files for the responsibility the component owns and its relationship to the downstream operation; do not make an incidental size filter or transient heuristic the pass's identity unless that boundary is enforced as part of its contract.
- Reviewer intent: Make pass and file names communicate the component's stable responsibility and its relationship to the downstream optimization that owns the final decision.
- Desired quality: Short, descriptive, convention-aligned names that remain accurate when incidental heuristics change.
- Rationale: Encoding a candidate filter in a stable name can misstate decision ownership and couple the component's identity to a tunable heuristic. Authoritative evidence says GCC pass names should be short, lowercase, descriptive, and consistent with surrounding code. Current-source verification found no exact pass hit, so the ownership relationship remains historical and the card stays confined to an analogous plugin role.
- Scope: New or renamed plugin loop passes that prepare candidates for a downstream complete-unroll decision rather than owning that final decision themselves.
- Applies by paths: `hcc1/include/tree-small-loop-precunroll.h`, `hcc1/include/*.h`, `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `cunroll`, `preunroll`
- Applies by change_kinds: `rename`, `new_file`, `interface`
- Checks:
  - Inspect the pass gate, execute method, candidate filters, registration, and downstream consumers to identify which decision the component actually owns.
  - Classify each size or profitability condition as an enforced contract boundary or a replaceable heuristic, and reject names built around the latter.
  - Compare the proposed pass and file names with adjacent pass conventions, then search every declaration, registration, dump name, and reference to verify a complete and internally consistent rename.
- Counterexamples:
  - A size-qualified name is appropriate when the component's supported domain is permanently and explicitly restricted to that size class.
  - Preserve an externally stable name when compatibility requirements outweigh a cosmetic rename and its existing meaning is not misleading.
- Taste dimensions: `ownership_clarity`
- Source intents: `hgcc-plugin:63219:ac472b7c_1641fe55`

## `HG-EXP-790E5A99F8B0365F` - Reuse an established SSA value directly

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Localized clarity and simplification recommendation with no alleged semantic change.`.
- Judgment: When an input SSA name is proven to be the result being recorded, use that name directly rather than re-reading the left-hand side of its defining assignment.
- Reviewer intent: Keep SSA data flow explicit by reusing a value whose identity is already established instead of recovering the same value through its defining statement.
- Desired quality: Direct, transparent SSA data flow without redundant derivation or misleadingly distinct expressions.
- Rationale: An already-held SSA name expresses value identity directly. Recovering the defining assignment's left-hand side adds an accessor and may suggest that two equal expressions have different roles. Frozen-source evidence confirms current use of SSA_NAME_DEF_STMT but does not show the same collection pattern or prove identity at a new site, so equivalence must be established locally.
- Scope: SSA factor or dependency collection in which an available SSA name and a defining-assignment result appear interchangeable; excludes sites without a local identity proof.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-tensor-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `SSA_NAME_DEF_STMT`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the value from the helper input to the defining assignment and verify SSA identity, not merely type or algebraic equivalence.
  - Compare the direct value with the accessor-derived value and confirm that no conversion, component selection, or alternate definition is discarded.
  - Build with checking enabled and run the affected tree-SSA tests; compare dumps to confirm that only redundant value recovery changed.
- Counterexamples:
  - The input is not guaranteed to be the result of the inspected defining statement.
  - The accessor intentionally selects or validates a value that is not identical to the available SSA name.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:59832:bde943c7_8ef3e63c`
- Related cards: `HG-EXP-4B42A74442860DED`, `HG-EXP-900FFED397435D63`, `HG-EXP-AB528700F680487E`, `HG-EXP-B3E68FD6E296CC47`

## `HG-EXP-7945D4E14B88D7C6` - Prefer the existing GIMPLE loop-size estimator for equivalent counts

- Lifecycle: `active`; kind: `heuristic`; generality: `subsystem`; enforcement: `Advisory maintainability request: prefer the established helper when equivalence is evident, but do not block a demonstrably different metric merely because it is local.`.
- Judgment: When a new GIMPLE helper walks a loop body and sums \`estimate_num_insns\` with \`eni_size_weights\`, prefer \`tree_num_loop_insns\` if it represents the same count.
- Reviewer intent: Reduce duplicate GIMPLE loop-size accounting by using the established estimator when it computes the required metric.
- Desired quality: Concise, maintainable loop-size estimation without redundant traversal and accounting code.
- Rationale: The supplied GCC records describe \`tree_num_loop_insns\` as a weighted GIMPLE loop instruction estimator and show it used with size weights. Reusing it can eliminate a local reconstruction of the same accounting, but the evidence does not establish equivalence for different statement subsets or weight models.
- Scope: GIMPLE loop-optimization diffs that add an all-statements, size-weighted instruction-count traversal.
- Applies by paths: `**/*loop*.cc`, `hcc1/tree-small-loop-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `tree_num_loop_insns`, `get_loop_body`, `estimate_num_insns`, `eni_size_weights`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify any added \`get_loop_body\` and \`estimate_num_insns\` traversal, then compare its loop, statement coverage, and weight object with \`tree_num_loop_insns\`.
  - If the metrics match, verify that the diff calls the established helper and removes the redundant local wrapper and body-management code.
  - If the local estimator remains, identify the specific metric difference before recommending replacement.
- Counterexamples:
  - Keep a local estimator when it intentionally counts a transformation-specific statement subset or uses a weight model not provided by the established helper.
  - For an RTL estimate, compare against the RTL estimator rather than applying the GIMPLE helper.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63219:815965b2_00989bb9`
- Related cards: `HG-EXP-4D73A042BEFAB1E7`, `HG-EXP-CF72D350E0DA0D77`

## `HG-EXP-7BD7E184C3934012` - Keep canonical data-reference objects instead of partial snapshots

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `optional design suggestion`.
- Judgment: When an auxiliary record needs only unchanged data-reference metadata and the canonical object outlives every use, retain a reference to that object instead of manually copying selected fields.
- Reviewer intent: Avoid auxiliary structures that duplicate an unchanged subset of metadata already available through a live canonical data-reference object.
- Desired quality: One authoritative representation of analysis metadata, with explicit lifetime and ownership boundaries.
- Rationale: A partial copy must be synchronized with the canonical representation and can silently omit fields as analysis requirements evolve. Current source demonstrates direct use and propagation of \`data_reference_p\` in loop analysis, but those excerpts do not prove lifetime safety for every auxiliary record; the choice therefore remains conditional on a local lifetime trace.
- Scope: Loop-analysis helpers that retain unchanged base, initialization, offset, or step information from an existing data-reference object.
- Applies by paths: `hcc1/tree-loop-type-promotion.cc`, `hcc1/tree-loop-*.cc`, `gcc/gimple-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `data_reference`, `data_reference_p`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare every field in the proposed auxiliary record with the canonical data-reference object and classify it as copied unchanged, derived, deliberately frozen, or independently owned.
  - Trace the canonical object's creation, destruction, and all auxiliary uses; retain it directly only when its lifetime covers every consumer.
  - Check whether any consumer mutates the copied metadata independently or requires a historical snapshot; if so, document that semantic boundary instead of replacing the copy.
  - After removing redundant fields, build and run the affected loop-analysis tests and verify that ownership and destruction behavior are unchanged.
- Counterexamples:
  - The auxiliary record intentionally freezes metadata before the canonical analysis object is mutated.
  - The canonical object is destroyed before a deferred consumer uses the auxiliary record.
  - The auxiliary representation has independent ownership, serialization, or layout requirements rather than merely mirroring selected fields.
- Taste dimensions: `local_consistency`, `ownership_clarity`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63331:6f532d69_ee0cecd6`
- Related cards: `HG-EXP-421690FE6E065785`, `HG-EXP-833EF49BF223B6F6`, `HG-EXP-86CA5D291138F79C`, `HG-EXP-C5DD6F13DB396BB3`, `HG-EXP-FE270D9B148A7C16`

## `HG-EXP-7CF3DB7E13D07F9D` - Reuse the established ordering definition

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Maintainability and algorithm-simplification recommendation after semantic equivalence is checked.`.
- Judgment: When an existing comparator accepts the actual element type and defines the required order, invoke it through an available sorting primitive instead of duplicating the order in hand-written nested loops.
- Reviewer intent: Avoid maintaining a second ordering policy when a compatible comparator and sorting primitive already express the required order.
- Desired quality: One reusable ordering definition with less algorithmic code and lower divergence risk.
- Rationale: Two implementations of the same order can diverge on direction, ties, or later field changes, while a manual quadratic loop adds code and scaling cost. The verification set contains no exact current-source API match, so comparator compatibility and the available sorting operation must be established from the current diff and declarations.
- Scope: Runtime-sized plugin report collections with both a hand-written sort and a compatible existing comparator.
- Applies by paths: `hcc1/passes-plugin-utils.cc`, `hcc1/*plugin*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `qsort`
- Applies by change_kinds: `implementation`
- Checks:
  - Search the translation unit for existing comparators and determine whether one is unused or duplicates the predicates in the manual loop.
  - Compare ordering direction, tie behavior, element indirection, and comparator signature between the existing comparator and the hand-written sort.
  - Verify that the selected sorting primitive accepts the runtime-sized collection and its exact element type.
  - Replace the duplicate loop and test already-sorted, reverse-sorted, duplicate-key, and equal-key inputs against the required output order.
- Counterexamples:
  - Keep or select a different algorithm when stable ordering, partial selection, or deliberate per-swap side effects are required.
  - Do not reuse a comparator whose element type, null handling, or tie semantics differ from the actual collection contract.
- Taste dimensions: `reuse_existing_abstractions`, `local_consistency`
- Source intents: `hgcc-plugin:64139:28914bca_562f9b9c`
- Related cards: `HG-EXP-02CBF96190724B9E`, `HG-EXP-2958D5452105C28D`, `HG-EXP-2D8A833A3D0398A6`, `HG-EXP-683FF191536F1154`

## `HG-EXP-7F2CFA93ECF4AEB8` - Reuse the predefined generic pointer node only on an exact type match

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required in the evidenced review; elsewhere require the substitution only after exact type equivalence is demonstrated.`.
- Judgment: When the required tree type is exactly the canonical unqualified, default-address-space generic void pointer, reuse ptr_type_node instead of rebuilding it with build_pointer_type and void_type_node.
- Reviewer intent: Make reviewers compare a constructed GCC tree type with available predefined nodes and prefer the predefined node only when every relevant type property matches.
- Desired quality: Canonical GCC type construction that is concise, locally consistent, and explicit about intended pointer semantics.
- Rationale: Reusing the predefined node removes a redundant type lookup and communicates the intended type directly. Frozen current source contains both ptr_type_node and construction APIs, including mode-specific void-pointer construction, so it confirms the APIs and the need for a semantic boundary but does not justify replacing every constructed void pointer.
- Scope: Tree-building code in C++ GCC plugins that requires the default generic void-pointer node during GIMPLE or SSA construction.
- Applies by paths: `hcc1/**/*.cc`, `hcc1/tree-loop-strip-mining.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `build_pointer_type`, `void_type_node`, `ptr_type_node`
- Applies by change_kinds: `implementation`
- Checks:
  - Resolve the pointee, qualifiers, address space, machine mode, and canonical identity required at the construction site.
  - Find constructions of build_pointer_type with void_type_node in the changed code and verify that substituting ptr_type_node preserves every required type property.
  - Build with checking enabled or inspect the relevant IR dump to confirm that the resulting tree type remains unchanged.
- Counterexamples:
  - A qualified, mode-specific, non-default-address-space, or non-void pointer requires the appropriate construction API.
  - A distinct pointer variant is intentionally required even though its unqualified pointee is void.
- Taste dimensions: `reuse_existing_abstractions`, `local_consistency`
- Source intents: `hgcc-plugin:64799:4576ac61_845a555f`
- Related cards: `HG-EXP-421690FE6E065785`, `HG-EXP-57283B5D2907B425`, `HG-EXP-EB3290B46B0F53A9`

## `HG-EXP-833EF49BF223B6F6` - Question a companion width record beside a data reference

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Strong design recommendation once equivalent width derivation is demonstrated; otherwise retain it as a review question.`.
- Judgment: In a loop transformation that retains data references, treat a companion record's type-width field as questionable only after the diff demonstrates that the same width can be derived from the corresponding referenced tree.
- Reviewer intent: Avoid an extra custom record for memory-reference type width when the reviewed code can derive that width from the corresponding data reference.
- Desired quality: Readable loop-transformation state in which a type width is stored only when it adds information not available from the corresponding data reference.
- Rationale: The source supports a concrete readability objection to a custom record carrying a bit width alongside memory accesses and identifies a derivation from the data reference's tree type. It does not establish that statement fields are likewise derivable, that every custom record is redundant, or that synchronization, lifetime, or performance failures occurred.
- Scope: Loop-transformation implementation patches that add a companion record for a memory statement and a bit width while also retaining a corresponding GCC data-reference object.
- Applies by paths: `hcc1/tree-loop-type-promotion.cc`, `**/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `data_reference_p`
- Applies by change_kinds: `implementation`
- Checks:
  - For each companion-record entry added by the diff, identify the data-reference entry for the same memory access; if that correspondence is not shown, do not assume redundancy.
  - At every use of the stored width, compare its meaning with the width obtainable from the referenced tree's type and confirm that they represent the same fact.
  - If the widths are equivalent, review whether the width field or companion record can be removed; assess the statement association and every other field separately.
- Counterexamples:
  - The patch does not retain a data reference corresponding to the memory statement where the width is needed.
  - The stored integer represents a different width from the width of the referenced tree's type.
  - Other fields or ordering in the companion record have an independently demonstrated purpose; this lesson supports questioning only the derivable width, not rejecting the entire representation.
- Taste dimensions: `readability`, `representation_minimality`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63331:3cd9dc76_961d4a93`
- Related cards: `HG-EXP-13D092EEB3F7EC73`, `HG-EXP-421690FE6E065785`, `HG-EXP-7BD7E184C3934012`, `HG-EXP-7BD99ED389ACBFB9`, `HG-EXP-C5DD6F13DB396BB3`, `HG-EXP-F280CBD5B7F4D4D3`, `HG-EXP-FE270D9B148A7C16`

## `HG-EXP-86CA5D291138F79C` - Discover Each Allocated Data Reference Once

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required only after confirming that discovery allocates distinct descriptors within the same analysis context.`.
- Judgment: When data-reference discovery allocates a fresh descriptor for a statement, invoke it once per analysis context and reuse that descriptor rather than treating repeated discovery calls as identity-preserving lookups.
- Reviewer intent: Avoid repeated discovery allocations and preserve descriptor identity throughout a single analysis context.
- Desired quality: One stable data-reference descriptor per statement and analysis context, reused by all later transformation stages.
- Rationale: Repeated allocation for the same statement wastes analysis work and makes pointer-identity assumptions unsafe. Current source shows data_reference_p descriptors being passed through vectors, but it does not establish the allocation or interning behavior of the historical discovery API, so reviewers must verify that contract before enforcing reuse.
- Scope: GIMPLE loop analyses that discover data_reference_p objects and revisit the same statements during later transformation phases.
- Applies by paths: `hcc1/tree-loop-type-promotion.cc`, `**/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `data_reference_p`, `data_refs`, `datarefs`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the discovery API implementation or ownership contract and determine whether each call allocates, interns, borrows, or recomputes a descriptor.
  - Map every discovery call by source statement and analysis context; flag repeated allocating calls for the same statement.
  - Verify that later phases receive the collected descriptor directly or look it up from the single collected set using a stable statement key.
  - Instrument descriptor creation counts or addresses on a multi-loop test and confirm that one analysis context does not create duplicate descriptors for the same statement.
- Counterexamples:
  - The API explicitly interns descriptors and guarantees that repeated calls return the same owned object without repeating analysis.
  - Separate loop nests or changed analysis contexts require independent descriptor snapshots for the same statement.
  - The returned reference is borrowed from a canonical table whose lifetime and identity are managed elsewhere.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63331:f96c17bc_1435397f`
- Related cards: `HG-EXP-1D703336456ADD64`, `HG-EXP-7BD7E184C3934012`, `HG-EXP-C5DD6F13DB396BB3`, `HG-EXP-D80D505856E9F6DC`, `HG-EXP-F158C3EC2B0B9134`

## `HG-EXP-878A98B412159443` - Prefer direct checked retrieval only when the helper contract is redundant

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Conditional refactoring recommendation; do not require the direct form without demonstrated caller-visible equivalence.`.
- Judgment: When a caller needs only a basic block's final statement if it has the expected condition type, consider direct retrieval followed by a checked cast, but only after confirming that the specialized helper adds no caller-required behavior.
- Reviewer intent: Keep a use site coupled to the smallest operation that expresses its actual final-statement and type-checking need.
- Desired quality: Locally comprehensible GIMPLE code without discarding behavior that belongs to a helper's contract.
- Rationale: The review proposed making final-statement retrieval and the condition-type check visible at the use site to avoid an additional helper dependency. The supplied diff still uses the helper; an acknowledgment that the change was made does not verify its implementation. Current-source records show analogous checked-cast patterns but do not establish the reviewed helper's complete contract or equivalence to the proposed direct form. The preference must therefore remain conditional and case-specific.
- Scope: GIMPLE CFG use sites considering replacement of a specialized final-condition helper with direct final-statement retrieval and a checked type test.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-loop-manip.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `LOOP`
- Applies by keywords: `last_stmt_cond_p`, `last_stmt`, `safe_dyn_cast`, `gcond`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect how the caller uses the helper result and determine whether it needs only final-statement retrieval and a condition-type check.
  - Read the helper's complete implementation in the reviewed revision and enumerate its validation, normalization, failure convention, and side effects.
  - Compare the helper and proposed direct form for matching, nonmatching, and absent final statements where applicable.
  - If the helper would be removed rather than bypassed at one site, inspect all callers and verify that no shared contract would be lost.
- Counterexamples:
  - A helper that performs required CFG validation, statement filtering, normalization, or side effects is not equivalent to direct retrieval and a cast.
  - A shared helper that deliberately centralizes a meaningful contract should not be bypassed merely because its primitive operations can be written inline.
  - Repeating nontrivial direct handling at several sites can increase coupling rather than reduce it.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc:63979:b95d644e_a2763eeb`
- Related cards: `HG-EXP-322D3D280EEFD444`, `HG-EXP-AB528700F680487E`, `HG-EXP-B841857CE644E18F`, `HG-EXP-B9CCD13D76D84057`, `HG-EXP-C7A374440CF46D5B`, `HG-EXP-E21AFF7424B4068C`

## `HG-EXP-87BFFE1CE331FFF8` - Parameterize suffix-only generated-name predicates

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `advisory after structural equivalence is demonstrated`.
- Judgment: When several generated-name predicates repeat validation, name extraction, separator construction, and matching logic while differing only in suffix text, centralize the shared behavior behind a suffix argument.
- Reviewer intent: Give generated-name recognition one validation and matching policy when predicates vary only by suffix.
- Desired quality: Maintainable, locally consistent recognition of compiler-generated names.
- Rationale: Copied recognition logic can drift when validation, separator rules, or name extraction changes. The available snapshot did not show the reported consolidation, and current upstream verification found no exact implementation hit, so equivalence must be proved before applying this refactoring.
- Scope: Helper predicates that recognize compiler-generated call-graph names and differ only by suffix; no equivalent current upstream implementation was verified.
- Applies by paths: `hcc1/aremap-utils.cc`, `**/*utils.cc`, `**/*cgraph*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `ipcp`, `isra`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare the predicates side by side after replacing suffix literals with one placeholder; verify that null handling, name extraction, separator construction, and matching operations are otherwise identical.
  - Search every caller and confirm that each requires the same validation and return semantics.
  - Exercise every supported suffix plus null, malformed, and non-matching names through the shared implementation.
- Counterexamples:
  - Predicates use materially different separators, validation rules, name sources, or matching semantics.
  - A one-off predicate does not duplicate a stable behavioral core and abstraction would add indirection without reducing drift.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:64799:dbc3bd37_ea145de6`
- Related cards: `HG-EXP-4E2F710E8EF50522`, `HG-EXP-630461CAF1F90965`, `HG-EXP-8CE06E97660FE744`, `HG-EXP-B65DDA38F1F14C66`

## `HG-EXP-8949AA48D0158F06` - Remove general machinery from direct-only recognizers

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Direct simplification request after proving the broader path is irrelevant.`.
- Judgment: A helper or branch for general reduction paths is a maintenance smell in a recognizer whose contract accepts only a direct one-statement, one-use form when that machinery cannot change any acceptance decision.
- Reviewer intent: Keep a deliberately narrow recognizer small by removing borrowed general-path logic that cannot affect any accepted case.
- Desired quality: Control flow and helper usage proportional to the recognizer's actual supported pattern.
- Rationale: Unreachable discrimination hides the true recognition boundary, enlarges the test surface, and makes later readers infer unsupported complexity. Current evidence establishes immediate-use behavior and authoritative review guidance requires duplicate checks and wrappers to have a demonstrated purpose, but it does not establish that any particular helper is redundant; removal therefore requires a local truth-table proof.
- Scope: Direct-only reduction recognizers in plugin SSA loop code that contain helper-based or conditional machinery designed for more complex reduction paths.
- Applies by paths: `hcc1/tree-precunroll.cc`, `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `PHI`, `SSA`
- Applies by keywords: `FOR_EACH_IMM_USE_FAST`, `single_use`, `next_def`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Write a truth table for use count, consumer identity, and every later branch; determine whether the general-path branch can change the result after the direct-use invariant succeeds.
  - Inspect the helper's contract and callers to identify support for chains, multiple uses, or alternate statements that the restricted recognizer does not claim to accept.
  - Remove the helper or branch only after focused positive direct-form and negative multi-use or multi-statement cases preserve the intended acceptance boundary.
- Counterexamples:
  - Keep general-path logic when the recognizer intentionally accepts multi-statement reductions or is being extended to do so in the same patch.
  - Keep a shared helper when it precisely centralizes the required invariant, has no irrelevant branches, and reduces rather than obscures the proof burden.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63219:b219b4d4_3385f4d4`
- Related cards: `HG-EXP-6038C2527DDE1134`, `HG-EXP-BCC40E475EACE88F`

## `HG-EXP-8CE06E97660FE744` - Centralize Semantically Identical Offset Resolution

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Maintainability recommendation; require demonstrated semantic equivalence before extraction and do not label bounded, intentional variation a correctness failure.`.
- Judgment: Repeated constant-offset decoding and field lookup across equivalent struct-peeling paths is a drift smell. Extract a shared helper only after confirming that the sites have the same input domain, result contract, signed and oversized offset handling, field-relative semantics, and escape behavior.
- Reviewer intent: Prevent equivalent struct-peeling paths from developing inconsistent offset and field-resolution behavior.
- Desired quality: One maintainable implementation of genuinely shared peeling-analysis semantics without erasing meaningful path differences.
- Rationale: Duplicated edge-case handling can diverge as fixes land, producing inconsistent eligibility or rewriting decisions. Premature extraction can instead hide real differences behind flags and out-parameters. Current verification has no exact implementation hit, while the authoritative checklist supports requiring a demonstrated purpose for repeated logic but does not enumerate the duplicate sites or establish a helper interface.
- Scope: Struct-peeling IPA analysis paths that repeat the same offset-to-field resolution decision. It excludes superficially similar paths with different inputs, results, or escape semantics. Current verification neither identifies the duplicate sites nor proves the proposed abstraction boundary.
- Applies by paths: `**/ipa*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `offset`, `field`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate each repeated site and compare its accepted inputs, normalized offset, selected field, failure result, and escape behavior in a decision table.
  - Exercise negative, oversized, boundary, and field-relative offsets through every site and compare their eligibility and rewrite decisions.
  - After extraction, inspect every caller to verify that the helper contract represents shared semantics without caller-specific mode flags or ambiguous out-parameters.
  - Run the affected pass tests and compare dumps before and after extraction to ensure that only code sharing, not optimization behavior, changed.
- Counterexamples:
  - Blocks that look similar but accept different offset domains or deliberately return different failure states should remain separate or share only a smaller primitive.
  - A helper requiring numerous caller-mode flags and out-parameters may obscure the control flow more than the bounded duplication it replaces.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63228:aee909f7_b200347b`
- Related cards: `HG-EXP-87BFFE1CE331FFF8`, `HG-EXP-87FE39DF631460D7`, `HG-EXP-B65DDA38F1F14C66`, `HG-EXP-BB376910B0DC4D84`

## `HG-EXP-8DD6B0EFFE5048AE` - Use popcount_hwi for population counts of host-wide masks

- Lifecycle: `active`; kind: `taste`; generality: `gcc_domain`; enforcement: `low-risk idiomatic cleanup recommendation`.
- Judgment: When the required result is the number of set bits in a mask representable as a host-wide integer, prefer popcount_hwi over a bespoke bit-by-bit counting loop.
- Reviewer intent: Replace hand-written loops that merely count set bits in a host-wide mask with the existing GCC population-count helper.
- Desired quality: Concise, idiomatic implementation code that states the operation directly and reuses a maintained utility.
- Rationale: The helper makes population-count intent explicit, removes unnecessary control flow, and avoids maintaining custom counting logic. Frozen upstream evidence shows current uses across multiple target backends.
- Scope: GCC implementation code counting set bits in host-wide integer masks, especially target backends. Current evidence verifies broad helper use but does not independently show the historical replacement at the exact reviewed location.
- Applies by paths: `gcc/config/i386/i386-features.cc`, `gcc/config/**/*.cc`, `gcc/config/**/*.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `popcount_hwi`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm that the value is representable in the helper's host-wide integer domain and that the desired operation is an unweighted count of one bits.
  - Inspect the current declaration and callers of popcount_hwi and compare their width and signedness assumptions with the proposed use.
  - Test zero, one-bit, sparse, and all-representable-bits-set masks after replacing the loop.
  - Verify that conversion to the helper's argument type cannot truncate a wider bitmap or change the intended mask width.
- Counterexamples:
  - A bitmap or wide integer exceeding the host-wide domain requires an abstraction that preserves its full width.
  - A loop computing weighted bits, stopping at a threshold, or performing side effects is not equivalent to population count.
  - Counting bits after an implicit narrowing conversion is not justified merely because popcount_hwi is available.
- Taste dimensions: `reuse_existing_abstractions`, `intent_revealing_code`
- Source intents: `hgcc:62082:89c500da_2c966818`

## `HG-EXP-8F9A16A5F2D7946C` - Adapt exceptional objects before weakening shared contracts

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Preferential design recommendation: require contract and consumer analysis, but do not mandate a dummy reference when it would misrepresent semantics.`.
- Judgment: When a special non-memory conditional reuses data-reference grouping metadata, prefer adapting the exceptional object to existing accessor preconditions over weakening assertions for every caller, but reject the adapter if it would falsely assert memory semantics.
- Reviewer intent: Keep a special conditional representation local by adapting it to the existing grouping abstraction instead of teaching every shared accessor about the exception.
- Desired quality: Stable shared accessor invariants with exceptional representation choices that remain semantically honest and locally testable.
- Rationale: Shared assertions make invalid callers detectable; widening them for one exception spreads special knowledge and can conceal malformed objects. Conversely, a dummy reference is unsafe if consumers treat it as real memory metadata. The supplied frozen-source hits establish GIMPLE_COND only in unrelated contexts and do not verify the vectorizer's DR_GROUP contract or the proposed adapter.
- Scope: Vectorizer metadata changes where exceptional GIMPLE conditional objects reuse data-reference grouping accessors; excludes unrelated GIMPLE_COND handling and intentional subsystem-wide contract redesigns.
- Applies by paths: `gcc/tree-vectorizer.*`, `gcc/tree-vectorizer.h`, `gcc/tree-vect-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `DR_GROUP`, `GIMPLE_COND`
- Applies by change_kinds: `interface`, `implementation`
- Checks:
  - Inspect each DR_GROUP accessor precondition and all changed callers; identify exactly which exceptional objects lack the normally required data reference.
  - Exercise the adapted representation in a checking build and run focused vectorizer tests that traverse every affected accessor.
  - Trace the dummy or adapter metadata into dependence, alias, cost, and code-generation consumers; reject it if any consumer can interpret the object as a real memory reference.
  - If changing the shared contract instead, update and validate every consumer rather than merely weakening assertions.
- Counterexamples:
  - A dummy data reference that influences memory dependence or alias decisions is a false model; a localized explicit exception or redesigned abstraction is safer.
  - A deliberate contract redesign covering all consumers may justify changing shared accessors when the broader representation is documented and fully validated.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`, `test_oracle_quality`
- Source intents: `hgcc:63443:168201cb_3f8bffe6`
- Related cards: `HG-EXP-0B9318BFCACE33FC`

## `HG-EXP-8FCD5093CACE6969` - Keep framework-owned verification out of pass bodies

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `recommended framework and compile-time hygiene; require removal only after equivalent manager coverage is demonstrated`.
- Judgment: A registered pass should not repeat whole-IR structural verification in its body when the pass manager already performs equivalent checks at the required lifecycle boundary; retain local checks only for uncovered invariants or deliberate debugging.
- Reviewer intent: Keep validation ownership at the pass-manager boundary and make exceptional local checking explicit.
- Desired quality: Pass integration that avoids redundant whole-IR validation and unnecessary compile-time cost.
- Rationale: Duplicating manager-owned verification increases compilation work and couples the pass to validation scheduling without strengthening the checked invariant.
- Scope: Registered Tree SSA or loop passes that directly invoke whole-IR verifiers also scheduled by their manager. The current-source search found no exact matching API, so manager coverage must be established from the patch's actual registration and lifecycle.
- Applies by paths: `gcc/tree-ssa*.cc`, `gcc/tree-ssa-tensor-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`, `LOOP`
- Applies by keywords: `TODO_verify_all_flow_info`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the pass registration and manager lifecycle to identify which structural checks run before or after the pass.
  - Map each verifier called in the pass body to the manager-provided check and compare its coverage and timing.
  - Remove a call only after showing that the manager executes an equivalent check under the relevant checking configuration.
  - Run the focused pass tests or a checking build after removal to confirm that structural failures remain observable.
- Counterexamples:
  - The local verifier checks an invariant that the pass manager does not cover at that lifecycle point.
  - An intentionally local check is needed to isolate corruption before a later transformation obscures its source.
- Taste dimensions: `reuse_existing_abstractions`, `explicit_invariants`
- Source intents: `hgcc:59832:a0026cc4_f1469839`
- Related cards: `HG-EXP-A7FCC3B8AFCB9149`, `HG-EXP-AB528700F680487E`, `HG-EXP-E9F068CDFBA72E33`

## `HG-EXP-914B584DCBF79CF3` - Enforce shared validity at the earliest common predicate

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required placement cleanup as part of the evidenced null-dereference fix.`.
- Judgment: If multiple helpers rely on the same data-reference validity precondition, enforce it in the earliest shared predicate invoked by every affected path, and remove later guards only when that check dominates them.
- Reviewer intent: Put a shared data-reference precondition where every affected caller receives the same protection.
- Desired quality: One authoritative validity check with clear dominance and no caller-specific duplication.
- Rationale: Protecting only one later caller leaves earlier dereferences and other callers exposed. Central placement makes the contract consistent, while dominance—not textual proximity—determines whether a later guard is redundant. Current upstream DR_STMT matches do not verify the project-local helper graph or its missing-statement case.
- Scope: A small array-remapping helper graph with a shared predicate and repeated statement-validity assumptions; the frozen evidence does not establish this placement rule for all GCC data-reference consumers.
- Applies by paths: `hcc1/*.cc`, `hcc1/ipa-array-remap.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`
- Applies by keywords: `data_reference`, `DR_STMT`, `dr_remapped_p`, `get_dr_remapped_ref`
- Applies by change_kinds: `implementation`
- Checks:
  - List every caller of the shared predicate and every consumer of DR_STMT in the affected helper chain.
  - Verify that the common check executes before each protected dereference, including calls that bypass the originally reviewed caller.
  - Remove a later guard only after confirming the shared predicate dominates it on every path.
  - Run focused tests through each distinct caller, including the invalid-reference path and at least one valid remapping path.
- Counterexamples:
  - A condition is meaningful to only one caller; moving it into the shared predicate would reject valid uses by other callers.
  - Some callers intentionally accept statement-less references for operations that do not inspect DR_STMT; a universal rejection would strengthen the interface without evidence.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63087:5896818a_4a0039d6`
- Related cards: `HG-EXP-11D45CF12266752D`

## `HG-EXP-96629704C6E19DDD` - Pass existing call-graph nodes to matching context constructors

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory API simplification, conditional on target-version availability and demonstrated constructor equivalence.`.
- Judgment: When the targeted revision provides a semantically equivalent \`cfun_context\` constructor for an already-held \`cgraph_node\`, pass the node directly instead of deriving a declaration or function object solely for that construction.
- Reviewer intent: Use a function-context constructor at the call-graph abstraction level already held by the caller, removing a lower-level conversion used only for construction.
- Desired quality: Concise function-context construction that stays at the already-held abstraction level when the targeted API supports it.
- Rationale: At two reviewed sites, code already held the relevant call-graph node but converted it to a lower-level function representation only to construct \`cfun_context\`; both requested substitutions were accepted. This supports the cleanup for that one-use pattern. It does not prove that every targeted revision has a node-taking constructor or that all constructor forms behave identically, and the supplied current-source excerpts do not show those declarations or semantics.
- Scope: Version-sensitive plugin IPA sites that already hold the corresponding call-graph node and derive a lower-level function representation solely to initialize \`cfun_context\`.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `cfun_context`, `cgraph_node`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the targeted revision's \`cfun_context\` declarations and confirm that an accessible \`cgraph_node\` constructor exists.
  - Confirm that the held node identifies the intended function and that the derived declaration or function object is used only for constructing the context object.
  - Inspect the relevant constructor forms far enough to establish equivalent context selection and restoration behavior before substituting them.
  - Within the nearby changed IPA scope, look for analogous one-use conversions and apply the cleanup only where the same conditions hold.
- Counterexamples:
  - Keep the lower-level form when the targeted revision has no node-taking constructor with equivalent behavior.
  - Do not introduce or look up a call-graph node when the caller holds only a declaration or function object.
  - Retain the conversion when it performs validation, selects a different function, or produces a value used for another purpose.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63228:24bf3805_84d82605`, `hgcc-plugin:64289:64adeae3_5c64d000`
- Related cards: `HG-EXP-DB126CF58CC9A82B`, `HG-EXP-F975940166416056`

## `HG-EXP-97304F5AEE4E8AD6` - Require a purpose for address normalization before SSA queries

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: When an SSA-address helper normalizes an expression immediately before querying its definition, require evidence that the normalization changes a supported case; otherwise simplify the data flow.
- Reviewer intent: Challenge an intermediate address-normalization step when the defining statement can be obtained through simpler data flow.
- Desired quality: Minimal SSA-address handling in which each normalization and temporary has a demonstrated semantic purpose.
- Rationale: An unnecessary assignment adds state and obscures which expression is queried. Current upstream source also contains legitimate STRIP_NOPS uses immediately before tree-code, alias, and alignment queries, so the operation itself is not generally redundant; those hits do not verify the historical helper and make this a contextual review question rather than a prohibition.
- Scope: SSA-address helpers containing a normalization assignment immediately before a defining-statement or expression-kind query.
- Applies by paths: `hcc1/lsm-utils.cc`, `hcc1/*-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `STRIP_NOPS`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the address value from the helper input through normalization to the defining-statement query, recording which supported expression forms produce a different result.
  - Compare behavior with and without the intermediate assignment for no-op conversions and other accepted address forms; remove it if no required result changes.
  - Use checking builds or an SSA dump test to exercise both a directly defined address and an address wrapped in a conversion.
- Counterexamples:
  - Stripping no-op conversions before inspecting an underlying tree code is supported when the query intentionally operates on that underlying expression.
  - Removing normalization is unsupported when a conversion changes the type, alias interpretation, or defining expression needed by the subsequent query.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63087:9199dd84_a8d16464`
- Related cards: `HG-EXP-9B3162535E6AED62`

## `HG-EXP-97D57BB733C26ED8` - Prove a local helper has a consumer

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `required cleanup once a whole-unit and registration search proves no consumer; otherwise request evidence`.
- Judgment: A translation-unit-local helper with no demonstrable call site is dead surface; either connect it to an intended consumer or remove it after a whole-unit reachability check.
- Reviewer intent: Keep internal implementation surface tied to code paths that actually use it.
- Desired quality: A lean translation unit whose private helpers have demonstrable callers and testable roles.
- Rationale: An unused helper obscures the algorithm in use, increases maintenance and testing surface, and can trigger unused-function diagnostics. A local excerpt is insufficient evidence of whole-unit absence.
- Scope: New or refactored C++ translation-unit helpers that appear uncalled in the supplied patch context.
- Applies by paths: `hcc1/tree-small-loop-precunroll.cc`, `**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `single_use_in_loop`
- Applies by change_kinds: `implementation`, `new_file`
- Checks:
  - Search the entire translation unit and repository for the symbol, distinguishing definitions and declarations from calls, address-taking uses, registrations, and callbacks.
  - Inspect conditional-compilation branches and linkage before concluding that the helper is unreachable.
  - If the helper is unreferenced, remove it and run the affected build and tests with unused-function diagnostics enabled.
  - If the helper is intentionally staged, require a concrete in-scope consumer or an explicit integration contract rather than inferring one from the implementation alone.
- Counterexamples:
  - The helper has call sites outside the reviewed hunk or under a supported conditional configuration.
  - The symbol is an externally referenced entry point, registration callback, or ABI surface.
  - The helper's address is consumed indirectly even though no direct call expression exists.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`, `test_oracle_quality`
- Source intents: `hgcc-plugin:63219:f68bb231_75f446da`
- Related cards: `HG-EXP-3A09E3FA6CE5D5C8`, `HG-EXP-3ED87C1D8EB41B25`, `HG-EXP-6F3B254EDC0DB35F`

## `HG-EXP-98C468EC439A9E8A` - Give genuinely shared helpers one discoverable owner

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `actionable_refactoring_request`.
- Judgment: Before retaining or copying a generic repair helper in a pass-specific utility, enumerate its callers and dependencies; when multiple translation units share the same semantics, provide one common implementation and internal header declaration.
- Reviewer intent: Establish helper ownership from semantics and callers, moving a generic operation to common internal utilities when multiple translation units need one stable implementation.
- Desired quality: Shared plugin infrastructure with one appropriately located implementation and a minimal, discoverable interface.
- Rationale: Pass-local copies can drift, while a narrowly named utility home hides reusable infrastructure from unrelated passes. Verification found no exact upstream API hit for the helper or plugin layout; authoritative evidence supports reviewing shared utilities and interface ownership generally, so relocation still requires case-specific caller and dependency proof.
- Scope: Plugin dominator, CFG, or SSA repair helpers proposed for reuse across multiple translation units, with relocation contingent on demonstrated generic semantics.
- Applies by paths: `plugin/hcc1/**/*.cc`, `plugin/hcc1/**/*.h`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `SSA`
- Applies by keywords: `helper`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - Enumerate all definitions and call sites for the helper and compare their observable semantics, preconditions, and postconditions.
  - List pass-specific dependencies; move the helper only if they can be removed or represented without leaking pass-private state into a common interface.
  - After relocation, verify that one implementation remains, declarations have the narrowest required visibility, and every affected translation unit compiles and links.
  - Run checking-enabled tests that exercise the repaired dominance or SSA state from each caller.
- Counterexamples:
  - Keep a helper private when it has one caller or depends on invariants unique to one pass.
  - Do not merge similarly named helpers until their ownership, failure behavior, and repair semantics are shown to be identical.
  - Avoid a common public interface when a file-local implementation remains sufficient.
- Taste dimensions: `focused_patches`, `reuse_existing_abstractions`
- Source intents: `hgcc:61736:3d9adf87_de563deb`
- Related cards: `HG-EXP-3ED87C1D8EB41B25`, `HG-EXP-630461CAF1F90965`, `HG-EXP-64932F1C0EE9129C`, `HG-EXP-CB5F44315D6B23C5`

## `HG-EXP-99FC0B8E2445BEAC` - Use verified predicates for CFG existence queries

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Non-blocking API-reuse question; accept explicit iteration unless current helper availability, polarity, and semantic equivalence are established.`.
- Judgment: When CFG code needs only PHI-sequence presence or exceptional-successor existence, ask whether a verified current sequence-level or canonical helper predicate can replace iterator construction; retain explicit iteration when an element must be consumed or no semantically equivalent predicate exists.
- Reviewer intent: Replace iterator setup for PHI-presence or exceptional-successor boolean queries with a current canonical predicate without changing polarity or edge-category semantics.
- Desired quality: Concise, idiomatic CFG existence queries whose polarity, representation, and edge semantics follow verified current API contracts.
- Rationale: Iterator setup can obscure a pure boolean query, while a canonical predicate communicates intent and centralizes representation details. Current evidence establishes a sequence-level PHI emptiness idiom but does not establish an equivalent exceptional-edge helper, so each target API and its exact semantics must be verified before substitution.
- Scope: Plugin C++ CFG code where a branch asks only whether a PHI sequence is nonempty or whether an exceptional successor exists; other collection queries and callers that consume elements are outside the supported boundary.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/tree-fold-branch.cc`, `plugin/hcc1/tree-reference-argument-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`
- Applies by keywords: `EDGE_EH`, `EDGE_SUCC`, `bb_eh_edge_p`, `gimple_seq_empty_p`, `gsi_end_p`, `gsi_start_phis`, `phi_nodes`
- Applies by change_kinds: `implementation`
- Checks:
  - Determine whether the existing iterator or current element is used after the branch, or whether the code computes only an existence boolean.
  - For a PHI-presence query, inspect the current phi_nodes representation and supported emptiness predicate, including the predicate's polarity.
  - Compare the original and proposed PHI predicates for blocks with zero PHIs and with one or more PHIs, then compile with checking enabled and run focused CFG tests.
  - For an exceptional-successor query, search the supported GCC API and inspect the candidate helper's declaration or implementation before recommending it.
  - Compare the helper's handling of EH, abnormal, and other edge categories with the bespoke loop's intended semantics.
  - After an edge-query substitution, run focused cases with and without an exceptional successor and confirm unchanged classification.
- Counterexamples:
  - Keep iterator setup when the caller must traverse, inspect, select, modify, or report a PHI node or edge.
  - Do not replace a PHI iterator test with raw sequence truth when the current representation requires an explicit emptiness predicate or has different polarity.
  - Explicit iteration remains appropriate when the supported GCC version lacks a semantically equivalent helper.
  - A similarly named helper must not replace a loop when it recognizes a different edge category.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`, `semantic_api_matching`
- Source intents: `hgcc:59504:d22188c3_01ab0999`, `hgcc:59834:0a236f2e_c29da742`
- Related cards: `HG-EXP-86436ABEA7F542E8`, `HG-EXP-D254F2AF73564425`

## `HG-EXP-9DBF5B0072E40FA7` - Check whether integer_zerop subsumes an explicit type guard

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory review question; request simplification only after a local predicate-contract and behavior-equivalence proof.`.
- Judgment: When GCC offset logic combines \`integer_zerop\` with explicit \`TREE_CODE\` or \`INTEGER_CST\` discrimination solely to classify zero versus nonzero-or-variable offsets, ask whether the type test is redundant. Remove it only after the current predicate contract and reachable operand set prove the simplified condition safe and equivalent.
- Reviewer intent: Express a zero-versus-other offset classification through the semantic zero predicate without retaining type discrimination that has no separate purpose.
- Desired quality: Concise GCC tree conditions whose simplification is backed by a local proof of predicate safety and behavioral equivalence.
- Rationale: The reviewer identified the same explicit integer-constant test as redundant in two nearby offset classifications. The supplied current-source excerpt shows only unrelated \`TREE_CODE\` use, and the supplied wiki material does not define \`integer_zerop\`; the evidence therefore supports a narrow equivalence question rather than a GCC-wide claim about the predicate's contract.
- Scope: New or modified GCC IPA C++ offset-classification conditions that combine \`integer_zerop\` with explicit integer-constant discrimination to decide only zero versus nonzero-or-variable.
- Applies by paths: `**/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`
- Applies by keywords: `integer_zerop`, `TREE_CODE`, `INTEGER_CST`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the current declaration or implementation of \`integer_zerop\` and establish that every operand reaching the condition may be passed to it safely.
  - Construct a truth table for every reachable operand class, including integer zero, nonzero integer constants, and nonconstant trees, and compare the original and proposed conditions.
  - Inspect the surrounding control flow for any independent need to validate or distinguish \`INTEGER_CST\` values before removing the explicit test.
- Counterexamples:
  - Keep the explicit type test when it establishes a precondition for calling the semantic predicate or when that predicate's current contract cannot be established.
  - Keep separate type discrimination when surrounding control flow must distinguish nonzero integer constants from nonconstant trees.
  - Do not request this simplification when the explicit \`TREE_CODE\` test controls a separate decision rather than duplicating zero classification.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63228:36cfff49_438aa103`, `hgcc-plugin:63228:560cc84b_da7b593b`
- Related cards: `HG-EXP-1E799B339CAA5E47`, `HG-EXP-4ECE4CF1F959F0B4`, `HG-EXP-5F176C6987527E1D`, `HG-EXP-B51795B897533E8E`, `HG-EXP-CF98DD6B5F3859B0`

## `HG-EXP-9F2ED07F1ACFA972` - Use Conditional-Edge Helpers Only When Semantics Match

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Conditional maintainability recommendation; request replacement only after confirming an exact contract match in the supported revision.`.
- Judgment: When code only needs both successors of a two-way conditional block, prefer the established true/false-edge extraction helper after verifying its availability, preconditions, and output behavior for the supported GCC revision.
- Reviewer intent: Replace local true/false successor decoding with the established CFG helper when the helper's contract exactly matches the required operation.
- Desired quality: Intention-revealing CFG code that reuses shared edge-selection semantics without erasing necessary per-edge behavior.
- Rationale: A matching helper can centralize edge-flag interpretation and make the conditional-block assumption explicit. The supplied current-source hits show that direct EDGE_TRUE_VALUE and EDGE_FALSE_VALUE handling remains legitimate in other contexts, and they do not surface the named helper's declaration or contract; reuse must therefore follow a semantic comparison rather than a blanket ban on manual edge inspection.
- Scope: IPA CFG code that manually selects both true and false successors from a conditional basic block without other per-edge processing.
- Applies by paths: `plugin/hcc1/ipa-alignment-prop.cc`, `**/ipa*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `IPA`
- Applies by keywords: `extract_true_false_edges_from_block`, `EDGE_TRUE_VALUE`, `EDGE_FALSE_VALUE`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm that the input is a two-successor conditional block and that the code needs only the true and false edge outputs.
  - Locate the helper declaration and implementation in the exact supported GCC revision and verify its preconditions, failure behavior, and output initialization.
  - Compare the manual loop with the helper for abnormal, missing, duplicate, or additional successors and for any per-edge work beyond selection.
  - Use the helper only if the behaviors match, then run the affected tests with CFG checking enabled where available.
- Counterexamples:
  - Arbitrary or multiway successor traversal still requires explicit iteration.
  - A loop that performs additional work for every edge is not replaceable by a two-output extraction helper.
  - A plugin supporting a GCC revision where the helper is unavailable or has a different contract needs a compatible local implementation.
  - Direct edge-flag interpretation used to describe or construct one specific edge is not redundant true/false successor extraction.
- Taste dimensions: `reuse_existing_abstractions`, `local_consistency`, `explicit_invariants`
- Source intents: `hgcc:60493:cd9ca787_db1b9365`
- Related cards: `HG-EXP-115A73D23A46C90A`, `HG-EXP-B51795B897533E8E`, `HG-EXP-F26790A36A7FBFC0`

## `HG-EXP-A33F6C38B151E0B1` - Use GIMPLE movement helpers when their semantics match

- Lifecycle: `active`; kind: `heuristic`; generality: `gcc_domain`; enforcement: `API-use recommendation; request the standard helper when semantics match and allow documented custom sequencing when they do not.`.
- Judgment: When relocating an existing GIMPLE statement before or after another iterator position, use \`gsi_move_before\` or \`gsi_move_after\` when the helper's iterator-update and positioning semantics match the transformation.
- Reviewer intent: Centralize relocation of existing GIMPLE statements in the supported iterator operation so movement semantics remain easy to audit.
- Desired quality: Idiomatic, supported, and reviewable GIMPLE iterator manipulation.
- Rationale: Open-coding removal followed by insertion duplicates an established operation and makes statement identity, iterator updates, empty-block handling, and final positioning harder to verify.
- Scope: GCC transformations that relocate an existing GIMPLE statement between iterator positions. New-statement insertion, replacement by a distinct statement, and custom sequencing with semantics not represented by the movement helpers are excluded. Current documentation, implementation, and loop-transformation uses verify that both movement APIs exist.
- Applies by paths: `gcc/tree-loop-group-tile.cc`, `gcc/gimple-*.cc`, `gcc/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `gsi_move_after`, `gsi_move_before`, `gsi_remove`, `gsi_insert_after`, `gsi_insert_before`
- Applies by change_kinds: `implementation`
- Checks:
  - Search changed GIMPLE code for a sequence that removes an existing statement and reinserts the same statement at another iterator position.
  - Compare the required before-or-after position, iterator-update mode, and empty-block behavior with the current movement-helper declarations and implementations.
  - Replace an equivalent open-coded sequence with the matching movement helper, then verify statement order and iterator validity with checking builds or focused pass tests.
  - Retain custom sequencing only when a semantic difference is identified explicitly and covered by a test.
- Counterexamples:
  - Creating and inserting a new statement is not relocation and does not call for a movement helper.
  - A transformation requiring additional mutation or iterator sequencing not represented by the helper may need explicit operations with a documented reason.
  - Removing one statement and inserting a distinct replacement is not a move of the original statement.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc:59470:fdac0d12_32b6f611`
- Related cards: `HG-EXP-D17F542A0FFCE920`

## `HG-EXP-A34C85287BD525BC` - Use SSA Immediate-Use Accessors Instead of Layout Fields

- Lifecycle: `active`; kind: `heuristic`; generality: `gcc_domain`; enforcement: `Advisory abstraction-boundary cleanup; deletion of a dead access path is an acceptable resolution.`.
- Judgment: When starting from a use_operand_p, obtain its associated statement through USE_STMT rather than reaching through representation fields, except inside the implementation of that abstraction itself.
- Reviewer intent: Preserve the SSA operand abstraction boundary when retrieving the statement associated with an immediate use.
- Desired quality: API-stable SSA traversal that does not depend on operand representation layout.
- Rationale: The accessor communicates intent and avoids coupling pass code to operand layout. Current GCC source and authoritative SSA material demonstrate USE_STMT as the normal access path, but they do not prove that every direct field access is invalid, so representation-internal code remains outside this heuristic.
- Scope: SSA immediate-use iteration in compiler C++ code, particularly pass code that reaches through use_operand_p representation fields.
- Applies by paths: `**/*.cc`, `hcc1/tree-small-loop-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `USE_STMT`, `use_stmt`, `use_operand_p`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect touched immediate-use traversal for direct access to the operand's statement representation.
  - Replace pass-level layout access with USE_STMT and verify that null handling remains equivalent.
  - Confirm that the accessor is applied to the same use operand that the surrounding checks describe.
  - Compile the affected component and run the relevant SSA or loop tests.
  - If direct access remains, verify that the code implements the operand abstraction rather than merely consuming it.
- Counterexamples:
  - Code inside the operand representation implementation must manipulate its own fields.
  - A helper already receives the associated gimple statement directly and no use operand is available.
  - The entire statement-validation path is removed as dead code, leaving no access to refactor.
- Taste dimensions: `reuse_existing_abstractions`, `explicit_invariants`
- Source intents: `hgcc-plugin:63219:0f766adc_67e2a6f8`
- Related cards: `HG-EXP-C7A374440CF46D5B`

## `HG-EXP-A4165F88044C4BBA` - Ask Whether Scope-Bound Storage Fits a Temporary Name

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Optional design question, not a present requirement; prefer scope-bound storage only after the complete size, escape, spelling, target, and consumer-lifetime contract has been demonstrated.`.
- Judgment: For a bounded generated name consumed synchronously without escaping its creating scope, ask whether an established function-local or scope-owned buffer can replace chained owning allocations; adopt it only after validating size, spelling, target behavior, escape, and callee-lifetime requirements.
- Reviewer intent: Challenge avoidable ownership transfers in temporary-name construction without prescribing a storage strategy until its size, spelling, escape, and lifetime contracts are proven.
- Desired quality: Generated-name construction with an obvious, safe lifetime and no unnecessary manual release obligation.
- Rationale: Scope-bound storage can eliminate explicit cleanup and make a short-lived name's lifetime evident. Verified current-source examples demonstrate related function-local patterns, but they do not prove that every target format or the reviewed construction has the same bounds and lifetime. The weaker supported judgment is therefore an optional design question rather than a required refactor.
- Scope: Temporary generated private-name spellings assembled and consumed synchronously within one compiler scope, where a safe size bound and equivalent target spelling can be established.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `ASM_FORMAT_PRIVATE_NAME`, `alloca`, `concat`, `free`, `get_identifier`
- Applies by change_kinds: `implementation`
- Checks:
  - Determine whether the completed name escapes the constructing scope or is retained by any callee.
  - Bound or otherwise assess the required storage size and confirm that the proposed automatic-lifetime representation is supported by local APIs.
  - Compare cleanup behavior on every exit path and verify that the replacement remains valid for the entire consumer lifetime.
  - Derive the maximum formatted length, including punctuation, numeric expansion, and the terminating null byte, for every applicable target definition.
  - Prove that the consumer finishes copying or interning the spelling before the creating function returns and that no pointer to the buffer escapes.
  - Compare the established helper or macro's spelling and target semantics with the required name; do not reuse it merely because both produce strings.
  - Inspect the resulting path to confirm that obsolete heap allocation and manual release obligations have both been removed.
- Counterexamples:
  - Retain owning storage when the generated name escapes the scope or a callee retains its pointer.
  - Do not move an unbounded or unsuitable temporary allocation to automatic storage solely to avoid an explicit free.
  - Unbounded or large names should not be moved to stack storage without a proven safe limit.
  - A spelling retained asynchronously or returned to a caller requires storage whose lifetime outlives the function.
  - A target-specific naming rule that differs from the established helper requires a different bounded or RAII-owned construction mechanism.
- Taste dimensions: `explicit_invariants`, `ownership_clarity`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63210:ab0c4ec0_4474b900`, `hgcc-plugin:63228:dfb4e8e7_419b90bd`
- Related cards: `HG-EXP-46B0277A6973FF50`, `HG-EXP-B4BCF030BF766F5C`, `HG-EXP-C65C405213435994`, `HG-EXP-DD88F4A7BDC64693`

## `HG-EXP-A7FCC3B8AFCB9149` - Use local cleanup only when immediate IR validity requires it

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Exploratory architecture question with a conditional exception; require local cleanup only when immediate IR validity depends on it.`.
- Judgment: After loop motion or duplication, leave merely dead but valid statements to established propagation and dead-code passes; delete them locally only when the immediate transformed IR would otherwise contain unavailable or non-dominating definitions.
- Reviewer intent: Reuse established propagation and dead-code passes for ordinary cleanup while preserving valid SSA immediately after loop motion.
- Desired quality: Valid transformed SSA with minimal pass-specific dead-code machinery.
- Rationale: Generic cleanup passes already own ordinary dead-code removal. A loop transform can nevertheless strand a definition outside the moved region, making local removal necessary before downstream passes can safely inspect the IR. The frozen upstream search did not find the exact pass, so the accepted historical exception is retained narrowly.
- Scope: GIMPLE loop-motion or loop-duplication passes that can strand dead, side-effect-free computations across a moved-region boundary. It does not authorize general pass-local DCE, and no exact current implementation was verified.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-tensor-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `SSA_NAME`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the GIMPLE immediately after the transformation and verify that every remaining SSA use has an available definition that dominates the use.
  - Classify each pass-local deletion as required for immediate validity or merely opportunistic cleanup.
  - Inspect pass ordering to determine whether an established propagation or DCE pass will remove dead but valid statements downstream.
  - Exercise one case that strands a definition outside the moved region and one case that leaves only ordinary dead valid statements; use dumps or a checking build to verify both boundaries.
  - Before deleting locally, verify that the statement and the eliminated chain have no side effects, volatile behavior, or required memory-SSA effects.
- Counterexamples:
  - A side-effecting statement cannot be removed merely because its result is dead.
  - Dead statements with valid definitions and an imminent standard cleanup pass do not justify a bespoke DCE implementation.
  - Local deletion is justified when retaining a dead chain would leave an SSA use whose definition is unavailable in the transformed region.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc:59832:608d58ed_3139dd7f`
- Related cards: `HG-EXP-8FCD5093CACE6969`, `HG-EXP-AB528700F680487E`

## `HG-EXP-AB1F85E80D0F3CAC` - Do not recompute still-valid dominator state

- Lifecycle: `active`; kind: `smell`; generality: `subsystem`; enforcement: `Advisory: a non-blocking review question; require removal only after proving that earlier state covers the same functions and remains valid.`.
- Judgment: When a pass phase has already computed dominator information for the same functions, reuse it until a CFG change, cleanup, or release invalidates it; do not add another calculate-and-free pair without evidence that recomputation is required.
- Reviewer intent: Protect compile time and analysis ownership by preventing unproved duplicate lifecycle operations.
- Desired quality: One coherent dominator-information lifetime with recomputation only after demonstrated invalidation or incomplete coverage.
- Rationale: Repeated whole-function analysis wastes compiler time, while multiple apparent owners make premature release and stale-state bugs harder to detect. Recalculation remains correct when the earlier state is invalid or does not cover the queried function.
- Scope: Dominator state within an IPA or CFG processing phase where an outer step covers the same functions. The frozen upstream search found no exact cal_dom_info API, so this card does not claim that helper or lifecycle exists in current GCC.
- Applies by paths: `plugin/hcc1/ipa_ifcombine.cc`, `plugin/hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `IPA`
- Applies by keywords: `cal_dom_info`
- Applies by change_kinds: `implementation`
- Checks:
  - Search the changed call path for every computation, query, invalidation, cleanup, and release of dominator state, then order those operations along each reachable path.
  - For every query, prove that the earlier computation covers the same function and that no intervening CFG mutation, cleanup, or release invalidates the result.
  - Count full dominator computations per processed function before and after the patch, and trace normal and early exits to confirm that one owner performs the corresponding release.
- Counterexamples:
  - The CFG changes after the earlier computation and the analysis contract requires dominators to be recomputed before the next query.
  - A function was omitted from the outer precomputation or was introduced later, so it has no reusable dominator state.
- Taste dimensions: `reuse_existing_abstractions`, `ownership_clarity`, `explicit_invariants`, `compile_time_discipline`
- Source intents: `hgcc:60493:f0878d26_60b8764d`
- Related cards: `HG-EXP-DD88F4A7BDC64693`

## `HG-EXP-AB528700F680487E` - Use canonical virtual-PHI lookup for one-block updates

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory maintainability cleanup; semantic equivalence must be established before replacing the traversal.`.
- Judgment: When the sole purpose of a private PHI traversal is to obtain one basic block's virtual PHI and mark its result for renaming, prefer a guarded get_virtual_phi call followed by mark_virtual_phi_result_for_renaming.
- Reviewer intent: Use the canonical lookup and renaming interfaces when a call site needs only one basic block's virtual PHI, avoiding a private traversal that reproduces the same operation.
- Desired quality: Concise, maintainable virtual-SSA updates whose absent-PHI handling and intended operation are explicit.
- Rationale: Current source confirms both canonical interfaces, but the captured excerpts do not show their direct composition. The replacement is justified only after local inspection proves that the wrapper contributes no ordering, multi-PHI processing, state, or validation beyond the canonical lookup.
- Scope: GIMPLE and SSA implementation changes containing a private scan solely to find one block's virtual PHI before scheduling its result for renaming.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-tensor-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `PHI`, `SSA`
- Applies by keywords: `get_virtual_phi`, `mark_virtual_phi_result_for_renaming`
- Applies by change_kinds: `implementation`
- Checks:
  - Search the changed call path for hand-written PHI iteration and list every semantic result it produces; apply the simplification only if the sole result is the block's virtual PHI.
  - Confirm get_virtual_phi is visible in the compilation unit and guard its null result before calling mark_virtual_phi_result_for_renaming.
  - Inspect every caller and verify that removing the wrapper loses no state, ordering requirement, validation, or processing of additional PHIs.
  - Build with checking enabled and run the affected SSA or loop tests; inspect an SSA dump if update behavior could change.
- Counterexamples:
  - The traversal must process every PHI, a selected ordered subset, or more than one virtual PHI.
  - The wrapper centralizes additional validation, mutation, logging, or state used by multiple callers.
  - The canonical lookup's absent-result behavior does not match the caller's required semantics.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:59832:3df1dd96_5471bf46`
- Related cards: `HG-EXP-38C5E234BA7064A5`, `HG-EXP-790E5A99F8B0365F`, `HG-EXP-878A98B412159443`, `HG-EXP-8FCD5093CACE6969`, `HG-EXP-A7FCC3B8AFCB9149`

## `HG-EXP-AF9227B9A12233F7` - Keep plugin-only support out of compiler core when stock compatibility is required

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required relocation when stock-compiler compatibility and plugin-only ownership are both established.`.
- Judgment: When a feature is intended to work with an unmodified compiler, do not add a core entry point whose only consumer is the plugin; keep the support plugin-local or use an existing public interface unless non-plugin ownership is demonstrated.
- Reviewer intent: Preserve stock-compiler deployability by placing support according to its actual consumers and ownership.
- Desired quality: A clean compiler-core boundary in which a plugin feature does not silently require a companion core patch.
- Rationale: A plugin-only core helper couples deployment to a patched compiler and leaves an interface in the wrong ownership domain. The frozen source search found no exact upstream API hit, which limits this to the evidenced stock-compatibility patch shape and does not prove that core changes are generally forbidden.
- Scope: Plugin features advertised for use with stock GCC when a patch introduces a GCC-core helper used only by that plugin.
- Applies by paths: `gcc/**/*.cc`, `gcc/**/*.h`, `plugin/**/*.cc`, `plugin/**/*.h`, `gcc/function.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `plugin`
- Applies by change_kinds: `interface`, `implementation`
- Checks:
  - Enumerate all callers of each new or visibility-expanded core helper and classify them as core, shared, or plugin-only.
  - Search existing public interfaces and shared plugin utilities by both symbol and operation before accepting a new core entry point.
  - Build or otherwise dependency-check the plugin against the stated stock compiler revision without the companion core change.
  - If core ownership is claimed, require documented non-plugin consumers and verify that relocation would not duplicate access to core-only state.
- Counterexamples:
  - A helper with established core callers and a stable shared contract can legitimately belong in compiler core.
  - A coordinated compiler API change is not ruled out when stock compatibility is not a requirement and the project explicitly accepts the dependency.
  - A plugin-local copy is inappropriate when it would duplicate complex core semantics or depend on private core invariants.
- Taste dimensions: `complete_migrations`, `ownership_clarity`, `reuse_existing_abstractions`
- Source intents: `hgcc:61074:32d6a7c1_ce753e5b`
- Related cards: `HG-EXP-0ED49CB6566DFC4C`, `HG-EXP-3ED87C1D8EB41B25`

## `HG-EXP-B10F44C3DE6E30B9` - Prove collection coverage before consolidating analyses

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Tentative consolidation suggestion; correctness-blocking if the proposed reuse reduces coverage.`.
- Judgment: Consolidate apparently duplicate scans only after proving that their input collections cover the same relevant statements; preserve the broader scan when a narrower collection omits access forms needed for a conservative decision.
- Reviewer intent: Remove genuinely duplicate analysis work without weakening conservative detection when similarly named scans operate over different domains.
- Desired quality: Efficient analysis reuse with explicit proof that consolidation preserves every relevant access case.
- Rationale: Reusing one result can remove repeated traversal and duplicated logic, but the reviewed type-level collection included pointer-plus-offset statements absent from field-level lists, so collapsing the scans could create false negatives. Frozen upstream verification found no exact API hit, and generic authoritative material does not establish the current plugin collections' equivalence, keeping this lesson case-specific.
- Scope: Structure-reorganization loop-use analysis where type-level and field-level access collections feed apparently duplicate detection scans.
- Applies by paths: `hcc1/*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `LOOP`
- Applies by keywords: `access_in_loop`, `get_most_frequent_field`, `srtype`, `srfield`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every population site for the type-level and field-level access collections and enumerate the statement forms admitted by each.
  - Compute or manually establish both set differences between the collections for representative functions, including pointer-plus-offset accesses.
  - Add or run a case whose only loop-relevant access is present at type level and verify that consolidation does not change the conservative analysis decision.
  - Confirm that any reused result has the same lifetime, invalidation boundary, and interpretation at both call sites.
  - Delete the broader scan only after the coverage comparison is empty for every access form the decision must recognize.
- Counterexamples:
  - Collections with the same element type or similarly named scan functions are not equivalent when they are populated at different abstraction levels.
  - If field-level lists omit pointer-plus-offset statements, replacing the type-level scan can introduce false negatives and is unsupported.
  - When equivalent coverage and lifetime are demonstrated, retaining two scans solely because they occur in different functions is unnecessary duplication.
- Taste dimensions: `reuse_existing_abstractions`, `explicit_invariants`
- Source intents: `hgcc-plugin:63210:3b16076a_6ee72207`
- Related cards: `HG-EXP-0EA73EDC94D59C1A`

## `HG-EXP-B51795B897533E8E` - Consider a named predicate for nearby direct zero checks

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `advisory local readability suggestion, contingent on target-branch equivalence`.
- Judgment: When a changed GIMPLE/IPA helper repeats direct \`tree_int_cst_equal\` calls against \`integer_zero_node\`, consider \`integer_zerop\` as a local readability cleanup only if the target branch establishes that it accepts the same operand shapes and preserves the exact test. Do not substitute it for logic that derives zero indirectly.
- Reviewer intent: Evaluate whether nearby direct comparisons against the integer-zero node can use the named zero predicate while preserving separate def-use reasoning.
- Desired quality: Readable, locally consistent direct zero checks with unchanged operand coverage and analysis behavior.
- Rationale: The source review proposed this substitution at several nearby direct checks as an optional cleanup. All instances came from one local file review, the supplied snapshot still contains the original calls, and the supplied verification records neither define \`integer_zerop\` nor establish equivalence. This supports a conditional local lesson, not a GCC-wide predicate preference or API claim.
- Scope: Repeated direct zero-node comparisons in changed C++ GIMPLE/IPA helpers in the same narrow plugin component, limited to operand shapes whose equivalence with the named predicate can be established; indirect zero inference is excluded.
- Applies by paths: `plugin/hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`
- Applies by keywords: `tree_int_cst_equal`, `integer_zero_node`, `integer_zerop`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate changed direct calls that compare a tree operand with \`integer_zero_node\` through \`tree_int_cst_equal\`, and separate them from code that follows defining statements or combines facts to infer zero.
  - Inspect the target branch's declaration or implementation of \`integer_zerop\` and verify its accepted operand domain and result for every operand shape at the candidate calls.
  - For each proposed replacement, compare the condition before and after to confirm that the same operands, Boolean operators, and short-circuit structure remain.
  - If multiple direct checks in the changed helper satisfy the verified contract, check that the chosen spelling is applied consistently without changing indirect-analysis paths.
- Counterexamples:
  - The target branch does not provide enough definition or contract information to establish that \`integer_zerop\` accepts the operand and asks the same question; retain the explicit comparison.
  - The code proves zero by following a defining statement or reasoning about an expression's operands rather than directly classifying the current operand; a predicate substitution would change the analysis.
  - The comparison intentionally preserves an equality or representation distinction not shown to match integer-zero classification; the readability preference does not apply.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:60493:89e67b4d_3410c0b9`, `hgcc:60493:d5434b37_ead29ea9`, `hgcc:60493:df929bd8_f6d49a1e`
- Related cards: `HG-EXP-16AFA3485D5508F4`, `HG-EXP-9DBF5B0072E40FA7`, `HG-EXP-9F2ED07F1ACFA972`

## `HG-EXP-B65DDA38F1F14C66` - Compare existing argument-lookup helpers before adding local traversal

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory refactoring suggestion; prefer proven reuse but do not require it across a semantic or dependency mismatch.`.
- Judgment: Before adding a local loop that maps a formal argument to its ordinal, search shared utilities and reuse a helper only after its index base, not-found result, chain traversal, null handling, and dependency contract are shown to match.
- Reviewer intent: Avoid maintaining another declaration-chain traversal when a compatible shared abstraction can provide the same parameter-index semantics.
- Desired quality: One reusable implementation of argument lookup with consistent indexing, edge-case handling, and dependency ownership.
- Rationale: Duplicated traversal can diverge on chain layout and edge cases, while a matching helper centralizes fixes; unconditional reuse can be equally harmful when contracts or dependencies differ.
- Scope: Function-argument index lookup added in C++ compiler-plugin passes. The frozen upstream search found no exact helper hit, so this is a search-and-compare lesson rather than a claim that the named helper exists in current GCC.
- Applies by paths: `plugin/**/ipa*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `get_fun_arg_idx`
- Applies by change_kinds: `implementation`
- Checks:
  - Search the current repository by likely helper names and by the operation of traversing function arguments to compute an index.
  - Compare the candidate helper and local loop for zero- or one-based indexing, not-found behavior, declaration-chain traversal, null inputs, and malformed or special declarations.
  - Verify that the helper's declaring header is safe and self-contained for the caller's dependency layer before adding the include.
  - After reuse or encapsulation, test first, middle, last, and absent arguments and compare results with the former traversal.
- Counterexamples:
  - Keep or encapsulate local logic when the available helper uses different indexing, skips declaration forms the caller needs, or introduces an unsuitable dependency.
  - The existence of a similarly named helper is not sufficient evidence that its semantics match.
- Taste dimensions: `reuse_existing_abstractions`, `local_consistency`
- Source intents: `hgcc:60493:226ba0c4_0aacb95c`
- Related cards: `HG-EXP-6D306BFC9CEFB77F`, `HG-EXP-87BFFE1CE331FFF8`, `HG-EXP-8CE06E97660FE744`, `HG-EXP-C4222E7854E42A3D`, `HG-EXP-FE270D9B148A7C16`

## `HG-EXP-B7E4F78B46B2543D` - Use One Membership Definition for Trace Details and Totals

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `substantive refactoring request when identical membership is established`.
- Judgment: When detailed output and aggregate statistics consume the same nonempty linked trace, derive both from one traversal with one termination rule, process the terminal member exactly once, and emit the aggregate after the walk.
- Reviewer intent: Keep detailed trace output and aggregate statistics synchronized by deriving them from one explicit member sequence.
- Desired quality: A complete trace walk that processes each intended member exactly once and uses the same membership semantics for details and totals.
- Rationale: Duplicated walks with different stopping conditions can omit, duplicate, or inconsistently account for the terminal member, while special last-member formatting creates another divergent path. The frozen current-source search found no exact implementation hit and does not establish the current linked-trace representation, so nonemptiness, ordering, and membership equivalence must be proven in the reviewed code.
- Scope: GCC C++ trace diagnostics over a nonempty linked block chain where detail membership and aggregate membership are intended to be identical; excludes deliberately different subsets, empty chains, and stateful multi-phase walks.
- Applies by paths: `gcc/**/*.cc`, `gcc/bb-reorder.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `DIAGNOSTICS`
- Applies by keywords: `aux`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate every traversal of the linked trace and record each loop's start node, continuation condition, advance operation, and resulting member sequence.
  - For one-member and multi-member traces, verify the detailed output lists every intended block once and the aggregate includes exactly the same members.
  - Prove the chain is nonempty before using a do-while traversal; otherwise retain an empty-safe form.
  - Check whether either original pass mutates state or relies on a different order; consolidate only after preserving those effects or proving they are absent.
  - Verify separators and terminal formatting use the common output path rather than a special last-member branch.
- Counterexamples:
  - Two passes intentionally computing different subsets or snapshots should not be merged merely because both follow the same links.
  - A possibly empty chain makes an unconditional do-while traversal unsafe unless nonemptiness is established first.
  - Separate traversals can be justified when the first mutates state required by the second or when output order must differ.
- Taste dimensions: `explicit_invariants`, `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:63642:fcd2c9c6_5cb6c43b`
- Related cards: `HG-EXP-CB7B1C7D3DAB9F0C`

## `HG-EXP-B841857CE644E18F` - Keep Validation Ownership at One Boundary

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required when the predicates and failure semantics are demonstrably identical`.
- Judgment: When a callee validates a precondition and returns a safe failure result, its caller should not repeat the identical predicate unless the caller needs that fact for an independent invariant, side effect, or diagnostic.
- Reviewer intent: Confirm which helper owns statement-shape validation, then remove a caller-side predicate only when it duplicates the helper's complete check and failure behavior.
- Desired quality: One authoritative validation path, simpler callers, and no drift between equivalent predicates.
- Rationale: Duplicated predicates add work and can diverge as the callee's accepted inputs change. The frozen upstream snapshot contains no exact hit for the reviewed helper, so this remains a narrow ownership lesson rather than a claim about current GCC implementation.
- Scope: Loop-analysis callers of a helper that safely rejects an unsuitable guard statement. It excludes checks serving another operation or contract. No exact helper occurrence was found in the frozen current source.
- Applies by paths: `gcc/tree-ssa-loop-manip.cc`, `gcc/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `loop_guard_p`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Compare the caller predicate with the callee implementation branch-for-branch, including accepted statement kinds, null handling, and the failure return value.
  - Trace uses between the caller check and the call; retain the check if a cast, dereference, diagnostic, or other independent operation relies on it.
  - Exercise both an accepted guard and a rejected statement shape and confirm that calling the helper directly preserves behavior.
- Counterexamples:
  - The caller dereferences or casts the value before invoking the callee, so its earlier type check protects a distinct operation.
  - The caller deliberately reports a different diagnostic or enforces a stronger invariant than the callee's acceptance test.
- Taste dimensions: `explicit_invariants`, `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:63979:cc1294e2_f2cb3592`
- Related cards: `HG-EXP-13D092EEB3F7EC73`, `HG-EXP-878A98B412159443`, `HG-EXP-B9CCD13D76D84057`, `HG-EXP-CB5F44315D6B23C5`, `HG-EXP-D5C85DF41E94A50E`

## `HG-EXP-B95320DFFCFE87FA` - Store value-semantic records directly in RAII vectors

- Lifecycle: `active`; kind: `taste`; generality: `gcc_domain`; enforcement: `Representation recommendation, not a blanket prohibition on pointer storage.`.
- Judgment: Prefer auto_vec\<T\> value storage for a collection of small records when T satisfies the container's value requirements and no element needs a stable address, shared identity, polymorphism, or an independent lifetime.
- Reviewer intent: Remove allocation and pointer ownership that provide no required identity or lifetime semantics.
- Desired quality: Simple ownership with fewer allocations, less indirection, and automatic cleanup.
- Rationale: Direct storage makes ownership explicit and removes per-element allocation, pointer failure modes, and manual cleanup. Current source confirms that auto_vec value storage is an established GCC idiom, while those hits do not prove that an arbitrary record is suitable; the type's semantics and all address uses still require inspection.
- Scope: GCC-style C++ collections of small record objects whose semantics permit direct ownership by an established RAII vector.
- Applies by paths: `hcc1/tree-small-loop-precunroll.cc`, `hcc1/tree-*.cc`, `gcc/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `auto_vec`, `reduction`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the element type for copy, move, destruction, alignment, and relocation requirements imposed by the current auto_vec API.
  - Search for every stored pointer use and determine whether callers rely on stable addresses, object identity, polymorphism, ownership transfer, or lifetime beyond the vector.
  - Trace allocation and cleanup across success, early-return, and failure paths; verify that direct storage removes the corresponding manual ownership operations.
  - Build the affected targets and run relevant tests under checking or memory instrumentation to detect invalid references or lifetime regressions.
- Counterexamples:
  - Elements are non-copyable or otherwise do not satisfy the container's representation requirements.
  - Callers retain element addresses across vector growth or depend on shared identity or polymorphic dispatch.
  - Each object has an independent lifetime or ownership is intentionally transferred outside the collection.
- Taste dimensions: `ownership_clarity`, `explicit_invariants`
- Source intents: `hgcc-plugin:63219:e1e0de6d_fe877667`
- Related cards: `HG-EXP-5378BF1A4BDBEB99`, `HG-EXP-63904281D232A8DA`, `HG-EXP-7BD99ED389ACBFB9`, `HG-EXP-BA0E5CD5BD746385`, `HG-EXP-EEC2A53CB5A02691`

## `HG-EXP-B9CCD13D76D84057` - Do not revalidate guaranteed transformation preconditions

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required_cleanup`.
- Judgment: A downstream transformation may omit an eligibility check only when every path to it has already established the same precondition and no intervening mutation can invalidate the result; otherwise validation must remain at the callable boundary.
- Reviewer intent: Keep transformation eligibility policy at its owning analysis boundary and prevent downstream copies from drifting or repeating work.
- Desired quality: A single, explicit source of truth for transformation eligibility without redundant validation.
- Rationale: Duplicating an established check adds control flow and maintenance cost while allowing analysis and transformation copies to diverge. The current-source record found no exact API match, so the historical outcome does not establish that current code contains the duplication.
- Scope: Paired loop-analysis and transformation paths in which analysis hands a validated eligibility result directly to a downstream transformation.
- Applies by paths: `gcc/tree-ssa-loop-manip.cc`, `gcc/tree-ssa-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `TODO_update_ssa`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate every caller and control-flow path into the transformation and verify that each passes through the owning eligibility check.
  - Compare the upstream and downstream predicates condition by condition to establish that the latter is a duplicate rather than an additional safety check.
  - Trace IR mutations between analysis and transformation and confirm that none invalidates the established result.
  - After removing a duplicate, run tests that cover both eligible and ineligible loops and confirm that no direct caller bypasses validation.
- Counterexamples:
  - A separately callable transformation must retain validation when callers can bypass the preceding analysis.
  - A transformation running after CFG, SSA, or loop changes must revalidate any precondition those changes can invalidate.
  - A downstream check that enforces a distinct safety property is not redundant merely because it uses similar operands.
- Taste dimensions: `reuse_existing_abstractions`, `local_consistency`, `evidence_for_cost_decisions`
- Source intents: `hgcc:62594:7591cd9b_a3ccb51e`
- Related cards: `HG-EXP-00BE5B90A07ED678`, `HG-EXP-115A73D23A46C90A`, `HG-EXP-3854A222DF37EFB0`, `HG-EXP-878A98B412159443`, `HG-EXP-B841857CE644E18F`, `HG-EXP-CB5F44315D6B23C5`, `HG-EXP-D4294DCDFB3DC817`, `HG-EXP-D5C85DF41E94A50E`, `HG-EXP-EB3290B46B0F53A9`

## `HG-EXP-BA0E5CD5BD746385` - Group co-owned per-loop records behind one owner

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `Recommended structural refactor when fragmented ownership or repeated lookup is demonstrated; the exact storage representation is negotiable.`.
- Judgment: When a pass exclusively owns several records keyed by the same loop and their lifetimes coincide, expose them through one per-loop state object and one teardown boundary; use loop auxiliary storage only after proving that it is available to that pass.
- Reviewer intent: Keep related loop-local state coherent, directly accessible, and subject to one ownership and teardown policy.
- Desired quality: Coherent ownership, predictable cleanup, and low-overhead access for related per-loop records.
- Rationale: Parallel loop-keyed maps repeat lookups and allow related entries to diverge or be released piecemeal. Current GCC source also shows a coherent pass-owned auto_vec indexed by loop number, demonstrating that loop auxiliary storage is an option rather than a universal requirement.
- Scope: Optimization passes with several related records keyed by GCC loop identity and owned by one pass.
- Applies by paths: `hcc1/*.cc`, `hcc1/ipa-array-remap.cc`, `gcc/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `IPA`, `SSA`
- Applies by keywords: `loop_info`, `aux`, `hash_map`, `auto_vec`
- Applies by change_kinds: `implementation`
- Checks:
  - Inventory every map, vector, or auxiliary object keyed by the same loop and compare their owners and required lifetimes.
  - Inspect all readers and writers of loop auxiliary storage before assigning it to the pass.
  - Verify that construction and teardown cover all related records together on normal, early-return, and failure paths.
  - Compare the proposed object with a pass-owned vector indexed by loop number and choose the representation that preserves one coherent owner with the required access cost.
- Counterexamples:
  - A pass-owned auto_vec indexed by loop number is a valid alternative when it provides coherent state and bounded teardown without claiming loop auxiliary storage.
  - Do not use loop auxiliary storage when another facility owns it, when the records have different lifetimes, or when the data must outlive the loop or pass.
- Taste dimensions: `ownership_clarity`, `local_consistency`
- Source intents: `hgcc-plugin:63087:4cc50336_67a007ca`
- Related cards: `HG-EXP-18386B9D03934620`, `HG-EXP-18C773F0419B8010`, `HG-EXP-2142B705ED28C302`, `HG-EXP-5378BF1A4BDBEB99`, `HG-EXP-74FFDF54549B11C2`, `HG-EXP-7BD99ED389ACBFB9`, `HG-EXP-980C71BD57760FC1`, `HG-EXP-B95320DFFCFE87FA`

## `HG-EXP-BB376910B0DC4D84` - Centralize semantically identical field classification

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Recommended refactoring after semantic equivalence of the duplicated paths has been demonstrated.`.
- Judgment: Adjacent branches that differ only in how they obtain a starting expression should not duplicate the same address unwrapping, record-field lookup, and eligibility checks; centralize that classification after proving the checks are semantically identical.
- Reviewer intent: Prevent equivalent argument forms from acquiring divergent tree-walking and transformation-safety decisions.
- Desired quality: One maintainable implementation of shared address-to-field classification, with branches limited to obtaining their distinct inputs.
- Rationale: Duplicated nontrivial classification logic can drift when one copy gains a new accepted form, rejection, or bug fix, causing equivalent inputs to receive inconsistent optimization decisions.
- Scope: Adjacent call-argument branches in C++ IPA transformations that repeat nontrivial address-to-field classification and identical eligibility decisions. The no-exact-hit record means current upstream source does not verify that duplication; the cited checklist supports reviewing repeated logic, not this historical implementation claim.
- Applies by paths: `hcc1/ipa-struct-reorg.cc`, `hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `ADDR_EXPR`, `FIELD_DECL`
- Applies by change_kinds: `implementation`
- Checks:
  - Normalize each branch to its starting expression and compare the subsequent node kinds, unwrapping steps, failure returns, side effects, and eligibility conditions.
  - Extract a helper only if those semantics match, passing the distinct starting expression as its input.
  - Verify that each original branch performs only form-specific input extraction before invoking the shared classifier.
  - Run positive and negative cases for every argument form and compare the resulting field classification and pass decision.
  - Search the surrounding subsystem for a third copy or an existing helper before introducing a new abstraction.
- Counterexamples:
  - Keep paths separate when they accept different tree forms, apply different alias rules, or intentionally fail with different policy.
  - A helper requiring mode flags for every semantic difference may obscure the distinction rather than remove duplication.
  - Trivial repeated expressions may be clearer inline when extraction adds indirection without reducing maintenance risk.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63228:fc2d08ce_1f66ff22`
- Related cards: `HG-EXP-2A3593FCF3863CC3`, `HG-EXP-4E2F710E8EF50522`, `HG-EXP-8CE06E97660FE744`, `HG-EXP-F5570AA6911F0C3D`

## `HG-EXP-BBE170666180A46B` - Alias recurring scheduler resource combinations selectively

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory maintainability refactoring; require no alias for one-off or semantically distinct expressions.`.
- Judgment: Within one scheduler model, prefer a local named alias for a composite resource expression only when the exact combination recurs with identical scheduling semantics and the alias makes reservations easier to compare.
- Reviewer intent: Reduce drift and improve readability when one composite scheduler resource expression recurs with identical meaning.
- Desired quality: A scheduler model with recognizable names for genuinely repeated resource combinations and no abstraction of semantically distinct expressions.
- Rationale: Repeated expanded expressions make long reservations difficult to scan and can drift during maintenance, but aliases for one-offs or subtly different combinations obscure rather than clarify. Frozen-source verification found no exact API match, so this remains a narrow refactoring taste contingent on an established local alias facility.
- Scope: The same patch shape as repeated composite FPU resource expressions within one DFA scheduler model.
- Applies by paths: `gcc/config/**/*.md`, `gcc/config/i386/chengdu.md`
- Applies by languages: `text`
- Applies by ir: `RTL`, `TARGET`
- Applies by keywords: `chengdu-fpu0`, `chengdu-fpu2`
- Applies by change_kinds: `implementation`
- Checks:
  - Inventory changed composite resource expressions, normalize only insignificant formatting, and count exact recurrences.
  - For each proposed alias, compare resource units, alternatives, multiplicity, timing, and surrounding reservation semantics at every use.
  - Use the model's existing local alias mechanism only when all occurrences are equivalent, then search the touched model for residual expanded duplicates.
  - Regenerate or build the relevant scheduler and run focused target tests to verify that replacing expressions with aliases does not change scheduling behavior.
- Counterexamples:
  - A one-off composite expression should remain inline when a name would add indirection without reuse.
  - Combinations that contain different units, multiplicities, alternatives, or timing semantics must not share an alias merely because they look similar.
- Taste dimensions: `abstraction_threshold`, `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:60130:8dd2bee4_af40c7c6`
- Related cards: `HG-EXP-F3A10C1BBA2A4E8C`

## `HG-EXP-BCE4A1434334E3E8` - Use insert-or-access when absence must create map state

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Suggested and accepted as a concrete refactor; require it only when insertion intent, construction behavior, and retained validation are verified.`.
- Judgment: When a missing key must create map state and subsequent behavior differs for new and existing entries, use get_or_insert once, initialize the returned entry only on the new-entry branch, and preserve required existing-entry validation.
- Reviewer intent: Make reviewers prefer a single established map operation when the algorithm must access an entry, create it if absent, and retain distinct new-entry and existing-entry behavior.
- Desired quality: Idiomatic map updates with one table operation, direct access to stored state, and explicit initialization and validation branches.
- Rationale: A failed lookup followed by a separate insertion repeats table work and splits creation from access to the stored object. Frozen current source contains multiple get_or_insert uses, including uses with an existence flag, but those examples do not prove universal superiority or establish that default construction is harmless for every value type.
- Scope: GCC-style hash maps in plugin IPA code where a missing key must create state and behavior differs between new and existing entries.
- Applies by paths: `hcc1/**/*.cc`, `hcc1/ipa-array-remap.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `get_or_insert`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm that absence is supposed to create an entry rather than report or propagate failure.
  - Read the map API contract to verify the lifetime of the returned reference and the meaning of its existence flag.
  - Trace value construction for cost and side effects, including any default construction performed by get_or_insert.
  - Verify that initialization occurs only for a newly inserted entry and that existing-entry consistency checks remain in their original branch.
  - Count table operations on both absent-key and present-key paths before and after the proposed refactor.
- Counterexamples:
  - Insertion is not permitted when the key is absent.
  - Constructing a default value has material cost or side effects that must be deferred.
  - The existing-entry path intentionally uses a different ownership or synchronization protocol that cannot share the returned reference.
- Taste dimensions: `reuse_existing_abstractions`, `evidence_for_cost_decisions`, `explicit_invariants`
- Source intents: `hgcc-plugin:64799:5ff76317_32a7950d`

## `HG-EXP-BEFB2CDC4DE1BDD1` - Demand Evidence Before Adding an Operation Hierarchy

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `exploratory_review_question`.
- Judgment: When several operation handlers share control-flow construction but differ in required actions, consider a common interface only if it removes repeated dispatch or duplicated behavior and the protocol is stable.
- Reviewer intent: Test whether shared control-flow construction and operation-specific behavior form a stable abstraction boundary without prescribing class machinery prematurely.
- Desired quality: Low coupling and useful reuse without hierarchy or indirection that exceeds the demonstrated variation.
- Rationale: A focused interface can localize operation-specific behavior, but a hierarchy is not valuable merely because several cases exist. No exact upstream counterpart was found, and the historical suggestion was exploratory, so reviewers should demand concrete duplication and a stable protocol before recommending the abstraction.
- Scope: Memory-specialization implementations that combine shared CFG construction with several operation-specific behaviors.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`
- Applies by keywords: `memcpy`, `memset`, `memcmp`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - List the shared construction steps and the operation-specific steps for every handler; identify actual duplicated branches or behavior.
  - Sketch the smallest proposed interface and verify that each operation supplies meaningful implementations of its required methods.
  - Compare the proposed interface with an enum-driven procedural design by counting call sites, dispatch sites, duplicated logic, and ownership transitions.
  - Check whether the expected protocol is stable across all current operations rather than inferred from a single implementation.
- Counterexamples:
  - A one-off local choice with no repeated behavior does not justify a class hierarchy.
  - Handlers whose state, lifetime, or sequencing differ substantially may become more coupled when forced behind one interface.
  - An interface with one meaningful implementation and several trivial adapters is not demonstrated reuse.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63281:d9cf5484_24c0838a`
- Related cards: `HG-EXP-252AFD32B6655FC5`, `HG-EXP-DB09E67A7E22C795`, `HG-EXP-F3A10C1BBA2A4E8C`, `HG-EXP-FF47701F0103F90D`

## `HG-EXP-C28D7FA369C537FC` - Hoist stable expensive lookups to their invariant scope

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Non-blocking performance and code-structure suggestion after invariance is demonstrated.`.
- Judgment: Move a repeated lookup out of inner traversal loops when all of its inputs and backing mappings remain unchanged there, keeping it inside the nearest enclosing scope that can invalidate the result.
- Reviewer intent: Avoid repeated analysis work and make the lifetime of a lookup result correspond to the scope in which its inputs remain stable.
- Desired quality: Efficient nested traversal with visibly invariant data computed once at the narrowest safe enclosing scope.
- Rationale: Computing a scan-backed lookup for each inner statement hides its per-node invariance and can multiply compile-time work. Frozen upstream verification found no exact API hit, so the lesson remains tied to this nested-analysis shape; generic performance guidance supports avoiding repeated scans but does not prove this lookup's current cost or purity.
- Scope: Nested basic-block and statement traversal under a per-call-graph-node analysis where the function mapping remains stable for that node.
- Applies by paths: `hcc1/*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `IPA`
- Applies by keywords: `find_function`, `cnode`
- Applies by change_kinds: `implementation`
- Checks:
  - Map the surrounding loop nest and identify the nearest scope in which every lookup argument is defined and unchanged.
  - Inspect calls and mutations inside the proposed hoisting boundary for any operation that can update or invalidate the backing function mapping.
  - Place the lookup inside the per-node scope but before the basic-block or statement loops, preserving existing null or failure handling.
  - Instrument or statically count lookup executions on a multi-block function and verify that the revised code performs at most one lookup per stable node.
  - Run the affected analysis tests and compare transformation decisions before and after the move.
- Counterexamples:
  - If an inner-loop mutation can change the mapping or lookup result, hoisting across that mutation is invalid.
  - If the lookup is currently executed only on a rare conditional path, unconditional hoisting may increase work and requires measurement.
  - A stateful lookup whose calls have observable side effects cannot be treated as a pure invariant expression.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63210:383a0d0b_2e7545e6`

## `HG-EXP-C4222E7854E42A3D` - Make transplanted compiler logic traceable

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `maintainability suggestion`.
- Judgment: When compiler-pass functions are copied or adapted rather than shared, identify their upstream counterparts and document material local departures at the copied implementation.
- Reviewer intent: Let maintainers identify borrowed compiler-pass functions and distinguish intentional local adaptations from accidental drift.
- Desired quality: Maintainable synchronization of duplicated compiler logic through explicit provenance and divergence documentation.
- Rationale: Without provenance and divergence markers, maintainers can miss relevant upstream changes or mistake intentional differences for accidental drift. The current-source lookup found no exact hit, and the available review checklist supports searching existing helpers and history but does not prescribe a particular provenance-marker scheme, so the lesson is confined to recognizable copied pass logic.
- Scope: GCC-plugin pass functions recognizably copied or adapted from an SSA compiler pass, especially when local modifications make synchronization non-mechanical.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `SSA`
- Applies by keywords: `ifcombine`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare newly added pass functions with existing compiler implementations by symbol, operation, and distinctive control-flow shape.
  - For every copied or adapted function, verify that a nearby marker identifies the counterpart precisely enough to find it again.
  - Diff each marked copy against its current counterpart and verify that material local departures are explained as intentional.
  - Check that the chosen provenance and modification markers are applied consistently across all copied functions in the patch.
- Counterexamples:
  - Independently designed code that merely solves a similar problem does not need copied-code provenance.
  - Logic invoked through a shared helper remains traceable through that helper and does not require duplicate origin annotations at every call site.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`, `provenance_traceability`
- Source intents: `hgcc:60493:0cfd4aa1_8f7fc8e9`
- Related cards: `HG-EXP-B65DDA38F1F14C66`, `HG-EXP-FE270D9B148A7C16`

## `HG-EXP-C59DBF8BEF1BEC7D` - Unify Shared Accounting Across Ordinary and Terminal Paths

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Direct refactoring request for a demonstrably duplicated accounting sequence; do not require extraction based on superficial similarity alone.`.
- Judgment: When ordinary and terminal lifecycle paths perform the same elapsed-time calculation, entry creation, and statistic update, extract that shared accounting into one helper while retaining caller-specific gating, state transitions, and formatting at each call site.
- Reviewer intent: Keep ordinary and terminal pass-timing paths on one implementation so their accounting cannot drift.
- Desired quality: One maintainable accounting sequence with caller-specific policy left at the call sites.
- Rationale: Duplicated accounting can diverge when allocation, counters, extrema, or elapsed-time rules change, causing the terminal result to differ from ordinary results and increasing maintenance effort.
- Scope: Plugin pass-timing utilities with duplicated previous-pass accounting in an ordinary callback and a terminal summary path.
- Applies by paths: `hcc1/passes-plugin-utils.cc`, `hcc1/*-plugin-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `pass_timer_callback`, `pass_timer_print_summary`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare the two paths statement by statement and identify the exact common sequence for elapsed-time calculation, record lookup or creation, and statistic updates.
  - Verify that enablement checks, current-pass transitions, final-summary policy, and output formatting remain outside the extracted helper unless they are genuinely identical invariants.
  - Search both callers after extraction and confirm that no second copy of the shared accounting sequence remains.
  - Exercise an ordinary transition and terminal-summary transition with equivalent timing data and compare the resulting counts, totals, and extrema.
- Counterexamples:
  - The blocks look similar but measure different intervals, update different statistics, or require deliberately different ordering.
  - One path only formats an already-computed result and does not duplicate accounting state changes.
  - Extraction would require a large set of mode flags that obscures rather than isolates the common operation.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:64139:f471f9fe_cf725d18`
- Related cards: `HG-EXP-64932F1C0EE9129C`, `HG-EXP-6D306BFC9CEFB77F`

## `HG-EXP-C5DD6F13DB396BB3` - Give aliased analysis objects one owning collection

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `strong correctness recommendation`.
- Judgment: When multiple raw-pointer collections contain aliases to the same allocated analysis objects, designate one collection as the owner and treat the others as borrowed views unless an explicit transfer or shared-ownership protocol proves otherwise.
- Reviewer intent: Separate one owning collection from narrower borrowed views when several vectors alias the same allocated analysis objects.
- Desired quality: Explicit single ownership, exactly-once destruction, and complete cleanup on every exit path.
- Rationale: Independent deletion through aliased collections can double-free an object, while removing it from every presumed owner can leak it. Current source shows \`data_reference_p\` vectors and a dedicated cleanup routine, but the excerpts do not establish a universal ownership layout; the strong recommendation applies only after an object-level ownership trace demonstrates this aliasing shape.
- Scope: Loop-analysis implementations where several raw-pointer vectors hold overlapping subsets of the same allocated data-reference objects.
- Applies by paths: `hcc1/tree-loop-type-promotion.cc`, `hcc1/tree-loop-*.cc`, `gcc/gimple-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `data_reference`, `data_reference_p`, `data_refs`
- Applies by change_kinds: `implementation`
- Checks:
  - Create an ownership table for every allocation showing its creator, sole owner, borrowed collections, erasure sites, and destruction site.
  - Trace success, early-return, and failure paths and verify that the owning collection releases every object exactly once.
  - Verify that borrowed views are destroyed or become unreachable before the owner releases their elements and that none dereference an element afterward.
  - Exercise objects present in multiple views under address and leak sanitizers when supported, including failure and partial-analysis paths.
- Counterexamples:
  - The collections contain independently allocated clones rather than aliases.
  - Reference counting, smart ownership, or a documented transfer protocol permits multiple containers to participate safely in lifetime management.
  - A borrowed collection outlives the proposed owner, requiring a different lifetime arrangement rather than merely relabeling it non-owning.
- Taste dimensions: `deterministic_configuration`, `explicit_invariants`, `ownership_clarity`
- Source intents: `hgcc-plugin:63331:73c0aaaf_ff419897`
- Related cards: `HG-EXP-7BD7E184C3934012`, `HG-EXP-833EF49BF223B6F6`, `HG-EXP-86CA5D291138F79C`, `HG-EXP-D5AA5B734936BE93`, `HG-EXP-F158C3EC2B0B9134`

## `HG-EXP-C65C405213435994` - Follow ownership contracts when removing analysis objects

- Lifecycle: `active`; kind: `invariant`; generality: `gcc_domain`; enforcement: `Block either added cleanup or omitted cleanup when exactly-once ownership cannot be demonstrated.`.
- Judgment: Removing an object reference from a container does not by itself prove that ownership transfers or ends. Trace the current API's ownership contract and add explicit release only when no remaining owner will release the object.
- Reviewer intent: Prevent both leaks and double frees by identifying the actual owner before adding cleanup around container removal.
- Desired quality: Compiler analysis objects have one demonstrable lifetime owner and are released exactly once.
- Rationale: Blindly omitting cleanup can leak an object, while blindly freeing a removed pointer can double free it if a parent analysis object, arena, garbage collector, or owning container still controls its lifetime.
- Scope: C++ compiler code that removes pointer-like analysis objects from vectors, maps, or related containers. The conclusion depends on the concrete API contract rather than the container operation alone. The frozen source search found no exact candidate API hit and does not verify the historical ownership report.
- Applies by paths: `**/*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `free`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the object's allocation site, declared owner, container element semantics, and every destruction path before changing cleanup.
  - Search for all release sites for the same object and verify that exactly one is reachable on success, early return, and failure paths.
  - Exercise both retained and removed-object paths under an address sanitizer or suitable checking build and inspect for leaks, use-after-free, and double free.
  - If ownership is implicit, document or assert the lifetime mechanism at the mutation site before accepting either explicit cleanup or its omission.
- Counterexamples:
  - Erasing an element from an owning RAII container already destroys it, so an additional explicit free is incorrect.
  - A non-owning vector is the last reference after removal and the API transfers cleanup responsibility to the caller, so explicit release is required.
- Taste dimensions: `ownership_clarity`, `explicit_invariants`
- Source intents: `hgcc-plugin:63331:624884d2_a4ad42bc`
- Related cards: `HG-EXP-A4165F88044C4BBA`, `HG-EXP-DD88F4A7BDC64693`, `HG-EXP-E135E1D9935FA1B5`

## `HG-EXP-C6A00CD6B901FB5E` - Keep one dominating normalization point

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `requested`.
- Judgment: Treat an early clamp as redundant when an equivalent later clamp dominates every use of the adjusted value; remove it only after proving that the unclamped intermediate is safe and unobservable.
- Reviewer intent: Avoid duplicated bounding logic when one common clamp already governs every use of an adjusted value.
- Desired quality: A single, obvious normalization point with no redundant or diverging limit logic.
- Rationale: Duplicate clamps obscure data flow and can diverge when limit logic changes. A single later normalization is clearer only if there is no intervening use and the raw adjustment cannot overflow or violate another precondition. The frozen upstream snapshot found no exact API hit, so this remains a narrow duplicated-clamp smell rather than a claim about current GCC code.
- Scope: Size-adjustment paths in x86 feature modeling where an early saturation appears before an unconditional common saturation.
- Applies by paths: `gcc/config/i386/*.cc`, `gcc/config/i386/i386-features.cc`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `param_inline_asm_size`, `size`
- Applies by change_kinds: `implementation`
- Checks:
  - Build the adjusted value's def-use sequence and list every read between the early and later clamps.
  - Verify on the control-flow graph that the later clamp executes on every path before any observable use and that both clamps use equivalent bounds and comparison semantics.
  - Check the unclamped addition for signed overflow, wraparound, allocation limits, indexing constraints, and other numeric-safety preconditions.
  - Run boundary tests below, at, and above the limit on the adjusted path and compare the normalized value before and after simplification.
- Counterexamples:
  - Keep an early clamp when an intervening allocation, index, loop bound, or other operation requires the bounded value.
  - Two clamps are not redundant when they enforce different domains, limits, types, or side effects.
  - Do not expose an overflowing intermediate merely because a later clamp would bound the mathematical result.
- Taste dimensions: `single_normalization_point`, `reuse_existing_abstractions`, `explicit_invariants`
- Source intents: `hgcc:62082:43d61839_bb7f281a`
- Related cards: `HG-EXP-06EAEF9F3A1B68EA`, `HG-EXP-1E15013E1DFF9DAE`

## `HG-EXP-CB5F44315D6B23C5` - Share loop-condition extraction only across matching contracts

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Refactoring suggestion for consistency and maintainability, not a stated correctness blocker.`.
- Judgment: When two loop-unrolling paths interpret the same GIMPLE loop condition under the same contract, duplicated induction-variable extraction is a review smell and should be shared; keep implementations separate when accepted forms, operand handling, or failure semantics intentionally differ.
- Reviewer intent: Prevent parallel loop-unrolling paths from drifting in how they recognize a condition and select its induction variable, while preserving intentional semantic differences.
- Desired quality: One locally shared implementation for genuinely identical loop-condition extraction semantics.
- Rationale: Parallel matchers can drift in supported opcodes, swapped-operand handling, or rejection behavior and make validation disagree with transformation. No exact current-source helper hit was found, so this card identifies a narrow same-patch duplication pattern rather than asserting that current upstream GCC contains the historical duplication.
- Scope: Same-patch changes to multiple loop-unrolling helpers that duplicate induction-variable discovery from an equivalent loop-condition representation.
- Applies by paths: `gcc/tree-ssa-loop-manip.cc`, `gcc/tree-ssa-loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`, `LOOP`
- Applies by keywords: `insert_skip_epilog_loop`
- Applies by change_kinds: `implementation`
- Checks:
  - Search the affected loop-transformation files for existing helpers that already extract an induction variable from the same condition representation.
  - Build a behavioral matrix for each duplicate block covering accepted RHS codes, induction variable on either operand, returned value, and rejection behavior.
  - Extract shared logic only if the matrices match, or explicitly reconcile and test any intended contract change first.
  - Run targeted tests through every caller for left- and right-hand induction variables, supported conditions, and unsupported conditions.
- Counterexamples:
  - Two visually similar matchers should remain separate when one accepts swapped operands or additional loop forms that the other must reject.
  - A shared helper that needs caller-specific flags for most decisions may obscure rather than consolidate the contracts.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:62594:1e8c3faf_934ace6e`
- Related cards: `HG-EXP-115A73D23A46C90A`, `HG-EXP-135826E0EEB8489D`, `HG-EXP-2DF4466648635AE9`, `HG-EXP-38C5E234BA7064A5`, `HG-EXP-3ED87C1D8EB41B25`, `HG-EXP-64932F1C0EE9129C`, `HG-EXP-6D306BFC9CEFB77F`, `HG-EXP-751554A57F72A9B7`, `HG-EXP-98C468EC439A9E8A`, `HG-EXP-B841857CE644E18F`, `HG-EXP-B9CCD13D76D84057`, `HG-EXP-D5C85DF41E94A50E`, `HG-EXP-D8C4CEF29057C82E`

## `HG-EXP-CB7B1C7D3DAB9F0C` - Check for Domain-Native Probability Rendering

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `advisory until the current rendering API is confirmed`.
- Judgment: When GCC diagnostics render profile_probability, first verify whether the current type exposes a canonical textual formatter; if it does, prefer that formatter to manual state filtering and floating-point conversion of the internal scale.
- Reviewer intent: Prevent diagnostic code from duplicating a probability type's scale, precision, and special-state semantics.
- Desired quality: Consistent probability diagnostics produced through a current domain-native rendering contract when one exists.
- Rationale: Manual conversion embeds representation knowledge, can lose precision or omit special states, and can drift from other diagnostics. Current-source excerpts confirm continued use of profile_probability but do not expose its text-rendering contract, so they cannot establish that any historical formatter still exists; the reusable judgment must remain a narrow review question.
- Scope: GCC C++ diagnostic or logging changes that manually serialize profile_probability values; excludes probability computation and externally mandated formats.
- Applies by paths: `gcc/**/*.cc`, `gcc/bb-reorder.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `DIAGNOSTICS`
- Applies by keywords: `profile_probability`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the current profile_probability declaration and list any supported dump, print, or string-rendering interfaces before approving manual conversion.
  - Search current diagnostic call sites for the established rendering pattern and compare their handling of every state represented by the type.
  - If a native formatter exists, compare its output with the proposed manual path for ordinary, boundary, and special states and remove duplicated scale or state logic.
  - Identify the consumer's exact output contract; retain a distinct conversion only when that contract requires a representation the native formatter does not provide.
- Counterexamples:
  - Probability arithmetic and comparisons operate on the domain value and are not textual-rendering sites.
  - An external interface with a specified percentage syntax may require an explicit conversion even when an internal diagnostic formatter exists.
  - If the current type has no suitable textual formatter, this card alone does not justify inventing or assuming one.
- Taste dimensions: `diagnostic_precision`, `explicit_invariants`, `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:63642:92225d2b_7d5f0739`
- Related cards: `HG-EXP-B7E4F78B46B2543D`

## `HG-EXP-CD58F0AD3545A079` - Use a dedicated typed-one constructor when semantics match

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking API-idiom suggestion, conditional on confirming a current dedicated helper with identical typed value semantics.`.
- Judgment: When a GIMPLE operand needs integer one for an already-known tree type, prefer an established dedicated typed-one constructor over generic literal construction after confirming that both produce the same type and value.
- Reviewer intent: Make known typed constants immediately recognizable by using the narrowest established IR constructor whose semantics match the required value and type.
- Desired quality: Concise, idiomatic constant construction that communicates the one-valued invariant without changing its representation.
- Rationale: A specialized constructor can remove boilerplate and make the operand's invariant visible at the call site. Verification found no exact current-source API match, so the card neither asserts that a particular helper still exists nor permits guessing its spelling; reviewers must establish the current helper and semantic equivalence first.
- Scope: GCC-plugin GIMPLE construction sites that need integer one with an already-known tree type.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `tree`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the generic constructor and the proposed dedicated helper in current source, then compare their parameter and return contracts.
  - Verify from the constructed nodes or an IR dump that the replacement preserves the tree type, integer value, and operand position.
  - Search nearby code and current APIs for the established typed-one idiom; do not enforce the suggestion if no exact helper can be confirmed.
- Counterexamples:
  - Keep generic construction when the value is not one or when a deliberately different precision, signedness, or representation is required.
  - Do not substitute a helper whose current contract, availability, or type-preservation behavior has not been verified.
- Taste dimensions: `reuse_existing_abstractions`, `explicit_invariants`
- Source intents: `hgcc-plugin:63281:2aa4ef87_f5e33e4e`

## `HG-EXP-CF72D350E0DA0D77` - Prefer canonical loop data-reference collection

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Architectural preference; incompleteness is blocking, but use of a particular collector is conditional on its verified current contract.`.
- Judgment: Prefer an established data-reference collector over hand-written statement-shape scanning when its current contract provides the required loop-access coverage, while retaining explicit rejection for results the transformation cannot analyze.
- Reviewer intent: Reuse the established loop-access collector when its current contract matches the transformation's coverage needs.
- Desired quality: One maintained source of access enumeration rather than duplicated, shape-specific traversal logic.
- Rationale: Canonical collection reduces duplicated traversal logic and the risk that new or less obvious reference forms are omitted. The available current-source evidence does not establish an exact hit or current contract for the historically proposed collector, so reviewers must search current APIs by operation rather than prescribe an unverified symbol.
- Scope: Loop-pass patches introducing manual memory-access enumeration where an established collector may provide the same required coverage.
- Applies by paths: `hcc1/tree-loop-type-promotion.cc`, `**/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `vect_get_datarefs_in_loop`, `ARRAY_REF`, `COMPONENT_REF`
- Applies by change_kinds: `implementation`
- Checks:
  - Search current source and documentation for existing loop data-reference collectors by both symbol and operation.
  - Read the selected collector's current contract, ownership rules, accepted IR forms, and failure behavior before integrating it.
  - Compare the reference set produced by the existing and proposed manual traversals on arrays, components, nested references, and unsupported forms.
  - Verify that every collected result is consumed and that failure or unsupported forms conservatively reject the transformation.
- Counterexamples:
  - No maintained collector has the required semantics, and a focused traversal is proven exhaustive and thoroughly tested.
  - The existing collector performs materially different analysis or imposes invalid pass-state prerequisites.
  - A deliberately narrower transformation validates an IR-form precondition before using its simpler traversal.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63331:17f27460_d75432bb`
- Related cards: `HG-EXP-2D324783BB162671`, `HG-EXP-3E5916FFC9F188A4`, `HG-EXP-751554A57F72A9B7`, `HG-EXP-7945D4E14B88D7C6`, `HG-EXP-BF8BC305B8C8E3F5`, `HG-EXP-D80D505856E9F6DC`

## `HG-EXP-D031F19A20C92379` - Defer SSA Repair Only Across an SSA-Independent Tail

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Conditional recommendation; require proof of both an SSA-independent tail and scheduled final repair.`.
- Judgment: Defer a helper-local SSA update to pass finalization only after proving that no later operation in the same pass consumes updated SSA state and that the pass framework will request the required repair.
- Reviewer intent: Use the pass framework's repair boundary to avoid duplicate SSA work, while restoring SSA before any same-pass consumer needs it.
- Desired quality: One deliberate SSA repair point placed before the first operation that requires valid def-use and PHI state.
- Rationale: An eager full update can duplicate finalization work and obscure the intended validity boundary, but deferral is unsafe when subsequent analysis reads stale SSA. The frozen source search found no exact API hit, and the authoritative material establishes the need for valid SSA rather than the safe point for deferral, so this remains a conditional historical lesson.
- Scope: GIMPLE loop passes that mutate SSA inside a helper and can delegate repair to an established pass-finalization mechanism.
- Applies by paths: `hcc1/tree-loop-type-promotion.cc`, `**/tree-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `update_ssa`
- Applies by change_kinds: `implementation`
- Checks:
  - List every CFG or definition mutation and then inspect all operations between that mutation and pass return for PHI, immediate-use, def-use, dominance, SCEV, or other SSA-dependent queries.
  - Inspect the pass return or TODO flags and prove that the framework schedules the required SSA update before the next pass can consume the function.
  - Run a checking-enabled build with SSA verification at pass exit on inputs exercising every post-transformation helper branch.
  - Compare pass dumps or timing with eager and deferred repair to confirm that deferral removes redundant work without changing the resulting SSA graph.
- Counterexamples:
  - A later helper in the same pass queries immediate uses, PHIs, or scalar evolution after the mutation; SSA must be repaired before that helper runs.
  - A reusable transformation helper promises valid SSA on return and is callable outside the pass-finalization context.
- Taste dimensions: `reuse_existing_abstractions`, `test_oracle_quality`
- Source intents: `hgcc-plugin:63331:f8753cef_d0a931ec`
- Related cards: `HG-EXP-2A1275DD0096392D`, `HG-EXP-BF30AC2A98991FEE`, `HG-EXP-D80D505856E9F6DC`, `HG-EXP-F8B1EBC3E9640823`

## `HG-EXP-D254F2AF73564425` - Use the predicate that answers the semantic question

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Recommended refactor only after verifying that the current predicate's semantics match the caller's question.`.
- Judgment: When code needs to decide whether a VAR_DECL is global and a current subsystem predicate exactly answers that question, prefer the predicate over inferring globalness from non-membership in one function's local_decls collection.
- Reviewer intent: Classify declarations through an established predicate when it exactly expresses the required GCC concept, instead of treating absence from one auxiliary collection as equivalent proof.
- Desired quality: Readable and semantically reliable declaration classification that remains consistent across null, incomplete, and unusual collection states.
- Rationale: Membership in a function-owned collection establishes where a declaration was recorded, not necessarily GCC's semantic classification. The supplied current-source excerpts confirm only generic VAR_DECL usage; they do not verify that is_global_var or the plugin helper remains available or has matching semantics, so reuse is conditional on inspecting the current implementation.
- Scope: GCC plugin code classifying VAR_DECL nodes as global while consulting function-local declaration collections.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/adr-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `VAR_DECL`, `get_oldest_global_vardecls`, `is_global_var`, `local_decls`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the current predicate declaration, definition, and callers, then compare its documented and implemented semantics with the classification the changed function requires.
  - Build a decision table for global, local, unrecorded, null-collection, and unusual VAR_DECL cases and compare the predicate with the proposed collection-membership expression.
  - Search the subsystem for other global-variable classification sites and determine whether they consistently use the same predicate.
  - Run or add focused tests for any case where the predicate and indirect membership test produce different results.
- Counterexamples:
  - The code intentionally asks whether a declaration appears in one particular function's local_decls collection rather than whether GCC classifies it as global.
  - The named predicate is unavailable in the supported compiler version or includes/excludes declaration forms that the caller must treat differently.
  - A proven subsystem-specific predicate with narrower semantics may be preferable to a more generally named helper.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:61352:b545dee1_1cba8aaa`
- Related cards: `HG-EXP-0770F61793DFFE8E`, `HG-EXP-57283B5D2907B425`, `HG-EXP-99FC0B8E2445BEAC`

## `HG-EXP-D4294DCDFB3DC817` - Do Not Repeat Recorded-Exit Setup After Guaranteed Initialization

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory cleanup unless duplicate setup has a demonstrated correctness or compile-time effect.`.
- Judgment: If loop initialization is requested to establish recorded exits and no intervening operation invalidates that state, an immediate explicit recorded-exit call is redundant and should be removed.
- Reviewer intent: Avoid repeating loop-analysis setup when initialization already establishes the requested recorded-exit state.
- Desired quality: Lean, comprehensible loop initialization with one clear owner for each analysis-state postcondition.
- Rationale: Repeated setup adds work and obscures which API establishes the loop-state invariant. Current source shows that record_loop_exits returns when the recorded-exit state is already satisfied, but the available evidence does not show the implementation establishing that state for the exact initializer form; reviewers must confirm the current postcondition before removing the call.
- Scope: Plugin loop passes that request recorded exits during initialization and immediately invoke the exit-recording routine again.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `loop_optimizer_init`, `LOOPS_HAVE_RECORDED_EXITS`, `record_loop_exits`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the current implementation and contract of loop_optimizer_init to confirm that the supplied flags establish recorded exits.
  - Audit every statement between initialization and the explicit recording call for CFG or loop mutations that clear or stale the recorded-exit state.
  - Inspect record_loop_exits to determine whether an already-satisfied state makes the call a no-op or triggers additional required work.
  - Remove the duplicate call in a review experiment and run checking or dump-based validation to confirm that exit queries and loop state remain valid.
  - If initialization does not guarantee recorded exits, retain or relocate the explicit call and document the actual state transition.
- Counterexamples:
  - Initialization omits LOOPS_HAVE_RECORDED_EXITS, so an explicit recording call is required before exit queries.
  - An intervening CFG transformation invalidates recorded exits and the explicit call deliberately rebuilds them.
- Taste dimensions: `reuse_existing_abstractions`, `evidence_for_cost_decisions`, `explicit_invariants`
- Source intents: `hgcc:60135:66bb5edc_aa827b70`
- Related cards: `HG-EXP-3854A222DF37EFB0`, `HG-EXP-A62F4432DBE8AD22`, `HG-EXP-B9CCD13D76D84057`

## `HG-EXP-D5C85DF41E94A50E` - Carry Reused Loop Facts from Discovery to Consumption

- Lifecycle: `active`; kind: `heuristic`; generality: `subsystem`; enforcement: `Advisory maintainability and analysis-efficiency preference; request consolidation only after equivalent derivation and continued validity are visible in the diff.`.
- Judgment: When loop candidate discovery already produces a bound, exit, induction variable, or related fact needed by a later consumer from unchanged analysis state, prefer passing that fact with the candidate over deriving it again; retain separate validators that inspect different IR or establish another condition.
- Reviewer intent: Avoid duplicate derivation of loop bounds and exit or induction-variable facts when an earlier analysis result remains applicable, while preserving validators that answer a different question.
- Desired quality: A clear data flow from loop qualification to consumption without duplicate derivation, stale analysis facts, or lost validation.
- Rationale: One supplied diff shows a loop and its qualifying bound carried from traversal into later processing. A second thread recommends returning related exit, induction-variable, and bound facts from one search while retaining a destination-PHI validator; its supplied revision still contains the earlier duplicate flow, so the reported refactor is not verified. The evidence supports a conditional reuse heuristic, not a claim that the refactor was completed or that loop facts should always be cached.
- Scope: C++ compiler and plugin loop-analysis pipelines where candidate discovery and a later consumer use the same bound, exit, or controlling-induction-variable fact and no intervening operation changes the relevant analysis state.
- Applies by paths: `gcc/*loop*.cc`, `hcc1/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`, `PHI`, `SSA`
- Applies by keywords: `bound`, `loop_ub`, `find_iv_related_exit_edge`, `check_phi_arg`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Within the changed candidate-discovery and consumer code, list each derivation of the exit, controlling induction variable, or bound and compare its inputs and rejection conditions.
  - Trace the code between the first derivation and later use for changes to the relevant loop, CFG, SSA state, or analysis assumptions; reuse only if the earlier fact still describes the same state.
  - If the derivations are equivalent, inspect the helper return value or candidate record and verify in the supplied revision that the consumer receives and uses the earlier fact rather than deriving it again.
  - For any helper proposed for removal, inspect what it traverses and rejects; retain it when it scans destination PHIs or otherwise establishes a distinct condition.
- Counterexamples:
  - The loop, CFG, SSA form, or analysis assumptions change between discovery and consumption, so recomputation may be appropriate.
  - A later helper scans destination PHIs or applies rejection conditions not performed during discovery; it is separate validation rather than duplicate derivation.
  - Two searches use different exits or assumptions despite similar variable names, so carrying one result forward would change eligibility.
- Taste dimensions: `explicit_invariants`, `ownership_clarity`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63219:d5d27fbd_459fcb3c`, `hgcc:63979:ed7b3343_deb0f538`
- Related cards: `HG-EXP-13D092EEB3F7EC73`, `HG-EXP-A62F4432DBE8AD22`, `HG-EXP-B841857CE644E18F`, `HG-EXP-B9CCD13D76D84057`, `HG-EXP-CB5F44315D6B23C5`

## `HG-EXP-D690E4C1845960A7` - Question local repair of missed expression commoning

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Exploratory architectural review question; a local implementation remains acceptable with a soundness and cost justification.`.
- Judgment: If separate loads are already proven to read an unchanged location, ask whether their equivalence should be established by an upstream SSA optimization rather than re-derived inside transformation legality; retain a local solution when pass timing or cost makes upstream commoning unsuitable.
- Reviewer intent: Keep transformation legality focused on legality rather than duplicating equivalence work that an earlier SSA optimization could establish more safely or consistently.
- Desired quality: Clear optimization-layer ownership without imposing disproportionate compile-time cost.
- Rationale: Central commoning can make the equivalence available to multiple consumers and avoid a transformation-specific workaround, but moving the work earlier or making it broader can increase cost or miss control-flow-specific opportunities.
- Scope: Layering decisions for equivalent memory-derived SSA values encountered by loop-tiling or fusion legality after earlier simplification passes.
- Applies by paths: `gcc/tree-loop-group-tile.cc`, `gcc/tree-loop*-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`, `LOOP`
- Applies by keywords: `VDEF`, `VUSE`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect GIMPLE dumps before the transformation and after relevant SSA simplification passes to determine where the equivalent loads remain distinct.
  - Verify that an upstream commoning proposal has the same no-clobber premise as the local legality code.
  - Measure pass cost on representative large functions if the proposed upstream change performs broader analysis.
  - Document why pass ordering or guard structure makes a local equivalence check necessary when upstream commoning is not selected.
- Counterexamples:
  - Control-flow differences may prevent safe commoning until the transformation has local knowledge unavailable to an earlier pass.
  - An upstream change that requires repeated whole-function analysis can be less appropriate than a narrowly guarded local check.
- Taste dimensions: `reuse_existing_abstractions`, `explicit_invariants`
- Source intents: `hgcc:63074:91d20986_e7c19433`
- Related cards: `HG-EXP-4B42A74442860DED`, `HG-EXP-94CF8977D66C24F9`, `HG-EXP-CF98DD6B5F3859B0`, `HG-EXP-D76319A121C884DC`, `HG-EXP-F7C8D5BA82C360F5`

## `HG-EXP-D6D6361026083061` - Make Each PHI Location Fallback Add Information

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `review inquiry; consolidation is required only when the stages are proven equivalent`.
- Judgment: In an ordered PHI source-location search, retain separate edge and argument fallback stages only when they consult distinct metadata or enforce a documented precision order; merge stages that resolve the same argument-indexed data.
- Reviewer intent: Keep PHI source-location recovery minimal and explainable by eliminating fallback stages that query the same argument-indexed information.
- Desired quality: An ordered location-selection policy in which every stage contributes distinct metadata or an explicit precision preference.
- Rationale: Looking up a selected edge and then scanning argument locations is duplicate work when the edge merely identifies the same PHI argument, and the extra stage falsely suggests that the first lookup is more precise.
- Scope: Limited to GCC-backed logging-adapter PHI recovery where edge and index accessors may expose the same per-argument location. The frozen upstream snapshot has no exact API hit and the final preference order is not evidenced, so reviewers should ask for the equivalence proof rather than mandate a particular loop.
- Applies by paths: `hclog/hygon-logger-gcc.h`, `hclog/*.h`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `PHI`, `SSA`
- Applies by keywords: `PHI`
- Applies by change_kinds: `implementation`
- Checks:
  - Write a table for each fallback stage showing its accessor, underlying metadata source, candidate set, and precedence.
  - Map every incoming edge to its PHI argument index and compare the edge-derived and argument-derived locations for all arguments, including unknown locations.
  - Exercise cases where the first argument is unknown but a later argument is known, an edge has independent metadata, and every candidate is unknown; record which location wins.
  - Merge stages only after equivalence is established, then verify that the intended argument order and precision preference remain unchanged.
- Counterexamples:
  - An incoming edge carries a distinct source location that is not derivable from the corresponding PHI argument.
  - Separate stages intentionally search different candidate sets or apply a documented precision hierarchy.
  - The edge-to-argument mapping is not one-to-one for the API or IR form being handled.
- Taste dimensions: `reuse_existing_abstractions`, `local_consistency`
- Source intents: `hgcc:62519:3d675f59_d6f2449b`
- Related cards: `HG-EXP-17CDDB42C24FC45F`, `HG-EXP-D80D505856E9F6DC`

## `HG-EXP-D80D505856E9F6DC` - Require a consumed result before retaining analysis

- Lifecycle: `active`; kind: `heuristic`; generality: `subsystem`; enforcement: `Review recommendation; require explicit evidence of a uniquely consumed result before retaining apparently duplicated analysis.`.
- Judgment: Retain a preliminary analysis only when at least one of its results drives a decision not already supplied by later analysis; otherwise remove the call.
- Reviewer intent: Prevent loop transformations from paying for and owning analyses that contribute no unique legality or transformation fact.
- Desired quality: Minimal, evidence-driven analysis with no redundant computation or avoidable ownership burden.
- Rationale: Unused analysis results add compiler work and duplicate reasoning already performed downstream. The current-source search found no exact API match for the historical call, so reviewers must establish redundancy from the changed call graph rather than assume current GCC contains the same duplication.
- Scope: Plugin loop-transformation implementations in which an early dependence or data-reference analysis appears to overlap later legality work.
- Applies by paths: `hcc1/tree-loop-*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `dependence`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every value returned by the preliminary analysis to its consumers and identify the decision each value affects.
  - Compare those decisions with later data-reference, alias, and legality checks; record any fact available only from the preliminary call.
  - Remove or bypass the call in a test build and compare affected transformation decisions, dumps, and tests for unsupported or changed behavior.
- Counterexamples:
  - The analysis supplies a distinct loop-carried-dependence fact that a later check does not compute or consume.
  - Removing the analysis would change a proven legality decision rather than merely eliminate duplicate computation.
- Taste dimensions: `evidence_for_cost_decisions`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63331:9afda9da_92cefbb9`
- Related cards: `HG-EXP-86CA5D291138F79C`, `HG-EXP-CF72D350E0DA0D77`, `HG-EXP-D031F19A20C92379`, `HG-EXP-D6D6361026083061`

## `HG-EXP-D88FB2597154BBA3` - Use nullable typed casts for expected GIMPLE subtype misses

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `should: prefer the typed nullable facility when its null-on-mismatch contract matches the control flow`.
- Judgment: When a generic GIMPLE pointer may be null or may normally have another subtype, use safe_dyn_cast for the nullable typed probe instead of manually combining a null check, a GIMPLE tag comparison, and a later cast.
- Reviewer intent: Keep a nullable GIMPLE subtype test and its resulting cast coupled through the established type hierarchy.
- Desired quality: Concise, idiomatic, and type-safe inspection of nullable GIMPLE statements.
- Rationale: A typed nullable cast expresses the intended subtype once, keeps discrimination aligned with the pointer type, and reduces the chance of a later unsafe cast. Current source demonstrates nullable safe_dyn_cast use, but it does not verify the conditional-statement form or the final historical implementation.
- Scope: Nullable subtype inspection of generic GIMPLE statements in tree loop-transformation code where a nonmatch is expected.
- Applies by paths: `gcc/tree-loop-group-tile.cc`, `gcc/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `GIMPLE_COND`, `safe_dyn_cast`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm that the input is a generic GIMPLE pointer, null is possible, and a subtype mismatch is an ordinary control-flow outcome.
  - Locate any manual null-plus-GIMPLE_COND test followed by a cast and verify that safe_dyn_cast can return the typed pointer without changing nonmatch behavior.
  - Verify that the returned typed pointer is tested for null before dereference.
  - Exercise or inspect paths for a null statement, a non-conditional statement, and a conditional statement.
- Counterexamples:
  - An exact opcode query that never needs a subtype pointer is not automatically clearer when rewritten as a cast.
  - When the subtype is a proven invariant, an asserting cast or an assertion may better expose a broken invariant than a nullable cast.
  - A required non-null precondition should not be silently weakened by replacing it with a nullable probe.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:63074:22e42789_16c5fff7`
- Related cards: `HG-EXP-4DCE46C050BF5382`, `HG-EXP-7393D242CCA2E27A`

## `HG-EXP-D8C4CEF29057C82E` - Centralize repeated matcher classifications

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory refactoring suggestion; do not block absent demonstrated semantic duplication or drift risk.`.
- Judgment: Repeated inline opcode lists are a drift smell when they answer the same classification question at multiple stages of one matcher; centralize that membership in a named file-local predicate or equivalent single definition.
- Reviewer intent: Prevent multiple matcher stages from silently diverging when they rely on the same conversion-wrapper classification.
- Desired quality: One auditable definition of a shared opcode membership decision within the matcher.
- Rationale: Independent copies can acquire different members and make recognition, skipping, and peeling disagree. Verification found no exact upstream API hit, and the authoritative evidence only supports scrutinizing duplicate checks generally, so this does not justify merging similar-looking lists that encode different semantics.
- Scope: Repeated conversion-wrapper membership tests within one loop math-pattern matcher; excludes unrelated or intentionally different tree-code classifications.
- Applies by paths: `plugin/hcc1/tree-loop-distribute-math-patterns.cc`, `plugin/hcc1/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `CONVERT_EXPR`, `NOP_EXPR`
- Applies by change_kinds: `implementation`
- Checks:
  - For every opcode in the changed membership test, search the matching file and compare the complete membership lists at all occurrences.
  - Determine whether each occurrence answers the same semantic question and has the same accepted and rejected cases before proposing extraction.
  - If the classification is centralized, compare the old and new result for every listed opcode and representative unlisted opcodes.
  - Verify that every recognition, skip, peel, or unwrap site intended to share the classification calls the new definition.
- Counterexamples:
  - Two similar-looking lists at different matcher stages may intentionally accept different conversion classes and should remain distinct with that distinction documented.
  - Extracting a single self-contained tree-code check can add indirection without preventing any plausible drift.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`, `auditability`
- Source intents: `hgcc:60584:cc626d9d_e6c8a90e`
- Related cards: `HG-EXP-16AFA3485D5508F4`, `HG-EXP-1B4B49412CAC44A9`, `HG-EXP-CB5F44315D6B23C5`

## `HG-EXP-DA69C50061454E68` - Prefer walk_tree when its traversal contract fits

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Preferred and historically required when semantic fit is established; not enforceable when the generic walker omits required nodes or order.`.
- Judgment: For a generic tree rewrite whose required visit set and order match walk_tree, prefer walk_tree with a focused callback over manual recursive operand traversal.
- Reviewer intent: Use the established tree-walking abstraction when it covers the required nodes and order, reducing custom recursion and making traversal behavior easier to audit.
- Desired quality: Idiomatic, explicit tree traversal with no unnecessary hand-written recursion.
- Rationale: An established walker centralizes traversal mechanics and leaves the callback focused on the rewrite. Current upstream uses confirm the API is active, while another exact hit notes that it omits constructor index values; that limitation makes contract matching essential rather than making walk_tree universally mandatory.
- Scope: Tree-rewrite utilities whose recursion is generic and whose required traversal semantics match walk_tree. The rule excludes special ordering and child-position requirements not covered by the walker.
- Applies by paths: `hcc1/aremap-utils.cc`, `hcc1/*-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `PHI`, `SSA`
- Applies by keywords: `walk_tree`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate the node kinds, child positions, visitation order, mutation behavior, and shared-node handling required by the rewrite.
  - Compare that list with walk_tree behavior, including callback control of subtree descent and any visited-node set.
  - Test nested expressions, shared subtrees, and constructor index/value cases before replacing custom traversal.
- Counterexamples:
  - Retain or supplement custom traversal when required index operands, ordering, or revisit semantics are not provided by walk_tree.
  - A specialized traversal with a demonstrably narrower and clearer contract need not be replaced solely to use a generic API.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63087:d42dde8c_2b110917`
- Related cards: `HG-EXP-197AB2300B5A46AE`

## `HG-EXP-DB09E67A7E22C795` - Evaluate whether a tiny helper earns its boundary

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Nit-level optional design question; the evidence supports comparing the available forms, not requiring helper removal, inline qualification, or guard deletion.`.
- Judgment: When a patch adds a tiny file-local wrapper with a small known set of local callers, compare retaining it, adding an inline qualifier, and expanding its logic at the call sites; choose from the current clarity and duplication rather than caller count or speculative reuse alone.
- Reviewer intent: Make a small helper's boundary depend on present clarity or shared behavior, while evaluating its input checks as a separate contract question.
- Desired quality: Tiny local helpers provide a meaningful name, shared policy, or maintainable reuse point rather than only additional indirection justified by possible future use.
- Rationale: The supplied window shows a short static wrapper, while the discussion reports two callers and presents retention, inline qualification, and direct expansion as alternatives. Neither the callers nor amended code are supplied, so the evidence establishes no caller-count threshold or mandatory outcome. The available checklist supports inspecting current callers and requiring an abstraction to have a demonstrated purpose.
- Scope: Tiny file-local C++ wrappers in plugin GIMPLE implementations when their complete local caller set and underlying operation can be inspected.
- Applies by paths: `hcc1/tree-split-function-arg.cc`, `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `static`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Find every current call site in the changed translation unit and inspect the logic each would contain without the wrapper.
  - Compare the retained, inline-qualified, and expanded forms, considering whether the helper's name, shared behavior, or contract makes the callers clearer.
  - If the helper remains, verify that its file-local visibility and description match its actual role.
  - Evaluate null and node-kind handling separately by tracing the callers' real input contract; do not remove checks merely because the helper is reshaped.
- Counterexamples:
  - Retain a short helper when it centralizes nontrivial policy or a checked contract whose duplication could diverge.
  - Retain a helper when its domain-specific name materially clarifies otherwise opaque operations.
  - Do not apply this local simplification question to an interface whose callers cross the translation-unit boundary.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63796:d4492928_5b285b87`
- Related cards: `HG-EXP-3E69E9B88AC2B892`, `HG-EXP-BEFB2CDC4DE1BDD1`

## `HG-EXP-DD88F4A7BDC64693` - Tie cross-pass state cleanup to a verified lifecycle boundary

- Lifecycle: `active`; kind: `review_question`; generality: `subsystem`; enforcement: `Advisory lifecycle and ownership review; require cleanup only at a boundary proven to follow the last consumer.`.
- Judgment: For allocated state retained across multiple passes, trace every consumer and clean it at a verified terminal lifecycle hook; if no such hook is known, document intentional retention rather than freeing it at an assumed last function.
- Reviewer intent: Account for the complete lifetime of allocated cross-pass state and clean it only after every consumer has finished.
- Desired quality: Explicit ownership with sufficient lifetime for all consumers, safe terminal cleanup, and no avoidable retained or stale state.
- Rationale: Premature cleanup can invalidate later pass consumers, while unbounded retention can leak allocations or preserve stale analysis state. No exact current API or cleanup hook was verified, so lifecycle accounting is required without assuming that a particular terminal hook exists.
- Scope: Allocated mutable analysis state retained across IPA or GIMPLE pass phases with more than one consumer.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-branch-reorder.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`
- Applies by keywords: `delete`, `free`
- Applies by change_kinds: `implementation`
- Checks:
  - Inventory every allocation, mutation, read, and ownership transfer for the retained state across all pass phases and early exits.
  - Map pass ordering, repeated compilation-unit execution, and LTO execution as applicable; identify the first point after which no consumer can run.
  - Place cleanup at that verified lifecycle point and use instrumentation, checking builds, or a leak or use-after-free detector to confirm exactly-once destruction after the last use.
  - If no safe hook exists, document the intended lifetime and bound the retained state instead of adding per-function cleanup that later passes can observe.
- Counterexamples:
  - Garbage-collected or deliberately process-lifetime objects need no manual cleanup when that ownership contract is explicit and the retained state is bounded.
  - Freeing cross-pass state at the end of one function is incorrect when later pass phases still consume it.
- Taste dimensions: `explicit_invariants`, `ownership_clarity`
- Source intents: `hgcc-plugin:63087:9aff5a73_6c1ff19f`
- Related cards: `HG-EXP-2A3593FCF3863CC3`, `HG-EXP-4CC4A78F658EBD5E`, `HG-EXP-62B379DBE35FFBBC`, `HG-EXP-A4165F88044C4BBA`, `HG-EXP-AB1F85E80D0F3CAC`, `HG-EXP-C65C405213435994`

## `HG-EXP-DD957DFF9EF8DF6F` - Gate shared tuning behavior on a stable capability boundary

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `tentative`.
- Judgment: When several processor identities appear to be proxies for one shared tuning policy, ask whether an existing or new capability flag is the stable dispatch boundary; use it only after confirming that present and future family members share the behavior.
- Reviewer intent: Keep shared tuning policy attached to a stable capability boundary so newly added processor models inherit intended behavior.
- Desired quality: Extensible, family-consistent policy selection without hidden processor-list maintenance.
- Rationale: Enumerating today's processor models creates an omission hazard when another model is added, while a capability records why the policy applies. The frozen current-source search found no exact corresponding API or accepted flag wiring, so this remains a narrow architectural question rather than a requirement for a particular current flag.
- Scope: Selection of an x86 alignment strategy when multiple processor identities appear to represent one family-wide tuning capability.
- Applies by paths: `gcc/config/i386/i386-features.cc`, `gcc/config/i386/*.cc`, `gcc/config/i386/*.h`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `PROCESSOR_CHENGDU`, `PROCESSOR_DHARMA`, `m_HYGON`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Build a matrix of processor models, family membership, and intended policy, recording any exceptions.
  - Search existing tune controls and target capability gates for an equivalent boundary before adding another flag; if adding one, verify initialization for every member and the nonmember fallback.
  - Inspect or add tests or dumps for each current member and at least one unrelated processor, then verify how a newly added family member would inherit the setting.
- Counterexamples:
  - Processor models in the same family require materially different alignment policies.
  - Identity is itself the required data-driven distinction, or the enumeration is an explicitly temporary and tightly scoped compatibility workaround.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:62082:57d1ba47_f969035a`
- Related cards: `HG-EXP-37F928490A1E5CC0`, `HG-EXP-C5483E253D1EEADE`

## `HG-EXP-DE1F11E6EC2771EF` - Copy shared trees at the mutation boundary

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Treat the copy depth as a design and ownership question until the mutation boundary is established; remove a copy proven unnecessary, otherwise require the narrowest adequate isolation, accepting a safely broader unshare when the narrower boundary cannot be demonstrated.`.
- Judgment: Before copying or unsharing a shared tree, identify the structure that will be mutated or retained: use no copy for pure traversal or local pointer rebinding, use a shallow copy for root-only mutation, and isolate the narrowest subtree whose descendants may change.
- Reviewer intent: Align tree-copying operations with demonstrated mutation, lifetime, and ownership-isolation needs.
- Desired quality: Minimal and semantically honest isolation that prevents mutation of shared nodes without copying untouched structure.
- Rationale: A copy provides no isolation benefit during read-only traversal and misleadingly suggests mutation or ownership requirements. Conversely, a shallow root copy can leave mutable descendants shared and create a false impression of independence, while eager deep unsharing can duplicate substantially more structure than necessary. Available source observations do not establish the reviewed tree's mutation boundary, so reviewers must prove it locally.
- Scope: Shared tree, access-function, or scalar-evolution structures handled by loop-analysis and tiling code before read-only traversal or a possible local rewrite.
- Applies by paths: `gcc/tree-loop*-tile.cc`, `gcc/tree-loop-group-tile.cc`, `gcc/tree-loop-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `STRIP_NOPS`, `copy_node`, `unshare_expr`
- Applies by change_kinds: `implementation`
- Checks:
  - List every field assignment and mutating helper reachable after the copy, and identify the first node whose contents can change.
  - Trace the copied value through the helper and inspect called macros and helpers to distinguish local-pointer rebinding from mutation of the underlying tree, its operands, or shared children.
  - Determine whether the root and every potentially modified descendant are shared or uniquely owned at the mutation point.
  - Determine whether any callee takes ownership, retains the node, or extends its required lifetime.
  - Verify that the chosen copy or unshare primitive isolates every node that may change without copying descendants that remain read-only.
  - If no isolation requirement exists, remove the copy and compare relevant dumps or tests; if mutation exists, run checking and dump-based regressions that reuse the original expression after the isolated copy is modified.
- Counterexamples:
  - A shallow copy is sufficient when only root fields change and descendant sharing is intentional.
  - Whole-expression unsharing is appropriate when a generic rewrite may mutate descendants throughout the expression.
  - Pure traversal, wrapper stripping, or local pointer rebinding requires no ownership copy.
  - Mutation of an operand or shared child requires copying or unsharing enough structure to isolate that write.
  - An API that takes ownership or retains a node beyond its original lifetime can justify a copy even when the immediate caller does not mutate it.
- Taste dimensions: `ownership_clarity`, `reuse_existing_abstractions`
- Source intents: `hgcc:63074:4c22b1ef_a4e2f4f1`, `hgcc:63074:9fa02edf_c7e6ff92`
- Related cards: `HG-EXP-0770F61793DFFE8E`, `HG-EXP-13E70533B57B019C`, `HG-EXP-225B1EAE0E2F26AC`

## `HG-EXP-E135E1D9935FA1B5` - Give Reused Per-Loop State One Lifecycle Boundary

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Conditional design recommendation; completeness of initialization and cleanup remains required for any chosen lifecycle.`.
- Judgment: Piecemeal field resets around a reused per-loop state object are a review smell; prefer one initialization operation at loop entry and one paired release operation on every exit.
- Reviewer intent: Prevent stale analysis state and incomplete cleanup by keeping initialization and release responsibilities together at the per-loop boundary.
- Desired quality: Every processed loop begins from complete, consistent state and leaves no loop-owned resources behind.
- Rationale: Scattered resets make new members easy to omit, allow state from one loop to affect the next, and separate acquisition from cleanup. The frozen source search found no exact implementation hit, while the authoritative material only establishes general state and structural-validity concerns, so this pattern remains a narrow design lesson rather than a current universal convention.
- Scope: C++ loop passes that reuse one mutable state object or related containers while processing multiple loops.
- Applies by paths: `hcc1/tree-loop-type-promotion.cc`, `**/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `loop`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate every state member and owned resource, classifying each as per-loop, pass-wide, borrowed, or transferred.
  - Verify that the initialization operation assigns or clears every per-loop member before its first read and that it runs exactly once for each processed loop.
  - Trace normal completion, continue paths, early returns, and failures to prove that the paired release operation frees or resets every owned per-loop resource exactly once.
  - Run a test function with consecutive loops where the first populates maximal state and the second omits those features; compare dumps and results to detect carryover, and run the same case under checking or leak detection when available.
- Counterexamples:
  - A fresh self-managing state object is constructed for every loop and its destructor provides complete cleanup.
  - The object is immutable pass-wide state and therefore should not be reset at each loop.
  - A field intentionally persists across loops under a documented invariant and is excluded from the per-loop lifecycle.
- Taste dimensions: `explicit_invariants`, `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63331:fb4c708f_d45a8d6f`
- Related cards: `HG-EXP-0AC3FAF83DEA1967`, `HG-EXP-18386B9D03934620`, `HG-EXP-273F0766548EBA3C`, `HG-EXP-C65C405213435994`, `HG-EXP-F280CBD5B7F4D4D3`

## `HG-EXP-E21AFF7424B4068C` - Prefer direct terminal-statement queries when iterator state is unused

- Lifecycle: `active`; kind: `heuristic`; generality: `subsystem`; enforcement: `Low-severity maintainability preference, conditional on verified target-revision API equivalence.`.
- Judgment: When code constructs a final-position GIMPLE iterator solely to extract its statement, consider a direct basic-block query only after confirming that the target revision provides one with equivalent semantics. Retain the iterator whenever its position or mutation operations are needed.
- Reviewer intent: Keep a simple basic-block query concise and make clear that no iterator traversal or mutation is intended.
- Desired quality: Concise, intent-revealing terminal-statement access that preserves the exact behavior required by the caller.
- Rationale: The supplied review contexts support a low-severity preference for removing a throwaway iterator. The supplied current-source record contains only a similarly named local variable and does not verify a callable direct helper, so helper availability, return type, and empty-block behavior must be checked in the target branch.
- Scope: Plugin loop and CFG C++ code where a final-position GIMPLE iterator is used only for immediate statement extraction; no supplied current-source citation verifies the proposed direct helper.
- Applies by paths: `plugin/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `LOOP`
- Applies by keywords: `last_stmt`, `gsi_last_bb`, `gsi_stmt`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect every use of the iterator variable and apply the simplification only when it is initialized at the block end, converted to a statement, and then discarded.
  - Confirm the direct query's declaration, return type, and empty-block behavior in the target revision before suggesting it.
  - Compare the caller's null and statement-kind handling to ensure the direct result would be consumed identically.
  - Retain iterator form when code advances the position or inserts, removes, or replaces statements relative to it.
- Counterexamples:
  - An iterator is appropriate when the caller inserts or mutates statements relative to the terminal position.
  - Do not make a mechanical replacement when the direct query is unavailable or its empty-block behavior differs from the iterator sequence.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc:60584:65d29003_49ff177f`, `hgcc:60628:36d27dd2_9c41bec5`
- Related cards: `HG-EXP-4F253EAE7FAF6C76`, `HG-EXP-878A98B412159443`

## `HG-EXP-E620885F97BA8B66` - Eliminate state buffers with no distinct consumer

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `required maintainability simplification after consumer and iteration analysis`.
- Judgment: When an intermediate collection only accumulates items that are later copied unchanged into a canonical collection, update the canonical collection directly unless the intermediate collection provides a distinct diagnostic, transactional, deduplication, or iteration-safety contract.
- Reviewer intent: Keep one canonical state collection when an intermediate aggregate provides no behavior beyond copying items into it, while preserving narrower collections with real diagnostic or iteration roles.
- Desired quality: Direct state propagation with explicit ownership and no redundant aggregate lacking an independent purpose.
- Rationale: A purposeless aggregate adds storage and a transfer loop, obscures ownership, and creates another state that can drift from the canonical result. A per-source collection used for diagnostic output has a distinct consumer and should not be removed by the same reasoning. Current-source verification found no exact counterpart, so the heuristic is limited to the evidenced propagation shape.
- Scope: Array-remapper propagation where a newly discovered aggregate feeds a canonical unremappable set without another observed consumer.
- Applies by paths: `hcc1/ipa-array-remap.cc`, `**/*ipa*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `DIAGNOSTICS`
- Applies by keywords: `all_new_unremappable_arrs`, `new_unremappable_arrs`, `unremappable_arrs`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate every insertion, read, iteration, and diagnostic use of the intermediate and canonical collections.
  - Verify that the aggregate's only consumer copies unchanged elements into the canonical collection before proposing removal.
  - Check whether direct insertion would mutate a collection currently being iterated or alter deduplication, ordering, or fixpoint behavior.
  - Run the relevant pass tests with multiple newly discovered elements and compare final state plus diagnostic output before and after simplification.
- Counterexamples:
  - A per-source collection retained to produce precise diagnostic output has an independent consumer.
  - A snapshot that prevents mutation of the collection being iterated may be required for correctness.
  - An aggregate that supplies transactional commit, deterministic ordering, or different deduplication semantics is not merely redundant.
- Taste dimensions: `reuse_existing_abstractions`, `diagnostic_precision`
- Source intents: `hgcc-plugin:64799:38736cd4_92c6e2bf`
- Related cards: `HG-EXP-2A3593FCF3863CC3`

## `HG-EXP-E929C0567DFE3D7C` - Compare shared metadata through its common representation

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Design and maintainability recommendation, not an independently demonstrated behavior defect.`.
- Judgment: When two operands represent the same metadata bundle, compare their common representation directly instead of templating a field-by-field comparator merely to bridge duplicated layouts.
- Reviewer intent: Make equality logic express one conceptual metadata bundle instead of simulating a shared type through matching field names.
- Desired quality: Consistent comparison semantics without unnecessary template indirection or duplicated field knowledge.
- Rationale: A heterogeneous-looking template can hide that the operands have one semantic type and can drift when a field is added to one layout or comparator path but not another.
- Scope: A pass-local equality helper over duplicated branch metadata. The historical judgment was inferred as a continuation of an earlier template concern, and verification found no exact upstream helper hit; broader claims about templates are unsupported.
- Applies by paths: `gcc/ipa-*.cc`, `gcc/ipa-branch-outline.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `template`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate the comparator's operand types, accessed fields, and instantiations; verify whether every operand denotes the same conceptual payload.
  - Compare field meanings, normalization, and equality rules before moving the payload and comparison into one shared representation.
  - Test equality and inequality for every payload component after consolidation, and compile all former template call sites.
- Counterexamples:
  - A comparator intentionally supporting heterogeneous operand types with different extraction or normalization rules may remain templated.
  - Matching field names do not justify a common representation when the fields have different semantics or lifetimes.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:59464:73a72438_936dd360`
- Related cards: `HG-EXP-703AE1E2DA071FDB`

## `HG-EXP-E9B38FC103A5E6F7` - Reuse the named policy predicate at equivalent call sites

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `recommended refactoring in the source review; require substitution only at occurrences proven exactly equivalent`.
- Judgment: When a named predicate is the established source of truth for a compound policy, replace repeated formulas only where expansion proves exact equivalence, apply the correct polarity at each call site, and leave unrelated preconditions outside the helper.
- Reviewer intent: Keep a polarity-sensitive propagation decision in one named source of truth without absorbing independent preconditions.
- Desired quality: Equivalent policy decisions expressed through one recognizable predicate with explicit polarity and stable semantics.
- Rationale: Repeated low-level boolean formulas are difficult to recognize and can diverge when edited independently; a named predicate exposes intent and reduces polarity mistakes. The exact helper was not found in the frozen upstream GCC snapshot, so this draft does not claim that current upstream implements the policy.
- Scope: Structure-reorganization IPA code that reconstructs the return-only-escape propagation decision represented by propagate_return_p; excludes different mode policies and independent escape-state guards.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `has_escaped`, `only_escape_return`, `propagate_return_p`
- Applies by change_kinds: `implementation`
- Checks:
  - Search the matched files for propagate_return_p and for every constituent token used by its implementation to identify reconstructed policy expressions.
  - Expand the helper at each proposed replacement and compare a complete boolean truth table, including the call-site negation, with the original expression.
  - Verify that has_escaped or any other independent precondition remains outside the helper when it is not part of the helper's contract.
  - Exercise tests across every relevant escape state and optimization mode after substitution.
- Counterexamples:
  - A condition with an additional escape-state precondition or different mode semantics is not equivalent merely because it mentions the same operands.
  - A helper substitution that changes evaluation order or suppresses a side effect is unsupported even when its truth values appear equivalent for ordinary inputs.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:64107:421b8484_2539d1eb`
- Related cards: `HG-EXP-16AFA3485D5508F4`, `HG-EXP-318A9730279EBDC3`, `HG-EXP-F97519339155F450`

## `HG-EXP-E9F068CDFBA72E33` - Remove statement-kind conditions that cannot filter

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `recommended behavior-preserving cleanup; require equivalence of the accepted statement set before removal`.
- Judgment: A statement-kind exclusion should be removed when an earlier generic predicate already rejects exactly that kind and no distinct handling depends on the extra condition.
- Reviewer intent: Keep GIMPLE statement filters semantically minimal so each special case changes the accepted statement set.
- Desired quality: Behaviorally meaningful predicates without redundant or misleading exclusions.
- Rationale: A redundant exclusion adds cognitive and maintenance cost while falsely suggesting that the excluded kind needs special treatment.
- Scope: Assignment-only GIMPLE walks in hoisting-style passes where the generic assignment predicate is locally proven to reject debug statements. No exact current implementation was found in the frozen source.
- Applies by paths: `gcc/*hoist*.cc`, `gcc/tree-ssa-tensor-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `GIMPLE_ASSIGN`, `GIMPLE_DEBUG`
- Applies by change_kinds: `implementation`
- Checks:
  - Compute or inspect the accepted statement set produced by the generic predicate.
  - Confirm that the specially excluded statement kind is already outside that set for every reachable path.
  - Search the guarded body and adjacent branches for behavior or diagnostics that depend on distinguishing the special kind.
  - Remove the conjunct only if the truth table is unchanged, then run focused tests with ordinary assignments and debug statements.
- Counterexamples:
  - The generic predicate accepts the special statement kind in some supported form.
  - Debug statements require distinct diagnostics, bookkeeping, or preservation behavior.
  - The accepted statement set is later broadened, making the explicit exclusion behaviorally relevant.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc:59832:b785abce_ce405bfc`
- Related cards: `HG-EXP-4F253EAE7FAF6C76`, `HG-EXP-8FCD5093CACE6969`, `HG-EXP-FA42A64C93C87224`

## `HG-EXP-EB3290B46B0F53A9` - Reuse established loop-invariance analysis when contracts match

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Conditional direct recommendation: use the established predicate when current contracts match; require replacement only under that proof, otherwise document and test the difference.`.
- Judgment: Before retaining a bespoke expression-invariance test, compare its contract with expr_invariant_in_loop_p and use the established predicate when the required property and valid IR phase coincide; keep local logic only for a documented and tested difference.
- Reviewer intent: Keep transformation-legality decisions aligned with the compiler's established loop analysis instead of maintaining a second, drifting approximation.
- Desired quality: One explicit and well-understood definition of loop invariance, with genuinely caller-specific availability or safety constraints kept separate and tested.
- Rationale: A local dominance-and-dependency approximation can diverge from shared loop-analysis semantics as expression forms and analyses evolve. Existing source evidence shows representative loop-related use but does not prove that the predicate answers every specialized caller's full legality question.
- Scope: Tree-SSA loop transformations that add or modify a local expression-invariance test for eligibility relative to a specified loop.
- Applies by paths: `gcc/tree-ssa-loop*.cc`, `gcc/tree-ssa-loop-manip.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `expr_invariant_in_loop_p`, `loop_father`
- Applies by change_kinds: `implementation`
- Checks:
  - State the caller's exact required property, reference loop, IR phase, and any additional availability, cloning-safety, nontrapping, or placement constraints.
  - Inspect the predicate's definition in the patch base and representative current callers; compare loop context, accepted expression kinds, conservative cases, and phase requirements rather than relying on its name.
  - Map every bespoke condition to the established contract and compare behavior for constants, definitions outside the reference loop, inner-loop definitions, and nontrivial expressions.
  - If the contracts match, replace the duplicate analysis and run positive and negative loop-transformation tests; if they differ, document the distinguishing property and add a focused boundary test.
- Counterexamples:
  - A transformation that also requires availability at a particular block, safe cloning, nontrapping evaluation, or another stronger property cannot rely on loop invariance alone.
  - An established predicate that is unavailable, invalid at the caller's IR phase, or has changed or disappeared is not a supported replacement based only on its name.
  - A local wrapper may remain when it adds explicit, documented, and tested constraints that no established interface supplies.
- Taste dimensions: `explicit_invariants`, `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:62594:59983a35_e468fe82`, `hgcc:62594:73c3d7ff_af930aa8`
- Related cards: `HG-EXP-0279AEF21F8215E3`, `HG-EXP-3499A521A3A9C608`, `HG-EXP-751554A57F72A9B7`, `HG-EXP-7F2CFA93ECF4AEB8`, `HG-EXP-B9CCD13D76D84057`

## `HG-EXP-EB5897DEF6EB96D6` - Share a logical pass record across its owners

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory design refactor; the historical concern was accepted after the payload was consolidated.`.
- Judgment: When multiple pass phases carry the same logical payload, define that payload once and embed or reference it from each owner instead of duplicating its fields.
- Reviewer intent: Give analysis and transformation state one source of truth for the predicate payload they exchange.
- Desired quality: A cohesive data model whose lifecycle and future field changes are implemented once.
- Rationale: Duplicated payload declarations can drift in layout, initialization, copying, and update behavior; a shared record makes the common concept and its ownership boundary explicit.
- Scope: IPA pass state in which analysis and transformation owners duplicate the same predicate payload. Verification supplied only a no-exact-hit limitation, so transfer is limited to this duplicated-record patch shape.
- Applies by paths: `gcc/ipa-*.h`, `gcc/ipa-branch-outline.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `operator_code`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare the fields, meanings, and lifecycle of records exchanged between analysis and transformation; identify the exact subset representing the same concept.
  - Search for duplicate declarations, initialization, copying, and update logic for each common field; require a single shared declaration when the semantics match.
  - Verify phase-specific state remains outside the shared record and that using the shared type does not broaden ownership or lifetime.
- Counterexamples:
  - Records with similarly named fields but different semantics, normalization, ownership, or lifetime should remain distinct.
  - A conversion boundary between deliberately different internal and serialized representations is not redundant duplication.
- Taste dimensions: `reuse_existing_abstractions`, `focused_patches`
- Source intents: `hgcc:59464:57dc8083_703dd95d`
- Related cards: `HG-EXP-273F0766548EBA3C`, `HG-EXP-3F2C58E76037E5C5`, `HG-EXP-703AE1E2DA071FDB`

## `HG-EXP-EC77FCC248EE56BC` - Match Temporary Vector Allocation to a Provable Lifetime

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `substantive recommendation reiterated after discussion`.
- Judgment: For temporary vector storage owned within a pass, prefer explicitly owned storage or suitable RAII when all exits provide a reliable destruction point; use va_gc only when the object genuinely requires a traced lifetime or cannot be safely reclaimed by its owner.
- Reviewer intent: Make ownership explicit and reclamation deterministic when a pass-local vector has a bounded lifetime, while retaining garbage-collected storage for genuinely traced lifetimes.
- Desired quality: An allocator and cleanup strategy justified by the object's actual owner, escape behavior, and lifetime.
- Rationale: Garbage-collected allocation can obscure ownership and defer reclamation for a bounded temporary. Explicit allocation is only an improvement when success, early-return, and failure paths all satisfy the matching destruction contract.
- Scope: Temporary vectors in loop or SSA pass code whose ownership appears bounded and locally controllable. Current-source hits show va_gc in GTY-marked or static contexts in another subsystem; they demonstrate legitimate traced uses but do not establish the historical vector's lifetime or final cleanup.
- Applies by paths: `gcc/tree-iv-*.cc`, `gcc/tree-iv-reduce.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `va_gc`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the vector from declaration and allocation through every assignment, escape, and owner transition.
  - Determine whether the vector is reachable from GTY-traced or longer-lived state and whether it must outlive the pass-local operation.
  - Enumerate success, early-return, and failure exits and verify that explicitly owned storage is destroyed exactly once on each reachable path.
  - Compare the chosen allocation and destruction APIs with analogous vectors in the surrounding subsystem and their current contracts.
  - Reject conversion away from garbage collection if any safe cleanup point or ownership transfer remains unproven.
- Counterexamples:
  - A vector stored in GTY-traced state or otherwise intended to share the garbage collector's lifetime can appropriately use va_gc.
  - Ordinary allocation is not preferable when early exits make matched cleanup unreliable and no suitable RAII owner exists.
- Taste dimensions: `explicit_invariants`, `ownership_clarity`
- Source intents: `hgcc:59933:cf5e0651_4856228b`
- Related cards: `HG-EXP-4D73A042BEFAB1E7`, `HG-EXP-5378BF1A4BDBEB99`, `HG-EXP-74FFDF54549B11C2`, `HG-EXP-7BD99ED389ACBFB9`

## `HG-EXP-F0042FBB1AAE9A17` - Resolve build-workflow ownership before duplicating tooling

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `exploratory ownership question`.
- Judgment: Before adding a companion reference-toolchain builder to project-specific build tooling, identify the currently supported owner and prefer a discoverable route to that workflow over copying it locally.
- Reviewer intent: Ensure developers have a supported reference-compiler build route while determining whether that workflow belongs locally or is already owned elsewhere.
- Desired quality: An accessible build workflow with explicit project ownership and no competing scripts, tags, or release processes that can drift apart.
- Rationale: Reference builds can be necessary for comparison and development, but duplicate builders create ambiguous ownership and divergent options, tags, and fixes. The historical request was resolved by pointing to another project rather than adding local tooling; the frozen current-source no-hit does not verify that this ownership arrangement still exists, so current ownership must be re-established during review.
- Scope: Requests to add public or reference compiler build scripts, tags, or entry points alongside tooling specialized for another compiler variant.
- Applies by paths: `build-script/build-gcc.sh`, `**/build-*.sh`
- Applies by languages: `shell`
- Applies by ir: `CONFIGURE`
- Applies by keywords: `gcc`
- Applies by change_kinds: `build`, `new_file`, `script`
- Checks:
  - Search current documentation, history, CI entry points, and relevant sibling projects by build operation to identify any existing reference-toolchain workflow and its maintainers.
  - Compare the proposed workflow's targets, options, artifacts, access constraints, and maintenance expectations with the owned workflow; document any unmet requirement.
  - If reusing the owned workflow, verify that this repository provides a discoverable reference or entry point and execute the owner workflow for the stated comparison use case.
  - If a local implementation remains necessary, record explicit ownership, the non-overlapping responsibility, and how shared build logic or version policy will avoid drift.
- Counterexamples:
  - A current external workflow that is inaccessible or cannot satisfy a required target may justify a local implementation when ownership and divergence are explicitly agreed.
  - A thin local wrapper that delegates to the owned implementation without copying its build logic is not the duplication this question seeks to prevent.
  - An unrelated build helper with different artifacts and maintainers is not evidence that the requested workflow already exists.
- Taste dimensions: `ownership_clarity`, `reuse_existing_abstractions`, `complete_migrations`
- Source intents: `hgcc:57561:49f7a6b3_90be1674`
- Related cards: `HG-EXP-0B6C8CF37F82606D`, `HG-EXP-A0AEDAEE2772EB4D`, `HG-EXP-FCDD7452FE8FA010`

## `HG-EXP-F280CBD5B7F4D4D3` - Avoid One-Use Mutable Aggregates at Collection Insertion

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory simplification after proving the temporary has no independent semantic role.`.
- Judgment: When every field of a small aggregate is known and the object has no role beyond one collection insertion, prefer complete construction at the insertion site; remove the collection instead if later restructuring makes it unnecessary.
- Reviewer intent: Make a collection element's complete value visible at its insertion point, or remove the collection when restructuring makes it unnecessary.
- Desired quality: Complete aggregate initialization without redundant scratch state or stale-field risk.
- Rationale: A one-use mutable temporary adds state and can retain a stale member after future edits, whereas complete construction ties the element's value to insertion. Current source contains several legitimate named values passed to safe_push, so it confirms the API's use but not a blanket direct-construction rule; this is a narrow readability preference.
- Scope: Small aggregate elements inserted with safe_push in C++ loop-pass code when all values are already available.
- Applies by paths: `hcc1/tree-loop-type-promotion.cc`, `**/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `safe_push`
- Applies by change_kinds: `implementation`
- Checks:
  - Search all reads, writes, address-taking, and insertions of the temporary and confirm that it has exactly one semantic use.
  - Verify that every aggregate field is known at the insertion point and that direct initialization preserves field order, types, ownership, and defaults.
  - Compile the rewritten insertion with normal warnings and run the affected tests to catch initializer or lifetime differences.
  - Trace all uses of the collection; if restructuring removed its consumers, delete the collection and its maintenance code instead of retaining an unused direct insertion.
- Counterexamples:
  - The named object is reused, conditionally initialized across branches, passed by address, or required by the API.
  - A descriptive name materially clarifies a complex initializer or separates operations with distinct failure handling.
  - Aggregate field order is unstable or implicit direct initialization would make ownership less clear.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63331:fadf02fc_0fa58c0f`
- Related cards: `HG-EXP-07C3ED51382B5BFD`, `HG-EXP-18386B9D03934620`, `HG-EXP-833EF49BF223B6F6`, `HG-EXP-E135E1D9935FA1B5`

## `HG-EXP-F2B00E6EE3EA8F31` - Separate Pass Dispatch from a Substantive Loop Workflow

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: When a pass entry point contains a meaningful per-unit analysis-and-transformation workflow, extract that workflow as a cohesive helper near the implementation routines and leave the entry point focused on lifecycle and dispatch.
- Reviewer intent: Keep the pass entry point focused on framework integration while giving a substantial per-loop algorithm a cohesive implementation unit.
- Desired quality: Navigable control flow with a clear boundary between pass lifecycle and optimization logic.
- Rationale: Mixing framework plumbing with the algorithm makes both responsibilities harder to scan and evolve. A cohesive helper exposes the transformation as a unit, but extraction should follow a real responsibility boundary rather than function length alone. The frozen upstream search found no exact API hit, so the recommendation remains a narrow project-taste judgment.
- Scope: Loop-pass entry points that directly embed a substantial analysis-and-transformation workflow in addition to framework lifecycle and dispatch.
- Applies by paths: `**/*loop*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `execute`
- Applies by change_kinds: `implementation`
- Checks:
  - Mark statements in the entry point as framework lifecycle, iteration or dispatch, analysis, or transformation and identify whether the algorithm forms one cohesive block.
  - Verify that the extracted helper has a meaningful input/output contract and is located with the implementation routines it coordinates.
  - Compare control flow before and after extraction to ensure no initialization, cleanup, early exit, or mutation reporting changed.
  - Run the same pass dumps and tests before and after the structural refactor and compare transformation results.
- Counterexamples:
  - A short entry point with one cohesive operation does not need extraction solely to reduce its line count.
  - Extraction that produces several tiny forwarding helpers or separates tightly coupled cleanup from the operation can make navigation worse.
- Taste dimensions: `navigable_control_flow`, `focused_patches`
- Source intents: `hgcc-plugin:63331:e7a507b8_bd6a51ce`
- Related cards: `HG-EXP-18386B9D03934620`, `HG-EXP-74FFDF54549B11C2`

## `HG-EXP-F3A10C1BBA2A4E8C` - Consider sharing repeated SIMD-width copy structure

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory maintainability question; a pragmatic abstraction, explicit variants, or documented deferral may all be acceptable.`.
- Judgment: When adjacent non-temporal copy routines for several SIMD widths repeat the same control-flow skeleton, ask whether a local template, macro, helper, width parameter, function-pointer design, or combination can express the common part clearly. Retaining separate code or a TODO is reasonable when consolidation is not clearly beneficial.
- Reviewer intent: Prompt maintainers to centralize visibly repeated width-specific copy structure when a practical abstraction keeps the differences understandable, while allowing separate code or deferred cleanup when type or performance tradeoffs make consolidation unattractive.
- Desired quality: Less duplicated width-specialized copy logic without obscuring operation differences or imposing an unsuitable abstraction.
- Rationale: The supplied discussions identify repeated whole-function structure and a repeated narrow-width main loop. They considered several abstraction mechanisms, noted incompatible operation types and possible added branches, and explicitly allowed deferred cleanup. The reviewer accepted the author's reported encapsulation, but the resulting expansion and its performance are not supplied. No exact current-source match supports a broader rule.
- Scope: Adjacent C++ non-temporal copy routines specialized for SIMD widths and exhibiting substantially repeated control-flow structure.
- Applies by paths: `hrt/static/*store*.cc`, `hrt/static/nontemporal-store.cc`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `libhrt_nontemporal_memcpy`, `XMM_WIDTH`, `YMM_WIDTH`, `ZMM_WIDTH`, `VECT_NT_MEMCPY_ELE`
- Applies by change_kinds: `implementation`
- Checks:
  - Place the adjacent width variants side by side and mark which alignment, prologue, main-loop, and tail blocks are structurally repeated.
  - Separate width-specific operation types and calls from control flow that is genuinely shared.
  - Review any proposed template, macro, helper, width parameter, or function-pointer design for clarity and for added branches, conversions, or dispatch visible in the implementation; evaluate those tradeoffs without requiring one mechanism.
  - When no clearly beneficial abstraction is available, treat explicit variants or a clear TODO as acceptable rather than blocking solely on consolidation.
- Counterexamples:
  - Keep a width-specific routine separate when its tail or control flow materially differs and sharing would conceal that distinction.
  - Separate implementations or deferred cleanup can be preferable when incompatible operation types require extra branching or conversion that makes the shared form less clear or undesirable for the performance-sensitive routine.
  - A few repeated width-specific operation calls do not alone justify abstraction when there is no substantial shared control-flow maintenance burden.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63087:bb34d77c_19561293`, `hgcc-plugin:63087:d78e6864_d0a1ff8b`
- Related cards: `HG-EXP-30DF20356DC1F5D0`, `HG-EXP-BBE170666180A46B`, `HG-EXP-BEFB2CDC4DE1BDD1`, `HG-EXP-FF47701F0103F90D`

## `HG-EXP-F5570AA6911F0C3D` - Use one collection for equivalent bounded candidates

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory design preference, applicable only after the changed slots are shown to be semantically interchangeable.`.
- Judgment: When a bounded analysis uses separately named slots for candidates with the same role and applies the same downstream operations to each, prefer an indexed collection with shared accumulation and processing logic.
- Reviewer intent: Represent interchangeable candidate slots uniformly so accumulation and downstream processing can share one path.
- Desired quality: Maintainable bounded analysis without slot-specific accumulation and processing branches.
- Rationale: In the shown analysis, both slots are populated by the same distinct-candidate scan and then receive duplicated candidate updates. A bounded collection can centralize uniqueness, the established limit, and per-candidate handling. The no-exact-hit record does not establish that this implementation or preference exists in current upstream source.
- Scope: The same patch shape in an IPA struct analysis where a small fixed number of distinct field candidates are accumulated in interchangeable slots and processed by copied branches.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `f1`, `f2`, `op_field`, `peeling_count`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every read and write of the candidate slots and confirm that they represent the same role, are populated by the same scan, and receive the same downstream operations.
  - Identify conditional branches or processing blocks that differ only by the candidate-slot identifier.
  - For an indexed refactor, trace zero, one, the established maximum, and one-over-maximum distinct candidates; verify that uniqueness, rejection at the limit, and per-candidate updates remain unchanged.
- Counterexamples:
  - Keep separate fields when their positions have different semantic roles, lifecycles, or validation rules.
  - A fixed tuple whose named positions intentionally encode distinct meanings is not improved merely by replacing it with an array.
  - Matching field types alone do not establish that two slots are interchangeable.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63228:d9222230_dba4eae6`
- Related cards: `HG-EXP-0B97F5E90CF37A91`, `HG-EXP-3F2C58E76037E5C5`, `HG-EXP-BB376910B0DC4D84`

## `HG-EXP-F65ED59027D9F208` - Reuse matching shared host-wide arithmetic helpers

- Lifecycle: `active`; kind: `heuristic`; generality: `gcc_domain`; enforcement: `required when a current shared helper is shown to have a matching contract`.
- Judgment: Before adding a local helper for common HOST_WIDE_INT arithmetic, search current shared utilities by symbol and operation; reuse a shared helper only after its signedness, normalization, zero cases, and error behavior are shown to match.
- Reviewer intent: Avoid copy- or rebase-derived arithmetic implementations when a current shared GCC utility supplies the required contract.
- Desired quality: One canonical implementation for ordinary host-wide arithmetic, with explicit handling of genuine contract differences.
- Rationale: Parallel arithmetic helpers create uncertainty about which implementation is authoritative and can drift in edge cases or later fixes. Two independent intents establish the same reuse boundary, but recurrence is not proof that a matching helper still exists. The selected frozen-source evidence confirms HOST_WIDE_INT usage but does not verify the current name or contract of a shared GCD helper, so a current search remains mandatory.
- Scope: GCC and plugin C++ code introducing common arithmetic over HOST_WIDE_INT values, especially GCD- or LCM-related helpers.
- Applies by paths: `hcc1/aremap-utils.cc`, `hcc1/*.cc`, `gcc/*.cc`, `gcc/**/*.cc`, `gcc/*.h`, `gcc/**/*.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `HOST_WIDE_INT`, `get_gcd`, `get_lcm`, `gcd`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Search current headers and implementation files for the operation name, common synonyms, and equivalent algorithms before accepting a new helper.
  - Compare input and return types, signedness, normalization, zero and negative operands, overflow behavior, and error contracts between the local calculation and each candidate utility.
  - When contracts match, replace every local call, remove the redundant declaration and definition, and search for remaining references.
  - When retaining a local helper, document the exact contract difference and add boundary tests that would fail if the shared implementation were substituted.
- Counterexamples:
  - A specialized helper is justified when it has demonstrably different normalization, signedness, overflow, dependency-layer, or error semantics.
  - Similar names alone do not establish equivalence; do not reuse a shared helper until its current contract has been inspected.
- Taste dimensions: `reuse_existing_abstractions`, `test_oracle_quality`
- Source intents: `hgcc-plugin:63087:e90b110f_8d5f7c05`, `hgcc-plugin:64799:d39b1e80_a6acc97a`
- Related cards: `HG-EXP-01C524682E8828B0`, `HG-EXP-5F176C6987527E1D`, `HG-EXP-630461CAF1F90965`

## `HG-EXP-F86D77C8B9FCDF19` - Unify worklist expansion when roots and descendants share rules

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Low-severity refactoring suggestion contingent on demonstrated traversal equivalence.`.
- Judgment: When a definition walk expands its root and descendants by the same rule, seed the root and use one expansion path instead of duplicating root operand enumeration outside the worklist loop.
- Reviewer intent: Remove duplicate operand enumeration by feeding the root through the same worklist expansion path as its descendants without changing traversal coverage.
- Desired quality: A single, auditable worklist algorithm with explicit seeding, visitation, and termination behavior.
- Rationale: Duplicate root and descendant expansion can drift in filtering, ordering, or visited-set handling. Tree-SSA evidence confirms that worklist-based processing exists generally, but verification found no exact current hit for the project-specific APIs; this lesson applies only after code inspection establishes identical expansion rules.
- Scope: SSA definition worklists in C++ loop-analysis plugin code where inspection shows that root and descendant operand expansion are semantically identical.
- Applies by paths: `plugin/hcc1/tree-ssa-loop-matrix-exp.cc`, `plugin/hcc1/tree-ssa-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `iter_tree_set`, `tree_in`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Compare root seeding with in-loop descendant expansion and list every operand source, filter, ordering rule, and visited-set update used by each.
  - Construct the proposed state transition explicitly: initial worklist contents, pop behavior, visited marking, operand expansion, and termination.
  - Trace roots with zero operands, multiple operands, cycles, and existing set membership to confirm that each reachable definition is processed as intended.
  - Compare traversal traces or pass dumps before and after the refactor and run focused tests for both matching and rejected graphs.
- Counterexamples:
  - Separate root setup is justified when the root requires validation, normalization, or operand selection that descendants do not.
  - Two code blocks that look similar should not be unified when they intentionally use different filters, ordering, or visited semantics.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc:61073:b8293089_d0167b62`
- Related cards: `HG-EXP-E57FC2938DA33D72`

## `HG-EXP-F97519339155F450` - Require semantic value from new escape reasons

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `semantic_consistency_question`.
- Judgment: Before introducing a new escape reason for a return path, identify a downstream analysis or diagnostic decision that must differ from the established return reason; otherwise reuse the existing classification consistently in direct and recursive propagation.
- Reviewer intent: Keep return-driven escape classification consistent with established handling unless a distinct external-return policy is demonstrated.
- Desired quality: A minimal escape-reason taxonomy whose direct and recursive producers lead to coherent analysis decisions and diagnostics.
- Rationale: Equivalent escapes labeled differently can diverge in downstream handling, obscure diagnostics, and increase maintenance cost. The historical evidence did not identify the exact prior category or show the agreed revision, and the frozen upstream search found no exact matching API.
- Scope: Direct and recursive struct-reorganization escape propagation for return paths already represented by an existing escape classification.
- Applies by paths: `plugin/hcc1/ipa-struct-reorg.cc`, `plugin/hcc1/*struct-reorg*.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `IPA`
- Applies by keywords: `escape_return_external`, `mark_escape`, `recursive_mark_escape`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Enumerate existing return-related escape reasons and every downstream switch, policy check, dump message, and diagnostic that consumes them.
  - Compare the direct, recursive, and pre-existing return paths to determine whether they represent the same semantic boundary.
  - Add a distinct reason only if at least one intended consumer behaves differently, and add a test or dump oracle for that difference.
  - Verify that direct and recursive marking use compatible classifications unless their propagation semantics intentionally differ.
- Counterexamples:
  - An external-boundary return intentionally disables a different transformation or produces a distinct diagnostic; a separate reason is justified when that policy is tested.
  - A coherent taxonomy migration updates all relevant producers and consumers together; reusing the legacy reason locally would frustrate the intended redesign.
- Taste dimensions: `diagnostic_precision`, `evidence_for_cost_decisions`, `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:60173:6be65f03_7c3c788c`
- Related cards: `HG-EXP-2D324783BB162671`, `HG-EXP-E9B38FC103A5E6F7`

## `HG-EXP-FA42A64C93C87224` - Keep overlapping memory-effect checks cohesive

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `recommended implementation organization within the mandatory side-effect condition`.
- Judgment: When volatile accesses and ordinary data references participate in the same code-motion legality decision, classify them in the shared memory-reference traversal unless a separate phase has a distinct contract or coverage.
- Reviewer intent: Keep volatile and ordinary memory-effect classification in one coherent traversal when they govern the same motion decision.
- Desired quality: A single auditable legality path without overlapping side-effect scans or divergent exclusions.
- Rationale: Parallel special-case scans make it harder to see whether all effects are covered exactly once and allow their rejection rules to drift apart.
- Scope: Hoisting implementations with overlapping volatile and data-reference scans used for the same legality decision. The organization preference is historical and no exact current implementation was found.
- Applies by paths: `gcc/*hoist*.cc`, `gcc/tree-ssa-tensor-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`, `LOOP`
- Applies by keywords: `volatile`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate every traversal that classifies effects in the crossed region and record which operation kinds each one handles.
  - Compare the volatile decision with the ordinary data-reference decision to determine whether they use the same region, objects, and rejection result.
  - If their contracts coincide, consolidate the classification and verify that each relevant access is visited once.
  - Rerun positive and negative motion tests after consolidation to confirm that accepted and rejected candidates are unchanged.
- Counterexamples:
  - A separate volatile check covers operations that the data-reference traversal intentionally cannot represent.
  - The checks run at different lifecycle stages and have distinct, documented consumers or failure semantics.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:59832:a69d8b80_ab1795e0`
- Related cards: `HG-EXP-32D0062772634CC8`, `HG-EXP-82AF42C85564603F`, `HG-EXP-E9F068CDFBA72E33`

## `HG-EXP-FE270D9B148A7C16` - Compare address-analysis representations before suggesting reuse

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory design question: ask for a representation-fit comparison or an explanation of the mismatch. Do not require replacement, cross-checking, tests, assertions, or dump evidence from this lesson alone, and do not characterize the transformation as unsafe without independent evidence.`.
- Judgment: When a manual memory-reference decomposition feeds a trap-related decision, ask whether the proposed data-reference components correspond to the local base and offset and whether the interface preserves the tree operand the consumer needs; do not assume equivalence or require replacement without establishing that fit.
- Reviewer intent: Explore whether existing data-reference analysis can replace or inform manual memory-address decomposition without losing the tree operand required by the consumer.
- Desired quality: A deliberate choice between shared and manual address analysis based on whether their inputs, outputs, and operand representations fit the consumer.
- Rationale: Shared analysis can reduce parallel IR reasoning only when its input and results match what the consumer uses. Similar base and offset concepts do not establish equivalent representations, and an interface that cannot accept or preserve the required tree operand may be unsuitable. Without a demonstrated mapping, neither compulsory reuse nor a correctness defect follows.
- Scope: C++ IPA plugin logic that manually walks a GIMPLE memory reference and SSA definitions to derive address components for a trap-related decision while considering an existing data-reference abstraction.
- Applies by paths: `plugin/**/ipa_*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`, `SSA`
- Applies by keywords: `DR_BASE_ADDRESS`, `DR_INIT`, `DR_OFFSET`, `MEM_REF`, `data_reference`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the manual memory-reference and SSA-definition walk to identify the tree input and the derived base or offset values actually consumed by the trap-related decision.
  - Inspect the proposed data-reference interface at the review base and compare its accepted input and named components with those locally consumed values.
  - Base the review conclusion on demonstrated correspondence or a concrete representation mismatch; if neither is shown, leave reuse as an open design question rather than reporting an unsafe transformation or requiring replacement.
- Counterexamples:
  - The candidate interface cannot accept or preserve the particular tree operand that the consumer must examine, so retaining manual parsing may be appropriate.
  - A memory-reference occurrence that is not manually decomposed for a trap-related decision falls outside this case-specific review question.
- Taste dimensions: `reuse_existing_abstractions`, `representation_fidelity`
- Source intents: `hgcc:60493:049d6c26_b9823572`, `hgcc:60493:449a5b93_e28f50d7`
- Related cards: `HG-EXP-01C524682E8828B0`, `HG-EXP-1878CEA2224B0C6F`, `HG-EXP-1D703336456ADD64`, `HG-EXP-496FA63A8BA89873`, `HG-EXP-53AA26744FEFA526`, `HG-EXP-7BD7E184C3934012`, `HG-EXP-833EF49BF223B6F6`, `HG-EXP-90A73A33342FF1BA`, `HG-EXP-B65DDA38F1F14C66`, `HG-EXP-C4222E7854E42A3D`

## `HG-EXP-FF47701F0103F90D` - Collapse redundant operation-dispatch plumbing

- Lifecycle: `active`; kind: `smell`; generality: `subsystem`; enforcement: `moderate maintainability recommendation`.
- Judgment: Treat callback wrappers plus a parallel operation discriminator as a design smell when both only convey which memory operation is active; prefer passing the operation kind to the shared helper and dispatching there unless the callbacks provide independent behavior or extensibility.
- Reviewer intent: Keep closed-set operation selection visible in one central transformation helper when surrounding wrappers and callbacks merely reconstruct the same operation kind.
- Desired quality: Centralized, explicit variant dispatch without redundant callback plumbing.
- Rationale: When wrappers, callbacks, and a second discriminator all encode the same closed variant set, the abstraction has discarded context that later layers must reconstruct. Central dispatch preserves reuse while making supported variants and control flow easier to trace.
- Scope: Memory-builtin specialization and analogous loop-generation helpers where callbacks, one-purpose wrappers, and a separate kind value encode the same closed set of operations. Frozen upstream verification found no exact helper API, so this remains a limited subsystem design judgment rather than proof of current GCC architecture.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `inline_mem_val`, `memcmp`, `memcpy`, `memset`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace operation selection from each caller through wrappers, callback parameters, and discriminator values to the shared helper; identify layers that only forward or recover the operation kind.
  - List behavior genuinely supplied by each callback and behavior selected again by the discriminator; flag duplicate selection of the same closed variant set.
  - For each supported memory operation, compare transformed dumps and focused runtime tests before and after any dispatch refactor.
  - Inspect analogous loop-generation code in the same subsystem for the identical wrapper-and-discriminator shape, while keeping genuinely different algorithms separate.
- Counterexamples:
  - Callbacks supplied independently by multiple clients, carrying state, or forming a deliberate extension point are not redundant merely because an enum also exists.
  - Centralization is a poor fit when it would merge genuinely distinct transformation algorithms into an unrelated monolithic switch.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63281:50524236_8bf95b0c`
- Related cards: `HG-EXP-252AFD32B6655FC5`, `HG-EXP-9C8F0E03C79979D7`, `HG-EXP-BEFB2CDC4DE1BDD1`, `HG-EXP-F3A10C1BBA2A4E8C`
