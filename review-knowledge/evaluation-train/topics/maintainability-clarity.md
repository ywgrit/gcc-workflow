# maintainability_clarity

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-00A1C0066573AADE` - Keep a single-loop iterator declaration near first use

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `nit`.
- Judgment: When a local basic-block iterator is first used by one nearby iteration and nothing earlier needs it, place its declaration immediately before that iteration; retain earlier placement when branching, lifetime, cleanup, reuse, or a coherent declaration group requires it.
- Reviewer intent: Reduce declaration-to-use distance when a basic-block iterator belongs to one nearby loop and has no earlier purpose.
- Desired quality: Local variable placement that makes ownership and effective scope easy to see without changing lifetime semantics.
- Rationale: A near declaration reduces the region in which readers must track a loop-owned variable. Frozen current source confirms the iteration macro and contains both adjacent and separated declaration layouts, so it does not establish a mandatory universal convention. The evidence supports a conditional locality preference rather than a hard syntax rule.
- Scope: X86 C++ functions containing one basic-block iteration whose iterator declaration is separated from first use only by unrelated setup.
- Applies by paths: `gcc/config/i386/*.cc`, `gcc/config/i386/i386-features.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`
- Applies by keywords: `FOR_EACH_BB_FN`, `basic_block`
- Applies by change_kinds: `implementation`
- Checks:
  - Search the containing function for every definition and use of the iterator; confirm that no setup, branch, cleanup path, or later loop requires the earlier declaration.
  - Move the declaration next to the iteration in a trial diff and compile the affected code with warnings and checking enabled to detect scope or lifetime changes.
  - Compare nearby basic-block iteration patterns and declaration grouping, retaining a group when splitting it would reduce rather than improve clarity.
- Counterexamples:
  - Keep an earlier declaration when the variable is initialized or used across branches, reused by multiple loops, or participates in cleanup or lifetime-sensitive control flow.
  - A coherent group of iterator-state declarations may be clearer together even when one variable's first textual use occurs slightly later.
  - Existing current-source examples with intervening state setup show that immediate adjacency is not an invariant.
- Taste dimensions: `ownership_clarity`, `declaration_use_locality`, `local_consistency`
- Source intents: `hgcc:62082:4a19339f_de032b7c`
- Related cards: `HG-EXP-19A20F12645B81C3`, `HG-EXP-A8165BDA62F702B2`

## `HG-EXP-00B2DA45F1DE0856` - Weight Runtime-Benefit Heuristics by Reliable Profile Frequency

- Lifecycle: `active`; kind: `heuristic`; generality: `subsystem`; enforcement: `Advisory evidence request; profile weighting is conditional on reliable data and the stated objective.`.
- Judgment: When ranking fields for reorganization by expected runtime benefit, weight access incidence by reliable execution-profile frequency instead of treating every containing loop equally; retain an explicit static fallback when profile data is absent or unreliable.
- Reviewer intent: Make field-selection scores reflect expected dynamic use when reliable execution profiles are available.
- Desired quality: Evidence-based optimization choices aligned with runtime profitability.
- Rationale: Several cold-loop appearances can otherwise outrank one dominant hot-loop use even when the latter accounts for more dynamic accesses. Current review guidance asks heuristics to use evidence and existing cost or profile mechanisms, and an analogous IPA heuristic distinguishes hot and cold behavior. No exact current struct-reorganization API was found, however, so the analogy does not prove the historical score or identify a usable profile API.
- Scope: Struct-reorganization field ranking based on loop-associated accesses when runtime profitability is the objective; excludes unreliable-profile states and heuristics optimizing a different metric.
- Applies by paths: `hcc1/**/*struct*reorg*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `LOOP`
- Applies by keywords: `profile_count`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the heuristic's optimization objective and record the units of every score input.
  - Trace whether the current score counts static loop incidence, dynamic frequency, or a mixture of incomparable quantities.
  - Run a profiled case with one dominant hot loop and several cold loops and compare the selected field with the measured dynamic-access ranking.
  - Exercise missing, zero, inconsistent, and unreliable profile states and verify a documented conservative fallback.
  - Measure any added compiler-time cost of collecting or combining profile information.
- Counterexamples:
  - No reliable profile data exists, so a documented static incidence fallback is appropriate.
  - The heuristic intentionally optimizes a static compiler property rather than runtime accesses; profile weighting would target the wrong objective.
- Taste dimensions: `evidence_based_heuristics`, `runtime_profitability`
- Source intents: `hgcc-plugin:63210:6ec64f8f_361f5216`
- Related cards: `HG-EXP-864AB9C7FD5FEB17`

## `HG-EXP-00C683F597466A05` - Make Comment Tense Match Actor and Timing

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory, non-blocking editorial nit.`.
- Judgment: In an IPA implementation comment, use a past participle when the subject is in a required resulting state or an event has already completed; use active, future, or infinitive wording when the subject performs the action or the action has not yet occurred.
- Reviewer intent: Keep explanatory implementation comments grammatically precise about the actor, resulting state, and timing of an action.
- Desired quality: Clear, grammatically correct IPA comments that accurately describe required states and completed producer or pass relationships.
- Rationale: Confusing an action with its resulting state or completion time makes implementation rules and bailout explanations harder to understand and can misdescribe adjacent behavior. The available evidence does not establish the reviewed wording or a project-wide grammar rule, so this remains a narrow editorial preference.
- Scope: IPA implementation comments that describe an object's required resulting state or explain that another pass has already produced an IR object.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-array-remap.cc`, `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`
- Applies by keywords: `MEM_REF`, `generated`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Read the complete sentence and identify its subject, actor or producer, required state, and time relationship.
  - Compare the wording with the adjacent offset logic, producing action, or guarded branch and verify that it describes only behavior the implementation establishes.
  - Use a past participle only for a passive result or completed event; retain active, future, or infinitive wording for an action performed now or later.
  - Reread the corrected sentence and confirm that the actor and result are unambiguous.
  - Search nearby analogous comments for the same prose issue while leaving identifiers and exact quoted diagnostics unchanged.
- Counterexamples:
  - An active construction such as 'the pass should adjust the offset' correctly uses the base verb.
  - A comment about an action that will occur later correctly uses future or infinitive wording.
  - An identifier such as adjust_offset is code, not prose requiring grammatical rewriting.
  - A quoted diagnostic or identifier containing generate must remain exact.
- Taste dimensions: `documentation_precision`
- Source intents: `hgcc-plugin:64799:d3d4cbf6_594a4781`, `hgcc:60135:64b12b93_3802962d`
- Related cards: `HG-EXP-38BDFEA395E6103F`, `HG-EXP-509FE064144DB5AC`, `HG-EXP-64647D419DCEE988`, `HG-EXP-D1B81708F4C50D89`, `HG-EXP-EE70F1F92250F792`

## `HG-EXP-00CAEEA4E12DC9ED` - Initialize loop-only temporaries at first use

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Concrete should-level maintainability refactoring, subject to data-flow and lifetime checks.`.
- Judgment: For a temporary needed only within one loop iteration, declare and initialize it at its first use instead of default- or null-initializing it before the loop.
- Reviewer intent: Keep per-iteration state inside the loop body and initialize it directly where its value first becomes meaningful.
- Desired quality: Tightly scoped local state whose lifetime and data flow are immediately visible.
- Rationale: First-use initialization removes an otherwise meaningless initial state, prevents accidental use outside the loop, and reduces the state a reader must track. This judgment is retained at the narrow integration-header boundary because it has one direct source and no exact current-source match.
- Scope: Per-iteration C++ temporaries in compiler-integration header scans where the value has no use outside one loop iteration. The frozen upstream search did not verify a current analogue.
- Applies by paths: `hclog/*.h`, `hclog/hygon-logger-gcc.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `for`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace reads and writes of the temporary and confirm no value must enter the loop, survive an iteration, or be observed after the loop.
  - Identify the first expression that produces the meaningful value and declare the temporary at that point.
  - Compile the affected integration code or inspect its build result after moving the declaration.
  - Check branches within the loop to ensure the narrower declaration still dominates every use and does not duplicate required initialization.
- Counterexamples:
  - State intentionally carried between iterations must live outside the per-iteration scope.
  - A value shared by multiple branches may need declaration at their nearest common scope.
  - An object whose construction or destruction timing is semantically significant should not be moved solely to shorten its textual scope.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:62519:4811b14a_45754228`
- Related cards: `HG-EXP-846A3D170020679B`, `HG-EXP-AF741C21FAE1336A`, `HG-EXP-BB2B86AB9A8AFC87`, `HG-EXP-BF4F8AD39BC03F7B`

## `HG-EXP-04AC32593E8FAC83` - Make defensive branches match proven SSA contracts

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `advisory cleanup; require the contract proof before requesting removal`.
- Judgment: After code proves that a value has an SSA representation whose defining-statement contract is total, a null-definition branch is misleading; remove that impossible branch while retaining checks for meaningful representations such as a default definition.
- Reviewer intent: Make control flow reflect the proven SSA representation contract while preserving checks for representations that can actually occur.
- Desired quality: Invariant-accurate control flow without dead defensive conditions or lost exceptional-case handling.
- Rationale: A dead defensive condition obscures the real exceptional state and can teach maintainers an incorrect API contract, even when the condition does not change behavior.
- Scope: SSA-processing code in which a dominating proof and a locally verified representation contract establish a non-null defining statement. The frozen current-source search did not confirm the exact API contract.
- Applies by paths: `gcc/tree-ssa*.cc`, `gcc/tree-ssa-loop-precomp-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `SSA_NAME`, `GIMPLE_NOP`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the dominating kind check or other proof that establishes the value as an SSA name.
  - Read the defining-statement contract used by the patch and verify whether a null result is possible for that representation.
  - Distinguish nullability from a non-null sentinel or no-op representation used for default definitions.
  - Compare branch outcomes before and after removing the impossible condition, then exercise a default-definition case.
- Counterexamples:
  - The tree kind has not been validated before the defining-statement query.
  - The applicable API contract genuinely permits a null defining statement.
  - Removing the null condition would also remove distinct handling for a non-null default-definition representation.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59832:a42a41fa_62e0b3d5`
- Related cards: `HG-EXP-22C0CA72FFEF3F90`, `HG-EXP-39D4D313BA9E92A2`, `HG-EXP-8C70DE425BEC72C0`, `HG-EXP-900FFED397435D63`, `HG-EXP-B3E68FD6E296CC47`

## `HG-EXP-04FE09083361186F` - Name repeated tree paths when the name exposes structure

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `non-blocking clarity recommendation`.
- Judgment: Within one tree-pattern operation, extract a repeated, deeply nested operand path into a meaningful local when the name exposes a structural role or prevents equivalent-looking uses from drifting to different indices; leave isolated, obvious access inline.
- Reviewer intent: Make repeated tree-traversal roles and operand indices visually explicit before a structural matcher consumes them.
- Desired quality: Readable tree-pattern matching with locally visible structural roles and consistent operand selection.
- Rationale: A semantic local can turn repeated index paths into reviewable roles and reduce inconsistent later edits. Current upstream excerpts show both repeated direct TREE_OPERAND access and traversal through a named local, so current source demonstrates that the choice is contextual rather than a blanket rule.
- Scope: Repeated or nested GCC tree-operand traversal within one plugin matcher or structural comparison.
- Applies by paths: `hccx/*.cc`, `hccx/elunswitch.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `TREE_OPERAND`
- Applies by change_kinds: `implementation`
- Checks:
  - Within each logical matcher, identify operand paths that occur more than once or contain nested TREE_OPERAND calls.
  - For each repeated path, verify that a proposed local can be named for its structural role rather than merely numbered.
  - After extraction, compare every former occurrence to ensure the same base and operand indices are used.
  - Run the existing matcher tests or compare relevant dumps to confirm that the clarity-only edit did not change behavior.
- Counterexamples:
  - A single shallow TREE_OPERAND access is often clearer inline than behind an extra name.
  - Do not cache an operand in a local across a mutation of its base tree when a fresh read could produce a different value.
  - The mere presence of repeated TREE_OPERAND calls is not by itself a violation; current GCC source contains legitimate direct repetition.
- Taste dimensions: `local_consistency`, `reviewable_structure`
- Source intents: `hgcc-plugin:63272:597a3ac4_3ac4c491`
- Related cards: `HG-EXP-3AF88DCDF75909AE`, `HG-EXP-CF8E36D01425BDC7`, `HG-EXP-E79EE66D8DC311A2`

## `HG-EXP-0536E42A85AE5841` - Remove Unexplained Commented-Out Implementation

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory maintainability cleanup; seek clarification when purpose is uncertain, and request deletion or a rationale-focused rewrite only when the fragment lacks a current explanatory role.`.
- Judgment: In a changed IPA implementation, treat a complete executable statement or block left under comment syntax as a cleanup smell; remove it when the surrounding context gives it no current explanatory purpose.
- Reviewer intent: Keep the live implementation unambiguous by removing inactive executable fragments while preserving comments that explain current behavior or constraints.
- Desired quality: IPA source with active logic and purpose-bearing documentation, without unexplained executable alternatives embedded in comments.
- Rationale: Across the supplied diffs, the targeted text consists of inactive calls, a return, conditions, assignments, or a replaced block, while explanatory comments are outside the requested cleanup. The evidence therefore supports a narrow distinction between leftover implementation and purposeful documentation. The cited no-hit records do not establish whether this pattern exists in current upstream source.
- Scope: The reusable patch shape is a C++ IPA implementation diff that adds or retains complete executable statements under comment syntax beside live code, without a stated rationale, invariant, or illustrative role.
- Applies by paths: `**/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `//`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect added and retained comments in changed IPA implementation files for complete calls, returns, assignments, conditions, or brace-delimited blocks that could otherwise be executable statements.
  - Read the immediately surrounding live code and prose to determine whether each fragment explains a current invariant, constraint, example, or deliberate omission, or merely preserves inactive implementation.
  - When the purpose is unclear, ask for its intended explanatory role; request deletion when none is identified, or a prose rewrite when an underlying rationale still matters.
  - Inspect the revised diff to confirm that only inactive comment text was removed and that nearby rationale-bearing comments remain.
- Counterexamples:
  - Pseudocode or a code-shaped example that is integral to explaining the live algorithm is purposeful documentation, not leftover implementation.
  - A comment explaining why an operation is intentionally absent because of a current constraint should be retained or clarified even if it names the omitted operation.
  - An active conditional or preprocessor branch is executable configuration logic, not commented-out implementation, and falls outside this lesson.
- Taste dimensions: `active_path_clarity`, `production_code_hygiene`, `single_authoritative_path`
- Source intents: `hgcc-plugin:63087:8ec2a621_5a3b383a`, `hgcc-plugin:63087:c56fc379_58309142`, `hgcc-plugin:63210:f45d5f62_3057748f`, `hgcc-plugin:64107:125544cd_a8dc25e0`, `hgcc-plugin:64799:20a52470_9e5f4aac`, `hgcc:59464:11b072a7_57796cec`, `hgcc:60174:d8a611af_1ddfa226`
- Related cards: `HG-EXP-13A4108C6A697FFA`, `HG-EXP-19AB0206437DDAF4`, `HG-EXP-21544BC6EFBB3DD4`, `HG-EXP-4BFBB3BAF5363D7D`, `HG-EXP-54898A00A8E273A7`, `HG-EXP-600F8C9299DF61D4`, `HG-EXP-6D49A16B1CACB073`, `HG-EXP-72CE2629D86FC133`, `HG-EXP-813748A7B96F66FA`, `HG-EXP-81E95C2B815FECDF`, `HG-EXP-864AB9C7FD5FEB17`, `HG-EXP-B441F587CCBF4826`, `HG-EXP-D802D09A931FBABF`, `HG-EXP-FC1067F9CA074FF4`

## `HG-EXP-065CA47F0A9DCF2A` - Does each new file-local helper have a live entry path?

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Conditional non-blocking cleanup nit; removal is warranted only after the complete direct and indirect usage graph is checked.`.
- Judgment: For newly added file-local helpers with no apparent caller, prove reachability through direct calls, address uses, callbacks, or registration; if an entire helper island is unreachable, remove it together.
- Reviewer intent: Establish the complete helper call graph and remove a dormant helper island that adds maintenance surface without participating in behavior.
- Desired quality: A minimal implementation containing only reachable helpers with demonstrable callers or registration paths.
- Rationale: Dormant static functions obscure the implementation's real behavior, increase review and maintenance cost, and can produce unused-function diagnostics. Removing only the apparent entry helper can leave equally dead support logic behind.
- Scope: New file-local helpers in C++ compiler-plugin implementation files. The frozen upstream search supplied no exact implementation hit, so the historical helper call graph is not independently verified.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `static`
- Applies by change_kinds: `implementation`
- Checks:
  - Search the repository for direct calls and address-taking uses of every suspect file-local helper.
  - Inspect callback tables, plugin hooks, registration calls, macros, and other indirect-discovery mechanisms that a plain call search may miss.
  - Starting from proven live entry points, mark reachable helpers recursively and identify any disconnected helper island.
  - If the island is unreachable, remove all of it and rebuild with unused-function warnings plus the affected tests enabled.
- Counterexamples:
  - Do not remove a helper used through a callback table, registration mechanism, macro expansion, or another indirect path merely because no direct call is visible.
  - An externally visible API or intentionally retained compatibility entry point requires an ownership decision beyond this file-local cleanup question.
- Taste dimensions: `explicit_invariants`, `evidence_for_cost_decisions`
- Source intents: `hgcc:60493:2e126e8d_4244092b`
- Related cards: `HG-EXP-5382A8E0B138A1DB`, `HG-EXP-579DF880F6E270C2`

## `HG-EXP-0751705CEB5A175A` - Remove Operand-Count Predicates That Add No Match Information

- Lifecycle: `conflicted`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Treat as a non-blocking maintainability cleanup. Request removal only when the complete matcher makes the predicate unable to affect ordinary matching; do not present it as a demonstrated correctness defect, and evaluate assertions or diagnostics separately.`.
- Judgment: Treat an operand-count predicate as redundant when the complete matcher, regardless of textual condition order, restricts successful matches to a representation with a fixed count. Retain it when it changes accepted inputs or serves independent validation or diagnostics.
- Reviewer intent: Remove an operand-count rejection when the complete GIMPLE match pattern already fixes that count and the predicate cannot exclude another intended input.
- Desired quality: Concise GIMPLE recognizers in which each filtering condition distinguishes a realizable input shape.
- Rationale: A predicate that cannot affect the final match adds noise and suggests variability that the recognized pattern does not admit. Redundancy must be assessed across the complete recognition sequence, including form checks that occur later. The supplied current-source hits are tree or frontend construction examples and do not establish the relevant GIMPLE arity contracts.
- Scope: C++ GIMPLE recognizers in tree-SSA or IPA/plugin code where an operand-count predicate participates in the same recognition sequence as assignment and fixed-form right-hand-side checks. The fixed form may be recognized before or after the count predicate.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-tensor-hoist.cc`, `plugin/**/ipa*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `gimple_num_ops`, `is_gimple_assign`, `gimple_assign_rhs_code`, `ARRAY_REF`, `MULT_EXPR`, `POINTER_PLUS_EXPR`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate each operand-count predicate and identify the complete recognition sequence, including assignment, opcode, or right-hand-side form checks that appear before or after it.
  - Use the representation contract governing the matched GIMPLE form to determine whether the predicate can reject any input that would otherwise reach the matcher body; do not infer that contract from a similarly named tree constructor.
  - Check whether removing the predicate would let a different statement or right-hand-side shape reach later operand accessors.
  - Distinguish a recoverable nonmatch filter from an assertion or diagnostic for an internal invariant; the historical reviews support removing redundant filtering but do not settle assertion policy.
- Counterexamples:
  - The matcher deliberately accepts several forms with different operand counts.
  - The count predicate is the only condition preventing an unsupported statement shape from reaching a later operand accessor.
  - A verifier intentionally accepts malformed or external IR and uses the count check for independent validation or a distinct diagnostic.
  - A checking-only assertion documents an internal representation invariant rather than filtering ordinary matcher input.
- Taste dimensions: `explicit_invariants`, `low_noise_checks`, `signal_to_noise`
- Source intents: `hgcc:59832:77822e5f_5943b9b3`, `hgcc:60493:5fcd96d0_e60c62d5`, `hgcc:60493:c1fa3eb3_118be2ca`
- Related cards: `HG-EXP-24EB5EB02102B846`, `HG-EXP-509FE064144DB5AC`, `HG-EXP-50CCEB5857434233`, `HG-EXP-53EC44B903EE8E2E`, `HG-EXP-DE1263FECB32A023`, `HG-EXP-E0569FAF9A23DCB4`, `HG-EXP-F13A40A86E4B7217`
- Conflicting cards: `HG-EXP-2AF873D82EFFBDA6`

## `HG-EXP-089A34D335D8A344` - Explain non-obvious substitutions of analysis keys

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `optional documentation nit`.
- Judgment: When an IR normalization replaces the base or key used to record an analysis fact and the equivalence is not locally obvious, add a purpose-oriented comment explaining why the substitute is valid and why later lookups must use it.
- Reviewer intent: Make the semantic purpose of a parameter-derived base substitution auditable instead of forcing maintainers to infer it from IR-building operations.
- Desired quality: Maintainable compiler analysis whose non-obvious normalization steps state their invariant and purpose.
- Rationale: An unexplained substitution can look incidental, leading a maintainer to remove it or mix original and normalized keys. Current source contains an independent COMPONENT_REF construction whose comment explains the semantic reason for creating a dummy reference, which supports the value of purpose-oriented explanation but does not establish a universal commenting rule. The available checklist supplies only general transformation-legality guidance, so the judgment remains tied to non-obvious key normalization.
- Scope: Parameter-derived base substitution while collecting array definitions in GCC-plugin IPA/GIMPLE analysis, and closely analogous changes to cached analysis keys.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`
- Applies by keywords: `COMPONENT_REF`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the original and substituted bases through every map lookup, insertion, cache, and later comparison in the changed path.
  - State the invariant that makes the substitution valid, then verify that a nearby comment communicates that invariant and the reason for normalizing the key.
  - Check that all later accesses consistently use the intended original or normalized form and that the comment distinguishes their roles.
  - Remove purely mechanical narration from the proposed comment and confirm that it still explains the semantic consequence a maintainer could not infer locally.
- Counterexamples:
  - A self-evident assignment that neither changes identity nor affects later lookup keys does not need an explanatory comment.
  - A normalization fully explained by a nearby helper contract need not repeat the same explanation at every call site.
- Taste dimensions: `explain_non_obvious_semantics`, `local_consistency`
- Source intents: `hgcc:60493:13d2c4cc_05428e93`
- Related cards: `HG-EXP-DFDA88BC48D0469B`

## `HG-EXP-08F81CF022674A1C` - Simplify byte broadcast only with an explicit width proof

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Manual arithmetic and type proof plus focused tests; recommend the simplification only after equivalence is established.`.
- Judgment: For an eight-byte broadcast of a one-byte unsigned value, prefer width-qualified multiplication by 0x0101010101010101 when the width and overflow proof is explicit.
- Reviewer intent: Represent an eight-byte replication as its direct mathematical operation when the source range, unsignedness, destination width, and constant width make the equivalence demonstrable.
- Desired quality: A recognizable and width-conscious representation of byte replication.
- Rationale: For a value confined to its low eight bits, multiplication by a repeated-one-byte constant places the byte in all eight positions and can communicate intent more directly than staged shifts and ORs. The equivalence does not transfer automatically to wider inputs, signed arithmetic, or other replication widths.
- Scope: Unsigned eight-byte broadcasts from a value proven to fit in one byte and represented in a sufficiently wide host integer.
- Applies by paths: `hcc1/specialize-mem.cc`, `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `0x0101010101010101`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the input definition and prove that its value is unsigned and confined to the range 0 through 255 before the multiplication.
  - Verify that the result type and the constant-width mechanism provide at least 64 value bits and do not introduce signed overflow or truncation.
  - Compare the old and proposed expressions for boundary values 0, 1, 0x80, and 0xff, and add an exhaustive 256-value test when practical.
  - Confirm that the requested output is exactly eight identical bytes rather than a different lane width or layout.
- Counterexamples:
  - Do not use this identity when higher input bits may be set; multiplication would mix those bits into adjacent byte positions.
  - A four-byte, sixteen-bit-lane, signed, or target-endian layout requires a separate constant and proof rather than reuse of the eight-byte identity.
- Taste dimensions: `explicit_invariants`, `representation_clarity`, `width_awareness`
- Source intents: `hgcc-plugin:63281:6416e32c_6ae0f6b9`
- Related cards: `HG-EXP-C5F89E69B22D70CC`, `HG-EXP-CE8D220644FF4459`

## `HG-EXP-0910AF8D351A1C1D` - Do not imply nullability after proving a valid recurrence

- Lifecycle: `active`; kind: `taste`; generality: `subsystem`; enforcement: `required only when the null outcome is contractually impossible`.
- Judgment: After code has established a valid POLYNOMIAL_CHREC and the local contract guarantees its loop component, omit a null-recovery branch for get_chrec_loop unless malformed or stale trees can reach the call.
- Reviewer intent: Make defensive control flow reflect established scalar-evolution contracts without weakening validation at boundaries where recurrence validity is uncertain.
- Desired quality: Loop analysis whose branches communicate real IR invariants and do not advertise impossible recovery cases.
- Rationale: An unreachable branch obscures the contract and can lead maintainers to believe that a valid polynomial recurrence has an optional loop. Current documentation describes loop as one of the recurrence's three arguments, and multiple current call sites invoke get_chrec_loop after a POLYNOMIAL_CHREC test without a null check. Those examples do not explicitly prove non-null behavior for every malformed or stale tree, so removal remains conditional on validating the local input contract.
- Scope: Scalar-evolution consumers that call get_chrec_loop only after establishing a valid polynomial recurrence.
- Applies by paths: `gcc/tree-loop-tile.cc`, `gcc/*loop*.cc`, `gcc/graphite-*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `POLYNOMIAL_CHREC`, `get_chrec_loop`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every definition of the recurrence value and verify that a POLYNOMIAL_CHREC test dominates the get_chrec_loop call on all paths.
  - Inspect the current get_chrec_loop contract and representative callers; remove the branch only if valid recurrence nodes cannot produce a null loop in the reviewed context.
  - Exercise valid nested recurrences and every supported unknown or malformed input, verifying that invalid inputs are rejected before the accessor rather than by the questioned branch.
- Counterexamples:
  - Code that accepts an arbitrary tree or an unanalyzed recurrence must retain validation appropriate to that wider input domain.
  - A null check remains justified if stale recurrence nodes are possible or the current accessor contract explicitly permits a missing loop.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:63074:c5e07993_9f236416`
- Related cards: `HG-EXP-26D142CF35EA666C`

## `HG-EXP-0AD4B748B12E581D` - State a guard's actual acceptance boundary

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Tentative wording suggestion, requiring direct predicate evidence before requesting a change.`.
- Judgment: When a nearby comment summarizes a guard, describe the subset the predicate actually accepts rather than a broader parent class that also contains rejected forms.
- Reviewer intent: Prevent a nearby comment from promising a broader input class than the implementing predicate accepts.
- Desired quality: Documentation that precisely communicates the code's real input and behavior boundary.
- Rationale: Overbroad wording can make readers expect rejected forms to reach later logic and obscure assumptions made after the guard. Verification found no exact current-source site, and the available checklist requires current evidence without prescribing this wording, so the smell must be confirmed directly against the changed predicate.
- Scope: Comments adjacent to changed GIMPLE guards in IPA code, especially where a broad statement class contains both admitted and rejected forms.
- Applies by paths: `gcc/ipa-*.cc`, `gcc/ipa-fnsummary.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`
- Applies by keywords: `GIMPLE_ASSIGN`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Read the complete guard, including helper predicates, and enumerate the statement shapes that can pass it.
  - Test or reason through at least a load, a store, and a non-assignment form, then compare those results with the comment's nouns and quantifiers.
  - If the predicate is intentional, update only the comment; if behavior is meant to be broader, request separate implementation and test evidence instead of masking the mismatch with wording.
- Counterexamples:
  - If the predicate genuinely accepts every assignment form named by the comment, narrowing the wording to loads would be inaccurate.
  - A deliberately high-level comment need not restate helper implementation details when every form covered by its wording still satisfies the guard.
- Taste dimensions: `focused_patches`, `local_consistency`
- Source intents: `hgcc:60706:38d0a028_990f2a95`
- Related cards: `HG-EXP-4B4118AFC649582C`, `HG-EXP-52A44D7D781BCE18`, `HG-EXP-993A34DFE5D391E7`, `HG-EXP-9AE4DD561DC28936`, `HG-EXP-E27BC817A4837A73`

## `HG-EXP-0AEDBB416F93900C` - Match helper-name cardinality to its operation

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Nit-level naming correction.`.
- Judgment: When a helper performs the same operation over multiple peer fields or objects, use plural or collective terminology that signals the full scope of its responsibility.
- Reviewer intent: Let callers infer whether a helper operates on one item or a peer group without reading its implementation.
- Desired quality: Identifiers whose grammatical number accurately signals the scope of the operation they name.
- Rationale: A singular name can make maintainers assume that only one field is handled and conceal a grouped initialization invariant. The frozen source search found no exact helper API, so available verification supports only general naming consistency; this remains a local taste judgment.
- Scope: Helper naming in HCC1 IPA implementation changes where one operation initializes or updates multiple peer fields or objects.
- Applies by paths: `plugin/hcc1/ipa*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `field`, `fields`
- Applies by change_kinds: `rename`, `implementation`
- Checks:
  - Compare the helper's name with every peer field or object it mutates on each control-flow path.
  - Inspect callers, comments, and declarations to ensure that the chosen singular, plural, or collective term consistently describes the operation.
  - After renaming, search the scoped files for stale call sites or descriptions and build the affected plugin code.
- Counterexamples:
  - A helper intentionally operating on one selected item should retain singular terminology.
  - A helper named for one aggregate object may remain singular even when it initializes several internal fields of that object.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:60135:76b7549d_5a6679f6`
- Related cards: `HG-EXP-469E71BBAB0B425E`, `HG-EXP-6A1735D9F146340B`

## `HG-EXP-0B97F5E90CF37A91` - Isolate policy limits for equivalent candidate slots

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory extensibility and maintainability suggestion; if adopted, retaining the established default of two is required.`.
- Judgment: When a bounded analysis tracks otherwise equivalent candidates and their maximum count is policy rather than semantic arity, define that limit once and derive the collection capacity and overflow decision from it while preserving the current default.
- Reviewer intent: Express a policy limit for otherwise equivalent analysis candidates in one place while preserving the established default.
- Desired quality: A single explicit candidate-count bound with stable default behavior.
- Rationale: Encoding equivalent candidates as ordinally named slots embeds the current maximum in selection branches and encourages duplicated processing. A single bound provides one adjustment point, but does not by itself establish supported nondefault values or justify a user-facing option.
- Scope: Struct-analysis implementation code that accumulates a small bounded set of otherwise equivalent candidate fields.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `find_top_level_peeling_field`, `peeling_count`, `peeling_candidate`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare the candidate slots' roles and processing to determine whether they are equivalent positions or semantically distinct roles.
  - Locate declarations and comparisons that enforce the maximum number of distinct candidates, and verify that an adopted refactor derives them from one named bound.
  - Confirm that the bound retains the established default of two; do not require a public option or claim support for other values unless the patch defines those semantics.
- Counterexamples:
  - Keep an explicit arity of two when the algorithm assigns two positions genuinely different meanings.
  - Do not expose a user-facing option merely because an internal policy bound has been named.
  - A collection whose size is determined entirely by input semantics rather than an analysis cutoff does not need this policy-limit treatment.
- Taste dimensions: `explicit_invariants`, `sustainable_maintenance`
- Source intents: `hgcc-plugin:63228:d9222230_dba4eae6`
- Related cards: `HG-EXP-F5570AA6911F0C3D`

## `HG-EXP-0D114CF31F562CB5` - Name loop collections by population and scope

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory semantic-naming suggestion; require the population distinction, not any unevidenced exact spelling.`.
- Judgment: When a collection contains every innermost loop for a function, distinguish innermost loops from merely inner loops and expose the function-wide scope in the name when that scope is not locally obvious.
- Reviewer intent: Expose both the defining loop property and the collection's relevant scope so distant uses do not imply the wrong population.
- Desired quality: Semantically precise identifiers that make collection contents understandable without repeatedly consulting their declaration.
- Rationale: Conflating inner with innermost or hiding a function-wide population can lead readers to assume a local nest or an arbitrary subset. The exact adopted spelling is not evidenced, and frozen-source verification found no exact API hit, so this card prescribes semantic content rather than a particular identifier.
- Scope: Loop collections whose invariant is all innermost loops in the current function and whose uses are far enough from population to make that invariant easy to misread.
- Applies by paths: `gcc/tree-loop-tile.cc`, `gcc/tree-loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `inner_loops`, `loop`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Trace the collection's population logic and verify whether it contains all and only innermost loops for the current function.
  - Inspect distant use sites and determine whether the existing identifier can be mistaken for the children of a particular loop or an arbitrary nested-loop set.
  - Choose a name that encodes the invariant without adding a scope qualifier that is already unmistakable from a very small local context.
- Counterexamples:
  - A collection of the direct children of one loop should not be named as though it contains all function-wide innermost loops.
  - A tiny local scope where the declaration and all uses make the function-wide population obvious may not need an additional function-scope qualifier.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:63074:5a2c0925_2e2fdb41`
- Related cards: `HG-EXP-4B831280FCA09449`, `HG-EXP-D21C1EE4C5E9854B`, `HG-EXP-F1751DA767C9A369`, `HG-EXP-F3891B80CB4004C8`

## `HG-EXP-0E4F306AC8ECC912` - Consider Selector-Based Dispatch for Flat Alternatives

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Tentative refactoring question; no rewrite is required without an equivalence proof.`.
- Judgment: Ask whether adjacent conditions over the same stable selector would be clearer as selector-based dispatch, but recommend that refactoring only after proving the alternatives are mutually exclusive and semantically equivalent.
- Reviewer intent: Determine whether adjacent alternatives can use a clearer dispatch form without changing evaluation behavior.
- Desired quality: Readable control flow whose structure exposes mutually exclusive alternatives.
- Rationale: A switch can expose a flat set of alternatives more clearly than a long conditional sequence, but superficial similarity is not enough: evaluation order, state changes, fallthrough, and side effects determine equivalence.
- Scope: Adjacent conditional chains in plugin C++ implementation code when a switch or equivalent selector-based dispatch is proposed for readability. Current-source verification found no exact project-specific match, so this is a narrow refactoring question rather than a claim about an upstream implementation.
- Applies by paths: `plugin/hcc1/tree-reference-argument-promotion.cc`, `plugin/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `switch`
- Applies by change_kinds: `implementation`
- Checks:
  - List every branch predicate and verify that each tests the same selector rather than differently shaped state.
  - Trace writes between conditions and confirm that the selector and every later predicate input remain unchanged.
  - Demonstrate that at most one alternative should execute for each reachable input and that ordering has no observable effect.
  - Prototype or inspect the proposed dispatch form and run focused tests covering every alternative plus the default path.
- Counterexamples:
  - An earlier condition rewrites the value inspected by a later condition.
  - Several independent conditions may all need to execute for one input.
  - The predicates combine unrelated state that cannot be represented by one stable selector.
- Taste dimensions: `control_flow_clarity`
- Source intents: `hgcc:59504:f02a520a_e9e90018`
- Related cards: `HG-EXP-9EBDA88C10663333`

## `HG-EXP-0E5B0C5EB2579039` - Make nested-container relationships explicit in comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `non_blocking`.
- Judgment: Comments for nested containers should identify which level owns each key and value, and parallel declarations should describe equivalent relationships consistently.
- Reviewer intent: Prevent maintainers from assigning documented keys, values, or referenced objects to the wrong level of a nested container.
- Desired quality: Comments describe nested data structures with unambiguous ownership and locally consistent relational wording.
- Rationale: A nested map encodes relationships at multiple levels, so ambiguous grammar can attach a described key, value, or object to the wrong container. Current-source matches establish that hash_map remains in use, but they do not establish a mandatory English construction; this remains a narrow documentation judgment.
- Scope: Adjacent documentation for nested hash maps in plugin IPA implementation code.
- Applies by paths: `plugin/hcc1/ipa-array-data-relayout.cc`, `plugin/hcc1/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `hash_map`
- Applies by change_kinds: `documentation`
- Checks:
  - Locate changed comments adjacent to nested hash_map declarations or equivalent nested-container types.
  - For each comment, map every described key and value to the outer or inner container and verify that the prose names that relationship unambiguously.
  - Compare parallel declarations and verify that equivalent relationships use consistent terminology and grammatical structure.
  - Check that any wording correction preserves cases where a relative word legitimately serves as the clause subject or object.
- Counterexamples:
  - A comment for a flat map whose single key-to-value relationship is already explicit.
  - A clause in which “which” correctly serves as the subject, such as a description of a map which owns its storage.
  - Two adjacent containers with genuinely different semantics that require different descriptions.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:59381:ae129c17_83b6750d`
- Related cards: `HG-EXP-3B1A309760EC160A`, `HG-EXP-951907652C68AE1A`, `HG-EXP-A6B5BB5FC11AB3F0`

## `HG-EXP-10117EF6D4A5811E` - Document a helper's role in its surrounding interface

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking documentation nit.`.
- Judgment: When an internal helper's purpose is not clear from its name and immediate call site, its documentation should identify the higher-level operation it supports and explain why it carries non-obvious state.
- Reviewer intent: Make the relationship between a state-carrying internal helper and its higher-level entry point explicit to maintainers.
- Desired quality: Function documentation that explains both local operation and architectural role without presenting an internal helper as a standalone interface.
- Rationale: Operation-only comments can leave readers unsure which function is the intended entry point or why traversal parameters exist. No exact current upstream API was found, so this draft preserves the narrow documentation judgment without asserting that the named routines exist upstream.
- Scope: Internal loop-traversal helpers whose relationship to a higher-level operation or state-carrying role is otherwise unclear. Current-source verification is limited to a no-exact-hit record.
- Applies by paths: `plugin/hcc1/lsm-utils.cc`, `plugin/hcc1/*-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `get_num_loop_paths`, `get_num_loop_paths_dfs`
- Applies by change_kinds: `documentation`, `interface`, `implementation`
- Checks:
  - Inspect the helper comment and verify that it identifies the higher-level entry point and describes the support relationship.
  - Compare every non-obvious traversal-state parameter with the comment and require an explanation of why the helper, rather than the entry point, carries it.
  - Inspect the call graph to ensure the documented relationship is accurate; revise the wording if the helper also has independent callers.
- Counterexamples:
  - A genuinely standalone routine has no higher-level entry point to name.
  - A small file-local helper has one adjacent caller, and its name and parameters already make the relationship and state purpose unambiguous.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:59381:896019ae_e1f23b50`
- Related cards: `HG-EXP-1733D739BE5A492C`, `HG-EXP-3B1A309760EC160A`, `HG-EXP-5382A8E0B138A1DB`

## `HG-EXP-102EF8FB63D505E1` - Keep small local transformation phases visible

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory nit; apply only after confirming the helper's size, reuse, and abstraction value.`.
- Judgment: Prefer keeping a short, single-use setup block inline with a phase comment when its helper only labels a local step and seeing the surrounding CFG state and order is more valuable than extraction.
- Reviewer intent: Avoid forcing readers across an abstraction boundary when a short, single-use helper merely labels one local CFG or loop setup phase.
- Desired quality: Readable transformation code whose state changes and execution order stay visible while meaningful reuse, invariants, ownership, and test boundaries remain encapsulated.
- Rationale: An overly fine-grained helper can hide the exact state on which adjacent transformation steps depend, but inlining can also destroy a useful invariant or test boundary. The frozen source has no exact helper hit, so its size and reuse are unverified; authoritative evidence only supports asking single-caller wrappers to demonstrate purpose.
- Scope: Small helper extraction inside a CFG or loop transformation where one call appears to label a local setup phase.
- Applies by paths: `plugin/hcc1/ipa-lu-data-layout.cc`, `plugin/**/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`
- Applies by keywords: `prepare_loop_entry`, `insert_data_layout`
- Applies by change_kinds: `implementation`
- Checks:
  - Count all calls, address-taking uses, callback registrations, and tests of the helper.
  - Inspect the complete body and record its size, state dependencies, early exits, invariants, ownership effects, and whether it can be tested independently.
  - Review the body in execution order at its call site; if a phase comment preserves the useful name without losing an abstraction boundary, inline it and run the affected CFG and loop tests.
- Counterexamples:
  - The helper is reused, enforces a nontrivial invariant, owns cleanup, or provides a valuable independent test seam.
  - Inlining would duplicate logic or make the main transformation materially harder to scan.
- Taste dimensions: `explicit_invariants`, `ownership_clarity`, `reuse_existing_abstractions`
- Source intents: `hgcc:60135:183c7b43_8bc77951`
- Related cards: `HG-EXP-1733D739BE5A492C`, `HG-EXP-A8165BDA62F702B2`, `HG-EXP-DDD969637D53E9F4`

## `HG-EXP-106B57C8ACB3835B` - Name sticky flags for the event already observed

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-priority advisory naming guidance.`.
- Judgment: Name a monotonic boolean for the event that has occurred, rather than naming it like a predicate of the current item.
- Reviewer intent: Distinguish historical traversal state from a predicate describing only the current node.
- Desired quality: Event-oriented names that accurately communicate sticky boolean semantics.
- Rationale: A current-state name can make readers expect the flag to toggle, while an event-oriented name communicates that it remains true after the first occurrence. Current-source matches for the historical identifiers are unrelated to this sticky-state pattern, so they provide no current implementation corroboration.
- Scope: Internal sticky booleans that record whether a traversal event has occurred.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-abortinsert.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `SSA`
- Applies by keywords: `end_bb`, `is_end`, `hit_end`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Trace all writes to determine whether the value records an event history or describes the current traversal item.
  - Read every use site and verify that the proposed event-oriented name remains accurate after the traversal moves beyond the triggering node.
  - Search all declarations and references and update the internal rename atomically.
  - Compile the affected translation unit and run tests that read the flag both at and after the triggering event.
- Counterexamples:
  - The boolean is recomputed for the current item, making a present-state predicate name accurate.
  - The value can reset, toggle, or encode more than whether one event has occurred.
  - The identifier is externally consumed or stable, so an internal readability preference does not by itself authorize a breaking rename.
- Taste dimensions: `local_consistency`, `explicit_invariants`
- Source intents: `hgcc:62896:723ab18f_735725c9`
- Related cards: `HG-EXP-1949D1175B0C42F9`, `HG-EXP-48A3580D72C0E6E1`, `HG-EXP-8C7B0334E48556EF`, `HG-EXP-F64C4B80835E246D`

## `HG-EXP-10A1059D8DDC8CD5` - Simplify matchers only after proving canonical operand order

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory simplification; remove the alternative only after the canonical-order invariant is demonstrated.`.
- Judgment: For a commutative binary matcher operating after a verified canonical GIMPLE stage, test only the operand position guaranteed to hold a constant; retain broader handling when that ordering is not established.
- Reviewer intent: Remove an unreachable mirrored operand alternative only when the matcher's GIMPLE stage guarantees constant placement.
- Desired quality: Simple, representation-aware pattern matching with explicit canonical-form assumptions.
- Rationale: Encoding unreachable alternatives hides the representation invariant, but deleting defensive handling without proving the stage can silently reduce coverage. Current GCC evidence shows selected Ada tree matchers checking a constant in the second operand, and the authoritative material recognizes commutative normalization, but neither proves a universal post-GIMPLE operand-order guarantee; the lesson is therefore conditional and local.
- Scope: Matchers for commutative binary assignments after a proven canonical GIMPLE stage.
- Applies by paths: `plugin/hcc1/ipa*.cc`, `plugin/hcc1/ipa-alignment-prop.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `BIT_AND_EXPR`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Locate the exact IR stage at which the matcher runs and identify the canonicalization guarantee for constants in commutative binary assignments.
  - Inspect representative dumps or checking assertions to confirm that the zero constant reaches the guaranteed operand position.
  - Enumerate every caller and input form, then remove the mirrored test only if no pre-canonical or manually constructed form can reach it.
  - Add or inspect a focused test that distinguishes the canonical form from an unsupported noncanonical form.
- Counterexamples:
  - Pre-GIMPLE trees and manually built or otherwise noncanonical expressions may place a constant in either operand.
  - A noncommutative operator cannot use a commutative operand-order simplification.
  - If no current source or pass invariant proves operand placement, retaining the symmetric check is not redundant.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:60493:b09a232a_e6c0958b`
- Related cards: `HG-EXP-53EC44B903EE8E2E`, `HG-EXP-9B3162535E6AED62`, `HG-EXP-C6C8EFD2E7BB49D8`

## `HG-EXP-12098FE1FF69E628` - Make Heterogeneous Opcode Dispatch Auditable

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory maintainability guidance; require behavioral equivalence, not a switch solely for syntactic uniformity.`.
- Judgment: For a helper that accepts several discrete GIMPLE RHS codes and applies extra constraints to only some codes, prefer a switch or equally explicit case structure over a growing compound predicate.
- Reviewer intent: Make a helper's supported GIMPLE opcode set and exceptional per-opcode constraints easy to inspect and extend.
- Desired quality: Readable opcode dispatch in which every supported case and its additional conditions are explicit.
- Rationale: An explicit case structure makes an enum-like support set auditable and keeps exceptional operand rules adjacent to the affected opcode. Current evidence confirms that gimple_assign_rhs_code yields expression codes, but the exact source hits merely show MINUS_EXPR elsewhere and do not establish a project-wide requirement to use a switch; the judgment therefore remains advisory and narrow.
- Scope: Small GIMPLE or IPA helper predicates that accept several tree_code values while attaching additional operand constraints to a subset.
- Applies by paths: `plugin/hcc1/ipa-struct-reorg.cc`, `plugin/hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `gimple_assign_rhs_code`, `MINUS_EXPR`, `supported_rhs_code`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate every RHS code accepted by the helper and verify that each appears exactly once in the dispatch structure.
  - Construct a truth table for supported, unsupported, and specially constrained codes and compare behavior before and after restructuring.
  - Verify that operand restrictions for MINUS_EXPR are evaluated only for that case and that the RHS code is not redundantly recomputed throughout one decision.
- Counterexamples:
  - A predicate accepting two uniform codes with no case-specific conditions may remain clearer as a short boolean expression.
  - A generated or data-driven opcode table can be more explicit than a switch when all cases share the same validation rule.
- Taste dimensions: `explicit_invariants`, `auditability`
- Source intents: `hgcc:60174:d6af8ac3_b5463d62`
- Related cards: `HG-EXP-72C495D9B15D3256`, `HG-EXP-C02587DAD5C5F3E3`, `HG-EXP-CF7308752BA0FEB5`

## `HG-EXP-126D7485DEEB185D` - Remove aliases that create no distinct role

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Manual data-flow review followed by build and focused tests; a maintainability smell rather than an automatic deletion rule.`.
- Judgment: Treat a local that merely copies another handle, is never rebound, and has no distinct semantic role as removable redundancy.
- Reviewer intent: Avoid giving one logical handle multiple interchangeable local names unless the alias captures a meaningful role, lifetime, or value boundary.
- Desired quality: A single unambiguous name for one logical value and minimal unnecessary local state.
- Rationale: Interchangeable names increase cognitive load and can imply a distinction that does not exist. Later edits may also update checks through one name while overlooking the other.
- Scope: Local C++ aliases that exactly copy another handle, are never rebound, and are used interchangeably with the original.
- Applies by paths: `hcc1/specialize-mem.cc`, `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `auto`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the alias from initialization to its last use and confirm that neither the alias nor the original is rebound or mutated in a way that changes their relationship.
  - Check whether the alias captures a pre-mutation value, performs a conversion, satisfies an interface, or names a distinct semantic role.
  - Remove a truly redundant alias, use the surviving name consistently, then compile and run the affected tests.
  - Search the edited region for remaining mixed uses that could still suggest two different values.
- Counterexamples:
  - Keep an alias that snapshots a value before the original is changed.
  - Keep a role-named view or converted handle when it communicates semantics that the original name or type does not carry.
- Taste dimensions: `local_consistency`, `minimal_state`, `role_legibility`
- Source intents: `hgcc-plugin:63281:6bb02ef4_20163b50`
- Related cards: `HG-EXP-BFA0597AE4205BA3`

## `HG-EXP-144DDFD4B2B3D726` - Let established SSA identity carry its implied definition

- Lifecycle: `active`; kind: `invariant`; generality: `subsystem`; enforcement: `direct_technical_simplification`.
- Judgment: When two operands have already been proven to be the same SSA name, use that identity as the match and derive the defining statement when needed; do not retain a second producer comparison or pointer bookkeeping that cannot discriminate.
- Reviewer intent: Make SSA matching state the decisive identity relation once and avoid metadata checks already implied by it.
- Desired quality: Minimal SSA analysis logic whose conditions correspond to independent facts.
- Rationale: Each SSA name has one definition, so equality of the names entails equality of a producer derived solely from that definition. Removing the entailed comparison makes the actual match condition auditable. Current source evidence confirms SSA-name and definition reconstruction remain present but does not show the same matching pattern or the historical local metadata.
- Scope: GIMPLE SSA matching code where both compared trees are established SSA names and producer information is obtained solely from the SSA definition.
- Applies by paths: `hcc1/tree-precunroll.cc`, `**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `SSA_NAME`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace all guards reaching the comparison and verify that both operands are SSA_NAME nodes and that exact node identity has already been established.
  - Trace the producer value to SSA_NAME_DEF_STMT or its equivalent and confirm it is derived solely from the same SSA name rather than independently maintained metadata.
  - Remove the redundant producer state and verify that no later code consumes it for another purpose or changes search termination behavior.
  - Run focused same-name and different-name tests and enable SSA verification for the affected pass.
- Counterexamples:
  - The operands are arbitrary tree expressions or distinct SSA names whose defining expressions require a separate equivalence analysis.
  - The producer field is independently maintained, normalized, or selected using information not determined by the SSA name.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63219:2da9bda7_1c110d46`
- Related cards: `HG-EXP-22C0CA72FFEF3F90`, `HG-EXP-8C70DE425BEC72C0`, `HG-EXP-900FFED397435D63`, `HG-EXP-B3E68FD6E296CC47`, `HG-EXP-C6935B0DF841E393`, `HG-EXP-E8A708E609F8EEB2`

## `HG-EXP-14EAC891D3F41DCD` - Use known graph indices when ownership is invariant

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory review question; simplify only after the ownership and ordering invariants are proved.`.
- Judgment: When a data reference is obtained directly from a graph vertex and statement-to-vertex ownership is unique, use the known vertex index; repeated reverse lookups and swap or direction-reversal branches need a demonstrated case or should be removed.
- Reviewer intent: Expose and use data-reference ownership and pair-order invariants so repeated graph searches and unreachable normalization code do not obscure dependence direction.
- Desired quality: Clear, invariant-driven dependence construction without redundant reverse lookups.
- Rationale: Repeated lookups add cost and conceal an invariant that should be explicit, but deleting them without proving unique ownership can change dependence direction. Current snippets confirm that \`RDG_DATAREFS\` selects storage by a vertex index, but they do not establish unique statement ownership, pair ordering, or that a normalization branch is unreachable.
- Scope: Pairwise dependence construction over data references stored on ordered loop-dependence graph vertices.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `RDG_DATAREFS`, `rdg_vertex_for_stmt`, `DR_STMT`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace graph construction and prove that every reference returned from a vertex's data-reference collection maps uniquely back to that vertex.
  - Prove the pair iterator's ordering relation at the lookup site, including filtering or graph mutation that could invalidate it.
  - In a checking build, assert that any reverse lookup equals the already-known index before removing the lookup and normalization branch.
  - Run dependence and distribution tests before and after simplification and compare every direction and conservative-conflict outcome.
- Counterexamples:
  - Keep the lookup when references originate from arbitrary pairs rather than directly from indexed vertex collections.
  - Keep normalization when one statement may belong to multiple vertices, graph indices can change, or filtering destroys the claimed ordering.
  - A lookup that performs required validation or canonicalization is not redundant merely because its usual result equals the known index.
- Taste dimensions: `explicit_invariants`, `ownership_clarity`, `evidence_for_cost_decisions`
- Source intents: `hgcc:62809:b74f7bfc_0825652b`
- Related cards: `HG-EXP-92FBFEF45E4B2AF0`

## `HG-EXP-1733D739BE5A492C` - Explain orchestration phases and invariants

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Require a proportionate orchestration explanation during review, but do not treat inadequate prose alone as a demonstrated functional correctness blocker.`.
- Judgment: For an orchestration function composed of several significant helper calls, document the algorithm's phases, the responsibility delegated to each phase, and any ordering or state invariant needed to understand the composition. Avoid both name-restating summaries and brittle line-by-line narration.
- Reviewer intent: Make complex pass orchestration auditable by documenting why its significant helper operations exist, how their responsibilities compose, and which ordering constraints matter.
- Desired quality: Maintainable orchestration logic whose algorithm can be reviewed without reconstructing it solely from helper calls.
- Rationale: A shallow summary hides sequencing and responsibility boundaries, forcing maintainers to infer the algorithm from distributed implementations. No exact current-source hit was found, so this taste is limited to functions with the evidenced orchestration complexity rather than any named upstream function.
- Scope: Complex loop-pass orchestration whose behavior is distributed across several helper calls. The frozen upstream snapshot contains no exact function hit.
- Applies by paths: `gcc/tree-loop-group-tile.cc`, `gcc/tree-loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `get_consecutive_loop_nests`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Outline the function's phases and list the state each significant helper consumes, produces, or invalidates; compare that outline with the documentation.
  - Verify that the comment explains why the helpers occur in their current order and identifies any failure or filtering stage that changes later behavior.
  - Read the comment without opening helper bodies and confirm that it conveys the orchestration's purpose while leaving leaf implementation details to the helpers.
  - After modifying helper calls or their order, recheck the summary for stale sequencing claims and remove line-by-line details likely to drift.
- Counterexamples:
  - A trivial leaf helper with one obvious operation does not need a phase-by-phase narrative.
  - A comment that enumerates every call without explaining responsibilities or ordering is not an adequate orchestration contract and will become stale easily.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc:59470:6774e909_7707c149`
- Related cards: `HG-EXP-10117EF6D4A5811E`, `HG-EXP-102EF8FB63D505E1`, `HG-EXP-CBB8A4C08AC90089`

## `HG-EXP-178C870086411B4D` - Expose collection-wide effects in paired helper names

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory naming guidance rather than a demonstrated correctness blocker.`.
- Judgment: When paired analysis helpers both operate across a stored collection of functions, both names should expose that collection-wide scope; a scope-neutral name is misleading when it can be read as operating only on the current or supplied function.
- Reviewer intent: Expose effect breadth at call sites and preserve semantic symmetry between paired analysis setup and teardown helpers.
- Desired quality: Self-documenting helper names that make collection-wide side effects and lifecycle pairing obvious.
- Rationale: Names are part of a helper's contract. Asymmetric scope cues can make paired operations appear to affect different domains and can hide broad cleanup side effects. Frozen-source verification found no exact helper API hit, so this is a narrow lesson for analogous paired dominance helpers rather than a claim about a current GCC interface.
- Scope: Paired dominance-information setup and cleanup helpers in an IPA plugin when both iterate a stored collection of function nodes; excludes helpers operating only on a supplied or current function.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `IPA`
- Applies by keywords: `clean_dom_info`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Trace each paired helper's body and callees and record whether it affects one function, the current function, or every function in a stored node set.
  - Compare the setup and teardown declarations, definitions, and call sites; verify that their names encode the same scope when their iteration domains match.
  - Search the affected subtree for the old identifier after a rename and verify that declarations, calls, comments, and function-pointer references were updated consistently.
- Counterexamples:
  - A helper that accepts one explicit function and changes dominance information only for that function does not need a collection-wide qualifier.
  - Paired helpers that genuinely operate over different domains should not be forced into symmetric names that conceal the difference.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:60493:691fc7a6_89f1c9c7`
- Related cards: `HG-EXP-447604368F83CCF3`, `HG-EXP-712B188934DD28AB`, `HG-EXP-B1F2990E600CE6BC`

## `HG-EXP-180728CDE95FC713` - Make hidden relation symmetry visible at the contract boundary

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory clarification; documentation is warranted when code or an existing contract does not already make the invariant evident.`.
- Judgment: When a consumer's correctness depends on a producer populating both orientations of a relation, state that symmetry in the producer's contract or adjacent invariant documentation.
- Reviewer intent: Expose the producer invariant that makes an otherwise asymmetric-looking consumer operation correct.
- Desired quality: Reviewable producer-consumer contracts that remain clear when relation construction or consumption changes.
- Rationale: An undocumented symmetry dependency looks accidental and can silently become false when construction changes. No exact current upstream implementation was found, so the draft records a local documentation preference rather than claiming a current GCC-wide convention.
- Scope: Non-obvious symmetry contracts between relation producers and consumers in loop-transformation implementation files. Current-source verification contains only a no-exact-hit limitation.
- Applies by paths: `plugin/hcc1/tree-loop-strip-mining.cc`, `plugin/hcc1/tree-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `remapping`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Locate the producer's contract or nearby comment and verify that it explicitly states bidirectional population rather than merely calling the relation equivalent.
  - Compare the documented invariant with every insertion path and reject a comment that asserts symmetry not implemented by the code.
  - If the invariant is intentionally local to one consumer, place the explanation next to that shortcut and identify the responsible producer.
- Counterexamples:
  - The relation type or key abstraction inherently enforces unordered-pair semantics and its established contract already makes symmetry explicit.
  - The consumer queries both orientations, so its correctness does not depend on symmetric population.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59381:54a53547_cd16415c`
- Related cards: `HG-EXP-8DE91BB2AD94B8B7`, `HG-EXP-97BA0A579F28F2B4`

## `HG-EXP-1919AB586567BA0E` - Keep legality decisions cohesive

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory: request reorganization only when it preserves ordering, state, and failure behavior.`.
- Judgment: When several legality checks inspect the same loop region and contribute to one decision, organize them as a cohesive decision or shared analysis when doing so preserves their ordering, state, and failure semantics.
- Reviewer intent: Make a transformation's complete legality decision reviewable by grouping compatible checks and sharing the facts they collect about the same region.
- Desired quality: Cohesive, comprehensible legality logic whose dependencies, ordering, and failure behavior remain explicit.
- Rationale: A long sequence of isolated checks can hide interactions and gaps in the overall legality argument. Shared facts also reduce the chance that related checks develop inconsistent views of the candidate. Current-source verification found no exact hit for the pass-specific organization, so this is a narrow design judgment rather than a claim about current GCC code.
- Scope: Legality pipelines in Tree SSA loop transformations where several helpers inspect the same candidate region.
- Applies by paths: `gcc/tree-ssa-tensor-hoist.cc`, `gcc/tree-ssa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `verify_hoist`
- Applies by change_kinds: `implementation`
- Checks:
  - List every helper on the candidate-eligibility path and record the loop region, facts read, state changed, and early exits for each helper.
  - Group only checks that consume the same facts, then compare the before-and-after call order and rejection outcomes for every exit path.
  - Run the affected pass tests and compare optimization dumps to confirm that reorganization does not admit or reject different candidates.
- Counterexamples:
  - Keep checks separate when one mutates analysis state, depends on an earlier failure, or intentionally reports a distinct rejection reason.
  - Do not introduce a shared analysis object when the checks inspect different loop levels or sharing would compute substantially more data for candidates rejected early.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:59832:148a0b8d_dbe53bb5`
- Related cards: `HG-EXP-B5DCCB116CEDE0B2`, `HG-EXP-E9D86AA5934BCE9C`

## `HG-EXP-191E51B0B1BBF820` - Describe selector initialization truthfully

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Correct-or-remove clarity request even when complete overwrite makes the initializer behaviorally irrelevant.`.
- Judgment: A comment about permutation-selector initialization should distinguish the literal fill value from its API meaning and from the state produced after later overwrites; it must not call a numeric placeholder zero unless the API actually gives it zero-selector semantics.
- Reviewer intent: Keep comments from turning an implementation placeholder into a false claim about vector-selector semantics.
- Desired quality: Comments that distinguish literal initialization, API meaning, and the postcondition established by later overwrites.
- Rationale: A false initialization comment can mislead later maintenance even when complete overwrite makes the literal behaviorally irrelevant. Current source notes that \`vec_perm_indices\` clamps elements, which makes a casual zero-sentinel interpretation unsafe, but it does not show the reviewed initializer or comment; this is therefore a narrow comment-accuracy lesson.
- Scope: Comments attached to numeric placeholder initialization and subsequent overwrite logic for vector-permutation selectors.
- Applies by paths: `gcc/tree-vect*.cc`, `gcc/tree-vect-stmts.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `TARGET`
- Applies by keywords: `vec_perm_indices`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Compare each initialization comment with the exact literal or operation in the adjacent code.
  - Verify any claimed lane meaning against available API semantics rather than inferring it from the numeric value.
  - If later writes make the initializer irrelevant, rewrite the comment to state the overwrite invariant or remove the misleading semantic claim.
  - Recheck the comment after changes to lane counts, loop bounds, or conditional assignments.
- Counterexamples:
  - A comment explicitly calls the fill an irrelevant poison value and the code clearly proves complete overwrite before construction.
  - A comment describes the established logical vector result after construction rather than claiming that the literal initializer itself has that meaning.
- Taste dimensions: `explicit_invariants`, `comment_accuracy`
- Source intents: `hgcc:60290:383d9904_73be5424`
- Related cards: `HG-EXP-223765DB39529C95`, `HG-EXP-A3762EA1E442C254`, `HG-EXP-FC806C9F5EDC56D4`

## `HG-EXP-19AB0206437DDAF4` - Keep commented declarations out of live interfaces

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `nit_level_cleanup_request`.
- Judgment: Remove a commented-out declaration from a live interface unless the comment documents an intentional design decision, actionable TODO, or maintained example.
- Reviewer intent: Remove obsolete commented-out code once it no longer represents an active interface or documented design decision.
- Desired quality: A concise class interface containing active declarations and meaningful, maintained documentation.
- Rationale: Dead declarations can be mistaken for planned or supported APIs, drift from implementation, and pollute searches. The frozen upstream search found no exact matching API, so it does not establish whether the historical declaration remains in current code.
- Scope: Obsolete function declarations left as comments inside active struct-reorganization class interfaces.
- Applies by paths: `plugin/hcc1/ipa-struct-reorg.cc`, `plugin/hcc1/*struct-reorg*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `reuse_check_subfunc`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Search for the commented identifier's implementation, callers, and active declarations to determine whether it still represents an interface.
  - If it is intentionally planned or disabled, replace the dead declaration with a concise rationale or actionable TODO that states the decision boundary.
  - If it has no active role or explanatory value, delete the commented code and confirm that nearby documentation remains coherent.
- Counterexamples:
  - A short code fragment is maintained as an explanatory example and is clearly presented as documentation rather than a disabled declaration.
  - A target- or configuration-dependent interface is intentionally shown with a current explanation of its gating condition.
- Taste dimensions: `interface_signal_to_noise`
- Source intents: `hgcc:60173:14e7ae62_6c2d9cdd`
- Related cards: `HG-EXP-0536E42A85AE5841`, `HG-EXP-21544BC6EFBB3DD4`

## `HG-EXP-19F1916E6DF16764` - Comment nontrivial local conversion helpers

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory documentation request; the evidence establishes neither a general blocking rule nor a verified completed edit.`.
- Judgment: When a loop transformation adds a nontrivial file-local conversion helper, add a concise leading comment if its purpose is not evident from its signature and nearby code.
- Reviewer intent: Make a newly introduced local conversion helper understandable at its definition with a concise, accurate purpose comment.
- Desired quality: A locally understandable helper whose leading comment accurately summarizes its conversion purpose without promising behavior beyond the implementation.
- Rationale: The review requests a comment for a newly added local conversion helper, and the adjacent body contains type-dependent behavior that supports a short purpose summary. The acknowledgement reports completion, but no later diff showing the requested comment is supplied, so completion is not verified. The evidence does not support requiring an exhaustive side-effect, fallback, caller, or testing contract.
- Scope: New file-local conversion helpers in loop-transformation plugin sources that construct GIMPLE or SSA values and whose purpose is not immediately clear.
- Applies by paths: `plugin/hcc1/tree-loop-*.cc`, `plugin/hcc1/tree-loop-distribute-math-patterns.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `gimple_build_assign`, `make_ssa_name`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Identify newly added file-local conversion helpers in the diff and determine whether their purpose is clear from the signature and surrounding code.
  - When a purpose comment is warranted, compare it with the helper's signature and body to ensure that it states the conversion accurately without adding unsupported behavioral promises.
  - Verify that the requested comment appears in the actual diff; do not treat a review acknowledgement alone as proof that it was added.
- Counterexamples:
  - A newly added helper already has an accurate concise purpose comment.
  - A trivial local expression or self-evident wrapper does not require prose that merely repeats its body.
  - A change that only modifies an existing helper is outside this new-helper documentation lesson.
- Taste dimensions: `local_documentation`, `implementation_alignment`
- Source intents: `hgcc:60584:a6cf434d_62a2a789`
- Related cards: `HG-EXP-328C9C2388FD476F`, `HG-EXP-5AB44481B98A5F6D`

## `HG-EXP-19F9E2E4C644B176` - Document relationships within coordinated transformation state

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor documentation suggestion; request relational explanation only where coordination is not evident.`.
- Judgment: When transformation-state fields form a coordinated model, document their relationships, population points, and shared invariants that names and types do not reveal. Do not add comments that merely repeat individual declarations.
- Reviewer intent: Let maintainers understand how non-obvious state fields are populated and consumed together without reconstructing their invariants from distant users.
- Desired quality: A self-explanatory transformation data model with concise relational documentation rather than type-restating comments.
- Rationale: Return information, bounds, operands, and branch descriptors can be individually plausible yet inconsistent as a set. Relational documentation reduces incorrect population and reconstruction. Frozen-source matches for return_val are unrelated uses of the same token in RTL and other code; they do not verify the historical branch-state record or its current documentation.
- Scope: IPA branch-analysis state records whose fields jointly describe extraction or reconstruction, especially records extended in headers. Current-source token hits are unrelated and provide no evidence that this particular data model exists upstream.
- Applies by paths: `gcc/ipa-*.h`, `gcc/ipa-branch-outline.h`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `LOOP`
- Applies by keywords: `branch_info`, `return_val`
- Applies by change_kinds: `documentation`, `interface`
- Checks:
  - Enumerate writes to each related field and the consumers that read several fields together.
  - Build a field-relationship map covering which values correspond, which are optional, and which must be populated in parallel.
  - Compare that map with the structure comment and flag any non-obvious relationship or validity condition that remains implicit.
  - Reject comments that only restate a member's type or name without explaining its role in the coordinated state.
- Counterexamples:
  - An isolated field whose semantics and independence are evident from its declaration does not require relational prose.
  - Fields that are genuinely independent should not be documented as mutually constrained merely because they are adjacent.
  - Repeating that a bound field stores a bound does not explain how it corresponds to branch reconstruction.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59464:9503b9cd_6ce9dcde`
- Related cards: `HG-EXP-35D5D8FCB177327E`, `HG-EXP-4D4476CD03A76525`, `HG-EXP-7EF87F5629AC1575`, `HG-EXP-805D7564CA8DF847`, `HG-EXP-CC86B53A45383373`

## `HG-EXP-1A55655AA48AF078` - Cache fixed incoming PHI values before candidate scans

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `recommendation`.
- Judgment: When a read-only candidate scan compares every item with one unchanged incoming PHI value, resolve the edge and incoming value once before the scan and reuse the cached value.
- Reviewer intent: Make an invariant comparison input explicit and avoid rediscovering the same preheader edge and PHI argument for each candidate.
- Desired quality: Efficient SSA matching with the traversal invariant evaluated once and visible in the code structure.
- Rationale: Repeated edge discovery and PHI-argument selection add per-candidate work and hide that the comparison target cannot change during the scan. The frozen current-source search found no exact API match, and the cited sources describe SSA and loop invariants generally rather than confirming this exact traversal in current upstream GCC.
- Scope: Read-only loop and SSA matching scans where every candidate is compared with the same preheader value of one unchanged PHI.
- Applies by paths: `gcc/tree-ssa-loop*.cc`, `gcc/tree-ssa-loop-manip.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`, `PHI`, `SSA`
- Applies by keywords: `PHI`
- Applies by change_kinds: `implementation`
- Checks:
  - Verify that the source PHI, selected preheader edge, and incoming argument are unchanged for the full lifetime of the candidate scan.
  - Confirm that no iteration mutates SSA or CFG structures or requires an incoming value selected from candidate-specific state.
  - Inspect the revised code to ensure edge and argument resolution execute once before the scan, then run the affected loop and SSA tests.
- Counterexamples:
  - Do not reuse a cached PHI argument when the scan rewrites the source PHI or redirects its incoming edges.
  - Hoisting is unsupported when each candidate determines a different source edge or requires a freshly computed value.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:62594:46ee363b_0c3d8be4`
- Related cards: `HG-EXP-17CDDB42C24FC45F`, `HG-EXP-8A01EA388C39C316`, `HG-EXP-92C1712A7672BFC6`

## `HG-EXP-1B1DA8C516CA0DDC` - Require Reachability for New Private Helpers

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: Treat a newly added private helper with no callers, address-taken use, or registration path as dead-code smell; require a demonstrated integration path or remove it.
- Reviewer intent: Require evidence that newly added private implementation surface participates in a reachable feature path.
- Desired quality: A lean implementation containing only integrated and maintained functionality.
- Rationale: An uncalled helper increases review and maintenance surface, can become stale, and misleadingly suggests supported behavior. The frozen snapshot defines and calls a helper with the same name in a different integration, so the historical judgment transfers only to an actually unreferenced addition and never to the symbol name by itself.
- Scope: New private helpers in tree optimization implementations when the complete patch and repository reference graph are available.
- Applies by paths: `gcc/tree-*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `versionable_outer_loop_p`
- Applies by change_kinds: `implementation`
- Checks:
  - Run a repository-wide symbol search covering direct calls, address-taken uses, callbacks, registration tables, generated references, and conditional builds.
  - Trace at least one reachable entry point to the helper and confirm that its return value or effects influence behavior.
  - If the helper is intentionally staged, identify the concrete integration in the same reviewable series and verify that declarations remain consistent.
  - When no integration exists, verify that removing the helper leaves no caller, test, or registration reference and compile the affected component.
- Counterexamples:
  - Do not remove a helper that has a current direct caller merely because a historical implementation with the same name was unused.
  - An address-taken callback, generated caller, or explicit registration can make a helper reachable without a textual direct call nearby.
- Taste dimensions: `lean_implementation`, `explicit_invariants`
- Source intents: `hgcc:62809:e08667d5_c1d9049d`
- Related cards: `HG-EXP-61AF0DC9543C302C`, `HG-EXP-A9181CB84A69744F`

## `HG-EXP-1B4B49412CAC44A9` - Explain why matchers ignore conversion wrappers

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory documentation request; require a concrete non-obvious semantic boundary before raising it.`.
- Judgment: When a matcher deliberately skips, peels, or unwraps a class of conversion assignments, explain at the shared classification or transformation point why those wrappers are admissible and where that reasoning stops.
- Reviewer intent: Make the semantic reason for skipping or unwrapping selected conversions visible to future matcher maintainers.
- Desired quality: Matcher documentation that states the invariant behind accepted wrappers rather than merely restating their opcodes.
- Rationale: Without the reason, maintainers cannot tell whether wrapper membership is a semantic boundary or an accidental list and may extend it unsafely. Verification found no exact upstream API hit, and the available authoritative evidence does not establish this exact matcher behavior, so the lesson is confined to the evidenced patch shape.
- Scope: Conversion-wrapper decisions in a loop math-pattern matcher where assignments are deliberately ignored or unwrapped; excludes generic comments on every cast.
- Applies by paths: `plugin/hcc1/tree-loop-distribute-math-patterns.cc`, `plugin/hcc1/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `CONVERT_EXPR`, `NOP_EXPR`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Locate every changed branch that skips, peels, or unwraps conversion assignments and identify the semantic invariant that makes the operation safe.
  - Verify that a nearby comment or predicate contract states the reason and boundary rather than repeating the opcode names.
  - Place the explanation at the shared predicate or first decision point and confirm that all relying sites have the same rationale.
  - Reject explanatory text that asserts equivalence or safety not demonstrated by the implementation or tests.
- Counterexamples:
  - An established predicate whose name and nearby contract already state that the accepted wrappers are semantically transparent does not need a duplicate comment at each call site.
  - A one-off, self-evident type check that does not skip or reinterpret an assignment does not warrant a broad matcher rationale.
- Taste dimensions: `semantic_comments`, `auditability`, `local_consistency`
- Source intents: `hgcc:60584:cc626d9d_e6c8a90e`
- Related cards: `HG-EXP-6A1735D9F146340B`, `HG-EXP-94EB13E1FC200CD0`, `HG-EXP-9B3162535E6AED62`, `HG-EXP-D8C4CEF29057C82E`, `HG-EXP-E526A9E4D48E956D`, `HG-EXP-F32A4B07F01599D8`

## `HG-EXP-1C5CEB5039D92D22` - Bind a Reused Immediate-Use Statement Once

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory nit; removing a demonstrably unnecessary validation block is an equivalent resolution.`.
- Judgment: When adjacent null, debug-statement, and basic-block checks examine the same immediate-use statement without intervening mutation, bind USE_STMT once and reuse that local. Do not introduce the local when the checks disappear or when the association must intentionally be recomputed.
- Reviewer intent: Keep adjacent validations visibly tied to one SSA use statement by evaluating its accessor once and reusing the local value.
- Desired quality: Readable, internally consistent validation with no duplicated retrieval expressions.
- Rationale: A single local makes the shared subject of the checks explicit and prevents repeated expressions from diverging during maintenance. Current source demonstrates this reuse idiom, but the historical resolution removed the whole check, showing that local binding is subordinate to whether the validation remains necessary.
- Scope: An adjacent group of null, debug-statement, and basic-block checks over one SSA immediate-use statement.
- Applies by paths: `**/*loop*.cc`, `hcc1/tree-small-loop-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `USE_STMT`, `use_stmt`, `is_gimple_debug`
- Applies by change_kinds: `implementation`
- Checks:
  - Count how many times the same use operand's statement is retrieved in one adjacent validation block.
  - When no mutation intervenes, initialize one local and use it for the null, debug-statement, and basic-block checks.
  - Verify that the null check precedes every dereference of the local.
  - If the validation is removed instead, confirm that no required filtering behavior or remaining consumer was lost and that no unused local remains.
  - Compile and run the affected SSA or loop tests after either resolution.
- Counterexamples:
  - The statement is retrieved only once, so a local would add indirection without removing duplication.
  - An intervening SSA mutation can change the use-to-statement association and intentional recomputation is required.
  - The entire validation is dead and is removed rather than refactored.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:63219:0f766adc_67e2a6f8`
- Related cards: `HG-EXP-516C850F8809C535`, `HG-EXP-5F7E912266ECF6BD`, `HG-EXP-62250F5BD5C67D55`

## `HG-EXP-1D4249F056655408` - Document correctness-critical alias premises beside shortcuts

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `explicit documentation request for a correctness-sensitive shortcut`.
- Judgment: When code bypasses ordinary dependence or alias analysis because a generated object is known to be fresh, state the non-aliasing and non-escape premise beside the shortcut so later extensions can revalidate it.
- Reviewer intent: Make the non-aliasing premise behind a dependence shortcut visible where future maintainers must preserve it.
- Desired quality: Correctness-sensitive shortcuts remain auditable and resist unsafe generalization as storage creation or escape behavior evolves.
- Rationale: A remote or implicit explanation is easy to lose when the shortcut is broadened, allowing a formerly sound exception to cover aliasable storage. The historical result reports that documentation was added but does not show it, and no exact current upstream API was found.
- Scope: Correctness-sensitive dependence shortcuts in loop-pass implementations whose safety relies on fresh compiler-generated storage. The resulting historical comment and an exact current upstream API were not available for verification.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`, `LOOP`
- Applies by keywords: `alias`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Locate the shortcut and verify that adjacent documentation identifies the generated storage, the references considered disjoint, and the non-escape or identity premise.
  - Trace the documented premise back to the creation and use sites; flag wording that is stronger than the implementation proves.
  - Check that a patch broadening the storage class or adding an escape path updates both the shortcut and its explanation.
  - Reject comments that merely restate the conditional without explaining why suppressing the dependence is safe.
- Counterexamples:
  - A call to an established alias-analysis API whose contract directly expresses the proof does not need a redundant comment.
  - A comment claiming that two objects cannot alias is insufficient when the generated object's address can escape.
  - User-storage dependences cannot be dismissed by copying the fresh-temporary explanation.
- Taste dimensions: `explicit_invariants`, `ownership_clarity`
- Source intents: `hgcc:62809:7e62299f_194318ce`
- Related cards: `HG-EXP-656F5561C16BF144`, `HG-EXP-973B88EF9F68EF4F`, `HG-EXP-C6DF5CB5C07F3947`

## `HG-EXP-1E8B4BCE24FA0709` - Choose Local Counter Types from Their Value Domain

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory readability preference, contingent on explicit range, signedness, conversion, and type-coupling checks.`.
- Judgment: Choose a local loop-counter type that represents the bound and every meaningful value; use an explicit unsigned type only for a proven stable nonnegative representable domain, and retain direct inference or a signed type when correctness depends on the bound's exact type or negative values.
- Reviewer intent: Make a local counter's range and signedness immediately legible without breaking necessary coupling to its bound's type.
- Desired quality: Loop counters whose declarations clearly represent their bounds and meaningful values without unnecessary inference indirection or unsafe explicit typing.
- Rationale: Indirect inference can obscure an ordinary counter, while an unrelated explicit type can introduce narrowing, mixed-signedness comparisons, or wraparound. Current snippets show similar bounds but do not reproduce the historical declarations or prove that \`unsigned\` fits every case, so the preference remains conditional and case-specific.
- Scope: Short local integral loops in C++ utility code whose counters have no externally visible role and whose bounds may permit a simpler explicit type after range and signedness analysis.
- Applies by paths: `hcc1/*-utils.cc`, `hcc1/aremap-utils.cc`, `hcc1/lsm-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `NONE`
- Applies by keywords: `auto`, `decltype`, `num_nodes`, `unsigned`
- Applies by change_kinds: `implementation`
- Checks:
  - Determine the bound's static type, maximum value, and full value domain, including possible negative or sentinel values, and compare the range with \`UINT_MAX\`.
  - Verify that the counter represents the largest supported bound and that comparisons, increments, and conversions cannot narrow, wrap, or change signedness unexpectedly.
  - Compile with the project's signedness and conversion warnings enabled and inspect the changed comparison for diagnostics.
  - Test empty, single-iteration, and maximum supported bounds.
  - Compare an explicit elementary type with direct inference from the actual bound, and inspect adjacent loops using the same API to choose the form that preserves semantics and makes signedness clearest.
  - Verify that overload resolution, template deduction, serialization, ABI behavior, or a deliberate exact-width requirement does not depend on the inferred type.
- Counterexamples:
  - Keep the inferred or API-provided type when the bound may exceed \`unsigned\`, has meaningful signed semantics, or must track an evolving API type.
  - A reverse loop or sentinel-based algorithm may require a signed counter because negative values are meaningful.
  - Direct inference from a strongly typed bound can be clearer and safer than spelling an unrelated unsigned type.
  - An explicit spelling is not clearer when it requires a long implementation type or hides a deliberate exact-width requirement.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc-plugin:63087:9b3498da_a5409705`, `hgcc-plugin:63087:df93fefe_a070c4d1`
- Related cards: `HG-EXP-39991412AB00EB1C`, `HG-EXP-4D3DF93F486053BA`, `HG-EXP-800CF6BAFC014ABE`, `HG-EXP-BF4F8AD39BC03F7B`, `HG-EXP-CDE8E57AAFE04CA4`, `HG-EXP-F6BA674B8F441238`, `HG-EXP-F859C68301A8572B`

## `HG-EXP-1F82FEA9285009A1` - Explain non-obvious renames in commit history

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `requested documentation improvement`.
- Judgment: When a patch reports a non-obvious identifier rename, identify the before-and-after names or concepts and state the semantic purpose of the change.
- Reviewer intent: Make a reported naming change traceable enough that readers can distinguish a cosmetic rename from a semantic correction.
- Desired quality: An understandable and historically useful explanation of non-obvious identifier renames.
- Rationale: Merely saying that a name changed leaves future readers unable to recover what was renamed, why the old name was misleading, or whether behavior changed with it.
- Scope: Commit messages that report a rename as part of a larger patch when the renamed concept or reason is not self-evident.
- Applies by paths: `/COMMIT_MSG`, `*COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `shuffle_fusion`
- Applies by change_kinds: `commit_message`, `rename`
- Checks:
  - Locate every renamed identifier or concept in the diff and verify that the message identifies both sides of each non-obvious rename.
  - Compare the old and new uses and verify that the stated reason reflects the semantic distinction shown by the patch.
  - Check that the rename explanation does not claim a behavioral change unless the diff or tests demonstrate one.
- Counterexamples:
  - A purely mechanical, one-to-one rename fully identified by a precise single-purpose subject may not need an extended explanation.
  - Renaming a short-lived local solely to follow an obvious surrounding convention does not require exhaustive commit-message detail when it is incidental to the patch.
- Taste dimensions: `traceable_history`, `naming_clarity`
- Source intents: `hgcc:60769:c3d040f1_b46dfff1`
- Related cards: `HG-EXP-4A739EBA6907FF22`

## `HG-EXP-208FDCFB9BBF2ED1` - Orient substantial optimization files with a concise overview

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `low-severity documentation preference`.
- Judgment: When a substantial new optimization translation unit begins with low-level pass mechanics, add a brief file-level overview of the transformation's purpose and major shape unless equivalent context is already obvious or linked nearby.
- Reviewer intent: Give maintainers a high-level model of a substantial optimization before they encounter its low-level implementation machinery.
- Desired quality: Navigable optimization code with a concise, accurate entry point.
- Rationale: A concise overview lets maintainers relate detailed CFG, vector, and builtin-handling code to the optimization's overall goal before navigating individual helpers.
- Scope: Substantial new or heavily expanded optimization implementation files whose purpose is not established at file entry. Trivial, generated, or already well-oriented files are excluded. The frozen upstream record contains only a no-exact-API result, and no candidate-specific authoritative evidence establishes a repository-wide overview convention, so this remains a narrow historical taste judgment.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `GIMPLE_PASS`
- Applies by change_kinds: `documentation`, `implementation`, `new_file`
- Checks:
  - Inspect the first non-license portion of each substantial new or heavily expanded optimization file for an overview or a clear link to equivalent context.
  - Compare the overview with pass registration, gating, execution logic, and focused tests to ensure its description is accurate.
  - Verify the overview states purpose and high-level transformation shape without duplicating volatile implementation details better kept near individual helpers.
- Counterexamples:
  - A short, self-explanatory translation unit does not need a redundant prose summary.
  - Generated files or implementations that immediately link to a maintained canonical design description need not duplicate that material.
- Taste dimensions: `maintainability_clarity`
- Source intents: `hgcc-plugin:63281:604777a7_bfd57fbb`
- Related cards: `HG-EXP-6A1735D9F146340B`, `HG-EXP-DF789B9DEFFF4EA1`

## `HG-EXP-21544BC6EFBB3DD4` - Make Disabled Pass Stages Deliberate

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Clarification is required, but restoration, deletion, and documented retention are all acceptable when justified.`.
- Judgment: When a patch introduces a commented-out call in an operational compiler-pass pipeline, make the disabled state deliberate: restore the call, remove it, or retain it only with a concrete rationale.
- Reviewer intent: Require an explicit decision whenever a patch disables an operational pass-stage call, without presuming whether restoration, deletion, or documented retention is correct.
- Desired quality: Pass sequencing whose active and omitted stages are intentional and understandable to future maintainers.
- Rationale: An unexplained omitted analysis stage may invalidate downstream assumptions or may simply be stale code; either way, readers cannot distinguish intent. Current pass documentation confirms that execute-stage ordering is operationally meaningful, but the frozen source search found no exact API hit, so this is a narrow historical patch-shape lesson rather than a claim about current GCC code.
- Scope: New or modified comments that disable calls in an IPA pass execution pipeline where later stages may depend on the omitted stage.
- Applies by paths: `plugin/hcc1/ipa-struct-reorg.cc`, `plugin/hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `analyze_types`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect added or modified comments in pass execution functions for text that has executable call syntax.
  - For each disabled call, trace whether later active stages consume state that the call would establish or mutate.
  - Verify that the final diff contains exactly one defensible resolution: an active call, deletion of the dead call, or a comment stating the disable condition and retention rationale.
- Counterexamples:
  - An explanatory comment that describes an algorithm without preserving compilable code is not a disabled pipeline stage.
  - A feature-gated call whose condition and reason are expressed by active control flow does not need an additional dead-code comment.
- Taste dimensions: `explicit_invariants`, `dead_code_hygiene`
- Source intents: `hgcc:60174:b428ccf6_b91ef1ca`
- Related cards: `HG-EXP-0536E42A85AE5841`, `HG-EXP-19AB0206437DDAF4`

## `HG-EXP-227F1208987DB257` - Delay path-local initialization until after skip guards

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Non-blocking code-structure suggestion, contingent on proving the initializer is side-effect-free and sequencing-neutral.`.
- Judgment: A side-effect-free local computed only for work after an immediate skip guard should be declared and initialized after that guard, provided the guard and required sequencing do not depend on it.
- Reviewer intent: Keep a local value confined to the control-flow path that consumes it and avoid computing it for work that is immediately skipped.
- Desired quality: Tight local-variable lifetimes and no unnecessary side-effect-free work on bypassed SSA objects.
- Rationale: Early initialization obscures the value's true live range and performs needless work on skipped paths. Verification found no exact current upstream API hit, so the card does not claim that the same PHI-loop shape remains in current GCC.
- Scope: PHI-processing loops in C++ IPA or SSA plugin code where an argument-derived local is used only after an immediate skip path.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-alias-walker.cc`
- Applies by languages: `c++`
- Applies by ir: `PHI`, `SSA`
- Applies by keywords: `continue`
- Applies by change_kinds: `implementation`
- Checks:
  - Compute the local's use-def range and confirm that its first use is strictly after the early continue or return.
  - Classify the initializer for side effects, trapping behavior, assertions, and ordering dependencies before proposing movement.
  - Move the declaration in a scratch change, build the affected target, and run the focused SSA or alias-analysis test while confirming that the resulting scope contains every use.
- Counterexamples:
  - Do not move initialization when the guard reads the value or the initializer intentionally validates, records, or orders state before the exit.
  - Moving a loop-invariant computation below a per-iteration guard may increase total work and is not justified solely by tighter lexical scope.
- Taste dimensions: `tight_scope`, `avoid_unnecessary_work`
- Source intents: `hgcc:60121:6b1fb037_6e6612a7`
- Related cards: `HG-EXP-46BC35A3B0867AD7`, `HG-EXP-711A9348B89D9F60`, `HG-EXP-846A3D170020679B`

## `HG-EXP-22C0CA72FFEF3F90` - Verify Iterator Guarantees Before Keeping Null Branches

- Lifecycle: `active`; kind: `review_question`; generality: `gcc_domain`; enforcement: `Nit-level simplification after the iterator guarantee is verified; retain the check when the guarantee or data flow is uncertain.`.
- Judgment: Treat a null-name branch inside FOR_EACH_SSA_NAME as redundant only after confirming that the target revision's iterator contract excludes null slots and that the loop body has not reassigned the yielded name.
- Reviewer intent: Remove branches that duplicate a verified iterator invariant so control flow represents only reachable states.
- Desired quality: Lean SSA analysis code whose checks accurately reflect the iterator contract.
- Rationale: A branch for an impossible state adds noise and falsely suggests that downstream logic must handle null; removing it without confirming the contract would instead discard real protection.
- Scope: Loops using FOR_EACH_SSA_NAME. Current-source hits show several consumers dereferencing yielded names without an immediate null guard, but they do not include the macro definition; verification of the target revision remains necessary.
- Applies by paths: `**/*.cc`, `hcc1/ipa-linked-list-mempool-opt.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `FOR_EACH_SSA_NAME`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the FOR_EACH_SSA_NAME definition in the exact target revision and determine whether every yielded name is nonnull.
  - Find null tests immediately inside changed iterator loops and check whether the loop body reassigns the yielded variable before each test.
  - After removing a proven-dead branch, compile with checking enabled and run the affected SSA or IPA tests.
- Counterexamples:
  - Retain a null check when names originate from another iterator or lookup whose contract permits absent entries.
  - Retain the branch when the loop body can replace the yielded name with null before the test or when the target revision's macro contract is unverified.
- Taste dimensions: `explicit_invariants`, `lean_control_flow`
- Source intents: `hgcc-plugin:63925:9d27d5b3_144984fa`
- Related cards: `HG-EXP-04AC32593E8FAC83`, `HG-EXP-144DDFD4B2B3D726`, `HG-EXP-8DE91BB2AD94B8B7`, `HG-EXP-B3E68FD6E296CC47`

## `HG-EXP-24A0A60B29FF0A05` - Keep option setup under the heading that introduces it

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `organization recommendation`.
- Judgment: Place a cohesive build-option initialization and selection block within the section whose heading describes those compile parameters, unless evaluation order requires another location.
- Reviewer intent: Make build configuration navigable by keeping a cohesive option block inside the section whose heading describes it.
- Desired quality: Logically organized and readily maintainable build configuration.
- Rationale: A heading becomes misleading when the configuration it introduces appears before it, and separating related setup increases the effort needed to understand or modify build flags.
- Scope: CMake files where an architecture-option block immediately precedes the section heading that appears intended to introduce it.
- Applies by paths: `plugin/hgfortran/CMakeLists.txt`, `plugin/**/CMakeLists.txt`
- Applies by languages: `cmake`
- Applies by ir: `CONFIGURE`
- Applies by keywords: `ARCH_SPECIFIC_OPTS`
- Applies by change_kinds: `build`
- Checks:
  - Identify the heading boundaries and the contiguous commands that initialize, select, and consume the option; verify that the block follows its introducing heading and precedes the next peer section.
  - Check variable, function, and include dependencies to determine whether moving the block changes CMake evaluation semantics.
  - Configure before and after the proposed reordering and compare generated compile flags to confirm that an organizational move is behavior-preserving.
- Counterexamples:
  - A variable that must be initialized before an included file or function call should remain at the required evaluation point, with the heading or comments adjusted instead.
  - A heading that intentionally describes only a later consumption step does not necessarily own earlier global initialization.
- Taste dimensions: `local_consistency`, `deterministic_configuration`
- Source intents: `hgcc:60772:d308a64b_5ebd0744`

## `HG-EXP-24EB5EB02102B846` - Use Identity Directly When It Implies Node Validity

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Direct maintainability simplification, conditional on a complete proof of the reference invariant.`.
- Judgment: If a reference node is proven non-null and of the required tree kind on every incoming path, compare a candidate directly with that reference instead of repeating null and kind predicates on the candidate; retain the predicates whenever the reference invariant is not proven.
- Reviewer intent: Expose the actual node-matching criterion without retaining defensive predicates already implied by a proven reference invariant.
- Desired quality: Concise tree-node comparisons whose necessary preconditions are explicit and nonredundant.
- Rationale: Under the stated invariant, equality with the reference already establishes both non-nullness and tree kind, so the extra predicates add noise without changing accepted cases. The current source record describes a routine that usually returns PARM_DECL but explicitly notes exceptions; it does not establish the reviewed reference's local invariant, which must be reproved at each application.
- Scope: Node-identity comparisons in IPA or SSA rewrite code where the reference operand's non-null tree kind is established on all incoming paths. Current evidence confirms PARM_DECL usage but not the local invariant needed for this simplification.
- Applies by paths: `**/ipa*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `SSA`
- Applies by keywords: `PARM_DECL`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every definition and incoming path of the reference node and prove that it cannot be null and must have the required tree kind at the comparison.
  - Compare the truth table of the compound condition and direct identity for null, wrong-kind, distinct, and identical nodes under the proven invariant.
  - Check that no intervening assignment, alias, or exceptional path can invalidate the reference before the comparison.
  - Run the affected tests or checking build after simplification to confirm unchanged matching and rewrite behavior.
- Counterexamples:
  - If both nodes can be null, direct equality can accept a case rejected by explicit non-null predicates.
  - If the reference can carry a different tree kind, identity alone does not establish the required kind and the explicit validation remains meaningful.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63228:ab3e818c_e268cdb7`
- Related cards: `HG-EXP-0751705CEB5A175A`, `HG-EXP-39D4D313BA9E92A2`, `HG-EXP-8C1722854EFB83F0`, `HG-EXP-B3E68FD6E296CC47`

## `HG-EXP-25A9B58F46B14EB7` - Document non-obvious local heading conventions

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Requested nit-level follow-up whose reported outcome did not verify completion.`.
- Judgment: When a machine-description file adopts a non-obvious casing rule for classification headings, document the rule near the file's introductory taxonomy instead of leaving the cleanup diff as its only explanation.
- Reviewer intent: Make a newly established heading convention discoverable so later additions do not recreate the inconsistency.
- Desired quality: Self-explanatory machine-description organization with durable, locally visible conventions.
- Rationale: A normalization pass repairs existing headings, while a concise local explanation helps future contributors preserve the taxonomy. The historical record did not verify that the requested explanation was added, and current-source verification found no exact upstream hit.
- Scope: File-level documentation accompanying a newly established casing convention for x86 scheduling-category headings; neither completion of the historical documentation request nor current file contents are verified.
- Applies by paths: `gcc/config/i386/chengdu.md`, `gcc/config/i386/*.md`
- Applies by languages: `text`
- Applies by ir: `TARGET`
- Applies by keywords: `type`, `hygon_sse_attr`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Inspect the file's introductory comments and determine whether the chosen heading casing and the classifications it governs are discoverable without consulting patch history.
  - If the rule is non-obvious, verify that the local explanation names its scope and selected casing and that the governed headings comply with it.
  - Check existing authoritative or repository-wide guidance before adding text; omit a redundant local restatement when the same decision boundary is already explicit and easy to find.
- Counterexamples:
  - A local explanation is redundant when a parser-enforced spelling or an authoritative project-wide convention already makes the casing unambiguous for the same headings.
- Taste dimensions: `discoverable_conventions`, `maintenance_prevention`, `local_consistency`
- Source intents: `hgcc:60130:b2b3da51_efc27bd3`
- Related cards: `HG-EXP-48DEB36D6F2BCD9E`, `HG-EXP-8AAF3DC0475749D7`, `HG-EXP-AEF1ED3B0EB9AA67`, `HG-EXP-FE7DE6934037E90E`

## `HG-EXP-26D142CF35EA666C` - Keep a single authoritative validation point

- Lifecycle: `conflicted`; kind: `taste`; generality: `case_specific`; enforcement: `cleanup recommendation`.
- Judgment: Remove a repeated non-null assertion when the same value was checked after construction and cannot be reassigned or invalidated before use; retain a local assertion at an independent API boundary or after a possible state transition.
- Reviewer intent: Remove an assertion that merely repeats an earlier construction check while retaining assertions that enforce a real boundary or state transition.
- Desired quality: Concise invariant enforcement whose authoritative validation point and invalidation boundary are unambiguous.
- Rationale: An unneeded assertion adds noise and can misleadingly suggest that the value may become null along an uninterrupted path, but removing it without a dominance and def-use proof can erase useful protection.
- Scope: A non-null assertion after a successful dependence-graph construction check on the same uninterrupted path. Current source shows construction sites followed by null checks, but not the later assertion or its complete def-use path, so redundancy must be proven in the reviewed diff.
- Applies by paths: `gcc/*loop*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `build_rdg`, `gcc_assert`
- Applies by change_kinds: `implementation`
- Checks:
  - Construct the value's def-use and control-flow chain, and verify that the earlier failure check dominates every path to the later assertion.
  - Inspect assignments, invalidation calls, cleanup, callbacks, and aliasing between the two points; retain the assertion if any can change the value or its contract.
  - Confirm that the later use is not an independent API boundary whose precondition should be enforced locally.
  - After removing a proven duplicate, run the affected tests and checking build to verify unchanged failure handling and behavior.
- Counterexamples:
  - The value can be reassigned, invalidated, cleared, or replaced between construction and use.
  - The later assertion is at a separate function or API boundary and documents a precondition for callers independently of the earlier path.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:62809:552ef48f_0d8b32a8`
- Related cards: `HG-EXP-0910AF8D351A1C1D`, `HG-EXP-3A31356F9C469F4D`, `HG-EXP-525965FC4E45C107`, `HG-EXP-714D9618AB3855BC`
- Conflicting cards: `HG-EXP-2AF873D82EFFBDA6`

## `HG-EXP-27EA0233EA820886` - Document semantic meaning of alias-accounting call branches

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Documentation clarification for maintainability, not a standalone correctness blocker. Generic current SSA_NAME hits support only the token's continued use and context sensitivity, not the historical callee interpretation.`.
- Judgment: When an SSA callee-kind branch changes alias-use accounting, explain the call form represented and why that count affects promotion eligibility.
- Reviewer intent: Make the IR meaning and safety consequence of an indirect-call classification branch explicit.
- Desired quality: Self-explanatory call analysis whose alias accounting and promotion eligibility can be maintained safely.
- Rationale: A branch following named direct-call handling can otherwise look redundant even though changing its count may make promotion unsafe. Current GCC evidence confirms that SSA_NAME remains context-dependent and that nearby branches often carry semantic comments; it does not prove that every SSA_NAME callee denotes an indirect call. The local call representation must therefore be traced before applying this lesson.
- Scope: Plugin SSA call analysis where a callee-kind branch changes alias-use accounting used by argument-promotion eligibility.
- Applies by paths: `plugin/hcc1/tree-reference-argument-promotion.cc`, `plugin/hcc1/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`, `SSA`
- Applies by keywords: `SSA_NAME`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Trace the callee value through its SSA definition and call representation; verify that the branch actually denotes a function-pointer or other indirect call in this analysis.
  - Follow the alias-use counter to the promotion-eligibility decision and show how undercounting would change the result.
  - Exercise or inspect direct-call and indirect-call cases and verify that each takes the intended accounting path.
  - Check that the adjacent comment states both the represented call form and the reason for the conservative count.
- Counterexamples:
  - A generic SSA_NAME type check is unrelated to call classification or alias accounting.
  - A direct-call predicate and an expressively named helper already make the branch's semantics and safety effect explicit.
  - SSA_NAME is treated as proof of an indirect call without tracing its definition in the local IR context.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59504:15ef5818_9fee624d`
- Related cards: `HG-EXP-351AA9E4C1CD1A1E`, `HG-EXP-4D816F3ECFDCE1FC`, `HG-EXP-CF7308752BA0FEB5`, `HG-EXP-EFA01D52F9F4B7CA`, `HG-EXP-FF7948E229ED3F25`

## `HG-EXP-283DA54377C6595C` - Remove unexplained dead local computations

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Apply as an explicit cleanup nit; require removal, consistent use, or a concrete explanation for intentional non-use.`.
- Judgment: A newly computed local should feed validation, transformation, diagnostics, or another observable decision; remove it when the implementation instead recomputes or directly uses the underlying expression.
- Reviewer intent: Ensure that each newly computed local either participates in the function's logic or is removed.
- Desired quality: Warning-clean, minimal implementation code in which every declared value has an evident purpose.
- Rationale: A dead local adds noise, may trigger diagnostics, and can falsely suggest that a validation step was omitted. Current evidence confirms unrelated TREE_CODE uses but does not establish the liveness of the historical locals, so the finding must be re-proved from each reviewed diff.
- Scope: New local tree-code computations in IPA validation logic where nearby checks may use the underlying expression directly.
- Applies by paths: `plugin/hcc1/ipa*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`
- Applies by keywords: `TREE_CODE`, `sizeof_ele_code`, `ele_num_code`
- Applies by change_kinds: `implementation`
- Checks:
  - For every added local, search the post-patch translation unit for references after its initializer, including uses inside conditional-compilation branches.
  - Compare the initializer with nearby expressions to determine whether the code bypasses the local and repeats the computation directly.
  - Remove a reference-free local or use it consistently, then build the affected translation unit with its normal warning settings and confirm no unused-variable diagnostic remains.
- Counterexamples:
  - Retain a declaration required by an interface, macro protocol, generated-code contract, or conditional build when that requirement is explicit and the project marks intentional non-use appropriately.
  - Do not remove a local that is consumed only in a configuration not visible in the immediate branch until conditional uses have been checked.
- Taste dimensions: `warning_cleanliness`, `minimal_code`
- Source intents: `hgcc:60493:bd11b861_bf21850e`
- Related cards: `HG-EXP-8C70DE425BEC72C0`

## `HG-EXP-293F4185DC879BD8` - Remove terminal branches that do not change exit behavior

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory maintainability cleanup after semantic equivalence of the two exits is demonstrated.`.
- Judgment: In a void function, remove a terminal condition whose only true-path action is \`return\` when the false path immediately reaches the same function end, provided no side effect, cleanup, diagnostic, or later work is lost.
- Reviewer intent: Identify terminal conditions in void functions whose only apparent action is returning at the natural function end, and remove them only after proving that evaluating the condition and taking either path has no distinct effect.
- Desired quality: Minimal, intention-revealing control flow in which every branch corresponds to an observable or maintenance-relevant distinction.
- Rationale: A no-op terminal branch burdens readers and can imply special handling where none exists. Removing it is safe only if evaluating the condition is itself irrelevant. The frozen current-source search found no exact hit, so the historical shape must be confirmed in the current diff before applying this lesson.
- Scope: Terminal condition-and-return blocks at the natural end of void C++ analysis functions in a structure-reorganization implementation; not meaningful early exits.
- Applies by paths: `**/*struct-reorg*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `return`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect both successors of the terminal condition and confirm that the true path returns void while the false path immediately reaches the same function exit.
  - Verify that the condition evaluation has no required side effects, volatile access, diagnostic, exception, or trapping behavior.
  - Confirm that no cleanup, state update, or later statement is skipped by the return and that removing any accompanying comment does not erase a still-valid invariant.
  - Compare the resulting control flow and observable effects on both paths after removing the condition and terminal return.
- Counterexamples:
  - A return that skips later analysis, cleanup, diagnostics, or state changes is a meaningful early return and must remain.
  - A condition with required side effects is not redundant merely because both control-flow successors ultimately leave the function.
- Taste dimensions: `minimal_control_flow`, `intention_revealing_code`
- Source intents: `hgcc-plugin:63210:d18b3c50_41244583`
- Related cards: `HG-EXP-36E6FB88701188FD`, `HG-EXP-731AF665BCEF5410`, `HG-EXP-D802D09A931FBABF`, `HG-EXP-E69DCDB48E9CB7D2`

## `HG-EXP-29CA45D03A2834C1` - Question bespoke tree walks before adding them

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory design question; require demonstrated semantic and caller fit before insisting on walk_tree or caller-supplied output.`.
- Judgment: When a new helper recursively follows tree operands to collect declarations, ask whether \`walk_tree\` with a callback can implement the same traversal and whether a caller-supplied collection is the clearer interface; retain manual traversal or a value-returning interface when the diff demonstrates a reason for it.
- Reviewer intent: Avoid an unnecessary bespoke recursive tree traversal when the established walker could express the same collection task.
- Desired quality: A deliberate traversal and result interface that reuses the established tree-walking abstraction when its semantics fit.
- Rationale: The supplied diff shows a helper that explicitly traverses tree operands, collects declarations, and returns a set by value. The reviewer proposed an output parameter and \`walk_tree\`, directly supporting this design question. The evidence does not prove that the helper duplicated another implementation, resulted from a rebase, was removed later, or required caller-side accumulation. The current-source records only confirm that purpose-specific \`walk_tree\` callbacks exist, not that they are equivalent to this helper.
- Scope: New C++ compiler-utility helpers that manually traverse generic tree operands to collect declarations into a set.
- Applies by paths: `hcc1/*.cc`, `hcc1/aremap-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `TREE_OPERAND`, `walk_tree`, `hash_set`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Identify the traversal's starting expression, visited node kinds, operand descent, pruning or early-stop behavior, null handling, and collected result.
  - Search the current subsystem for an existing helper or \`walk_tree\` callback with the same contract, then compare semantics and callers rather than names alone.
  - Inspect every changed caller to determine whether it consumes an independent result or needs to mutate or accumulate into an existing collection before recommending an output parameter.
  - If bespoke traversal remains, verify that the diff demonstrates a semantic or interface distinction; do not classify it as a duplicate or rebase artifact without supporting history or caller evidence.
- Counterexamples:
  - A custom traversal with materially different pruning, visitation, ordering, or mutation requirements need not be replaced merely because \`walk_tree\` exists.
  - Returning a value-like collection can be appropriate when callers consume an independent result and no accumulation or shared ownership requirement is established.
  - Two traversal callbacks that process different node classes or serve different callers are not duplicates based on structural resemblance alone.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:64799:a9490621_d34162d1`
- Related cards: `HG-EXP-C762104B7C837500`

## `HG-EXP-2AF873D82EFFBDA6` - Assert concrete internal preconditions directly

- Lifecycle: `conflicted`; kind: `taste`; generality: `gcc_domain`; enforcement: `Advisory diagnostic-style guidance consistent with the source nits; recommend the substitution only after establishing the internal precondition, without treating it as a demonstrated correctness blocker.`.
- Judgment: When compiler-internal code tests a concrete precondition only to call \`gcc_unreachable\` on failure, prefer \`gcc_assert\` over the equivalent positive predicate, including when callers or earlier analysis establish that predicate. Keep normal rejection or recovery for legitimate failure, and reserve \`gcc_unreachable\` for a control-flow destination whose execution is itself impossible.
- Reviewer intent: Replace negative \`gcc_unreachable\` guards around known compiler-internal preconditions with assertions that name the exact condition, while preserving unreachable markers for genuinely impossible destinations.
- Desired quality: Intention-revealing and diagnostically precise expression of compiler-internal preconditions.
- Rationale: A direct assertion states the tree or GIMPLE property that must hold at the point where code consumes it, whereas a failing branch ending in \`gcc_unreachable\` characterizes the branch as impossible without naming the contract as directly. Prior analysis or a caller guarantee is evidence that the predicate is an invariant, not a reason to exclude this substitution. The authoritative coding-style evidence distinguishes invariants from impossible paths; the supplied current-source samples only show both macros in use and do not prove the precondition at a new site.
- Scope: GCC and GCC-plugin C++ implementation code where a concrete tree or GIMPLE property, or a small accepted set of tree forms, is tested only to mark its negation unreachable. Legitimate input rejection, recovery paths, and genuinely impossible control-flow destinations are excluded.
- Applies by paths: `gcc/**/*.cc`, `plugin/**/*.cc`, `gcc/tree-vpinsr.cc`, `plugin/hcc1/tree-reference-argument-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `NONE`
- Applies by keywords: `gcc_assert`, `gcc_unreachable`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate changed conditionals whose only failure action is \`gcc_unreachable\`, and derive the equivalent positive predicate.
  - Trace callers and preceding analysis to verify that every part of the predicate holds on every path reaching the guarded operation; treat such prior proof as support for classifying the predicate as an invariant.
  - Compare the proposed assertion with the properties consumed afterward and ensure it states exactly the accepted tree forms or GIMPLE properties without adding unproved conjuncts.
  - Classify failure as an internal contract violation, a valid rejection or recovery case, or an impossible control-flow destination, and select \`gcc_assert\`, ordinary control flow, or \`gcc_unreachable\` accordingly.
- Counterexamples:
  - A matcher may legitimately reject an unsupported input form, so its failure path must return, fall back, or diagnose rather than assert.
  - An exhaustive dispatch leaves a destination that cannot be reached at all; \`gcc_unreachable\` accurately describes that destination.
  - Earlier analysis proves only part of a compound condition, so asserting the entire condition would be stronger than the established invariant.
- Taste dimensions: `explicit_invariants`, `diagnostic_precision`
- Source intents: `hgcc:59504:47105aa0_ab70a265`, `hgcc:62758:eec0b083_cc1c07fb`
- Related cards: `HG-EXP-1E799B339CAA5E47`, `HG-EXP-3A31356F9C469F4D`, `HG-EXP-53EC44B903EE8E2E`, `HG-EXP-5580FA1478EE8983`, `HG-EXP-714D9618AB3855BC`, `HG-EXP-DD7A5C88A9EA1DE2`
- Conflicting cards: `HG-EXP-0751705CEB5A175A`, `HG-EXP-26D142CF35EA666C`, `HG-EXP-525965FC4E45C107`

## `HG-EXP-2B12F0E0277C0D2E` - Justify include divergence in maintained compiler copies

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Investigative review question: request evidence of direct need, but do not demand removal or textual parity when that need is demonstrated.`.
- Judgment: When a maintained compiler copy changes its include set relative to a counterpart, verify the file's direct dependency before treating either divergence or textual conformity as correct.
- Reviewer intent: Determine whether an include-set difference reflects a real direct dependency, approving convergence or divergence only after the declarations used by the file justify it.
- Desired quality: Minimal and explicit header dependencies without reliance on fragile transitive inclusion.
- Rationale: An unnecessary include increases coupling and maintenance divergence, while removing a required direct include makes the file depend on incidental transitive declarations. Verification found no exact current upstream API hit, so this judgment does not claim that current GCC contains the same plugin-copy relationship.
- Scope: Include changes in plugin-maintained C++ copies or variants of tree-SSA implementation files when a compiler counterpart is being used as the comparison baseline.
- Applies by paths: `plugin/**/tree-ssa-*.cc`, `plugin/hcc1/tree-ssa-poev.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `context.h`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare the changed include set with the referenced counterpart and list each identifier whose declaration is supplied by the differing header.
  - Compile the affected translation unit in a scratch change without the questioned header, including relevant configured variants, and record whether a direct declaration becomes unavailable.
  - Inspect whether another direct include owns the needed declaration or whether successful compilation would merely rely on a transitive include.
- Counterexamples:
  - Retaining a locally required header is justified even when the upstream counterpart does not include it.
  - Mechanical include parity is unsupported when local declarations, configuration guards, or generated interfaces differ from the counterpart.
- Taste dimensions: `explicit_invariants`, `minimal_dependencies`
- Source intents: `hgcc:60121:452a7350_b10bdb44`

## `HG-EXP-2B792CC3B2C08895` - Document behavior-affecting pass eligibility guards

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Substantive documentation requirement for an externally meaningful eligibility limitation.`.
- Judgment: When an optimization pass adds an early-exit guard that excludes an otherwise plausible input class, document that supported-input boundary in the pass design, including the threshold and its rationale.
- Reviewer intent: Keep the stated pass design synchronized with implementation guards that exclude otherwise plausible inputs.
- Desired quality: An explicit supported-input contract that lets reviewers and users explain when an optimization will and will not run.
- Rationale: A silent eligibility guard makes skipped transformations surprising and prevents observed behavior from being reconciled with the stated design. Frozen current-source verification found no exact plugin API or guard, while the authoritative material establishes only general loop-legality and review expectations; the exact boundary must be derived from the patch.
- Scope: HCC1 IPA loop transformations where an early return based on loop count changes which functions are eligible for optimization.
- Applies by paths: `plugin/hcc1/ipa*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `LOOP`
- Applies by keywords: `loop`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Inspect every new or changed early return before the main transformation and derive the accepted and rejected input sets.
  - Compare each behavior-affecting guard with the pass design, user-facing description, and existing eligibility tests.
  - Add boundary cases immediately below, at, and above any numeric threshold and verify from pass dumps whether the implementation follows the documented boundary.
  - Confirm that the documentation states the actual supported restriction rather than merely repeating the condition's syntax.
- Counterexamples:
  - An incidental defensive check already implied by a documented invariant need not be promoted to a separate design restriction.
  - A debug-only assertion that detects violation of an existing precondition does not by itself define a new supported-input boundary.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:60135:865222b2_3fa43f41`
- Related cards: `HG-EXP-C6C8EFD2E7BB49D8`, `HG-EXP-F1751DA767C9A369`

## `HG-EXP-2B8A2C45FDED93FF` - Keep helper names in flow diagrams synchronized with code

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Treat a mismatched literal helper reference as a low-severity documentation correction.`.
- Judgment: A helper token presented literally in prose or a flow diagram should resolve to the helper implementing that step at the reviewed revision.
- Reviewer intent: Keep implementation-oriented documentation navigable by ensuring literal helper references lead maintainers to the code performing each described step.
- Desired quality: Documentation that uses current implementation names and accurately tracks control flow.
- Rationale: A stale helper name sends readers to the wrong abstraction and weakens the document as a maintenance guide. Verification found neither helper in current upstream source, so this card records only the narrow documentation-consistency lesson and does not assert that either name remains current.
- Scope: Embedded prose and control-flow diagrams in plugin IPA implementation files when they spell concrete helper names; excludes conceptual labels and intentionally versioned documentation.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `alloc_new_buffer`, `build_malloc`
- Applies by change_kinds: `documentation`
- Checks:
  - Extract every token formatted as a helper call from changed prose or diagrams and search the reviewed revision for its declaration and call sites.
  - Follow the documented control-flow step in the implementation and confirm that the referenced helper is the one actually invoked.
  - Search for both an old and proposed helper name to distinguish a stale rename from two separate live abstractions.
- Counterexamples:
  - A diagram uses an explicitly conceptual label rather than a literal source symbol.
  - Versioned documentation deliberately describes an older release and clearly identifies that revision.
- Taste dimensions: `documentation_accuracy`, `local_consistency`
- Source intents: `hgcc:60135:ab1ac4ec_29f00414`
- Related cards: `HG-EXP-4B4EE6CD95C354B7`, `HG-EXP-5B6B9A1060E152D8`, `HG-EXP-F0EE0F391EA5094B`, `HG-EXP-F6370F528CFBB248`

## `HG-EXP-2D383CD03EEC8BE4` - Distinguish computational expense from structural expansion

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Minor advisory naming correction; request a coordinated rename only when the measured dimension is unambiguous from the implementation and compatibility permits it.`.
- Judgment: Use expense-oriented terminology for predicates and thresholds that measure computational, memory-access, or profitability cost, and reserve expansion-oriented terminology for structural breadth or growth; coordinate the chosen concept across related declarations, uses, and documentation.
- Reviewer intent: Prevent profitability identifiers from making readers confuse computational or memory-access cost with code-size, CFG, or other structural growth.
- Desired quality: Semantically precise and consistent cost-model terminology that exposes the dimension actually being measured.
- Rationale: Confusing expense with expansion can cause maintainers to interpret or modify a heuristic under the wrong mental model and makes related definitions harder to find. The authoritative material supports distinguishing cost from growth, but the current-source records contain no exact hit and do not establish any particular rename.
- Scope: Cost predicates, thresholds, and supporting descriptions in C++ IPA plugin transformations where the implementation distinguishes computational or memory-access expense from code-size or CFG growth.
- Applies by paths: `plugin/hcc1/ipa*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `EXPANSIVE`, `EXPANSIVE_MEM_ACCESS_TIME`, `EXPENSIVE`, `combine_is_expansive`, `expansive`, `expensive`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Locate the predicate or threshold definition and all changed uses, then identify the units and quantity its condition actually compares.
  - Determine whether the quantity represents compile-time, execution, memory-access, or profitability cost; code-size or CFG growth; search-space breadth; or another dimension.
  - Search declarations, uses, comments, diagnostics, and tests for both terminology variants and identify inconsistent references.
  - Apply the selected term consistently and repeat the symbol search after a rename to find stale uses or documentation.
  - Check whether an externally consumed spelling requires compatibility handling before renaming it.
- Counterexamples:
  - An identifier that genuinely measures code size, CFG breadth, or another form of structural growth should retain expansion-oriented wording.
  - A broad or extensive search-space metric is not necessarily a cost merely because larger values can take longer to process.
  - Do not rename an established term solely because it resembles a cost term when surrounding definitions clearly assign it a different project-specific meaning.
- Taste dimensions: `evidence_for_cost_decisions`, `local_consistency`, `semantic_naming`
- Source intents: `hgcc:60493:9b309bb6_3d88afa3`, `hgcc:60493:b6b0c7cb_6a6f2a21`

## `HG-EXP-2D4C8A165E1F2219` - Remove disabled test gates from production pass code

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `required`.
- Judgment: Treat commented-out function filters, early returns, and similar test gates in a production pass entry point as stale experimental code unless they represent active, supported behavior.
- Reviewer intent: Keep the production pass entry point unambiguous by removing abandoned filters that imply unsupported behavioral restrictions.
- Desired quality: A clean production path with no stale debugging or experimental code that can rot or be re-enabled accidentally.
- Rationale: A disabled gate can suggest that a pass is intended for only a hidden subset of functions, drift independently from live behavior, and later be re-enabled accidentally. The frozen-source search supplied no exact hit for the historical gate, so it cannot confirm either the residue or its reported removal in current GCC.
- Scope: New or modified C++ IPA pass entry points containing commented-out test filters or early-return code.
- Applies by paths: `gcc/ipa*.cc`, `gcc/ipa-branch-outline.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `execute`, `gate`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect added or modified comments in pass entry points for code-shaped conditions, function-name filters, and early returns.
  - Trace the live entry-point control flow and determine whether any behavior or test still depends on the disabled block.
  - Delete an unsupported disabled gate and run the relevant pass tests or inspect pass dumps to confirm that the intended production coverage remains.
  - If a restriction is required, implement it as an active documented gate with a test that distinguishes supported and excluded cases.
- Counterexamples:
  - A comment explains a live invariant, constraint, or example and contains no disabled executable path.
  - An active, documented pass gate intentionally excludes unsupported configurations and is covered by tests.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59464:d05e22b6_d43c1669`
- Related cards: `HG-EXP-813748A7B96F66FA`, `HG-EXP-B29960FD214CDB11`, `HG-EXP-D802D09A931FBABF`

## `HG-EXP-2DDA9991D1F18688` - Name indicators for the fact they carry

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory: request a semantic rename when the current name does not reveal the value's role at its use sites.`.
- Judgment: Name a short-lived indicator for the semantic fact it carries, especially when its value contributes to a count and controls whether an optimization candidate survives.
- Reviewer intent: Make short-lived analysis state understandable where its value affects both counting and candidate rejection.
- Desired quality: Intention-revealing local data flow whose names expose the semantic facts being propagated.
- Rationale: A vague action-oriented name forces readers to reconstruct the value's meaning from assignments and uses, increasing the risk of incorrect changes to the surrounding filter. No exact current-source identifier hit was found, so this is a narrow historical naming preference rather than evidence of a current upstream defect or universal naming rule.
- Scope: Local indicators in GIMPLE alias analysis whose value marks an alias-relevant call use and influences counting or candidate removal; unrelated conventional temporaries are excluded.
- Applies by paths: `plugin/hcc1/tree-reference-argument-promotion.cc`, `plugin/**/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `func_add`, `func_may_alias`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Trace every assignment and read of the local value and state its invariant in one sentence.
  - Check whether the name communicates the alias-related fact represented by the value rather than merely an action performed with it.
  - Compare proposed terminology with the surrounding analysis vocabulary and use the narrowest name that remains clear at every read site.
  - Rename all references together, compile the affected component, and confirm that the patch changes no behavior.
- Counterexamples:
  - A conventional loop index or iterator with an immediately evident role does not need a longer domain-specific name.
  - A very short-lived value whose precise meaning is already encoded by its type and enclosing predicate may not benefit from expansion.
  - A value that genuinely represents an operation or increment should not be renamed as though it were a Boolean fact.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:59504:60f6020f_ad549aca`
- Related cards: `HG-EXP-39FFC08AF0FA2122`, `HG-EXP-4D816F3ECFDCE1FC`, `HG-EXP-62250F5BD5C67D55`

## `HG-EXP-2E619CCC9EB0D307` - Give substantial optimization passes a conceptual map

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required: provide the overview and verified terminology explanation for a non-self-explanatory substantial pass`.
- Judgment: For a substantial optimization pass whose name or processing flow is not self-explanatory, provide a discoverable overview that defines non-obvious terminology, states the intended transformation, and outlines the main analysis and rewrite stages.
- Reviewer intent: Let a first-time maintainer understand a substantial optimization's purpose and architecture before descending into implementation details.
- Desired quality: Self-contained architectural documentation that connects a pass's name, intended transformation, analyses, and rewrite stages.
- Rationale: Without a conceptual map, maintainers must infer the optimization's purpose from a large implementation and cannot readily relate individual helpers to the intended result. Comparable IPA material is organized around overviews and key behaviors, but frozen upstream verification found neither an exact counterpart nor the historical acronym's meaning; terminology must therefore be confirmed from an authoritative design source rather than guessed.
- Scope: A substantial newly introduced or substantially redesigned C++ IPA plugin pass whose purpose, terminology, or multi-stage flow is not locally apparent.
- Applies by paths: `plugin/hcc1/ipa-lu-data-layout.cc`, `plugin/hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `pass_data`
- Applies by change_kinds: `documentation`, `implementation`, `new_file`
- Checks:
  - Locate the pass registration or primary entry point and verify that a reader can reach the overview before encountering detailed helpers.
  - Verify that the overview states the optimization goal, relevant input shape, intended result, and principal analysis and rewrite stages.
  - Map each documented stage to implementation entry points and flag missing, reordered, or stale descriptions.
  - For every non-obvious pass name or acronym, require a meaning confirmed by the author or an authoritative design source; do not reconstruct an expansion from context alone.
- Counterexamples:
  - A small helper whose name, contract, and surrounding function already make its purpose and control flow obvious.
  - A standard pass implementation that explicitly links to current canonical documentation and does not change the documented algorithm or stages.
- Taste dimensions: `architectural_legibility`, `reuse_existing_abstractions`
- Source intents: `hgcc:60135:edb0cb9b_2e885bc3`
- Related cards: `HG-EXP-C4EBD9CB7529F116`, `HG-EXP-C6C8EFD2E7BB49D8`, `HG-EXP-D879BC2C3CD84B03`

## `HG-EXP-30DC562D27E83E57` - Name CFG edges and blocks precisely in comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking documentation correction with a technically precise requested wording boundary.`.
- Judgment: When a loop-CFG comment explains selection of an exit edge through its source block, distinguish the edge from the block and say whether the code inspects the immediate predecessor rather than an unspecified predecessor.
- Reviewer intent: Keep maintenance comments from assigning block properties to edges or leaving the traversed predecessor relation ambiguous.
- Desired quality: Technically exact loop-CFG documentation whose nouns and relationship qualifiers match the objects inspected by the code.
- Rationale: An edge, its source block, and that block's predecessors are distinct CFG objects; conflating them can misstate the selection criterion. The CFG reference confirms those distinctions, but the historical acceptance did not demonstrate corrected text and the frozen-source record contains no exact API hit showing the current comment, so this remains a narrow documentation judgment.
- Scope: Comments beside loop-CFG code that select an exit edge by inspecting its source block or one predecessor hop.
- Applies by paths: `gcc/tree-ssa-loop-manip.cc`, `gcc/tree-ssa-loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`
- Applies by keywords: `basic_block`, `edge`, `src`, `preds`
- Applies by change_kinds: `documentation`
- Checks:
  - Locate the expression that selects each exit edge and record whether it tests the edge, the edge's source block, or a predecessor of that source.
  - Compare every CFG noun in the changed comment with the corresponding code object; flag wording that calls an edge a block or latch.
  - If the implementation follows exactly one predecessor hop, verify that the comment says "immediate predecessor" rather than implying an arbitrary predecessor set.
- Counterexamples:
  - The comment already names the exit edge, its source block, and the exact predecessor hop separately.
  - The implementation iterates a transitive or multi-element predecessor set, so describing only an immediate predecessor would be inaccurate.
  - A high-level comment does not describe an edge-selection relationship and therefore does not need endpoint-level terminology.
- Taste dimensions: `explicit_invariants`, `terminology_precision`
- Source intents: `hgcc:60324:d2537184_e3bc28dd`
- Related cards: `HG-EXP-7294F784D042E461`

## `HG-EXP-3180F36FECA1171B` - Name transformation helpers by semantic effect and domain

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `maintainability_actionable`.
- Judgment: A transformation helper's name should describe its semantic effect and relevant operand domain rather than promise a literal replacement value that some rewrite paths do not produce.
- Reviewer intent: Let callers understand a transformation helper's real operation without reconstructing its recursive implementation.
- Desired quality: Precise helper names that communicate semantic effect and the expression domain being transformed.
- Rationale: A name that promises one constant while the implementation can emit another misleads callers and makes dependence-sensitive maintenance error-prone. Naming guidance supports descriptive identifiers, but the exact helper was not found in the frozen upstream snapshot, so the judgment remains tied to this recursive address-rewrite shape.
- Scope: A local loop-transformation helper that recursively rewrites address expressions and whose name encodes an inaccurate replacement value.
- Applies by paths: `gcc/tree-loop-group-tile.cc`, `gcc/tree-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `replace_loop_iv_with_1`
- Applies by change_kinds: `rename`, `implementation`, `interface`
- Checks:
  - Enumerate every rewrite and return case in the helper and record the values and expression forms it can produce.
  - Compare each semantic claim in the helper name with those cases, including recursive paths and zero-producing cases.
  - Inspect callers to identify the operation they rely on and choose a verb and domain that remain true for all supported inputs.
  - Rename declarations and callers together, rebuild the affected component, and search for stale uses of the inaccurate name.
- Counterexamples:
  - A helper that uniformly substitutes the literal value named in its identifier does not need a broader elimination name.
  - A short local helper whose effect and domain are already exact and self-evident should not be expanded merely to enumerate implementation details.
- Taste dimensions: `semantic_precision`, `local_consistency`
- Source intents: `hgcc:59470:0619c75b_958ad61c`
- Related cards: `HG-EXP-6A1735D9F146340B`, `HG-EXP-799A58107A6DD9DB`, `HG-EXP-ED04EDEE4879873E`

## `HG-EXP-327F996E7D836190` - Return fixed branch outcomes directly

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `advisory maintainability cleanup after a local def-use proof`.
- Judgment: When a branch assigns a fixed Boolean solely to return it before any observation or mutation, return the constant directly and remove the redundant state update.
- Reviewer intent: Expose fixed branch outcomes directly and eliminate mutable state that carries no decision.
- Desired quality: Straight-line control flow whose return value makes the branch contract obvious.
- Rationale: The simplification makes the branch invariant locally visible and removes a value that cannot vary. The frozen upstream search found no exact API match, so the evidence supports only this narrow control-flow smell, not a claim about a current upstream implementation.
- Scope: C++ rewrite branches in which successful work fixes the Boolean result and the function can return before any common epilogue.
- Applies by paths: `**/*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `remove`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every use of the Boolean from its assignment to the return and confirm that no statement reads or changes it.
  - Confirm that replacing the assignment and later return with a direct return does not bypass cleanup, logging, or required side effects.
  - Run focused tests covering the successful rewrite, in-place rewrite, and no-op paths after the simplification.
  - Remove the local entirely only if no remaining path uses it.
- Counterexamples:
  - Keep the variable when control reaches a shared cleanup epilogue that must execute before returning.
  - Keep state when later branching, logging, or another operation observes or can change the value.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63228:22b1e7f7_7c334027`, `hgcc-plugin:63228:d557ccf7_e319bc22`
- Related cards: `HG-EXP-684CCF018A56E0FC`, `HG-EXP-731AF665BCEF5410`, `HG-EXP-FAFA9BF6B22B2760`

## `HG-EXP-328C9C2388FD476F` - Document recursive helpers whose signatures hide control effects

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Direct documentation request for this patch shape; require a useful contract, but do not require redundant comments on self-evident helpers.`.
- Judgment: Document nontrivial recursive transformation helpers when their signatures do not expose fallback recursion, sentinel failure, or mutation of output collections; state their purpose, preconditions, result, failure behavior, and side effects.
- Reviewer intent: Make a nontrivial transformation helper's recursion, failure behavior, and output mutations reviewable without reconstructing its contract from the body.
- Desired quality: Explicit, maintainable contracts for complex compiler-transformation helpers.
- Rationale: Names and parameter types alone do not explain recursive fallback paths or which output objects are mutated. An explicit contract lets callers distinguish success from failure and lets reviewers audit state changes safely.
- Scope: New nontrivial recursive helpers in plugin loop transformations that use output collections or sentinel failure. The frozen upstream search found no exact API hit, so the card does not assert that the reviewed helper or contract remains in current GCC.
- Applies by paths: `plugin/hcc1/tree-loop-distribute-math-patterns.cc`, `plugin/**/tree-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `ERROR_MARK`
- Applies by change_kinds: `implementation`, `interface`, `documentation`
- Checks:
  - Enumerate every return path and recursive call, then verify that the function-level comment describes the success result and each sentinel or failure result.
  - List every output parameter or referenced collection mutated by the helper and verify that the contract distinguishes inputs from outputs.
  - Compare stated preconditions with the guards at every call site; flag callers that can supply an unsupported loop or statement shape.
  - After implementation changes, reread the contract against the body to detect stale claims about recursion, copying, or map and vector mutations.
- Counterexamples:
  - A pure, trivial accessor whose name, type, and conventional return value fully expose its behavior does not need a comment that restates its implementation.
  - A line-by-line narration that omits failure and side effects does not satisfy the contract requirement.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:60584:1b49386d_ec494e08`
- Related cards: `HG-EXP-19F1916E6DF16764`, `HG-EXP-50651061E6150F1C`, `HG-EXP-61AF0DC9543C302C`, `HG-EXP-6A1735D9F146340B`, `HG-EXP-6F22D8F571D331A3`, `HG-EXP-CB920BC841D98AE2`, `HG-EXP-F567F942EB8DE874`

## `HG-EXP-32A0C566A3A5B58E` - Make conservative-exclusion comments complete

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required documentation correction, not a demonstrated implementation failure`.
- Judgment: A comment explaining a non-obvious conservative exclusion should unambiguously identify what is excluded and why; incomplete or misspelled wording that obscures either part should be corrected.
- Reviewer intent: Ensure that comments for non-obvious conservative behavior identify both the affected case and the reason for excluding it.
- Desired quality: Readable documentation that lets maintainers understand and safely reassess conservative analysis behavior.
- Rationale: An unfinished explanation prevents maintainers from relating the comment to the branch it describes and makes later changes harder to assess. The goal is behavioral clarity, not comments that merely narrate self-explanatory code. Verification found no exact current-source counterpart and the available authoritative material does not establish a specific wording rule, so the judgment remains case-specific.
- Scope: Comments added beside conservative fallback or exclusion logic in array-remapping analysis.
- Applies by paths: `hcc1/aremap-utils.cc`, `**/*remap*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `find_dr_possible_arrs`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Read each changed fallback or exclusion comment in isolation and identify its subject, excluded case, and stated reason.
  - Compare the comment with the adjacent condition and control-flow outcome to verify that it describes the actual behavior.
  - Run any repository-provided spelling check on changed comments and manually inspect unresolved identifiers or technical terms.
  - Request completion or correction when grammar or spelling leaves the excluded object or rationale ambiguous.
- Counterexamples:
  - Self-explanatory code does not need a comment that merely restates its condition.
  - A concise fragment using established terminology is acceptable when its subject and behavioral reason remain unambiguous.
  - An identifier that resembles a misspelling should not be changed without checking the actual API or domain term.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:64799:2f342743_ebf0661a`
- Related cards: `HG-EXP-6A1735D9F146340B`, `HG-EXP-FC1067F9CA074FF4`

## `HG-EXP-32FDD1183EBA533D` - Keep paired-file year notices provenance-consistent

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required`.
- Judgment: When an implementation and its companion header are introduced together and share provenance, apply the same evidence-supported copyright-year treatment to both.
- Reviewer intent: Prevent paired implementation and header files from acquiring accidental boilerplate differences when they share one contribution history.
- Desired quality: Paired source and header files use consistent, evidence-supported copyright treatment.
- Rationale: Different year treatments in paired files with the same provenance look accidental and make boilerplate harder to maintain. The historical request was a terse follow-on, and current-source verification found no exact hit, so this card does not require unrelated or differently sourced files to match.
- Scope: Paired plugin implementation and header files introduced for the same loop-transformation component.
- Applies by paths: `plugin/hcc1/tree-loop-strip-mining.cc`, `plugin/hcc1/*.cc`, `plugin/hcc1/include/*.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `Copyright`
- Applies by change_kinds: `new_file`, `documentation`
- Checks:
  - Pair each added implementation with its logical companion header by component and declared interface.
  - Confirm from the patch history that the paired files share provenance and contribution period.
  - Compare their copyright notices and report a difference only when the shared history supports identical treatment.
  - Verify that correcting one file does not overwrite legitimate metadata in a differently sourced companion.
- Counterexamples:
  - An implementation that predates a newly added header and therefore has a longer supported range.
  - A generated implementation paired with a hand-written header.
  - Vendored source and a local adapter header with distinct provenance.
  - Unrelated source and header files that merely reside in the same directory.
- Taste dimensions: `complete_migrations`, `local_consistency`
- Source intents: `hgcc:59381:ec29c381_fec3a106`
- Related cards: `HG-EXP-0BB5776EC85853A6`, `HG-EXP-6B713429C60A2AC2`, `HG-EXP-AA5E0561FBBC3117`, `HG-EXP-E86BD32BC8E18A1B`

## `HG-EXP-3329B842ED560A64` - Ask whether a known companion implementation should follow the change

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Case-specific review question resolved by a risk explanation; no general synchronization or testing mandate.`.
- Judgment: When a loop-vectorizer patch has an already identified corresponding companion implementation, ask whether that companion should be updated. If it is left unchanged, a concise explanation of the existing feature boundary or porting risk can resolve the question.
- Reviewer intent: Surface whether a corresponding companion implementation should receive an analogous change, while allowing an explicit risk-based decision not to synchronize it.
- Desired quality: A deliberate synchronization decision for an evidenced companion relationship without turning that decision into a mechanical porting mandate.
- Rationale: The source thread establishes one synchronization question and an accepted decision not to port a large feature because related vectorizer work was already absent from the companion and the port was considered risky. It does not establish shared contracts, compatibility failures, prerequisite analysis, or companion-specific testing obligations.
- Scope: Substantial loop-vectorizer changes for which the diff or review context already identifies corresponding companion source; excludes inferred relationships and general shared-contract analysis.
- Applies by paths: `gcc/tree-vect-*.cc`, `gcc/tree-vect-data-refs.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `tree-vect`
- Applies by change_kinds: `implementation`
- Checks:
  - Determine from the new diff or its review context whether a corresponding companion implementation has actually been identified.
  - If a companion is identified, check whether the patch updates it or records a deliberate decision to leave it unchanged.
  - When synchronization is declined, verify that the explanation identifies the relevant existing divergence or porting risk without demanding unshown contract, compatibility, or regression analysis.
- Counterexamples:
  - If no corresponding companion implementation is identified by the diff or review context, shared vocabulary alone is not enough to demand synchronization.
  - If the patch already applies the analogous change to the identified companion, a separate exclusion rationale is unnecessary.
- Taste dimensions: `explicit_scope_decisions`, `risk_proportionality`
- Source intents: `hgcc:62337:fefa60fe_2c24353b`
- Related cards: `HG-EXP-8E27A874FE4885DA`

## `HG-EXP-349D9B53D7088BD9` - Do Not Revalidate Facts Produced by simple_iv

- Lifecycle: `active`; kind: `taste`; generality: `subsystem`; enforcement: `Advisory simplification; retain any check that establishes a genuinely independent legality condition.`.
- Judgment: After a successful simple_iv call for the same value and loop context, consume its reported base and step instead of repeating an equality check that proves no stronger precondition; retain a separate check when comparing the result against an independently derived requirement.
- Reviewer intent: Keep ownership of induction-variable facts with the analysis that establishes them, avoiding a second partial source of truth.
- Desired quality: Concise induction-variable matching with one explicit source for the analyzed base and step.
- Rationale: Repeating an already established fact increases code surface and lets equivalent checks drift. Current documentation says simple_iv reports a loop-invariant base and step, while current source also demonstrates that an additional comparison can be legitimate when it relates that step to a separate requirement. The advice therefore does not justify removing every post-analysis check.
- Scope: GCC loop analyses and transformations that consume base and step facts returned by simple_iv.
- Applies by paths: `gcc/tree-ssa-loop-manip.cc`, `gcc/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `simple_iv`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the exact value, loop context, and output object passed to simple_iv.
  - Map every later comparison back to the facts returned by that same successful call.
  - Determine whether the comparison adds a distinct requirement such as constantness, direction, type, or equality with another expression.
  - Remove only a tautological duplicate, then run positive and negative induction-variable tests and inspect the relevant GIMPLE dump.
- Counterexamples:
  - The later check compares the analyzed step with an access size, another induction variable, or a target-specific constraint.
  - The analysis call used a different value or loop context from the property being checked.
  - The caller has not excluded analysis failure or requires a stricter canonical form than simple_iv guarantees.
- Taste dimensions: `single_source_of_truth`, `avoid_redundant_validation`
- Source intents: `hgcc:62594:e644ed37_8fcc041c`
- Related cards: `HG-EXP-91606FC0AFEB14E9`, `HG-EXP-D3F2E5F5829DDC94`, `HG-EXP-DE1263FECB32A023`

## `HG-EXP-34C69E7D8BE89C6E` - Make the intended scenario clear in the commit record

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory commit-message suggestion; no correctness blocker or mandatory benchmark or test process.`.
- Judgment: For a compiler change whose purpose is unclear from a generic subject, consider naming the restriction being changed and adding the main intended scenario to the commit body. Do not invent technical detail that the patch does not establish.
- Reviewer intent: Improve the commit record with a more technically specific subject and the main intended scenario, as optional review guidance.
- Desired quality: A concise, specific, self-contained commit message bounded by the evidence available in the patch.
- Rationale: The complete context contains a generic subject and an empty body, and the reviewer suggested a more specific subject and an explanation of the main scenario. The author's acknowledgment does not demonstrate that either edit was adopted. No implementation diff or exact current-source hit establishes a particular optimization family or implementation path.
- Scope: Commit messages for GCC behavior or optimization changes whose generic subject and empty body do not reveal the main intended scenario; excludes implementation review and benchmark or test methodology.
- Applies by paths: `/COMMIT_MSG`, `gcc/**/*`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `commit`
- Applies by change_kinds: `commit_message`
- Checks:
  - Read the subject and body without assuming implementation details; check whether the subject identifies the changed restriction more precisely than a generic enhancement label and whether the body states the main intended scenario.
  - Compare any stated scenario with evidence present in the new patch; if that evidence is absent, ask for clarification rather than inventing a trigger or before-and-after behavior.
  - Keep this check limited to message specificity; assess benchmark evidence and test feasibility separately rather than making them prerequisites here.
- Counterexamples:
  - A mechanical or documentation-only change with no changed behavioral scenario need not invent one.
  - A more specific subject must not claim a restriction or transformation that the patch does not establish.
- Taste dimensions: `documentation_precision`, `scope_precision`
- Source intents: `hgcc:63352:89c217eb_faf71b15`
- Related cards: `HG-EXP-2EBDF57FBCF515E7`, `HG-EXP-82DB6874D71A2196`

## `HG-EXP-34EA19D262C966BF` - Express first-PHI semantics without a one-iteration loop

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: When a helper's complete contract is to return the first PHI result or no result, test the iterator for emptiness and access the first PHI directly instead of using a loop that unconditionally returns during its first iteration.
- Reviewer intent: Make a helper's first-element contract visible in its control flow instead of presenting an iteration that can never advance.
- Desired quality: Minimal, idiomatic control flow that handles the empty case and exposes first-PHI semantics directly.
- Rationale: A loop that always returns from its body implies traversal, filtering, or repeated work that does not exist. Direct first-element access communicates the actual contract and removes unnecessary generic statement extraction while retaining explicit empty handling.
- Scope: Helpers whose intentional semantics are exactly first PHI or empty. No exact current-source API hit was found, so this preserves one historical control-flow taste judgment and does not assert that a corresponding current helper exists.
- Applies by paths: `hcc1/*.cc`, `hcc1/lblock-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `PHI`, `SSA`
- Applies by keywords: `phi`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the loop body for iterator advancement, filtering, side effects, or any path that reaches a second element; apply the simplification only when none exists.
  - Verify that the replacement checks the end iterator before dereferencing and returns the same result for a block containing at least one PHI.
  - Exercise the helper with zero PHIs and with multiple PHIs; confirm that the empty result and first-PHI result match the original contract.
- Counterexamples:
  - The helper searches for the first PHI satisfying a predicate.
  - Processing each PHI has required side effects or aggregation.
  - The contract is expected to return or inspect multiple PHIs, even if the current body happens to return early because of a separate bug.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63087:0f2634f4_f9d69656`
- Related cards: `HG-EXP-8A01EA388C39C316`

## `HG-EXP-351918EAF2F20199` - Question Dedicated Selectors for a Single Test

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory review question; do not require selector reuse when the author demonstrates an intentional naming or configuration distinction.`.
- Judgment: Before adding a selector for one test, check whether an established filename class already provides the intended driver behavior; retain a dedicated selector when a separate name or configuration expresses an intentional distinction.
- Reviewer intent: Limit unnecessary testsuite selection rules while preserving intentional distinctions between test categories.
- Desired quality: A glob-driven testsuite harness whose filename classes and selectors are minimal, understandable, and semantically distinct.
- Rationale: A one-test selector can duplicate existing discovery logic, while forced reuse can obscure a meaningful test category or apply the wrong options. The source supports treating reuse as a question because retaining a distinct name was accepted. The general testsuite references do not establish this project-specific driver's behavior, and the supplied current-source record reports only a candidate-API no-hit, not a search of driver sources.
- Scope: Glob-driven testsuite harness changes that add a dedicated filename selector for one regression alongside established selector classes.
- Applies by paths: `plugin/testsuite/gcc.dg/hcc1/struct/struct-reorg.exp`, `plugin/testsuite/gcc.dg/hcc1/struct/*.exp`, `plugin/testsuite/gcc.dg/hcc1/struct/*.c`
- Applies by languages: `c`, `text`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `gcc-dg-runtest`
- Applies by change_kinds: `test`, `new_file`, `rename`
- Checks:
  - List the existing filename selectors in the changed driver and identify which could match the new test.
  - Compare the options and actions of the closest existing selector with those of the proposed dedicated rule.
  - Evaluate whether using the existing naming class would select the intended test without changing its mode or erasing an intentional category distinction.
  - If a dedicated selector remains, ask what naming or configuration distinction it represents and verify that the diff makes that distinction visible.
- Counterexamples:
  - A dedicated selector is reasonable when the test intentionally belongs to a separate named category, even if nearby tests look similar.
  - Reusing an existing selector is wrong when it would apply different options, guards, or execution behavior.
  - This question does not apply when the harness discovers tests independently of filename classes.
- Taste dimensions: `reuse_existing_abstractions`, `local_consistency`, `maintainable_test_discovery`
- Source intents: `hgcc:60147:9dbab25d_4a0d510f`
- Related cards: `HG-EXP-B0323118B1278E2F`

## `HG-EXP-351AA9E4C1CD1A1E` - Explain Non-Obvious Bookkeeping Initialization

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: A comment above non-obvious analysis-state initialization should name the state and explain the invariant established before later scanning; a generic phase label is insufficient.
- Reviewer intent: Expose the state invariant established by a multi-source initialization phase before later analysis scans consume that state.
- Desired quality: Local documentation that explains both what bookkeeping is initialized and why it must be complete.
- Rationale: When several collections seed a shared counter map, an opaque label forces maintainers to reconstruct why every candidate needs an entry before uses are scanned. Current exact-token hits concern GCC's may_alias attribute machinery rather than the historical per-candidate bookkeeping pattern, so they do not independently validate this initialization invariant.
- Scope: C++ plugin analysis code that seeds per-candidate bookkeeping from multiple collections before scanning uses.
- Applies by paths: `plugin/hcc1/*.cc`, `plugin/hcc1/tree-reference-argument-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `may_alias`
- Applies by change_kinds: `documentation`
- Checks:
  - Identify every collection that contributes candidates to the bookkeeping map and trace whether each candidate receives an initial counter entry before statement scanning begins.
  - Read the changed comment and verify that it names the initialized state, identifies the contributing candidate sources, and explains why pre-seeding is required.
  - Inspect later lookup or increment sites and confirm that the documented invariant matches their assumption about entries already existing.
- Counterexamples:
  - A self-explanatory scalar initialization whose identifier and assignment already convey its complete purpose does not need a prose restatement.
  - Do not claim that every candidate is pre-seeded if later code intentionally creates entries lazily or handles missing entries.
- Taste dimensions: `explicit_invariants`, `documentation_signal`, `analysis_maintainability`
- Source intents: `hgcc:59504:8c35bf95_b3b30dbc`
- Related cards: `HG-EXP-27EA0233EA820886`, `HG-EXP-EFA01D52F9F4B7CA`, `HG-EXP-FF7948E229ED3F25`

## `HG-EXP-35D5D8FCB177327E` - Explain coupled prefetch-state transitions

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: When a helper changes both prefetch frequency and prefetch cutoff in response to a profitability or reuse decision, document the branch outcomes and which references each outcome affects.
- Reviewer intent: Make non-obvious profitability and reuse decisions reviewable by documenting how they jointly change prefetch scheduling state.
- Desired quality: Optimization helpers expose stable branch outcomes and coupled field semantics without comments that merely narrate assignments.
- Rationale: The two fields jointly determine whether and how often references are prefetched, so an unexplained transition is easy to misunderstand or break. Current excerpts establish the individual meanings of the fields but do not establish that the historical helper or its complete coupled transition remains in current source; the lesson therefore stays limited to the same patch shape.
- Scope: Helpers in Tree-SSA loop-prefetch code that change both per-iteration frequency and cutoff state from a profitability or reuse decision.
- Applies by paths: `gcc/tree-ssa-loop-prefetch.cc`, `gcc/tree-ssa-loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `prefetch_mod`, `prefetch_before`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Enumerate every branch that assigns either coupled field and record the resulting pair of values.
  - Compare the function comment with those assignments and verify that it states when prefetching becomes per-iteration, limited, or disabled.
  - Verify that the comment distinguishes effects on the current reference from effects on other references when the code does so.
  - Reject comment text that only restates individual assignments without explaining the decision-to-state relationship.
- Counterexamples:
  - A helper that performs one self-evident assignment to one independently documented field does not need a new contract comment.
  - A comment is redundant when an established abstraction already exposes the complete transition contract and the helper adds no new decision boundary.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:60706:f1dc7a69_7c4964a2`
- Related cards: `HG-EXP-19F9E2E4C644B176`

## `HG-EXP-35F7872291B44396` - Use relational wording for relational ordering logic

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor editorial correction with no implied behavioral change.`.
- Judgment: When a comment explains one value relative to another, use comparative wording that identifies both sides and agrees with the implemented ordering direction.
- Reviewer intent: Make inline explanations state the same operand relationship and direction as the ordering code they describe.
- Desired quality: Grammatically precise comments that expose comparison and stopping invariants without implying a behavioral defect.
- Rationale: Precise comparative prose helps maintainers reconstruct an insertion or stopping condition, but the evidence concerns one editorial correction rather than a general documentation defect. Frozen upstream verification supplies no exact source match, so this remains a narrow comment-quality judgment.
- Scope: Inline comments beside field-size ordering or insertion-search conditions that describe one operand relative to another.
- Applies by paths: `hcc1/*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `srfield`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Read the adjacent comparison and determine its left operand, right operand, and ordering direction.
  - Verify that the comment uses a comparative form and assigns the relation to the same operands as the code.
  - Check that descriptions such as ascending, descending, first, and stopping point agree with the actual traversal and branch condition.
  - Keep the edit comment-only unless a separate code defect is independently demonstrated.
- Counterexamples:
  - An absolute size classification that does not compare two values may correctly use a non-comparative adjective.
  - Rewriting unrelated prose or changing the ordering code is not justified by a localized grammatical correction.
  - A grammatically comparative sentence is still wrong if it reverses the operands or ordering direction.
- Taste dimensions: `explicit_invariants`, `focused_patches`
- Source intents: `hgcc-plugin:63210:38a88823_f8a73c4d`
- Related cards: `HG-EXP-4B92C7B84CA58E93`, `HG-EXP-D802D09A931FBABF`

## `HG-EXP-36E6FB88701188FD` - Return a Constant Directly When a Boolean Flag Carries No State

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Firm cleanup request for the proven relay-variable shape, not a correctness defect or a general ban on boolean locals.`.
- Judgment: In a boolean IPA helper, when a local flag is never used to select work and its only meaningful write assigns a constant immediately before returning it, return that constant directly and remove the relay variable.
- Reviewer intent: Make a helper's boolean result direct when a local flag does not encode any decision across time or control-flow paths.
- Desired quality: Minimal control flow with no redundant mutable state for readers to track.
- Rationale: A variable that merely transports a constant return value obscures the function's contract and adds a false impression of accumulated state. Current verification has no exact implementation hit, and the authoritative checklist only supports questioning constant-valued or redundant constructs; it does not prove that a similarly named flag is redundant in current code.
- Scope: Boolean helpers in IPA C++ implementation code where a local flag only relays a constant at an immediate return. It excludes accumulated, externally observed, or multi-path state. Current verification does not demonstrate the historical follow-up implementation.
- Applies by paths: `**/ipa*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `bool`, `return`
- Applies by change_kinds: `implementation`
- Checks:
  - Build the flag's def-use list and confirm that it is not read to choose work, cleanup, diagnostics, or another return value.
  - Walk every CFG path and verify that the only noninitial assignment sets one constant immediately before returning that same variable.
  - Substitute the constant return on paper or in the diff and compare the return value and preceding side effects on every path.
  - Run the affected tests after simplification and verify that successful construction or insertion still occurs before the direct true return.
- Counterexamples:
  - A flag that accumulates evidence across iterations or branches carries real state and should not be replaced by one constant return.
  - A flag observed by cleanup, diagnostics, or multiple later return sites is not a mere relay even if one path assigns it immediately before returning.
- Taste dimensions: `direct_control_flow`, `minimal_state`
- Source intents: `hgcc-plugin:63228:ab4b2d55_6d1f9b5b`
- Related cards: `HG-EXP-293F4185DC879BD8`, `HG-EXP-731AF665BCEF5410`, `HG-EXP-8199F1403650BF3B`, `HG-EXP-BF475E3A3ECC7B3B`, `HG-EXP-F6110A1C92DE3C81`

## `HG-EXP-374493C58B79366A` - Explain Non-Obvious Factoring in the Commit Message

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Non-blocking documentation request only.`.
- Judgment: When an IPA change factors out internal code and the reason is absent from the commit message, add a concise explanation of why the factoring was needed.
- Reviewer intent: Obtain a commit-message explanation for why a non-obvious IPA extraction was needed.
- Desired quality: A commit message that records the reason for non-obvious factoring without asserting unshown consumers, failures, or implementation effects.
- Rationale: Non-obvious factoring is difficult to interpret from code movement alone, so recording its reason preserves the intended structural decision. The evidence supports a non-blocking documentation request, not a downstream-analysis failure or a correctness invariant for synthetic call handling. The current-source no-hit does not confirm that the historical implementation exists upstream.
- Scope: Commit-message rationale for non-obvious factoring in IPA implementation changes; synthetic-call semantics and downstream correctness claims are outside scope.
- Applies by paths: `/COMMIT_MSG`, `gcc/ipa-sra.cc`, `gcc/ipa-*.cc`
- Applies by languages: `commit-message`, `c++`
- Applies by ir: `IPA`
- Applies by keywords: `ipa_sra_call_summaries`
- Applies by change_kinds: `commit_message`, `interface`
- Checks:
  - Inspect the diff for code extraction, relocation, or declaration changes whose purpose is not evident from the commit message.
  - Read the commit body and identify whether it states why the factoring was needed.
  - Ensure that any requested explanation is grounded in the shown change; treat claims about consumers, failures, or synthetic-call correctness as separate questions requiring their own evidence.
  - Inspect the revised commit message directly rather than accepting a reply as proof that the rationale was added.
- Counterexamples:
  - A commit already explains why the code was factored out, so another rationale request would be redundant.
  - A pure rename or formatting move with no factoring decision does not match this lesson.
  - Whether a synthetic call fallback is correct cannot be decided from this commit-message lesson.
- Taste dimensions: `ownership_clarity`, `maintainable_history`
- Source intents: `hgcc:61737:788bf684_40c0f6d8`
- Related cards: `HG-EXP-4CC4A78F658EBD5E`, `HG-EXP-6A1735D9F146340B`, `HG-EXP-A533E263EFC407B9`

## `HG-EXP-3826CC0221A385A2` - Remove only guards already guaranteed by contracts

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `advisory after current contracts and all incoming paths are verified`.
- Judgment: When control flow proves an operand is an SSA_NAME and a semantic predicate already validates the required statement shape, remove only the guards demonstrably implied by those contracts; retain checks for nullable or arbitrary inputs.
- Reviewer intent: Keep GIMPLE predicates concise without weakening validation by distinguishing proven preconditions from guards that add independent protection.
- Desired quality: Contract-driven matching logic in which every retained condition has a distinct safety or semantic purpose.
- Rationale: Duplicated guards obscure the actual match and can drift from helper semantics. Current source shows a documented non-null SSA prerequisite followed by direct SSA_NAME_DEF_STMT use, but the selected evidence does not establish the complete current contract of gimple_assign_single_p, so that contract must be inspected before simplifying a condition.
- Scope: GIMPLE SSA matchers where a locally proved SSA operand is converted to its defining statement and then tested with a shape-specific helper.
- Applies by paths: `**/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `SSA_NAME`, `SSA_NAME_DEF_STMT`, `gimple_assign_single_p`, `rhs1_def`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every predecessor of the condition and prove that the operand is an SSA_NAME before SSA_NAME_DEF_STMT is evaluated.
  - Inspect the current declaration and implementation of gimple_assign_single_p to identify exactly which nullability, statement-kind, and RHS-shape properties it checks.
  - Map each proposed-to-remove clause to a proven precondition or helper guarantee; retain any clause without such a mapping.
  - Run a checking build or focused tests with default definitions, PHIs, non-assignment definitions, and the intended single-RHS assignment.
- Counterexamples:
  - A helper receiving an arbitrary nullable gimple pointer still needs guards not supplied by its own contract.
  - A statement-shape predicate does not make a preceding SSA_NAME cast safe when the operand kind has not already been proved.
  - A guard that enforces a stricter semantic condition than the helper must not be removed as syntactic duplication.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63228:7344b7b3_f5d79527`
- Related cards: `HG-EXP-39D4D313BA9E92A2`, `HG-EXP-B3E68FD6E296CC47`

## `HG-EXP-38BDFEA395E6103F` - Keep fallback comments grammatically unambiguous

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `nit-level editorial correction`.
- Judgment: When a technical comment explains why an optimization is conservatively skipped, its subject and verb should agree so the affected object and condition are unambiguous; the correction should alter prose rather than program semantics.
- Reviewer intent: Prevent prose defects from obscuring the subject and condition of a conservative optimization fallback.
- Desired quality: Grammatically accurate technical comments whose explanation can be parsed without ambiguity.
- Rationale: Correct agreement reduces the effort needed to interpret a subtle fallback and keeps a language error from distracting from the optimization boundary. The current-source record is only a no-exact-hit limitation and does not independently confirm the historical wording or its present upstream state.
- Scope: Ordinary English comments in plugin IPA implementations that explain a conservative fallback using a singular or plural technical subject; excludes identifiers, literal strings, quotations, and semantic code changes.
- Applies by paths: `plugin/hcc1/ipa-array-data-relayout.cc`, `plugin/**/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `data-ref`
- Applies by change_kinds: `documentation`
- Checks:
  - Identify the grammatical head of the changed sentence, determine its number, and verify that the verb agrees with it.
  - Read the corrected sentence against the adjacent condition and implementation to ensure that its technical meaning remains accurate.
  - Inspect the diff and confirm that only comment text changed unless a separate semantic correction is explicitly justified.
- Counterexamples:
  - An established identifier, literal diagnostic string, or verbatim quotation should not be rewritten merely to satisfy ordinary prose grammar.
  - A genuinely plural subject correctly takes a plural verb even when a nearby singular noun could be mistaken for the subject.
- Taste dimensions: `technical_prose_clarity`, `diagnostic_precision`
- Source intents: `hgcc:61260:99ba5a8d_30148360`
- Related cards: `HG-EXP-00C683F597466A05`, `HG-EXP-47D21F817C61F6C0`

## `HG-EXP-3918E3DC0EAFD0B5` - Prefer typed GIMPLE stores to width-specific builtin tables

- Lifecycle: `active`; kind: `heuristic`; generality: `subsystem`; enforcement: `Advisory, non-blocking design suggestion for future generalization; it does not require the current patch to implement that generalization.`.
- Judgment: When a loop pass selects target builtins from a hand-maintained table solely by store width, first test whether it can construct a correctly typed GIMPLE assignment, prove the required destination alignment, and attach existing non-temporal metadata, leaving normal backend expansion to choose the instruction.
- Reviewer intent: Preserve a scalable, target-independent representation path instead of multiplying hand-maintained builtin selections for each newly supported store width.
- Desired quality: Width-generic non-temporal-store construction with explicit type and alignment semantics and ordinary backend expansion.
- Rationale: A width-indexed builtin table duplicates type and target knowledge and becomes brittle as support expands. Current upstream source confirms that \`gimple_assign_set_nontemporal_move\` exists for GIMPLE assignments and is used by a loop-prefetch implementation, but it does not establish equivalence for every target builtin or step type.
- Scope: Loop-pass non-temporal stores whose target-builtin selection primarily maps a typed store width and whose semantics and alignment requirements may be preserved by a GIMPLE assignment marked non-temporal.
- Applies by paths: `plugin/hcc1/tree-loop-strip-mining.cc`, `plugin/**/*.cc`, `gcc/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `TARGET`
- Applies by keywords: `gimple_assign_set_nontemporal_move`, `int_step`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the changed selection table and determine whether entries differ only by scalar width or carry distinct target semantics.
  - Trace the proposed store type through the generated operands and verify that the result would be a well-typed GIMPLE assignment.
  - Determine the alignment required by the proposed access and verify that the destination address is guaranteed to meet it before applying non-temporal metadata.
  - Inspect a pass dump to confirm that the assignment carries the metadata and that SSA and memory operands remain valid.
  - Compile representative supported widths, inspect expansion or assembly, and compare behavior with the existing builtin path before treating the representations as equivalent.
- Counterexamples:
  - A target builtin carries semantics, faulting behavior, alignment requirements, or operand constraints that the generic GIMPLE metadata cannot represent.
  - The patch does not extend or duplicate width-specific selection logic, so introducing a generic representation would add complexity without addressing the reviewed design concern.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:59381:3c00187c_6b0c21b6`
- Related cards: `HG-EXP-4E54B2ED850BC10B`

## `HG-EXP-39D4D313BA9E92A2` - Remove defensive IR checks only when the use-site contract proves them impossible

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: Remove PHI-argument nullness or kind checks only after the construction and API contracts prove every operand at that site is a nonnull SSA name; once proven, let the substantive membership test control propagation.
- Reviewer intent: Keep PHI propagation logic concise without erasing validation that is still needed at a genuine IR boundary.
- Desired quality: Invariant-aware traversal whose conditions describe states that can actually occur.
- Rationale: Checks for impossible states obscure the propagation rule and suggest unsupported inputs are legitimate. Removing them without proving the contract, however, can turn a cleanup into an unsafe assumption.
- Scope: A PHI propagation site in IPA code where all operands are claimed to be constructed as nonnull SSA names. The frozen source search found no exact API hit, so the contract must be re-established in current code before applying the cleanup.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `PHI`, `SSA`, `IPA`
- Applies by keywords: `PHI`, `SSA_NAME`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the PHI construction and every producer reaching the use site; establish that each argument is present and has SSA form.
  - Run the affected pass under checking or IR verification and exercise both members and nonmembers of the propagated set.
  - Compare behavior before and after simplification and verify that membership remains the sole result-affecting condition.
  - If any producer permits optional, non-SSA, or partially formed operands, retain validation and define a conservative failure path.
- Counterexamples:
  - Optional operands, arbitrary tree operands, and partially constructed IR still require validation.
  - A condition that protects a cast, dereference, or distinct malformed-IR path is not redundant merely because normal tests do not trigger it.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63228:56496a57_ea62716a`
- Related cards: `HG-EXP-04AC32593E8FAC83`, `HG-EXP-24EB5EB02102B846`, `HG-EXP-3826CC0221A385A2`, `HG-EXP-684CCF018A56E0FC`, `HG-EXP-78F476054E9F643B`, `HG-EXP-8C1722854EFB83F0`, `HG-EXP-B3E68FD6E296CC47`

## `HG-EXP-39FFC08AF0FA2122` - Name SSA results separately from PHI nodes

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Nit: non-blocking semantic-naming suggestion.`.
- Judgment: Name local values for the GCC object they actually hold: an SSA result should not be named as though it were the defining PHI node, and separate names should be used when both roles are needed.
- Reviewer intent: Keep local names aligned with the GCC objects they actually hold so readers do not confuse an SSA value with its defining statement.
- Desired quality: Semantically precise local naming that makes an SSA result and its defining PHI statement immediately distinguishable.
- Rationale: Conflating an SSA result with its defining node hides type and role distinctions and makes subsequent API use easier to misread. The current-source no-hit does not establish a broader project convention, so this remains a narrow local-clarity preference.
- Scope: Local variables in C++ GIMPLE/SSA loop analysis where code moves between an SSA result and its defining PHI statement.
- Applies by paths: `plugin/hcc1/ipa-lu-data-layout.cc`, `plugin/hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `PHI`, `SSA`
- Applies by keywords: `SSA_NAME_DEF_STMT`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect each relevant local's declared type, initializer, and defining expression and classify it as an SSA result or a defining statement.
  - Inspect the local's uses and verify that its name remains accurate throughout its live range.
  - When both the result and defining PHI are needed, verify that they use separate, correctly typed locals with role-specific names.
  - Compare the proposed names with surrounding GCC naming conventions without preserving a locally misleading name merely for textual consistency.
- Counterexamples:
  - A local genuinely holds the PHI statement object and is already named for that role.
  - A short expression introduces no local and leaves the result-versus-definition distinction explicit at the API call.
- Taste dimensions: `explicit_invariants`, `local_consistency`, `semantic_naming`
- Source intents: `hgcc:60135:fc95ad4f_4db351ae`
- Related cards: `HG-EXP-2DDA9991D1F18688`, `HG-EXP-46BC35A3B0867AD7`, `HG-EXP-4D802A4DA09266DA`, `HG-EXP-516C850F8809C535`, `HG-EXP-6800BE87E9144554`, `HG-EXP-900FFED397435D63`, `HG-EXP-C0C82C02451E0378`, `HG-EXP-C529B61E080800C8`, `HG-EXP-C6935B0DF841E393`, `HG-EXP-CF8E36D01425BDC7`, `HG-EXP-F28A41A3454A0DA0`

## `HG-EXP-3A31356F9C469F4D` - Assert on the Value That Carries the Decision

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory clarity correction unless the copied values can diverge and make the assertion validate the wrong property.`.
- Judgment: When an assertion validates the operation controlling the current branch, test the local operation value directly rather than a copied aggregate field, unless the aggregate field itself is the invariant being checked.
- Reviewer intent: Make a local invariant name the value actually being inspected instead of an incidental copy in mutable analysis state.
- Desired quality: Intention-revealing assertions with minimal dependence on state-copy relationships.
- Rationale: Two values can be equal at the assertion today while expressing different invariants. Testing the local control value states the immediate precondition and avoids coupling the assertion to an earlier copy that future refactoring could move or change. Frozen current source confirms that commutative_tree_code remains in use, but its unrelated analyzer call site does not verify the local-versus-state relationship at issue here.
- Scope: Assertions in tree transformation analysis where a local operation code is copied into aggregate state and both values are available at the check site.
- Applies by paths: `gcc/tree-if-conv.cc`, `gcc/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `commutative_tree_code`, `reduc_code`, `gcc_assert`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the value that controls the branch containing the assertion and compare it with the expression actually passed to the assertion predicate.
  - Trace assignments between the local operation and any copied state field, including mutations between the copy and the assertion.
  - If equality is merely established by a nearby assignment, rewrite the assertion mentally against the local value and verify that no semantic information is lost.
  - Exercise the branch in a checking build and confirm that the assertion validates the operation currently being processed.
- Counterexamples:
  - Assert on persistent state when the invariant concerns the stored analysis result rather than the transient local operation.
  - Do not substitute the local value when it has been normalized, converted, or otherwise changed after the state field captured the property being validated.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:62770:53f44cef_74db4bbc`
- Related cards: `HG-EXP-26D142CF35EA666C`, `HG-EXP-2AF873D82EFFBDA6`, `HG-EXP-525965FC4E45C107`, `HG-EXP-714D9618AB3855BC`

## `HG-EXP-3AF88DCDF75909AE` - Rename locals at semantic IR role transitions

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory readability suggestion, not a semantic correction.`.
- Judgment: Prefer a new role-revealing local, or rename at the reassignment point, when IR traversal changes a value from a syntactic operand into a semantically different object.
- Reviewer intent: Make the current semantic role of a traversed tree visible and prevent operand assumptions from leaking into later declaration processing.
- Desired quality: Clear, unambiguous local naming that exposes semantic transitions during compiler IR traversal.
- Rationale: Keeping a position-based name after the value's role changes encourages readers to apply stale assumptions about its tree kind and increases the risk of editing the wrong stage of the traversal.
- Scope: IPA source changes where one local is reused while traversing from a memory reference or SSA operand to a distinct underlying object. Current-source hits confirm the MEM_REF and SSA_NAME forms, but do not establish a naming rule or verify that the historical rename landed.
- Applies by paths: `gcc/ipa-*.cc`, `gcc/ipa-branch-outline.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`, `IPA`
- Applies by keywords: `MEM_REF`, `SSA_NAME`, `TREE_OPERAND`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace each assignment to the changed local and record the tree kind and semantic role represented after every unwrap or lookup.
  - Inspect uses after a role transition and verify that the identifier describes the current object rather than its earlier operand position.
  - If the value is split or renamed, compile and run the focused pass tests or compare dumps to confirm the edit is behavior-neutral.
- Counterexamples:
  - A short-lived generic tree cursor that retains one abstraction and one role throughout its scope does not need a new name for every checked tree code.
  - Stable lhs and rhs locals that continue to represent their original operand positions are clearer when they retain the local naming convention.
- Taste dimensions: `ownership_clarity`, `local_consistency`
- Source intents: `hgcc:59464:0247c925_9ff76843`
- Related cards: `HG-EXP-04FE09083361186F`, `HG-EXP-904AA8A1DF383D06`

## `HG-EXP-3B1A309760EC160A` - Explain non-obvious traversal state at its declaration

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `non_blocking`.
- Judgment: Add a focused declaration-site comment when a traversal container's worklist role, ordering, or membership invariant is not evident from its type and name; explain the algorithmic contract rather than narrating individual operations.
- Reviewer intent: Expose the algorithmic role and invariants of opaque traversal state so later CFG-walker changes do not rely on mistaken ordering or membership assumptions.
- Desired quality: Maintainable traversal code with focused, declaration-site explanations of non-obvious state.
- Rationale: A container that is pushed, indexed as a queue, searched for membership, and extended with loop successors carries more meaning than its declaration reveals. Frozen current-source verification produced no exact API hit and does not show whether this local state or its eventual comment exists upstream, so the judgment remains limited to the evidenced walker shape.
- Scope: Worklist-like containers in CFG or loop walkers whose index-driven ordering and membership behavior are not self-evident.
- Applies by paths: `plugin/hcc1/**/*.cc`, `plugin/hcc1/ipa-alias-walker.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`
- Applies by keywords: `bbline`, `basic_block`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Trace all writes, indexed reads, membership tests, and successor insertions for the container and summarize the invariant they collectively require.
  - Verify that the adjacent comment states the container's algorithmic role and any ordering or uniqueness constraint needed to modify the traversal safely.
  - Check whether a clearer identifier makes the role self-evident; do not require a redundant comment when naming alone communicates the full contract.
  - Compare the comment against every mutation in the changed function and reject claims not enforced by the implementation.
- Counterexamples:
  - A short-lived vector consumed directly by one obvious range loop does not need a comment that merely repeats its type.
  - A comment that says only that the variable stores basic blocks, or asserts an ordering the code does not maintain, adds noise or misinformation.
- Taste dimensions: `explicit_invariants`, `focused_comments`
- Source intents: `hgcc:60121:176e4593_5507b02b`
- Related cards: `HG-EXP-0E5B0C5EB2579039`, `HG-EXP-10117EF6D4A5811E`, `HG-EXP-3F8FA3457B2714D7`, `HG-EXP-4CE85E5D0A811177`, `HG-EXP-50651061E6150F1C`, `HG-EXP-63E22B4ED12A9BC7`, `HG-EXP-DDD969637D53E9F4`, `HG-EXP-EAA8F8574D726D5E`, `HG-EXP-ED4AA72BFE238990`

## `HG-EXP-3B250996388AB216` - Use the Canonical Integer Zero Node for the Canonical Type

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory idiomatic cleanup, not a demonstrated behavior fix.`.
- Judgment: When an operand must be exactly zero with integer_type_node, prefer integer_zero_node over rebuilding that same constant generically.
- Reviewer intent: Make exact canonical tree constants immediately recognizable and avoid unnecessarily general construction.
- Desired quality: Idiomatic, type-correct GCC tree construction with visible canonical intent.
- Rationale: The dedicated node communicates both the value and canonical type without making readers reconstruct a general builder call. Frozen upstream source confirms that integer_zero_node remains in use, and current folding guidance uses it in integer expressions, but neither establishes that it is correct for zeros of other types, modes, or precisions.
- Scope: Canonical integer-typed zero operands in tree-building expressions within memory-specialization code.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `integer_type_node`, `integer_zero_node`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the required operand type and verify that it is precisely integer_type_node rather than merely another integer type.
  - Compare the generic construction's value and type with integer_zero_node; request the canonical node only when both are identical.
  - After substitution, build the affected code and inspect any relevant dump or checking assertion for an unintended type or conversion change.
- Counterexamples:
  - A zero requiring a different integer type, precision, mode, vector type, or pointer type needs an appropriately typed constructor or conversion.
  - A builder that intentionally performs conversion, folding, or noncanonical construction is not redundant merely because its numeric value is zero.
- Taste dimensions: `canonical_representation`, `idiomatic_gcc_api`
- Source intents: `hgcc-plugin:63281:bcf4b51a_31e28198`
- Related cards: `HG-EXP-F87E5EDCC1929A0A`

## `HG-EXP-3C82E90AC2A62B3F` - State Boolean predicate agreement directly

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: When rejection occurs because two known Boolean classification predicates agree, compare the predicate results directly rather than expressing equality as a negated XOR.
- Reviewer intent: Expose the actual classification invariant instead of encoding it through negated Boolean algebra.
- Desired quality: Conditions whose invalid cases are apparent without mentally decoding XOR, negation, and precedence.
- Rationale: For Boolean operands, equality names the relevant truth-table relation directly: both classifications hold or neither does. The equivalent negated-XOR form adds algebra without adding domain meaning.
- Scope: Limited to paired Boolean type-classification guards. Current-source evidence confirms direct TREE_CODE classification idioms but does not contain the exact negated-XOR rewrite, so it does not establish a broader syntax ban.
- Applies by paths: `hcc1/*-utils.cc`, `hcc1/awc-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `TREE_CODE`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm that both operands are Boolean-valued predicates rather than bitmasks, enum values, or arbitrary integers.
  - Write the four-row truth table for the original and proposed conditions and verify that both reject exactly the two equal-result cases.
  - Check surrounding conjunctions, disjunctions, and parentheses to ensure the rewrite does not change precedence or short-circuit behavior.
  - Exercise all four predicate-result combinations in an existing or focused test.
- Counterexamples:
  - Either operand is a non-Boolean mask or integer whose individual bits carry meaning.
  - The XOR result is consumed as a value rather than used only as a truth condition.
  - The condition intentionally expresses parity across more than two predicates.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63087:7dd2e5d4_3baada0f`
- Related cards: `HG-EXP-799A58107A6DD9DB`, `HG-EXP-8C70DE425BEC72C0`, `HG-EXP-A15637855343F832`

## `HG-EXP-3D23FBFBFFF47A94` - Prefer direct iteration for element-only searches

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory local readability cleanup, contingent on preserving the search result and confirming the container interface.`.
- Judgment: Consider direct range iteration for an \`.iterate\`-style container search when the numeric index is only traversal bookkeeping. The conversion may still break early and must preserve any matched element or no-match state used after the loop.
- Reviewer intent: Remove an unused numeric iteration index from an element search while preserving early exit and any selected element needed afterward.
- Desired quality: Readable search loops whose control structure foregrounds the examined element and preserves the search result explicitly.
- Rationale: The source loop is a short-circuiting search, not guaranteed full traversal, and its selected element is examined after the loop. The review supports a local advisory simplification of the unused numeric index; it does not establish a correctness risk, a GCC-wide convention, or current range support for every similar container. The no-hit verification record reinforces that narrow boundary rather than proving the API.
- Scope: Project-local C++ searches over \`.iterate\`-style containers where the numeric index is unused, including early-exit searches whose selected element must remain available afterward.
- Applies by paths: `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `iterate`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every use of the numeric index and confirm that it serves only the \`.iterate\` call and loop increment.
  - Identify whether the matched element or no-match sentinel is consumed after the loop, and ensure the range-loop conversion preserves that state outside the range variable's scope.
  - Confirm that the same element order, match condition, and first-match \`break\` behavior are retained.
  - Confirm that the container at the changed site supports direct range iteration with compatible element semantics, then compile the affected component.
- Counterexamples:
  - Retain indexed or iterator-specific traversal when the index drives lookup, diagnostics, correspondence with another container, or partial-range selection.
  - Do not make a mechanical range conversion when structural mutation, iterator status, or an output-state contract is semantically required.
  - Retain the existing form when the container's available interface does not establish compatible range iteration.
- Taste dimensions: `idiomatic_iteration`, `local_consistency`
- Source intents: `hgcc-plugin:63219:8bbd8d15_d8197f81`
- Related cards: `HG-EXP-8199F1403650BF3B`, `HG-EXP-9CE719FF1CCE6B52`

## `HG-EXP-3EBD5FB59E722518` - Remove locals without a live production use

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Direct cleanup request; retain the local only with a concrete live use or documented supported configuration.`.
- Judgment: Remove a newly introduced local that has no live read, together with dead scaffolding that was its only intended consumer, unless a supported configuration or interface contract justifies it.
- Reviewer intent: Keep production pass code warning-clean and free of abandoned state.
- Desired quality: Minimal implementation code in which every new local has a demonstrable live purpose.
- Rationale: Unused locals can trigger diagnostics and make abandoned experiments look like latent behavior. The historical follow-up is unavailable and the current search found no exact hit, so reviewers must establish liveness from the current diff rather than assuming the same declaration remains.
- Scope: New local declarations in loop-pass implementation code whose apparent consumers are disabled or commented out.
- Applies by paths: `gcc/tree-loop-distribution.cc`, `gcc/tree-*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `funname`
- Applies by change_kinds: `implementation`
- Checks:
  - Search the changed function and macro expansions for every definition, read, address escape, callback use, and conditional-compilation use of the new local.
  - Compile the touched translation unit with the patch's normal warning configuration and check for a new unused-variable diagnostic.
  - Remove the declaration and its dead consumer, then rerun the targeted pass tests to confirm that behavior is unchanged.
- Counterexamples:
  - An interface parameter is intentionally unused on one target and that contract is documented or expressed with the established unused-parameter mechanism.
  - The declaration is live in a supported conditional build that was not visible in the initially inspected configuration.
- Taste dimensions: `diagnostic_precision`
- Source intents: `hgcc:62809:27face42_ffe5d1ee`
- Related cards: `HG-EXP-62250F5BD5C67D55`, `HG-EXP-65BAC7B9D6C2410A`, `HG-EXP-67D9F7800ADAE2A7`, `HG-EXP-902770330CC264F6`, `HG-EXP-BADEB9A53B46DA0B`, `HG-EXP-BDE02B8BAFBBE4B5`

## `HG-EXP-3EBEFC49745E9B37` - Prefer English for explanations in comparable new plugin tests

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory style and maintainability preference, expressed as a nit or question rather than a correctness blocker.`.
- Judgment: For a newly added C++ plugin IPA regression test whose metadata and surrounding prose are English, treat rewriting non-English explanatory comments in English as an advisory maintainability preference.
- Reviewer intent: Keep human-facing comments in new C++ plugin IPA regression tests locally consistent with their English metadata and understandable to the same maintainer audience.
- Desired quality: Locally consistent, readable explanations of test setup and mechanics.
- Rationale: The two requests concerned adjacent tests in one patch sequence, so they support a reusable preference for this narrow patch shape but not a plugin-testsuite-wide convention. The protected value is local readability of explanatory prose, not test correctness.
- Scope: New C++ plugin IPA regression tests with English headers or metadata and added non-English comments explaining setup or execution mechanics.
- Applies by paths: `plugin/testsuite/g++.dg/hcc1/ipa/*.C`
- Applies by languages: `c++`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `dg-do`, `dg-options`
- Applies by change_kinds: `new_file`, `test`
- Checks:
  - In a newly added test matching the path class, compare added explanatory comments with the language of the test header and nearby human-facing prose.
  - When an explanatory comment breaks that local consistency, ask whether it should be rewritten in English and frame the request as a nit or question.
  - Limit the finding to explanatory comment prose visible in the diff; these reviews do not establish a rule for program strings, inputs, or fixtures.
- Counterexamples:
  - A non-English string literal or other test datum is not an explanatory comment, so these reviews alone do not justify rewriting it.
  - A test outside this closely related plugin IPA regression-test patch shape is not evidence of a repository-wide English-comment requirement.
- Taste dimensions: `local_consistency`, `maintainer_readability`
- Source intents: `hgcc:61401:eaeb16cb_524e7681`, `hgcc:61427:8f95f30f_20fb5baa`
- Related cards: `HG-EXP-6805EEB66E570DEE`, `HG-EXP-D891CA5F9D32E2A7`

## `HG-EXP-3EC745D092292115` - Correct terminology in comments that encode loop relationships

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-priority documentation cleanup with no runtime-correctness impact.`.
- Judgment: When a changed technical comment misspells a term that identifies an inner or outer loop relationship, correct every occurrence in that comment and verify that each referent remains accurate.
- Reviewer intent: Keep explanatory comments precise without turning a localized correction into unrelated prose churn.
- Desired quality: Accurate and readily understandable documentation of nested-loop relationships.
- Rationale: A spelling error has no runtime effect, but in a semantic comment it can impede comprehension and search while obscuring which loop is being described. The value is precision within the affected explanation, not broad copyediting.
- Scope: Explanatory comments describing nested-loop relationships in pre-unroll code. The current-source evidence is only a no-exact-API result and does not establish whether comparable comments or misspellings remain upstream.
- Applies by paths: `hcc1/tree-precunroll.cc`, `**/*precunroll*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `outter`, `outer`
- Applies by change_kinds: `documentation`
- Checks:
  - Read the complete changed comment and map each inner or outer reference to the loop it describes.
  - Search the same explanatory block for every occurrence of the misspelling.
  - Apply the correction consistently and inspect the resulting diff for unintended prose rewrites.
  - Confirm that the corrected wording still matches the implementation's nesting relationship.
- Counterexamples:
  - A quoted external identifier with an unconventional spelling must remain exact.
  - An unrelated spelling issue elsewhere in the file is outside a narrowly scoped correction.
  - Replacing a correctly used technical term merely for stylistic preference is unsupported.
- Taste dimensions: `focused_patches`
- Source intents: `hgcc-plugin:63219:c44e23f7_ec5c2c73`
- Related cards: `HG-EXP-4B92C7B84CA58E93`, `HG-EXP-4D6A2F882A4B16D9`

## `HG-EXP-3EE4FC4BD2EA04AE` - Validate prerequisites before copying derived GIMPLE

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Direct code-ordering cleanup expected in the evidenced transformation shape.`.
- Judgment: In a rejecting transformation helper, perform prerequisite checks that depend only on the original IR before calling gimple_copy, and construct the derived statement only on paths that have passed those checks.
- Reviewer intent: Keep rejecting paths free of unnecessary derived IR and make the validation-before-construction boundary visible in transformation code.
- Desired quality: A staged transformation that constructs derived GIMPLE only after independent prerequisites have succeeded.
- Rationale: Deferring the copy avoids work on rejected paths and makes the transition from validation to transformation preparation explicit. Current source confirms that gimple_copy creates a deep statement copy, but it does not establish a universal ordering rule, so this remains limited to checks that genuinely do not depend on the copy.
- Scope: Loop-transformation code that copies a GIMPLE statement before an immediately following, copy-independent prerequisite check.
- Applies by paths: `gcc/tree-ssa-loop-manip.cc`, `gcc/tree-ssa-loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`, `LOOP`
- Applies by keywords: `gimple_copy`
- Applies by change_kinds: `implementation`
- Checks:
  - List every early return after the copy and identify which conditions use only the original statement, operands, or loop metadata.
  - Trace data dependencies to prove that moving the copy below those checks does not change validation results or accepted-path behavior.
  - Place the copy after the last independent rejecting check and verify that every subsequent use remains dominated by its construction.
  - Run targeted accepted- and rejected-loop tests and inspect dumps to confirm that transformation output is unchanged on accepted inputs.
- Counterexamples:
  - Keep construction before validation when the copied or normalized statement is itself required to compute the validation result.
  - Do not reorder construction across an operation with an established lifetime, ownership, or sequencing requirement merely to make validation appear earlier.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:62594:04d87b73_8c78d9a8`

## `HG-EXP-3EE6AF865CB242E0` - Normalize Touched Internal Terminology Without Scope Creep

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory low-priority cleanup; preserve external compatibility and focused patch scope.`.
- Judgment: Normalize an accidental domain-term misspelling consistently within touched developer-facing comments and internal symbols. Treat externally fixed spellings, intentional fixtures, and unrelated occurrences as separate decisions rather than expanding the patch mechanically.
- Reviewer intent: Keep developer-facing terminology accurate and searchable while containing spelling cleanup to internal material already touched by the change.
- Desired quality: Consistent domain terms in comments and internal identifiers without compatibility-breaking or unrelated renames.
- Rationale: A recurring misspelling makes code harder to read and search and encourages further propagation, even when runtime behavior is unaffected. Current verification found no exact upstream source hit, so this is a narrow terminology and patch-focus judgment rather than evidence of a current GCC defect.
- Scope: Accidental \`unkown\` terminology in developer-facing comments or internal identifiers touched by a C++ array-remapping change.
- Applies by paths: `hcc1/ipa-array-remap.cc`, `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `unkown`, `unknown`
- Applies by change_kinds: `documentation`, `implementation`, `rename`
- Checks:
  - Search the diff and every touched file for the exact \`unkown\` token and its case variants, then enumerate the occurrences proposed for correction.
  - Classify each occurrence as a comment, internal identifier, external interface, serialized spelling, or intentional test fixture before editing it.
  - For an internal identifier rename, search all references and build the affected target to confirm that declarations and uses change together.
  - Inspect the final diff and remove unrelated-file cleanup unless it is necessary for a complete touched interface rename.
- Counterexamples:
  - An externally published symbol with a misspelled compatibility name must not be renamed solely for spelling consistency.
  - A negative test or fixture may intentionally contain the misspelling.
  - A matching typo in an unrelated subsystem is not automatically part of the current patch.
- Taste dimensions: `terminology_precision`, `searchability`, `focused_patches`, `local_consistency`
- Source intents: `hgcc-plugin:63087:cea7a7a0_fb6a7e44`
- Related cards: `HG-EXP-4B92C7B84CA58E93`, `HG-EXP-5DF7EE0F138A6714`, `HG-EXP-614A6930D699DFD0`, `HG-EXP-82CDFA6EC4A7213A`, `HG-EXP-84251E0DB1EC70F7`

## `HG-EXP-3F8FA3457B2714D7` - Document the contracts of non-obvious helper parameters

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor documentation request when concrete parameter ambiguity or a hidden relationship is demonstrated.`.
- Judgment: Document each non-obvious parameter of a high-arity internal helper, especially ownership or identity relationships among control-flow objects and the distinct contracts of interchangeable callbacks. Omit parameter prose that only repeats an unambiguous name and type.
- Reviewer intent: Make complex internal helper interfaces understandable without reconstructing parameter roles and relationships from every caller.
- Desired quality: A concise, reviewable interface contract for high-arity helpers with easily confused data, CFG, and callback arguments.
- Rationale: Several similarly typed parameters can be swapped or miswired while a behavior-only summary still appears complete. Focused contract documentation reduces that risk, but verification found no exact current helper and therefore supports only a narrow documentation taste rather than a universal per-parameter-comment rule.
- Scope: High-arity internal C++ helpers in compiler-plugin CFG code with multiple non-obvious control-flow, tree, or callback arguments. No exact current-source match verifies the historical interface.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`
- Applies by keywords: `basic_block`
- Applies by change_kinds: `documentation`, `interface`
- Checks:
  - List the helper's parameters and mark which roles, ownership rules, nullability conditions, or relationships cannot be inferred from their names and types.
  - Inspect every caller and verify that the proposed description agrees with how each CFG object, tree value, threshold, and callback is supplied.
  - For callback parameters, document the behavioral difference that selects one callback over another and verify that each call site follows that selection rule.
  - Read the declaration comment without the function body, map each documented role back to the signature, and remove statements that merely restate the type.
- Counterexamples:
  - A short helper has clearly named parameters with distinct types and no hidden ownership or relationship constraints; a parameter-by-parameter comment would add noise.
  - A comment labels a parameter only as a basic block without stating which block it represents or how it relates to the others; it does not resolve the ambiguity.
  - Detailed documentation guesses ownership or callback requirements not established by callers; inaccurate prose is worse than a concise verified contract.
- Taste dimensions: `documentation_signal_to_noise`, `interface_contract_clarity`
- Source intents: `hgcc-plugin:63281:a02e4ec7_1b351ca5`
- Related cards: `HG-EXP-3B1A309760EC160A`, `HG-EXP-50651061E6150F1C`

## `HG-EXP-40B149200127D1B2` - Remove outer declarations superseded by loop-owned variables

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `strong low-severity cleanup`.
- Judgment: When loop syntax declares its own iteration variable, remove a same-name outer declaration only if the outer binding is unused before and after the loop and is not required by the iteration mechanism.
- Reviewer intent: Keep lexical scope minimal and avoid declarations that imply a nonexistent relationship with a loop variable.
- Desired quality: Clear, warning-free scopes without redundant or misleadingly shadowed declarations.
- Rationale: A redundant outer declaration can trigger unused or shadowing diagnostics and falsely suggest shared state. Frozen current GCC evidence shows a contrasting iterator form in which an outer data-reference variable is required because its address is passed to the iteration API. It therefore establishes an important boundary but does not verify the historical range-loop shape in current source.
- Scope: C++ loop code where a loop initializer or range declaration introduces the same name as an immediately preceding outer declaration.
- Applies by paths: `hcc1/tree-loop-type-promotion.cc`, `**/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `data_reference_p`
- Applies by change_kinds: `implementation`
- Checks:
  - Build a scope-aware list of every reference to the outer binding before, inside, and after the loop.
  - Determine whether the loop declares a distinct variable or writes through an outer variable supplied to an iterator API.
  - Remove the outer declaration only when it has no independent use or effect, then compile with the repository's existing unused-variable and shadow diagnostics and run the targeted tests.
- Counterexamples:
  - An iterator API receives the address of the outer variable and assigns each element through it.
  - The outer variable is initialized before the loop or its final value is consumed after the loop.
- Taste dimensions: `diagnostic_precision`, `focused_patches`
- Source intents: `hgcc-plugin:63331:dc91228f_ab2bda4e`
- Related cards: `HG-EXP-62250F5BD5C67D55`, `HG-EXP-65BAC7B9D6C2410A`, `HG-EXP-F6BA674B8F441238`

## `HG-EXP-423D9130B2778930` - Prefer established feature queries for runtime dispatch

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `advisory improvement suggestion`.
- Judgment: When x86 runtime dispatch manually decodes CPUID for several vector implementations, ask whether an established compiler feature-query mechanism can express each implementation's full ISA requirement more directly.
- Reviewer intent: Reduce runtime-dispatch risk and maintenance by reusing an established feature-query abstraction when it expresses the required capabilities.
- Desired quality: Readable, maintainable runtime ISA detection without unnecessary local leaf-and-bit decoding.
- Rationale: An established query can centralize feature semantics and make dispatch intent clearer than repeated raw leaf-and-bit decoding. The historical suggestion was tentative, and the frozen upstream search found no exact applicable API; target-hook documentation also does not establish a user-runtime query for this context. This is therefore a review question, not a mandate to replace working local detection.
- Scope: x86 runtime dispatch in the plugin runtime when multiple vector variants are selected through locally maintained CPUID decoding.
- Applies by paths: `hrt/static/*.cc`, `hrt/static/nontemporal-store.cc`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `CPUID`, `SSE`, `AVX`, `AVX512`
- Applies by change_kinds: `implementation`
- Checks:
  - Search the supported compiler and runtime headers by operation and feature name for an established runtime CPU-query mechanism.
  - Compare the candidate mechanism with local decoding for CPU bits, operating-system state, initialization requirements, and every supported compiler version.
  - Build and run dispatch tests with the lowest and highest supported compiler versions before accepting the abstraction.
  - If local decoding remains, document the missing abstraction capability and keep feature-to-implementation mapping centralized and testable.
- Counterexamples:
  - The supported compiler range provides no runtime query for the required capabilities.
  - The available query omits a composite prerequisite or execution-environment state that the local detector must check.
  - The selection is compile-time-only or targets a non-x86 architecture, so a runtime CPUID abstraction is irrelevant.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63087:a298e423_e934af86`
- Related cards: `HG-EXP-81787B9344DDBE51`

## `HG-EXP-42BDACA408EE9BCC` - Flatten a straightforward fallback after an unconditional return

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory readability nit; request it only when semantic and scope equivalence are clear.`.
- Judgment: When every path through an if arm returns and the alternative is a straightforward fallback check, return, or continuation, prefer placing the fallback after the if rather than under an else, provided reachability, evaluation, scope, lifetime, cleanup, and side effects remain unchanged.
- Reviewer intent: Expose a straightforward fallback directly when the preceding branch already ends the function.
- Desired quality: Linear, easily scanned control flow without semantically empty nesting.
- Rationale: For this simple terminal shape, an else can add indentation and apparent branch symmetry without changing reachability. The evidence supports an advisory readability preference, but neither the displayed revisions nor the current-source searches establish that the edit was adopted or that this is a project-wide rule.
- Scope: C++ plugin implementation functions with a terminal if/else shape in which one arm returns on every path and the fallback is short. This does not establish a general prohibition on else blocks.
- Applies by paths: `hcc1/*.cc`, `hcc1/tree-precunroll.cc`, `plugin/hcc1/*.cc`, `plugin/hcc1/tree-reference-argument-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `else`, `return`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every path through the first arm and confirm that all of them return before suggesting flattening.
  - Compare the fallback before and after flattening and confirm that the same conditions execute on the same paths with the same return values and side effects.
  - Check whether the else block provides declaration scope, an object-lifetime boundary, a destruction point, cleanup, or name isolation.
  - Treat moving or deferring fallback computations as a separate semantic or performance change and review it independently.
- Counterexamples:
  - Keep the else when any path through the first arm can fall through.
  - Keep an explicit block when its scope controls lifetime, destruction, cleanup, or name isolation.
  - An explicit alternative may be clearer when both terminal branches contain substantial paired logic or explanation.
- Taste dimensions: `control_flow_simplicity`, `linear_control_flow`, `scope_preservation`
- Source intents: `hgcc-plugin:63219:6b651ba8_9bc5e714`, `hgcc:59504:80c365f2_8ae1ba11`
- Related cards: `HG-EXP-66B278EEB8412D1B`, `HG-EXP-BF475E3A3ECC7B3B`, `HG-EXP-E69DCDB48E9CB7D2`, `HG-EXP-EA728D91E3A99DD6`

## `HG-EXP-436E7AD34C4DA7D3` - Use referent-accurate technical spelling in comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-severity terminology nit with mechanical corrections where the intended referent is unambiguous.`.
- Judgment: When a touched explanatory comment names a compiler entity or local analysis term, spell and case the token according to the specific entity it denotes; preserve exact external identifiers.
- Reviewer intent: Keep touched explanatory comments searchable and semantically precise by matching each compiler or subsystem term to the spelling of the entity actually referenced.
- Desired quality: Comments that use stable technical terminology without obscuring which identifier, IR code, or analysis concept they describe.
- Rationale: Misspelled or mis-cased technical names impede searches and can direct readers to the wrong entity. Current source contains lowercase field_decl and uppercase FIELD_DECL in distinct roles, so case must follow the referent rather than a blanket normalization rule; that occurrence does not verify a subsystem-wide prose policy.
- Scope: Hand-written explanatory comments changed in C++ plugin loop-analysis code when they name compiler entities or local analysis terms; quoted external spellings and untouched prose are excluded.
- Applies by paths: `plugin/hcc1/tree-ssa-loop-matrix-exp.cc`, `plugin/hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `FIELD_DECL`, `field_decl`, `POEV`, `poev`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Extract technical tokens from added or modified comments and search their definitions and current uses in the same subsystem.
  - Determine whether each token denotes a constant, type code, local identifier, project analysis term, or quoted external name before changing its case.
  - Inspect comparable comments touched by the patch and correct the same unambiguous terminology error consistently.
  - Review the final diff to ensure that only prose was corrected and no identifier or compatibility string was changed accidentally.
- Counterexamples:
  - A comment quoting a lowercase local variable must not be changed to the uppercase tree-code spelling merely because both forms exist.
  - Generated text, externally fixed names, and untouched comments are outside this narrow mechanical cleanup.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:61073:ad74919f_f38784a0`
- Related cards: `HG-EXP-813693DDD48D11A6`, `HG-EXP-924049770E1C8736`

## `HG-EXP-440016F351B38D5A` - Prefer a direct shared exit when state only relays one destination

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: When a Boolean exists only to propagate one disqualifying event through nested loops to the same established outer-loop tail, consider replacing the flag and repeated break checks with a direct transfer after proving cleanup, scope, and initialization safety.
- Reviewer intent: Make a single exceptional path through nested scans visible without transient relay state.
- Desired quality: Compact control flow with explicit destinations and minimal state.
- Rationale: Relay flags can obscure that every exceptional path has one destination and make nested-loop changes harder to audit. The frozen upstream snapshot has no exact API hit, and the authoritative material addresses control-flow correctness rather than selecting direct transfer as a general convention; this remains a narrow historical taste judgment.
- Scope: A nested scan in an IPA implementation where one exceptional discovery skips all remaining inner work and reaches one existing tail; not a general preference for direct jumps.
- Applies by paths: `**/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `goto`
- Applies by change_kinds: `implementation`
- Checks:
  - List every write and read of the relay flag and prove that its only effect is to reach one outer-loop tail.
  - Inspect the proposed transfer path for cleanup, destructor, initialization, and iterator-state obligations.
  - Compile and run the affected pass tests, confirming the same candidates are accepted and rejected before and after simplification.
- Counterexamples:
  - Keep structured state when the flag is consumed later, distinguishes multiple outcomes, or controls work other than exiting the nested scans.
  - Do not introduce a direct transfer that crosses an initialization boundary or bypasses required cleanup.
- Taste dimensions: `control_flow_directness`, `minimal_transient_state`
- Source intents: `hgcc-plugin:63228:03f2e2e1_6b34ecd8`
- Related cards: `HG-EXP-C142DD7F15B95C1E`

## `HG-EXP-447604368F83CCF3` - Name State Mutators for Their Actual Transition

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-priority naming cleanup expected when the body unambiguously contradicts the existing lifecycle verb.`.
- Judgment: Name paired state mutators for the transition they actually perform; a function that unconditionally resets flags should use a clear or reset verb rather than a lifecycle verb that implies restoration of prior state.
- Reviewer intent: Keep paired state-mutator names aligned with their implementations and with the vocabulary used by the complementary operation.
- Desired quality: State-changing APIs whose names make the resulting state and lifecycle transition immediately discoverable.
- Rationale: A restore verb normally suggests reinstating saved state, whereas unconditional false assignments describe clearing. A mismatch obscures lifecycle reasoning at call sites and weakens symmetry with the operation that sets the flags. The frozen source contains no exact API hit, and the supplied IPA material establishes only subsystem context, not a current naming rule.
- Scope: Paired member-copying flag mutators on one state-owning type; this does not establish a naming rule for unrelated analyze or restore operations.
- Applies by paths: `plugin/hcc1/ipa-struct-reorg.cc`, `plugin/hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `clear_member_copying`, `contains_member_copying`, `is_member_copying`, `restore_member_copying`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Inspect the mutator body and record whether it clears flags, sets flags, toggles them, or restores values from saved state.
  - Compare the name with the complementary mutator and require symmetric verbs when the operations are symmetric.
  - Search all declarations and call sites for the old and proposed names, then verify that every caller's expected postcondition matches the renamed operation.
- Counterexamples:
  - A function that reloads previously saved flag values may accurately use restore even when some restored values are false.
  - An operation that recomputes state from analysis results is not necessarily a clear operation merely because one execution path produces false.
- Taste dimensions: `semantic_naming`, `explicit_invariants`
- Source intents: `hgcc:60174:d6fd02d3_ad939613`
- Related cards: `HG-EXP-178C870086411B4D`

## `HG-EXP-45B475FC9F47DF31` - Keep related machine-description attributes discoverable

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `non-blocking placement preference`.
- Judgment: Prefer to place a newly added machine-description attribute beside declarations that govern the same model when doing so improves discoverability without obscuring its primary use site or disrupting an intentional section structure.
- Reviewer intent: Reduce search and ownership ambiguity by placing new backend metadata with the declarations that define the same conceptual model.
- Desired quality: Discoverable machine-description metadata organized around clear conceptual ownership.
- Rationale: Separating related declarations forces maintainers to discover relationships through distant consumers and can lead to inconsistent extensions. Placement was historically expressed as a preference, and the available current-source hits are only a same-spelled local variable in another backend, so no universal ordering rule is established.
- Scope: New x86 machine-description attributes whose conceptual peers and primary consumers suggest competing placement choices.
- Applies by paths: `gcc/config/i386/*.md`, `gcc/config/i386/chengdu.md`
- Applies by languages: `text`
- Applies by ir: `RTL`, `TARGET`
- Applies by keywords: `define_attr`, `op_reg`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the smallest existing declaration group that owns the same scheduling or operand model as the new attribute.
  - Compare the proposed location with related attributes and with the attribute's primary consumers, documenting which location makes the relationship easiest to find.
  - Check whether declaration order has generator, definition-before-use, or other semantic significance before requesting a move.
  - Review the relocation diff for unrelated churn and confirm that comments move with the declaration they explain.
  - Build or compare generated machine-description output after a relocation to confirm that placement was semantically neutral.
- Counterexamples:
  - Keeping an attribute near its primary consumers is preferable when moving it beside superficially similar declarations would hide its real ownership.
  - An intentional section boundary or generated ordering constraint can justify the existing location.
  - Moving unrelated scheduling constructs solely to create visual proximity would add unsupported patch churn.
- Taste dimensions: `ownership_clarity`
- Source intents: `hgcc:60130:0c9e74f1_f6810974`
- Related cards: `HG-EXP-48DEB36D6F2BCD9E`, `HG-EXP-AEF1ED3B0EB9AA67`, `HG-EXP-FE7DE6934037E90E`

## `HG-EXP-45EE236DB0DEBA9F` - Record the origin of copied loop-dump helpers

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `advisory: request a short origin note for helpers identified as copied; do not infer or require an attribution from superficial similarity alone.`.
- Judgment: When a loop-dump helper is identified as copied from another compiler component, ask for a nearby note naming that origin.
- Reviewer intent: Make the originating compiler component of copied loop-dump helpers visible after the helpers are added or relocated.
- Desired quality: Traceable provenance for loop-dump code known to have been copied from another compiler component.
- Rationale: Moving a helper into shared utilities addresses its placement but does not record where its implementation came from. The follow-up confirmed relocation only, so the evidence supports an origin note without requiring descriptions of adaptations, synchronization, or divergence.
- Scope: Added or relocated C++ loop-dump helpers that the patch identifies as copied from another compiler component.
- Applies by paths: `hcc1/tree-small-loop-precunroll.cc`, `hcc1/*loop*.cc`, `**/plugin-utils*.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`
- Applies by keywords: `print_loop`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Determine from the patch context whether an added or relocated loop-dump helper is stated to have been copied from another compiler component.
  - If it was copied, inspect the resulting helper for a nearby comment that names the originating component.
  - Verify the attribution separately from relocation; placement in a shared utility does not by itself establish provenance.
- Counterexamples:
  - The helper was independently written and merely resembles another implementation; requiring an origin note would invent provenance.
  - A maintained nearby comment already names the component from which the helper was copied, so another attribution is redundant.
- Taste dimensions: `provenance_clarity`
- Source intents: `hgcc-plugin:63219:2f8bf98b_1076c95c`

## `HG-EXP-4637D8AD652BE226` - Derive generated flag bounds from the definition table

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Preventive recommendation; require correction when the duplicated literal can drift into the generated range or exceed storage width.`.
- Judgment: For bit flags generated from a definition table, derive the count or maximum marker from that table instead of duplicating a literal bit position, and separately reject counts that exceed the storage width.
- Reviewer intent: Eliminate a duplicated numeric limit so generated flags and their maximum marker evolve from one source of truth while remaining within the storage width.
- Desired quality: An extensible bitmask definition whose generated bounds cannot silently drift, collide, or exceed its representation.
- Rationale: A separately maintained shift position can become stale when the table grows, overlap a generated flag, or exceed the fixed-width representation. Current-source evidence only shows unrelated uses of uint64_t and does not verify the generated escape count or this table relationship, so the lesson remains limited to the historical patch shape.
- Scope: Plugin bitmask declarations generated from a definition table while separately spelling a maximum bit position in a fixed-width unsigned representation.
- Applies by paths: `plugin/**/*.h`, `plugin/**/*.def`, `plugin/hcc1/include/ipa-struct-reorg.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `NUM_escape_max_escape`, `uint64_t`
- Applies by change_kinds: `interface`, `implementation`
- Checks:
  - Inspect the definition-table expansion and compare its generated count with every maximum marker, shift, and bounds check in the changed bitmask declaration.
  - Search the affected subsystem for duplicated numeric bit positions representing the same generated boundary.
  - Compute the highest legal shift from the underlying type width and verify that the generated count cannot reach or exceed it.
  - Check the shift operand's unsigned width and require a compile-time or focused boundary check for the final legal table entry.
  - Determine whether bit positions are externally fixed or sparse before replacing an explicit maximum with a simple entry count.
- Counterexamples:
  - Externally specified ABI, protocol, or file-format bit positions may require explicit stable values rather than table order.
  - A sparse definition table cannot use its entry count as the maximum bit position without an additional derivation rule.
  - A sentinel that represents a count rather than a flag must not automatically be shifted into a bit value.
  - An unrelated uint64_t declaration does not verify generated-flag bounds or justify applying this lesson.
- Taste dimensions: `reuse_existing_abstractions`, `single_source_of_truth`
- Source intents: `hgcc:61074:4870b276_22fcf3a0`

## `HG-EXP-469E71BBAB0B425E` - Flag a missing comment on a substantial new pass helper

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Nit-level documentation request; do not treat it as a correctness blocker or prescribe specific contract contents.`.
- Judgment: For a substantial new helper in a plugin IPA source file that has no preceding comment, raise a nit asking for an explanation without prescribing an unsupported contract template.
- Reviewer intent: Call attention to a substantial newly added pass helper that has no preceding explanatory comment.
- Desired quality: Readable pass code with enough local documentation to orient maintainers.
- Rationale: The evidence supports a nit-level request for a comment at the helper boundary, but it does not establish what that comment must cover. In particular, it does not justify requiring an inventory of callers, search scope, side effects, assumptions, or failure paths.
- Scope: New substantial helper definitions in plugin IPA C++ sources that lack a preceding explanatory comment; no particular comment contents or broader documentation convention are established.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `static`
- Applies by change_kinds: `implementation`, `new_file`
- Checks:
  - Inspect newly added substantial helper definitions in matching files and note whether a preceding comment introduces the helper.
  - If a helper is uncommented, base any nit-level request on what the diff actually leaves unclear.
  - Do not impose a fixed behavioral-contract checklist unless independent evidence requires one.
- Counterexamples:
  - A helper already preceded by an accurate explanatory comment does not present the missing-comment issue.
  - A short, self-explanatory local helper is not evidence for a blanket function-comment requirement.
- Taste dimensions: `readability`
- Source intents: `hgcc:60135:cd38e9cc_d508e8bf`
- Related cards: `HG-EXP-0AEDBB416F93900C`, `HG-EXP-4D4476CD03A76525`, `HG-EXP-6A1735D9F146340B`, `HG-EXP-805D7564CA8DF847`, `HG-EXP-C6C8EFD2E7BB49D8`

## `HG-EXP-46BC35A3B0867AD7` - Name and reuse stable PHI operands within one analysis block

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Readability and efficiency recommendation, not a correctness blocker unless repeated expressions have already caused operand confusion or stale reads.`.
- Judgment: Within a straight-line analysis block, cache a repeatedly inspected PHI operand in a well-named local when the PHI cannot change between reads. Keep direct reads when they are one-off or must observe an intervening mutation.
- Reviewer intent: Make symmetric PHI analysis easier to audit by reading each stable operand once and reusing a role-named local value.
- Desired quality: Readable and stable PHI inspection without redundant accessor expressions or stale cached values.
- Rationale: Locals reduce repeated indexed expressions and make symmetric operand checks easier to compare. The main supported benefit is auditability; no measurable accessor-cost improvement has been established.
- Scope: Repeated inspection of stable PHI operands within one C++ IPA analysis block. Frozen-source verification found no exact matching implementation or revised code, and the historical evidence does not establish a measurable accessor cost.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `PHI`, `SSA`
- Applies by keywords: `SSA_NAME_DEF_STMT`
- Applies by change_kinds: `implementation`
- Checks:
  - Count repeated reads of the same PHI and operand identity within the analysis block.
  - Inspect every intervening call or iterator action for PHI mutation, SSA updates, or replacement before introducing a cached local.
  - Name cached values by their proven semantic role and verify that symmetric checks use the correct local in every branch.
  - Avoid claiming a compile-time improvement unless measurement distinguishes it from the readability benefit.
  - Where operand role matters, verify that the cached value was obtained through a justified edge mapping rather than preserving an unproved positional assumption.
- Counterexamples:
  - A single operand read does not justify an extra local.
  - A later statement mutates or replaces the PHI, so a fresh accessor call is required to observe current state.
  - Caching an operand selected by an unproved fixed index makes the code shorter while preserving the more important semantic ambiguity.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc:60135:e2fb4688_26e73a78`
- Related cards: `HG-EXP-227F1208987DB257`, `HG-EXP-39FFC08AF0FA2122`, `HG-EXP-516C850F8809C535`, `HG-EXP-C0C82C02451E0378`

## `HG-EXP-47117A1EF0376146` - Avoid unexplained local shorthand in explanatory comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: In explanatory comments, expand local shorthand that the intended reader cannot be expected to recognize, while preserving exact API and identifier spellings.
- Reviewer intent: Keep comments from adding a terminology-decoding burden to already complex analysis code.
- Desired quality: Self-explanatory implementation comments with audience-appropriate terminology.
- Rationale: A comment fails its explanatory purpose when readers must first infer an unestablished abbreviation. The current-source search found no exact API hit, and the available authoritative checklist supports only general naming consistency rather than a particular spelling, so this is a narrow taste judgment rather than a vocabulary ban.
- Scope: New or modified explanatory comments in complex compiler-analysis C++ code where local shorthand has not been established for the intended reader; excludes canonical terms and exact program tokens.
- Applies by paths: `hcc1/*.cc`, `hcc1/**/*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `drs`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Scan changed explanatory comments for newly introduced shorthand and search the surrounding file and relevant documentation for an earlier definition.
  - Expand shorthand that is not established for the intended audience, but leave exact API names, identifiers, options, and conventional domain terms unchanged.
  - Read the revised comment independently of the implementation detail it explains and verify that its subject is unambiguous.
- Counterexamples:
  - The abbreviation is conventional in the subsystem and is defined or used consistently in nearby documentation.
  - The text is an exact API name, identifier, option, or dump token whose spelling must not be expanded.
  - The no-exact-hit record does not establish that the historical wording exists in current source.
- Taste dimensions: `terminology_clarity`
- Source intents: `hgcc-plugin:63331:38e37a28_0e9b0090`

## `HG-EXP-478D9C2E70D4D48A` - Clarify disabled condition rewrites beside edge redirects

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Minor clarification request; request removal only after the fragment is established as obsolete, and do not block on CFG correctness based on this record alone.`.
- Judgment: When changed true-edge and false-edge branches contain commented-out \`gimple_cond_make_true\` or \`gimple_cond_make_false\` calls beside active redirects, ask why those fragments remain and whether they should be removed or explicitly justified; do not infer that either call is redundant or required from this pattern alone.
- Reviewer intent: Prompt clarification of paired statement-style comments that disable condition mutations beside active edge redirects, without presuming what CFG behavior was intended.
- Desired quality: CFG edits in which inactive alternatives have a deliberate disposition and ambiguous cleanup feedback is not treated as evidence of transformation semantics.
- Rationale: The record shows paired review comments on the two inactive calls and subsequent acknowledgments, but the cross-references do not identify whether deletion, restoration, or explanation was requested. Treating the pattern as a clarification question preserves the apparent cleanup concern without turning an ambiguous exchange into a CFG correctness rule.
- Scope: C++ plugin GIMPLE CFG patches with paired commented-out condition mutations immediately following true-edge and false-edge redirects.
- Applies by paths: `plugin/hcc1/**/*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`
- Applies by keywords: `redirect_edge_and_branch`, `gimple_cond_make_false`, `gimple_cond_make_true`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect changed true-edge and false-edge branches for commented-out condition-mutator calls immediately beside active edge redirects.
  - Check the surrounding code and patch explanation for a concrete reason why each disabled call is retained.
  - If no purpose is evident, ask the author to clarify the intended disposition and check that the paired branches are treated consistently; do not demand semantic tracing or tests solely from this historical pattern.
- Counterexamples:
  - A live \`gimple_cond_make_true\` or \`gimple_cond_make_false\` call is part of executable transformation logic and is not an inactive fragment covered by this question.
  - A disabled alternative with an explicit, applicable compatibility reason should be reviewed against that reason rather than removed merely because it is commented out.
- Taste dimensions: `local_consistency`, `comment_signal_quality`
- Source intents: `hgcc:61736:3762d43d_cb69e241`, `hgcc:61736:6d213d14_cc098cab`
- Related cards: `HG-EXP-525965FC4E45C107`, `HG-EXP-D802D09A931FBABF`

## `HG-EXP-47D21F817C61F6C0` - Correct misspelled semantic qualifiers in comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `nit-level editorial correction`.
- Judgment: A misspelling in ordinary technical prose should be corrected when it obscures or weakens a meaningful behavioral qualifier; literal strings, identifiers, compatibility text, and quotations should remain unchanged unless their own contract permits an edit.
- Reviewer intent: Preserve the readability and searchability of comments when a misspelling weakens an important distinction in documented behavior.
- Desired quality: Accurate technical prose that clearly distinguishes temporary limitations from permanent unsupported cases.
- Rationale: A misspelled qualifier can make a conservative limitation harder to find and can blur whether behavior is temporary or permanent. The current-source record is only a no-exact-hit limitation and does not independently confirm the historical comment or its present upstream wording.
- Scope: Ordinary English comments in plugin IPA implementations where spelling carries a technical distinction about fallback duration or support; excludes program identifiers, literal diagnostics, test fixtures, and external quotations.
- Applies by paths: `plugin/hcc1/ipa-array-data-relayout.cc`, `plugin/**/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `temporaly`
- Applies by change_kinds: `documentation`
- Checks:
  - Run a spelling check over the changed comment and confirm that the flagged token is ordinary prose rather than an identifier or literal contract.
  - Search the changed file for the incorrect and corrected spellings and verify that only intended comment occurrences change.
  - Compare the corrected qualifier with the implemented fallback to confirm that the comment still describes its duration and support boundary accurately.
- Counterexamples:
  - An intentionally misspelled compatibility token, test fixture, or externally specified string may need to remain byte-for-byte stable.
  - A term of art or identifier that a general-purpose spell checker does not recognize is not evidence of a prose defect.
- Taste dimensions: `technical_prose_clarity`, `diagnostic_precision`
- Source intents: `hgcc:61260:a325d023_da658d78`
- Related cards: `HG-EXP-38BDFEA395E6103F`

## `HG-EXP-48A3580D72C0E6E1` - Express one-way boolean transitions directly

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory readability guidance.`.
- Judgment: When a boolean starts false and only becomes true after an event, prefer a direct guarded set over a ternary self-assignment that restates its previous value.
- Reviewer intent: Make a monotonic state transition obvious instead of encoding it through a self-preserving conditional expression.
- Desired quality: Control-flow state updates that expose when a boolean becomes true and that it never becomes false again.
- Rationale: A direct false-to-true update makes monotonicity visible and reduces the effort needed to reason about later reads. The frozen source matches use end_bb and is_end in unrelated code and do not verify this update pattern in current upstream, so the preference remains case-specific.
- Scope: Sticky boolean state local to a control-flow traversal.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-abortinsert.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `SSA`
- Applies by keywords: `end_bb`, `is_end`, `hit_end`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate every assignment to the flag and prove that it is initialized false, can become true, and is never reset within the relevant traversal.
  - Compare the truth table of the existing expression with a guarded assignment for both prior flag values and both event outcomes.
  - Check that evaluating the event expression conditionally does not remove required side effects.
  - Compile and run traversal tests covering event absent, first occurrence, and iterations after the event.
- Counterexamples:
  - The flag represents current state and must be recomputed as true or false on each iteration.
  - The flag is intentionally toggled or reset during the traversal.
  - The expression used to update the flag has side effects whose evaluation frequency would change.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:62896:723ab18f_735725c9`
- Related cards: `HG-EXP-106B57C8ACB3835B`, `HG-EXP-8C7B0334E48556EF`, `HG-EXP-F64C4B80835E246D`

## `HG-EXP-48B3A6D04E376690` - Fix Unambiguous Typos in New Explanatory Comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `nit`.
- Judgment: Correct an unambiguous spelling error in newly added explanatory prose after confirming that the token is ordinary text rather than an identifier, quotation, or intentionally preserved spelling.
- Reviewer intent: Protect the readability of algorithm explanations through precise, context-aware copy editing.
- Desired quality: Polished explanatory prose that readers can follow without avoidable distraction.
- Rationale: Even a nonfunctional typo weakens confidence in a detailed algorithm explanation and interrupts reading. Verification found no exact current-source API hit, which is not evidence that the historical text remains or was corrected; this remains a narrowly historical taste judgment.
- Scope: New prose comments explaining a tree-loop transformation when a particular ordinary English word is plainly misspelled.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `Afer`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Inspect the added token in its complete sentence and confirm that ordinary English prose is intended.
  - Confirm from the sentence grammar that the intended replacement is unambiguous.
  - Check that the token is not an identifier, quoted material, test input, or deliberately preserved external spelling.
  - Reread the corrected comment to ensure the edit did not change the described transformation.
- Counterexamples:
  - Do not alter the same character sequence when it is an identifier or literal test input.
  - Preserve a spelling that is quoted from an external interface or intentionally retained for historical accuracy.
- Taste dimensions: `documentation_polish`
- Source intents: `hgcc:62809:cea2df6b_220ee415`
- Related cards: `HG-EXP-DF45D054F5928EE3`

## `HG-EXP-4A33869A3FBF46F1` - Remove Redundant Adjacent Forward Declarations

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `non_blocking_cleanup_nit`.
- Judgment: Remove a forward declaration that is immediately followed by its full definition when no intervening or conditionally compiled declaration needs the incomplete type.
- Reviewer intent: Keep declaration structure minimal by removing incomplete-type scaffolding only after proving that it serves no ordering, cycle, or configuration requirement.
- Desired quality: Minimal, accurate header declarations in which each forward declaration has a demonstrated incomplete-type use.
- Rationale: A redundant forward declaration adds noise and misleadingly suggests an ordering or dependency constraint. Conditional compilation and incomplete-type consumers must be checked before treating adjacency as proof of redundancy.
- Scope: Adjacent forward-declaration and full-definition pairs in plugin-local IPA headers. The frozen upstream search found no exact API hit and therefore neither confirms nor refutes the historical declaration ordering.
- Applies by paths: `plugin/hcc1/include/*.h`, `plugin/hcc1/include/ipa-struct-reorg.h`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `alias_context`
- Applies by change_kinds: `interface`
- Checks:
  - Verify that the forward declaration and full definition name the same type in the same namespace and scope.
  - Inspect every token, declaration, macro, and preprocessor branch between them for a use that requires an incomplete type.
  - Check supported configurations to ensure that the full definition is not omitted or delayed while the forward declaration remains required.
  - Remove the declaration and compile representative header consumers to confirm that lookup and dependency ordering remain valid.
- Counterexamples:
  - A pointer or reference declaration between the forward declaration and definition requires the incomplete type.
  - Conditional compilation can exclude or delay the full definition in a supported configuration.
  - The declaration is part of a deliberate opaque-type or cross-header cycle boundary rather than an adjacent redundant pair.
- Taste dimensions: `minimal_declarations`, `dependency_clarity`
- Source intents: `hgcc:60174:371d95c5_3f9b3c2a`
- Related cards: `HG-EXP-A533E263EFC407B9`

## `HG-EXP-4B4118AFC649582C` - Name the component's actual pass abstraction in its banner

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor wording correction; request terminology aligned with the registered pass abstraction.`.
- Judgment: A pass implementation's top-level description should name its actual pass abstraction and scope. Reserve narrower loop terminology for comments that specifically describe loop analysis within the broader pass.
- Reviewer intent: Ensure a file-level description gives maintainers the correct initial model of the pass and uses established subsystem terminology.
- Desired quality: Accurate component documentation that distinguishes interprocedural pass scope from loop-local analysis performed inside it.
- Rationale: An overly narrow banner misclassifies the component, impairs searchability, and frames later code incorrectly. Frozen upstream source has no exact API hit for this implementation, so the card preserves the accepted documentation judgment without asserting that the pass or its original banner exists upstream today.
- Scope: Top-level banners for new or substantially introduced IPA pass implementation files, with loop-specific wording evaluated separately for local comments. Current-source verification supplies no exact implementation match.
- Applies by paths: `gcc/ipa-*.cc`, `gcc/ipa-branch-outline.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `IPA_PASS`, `SIMPLE_IPA_PASS`, `ipa_opt_pass_d`
- Applies by change_kinds: `documentation`, `new_file`
- Checks:
  - Compare the file banner with the pass type, registration, and the scope of analysis performed across functions.
  - Search neighboring pass implementations and registration metadata for the established component terminology.
  - Verify that the banner describes the whole file rather than one internal loop-analysis phase.
  - Leave narrower loop wording in place where a local comment accurately describes only loop-specific work.
- Counterexamples:
  - A file whose complete responsibility is a loop-local transformation may accurately use loop terminology at component level.
  - A local comment explaining loop-bound analysis inside an IPA pass need not repeat the pass's interprocedural classification.
  - Replacing every occurrence of loop terminology would erase accurate descriptions of internal behavior.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:59464:997f5edd_2654652c`
- Related cards: `HG-EXP-0AD4B748B12E581D`, `HG-EXP-993A34DFE5D391E7`, `HG-EXP-D879BC2C3CD84B03`, `HG-EXP-D9D529939DD87C3D`

## `HG-EXP-4B4EE6CD95C354B7` - Update source-layout comments as part of a move

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `non_blocking_nit`.
- Judgment: When code moves or is renamed, update comments that name the old integration file and verify that the replacement points to the actual expansion or ownership site.
- Reviewer intent: Preserve navigability by treating concrete filenames in comments as part of the migration surface.
- Desired quality: Documentation synchronized with the actual source layout.
- Rationale: A stale filename sends maintainers to the wrong place and makes the migration appear incomplete. The frozen upstream search found no exact API evidence for the reviewed definition file, so this card preserves only the narrow source-layout maintenance lesson.
- Scope: Comments in definition or template files that name a concrete companion source file after an implementation move or rename.
- Applies by paths: `hclog/hygon_log_template.def`, `**/*.def`
- Applies by languages: `text`
- Applies by ir: `NONE`
- Applies by keywords: `.cpp`, `.h`
- Applies by change_kinds: `documentation`, `rename`
- Checks:
  - Search the affected definition files for the old basename and other concrete source-layout references.
  - Resolve each replacement path in the reviewed tree and verify that it contains the described expansion, inclusion, or ownership site.
  - Inspect nearby comments and documentation for parallel references that should migrate with the same move.
- Counterexamples:
  - The named companion file still exists and remains the actual integration site.
  - The comment deliberately describes a stable public filename rather than an internal source location.
  - A generated comment is updated from its authoritative template rather than edited in the generated file.
- Taste dimensions: `complete_migrations`, `documentation_accuracy`
- Source intents: `hgcc:62519:60b454c2_eb98b878`
- Related cards: `HG-EXP-2B8A2C45FDED93FF`

## `HG-EXP-4B8231A8F77718B7` - Mark conservative unsupported-form fallbacks as extension points

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory documentation question; request a TODO only after proving that the rejected case is valid and intentionally unimplemented.`.
- Judgment: When a compiler analysis returns failure for valid-but-unhandled forms solely because coverage is incomplete, consider a concise TODO that identifies the support gap and extension point.
- Reviewer intent: Make incomplete analysis coverage explicit when a fallback conservatively rejects otherwise valid shapes.
- Desired quality: Future maintainers can distinguish a support gap from an invalid input or deliberately permanent exclusion.
- Rationale: An unexplained conservative failure can make incomplete coverage look like a semantic prohibition, hiding optimization opportunities or inviting unsafe broadening. Verification found no exact current-source site, and the authoritative checklist requires unsupported forms to be handled and tested but does not mandate TODO comments, so this remains an advisory question for a specifically demonstrated support gap.
- Scope: Conservative fallback branches in recursive loop or prefetch analyses that reject plausible valid tree forms solely because implementation coverage is incomplete.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-loop-prefetch.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `TODO`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Trace the fallback's callers and return semantics, then classify rejected forms as invalid, deliberately excluded, or valid but not yet implemented.
  - Construct or inspect a representative valid unhandled form and verify that the fallback is conservative rather than masking a correctness failure.
  - Search nearby comments and tests for an existing explanation; if none exists, propose a precise TODO naming the unsupported shape or missing analysis rather than a generic request for more support.
  - Confirm that adding documentation does not weaken the fallback or imply that malformed IR is valid.
- Counterexamples:
  - A fallback enforcing an IR invariant against malformed input should state or assert that invariant rather than advertise an extension TODO.
  - A permanent target, legality, or cost-model exclusion with a documented rationale is not an incomplete support gap.
  - An exhaustive impossible branch should use the appropriate invariant mechanism instead of a TODO suggesting future support.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:60706:627e3ddc_c453995b`
- Related cards: `HG-EXP-6D49A16B1CACB073`, `HG-EXP-81E95C2B815FECDF`, `HG-EXP-89D1EC9EA913EA2F`

## `HG-EXP-4B831280FCA09449` - Name associative containers by the relationship they store

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory readability recommendation; request a rename only when the mapping's meaning is otherwise costly to recover.`.
- Judgment: Give a nontrivial local associative container a role-specific name when its key-to-value relationship is central to the algorithm and is not obvious from a tiny scope.
- Reviewer intent: Surface a container's key-to-value invariant at use sites so reviewers can reason about alias aggregation without reconstructing its role from later operations.
- Desired quality: Locally understandable analysis code whose central data structures communicate their domain meaning.
- Rationale: A generic container name forces readers to reconstruct a central aggregation invariant repeatedly and can hide accidental key/value misuse. Frozen-source verification found no exact API hit, so this lesson is limited to the evidenced local-container shape rather than a claim about current upstream code.
- Scope: Nontrivial local associative containers in loop and dependence-analysis code where a stable domain relationship drives later operations.
- Applies by paths: `gcc/tree-loop-tile.cc`, `gcc/tree-loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `map`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Identify the semantic role of the container's keys and values from its declaration, insertions, lookups, and consumers.
  - Count how far a reviewer must read from each use to recover that relationship; request a role-specific name when the relationship must repeatedly be inferred.
  - Compare the proposed name with surrounding identifiers and verify that it distinguishes this mapping from other maps in the same routine.
- Counterexamples:
  - A map declared and completely consumed in a few adjacent statements may already have an unmistakable role from its types and operations.
  - A deliberately generic adapter with no stable domain-specific key-to-value relationship does not benefit from a fabricated domain name.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:63074:3ebd62af_d72811ef`
- Related cards: `HG-EXP-0D114CF31F562CB5`

## `HG-EXP-4B92C7B84CA58E93` - Correct meaning-bearing prose errors in edited comments

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Explicitly advisory, low-priority wording cleanup.`.
- Judgment: Correct spelling errors in newly added or edited comments when they impair the description of control flow or technical terms, while leaving identifiers and runtime behavior unchanged.
- Reviewer intent: Check newly added or edited explanatory comments for prose errors that obscure control-flow or domain terminology, correcting only the comment when behavior is already right.
- Desired quality: Accurate, searchable developer-facing comments that clearly describe the adjacent implementation.
- Rationale: Misspelled technical words make explanations harder to understand and search and reduce confidence in the comment's accuracy. The current-source record is only a no-exact-API result and cannot verify a prose correction or prove that current upstream code has the issue.
- Scope: New or edited explanatory prose beside branch logic in IPA C++ implementation files; not identifiers, quoted code, or runtime behavior.
- Applies by paths: `**/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `record`, `handle`
- Applies by change_kinds: `implementation`
- Checks:
  - Extract the added or edited comment text and run the repository's configured spelling check when available; otherwise inspect each prose token against nearby terminology and identifiers.
  - Compare the corrected comment with the adjacent condition and branches to confirm it still names the excluded type or path accurately.
  - For a wording-only nit, verify that the resulting diff changes comment text only and does not rename identifiers or alter executable code.
- Counterexamples:
  - Identifier spellings, quoted API names, and intentional domain abbreviations should not be changed merely because a general dictionary rejects them.
  - A subjective wording preference that does not affect meaning or searchability does not carry the same justification as a misspelled technical term.
- Taste dimensions: `comment_accuracy`, `focused_patches`
- Source intents: `hgcc-plugin:63210:b5aefe59_d4035a56`
- Related cards: `HG-EXP-35F7872291B44396`, `HG-EXP-3EC745D092292115`, `HG-EXP-3EE6AF865CB242E0`

## `HG-EXP-4BFBB3BAF5363D7D` - State the semantic contract of multi-predicate classifier helpers

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory documentation recommendation, not a requirement to comment every helper or supply an example when the contract is already clear.`.
- Judgment: When a classifier's purpose is encoded across several signature and body predicates, give it a function-level comment describing the semantic class it accepts; branch comments alone are insufficient, while trivial predicates need no redundant narrative.
- Reviewer intent: Make a non-obvious heuristic's accepted function class discoverable without forcing readers to reconstruct it from scattered predicates.
- Desired quality: Classifier helpers expose a stable function-level semantic contract that remains checkable against all acceptance and rejection paths.
- Rationale: Without an aggregate contract, later edits can accidentally broaden or narrow the accepted class while each local branch still looks plausible. GCC review guidance expects heuristics to have evidence, but the no-hit current-source record does not verify this helper or establish a universal comment rule.
- Scope: Non-obvious plugin IPA classifier or filter helpers whose contract is distributed across multiple signature and body tests.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `filter_func1`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Enumerate every accepting and rejecting return path and summarize the common semantic class they implement.
  - Compare that summary with the function-level comment and flag omitted eligibility dimensions or promises contradicted by a branch.
  - Add one representative motivating example only if the semantic contract remains ambiguous without it; do not substitute an example for the contract.
- Counterexamples:
  - A one-condition predicate whose name and implementation fully state its purpose does not need a function comment.
  - A comment that lists each if-statement mechanically without explaining the accepted function class does not satisfy the concern.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:64289:31e5fd06_fba31e82`
- Related cards: `HG-EXP-0536E42A85AE5841`, `HG-EXP-FC1067F9CA074FF4`

## `HG-EXP-4CE85E5D0A811177` - Make encoded CFG traversal state locally explicit

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Direct maintainability request; require accurate local documentation or an equivalently self-describing type for the matched encoded traversal state.`.
- Judgment: When an integer-valued per-block container controls traversal eligibility, document near its declaration or use what a missing entry, zero, nonzero, and every additionally distinguished value mean, unless the encoding is already explicit in its type and names.
- Reviewer intent: Keep traversal eligibility semantics recoverable so later maintenance cannot silently change reachability behavior.
- Desired quality: Self-explanatory CFG-walker state whose keys, values, missing-state behavior, and control-flow effects are locally documented.
- Rationale: A primitive numeric representation hides a control-flow invariant; misunderstanding its states can incorrectly admit or suppress successor traversal and alter analysis reachability.
- Scope: Unsigned or integer-valued per-basic-block state introduced in C++ CFG or loop walkers where missing and numeric values gate predecessor or successor traversal; excludes self-describing typed state and non-control-flow caches.
- Applies by paths: `plugin/hcc1/ipa-*.cc`, `plugin/hcc1/ipa-alias-walker.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`
- Applies by keywords: `bb_cond`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Enumerate every write and read of the container and build a table mapping absence and each observed value class to the branch or traversal effect it causes.
  - Compare that table with the nearby declaration, names, types, and comments; flag every behavior that a reader cannot recover locally.
  - Add or correct a nearby comment, enum, or typed wrapper so the documented encoding matches all current branches.
  - When the patch changes the encoding or traversal logic, run focused cases covering absent, blocked, permitted, and any additional represented states.
- Counterexamples:
  - A map to a well-named boolean or enum whose type and enumerators fully expose the state semantics.
  - A basic-block variable whose type and immediate CFG construction make its role evident and which does not encode numeric traversal state.
  - A cache whose values do not affect reachability or successor eligibility.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:60121:cb17c460_78e1231d`
- Related cards: `HG-EXP-3B1A309760EC160A`, `HG-EXP-DDD969637D53E9F4`

## `HG-EXP-4CEB71F0EE764CB9` - Use one name for one control across cooperating scripts

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory naming cleanup expected when the controls are semantically identical; no rename is required when their roles differ.`.
- Judgment: When cooperating scripts define, forward, or consume the same configuration selector, align their identifier vocabulary; retain different names only when their semantics differ.
- Reviewer intent: Expose a shared build-selection concept with consistent vocabulary so maintainers do not infer a semantic distinction that the scripts do not implement.
- Desired quality: Clear and consistent build configuration across cooperating scripts, with distinct names reserved for genuinely distinct controls.
- Rationale: Different names for one cross-script control create translation work and can cause configuration mistakes, while mechanically unifying genuinely different branch and target concepts would obscure real distinctions. The frozen upstream search found no exact match for these project-specific controls, so their current equivalence must be established from the changed scripts.
- Scope: A cooperating shell-build-script set in which one selector is defined, forwarded, or consumed under multiple names.
- Applies by paths: `build-script/build-setup.sh`, `build-script/*.sh`
- Applies by languages: `shell`
- Applies by ir: `CONFIGURE`
- Applies by keywords: `build_branch`, `plugin_target`
- Applies by change_kinds: `build`, `interface`, `option`, `rename`, `script`
- Checks:
  - Trace each selector from its input through assignments, forwarded arguments, and consuming conditionals in every cooperating script.
  - Compare accepted values, defaults, and resulting build action; if they match, choose the established term and rename all producers and consumers consistently.
  - Search for stale uses of the old identifier, run the scripts' syntax checker, and exercise representative selector values after the rename.
- Counterexamples:
  - One variable selects a source branch while another independently selects a plugin build target; similar values do not make their semantics identical.
  - A compatibility boundary must preserve an external variable name while an internal canonical name is used with an explicit mapping.
- Taste dimensions: `local_consistency`, `complete_migrations`, `deterministic_configuration`
- Source intents: `hgcc:63096:3b3611da_175df270`
- Related cards: `HG-EXP-FA4FB8332A5D7B1F`

## `HG-EXP-4CF79E9A3D26C190` - Extract Cohesive Phases from Large Pass Drivers

- Lifecycle: `active`; kind: `taste`; generality: `subsystem`; enforcement: `Advisory readability refactor, contingent on preserving dependency and lifetime semantics.`.
- Judgment: In a large pass driver, extract a capture lambda when it implements a coherent multi-statement phase whose name and dependencies can be expressed as an ordinary helper; keep short behavior that is genuinely local inline.
- Reviewer intent: Keep phase drivers readable by moving coherent multi-statement local operations behind descriptive helpers when captures can become explicit inputs.
- Desired quality: Readable phase orchestration and independently discoverable cohesive operations.
- Rationale: Embedding substantial phase operations and capture details inside an already large driver hides its high-level order and makes the operations harder to find independently. Current pass documentation confirms that \`execute\` is a lifecycle phase, but the frozen source search found no exact helpers and the available material does not mandate extraction. This therefore remains an advisory subsystem taste judgment rather than a correctness rule.
- Scope: Nontrivial capture lambdas implementing coherent phases inside large C++ pass drivers; excludes short callbacks whose behavior and dependencies are genuinely local.
- Applies by paths: `hcc1/**/*struct*reorg*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `execute`, `common_precheck`, `validate_copyout`
- Applies by change_kinds: `implementation`
- Checks:
  - List each lambda capture and determine whether every dependency can be represented as an explicit parameter or owning object state.
  - Verify that the body performs one coherent operation that can receive a descriptive helper name.
  - Compare the driver's top-level phase sequence before and after a proposed extraction and confirm that the extraction makes that sequence easier to scan.
  - Build and run relevant tests after extraction, checking that evaluation order, capture lifetime, mutation, and early-exit behavior remain unchanged.
- Counterexamples:
  - A short one-use lambda passed directly to a local algorithm is clearer at the call site than as a distant helper.
  - Extraction would require a sprawling parameter list that exposes no coherent operation and makes dependencies harder to understand.
- Taste dimensions: `phase_orchestration_readability`, `cohesive_extraction`
- Source intents: `hgcc-plugin:63210:7c8abc4b_c8f690e8`
- Related cards: `HG-EXP-D9A70CB6BD2B8814`

## `HG-EXP-4D4476CD03A76525` - Explain non-obvious compiler-pass state

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required: explain non-self-evident aggregate and member semantics; do not require redundant comments for declarations that are already clear`.
- Judgment: When a compiler pass introduces custom state aggregates, document each aggregate's role and explain members whose domain meaning, units, sentinel values, or relationships are not evident from their names and types; omit comments that merely restate clear declarations.
- Reviewer intent: Prevent maintainers from misusing custom pass state by making aggregate roles and member semantics discoverable at their declarations.
- Desired quality: A self-explanatory pass data model with concise comments for domain knowledge that names and types do not convey.
- Rationale: Generic values, counters, bounds, and flags can be populated or consumed incorrectly when their relationships are discoverable only by reverse-engineering use sites. Targeted semantic comments preserve the data model, whereas redundant comments obscure it. The frozen upstream snapshot produced no exact counterpart, so this remains a narrow plugin-pass lesson rather than a claim about current GCC practice.
- Scope: New or materially changed custom state aggregates in a C++ IPA plugin pass, limited to declarations whose domain semantics are not evident locally.
- Applies by paths: `plugin/hcc1/ipa-lu-data-layout.cc`, `plugin/hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `struct`
- Applies by change_kinds: `documentation`, `implementation`, `interface`
- Checks:
  - For every new or materially changed custom aggregate, trace each member's writes and reads and determine whether its role is evident at the declaration.
  - Verify that the aggregate-level comment states what the structure models and where it participates in the pass.
  - For each non-obvious member, verify that a comment or improved name captures its semantic role, units, sentinel meaning, or relationship to other members.
  - Compare every retained comment with all population and consumption sites and reject comments that merely repeat the declaration or have become stale.
- Counterexamples:
  - A short-lived aggregate whose type name, member names, and surrounding API make every role unambiguous without additional comments.
  - An established shared type whose semantics are already documented at its canonical declaration and are unchanged by the patch.
- Taste dimensions: `explicit_invariants`, `documentation_signal_to_noise`
- Source intents: `hgcc:60135:ebfb033e_0b0b0ffe`
- Related cards: `HG-EXP-19F9E2E4C644B176`, `HG-EXP-469E71BBAB0B425E`, `HG-EXP-6A1735D9F146340B`, `HG-EXP-7EF87F5629AC1575`, `HG-EXP-805D7564CA8DF847`, `HG-EXP-8D824A1E4E7A7BF7`, `HG-EXP-CA6EC8BD5D3A3934`, `HG-EXP-CC86B53A45383373`, `HG-EXP-EAA8F8574D726D5E`

## `HG-EXP-4D6A2F882A4B16D9` - Use current feature terminology in developer text

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor, non-blocking terminology suggestion accepted for action historically but not verified in current source.`.
- Judgment: Use the current generalized feature label consistently in modified developer comments and dump text, retaining a legacy label only for a compatibility surface or an explicit historical contrast.
- Reviewer intent: Keep comments and diagnostic output searchable and semantically aligned after a vectorizer feature is generalized and renamed.
- Desired quality: Accurate, consistent, and searchable feature terminology in developer-facing text.
- Rationale: A stale narrow label fragments searches, confuses dump interpretation, and suggests semantics that the generalized feature may no longer have. The frozen current-source search found no exact candidate API, so it confirms neither the legacy nor preferred token in current upstream GCC; this remains a narrow terminology taste rather than proof that either spelling is globally required.
- Scope: Modified comments and diagnostic strings referring to generalized isomorphic-branch SLP within GCC vectorizer implementation sources.
- Applies by paths: `gcc/tree-vect*.cc`, `gcc/tree-vect-data-refs.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `LOOP`, `SSA`
- Applies by keywords: `meloopslp`, `ibslp`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Search added and modified comments and diagnostic strings for both the legacy and proposed feature tokens.
  - For each occurrence, determine whether it describes the generalized isomorphic-branch feature, a narrower multi-exit-loop case, or historical behavior.
  - Replace stale internal terminology only where the generalized meaning is intended, then update affected dump expectations or documentation in the same patch.
  - Check whether any occurrence is an externally consumed option, dump flag, or compatibility token before renaming it.
  - Repeat the token search after edits to ensure modified developer text does not mix labels unintentionally.
- Counterexamples:
  - A stable command-line option, dump flag, or externally consumed token retains its legacy spelling for compatibility or gains an explicit alias.
  - A historical comment intentionally contrasts the old feature with the generalized feature, making both labels meaningful.
  - A diagnostic describes a genuinely multi-exit-loop-only subcase rather than the generalized capability.
- Taste dimensions: `diagnostic_precision`, `local_consistency`, `focused_patches`
- Source intents: `hgcc:60290:b84e39a1_741ee0aa`
- Related cards: `HG-EXP-3EC745D092292115`, `HG-EXP-F6B68A3DB73D6582`

## `HG-EXP-4D802A4DA09266DA` - Prove SSA Definition Presence Before Inspection

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory review question; require a guard or a concrete non-null invariant before approval when downstream access would otherwise be unsafe.`.
- Judgment: Before inspecting or dereferencing an SSA definition, establish whether an absent definition can reach the code. Add an explicit short-circuit when absence is not excluded by a local, documented invariant.
- Reviewer intent: Make SSA definition-chain traversal safe without weakening documented IR invariants through reflexive guards.
- Desired quality: Null-safe and invariant-aware traversal of SSA definition chains.
- Rationale: A walker that immediately classifies a missing defining statement can depend accidentally on another API's null tolerance and can expose later right-hand-side access to an invalid pointer. Current source contains both unguarded definition queries and a chain walk that explicitly tests the statement before classification and again after traversal, so the available evidence demonstrates context-dependent practice rather than a universal nullability rule.
- Scope: SSA definition-chain walkers in GIMPLE loop-pass implementation files that classify or access a defining statement immediately after querying it.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-group-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `SSA_NAME_DEF_STMT`, `gimple_code`, `gimple_assign_single_p`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every SSA-name shape that can reach the walker, including default definitions and names produced outside the expected assignment chain, and state whether each yields a usable statement.
  - Verify that every statement classifier, cast, and right-hand-side accessor is dominated by both a presence check and the expected-form check unless a stronger local invariant is documented.
  - Run a focused checking test with the least constrained reachable SSA definition and enable SSA verification to expose an invalid traversal assumption.
- Counterexamples:
  - The surrounding construction guarantees a non-null defining statement and that precondition is asserted or documented immediately before the walk.
  - The pointer is passed only to an API with a documented null-safe contract and no subsequent operation dereferences or extracts operands from it.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:59470:6ce384cd_467604e2`
- Related cards: `HG-EXP-39FFC08AF0FA2122`, `HG-EXP-53EC44B903EE8E2E`, `HG-EXP-900FFED397435D63`, `HG-EXP-B3E68FD6E296CC47`

## `HG-EXP-4D816F3ECFDCE1FC` - Explain semantic exact-count gates

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `advisory: request an explanation only when the threshold-to-event mapping is not locally evident.`.
- Judgment: When an eligibility filter accepts one exact observation count because that count represents a particular combination of permitted uses, make the mapping from observations to the accepted combination locally explicit.
- Reviewer intent: Protect non-obvious eligibility invariants from maintenance changes made under the mistaken assumption that an exact count is arbitrary.
- Desired quality: Locally auditable filtering logic whose numeric threshold is tied explicitly to the permitted use combination.
- Rationale: An unexplained exact count hides which events increment it and why neighboring counts are unsafe, so later changes can admit forbidden uses or reject the intended case. The frozen upstream evidence only shows unrelated FIELD_DECL uses and does not verify the count-based plugin rule, so this lesson remains confined to the same filter shape.
- Scope: Count-based FIELD_DECL eligibility logic in a tree or GIMPLE alias analysis where a qualifying call use and a permitted constant-copy use produce a fixed accepted total; ordinary self-explanatory counters are outside scope.
- Applies by paths: `plugin/hcc1/tree-reference-argument-promotion.cc`, `plugin/**/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `FIELD_DECL`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Locate every write to the count and label the semantic event represented by each increment.
  - Enumerate accepted and rejected control-flow paths and verify that the equality value corresponds exactly to the permitted event combination.
  - Check for a nearby named constant, predicate, or comment explaining both the accepted total and why other totals reject the candidate.
  - Inspect or add positive and negative tests covering the permitted combination and at least one missing or additional observation.
- Counterexamples:
  - A conventional loop bound or container size whose meaning is evident from the immediately surrounding expression does not require a special invariant comment.
  - A named constant with an adjacent explanation and boundary tests already makes the count-to-semantics mapping explicit.
  - A tunable profitability threshold governed by an existing parameter or cost model should be reviewed under that mechanism rather than documented as a fixed legality invariant.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:59504:1785b0b0_16b2518f`
- Related cards: `HG-EXP-27EA0233EA820886`, `HG-EXP-2DDA9991D1F18688`, `HG-EXP-CF7308752BA0FEB5`, `HG-EXP-EFA01D52F9F4B7CA`, `HG-EXP-FF7948E229ED3F25`

## `HG-EXP-4DD1B323104E8B24` - Enclose Dependency Includes in Ordinary Header Guards

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Convention-level suggestion; request reordering for ordinary guarded headers, but first exclude intentionally repeatable files and complete alternative guarding schemes.`.
- Judgment: In an ordinary macro-guarded header, open the header's own guard before dependency includes so the guard encloses all of its contents.
- Reviewer intent: Keep an ordinary macro-guarded header structurally self-contained under its declared guard.
- Desired quality: Conventional and consistently guarded header structure.
- Rationale: An include placed before the guard is revisited whenever the header is included and makes repeat behavior depend on the dependency's separate guarding. That is often harmless but structurally inconsistent and can add unnecessary preprocessing. The frozen upstream snapshot has no exact candidate API hit, and the available authoritative evidence provides only general coding guidance, so this remains a narrow convention rather than proof of a GCC-wide invariant.
- Scope: Ordinary macro-guarded C++ loop-pass headers when dependency includes are added or reordered near the opening guard.
- Applies by paths: `gcc/tree-loop-*.h`, `gcc/tree-loop-group-tile.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `ifndef`, `define`, `include`
- Applies by change_kinds: `implementation`, `interface`, `new_file`
- Checks:
  - Inspect the first non-comment directives and verify that the matching ifndef and define precede dependency includes and declarations.
  - Follow the guard to its closing endif and confirm that all ordinary header contents, including newly added includes, lie within the guarded region.
  - Preprocess a minimal translation unit that includes the header twice and confirm that dependencies and declarations are not reprocessed through this header.
  - Determine whether the file is intentionally repeatable or uses another complete guarding mechanism before requesting macro-guard reordering.
- Counterexamples:
  - An intentionally repeatable definition header is designed for multiple inclusion under different macro environments.
  - A source file is not a macro-guarded header and therefore has no guard-placement requirement.
  - A header uses an accepted complete alternative such as pragma once and does not also claim that a macro guard encloses its contents.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:59470:996bdbf5_5d33bfb0`

## `HG-EXP-4F2C9F0DC174AB7A` - Make a cached loop bound authoritative or remove it

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory cleanup; request a consistent snapshot or its removal when mutation analysis proves the extent stable, and escalate only when inconsistent bound semantics expose an actual traversal defect.`.
- Judgment: When a collection length is captured immediately before indexed traversal, use that snapshot consistently if the collection is not resized, or remove it; re-read the live length only when mutation makes the current extent intentionally relevant.
- Reviewer intent: Use one unambiguous source for an indexed loop's extent while making any deliberate distinction between a captured and live length explicit.
- Desired quality: Readable indexed traversal with a deliberate bound model and no redundant snapshot state.
- Rationale: Using both cached and live expressions for the same unchanged extent adds noise and obscures why the snapshot exists. If mutation occurs, the two forms have different traversal semantics, so the choice must be explicit and safe. Current-source verification found no exact API hit and does not establish a current occurrence or mutation model.
- Scope: Forward indexed C++ loops over vector-like collections that cache a length immediately before traversal.
- Applies by paths: `hcc1/*.cc`, `hcc1/ipa-branch-reorder.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `length`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the loop body and reachable callees for every operation that can resize the collection or alter its traversal structure.
  - List every value use of the captured length and determine whether it represents a stable pre-loop extent, serves only type deduction, or has a separate purpose such as allocation, diagnostics, or comparison with later state.
  - If no mutation occurs, use the snapshot consistently as the loop bound or remove it when it has no other value use.
  - If mutation occurs, confirm that a live bound is intentional and prove that changing length cannot cause skipped or repeated elements, nontermination, or invalid indexed access.
  - Build and run tests covering empty, single-element, and multi-element collections after choosing one bound representation consistent with the mutation analysis.
- Counterexamples:
  - A worklist loop that intentionally processes elements appended during traversal may need to re-read the live length.
  - A cached length used for allocation, diagnostics, or comparison with a later state is not redundant merely because the loop uses a live bound.
  - A snapshot may intentionally preserve the pre-mutation extent for another documented value-level use while the loop separately follows a live bound.
- Taste dimensions: `explicit_invariants`, `local_consistency`, `redundancy_avoidance`
- Source intents: `hgcc-plugin:63087:2abe019a_c96212e9`, `hgcc-plugin:63087:38bda281_337b1d5f`
- Related cards: `HG-EXP-5B5F4D941E5A5E0A`, `HG-EXP-778EA28B58D5D003`, `HG-EXP-9CE719FF1CCE6B52`, `HG-EXP-AF741C21FAE1336A`, `HG-EXP-CEF05CCCFDF19807`, `HG-EXP-F1CBCF30494F26E4`, `HG-EXP-F859C68301A8572B`

## `HG-EXP-50651061E6150F1C` - State the contract of destructive recursive CFG helpers

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Documentation and clarity nit; request an explicit contract without alleging that the transformation algorithm is incorrect.`.
- Judgment: Give a nontrivial recursive CFG-mutating helper a function-level contract that explains traversal direction, termination, required graph shape, and destructive effects, including the meaning of any opaque control flag. Its name should distinguish pruning or mutation from read-only traversal.
- Reviewer intent: Expose enough of a recursive CFG mutation helper's traversal and destructive behavior for callers to use it safely.
- Desired quality: Understandable control-flow transformations with explicit direction, stopping conditions, preconditions, and mutation effects.
- Rationale: A signature containing graph objects and a Boolean does not reveal which path is followed or which statements and conditions are rewritten. Missing contracts make later misuse likely even when the implementation is correct. No exact helper API was found in frozen upstream source, so this card does not assert that the historical helper or interface exists there today.
- Scope: Nontrivial recursive helpers inside IPA loop transformations that mutate GIMPLE or CFG state. The no-exact-hit record limits the lesson to analogous patch shapes rather than a claim about a current upstream symbol.
- Applies by paths: `gcc/ipa-*.cc`, `gcc/ipa-branch-outline.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `LOOP`, `IPA`
- Applies by keywords: `basic_block`, `edge`, `gimple_cond`
- Applies by change_kinds: `documentation`, `implementation`, `interface`, `rename`
- Checks:
  - Trace every recursive branch and return to identify traversal direction and stopping conditions.
  - List each statement, condition, edge, or block mutation performed by the helper and compare that list with its function comment.
  - Map every Boolean argument value at call sites to the documented behavior; flag calls whose meaning still requires reading the implementation.
  - Check that the helper name communicates mutation or pruning rather than suggesting a read-only walk.
- Counterexamples:
  - A trivial one-line wrapper whose complete behavior is evident from its name and typed parameters does not need a narrative comment.
  - A read-only CFG traversal should not be documented as destructive merely because it accepts edges or basic blocks.
  - Documentation alone is insufficient if different Boolean values still have indistinguishable or contradictory contracts.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59464:8801053a_f3ac37e2`
- Related cards: `HG-EXP-328C9C2388FD476F`, `HG-EXP-3B1A309760EC160A`, `HG-EXP-3F8FA3457B2714D7`, `HG-EXP-61AF0DC9543C302C`, `HG-EXP-7D06CA33724397A4`, `HG-EXP-993A34DFE5D391E7`, `HG-EXP-B9D807FB60BD4D48`, `HG-EXP-C399A7A44AE36B9F`

## `HG-EXP-509FE064144DB5AC` - Explain intentionally unsupported MEM_REF offsets

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Conditional documentation request; it does not require implementing support for nonzero offsets.`.
- Judgment: If a matcher intentionally accepts only MEM_REF nodes whose offset operand is zero, document that restriction beside the predicate and explain that nonzero offsets are outside the supported address shape; do not imply general MEM_REF support.
- Reviewer intent: Expose an intentional recognizer boundary so unsupported address forms are not mistaken for accidental omissions or general support.
- Desired quality: An explicit matcher contract describing which address forms are accepted and why narrower handling is deliberate.
- Rationale: An offset participates in the represented memory address. Leaving a zero-offset condition unexplained can make deliberate narrowness look accidental and can mislead maintainers about which references the matcher recognizes.
- Scope: Narrow GIMPLE or tree matchers that test MEM_REF offset shape. Current hits establish that MEM_REF is used upstream, but they do not verify the historical recognizer, its zero-offset restriction, or its final documentation.
- Applies by paths: `plugin/hcc1/ipa_ifcombine.cc`, `plugin/hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`
- Applies by keywords: `MEM_REF`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Inspect the matcher predicate and record the accepted tree code and every condition imposed on its offset operand.
  - Trace preceding normalization, assertions, and callers to determine whether an already-documented invariant guarantees a zero offset.
  - Construct or locate zero-offset and nonzero-offset cases, then confirm that the supported form is recognized and the unsupported form is rejected safely rather than transformed incorrectly.
  - Check that the adjacent comment names the restriction without claiming that all MEM_REF forms or all array accesses are handled.
- Counterexamples:
  - The matcher correctly incorporates nonzero offsets into its address calculation and tests exercise that behavior.
  - An adjacent documented invariant or assertion already proves that the operand is always zero before the matcher runs.
- Taste dimensions: `explicit_invariants`, `documentation_precision`, `boundary_visibility`
- Source intents: `hgcc:60493:fd0f0da3_4c1a750e`
- Related cards: `HG-EXP-00C683F597466A05`, `HG-EXP-0751705CEB5A175A`, `HG-EXP-635DF7A3F553070D`, `HG-EXP-72C495D9B15D3256`, `HG-EXP-CD82A37C1D7D5BFD`, `HG-EXP-CFEC35269DD53A92`, `HG-EXP-D879BC2C3CD84B03`

## `HG-EXP-50EC2E634B1A8913` - Separate nontrivial GIMPLE construction from insertion

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking readability nit limited to materially nested construction; it is not a mandate to name every builder result.`.
- Judgment: At a nontrivial nested GIMPLE insertion site, bind the constructed statement to a named gimple value before insertion so statement creation and CFG mutation can be reviewed separately.
- Reviewer intent: Keep generated IR statements independently legible and inspectable from the CFG mutation that inserts them.
- Desired quality: Readable GIMPLE-building code with distinct construction and insertion steps where nesting would otherwise hide the generated operation.
- Rationale: Naming a nontrivial constructed statement exposes the operation, reduces nesting, and gives later changes or debugging a stable inspection point without intending to alter generated IR. No exact current-source site was verified, so this remains a narrow readability preference rather than a universal construction rule.
- Scope: GCC-plugin code that passes a nontrivially constructed GIMPLE statement directly to an insertion helper.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `CFG`
- Applies by keywords: `gimple`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate insertion calls whose statement argument contains a nested builder, multiple operands, or another nontrivial call, and determine whether the generated operation is difficult to identify at a glance.
  - Compare the statement code, operands, insertion iterator, and before-or-after position before and after introducing a named intermediate.
  - Inspect the resulting GIMPLE dump or checking-build output to confirm that the readability refactor did not change the generated statement sequence or CFG.
- Counterexamples:
  - Do not introduce a temporary for a trivial builder expression whose operation and insertion point are already immediately clear.
  - Do not separate construction if doing so changes evaluation order, ownership, iterator validity, or the statement that is actually inserted.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63281:34bfeea5_32008176`
- Related cards: `HG-EXP-CBB8A4C08AC90089`, `HG-EXP-F28A41A3454A0DA0`

## `HG-EXP-5112FE2BC65037FE` - State the full predicate of opaque matcher helpers

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Minor but direct documentation request for helpers whose contract cannot be recovered from their name alone.`.
- Judgment: When a nontrivial matcher name does not convey its complete predicate, add an overview contract stating what qualifies, which prerequisite relationships are checked, and what domain-specific terms mean. Do not narrate the body line by line.
- Reviewer intent: Expose a nontrivial matcher's complete decision boundary so callers and maintainers can understand why a candidate qualifies.
- Desired quality: Readable loop-matching code with an explicit, stable helper contract.
- Rationale: A matcher assembled from exit, induction-bound, and carried-value analyses has a broader contract than an opaque name reveals. Without an overview, readers must reconstruct all return paths and may misuse the helper or weaken an unstated prerequisite.
- Scope: Nontrivial loop-matcher helpers with opaque names and several prerequisite analyses. It does not impose comments on self-evident wrappers. The reported added comment is absent from the supplied context, and no exact current upstream implementation match was found.
- Applies by paths: `hcc1/tree-*precunroll.cc`, `hcc1/tree-small-loop-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `rely_matches`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Enumerate the helper's success and failure return paths and write its true condition as a conjunction of observable prerequisites.
  - Inspect callers and record the assumptions they make about loop exits, induction-variable bounds, and carried-variable relationships.
  - Compare the proposed comment with the enumerated predicate, ensuring it defines ambiguous terminology and does not promise checks absent from the body.
  - Exercise positive and negative loop cases that independently vary the documented prerequisites and confirm the helper's result matches the contract.
- Counterexamples:
  - A trivial wrapper whose name and single predicate fully reveal its behavior does not benefit from a separate overview comment.
  - A comment that merely lists calls in execution order still leaves the match condition and domain terminology unexplained.
- Taste dimensions: `explicit_invariants`, `documentation_fidelity`
- Source intents: `hgcc-plugin:63219:229c796b_233adf8c`
- Related cards: `HG-EXP-5135011A90F40FF6`, `HG-EXP-9E9126A108D0B23A`, `HG-EXP-BB7C977DF73722C0`, `HG-EXP-FB833211492850AC`

## `HG-EXP-5135011A90F40FF6` - Remove comments whose supporting analysis disappeared

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Conditional cleanup: require the documentation change only after confirming that the behavior it describes was removed.`.
- Judgment: When a predicate or analysis is removed, delete or rewrite the comment written to explain it. Preserve any portion that still documents a retained analysis or invariant.
- Reviewer intent: Keep explanations synchronized with implemented analysis so comments neither imply deleted validation nor obscure the logic that remains.
- Desired quality: Accurate, concise documentation that describes only current behavior and retained non-obvious invariants.
- Rationale: An implementation-specific diagram or rationale can become actively misleading after its corresponding check disappears, causing readers to infer stronger validation than the helper performs and increasing the cost of understanding later changes.
- Scope: Comment blocks coupled to a removed reduction-specific predicate in a nontrivial compiler-analysis helper. Retained analyses and still-accurate overview material are outside the deletion request. The supplied historical context predates the reported cleanup, and the frozen upstream search found no exact implementation match.
- Applies by paths: `hcc1/tree-*precunroll.cc`, `hcc1/tree-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `reduction`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Identify each predicate or analysis removed by the diff, then search the surrounding comment block for terminology, diagrams, and claims tied to it.
  - Trace the retained carried-value and reduction logic and enumerate the non-obvious invariants that still require explanation.
  - Read every surviving claim against the helper's current control flow and data flow; delete or rewrite only claims no longer implemented.
  - Confirm that the resulting comment explains purpose and constraints without reconstructing an analysis that no longer runs.
- Counterexamples:
  - The comment still explains a carried-value analysis that remains in the helper, so deleting the entire block would remove useful contract information.
  - A general algorithm overview remains accurate after one subcheck is removed; only the stale sentence or diagram should change.
- Taste dimensions: `explicit_invariants`, `documentation_fidelity`, `concise_explanation`
- Source intents: `hgcc-plugin:63219:1ec2771a_9a51c6a4`
- Related cards: `HG-EXP-5112FE2BC65037FE`, `HG-EXP-65BAC7B9D6C2410A`, `HG-EXP-87B5A62AAE0C6D30`, `HG-EXP-90E9D0E310415EC1`, `HG-EXP-9E9126A108D0B23A`

## `HG-EXP-51570A85CF4D42AF` - Preserve meaningful iterator-output names

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking naming request; preserve meaning unless warning evidence or a clear local convention justifies the rename.`.
- Judgment: Keep a domain-oriented name for an iterator-macro output unless a demonstrated diagnostic or established local convention requires a different spelling; an underscore prefix is not a substitute for proving unusedness.
- Reviewer intent: Avoid diagnostic-driven renames that discard domain meaning when warning cleanliness can be established independently.
- Desired quality: Iterator output names that describe their role while remaining warning-clean.
- Rationale: A meaningful name helps readers understand the macro's outputs, whereas a warning-motivated rename can imply discard semantics that were never established. This is not a general ban on underscore names or unused annotations. The frozen source search did not locate the relevant macro or verify its current naming convention.
- Scope: Renames of iterator-macro output variables made as part of unused-warning cleanup in GCC tree implementation code.
- Applies by paths: `gcc/tree-*.cc`, `gcc/tree-vpinsr.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `ATTRIBUTE_UNUSED`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Compare the old and new names with the role assigned to that macro output and with names used for analogous outputs nearby.
  - Reproduce the warning with the meaningful name before accepting a diagnostic-driven rename.
  - Inspect the immediate file and macro API for an established discard-variable naming convention; require the rename only when that evidence applies.
- Counterexamples:
  - The output is intentionally discard-only and the surrounding code consistently uses an underscore-prefixed spelling for that role.
  - The macro contract fixes or generates the identifier spelling, leaving no meaningful local naming choice.
  - A rename that corrects a misleading domain term independently of warning suppression is a different review concern.
- Taste dimensions: `diagnostic_precision`
- Source intents: `hgcc:59959:f1a8ecaf_6f0a0bb3`
- Related cards: `HG-EXP-54EECF975ADBA9EF`, `HG-EXP-65BAC7B9D6C2410A`, `HG-EXP-F141573D5F04EBA9`

## `HG-EXP-516C850F8809C535` - Use One Name for One SSA Value

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory simplification unless duplicate names conceal an actual identity mismatch.`.
- Judgment: When a PHI edge already supplies the SSA name consumed by a rewrite, use that name directly instead of recovering its defining assignment's identical left-hand side under a second local alias.
- Reviewer intent: Remove redundant local aliases that make one SSA value appear to have multiple identities during a rewrite.
- Desired quality: Minimal, readily auditable SSA manipulation with explicit def-use identity.
- Rationale: Two names for the same SSA object add noise and suggest a distinction that the code does not have, making later def-use edits harder to audit. Frozen current source shows a latch-edge SSA name being validated and passed directly to definition lookup, but it does not establish that every recovered left-hand side is identical or that the historical redundant alias remains.
- Scope: Tree-SSA rewrites that read a loop PHI latch argument, obtain its defining statement, and introduce another local solely for the same SSA definition.
- Applies by paths: `gcc/tree-if-conv.cc`, `gcc/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`, `PHI`, `LOOP`
- Applies by keywords: `latch_def`, `PHI_ARG_DEF_FROM_EDGE`, `SSA_NAME_DEF_STMT`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the PHI edge value through SSA_NAME_DEF_STMT and compare it by identity with the defining statement's left-hand side.
  - List every use of the secondary alias and verify that substituting the original edge SSA name preserves types, versions, and statement operands.
  - Confirm that the defining form guarantees a single identical SSA left-hand side before removing the alias.
  - Inspect the resulting rewrite or SSA dump and verify that the simplification changes no def-use edge.
- Counterexamples:
  - Keep separate values when the defining statement applies a conversion, projection, normalization, or other operation that makes its result differ from the edge value under review.
  - A second name can be justified when it denotes a genuinely distinct semantic role or remains stable while the original reference is intentionally advanced or replaced.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:62770:b4d74782_0d356cd4`
- Related cards: `HG-EXP-1C5CEB5039D92D22`, `HG-EXP-39FFC08AF0FA2122`, `HG-EXP-46BC35A3B0867AD7`

## `HG-EXP-517656659B831870` - Name boolean analysis helpers for the role they classify

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory naming recommendation; require a rename only when declarations and call sites remain materially ambiguous after reading them in context.`.
- Judgment: Name a boolean escape-analysis helper for the classification it reports so its declaration and call sites do not imply prediction or mutation when it only queries a return-value role.
- Reviewer intent: Let declarations and call sites communicate whether an escape-analysis helper classifies a return-value role rather than predicting future behavior or mutating a return statement.
- Desired quality: Domain-specific boolean names that are unambiguous without reading the helper implementation.
- Rationale: Ambiguous word order can make a classification query read like a forecast or an action on a statement, forcing reviewers to inspect the implementation to recover its meaning.
- Scope: Boolean helpers in struct-reorganization escape analysis that report whether a type escapes through use as a function return value.
- Applies by paths: `plugin/hcc1/**/*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `will_escape_return`, `escape_as_return`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Search for the helper's declaration, definition, and every call site, then read each use as a boolean phrase and record any competing interpretation.
  - Inspect the implementation for state mutation or statement rewriting; apply this naming lesson only if the helper is a classification query.
  - After renaming, search for the old identifier to ensure no declaration or call site remains and build the affected plugin.
- Counterexamples:
  - The helper mutates escape state, in which case an action-oriented name may be accurate.
  - The helper rewrites or removes a return statement rather than classifying a type's use as a return value.
  - The result genuinely predicts a future analysis outcome rather than describing an already established role.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc:61074:c5b27f96_80ed9c24`
- Related cards: `HG-EXP-72C495D9B15D3256`

## `HG-EXP-52A44D7D781BCE18` - Document operand symmetry when behavior branches by side

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory documentation nit`.
- Judgment: When condition-rewriting code has separate paths because an induction variable may appear on either operand, its nearby comment should state that both orientations are handled.
- Reviewer intent: Keep nearby explanations aligned with the distinct control and data cases implemented by condition-rewriting code.
- Desired quality: Local documentation that accurately conveys symmetric operand handling.
- Rationale: An operand-neutral explanation can imply a fixed condition orientation and obscure why separate branches exist. Frozen-source verification found no exact API hit, so this is a narrow documentation judgment rather than evidence that a current upstream comment is incomplete.
- Scope: Comments adjacent to loop-condition rewrites with distinct left- and right-operand handling.
- Applies by paths: `gcc/tree-ssa-loop-*.cc`, `gcc/tree-ssa-loop-manip.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `lhs`, `rhs`
- Applies by change_kinds: `documentation`
- Checks:
  - Compare the comment with the immediately following branches and enumerate which operand orientations change behavior.
  - Verify that the wording explicitly covers both orientations without claiming they are identical when the implementation treats them differently.
  - Inspect or add a focused test with swapped operands and confirm that both implemented paths remain reachable and correct.
  - Remove redundant operand detail if the code has become orientation-independent and no distinct branches remain.
- Counterexamples:
  - A comment need not restate both operands when a symmetric helper handles them identically and the orientation is obvious from the expression.
  - Mentioning both sides is unsupported when only one orientation is valid by an explicit earlier invariant.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:62594:a698c0bd_1887d70d`
- Related cards: `HG-EXP-0AD4B748B12E581D`, `HG-EXP-613CC1C445738116`, `HG-EXP-AE6F912F62C09D44`

## `HG-EXP-5382A8E0B138A1DB` - Require new internal helpers to show a live role

- Lifecycle: `conflicted`; kind: `smell`; generality: `gcc_domain`; enforcement: `Conditional cleanup requirement: demonstrate a reachable use in the reviewed revision or remove the newly added internal helper.`.
- Judgment: When a patch adds an internal helper but the reviewed revision shows no direct call, address-taking, registration, or other reachable use, require the revision to demonstrate its live integration or remove the helper.
- Reviewer intent: Retain a newly added internal helper only when the reviewed revision demonstrates a live use for it; otherwise remove it.
- Desired quality: No new internal implementation surface without a visible and verifiable behavioral role.
- Rationale: A helper with no reachable use adds implementation and maintenance surface without a demonstrated effect. The review made deletion conditional: the helper could remain if the revised analysis actually used it. The author reported such integration, but the supplied context shows the definition rather than a caller, so the report is a reason to inspect the revision, not proof of liveness. The unsuccessful upstream exact-match search proves neither use nor nonuse in the reviewed project.
- Scope: New internal C++ helper definitions in GCC or closely coupled compiler-plugin implementation changes when their live calls, registrations, or generated uses are not evident in the reviewed revision.
- Applies by paths: `gcc/*.cc`, `gcc/**/*.cc`, `hcc1/*.cc`, `hcc1/**/*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `static`
- Applies by change_kinds: `implementation`, `new_file`
- Checks:
  - Search the complete reviewed revision by symbol and account for direct calls, address-taking, callback or table registration, template instantiation, and visible generated uses.
  - Trace each candidate reference to a reachable entry path or live registration rather than relying on textual occurrence alone.
  - When a reply says a later revision integrated the helper, inspect the actual call or registration and verify that it refers to the helper.
  - If no live role is demonstrated in the reviewed revision, request removal of the newly added helper.
- Counterexamples:
  - A helper whose address is installed in a live callback or registration table has a demonstrated role without a direct call expression.
  - A visible template-instantiation or generation path can establish a real use that a simple call search misses.
  - A non-file-local helper with verified callers in another translation unit falls outside this file-local-helper smell.
- Taste dimensions: `demonstrated_purpose`, `minimal_internal_surface`, `liveness_traceability`
- Source intents: `hgcc-plugin:63331:15d0a43b_00617a8e`
- Related cards: `HG-EXP-065CA47F0A9DCF2A`, `HG-EXP-10117EF6D4A5811E`, `HG-EXP-579DF880F6E270C2`, `HG-EXP-87B5A62AAE0C6D30`
- Conflicting cards: `HG-EXP-A9181CB84A69744F`

## `HG-EXP-53EC44B903EE8E2E` - Remove only statement guards proven to be subsumed

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory, low-severity cleanup that becomes actionable only after semantic subsumption, safe ordering, identical outcomes, and absence of independent observable behavior are demonstrated.`.
- Judgment: Remove a special-case GIMPLE rejection guard only after proving that a dominating or immediately following semantic predicate rejects its entire match set, produces identical outcomes, and leaves the guard with no independent safety or observable role.
- Reviewer intent: Keep GIMPLE eligibility ownership in authoritative predicates while preserving every independent safety check and observable statement distinction.
- Desired quality: Concise GIMPLE filtering in which every guard has a distinct, demonstrable purpose and the accepted statement contract remains exact.
- Rationale: A subsumed guard adds cognitive cost, can drift from the authoritative eligibility rule, and can falsely suggest that an excluded statement category reaches the guarded path. Current evidence illustrates relevant statement codes and assignment-only access patterns but does not prove any particular guard pair redundant, so local predicate and control-flow proof remains necessary.
- Scope: Changed GIMPLE statement-filter chains in pass implementations where a dominating or immediately following semantic predicate may subsume an explicit debug, conditional, assignment-kind, or non-array rejection guard.
- Applies by paths: `gcc/tree-ssa-*-hoist.cc`, `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-tensor-hoist.cc`, `plugin/hcc1/ipa*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `ARRAY_REF`, `GIMPLE_ASSIGN`, `GIMPLE_COND`, `GIMPLE_DEBUG`, `gimple_code`, `has_array_write`, `is_gimple_assign`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate the statement kinds accepted and rejected by each predicate from their current definitions.
  - Build a truth table for the complete condition before and after simplification, including the guards' ordering and domination relationship, and verify identical accepted and rejected sets.
  - Confirm that the candidate guard neither protects an unsafe cast or accessor nor checks an independent property of admitted statements.
  - Inspect the removed branch for diagnostics, cleanup, counters, accounting, or other side effects that would make the explicit distinction observable.
  - For a semantic array-write predicate, confirm that absent left-hand sides and non-array left-hand sides are both rejected.
  - Trace every path after proposed removal and verify that the authoritative predicate executes before any operation requiring a non-debug or assignment statement.
  - Compare all reachable return values and side effects before and after removal, and inspect callers to ensure the predicate's contract does not depend on a separate guard at that call site.
  - Run affected pass tests or compare dumps containing assignments, debug statements, and conditional statements to confirm unchanged filtering behavior.
- Counterexamples:
  - Retain a guard whose predicate overlaps the set admitted by the other predicate or rejects a category that the broader predicate can accept.
  - Retain a guard that protects an unsafe cast, accessor, or operation executed before the semantic predicate.
  - An assignment-specific property check remains useful after an assignment-kind filter because it enforces an independent invariant.
  - Keep an explicit category branch that produces distinct diagnostics, cleanup, counters, or accounting.
  - A redundant-looking guard may be intentional defensive validation at an interface boundary; remove it only after establishing the stronger invariant.
  - Lack of test coverage does not prove a guard unreachable; exclusion must follow from predicate semantics and control flow.
- Taste dimensions: `explicit_invariants`, `local_consistency`, `ownership_clarity`, `reuse_existing_abstractions`, `test_oracle_quality`
- Source intents: `hgcc:59832:2d647ee8_b0624661`, `hgcc:59832:484e0295_128697a5`, `hgcc:59832:877b011a_5681cdbe`, `hgcc:60135:71114960_82102cf3`
- Related cards: `HG-EXP-0751705CEB5A175A`, `HG-EXP-10A1059D8DDC8CD5`, `HG-EXP-2AF873D82EFFBDA6`, `HG-EXP-4D802A4DA09266DA`, `HG-EXP-705EE1B207036145`, `HG-EXP-900FFED397435D63`, `HG-EXP-9AE4DD561DC28936`, `HG-EXP-B5DCCB116CEDE0B2`, `HG-EXP-B9D807FB60BD4D48`, `HG-EXP-BE9D890A38E78955`, `HG-EXP-D15BEDF2E528DC8D`

## `HG-EXP-54898A00A8E273A7` - Remove initial values overwritten before first use

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Definite cleanup when dominance and side-effect checks prove a dead write; accept either direct use or a single type-preserving initialization.`.
- Judgment: A non-volatile local initialized and then unconditionally overwritten before any read should use one type-correct initialization or the defining expression directly.
- Reviewer intent: Make the expression that actually defines a local value visible without sacrificing the intended type.
- Desired quality: Clear, type-correct data flow without dead writes or misleading initial values.
- Rationale: An initial value that cannot reach a read does not affect behavior and obscures the true source of the value. Removing it is safe only after accounting for side effects, path coverage, volatility, and conversion semantics.
- Scope: Local scalar thresholds in C++ compiler-plugin code that receive a second assignment before their first value use.
- Applies by paths: `hcc1/ipa-array-remap.cc`, `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `decltype`
- Applies by change_kinds: `implementation`
- Checks:
  - Perform a path-sensitive def-use trace from the declaration to the first read and verify that the later assignment dominates every read.
  - Inspect the original initializer for side effects, volatile access, trapping behavior, or required diagnostics.
  - Verify that the replacement's explicit type or decltype preserves conversions and range, then build and run the affected tests.
- Counterexamples:
  - The initial value is read on at least one path or its evaluation has a required side effect.
  - A separately named, correctly initialized threshold is reused and materially clarifies the later logic.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc-plugin:63087:1f2f0b1a_42eaa5e5`
- Related cards: `HG-EXP-0536E42A85AE5841`, `HG-EXP-800CF6BAFC014ABE`

## `HG-EXP-55C3517DD44E7975` - Make Profile Comments Match Their Predicates

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required editorial correction with no behavioral change`.
- Judgment: A comment labeling a block hot or cold should agree with the adjacent profile comparison; when the predicate is correct, repair the terminology as an editorial change rather than altering the threshold or behavior.
- Reviewer intent: Prevent profile-sensitive heuristics from being misread because their explanatory terminology contradicts the adjacent condition.
- Desired quality: Comments that faithfully distinguish hot and cold profile relationships without implying an unintended behavioral change.
- Rationale: A reversed or malformed profile term can make a valid condition appear nonsensical and hide why the heuristic qualifies a block. Verification found no exact current-source API hit for this lesson, so it supports only a narrow documentation review rather than a claim about current implementation text.
- Scope: Comments immediately explaining hot-versus-cold profile comparisons in target optimization heuristics.
- Applies by paths: `gcc/config/i386/i386-features.cc`, `gcc/config/*/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `hot`, `cold`
- Applies by change_kinds: `documentation`
- Checks:
  - Translate the adjacent predicate into a truth table containing relatively hot, relatively cold, and equal-frequency cases.
  - Read the comment against each truth-table row and identify any term that reverses or obscures the implemented relationship.
  - Confirm that the patch changes only comment text when the predicate and threshold are already correct.
  - Recheck nearby terminology so the repaired sentence uses hot and cold consistently with surrounding profile logic.
- Counterexamples:
  - The truth table shows that the predicate itself is inverted; editing only the comment would conceal a behavioral defect.
  - The comment intentionally distinguishes absolute frequency from relative frequency, so mechanically replacing hot with cold would change its meaning.
- Taste dimensions: `documentation_fidelity`
- Source intents: `hgcc:62082:0d3c4b9e_69f8c09e`

## `HG-EXP-568C9B772501851F` - Use symbolic boundaries for ordered enum states

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `A targeted maintainability correction with correctness value under future enum changes.`.
- Judgment: When a relational comparison uses a numeric literal solely to denote an enum-state boundary, compare against the named boundary enumerator and verify that enum ordering is an intentional contract.
- Reviewer intent: Make an ordered state transition boundary visible in domain terms and resilient to enum insertion or renumbering.
- Desired quality: Self-documenting and refactoring-safe state logic whose ordering assumptions can be reviewed directly.
- Rationale: An ordinal literal hides both the state it denotes and its dependence on enum layout. Inserting or renumbering values can silently change the condition, while a symbolic boundary preserves the intended relationship. The frozen source search found no exact current occurrence of the enumerator, so the card captures the narrow state-comparison smell without claiming a current defect.
- Scope: Ordered loop-versioning state comparisons in which a literal stands for a named semantic stage.
- Applies by paths: `gcc/tree-loop*.cc`, `gcc/tree-loop-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `VERSION_BY_UNKNOWN_ALIAS`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm from type information that the compared value is an enum state and map the literal to the intended named boundary.
  - Inspect the enum declaration and establish that relational ordering, rather than equality or flags, is part of its contract.
  - Exercise or reason through the states immediately below, equal to, and above the named boundary.
  - Search nearby state logic for other ordinal literals that encode the same boundary and check them consistently without expanding into unrelated cleanup.
- Counterexamples:
  - The threshold is genuinely numeric, such as a count, byte size, or profitability limit whose numeric value is the domain rule.
  - The value is a bitmask and the correct operation is a flag test rather than an ordered enum comparison.
  - A serialized external format intentionally requires a fixed numeric value and separately validates that representation.
- Taste dimensions: `self_documenting_logic`, `refactoring_safety`
- Source intents: `hgcc:63074:b4b661fb_f641595a`

## `HG-EXP-56ACEF0B50990A35` - Preserve canonical identity in one-to-one transformation mappings

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `Review question; require justification before introducing a shadow representation, but permit richer structures when cardinality, lifetime, or metadata requires them.`.
- Judgment: When each source object has exactly one transformed counterpart and no independent pair state is required, prefer a direct object-to-object mapping over copied field snapshots and manual comparison logic.
- Reviewer intent: Keep relationships between original and transformed data references explicit without duplicating canonical object state.
- Desired quality: A minimal data model whose identity and properties cannot drift from the framework representation.
- Rationale: Shadow copies of base, offset, initialization, or step fields obscure object correspondence and can become stale. The historical resolution does not expose the final representation, and current-source verification found no exact API match, so this remains a narrow design heuristic rather than proof that one container shape is universally required.
- Scope: Loop-transformation data models with a demonstrably one-to-one original-to-transformed reference relationship.
- Applies by paths: `hcc1/tree-loop-*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `data_reference`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Derive the relationship cardinality from all creation and update sites and confirm whether each original can have zero, one, or multiple counterparts.
  - Inventory every copied field and identify any information that cannot be obtained from the canonical objects or their accessors.
  - Trace lookup and comparison sites to detect manual structural equality, stale snapshots, or loss of canonical identity.
  - Verify that replacing snapshots with object references preserves lifetime and ownership constraints.
- Counterexamples:
  - One original can produce multiple transformed references, requiring a one-to-many collection.
  - The pair carries independently evolving metadata that is not derivable from either canonical object.
  - Canonical objects do not outlive the mapping, so retaining references would create dangling state.
- Taste dimensions: `canonical_representation`, `minimal_data_models`
- Source intents: `hgcc-plugin:63331:9b9c209d_ccedc654`

## `HG-EXP-574977837BA1E2E5` - Preserve order when simplifying block-entry insertion

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory design challenge; accept explicit special handling when its statement-ordering purpose is demonstrated.`.
- Judgment: When several otherwise equivalent generated GIMPLE statements are inserted at one block-entry cursor, consider a label-aware common anchor, but do not remove first-versus-subsequent insertion logic if repeated insertion at that anchor would reverse an intentionally preserved order.
- Reviewer intent: Challenge a first-versus-subsequent insertion special case with the label-aware iterator, but accept the distinction when it preserves the generated sequence's intended SSA-version order.
- Desired quality: Minimal block-entry insertion logic that handles labels while preserving the intended order of a generated statement sequence.
- Rationale: The supplied documentation defines gsi_after_labels as pointing to the first non-label statement, so the possible absence of labels does not alone justify separate insertion paths. In the reviewed sequence, however, the author explained that repeatedly inserting at the returned position could reverse SSA-version order, and the reviewer accepted the retained first-versus-subsequent policy. The single supplied current caller shows one insertion-before use and does not establish a general placement rule.
- Scope: Repeated insertion of otherwise equivalent generated GIMPLE statements at one block entry in plugin loop code, specifically when reviewing a first-versus-subsequent policy against gsi_after_labels; excludes general GIMPLE placement legality.
- Applies by paths: `hcc1/tree-loop-*.cc`, `hcc1/tree-loop-strip-mining.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `gsi_after_labels`, `gsi_insert_before`, `gsi_insert_after`
- Applies by change_kinds: `implementation`
- Checks:
  - In the changed generation loop, record statement creation order and compare it with the final order produced by each before-or-after insertion operation.
  - If a common gsi_after_labels anchor is proposed, determine whether the iterator advances or whether every iteration targets the same existing statement.
  - Confirm that any retained first-versus-subsequent branch serves the narrow ordering purpose; remove it when order is irrelevant or the iterator already preserves it.
- Counterexamples:
  - A single insertion, an order-insensitive sequence, or an advancing cursor that preserves creation order does not justify a first-item special case.
  - An order-sensitive sequence intentionally kept in ascending SSA-version order is not a candidate for a simplification that would reverse that order.
- Taste dimensions: `minimal_control_flow`, `deterministic_statement_order`, `debuggability`
- Source intents: `hgcc-plugin:64799:e12ec176_ffa220c0`
- Related cards: `HG-EXP-54D4083D27BEE55F`

## `HG-EXP-579DF880F6E270C2` - Verify local compiler-helper copies before retaining them

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Request reuse or removal when duplication and liveness are not justified. Retain a local adaptation only when the current change demonstrates its live role, necessary difference, and claimed host-compatibility constraint.`.
- Judgment: When plugin code introduces a local adaptation of a file-local host helper, first check whether the existing implementation can be reused. If direct reuse is claimed to require modifying the host, verify that constraint and require the local adaptation to show a live use, an intentional difference, and no redundant interface surface.
- Reviewer intent: Avoid an unused local copy of existing host compiler logic; prefer reuse, and require any proposed compatibility-based exception to demonstrate necessity, liveness, and a minimal interface.
- Desired quality: A single maintainable implementation where feasible, with any necessary local adaptation demonstrably live, purposefully different, and minimal.
- Rationale: The reviewer directly identified duplicated logic and apparent non-use. The reply offered unmodified-host compatibility as a reason for a local adaptation and reported removing a redundant parameter. The generic completion acknowledgement does not show which resolution the reviewer accepted, and the supplied context does not demonstrate a caller for the retained helper. The unsuccessful exact-match search also confirms nothing about the current host API, so compatibility and liveness remain claims to verify rather than an established retention exception.
- Scope: Compiler-plugin loop-analysis changes that add a local C++ adaptation of a file-local host helper and raise duplication, liveness, or redundant-interface concerns.
- Applies by paths: `hcc1/tree-loop-*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `static`
- Applies by change_kinds: `new_file`, `implementation`, `interface`
- Checks:
  - Identify the host helper that the local implementation resembles and compare their signatures and behavior, listing each intentional difference.
  - Search the changed plugin code for direct calls, address-taking, registrations, and version- or configuration-guarded uses of the local helper.
  - Verify whether reuse would actually require changing host visibility or host source, and request build or configuration evidence when unmodified-host compatibility is cited.
  - Remove the local helper or redundant parameters when the change demonstrates neither a live use nor a necessary behavioral or interface difference.
- Counterexamples:
  - A used local adaptation with a verified unmodified-host constraint and a purposeful difference need not be replaced merely because it resembles a host helper.
  - An indirect registration or supported configuration branch can demonstrate liveness even when no direct call appears in the defining file.
  - A parameter required by a fixed callback or interface contract should not be removed solely because the local body does not read it.
- Taste dimensions: `avoid_duplicate_logic`, `minimal_interfaces`, `evidence_for_cost_decisions`
- Source intents: `hgcc-plugin:63331:a2383e94_c8233486`
- Related cards: `HG-EXP-065CA47F0A9DCF2A`, `HG-EXP-3E69E9B88AC2B892`, `HG-EXP-5382A8E0B138A1DB`

## `HG-EXP-59587FD9D16D3F9B` - Match tree-code tests to the intended category

- Lifecycle: `active`; kind: `heuristic`; generality: `gcc_domain`; enforcement: `Recommend the named predicate only after the intended category and its current membership are verified; do not broaden an intentional subset for stylistic brevity.`.
- Judgment: When a condition is intended to test GCC's constant class, prefer CONSTANT_CLASS_P after confirming its current membership and downstream preconditions; retain explicit INTEGER_CST and REAL_CST comparisons when those are the exact accepted codes.
- Reviewer intent: Use the named constant-class predicate when the code intends that category, while preserving an intentionally enumerated subset.
- Desired quality: Tree-node classification whose spelling accurately communicates and implements the intended acceptance boundary.
- Rationale: A named class predicate expresses a category test, while explicit comparisons express a closed set. The reviewed condition described its operand generically as a constant, and current-source examples show both a class predicate and an explicitly documented integer-or-real pair. The supplied records do not define CONSTANT_CLASS_P or establish additional members or future evolution, so reviewers must not assume either.
- Scope: GCC C++ implementation code that classifies tree nodes as either a named constant category or an intentionally enumerated integer-and-real subset.
- Applies by paths: `gcc/**/*.cc`, `gcc/tree-ssa-loop-manip.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `CONSTANT_CLASS_P`, `INTEGER_CST`, `REAL_CST`
- Applies by change_kinds: `implementation`
- Checks:
  - Read the changed condition's comment, producer contract, and consumers to determine whether it denotes a generic constant category or exactly the enumerated codes.
  - Inspect the current definition of CONSTANT_CLASS_P and list any acceptance difference before replacing explicit comparisons.
  - Verify that every value admitted by the proposed predicate satisfies downstream type, conversion, and operation preconditions.
  - If the replacement changes accepted values, require evidence or a focused test for the intended boundary; otherwise retain the narrower test.
- Counterexamples:
  - An interface explicitly promises an INTEGER_CST or REAL_CST result according to the requested numeric type.
  - Downstream code relies on representation-specific properties not guaranteed for every node matched by the class predicate.
  - The predicate's current membership has not been inspected, so equivalence with the explicit pair cannot yet be established.
- Taste dimensions: `semantic_precision`, `canonical_api_use`, `boundary_validation`
- Source intents: `hgcc:62594:c47dce09_0ac3c4af`
- Related cards: `HG-EXP-908F234D3B4859F6`, `HG-EXP-C0DC453DBBD981B0`

## `HG-EXP-5AB44481B98A5F6D` - Explain Non-Obvious Def-Use Ordering at Predicate Insertion

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `advisory clarification request; escalate only if inspection exposes a use-before-definition or dominance defect.`.
- Judgment: When synthesized predicates consume definitions cloned into a control block, explain why those definitions are materialized there and require them to precede and dominate every generated use.
- Reviewer intent: Make the dependency and dominance reason for inserting cloned definitions before synthesized predicates reviewable.
- Desired quality: Auditable def-use ordering in which generated predicate operands have visible, dominating definitions and non-obvious placement is explained.
- Rationale: An unexplained insertion can look mechanical even though its location establishes a correctness-critical def-use relationship. Recording the dependency lets reviewers distinguish required ordering from incidental statement placement.
- Scope: Loop transformations that insert cloned SSA definitions into a condition-building block before generating predicates that consume them.
- Applies by paths: `plugin/hcc1/tree-loop-*.cc`, `plugin/hcc1/tree-loop-distribute-math-patterns.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `control_loop_check`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Identify every operand of each synthesized predicate and trace it to the cloned or remapped definition introduced by the transformation.
  - Within the changed CFG, verify that each definition precedes its local use or dominates uses in successor blocks, including the correct incoming edge for any PHI use.
  - Inspect the nearby comment and require it to state the dependency or ordering reason rather than merely say that statements are inserted.
  - Compare a checking GIMPLE dump before and after the transformation and verify that the expected def-use relationships remain intact.
- Counterexamples:
  - A straight-line insertion whose immediately preceding statement visibly defines every operand does not require a special explanatory comment.
  - A comment that only says statements are inserted here is not evidence that the required dominance relationship was checked.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:60584:7e9b4415_65011578`
- Related cards: `HG-EXP-19F1916E6DF16764`, `HG-EXP-F567F942EB8DE874`

## `HG-EXP-5B5F4D941E5A5E0A` - Reuse a cached count only while its collection is stable

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: When a collection count has just been cached and the collection cannot change before a dependent nonempty check, reuse the cached count so the pointer and count passed downstream are derived from the same value.
- Reviewer intent: Keep a count and a pointer derived from that count visibly governed by one stable local fact.
- Desired quality: Builder preconditions whose count and pointer-validity expressions cannot drift apart.
- Rationale: Reusing the count removes a redundant query and makes the nonempty precondition locally consistent. Verification found no exact current-source hit for the historical builder pattern, so the judgment is limited to a mutation-free local window and does not claim that fresh queries are generally undesirable.
- Scope: Local builder calls that pass both a collection count and a pointer valid only for nonempty input.
- Applies by paths: `hcc1/*.cc`, `hcc1/lsm-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `n`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace all mutations of the collection between the cached count, the nonempty test, and the downstream call.
  - Verify that the pointer is taken only when the same count passed to the callee is nonzero.
  - Exercise empty and nonempty inputs after replacing the repeated query.
  - Retain a fresh query if any intervening operation can change the collection.
- Counterexamples:
  - The collection can be mutated between caching and the validity check.
  - The later query intentionally observes a newer collection state.
  - The cached value has been transformed and no longer represents the collection's current size.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc-plugin:63087:070af2af_7f97f1f6`
- Related cards: `HG-EXP-4F2C9F0DC174AB7A`, `HG-EXP-BFA0597AE4205BA3`

## `HG-EXP-5B6B9A1060E152D8` - Fix unambiguous textual errors in changed implementation comments

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `must`.
- Judgment: Correct unambiguous textual errors in changed comments when they obstruct or misstate the surrounding explanation; do not turn the check into an unsupported semantic rewrite.
- Reviewer intent: Preserve confidence in comments that explain transformation logic by correcting localized errors without expanding the review into speculative rewriting.
- Desired quality: Accurate, polished, and immediately comprehensible implementation documentation.
- Rationale: Even a small textual error can interrupt comprehension or make a technical comment appear unreliable. The current-source search found no exact hit for the historical token, so this card reviews changed text and does not assert that a current defect survives.
- Scope: Obvious textual errors in newly added or modified implementation comments whose intended correction is unambiguous; excludes semantic documentation rewrites and exact program tokens.
- Applies by paths: `hcc1/*.cc`, `hcc1/**/*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `tmts`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Run a spelling-oriented scan over changed comment lines and inspect each flagged token in its technical context.
  - Confirm the intended correction from the surrounding sentence and code before changing the text.
  - Review the resulting diff to ensure the correction preserves the comment's technical meaning and does not silently introduce a broader rewrite.
- Counterexamples:
  - The flagged token is an exact identifier, acronym, target name, or technical term rather than a misspelling.
  - The intended wording is ambiguous and requires author or domain confirmation before correction.
  - The no-exact-hit result is a limitation and cannot prove that equivalent textual errors are absent elsewhere.
- Taste dimensions: `documentation_accuracy`
- Source intents: `hgcc-plugin:63331:3a0a1b93_d0081e8f`
- Related cards: `HG-EXP-2B8A2C45FDED93FF`, `HG-EXP-F6370F528CFBB248`

## `HG-EXP-5DF7EE0F138A6714` - Correct source-comment grammar in sentence context

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `low-strength documentation correction`.
- Judgment: Correct grammar in explanatory source comments by evaluating the complete sentence; do not apply isolated verb substitutions mechanically.
- Reviewer intent: Keep high-level pass descriptions grammatically clear enough to convey loop constraints without ambiguity.
- Desired quality: Natural, grammatically sound, and maintainable source documentation.
- Rationale: Grammar errors distract from dense transformation constraints, but a token-level correction can itself be wrong when detached from its subject. The historical window does not establish the final wording and one suggested substitution conflicts with the shown singular subject; the frozen upstream search supplies no exact current-source confirmation.
- Scope: Explanatory English prose in C++ source comments describing a loop pass or matcher.
- Applies by paths: `hcc1/*.cc`, `hcc1/tree-small-loop-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `pass`
- Applies by change_kinds: `documentation`
- Checks:
  - Read the complete sentence and identify the subject, tense, and coordinated verb structure before changing a verb form.
  - Review the revised paragraph as continuous prose to confirm that it describes the matched loop shape unambiguously.
  - Inspect identifiers, quoted text, and code fragments in the comment and leave them unchanged unless they independently require correction.
- Counterexamples:
  - The existing sentence is grammatically correct when read with its complete subject and context.
  - The apparent prose is an identifier, quoted diagnostic, or code fragment whose spelling must remain exact.
- Taste dimensions: `documentation_clarity`, `local_consistency`
- Source intents: `hgcc-plugin:63219:96241b72_67dc20d6`
- Related cards: `HG-EXP-3EE6AF865CB242E0`, `HG-EXP-813693DDD48D11A6`, `HG-EXP-82CDFA6EC4A7213A`, `HG-EXP-D444765110C09169`

## `HG-EXP-5F7E912266ECF6BD` - Prove that an earlier classification subsumes a later matcher

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Conditional correctness and maintainability question; require a concrete subsumption argument before deleting the downstream matcher, otherwise retain or explain its independent role.`.
- Judgment: When a downstream loop matcher appears to repeat a relationship recorded by an earlier reduction classification, compare their exact postconditions; remove or bypass the matcher only if the earlier result establishes every required fact and is still applicable at the use.
- Reviewer intent: Determine whether an earlier loop-reduction classification already proves the relationship tested by a later matcher, without assuming equivalence or discarding an independent condition.
- Desired quality: Reuse an earlier classification when it demonstrably supplies every fact needed downstream, while retaining predicates that establish additional facts.
- Rationale: The supplied context shows the downstream matcher but not the complete contract of the earlier classification or the final adjustment. The review therefore supports a subsumption question, not a finding that the matcher is redundant. Assuming equivalence could remove an independent condition, while independently maintaining equivalent predicates could let their decisions diverge.
- Scope: Nested-loop pre-unroll recognizer diffs where a downstream outer-reduction and inner-induction matcher follows an earlier reduction classification.
- Applies by paths: `hcc1/tree-small-loop-precunroll.cc`, `**/*precunroll*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `m_reductions`, `match_iv_rv`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the earlier reduction classification and the downstream matcher in the complete recognition flow.
  - List the loop relationship, participating values, and representation established by each predicate using the same loop objects and SSA state.
  - Verify that the earlier classification result remains available and applicable at the downstream decision point.
  - Classify the downstream matcher as equivalent, weaker, stronger, or independent; reuse the earlier result only for facts it actually establishes, and retain or clarify every unmatched condition.
- Counterexamples:
  - A classification that records only a reduction category does not subsume a matcher that identifies the participating inner induction value.
  - Predicates concerning different loop pairs or SSA states are not duplicates merely because they mention similar reductions.
  - Shared identifiers or terminology do not establish logical subsumption without matching postconditions.
- Taste dimensions: `explicit_invariants`, `redundancy_control`, `evidence_calibration`
- Source intents: `hgcc-plugin:63219:7a5864ef_26a6fd2d`
- Related cards: `HG-EXP-1C5CEB5039D92D22`, `HG-EXP-70C131FC4F41F73D`, `HG-EXP-9E9126A108D0B23A`, `HG-EXP-9EBDA88C10663333`, `HG-EXP-BF4B574D7CD7C8ED`

## `HG-EXP-600F8C9299DF61D4` - Remove comments that only label edit state or restate code

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `direct low-severity maintainability correction`.
- Judgment: In touched calculation code, comments that only label a value as old or new, record edit state, or narrate an evident operation are a maintenance smell; remove them unless they capture a non-obvious invariant or reason.
- Reviewer intent: Keep calculation code's commentary focused on non-obvious behavior, constraints, and reasoning rather than revision state or literal narration.
- Desired quality: High-signal comments that add information readers cannot recover directly from adjacent code.
- Rationale: Revision-state labels become stale, while literal restatements compete with comments that explain constraints or design intent and must be maintained separately from the code they repeat.
- Scope: Comments adjacent to touched calculations in plugin loop-optimization implementations, specifically revision-state labels and literal narrations of nearby expressions. The acknowledged removal is not shown and current-source verification found no exact project-specific hit, so this is a narrow taste judgment rather than a claim about a current upstream defect.
- Applies by paths: `plugin/**/tree-ssa-loop-*.cc`, `plugin/hcc1/tree-ssa-loop-matrix-exp.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `old`, `new`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Read each touched adjacent comment without patch-history context and determine whether it communicates anything beyond the following expression or assignment.
  - Remove the comment in the review view and check whether any invariant, constraint, ownership fact, or algorithmic reason becomes undiscoverable.
  - Flag comments whose only distinction is revision state or whose nouns and verbs directly mirror the nearby statement.
  - If a comment is retained, verify that its non-obvious claim still matches the implementation after the change.
- Counterexamples:
  - A comment explaining an aliasing constraint, overflow assumption, loop invariant, or non-obvious ordering requirement adds information and should remain.
  - An established domain label may be useful when it names a concept not evident from the expression rather than merely calling a value old or new.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:61073:233a8157_a04d2120`
- Related cards: `HG-EXP-0536E42A85AE5841`, `HG-EXP-6D8E34C4DBA8D75F`, `HG-EXP-CA6EC8BD5D3A3934`

## `HG-EXP-60A0E7296B0E6C79` - Keep one-owner persistent guards local to their callback

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Encapsulation recommendation after single ownership is demonstrated.`.
- Judgment: Keep a persistent one-shot guard at function scope when exactly one callback owns it and no other code must reset, inspect, share, or synchronize it.
- Reviewer intent: Trace the ownership of persistent callback state and reduce its visibility when only one callback reads or mutates it.
- Desired quality: Minimal state visibility, explicit ownership, and locally understandable run-once behavior.
- Rationale: Narrow visibility prevents unrelated code from acquiring an accidental dependency on the guard and places the lifetime invariant beside the behavior it controls. The current-source search found no exact callback hit, so this remains a narrow placement lesson rather than a claim about current upstream implementation.
- Scope: Persistent one-shot state in C++ plugin callbacks with a single demonstrated owner and no external control contract.
- Applies by paths: `hcc1/passes-plugin-utils.cc`, `hcc1/*plugin*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `dump_pass_number_after_insert`
- Applies by change_kinds: `implementation`
- Checks:
  - Search the enclosing translation unit for every read, write, address escape, reset, and synchronization operation involving the guard; confirm they all belong to one callback.
  - Compare file-scope and function-local initialization, destruction, reentrancy, and thread-safety behavior before moving the declaration.
  - Invoke the callback repeatedly in the relevant test harness and verify that the guarded behavior occurs exactly once for the intended lifetime.
  - Re-run the search after the move and confirm no other function needs access to the state.
- Counterexamples:
  - Keep the state shared when multiple callbacks coordinate through it or another lifecycle hook must reset it.
  - Do not localize the guard when tests or control interfaces intentionally inspect it, or when the change would alter required initialization or synchronization semantics.
- Taste dimensions: `ownership_clarity`, `explicit_invariants`, `focused_patches`
- Source intents: `hgcc-plugin:64127:72fa37ce_9161fa9e`
- Related cards: `HG-EXP-9416685EF660A76B`, `HG-EXP-A1DC74E274FAA078`, `HG-EXP-F4BC2D874649DD75`

## `HG-EXP-613CC1C445738116` - Explain the purpose of nonobvious post-cleanup guards

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Request explanatory clarification when the purpose is opaque; accept any accurate placement and form that resolves the ambiguity, without inferring mandatory guard changes or tests.`.
- Judgment: When a reviewer cannot infer why a loop-validity guard follows assumption handling and CFG cleanup, add enough explanation of the guard's purpose for the surrounding function to be understandable; do not prescribe comment placement or wording beyond resolving that ambiguity.
- Reviewer intent: Make the reason for a post-cleanup loop-validity guard understandable to a maintainer.
- Desired quality: Enough accurate context to understand why an otherwise opaque guard follows loop copying and CFG cleanup.
- Rationale: A predicate may not reveal how earlier transformation steps motivate it. The thread supports requesting and accepting an explanatory clarification, but it does not establish a universal cleanup contract or separate requirements to redesign the guard or add regression tests.
- Scope: Loop transformation functions that retain loop state across assumption-dependent copying and CFG cleanup and then guard further processing; limited to explaining the guard's purpose.
- Applies by paths: `gcc/tree-ssa-loop-manip.cc`, `gcc/tree-ssa-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`
- Applies by keywords: `cleanup_tree_cfg`, `former_header`
- Applies by change_kinds: `implementation`
- Checks:
  - Read the flow from assumption handling and loop copying through CFG cleanup to the validity guard, and identify what remains unclear from the code itself.
  - Inspect the surrounding comments or function documentation and determine whether they answer the review question about the guard's purpose.
  - Accept a clear function-level explanation when it resolves the ambiguity; do not require a second adjacent comment or prescribed terminology.
  - Keep the finding limited to explanatory clarity unless independent evidence in the diff establishes a functional defect.
- Counterexamples:
  - An existing function-level explanation already makes the guard's purpose clear, so an adjacent restatement would add no information.
  - A guard whose purpose follows directly from the immediately preceding operation does not need commentary merely because it checks validity.
  - Do not impose an assumption-dependent deletion explanation when the current control flow shows that the guard serves a different purpose.
- Taste dimensions: `causal_comments`, `maintainability`, `evidence_calibration`
- Source intents: `hgcc:60324:04907a67_ca16a752`
- Related cards: `HG-EXP-3854A222DF37EFB0`, `HG-EXP-52A44D7D781BCE18`, `HG-EXP-B21BB1FAE566DE8F`, `HG-EXP-E015F38F532253BA`

## `HG-EXP-614A6930D699DFD0` - Correct repeated typos within the touched comment neighborhood

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor documentation-quality correction.`.
- Judgment: Correct spelling errors introduced or touched by a change and search nearby related comments for the same repeated error, while leaving unrelated comment cleanup to a separate change.
- Reviewer intent: Keep newly added or modified explanatory comments accurate without expanding a focused change into unrelated cleanup.
- Desired quality: Readable, searchable, professional comments and a focused patch.
- Rationale: Repeated typographical errors reduce trust in explanatory comments even when execution is unaffected. Current-source verification provides no exact signal for the historical typo, so this is a patch-local taste judgment rather than evidence for repository-wide churn.
- Scope: Comments added or modified alongside a loop-transformation change and nearby repetitions describing the same behavior.
- Applies by paths: `hcc1/tree-loop-*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `TODO`
- Applies by change_kinds: `documentation`
- Checks:
  - Run the available spelling check over added and modified comment lines and manually inspect flagged words in context.
  - Search the containing comment block and nearby comments for the exact misspelling and correct repetitions that explain the same behavior.
  - Inspect the final diff to ensure comment-only edits outside the touched behavior are not bundled without a separate rationale.
  - Confirm that corrected words are prose rather than identifiers, quoted diagnostics, or externally fixed terminology.
- Counterexamples:
  - The apparent misspelling is an exact identifier, option, diagnostic, or quoted external term that must remain unchanged.
  - A legacy typo in an unrelated function is outside the focused change and does not need correction in the same patch.
- Taste dimensions: `focused_patches`, `local_consistency`
- Source intents: `hgcc-plugin:63331:a036ffdc_129f49a5`
- Related cards: `HG-EXP-3EE6AF865CB242E0`, `HG-EXP-813693DDD48D11A6`

## `HG-EXP-61AF0DC9543C302C` - Document the Contract of Nontrivial IR-Rewriting Helpers

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Make a non-blocking direct request for a contract comment when eligibility or IR effects are non-obvious; do not require redundant narration for trivial or presentation-only helpers.`.
- Judgment: A new or materially changed helper that constructs or rewrites PHI-related GIMPLE should have a leading function comment stating its eligible inputs, normalization or transformation behavior, mutations, and observable IR effects.
- Reviewer intent: Make a nontrivial helper's eligibility conditions, mutations, and resulting IR state discoverable without requiring each caller to reconstruct them from the implementation.
- Desired quality: A precise caller-visible function contract for nontrivial PHI-related GIMPLE transformations.
- Rationale: Without a contract, callers cannot readily determine when an IR-rewriting helper applies, what values it constructs or inserts, or which SSA, CFG, and representation assumptions it preserves. General guidance supports explicit interfaces and semantic verification, but no exact current helper was found, so this remains a narrow lesson rather than a universal commenting requirement.
- Scope: New or materially changed nontrivial file-local helpers in C++ loop and SSA code that normalize or rewrite PHI values and construct or insert GIMPLE. Trivial accessors and presentation-only routines are excluded, and the historical helper's continued existence in current source is not assumed.
- Applies by paths: `gcc/tree-iv-*.cc`, `gcc/tree-iv-reduce.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `PHI`, `SSA`
- Applies by keywords: `format_phi_nodes`
- Applies by change_kinds: `documentation`, `implementation`, `interface`
- Checks:
  - Inspect the helper body and all changed call sites to enumerate accepted PHI forms, normalization preconditions, constructed values, insertion points, rewrites, and SSA or CFG effects.
  - Compare that inventory with the leading function comment and report every omitted eligibility condition, mutation, postcondition, or observable effect.
  - Compare the comment with each nontrivial branch and verify that it describes behavior and constraints rather than merely restating the function name.
  - Inspect each modified call site and verify that a caller can determine the helper's applicability and effects from the declaration and comment.
  - Confirm that failure, ineligible-input, and no-change behavior is either documented or self-evident from a narrow contract.
  - Use focused dumps or checking builds, when supplied by the change, to confirm that the documented transformation matches the resulting GIMPLE and preserves the stated invariants.
  - Confirm that the requested comment adds contract information rather than repeating a trivial one-line implementation.
- Counterexamples:
  - A trivial accessor or one-line wrapper with no hidden preconditions, mutations, or side effects may be self-evident without a full contract comment.
  - A presentation-only helper that neither changes IR nor imposes non-obvious eligibility conditions does not need an IR-mutation contract.
  - A comment saying only that a helper processes PHIs is insufficient when the implementation normalizes values or inserts new GIMPLE.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59933:859111a8_3f2a6fa8`
- Related cards: `HG-EXP-1B1DA8C516CA0DDC`, `HG-EXP-328C9C2388FD476F`, `HG-EXP-50651061E6150F1C`, `HG-EXP-A15637855343F832`, `HG-EXP-CBB8A4C08AC90089`

## `HG-EXP-62250F5BD5C67D55` - Inline one-use predicate relays into adjacent guards

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `conditional_recommendation`.
- Judgment: Inline a predicate call into the immediately following guard when its boolean temporary has exactly one use, the call is safe in condition context, and the temporary adds no domain meaning, diagnostic value, or debugging role.
- Reviewer intent: Keep a guard connected to its predicate when an intermediate boolean adds neither meaning nor reuse.
- Desired quality: Local control flow is direct and consistent without discarding useful semantic names.
- Rationale: A one-use transport variable separates the decision from its predicate and introduces maintenance noise. No exact upstream API match was found, so this remains a local style judgment rather than evidence about current GCC practice.
- Scope: Adjacent one-use boolean predicate and guard pairs in loop-analysis code; the historical helper names were not found in frozen upstream source.
- Applies by paths: `**/*loop*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `analyzing_vect`, `count_data_types_in_loop`
- Applies by change_kinds: `implementation`
- Checks:
  - Run a use search for the temporary and confirm that its sole use is the immediately following condition.
  - Inspect the predicate for sequencing, lifetime, debugging, and diagnostic implications before moving the call into the guard.
  - Compare adjacent guard style and compile the touched code with warnings enabled after simplifying the temporary.
- Counterexamples:
  - Keep a named boolean when it is reused, logged, inspected during debugging, or documents a non-obvious domain concept.
  - Do not inline when moving the call changes evaluation order, lifetime, or short-circuit behavior.
- Taste dimensions: `local_consistency`, `diagnostic_precision`
- Source intents: `hgcc-plugin:63331:27c9ec70_67189fef`
- Related cards: `HG-EXP-1C5CEB5039D92D22`, `HG-EXP-2DDA9991D1F18688`, `HG-EXP-3EBD5FB59E722518`, `HG-EXP-40B149200127D1B2`, `HG-EXP-65BAC7B9D6C2410A`

## `HG-EXP-63425A95B143F32F` - Remove empty checks already implied by membership

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory simplification nit after confirming the concrete API contract and behavioral equivalence.`.
- Judgment: When \`contains\` is valid on an empty container and returns false there, an explicit emptiness disjunct before \`!contains\` is redundant and should normally be removed.
- Reviewer intent: Express insert-if-absent logic directly when the membership API already handles an empty container.
- Desired quality: A minimal predicate whose structure mirrors the actual duplicate-prevention condition.
- Rationale: The extra branch contributes no information and obscures the actual uniqueness condition. Current verification found no exact source hit for the historical predicate, so the API contract must be checked at the reviewed call site; authoritative guidance supports challenging duplicate checks rather than assuming redundancy from wording alone.
- Scope: Insert-if-absent predicates over plugin containers whose membership operation is total for empty input. No matching current-source predicate was verified.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `contains`, `is_empty`, `empty`
- Applies by change_kinds: `implementation`
- Checks:
  - Read the concrete container's \`contains\` contract and confirm it is defined for an empty instance.
  - Evaluate the original predicate for empty, nonempty-present, and nonempty-absent cases and compare it with \`!contains\`.
  - Simplify the condition only if the truth tables and side effects are identical.
  - Run or add tests covering first insertion and duplicate suppression after the simplification.
- Counterexamples:
  - Keep an emptiness guard when the membership API requires nonempty input, has side effects, or is undefined before initialization.
  - Do not merge the conditions when emptiness triggers behavior distinct from absence, such as initialization or capacity setup.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:60135:3f924343_4aecc68c`
- Related cards: `HG-EXP-A60949E93839373F`, `HG-EXP-FAFA9BF6B22B2760`

## `HG-EXP-63E22B4ED12A9BC7` - Encode lockstep state as one structural unit

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Treat as a nit-level refactoring request only after lockstep use is demonstrated; accept separate storage when its independent purpose or enforced invariant is concrete.`.
- Judgment: When two collections are created, appended, reordered, and consumed under the same index and lifecycle, represent each correlated pair as one element or provide an equally explicit mechanism that enforces their correspondence.
- Reviewer intent: Make the association between each transformation target and its metadata resistant to missed, reordered, or mismatched updates.
- Desired quality: State representation that structurally enforces cardinality, ordering, and lifecycle relationships.
- Rationale: Parallel collections rely on every mutation preserving identical cardinality and order; one missed operation can silently associate metadata with the wrong target. No exact upstream API hit verifies the historical storage shape, so this is a narrow design smell rather than proof that separate containers are generally defective.
- Scope: Paired block-and-flag state accumulated and consumed in lockstep within a CFG transformation.
- Applies by paths: `plugin/hcc1/ipa*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `IPA`
- Applies by keywords: `basic_block`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify every append, erase, reorder, and indexed read of each collection in the affected state.
  - Verify at each mutation site that cardinality and ordering remain identical, including early-return and failure paths.
  - Check whether any collection has an independent consumer or lifetime; if none does, review a paired element type or wrapper that makes the association explicit.
  - If separate storage remains, locate and evaluate the assertions or APIs that enforce matching sizes and indices.
- Counterexamples:
  - Separate containers are reasonable when they have independent lifecycles, independent consumers, or intentionally different cardinalities.
  - A structure-of-arrays layout with measured performance value and centralized invariant-preserving mutation APIs need not be converted to an array of structures.
- Taste dimensions: `structural_invariant_encoding`
- Source intents: `hgcc:60493:bb16a1ba_7c4e052d`
- Related cards: `HG-EXP-3B1A309760EC160A`, `HG-EXP-D3BAE11165DB92C9`

## `HG-EXP-64647D419DCEE988` - Keep grammatical number clear in explanatory comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-priority, non-blocking documentation correction.`.
- Judgment: In a new or edited English prose comment, make each finite verb agree in number with its grammatical subject, while preserving identifiers, quotations, interface text, and fragments that are not ordinary descriptive clauses.
- Reviewer intent: Reduce reading friction and ambiguity about which compiler entity performs an action by keeping subject and verb number consistent.
- Desired quality: Grammatically precise developer documentation with an unambiguous actor and action.
- Rationale: Incorrect subject-verb agreement makes compact transformation and IR descriptions harder to parse and can blur which statement or value performs an action. The evidence supports a minor documentation correction in the evidenced source classes, not a broader language rule, and current-source verification found no exact wording.
- Scope: New or edited English prose comments in the evidenced C++ transformation and IR-description source classes where a finite clause identifies a singular or plural compiler entity.
- Applies by paths: `gcc/tree-vect-*.cc`, `plugin/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `NONE`
- Applies by keywords: `gimple`, `has`, `have`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Identify the head noun serving as the grammatical subject of each changed explanatory sentence and determine whether it is singular or plural.
  - Check that a singular third-person present-tense subject uses the corresponding singular verb form and that a plural subject uses the plural or base form.
  - Read the sentence against the described transformation or IR pattern and confirm that its grammatical subject names the entity actually performing the action.
  - Inspect the diff to ensure the correction changes prose only and does not alter identifiers, quoted text, externally specified strings, or nearby implementation.
- Counterexamples:
  - A plural subject legitimately takes a plural or base verb and must not be forced into singular agreement.
  - Quoted source or interface text and identifiers must not be rewritten merely to satisfy prose grammar.
  - Imperative fragments and identifier uses are not finite descriptive clauses governed by this judgment.
  - A demonstrably intentional dialect convention should not be treated as an accidental agreement error.
- Taste dimensions: `documentation_precision`, `semantic_clarity`
- Source intents: `hgcc:60493:5122f62c_29d5320d`, `hgcc:63226:ee198c63_043b3acb`
- Related cards: `HG-EXP-00C683F597466A05`, `HG-EXP-D1B81708F4C50D89`, `HG-EXP-F5DD770B7EDA2311`

## `HG-EXP-656F5561C16BF144` - Consider brief purpose comments for local helpers

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `advisory_nit`.
- Judgment: For a newly added file-local helper in a loop-pass implementation, consider a brief function comment that states its purpose when the code alone does not make that purpose readily clear.
- Reviewer intent: Make a newly added local helper easier to understand with a simple function comment.
- Desired quality: A loop-pass helper whose purpose is clear to a reader at its definition.
- Rationale: A short purpose comment can improve local readability without forcing readers to infer why the helper exists from its body. The evidence supports only an advisory comment request, not a detailed behavioral-contract rule or caller and testing obligations.
- Scope: New file-local helpers in loop-pass C++ implementation files whose purpose is not readily apparent at the definition.
- Applies by paths: `gcc/tree-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `static`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify newly added file-local helpers in the changed loop-pass implementation and assess whether each helper's purpose is clear from its name, signature, body, and adjacent context.
  - When the purpose is not readily clear, check for a short function comment that explains the helper's role without restating its implementation.
- Counterexamples:
  - A small helper whose name, signature, and operation already make its purpose obvious does not benefit from a redundant comment.
  - If a later visible revision removes the helper, there is no remaining function to document.
- Taste dimensions: `local_understandability`, `concise_documentation`
- Source intents: `hgcc:59470:1756b659_8412ec9f`, `hgcc:59470:353e7a26_dac42821`
- Related cards: `HG-EXP-1D4249F056655408`, `HG-EXP-973B88EF9F68EF4F`, `HG-EXP-A15637855343F832`, `HG-EXP-AE6F912F62C09D44`, `HG-EXP-CBB8A4C08AC90089`, `HG-EXP-ED04EDEE4879873E`

## `HG-EXP-65BAC7B9D6C2410A` - Remove only locals proven semantically unused

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Required cleanup once complete analysis proves a declaration and all associated evaluation and lifetime effects dead; do not request removal before that proof.`.
- Judgment: Remove a local declaration only after proving, declarator by declarator and across all compiled paths, that it has no uses and that its initialization, lifetime, and destruction perform no required work.
- Reviewer intent: Keep declarations aligned with actual data flow while preserving required behavior hidden in initialization, lifetime, configuration, or destruction.
- Desired quality: Warning-clean transformation code whose local state represents real data dependencies and required effects.
- Rationale: A dead binding adds warning and cognitive noise and can imply a data dependency that does not exist. Identifier matches alone do not establish deadness, and deleting an unread binding can still remove calls, volatile accesses, traps, ownership, cleanup, or configuration-specific behavior.
- Scope: Local declarations in the evidenced C++ loop, GIMPLE, and SSA transformation sources after data-flow edits, where complete use and effect analysis is available.
- Applies by paths: `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `NONE`, `PHI`, `SSA`
- Applies by keywords: `LCSSA`, `PHI`, `gimple_assign_rhs1`, `load_seq`, `root_loop`
- Applies by change_kinds: `implementation`
- Checks:
  - Split multi-declarator statements into individual names and assess each declaration independently.
  - Search the complete lexical scope and expanded macro paths for reads, writes, address-taking, captures, forwarding, and other uses of each name.
  - Inspect conditional compilation, supported configurations, checking-build assertions, debug-only code, and code outside the visible excerpt before concluding that a declaration is dead.
  - Inspect each initializer and type for calls, volatile access, possible traps, allocation, validation, registration, diagnostics, ownership acquisition, constructors, destructors, and other RAII or lifetime effects.
  - Remove only the declarations and evaluations proven unnecessary, then build with the project's warning configuration and run the focused transformation tests or dumps.
- Counterexamples:
  - A same-named object passed by address, captured, forwarded, or read later is active state rather than an unused declaration.
  - An unread RAII object may perform required construction, destruction, locking, tracing, ownership, or cleanup work.
  - An initializer containing a required call, volatile access, possible trap, validation, registration, or diagnostic cannot be deleted merely because its result is unread.
  - A local used only under a supported configuration, checking build, assertion, or debug path must be retained or handled conditionally.
  - A value whose complete scope has not been inspected cannot be declared unused from a partial excerpt.
  - On a multi-declarator line, one dead name does not justify removing unrelated live declarators.
- Taste dimensions: `dead_code_free`, `diagnostic_precision`, `explicit_invariants`, `focused_patches`
- Source intents: `hgcc-plugin:63219:c6d60e2a_c66be9b0`, `hgcc-plugin:63292:18d06cee_9558f3cd`, `hgcc-plugin:63331:2f0537fc_fc0b89df`, `hgcc-plugin:63331:d9fbf519_5cd70078`
- Related cards: `HG-EXP-3EBD5FB59E722518`, `HG-EXP-40B149200127D1B2`, `HG-EXP-5135011A90F40FF6`, `HG-EXP-51570A85CF4D42AF`, `HG-EXP-62250F5BD5C67D55`, `HG-EXP-846A3D170020679B`, `HG-EXP-853977D2174CBD2D`, `HG-EXP-87B5A62AAE0C6D30`, `HG-EXP-902770330CC264F6`, `HG-EXP-9416685EF660A76B`, `HG-EXP-BE9D890A38E78955`, `HG-EXP-DB55A6958A646B19`, `HG-EXP-F6BA674B8F441238`

## `HG-EXP-66B278EEB8412D1B` - Remove Single-Statement Braces Only When They Carry No Meaning

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-risk local style edit, not a general prohibition on braces around single statements.`.
- Judgment: Prefer the surrounding conditional-chain form: remove braces around a one-statement arm only when the block provides no scope, lifetime, preprocessing, or control-flow protection and the following else association is unchanged.
- Reviewer intent: Keep a conditional chain compact and locally consistent while preserving every scoping and control-flow role of a compound statement.
- Desired quality: Readable, low-noise control flow with unchanged statement association and lifetime behavior.
- Rationale: A purposeless block adds visual and vertical noise, but braces can become semantically important when they contain declarations, multiple statements, preprocessing structure, or ambiguous nesting. The frozen current-source search found no exact hit and therefore does not establish the present local brace style.
- Scope: A single-call arm in an IPA C++ conditional chain where neighboring code establishes an unbraced local form and no explicit scope is needed.
- Applies by paths: `gcc/ipa-inline.cc`, `gcc/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `else`
- Applies by change_kinds: `implementation`
- Checks:
  - Count the syntactic statements in the arm and inspect it for declarations, labels, preprocessing directives, comments tied to a scope, or lifetime-sensitive objects.
  - Compare the brace form with adjacent arms in the same conditional chain.
  - Remove the braces in a trial diff, build the touched translation unit, and confirm that the following else or else-if associates with the same condition.
  - Reinspect the final diff if the arm gains another statement; restore a block when the original one-statement premise no longer holds.
- Counterexamples:
  - The arm contains multiple statements, a declaration with scoped lifetime, preprocessing structure, or a nested conditional needing explicit association; the braces are not redundant.
  - The surrounding chain consistently braces every arm; removing one pair solely to save lines would reduce local consistency.
- Taste dimensions: `local_consistency`, `explicit_invariants`
- Source intents: `hgcc:64095:cd78f3de_b1eeb21c`
- Related cards: `HG-EXP-42BDACA408EE9BCC`, `HG-EXP-B29960FD214CDB11`

## `HG-EXP-67D9F7800ADAE2A7` - Remove dormant input-specific debug gates

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `nit cleanup`.
- Judgment: Before a loop-pass change is finalized, remove function-specific debug filters, disabled return gates, and setup used only by them; retain active supported diagnostics or documented feature selection.
- Reviewer intent: Prevent temporary debugging scaffolding from obscuring production eligibility logic or being accidentally reactivated.
- Desired quality: Production-ready pass code containing only active, supported diagnostics and intentional feature-selection logic.
- Rationale: Dormant gates and their unused setup make the transformation harder to understand and can silently restore input-specific behavior when later edited or uncommented.
- Scope: Production loop-pass changes containing function-specific debug gates or dormant setup. The frozen upstream source has no exact candidate API hit, so this card does not assert that such residue exists in current GCC.
- Applies by paths: `gcc/*loop*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `debug`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect added and modified production code for function-name comparisons, commented-out returns, disabled eligibility conditions, and variables whose only consumer is disabled code.
  - Remove the dormant gate and its now-unused setup together, then build the affected compiler code with its normal warnings and confirm that no unused state remains.
  - Verify that remaining debugging output uses the supported dump mechanism and cannot change whether the pass runs or transforms a particular function.
  - Review any surviving input-specific filter for documentation, user-visible control, and tests demonstrating that it is an intentional feature.
- Counterexamples:
  - Diagnostics guarded by dump_file and dump_flags report pass behavior without changing eligibility.
  - A documented and tested pass gate or target hook intentionally restricts the transformation and is not temporary debugging residue.
- Taste dimensions: `diagnostic_precision`
- Source intents: `hgcc:62809:46a5e4d6_e9dda3f2`
- Related cards: `HG-EXP-3EBD5FB59E722518`, `HG-EXP-902770330CC264F6`, `HG-EXP-BDE02B8BAFBBE4B5`

## `HG-EXP-6800BE87E9144554` - Rename long-lived boolean flags for their true condition

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `non_blocking`.
- Judgment: Treat a one-letter boolean as a naming smell when it carries a nontrivial analysis result across branches or into a return; rename it for the condition represented by true, while allowing short-lived flags whose meaning is unmistakable in a tiny local context.
- Reviewer intent: Make nontrivial analysis data flow readable by naming a retained boolean after the semantic condition represented by its true value.
- Desired quality: Self-explanatory boolean control logic whose polarity is apparent across branches and returns.
- Rationale: An opaque boolean that survives beyond one expression makes branch direction and final return semantics harder to verify and easier to invert during maintenance. Frozen current-source verification found no exact helper hit, so this card preserves the narrow historical naming judgment without claiming that current upstream code contains the same flag.
- Scope: Boolean results retained across nontrivial branch and return paths in plugin interprocedural or loop analysis.
- Applies by paths: `plugin/hcc1/**/*.cc`, `plugin/hcc1/ipa-lap.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `LOOP`
- Applies by keywords: `bb_walk`, `bool`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Trace the boolean from its assignment through every branch, dependency update, and return to determine the condition represented by true.
  - Choose a name that states that condition without requiring readers to inspect the producing helper, then update every use consistently.
  - Verify that the rename does not introduce a polarity mismatch at negated call sites or returns.
  - Compile the affected translation unit and run existing tests covering the analysis path after the rename.
- Counterexamples:
  - A boolean consumed immediately by the next expression can be sufficiently clear from that expression and may not need a longer name.
  - A conventional one-letter loop index or tiny local flag whose meaning is unambiguous within a few lines is outside this judgment.
- Taste dimensions: `semantic_naming`, `readable_data_flow`
- Source intents: `hgcc:60121:40bce046_1563b00b`
- Related cards: `HG-EXP-1D5352CF56ED456A`, `HG-EXP-39FFC08AF0FA2122`, `HG-EXP-EA728D91E3A99DD6`

## `HG-EXP-684CCF018A56E0FC` - Revalidate residual branches after policy simplification

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `review question requiring evidence; simplify only after truth-table and consumer analysis prove the residual branch behaviorless`.
- Judgment: After removing a mode-specific policy exception, recompute the predicate's truth table and trace its consumers: do any remaining null or mode branches still change meaningful behavior? Remove only branches proven behaviorless.
- Reviewer intent: Expose stale special-case branches when the policy exception that justified them has been removed, without discarding guards that still protect meaningful behavior.
- Desired quality: Policy predicates whose remaining conditions each protect a demonstrable semantic or safety distinction.
- Rationale: Residual branches can imply that obsolete special cases remain and force maintainers to reason about distinctions with no effect. Null and mode guards can also protect safety or represent unknown states, so historical acceptance alone is insufficient; the frozen upstream snapshot contains no exact API counterpart.
- Scope: A plugin IPA policy predicate immediately after removal of a STRUCT_SPLIT-specific exception, especially where a null case is claimed to have no downstream effect.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `STRUCT_SPLIT`, `escape_return`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the removed exception and enumerate every condition that remains in the predicate.
  - Build a truth table covering null and non-null inputs and each relevant optimization mode, recording the returned value and state changes for every row.
  - Trace every caller's handling of the predicate result and prove that the proposed-to-remove branch cannot suppress a dereference, marking operation, diagnostic, or other observable action.
  - Run existing tests for null and non-null inputs in STRUCT_SPLIT and at least one other mode before accepting simplification.
- Counterexamples:
  - Keep a null check that prevents dereferencing absent state, represents an unknown result, or suppresses a meaningful downstream marking operation.
  - Keep a mode branch when any supported optimization mode still requires a distinct result, even if the exception that originally motivated nearby logic was removed.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:64107:8c71106a_52eae1fe`
- Related cards: `HG-EXP-318A9730279EBDC3`, `HG-EXP-327F996E7D836190`, `HG-EXP-39D4D313BA9E92A2`, `HG-EXP-731AF665BCEF5410`, `HG-EXP-A9561B2E2FC1F8CB`

## `HG-EXP-69E3E542DC39D303` - Keep shared maintenance comments accessible to their audience

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory, non-blocking maintainability correction requested only when an audience mismatch is demonstrated.`.
- Judgment: For a new or changed maintainer-facing comment in a shared interface or environment script, use the common language established by its intended maintainers and surrounding technical material; do not apply this preference to localized user content, test data, quotations, or technical tokens.
- Reviewer intent: Prevent language fragmentation from excluding expected reviewers and maintainers from understanding shared implementation and setup decisions.
- Desired quality: Maintainer-facing source documentation uses the common language established for its intended audience while preserving technical meaning.
- Rationale: A maintenance note that part of its expected audience cannot read fails to transmit a shared contract and impedes future review. The evidence supports an advisory audience-matching convention in the evidenced file classes, not a repository-wide single-language rule, and current-source verification found no exact analogue.
- Scope: New or changed human-readable maintenance comments in the evidenced shared C++ interface headers and environment-setup shell scripts, where the intended audience and surrounding technical material establish a common language.
- Applies by paths: `build-script/**/env/*.sh`, `hcc1/include/*.h`
- Applies by languages: `c++`, `shell`
- Applies by ir: `NONE`
- Applies by keywords: `/*`, `set_hgcc_env`
- Applies by change_kinds: `documentation`, `interface`, `script`
- Checks:
  - Classify each changed human-language comment as a shared implementation contract, maintenance explanation, localized user-facing message, test fixture, quotation, command, identifier, or external output.
  - Identify the intended maintenance audience and its established common source-comment language from surrounding technical material and applicable contribution guidance.
  - Verify that the comment communicates a necessary precondition, rationale, constraint, or interface contract without relying on author-only context.
  - Request translation only when a maintainer-facing comment demonstrably differs from the established convention and limits review or maintenance.
  - After translation, verify preservation of technical meaning, commands, identifiers, constraints, and quoted material; if deleting a note instead, confirm that no unique maintenance information is lost.
- Counterexamples:
  - Localized user-facing text or script output may intentionally use another language.
  - Unicode and language-specific tests may intentionally contain non-maintenance text in another language.
  - Quoted external material may retain its original language, with an accessible explanation where appropriate.
  - A script maintained by an explicitly localized team with a consistent local-language convention does not demonstrate an audience mismatch.
  - Identifiers, command names, and quoted external output are technical tokens rather than prose to translate.
- Taste dimensions: `local_consistency`, `maintainer_accessibility`
- Source intents: `hgcc-plugin:63087:a2cb8695_fba06d91`, `hgcc:57561:e87808fa_f3bf5557`
- Related cards: `HG-EXP-813693DDD48D11A6`, `HG-EXP-D891CA5F9D32E2A7`

## `HG-EXP-6A1735D9F146340B` - Document non-obvious pass-helper contracts proportionately

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory, normally non-blocking maintainability request limited to non-obvious helpers; caller-dependent undocumented semantics may require resolution when they prevent correctness review.`.
- Judgment: For a new or materially changed nontrivial pass helper whose stable purpose or caller-visible contract is not apparent from its name, signature, and immediate context, add concise function-level documentation covering the relevant responsibility, preconditions, result or invariant, exceptional cases, and effects; omit ritual comments for self-explanatory helpers.
- Reviewer intent: Make specialized pass helpers reviewable and maintainable without forcing readers to reconstruct caller-visible contracts or adding comments that merely narrate obvious code.
- Desired quality: Concise, accurate helper documentation proportional to hidden responsibilities, conditions, effects, and result semantics.
- Rationale: Implicit helper responsibilities, traversal rules, sentinel meanings, sequencing invariants, and ownership or side-effect boundaries invite caller misuse and repeated reverse engineering. The available evidence supports conditional documentation for comparably non-obvious helpers, not blanket comment coverage, and current-source verification found no exact helper analogue.
- Scope: New or materially changed nontrivial helpers in the evidenced IPA and loop pass source classes when caller-visible responsibilities, traversal, validation stages, preconditions, effects, or result semantics remain implicit.
- Applies by paths: `gcc/ipa-*.cc`, `gcc/tree-loop*.cc`, `plugin/**/ipa-*.cc`, `plugin/hcc1/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `LOOP`, `NONE`
- Applies by keywords: `check_remove_range`, `static`
- Applies by change_kinds: `documentation`, `implementation`, `interface`, `new_file`
- Checks:
  - Enumerate helpers added or materially changed by the patch and identify those whose role or contract is not recoverable from their names, signatures, types, and immediate context.
  - Read each candidate helper's declaration and existing comment without its body, record the expected purpose, inputs, preconditions, successful postcondition or result, unsupported cases, and relevant effects, then compare that account with the implementation.
  - Trace callers and neighboring analysis or validation stages to find assumptions about domain distinctions, traversal direction, sequencing, ownership, side effects, returned objects, null or sentinel results, and established invariants.
  - Compare the proposed contract with every return path and verify that preconditions are either checked by the helper or explicitly assigned to callers.
  - Check whether an accurate class-level, subsystem-level, generated-code, or nearby abstraction contract already supplies the information before requesting duplicate documentation.
  - Reject comments that merely translate statements, repeat the signature, omit the decisive result meaning, or contradict the current implementation and callers.
- Counterexamples:
  - A trivial accessor, short predicate, or one-expression wrapper whose name, types, and surrounding convention fully expose its contract does not need a restatement comment.
  - An unchanged helper already covered by an accurate nearby abstraction or subsystem contract does not require duplicate documentation.
  - A mechanically generated helper may be documented by its generator or enclosing generated-code contract.
  - A comment that merely narrates implementation details without a stable responsibility or invariant adds staleness risk rather than clarity.
  - For a traversal helper, describing direction while omitting what the returned object or sentinel means does not satisfy the contract need.
- Taste dimensions: `auditability`, `contract_clarity`, `explicit_invariants`, `local_consistency`, `local_documentation`, `maintainability_clarity`, `review_proportionality`
- Source intents: `hgcc:59464:2400d994_bdbc9426`, `hgcc:59470:5d010b40_a4e921a3`, `hgcc:60135:4457772d_b6f11f1f`, `hgcc:60135:9605fd44_d373fce5`, `hgcc:60584:d281d7ec_63f9fe5d`
- Related cards: `HG-EXP-0AEDBB416F93900C`, `HG-EXP-1B4B49412CAC44A9`, `HG-EXP-208FDCFB9BBF2ED1`, `HG-EXP-3180F36FECA1171B`, `HG-EXP-328C9C2388FD476F`, `HG-EXP-32A0C566A3A5B58E`, `HG-EXP-374493C58B79366A`, `HG-EXP-469E71BBAB0B425E`, `HG-EXP-4D4476CD03A76525`, `HG-EXP-799A58107A6DD9DB`, `HG-EXP-7EF87F5629AC1575`, `HG-EXP-973B88EF9F68EF4F`, `HG-EXP-C4EBD9CB7529F116`, `HG-EXP-C6C8EFD2E7BB49D8`, `HG-EXP-CC86B53A45383373`, `HG-EXP-E100EEF1773F93BC`, `HG-EXP-ED04EDEE4879873E`, `HG-EXP-F0EE0F391EA5094B`

## `HG-EXP-6CE1B017684F174A` - Separate coherent function documentation from its declaration

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking style preference, applied when the comment is demonstrably one short explanation.`.
- Judgment: For a short function-header comment that forms one explanation, keep the prose contiguous and leave a blank source line between the closing comment and the declaration it documents.
- Reviewer intent: Make a short function explanation read as one unit while preserving a visible boundary between documentation and code.
- Desired quality: Readable function-header comments with coherent prose and conventional visual separation.
- Rationale: Internal blank lines fragment a single explanation, while an unbroken transition from the closing comment to the declaration can blur the documentation-code boundary. No exact current-source match was returned, and the available authoritative checklist states only the broader formatting expectation, so this remains a narrow, non-blocking taste judgment.
- Scope: Short, contiguous function-header explanations in C++ loop-pass source. It does not establish a general rule for lists, sectioned comments, generated documentation, or unrelated comment layouts.
- Applies by paths: `gcc/*loop*.cc`, `gcc/tree-loop-group-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `/*`, `*/`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Read the changed comment without its line wrapping and determine whether it contains one explanation or genuinely distinct sections.
  - When it is one explanation, remove internal blank comment lines and verify that sentence order and meaning remain intact.
  - Inspect the source line after the closing comment and add a blank source line before the declaration when that matches surrounding function-header layout.
  - Compare nearby function-header comments in the same file and inspect the rendered diff for a clear association without visual merging.
- Counterexamples:
  - Preserve paragraph breaks for genuinely distinct sections, lists, preconditions, or separate algorithm stages.
  - Do not insert separation that would break a documentation tool or a local comment form whose contract requires adjacency to the declaration.
- Taste dimensions: `documentation_coherence`, `visual_separation`
- Source intents: `hgcc:63074:71fe8585_5d396a13`
- Related cards: `HG-EXP-C3ABBA384937B25B`

## `HG-EXP-6D49A16B1CACB073` - Mark deliberately incomplete eligibility gates as tracked debt

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Explicit nit limited to adding a documentation marker, not implementing the deferred checks.`.
- Judgment: When a temporary eligibility gate accepts inputs beyond its documented support, place a searchable TODO at the gate that names the missing validation.
- Reviewer intent: Make deferred eligibility restrictions unmistakable without expanding the current patch to implement them.
- Desired quality: Searchable, specific technical-debt documentation beside behavior that is intentionally incomplete.
- Rationale: A generic promise that restrictions will be added later is easy to mistake for final behavior, especially when the gate currently accepts everything. Verification found no exact upstream API hit, so this remains a narrow project-local documentation judgment rather than evidence of a current GCC-wide TODO convention.
- Scope: Temporary loop-eligibility stubs in GCC-facing plugin code where required validation is deliberately deferred; no current upstream implementation of the named gate was verified.
- Applies by paths: `hcc1/*.cc`, `hcc1/lblock-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `can_block_loop`, `TODO`
- Applies by change_kinds: `documentation`
- Checks:
  - Compare the gate's return behavior with nearby statements of supported loop shapes and identify the exact validation that is deferred.
  - Verify that the TODO is adjacent to the incomplete gate, is searchable, and describes the missing restriction rather than saying only that work remains.
  - Check that the patch and surrounding comments do not present the permissive stub as completed eligibility logic.
  - Remove or revise the TODO in the same change that implements the deferred validation.
- Counterexamples:
  - The gate already implements all required restrictions; adding a TODO would create stale debt documentation.
  - Unsupported inputs can reach a correctness-sensitive transformation now; a TODO is not a substitute for rejecting them.
  - The proposed work is merely an optional future enhancement and is not required by the current interface contract.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc-plugin:63087:607b68aa_86c79d78`
- Related cards: `HG-EXP-0536E42A85AE5841`, `HG-EXP-4B8231A8F77718B7`, `HG-EXP-81E95C2B815FECDF`, `HG-EXP-BADEB9A53B46DA0B`, `HG-EXP-FB488E7EDAC2BA12`, `HG-EXP-FC1067F9CA074FF4`

## `HG-EXP-6D8E34C4DBA8D75F` - Do not archive superseded statements in comments

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Non-functional cleanup request; retain disabled code only when its ongoing purpose is documented explicitly.`.
- Judgment: A superseded executable statement left commented out beside its active replacement is a maintenance smell; delete it unless the comment communicates a current rationale that cannot be recovered from version history.
- Reviewer intent: Keep source comments focused on current invariants and design reasoning instead of preserving obsolete implementation alternatives already available in version history.
- Desired quality: Executable source with one intended implementation and comments that explain why it is correct.
- Rationale: Commented-out code can diverge, obscure which form is intended, and burden maintainers with reevaluating an obsolete alternative.
- Scope: SSA and PHI transformation code in C++ plugins where a commented add_phi_arg alternative sits beside its active replacement. Current upstream excerpts show active uses but neither the historical comment nor a universal comment policy, so this remains a narrow cleanup smell.
- Applies by paths: `plugin/hcc1/tree-ssa-*.cc`, `plugin/hcc1/tree-ssa-loop-matrix-exp.cc`
- Applies by languages: `c++`
- Applies by ir: `PHI`, `SSA`
- Applies by keywords: `add_phi_arg`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect newly added or modified comments for text that is syntactically an executable statement.
  - Compare any commented statement with adjacent active code and determine whether it is a superseded alternative.
  - Ask what current invariant or design reason the comment conveys; if the answer is only historical, verify that version control preserves it and remove it.
  - After deletion, review the surrounding code to ensure any necessary explanation remains in prose.
- Counterexamples:
  - Pseudocode that explains an algorithm without masquerading as a disabled implementation alternative.
  - Intentionally disabled code accompanied by a current reason, applicability condition, and tracking reference.
  - A small code fragment in documentation that illustrates an API contract.
- Taste dimensions: `explicit_invariants`, `source_hygiene`
- Source intents: `hgcc:61874:9552b73f_5d1edbab`
- Related cards: `HG-EXP-525965FC4E45C107`, `HG-EXP-600F8C9299DF61D4`, `HG-EXP-8A4D96D116A8D7F2`, `HG-EXP-9A786843785D6327`, `HG-EXP-B5DCCB116CEDE0B2`

## `HG-EXP-6ED99B312B6819F3` - State non-null identity matches as one short-circuit predicate

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `nit`.
- Judgment: When side-effect-free accessor results are stable and a match requires a non-null left value equal to the right value, express the condition as \`left != null && left == right\`; a separate right-null test is redundant.
- Reviewer intent: Express the actual non-null identity requirement directly and remove logically redundant null checks and nesting.
- Desired quality: Concise, auditable matching logic with preserved short-circuit semantics and no redundant accessor checks.
- Rationale: Once the left value is non-null, equality can hold only when the right value is the same non-null value. Current GCC hits show \`SSA_NAME_VAR\` used with both explicit null checks and direct equality in other contexts, not the reviewed match, so they demonstrate API shape rather than a universal simplification rule.
- Scope: Direct SSA-variable identity tests where null is not a valid match and accessor calls are pure and stable.
- Applies by paths: `gcc/tree-ssa-loop*.cc`, `gcc/tree-ssa-loop-manip.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `SSA_NAME_VAR`
- Applies by change_kinds: `implementation`
- Checks:
  - Verify that both accessor evaluations are side-effect-free and stable for the duration of the expression.
  - Evaluate the four relevant cases—null left, non-null left with null right, equal non-null values, and unequal non-null values—and compare the original and simplified results.
  - Confirm that simplification removes only redundant tests or nesting, preserves short-circuit order, and does not remove distinct diagnostics or state changes.
- Counterexamples:
  - Two null results may be a valid match under a different contract, in which case the non-null-left predicate changes semantics.
  - Do not collapse conditions when an accessor has side effects, can change between evaluations, or when separate branches perform different actions.
- Taste dimensions: `local_consistency`, `test_oracle_quality`
- Source intents: `hgcc:62594:5239e561_6db99302`
- Related cards: `HG-EXP-525965FC4E45C107`, `HG-EXP-8C70DE425BEC72C0`

## `HG-EXP-6F129093E182F8F7` - Give Growing Feature Test Families a Clear Directory Owner

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `recommended`.
- Judgment: When multiple related optimization tests form a growing feature family, prefer a feature-owned subdirectory over leaving them intermingled in a broad language bucket.
- Reviewer intent: Make a growing feature-specific test family discoverable and clearly owned instead of intermingling it with unrelated language tests.
- Desired quality: A coherent test hierarchy in which related feature cases share an evident maintenance boundary.
- Rationale: Grouping related cases makes ownership visible, reduces path-level ambiguity, and lets maintainers reason about the family as a unit. The verification set contains no exact current-source match and only general testsuite guidance, so this remains a narrow project-organization taste.
- Scope: Growing Fortran loop-parallelization test families currently placed directly in a broad project test directory. The no-exact-hit verification record prevents treating the organization as an established current upstream rule.
- Applies by paths: `plugin/testsuite/gfortran.dg/hcc1/auto-loop-parallelize-1.f90`, `plugin/testsuite/gfortran.dg/hcc1/**/auto-loop-parallelize-*.f90`
- Applies by languages: `none`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `auto-loop-parallelize`
- Applies by change_kinds: `rename`, `test`
- Checks:
  - List every test added or moved by the patch and verify that feature-family members share one directory while unrelated tests remain under their existing owner.
  - Search testsuite drivers and support files for references to the old locations before accepting the move.
  - Run the parent language suite after the reorganization and compare the discovered test set to ensure that no case was lost or duplicated.
- Counterexamples:
  - An isolated test deliberately owned by an existing broad driver does not require a new subdirectory.
  - Do not move unrelated tests merely because they share a compiler front end or a broad optimization label.
- Taste dimensions: `focused_patches`, `ownership_clarity`
- Source intents: `hgcc:60141:86df83f9_8c04351f`
- Related cards: `HG-EXP-13AA45CA09B2478F`

## `HG-EXP-705EE1B207036145` - Remove obsolete eligibility machinery only with its policy

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Blocking review question; removal is required only after the counter and traversal are shown to have no independent purpose.`.
- Judgment: When a transformation's minimum-depth policy is removed, trace and delete its counter, traversal, and guard only after proving that none serves an independent legality or profitability requirement.
- Reviewer intent: Determine whether a depth-counting block still enforces an intentional rule and remove it with a discarded policy only when it has no independent purpose.
- Desired quality: Eligibility code containing no stale mechanisms while preserving justified correctness and profitability guards.
- Rationale: Leaving counting machinery after discarding its policy suggests a restriction that no longer exists and adds maintenance or compile-time cost. Removing it without tracing all uses can instead erase a legitimate guard. The no-exact-hit evidence cannot establish the current presence or purpose of the historical block.
- Scope: Loop-transformation patches that remove a minimum nesting-depth eligibility policy and modify the local machinery that computed it.
- Applies by paths: `gcc/tree-ssa-tensor-hoist.cc`, `gcc/tree-ssa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `depht`, `depth`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the threshold policy and enumerate every definition, update, and use of its depth counter.
  - Classify each guarded exit as correctness, profitability, diagnostics, or obsolete policy before deleting it.
  - After removal, search for the counter, threshold constant, and stale comments and require no policy-only remnants.
  - Exercise loop nests below, at, and above the former threshold and compare legality and profitability behavior.
  - If the guard remains, document its independent purpose and add a boundary test that would fail if it were removed.
- Counterexamples:
  - A depth guard required by a transformation legality invariant must remain even if an unrelated minimum-hoist policy is discarded.
  - A counter shared with another analysis cannot be deleted merely because one threshold check no longer uses it.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:59832:12ce36d6_951a6d39`
- Related cards: `HG-EXP-53EC44B903EE8E2E`, `HG-EXP-B4424FD6F9A3B9D2`

## `HG-EXP-70855C311F516874` - Trace the exact acquired resource across early exits

- Lifecycle: `active`; kind: `case_lesson`; generality: `subsystem`; enforcement: `must_fix when the diff or an established API contract shows that the helper retains responsibility for the exact acquired resource at an exit; otherwise establish ownership before requiring cleanup`.
- Judgment: For each resource acquired by a helper, every later exit at which responsibility remains local must release that exact resource, explicitly transfer it, or be covered by a lifetime owner already in force.
- Reviewer intent: Prevent early returns in plugin analysis helpers from bypassing cleanup of the exact local resource acquired earlier, without inferring ownership from separate state populated later.
- Desired quality: Leak-free, auditable, exactly-once cleanup for locally acquired resources while responsibility remains in the helper.
- Rationale: An exit can bypass an established cleanup operation even when another branch handles it correctly. Object identity matters: cleanup or lifetime management for a separate collection populated later does not discharge responsibility for a local result acquired earlier.
- Scope: Plugin C++ compiler-analysis helpers in loop-analysis and pattern-recognition source classes that allocate a local object or fill a local analysis-result collection before a possible return. The judgment applies only to the exact resource for which local cleanup responsibility is established; separately populated member state is excluded unless its own contract establishes the same responsibility.
- Applies by paths: `hcc1/*loop*.cc`, `hccx/*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `NONE`
- Applies by keywords: `compute_data_dependences_for_loop`, `free_data_refs`, `xmalloc`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate each allocation or result-producing analysis call touched by the diff, identify the exact local object it creates or fills, and find evidence for its cleanup responsibility in the API contract or nearby cleanup of that same object.
  - Starting immediately after each acquisition, enumerate every subsequent return in the helper and trace the same object to a matching release, explicit transfer, or already-active lifetime owner on each path.
  - When cleanup is delegated to a destructor or other common owner, inspect where that owner begins and ends and verify that it covers the earliest post-acquisition return and releases the exact object once.
  - Distinguish local analysis results from member or stored collections populated later, and verify each object's lifecycle independently.
  - If responsibility cannot be established from the diff or the relevant API contract, request ownership evidence before requiring a particular cleanup operation.
- Counterexamples:
  - An early return that occurs before the resource is acquired cannot bypass cleanup of that resource.
  - A borrowed result whose documented owner remains responsible does not require local release.
  - After an explicit ownership transfer, releasing the resource locally can cause duplicate cleanup.
  - A resource already covered by an active scope-bound, arena, or garbage-collected lifetime does not need branch-specific cleanup.
  - The presence of a later stored collection alone is not grounds to require local cleanup of that collection; its ownership must be established separately.
- Taste dimensions: `explicit_invariants`, `ownership_clarity`
- Source intents: `hgcc-plugin:63272:7f80c06c_8364091b`, `hgcc-plugin:63331:5438b4da_b02737ab`
- Related cards: `HG-EXP-FB833211492850AC`

## `HG-EXP-711A9348B89D9F60` - Keep Branch-Local Iterators Near First Use

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-priority advisory style guidance; treat as a nit unless broader scope creates a concrete maintenance hazard.`.
- Judgment: Declare and initialize a side-effect-free local immediately before its first use inside the only path that consumes it, unless an earlier use, shared path, or lifetime requirement justifies broader scope.
- Reviewer intent: Keep a local value's declaration aligned with the control-flow path that actually needs it, avoiding false signals about lifetime or relevance.
- Desired quality: Narrow local scope and declarations that reveal where values become relevant.
- Rationale: A prematurely scoped iterator adds cognitive load and can imply that its position or lifetime matters to earlier paths. Moving it is unsupported when initialization has effects or the object participates in shared cleanup. The current-source scan found no exact API hit, and the cited checklist supplies only general coding context rather than a universal declaration-placement rule.
- Scope: Branch-local iterator or helper values in loop-transformation code when initialization is side-effect-free and all uses occur in one later path.
- Applies by paths: `gcc/tree-ssa-loop-manip.cc`, `gcc/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `iterator`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate every use of the local and map each use to its basic block or lexical branch.
  - Verify that no earlier path, successor branch, or shared cleanup path consumes the value.
  - Inspect the initializer and destructor for side effects, ownership, locking, or cleanup obligations that require a wider lifetime.
  - After narrowing the declaration, compile the affected source and run the relevant loop tests to detect changed initialization or destruction behavior.
- Counterexamples:
  - Earlier code or multiple successor branches share the value.
  - Initialization performs observable work that must occur before the branch.
  - The local owns a resource whose destructor intentionally covers later exits or shared cleanup.
- Taste dimensions: `locality_and_scope`
- Source intents: `hgcc:62594:d6006b10_369bbad5`
- Related cards: `HG-EXP-227F1208987DB257`, `HG-EXP-846A3D170020679B`

## `HG-EXP-712B188934DD28AB` - Name Whole-Graph Helpers for Their Breadth

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory naming recommendation; require a rename only when declaration and call-site context genuinely conceal the helper's breadth.`.
- Judgment: When a helper iterates an entire collected call graph and computes per-function analysis state, its name should signal that multi-function breadth unless the surrounding interface already makes the scope unambiguous.
- Reviewer intent: Make a helper's name expose whole-graph traversal and multi-function analysis effects when callers cannot otherwise see that breadth.
- Desired quality: Helper names that let readers infer operational scope, analysis cost, and state effects at declarations and call sites.
- Rationale: A generic analysis name can be mistaken for a current-function operation, hiding traversal cost and broad state changes. Current verification found no exact upstream occurrence of the historical helper; the available call-graph reference establishes that all-function traversal is a meaningful scope distinction, not what any particular helper currently does.
- Scope: IPA helpers whose bodies traverse collected call-graph nodes and establish dominator-related state for multiple functions.
- Applies by paths: `plugin/hcc1/ipa_ifcombine.cc`, `**/ipa*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `IPA`
- Applies by keywords: `FOR_EACH_FUNCTION`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Inspect the helper body and classify its iteration domain as one function, a selected subset, or the complete collected function set.
  - List every analysis state mutation performed per visited function and inspect all call sites for whether that breadth is visible without opening the definition.
  - Compare the proposed scope signal with nearby helper naming conventions and add it only when it resolves a real ambiguity.
  - After renaming, search for the old identifier and build the affected translation unit to detect missed declarations or call sites.
- Counterexamples:
  - A helper operating only on the current function should not acquire an all-functions qualifier.
  - An enclosing class, namespace, or API may already make whole-graph scope unmistakable, making an additional qualifier redundant.
  - A traversal over a deliberately selected subset should not be named as though it processes every function.
- Taste dimensions: `explicit_invariants`, `evidence_for_cost_decisions`
- Source intents: `hgcc:60493:c5e64de8_8f21f4e2`
- Related cards: `HG-EXP-178C870086411B4D`

## `HG-EXP-714D9618AB3855BC` - Do Not Recheck a Proven Assertion Contract

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required localized simplification only after the non-null contract is independently proven`.
- Judgment: If an independently established IR contract guarantees an operand is non-null and a dominating \`gcc_assert\` documents that contract, omit a redundant null operand from the immediately following condition; keep the guard when null is supported or merely assumed.
- Reviewer intent: Keep control flow aligned with established IR invariants instead of simultaneously declaring an operand mandatory and treating its absence as recoverable.
- Desired quality: Concise conditions that express only unresolved decisions while assertions document independently proven invariants.
- Rationale: An assertion followed by a defensive-looking null branch communicates contradictory contracts and obscures the condition's real loop or CFG decision, but the assertion alone is not a release-mode proof because checking may be disabled.
- Scope: Limited to adjacent assertion-and-condition shapes in GCC-backed CFG or loop code with an independently verifiable non-null contract. Current exact source evidence confirms \`gcc_assert\` as an active idiom but does not establish the basic-block contract required for this simplification.
- Applies by paths: `hclog/hygon-logger-gcc.h`, `hclog/*.h`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`
- Applies by keywords: `gcc_assert`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm that the \`gcc_assert\` dominates the condition and that the operand cannot be reassigned or invalidated between them.
  - Trace every producer and caller of the operand to an API or IR contract that independently guarantees non-nullness; do not treat the assertion itself as proof.
  - Evaluate the code with checking disabled and verify that the remaining condition and its right-hand operands are safe under every supported input.
  - Run focused CFG and loop cases in both checking-enabled and checking-disabled builds after removing the duplicate guard.
- Counterexamples:
  - The API documents null as a valid sentinel or recoverable state.
  - The assertion is the only evidence of non-nullness and a release build can receive null.
  - Control flow, mutation, or macro expansion between the assertion and condition can invalidate the operand or change what the two expressions test.
- Taste dimensions: `explicit_invariants`, `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:62519:212a5126_36bfa26e`
- Related cards: `HG-EXP-26D142CF35EA666C`, `HG-EXP-2AF873D82EFFBDA6`, `HG-EXP-3A31356F9C469F4D`, `HG-EXP-525965FC4E45C107`

## `HG-EXP-722E0972E8AA54F1` - Expose operand roles and direction in dominance predicate names

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Considered readability and misuse-prevention recommendation.`.
- Judgment: Name a CFG or SSA dominance predicate so its operand roles and dominance direction are apparent at call sites, especially when one operand is represented indirectly by an SSA definition block.
- Reviewer intent: Prevent reversed dominance reasoning and later misuse by making a correctness-sensitive predicate readable as a precise relation at each call site.
- Desired quality: Predicate names that encode the subject, reference operand, and direction of directional CFG relationships.
- Rationale: Dominance is directional, and a generic verb does not reveal which block dominates which or that an SSA operand contributes its definition block. The frozen current-source search found no exact helper hit, so this card preserves a narrow naming lesson rather than asserting that either historical helper name exists upstream.
- Scope: Local predicates whose exact contract tests whether the definition block of an SSA name dominates a supplied basic block.
- Applies by paths: `gcc/tree-ssa-loop-manip.cc`, `gcc/tree-ssa-loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `SSA`
- Applies by keywords: `block_dominated_by_ssa_def`, `check_dominate`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - Read the predicate implementation and express its relation as a subject, direction, and reference operand before assessing the name.
  - Substitute each call site's actual operands into that relation and check whether the name can be read without mentally reversing them.
  - Search neighboring dominance helpers for established naming grammar, then verify that any rename updates every declaration and call site consistently.
- Counterexamples:
  - A generic relation helper accepts an explicit dominance direction and equally typed block operands, so encoding one fixed operand arrangement in its name would be false.
  - A stable public interface already has a well-documented name and renaming it would impose compatibility cost disproportionate to the local clarity gain.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:62594:6a4a6764_040824f3`

## `HG-EXP-7294F784D042E461` - Keep loop-edge terminology aligned with the API

- Lifecycle: `active`; kind: `invariant`; generality: `subsystem`; enforcement: `Require correction when a changed comment assigns the wrong CFG role to the API result; treat it as documentation-only unless executable code also uses the wrong edge.`.
- Judgment: When documentation describes an edge returned by loop_latch_edge, it must identify that edge as the loop latch edge rather than as a different CFG edge.
- Reviewer intent: Prevent CFG maintenance mistakes by making nearby documentation name the same edge that the code actually obtains.
- Desired quality: Comments and identifiers that accurately describe the loop edge used for PHI or CFG operations.
- Rationale: Incorrect edge terminology can lead a maintainer to infer the wrong PHI predecessor or control-flow role. Current GCC documentation explicitly defines loop_latch_edge as returning the latch edge, and current source uses it to obtain a PHI argument from that edge.
- Scope: Loop and CFG documentation tied directly to loop_latch_edge, including comments explaining PHI arguments selected from that edge.
- Applies by paths: `**/*loop*.cc`, `hcc1/tree-ssa-loop-matrix-exp.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`, `PHI`
- Applies by keywords: `loop_latch_edge`
- Applies by change_kinds: `documentation`
- Checks:
  - For each changed comment adjacent to loop_latch_edge, trace the returned edge into its consumer and identify its CFG role.
  - When the edge selects a PHI argument, compare the comment's predecessor name with the edge passed to PHI_ARG_DEF_FROM_EDGE or the equivalent accessor.
  - Search nearby comments and identifiers for inconsistent names for the same edge.
  - Confirm that a terminology-only correction does not alter executable statements.
- Counterexamples:
  - The text uses a similar word in an unrelated process-launching context.
  - The comment describes loop_preheader_edge or another explicitly different edge.
  - A general discussion of backedges is not claiming to name the specific result of loop_latch_edge.
- Taste dimensions: `terminology_precision`, `comment_code_alignment`
- Source intents: `hgcc-plugin:63090:acf333a1_bcf2a13b`
- Related cards: `HG-EXP-30DC562D27E83E57`, `HG-EXP-D444765110C09169`

## `HG-EXP-72C495D9B15D3256` - Comment new nontrivial struct-reorganization helpers

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Make a direct maintainability request for a nearby purpose comment in the matching new-helper shape; the evidence does not establish a general approval gate or additional contract, caller-audit, or testing requirements.`.
- Judgment: When a struct-reorganization implementation adds a helper whose high-level role is not evident from its name and signature, add a concise function-level comment describing that role.
- Reviewer intent: Make a newly introduced nontrivial helper easier to understand by placing a concise function-level comment at its definition.
- Desired quality: Readers can identify a new helper's high-level role without reconstructing it from branching tree-manipulation logic.
- Rationale: Two source threads request comments for newly added helpers containing nontrivial tree-reference logic. Replies report that comments were added, but the captured revisions do not show their wording. This supports a nearby purpose comment for the matching patch shape, not an exhaustive contract format, caller audit, testing requirement, or rule for every helper.
- Scope: New nontrivial tree-reference helper definitions in C++ IPA structure-reorganization implementation files when no adjacent comment explains their high-level role.
- Applies by paths: `plugin/hcc1/ipa-struct-reorg*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `MEM_REF`, `COMPONENT_REF`, `NULL_TREE`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify helper definitions added by the matching diff and inspect whether each helper's high-level role is evident from its name, signature, and surrounding code.
  - For a new helper with branching, special cases, or non-obvious result selection, check for an adjacent function-level comment that states its high-level purpose.
  - Compare the comment with the visible implementation for accuracy, while keeping any separate contract, caller, or testing concern outside this lesson unless the new diff supplies independent evidence.
- Counterexamples:
  - A one-line accessor whose purpose is already evident from its name, signature, and local context does not benefit from a comment that merely restates them.
  - A patch that only changes the body of an existing helper is outside the evidenced new-helper patch shape.
- Taste dimensions: `local_reasoning`
- Source intents: `hgcc:59977:db2866fb_98cb9632`, `hgcc:61074:5b407765_67428fc5`
- Related cards: `HG-EXP-12098FE1FF69E628`, `HG-EXP-509FE064144DB5AC`, `HG-EXP-517656659B831870`, `HG-EXP-E100EEF1773F93BC`, `HG-EXP-EAA8F8574D726D5E`, `HG-EXP-EE70F1F92250F792`

## `HG-EXP-72CE2629D86FC133` - Remove bare TODOs that add no action

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `suggestion`.
- Judgment: In a changed declaration block, suggest removing a TODO that only names the adjacent live configuration item and states no unfinished action or constraint; this local cleanup does not establish a repository-wide default or ownership rule.
- Reviewer intent: Keep changed configuration-declaration blocks free of bare maintenance markers that do not describe unfinished work beyond the adjacent live declaration.
- Desired quality: Comments near live declarations either explain a concrete remaining action or current constraint, or are removed when they add no information.
- Rationale: A feature-name-only TODO does not tell a maintainer what remains to be done and can make the status of adjacent live code ambiguous. The evidence supports reviewing the immediate comment-and-declaration pattern, but not searching the wider implementation, inferring configuration defaults, or requiring build validation.
- Scope: Changed C++ declaration blocks in IPA plugin implementation files where a bare TODO is adjacent to a live configuration declaration for the same feature.
- Applies by paths: `hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `TODO`
- Applies by change_kinds: `implementation`
- Checks:
  - Within the changed declaration block, identify any TODO adjacent to a live declaration for the same feature.
  - Read the comment and its immediate diff context; if it states no missing behavior, completion condition, or current constraint beyond the declaration, suggest deleting it.
  - If the immediate context does not establish redundancy, ask what work remains or suggest clarifying the comment without requiring a wider search or build.
- Counterexamples:
  - The TODO identifies a concrete behavior that remains unimplemented or a condition under which the work will be complete.
  - The nearby comment explains a current constraint or surprising declaration choice that the code alone does not convey.
- Taste dimensions: `actionable_maintenance_notes`
- Source intents: `hgcc-plugin:63210:f7b34921_4f96f3e5`
- Related cards: `HG-EXP-0536E42A85AE5841`, `HG-EXP-864AB9C7FD5FEB17`

## `HG-EXP-731AF665BCEF5410` - Remove behaviorless conditional returns

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `required only after identical outcomes and absence of condition or path side effects are demonstrated`.
- Judgment: If a conditional's taken path and its side-effect-free fallthrough produce the same return value and no other state change, remove the conditional; retain it whenever evaluating the condition or either path has an observable effect.
- Reviewer intent: Prevent dead decision points from implying a mode distinction that does not exist.
- Desired quality: Control flow in which every retained condition changes an observable result, state, or required evaluation effect.
- Rationale: A behaviorless condition makes readers search for a nonexistent policy distinction and may conceal unfinished logic. The judgment remains case-specific because the frozen upstream snapshot contains no exact counterpart and the available authoritative pages do not establish this particular branch shape.
- Scope: A conditional immediately followed by an unconditional identical return in a plugin IPA predicate, with no path-specific or condition-evaluation effects.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `return`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate calls, volatile reads, assertions, traps, diagnostics, and state changes caused by evaluating the condition itself.
  - Build a two-row truth table for the condition and record the returned value and mutated state on the taken and fallthrough paths; flag the branch only when both rows are identical after condition evaluation.
  - Inspect surrounding control flow and callers for a documented mode distinction or required evaluation effect before deleting the condition.
  - After removal, compile the affected code and run existing tests that exercise both former truth values.
- Counterexamples:
  - A condition that calls a stateful function, performs a volatile access, emits a diagnostic, or can intentionally trap is not behaviorless merely because both paths return the same value.
  - A branch that changes state before converging on an identical return value still represents behavior and must not be removed under this judgment.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:64107:362b7b2f_5778d03a`
- Related cards: `HG-EXP-293F4185DC879BD8`, `HG-EXP-327F996E7D836190`, `HG-EXP-36E6FB88701188FD`, `HG-EXP-684CCF018A56E0FC`, `HG-EXP-A60949E93839373F`, `HG-EXP-D802D09A931FBABF`, `HG-EXP-E69DCDB48E9CB7D2`

## `HG-EXP-752B7876AA1F6159` - Explain non-obvious memory-SSA preservation branches

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Direct maintainability request; require a rationale when the preservation invariant is not evident from established helpers or local structure.`.
- Judgment: When a transformation adds a declaration-specific branch to copy a CLOBBER or rewire virtual operands, explain the lifetime or memory-ordering invariant it preserves rather than narrating only the statements being copied.
- Reviewer intent: Document the semantic invariant behind declaration-specific CLOBBER duplication and virtual-operand handling, including why other declaration forms follow a different path.
- Desired quality: Maintainable GIMPLE transformations whose lifetime, alias, and memory-SSA preservation logic is resistant to accidental removal or overgeneralization.
- Rationale: Mechanics-only comments make an unusual branch look redundant and invite removal, reordering, or extension to unsupported declaration forms. Authoritative material confirms that VDEF/VUSE placement and SSA updates can be correctness-sensitive, but the current-source record has no exact hit and does not verify this plugin path or its final comment.
- Scope: Replacement-declaration branches in GIMPLE passes that explicitly preserve CLOBBER and memory-SSA relationships.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/tree-reference-argument-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `CLOBBER`, `VAR_DECL`, `VDEF`, `VUSE`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the original declaration, replacement declaration, CLOBBER, VDEF, and VUSE relationships and state which lifetime or alias property would fail without the branch.
  - Compare the non-field and field paths and verify that the rationale explains why their preservation mechanisms differ.
  - Compile a focused case with SSA checking enabled and compare pre-pass and post-pass dumps for CLOBBER ordering and virtual-operand placement.
  - Read the comment without the surrounding implementation and verify that it answers why the branch exists, not merely what the next line does.
- Counterexamples:
  - A direct call to a standard SSA-update helper whose purpose and preconditions are evident does not need a restatement of its mechanics.
  - A declaration form with no corresponding lifetime marker or virtual operand should not receive a copied CLOBBER merely for symmetry.
  - A field-specific path governed by a different representation is not evidence that the non-field branch should be generalized.
- Taste dimensions: `explicit_invariants`, `maintenance_resilience`
- Source intents: `hgcc:59504:b796e6d5_12b56055`
- Related cards: `HG-EXP-8A4D96D116A8D7F2`

## `HG-EXP-75A89CA84FFC6781` - Explain an opaque processor-model number at its assignment

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory maintainability suggestion; do not require an additional comment when the value is already self-explanatory or locally mapped.`.
- Judgment: When a compiler build-setup script assigns a bare numeric processor-model value that is later embedded in compiler or package identity, give the value an adjacent semantic label unless an equally local mapping already makes it clear.
- Reviewer intent: Make the meaning of an otherwise opaque numeric processor-model assignment visible next to that assignment.
- Desired quality: Build metadata whose processor-model component can be interpreted and updated without guessing what a bare number denotes.
- Rationale: An unexplained numeric component embedded in version and packaging strings is difficult to validate or update because the script supplies no semantic cue. One supplied review directly requests a nearby model explanation. The other source lacks a supplied antecedent and cannot establish recurrence, while the supplied revisions do not show the reported follow-up edit.
- Scope: Compiler build-setup shell changes that assign an opaque numeric processor-model value and interpolate it into compiler or package identity.
- Applies by paths: `build-script/build-setup.sh`, `**/build-setup.sh`
- Applies by languages: `shell`
- Applies by ir: `CONFIGURE`, `TARGET`
- Applies by keywords: `cpu_model`, `--with-pkgversion`
- Applies by change_kinds: `build`, `script`
- Checks:
  - In a changed build-setup script, locate a bare numeric processor-model assignment and trace its expansions into compiler-version or package-identity fields.
  - Inspect the assignment and nearby definitions to determine whether the model is already identified by a symbolic value or an unambiguous local mapping.
  - When the value is opaque, verify that an adjacent explanation names the intended processor model rather than merely repeating the number.
  - Check every version and packaging use of the value for consistent interpolation, and review the value and explanation together when either changes.
- Counterexamples:
  - A symbolic assignment whose value already names the processor model needs no comment that merely repeats it.
  - A numeric value covered by an immediately adjacent, unambiguous mapping does not need duplicate prose.
  - A numeric processor selector used only inside compiler dispatch logic, rather than in build or package identity, is outside this patch shape.
- Taste dimensions: `local_consistency`, `role_legibility`, `maintenance_clarity`
- Source intents: `hgcc:57561:480d4c47_a8d98679`, `hgcc:57907:ffc64a31_24583a18`
- Related cards: `HG-EXP-65911DF37B5AD685`

## `HG-EXP-75CBF2DCB965FE9D` - Make motivating examples exhibit their defining preconditions

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Non-blocking documentation question that becomes a correction when the example claims to demonstrate a condition it does not contain.`.
- Judgment: When a pass overview uses an example to motivate a transformation, the example should visibly contain every defining eligibility pattern claimed by the surrounding explanation.
- Reviewer intent: Make explanatory examples a checkable map from documented eligibility conditions to the transformation they motivate.
- Desired quality: Documentation that lets maintainers identify why an example qualifies and how the described optimization follows.
- Rationale: An example that omits its claimed trigger cannot teach readers when the transformation applies or why its intermediate representation is needed. The supplied vectorization reference confirms that SLP groups isomorphic operations, but the frozen source search found no exact hit for the historical example and does not prove a current documentation defect.
- Scope: Changed overview comments in loop-distribution or vectorization sources that use an example to explain a newly described eligibility pattern.
- Applies by paths: `gcc/tree-loop-distribution.cc`, `gcc/tree-*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `SLP`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - List each eligibility condition asserted by the changed prose and identify the exact operation or data-access pattern representing it in the example.
  - Trace the example from its initial loop through any temporary data and distributed loops; fail the check if the stated trigger cannot be distinguished from generic loop distribution.
  - Ask whether the example is intentionally schematic; if so, require that label and place the eligibility-demonstrating example or explanation nearby.
- Counterexamples:
  - An example is explicitly labeled schematic and is used only to explain generic loop fission, without claiming to demonstrate the new eligibility rule.
  - A separate adjacent example already demonstrates the defining trigger and the overview example clearly refers to it.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:62809:008b03d1_0eb52b54`
- Related cards: `HG-EXP-AE6F912F62C09D44`, `HG-EXP-C529B61E080800C8`

## `HG-EXP-7660710CAAC0A325` - Use a Set for a Membership-Only Matching Question

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Requested simplification after the membership-only contract is demonstrated.`.
- Judgment: When a loop-matching path asks only whether an outer induction value occurs among inner initial values, store those initial values directly in a hash_set and perform the membership query without constructing richer records.
- Reviewer intent: Represent a loop-matching question with the smallest container whose semantics directly express that question.
- Desired quality: A direct membership algorithm whose representation matches the information actually queried.
- Rationale: A direct set exposes the decision being made and avoids carrying unrelated state through the query. Frozen current sources show hash_set\<tree\> as an available GCC idiom, but they do not establish that this particular matching path has membership-only semantics; consumers and required ordering or multiplicity must be audited first.
- Scope: A loop carried-variable matching path whose sole downstream question is whether an outer induction value belongs to the set of inner initial values.
- Applies by paths: `**/*unroll*.cc`, `hcc1/tree-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `hash_set`
- Applies by change_kinds: `implementation`
- Checks:
  - List every downstream operation on the collected inner values and verify that each is an equality or membership query.
  - Verify that duplicate count, insertion order, associated step values, types, and producers do not affect the decision.
  - Replace the richer representation with hash_set\<tree\> and compare selected and rejected loops using the existing dump or test oracle.
  - Include cases with repeated initial values and multiple inner induction variables to confirm that set semantics are sufficient.
- Counterexamples:
  - A downstream consumer depends on duplicate count or stable iteration order.
  - The match requires a value's step, type, producer, or other property in addition to its initial value.
  - The container participates in diagnostics whose ordering is part of a supported oracle.
- Taste dimensions: `local_consistency`, `test_oracle_quality`
- Source intents: `hgcc-plugin:63219:065862e0_4cbbb87f`
- Related cards: `HG-EXP-8E3507ED309C13D8`, `HG-EXP-E57CBBFA05502232`

## `HG-EXP-778EA28B58D5D003` - Remove overwritten loop-index initialization

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `should-fix cleanup when the initializer is proven dead`.
- Judgment: Remove a pre-loop initializer that is overwritten before any read, and express the control variable's actual initial state at the loop boundary.
- Reviewer intent: Make a loop index's first visible value match its first meaningful runtime value.
- Desired quality: Loop control without dead assignments or misleading dependence on a collection length.
- Rationale: A dead length-derived initializer implies runtime significance when it may exist only to obtain a type, obscuring the loop's true state. The historical reply did not demonstrate resolution of the targeted pattern, and frozen current-source verification found no exact API hit; the judgment therefore remains case-specific and limited.
- Scope: C++ loop indices initialized from a container length solely for type deduction and overwritten before their first read.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-branch-reorder.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `reorder_chain`, `length`
- Applies by change_kinds: `implementation`
- Checks:
  - Perform a def-use trace from the pre-loop assignment through the loop header and confirm that no path reads the initial value.
  - Delete the redundant assignment or relocate the declaration in a review experiment, then compile the affected translation unit.
  - Recheck the resulting index type so removal of a type-deduction device does not introduce a conversion defect.
- Counterexamples:
  - The pre-loop value is used before reassignment or remains observable when control bypasses the loop.
  - The initializer establishes a sentinel that the loop condition or post-loop code intentionally consumes.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63087:6dc1ddf6_e8726413`
- Related cards: `HG-EXP-4F2C9F0DC174AB7A`, `HG-EXP-5F6C4FED563FA8AA`, `HG-EXP-8199F1403650BF3B`, `HG-EXP-AF741C21FAE1336A`, `HG-EXP-F859C68301A8572B`

## `HG-EXP-77D8F4D4C1009D10` - Require a consumer contract before stripping NOPs

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required local simplification before acceptance, without evidence of a correctness-blocking failure.`.
- Judgment: Do not apply STRIP_NOPS to an address tree merely because it follows build_fold_addr_expr; retain the normalization only when the consumer contract or a demonstrated input requires it.
- Reviewer intent: Keep expression-analysis pipelines limited to transformations required by the next consumer rather than adding normalization by habit.
- Desired quality: A minimal, explicit tree-representation pipeline whose normalization steps each have a demonstrated purpose.
- Rationale: A redundant normalization step adds work and implies a representation precondition that may not exist. Current upstream evidence shows build_fold_addr_expr used without adjacent stripping and STRIP_NOPS used under a distinct alias-analysis contract, demonstrating that the operations are context-dependent but not proving redundancy in another pipeline.
- Scope: Address-expression construction followed by local analysis in which the extra stripping step has no documented contract or observed effect. The evidence does not establish a GCC-wide rule about either API.
- Applies by paths: `hcc1/aremap-utils.cc`, `hcc1/*-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `DR_REF`, `STRIP_NOPS`, `build_fold_addr_expr`
- Applies by change_kinds: `implementation`
- Checks:
  - Document the tree form produced by build_fold_addr_expr and the exact form accepted by the immediate consumer.
  - Exercise representative NOP-wrapped and already-normalized inputs with and without STRIP_NOPS, comparing checking-build results and relevant dumps.
  - Search analogous current call sites for the two APIs, but treat their usage as context evidence rather than proof that either composition is mandatory.
- Counterexamples:
  - Keep STRIP_NOPS when the consumer explicitly requires a canonicalized operand or tests demonstrate different behavior without it.
  - Do not infer that STRIP_NOPS is generally redundant from call sites where build_fold_addr_expr happens to be consumed directly.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63087:d085e860_8dde7753`
- Related cards: `HG-EXP-9B3162535E6AED62`, `HG-EXP-E268FB386DD8F2D5`

## `HG-EXP-78F476054E9F643B` - Use iterator end state for existence-only GSI checks

- Lifecycle: `active`; kind: `heuristic`; generality: `gcc_domain`; enforcement: `advisory simplification after the iterator invariant and existence-only purpose are verified`.
- Judgment: When code only asks whether a standard GSI sequence is nonempty, test the start iterator's end state directly; retrieve or traverse statements only when their contents affect the result.
- Reviewer intent: Express GSI sequence existence directly instead of retrieving or traversing statements that the decision does not inspect.
- Desired quality: A predicate that states sequence nonemptiness through the documented iterator contract without incidental control flow.
- Rationale: Under the standard GSI contract, a non-end start iterator establishes that an entry exists, so fetching a statement and testing it for null adds control flow without information. Current source uses gsi_end_p both as an empty-sequence test and as the guard before statement retrieval. The sampled current hits do not include gsi_start_nonvirtual_phis, so its conformance to the same contract must still be confirmed at the review site.
- Scope: Existence-only predicates over standard GIMPLE statement or PHI iterator sequences, including nonvirtual-PHI sequences.
- Applies by paths: `hcc1/ipa-branch-reorder.cc`, `hcc1/ipa-*.cc`, `gcc/*.cc`, `gcc/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `PHI`, `SSA`
- Applies by keywords: `gsi_end_p`, `gsi_start_nonvirtual_phis`, `gsi_stmt`
- Applies by change_kinds: `implementation`
- Checks:
  - Determine whether the result depends only on sequence emptiness or on any property of an element.
  - Inspect the current start-iterator contract and confirm that every non-end position has a valid current statement.
  - Compare the result for empty and nonempty sequences before replacing traversal with a direct gsi_end_p test.
  - Exercise zero, one, and multiple nonvirtual PHIs, plus a block containing only virtual PHIs, to verify the intended predicate.
- Counterexamples:
  - Retain traversal when statement kind, operands, ordering, or side effects affect the decision.
  - Do not apply the simplification to an iterator API that permits a non-end sentinel without a valid current element.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc-plugin:63087:ed3fc117_1a8a32c5`
- Related cards: `HG-EXP-326B8AD4D3367BBA`, `HG-EXP-39D4D313BA9E92A2`, `HG-EXP-E57CBBFA05502232`

## `HG-EXP-799A58107A6DD9DB` - Expose the data-reference subject in a narrow support predicate

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-severity advisory naming suggestion.`.
- Judgment: For a local predicate that accepts \`data_reference\` operands and filters their \`TREE_CODE\` shapes, include the data-reference subject in the name when a generic support name obscures that role.
- Reviewer intent: Make a local predicate's data-reference subject apparent at its call sites.
- Desired quality: A local predicate name that reflects that it filters supported tree shapes for data-reference operands.
- Rationale: A predicate operating only on the supported shapes of two data references has a narrower subject than a generic tree-code support name conveys. The supplied convention records support identifier form and local naming consistency, but the subject-bearing preference itself is established only by this reviewed predicate shape.
- Scope: Local loop-analysis predicates with \`data_reference\` parameters that accept only a narrow set of \`TREE_CODE\` shapes.
- Applies by paths: `gcc/*loop*.cc`, `gcc/tree-loop-group-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `supported_tree_code_p`, `data_reference`, `TREE_CODE`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Read the predicate's signature and body and confirm whether it specifically filters tree shapes for data-reference operands.
  - At changed call sites, compare the generic and subject-bearing names and check that the chosen terminology matches nearby data-reference code.
  - After a rename, search the changed files for the old identifier and verify that every declaration, definition, and call was updated.
- Counterexamples:
  - Retain a broad support name when the predicate genuinely classifies tree codes without a data-reference-specific boundary.
  - Do not repeat the subject when an enclosing type or namespace already makes it unambiguous at every call site.
- Taste dimensions: `api_subject_clarity`, `local_consistency`
- Source intents: `hgcc:63074:c87d835b_13195f3e`
- Related cards: `HG-EXP-3180F36FECA1171B`, `HG-EXP-3C82E90AC2A62B3F`, `HG-EXP-6A1735D9F146340B`, `HG-EXP-8C70DE425BEC72C0`, `HG-EXP-9540FE1D0D955CC0`, `HG-EXP-9A7ED6F70F96B50A`, `HG-EXP-A15637855343F832`, `HG-EXP-BFA0597AE4205BA3`, `HG-EXP-F6B68A3DB73D6582`

## `HG-EXP-7D06CA33724397A4` - Document edge-sensitive PHI resolution in value helpers

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor documentation correction; request a contract that states the edge-sensitive resolution actually performed.`.
- Judgment: If a helper resolves a nominal return value through a defining PHI, its contract should state that the supplied incoming edge selects the returned PHI argument. It should also describe the non-PHI case and any edge or SSA preconditions.
- Reviewer intent: Expose when a nominal return operand is resolved through SSA and an incoming CFG edge so callers understand which value they receive.
- Desired quality: A precise helper contract that describes nontrivial value resolution, its control-flow input, and its fallback behavior.
- Rationale: Such a helper may return an edge-selected incoming value rather than the operand visible in the return statement. Calling it a simple accessor hides a semantic assumption that can cause wrong-edge use. Frozen upstream source contains no exact helper hit; authoritative SSA material establishes PHI-to-edge correspondence but not the existence or current contract of this custom helper.
- Scope: IPA helpers that derive a returned SSA value using a defining PHI and caller-supplied control-flow context. The no-exact-hit evidence limits this to analogous helper contracts rather than a current upstream API claim.
- Applies by paths: `gcc/ipa-*.cc`, `gcc/ipa-branch-outline.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `PHI`, `SSA`, `IPA`
- Applies by keywords: `GIMPLE_RETURN`, `GIMPLE_PHI`, `gimple_phi_arg_def`, `gimple_phi_arg_edge`
- Applies by change_kinds: `documentation`, `implementation`, `interface`
- Checks:
  - Trace the nominal return operand to its defining statement and record behavior for PHI and non-PHI definitions.
  - For a PHI definition, verify that the supplied edge is matched to the corresponding PHI argument before that value is returned.
  - Compare the function comment with the traced behavior, including edge preconditions, fallback behavior, and the meaning of the result.
  - Inspect every caller to confirm that it supplies an edge entering the relevant PHI block; test distinct predecessor values if behavior changes.
- Counterexamples:
  - A trivial accessor that always returns the return-statement operand does not need an expanded PHI-resolution narrative.
  - A helper that never accepts an edge and never inspects a PHI should not claim edge-sensitive semantics.
  - Documenting PHI resolution is insufficient if callers may supply an unrelated edge and the contract omits that precondition.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59464:9baa1e92_03fedc41`
- Related cards: `HG-EXP-50651061E6150F1C`, `HG-EXP-E8A708E609F8EEB2`

## `HG-EXP-7E3155184B335C75` - Keep Parallel Call-Escape Updates Together

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `non_blocking_readability_nit`.
- Judgment: When one control-flow branch applies equivalent escape propagation to call arguments and the call result under the same guard, place those updates next to one another unless a data or control dependency requires their separation.
- Reviewer intent: Protect the visibility of a shared call-boundary invariant by grouping semantically parallel input and output propagation while preserving control and data dependencies.
- Desired quality: Locally coherent, behavior-preserving escape-analysis control flow whose shared conditions are apparent to maintainers.
- Rationale: Adjacency makes the shared call-boundary invariant easier to inspect and reduces the risk that a later change updates only one propagation path. Readability does not justify regrouping paths with different ordering or execution requirements.
- Scope: Plugin-local IPA escape-analysis branches that handle both inputs and outputs of the same external call. The frozen upstream search found no exact API hit, so this remains a narrow historical organization lesson rather than evidence about current upstream GCC layout.
- Applies by paths: `plugin/hcc1/*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `escape`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare the predicates and enclosing control-flow edges for argument and result propagation; apply the judgment only if they are equivalent.
  - Trace reads, writes, side effects, early exits, and intervening state to prove that regrouping does not change execution order or behavior.
  - After regrouping, inspect the branch as one unit and run the affected escape-analysis tests to confirm unchanged results.
- Counterexamples:
  - Argument and result propagation use different guards, depend on intervening state, or must execute in a fixed order.
  - One operation belongs to a distinct error or exceptional path, so adjacency would imply a false invariant.
- Taste dimensions: `local_coherence`, `explicit_invariants`, `behavior_preservation`
- Source intents: `hgcc:60173:d18cceb4_88ab6149`

## `HG-EXP-7EF87F5629AC1575` - Document Opaque IPA State Members After Identifying the Target

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Non-blocking documentation request after the target and semantic gap are confirmed; escalate only when the missing explanation conceals a correctness or ownership invariant.`.
- Judgment: For each new or materially changed IPA bookkeeping member whose name, type, and surrounding documentation do not make its semantics clear, first identify the exact target, then add a concise comment describing the represented state and the lifecycle or invariant needed by its consumers.
- Reviewer intent: Keep newly changed optimization state understandable by resolving which declaration is under review and making non-obvious semantics, ownership, and lifecycle explicit.
- Desired quality: Self-documenting IPA state whose role, units, ownership, valid values, transitions, population, clearing, and interpretation can be understood without reconstructing them from distant uses.
- Rationale: Opaque counters, flags, pointers, and statement collections can be updated or interpreted incorrectly. Usage analysis is necessary both to document their real semantics and to avoid assigning a defect to every adjacent member when a review locator is ambiguous.
- Scope: New or materially changed flags, counters, pointers, collections, and similar bookkeeping members in C++ IPA structure-reorganization headers; unrelated legacy members remain outside scope unless their semantics also change.
- Applies by paths: `**/ipa-*.h`, `hcc1/include/ipa-struct-reorg.h`, `plugin/hcc1/include/*.h`, `plugin/hcc1/include/ipa-struct-reorg.h`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `cmpcluster_num`, `pc_gptr`, `reorg_stmts`, `srfield`
- Applies by change_kinds: `interface`
- Checks:
  - Map the review anchor to the changed declarations and determine which member is the intended target; do not assume that every adjacent member is defective.
  - For each new or materially changed member, inspect its name, type, nearby comment, and enclosing type documentation for its role, units, ownership, state transitions, and valid-value invariant.
  - Trace initialization, writes, reads, clearing, and destruction for each plausible target and summarize its lifecycle.
  - Confirm that existing nearby or enclosing documentation does not already state the required semantics.
  - Validate any proposed comment against observed uses and ensure it explains semantics rather than restating the declaration.
  - Limit the finding to introduced or materially redefined members unless the patch also changes the semantics of adjacent state.
- Counterexamples:
  - A conventional name and type, together with the enclosing type documentation, already make the member's role and lifecycle unambiguous.
  - A nearby comment already states a sufficient invariant for the exact member.
  - The review anchor remains ambiguous after usage analysis; preserve the issue as a question instead of asserting defects in multiple members.
  - An opaque legacy member is untouched and its semantics are not changed by the patch.
- Taste dimensions: `documentation_precision`, `explicit_invariants`, `focused_patches`, `ownership_clarity`
- Source intents: `hgcc-plugin:63210:afc0722d_64fd3863`, `hgcc:60174:231f1451_6a6deb79`
- Related cards: `HG-EXP-19F9E2E4C644B176`, `HG-EXP-4D4476CD03A76525`, `HG-EXP-6A1735D9F146340B`, `HG-EXP-A533E263EFC407B9`, `HG-EXP-CD82A37C1D7D5BFD`, `HG-EXP-E5428ACFD03A8A20`

## `HG-EXP-800CF6BAFC014ABE` - Do not use discarded work as a type hint

- Lifecycle: `active`; kind: `smell`; generality: `gcc_domain`; enforcement: `advisory`.
- Judgment: When a loop variable's initializer is overwritten before any read, declare it with an appropriate explicit type at the loop and initialize it to the value actually consumed; do not evaluate an API merely to obtain a deduced type.
- Reviewer intent: Expose a loop's real initial state and remove a fake data dependency introduced solely for type deduction.
- Desired quality: Intentional initialization with no dead computation and a declaration that communicates the value the loop actually consumes.
- Rationale: An immediately overwritten initializer performs needless work and implies that its value matters. The frozen current-source hits show direct signed and unsigned declarations rather than establishing one universal index type, so this judgment targets discarded initialization, not a blanket type choice.
- Scope: C++ loop indices over GCC tree operands where a pre-loop initializer is replaced before its first read.
- Applies by paths: `gcc/**/*.cc`, `hcc1/*.cc`, `hcc1/aremap-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `TREE_OPERAND_LENGTH`, `auto`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace def-use from the declaration through the loop header and confirm the initializer is overwritten before every possible read.
  - Check that removing the initializer expression cannot remove side effects or required validation.
  - Choose an explicit replacement type only after comparing it with the loop bound and indexed API.
  - Compile with the applicable warnings and run the affected tests after simplifying the declaration.
- Counterexamples:
  - The initialized value is read on an early-exit or conditional path before the loop assignment.
  - The declaration carries state into the loop instead of being unconditionally reset.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc-plugin:63087:04792d89_b813e24c`, `hgcc-plugin:63087:a7edc047_c3991be8`, `hgcc-plugin:64799:4954e9e9_5f24ead2`
- Related cards: `HG-EXP-1E8B4BCE24FA0709`, `HG-EXP-22565A9FB4E198AE`, `HG-EXP-54898A00A8E273A7`, `HG-EXP-BF4F8AD39BC03F7B`, `HG-EXP-CDE8E57AAFE04CA4`

## `HG-EXP-8022CE2A12386A8B` - Limit a reported comment typo to the identified correction

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Request only the identified token-level correction after it is located and shown to be unambiguous. The evidence supports an explicit correction request, but not a blanket cleanup requirement, blocking severity, or a claim that the edit was later completed.`.
- Judgment: Correct the identified misspelling in a changed explanatory comment only after locating the token and confirming from its context that the reported replacement is intended.
- Reviewer intent: Preserve the clarity of an identified explanatory comment by making the reported token-level correction only after its location and meaning are verified.
- Desired quality: Clear changed explanatory prose with each requested correction tied to text visible in the current diff.
- Rationale: The source reports one token-level comment correction but supplies no file, line, surrounding sentence, or resulting edit. It therefore supports locating and validating that exact defect, not treating the record as authority for other spelling or style findings or claiming that a later revision completed the correction.
- Scope: Changed C or C++ explanatory comments containing the exact reported token, after its location and intended replacement are established from the current diff; broad copy-editing and unrelated comment defects are outside this lesson.
- Applies by paths: `**/*.c`, `**/*.cc`, `**/*.h`
- Applies by languages: `c`, `c++`
- Applies by ir: `NONE`
- Applies by keywords: `ipmrove`
- Applies by change_kinds: `implementation`, `interface`, `test`
- Checks:
  - Search added or modified comment lines for the exact reported token and record its file and line; if it cannot be located in the supplied diff, do not assert the finding.
  - Read the complete comment and nearby code to confirm that the token is ordinary explanatory prose and that the reported replacement preserves its intended meaning.
  - Exclude identifiers, quoted material, external input, diagnostics, and expected test output before requesting the correction.
  - If a revised patch is supplied, verify the replacement in that actual diff and confirm that the comment's technical meaning is unchanged; an acknowledgement alone is not evidence of the edit.
- Counterexamples:
  - The token intentionally reproduces an identifier, quoted input, diagnostic, or expected output, so changing it would alter what the code or test documents.
  - The suspected occurrence cannot be found in the changed lines available for review.
  - A different spelling or style issue is noticed elsewhere; this single-token lesson does not establish that separate finding.
- Taste dimensions: `prose_precision`, `maintainability_clarity`
- Source intents: `hgcc-plugin:64799:88fc2a8d_7e210af8`

## `HG-EXP-805D7564CA8DF847` - Explain pass-injected record state near its definition

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Direct but low-risk documentation request, limited to non-obvious synthetic state and its dependencies.`.
- Judgment: When a pass injects multiple hidden or synthetic fields with pass-specific roles, add a nearby explanation of why they exist, what state they represent, and which later initialization or access rewrites depend on them.
- Reviewer intent: Make synthetic record fields introduced by a compiler pass understandable by documenting their purpose and downstream dependencies near the mutation.
- Desired quality: Auditable and maintainable record-layout mutation with explicit pass-specific metadata roles.
- Rationale: Injected fields change the represented type and create nonlocal dependencies. Names and types alone may not reveal the transformation invariant that maintainers must preserve when evolving initialization, layout, or access rewriting.
- Scope: C++ IPA pass code that injects a coordinated group of hidden fields into a record representation. Frozen-source verification found no exact implementation match, and the resulting explanatory comment was not available; cited subsystem material provides context rather than a current rule.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `GIMPLE`
- Applies by keywords: `add_field_to_struct`
- Applies by change_kinds: `implementation`, `interface`, `documentation`
- Checks:
  - Identify every synthetic field created together and trace where each one is initialized, read, or used to rewrite an access.
  - Verify that the nearby explanation states each non-obvious semantic role and the reason the original record requires augmentation.
  - Compare the comment with the actual downstream rewrites and reject stale or purely mechanical descriptions.
  - Confirm that the requested explanation is not merely restating a self-explanatory field name.
- Counterexamples:
  - An ordinary source-language field whose name, type, and surrounding declaration already express its role does not require a pass-specific explanation.
  - A single bookkeeping field with an established subsystem-wide convention may need only the conventional name rather than a bespoke comment.
  - A comment listing field types without explaining their transformation role does not satisfy the concern.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:60135:cae960e0_850d3c31`
- Related cards: `HG-EXP-19F9E2E4C644B176`, `HG-EXP-469E71BBAB0B425E`, `HG-EXP-4D4476CD03A76525`, `HG-EXP-F6370F528CFBB248`

## `HG-EXP-813693DDD48D11A6` - Correct Unambiguous Typos in Touched Source Comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor, non-blocking textual correction confined to an unambiguous prose error.`.
- Judgment: Correct an obvious spelling error in newly added or materially edited explanatory prose when the intended word is unambiguous and the token is not externally fixed.
- Reviewer intent: Keep explanatory source comments readable and trustworthy by correcting clear prose mistakes without changing interfaces or behavior.
- Desired quality: Accurately spelled explanatory text that continues to describe the adjacent implementation and its control-flow contract.
- Rationale: A small prose error can interrupt reading and weaken confidence in documentation used to understand transformation logic. Restricting the edit to verified prose avoids unintended symbol, compatibility, or behavioral changes.
- Scope: New or materially edited human-facing comments in hand-written C++ plugin implementation files; identifiers, fixed external strings, generated text, and ambiguous domain terminology are excluded.
- Applies by paths: `hcc1/*-utils.cc`, `hcc1/lblock-utils.cc`, `plugin/hcc1/*.cc`, `plugin/hcc1/tree-ssa-loop-matrix-exp.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `evey`, `outsied`
- Applies by change_kinds: `documentation`
- Checks:
  - Run a spelling check over added and modified comment lines, then locate every occurrence of each suspect token.
  - Classify each occurrence as prose, an identifier, quoted external text, generated content, or a compatibility-sensitive string.
  - Confirm the intended word from the complete sentence, adjacent implementation, subsystem terminology, and authoritative local usage.
  - Verify that the corrected sentence still describes the actual loop, placement, or control-flow relation.
  - Inspect the final diff and confirm that only prose changed; run the repository's applicable spelling or documentation check when available.
- Counterexamples:
  - The spelling is part of a public identifier, serialized name, command-line interface, protocol token, or other compatibility-sensitive symbol.
  - The text is a verbatim quotation, externally fixed spelling, or generated content.
  - An unfamiliar token is an established specialist term.
  - The intended wording is ambiguous and requires domain clarification rather than mechanical correction.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:63087:80bd79df_00c635ff`, `hgcc:61073:d2a520c5_a00777b4`
- Related cards: `HG-EXP-436E7AD34C4DA7D3`, `HG-EXP-5DF7EE0F138A6714`, `HG-EXP-614A6930D699DFD0`, `HG-EXP-69E3E542DC39D303`, `HG-EXP-B1F05E2F971B5042`

## `HG-EXP-813748A7B96F66FA` - Keep Disabled Interface Declarations Purposeful

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Non-blocking cleanup request unless the fragment creates a materially misleading interface contract.`.
- Judgment: Remove commented-out declarations from interface headers when they have no current explanatory purpose. Retain a disabled fragment only when adjacent documentation records a live invariant, compatibility constraint, or owned and bounded migration rationale.
- Reviewer intent: Keep interface headers trustworthy by ensuring declarations are active or retained only for a documented present-day reason.
- Desired quality: Concise interfaces that expose supported declarations and retain only comments carrying a current contract, constraint, invariant, or bounded plan.
- Rationale: Unexplained disabled declarations consume reviewer attention and blur whether an interface is obsolete, supported, or awaiting restoration. A fragment with a current compatibility or migration purpose can remain useful only when that purpose and its exit condition are explicit.
- Scope: C and C++ plugin interface-header changes that add or retain inactive declaration fragments; active declarations and comments explaining implemented contracts are outside this cleanup smell.
- Applies by paths: `hcc1/include/*.h`, `hcc1/include/tree-loop-type-promotion.h`, `hccx/include/*.h`, `hccx/include/elunswitch.h`
- Applies by languages: `c`, `c++`
- Applies by ir: `NONE`
- Applies by keywords: `clone`, `extern`, `gate`
- Applies by change_kinds: `interface`
- Checks:
  - Inspect modified header hunks for declaration syntax inside comments or disabled blocks and identify the present purpose of each fragment.
  - Search adjacent documentation and the patch for an implemented caller, active contract, invariant, compatibility constraint, or owned future-work reference.
  - For every retained fragment, require adjacent text to state its live rationale, bounded lifetime, owner, and removal condition where applicable.
  - Remove purposeless fragments, compare the active interface before and after removal, and compile representative header consumers.
  - Confirm that every remaining interface comment explains active behavior, constraints, rationale, or a concrete plan rather than merely preserving disabled syntax.
- Counterexamples:
  - An active declaration accompanied by an explanatory comment is documentation of implemented behavior, not disabled scaffolding.
  - An obsolete prototype quoted in a compatibility note may be necessary to explain a constraint that still affects current callers.
  - A temporary migration fragment may remain when its reason, owner, bounded lifetime, and removal condition are explicit.
  - Syntax hidden only in an unsubmitted review alternative does not establish that checked-in explanatory documentation is dead.
- Taste dimensions: `complete_migrations`, `explicit_invariants`
- Source intents: `hgcc-plugin:63272:b03fc932_4db58523`, `hgcc-plugin:63331:a83fe94f_2daf00dd`
- Related cards: `HG-EXP-0536E42A85AE5841`, `HG-EXP-2D4C8A165E1F2219`, `HG-EXP-D802D09A931FBABF`

## `HG-EXP-8199F1403650BF3B` - Complete First-Match Removal at the Match Site

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory, low-severity control-flow simplification.`.
- Judgment: When a search exists only to remove the first matching vector element and no later work needs its position, remove the element and return success in the matching branch instead of carrying a sentinel index into a second decision.
- Reviewer intent: Keep a first-match removal helper straight-line by performing its mutation and success return where the match is established.
- Desired quality: Minimal mutable state with a visible relationship between finding an element, removing it, reporting success, and falling through on no match.
- Rationale: Deferring a proven first-match operation adds mutable sentinel state and a second conditional without changing the contract. Localizing the mutation and return makes first-match and no-match behavior easier to verify while preserving ordered removal.
- Scope: Small C++ IPA or remapping helpers whose complete contract is first-match vector removal with a Boolean result and no required post-search work.
- Applies by paths: `**/*remap*.cc`, `hcc1/ipa-*.cc`, `hcc1/ipa-array-remap.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `vec`, `vec_remove`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm from callers and tests that the helper removes only the first matching element and returns a Boolean success result.
  - Trace every loop exit and verify that no post-search work consumes the matched position.
  - Search every read of the saved index or sentinel and confirm that it serves only to defer the removal and success decision.
  - Verify that no required cleanup, diagnostics, accounting, invariant restoration, or coordinated mutation must occur after the loop.
  - Check that removal and immediate return are safe for the vector iteration API and leave no live iterator or reference into shifted storage.
  - Exercise empty, no-match, first-match, middle-match, and repeated-value inputs; verify that exactly the first applicable element is removed and the Boolean result and no-match path remain correct.
- Counterexamples:
  - A remove-all or aggregation operation must continue scanning and account for elements shifting after deletion.
  - Later diagnostics, accounting, or a parallel data structure requires the matched index.
  - Required cleanup or invariant restoration must run after both success and failure paths.
  - The vector API would leave a live iterator or reference invalidated by removal at the match site.
- Taste dimensions: `explicit_invariants`, `local_clarity`, `local_consistency`, `minimal_state`
- Source intents: `hgcc-plugin:63087:7dc0b48c_1d689696`, `hgcc-plugin:63087:fd3b109c_3d40be79`
- Related cards: `HG-EXP-36E6FB88701188FD`, `HG-EXP-3D23FBFBFFF47A94`, `HG-EXP-778EA28B58D5D003`, `HG-EXP-AF741C21FAE1336A`, `HG-EXP-C73880507F15BCAC`, `HG-EXP-F6110A1C92DE3C81`

## `HG-EXP-81E95C2B815FECDF` - Make imprecise workarounds traceable

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required documentation and follow-up; algorithmic correction was deferred`.
- Judgment: When retaining a conservative bailout known to use an imprecise proxy, identify it as a temporary workaround, explain the proxy's limitation, and name the follow-up needed to replace it.
- Reviewer intent: Expose the unsound premise and intended follow-up when an imprecise conservative bailout is temporarily retained.
- Desired quality: Traceable technical debt whose temporary scope, semantic limitation, and follow-up are visible beside the workaround.
- Rationale: Without an explicit limitation and follow-up, maintainers can mistake a tolerated workaround for a sound invariant and perpetuate needless optimization suppression. The reviewed enforcement required documentation rather than an immediate algorithmic fix. No exact current-source counterpart was verified, so this lesson does not claim that the workaround still exists upstream.
- Scope: Temporarily accepted IPA bailouts whose proxy condition is known to be semantically imprecise.
- Applies by paths: `hcc1/ipa-array-remap.cc`, `**/*ipa*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `TODO`, `callers`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Inspect comments adjacent to a conservative bailout and verify that they distinguish the temporary proxy from the desired invariant.
  - Confirm that the comment states the concrete false-positive or false-negative risk rather than merely saying the code is conservative.
  - Verify that the TODO names the subsystem interaction or cleanup needed to remove the workaround.
  - Reject wording that presents the proxy as universally sound when the implementation intentionally accepts imprecision.
- Counterexamples:
  - A predicate already proven sound by visibility-aware analysis does not need to be labeled a workaround.
  - A deliberately permanent conservative policy with documented semantics and accepted tradeoffs is not temporary technical debt.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:64799:2e6c750c_77eee93c`
- Related cards: `HG-EXP-0536E42A85AE5841`, `HG-EXP-4B8231A8F77718B7`, `HG-EXP-56CA7533710FD99D`, `HG-EXP-6D49A16B1CACB073`, `HG-EXP-891095FCA6171116`, `HG-EXP-C32427C52219FD3B`, `HG-EXP-FC1067F9CA074FF4`

## `HG-EXP-82CDFA6EC4A7213A` - Correct unambiguous spelling errors in source comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-priority documentation correction; require the visible patch to contain the unambiguous fix before closing the finding.`.
- Judgment: Correct ordinary-word spelling errors in source comments when the intended word is unambiguous, while leaving identifiers, literals, quoted text, and established domain spellings unchanged.
- Reviewer intent: Keep explanatory source prose readable and searchable without rewriting intentional identifiers or domain terminology.
- Desired quality: Professionally maintained comments whose ordinary wording is correct and can be found reliably by text search.
- Rationale: Misspellings distract readers and make searches for the intended concept unreliable. Mechanical replacement without classifying the token can corrupt identifiers or technically significant text.
- Scope: Ordinary prose comments in C++ plugin or pass source, limited to unambiguous dictionary-word errors in the evidenced edit shape. No exact current upstream counterpart was found.
- Applies by paths: `hcc1/ipa-branch-reorder.cc`, `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `optimze`, `optimize`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Run a spelling check restricted to changed comment lines and inspect each reported token in context.
  - Search the latest file for the original misspelling and verify the intended ordinary word appears at the targeted location.
  - Classify the token before changing it, confirming that it is prose rather than an identifier, literal, diagnostic, or established technical spelling.
- Counterexamples:
  - Do not alter an intentional identifier merely because it resembles a misspelled English word.
  - Quoted diagnostics, input samples, and compatibility strings may need to preserve their exact spelling.
  - A legitimate domain term absent from a general dictionary requires contextual verification, not automatic correction.
- Taste dimensions: `documentation_clarity`, `searchability`
- Source intents: `hgcc-plugin:63087:001227d2_981cc573`
- Related cards: `HG-EXP-3EE6AF865CB242E0`, `HG-EXP-5DF7EE0F138A6714`, `HG-EXP-D444765110C09169`

## `HG-EXP-83CF83997A730476` - Rename predicates when enumerative names become incomplete

- Lifecycle: `active`; kind: `heuristic`; generality: `subsystem`; enforcement: `Direct maintainability request; inaccurate naming alone is not a runtime failure.`.
- Judgment: When a predicate gains exceptions or constraints that make its enumerative name inaccurate, rename it around the stable semantic decision rather than an incomplete list of accepted kinds.
- Reviewer intent: Keep predicate names aligned with the stable semantic decision they implement as accepted cases and constraints evolve.
- Desired quality: Intent-revealing helper names that do not misstate the predicate contract or encourage incorrect caller assumptions.
- Rationale: Callers often reason from a predicate's name without re-reading every branch. A stale literal name therefore hides exceptions and added constraints. The frozen upstream scan contains no exact plugin match, so this lesson remains limited to analogous predicates rather than asserting a current helper defect.
- Scope: GIMPLE loop-analysis predicates in plugin code whose names enumerate accepted statement kinds while their bodies add exceptions or independent constraints.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/tree-ssa-loop-array-widen-compare.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `gimple`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - Enumerate every path that returns true and every additional constraint, then compare that complete set with the categories asserted by the current name.
  - Search all declarations, definitions, and callers and record what contract each caller appears to infer from the name.
  - After choosing a semantic name, rename the declaration, definition, callers, and tests, then search for the old identifier to ensure no stale use remains.
- Counterexamples:
  - The existing name still describes every accepted case and every relevant constraint accurately.
  - A proposed higher-level replacement is so vague that it hides the stable decision boundary rather than clarifying it.
- Taste dimensions: `intent_revealing_names`, `stable_abstractions`
- Source intents: `hgcc:60670:1f7713a4_5b7009a0`
- Related cards: `HG-EXP-50CCEB5857434233`, `HG-EXP-7EAB7162C9D4906D`, `HG-EXP-F28A41A3454A0DA0`

## `HG-EXP-846A3D170020679B` - Declare loop-only iterators in the loop initializer

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory nit-level clarity recommendation.`.
- Judgment: Declare and initialize an iterator in a loop initializer when it is used only by that loop and no API contract or later operation requires a wider lifetime.
- Reviewer intent: Keep an iterator's lifetime and initialization local to the sole traversal that uses it.
- Desired quality: Variables with the narrowest useful scope, visible initialization locality, and no unnecessary uninitialized or accidentally reusable state.
- Rationale: Combining declaration with first use makes the lifetime visible, removes an unnecessary pre-loop uninitialized state, and prevents accidental reuse after traversal. Current verification does not establish the present form of the historical implementations, so this remains a narrow C++ clarity preference rather than a compiler-wide rule.
- Scope: C++ loop, graph, PHI, or SSA traversal implementations where an iterator is declared before its sole loop, assigned when iteration begins, and unused outside that loop.
- Applies by paths: `gcc/tree*loop*.cc`, `gcc/tree-loop-distribution.cc`, `gcc/tree-ssa-loop-manip.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `for`, `iterator`
- Applies by change_kinds: `implementation`
- Checks:
  - Search every reference to the iterator before, inside, and after the loop and in other traversals; verify that no value must survive iteration.
  - Inspect the iteration API or macro contract for any requirement that the iterator be declared separately or remain available after termination.
  - Review cleanup, result reporting, continuation, early exits, nested loops, and shared traversal state for dependencies on the wider declaration.
  - Move the declaration into the loop initializer and compile the affected translation unit with its normal warnings to detect scope, conversion, initialization, or lifetime changes.
- Counterexamples:
  - An iterator whose terminal value is used after the loop for cleanup, reporting, or continuation must remain in an enclosing scope.
  - An iteration API or macro that requires a separately declared iterator is not a candidate for this cleanup.
  - A declaration intentionally shared by multiple loops or traversals is not loop-only.
  - An explicitly wider lifetime used by multiple consecutive loops may be clearer than redeclaring genuinely shared state.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:62594:530f41aa_4fc5ada3`, `hgcc:62809:7ea51b36_a25d59ec`
- Related cards: `HG-EXP-00CAEEA4E12DC9ED`, `HG-EXP-227F1208987DB257`, `HG-EXP-65BAC7B9D6C2410A`, `HG-EXP-711A9348B89D9F60`, `HG-EXP-AF741C21FAE1336A`, `HG-EXP-BB2B86AB9A8AFC87`, `HG-EXP-BF4F8AD39BC03F7B`, `HG-EXP-EED5223433D3E7E5`

## `HG-EXP-853977D2174CBD2D` - Keep one-use loop matching locally cohesive

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory maintainability recommendation, subordinate to transformation correctness and any demonstrated abstraction or snapshot requirement.`.
- Judgment: Inline a one-use private loop-shape helper or remove an immediately consumed temporary collection when it merely stages one local matching operation and contributes no reusable policy, semantic name, snapshot, ownership, lifetime, ordering, or mutation-safety boundary.
- Reviewer intent: Keep a small loop-shape proof and its immediately consumed matches together when staging and indirection carry no independent semantics.
- Desired quality: Compact, locally auditable matching code with short data flow and abstractions that have a demonstrated purpose.
- Rationale: A purposeless helper and staging collection can fragment one structural proof and force reviewers to reconstruct a short data flow across unnecessary boundaries. Inlining is inappropriate when the abstraction carries reusable policy or the collection establishes required semantics. No exact current matcher was verified, so this remains a conditional local-cohesion preference.
- Scope: Small, file-local C++ loop-tree matchers with a single-call helper or one-pass temporary collection that stages one immediately consumed selection operation.
- Applies by paths: `hcc1/tree-*.cc`, `hcc1/tree-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `inner`, `next`
- Applies by change_kinds: `implementation`
- Checks:
  - Search all references to the helper and temporary collection across supported configurations and count their callers and consumers.
  - Determine whether the helper names a nontrivial reusable invariant, policy, or error-handling boundary.
  - Trace the temporary collection from construction to consumption and verify whether it is read once immediately or supplies ownership, lifetime, deduplication, deterministic ordering, mutation safety, or a stable snapshot.
  - Compare accepted-loop membership, selection order, transformation dumps, proof conditions, traversal order, and early exits before and after simplification.
  - Retain the abstraction when inlining would duplicate logic, materially lengthen the matcher, or mix distinct responsibilities.
- Counterexamples:
  - A helper with multiple callers or one that names a complex reusable topology invariant or shared policy should remain.
  - A helper that isolates substantial error handling carries an independent responsibility.
  - An intermediate collection should remain when it provides ownership, lifetime, deduplication, deterministic ordering, mutation safety, or a stable snapshot before mutation.
  - Staging should remain when results are consumed in multiple phases or inlining would duplicate logic, materially lengthen the matcher, or mix responsibilities.
- Taste dimensions: `abstraction_economy`, `focused_patches`, `local_cohesion`
- Source intents: `hgcc-plugin:63219:903cc5ff_60707d65`
- Related cards: `HG-EXP-65BAC7B9D6C2410A`, `HG-EXP-D832CAEB453765D3`

## `HG-EXP-876A5BF91FCF5985` - Match destination-oriented helper names to the destination

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `nit`.
- Judgment: When a helper uses an add_to_\<destination\> naming form, compare the destination term with the actual collection identifier and nearby vocabulary; do not decide plurality from the single-element parameter alone.
- Reviewer intent: Determine whether an insertion helper is named for its destination or its element, and align a destination-oriented name with the actual collection identifier.
- Desired quality: Helper names that reveal what is mutated without imposing a blanket singular-or-plural rule on insertion APIs.
- Rationale: A destination-oriented name that differs from the collection it mutates creates needless ambiguity and impairs symbol discovery. Current upstream evidence also shows the plural collection name local_decls beside the element-oriented operation add_local_decl, demonstrating that singular naming can be valid when the helper names the element rather than an add-to destination. This limits the judgment to the naming form and contract actually used.
- Scope: Insertion helpers whose names explicitly identify a plural destination collection in GCC C++ implementation code; unrelated element-oriented naming patterns are excluded.
- Applies by paths: `gcc/function.cc`, `gcc/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `add_to_local_decl`, `add_to_local_decls`, `local_decls`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - Inspect the helper body and record the exact destination field or collection that receives the element.
  - Classify the helper name as destination-oriented or element-oriented, then compare its significant noun with the destination identifier and with nearby helper vocabulary.
  - Search declarations and call sites to verify that a proposed rename improves consistency without changing the helper's behavior or leaving stale spellings.
- Counterexamples:
  - An element-oriented helper such as add_local_decl can validly remain singular even when it appends to local_decls.
  - A helper name that does not purport to identify its destination need not reproduce the destination collection's exact identifier.
- Taste dimensions: `local_consistency`, `explicit_invariants`
- Source intents: `hgcc:61074:6f5df28c_bab257ba`

## `HG-EXP-87B5A62AAE0C6D30` - Question Apparently Unused Fields in Private Reduction Records

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Nit-level review question; suggest simplification only for members whose lack of use is demonstrated, and request context rather than requiring deletion when it is not.`.
- Judgment: When a diff adds or revises a private reduction record and some members appear unused, compare the members with the reads and writes shown by the changed implementation, including nearby dump helpers, and ask whether genuinely unused members can be removed.
- Reviewer intent: Challenge unnecessary state in a private reduction record while treating a visual use estimate as a question, not proof that particular members are removable.
- Desired quality: A compact private record whose retained members have visible roles in the changed implementation and whose used members are not removed by mistake.
- Rationale: One inline review raised a nit-level simplification question and the author acknowledged it. The visible code also shows that at least one member omitted from the reviewer's tentative list is read by a dump helper, while the later patch-level note identifies neither the final fields nor the revised layout. The evidence therefore supports a narrow question about apparent unused state, not a deletion rule, a complete liveness claim, or any claim about changed predicates. Frozen upstream searches found no exact counterpart and add no field-level evidence.
- Scope: Diffs that add or revise a file-private reduction bookkeeping record in a C++ loop-transformation implementation and make one or more members appear unused.
- Applies by paths: `hcc1/tree-precunroll.cc`, `hcc1/tree-*unroll*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `reduction`, `dump_reduction`
- Applies by change_kinds: `implementation`
- Checks:
  - List the record members changed by the diff and locate their visible reads and writes in the changed file, including dump and debug helpers.
  - For a member with no visible use, determine whether the review context contains the complete private record and its uses; request the missing context before recommending deletion when it does not.
  - Inspect the actual revised declaration and corresponding initialization and use sites rather than treating an implementation summary as proof of the final field set.
- Counterexamples:
  - A member read by a nearby dump helper has a demonstrated use even if it is absent from a tentative list of live analysis fields.
  - A member whose relevant uses are outside the supplied file or patch context cannot be classified as unused from that context alone.
- Taste dimensions: `local_simplicity`, `evidence_before_cleanup`
- Source intents: `hgcc-plugin:63219:0819cfe4_01becb95`, `hgcc-plugin:63219:5990485e_5b8b3619`
- Related cards: `HG-EXP-5135011A90F40FF6`, `HG-EXP-5382A8E0B138A1DB`, `HG-EXP-65BAC7B9D6C2410A`, `HG-EXP-6BE168CA646730CF`, `HG-EXP-7D0E1327704EA291`, `HG-EXP-D21C1EE4C5E9854B`

## `HG-EXP-8887B4BA8452030F` - Initialize block-scoped state at block entry

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory nit; request the structural move only after proving traversal ordering and desired entry density.`.
- Judgment: When an enclosing traversal deterministically reaches every relevant basic block before its statements, initialize required per-block state at block entry so statement callbacks can rely on the entry's existence.
- Reviewer intent: Place per-basic-block initialization at the traversal level that owns the block, before statement callbacks consume the state.
- Desired quality: An explicit state-lifetime invariant with no repeated conditional setup in inner callbacks.
- Rationale: Matching initialization granularity to state ownership removes repeated lookup and branching and makes the callback precondition visible. The dominator-walk evidence demonstrates a block-entry processing pattern, but the frozen upstream search found no exact candidate API; it does not prove that every traversal has the required ordering.
- Scope: Per-basic-block map entries consumed by per-statement callbacks inside a deterministic block traversal.
- Applies by paths: `plugin/hcc1/ipa*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`
- Applies by keywords: `mem_access_num`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every path from the block traversal to the statement callback and prove that block-entry setup runs first for every callback invocation.
  - Verify that each relevant block creates exactly one state entry and that early exits, empty blocks, and alternate callback entry points preserve the intended invariant.
  - Inspect the statement callback for conditional insertion or repeated lookup that becomes unnecessary after block-entry initialization.
  - Compare map operations before and after the change to confirm that the move does not create entries for blocks intentionally excluded from tracking.
- Counterexamples:
  - Lazy creation remains appropriate when blocks can be discovered through paths that bypass the enclosing traversal.
  - Sparse state intentionally created only for statements satisfying a predicate should not be eagerly allocated for every block.
- Taste dimensions: `explicit_invariants`, `ownership_clarity`
- Source intents: `hgcc:60493:9663671f_0df14ade`
- Related cards: `HG-EXP-A8165BDA62F702B2`, `HG-EXP-DFDA88BC48D0469B`

## `HG-EXP-891095FCA6171116` - Make temporary optimization workarounds visible as maintenance debt

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory lifecycle documentation recommendation when temporary intent has been established.`.
- Judgment: When an optimization heuristic is intentionally temporary, its commit message should identify it as a workaround and state the condition for revisiting or removing it when that condition is known.
- Reviewer intent: Ensure maintainers can distinguish a temporary workaround from a permanent cost-model policy and recognize when it should be revisited.
- Desired quality: Explicit lifecycle status for intentionally temporary optimization behavior.
- Rationale: Undisclosed temporary behavior can harden into accidental policy because later maintainers cannot tell that its continued necessity was expected to expire.
- Scope: Commit messages for deliberately temporary IPA optimization heuristics or workarounds. The frozen source contains no exact hit, and the authoritative material supports evidence-backed heuristics generally rather than a specific workaround-marking convention.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `IPA`
- Applies by keywords: `temporary`, `workaround`
- Applies by change_kinds: `commit_message`
- Checks:
  - Ask whether the implementation is intended as permanent policy or as an interim workaround, and obtain one explicit answer.
  - Verify that temporary status appears in durable commit-message text rather than only in review discussion.
  - If a replacement, upstream dependency, or removal condition is known, verify that the message records it without inventing an unsupported deadline.
  - Ensure tests capture the behavior being preserved so a future maintainer can determine whether the workaround is still needed.
- Counterexamples:
  - Do not label a permanent, evidence-backed heuristic as temporary merely because its implementation is narrow.
  - Do not require a fabricated removal date when no reliable schedule exists; an explicit revisit condition is preferable when available.
- Taste dimensions: `evidence_for_cost_decisions`, `explicit_invariants`
- Source intents: `hgcc:59319:72f8e8d4_375fb4a8`
- Related cards: `HG-EXP-81E95C2B815FECDF`, `HG-EXP-C32427C52219FD3B`

## `HG-EXP-8997ACE370932B33` - Explain non-obvious analysis bailouts

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory — preserve the historical documentation-nit strength while requiring any added rationale to be evidence-based.`.
- Judgment: Place a rationale comment beside a non-obvious type-specific bailout when the condition alone does not explain why analysis must return a sentinel; document the protected invariant and consequence rather than restating the syntax.
- Reviewer intent: Preserve the semantic reason for a type-specific early exit so a future maintainer can distinguish a deliberate safety boundary from an accidental limitation.
- Desired quality: Compiler-pass logic whose exceptional cases and sentinel results can be understood and changed safely.
- Rationale: An unexplained exceptional return can be removed or broadened as apparent dead conservatism, reintroducing the failure it protects against. A useful comment records why the excluded shape is unsafe and what the returned sentinel means.
- Scope: Changes to non-obvious, type-specific early bailouts in tree-SSA analysis code that return a dummy chain, sentinel, or conservative result.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-abortinsert.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `return`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Trace the exceptional return through its callers and establish the meaning of the returned sentinel before evaluating or proposing a comment.
  - Verify that the nearby comment explains why the type or shape is excluded and what could fail if the guard were removed or broadened.
  - Compare the comment with the condition and reject wording that merely translates the predicate into prose.
  - If the rationale cannot be established from code, tests, or supplied design evidence, request that evidence instead of inventing an explanation.
- Counterexamples:
  - A guard directly enforces an obvious API precondition and its return value has the conventional meaning already documented at the function boundary.
  - The condition is self-explanatory control flow and an adjacent comment would only repeat it.
  - The proposed explanation is speculative and cannot be reconciled with caller behavior or tests.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:61030:23cd0a59_088a6a83`
- Related cards: `HG-EXP-B5DCCB116CEDE0B2`, `HG-EXP-D802D09A931FBABF`

## `HG-EXP-89B909B60579969B` - Use a Uniform Form for Function Introductions

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `required_style`.
- Judgment: A comment that introduces a function in a pass implementation should use the same block-comment form as neighboring function introductions; this preference does not extend automatically to local implementation notes.
- Reviewer intent: Make function boundaries and their summaries recognizable through a consistent local documentation form.
- Desired quality: Uniform, readily identifiable function-level documentation.
- Rationale: A consistent function-introduction form helps maintainers distinguish routine summaries from incidental comments and avoids piecemeal variation. The frozen current-source search found no exact match, and the available authority supports only general GCC formatting, so the rule is limited to files with a clear neighboring pattern.
- Scope: Function-introduction comments in C++ plugin pass implementations with neighboring block-style function summaries.
- Applies by paths: `plugin/hcc1/*.cc`, `plugin/hcc1/tree-reference-argument-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `decl_check`
- Applies by change_kinds: `documentation`
- Checks:
  - Locate each changed comment immediately preceding a function definition and compare its delimiter form with the nearest unchanged function-introduction comments in the same file.
  - Flag consecutive line comments used as a function summary when neighboring function summaries consistently use block comments.
  - Verify that local notes inside function bodies are not mechanically converted merely because function introductions use block comments.
- Counterexamples:
  - A short implementation note inside a function is not a function introduction and may use the local form for implementation notes.
  - A file whose function summaries uniformly use line comments does not support converting one summary to block form solely on this evidence.
- Taste dimensions: `local_consistency`, `function_documentation`, `routine_discoverability`
- Source intents: `hgcc:59504:7e4ca4b7_76076a78`

## `HG-EXP-8A01EA388C39C316` - Separate Fixed-Input Validation from Per-PHI Matching

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory clarity and minor-efficiency improvement; the source supports requesting the invariant refactor but does not establish a correctness failure or completed implementation.`.
- Judgment: When a PHI search loop repeatedly derives the same value from fixed helper inputs, compute it once and separate its fixed-input validation from checks that depend on the current PHI.
- Reviewer intent: Keep a PHI search loop focused on work that depends on the current PHI by moving fixed-input derivation and its validation outside the loop.
- Desired quality: A PHI search whose body retains current-PHI matching while deriving and validating invocation-fixed input only once.
- Rationale: The supplied revision derives one value from fixed helper parameters inside every PHI iteration and combines its type check with a check of the current PHI result. The review requested moving the fixed derivation and its portion of the check, and the author reported a caller-side refactor that the reviewer accepted. The supplied revision still shows the original placement, so it supports the requested design judgment but does not demonstrate that the refactor was implemented. The frozen upstream no-hit record limits claims about a current counterpart; it does not erase the historical helper shown in the diff.
- Scope: C++ SSA loop helpers that search PHIs while repeatedly deriving and validating a value determined solely by fixed helper inputs.
- Applies by paths: `gcc/tree-ssa-loop-manip.cc`, `gcc/tree-ssa-loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `PHI`, `SSA`
- Applies by keywords: `PHI_ARG_DEF`, `SSA_NAME`, `LCSSA`
- Applies by change_kinds: `implementation`
- Checks:
  - For each derivation and condition inside the PHI loop, identify which operands come from fixed helper inputs and which come from the current iterator position.
  - When a compound condition checks both a fixed value and the current PHI, move only the fixed-input portion and leave the iteration-dependent check in the loop.
  - If the fixed value is instead derived by the caller and passed into the helper, inspect each affected call site and confirm that the helper no longer repeats the derivation or its fixed-input validation.
- Counterexamples:
  - A derived value that depends on the current PHI or iterator position must remain per-iteration.
  - A compound condition that also validates the current PHI is not wholly loop-invariant; only its fixed-input portion can be moved.
  - Do not move validation ahead of an empty search when it is intentionally lazy or when earlier evaluation would change observable behavior.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:62594:6a9ec19b_c3de68cb`
- Related cards: `HG-EXP-17CDDB42C24FC45F`, `HG-EXP-1A55655AA48AF078`, `HG-EXP-34EA19D262C966BF`, `HG-EXP-66E3CC91A77D93F2`

## `HG-EXP-8A4D96D116A8D7F2` - Resolve Unexplained Disabled Transformation Statements

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Non-blocking source-hygiene request; require classification of the disabled operation, but treat the correction as a nit unless analysis exposes missing required behavior.`.
- Judgment: Treat a complete operational statement left in a comment inside an active transformation path as a smell: determine whether the behavior is required, then restore and validate it or remove it; retain deliberate disabling only with an adjacent explanation and restoration condition.
- Reviewer intent: Expose hidden behavior decisions in transformation code so reviewers can distinguish required operations accidentally left disabled from obsolete source debris.
- Desired quality: Compiler transformations in which executable behavior is active when required, obsolete statements are removed, and deliberate disabling has an explicit rationale and restoration condition.
- Rationale: An unexplained commented-out statement collapses obsolete code and accidentally omitted behavior into the same source shape. In transformation code, an omitted operation can also leave analysis or SSA maintenance inconsistent. Current evidence shows related live vectorizer implementation but does not prove that a historical commented copy was obsolete, while the other source has no exact hit, so restore-versus-remove analysis remains essential.
- Scope: New executable-looking statements left in comments within the reviewed vectorizer and plugin SSA transformation source classes.
- Applies by paths: `gcc/tree-vect*.cc`, `gcc/tree-vect-loop-manip.cc`, `plugin/hcc1/**/*.cc`, `plugin/hcc1/ipa-array-data-relayout.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `VDEF`, `VUSE`, `lowest_vf`
- Applies by change_kinds: `implementation`
- Checks:
  - Scan added and modified transformation hunks for comment markers followed by executable-looking declarations, assignments, calls, update operations, or control-flow statements.
  - For every match, search its identifiers and trace the surrounding control flow and transformation invariants to classify the operation as required, obsolete, or deliberately disabled.
  - When SSA or memory-state maintenance may be involved, inspect focused dumps or checking-build results for virtual-operand and VDEF/VUSE consistency.
  - Restore required behavior and run the affected build and focused positive and negative tests; delete obsolete text instead of retaining it as commented source.
  - If deliberate disabling remains, require an adjacent rationale, any applicable tracking reference, and a condition under which the operation can be restored, then verify that no other unexplained operational statement remains in the touched function.
- Counterexamples:
  - Illustrative algorithmic pseudocode in a prose comment is not abandoned implementation code.
  - A target workaround deliberately disabled with a concrete rationale, tracking reference, and restoration condition may remain documented.
  - A diagnostic probe deliberately retained with an explanation of when and why it is disabled is not unexplained debris.
  - A target-specific alternative selected by a meaningful preprocessor condition is not code hidden behind comment markers.
  - A commented declaration whose value is still required should be restored or replaced, not deleted merely for source cleanliness.
- Taste dimensions: `explicit_invariants`, `intentional_comments`, `maintenance_clarity`, `source_hygiene`
- Source intents: `hgcc:59381:a9bcce40_931e282f`, `hgcc:62337:430801fc_fa89c1fc`
- Related cards: `HG-EXP-6D8E34C4DBA8D75F`, `HG-EXP-752B7876AA1F6159`, `HG-EXP-9A786843785D6327`

## `HG-EXP-8AAF3DC0475749D7` - Explain consequential automata options when intent is hidden

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Expected documentation when a new consequential choice remains unexplained; otherwise a non-blocking inquiry or no finding.`.
- Judgment: When a patch adds or changes an automata-generation option whose target-specific necessity is not recoverable from current documentation or nearby model structure, ask for a concise decision rationale rather than a comment that merely restates the option.
- Reviewer intent: Preserve the design reason for a consequential scheduler-generation choice when syntax and local context do not reveal it.
- Desired quality: Target scheduler configuration whose non-obvious generation choices can be understood and maintained from current evidence.
- Rationale: Without the reason, a maintainer cannot distinguish a necessary modeling constraint from accidental configuration. Current source is mixed: the same non-obvious option appears elsewhere without a local explanation, while another automata option has a nearby purpose comment. That evidence supports a contextual review question, not a mandatory comment rule.
- Scope: The same patch shape as adding a consequential, non-obvious DFA generation option to a target scheduler model.
- Applies by paths: `gcc/config/**/*.md`, `gcc/config/i386/chengdu.md`
- Applies by languages: `text`
- Applies by ir: `TARGET`
- Applies by keywords: `automata_option`, `no-comb-vect`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Identify every newly added or changed automata_option and search current documentation and source uses for its semantics.
  - Determine whether the target-specific reason for selecting the option follows from adjacent automaton structure or existing documentation.
  - If the reason remains hidden, request a nearby comment that records the necessity, tradeoff, or failure avoided rather than paraphrasing the option name.
  - Do not require edits to unchanged occurrences solely to make the file conform to this historical request.
- Counterexamples:
  - A standard debugging option with an adjacent comment that already explains when and why to enable it needs no additional rationale.
  - A globally documented option whose necessity is mechanically implied by the surrounding model does not benefit from a redundant comment.
- Taste dimensions: `deterministic_configuration`, `rationale_proximity`
- Source intents: `hgcc:60130:8b86f0ce_2e8bdf88`
- Related cards: `HG-EXP-25A9B58F46B14EB7`, `HG-EXP-FE7DE6934037E90E`

## `HG-EXP-8C1722854EFB83F0` - Enforce SSA-only worklists at producer boundaries

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `recommended restructuring with correctness implications`.
- Judgment: For a worklist whose consumers use SSA-only operations, validate and admit only SSA_NAME values at every producer boundary; do not silently filter other tree kinds after dequeue.
- Reviewer intent: Give an SSA traversal one explicit representation invariant so every consumer can safely use SSA-only operations without silently discarding unsupported nodes.
- Desired quality: A homogeneous SSA worklist whose producer checks, documentation, and consumer assumptions agree.
- Rationale: SSA_NAME_VERSION and immediate-use iteration require SSA names. Boundary validation prevents unsupported nodes from being silently skipped and removes repeated downstream type checks. Current-source hits cover unrelated PARM_DECL uses and do not verify this worklist or the acknowledged restructuring, so the lesson remains limited to the described traversal shape.
- Scope: IPA use-chain worklists fed by pointer-difference results or cross-function propagation whose consumers immediately perform SSA-name-only operations.
- Applies by paths: `**/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`, `IPA`
- Applies by keywords: `PARM_DECL`, `POINTER_DIFF_EXPR`, `SSA_NAME`, `SSA_NAME_VERSION`, `current_ssa`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate every enqueue or recursive-entry site and prove that each value has TREE_CODE equal to SSA_NAME before it enters the worklist.
  - Trace POINTER_DIFF_EXPR results and cross-function propagation paths to identify any producer that can yield PARM_DECL or another non-SSA tree kind.
  - Audit every consumer using SSA_NAME_VERSION or immediate-use iteration and remove downstream guards only after all producer checks are established.
  - Run a checking build and focused tests where an unsupported non-SSA result reaches the producer boundary; verify explicit rejection rather than silent omission.
- Counterexamples:
  - An intentionally heterogeneous tree walker that explicitly dispatches on declarations and expressions should not be forced into an SSA-only representation.
  - A worklist whose consumers handle each tree kind safely may validate by dispatch rather than reject at insertion.
  - Moving a guard to the boundary is invalid if an unreviewed producer can still bypass that boundary.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc-plugin:63228:8cf4a629_72c76901`
- Related cards: `HG-EXP-24EB5EB02102B846`, `HG-EXP-39D4D313BA9E92A2`, `HG-EXP-B3E68FD6E296CC47`

## `HG-EXP-8C7B0334E48556EF` - Question conjuncts implied by adjacent state updates

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory simplification, gated on a complete reaching-definition proof.`.
- Judgment: A condition is suspicious when one conjunct is guaranteed by an immediately preceding state update from another conjunct; remove the derived conjunct only after proving that implication on every incoming path.
- Reviewer intent: Keep a boundary branch limited to its effective preconditions instead of presenting derived state as an independent requirement.
- Desired quality: Minimal branch logic whose equivalence is readily proved from its reaching definitions.
- Rationale: A redundant state test suggests a nonexistent second prerequisite and makes future changes harder to reason about. Current-source matches for end_bb and is_end occur in unrelated contexts and do not establish the adjacent implication, so this is a narrow data-flow smell rather than a current-source claim.
- Scope: Adjacent traversal-state updates and boundary branches where one condition may imply another.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-abortinsert.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `SSA`
- Applies by keywords: `end_bb`, `is_end`
- Applies by change_kinds: `implementation`
- Checks:
  - Find the reaching definition of the state flag on every path into the branch and verify that the sentinel comparison necessarily sets it before the branch is evaluated.
  - Check for intervening writes, calls, or alternate entries that could invalidate the implication.
  - Construct a truth table for the update and branch, then compare it with the condition after removing the conjunct.
  - Run a focused test for sentinel reached, sentinel not reached, and previously set state, confirming unchanged control flow.
- Counterexamples:
  - The state update is not executed on every incoming path before the branch.
  - The flag can be set independently and that independent state is intentionally part of the branch decision.
  - An intervening operation can change the flag or the sentinel value before the condition is evaluated.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:62896:719b6191_fbeb436e`
- Related cards: `HG-EXP-106B57C8ACB3835B`, `HG-EXP-48A3580D72C0E6E1`, `HG-EXP-8C70DE425BEC72C0`, `HG-EXP-F64C4B80835E246D`

## `HG-EXP-8D824A1E4E7A7BF7` - State type representation relationships unambiguously

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor documentation nit; require semantic clarity but allow any grammatical wording that states the relationship accurately.`.
- Judgment: When documenting a compiler-internal representation type, use grammatical, directional wording such as “represents” or “is a representation for” so the modeled object and its representation cannot be confused.
- Reviewer intent: Make a type-level comment identify clearly which compiler object is the representation and which domain object it models.
- Desired quality: Grammatical, directional documentation that lets readers understand a compiler-internal model type without reconstructing the relationship from its uses.
- Rationale: Malformed or directionally ambiguous wording forces readers to infer whether the declared type wraps, models, owns, or is itself the underlying compiler object. A precise relationship reduces that cognitive burden without prescribing one exact sentence.
- Scope: Comments for compiler-internal C++ model or wrapper types where the representation relationship is not evident from the declaration. The current-source search produced no exact hit, and the cited IPA overview establishes domain context but not a wording convention, so this remains a narrow historical taste judgment.
- Applies by paths: `hcc1/include/ipa-struct-reorg.h`, `**/*.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `class`, `struct`
- Applies by change_kinds: `documentation`, `interface`
- Checks:
  - Read the declaration and representative uses to identify the domain object and the object that represents it.
  - Parse the comment's subject, relationship verb, and object, and verify that their direction matches the implementation.
  - Check that the wording does not accidentally claim ownership, identity, or conversion semantics that the type does not provide.
  - Compare nearby type comments for established terminology, then revise the sentence grammatically without mandating a particular suggested phrase.
- Counterexamples:
  - An unambiguous locally conventional noun phrase does not need expansion into a full sentence solely to use one preferred verb.
  - A self-evident alias may need no representation comment at all.
  - A wrapper that owns or transforms an object should document that stronger relationship instead of inaccurately calling itself only a representation.
- Taste dimensions: `documentation_precision`
- Source intents: `hgcc-plugin:63210:152b393d_eca1fec3`
- Related cards: `HG-EXP-4D4476CD03A76525`

## `HG-EXP-8DE91BB2AD94B8B7` - Rely on a Proven RTL Container Invariant

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory nit after invariant confirmation`.
- Judgment: When an immutable container is populated exclusively through NONDEBUG_INSN_P filtering, consumers should rely on that invariant instead of repeating weaker INSN_P tests; retain validation if any producer or later mutation can introduce other RTL nodes.
- Reviewer intent: Keep consumer control flow aligned with a container's verified construction contract, removing weaker repeated type tests only when that contract is complete and stable.
- Desired quality: Simple RTL processing whose branches expose real possibilities rather than contradicting established producer invariants.
- Rationale: Redundant tests create apparently meaningful dead paths and make maintainers doubt the actual container contract. Current-source hits confirm that both predicates remain in use elsewhere, but they do not establish the producer-consumer invariant at issue, so the judgment remains narrow.
- Scope: RTL target-pass loops consuming a container built by a single NONDEBUG_INSN_P-filtered producer with no intervening mutation.
- Applies by paths: `gcc/config/i386/i386-features.cc`, `gcc/config/*/*.cc`
- Applies by languages: `c++`
- Applies by ir: `RTL`
- Applies by keywords: `INSN_P`, `NONDEBUG_INSN_P`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate every insertion into the container and verify that each insertion path is dominated by NONDEBUG_INSN_P.
  - Trace all calls and mutations between construction and consumption, including aliases or non-const references that could append other RTL node kinds.
  - For each proposed INSN_P deletion, verify that the removed branch is unreachable under the established invariant and run the affected target tests or RTL dump comparison.
- Counterexamples:
  - The container also receives labels, notes, debug instructions, or values from an unfiltered producer.
  - A callback or later mutation can append nodes after the initial NONDEBUG_INSN_P-filtered construction.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:62082:04d3c34e_8c5c0873`
- Related cards: `HG-EXP-180728CDE95FC713`, `HG-EXP-22C0CA72FFEF3F90`, `HG-EXP-525965FC4E45C107`

## `HG-EXP-8E00B75304E37C5A` - Let initializers express real local-state roles

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory cleanup: require a path-sensitive data-flow proof before removing an initializer; escalate only if the initializer masks a real use-before-definition defect.`.
- Judgment: When grouped locals have different data-flow roles, reserve default or sentinel initialization for the values that actually need it; remove other initializers only after proving assignment before every read.
- Reviewer intent: Make local-state invariants visible by initializing only values whose initial state participates in control or data flow.
- Desired quality: Grouped local declarations distinguish optional sentinel-bearing results from values guaranteed to be assigned before use.
- Rationale: Uniform initialization can obscure which value represents absence and can mask a later use-before-definition error in locals that should always be assigned. Frozen source evidence found no exact identifiers and does not show the revised declaration, so this judgment is limited to the specific data-flow shape and must not override a real initialization requirement.
- Scope: Grouped GCC tree locals in IPA implementation code where one optional result needs a sentinel and peer values are intended to be assigned before use.
- Applies by paths: `gcc/ipa-*.cc`, `gcc/ipa-branch-outline.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `tree`
- Applies by change_kinds: `implementation`
- Checks:
  - Build a per-local def-use table for each changed grouped declaration, including conditional branches and early exits.
  - Identify which local's initial value is intentionally observed as an absent-result sentinel.
  - Before removing another initializer, verify that every path to its first read contains a definite assignment.
  - Compile the affected code with normal warnings and exercise branches that assign and consume each local; treat any uninitialized-use diagnostic or uncovered read as a failed proof.
- Counterexamples:
  - A local can be read after a conditional path that does not assign it, so its initializer is semantically required.
  - A constructor or explicit initialization establishes a resource or class invariant rather than merely providing a redundant scalar default.
- Taste dimensions: `explicit_invariants`, `focused_patches`
- Source intents: `hgcc:59464:2e96b3d0_0bdbebef`

## `HG-EXP-8E27A874FE4885DA` - Prove a preprocessor branch is unsupported before deletion

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `advisory cleanup; proof of non-use is required before deletion`.
- Judgment: Before deleting an apparently dormant optimizer branch, prove that its controlling macro is absent from every supported build, target, compatibility, diagnostic, and documented external-consumer path; otherwise retain or migrate the branch.
- Reviewer intent: Remove a dormant optimizer fork while protecting every supported build, target, compatibility, diagnostic, and consumer configuration.
- Desired quality: A single maintained control flow without dead or misleading conditional-compilation forks.
- Rationale: An inactive alternate branch is unlikely to be exercised and can diverge from maintained behavior, but apparent local inactivity is not proof that no supported consumer defines its guard. The frozen source search reports no exact hit and cannot prove macro absence or the contents of a companion cleanup, so this remains a conditional review question.
- Scope: Preprocessor forks in tree-SSA optimizer implementation where the guard appears locally unused and no supported owner is documented.
- Applies by paths: `gcc/tree-ssa-ter.cc`, `gcc/tree-ssa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `BAOZL`
- Applies by change_kinds: `build`, `implementation`
- Checks:
  - Search source, configuration inputs, generated-header templates, target make fragments, scripts, documentation, and tests for definitions and uses of the controlling macro.
  - Enumerate supported configurations and documented external-consumer contracts that can inject preprocessor definitions.
  - Preprocess the affected translation unit for each relevant supported configuration and verify whether the guarded branch can be selected.
  - After removal, build the affected optimizer and run focused tree-SSA tests plus the applicable regression suite.
- Counterexamples:
  - Do not remove a guard that is enabled by a supported target, compatibility mode, diagnostic build, generated configuration, or documented external consumer.
  - A rarely exercised branch is not dead when it still represents a supported configuration with an identifiable owner and test plan.
- Taste dimensions: `complete_migrations`
- Source intents: `hgcc:63352:34c65880_88af9053`
- Related cards: `HG-EXP-3329B842ED560A64`

## `HG-EXP-900FFED397435D63` - Question repeated defining-block guards in local SSA loop predicates

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Case-specific advisory cleanup: require a local proof of redundancy before requesting deletion, and retain the guard when that proof is absent.`.
- Judgment: When adjacent loop predicates test for an SSA name and exclude default definitions before querying its defining block, determine whether a repeated defining-block truthiness guard excludes any state admitted at that program point. Remove it only when the changed code supplies a local proof that it cannot fail; do not infer a general SSA attachment invariant from this pattern.
- Reviewer intent: Challenge duplicated basic-block existence conjuncts in adjacent SSA loop-membership predicates so that locally redundant checks do not obscure the substantive loop test.
- Desired quality: Locally consistent SSA loop predicates in which every guard has a demonstrated role and the decisive membership condition remains clear.
- Rationale: The source supports a local clarity concern across four adjacent predicates. Thread replies report deletion and closure, but the captured revision still contains the guards and therefore does not independently demonstrate the edit. Supplied current-source excerpts contain both guarded and unguarded defining-block lookups, while the supplied references do not establish that every non-default SSA definition has an attached basic block. The transferable lesson is therefore a local redundancy review question, not a subsystem-wide rule.
- Scope: Adjacent predicates in a loop-analysis function that check SSA kind and default-definition status before testing a defining statement's basic block and loop membership.
- Applies by paths: `gcc/tree-ssa-loop-precomp-*.cc`, `gcc/tree-ssa-loop-precomp-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `SSA_NAME`, `SSA_NAME_IS_DEFAULT_DEF`, `SSA_NAME_DEF_STMT`, `gimple_bb`
- Applies by change_kinds: `implementation`
- Checks:
  - Within the changed function, trace each operand to the predicate and verify that the SSA-name and non-default-definition tests dominate every defining-statement and basic-block access.
  - Identify the local contract, assertion, or control-flow fact that makes a missing defining block impossible; do not treat non-default-definition status alone as proof.
  - Compare adjacent operand predicates and confirm that their value sources, control-flow position, and pass-phase assumptions are equivalent before requesting the same cleanup.
  - If attachment is not evident from the local code, request focused evidence such as an existing assertion or checking test rather than approving removal of the guard.
- Counterexamples:
  - Code that is building a GIMPLE sequence and deliberately treats a definition without a basic block as a valid intermediate state.
  - A predicate that has not excluded default definitions or arbitrary non-SSA trees.
  - A similar-looking sibling predicate that runs under different phase assumptions or receives values from a different source, giving its guard a distinct role.
- Taste dimensions: `nonredundancy`, `local_consistency`, `explicit_invariants`
- Source intents: `hgcc:59832:426e6d66_334ab6bb`, `hgcc:59832:4630b739_83ce56ea`, `hgcc:59832:842f76a9_16e65a2f`, `hgcc:59832:c219b9fe_3d8e0ecc`
- Related cards: `HG-EXP-04AC32593E8FAC83`, `HG-EXP-144DDFD4B2B3D726`, `HG-EXP-39FFC08AF0FA2122`, `HG-EXP-4D802A4DA09266DA`, `HG-EXP-53EC44B903EE8E2E`, `HG-EXP-790E5A99F8B0365F`, `HG-EXP-8C70DE425BEC72C0`, `HG-EXP-B3E68FD6E296CC47`, `HG-EXP-D15BEDF2E528DC8D`, `HG-EXP-E8A708E609F8EEB2`

## `HG-EXP-902770330CC264F6` - Remove or Justify Unread Local State

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory nit-level cleanup; stronger enforcement is warranted only when the declaration causes warnings or the audit exposes incomplete intended behavior.`.
- Judgment: Remove a local declaration whose value has no reachable use and whose declaration has no required side effect; retain it when construction, destruction, conditional compilation, an interface contract, ABI, volatility, or another concrete role makes it semantically live.
- Reviewer intent: Keep plugin pass state warning-clean and auditable by ensuring every local declaration has a concrete behavioral, lifetime, configuration, interface, or diagnostic role.
- Desired quality: Intention-revealing C++ functions without effect-free dead local state or unexplained warning sources.
- Rationale: An unread local adds visual state, can trigger diagnostics, and may make omitted behavior look intentional. An apparently unread object can nevertheless perform required construction, destruction, cleanup, or configuration-specific work. Neither current-source record contains an exact implementation hit, so this remains a narrow smell rather than a claim that particular current declarations are dead.
- Scope: Local declarations in the reviewed plugin pass entry-point and dump-state implementation classes whose values appear unread on all relevant paths.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/**/passes-*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`, `plugin/hcc1/passes-plugin-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `execute_lu_layout_main`, `plugin_pass_dump_file`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace each suspect declaration's initializer, assignments, reads, writes, address escapes, macro uses, and reachable paths across every supported conditional-compilation configuration.
  - Inspect the declared type for constructor, destructor, cleanup attribute, volatile behavior, and other lifetime or language side effects before classifying the local as dead.
  - Check for interface, ABI, diagnostic, resource-management, and deferred-use obligations that may not appear as an ordinary value read.
  - If no role remains, remove the declaration and rebuild relevant configurations with the normal warning set; run affected tests or compare pass dumps for unintended behavior changes.
  - If the audit uncovers an intended but missing use, implement or clarify that behavior rather than deleting the declaration as cosmetic cleanup.
- Counterexamples:
  - An unread RAII guard may be required because its constructor or destructor controls a resource, lock, or cleanup action.
  - A declaration used only in a supported conditional-compilation branch is not dead merely because one preprocessed configuration omits its consumer.
  - A declaration required by an interface or ABI contract cannot be removed using only local read analysis.
  - A volatile, diagnostic, or other concretely side-effecting local may be semantically used without an ordinary value read.
- Taste dimensions: `diagnostic_precision`, `intention_revealing_code`
- Source intents: `hgcc:60135:19af8e6a_be39b1a7`, `hgcc:61250:d3ac94b0_d7f59e6a`
- Related cards: `HG-EXP-3EBD5FB59E722518`, `HG-EXP-65BAC7B9D6C2410A`, `HG-EXP-67D9F7800ADAE2A7`

## `HG-EXP-90E9D0E310415EC1` - Remove Refactoring Ghosts From Helper Contracts

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Required documentation correction once a mismatch is confirmed; otherwise a non-blocking clarification request.`.
- Judgment: After specializing or refactoring a helper, rewrite its contract so every named parameter, selector, mode, and behavior exists in the signature or implementation; remove descriptions of obsolete generic modes.
- Reviewer intent: Detect helper comments that still advertise a removed parameter, mode, or behavior after specialization.
- Desired quality: Function documentation synchronized with the callable interface and implemented behavior.
- Rationale: A ghost selector makes maintainers expect unsupported behavior and obscures the helper's real termination condition. The frozen upstream search found no exact implementation, and the available authoritative material supplies only general review guidance, so this remains a narrow documentation lesson.
- Scope: Function-contract comments for specialized traversal helpers in tree-SSA implementation files.
- Applies by paths: `gcc/tree-ssa-abortinsert.cc`, `gcc/tree-ssa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `KIND`
- Applies by change_kinds: `documentation`
- Checks:
  - Compare every parameter-like token in the function comment with the current signature, template parameters, captured state, and callers.
  - Trace the helper's exit and match conditions and verify that the comment describes the behavior actually implemented.
  - Search the local file for each documented mode or selector and remove the description only after confirming that the behavior is not implemented indirectly.
- Counterexamples:
  - A comment may accurately describe behavior selected through object state, a template argument, or a callback even when there is no same-named function parameter.
  - Documentation of an abstract operation should remain when a specialized helper still implements that operation indirectly.
- Taste dimensions: `documentation_fidelity`
- Source intents: `hgcc:62896:aa2c4888_a60914f1`
- Related cards: `HG-EXP-5135011A90F40FF6`

## `HG-EXP-9416685EF660A76B` - Localize pure single-use temporaries after necessary guards

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory declaration-placement nit, contingent on complete use, effect, ordering, safety, and readability analysis.`.
- Judgment: When a side-effect-free value is acquired solely for one later guarded use, evaluate it at that use or declare it in the smallest practical scope after all necessary exits and safety guards, provided evaluation count, ordering, lifetime, failure behavior, and readability remain intact.
- Reviewer intent: Keep acquisition, validity checking, and consumption together for a value used once after early exits without changing evaluation semantics or obscuring a useful predicate.
- Desired quality: Short live ranges, focused data flow, minimal mutable state, and no needless or unsafe evaluation on paths that reject before consuming the value.
- Rationale: Declaration proximity makes a single-use value's purpose easier to see and can avoid work on rejected paths. Moving or inlining its computation is safe only after proving that effects, traps, lifetime, short-circuit guards, evaluation count, and useful explanatory naming are preserved.
- Scope: Tree-SSA loop transformation functions in C++ where a pure value is assigned once and consumed by one later guarded predicate after early rejection paths.
- Applies by paths: `gcc/tree-ssa-loop-*.cc`, `gcc/tree-ssa-loop-prefetch.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `NULL`, `delta`
- Applies by change_kinds: `implementation`
- Checks:
  - Build the local's def-use chain and confirm that it is assigned once and consumed by one later condition or guard after all relevant early exits.
  - Inspect the initializer and its callees for diagnostics, state changes, volatile access, allocation, trapping behavior, lifetime effects, cost, and ordering dependencies.
  - Before moving or inlining the computation, verify that it is evaluated no more often and remains sequenced after every iterator-end, null, or other dereference-safety guard.
  - Compare the original and transformed short-circuit order and control-flow paths, then run focused tests covering successful and rejecting paths to confirm unchanged values and observable behavior.
  - Retain or rename the temporary when it is reused, expensive to compute, or its name materially clarifies a complex legality predicate.
- Counterexamples:
  - A value used by an earlier guard or by multiple branches cannot be moved next to only one later use.
  - An initializer with required side effects, lifetime implications, observable failure behavior, or trapping behavior must not be delayed merely to shorten its live range.
  - Inlining a reused or expensive computation would duplicate work or change its evaluation count.
  - A named intermediate should remain when its name makes a multi-part predicate substantially easier to audit.
  - The computation must not be moved ahead of an iterator-end, null, or other safety check that currently guards it.
- Taste dimensions: `focused_patches`, `local_consistency`
- Source intents: `hgcc:60706:291621e3_f10677c3`, `hgcc:65161:5707c0b2_165c9ac4`
- Related cards: `HG-EXP-60A0E7296B0E6C79`, `HG-EXP-65BAC7B9D6C2410A`, `HG-EXP-F4BC2D874649DD75`

## `HG-EXP-94EB13E1FC200CD0` - Keep numbered transformation comments navigable

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking nit unless the wording changes the apparent semantics of the transformation.`.
- Judgment: Numbered comments that act as a map for a multi-step CFG rewrite should name each step accurately; correct confirmed wording errors, but keep them non-blocking when executable meaning is unaffected.
- Reviewer intent: Preserve the usefulness of numbered comments as navigation aids for complex transformations while keeping purely editorial findings proportional to their risk.
- Desired quality: Accurate, readable step labels that help maintainers follow a multi-stage CFG rewrite.
- Rationale: A misleading or misspelled step label makes a long transformation harder to scan even when generated code is unchanged. Current-source verification found no exact implementation signal, and the available authoritative material does not establish the historical wording, so the lesson is limited to navigation comments shaped like the source case.
- Scope: Numbered prose annotations used to navigate construction steps in multi-stage loop or CFG transformations; excludes executable statements, identifiers, generated text, and general comment grammar.
- Applies by paths: `plugin/hcc1/tree-loop-strip-mining.cc`, `plugin/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`
- Applies by keywords: `Step`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare each numbered label with the statements immediately following it and with adjacent labels to confirm that the described construction step is accurate and the sequence remains coherent.
  - Search the surrounding file for the suspect token and verify that it is not an intentional identifier, API spelling, or domain term before requesting an edit.
  - Inspect the revised diff to confirm that only prose changed and that numbering and references to the step remain consistent.
- Counterexamples:
  - An unfamiliar spelling is an identifier or quoted external term that must remain verbatim; ordinary spell-check output is not enough to change it.
  - A comment makes a materially false claim about CFG behavior rather than containing a cosmetic typo; that requires a correctness review and should not be downgraded to this non-blocking taste card.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:59381:2cf76566_17a3248e`
- Related cards: `HG-EXP-1B4B49412CAC44A9`, `HG-EXP-B1F05E2F971B5042`, `HG-EXP-D891CA5F9D32E2A7`

## `HG-EXP-951907652C68AE1A` - Preserve hierarchy in structured comment diagrams

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking formatting request; escalate only when the layout materially misstates a relationship.`.
- Judgment: Reflow multiline relationship diagrams so each branch and level is visually distinct and consistently aligned; do not collapse independent relationships onto one ambiguous line.
- Reviewer intent: Ensure source diagrams convey ownership and data-flow relationships at a glance.
- Desired quality: Readable, consistently aligned documentation whose layout preserves hierarchy.
- Rationale: Layout carries meaning in a relationship diagram, so collapsed branches can misrepresent hierarchy even though runtime behavior is unchanged. The frozen upstream search found no exact hit, and the available architecture pages do not establish a diagram-formatting convention, so this remains a narrow taste judgment.
- Scope: Structured multiline diagrams in plugin headers that document internal hierarchy, ownership, or data flow.
- Applies by paths: `hcc1/include/ipa-struct-reorg.h`, `hcc1/include/*.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `struct`
- Applies by change_kinds: `documentation`
- Checks:
  - Render the changed comment in a monospace view and trace every child node to exactly one intended parent.
  - Verify consistent indentation and branch markers across sibling relationships.
  - Check that the reflow respects the surrounding source line-length convention.
  - Compare a reviewer's interpretation of the diagram with the structures and relationships implemented nearby.
- Counterexamples:
  - Do not require diagram notation for ordinary prose whose relationships are already unambiguous.
  - Preserve a compact one-line representation when it remains visually unambiguous and consistent with neighboring documentation.
- Taste dimensions: `local_consistency`, `ownership_clarity`, `visual_clarity`
- Source intents: `hgcc-plugin:63210:607a04d1_9883c53e`
- Related cards: `HG-EXP-0E5B0C5EB2579039`

## `HG-EXP-9540FE1D0D955CC0` - Name Opposed Enum States by the Referent They Classify

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory naming cleanup`.
- Judgment: When opposed enum constants encode membership in a non-obvious dependency or partition set, include that referent symmetrically in both names unless the enclosing type already makes it unambiguous.
- Reviewer intent: Make both sides of a paired membership state identify the set or relationship to which their in/out distinction refers.
- Desired quality: Self-documenting enum names that cannot be confused without reconstructing their meaning from comments or call sites.
- Rationale: Bare in/out wording can make opposite fusion reasons easy to reverse or misuse, while symmetric names preserve the classified concept at every use. The frozen search found no exact current-source API hit, so the historical names are not evidence of a current occurrence; the available authoritative support is limited to consistency and clarity of surrounding naming.
- Scope: Paired enum constants used as loop-partition or dependency-component fusion reasons when bare membership words omit the classified set.
- Applies by paths: `gcc/tree-loop-distribution.cc`, `gcc/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `FUSE_IN`, `FUSE_NOTIN`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - Read each enum constant at a use site without relying on an adjacent explanatory comment and determine whether the classified set is still identifiable.
  - Compare the positive and negative names and verify that they use the same referent and differ only in the intended membership relation.
  - Search the surrounding subsystem for the established term for that dependency or component concept and use it consistently in the declaration, switches, diagnostics, and dumps.
  - After a rename, search the full tree for both old identifiers and compile every affected use.
- Counterexamples:
  - An enclosing type such as a clearly named membership enum already supplies the referent, making concise in/out enumerators unambiguous.
  - The abbreviated term is an established subsystem convention and every paired state explicitly retains the same referent.
- Taste dimensions: `self_documenting_names`, `local_consistency`, `symmetric_state_naming`
- Source intents: `hgcc:62809:5c4b2af5_0da74f1b`
- Related cards: `HG-EXP-799A58107A6DD9DB`, `HG-EXP-AE6F912F62C09D44`

## `HG-EXP-973B88EF9F68EF4F` - Explain File-Scope Behavior Flags at Declaration

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required documentation for a matching non-obvious behavior control; do not extend it mechanically to self-evident local state or already documented interfaces.`.
- Judgment: Document a non-obvious file-scope mode or policy flag at its declaration, including the behavior it selects and the meaning of its default.
- Reviewer intent: Make pass-level behavior controls understandable where they are declared.
- Desired quality: Understandable and maintainable pass-level control state.
- Rationale: A name and initial value alone may not reveal which policy changes, who may toggle it, or whether the default selects conservative or aggressive behavior. Readers otherwise reconstruct the contract from distant uses, increasing the risk of stale assumptions. The frozen upstream snapshot has no exact flag hit, so this card does not claim that the historical control still exists or that every current file-scope Boolean needs a comment.
- Scope: Non-obvious file-scope Boolean or mode controls in C++ loop-pass implementations that select analysis or transformation behavior.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-group-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `aggressive_lgroup_tile`
- Applies by change_kinds: `documentation`, `implementation`, `interface`
- Checks:
  - Search every read and write of the changed file-scope flag and summarize the behavior selected by each value.
  - Inspect the declaration's adjacent comment and verify it states the selected mode, default meaning, and any non-obvious lifetime or reset rule supported by those uses.
  - Change the proposed comment's terminology into a concrete value-to-behavior table and verify every entry against the implementation.
- Counterexamples:
  - A self-evident local temporary has no distant consumers and its role is fully apparent from the enclosing expression.
  - An adjacent option table, enum contract, or established interface already specifies the flag's values and default precisely; duplicating that text would create drift.
  - A file-scope constant merely aliases a literal and does not select behavior or policy.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:59470:9745a27b_0c27c3c8`
- Related cards: `HG-EXP-1D4249F056655408`, `HG-EXP-656F5561C16BF144`, `HG-EXP-6A1735D9F146340B`, `HG-EXP-ED04EDEE4879873E`

## `HG-EXP-986283F51CC04743` - Let blank lines represent real declaration boundaries

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory nit-level formatting guidance with no claimed semantic effect.`.
- Judgment: Within a consecutive block of scheduler declarations representing one resource category, avoid internal blank lines unless the spacing marks a genuine semantic boundary.
- Reviewer intent: Make scheduler declarations visually communicate their actual conceptual grouping instead of introducing accidental boundaries.
- Desired quality: Compact, coherent declaration groups that are easy to scan without losing meaningful section separation.
- Rationale: Unmotivated vertical separation makes homogeneous declarations look unrelated and slows comparison across the group. Current-source verification found no exact upstream hit, so it does not establish that the historical spacing or declaration family remains present.
- Scope: Adjacent reservation-alias declarations within one logical group in an x86 scheduler machine description; the available current-source record cannot confirm the present formatting.
- Applies by paths: `gcc/config/i386/chengdu.md`, `gcc/config/i386/*.md`
- Applies by languages: `text`
- Applies by ir: `TARGET`
- Applies by keywords: `alias`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the declarations immediately before and after each added or retained blank line and compare their declaration form, resource family, heading, and surrounding scheduler section.
  - Remove an internal blank line only when both sides belong to the same logical declaration run, then inspect the diff to ensure that no machine-description token changed.
  - Retain or introduce spacing when the adjacent declarations change resource category, scheduling role, or documented section.
- Counterexamples:
  - A blank line between an FPU reservation-alias group and a different resource category or scheduler section communicates a real boundary and should remain.
- Taste dimensions: `semantic_grouping`, `scanability`, `visual_coherence`
- Source intents: `hgcc:60130:a8bcc0ae_0ddec409`
- Related cards: `HG-EXP-AEF1ED3B0EB9AA67`

## `HG-EXP-993A34DFE5D391E7` - Delete comments orphaned by control-flow refactors

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `maintainability_actionable`.
- Judgment: A nearby implementation comment should describe an operation or invariant still present at that location; if a refactor leaves it beside only cleanup or return code, update, relocate, or remove it.
- Reviewer intent: Keep an analysis exit path from claiming that it performs state updates that were removed or relocated.
- Desired quality: Accurate local documentation synchronized with the statements and invariants it describes.
- Rationale: An orphaned comment can send maintainers searching for nonexistent state changes and obscure what an exit path actually guarantees. The frozen upstream search produced no exact candidate API match and therefore provides no evidence that the historical comment or operation exists today.
- Scope: Implementation comments adjacent to cleanup or early-return sequences in an IPA control-flow analysis after code movement or deletion.
- Applies by paths: `gcc/ipa-branch-outline.cc`, `gcc/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `IPA`
- Applies by keywords: `edge`, `return`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - For every comment touched or stranded by a refactor, identify the exact following statement, controlled region, or invariant that it purports to describe.
  - Trace writes to the state named by the comment through the enclosing function and verify that the described update still occurs at that location.
  - If the operation moved, relocate and reword the comment beside the new implementation; if it disappeared, remove the comment.
  - Review early-return and cleanup paths separately so a comment from the main path is not accidentally attached to an exit sequence.
- Counterexamples:
  - A comment that accurately states an invariant governing an early return remains useful even when the next statement is only return.
  - A section-level comment may describe a larger controlled region rather than the immediately following statement when that scope is unambiguous.
- Taste dimensions: `source_truthfulness`, `local_consistency`
- Source intents: `hgcc:59464:fbc63502_5f21fff6`
- Related cards: `HG-EXP-0AD4B748B12E581D`, `HG-EXP-4B4118AFC649582C`, `HG-EXP-50651061E6150F1C`, `HG-EXP-C3ABBA384937B25B`, `HG-EXP-C886C55532CD461E`, `HG-EXP-E27BC817A4837A73`, `HG-EXP-EA728D91E3A99DD6`

## `HG-EXP-9A786843785D6327` - Question discarded queries repeated at their use

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Cleanup review question; remove the first call only after proving it contributes no required effect or validation.`.
- Judgment: When a query result is discarded and the same query is repeated at the consuming operation, verify whether the first call has a required effect; remove it if it is only a redundant lookup.
- Reviewer intent: Make every standalone expression in a CFG transformation sequence demonstrably contribute a value, side effect, validation, or documented precondition.
- Desired quality: Minimal transformation code in which repeated queries and discarded results have an evident purpose.
- Rationale: An unexplained discarded query adds noise and suggests a hidden side effect, forcing readers to investigate behavior that may not exist.
- Scope: Loop and CFG transformation code in C++ plugins where loop_preheader_edge is discarded and queried again for split_edge. Frozen upstream excerpts establish the APIs but not the historical sequence or the absence of effects in every version, so the current definitions must be inspected.
- Applies by paths: `plugin/hcc1/tree-ssa-*.cc`, `plugin/hcc1/tree-ssa-loop-matrix-exp.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`, `SSA`
- Applies by keywords: `loop_preheader_edge`, `split_edge`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every use of the first query's return value and confirm whether it is discarded.
  - Inspect the current declaration and definition for mutation, validation, assertions, caching, or other observable effects.
  - Compare the arguments and program state at the repeated query to ensure both evaluations request the same value without an intervening CFG change.
  - After removing a confirmed no-op query, build and run the focused CFG or loop tests for the affected transformation.
- Counterexamples:
  - A discarded call performs required validation, updates cached analysis, asserts a precondition, or mutates the CFG.
  - An intervening operation changes the loop or edge state, so the later query is intentionally a fresh observation.
- Taste dimensions: `minimality`, `intent_clarity`
- Source intents: `hgcc:61874:0f97b772_f9edcc5a`
- Related cards: `HG-EXP-6D8E34C4DBA8D75F`, `HG-EXP-8A4D96D116A8D7F2`

## `HG-EXP-9A7ED6F70F96B50A` - Remove a reference classification that no longer affects analysis

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `should remove only after current consumer tracing proves that the classification has no semantic role`.
- Judgment: A global-reference classification that no longer gates legality, profitability, or another observable analysis result should be removed rather than retained as speculative conservatism.
- Reviewer intent: Avoid maintaining conservative tree-classification logic after the analysis no longer consumes its result.
- Desired quality: Necessary, behaviorally relevant loop analysis without vestigial classification code.
- Rationale: Unused classification code adds maintenance cost and can mislead readers into believing a safety property is enforced. Verification found no exact current-source API hit for this candidate's signals, so it does not establish that an analogous check currently exists or is unused; the judgment must be reapplied only after tracing current consumers.
- Scope: New or modified loop-analysis code that classifies references as global but may no longer use that distinction.
- Applies by paths: `gcc/tree-loop-group-tile.cc`, `gcc/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `global`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Trace the classification result through every caller and prove whether changing it can affect transformation legality, profitability, diagnostics, or generated code.
  - If it has no semantic consumer, remove the check and compare focused dumps or tests before and after removal.
  - If it does affect behavior, identify the protected case and retain or replace the classification rather than deleting it.
  - Check that removal does not leave dead parameters, wrappers, or comments claiming the old conservatism.
- Counterexamples:
  - A classification that rejects an unsafe aliasing or transformation case remains behaviorally necessary.
  - A shared interface with callers outside the edited analysis cannot be removed based only on one local caller.
  - An unresolved consumer trace is insufficient evidence for deletion.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:63074:31bbbd53_96cedd7e`
- Related cards: `HG-EXP-799A58107A6DD9DB`

## `HG-EXP-9AE4DD561DC28936` - Encode exclusive GIMPLE-kind handlers as one dispatch chain

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory nit; request the change only after proving exclusivity and ruling out intentionally independent execution.`.
- Judgment: When adjacent branches compare the same single-valued GIMPLE discriminator with distinct statement codes and only one handler may apply, encode them as one mutually exclusive chain, such as an else-if chain or switch.
- Reviewer intent: Make statement-kind dispatch visibly exclusive so readers do not mistake alternative handlers for independently applicable checks.
- Desired quality: Clear, nonredundant control flow that mirrors the semantics of a single-valued GIMPLE discriminator.
- Rationale: Independent conditionals imply that multiple handlers might run, while an exclusive chain records the actual decision boundary and avoids a redundant comparison.
- Scope: Adjacent GIMPLE statement handlers in C++ IPA-plugin code that compare the same unchanged statement-code discriminator with mutually exclusive values; excludes overlapping predicates and independently required checks.
- Applies by paths: `plugin/hcc1/ipa-*.cc`, `plugin/hcc1/ipa-alias-walker.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `gimple_code`, `GIMPLE_ASSIGN`, `GIMPLE_CALL`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm that the adjacent conditions read the same unchanged discriminator and compare it with distinct single-valued codes.
  - Verify that the first handler cannot intentionally fall through into work required by the second handler.
  - Convert the branches to an else-if chain or switch, then rebuild and run the affected plugin tests to confirm unchanged behavior.
- Counterexamples:
  - The predicates overlap, test different values, or contain side effects that require independent evaluation.
  - Both handlers are intentionally allowed to run for one input.
  - The first branch exits unconditionally and the local style consistently uses separate guards, making exclusivity already explicit.
- Taste dimensions: `control_flow_clarity`, `local_consistency`
- Source intents: `hgcc:60121:c17fffd9_43b2d57b`
- Related cards: `HG-EXP-0AD4B748B12E581D`, `HG-EXP-53EC44B903EE8E2E`

## `HG-EXP-9C8F0E03C79979D7` - Use Named Enums for Shared Categorical Operation Selectors

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Maintainability recommendation for shared, purely categorical selectors; reuse an established suitable type when available and perform compatibility analysis before changing an externally fixed representation.`.
- Judgment: When the same closed categorical operation selector crosses several helper boundaries, use one suitable named enum consistently instead of raw character or numeric sentinels.
- Reviewer intent: Make a finite operation selector explicit and consistently typed across helper boundaries so its mapping is self-documenting and invalid values are visible.
- Desired quality: Type-safe, self-describing dispatch with one auditable mapping for every supported operation.
- Rationale: Raw sentinels require every caller, comparison, and dispatch site to reproduce an implicit mapping, making silent mismatches and accidental values harder to detect. Named enumerators expose the finite state space and support explicit handling. No exact current-source counterpart was verified, so this remains a narrow memory-specialization design judgment rather than a general claim about GCC interfaces.
- Scope: C++ memory-specialization helper families that pass a fixed copy, set, or compare discriminator through multiple layers.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `memcmp`, `memcpy`, `memset`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Enumerate every value created, forwarded, and dispatched by the selector; verify that named enum members cover exactly the supported operations.
  - Search the changed helpers for raw character or numeric comparisons and verify that no conversion bypasses the enum type.
  - Inspect each switch or equivalent dispatch site and require explicit handling or rejection of values outside the supported operation set.
  - Inventory the discriminator's definition, every argument supplied by callers, every comparison, and every switch case.
  - Write down the current numeric-to-operation mapping and verify that the enum conversion preserves it one-for-one at every use.
  - Compile with warnings enabled and exercise each operation variant to detect missing, duplicated, or incorrectly mapped cases.
- Counterexamples:
  - A one-off local choice with two obvious branches does not justify introducing a new enum if no selector crosses a helper boundary.
  - A selector fixed by an external serialization or ABI contract requires compatibility analysis before replacing its representation.
  - Do not replace values that represent genuine quantities, arithmetic offsets, protocol numbers, or combinable bit masks merely because only a few constants currently occur.
  - Do not introduce a new enum when an established operation-kind type already expresses the same closed set and can be reused.
- Taste dimensions: `explicit_invariants`, `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63281:364dbdba_f2f0b380`, `hgcc-plugin:63281:d9cf5484_24c0838a`
- Related cards: `HG-EXP-58D19D67B0B5272E`, `HG-EXP-F87E5EDCC1929A0A`, `HG-EXP-FF47701F0103F90D`

## `HG-EXP-9CE719FF1CCE6B52` - Use a Direct Unsigned Counter When the Index Contract Is Known

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory readability suggestion, not a behavioral blocker; request it only after verifying the API contract, representable range, conversions, and deduction requirements.`.
- Judgment: For a simple forward loop whose count and index APIs establish a representable unsigned domain, prefer a directly declared unsigned counter over deriving its type from a temporary count expression solely through decltype.
- Reviewer intent: Make a simple loop counter's established unsigned domain immediately apparent without unnecessary coupling to a temporary expression's type.
- Desired quality: Readable, concise loop code that preserves the producer and consumer APIs' actual index contract.
- Rationale: A direct declaration exposes the counter's role without requiring readers to trace a count expression merely to interpret its type. This is conditional on the concrete API, range, conversions, and overload behavior and is not a general objection to type deduction. No exact current-source counterpart was verified, so it does not establish a project-wide counter-type rule.
- Scope: Simple forward C++ plugin loops over call-argument counts or indexed GCC vec operations where the producer, length, consumer, removal, or indexing APIs independently establish the same representable unsigned domain.
- Applies by paths: `hcc1/*.cc`, `hcc1/ipa-thread-block.cc`, `hcc1/tree-loop-strip-mining.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `length`, `nargs`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the count producer and indexed consumer or callee declarations to verify that both use an unsigned domain.
  - Search the loop body for arithmetic, sentinel values, or conversions that require a type other than unsigned.
  - Build the affected translation unit with normal warnings and confirm that the direct counter produces no signedness, narrowing, or overload-resolution change.
  - Inspect the declarations of the container's length and removal or indexing APIs and record their exact return and parameter types.
  - Trace every use of the counter and verify that all possible indices are representable by unsigned and that changing the declaration cannot alter overload selection or conversions.
  - Build the affected translation unit with the repository's normal warning configuration and confirm that the direct declaration introduces no conversion or signedness diagnostic.
- Counterexamples:
  - Use auto or decltype when the count type is dependent, non-obvious, or intentionally tracks an evolving interface.
  - Do not force unsigned when the interface uses a wider size type, admits sentinel values, or requires signed arithmetic.
  - Retain a deduced or wider type when the container has a different size contract or its range may exceed unsigned.
  - Retain type coupling when a dependent container interface must deliberately propagate an exact index type through generic code.
- Taste dimensions: `local_consistency`, `readability`, `type_explicitness`
- Source intents: `hgcc-plugin:63087:2ace14aa_acd3da0d`, `hgcc-plugin:63087:2bc1ba34_e8eed7c5`
- Related cards: `HG-EXP-3D23FBFBFFF47A94`, `HG-EXP-4F2C9F0DC174AB7A`, `HG-EXP-F1CBCF30494F26E4`, `HG-EXP-F859C68301A8572B`

## `HG-EXP-9E9126A108D0B23A` - Document relationships computed by non-obvious analysis helpers

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory documentation nit for a nontrivial helper whose purpose is not self-evident.`.
- Judgment: A nontrivial helper that coordinates several analyses and compares their results should have a concise function comment naming the entities it relates and the condition represented by success.
- Reviewer intent: Make the purpose and result of a multi-analysis helper understandable without reconstructing its algorithm from implementation details.
- Desired quality: Self-explanatory compiler-analysis helpers with concise and accurate function contracts.
- Rationale: When a helper connects carried or reduction values from one loop context to induction variables in another, the relationship is not evident from individual analysis calls. A contract comment reduces misuse and makes later modifications reviewable against an explicit purpose.
- Scope: Non-obvious loop-analysis helpers that coordinate multiple carried-value and induction-variable analyses. Trivial helpers and comments that merely duplicate code are excluded. The reported added comment is absent from the supplied context, and no exact current upstream match was found.
- Applies by paths: `hcc1/tree-*precunroll.cc`, `hcc1/tree-small-loop-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `match_iv_rv`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Enumerate the helper's inputs, analysis results, comparisons, and successful return paths, then summarize the computed relationship in one or two sentences.
  - Inspect each caller and verify that the proposed function comment describes the result the caller actually relies on.
  - Confirm that the comment distinguishes the relevant inner-loop induction value from outer-loop carried or reduction values where that distinction affects the predicate.
  - Remove implementation-order narration that duplicates the body while retaining purpose, entities, and match condition.
- Counterexamples:
  - A trivial helper whose descriptive name and single expression fully expose the relationship does not require a separate contract comment.
  - A comment that repeats analysis calls without stating what their comparison means does not resolve the maintenance concern.
- Taste dimensions: `documentation_fidelity`, `explicit_helper_contracts`
- Source intents: `hgcc-plugin:63219:29939330_2a8030a1`
- Related cards: `HG-EXP-5112FE2BC65037FE`, `HG-EXP-5135011A90F40FF6`, `HG-EXP-5F7E912266ECF6BD`, `HG-EXP-BB7C977DF73722C0`

## `HG-EXP-9EBDA88C10663333` - Express complementary choices with one branch condition

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory_question`.
- Judgment: When two branches are complementary choices on one condition and the first branch cannot change that condition, express the second branch as else rather than repeating the inverse test.
- Reviewer intent: Make mutual exclusivity explicit instead of implying that an unchanged condition needs to be tested twice.
- Desired quality: Control flow that communicates its invariant directly and performs no redundant complementary check.
- Rationale: Two independent tests suggest that the condition might change or that both checks may apply independently. An else records the actual exclusivity, but frozen upstream verification found no exact matching API, so reviewers must establish the no-mutation premise from the current diff.
- Scope: Binary outer-versus-inner loop dispatch in a plugin reduction analysis using one stable loop-state condition.
- Applies by paths: `hcc1/*precunroll*.cc`, `hcc1/tree-small-loop-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `iloop`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace direct assignments, writes through aliases, and calls in the first branch that could change the tested state.
  - Prove that the two predicates are exhaustive complements for the values allowed at that point.
  - Replace the second test with else and exercise both branch outcomes.
  - Keep independent tests if the first branch can mutate the condition or if the predicates are not exact complements.
- Counterexamples:
  - Separate if statements are required when the first branch may change the tested state.
  - Two checks that can both be true, both be false, or intentionally run independently are not an if/else choice.
- Taste dimensions: `explicit_invariants`, `control_flow_clarity`, `avoid_redundant_checks`
- Source intents: `hgcc-plugin:63219:715bd7d3_0143da56`
- Related cards: `HG-EXP-0E4F306AC8ECC912`, `HG-EXP-5F7E912266ECF6BD`, `HG-EXP-F1751DA767C9A369`

## `HG-EXP-A15637855343F832` - Use exact IR terminology for exact node predicates

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: When a comment describes exactly the node form accepted by a TREE_CODE test, prefer the concrete tree-code name over a broader source-level phrase.
- Reviewer intent: Make a legality routine's documented input boundary distinguish the concrete IR node it accepts from broader source-level or analysis abstractions.
- Desired quality: Comments whose terminology maps unambiguously to the representation tested by the implementation.
- Rationale: Concrete IR terminology distinguishes an ARRAY_REF node from abstract arrays, data-reference objects, and other memory-reference forms. Current-source hits only demonstrate TREE_CODE use in an unrelated front-end header and do not locate the reviewed ARRAY_REF comment, so this remains a narrow clarity preference rather than a repository-wide rule.
- Scope: Comments on loop-legality predicates whose implementation directly restricts inputs to a named tree-code form.
- Applies by paths: `gcc/tree-loop-group-tile.cc`, `gcc/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `ARRAY_REF`, `TREE_CODE`, `data_reference`
- Applies by change_kinds: `documentation`
- Checks:
  - Compare each noun in the changed comment with the TREE_CODE values and abstraction types actually accepted by the routine.
  - Search the routine and its callers for ARRAY_REF, data_reference, and other reference forms; verify that the chosen term does not imply a wider accepted domain than the code implements.
  - Retain broader wording only when the routine intentionally operates over multiple representations rather than one exact tree code.
- Counterexamples:
  - Prose explaining source-language arrays generally need not use an internal tree-code name.
  - A comment covering data_reference objects or several memory-reference node kinds would become misleading if narrowed to ARRAY_REF.
- Taste dimensions: `explicit_invariants`, `precise_ir_terminology`
- Source intents: `hgcc:63074:c27c63d9_0d8e322e`
- Related cards: `HG-EXP-3C82E90AC2A62B3F`, `HG-EXP-61AF0DC9543C302C`, `HG-EXP-656F5561C16BF144`, `HG-EXP-799A58107A6DD9DB`, `HG-EXP-8C70DE425BEC72C0`

## `HG-EXP-A1DC74E274FAA078` - Make Scope-Bound Cleanup Conditional on Exclusive Ownership

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory refactoring suggestion; enforce only after an ownership trace proves exclusive ownership and a scope-compatible lifetime.`.
- Judgment: When a scope-local vector is the sole owner of heap-allocated records and no alias outlives or deletes them, use a scope-bound owning container and remove the separate manual deletion traversal.
- Reviewer intent: Make ownership and destruction of heap-allocated records explicit when a local collector is their sole owner.
- Desired quality: Explicit single ownership and control-flow-safe cleanup without a separate deletion traversal.
- Rationale: Binding destruction to the owning scope prevents early returns and later control-flow edits from bypassing cleanup, while the ownership precondition avoids use-after-free and double deletion.
- Scope: Scope-local collections of raw heap-record pointers in plugin pass utilities, only after exclusive deletion ownership and compatible lifetime have been established.
- Applies by paths: `hcc1/passes-plugin-utils.cc`, `hcc1/*-plugin-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `pass_timing_info`, `auto_vec`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every pointer inserted into the collector from allocation through its last use; verify that the collector is the only deleter and that no alias is used after the collector's scope.
  - Enumerate normal, early-return, and failure exits from the collecting scope and verify that owning-container destruction executes on each exit.
  - Search the changed scope for an explicit traversal that deletes the collected elements; reject a conversion that leaves both automatic and manual deletion active.
  - Exercise available paths that leave the scope at different points and check for leaks, double deletion, and post-destruction access.
- Counterexamples:
  - The vector contains borrowed pointers owned by a map, arena, garbage-collected store, or longer-lived object.
  - Another alias deletes an element or must use it after the vector is destroyed.
  - The container's destruction order is incompatible with other objects used by an element's destructor.
- Taste dimensions: `explicit_invariants`, `ownership_clarity`
- Source intents: `hgcc-plugin:64139:d1e31acd_c369c3f5`
- Related cards: `HG-EXP-60A0E7296B0E6C79`, `HG-EXP-C20142E5E52B4BF6`

## `HG-EXP-A1DE69D1E811C78F` - Fix spelling in comments that carry invariants

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Editorial spelling correction with no behavioral scope.`.
- Judgment: Correct misspellings in comments that explain profile or transformation invariants, and keep the edit behavior-neutral.
- Reviewer intent: Preserve readable and searchable terminology in comments explaining profile-sensitive transformation invariants.
- Desired quality: Accurate source commentary with behavior-neutral editorial corrections.
- Rationale: Misspelled technical terms impede reading and search even though they do not affect runtime behavior. The frozen current-source record contains no exact hit and does not establish whether the historical spelling remains, so this card preserves only the narrow editorial judgment.
- Scope: Comments in loop-versioning code that explain temporary profile consistency and contain the identified misspellings. Current-source verification does not prove their present existence.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `confistency`, `porfile`
- Applies by change_kinds: `documentation`
- Checks:
  - Search modified comment text for the exact tokens \`porfile\` and \`confistency\` and verify that intended occurrences become \`profile\` and \`consistency\`.
  - Inspect the resulting hunk and confirm that probability assignment, control flow, and executable tokens are unchanged.
  - Check nearby uses of the corrected terminology for consistency without broadening the patch into unrelated rewrites.
- Counterexamples:
  - The spelling is an exact quotation, external protocol token, test fixture, or compatibility-sensitive identifier that must remain unchanged.
  - A proposed edit also changes the described invariant or executable profile behavior and therefore requires separate semantic review.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:62809:a32c3338_0a07737e`

## `HG-EXP-A1F61B44119F1DB4` - Compare live loop objects directly for identity

- Lifecycle: `active`; kind: `taste`; generality: `gcc_domain`; enforcement: `Localized should-level maintainability preference rather than an alleged correctness failure.`.
- Judgment: When two live class loop pointers from the same active loop forest are available and the condition asks whether they identify the same object, compare the pointers directly; reserve numeric loop identifiers for diagnostics, persistence, or interfaces where the objects are unavailable.
- Reviewer intent: Express loop-object identity with the objects themselves instead of an auxiliary numeric representation.
- Desired quality: Clear, idiomatic, and robust identity conditions in GCC loop code.
- Rationale: Pointer comparison states the identity condition without depending on uniqueness or stability properties of an auxiliary number. Frozen upstream examples use direct loop-pointer equality and inequality in more than one optimization context, supporting this GCC-domain taste without proving that every numeric comparison is wrong.
- Scope: Identity comparisons between available GCC loop objects in active compiler data structures. It excludes diagnostics, persistence, structural equivalence, and nesting relationships.
- Applies by paths: `gcc/*.cc`, `gcc/tree-ssa-tensor-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `def_loop`, `hoist_loop`, `loop_father`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm both values are loop-object pointers drawn from the same active loop forest and that the condition is object identity rather than nesting, ordering, or persistent identity.
  - Replace the indirect numeric comparison mentally or in the patch with pointer equality or inequality and verify the condition's truth table is unchanged.
  - Search uses of the numeric identifier to determine whether diagnostics, serialization, logging, or cross-lifetime persistence actually requires it.
  - Run or inspect affected loop tests and a checking build after changing the comparison.
- Counterexamples:
  - Numeric loop identifiers remain appropriate in diagnostics and dump output intended for humans.
  - A persisted identifier may be required when the loop objects are not simultaneously available or do not share a lifetime.
  - Pointer equality does not replace nesting predicates or structural loop-equivalence checks.
- Taste dimensions: `explicit_invariants`, `diagnostic_precision`
- Source intents: `hgcc:59832:696a5ff1_f6153aed`

## `HG-EXP-A2542DDFBEA17124` - Separate distinct elements of an API comment

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `non_blocking_nit`.
- Judgment: When an API comment describes distinct inputs, outputs, and fallback behavior, express each as a complete, visibly separate contract element.
- Reviewer intent: Make each input, result, and fallback obligation in an API contract independently recognizable and verifiable.
- Desired quality: Readable, unambiguous API documentation.
- Rationale: Running several obligations together can cause readers to conflate what a callback receives, returns, or does when data is unavailable. The frozen upstream search found no exact API evidence for the reviewed interface, so this remains a narrow documentation judgment rather than a claim about current GCC comments.
- Scope: Explanatory comments for C++ callback or hook interfaces that document several distinct contract elements.
- Applies by paths: `hclog/hygon-logger.h`, `**/*.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `@param`, `@return`
- Applies by change_kinds: `documentation`, `interface`
- Checks:
  - List every parameter, return condition, and fallback described by the comment and map each one to a complete sentence or structured documentation item.
  - Compare the documented contract with the declaration and implementation, checking that no clause changes meaning when separated.
  - Render generated documentation when the comment is extracted by a documentation tool and verify that the elements remain visually distinct.
- Counterexamples:
  - A short label documents only one fact.
  - Two closely related clauses are already clear as one grammatical sentence.
  - Additional line breaks would separate a condition from the behavior it qualifies.
- Taste dimensions: `documentation_clarity`, `contract_readability`
- Source intents: `hgcc:62519:55518299_f286e1a7`

## `HG-EXP-A3762EA1E442C254` - Document coordinated helper-record invariants

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Non-blocking documentation nit, while leaving the documentation layout to the author.`.
- Judgment: For an internal helper record whose fields form a coordinated permutation protocol, document relationships that field types cannot express, including parallel-vector alignment, valid index domains, count and mode semantics, sentinel values, and chaining between steps; field-level comments and one complete aggregate-level explanation are both acceptable.
- Reviewer intent: Make a compact internal protocol understandable and safely maintainable without forcing readers to reconstruct it from consumers.
- Desired quality: An internal representation whose field relationships and sentinel semantics are explicit.
- Rationale: Types alone do not reveal whether vectors must stay aligned, how indices and counts interact, or how a sentinel refers to prior results. Undocumented coupling makes inconsistent updates likely. Current authoritative material establishes the vectorizer context, but no exact upstream hit confirms this particular record, so the judgment remains a narrow documentation question.
- Scope: Internal vectorizer helper records that encode conditional or SLP permutation plans through coordinated containers, counters, flags, or sentinels. It is not a blanket demand to comment every struct field.
- Applies by paths: `gcc/tree-vect-*.cc`, `gcc/tree-vect-stmts.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `gcond_permute_info`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Enumerate every initializer, producer, and consumer of the record and derive the invariants they assume.
  - Verify that comments explain parallel-container length or alignment, valid index ranges, the count field, the mode flag, sentinel meanings, and any reference to a previous result.
  - Check that a maintainer can validate a constructed record from the declaration and comments without reverse-engineering all consumers.
  - Choose field comments or an aggregate comment according to which form states the relationships once without duplication.
- Counterexamples:
  - A simple aggregate of independent, self-evident fields does not require a separate comment for every member.
  - A complete struct-level comment that already states all cross-field and sentinel invariants makes repetitive field comments unnecessary.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:60290:142dd086_35555a6d`
- Related cards: `HG-EXP-191E51B0B1BBF820`

## `HG-EXP-A533E263EFC407B9` - Explain the Purpose of Analysis-Context Aggregates

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `non_blocking_documentation_nit`.
- Judgment: Add a purpose comment to an internal analysis-context aggregate when its type name and fields do not reveal why the objects are grouped, which analysis instance they describe, or who owns nested state.
- Reviewer intent: Explain why related analysis objects are grouped and who owns them when member declarations alone do not communicate the context.
- Desired quality: Internal context aggregates with clear purpose, field relationships, ownership, and lifetime boundaries.
- Rationale: A context aggregate can look like an arbitrary bundle unless maintainers can see how its node, access structures, and other fields participate in one analysis operation. An accurate contract reduces misuse and accidental lifetime errors.
- Scope: Plugin-local IPA header aggregates that group a call-graph entity with nested analysis-access state. The frozen upstream search found no exact API hit, so it does not establish that this aggregate exists in current upstream GCC.
- Applies by paths: `plugin/hcc1/include/*.h`, `plugin/hcc1/include/ipa-struct-reorg.h`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `alias_context`
- Applies by change_kinds: `interface`
- Checks:
  - Inspect construction, population, transfer, and consumption sites to identify the analysis operation represented by the aggregate.
  - Trace each pointer, container, and nested object far enough to determine ownership and lifetime without inferring more than usage proves.
  - Verify that a leading comment explains the grouping and context boundary rather than merely restating the type name.
  - Cross-check the comment against all constructors and consumers, qualifying any ownership claim that is not uniform.
- Counterexamples:
  - A small aggregate's established type name and self-explanatory fields already communicate its complete role.
  - The enclosing type or API contract already documents the grouping, ownership, and lifetime accurately.
  - Usage does not establish ownership; the comment should describe access or association without inventing ownership semantics.
- Taste dimensions: `explicit_contracts`, `ownership_clarity`
- Source intents: `hgcc:60174:371d95c5_3f9b3c2a`
- Related cards: `HG-EXP-374493C58B79366A`, `HG-EXP-4A33869A3FBF46F1`, `HG-EXP-7EF87F5629AC1575`, `HG-EXP-EAA8F8574D726D5E`

## `HG-EXP-A60949E93839373F` - Make edited predicate return behavior auditable

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `The source proposed a direct rewrite, but transfer it as a readability review unless an actual missing-return path or semantic defect is demonstrated.`.
- Judgment: For an edited non-void predicate, prefer flatter returns only when they make return completeness materially easier to audit and a path-by-path comparison shows that the predicate is unchanged.
- Reviewer intent: Expose the policy cases and return completeness of an edited predicate while preserving its truth table and evaluation behavior.
- Desired quality: Conventionally structured, visibly total control flow whose semantics can be checked without tracing unnecessary nesting.
- Rationale: Obscured exits can make later missing-return or policy-inversion mistakes easier to introduce, but nesting alone is not a correctness defect. The supplied historical revision already returned from both top-level branches, so it does not support claiming a missing return. The frozen current-source search found no exact site, while the authoritative material supports preserving control-flow semantics rather than any mandatory guard-clause layout.
- Scope: Newly edited non-void predicates in plugin C++ where nested policy cases make total return behavior difficult to inspect. This is an auditability preference, not evidence that all nested predicates are defective or that a current upstream helper has a missing return.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `return`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate every entry-to-exit path through the edited non-void helper and record the value returned on each path.
  - Construct a truth table for the relevant policy conditions before and after a proposed flattening and compare every result.
  - Check whether reordered conditions contain calls, volatile reads, or other evaluation effects that would make an early-return rewrite non-equivalent.
  - Review the final function for an explicit value-returning exit on every reachable path.
- Counterexamples:
  - An exhaustive \`if\`/\`else\` whose two short branches already make every returned value obvious does not need flattening.
  - Do not reorder conditions when short-circuit evaluation or side effects would change behavior merely to obtain guard-clause style.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:61074:f5a8f908_8b151885`
- Related cards: `HG-EXP-63425A95B143F32F`, `HG-EXP-731AF665BCEF5410`, `HG-EXP-D802D09A931FBABF`

## `HG-EXP-A6B5BB5FC11AB3F0` - Keep Related Data-Structure Comments Terminologically Explicit

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `expected_non_blocking`.
- Judgment: Comments for related data structures that represent the same base-address concept should use one explicit canonical term; a shorter identifier may remain when useful for code readability if its abbreviation is documented separately.
- Reviewer intent: Prevent identifier abbreviations from making related data structures appear to represent different concepts.
- Desired quality: Unambiguous documentation that uses consistent domain vocabulary while allowing readable identifier abbreviations.
- Rationale: Switching terminology in adjacent prose can make readers infer a distinction that does not exist, while allowing identifier-length concerns to shorten documentation hides the relationship between structures. General review guidance supports consistent naming and documentation, but the current-source no-hit does not establish a current universal spelling for this concept.
- Scope: Adjacent documentation for related global and local base-address maps in tree-optimization code. It distinguishes prose clarity from identifier length and does not claim that the frozen upstream tree mandates one spelling; the no-hit record is only a limitation.
- Applies by paths: `gcc/tree-iv-reduce.cc`, `gcc/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `addr`, `base_address`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Inventory the identifiers and adjacent comments for the related global and local maps and map each term to the concept it denotes.
  - Verify that comments use the same explicit base-address term whenever the structures have the same semantics.
  - If an identifier remains abbreviated, locate or require a nearby function-level explanation that maps the abbreviation to the canonical term.
  - Check that any terminology difference corresponds to a real semantic distinction rather than identifier-length convenience.
- Counterexamples:
  - Different terms are appropriate when two structures intentionally represent distinct address concepts and the comments explain the distinction.
  - A widely established abbreviation need not be expanded in every identifier when doing so would reduce code readability and its meaning is documented.
  - Lengthening an identifier is not required merely to make it match prose that can remain explicit independently.
- Taste dimensions: `local_consistency`, `explicit_invariants`
- Source intents: `hgcc:59933:7bf6d078_34cba9d6`
- Related cards: `HG-EXP-0E5B0C5EB2579039`, `HG-EXP-66ED9948403B58AF`

## `HG-EXP-A8165BDA62F702B2` - Localize per-function analysis lifetimes

- Lifecycle: `active`; kind: `case_lesson`; generality: `subsystem`; enforcement: `Advisory: a non-blocking refactoring suggestion contingent on proving per-function ownership and absence of cross-function consumers.`.
- Judgment: When analysis state belongs to one function and is consumed only during that function's iteration, acquire it immediately before use and release it immediately afterward instead of using separate whole-collection setup and cleanup sweeps.
- Reviewer intent: Make ownership visible at the use site and shorten analysis lifetime when no cross-function consumer exists.
- Desired quality: Visibly paired acquisition, use, and release without unnecessary whole-collection lifecycle traversals.
- Rationale: A localized lifetime exposes ownership, reduces the amount of simultaneously live state, and removes traversals whose only purpose is lifecycle management. Keeping state live across functions remains justified when later processing consumes it collectively.
- Scope: Per-function analysis state in node-iteration passes when consumers do not span functions. The frozen upstream search produced only a no-exact-hit record, so current implementation ownership remains unverified.
- Applies by paths: `plugin/hcc1/ipa_ifcombine.cc`, `plugin/hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `IPA`
- Applies by keywords: `dominance`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate all consumers of each function's analysis state and prove that none executes after that function's node iteration or requires another function's state concurrently.
  - Trace acquisition and release through normal completion, continue paths, failures, and early returns to verify that the localized pair remains balanced.
  - Count collection traversals and analysis computations per function to confirm that localization removes setup and cleanup sweeps without moving computation into a repeatedly executed inner loop.
- Counterexamples:
  - Cross-node or cross-function processing requires every function's analysis state to remain available at the same time.
  - A shared phase-level initialization is materially cheaper or required by the API contract, and local acquisition would repeat expensive work for the same function.
- Taste dimensions: `ownership_clarity`, `localized_lifetimes`, `structural_simplicity`
- Source intents: `hgcc:60493:f5f56e39_971154b6`
- Related cards: `HG-EXP-00A1C0066573AADE`, `HG-EXP-102EF8FB63D505E1`, `HG-EXP-8887B4BA8452030F`

## `HG-EXP-A844C5412E902A9D` - Use relational prefixes only for real relationships

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Apply as a non-blocking naming suggestion unless the misleading qualifier creates a concrete risk of using the wrong value.`.
- Judgment: Use an inner or outer qualifier only when the local logic contains a meaningful nesting level or counterpart; otherwise name the value directly for its actual operand role.
- Reviewer intent: Keep local names from inventing nested or paired data-flow structure that the helper does not contain.
- Desired quality: Economical local names whose qualifiers correspond to observable roles or relationships.
- Rationale: An unsupported relational prefix makes readers search for a nonexistent counterpart and obscures a simple expression. Current upstream matches for is_zero occur in unrelated components and establish neither this local context nor a general prefix convention, so the judgment remains narrowly historical.
- Scope: Local operand names inside small IPA helper predicates that do not otherwise model nested data-flow levels.
- Applies by paths: `plugin/hcc1/ipa*.cc`, `plugin/hcc1/ipa-alignment-prop.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `inner_`, `is_zero`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Search the enclosing helper and its callers for a corresponding outer value or an actual nested level.
  - Trace the renamed value from definition to use and select the shortest name that still identifies its operand role.
  - Search the affected file for the old prefix after the rename and verify that any remaining occurrences represent genuine relationships.
- Counterexamples:
  - Retain inner and outer qualifiers when the algorithm simultaneously handles nested scopes, expressions, loops, or paired operands.
  - Do not remove a qualifier when it distinguishes two live values with otherwise identical roles and the distinction is visible in the local data flow.
- Taste dimensions: `contextual_naming`, `economy_of_names`
- Source intents: `hgcc:60493:b82a2376_eb9683f2`
- Related cards: `HG-EXP-BBB804E4E2930BE6`

## `HG-EXP-A9561B2E2FC1F8CB` - Prefer named constants for semantic mode gates

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory, low-priority maintainability correction when an exact existing mode constant is established; do not require a new abstraction merely to eliminate every literal.`.
- Judgment: When an optimization-mode comparison is intended to select a declared mode, compare against that named mode constant rather than its current numeric encoding.
- Reviewer intent: Keep optimization-mode conditions coupled to the declaration that defines the intended mode and make the selected mode evident to readers.
- Desired quality: Self-documenting mode checks that remain correct if the numeric encoding of a declared mode changes.
- Rationale: A named constant exposes the condition's domain meaning and follows changes to the declaration, whereas a raw literal requires readers to reconstruct the mapping and can become stale independently.
- Scope: Optimization-level gates in struct-reorganization IPA code where a compared value maps exactly to an existing named mode.
- Applies by paths: `plugin/**/ipa-struct-reorg.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `current_layout_opt_level`, `STRUCT_SPLIT`
- Applies by change_kinds: `implementation`
- Checks:
  - For every changed comparison involving an optimization-level state, locate the declaration, enum, or macro defining its possible values and determine whether the operand denotes one named mode.
  - Search the affected subsystem for the same semantic mode and verify that the proposed constant is the established spelling and has a compatible type.
  - Build the affected plugin after replacing the literal and exercise the target mode plus an adjacent mode to confirm that the gate still selects only the intended branch.
- Counterexamples:
  - A literal expresses an intrinsic numeric quantity, such as a count or index, and no domain constant represents it.
  - The value is part of an externally fixed serialization or protocol where its numeric encoding is itself the intended meaning.
  - Introducing a one-use name would falsely imply a domain mode that the declaration does not define.
- Taste dimensions: `reuse_existing_abstractions`, `local_consistency`
- Source intents: `hgcc:61074:a498da82_03ad8eea`
- Related cards: `HG-EXP-684CCF018A56E0FC`

## `HG-EXP-A9744B8B0FDC921C` - Construct independently owned reference trees at emission sites

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `Preferred change when a seed exists solely for per-emission unsharing; do not require reconstruction until the ownership and equivalence checks succeed.`.
- Judgment: When a reconstructible mutable reference subtree must be independent for every emitted parent, construct it at the emission site instead of retaining a seed solely for repeated unshare-and-reassign operations.
- Reviewer intent: Make per-emission tree ownership explicit while removing a redundant seed-and-copy sequence.
- Desired quality: Each emitted parent receives an independently owned mutable reference subtree through direct, locally understandable construction.
- Rationale: Fresh construction exposes the ownership boundary and avoids state whose only purpose is to feed successive copies. The supplied current-source excerpts confirm ARRAY_REF occurrences but do not establish a general rebuild-versus-unshare rule, so the judgment remains limited to reconstructible per-emission subtrees.
- Scope: Nested-loop code that builds reconstructible mutable GCC reference trees for multiple emitted parents, where each parent must own an unshared subtree.
- Applies by paths: `**/tree-ssa-*.cc`, `hcc1/tree-ssa-loop-matrix-exp.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `ARRAY_REF`, `unshare_expr`
- Applies by change_kinds: `implementation`
- Checks:
  - In each modified nested loop, locate any tree built before the inner loop and reassigned from unshare_expr before attachment to successive parents.
  - Trace mutations and ownership of every emitted parent to determine whether sharing the nested subtree is permitted.
  - Verify that all constructor operands remain available at the emission site and that direct reconstruction produces the same tree shape and type.
  - Run the affected tests with tree checking enabled, when available, and confirm that the direct-construction form introduces no sharing assertion or dump change beyond incidental tree identity.
- Counterexamples:
  - The shared node is immutable and intentional sharing is valid under its API contract.
  - unshare_expr copies an existing complex expression that cannot be reconstructed locally without duplicating semantics or evaluation.
  - The seed expression has another meaningful consumer and is not retained solely as a clone source.
- Taste dimensions: `ownership_clarity`, `implementation_directness`
- Source intents: `hgcc-plugin:63090:12fd8015_cf2c8631`, `hgcc-plugin:63090:8dcd58d7_126620eb`
- Related cards: `HG-EXP-13E70533B57B019C`

## `HG-EXP-AB8664102E75ABD9` - Express uniform alternative attributes once

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory cleanup unless current grammar or established local convention proves the repeated list redundant.`.
- Judgment: When every alternative of one machine-description pattern intentionally has the same attribute value, prefer the verified single-value form; retain a positional list when any value, wildcard, or alternative semantics differ.
- Reviewer intent: Make a uniform instruction attribute visibly invariant instead of encoding it as a repeated positional list.
- Desired quality: A concise attribute declaration that preserves alternative semantics while exposing uniformity directly.
- Rationale: Repeating one value obscures the invariant and creates maintenance noise. Frozen-source evidence confirms that single-value set_attr forms exist, but it does not prove that every repeated multi-alternative list may be collapsed, so current grammar and per-alternative behavior must be checked before applying this advisory taste.
- Scope: The same patch shape as a multi-alternative target instruction pattern whose set_attr entries are all deliberately identical.
- Applies by paths: `gcc/config/**/*.md`, `gcc/config/i386/mmx.md`
- Applies by languages: `text`
- Applies by ir: `RTL`, `TARGET`
- Applies by keywords: `set_attr`, `hygon_sse_attr`
- Applies by change_kinds: `implementation`
- Checks:
  - Count the instruction's output alternatives and the comma-separated attribute entries associated with them.
  - Normalize the entries and prove that every position has the same concrete value, including positions that might use wildcards or defaults.
  - Locate current grammar documentation or a nearby verified pattern showing that one value propagates to all alternatives; do not collapse the list if that semantics is unproven.
  - After simplification, rebuild the relevant target and compare generated attribute behavior for every alternative.
- Counterexamples:
  - An attribute list containing different values or a wildcard carries positional information and must remain explicit.
  - Repeated text must remain when the current grammar assigns independent meaning to each position despite equal spelling.
- Taste dimensions: `explicit_invariants`, `local_concision`
- Source intents: `hgcc:60130:7d7cdbcf_f35a7660`
- Related cards: `HG-EXP-E867C3370BA8EE57`

## `HG-EXP-ADACCEAB0453637D` - Remove traversal workarounds whose trigger is gone

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory cleanup unless evidence shows that the stale path now misprocesses loops.`.
- Judgment: When a traversal change eliminates the condition that required a special marker, delete the marker and all associated branches instead of formalizing an obsolete workaround.
- Reviewer intent: Prevent a superseded traversal workaround from becoming permanent state machinery after its triggering mutation behavior has been removed.
- Desired quality: Traversal logic containing only states and branches required by the current mutation strategy.
- Rationale: Stale workaround state preserves assumptions about duplicate or missed nodes after those assumptions cease to apply, making later traversal changes harder to reason about. No exact current-source API was found, so removal is justified only after the reviewed code demonstrates that the original trigger is gone.
- Scope: Special traversal state introduced to compensate for loop creation or mutation during a transformation.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `loop_state`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the exact traversal mutation that originally required the marker and verify that the current traversal no longer exhibits it.
  - Map every assignment, test, and branch associated with the marker and remove or justify the complete set as one unit.
  - Run cases that create loops during traversal and verify that every intended loop is processed exactly once after removal.
  - Check that no diagnostic, cleanup path, or later phase still depends on the marker's old meaning.
- Counterexamples:
  - If loop insertion or reordering can still cause duplicate or missed visits, retain the mechanism and represent its state explicitly.
  - Do not remove a marker that also represents an independent semantic state unrelated to the superseded traversal workaround.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:63074:d651edd2_7cbfa7ff`
- Related cards: `HG-EXP-BD9C369A5763C4B0`, `HG-EXP-F3891B80CB4004C8`

## `HG-EXP-AE6F912F62C09D44` - Make graph-invariant comments grammatical and testable

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Localized, non-blocking wording correction unless the ambiguity conceals a mismatch with executable logic.`.
- Judgment: For an explanatory comment describing a graph-membership precondition behind nearby filtering, use a grammatically complete predicate that identifies the subject, required relation, and destination set.
- Reviewer intent: Ensure explanatory comments state graph-membership requirements as complete, unambiguous predicates that can be checked against nearby filtering logic.
- Desired quality: Readable comments that expose the exact graph invariant enforced by adjacent code.
- Rationale: An incomplete predicate can obscure which node or edge endpoint must belong to an SCC and why an item is skipped. The frozen upstream search found no exact identifier match, and the authoritative material establishes the importance of CFG and graph structure rather than a general prose mandate; this therefore remains a localized taste judgment rather than evidence of a current upstream defect.
- Scope: Explanatory comments attached to SCC or graph-membership filters in loop-transformation code.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`
- Applies by keywords: `slp_scc_num`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Locate the explanatory comment immediately preceding the membership test or filter and identify its grammatical subject, relation, and set; flag a missing element that makes the requirement ambiguous.
  - Map each noun in the comment to the operands of the nearby condition and verify that the wording neither reverses the membership relation nor broadens it beyond the code.
  - Read the comment independently of identifier names and confirm that a maintainer can state which graph object is accepted or skipped and why.
  - Verify that the edit changes only the intended wording unless inspection reveals a genuine mismatch between the comment and the condition.
- Counterexamples:
  - A deliberately fragmentary label such as a short section heading is unambiguous in context and does not purport to state a full invariant.
  - Identifiers, diagnostics, and terse annotations are outside this judgment unless they serve as explanatory prose for the membership condition.
- Taste dimensions: `explicit_invariants`, `local_consistency`, `prose_clarity`
- Source intents: `hgcc:62809:ec0262c6_c6284707`
- Related cards: `HG-EXP-52A44D7D781BCE18`, `HG-EXP-656F5561C16BF144`, `HG-EXP-75CBF2DCB965FE9D`, `HG-EXP-9540FE1D0D955CC0`, `HG-EXP-ED04EDEE4879873E`

## `HG-EXP-AEF1ED3B0EB9AA67` - Use one casing for classification headings

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Nit-level style concern expanded to a file-wide normalization request.`.
- Judgment: Category-heading comments that mirror a machine-description classification should use one file-defined casing so equivalent categories remain visually consistent and searchable.
- Reviewer intent: Make classification headings form one searchable taxonomy instead of creating accidental visual distinctions through inconsistent capitalization.
- Desired quality: A coherent, readily navigable set of scheduler headings whose equivalent categories have one spelling.
- Rationale: Mixed capitalization can make equivalent labels appear conceptually different and makes systematic searching less reliable. Current-source verification found no exact upstream hit, so it does not confirm the present headings or the historical normalization.
- Scope: Category-heading comments in an x86 scheduling machine description when they mirror \`type\` or target-specific attribute classifications; current verification cannot confirm the historical file-wide result.
- Applies by paths: `gcc/config/i386/chengdu.md`, `gcc/config/i386/*.md`
- Applies by languages: `text`
- Applies by ir: `TARGET`
- Applies by keywords: `type`, `hygon_sse_attr`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate heading comments in the touched file that mirror \`type\` or the target-specific attribute classification and identify case-only variants of the same category.
  - Normalize governed headings to the file's selected casing, then perform a case-insensitive search for each category and verify that no mixed-case heading variants remain.
  - Inspect the diff and ensure that prose comments, identifiers, and semantically fixed attribute values were not changed merely to satisfy the heading convention.
- Counterexamples:
  - Do not normalize ordinary prose or an identifier whose spelling is fixed by the machine-description interface simply because a nearby category heading uses another casing.
- Taste dimensions: `local_consistency`, `searchable_taxonomy`, `navigation_clarity`
- Source intents: `hgcc:60130:b2b3da51_efc27bd3`
- Related cards: `HG-EXP-25A9B58F46B14EB7`, `HG-EXP-45B475FC9F47DF31`, `HG-EXP-48DEB36D6F2BCD9E`, `HG-EXP-986283F51CC04743`

## `HG-EXP-AEF30B1E50B80E5C` - Use mutation-oriented names for tree rewrites

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Required clarity cleanup in the historical rewrite, with the exact verb governed by local convention.`.
- Judgment: Name a function that rewrites its argument with a mutation verb such as replace, rewrite, or update; do not give it an accessor-like name.
- Reviewer intent: Make side effects visible at call sites by naming mutating operations for the action they perform rather than as value accessors.
- Desired quality: Function names that accurately advertise tree mutation and match surrounding naming conventions.
- Rationale: An accessor-like name conceals mutation, weakening local reasoning about ownership and expression state. Current evidence shows focused action-named callbacks and the checklist requires descriptive surrounding-style naming, but it does not prove that any particular verb is universally required.
- Scope: Names of local tree-rewrite functions and callbacks in the same utility subsystem. This is a narrow naming taste, not a repository-wide ban on accessor prefixes.
- Applies by paths: `hcc1/aremap-utils.cc`, `hcc1/*-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `walk_tree`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Inspect whether the function or its callback changes the supplied tree, pointed-to nodes, or caller-visible state.
  - Compare the leading verb with nearby mutating and non-mutating APIs, choosing a name that exposes the observed effect.
  - Run a complete symbol-reference search and update declarations, definitions, callers, tests, and comments consistently.
- Counterexamples:
  - An actual accessor that returns a value without caller-visible mutation may correctly use a get-oriented name.
  - A callback name constrained by an established subsystem convention need not adopt a different verb when its enclosing operation already exposes the mutation.
- Taste dimensions: `local_consistency`, `explicit_invariants`
- Source intents: `hgcc-plugin:63087:d42dde8c_2b110917`

## `HG-EXP-AF741C21FAE1336A` - Keep loop-only counters scoped and type-compatible

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory clarity cleanup with negotiable declaration spelling; recommend it only after proving the wider lifetime is unnecessary and the replacement preserves an appropriate counter type.`.
- Judgment: When a counter is used only by one loop and its pre-loop value is unconditionally overwritten by the loop initializer before any read, declare it in the loop header while retaining a type compatible with the bound.
- Reviewer intent: Remove a redundant pre-loop initialization and keep the counter within the loop without losing type compatibility with its bound.
- Desired quality: Loop control whose declaration exposes its real initial value, has no unnecessary lifetime, and uses a type appropriate for its bound.
- Rationale: Initializing a counter from its bound and immediately resetting it can use a dead value merely to acquire a type, obscuring the actual initial state and widening the name's scope. Moving the declaration is clearer only when the bound-compatible type is preserved rather than inferred blindly from an integer literal.
- Scope: Indexed C++ loops in plugin helper sources where a counter is declared immediately before one loop, reset before its first read, used only by that loop, and compared with a collection length or node count.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/*-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `for`, `auto`, `length`, `num_nodes`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the counter from declaration to first read and verify that the loop initializer overwrites the pre-loop value on every reaching path before the condition or body can read it.
  - Search all uses and address-taking operations; retain wider scope if the counter is deliberately observed after the loop or shared with other control flow.
  - Inspect the bound and indexing types before suggesting a loop-header declaration; do not infer the counter from zero when that would change the relevant type.
  - If the cleanup changes signedness or width, review the conversions and value domain separately from the scope cleanup.
- Counterexamples:
  - Keep the declaration outside the loop when its initial value can be read before the loop initializer, its final value is used afterward, its address escapes, or it intentionally controls multiple loops.
  - Do not prescribe an unsigned counter when negative or sentinel values are meaningful; choose the type from the loop's semantics and bound.
  - Zero body iterations alone do not require wider scope when the loop initializer still overwrites the prior value before evaluating the condition.
- Taste dimensions: `explicit_invariants`, `minimal_scope`, `type_clarity`
- Source intents: `hgcc-plugin:63087:6cd5463b_76e476e6`, `hgcc-plugin:63087:9b3498da_a5409705`
- Related cards: `HG-EXP-00CAEEA4E12DC9ED`, `HG-EXP-4F2C9F0DC174AB7A`, `HG-EXP-5F6C4FED563FA8AA`, `HG-EXP-778EA28B58D5D003`, `HG-EXP-8199F1403650BF3B`, `HG-EXP-846A3D170020679B`, `HG-EXP-BB2B86AB9A8AFC87`, `HG-EXP-BF4F8AD39BC03F7B`, `HG-EXP-F859C68301A8572B`

## `HG-EXP-B190503FC35DFD92` - Explain wrappers that exist for GC metadata

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `nit`.
- Judgment: When a one-field wrapper exists solely to satisfy generated garbage-collection metadata or container constraints, document that constraint beside the type.
- Reviewer intent: Preserve non-obvious compiler-infrastructure adaptations by making the reason for an otherwise redundant-looking wrapper locally visible.
- Desired quality: Self-explanatory data structures whose garbage-collection constraints are documented where maintainers encounter them.
- Rationale: Without a local explanation, a wrapper around a raw value can look accidental and may be removed or copied without the metadata that makes it necessary. Current evidence confirms GTY-annotated structures and va_gc vectors, but it does not locate the historical wrapper or establish why that specific wrapper is required.
- Scope: C++ IPA header changes introducing a one-field annotated wrapper used as an element type in garbage-collected vectors.
- Applies by paths: `gcc/ipa*.h`, `gcc/ipa-branch-outline.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `GTY`, `gty_tree_code`, `va_gc`
- Applies by change_kinds: `documentation`, `interface`
- Checks:
  - Inspect the wrapper's declaration and all uses to identify the exact generated-metadata or container constraint that prevents use of the raw element type.
  - Verify that the adjacent comment states that constraint and the reason for the wrapper rather than merely restating its field.
  - Check that the wrapper carries every required annotation and that garbage-collected containers consistently use the intended element type.
  - Search current analogous types before claiming the pattern is generally required.
- Counterexamples:
  - A structure's purpose and invariants are evident from its fields, methods, and nearby uses; an extra comment would only repeat the code.
  - The wrapper provides visible type safety or behavior independent of garbage collection, so its justification should describe that semantic role instead.
- Taste dimensions: `local_justification`
- Source intents: `hgcc:59464:d572da72_a6765406`

## `HG-EXP-B1F05E2F971B5042` - Capitalize comments that are complete sentences

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-priority editorial nit expected to be cleaned up, with no behavioral implication.`.
- Judgment: An English source comment written as a complete sentence should begin with normal sentence capitalization; do not apply this edit to fragments, identifiers, quoted code, tags, or text whose lowercase spelling is intentional.
- Reviewer intent: Make complete-sentence comments read as deliberate, polished documentation.
- Desired quality: Internally consistent English source comments with sentence capitalization applied only where sentence form is intended.
- Rationale: Consistent capitalization distinguishes finished prose from shorthand and makes nearby documentation easier to read. Frozen-source verification found no exact API hit and does not demonstrate the historical comment, while authoritative evidence supplies only generic local-consistency guidance; this remains a narrow editorial taste.
- Scope: English comments in GCC or plugin C++ sources that are written as complete sentences; excludes fragments, identifiers, code samples, quotations, and structured tags.
- Applies by paths: `plugin/**/*.cc`, `gcc/**/*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `function`
- Applies by change_kinds: `documentation`
- Checks:
  - Classify each changed comment as a complete sentence, fragment, list label, code quotation, identifier description, or documentation tag before editing capitalization.
  - For complete sentences, inspect the first alphabetic prose word and verify normal capitalization and locally consistent terminal punctuation.
  - Rescan adjacent comments in the same declaration or field block to ensure the edit improves consistency without changing quoted identifiers or code.
- Counterexamples:
  - A comment beginning with a lowercase identifier, option, function name, or quoted code should preserve that spelling.
  - A deliberately fragmentary field label, list item, or documentation tag is not required to use sentence capitalization.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:60493:89dc6664_2be4e783`
- Related cards: `HG-EXP-5C15DF81813050A5`, `HG-EXP-813693DDD48D11A6`, `HG-EXP-94EB13E1FC200CD0`, `HG-EXP-D891CA5F9D32E2A7`, `HG-EXP-DFDA88BC48D0469B`

## `HG-EXP-B1F2990E600CE6BC` - Name retained state for its semantic role

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory naming correction after the consolidation boundary has been established`.
- Judgment: After consolidating candidate-state containers, name the retained container for the semantic set it represents rather than for its former implementation-only role.
- Reviewer intent: Make a consolidated container's name describe the semantic set it now represents rather than a superseded implementation role.
- Desired quality: State names that communicate possibility, authority, and contents accurately after consolidation.
- Rationale: Consolidation can broaden which consumers rely on a retained container. Leaving a narrow or overly authoritative old name can obscure whether entries are candidates, confirmed facts, or a particular consumer's cache. The frozen-source search found no exact hit, so the proposed semantic distinction must be derived from current producers and consumers.
- Scope: Local IPA array-remap containers whose consumer role changes after equivalent state is consolidated.
- Applies by paths: `hcc1/ipa-array-remap.cc`, `hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `arr2ele_type`, `possible_arr2ele_type`
- Applies by change_kinds: `rename`
- Checks:
  - List the retained container's producers and consumers after consolidation and write a one-sentence invariant describing what membership means.
  - Compare the proposed name with nearby names for candidate, possible, and confirmed state and verify consistent terminology.
  - Rename the declaration and all uses atomically, then search for the old identifier to detect stale references.
  - Verify that the new name does not overstate certainty, ownership, lifetime, or value semantics.
- Counterexamples:
  - Do not rename when consolidation leaves the retained container's semantic role unchanged and the existing name already states that role accurately.
  - A compatibility-sensitive public name may require a staged alias or migration even when a clearer internal name exists.
- Taste dimensions: `ownership_clarity`, `local_consistency`
- Source intents: `hgcc-plugin:63087:e4cc6288_4575ad04`
- Related cards: `HG-EXP-178C870086411B4D`, `HG-EXP-2A3593FCF3863CC3`, `HG-EXP-C399A7A44AE36B9F`

## `HG-EXP-B29960FD214CDB11` - Treat unexplained standalone empty statements as editing residue

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `cleanup_required`.
- Judgment: A newly introduced standalone empty statement is a review smell unless the surrounding construct deliberately requires an empty body and makes that intent explicit.
- Reviewer intent: Keep implementation hunks free of accidental no-op syntax that obscures intent and can conceal more consequential empty-body errors.
- Desired quality: C++ implementation code in which every statement is intentional and empty control bodies are visibly distinguished from stray semicolons.
- Rationale: A no-op semicolon may not change behavior, but it looks like editing residue and normalizes a syntax shape that can hide accidental empty control bodies. The frozen current-source record contains no exact source hit and does not confirm the reported deletion, so enforcement is limited to syntax visible in the reviewed diff.
- Scope: Standalone empty statements introduced in C++ IPA implementation hunks, excluding required declaration terminators and explicit empty control bodies.
- Applies by paths: `gcc/ipa-*.cc`, `gcc/ipa-branch-outline.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `;`
- Applies by change_kinds: `implementation`
- Checks:
  - Search changed C++ lines for the pattern ^\[\[:space:\]\]\*;\[\[:space:\]\]\*(//.\*)?$ and inspect every match in context.
  - For a semicolon following an if, loop, or declaration, verify from the parse structure whether it is a deliberate body, an ordinary declaration terminator, or a separate empty statement.
  - Require a deliberate empty control body to be made evident with the surrounding structure or an explanatory comment, then confirm removing any other match does not alter parsing.
- Counterexamples:
  - A declaration's required terminating semicolon is not a standalone empty statement.
  - A deliberately empty loop or conditional body made explicit by its structure or comment should not be removed as accidental residue.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59464:addabb7d_c200cca1`
- Related cards: `HG-EXP-2D4C8A165E1F2219`, `HG-EXP-66B278EEB8412D1B`, `HG-EXP-D802D09A931FBABF`

## `HG-EXP-B3E68FD6E296CC47` - Remove SSA definition null guards only under a local SSA-name proof

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required cleanup only when the diff demonstrates the local SSA-name precondition`.
- Judgment: In the evidenced patch shape, remove a null-result check around \`SSA_NAME_DEF_STMT\` only when every reaching path has already established that the exact operand is an \`SSA_NAME\`. Preserve checks for supported GIMPLE kinds and expression forms. When the condition is specifically recognizing a default definition, use \`SSA_NAME_IS_DEFAULT_DEF\` instead of reproducing that representation test.
- Reviewer intent: Make defensive branches reflect a locally established SSA-name invariant without weakening validation of the definition form.
- Desired quality: SSA analysis whose guards encode proven local preconditions while retaining the checks that determine which definition forms the analysis supports.
- Rationale: The supplied diffs place the disputed null checks after an explicit \`SSA_NAME\` test or after control flow has handled default definitions separately, and the review threads consistently distinguish the redundant null branch from the statement-form checks that remain necessary. The supplied SSA documentation says each SSA name has one definition, while the current-source excerpts show a function documented as operating on SSA names consuming the defining statement directly. That evidence does not establish an unconditional API contract for arbitrary trees or every compiler state, so the lesson is limited to diffs where the same precondition can be demonstrated locally.
- Scope: C++ GIMPLE/SSA analysis matching the evidenced patch shape in IPA, loop-unswitching, and tree-SSA implementation classes: a defining-statement null check after the operand's SSA-name status is locally established. Excludes arbitrary tree inputs, unrelated lookup APIs, and paths where that precondition cannot be proved.
- Applies by paths: `**/ipa-*.cc`, `**/*unswitch*.cc`, `gcc/tree-ssa-*.cc`, `hcc1/ipa-struct-reorg.cc`, `hccx/elunswitch.cc`, `gcc/tree-ssa-loop-manip.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `SSA_NAME`, `SSA_NAME_DEF_STMT`, `SSA_NAME_IS_DEFAULT_DEF`
- Applies by change_kinds: `implementation`
- Checks:
  - For each changed null comparison involving \`SSA_NAME_DEF_STMT\`, trace dominating guards, early returns, and relevant caller contracts to verify that the exact operand is established as an \`SSA_NAME\` on every reaching path.
  - Separate the null-result test from GIMPLE-kind and expression-shape tests; remove only the null branch and retain every check that rejects a definition form the analysis does not support.
  - If a condition manually combines \`SSA_NAME_DEF_STMT\` with a \`GIMPLE_NOP\` test, determine whether its sole question is default-definition status and use \`SSA_NAME_IS_DEFAULT_DEF\` only when it expresses that same decision.
- Counterexamples:
  - The operand can reach the lookup without an established \`SSA_NAME\` precondition; this lesson does not justify removing validation for an arbitrary tree.
  - A different lookup or compiler state can legitimately represent absence with a null result; the evidence here establishes no rule for that case.
  - The statement-kind or expression-shape branch rejects definitions the analysis cannot handle; removing it together with the null check would weaken the analysis.
  - The code needs a property of the defining statement other than default-definition status; replacing that inspection with \`SSA_NAME_IS_DEFAULT_DEF\` would answer a different question.
- Taste dimensions: `explicit_invariants`, `signal_to_noise`
- Source intents: `hgcc-plugin:63228:cb37d29a_090b9b65`, `hgcc-plugin:63272:8adeba62_6d938159`, `hgcc-plugin:64107:5d48db27_f4e42d1c`, `hgcc-plugin:64107:9168a444_5025fa11`, `hgcc:63979:9f2a73c4_eaa4aae5`
- Related cards: `HG-EXP-04AC32593E8FAC83`, `HG-EXP-144DDFD4B2B3D726`, `HG-EXP-22C0CA72FFEF3F90`, `HG-EXP-24EB5EB02102B846`, `HG-EXP-3826CC0221A385A2`, `HG-EXP-39D4D313BA9E92A2`, `HG-EXP-4D802A4DA09266DA`, `HG-EXP-790E5A99F8B0365F`, `HG-EXP-8C1722854EFB83F0`, `HG-EXP-8C70DE425BEC72C0`, `HG-EXP-900FFED397435D63`, `HG-EXP-E8A708E609F8EEB2`

## `HG-EXP-B441F587CCBF4826` - Remove commented-out implementation that competes with live behavior

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Requested cleanup and accepted in the evidenced review; require deletion only after confirming that no explanatory value is lost.`.
- Judgment: Remove commented-out implementation when it merely duplicates or has been superseded by adjacent live code and contributes no rationale; retain comments that explain intent, constraints, or non-obvious invariants.
- Reviewer intent: Distinguish stale source fragments from comments that preserve rationale, constraints, or invariants.
- Desired quality: Source in which executable behavior has one authoritative representation and comments explain rather than duplicate it.
- Rationale: Dead implementation in comments can diverge from live behavior and force maintainers to decide which version is authoritative. Frozen current-source verification found no exact API match and cannot establish whether the historical fragment remains, while the available checklist supplies only general maintenance guidance.
- Scope: Changed C++ loop-analysis code containing a commented-out conditional equivalent to adjacent live code and no explanatory rationale.
- Applies by paths: `hcc1/**/*.cc`, `hcc1/aremap-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `if`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Compare the commented fragment with adjacent live statements and determine whether it expresses the same condition or operation.
  - Search nearby text for an explanation of why the fragment is disabled or for an invariant that would be lost on deletion.
  - Confirm that removing the fragment leaves the operative behavior and useful explanatory prose intact.
  - Review the resulting comment block for references to code that no longer exists.
- Counterexamples:
  - A comment explains why a tempting implementation is invalid or records a required constraint.
  - Pseudocode documents an algorithm at a higher level instead of duplicating source syntax.
  - A disabled workaround remains documented with a clear reason and lifecycle marker.
- Taste dimensions: `maintainability_clarity`, `ownership_clarity`
- Source intents: `hgcc-plugin:64799:5c5fcd0d_1832f1ff`
- Related cards: `HG-EXP-0536E42A85AE5841`

## `HG-EXP-B4424FD6F9A3B9D2` - Correct misspelled control identifiers that remain in use

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory spelling concern that becomes a required correction only if the counter remains in the implementation.`.
- Judgment: If a local counter or guard remains part of eligibility logic, correct misspelled identifiers and update every reference without mixing the rename with an unreviewed semantic change.
- Reviewer intent: Keep eligibility logic readable and searchable by correcting misspelled local control-state names when that state remains necessary.
- Desired quality: Consistent identifiers that reveal the role of counters and thresholds in transformation control flow.
- Rationale: A misspelled control identifier slows reading and symbol search. If the entire policy and its machinery are deleted, however, a standalone rename is redundant. No exact current-source hit establishes that the historical identifier or block still exists.
- Scope: Local depth counters in newly modified loop-transformation eligibility logic; this is not authorization for unrelated typo sweeps.
- Applies by paths: `gcc/tree-ssa-tensor-hoist.cc`, `gcc/tree-ssa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `depht`, `depth`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Search the modified function for both the misspelled and corrected forms and require one consistent spelling if the state remains.
  - Trace the variable's initialization, updates, and uses before and after the rename to confirm identical control flow.
  - Build the affected translation unit and run the relevant tests so a missed reference cannot survive silently.
  - If the enclosing machinery is deleted, verify that neither spelling nor dependent state remains.
- Counterexamples:
  - Deleting an obsolete counter and all of its uses makes a separate spelling-only edit unnecessary.
  - An externally fixed identifier or serialized field name cannot be renamed as though it were a private local variable.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:59832:12ce36d6_951a6d39`
- Related cards: `HG-EXP-705EE1B207036145`

## `HG-EXP-B5DCCB116CEDE0B2` - Explain non-obvious legality exemptions locally

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Should-level maintainability request; require a rationale when the safety implication is opaque, but do not treat the predicate as functionally wrong solely because a comment is absent.`.
- Judgment: Give a non-obvious guard that bypasses remaining transformation validation a nearby rationale naming the safety fact it establishes; do not add comments that merely restate a self-explanatory predicate.
- Reviewer intent: Make guards that waive remaining legality checks expose the safety fact on which the exemption depends.
- Desired quality: Locally understandable transformation-legality code whose exceptional paths preserve an explicit safety argument.
- Rationale: Without the safety rationale, a maintainer cannot reliably judge whether removing, retaining, or broadening the exemption changes transformation legality. The historical resolution confirms that a comment was added but does not show its wording, and the current-source search found no exact API hit, so no particular comment text or current implementation is endorsed.
- Scope: Early exits and guards in compiler transformation-legality code that exempt definitions or dependencies from later checks.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-tensor-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `reduc_array_index`, `verify_depend`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate each early return or loop continuation that skips remaining dependence or legality checks, then identify the exact fact that makes those checks unnecessary.
  - Read the predicate implementation, its name, and nearby invariants; if they do not make the safety implication evident, require an adjacent rationale that connects the predicate to the skipped checks.
  - Verify that the rationale describes why the exemption is safe and remains accurate if the predicate is broadened; reject comments that only translate the condition into prose.
- Counterexamples:
  - A helper whose documented contract and name already state the exact safety invariant does not need a nearby comment that repeats the contract.
  - An early exit that merely avoids redundant work and does not waive a legality obligation is outside this judgment.
- Taste dimensions: `local_consistency`, `explicit_invariants`
- Source intents: `hgcc:59832:4f6bf560_a906401b`
- Related cards: `HG-EXP-07B2E7FCDAB67896`, `HG-EXP-1919AB586567BA0E`, `HG-EXP-53EC44B903EE8E2E`, `HG-EXP-6D8E34C4DBA8D75F`, `HG-EXP-8997ACE370932B33`

## `HG-EXP-B6F4F87D7CB9EC5F` - Wrap and space dense nested conditions consistently

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `non-blocking formatting correction when the inconsistency is visible from adjacent handwritten code`.
- Judgment: When a changed handwritten C++ condition exceeds the nearby line-width convention, break it at clear logical, comparison, or nested-call boundaries and apply the surrounding spacing convention to both control-statement and call parentheses.
- Reviewer intent: Make a deeply nested handwritten condition easier to scan by addressing both excessive horizontal length and locally inconsistent parenthesis spacing.
- Desired quality: Readable, locally consistent formatting that exposes a condition's structure without changing its expression.
- Rationale: A long condition with tightly packed parentheses obscures its operands and nesting. Consistent breaks and spacing make that structure easier to review while keeping the underlying expression unchanged.
- Scope: Handwritten, deeply nested C++ conditions in IPA-oriented plugin implementation files when the diff and adjacent code expose both an overlong line and inconsistent parenthesis spacing.
- Applies by paths: `plugin/hcc1/ipa-*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `TYPE_CANONICAL`, `TREE_TYPE`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare each changed nested condition with nearby handwritten conditions for line length, break placement, and spacing before opening parentheses.
  - If the condition exceeds the local width convention, identify a clear logical, comparison, or nested-call boundary and verify that reformatting preserves the operands, operators, and parenthesis sequence.
  - Check control-statement spacing and call-expression spacing separately against adjacent code so that neither category is overlooked.
- Counterexamples:
  - A short condition already matches the surrounding wrapping and spacing convention, so adding breaks would reduce clarity.
  - Grouping parentheses are not control-statement or call openings; callable spacing should not be applied to them.
  - Nearby code establishes no consistent width or breakpoint convention, so this occurrence does not justify inventing a component-wide numeric rule.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:61074:e191fb1b_909fad58`
- Related cards: `HG-EXP-04BA8F8C2B19A10F`

## `HG-EXP-B766A57116CED25A` - Content-free section markers are comment noise

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory cleanup expected in the current patch, but not a correctness blocker.`.
- Judgment: Treat a comment heading that contains only an ordinal or punctuation as a maintainability smell when it labels a command block but conveys no purpose; remove it or replace it with a descriptive heading.
- Reviewer intent: Prevent decorative comment markers from masquerading as useful documentation in manually maintained build scripts.
- Desired quality: Section comments make command groups easier to scan and explain their purpose.
- Rationale: An empty heading interrupts scanning, suggests missing documentation, and adds maintenance surface without explaining the adjacent commands. The frozen upstream search found no exact supporting API evidence, so this remains a narrow historical shell-script judgment.
- Scope: Added or modified comment headings in manually maintained packaging-oriented shell scripts, particularly markers preceding environment or setup command blocks.
- Applies by paths: `build-script/**/*pack*.sh`, `build-script/pack-deb.sh`
- Applies by languages: `shell`
- Applies by ir: `NONE`
- Applies by keywords: `#2.`
- Applies by change_kinds: `script`
- Checks:
  - Inspect every added or modified comment-only line in matching scripts; after removing the comment delimiter and whitespace, flag headings containing only digits and punctuation.
  - For each flagged heading, inspect the immediately following command block and verify that the heading names the block's purpose or has been removed.
  - Confirm that blank separators and comments containing an actual description are not reported.
- Counterexamples:
  - A blank line used solely to separate command groups needs no explanatory text.
  - A numbered heading that also describes the following commands is not content-free.
  - Generated scripts whose comments are replaced by their generator are outside this maintenance judgment.
- Taste dimensions: `maintainability_clarity`, `signal_over_noise`
- Source intents: `hgcc:57561:e23e7a85_456aed9a`

## `HG-EXP-B9D807FB60BD4D48` - Hoist proven terminator handling out of statement scans

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `Review-required simplification for the established local contract, not a demonstrated correctness blocker.`.
- Judgment: When a private helper's complete call set proves that a basic block ends in a conditional, extract that condition once and scan only preceding statements instead of rediscovering the terminator inside each iteration.
- Reviewer intent: Make a backward traversal express its real job and avoid repeated checks when every caller already establishes the terminal condition.
- Desired quality: Efficient, structurally clear data-flow scans with explicit and non-duplicated preconditions.
- Rationale: One-time condition handling inside a statement loop adds a repeated branch and obscures that the traversal is meant to analyze statements before an already validated terminator.
- Scope: Private IPA helpers whose full call set already proves a conditional terminator before a backward statement scan. Current-source hits show generic GIMPLE_COND usage but do not verify the helper, its callers, or the reported restructuring.
- Applies by paths: `gcc/ipa-*.cc`, `gcc/ipa-branch-outline.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `IPA`
- Applies by keywords: `GIMPLE_COND`, `gimple_cond`, `can_outline_branch_from_cond_bb`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate every call site of the helper and verify that each one establishes the terminal statement's GIMPLE_COND kind before the call.
  - Confirm that the helper is private to the proven call set or that its interface encodes the precondition strongly enough to prevent unvalidated calls.
  - Inspect iterator initialization and verify that condition extraction occurs once before the loop and that traversal begins at the preceding statement.
  - Run checking-enabled focused tests covering accepted conditional blocks and noncanonical blocks rejected before the helper is entered.
- Counterexamples:
  - If any caller can pass an unvalidated block, a local kind guard remains necessary and should not be removed for loop simplicity.
  - A traversal intentionally searching for any conditional among multiple statements cannot assume that only the terminator matters.
  - A helper with an expanding or externally visible call surface should prefer an encoded or locally checked precondition over an undocumented caller convention.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:59464:166d7617_0f239586`
- Related cards: `HG-EXP-50651061E6150F1C`, `HG-EXP-53EC44B903EE8E2E`

## `HG-EXP-BADEB9A53B46DA0B` - Treat an unused computed semantic value as a missing-contract smell

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Suggested nit whose resolution may expose a correctness precondition.`.
- Judgment: A newly computed transformation value that is never consumed is a review signal: either use it to enforce the contract it represents or remove it after proving it is unnecessary.
- Reviewer intent: Investigate why a transformation-derived value is computed but unused, connecting it to validation or removing it deliberately.
- Desired quality: Warning-free code in which computed transformation metadata has a visible semantic purpose.
- Rationale: Mechanically silencing an unused value can conceal a restriction that the implementation assumes but never checks. Current upstream matches show iv_step being consumed in other algorithms, which is a useful near-miss but does not prove how the project-local value should be used.
- Scope: Loop-transformation plugin code where freshly computed induction metadata is unused beside documentation of a narrow supported domain; current-source uses elsewhere do not establish the same contract.
- Applies by paths: `hcc1/*.cc`, `hcc1/lblock-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `iv_step`
- Applies by change_kinds: `implementation`
- Checks:
  - Use compiler diagnostics or a direct use search to confirm that the computed value is genuinely unused on every configuration and path.
  - Trace the value's producer and nearby documentation to determine whether it represents a supported-domain restriction.
  - If it encodes a precondition, consume it in the appropriate check; otherwise remove the computation and verify that it has no side effects.
  - Rebuild with the project's warning settings and rerun the affected loop-transformation tests after either resolution.
- Counterexamples:
  - The computation has required side effects even though its returned value is unused; deleting it changes behavior.
  - An unused parameter is mandated by a callback interface; that is a different smell and may require an explicit annotation.
  - Conditional compilation consumes the value in supported configurations that were not visible in the reviewed diff.
- Taste dimensions: `explicit_invariants`, `diagnostic_precision`
- Source intents: `hgcc-plugin:63087:6836654e_48721e6a`
- Related cards: `HG-EXP-3EBD5FB59E722518`, `HG-EXP-6D49A16B1CACB073`, `HG-EXP-CB920BC841D98AE2`, `HG-EXP-D76104B822B16F80`, `HG-EXP-F6BA674B8F441238`

## `HG-EXP-BB2B86AB9A8AFC87` - Use range iteration for element-only traversal

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: Prefer range-based for loops for element-only traversal; retain indexed iteration when the position or index-sensitive mutation is part of the algorithm.
- Reviewer intent: Express element-wise traversal directly and avoid unnecessary index bookkeeping without hiding genuine index semantics.
- Desired quality: Concise, idiomatic C++ iteration with fewer bounds and increment mistakes and a clear statement of traversal intent.
- Rationale: Manually maintaining an index and length adds boilerplate and opportunities for bounds or increment errors when the body only consumes each element. Forcing range iteration when the index is meaningful or the container is mutated can instead obscure behavior. No exact upstream API match was found, so this remains a local style lesson.
- Scope: C++ loop-pass implementation changes containing index-and-length loops whose bodies consume each element but do not otherwise use the position.
- Applies by paths: `hcc1/tree-loop-type-promotion.cc`, `**/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `for`
- Applies by change_kinds: `implementation`
- Checks:
  - For each changed indexed loop, enumerate every use of the index outside the element-access expression.
  - Confirm that the loop traverses all elements and does not perform index-controlled removal, insertion, skipping, or mutation before proposing range iteration.
  - Choose a value or reference binding that preserves the original copy, constness, and mutation semantics.
  - Compile and run the affected pass tests after conversion, retaining indexed loops wherever the index remains semantically useful.
- Counterexamples:
  - An index used to correlate parallel containers, report a position, or compute another value is part of the algorithm and supports indexed iteration.
  - A loop that erases elements or otherwise mutates the container in an index-sensitive way should not be mechanically converted to range iteration.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63331:c72a495c_0d94db8e`
- Related cards: `HG-EXP-00CAEEA4E12DC9ED`, `HG-EXP-846A3D170020679B`, `HG-EXP-AF741C21FAE1336A`, `HG-EXP-BF4F8AD39BC03F7B`

## `HG-EXP-BB7C977DF73722C0` - Make non-obvious loop-topology contracts local

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Low-priority maintainability guidance; require documentation only when the structural contract is genuinely non-obvious.`.
- Judgment: Place a compact shape or relationship description beside a specialized loop-topology matcher when its accepted nesting and sibling structure is not evident from its predicates.
- Reviewer intent: Let maintainers verify a specialized topology matcher without reconstructing its entire structural contract from traversal predicates.
- Desired quality: A locally visible, accurate, and reviewable explanation of the accepted loop shape.
- Rationale: Matchers that combine parent, child, sibling, and dependency predicates can hide their effective contract. A local explanation reduces review effort and the chance that a later predicate change silently diverges from the intended topology.
- Scope: Specialized pre-unroll loop-topology matchers whose contract is encoded across several structural predicates. No exact matcher symbol was found in the frozen upstream source, so this does not assert a current upstream API or documentation requirement.
- Applies by paths: `hcc1/tree-small-loop-precunroll.cc`, `**/*precunroll*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `match_loops_tree_shape`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Enumerate the parent, child, sibling, and dependency conditions implemented by the matcher.
  - Compare every edge and relationship in the proposed diagram or prose with those predicates.
  - Check representative accepted and rejected loop shapes against both the implementation and its description.
  - Place the explanation at the matcher or at the single predicate that authoritatively defines the shape.
- Counterexamples:
  - A simple predicate whose name and implementation directly express one relationship does not need a topology diagram.
  - A matcher generated from an authoritative declarative schema should reference that schema instead of duplicating it.
  - A nearby explanation that describes only one accepted shape is harmful if the implementation intentionally accepts several shapes.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63219:bb393bbb_9eeac653`
- Related cards: `HG-EXP-5112FE2BC65037FE`, `HG-EXP-9E9126A108D0B23A`, `HG-EXP-F1751DA767C9A369`

## `HG-EXP-BBB804E4E2930BE6` - Name hierarchy temporaries by semantic role

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Nit-level readability suggestion allowing either role-bearing renaming or adequate local documentation.`.
- Judgment: When several same-typed temporaries represent successive semantic roles in a hierarchy, use role-bearing names or adjacent documentation that makes each level's purpose and ordering explicit.
- Reviewer intent: Make the role and ordering of same-typed hierarchy values locally recoverable so reviewers can detect use of the wrong level.
- Desired quality: Self-explanatory hierarchy traversal in which names or adjacent documentation expose the meaning of each collected type.
- Rationale: Numbered names conceal why each value was collected and make wrong-level substitutions hard to spot when traversal logic changes. Available verification establishes only IPA and call-graph context, found no exact plugin API, and does not validate the historical names; apply this taste only to a visible multi-level role chain.
- Scope: HCC1 IPA hierarchy traversal code that collects several same-typed values for distinct levels and later matches them together.
- Applies by paths: `plugin/hcc1/ipa*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `type1`, `type2`, `type3`
- Applies by change_kinds: `rename`, `documentation`, `implementation`
- Checks:
  - Trace each temporary from definition to use and assign it a distinct semantic hierarchy role.
  - At the comparison or match site, verify that names or adjacent comments let a reader recover the expected level ordering without rereading the traversal.
  - Review a case with distinguishable hierarchy levels and confirm that each use consumes the intended role.
- Counterexamples:
  - Short generic names are acceptable when each role is immediate, unique, and unambiguous in a small expression.
  - Numbered levels can be appropriate when the numbers are the documented semantic model and are used consistently rather than standing in for unnamed roles.
- Taste dimensions: `semantic_naming`, `local_reasoning`
- Source intents: `hgcc:60135:797d1198_bafb582f`
- Related cards: `HG-EXP-A844C5412E902A9D`, `HG-EXP-DD595E2C061684B9`

## `HG-EXP-BD301476D412612F` - Validate a multiline example before reporting delimiter errors

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `tentative_non_blocking_question_withdrawn`.
- Judgment: Before flagging an unmatched delimiter in a multiline example, inspect or parse the complete example; a delimiter closed on a later line is not a defect.
- Reviewer intent: Ground syntax findings in the complete example so documentation defects are caught without requesting changes for locally misleading fragments.
- Desired quality: Accurate, copyable examples and evidence-based review findings.
- Rationale: A real imbalance makes an example unusable, but reviewing only the opening line creates false positives and unnecessary edits. The frozen upstream search found no exact API evidence for the example, so its historical resolution supports only this whole-snippet review question.
- Scope: Multiline C++ examples embedded in source comments where a delimiter opened on one line may close later in the same example.
- Applies by paths: `hclog/hygon-logger.h`, `**/*.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `});`
- Applies by change_kinds: `documentation`
- Checks:
  - Extract the full example, including continuation and final lines, and pair every opening delimiter with its closing delimiter.
  - Paste the example into a minimal translation unit or run an appropriate syntax parser when surrounding declarations can be stubbed safely.
  - Request a correction only when the complete snippet or parser output demonstrates an imbalance.
- Counterexamples:
  - The closing parenthesis appears on the final line of the example.
  - The excerpt omits lines that are visibly part of the same code block.
  - The delimiters balance, but the example fails for an unrelated missing declaration or type.
- Taste dimensions: `whole_context_review`, `review_precision`
- Source intents: `hgcc:62519:578271a0_de989900`

## `HG-EXP-BDE02B8BAFBBE4B5` - Remove dormant executable debug scaffolding

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Direct cleanup request for touched code: remove the experiment or justify and implement it through supported controls; the smell is not a behavioral rejection by itself.`.
- Judgment: Remove commented-out executable debug, verification, or CFG-manipulation blocks from production loop-pass code unless the capability has an ongoing purpose and is implemented as live code behind supported dump controls.
- Reviewer intent: Keep production loop transformations clear and route maintained diagnostics through supported, general activation mechanisms.
- Desired quality: Production code without ambiguous disabled statements or function-specific diagnostic experiments.
- Rationale: Dormant statements perform no checking, obscure whether required work was intentionally disabled, and risk accidental reactivation. Function-specific gates also make diagnostics nondeterministic and unmaintainable; supported dump controls provide an explicit activation path when the capability is genuinely needed.
- Scope: Commented-out debugging, diagnostic, CFG-cleanup, and verification statements adjacent to active Tree-SSA loop-transformation code.
- Applies by paths: `gcc/tree-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `DIAGNOSTICS`, `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `TDF_DETAILS`, `dump_file`, `dump_printf_loc`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect added or modified comments for calls, assignments, braces, semicolon-terminated statements, hard-coded function names, or disabled conditions.
  - Classify each code-like block as explanatory pseudocode, maintained diagnostics, or stale executable scaffolding.
  - If the capability is needed, implement it as compiled, generally useful code behind the appropriate dump file and flags, then exercise dumping disabled and enabled on more than one function.
  - If it is not needed, delete the block, function-specific gate, and related locals.
  - After removal, rebuild and run the targeted transformation tests to confirm that active CFG cleanup, SSA maintenance, diagnostics, and behavior are unchanged.
- Counterexamples:
  - A concise explanatory comment or illustrative pseudocode may remain when it explains an algorithm or invariant and cannot be mistaken for disabled production logic.
  - A live, compiled, generally useful diagnostic correctly gated by supported dump flags and covered by a maintained inspection path is not dormant scaffolding.
- Taste dimensions: `deterministic_configuration`, `diagnostic_precision`
- Source intents: `hgcc:62809:27face42_ffe5d1ee`, `hgcc:62809:8989bc9f_48b2c2ee`
- Related cards: `HG-EXP-0286B1A505E89269`, `HG-EXP-3EBD5FB59E722518`, `HG-EXP-67D9F7800ADAE2A7`, `HG-EXP-C63141FE99C79062`, `HG-EXP-E56D5FBB44832FF8`

## `HG-EXP-BE8174E721674616` - Collapse boolean-only lookup branches when the contract is clear

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking concision nit; accept only a direct spelling whose mapping has been checked, with no preference for a polarity-changing rewrite.`.
- Judgment: When both arms of a capability branch merely return complementary boolean constants from one pointer-or-tree lookup, prefer a single direct comparison that expresses the same null mapping.
- Reviewer intent: Remove control-flow boilerplate from a capability wrapper once the lookup's boolean interpretation is explicit.
- Desired quality: A concise direct return that evaluates the lookup once and remains easy to read.
- Rationale: An if/else that only converts a lookup result to true or false adds structure without adding behavior. The accepted rewrite is absent, and current-source evidence only shows NULL_TREE used as a sentinel in other APIs, so the preference is conditional on verifying the local lookup contract and is not support for any particular operator.
- Scope: Target-capability wrappers that return bool from a pointer-or-tree lookup and otherwise contain only complementary constant-return branches.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `NULL_TREE`, `movmask`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm that both branches only return complementary boolean constants and perform no logging, cleanup, mutation, or additional checks.
  - Verify that the proposed direct expression evaluates the lookup exactly once and makes the null-to-boolean mapping explicit.
  - Compare the original and proposed results for both null and non-null lookup outcomes before accepting the readability change.
- Counterexamples:
  - Keep the expanded control flow when either branch has side effects, cleanup, diagnostics, or additional conditions.
  - Do not collapse the branch when the direct expression would make an unusual lookup contract less clear than the explicit branches.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:63281:41fe4e5e_470ecc6a`
- Related cards: `HG-EXP-03874197EC05EA5E`, `HG-EXP-0586CBD706F9B898`

## `HG-EXP-BE9D890A38E78955` - Delete dead definition-block lookups after helper refactors

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `required_cleanup`.
- Judgment: After moving definition lookup into a helper, remove local statement and block computations whose values are unread, provided evaluating them has no required side effect, assertion, or diagnostic role.
- Reviewer intent: Keep local SSA data flow aligned with actual ownership after a shared helper takes over definition lookup.
- Desired quality: Uncluttered and warning-free validation code with no misleading dead dependencies.
- Rationale: Dead intermediates suggest a dependency that no longer exists and can conceal an incomplete refactor. Current upstream hits show that the identifier \`def_bb\` has legitimate uses elsewhere; they do not prove that any similarly named computation in a reviewed patch is dead, so liveness must be established locally.
- Scope: Local SSA dominance-validation loops immediately after lookup responsibility moves into a shared helper.
- Applies by paths: `gcc/tree-ssa-loop-manip.cc`, `gcc/tree-ssa-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `SSA`
- Applies by keywords: `def_bb`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every use of the local definition statement and block variables after the helper call is introduced, including conditional and macro-expanded uses.
  - Inspect each initializer and lookup for assertions, diagnostics, state changes, or other effects that would make evaluation significant even if its result is unread.
  - Remove only the proven-dead computations, then rebuild with unused-variable diagnostics enabled.
  - Run the focused dominance-validation tests and verify that the helper still performs every required lookup and validation.
- Counterexamples:
  - Retain an apparently unused operation when its evaluation performs required validation, emits a diagnostic, updates state, or can trigger an intentional assertion.
  - A \`def_bb\` local consumed by a later dominance query is not dead merely because another helper performs a similar lookup.
  - A use hidden behind conditional compilation must be accounted for before deleting the computation.
- Taste dimensions: `reuse_existing_abstractions`, `diagnostic_precision`
- Source intents: `hgcc:62594:90da92a4_0d35ca03`
- Related cards: `HG-EXP-17CDDB42C24FC45F`, `HG-EXP-53EC44B903EE8E2E`, `HG-EXP-65BAC7B9D6C2410A`

## `HG-EXP-BF475E3A3ECC7B3B` - Return equivalent Boolean predicates directly

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking advisory nit, conditional on proving polarity, conversion, evaluation count, ordering, and absence of branch-specific effects.`.
- Judgment: When side-effect-free branches do nothing except return complementary Boolean literals, prefer returning the equivalent predicate or polarity-correct negation directly.
- Reviewer intent: Expose a Boolean function's decisive predicate without redundant control flow while preserving evaluation and all surrounding behavior.
- Desired quality: Concise Boolean code whose result and polarity are immediately visible.
- Rationale: When the condition already computes the result, repeating it as literal-return branches adds reading surface and edit points without behavior. The simplification remains a narrow readability preference, not a universal syntax rule, and is valid only after exact semantic equivalence is established.
- Scope: Boolean-return simplifications in C++ compiler and plugin implementation files where one condition selects literal true and false results and no branch-specific behavior exists.
- Applies by paths: `gcc/tree-loop-*.cc`, `hcc1/tree-*.cc`, `plugin/**/ipa*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `false`, `return`, `true`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm that both branches contain only complementary Boolean returns and that the surrounding region performs no logging, cleanup, mutation, instrumentation, or other observable work that would be removed or reordered.
  - Construct a two-row truth table for the original control flow and proposed expression, including any required negation and empty or nonempty boundary inputs.
  - Check implicit conversions, overloaded operators, and the function's Boolean return contract.
  - Confirm that the predicate is evaluated the same number of times and that threshold calculations, counter updates, and other surrounding effects retain their order.
  - Run focused tests for both predicate outcomes and compare relevant dumps, diagnostics, warnings, and behavior.
- Counterexamples:
  - Retain explicit control flow when either branch performs cleanup, logging, mutation, instrumentation, or another required side effect.
  - Do not collapse returns that encode a tri-state, nullable value, second condition, branch-specific conversion, or information beyond a predicate and its complement.
  - Explicit branches may remain when they carry meaningful prediction, diagnostic, control-flow annotations, or deliberately distinct diagnostic or breakpoint locations.
- Taste dimensions: `concise_control_flow`, `local_consistency`, `local_simplicity`, `test_oracle_quality`
- Source intents: `hgcc-plugin:63219:2b57bae0_d577ac30`, `hgcc:59470:904b9652_202e9a2d`, `hgcc:60493:1b7c5a8b_5f0d50d5`
- Related cards: `HG-EXP-36E6FB88701188FD`, `HG-EXP-42BDACA408EE9BCC`, `HG-EXP-E69DCDB48E9CB7D2`, `HG-EXP-EA728D91E3A99DD6`

## `HG-EXP-BF4F8AD39BC03F7B` - Localize one-loop GIMPLE statement iterators

- Lifecycle: `active`; kind: `taste`; generality: `subsystem`; enforcement: `Minor should-level style and maintainability recommendation with no implied behavioral change.`.
- Judgment: When a GIMPLE statement iterator is initialized for and used only by one for loop, declare it in that loop's initializer and use inferred typing when the initializer makes the iterator type clear.
- Reviewer intent: Align a GIMPLE statement iterator's declaration and initialization with the sole loop that uses it.
- Desired quality: Directly initialized GIMPLE traversal state with no unnecessary scope outside its owning loop.
- Rationale: Two accepted review threads identify the same statement-iterator pattern: a separate declaration immediately precedes the iterator's sole loop. They support a local-scope preference for this GIMPLE iterator family, but not a rule for unrelated C++ iterator types.
- Scope: C++ GIMPLE basic-block statement scans in compiler implementation and adjacent integration code when one loop is the iterator's sole owner. It does not establish a convention for arbitrary C++ iterators.
- Applies by paths: `gcc/*.cc`, `hclog/*.h`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `gimple_stmt_iterator`, `gsi_start_bb`, `for`
- Applies by change_kinds: `implementation`
- Checks:
  - Search the enclosing function for every use of the GIMPLE statement iterator and apply the lesson only when one loop is its sole use.
  - Confirm that the loop initializer creates the iterator and that inferred typing makes the statement-iterator type evident.
  - After localizing the declaration, compare the loop's start, termination, advancement, and body uses to ensure the refactoring changes only scope and initialization form.
  - Compile the affected C++ translation unit or inspect its build result after the refactoring.
- Counterexamples:
  - A statement iterator inspected after the loop or reused by another loop needs a wider scope.
  - An iterator from another type family is outside this evidence even if it is used by one loop.
  - A change that alters traversal start, termination, advancement, or iterator use is not this style-only cleanup.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59832:6a9fbf34_9a3bde89`, `hgcc:62519:4811b14a_45754228`
- Related cards: `HG-EXP-00CAEEA4E12DC9ED`, `HG-EXP-1E8B4BCE24FA0709`, `HG-EXP-800CF6BAFC014ABE`, `HG-EXP-846A3D170020679B`, `HG-EXP-AF741C21FAE1336A`, `HG-EXP-BB2B86AB9A8AFC87`

## `HG-EXP-BFA0597AE4205BA3` - Question one-use aliases of cheap tree queries

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory cleanup, becoming a definite request only after def-use and expression analysis show no semantic or clarity benefit.`.
- Judgment: A local that merely names one cheap, stable tree query for a single nearby test is a cleanup smell; prefer the direct query when adjacent conditions already use that form.
- Reviewer intent: Keep decision points direct and locally consistent by removing aliases that add no stability, lifetime, typing, or readability benefit.
- Desired quality: Concise control flow whose local names represent meaningful state or concepts.
- Rationale: A one-use alias adds indirection and can imply reuse or distinct semantics that do not exist. The direct expression better exposes the decision when evaluation cost, stability, lifetime, and type are unchanged.
- Scope: Single-use locals around tree-code predicates in C++ compiler-plugin code.
- Applies by paths: `hcc1/aremap-utils.cc`, `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `TREE_CODE`, `VAR_DECL`
- Applies by change_kinds: `implementation`
- Checks:
  - Count the alias's value uses within the changed function and verify that there is only one nearby use.
  - Inspect the initializer for side effects, instability, material cost, lifetime control, or intentional type conversion.
  - Compare adjacent predicates for the established local form, then apply the direct rewrite and build the affected component to detect type or warning changes.
- Counterexamples:
  - The local prevents repeated or unstable evaluation, owns a lifetime, or preserves an important type conversion.
  - A meaningful name explains a non-obvious semantic concept or the value is reused across separated decisions.
- Taste dimensions: `local_consistency`, `minimal_indirection`
- Source intents: `hgcc-plugin:63087:194e5337_b3a30d3a`
- Related cards: `HG-EXP-126D7485DEEB185D`, `HG-EXP-5B5F4D941E5A5E0A`, `HG-EXP-799A58107A6DD9DB`, `HG-EXP-8C70DE425BEC72C0`

## `HG-EXP-C0C82C02451E0378` - Use or remove extracted operand locals

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Raise as a low-severity clarity or warning-cleanliness nit and accept either consistent reuse or justified removal.`.
- Judgment: When operands are extracted into named locals for paired pattern checks, use those locals consistently in the original and reversed orders; if the names add no clarity, remove the declarations instead of leaving them unused.
- Reviewer intent: Ensure named operand locals serve a visible purpose and make paired pattern checks readable without leaving warning-prone declarations or repeated extraction expressions.
- Desired quality: Clear, symmetric operand handling without unused declarations or needless repetition.
- Rationale: Unused locals can produce warnings and suggest omitted logic, while repeated extraction hides the symmetry of trying both operand orders. Verification found no exact current-source API hit, so the card does not claim that the historical locals or expressions remain present.
- Scope: Paired GIMPLE pattern checks in plugin IPA code that extract two operands and test both argument orders.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `var1`, `var2`
- Applies by change_kinds: `implementation`
- Checks:
  - Count references to each newly extracted local and compile the affected target with its normal warning configuration to detect unused declarations.
  - Inspect the paired calls and verify that one receives the operands in the original order and the other receives the same locals in reversed order.
  - If removing the locals instead, verify that repeated extraction has no side effects, cost, or changed-value semantics between calls.
- Counterexamples:
  - The extraction must be reevaluated after an intervening mutation, so reusing a cached local would change behavior.
  - A local is used only in an enabled conditional-compilation branch and is not unused in the relevant build configuration.
- Taste dimensions: `signal_to_noise`, `explicit_symmetry`
- Source intents: `hgcc:60135:b0f16e7b_2e2909ba`
- Related cards: `HG-EXP-39FFC08AF0FA2122`, `HG-EXP-46BC35A3B0867AD7`

## `HG-EXP-C142DD7F15B95C1E` - Return predicates directly when branches add no behavior

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: When both arms of a branch do nothing except translate one predicate into true and false, return the predicate directly after preserving any shared work that must occur first.
- Reviewer intent: Make a traversal stop condition immediately visible and remove branch structure that can drift without carrying behavior.
- Desired quality: Concise, idiomatic boolean control flow with unchanged evaluation order and side effects.
- Rationale: A branch that only restates a boolean condition adds noise and gives later edits two equivalent forms to keep synchronized. This is a low-priority clarity preference: the frozen upstream snapshot has no exact API hit, and the available IPA architecture pages do not establish a coding rule for this expression shape.
- Scope: IPA or plugin traversal callbacks where a shared counter update is followed by a two-arm translation of one comparison into boolean literals.
- Applies by paths: `**/ipa-*.cc`, `plugin/hcc1/ipa-lap-dp.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `generate_poev_1`, `depth`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm that one arm returns true, the other returns false, and neither arm performs logging, cleanup, mutation, or other work.
  - Compare the original condition with the proposed returned expression to verify identical polarity, evaluation count, and short-circuit behavior.
  - Keep any counter decrement or other shared operation before the direct return and verify it still executes exactly once.
  - Compile the affected callback and run its boundary-depth test to confirm the traversal stops at the same point.
- Counterexamples:
  - Branches with distinct cleanup, diagnostics, instrumentation, or mutation must remain explicit or be refactored separately.
  - A branch whose arms return values other than the predicate's exact truth mapping cannot be replaced by returning the predicate.
  - An intentionally explicit branch used to distinguish semantically named outcomes may be clearer than a dense predicate, especially when the condition is complex.
- Taste dimensions: `control_flow_directness`, `conciseness`
- Source intents: `hgcc:62443:d2201564_c23c200b`
- Related cards: `HG-EXP-440016F351B38D5A`, `HG-EXP-F1F7B500F3FB927B`

## `HG-EXP-C20142E5E52B4BF6` - Reorder coupled fields as one record

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Maintainability recommendation; elevate to a correctness concern when independent mutation can mispair fields.`.
- Judgment: When several fields form one logical record and must be reordered together, store them in one sortable element instead of independently mutating parallel collections.
- Reviewer intent: Make the association between report fields structural before applying any reordering operation.
- Desired quality: A single representation of each logical record that cannot lose field associations during sorting.
- Rationale: Parallel collections encode their association only through an index invariant, which a partial or future refactor can break. Combining the fields makes the association explicit and allows one reorder operation to preserve it. The verification set has no exact current-source API match, so no present container layout is asserted.
- Scope: Runtime-sized plugin timing or summary collections that reorder paired names and statistics as a unit.
- Applies by paths: `hcc1/passes-plugin-utils.cc`, `hcc1/*plugin*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `qsort`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify collections indexed in lockstep and trace every insertion, deletion, resize, swap, and sort that must preserve their association.
  - Confirm that the collections have a one-to-one cardinality invariant and that each index denotes one logical report record.
  - Define one entry type containing the coupled fields, populate one collection, and make the comparator accept that entry type.
  - Test empty, singleton, multi-entry, duplicate-key, and tie cases; after sorting, verify each name remains paired with its original statistics.
- Counterexamples:
  - A structure-of-arrays layout with a measured performance requirement and one shared permutation can preserve associations without conversion.
  - Separate collections with different cardinalities or no joint reordering do not constitute one sortable record.
- Taste dimensions: `ownership_clarity`, `explicit_invariants`
- Source intents: `hgcc-plugin:64139:28914bca_562f9b9c`
- Related cards: `HG-EXP-A1DC74E274FAA078`, `HG-EXP-C399A7A44AE36B9F`

## `HG-EXP-C32427C52219FD3B` - Distinguish provisional support limits from temporal behavior

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `minor_nit`.
- Judgment: Use wording that distinguishes a provisional unsupported case from a temporal relation, and describe a restriction as temporary only when the patch context supports an intention to relax it later.
- Reviewer intent: Make a comment accurately distinguish support deferred for now from a technical relationship to time.
- Desired quality: Documentation that states the current optimization boundary precisely without implying either permanence or a promised future feature.
- Rationale: Words for time-related behavior and words for limited duration communicate different contracts. Precise wording helps readers tell a current implementation boundary from an enduring semantic restriction without overstating future plans.
- Scope: Limited to comments describing a currently unsupported optimization case whose future relaxation can be established from the patch context. Frozen current-source verification found no exact hit and therefore cannot confirm that intention for current GCC.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-array-remap.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `SSA`
- Applies by keywords: `temporally`, `temporarily`
- Applies by change_kinds: `documentation`
- Checks:
  - Identify whether the comment describes time-dependent semantics, current lack of support, or a planned future relaxation.
  - Compare the wording with the implemented guard, nearby TODO, tests, and stated support plan.
  - If future relaxation is not established, use neutral wording such as currently unsupported instead of promising that the restriction is temporary.
  - Re-read the revised comment as a support contract and confirm that no behavior change is implied.
- Counterexamples:
  - Temporal is the correct domain term because the code models a relationship in time.
  - The limitation is an intentional permanent legality boundary.
  - There is no evidence of planned relaxation, making temporary an unsupported promise.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63087:8533f9a3_e643005c`
- Related cards: `HG-EXP-81E95C2B815FECDF`, `HG-EXP-891095FCA6171116`

## `HG-EXP-C399A7A44AE36B9F` - Expose completeness invariants in predicate names and contracts

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `suggestion`.
- Judgment: When a predicate validates completeness across parallel metadata collections, name it for completeness and document at its definition which collections and cardinality must agree.
- Reviewer intent: Make a multi-field validation predicate reveal both the relationship it enforces and the meaning of success or failure.
- Desired quality: Semantically named validation code with its parallel-metadata completeness invariant documented at the point of definition.
- Rationale: A length-oriented name can hide that several collections jointly represent one complete record and that any mismatch rejects the optimization. Verification found no exact current-source hit for the helper, so the specific field relationship remains a narrow historical lesson; the authoritative evidence supports naming and explicit invariants only at a general level.
- Scope: C++ IPA validation helpers that compare several parallel branch-metadata collections with a declared element count.
- Applies by paths: `gcc/ipa*.cc`, `gcc/ipa-branch-outline.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `check_branch_info_length`, `check_branch_info_completeness`
- Applies by change_kinds: `documentation`, `rename`, `implementation`
- Checks:
  - Enumerate every metadata field read by the predicate and write the exact cardinality relationship it enforces.
  - Verify that the definition comment names all participating collections, the expected count, and what a false result means to callers.
  - Inspect every caller and confirm that its success and failure handling agrees with the documented completeness semantics.
  - Check that the predicate name describes the semantic validation result rather than one incidental length operation.
  - Search updates to the parallel collections and verify that the predicate covers each collection that contributes to completeness.
- Counterexamples:
  - A trivial predicate checks one field and its complete contract is apparent from its established name and type.
  - Collections are intentionally allowed to have different cardinalities, so describing equality as a completeness invariant would be false.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:59464:e108422a_ad5b3884`
- Related cards: `HG-EXP-50651061E6150F1C`, `HG-EXP-B1F2990E600CE6BC`, `HG-EXP-C20142E5E52B4BF6`, `HG-EXP-CC86B53A45383373`, `HG-EXP-EAA8F8574D726D5E`

## `HG-EXP-C3ABBA384937B25B` - Keep one explanation in one comment block

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `nit`.
- Judgment: When adjacent comments explain the same routine or concept at the same scope, present them as one conventionally formatted documentation block.
- Reviewer intent: Protect the association between commentary and the routine or concept it explains by keeping one explanation structurally cohesive.
- Desired quality: Cohesive, conventionally formatted comments whose scope and relationship to the documented code are immediately clear.
- Rationale: A detached continuation can appear to document a different declaration and can drift independently during maintenance. Current-source verification found no exact API signal for this prose-only judgment, so it supports a narrow local taste rather than a current GCC-wide convention.
- Scope: Comment changes in C++ IPA implementation files where adjacent blocks attach to the same analysis routine and one reads as a continuation of the other.
- Applies by paths: `gcc/ipa*.cc`, `gcc/ipa-branch-outline.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `/*`
- Applies by change_kinds: `documentation`
- Checks:
  - Map each sentence in adjacent changed comment blocks to the declaration, routine, or decision it documents.
  - If adjacent blocks map to the same entity and one continues the other's thought, verify that the patch combines them into one block with consistent formatting.
  - Re-read the combined block beside the documented code and confirm that no sentence changes scope or loses necessary separation.
- Counterexamples:
  - Adjacent comments document different declarations or independent decisions even though they use similar terminology.
  - A separate warning or precondition must remain visually distinct to preserve its scope.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:59464:bfeca5d8_73562993`
- Related cards: `HG-EXP-6CE1B017684F174A`, `HG-EXP-993A34DFE5D391E7`, `HG-EXP-E27BC817A4837A73`

## `HG-EXP-C4EBD9CB7529F116` - Add a Transformation Example Only When It Clarifies

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Optional advisory documentation improvement, requested only when a practical and accurate example materially improves comprehension.`.
- Judgment: When an overview leaves a non-obvious IPA transformation difficult to visualize, consider adding the smallest accurate before-and-after or recognized-pattern example that materially improves comprehension; keep it optional when precise prose is sufficient or no honest compact example exists.
- Reviewer intent: Make a non-obvious transformation's recognized shape and result concrete without imposing an inaccurate, unstable, or disproportionately costly second specification.
- Desired quality: Self-contained optimization documentation with a compact, accurate illustration when prose alone does not communicate the transformation's eligibility and effect.
- Rationale: A validated example can reveal an input-to-output relationship faster than prose, especially when branch or memory behavior matters, but an inaccurate or oversized example can hide decisive legality conditions, duplicate implementation detail, and drift. Current-source records do not confirm the particular transformations, so this remains an optional, case-local documentation preference.
- Scope: Overview documentation for non-obvious C++ IPA plugin transformations whose recognized shape, eligibility, or before-and-after effect may not be readily understandable from prose.
- Applies by paths: `plugin/**/ipa*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `IPA`
- Applies by keywords: `if`, `pass_data`
- Applies by change_kinds: `documentation`, `implementation`, `new_file`
- Checks:
  - Read the overview without consulting the implementation and determine whether a maintainer can identify the minimum input shape, eligibility conditions, output shape, and preserved behavior.
  - If the effect remains opaque, derive the smallest representative example from the implementation and tests and verify it against the actual legality conditions and rewrite result.
  - Ensure the example distinguishes the recognized pattern from an unsupported one and does not omit a decisive precondition.
  - Compare every branch, trapping-operation, and memory-behavior claim in the example with the implementation and tests.
  - Remove incidental implementation detail and confirm that a reader can still state what changes and what remains preserved.
  - Reject an example that depicts unsupported behavior, duplicates the implementation, is too large to clarify the main idea, or is likely to drift.
  - If concise prose already communicates the transformation or no stable compact example can do so honestly, record that assessment and do not require an example for uniformity.
- Counterexamples:
  - A conventional or simple rewrite fully conveyed by a short, precise description does not need a before-and-after example.
  - A straightforward local helper whose input and result are explicit in its contract does not need a transformation illustration.
  - A transformation whose decisive legality or safety conditions cannot be represented honestly in a compact example should not receive a misleading simplification.
  - An example that omits a decisive condition, depicts unsupported behavior, or reproduces implementation detail is worse than a precise prose overview.
- Taste dimensions: `concrete_explanations`, `documentation_signal_to_noise`, `self_contained_documentation`
- Source intents: `hgcc:60135:edb0cb9b_2e885bc3`, `hgcc:60493:3e09c77e_c5b4f1b3`
- Related cards: `HG-EXP-2E619CCC9EB0D307`, `HG-EXP-6A1735D9F146340B`, `HG-EXP-D9D529939DD87C3D`, `HG-EXP-F5DD770B7EDA2311`

## `HG-EXP-C529B61E080800C8` - Name Vectorizer Abstractions for Present Semantics

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Exploratory, non-blocking naming question or nit; request a rename only after current shared semantics are verified, and do not mandate a particular spelling.`.
- Judgment: When vectorizer state or an abstraction is being generalized from loop exits toward shared isomorphic-branch handling, inspect its present consumers and invariants before renaming it: use shared terminology only for genuinely shared behavior, and retain precise loop- or exit-specific wording while the semantics remain narrow.
- Reviewer intent: Make vectorizer names reflect verified current consumers and invariants rather than loop-specific history or an unimplemented generalization roadmap.
- Desired quality: Recognizable names that communicate the abstraction's current semantic boundary without preserving stale terminology or promising unsupported behavior.
- Rationale: Loop- or exit-specific terminology can mislead once a capability is genuinely shared, while branch-general terminology overstates an incomplete implementation. Common storage alone does not establish common semantics, contextual source hits do not identify the reviewed field, and no particular replacement abbreviation is authoritative; the name must follow verified behavior.
- Scope: Naming decisions for C++ vectorizer abstractions and common state being staged from multi-exit loop handling toward shared isomorphic-branch behavior.
- Applies by paths: `gcc/tree-vect*.cc`, `gcc/tree-vect*.h`, `gcc/tree-vect-loop-multi-exit-condition.cc`, `gcc/tree-vectorizer.h`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `SLP`, `vec_info`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - Trace the abstraction's declaration, constructors, accepted inputs, callers, reads, writes, and mode-specific casts.
  - Classify each consumer as loop vectorization, basic-block SLP, or genuinely shared, including unsupported and early-return paths.
  - Determine whether the invariant describes multiple exits specifically or a general isomorphic-branch capability; do not infer semantics merely from storage in common state.
  - Compare the name's scope words with the verified behavioral boundary and with established terminology used by nearby state and consumers.
  - If support remains incomplete, retain precise loop or exit terminology or document the narrower invariant; if support is complete, request terminology that no longer implies an exit-only boundary.
  - Evaluate proposed names for recognizability and semantic accuracy without treating a suggested abbreviation or spelling as mandatory.
- Counterexamples:
  - A helper inside a generalized algorithm may still represent only the exit subset and can accurately retain exit terminology.
  - A field stored in common state for convenience may retain loop terminology when its invariant and every consumer remain loop-specific.
  - A roadmap or pending follow-up does not justify branch-general terminology before the implementation supports those cases.
  - Removing stale loop wording does not require adopting an abbreviation that is less recognizable than established terminology.
- Taste dimensions: `abstraction_alignment`, `explicit_invariants`, `semantic_naming`
- Source intents: `hgcc:60290:2d881103_48cb77a8`, `hgcc:60290:9ebc4082_c2b98ea8`
- Related cards: `HG-EXP-39FFC08AF0FA2122`, `HG-EXP-75CBF2DCB965FE9D`, `HG-EXP-DD595E2C061684B9`, `HG-EXP-F28A41A3454A0DA0`

## `HG-EXP-C5483E253D1EEADE` - Preserve Locally Established Family Grouping in Processor Mappings

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Minor organizational nit; no universal ordering mandate was established.`.
- Judgment: When editing a native-CPU mapping, keep processor cases that the local mapping treats as a family adjacent and follow the established local order; do not infer a universal alphabetical rule.
- Reviewer intent: Keep processor cases arranged according to an evidenced local family grouping so the mapping remains easy to compare and extend.
- Desired quality: A coherent, auditable processor-to-name mapping whose ordering communicates locally meaningful relationships.
- Rationale: Meaningful adjacency reduces comparison errors and makes later additions easier to place, but the grouping must be supported by surrounding code, comments, or mapping semantics. The supplied current-source search reports no exact API hit, so it neither establishes the current case order nor proves that the mapping is absent.
- Scope: Edits to x86 native-CPU switch mappings where surrounding code or documentation establishes a processor-family relationship among nearby cases.
- Applies by paths: `gcc/config/i386/*.cc`, `gcc/config/i386/driver-i386.cc`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `PROCESSOR_CHENGDU`, `PROCESSOR_DHARMA`, `PROCESSOR_DHYANA`
- Applies by change_kinds: `implementation`
- Checks:
  - Extract the affected switch's case-label order before and after the patch and identify the local evidence for any claimed processor-family grouping.
  - Compare the mapped processor name associated with every reordered case before and after the edit and require that no case acquires another case's value.
  - If surrounding code or documentation does not establish the grouping, record an ordering question instead of enforcing alphabetical or lexical order.
- Counterexamples:
  - An unrelated switch ordered by numeric value, dispatch priority, or fallthrough constraints should retain that order.
  - Two processor names that look linguistically related do not require adjacency without evidence that the mapping treats them as one family.
- Taste dimensions: `focused_patches`, `local_consistency`
- Source intents: `hgcc:59959:4163a8a7_5cfe5ca4`
- Related cards: `HG-EXP-DD957DFF9EF8DF6F`

## `HG-EXP-C5F89E69B22D70CC` - Prefer a direct expression for a proven regular constant mapping

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Direct request in the evidenced case; conditional elsewhere on establishing the local mapping and expression semantics.`.
- Judgment: For a small regular table selected by hand-written size cases, prefer a direct typed expression only after the local cases show the same values and valid shift behavior; retain the table when that cannot be established clearly.
- Reviewer intent: Remove local table-and-index coupling when a constrained size maps to a regular constant pattern that a clear typed expression reproduces.
- Desired quality: A compact constant construction whose relationship to its constrained input is visible without sacrificing exact value semantics.
- Rationale: The table, index selection, and size assertion encode one mapping in several places. A direct expression can reduce that coordination, but the thread does not include the resulting implementation or demonstrate equivalence of the proposed expression, and the supplied current-source hit is only an unrelated occurrence of the same identifier.
- Scope: Plugin C++ code that constructs a repeated constant pattern from a small, explicitly constrained set of size values.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `magic_numbers`, `vec_size`, `HOST_WIDE_INT_UC`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the table entries, index-selection cases, and visible constraint on the selector in the changed code.
  - Evaluate the proposed expression for each size represented by the local mapping under the actual operand type, and compare its bit pattern with the corresponding entry.
  - Check that each reachable shift count is valid for the expression's type and that the size restriction remains apparent after the rewrite.
  - Keep the table if equivalence or readability depends on assumptions not established by the diff.
- Counterexamples:
  - The mapping contains irregular values or exceptions that the expression would obscure.
  - The reachable size domain includes a case for which the proposed identity has not been established.
  - The table states the mapping more clearly than an expression whose shift assumptions are not visible locally.
- Taste dimensions: `explicit_invariants`, `reduced_coupling`
- Source intents: `hgcc-plugin:63281:b2c79a97_cd4191d6`
- Related cards: `HG-EXP-08F81CF022674A1C`

## `HG-EXP-C642BDEF46D17048` - Question invariant-valued state without ignoring its dump use

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory investigation only: the source makes field removal tentative and does not establish whether that part was implemented.`.
- Judgment: When an internal field appears fixed by its producer but is still read by a dump routine, verify the invariant and inspect that consumer before deciding whether to keep the field, derive the displayed value, or remove the output.
- Reviewer intent: Reassess whether a reportedly single-valued reduction discriminator needs storage while accounting for its remaining dump consumer.
- Desired quality: Internal state whose stored distinctions are used, with any dump-output change made consciously.
- Rationale: A fixed field may duplicate a producer invariant, yet a remaining diagnostic read makes field removal and dump behavior separate choices. The thread raises removal only tentatively and does not show whether it occurred; the no-exact-hit record cannot confirm the field or consumer in current source.
- Scope: A loop-reduction record with a discriminator reported constant in its producer path and still referenced by a dump helper.
- Applies by paths: `hcc1/tree-*.cc`, `hcc1/tree-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `dump_reduction`, `DOUBLE_RTYPE`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace writes to the candidate field in the affected producer path and verify whether they actually assign one value.
  - Locate reads of the field in the affected type, distinguishing transformation decisions from dump-only formatting.
  - For a proposed deletion, inspect the dump branch and state whether its information is derived, intentionally changed, or removed.
  - Leave the field in place when another value or a semantic consumer is found.
- Counterexamples:
  - The producer can assign multiple discriminator values, so the field is not redundant.
  - The field affects matching or transformation behavior rather than only dump formatting.
  - The dump distinction is intentionally removed and no remaining consumer needs it; automatically preserving that output would be unsupported.
- Taste dimensions: `minimal_state`, `diagnostic_precision`, `explicit_invariants`
- Source intents: `hgcc-plugin:63219:fa9b9d93_54c0b492`
- Related cards: `HG-EXP-17869E1B1751AA00`, `HG-EXP-356D851BE53BDCA2`, `HG-EXP-7D0E1327704EA291`, `HG-EXP-EE78055EAAD05C6D`

## `HG-EXP-C691443E9B0F204E` - Guard dependent work with the lookup result you reuse

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Direct refactor requested, clarified, and accepted in the evidenced case; conditional on the actual pointer-lifetime and snapshot requirements.`.
- Judgment: Bind the lookup result, skip the missing-entry path before dependent setup, and traverse through that result only when its lifetime remains valid and no independent snapshot is needed.
- Reviewer intent: Use one pointer-returning map lookup for both the presence check and traversal, and place entry-dependent setup after that check.
- Desired quality: Control flow where entry-dependent work is visibly dominated by presence and an unnecessary container copy or repeated query is avoided.
- Rationale: This shape connects the presence check to the later dereference, avoids entry-dependent setup on the missing path, and removes the duplicated query and copied set in the evidenced pattern. The no-exact-hit record does not establish a particular lookup cost or confirm the pointer contract for other containers.
- Scope: IPA C++ loops that query a map for a pointer to a stored set and then perform entry-dependent setup and traversal.
- Applies by paths: `hcc1/*.cc`, `hcc1/ipa-array-remap.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `hash_map`, `hash_set`, `get`
- Applies by change_kinds: `implementation`
- Checks:
  - Find repeated queries of the same container and key, and identify the first result that is later dereferenced.
  - Verify that the null check on the bound result dominates the setup and traversal that require the entry.
  - Inspect intervening operations under the actual container contract for mutation or lifetime changes before reusing the pointer.
  - Determine whether the copied container is an intentional snapshot; preserve the copy when traversal needs independent state.
- Counterexamples:
  - The setup also serves the missing-entry path and therefore must occur before the guard.
  - An intervening container mutation can invalidate the saved lookup result.
  - Traversal requires a snapshot independent of later changes to the stored set.
- Taste dimensions: `explicit_invariants`, `control_flow_clarity`, `reduced_coupling`
- Source intents: `hgcc-plugin:64799:865a55b3_f60659ad`
- Related cards: `HG-EXP-15BA000A69C0B9C5`, `HG-EXP-CEE965241E608687`

## `HG-EXP-C6935B0DF841E393` - Keep a freshly created SSA result explicit

- Lifecycle: `active`; kind: `taste`; generality: `gcc_domain`; enforcement: `advisory maintainability cleanup`.
- Judgment: When a fresh SSA name is created solely to become a new GIMPLE call's left-hand side and is immediately reused, retain that value in a local and pass the same value to both the setter and its consumer instead of reading it back from the statement.
- Reviewer intent: Make the identity of a newly created SSA definition explicit and eliminate an immediate redundant statement query.
- Desired quality: Direct, readable value flow between SSA-name creation, GIMPLE definition construction, and subsequent use.
- Rationale: Keeping the created name explicit exposes the identity being defined, removes an unnecessary accessor call, and makes maintenance of the construction sequence less error-prone. Frozen upstream source contains the same direct create-and-attach idiom, supporting transfer within GIMPLE construction code, though it does not make the preference a correctness requirement.
- Scope: C++ GIMPLE call-construction sequences that create a fresh SSA result and immediately consume the same identity.
- Applies by paths: `hcc1/tree-loop-strip-mining.cc`, `**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `make_ssa_name`, `gimple_call_set_lhs`
- Applies by change_kinds: `implementation`
- Checks:
  - Search changed GIMPLE construction sequences for gimple_call_set_lhs calls whose value is created by make_ssa_name and then immediately retrieved from the call.
  - Verify that one local holds the fresh SSA name, that the exact value is installed as the call LHS, and that subsequent uses reference that local.
  - Confirm that simplifying the value flow preserves the SSA definition statement and all downstream uses.
  - Run the relevant pass test or checking build after the rewrite to detect malformed SSA or changed behavior.
- Counterexamples:
  - Reading the LHS is appropriate when the statement already existed and the creating value is not available locally.
  - Reading the current LHS may be necessary after an intervening operation that can deliberately replace or normalize it.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:64799:18627a4e_b788e324`
- Related cards: `HG-EXP-144DDFD4B2B3D726`, `HG-EXP-39FFC08AF0FA2122`, `HG-EXP-D3BAE11165DB92C9`

## `HG-EXP-C6C8EFD2E7BB49D8` - Make exact-shape IR recognizers explain their source rule

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Nit-level clarity question; explanation or tests suffice while the underlying eligibility rule remains valid.`.
- Judgment: For each modified ad hoc GIMPLE recognizer that accepts or rejects an exact operand or offset shape, can the patch identify the source-level rule it encodes and show that the rule still belongs to the design?
- Reviewer intent: Make highly specific IR predicates reviewable by connecting their encoded shape to a source-level eligibility rule and observable cases.
- Desired quality: Traceable GIMPLE recognition whose purpose, accepted shape, and rejected boundary can be understood without reconstructing an obsolete design discussion.
- Rationale: An unexplained exact-shape matcher is difficult to review and can outlive the restriction that created it. Frozen current-source verification found no exact upstream API match, so it neither confirms nor forbids the plugin behavior; this remains a narrow review question about visible matcher logic.
- Scope: Ad hoc exact-shape GIMPLE recognizers in HCC1 IPA pass code, especially eligibility filters whose originating source restriction may have changed.
- Applies by paths: `plugin/hcc1/ipa*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`
- Applies by keywords: `match.pd`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Translate each matcher branch into at least one source-level example and its expected GIMPLE shape.
  - Locate the current design rule and tests that require the restriction, then compare their accepted and rejected boundaries with the predicate.
  - If the rule remains live, add an adjacent explanation or focused boundary test that makes the correspondence reviewable.
- Counterexamples:
  - A standard statement-kind, null, or bounds check whose purpose follows directly from a surrounding invariant does not require a separate source-pattern narrative.
  - A declarative pattern with an already traceable rule and focused positive and negative tests need not duplicate the explanation at every generated use.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:60135:76025dff_3495453a`
- Related cards: `HG-EXP-10A1059D8DDC8CD5`, `HG-EXP-2B792CC3B2C08895`, `HG-EXP-2E619CCC9EB0D307`, `HG-EXP-469E71BBAB0B425E`, `HG-EXP-6A1735D9F146340B`, `HG-EXP-93699C35CF201291`, `HG-EXP-F5DD770B7EDA2311`

## `HG-EXP-C73880507F15BCAC` - Keep callback state proportional to its meaning

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory simplification after the wrapper's lack of semantic purpose and the direct state's safety are proven.`.
- Judgment: Treat a callback-state wrapper containing only one Boolean as a simplification candidate when it adds no invariant, ownership rule, or extension boundary; pass the Boolean state directly when the opaque-data contract safely permits it.
- Reviewer intent: Avoid callback-state abstractions that add representation without adding meaning, invariants, or ownership.
- Desired quality: Minimal and transparent state transfer across callbacks.
- Rationale: A one-field wrapper can obscure a simple signal behind a structure, member access, and cast without providing abstraction value. The current-source search returned no exact symbol hit, so the evidence does not establish that this callback shape still exists or that direct Boolean plumbing is a general subsystem convention.
- Scope: Opaque callback state in C++ loop-fusion or related SSA processing where a local wrapper carries exactly one Boolean. No exact current implementation hit was available for the historical symbol.
- Applies by paths: `gcc/*loop*.cc`, `gcc/tree-loop-group-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `fusion_vdef_data`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Enumerate the wrapper's fields, methods, constructors, and invariants and confirm that its entire state is one Boolean.
  - Trace every write, read, address-taking operation, and cast across the callback and caller; verify that the state is only a Boolean signal.
  - Confirm that a directly passed Boolean has sufficient lifetime, alignment, mutability, and type-correct recovery for the complete callback invocation.
  - Remove the wrapper only after updating every producer and consumer, then compile with warnings and run the affected loop and SSA tests.
- Counterexamples:
  - Retain a wrapper that groups multiple related fields, enforces construction or update invariants, owns resources, or provides synchronization.
  - Keep a distinct state type when it prevents opaque-pointer mix-ups, forms a stable interface boundary, or is expected to carry additional semantically related state.
- Taste dimensions: `explicit_invariants`, `minimal_state`
- Source intents: `hgcc:63074:743a183f_f128a9b6`
- Related cards: `HG-EXP-8199F1403650BF3B`, `HG-EXP-F6110A1C92DE3C81`

## `HG-EXP-C886C55532CD461E` - Remove stale executable alternatives beside live code

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory cleanup request; remove the fragment only after it is shown to be unsupported.`.
- Judgment: When a live predicate or API call supersedes an executable alternative, remove the commented-out return, assignment, or call if it no longer represents a supported choice or references invalid state. Preserve a genuine choice as tested executable control flow and preserve useful rationale as prose.
- Reviewer intent: Keep the supported implementation as the apparent source of truth while preserving any genuine alternative or rationale in a maintainable form.
- Desired quality: Unambiguous production source with one intentional executable path and no misleading implementation remnants.
- Rationale: Disabled executable syntax can be mistaken for a supported fallback, unfinished work, or a future requirement and can silently rot as surrounding state changes. An older API remaining valid elsewhere neither validates the local alternative nor establishes a general preference between APIs, so support must be determined from the local contract, callers, and tests.
- Scope: Commented-out executable alternatives immediately beside live predicates or replacements in IPA and loop data-reference implementations; this is not a blanket preference among the referenced APIs.
- Applies by paths: `gcc/ipa-*.cc`, `gcc/ipa-branch-elim.cc`, `gcc/tree-loop-*.cc`, `gcc/tree-loop-group-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `NONE`, `SSA`
- Applies by keywords: `DR_BASE_OBJECT`, `TREE_PUBLIC`, `get_dr_base_address`, `local_decls`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect each commented-out return, assignment, or call adjacent to a modified predicate or replacement; resolve its identifiers and compare its semantic role with the live code.
  - Search the enclosing function, callers, tests, and documentation for an activation condition or supported fallback using the disabled expression.
  - Determine whether the old expression is supported locally rather than assuming that use of the same API elsewhere justifies retaining it.
  - Delete an unsupported fragment and build the affected compiler component to ensure no live dependency was hidden by the comment.
  - If both alternatives are supported, encode the selection as executable control flow with a stated condition and test; if only historical rationale matters, rewrite it as accurate prose.
- Counterexamples:
  - An accurate prose comment explaining why a plausible predicate or representation is deliberately excluded is not commented-out executable code.
  - A valid alternative with a documented activation condition and active maintenance purpose is not obsolete; retain its behavior as tested executable control flow rather than deleting it.
  - A tested conditional fallback between two supported APIs should remain executable rather than be removed as clutter.
- Taste dimensions: `single_source_of_truth`, `source_truthfulness`
- Source intents: `hgcc:59464:ee91d23b_ba8d6d9d`, `hgcc:59470:035b9ddd_8c3b1fc8`
- Related cards: `HG-EXP-993A34DFE5D391E7`

## `HG-EXP-CA6EC8BD5D3A3934` - Expose changed boolean semantics at callback reuse sites

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Low-severity clarity nit; either an accurate rename or explicit local documentation is acceptable.`.
- Judgment: Reusing a boolean callback or context field for a materially different predicate than its name expresses is a review smell; rename it or document the changed meaning and polarity at the reuse site.
- Reviewer intent: Prevent callback or context state from communicating a different predicate or polarity than its name implies.
- Desired quality: Boolean state whose name or nearby documentation accurately describes every write, read, and polarity.
- Rationale: A misleading boolean name encourages maintainers to reason from the wrong predicate or polarity. Verification found no exact current upstream hit for the project-specific field, so this card does not assert that the historical name exists in current GCC and remains limited to the same reuse pattern.
- Scope: Boolean state reused across callbacks or processing phases in C++ loop-analysis plugin code when the new use represents a different predicate; ordinary reuse with unchanged semantics is excluded.
- Applies by paths: `plugin/hcc1/tree-ssa-loop-matrix-exp.cc`, `plugin/hcc1/tree-ssa-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `invariant_found`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every assignment and read of the reused field and write a true/false meaning table for each callback or phase.
  - Compare that table with the identifier and existing comments, paying particular attention to negated conditions and changed polarity.
  - If one accurate name cannot cover every use, split the state or add explicit documentation at the semantic transition.
  - Exercise affected paths where the value is both true and false and confirm that any rename or documentation change matches observed behavior.
- Counterexamples:
  - No rename or additional explanation is needed when the existing name accurately describes the predicate at every use.
  - A deliberately generic state field with an explicit discriminator and clear local documentation is not necessarily misleading.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:61073:b3acfe0c_8d7b4ba9`
- Related cards: `HG-EXP-4D4476CD03A76525`, `HG-EXP-600F8C9299DF61D4`, `HG-EXP-ED4AA72BFE238990`

## `HG-EXP-CAC83261488B1679` - Reuse the exact type expression that was validated

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `secondary readability suggestion`.
- Judgment: When a nested type expression is validated and then drives nearby size arithmetic, bind it once and use that value for both validation and consumption.
- Reviewer intent: Make it evident that validation and later size calculations operate on the same element type.
- Desired quality: Internally consistent type handling with one auditable source of truth.
- Rationale: Repeating a nested lookup obscures whether later arithmetic uses the value that was actually validated and makes future edits more likely to change one expression without the other. The current-source lookup found no exact hit, while the available checklist supports explicit and locally consistent type handling only at a general level; this is therefore a narrow readability judgment rather than a universal demand for temporaries.
- Scope: Nearby validation and allocation calculations in GCC-plugin IPA code that repeat the same nested element-type lookup.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `int_size_in_bytes`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare the type expression used in the guard with every type expression used by the subsequent size and allocation calculations.
  - If the same nontrivial lookup is repeated, bind it to a local and verify that both validation and consumption use that binding.
  - Search the remainder of the changed function for stale recomputations that could select a different type level.
  - Confirm that the local's name identifies the selected element type rather than merely shortening the expression.
- Counterexamples:
  - A trivial immutable expression used once does not justify introducing a local solely for uniformity.
  - Repeated evaluation can be intentional when an intervening mutation is meant to change the selected type and that transition is explicit.
- Taste dimensions: `local_consistency`, `single_source_of_truth`
- Source intents: `hgcc:60493:0fd07f40_46ff1f8c`

## `HG-EXP-CB920BC841D98AE2` - Comment non-obvious loop-bound boundary adjustments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-severity documentation nit`.
- Judgment: For a helper whose loop-bound result depends on induction direction, exit-edge polarity, or comparison inclusivity, document the return contract and the reason for each boundary adjustment.
- Reviewer intent: Make an off-by-one-sensitive loop-bound contract reviewable so later edits preserve its boundary cases.
- Desired quality: Reviewable, maintainable loop-bound logic with its return meaning and boundary invariant explicit.
- Rationale: The function name and arithmetic alone may not reveal how step sign, edge truth, and inclusive or exclusive comparison combine. An explicit contract makes off-by-one errors easier to detect and avoid.
- Scope: Loop-transformation helpers whose block-size-based return value changes across induction and exit-condition combinations. The frozen upstream search found no exact matching API, so the lesson remains limited to the evidenced algorithm shape.
- Applies by paths: `**/*loop*.cc`, `hcc1/lblock-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `CFG`
- Applies by keywords: `EDGE_TRUE_VALUE`, `EDGE_FALSE_VALUE`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Build a truth table covering induction direction, exit-edge polarity, and inclusive versus exclusive comparisons, then verify that the implementation and comment agree for every row.
  - Run focused boundary cases with zero, one, and multiple blocked iterations and verify the returned increment or bound.
  - Read the comment independently of the body and confirm that it states the return unit, preconditions, and reason for any decrement.
  - Reject comments that only restate the expression without explaining the boundary invariant.
- Counterexamples:
  - A self-evident accessor whose type and name fully specify its return value does not need an algorithm narration.
  - Do not preserve an obsolete explanatory comment when the implementation or comparison convention changes; update both together.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63087:7af74e1a_e071d516`
- Related cards: `HG-EXP-328C9C2388FD476F`, `HG-EXP-BADEB9A53B46DA0B`, `HG-EXP-FC806C9F5EDC56D4`

## `HG-EXP-CBB8A4C08AC90089` - Isolate cohesive CFG mutations

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Treat extraction as an advisory maintainability request; do not block a correct change unless the inline mutation is materially unreviewable or masks correctness conditions.`.
- Judgment: When candidate selection or legality logic contains a self-contained sequence that discovers edges, updates flags, redirects or removes edges, and deletes blocks, prefer extracting that sequence if a dedicated helper makes the mutation boundary clearer without creating gratuitous indirection.
- Reviewer intent: Keep high-level transformation decisions readable by placing a substantial, failure-sensitive CFG rewrite behind a cohesive interface with visible preconditions and effects.
- Desired quality: Modular control-flow transformations whose abstraction boundaries match operational responsibilities.
- Rationale: Embedding low-level graph surgery in high-level decision flow obscures both the caller's algorithm and the mutation's inputs, side effects, and failure behavior. Current-source verification found no exact reviewed API, so this remains a narrow refactoring taste rather than a claim about current upstream structure.
- Scope: Substantial loop-guard CFG mutation embedded in loop candidate discovery or selection. The frozen upstream snapshot contains no exact API hit for the reviewed operation.
- Applies by paths: `gcc/tree-loop-group-tile.cc`, `gcc/tree-loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`
- Applies by keywords: `remove_edge`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Mark the contiguous statements that discover guard edges, alter flags, redirect or remove edges, and delete blocks; verify that they form one operation with identifiable inputs, outputs, and failure exits.
  - After extraction, compare the caller before and after: legality, profitability, and selection flow should remain visible while the helper owns the complete CFG mutation.
  - Check that the helper does not capture unrelated caller state, duplicate an existing operation, or conceal whether partial mutation is possible on failure.
  - Run the focused loop-pass tests under a checking build and inspect the relevant CFG dump to confirm that extraction does not change blocks or edges.
- Counterexamples:
  - A short, linear one-off sequence with no hidden preconditions or partial-failure behavior should remain inline when a helper would add naming and navigation cost without clarifying the caller.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:59470:4a570374_b5dbc425`
- Related cards: `HG-EXP-1733D739BE5A492C`, `HG-EXP-50EC2E634B1A8913`, `HG-EXP-61AF0DC9543C302C`, `HG-EXP-656F5561C16BF144`, `HG-EXP-E015F38F532253BA`

## `HG-EXP-CC86B53A45383373` - Document only non-obvious persistent state contracts

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory documentation nit limited to demonstrated ambiguity in the type responsibility or member contract.`.
- Judgment: For a new or expanded persistent pass-state or metadata record, document the type responsibility and each field contract that cannot be recovered from names and types. Prefer a genuinely self-explanatory declaration when possible, place shared invariants at record level, and avoid comments that only restate identifiers.
- Reviewer intent: Make persistent pass state understandable at its declaration without adding comments that merely repeat names and types.
- Desired quality: Concise, locally consistent declarations that expose non-obvious roles, lifecycles, ownership, units, sentinels, and field relationships.
- Rationale: Ambiguous persistent state can be initialized, interpreted, or restored inconsistently, especially when neighboring fields are documented or several members represent related active and saved state. Field-by-field prose is not a goal in itself: available evidence supports explaining demonstrated ambiguity, not a blanket member-comment policy.
- Scope: New or expanded persistent pass-state and metadata records in IPA or plugin headers where names and types do not fully expose the type responsibility or member contracts.
- Applies by paths: `gcc/ipa-*.h`, `gcc/ipa-branch-outline.h`, `plugin/**/include/*.h`, `plugin/hcc1/include/ipa-lap-dp.h`, `plugin/hcc1/include/passes-plugin-utils.h`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `LOOP`, `NONE`
- Applies by keywords: `base_num`, `dump_flags`, `function_name`, `hygon_passes_dump_info`, `ipa_dp_loop_info`, `pflags`, `pstate`, `struct`
- Applies by change_kinds: `documentation`, `implementation`, `interface`, `new_file`
- Checks:
  - Inspect adjacent declarations and record which semantic facts their comments and naming conventions consistently provide.
  - Trace every added or modified field through initialization, writes, reads, saves, restores, and destruction to determine its role, domain, units, sentinel meaning, lifetime, ownership, state transitions, and relationships.
  - Classify which facts are already evident from names and types and which require a concise field comment, a clearer name, or a type-level invariant.
  - Use a type-level comment for shared responsibility, ownership, or save-and-restore boundaries and member comments only for field-specific contracts.
  - Compare the resulting documentation with all use sites and reject text that merely repeats the type or identifier, omits a material invariant, or no longer matches the implementation.
- Counterexamples:
  - A short-lived local whose initializer and immediate uses expose its meaning does not need persistent-state documentation.
  - A conventionally named field with no special units, sentinel, lifecycle, ownership, or relationship does not need redundant prose.
  - An invariant shared by several members may be clearer as one record-level comment than as repeated member comments.
  - When only the relationship between saved and active fields is non-obvious, documenting every otherwise obvious field is counterproductive.
- Taste dimensions: `explicit_invariants`, `local_consistency`, `reuse_existing_abstractions`, `self_documenting_metadata`
- Source intents: `hgcc:59464:76769858_64cc1674`, `hgcc:60121:699bf06a_645ecfb2`, `hgcc:61250:60c956ef_4ab957d3`
- Related cards: `HG-EXP-19F9E2E4C644B176`, `HG-EXP-4D4476CD03A76525`, `HG-EXP-6A1735D9F146340B`, `HG-EXP-C399A7A44AE36B9F`, `HG-EXP-D891CA5F9D32E2A7`, `HG-EXP-E27BC817A4837A73`, `HG-EXP-EE70F1F92250F792`

## `HG-EXP-CD82A37C1D7D5BFD` - Document Non-Obvious Interprocedural Helper Contracts

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: For a non-obvious interprocedural walker, document what relationship it follows and what each semantically significant selector parameter denotes; do not merely restate names or syntax.
- Reviewer intent: Prevent maintainers from confusing traversal direction or argument selection when changing interprocedural analysis helpers.
- Desired quality: Function comments expose the operation, graph-edge role, and argument-index semantics needed to use and maintain a helper correctly.
- Rationale: A maintainer who misreads the traversed call relationship or the meaning of an argument index can query the wrong callee state while making an apparently local change. The cited current-source examples show the value of documenting argument roles, but they concern unrelated uses of ARG_NUM and do not verify the historical helper's contract.
- Scope: Non-obvious alias-analysis or call-graph walkers in plugin C++ sources. The available historical context does not show the revised wording, and the cited frozen-source matches are unrelated ARG_NUM uses rather than evidence that the reviewed helper or contract exists upstream.
- Applies by paths: `plugin/hcc1/ipa-alias-walker.cc`, `plugin/**/*alias*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `alias_recursion`, `ARG_NUM`, `cgraph_edge`
- Applies by change_kinds: `documentation`, `implementation`, `interface`
- Checks:
  - Inspect the helper body and record the call-graph relationship it traverses and the meaning and indexing convention of every argument selector.
  - Compare that record with the declaration comment; require the comment to identify the traversal, the selected callee argument, and the condition being checked.
  - Inspect at least one caller and confirm that its edge and index arguments agree with the documented roles.
  - Reject wording that only repeats parameter names or restates the function signature without explaining semantics.
- Counterexamples:
  - A short accessor whose name, types, and body already make its operation and parameter roles unambiguous does not need a redundant prose description.
  - A comment intentionally documenting one subtle invariant need not narrate every self-evident statement in the helper.
- Taste dimensions: `documentation_precision`, `contract_clarity`
- Source intents: `hgcc:60121:fd4b8865_c00f828b`
- Related cards: `HG-EXP-509FE064144DB5AC`, `HG-EXP-7EF87F5629AC1575`

## `HG-EXP-CDE8E57AAFE04CA4` - Use local type inference when an initializer makes the iterator type clear

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `optional local readability suggestion`.
- Judgment: Use auto for a loop-local iterator when its initializer makes the type and role unambiguous; retain an explicit type when it communicates semantics or is required by the iteration API.
- Reviewer intent: Avoid repeating a cumbersome iterator type when the initializer and local role already communicate it unambiguously.
- Desired quality: Iteration code is concise without hiding semantically important type, reference, or mutability information.
- Rationale: Type inference can keep attention on the iteration rather than a redundant implementation type, but it should not obscure ownership, constness, or an API-required type. The selected verification evidence does not directly establish a project-wide auto rule, and no exact current API match was found, so this remains a narrow local-consistency judgment.
- Scope: Loop-local iterator declarations in GCC C++ implementation files where the initializer visibly fixes the type. The evidence supports only a narrow historical taste, not a universal current coding rule.
- Applies by paths: `gcc/**/*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `auto`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare the initializer with surrounding iterator declarations and confirm that a reviewer can identify the value's role without spelling its full type.
  - Compile the affected translation unit after substitution and verify that overload resolution, reference binding, constness, and mutability remain unchanged.
  - Check the local subsystem style and the iteration macro or template contract before replacing an explicit type.
  - Keep the explicit type if changing it to auto would conceal a proxy, ownership-bearing object, or unexpected reference.
- Counterexamples:
  - An explicit type that distinguishes an owning value from a view or proxy materially aids understanding and should remain.
  - A macro or overloaded API that depends on a specifically declared type is not a safe auto conversion.
  - Type inference is redundant as a review request when surrounding project style deliberately uses explicit iterator types.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:62809:7ea51b36_a25d59ec`
- Related cards: `HG-EXP-1E8B4BCE24FA0709`, `HG-EXP-800CF6BAFC014ABE`

## `HG-EXP-CE8D220644FF4459` - Explain Non-Obvious Platform Guards

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Explanation required for restrictions whose necessity is not evident from the guarded expression.`.
- Judgment: When a specialization has non-obvious host- or target-width restrictions, document why each restriction exists and which construction paths depend on it.
- Reviewer intent: Make platform restrictions maintainable by connecting each condition to the operation and failure it protects against.
- Desired quality: Explicit implementation preconditions whose purpose and coverage can be reviewed later.
- Rationale: An unexplained platform guard is easy to weaken, relocate, or apply inconsistently because its semantic role is invisible. The available evidence does not preserve the final predicate, and current-source verification found no exact implementation hit, so the explanation must be checked against the present arithmetic rather than copied from historical wording.
- Scope: Non-obvious representation guards around inline memory-fill pattern construction.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `TARGET`
- Applies by keywords: `BITS_PER_UNIT`, `CHAR_BIT`, `memset`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - For every width-related condition, locate a nearby explanation that names the dependent calculation and the incorrect result it prevents.
  - Compare the explanation with both constant and runtime branches and verify that it does not claim coverage the actual guard lacks.
  - Reject comments that merely restate macro values; require enough rationale to reconstruct why the restriction is necessary.
  - Recheck the comment whenever the guarded arithmetic or fallback changes.
- Counterexamples:
  - A self-evident bounds check whose purpose follows directly from the adjacent operation may not need a separate platform-rationale comment.
  - Do not document a restriction as universal when a representation-independent alternative path does not depend on it.
- Taste dimensions: `explicit_invariants`, `explanatory_comments`
- Source intents: `hgcc-plugin:63281:c53b2461_4d832c01`
- Related cards: `HG-EXP-08F81CF022674A1C`, `HG-EXP-35ED8DDA96DED5CC`, `HG-EXP-4F3636D39540828A`, `HG-EXP-DF789B9DEFFF4EA1`, `HG-EXP-F87E5EDCC1929A0A`

## `HG-EXP-CF7308752BA0FEB5` - Separate independent rejection reasons

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory: request a behavior-preserving decomposition when independent rejection reasons are difficult to audit.`.
- Judgment: When an optimizer eligibility predicate combines many logically independent rejection reasons, structure it so each reason can be reviewed on its own while preserving evaluation order and behavior.
- Reviewer intent: Keep optimizer eligibility decisions auditable by preventing unrelated rejection reasons from becoming an opaque Boolean expression.
- Desired quality: Readable guard logic whose individual preconditions can be understood and changed without re-deriving a dense expression.
- Rationale: Combining statement kind, call properties, virtual operands, callee form, result type, and exclusion-set membership in one disjunction obscures precedence and makes semantic edits difficult to verify. No exact current-source API hit was found, so the evidence does not establish that current GCC contains this helper or expression; the judgment is a narrow readability preference.
- Scope: Boolean GIMPLE statement classifiers that jointly test several independent eligibility dimensions; short or intrinsically coupled predicates are outside scope.
- Applies by paths: `plugin/hcc1/tree-reference-argument-promotion.cc`, `plugin/**/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `stmt_check`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate the top-level rejection reasons and identify any dependency between them.
  - Inspect each operand for side effects, dereference preconditions, or cost differences that make short-circuit order significant.
  - Refactor with early returns, named predicates, or clearly grouped checks, then compare the old and new truth tables for all reachable input classes.
  - Run the existing positive and negative transformation tests and compare the relevant GIMPLE result or test oracle before and after the refactoring.
- Counterexamples:
  - A short expression with only a few closely related terms that is immediately understandable does not need decomposition.
  - A generated predicate should normally be improved at its generator rather than manually split at one generated site.
  - Separating an expression is unsupported if it silently reorders a required guard and a dependent dereference or repeats an expensive query.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59504:211624e2_deb8af86`
- Related cards: `HG-EXP-12098FE1FF69E628`, `HG-EXP-27EA0233EA820886`, `HG-EXP-4D816F3ECFDCE1FC`, `HG-EXP-FF7948E229ED3F25`

## `HG-EXP-CF8E36D01425BDC7` - Name GIMPLE statement iterators for their actual abstraction

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory naming nit unless the mismatch materially obscures which iterator operations and invalidation rules apply.`.
- Judgment: Name a \`gimple_stmt_iterator\` local consistently with the GSI abstraction when it is operated through \`gsi_\*\` APIs; avoid a name that suggests a different iterator type.
- Reviewer intent: Make the local identifier reveal that a variable is a GIMPLE statement iterator operated through the GSI interface.
- Desired quality: Locally consistent naming that lets maintainers recognize the iterator abstraction without reconstructing it from calls.
- Rationale: A mismatched iterator name creates needless cognitive load and can mislead readers about traversal semantics. Current source and technique evidence show \`gimple_stmt_iterator\` used with a \`gsi\` local and \`gsi_\*\` operations, but this supports a local convention rather than an absolute naming rule.
- Scope: Local \`gimple_stmt_iterator\` variables in GCC or plugin GIMPLE traversal code, especially when an identifier suggests a different iterator convention.
- Applies by paths: `gcc/**/*.cc`, `plugin/**/*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `gimple_stmt_iterator`, `gsi_start_bb`, `gsi_next`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Confirm the variable's declared iterator type and list the operation family used on it.
  - Compare its name with nearby locals representing the same abstraction and with any genuinely different iterator types in the function.
  - Rename the declaration and every reference consistently, then compile the affected translation unit.
  - Re-read nested iterator scopes to ensure the new name remains unambiguous rather than colliding with another GSI local.
- Counterexamples:
  - A local that actually represents a different iterator abstraction should retain the name established for that abstraction.
  - Do not rename a domain-specific wrapper merely because it internally contains a GSI when the wrapper's own role is the information readers need.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:60135:33b9e446_c25bea2b`
- Related cards: `HG-EXP-04FE09083361186F`, `HG-EXP-39FFC08AF0FA2122`, `HG-EXP-DD595E2C061684B9`, `HG-EXP-E79EE66D8DC311A2`

## `HG-EXP-CFEC35269DD53A92` - Name concrete IR forms precisely in matcher comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Focused documentation correction expected before resolution when the comment makes a false concrete representation claim.`.
- Judgment: When a comment claims that a matcher expects a concrete tree representation, name the tree code actually tested; reserve conceptual terms such as array access or array reference for statements intended to span multiple representations.
- Reviewer intent: Keep IR documentation aligned with the exact representation tested by code.
- Desired quality: Technically precise comments that distinguish semantic concepts from concrete GCC tree codes.
- Rationale: Conceptual array access and a particular tree code are different levels of description. Conflating them can misdirect matcher maintenance, test design, and diagnosis of references that were not recognized.
- Scope: Comments adjacent to GCC tree-code matchers that describe concrete operand shapes. Current hits establish ARRAY_REF as a live tree code only; they do not verify the historical matcher, the asserted MEM_REF shape, or the final wording.
- Applies by paths: `plugin/hcc1/ipa_ifcombine.cc`, `plugin/hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`
- Applies by keywords: `MEM_REF`, `ARRAY_REF`, `array_ref`
- Applies by change_kinds: `documentation`
- Checks:
  - Extract the tree codes and operand shapes tested by the matcher and compare those names verbatim with the adjacent comment.
  - Classify each disputed phrase as a semantic category or a concrete node claim; if it enumerates an operand shape, use the exact checked tree code.
  - Inspect callers and tests for alternate tree representations before narrowing a genuinely conceptual summary to one code.
  - After editing, verify that the comment neither promises support for unchecked forms nor excludes forms that the implementation accepts.
- Counterexamples:
  - A high-level comment intentionally describes the semantic class of array accesses and makes no claim about a particular tree code.
  - The implementation accepts both MEM_REF and ARRAY_REF forms, so renaming the overall concept to only one form would understate its contract.
- Taste dimensions: `semantic_precision`, `implementation_aligned_documentation`, `test_oracle_quality`
- Source intents: `hgcc:60493:fec9199b_15a60b7e`
- Related cards: `HG-EXP-315C0D0246285E4A`, `HG-EXP-509FE064144DB5AC`, `HG-EXP-EE70F1F92250F792`, `HG-EXP-F5DD770B7EDA2311`

## `HG-EXP-D15BEDF2E528DC8D` - Do not recheck a guaranteed virtual definition for array writes

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory simplification only after the VDEF invariant is proved; retain the query when it performs real validation.`.
- Judgment: In a helper whose contract already proves a well-formed GIMPLE assignment with an ARRAY_REF left-hand side and guarantees that such a write carries a virtual definition, classify the write directly instead of rechecking gimple_vdef.
- Reviewer intent: Let an array-write classifier rely on a locally established GIMPLE memory-SSA invariant instead of querying the virtual definition a second time.
- Desired quality: A minimal write predicate whose remaining checks each distinguish an accepted statement.
- Rationale: Under the stated contract, the ARRAY_REF left-hand side already establishes the relevant memory write, so another virtual-definition test adds no discrimination and obscures the invariant. Current-source evidence confirms ARRAY_REF usage but does not directly demonstrate the exact left-hand-side-to-VDEF implication, so the card must remain conditional and narrow.
- Scope: GIMPLE array-write classification helpers operating after an ARRAY_REF left-hand side and valid memory-SSA state have been established.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-tensor-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `ARRAY_REF`, `gimple_vdef`, `has_array_write`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm the helper receives a well-formed GIMPLE assignment and proves that its left-hand side exists and has TREE_CODE equal to ARRAY_REF.
  - Locate an authoritative IR contract or checking result establishing that every such statement in the relevant phase carries a virtual definition.
  - Compare the helper's result before and after removal for every statement shape it accepts; verify that only the redundant query disappears.
  - Run checking-enabled tests covering array writes and non-array statements, and inspect memory-SSA dumps or verification when available.
- Counterexamples:
  - The helper accepts arbitrary trees, pre-GIMPLE forms, detached statements, or malformed/transient IR.
  - The left-hand side can be COMPONENT_REF, MEM_REF, or another reference form whose VDEF behavior has not been established.
  - The helper intentionally validates memory-SSA construction rather than merely classifying already valid statements.
  - The relevant pass phase does not guarantee a virtual definition for the accepted assignment shape.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`, `test_oracle_quality`
- Source intents: `hgcc:59832:49d5a404_0371d26e`
- Related cards: `HG-EXP-53EC44B903EE8E2E`, `HG-EXP-900FFED397435D63`

## `HG-EXP-D1B81708F4C50D89` - Use grammatically complete descriptions of SSA definitions

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-priority advisory documentation nit, not a functional blocker.`.
- Judgment: When a comment uses passive voice to describe an SSA value receiving a definition, use the correct auxiliary and past participle and make the receiving value explicit.
- Reviewer intent: Keep comments about SSA traversal precise about whether a value receives a definition or another statement performs an assignment.
- Desired quality: Grammatically complete and semantically unambiguous explanations of SSA-definition stopping conditions.
- Rationale: A malformed passive construction makes it difficult to tell whether the named value performs an assignment or is produced by one, weakening the comment's explanation of a traversal boundary.
- Scope: English comments documenting when an SSA-definition traversal stops because a base value is or is not defined by another SSA name.
- Applies by paths: `plugin/hcc1/ipa_ifcombine.cc`, `plugin/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `SSA`
- Applies by change_kinds: `documentation`
- Checks:
  - Locate changed comments that describe whether an SSA value receives an assignment or definition.
  - Identify the grammatical subject, then verify that the auxiliary agrees with it and that the main verb uses the required past-participle form.
  - Compare the corrected wording with the implementation's actual traversal stopping condition and ensure it distinguishes the value from the defining statement.
  - If active voice is clearer, name both the assigning statement and receiving value explicitly; inspect the diff to ensure only prose changed.
- Counterexamples:
  - An active-voice sentence that clearly names the assigning statement does not require a passive construction.
  - Quoted diagnostics, code identifiers, and fragments intentionally reproducing source syntax should not be grammar-corrected as ordinary prose.
- Taste dimensions: `documentation_precision`, `semantic_clarity`
- Source intents: `hgcc:60493:61cd7ac8_0818af01`
- Related cards: `HG-EXP-00C683F597466A05`, `HG-EXP-64647D419DCEE988`, `HG-EXP-F5DD770B7EDA2311`

## `HG-EXP-D21C1EE4C5E9854B` - Compare version-role orientations by total transformation complexity

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `advisory_tradeoff_review`.
- Judgment: When the choice of which loop version to transform creates a temporary worklist, compare both original-versus-copy orientations and choose based on total state, re-entry control flow, reanalysis, specialization needs, and compile-time cost rather than container count alone.
- Reviewer intent: Test whether reversing the roles of original and copied loops can eliminate bookkeeping without increasing reanalysis, control-flow, semantic, or compile-time cost.
- Desired quality: A maintainable loop-versioning workflow that minimizes total complexity while preserving stage semantics and acceptable pass time.
- Rationale: Removing \`inner_loops\` could simplify state management, but the alternative historically required stage re-entry and additional jumps and could obstruct specialization of the generated loop. The existing orientation was accepted after that trade-off explanation. The current snapshot has no exact API hit, so it does not establish that this workflow or either cost still exists upstream.
- Scope: Loop-versioning and tiling implementations that choose whether the original or generated loop is transformed and retain copied inner loops for later processing.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `VERSION_BY_UNKNOWN_DATAREFS`, `inner_loops`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace both role orientations through version creation, transformation, fallback handling, and reanalysis, recording every stage transition and temporary state object.
  - List every producer and consumer of the temporary worklist and determine whether reversing the roles actually removes it or merely relocates equivalent state.
  - Compare pass-time measurements and transformation dumps for representative inputs when the orientation materially changes analysis work.
  - Run legality and regression tests for both transformed and fallback versions before preferring the structurally simpler orientation.
- Counterexamples:
  - Retaining a worklist is reasonable when it enables specialization and avoids re-entering an earlier analysis stage.
  - Removing one container is not an improvement when the alternative adds jumps, duplicates analysis, or weakens the fallback version's semantics.
- Taste dimensions: `evidence_for_cost_decisions`, `test_oracle_quality`
- Source intents: `hgcc:63074:03a88780_6cd05594`
- Related cards: `HG-EXP-0D114CF31F562CB5`, `HG-EXP-87B5A62AAE0C6D30`

## `HG-EXP-D2B805193094FB87` - Correct technical terms in source comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-severity editorial correction.`.
- Judgment: Correct misspelled technical terms in source comments when the error can obscure which program construct the comment describes.
- Reviewer intent: Keep source documentation precise enough to map unambiguously to the code it explains.
- Desired quality: Readable, terminologically accurate source documentation.
- Rationale: Malformed technical wording interrupts comprehension and can make a comment's documented scope ambiguous even though executable behavior is unchanged. The current-source search found no exact implementation, and the cited authority provides only general documentation and coding context rather than a repository-wide spelling rule.
- Scope: Misspellings in comments describing statement kinds or other technical objects in loop-optimization C++ code. The frozen source search found no exact implementation, and no cited authority establishes a repository-wide wording rule.
- Applies by paths: `**/tree-loop-*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `store`
- Applies by change_kinds: `documentation`
- Checks:
  - Run the repository's available spelling or terminology check over changed comments and manually classify technical identifiers and domain terms that it flags.
  - Compare each corrected technical noun with the statement kind, data structure, or operation referenced by the nearby code.
  - Re-read the corrected sentence without implementation context and confirm that its subject and scope are unambiguous.
- Counterexamples:
  - Do not normalize an identifier, quoted token, architecture spelling, or API name whose exact spelling is intentional.
  - An awkward but technically unambiguous phrase is not automatically the same defect as a misspelled domain term.
  - Purely executable changes with no affected documentation are outside this card.
- Taste dimensions: `terminological_precision`, `comment_clarity`
- Source intents: `hgcc-plugin:63331:8e151b01_8e097c7c`

## `HG-EXP-D3445C6879DF0004` - Separate Input Eligibility from Output Cardinality

- Lifecycle: `active`; kind: `case_lesson`; generality: `subsystem`; enforcement: `Required documentation correction, including rechecking a claimed update against the actual patch.`.
- Judgment: When a partitioning heuristic accepts a wider input cardinality than it can emit as output groups, document those two boundaries separately.
- Reviewer intent: Make comments beside splitting heuristics describe both accepted input sizes and the number of outputs the current algorithm can produce.
- Desired quality: Implementation-adjacent documentation with precise, independently stated decision boundaries.
- Rationale: Input eligibility and result cardinality are independent properties. Conflating them can make maintainers reject supported inputs or assume unsupported output shapes. No exact upstream API hit confirms the historical threshold and grouping behavior; the available checklist supports validating boundary and unsupported cases but does not prove this algorithm's behavior.
- Scope: Structure-reorganization partitioning logic whose input-field threshold and output-group limit can evolve independently; it does not constrain unrelated partitioning algorithms to two outputs.
- Applies by paths: `hcc1/**/*struct*reorg*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `fields`, `split`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Evaluate the eligibility condition for inputs below, at, and above its threshold and record which sizes are accepted.
  - Trace every group-construction and emission path and count the outputs produced for the same boundary inputs.
  - Compare each cardinality claim in the adjacent comment with the traced implementation and correct only the mismatches.
  - Inspect or add boundary tests covering the minimum accepted input and a larger accepted input.
- Counterexamples:
  - The implementation accepts exactly two inputs and always produces two outputs, so a single cardinality statement is accurate.
  - The implementation and tests now support an arbitrary number of output groups, so retaining a fixed two-output limitation would itself be stale.
- Taste dimensions: `documentation_matches_implementation`, `decision_boundary_clarity`
- Source intents: `hgcc-plugin:63210:6a85cb2b_13aca45f`

## `HG-EXP-D3BAE11165DB92C9` - Question duplicate lookup between pass phases

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Reviewer suggestion: remove the demonstrated overlapping lookup or explain its distinct purpose; do not mandate phase fusion.`.
- Judgment: When a pass collects calls in one loop and transforms them in another, flag an additional block scan whose only result is locating the already-collected call.
- Reviewer intent: Remove a block scan that merely relocates a call already collected, while allowing collection and transformation to remain separate phases.
- Desired quality: Two-phase transformation code in which each phase performs distinct work and the later phase does not repeat discovery without purpose.
- Rationale: Walking a block to match an already stored candidate repeats discovery and obscures the division of work between the two phases. The discussion supports removing that overlap while retaining separate phases; it does not establish iterator, edge, analysis, or SSA-safety requirements.
- Scope: Two-phase GIMPLE memory-call specialization code that stores candidate calls and later scans their blocks solely to recover those same statements before transformation.
- Applies by paths: `hcc1/specialize-mem.cc`, `**/*specialize-mem*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`
- Applies by keywords: `gsi_start_bb`, `split_block`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the values retained during candidate collection and the operations performed by the later transformation loop.
  - For each later statement or block traversal, identify the distinct information it produces.
  - Flag a traversal that only compares statements with an already stored candidate and contributes no new information.
  - If the two phases remain separate, confirm that collection and mutation have distinct roles rather than requiring phase fusion.
- Counterexamples:
  - A mutation-free collection loop followed by a CFG-transformation loop is not redundant merely because both process the same candidates.
  - A second traversal that performs a distinct analysis or transformation is not duplicate lookup merely because it visits the same block.
- Taste dimensions: `avoid_redundant_work`, `phase_clarity`
- Source intents: `hgcc-plugin:63281:175e87ec_ceb06f67`
- Related cards: `HG-EXP-63E22B4ED12A9BC7`, `HG-EXP-C6935B0DF841E393`, `HG-EXP-CAEB96D075BFF4AC`

## `HG-EXP-D444765110C09169` - Correct Wording in Transformation Comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory editorial nit.`.
- Judgment: Correct objective spelling and grammar defects in changed explanatory comments, especially when they obscure who performs a transformation or what it produces.
- Reviewer intent: Keep edited explanatory prose accurate and fluent enough that readers can identify the transformation's actor, action, and result without decoding avoidable language defects.
- Desired quality: Readable, professional source documentation that accurately describes a complex loop transformation.
- Rationale: Malformed explanatory text slows comprehension and can make an already complex relationship appear ambiguous even though compiled behavior is unchanged. The frozen source search found no exact API, and the convention evidence does not independently verify the historical wording, so this is only a narrow editorial lesson.
- Scope: Edited explanatory comments in loop-transformation implementations where objective wording defects obscure the described relationship.
- Applies by paths: `hcc1/tree-loop-strip-mining.cc`, `**/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `genrated`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Search added and modified comment lines for genrated and other objective spelling errors.
  - Read each changed sentence against the implementation and identify the subject, transformation action, and resulting loop explicitly.
  - Confirm that the corrected wording does not make a stronger behavioral claim than the code supports.
  - If a repository spelling or documentation check exists, run it on the changed source comments.
- Counterexamples:
  - Text intentionally quoting malformed user input, a diagnostic oracle, or an external format may need to preserve the original spelling.
  - A purely stylistic rephrasing with no accuracy or comprehension benefit should not block an implementation change.
  - Editorial correction alone does not establish or repair transformation semantics.
- Taste dimensions: `documentation_clarity`
- Source intents: `hgcc-plugin:63087:f38a9f2d_4d1c640c`
- Related cards: `HG-EXP-5DF7EE0F138A6714`, `HG-EXP-7294F784D042E461`, `HG-EXP-82CDFA6EC4A7213A`, `HG-EXP-FC806C9F5EDC56D4`

## `HG-EXP-D6CF8F56FC337B20` - Branch on the formatting property, not one known value

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory robustness correction; elevate it only when another supported count can take the wrong layout path.`.
- Judgment: When a suffix offset depends on the number of decimal digits in a lane count, branch on the supported digit-width class rather than singling out one currently known value.
- Reviewer intent: Make fixed-position symbol construction encode the digit-width property that actually controls suffix placement.
- Desired quality: Future-tolerant name assembly whose conditions explain and cover every supported decimal-width class.
- Rationale: A predicate naming one present two-digit value hides the real layout dependency and sends another two-digit value down the one-digit path, producing a malformed symbol. Frozen verification found no exact implementation hit, and the available conventions do not establish this specific layout as current GCC practice, so the smell remains tightly scoped.
- Scope: Fixed-position i386 vector-library symbol assembly where a decimal lane count shifts the suffix location.
- Applies by paths: `gcc/config/i386/*.cc`, `gcc/config/i386/i386.cc`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `hvml`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the fixed character positions in the symbol template and calculate the suffix offset required for each supported decimal digit width.
  - Search for equality tests against a single lane count that control the offset and compare their predicate with the actual layout dependency.
  - Exercise representative one- and two-digit reachable counts and verify the exact constructed symbol for each.
  - Confirm that changing the predicate does not accidentally admit unsupported lane counts; support policy and string layout should remain separate.
- Counterexamples:
  - A singled-out lane count is appropriate when that value has genuinely different semantic support rather than merely a different number of decimal digits.
  - A general formatter that appends the suffix after formatting an arbitrary integer does not need a one-digit versus two-digit branch.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:62027:dc645f5d_a762352c`
- Related cards: `HG-EXP-C9F5D7E7F83FEDF8`, `HG-EXP-E5869EC963C8537A`

## `HG-EXP-D6E98B79D73EF24E` - Make nullable lookup results read as pointers

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking naming preference.`.
- Judgment: Where the surrounding naming convention uses \`_p\` for predicates, name a nullable lookup result for the object or slot it points to rather than giving the pointer a predicate-style suffix.
- Reviewer intent: Let readers recognize a lookup result's pointer role and nullability before following its control flow or dereferences.
- Desired quality: Type-revealing local names consistent with surrounding predicate and pointer conventions.
- Rationale: A pointer that reads like a Boolean flag obscures why it is null-tested and later dereferenced, increasing the chance of mistaken maintenance edits.
- Scope: Nullable local lookup results in loop-transformation code whose existing names can be mistaken for Boolean predicates.
- Applies by paths: `gcc/tree-loop-tile.cc`, `gcc/tree-loop*-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `outermost_p`
- Applies by change_kinds: `rename`, `implementation`
- Checks:
  - Inspect the declaration and initializer to determine whether the value is Boolean, a pointer, or a pointer-to-slot result.
  - Compare nearby \`_p\` names to establish whether the local convention denotes predicates.
  - Trace null tests and dereferences, then choose a name that identifies the pointed-to role without implying non-nullness.
  - Compile the affected target after renaming to catch missed references.
- Counterexamples:
  - A value that actually stores a Boolean predicate is appropriately named with \`_p\`.
  - Do not impose this judgment where the surrounding subsystem explicitly and consistently uses \`_p\` for pointer variables.
- Taste dimensions: `type_revealing_names`
- Source intents: `hgcc:63074:9d73f09d_f8d7ddec`

## `HG-EXP-D802D09A931FBABF` - Remove unexplained commented-out executable fragments

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Minor cleanup: request removal or explanatory conversion once the fragment is confirmed obsolete; do not require deletion while a concrete current invariant, example, compatibility purpose, or configuration contract remains.`.
- Judgment: Treat a commented-out declaration, assignment, call, return, predicate, or other executable fragment as a maintenance smell unless it deliberately communicates a current invariant, algorithm, compatibility boundary, example, or actionable alternative; otherwise remove it and rely on version history, preserving any necessary rationale as declarative prose.
- Reviewer intent: Keep active implementation and state ownership unambiguous by separating durable explanation from abandoned executable alternatives.
- Desired quality: Uncluttered source whose comments explain current invariants, compatibility constraints, or algorithms instead of preserving unexplained dead implementation.
- Rationale: Disabled executable text can become stale, imply unsupported alternate semantics or data paths, and obscure which live update owns state. Removal is appropriate only after distinguishing abandoned implementation from purposeful pseudocode, formulas, examples, configuration contracts, or current compatibility rationale.
- Scope: Added or touched code-shaped comments in GCC and plugin IPA C++ implementations, especially disabled state updates or live-predicate alternatives whose continuing explanatory purpose is unclear.
- Applies by paths: `gcc/ipa-*.cc`, `gcc/ipa-branch-elim.cc`, `gcc/ipa-branch-outline.cc`, `hcc1/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`, `plugin/hcc1/**/*.cc`, `plugin/hcc1/*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `IPA`, `NONE`
- Applies by keywords: `adjust_edge_flag_to_true`, `comment`, `return`, `vec_safe_push`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect added, modified, and retained comment lines in each changed hunk for complete declarations, assignments, calls, returns, predicates, or other syntax that would be executable if uncommented.
  - For every inactive fragment, identify its continuing invariant, algorithmic explanation, compatibility condition, documented example, or tracked future action; treat the absence of such a purpose as evidence for removal.
  - Trace the corresponding live behavior or state update to determine whether the disabled fragment is redundant, superseded, or still records a distinct supported path.
  - When a deliberate alternative remains useful, replace executable text with prose that states its purpose and activation boundary unless code-shaped notation is necessary to explain the invariant.
  - Confirm that purposeful pseudocode or a formula communicates information not already clear from the active implementation before retaining it.
  - After removal, compare active source tokens, build the affected component, and run focused tests to confirm runtime behavior is unchanged and the fragment was not part of generated or conditional code.
  - Verify that removal leaves one discoverable owner for affected CFG or analysis state.
- Counterexamples:
  - Concise pseudocode or a formula that explains a non-obvious current algorithm or invariant is not abandoned implementation merely because it resembles code.
  - A documented compatibility workaround or alternative may remain when its supported versions, purpose, and activation boundary are concrete and current.
  - Preprocessor-disabled code governed by an active configuration contract is not merely a commented-out statement.
  - A deliberate reproducer, documentation example, or machine-consumed test fixture falls outside this live-implementation cleanup judgment.
  - An actionable TODO describing a current limitation without preserving a disabled implementation is not the targeted smell.
  - A prose comment that explains edge or state semantics without presenting an executable alternative should remain.
- Taste dimensions: `comment_signal_quality`, `explicit_invariants`, `focused_patches`
- Source intents: `hgcc-plugin:64107:95977b61_0dcda885`, `hgcc:59464:21f6cc96_8b1a15c3`, `hgcc:59464:5b590ffb_0cece13e`, `hgcc:61736:34b4f03f_ea676a0d`
- Related cards: `HG-EXP-0536E42A85AE5841`, `HG-EXP-293F4185DC879BD8`, `HG-EXP-2D4C8A165E1F2219`, `HG-EXP-35F7872291B44396`, `HG-EXP-478D9C2E70D4D48A`, `HG-EXP-731AF665BCEF5410`, `HG-EXP-813748A7B96F66FA`, `HG-EXP-8997ACE370932B33`, `HG-EXP-A60949E93839373F`, `HG-EXP-B29960FD214CDB11`

## `HG-EXP-D879BC2C3CD84B03` - Put a whole-pass overview before the helpers it explains

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-priority local documentation-organization request for this patch shape, not a plugin- or IPA-wide source-layout rule.`.
- Judgment: In a newly added plugin pass source, move a whole-pass overview that appears below its helper implementations to the introductory area before those helpers; keep helper-specific comments local.
- Reviewer intent: Make the scope of a pass-wide explanation clear by presenting it before the local helper code it contextualizes.
- Desired quality: Readers encounter the pass-level model before the local mechanics it explains.
- Rationale: The visible block describes the pass's purpose, traversal, matching behavior, and cleanup responsibility but appears after multiple helper implementations, directly supporting the local placement concern. The supplied revision retains that order, so a reply reporting a move does not verify a later layout. No analogous current-source placement or subsystem-wide source-layout convention was supplied.
- Scope: New plugin IPA pass source diffs in which a multi-paragraph whole-pass overview is inserted after the helper implementations it contextualizes.
- Applies by paths: `plugin/**/ipa*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `COND_EXPR`
- Applies by change_kinds: `documentation`, `new_file`
- Checks:
  - Read the changed block and adjacent functions to determine whether it explains the pass as a whole or only one helper.
  - When a whole-pass overview in a newly added plugin pass source appears after the helper group it contextualizes, request that it be placed before that group.
  - Verify the requested relocation in the revised diff itself rather than treating a thread acknowledgment as proof of placement.
- Counterexamples:
  - A comment that documents only the immediately following helper's inputs, preconditions, or effects belongs with that helper.
  - A whole-pass overview already preceding the relevant helper group need not be moved to the absolute start of the file on this evidence alone.
- Taste dimensions: `documentation_hierarchy`
- Source intents: `hgcc:60493:7bd21bfd_a528ec62`
- Related cards: `HG-EXP-2E619CCC9EB0D307`, `HG-EXP-4B4118AFC649582C`, `HG-EXP-509FE064144DB5AC`, `HG-EXP-D9D529939DD87C3D`, `HG-EXP-DFDA88BC48D0469B`

## `HG-EXP-D891CA5F9D32E2A7` - Match an added enum comment to nearby English documentation

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `A local correction expected for this patch shape; the evidence does not support mandatory subsystem-wide English-only enforcement.`.
- Judgment: When a new explanatory comment beside an enum in a plugin C++ header is Chinese while the surrounding developer comments are English, request an English rendering for local consistency.
- Reviewer intent: Have a newly added Chinese enum explanation use English, matching the visible developer commentary in the same header.
- Desired quality: A new explanatory comment that is locally consistent with the language of nearby developer documentation.
- Rationale: The visible header contains English file text and nearby technical comments, while the added enum explanation is Chinese. The reviewer treated that comment as nonconforming and the author reported an English replacement, but the supplied revision does not show the replacement. This supports only a local consistency judgment for the same patch shape, not an English-only subsystem policy, an accessibility rationale, or a general exception list.
- Scope: Added Chinese explanatory comments beside enum declarations in plugin C++ headers whose nearby developer comments are English.
- Applies by paths: `plugin/**/include/*.h`, `plugin/hcc1/include/ipa-struct-reorg.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `enum`
- Applies by change_kinds: `documentation`, `interface`
- Checks:
  - Inspect added explanatory comments beside enum declarations and compare their natural language with nearby developer comments in the same header.
  - If an added comment is Chinese while the nearby technical commentary is English, request an English rendering that preserves the explanation.
  - Confirm that the revised diff contains the requested rendering rather than inferring completion from a review reply.
- Counterexamples:
  - A comment in another file without comparable English surrounding documentation is outside this local-consistency lesson; this evidence alone does not establish a repository-wide language rule.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:61074:a3e99c35_c8c029bc`
- Related cards: `HG-EXP-3EBEFC49745E9B37`, `HG-EXP-69E3E542DC39D303`, `HG-EXP-94EB13E1FC200CD0`, `HG-EXP-B1F05E2F971B5042`, `HG-EXP-CC86B53A45383373`

## `HG-EXP-D9A70CB6BD2B8814` - Colocate Related Pass Lifecycle Overrides

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Explicitly non-blocking organizational nit.`.
- Judgment: Related out-of-class lifecycle overrides for one pass should be colocated when their shared role is a stronger organizing principle than dependencies on surrounding helper code.
- Reviewer intent: Keep closely related out-of-class pass lifecycle implementations together when doing so reduces navigation without breaking a meaningful dependency order.
- Desired quality: A source layout in which maintainers can inspect a pass's related entry points and lifecycle behavior as one coherent section.
- Rationale: A coherent section reduces repeated searching and context switching, but physical proximity is a taste rather than a semantic requirement. Verification found no exact upstream occurrence of the historical class, and the pass-lifecycle source does not establish a general colocation convention, so the judgment remains non-blocking and narrowly scoped.
- Scope: Out-of-class lifecycle and entry-point definitions for a single IPA pass within one implementation translation unit.
- Applies by paths: `plugin/hcc1/ipa_ifcombine.cc`, `**/ipa*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `execute`, `gate`, `override`
- Applies by change_kinds: `implementation`
- Checks:
  - Search the translation unit for all out-of-class definitions belonging to the changed pass and record their order and intervening sections.
  - Identify which definitions form a lifecycle or entry-point group and which instead depend on adjacent helpers or state definitions.
  - Propose the smallest movement that forms a coherent group while preserving dependency-driven ordering and initialization constraints.
  - Build the affected translation unit and compare the substantive diff to ensure the reorganization changes no behavior.
- Counterexamples:
  - Unrelated member functions should not be grouped merely because they share an owning class.
  - A method should remain near a helper or state definition when that dependency materially improves comprehension.
  - Moving definitions across conditional-compilation or initialization boundaries can be riskier than the navigation benefit.
- Taste dimensions: `focused_patches`, `explicit_invariants`
- Source intents: `hgcc:60493:d4ec7124_05304990`
- Related cards: `HG-EXP-4CF79E9A3D26C190`

## `HG-EXP-D9D529939DD87C3D` - State a specialized pass's execution scope precisely

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory documentation correction; require a change only when wording contradicts the demonstrated pass type or creates a concrete maintenance or integration risk.`.
- Judgment: When generic IR or algorithm wording could make a compiler pass ambiguous, its file-level description should identify the demonstrated execution phase and specialization and agree with the registered pass kind.
- Reviewer intent: Let maintainers distinguish a specialized interprocedural pass from similarly named local, general, or differently phased transformations without having to infer its scope from the implementation body.
- Desired quality: File-level documentation that accurately exposes a pass's phase, program context, and distinguishing specialization.
- Rationale: Pass scope determines the program context, lifecycle, and constraints maintainers should expect, while generic descriptions can suggest the wrong phase or variant. Available evidence establishes general pass-kind distinctions but not an exact implementation or universal wording convention, so classification must be checked from the reviewed registration and implementation and the wording preference remains narrow.
- Scope: File-level descriptions for specialized IPA pass headers or implementations when generic tree, GIMPLE, or algorithm wording could be mistaken for a local or differently phased pass.
- Applies by paths: `plugin/**/include/ipa*.h`, `plugin/hcc1/include/ipa-ifcombine.h`, `plugin/hcc1/ipa*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `GIMPLE`, `IPA`, `if-combine`
- Applies by change_kinds: `documentation`
- Checks:
  - Read the file-level description alongside the pass base class, pass-data declaration, registration, gate, and execution entry points; verify that its stated phase matches the implementation.
  - Inspect the execution path and data consumed by the pass to determine whether it operates within one function or across functions.
  - Search the surrounding subsystem for similarly named passes or headers and identify the minimum phase or variant qualifier needed to distinguish them.
  - Confirm that revised wording adds supported scope or variant information rather than merely repeating the filename.
  - Verify that related comments and documentation do not assign a conflicting pass classification.
- Counterexamples:
  - Do not add redundant phase wording when the pass is already unambiguous and no similarly named variant exists in the relevant subsystem.
  - Generic wording need not be changed when nearby text already states the execution scope unambiguously.
  - Do not describe a genuinely function-local GIMPLE transformation as interprocedural merely because it manipulates trees.
  - Avoid qualifiers that imply a scheduling stage or algorithmic capability not established by registration and implementation evidence.
- Taste dimensions: `explicit_invariants`, `phase_specific_documentation`
- Source intents: `hgcc:60493:91c0d343_72c8a4a7`, `hgcc:60493:c076a6d1_2782b6a4`
- Related cards: `HG-EXP-4B4118AFC649582C`, `HG-EXP-C4EBD9CB7529F116`, `HG-EXP-D879BC2C3CD84B03`, `HG-EXP-DFDA88BC48D0469B`

## `HG-EXP-DA0D9054694D7D9A` - Remove unexplained commented-out implementation alternatives

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking cleanup unless the disabled text creates a material ambiguity about the intended implementation.`.
- Judgment: Delete commented-out executable alternatives that neither explain a constraint nor document why the alternative is unsuitable; version history, rather than a source comment, should retain discarded code.
- Reviewer intent: Keep source comments explanatory rather than using them as storage for discarded implementation alternatives.
- Desired quality: Comments that explain active decisions and constraints without competing with the live implementation.
- Rationale: An unexplained disabled statement obscures the selected abstraction and can be mistaken for pending work, a recommendation, or an unresolved design choice.
- Scope: Commented-out alternative statements immediately adjacent to live loop-transformation C++ code. Explanatory examples and comments documenting why an alternative is unsafe are excluded. No exact current-source hit was found, so this is a narrow historical taste judgment rather than a claim about current upstream content.
- Applies by paths: `gcc/tree-loop-group-tile.cc`, `gcc/tree-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `commented_out_code`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Inspect added or modified source comments for text that is syntactically executable code rather than an explanation.
  - For each disabled alternative, identify an explicit rationale, constraint, or teaching purpose; remove the text when none is present.
  - After removal, verify that the active API choice remains clear from the implementation and any genuinely necessary explanatory comment.
  - If the alternative must remain for documentation, rewrite the comment to state why using it would be unsafe or unsuitable.
- Counterexamples:
  - A short code fragment used to explain an algorithm or data layout is documentation rather than discarded implementation.
  - An alternative retained to document a subtle target, ABI, or correctness constraint is useful when the reason is explicit.
  - A test fixture or documentation example is not dead production code merely because it is not compiled at that location.
- Taste dimensions: `comment_quality`, `source_signal_to_noise`
- Source intents: `hgcc:59470:e6522036_9748ae2d`

## `HG-EXP-DB55A6958A646B19` - Remove analysis state with no demonstrated reader

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required local cleanup before acceptance; no correctness failure was established.`.
- Judgment: Within an analysis pass, do not maintain a mapping whose writes have no demonstrated reader; remove its storage and population work after a whole-flow search confirms that it is unconsumed.
- Reviewer intent: Challenge every maintained analysis mapping to show a reader, and remove writes whose results are not consumed by the patch or an established downstream interface.
- Desired quality: Lean analysis data flow with no misleading state, unnecessary storage, or avoidable population work.
- Rationale: Unused state consumes resources, adds cleanup obligations, and falsely suggests a dependency that maintainers must investigate. The frozen upstream search found no exact project API hit, so it does not validate the historical deletion or support a general prohibition on analysis maps.
- Scope: Pass-local analysis state introduced or populated by the same patch, where consumers can be searched exhaustively. The current-source evidence is only a no-exact-hit limitation, so the lesson is restricted to equivalent dead-state patch shapes.
- Applies by paths: `hcc1/ipa-array-remap.cc`, `hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `SSA`
- Applies by keywords: `dr2fndecl`
- Applies by change_kinds: `implementation`
- Checks:
  - Run a whole-change and repository symbol-reference search, classifying every occurrence as construction, population, lookup, transfer, or destruction.
  - Trace later pass phases, callbacks, serialization, and externally visible interfaces to determine whether any consumer exists outside the immediate function.
  - If no reader exists, remove the state and its writes, then rebuild and run the affected pass tests or compare dumps to confirm unchanged behavior.
- Counterexamples:
  - Retain a mapping consumed by a later phase, callback, serialized interface, or diagnostic even when the immediate function does not read it.
  - Do not remove a cache merely because one patch adds no new reads when established callers or measured reuse already justify it.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63087:cf369a25_12a76496`
- Related cards: `HG-EXP-65BAC7B9D6C2410A`

## `HG-EXP-DD595E2C061684B9` - Generic statement fields obscure distinct analysis roles

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `readability suggestion`.
- Judgment: Treat a bare statement member name as a smell when the record stores a statement for one specific semantic role and nearby code handles statements with other roles; name the member after the role it represents.
- Reviewer intent: Make a record member's specific statement role evident where the surrounding analysis handles several different statements.
- Desired quality: A self-documenting analysis data model whose field names distinguish semantic roles.
- Rationale: A generic member name forces each reader to reconstruct its meaning and increases the chance of confusing a base-definition statement with a reference or another statement. Current GCC source contains multiple base_stmt uses that demonstrate role-oriented naming, and the review checklist favors names consistent with surrounding code, but these sources do not establish that every statement field needs a longer name. The judgment therefore remains limited to ambiguous multi-role analysis code.
- Scope: Statement-valued members in a GCC-plugin array-analysis record where one member holds a base-assignment statement and nearby logic manipulates other statement roles.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`
- Applies by keywords: `array_def`, `base_stmt`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Enumerate every write and read of the changed statement member and describe the single semantic role common to those uses.
  - List nearby statement-valued variables and fields, then verify that the proposed member name distinguishes its role from theirs.
  - Rename all member accesses in the patch and search for stale uses of the old field spelling.
  - Check the containing type and access scope; retain a short name if they already make the role unambiguous at every use.
- Counterexamples:
  - A small record containing only one statement concept may make a short member name unambiguous without additional wording.
  - A short-lived generic visitor parameter that intentionally accepts many statement roles should not be named after only one of them.
- Taste dimensions: `semantic_naming`, `local_consistency`
- Source intents: `hgcc:60493:14dbb733_16dc6efc`
- Related cards: `HG-EXP-BBB804E4E2930BE6`, `HG-EXP-C529B61E080800C8`, `HG-EXP-CF8E36D01425BDC7`, `HG-EXP-DFDA88BC48D0469B`

## `HG-EXP-DDD969637D53E9F4` - Explain non-obvious CFG scheduling invariants at the branch

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Normally a non-blocking documentation request; escalate when the undocumented condition protects a plausible correctness boundary.`.
- Judgment: Record the readiness invariant and any deliberately ignored predecessor beside non-obvious CFG worklist scheduling code; do not add comments that merely translate self-evident statements.
- Reviewer intent: Prevent maintainers from mistaking predecessor readiness checks and loop-edge exceptions for incidental control flow that can be simplified safely.
- Desired quality: CFG algorithms whose correctness-relevant scheduling invariants are recorded beside the decisions that enforce them.
- Rationale: Changing when a block is marked or a successor is queued can alter traversal order and analysis results, especially when a loop latch is intentionally excluded. Current authoritative material confirms that CFG and loop structure are semantically significant, but no exact current implementation was found.
- Scope: Loop-sensitive CFG or worklist code in an IPA plugin that schedules successors after relevant predecessors while treating a latch edge specially.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-alias-walker.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`
- Applies by keywords: `latch`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Locate the transition that marks a block processed or queues a successor and enumerate every predecessor considered relevant to that transition.
  - Trace ordinary incoming edges, backedges, and nested-loop latch edges to verify both the readiness condition and each excluded edge.
  - Compare the adjacent comment with the implementation and confirm that it states why predecessor completion and the exception are necessary, not merely what the condition says.
  - For an implementation change, inspect CFG dumps or a checking build on a nested-loop case to confirm traversal and analysis results remain valid.
- Counterexamples:
  - A straight-line successor enqueue with no exceptional edges or hidden ordering dependency does not need an invariant comment.
  - A comment that restates an immediately readable predecessor test without explaining its scheduling purpose adds maintenance noise.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:60121:56f75aab_5612bedb`
- Related cards: `HG-EXP-102EF8FB63D505E1`, `HG-EXP-3B1A309760EC160A`, `HG-EXP-4CE85E5D0A811177`

## `HG-EXP-DE1263FECB32A023` - Compare Semantically Uniform GIMPLE Operands Uniformly

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory maintainability guidance; explicit branches are acceptable when they encode real operand-role differences.`.
- Judgment: When accepted unary and binary GIMPLE assignments are judged by the same opcode-and-operand relation, traverse the relevant RHS operands with one uniform comparison; keep position-specific code where operand roles differ.
- Reviewer intent: Avoid arity-specific branches when accepted assignment shapes are governed by the same opcode-and-operand relation.
- Desired quality: Compact GIMPLE matching logic whose structure mirrors the semantic distinction being tested.
- Rationale: Separate arity branches can duplicate equality logic and omit an otherwise supported shape. A uniform traversal is justified only after opcode, arity, and operand-role equivalence are established. Current verification supports structural comparison of statement codes and operands but does not establish one preferred traversal implementation, so this remains a narrow style lesson.
- Scope: Assignment-equivalence code in loop analysis after candidate legality has already been established.
- Applies by paths: `gcc/tree-ssa-loop-manip.cc`, `gcc/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `GIMPLE_ASSIGN`, `simple_iv`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate every accepted assignment code and RHS arity before changing the comparison structure.
  - Create an operand-position table and verify that each position uses the same equality predicate and has the same semantic role.
  - Confirm that opcode and arity validation bounds the traversal before any operand is read.
  - Exercise unary, binary, mismatched-opcode, mismatched-operand, and rejected-arity cases and compare the resulting GIMPLE dumps.
- Counterexamples:
  - Operand positions carry different meanings or require different normalization.
  - A noncommutative operation requires a fixed operand mapping that a generic traversal would obscure.
  - An accepted statement shape contains metadata or operands that must not participate in semantic equality.
- Taste dimensions: `single_source_of_truth`, `minimal_branching`
- Source intents: `hgcc:62594:e644ed37_8fcc041c`
- Related cards: `HG-EXP-0751705CEB5A175A`, `HG-EXP-349D9B53D7088BD9`

## `HG-EXP-DF45D054F5928EE3` - Match indefinite articles to pronunciation

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking style nit unless the wording materially changes the documented meaning.`.
- Judgment: Maintenance comments should use the English indefinite article that matches the pronounced initial sound of the following word.
- Reviewer intent: Keep explanatory maintenance prose natural and grammatically trustworthy without treating prose nits as semantic defects.
- Desired quality: Readable, polished English in source comments.
- Rationale: Incorrect prose does not change compiler behavior, but it interrupts reading and reduces confidence in explanations intended for future maintainers. Current verification found no exact source match, so this is a narrow historical style judgment rather than evidence of a current defect.
- Scope: English explanatory comments in compiler and plugin implementation files, narrowly evidenced for indefinite articles before vowel-sound words.
- Applies by paths: `hcc1/*.cc`, `hcc1/lsm-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `artificial`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Inspect newly added or modified English comments for indefinite articles immediately preceding nouns or adjectives.
  - Choose a or an from the following word's pronounced initial sound, including acronyms, rather than from its first letter alone.
  - Run an available spelling or grammar checker, then manually review any suggested article change in context.
  - Verify that the edit does not alter identifiers, quoted source text, or unrelated wording.
- Counterexamples:
  - Use a before a consonant sound even when the word begins with a vowel letter, as in a user.
  - Use an before a vowel sound even when spelling alone is misleading, as in an hour; do not mechanically rewrite identifiers or quoted text.
- Taste dimensions: `documentation_polish`
- Source intents: `hgcc-plugin:63087:43d7e9c7_98e21229`
- Related cards: `HG-EXP-48B3A6D04E376690`

## `HG-EXP-DF789B9DEFFF4EA1` - Explain mode-dependent CFG boundary adjustments

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `low-severity documentation preference`.
- Judgment: For a CFG-building helper whose comparison mode changes a branch threshold by one, document both the branch shape the helper creates and the inclusive-versus-exclusive boundary reason; a comment that merely restates the arithmetic is insufficient.
- Reviewer intent: Expose the intent of non-obvious CFG boundary arithmetic so later edits preserve successor behavior.
- Desired quality: Maintainable control-flow construction whose boundary cases are explained and testable.
- Rationale: A one-unit adjustment can determine which successor handles the exact boundary value. Without its semantic reason, a maintainer can mistake it for an off-by-one defect and change generated control flow.
- Scope: A compact GIMPLE CFG helper with an operation-dependent inclusive or exclusive branch threshold. The current-source evidence finds only an unrelated \`return_size\` calculation in another component and does not verify this helper or adjustment. The historical record does not show the requested explanation.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`
- Applies by keywords: `create_gt_lt_bb`, `return_size`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Construct a boundary table for every operation mode using values immediately below, at, and above the threshold, and map each value to the emitted successor.
  - Compare the helper's generated comparison, edge polarity, and successor selection with the boundary table.
  - Verify the adjacent explanation states what control-flow shape the helper constructs and why comparison mode needs the adjusted threshold rather than merely restating the subtraction.
- Counterexamples:
  - Straightforward arithmetic whose purpose and boundary semantics are already explicit does not need a comment that repeats the code.
  - An unrelated variable named \`return_size\` is not evidence for the mode-dependent CFG formula or its documentation requirement.
- Taste dimensions: `maintainability_clarity`
- Source intents: `hgcc-plugin:63281:5cd7832a_d75a89fb`
- Related cards: `HG-EXP-208FDCFB9BBF2ED1`, `HG-EXP-CE8D220644FF4459`

## `HG-EXP-DFDA88BC48D0469B` - Document non-obvious walker callback contracts

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Low-priority maintainability issue that was nevertheless expected to be addressed before review closure.`.
- Judgment: A statement-walker callback with a generic signature and non-obvious state mutations should have a nearby contract identifying why the walker invokes it, what it records or changes, and any relevant traversal assumptions.
- Reviewer intent: Make non-obvious callback responsibilities discoverable before maintainers alter walker behavior.
- Desired quality: Concise callback contracts that expose traversal roles, mutations, and assumptions without narrating self-evident code.
- Rationale: A generic callback signature rarely communicates the purpose of map or collection mutations. Without a contract, readers must reconstruct behavior from the walker and callback together, increasing maintenance risk. Frozen-source verification found no exact callback API hit, so the lesson remains limited to analogous non-obvious callbacks.
- Scope: Non-obvious statement-walker callbacks in an IPA plugin whose generic callback signatures do not reveal their recording mutations.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`
- Applies by keywords: `record_array_def`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Locate every new or changed callback passed to a statement walker and trace the values supplied by the walker and the state written by the callback.
  - Inspect the comment immediately associated with the callback and verify that it states the traversal purpose and externally visible recording or mutation effects.
  - Compare nearby callback documentation and remove wording that only repeats the function name, parameter types, or obvious statements in the body.
- Counterexamples:
  - A short local callback whose name, typed parameters, and body make its sole side effect immediately evident does not require a redundant prose comment.
  - A callback whose complete contract is already documented at a shared callback type or walker API need not duplicate that contract unless it adds behavior or assumptions.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:60493:693decb1_02ae5d64`
- Related cards: `HG-EXP-089A34D335D8A344`, `HG-EXP-8887B4BA8452030F`, `HG-EXP-B1F05E2F971B5042`, `HG-EXP-D879BC2C3CD84B03`, `HG-EXP-D9D529939DD87C3D`, `HG-EXP-DD595E2C061684B9`

## `HG-EXP-E015F38F532253BA` - Keep edge actions local only under mutation-safe iteration

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `recommendation`.
- Judgment: When each rejected successor can be handled independently, act where the rejection is discovered instead of retaining a nullable edge temporary, but only after proving that mutation cannot invalidate iteration or later consumers.
- Reviewer intent: Localize per-edge actions when that removes unnecessary state, while treating iterator stability and later edge use as correctness preconditions.
- Desired quality: A small, direct CFG rewrite whose state lifetime and control flow match what happens to each examined edge.
- Rationale: A deferred single-use edge temporary widens state lifetime, can permit later matches to overwrite earlier state, and separates a known condition from its action. Immediate removal is not an improvement if it makes iteration unsafe.
- Scope: Successor-pruning loops in GIMPLE loop transformations where each rejected edge is independent. The frozen upstream snapshot contains no exact implementation hit, so mutation safety must be proved from the current iterator and edge APIs.
- Applies by paths: `gcc/tree-ssa-loop-*.cc`, `gcc/tree-ssa-loop-prefetch.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`
- Applies by keywords: `FOR_EACH_EDGE`, `remove_edge`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the successor iterator contract and determine whether removing the current edge preserves both the current and next iterator positions.
  - Exercise zero, one, and multiple rejected-successor cases and verify that no edge is overwritten, skipped, or removed twice.
  - Search for every use of the temporary after the loop; retain deferred state if any later decision genuinely consumes the selected edge.
  - Run CFG verification after the rewrite and inspect successor counts and flags in the resulting dump.
- Counterexamples:
  - The edge-removal operation invalidates the active iterator, making collect-then-remove or a mutation-safe iterator necessary.
  - Later code needs the selected edge as data rather than merely removing it, so the temporary has a demonstrated lifetime.
  - The algorithm permits several rejected successors and must perform a coordinated batch update after examining them all.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:65161:5415cb5b_38b8cefd`
- Related cards: `HG-EXP-613CC1C445738116`, `HG-EXP-CBB8A4C08AC90089`, `HG-EXP-F859C68301A8572B`

## `HG-EXP-E06CB671E22AA81C` - Complete comments that define conservative analysis policy

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `minor documentation correction`.
- Judgment: A comment that explains a conservative exclusion or fallback must contain a complete clause and an identifiable referent. Repair dangling possessives or omitted objects when they leave the policy ambiguous.
- Reviewer intent: Ensure comments explaining exclusions or fallbacks name the affected object so readers can reconstruct the implemented policy.
- Desired quality: Complete and unambiguous documentation of analysis decisions.
- Rationale: An unfinished clause can hide what the analysis excludes and prevent readers from checking whether the implementation matches the explanation. The historical evidence establishes that an object was missing but not the final wording. Verification found no exact current-source hit, so this card preserves the narrow documentation lesson without prescribing a particular replacement noun.
- Scope: Comments immediately documenting conservative exclusions or fallback decisions in C++ analysis helpers.
- Applies by paths: `hcc1/aremap-utils.cc`, `**/*utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `its`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Read the changed comment independently and identify its subject, action, object, and every pronoun or possessive referent.
  - Map the stated exclusion or fallback to the branch, condition, or data structure immediately below it.
  - Replace any missing referent with the narrowest noun that accurately matches the implementation, then reread the complete sentence.
  - Verify that the repaired wording does not claim the analysis finds or excludes more cases than the code actually handles.
- Counterexamples:
  - A concise pronoun is acceptable when its referent is explicit in the same sentence and cannot be confused with another object.
  - A grammatical comment that accurately describes a trivial local operation does not need extra policy explanation.
  - Generated comments should be corrected in their generator rather than patched only in generated output.
- Taste dimensions: `documentation_completeness`, `semantic_clarity`
- Source intents: `hgcc-plugin:63087:ae5ea303_8684944a`

## `HG-EXP-E100EEF1773F93BC` - Keep narrow predicate comments aligned with handled cases

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `non_blocking`.
- Judgment: For a predicate that recognizes selected normal built-ins, make its comment accurately name the accepted category and currently handled cases; avoid wording that implies broader or permanent coverage, and use correct domain terminology.
- Reviewer intent: Prevent maintainers from inferring unsupported compiler behavior by making a narrow predicate's terminology and documented coverage match its implementation.
- Desired quality: Accurate, scope-bounded comments that evolve with the compiler cases they describe.
- Rationale: A vague or misspelled comment can conceal a narrow whitelist and become stale as cases change. Current source confirms the relevant built-in identifier and shows that other predicates may group adjacent unreachable variants, but it does not contain the historical helper or prove its whitelist, so the behavioral lesson remains case-specific.
- Scope: Comments attached to narrowly implemented built-in predicates or dispatch filters in plugin IPA code.
- Applies by paths: `plugin/hcc1/**/*.cc`, `plugin/hcc1/ipa-alias-walker.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `builtin_dist`, `BUILT_IN_NORMAL`, `BUILT_IN_UNREACHABLE`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Enumerate the built-in classes and codes accepted by the predicate body, switch, or dispatch table.
  - Compare each factual assertion in the adjacent comment with that enumeration and correct terminology, spelling, and scope.
  - When the implementation's accepted cases change, verify that the same diff updates any comment that enumerates or characterizes them.
  - Reject wording such as only or all unless the implementation and intended extension boundary justify it.
- Counterexamples:
  - A self-explanatory one-line predicate does not need a comment that merely restates its expression.
  - A predicate that intentionally accepts several unreachable variants should not be documented as recognizing exactly one code.
- Taste dimensions: `documentation_accuracy`, `explicit_invariants`
- Source intents: `hgcc:60121:33e7ffb3_d6f22ebc`
- Related cards: `HG-EXP-6A1735D9F146340B`, `HG-EXP-72C495D9B15D3256`

## `HG-EXP-E13323110BEE3698` - Ask why adjacent traversals duplicate work

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `clarification question`.
- Judgment: When adjacent loops traverse the same collection, require a concrete ordering purpose; a diagnostic pre-pass can be justified when later validation may exit early and complete pre-validation output is required.
- Reviewer intent: Distinguish accidental duplicate traversal from an intentional diagnostic pre-pass that must complete before validation can stop.
- Desired quality: Intentional, explainable traversal structure with complete diagnostics and no needless repeated work.
- Rationale: Repeated traversal can obscure control flow and add compiler work, but merging passes can truncate useful diagnostic output when validation returns early. Current-source verification found no exact upstream API match, so this should prompt inspection and explanation rather than impose a general one-pass requirement.
- Scope: Adjacent diagnostic and validation traversals over the same collection in a C++ IPA plugin pass.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/ipa-heap-array-elimination.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `IPA`
- Applies by keywords: `dump_file`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare both loop ranges, ordering, and bodies to confirm that they traverse the same collection.
  - Enumerate every early exit in the validation traversal and simulate failure on the first element to determine whether a merged traversal would omit later diagnostics.
  - Verify that the pre-pass only emits gated diagnostic information and does not duplicate validation or mutation side effects.
  - If complete pre-validation output is unnecessary, combine the traversals and compare diagnostic output and relevant test results.
- Counterexamples:
  - The validation traversal cannot terminate early and can emit the required diagnostics per element, leaving no demonstrated reason for a separate pass.
  - The loops use different ranges, ordering, or mutation phases, so visual similarity alone does not establish duplication.
  - The collection is consumed or modified by the first traversal, making the second traversal semantically distinct.
- Taste dimensions: `diagnostic_precision`, `evidence_backed_redundancy`
- Source intents: `hgcc:59997:d45f64a9_793a4deb`
- Related cards: `HG-EXP-C63141FE99C79062`, `HG-EXP-E4F4990E4B216EC6`

## `HG-EXP-E1AD81F4D1F63489` - Attach Whole-Guard Comments to the Conditional

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `required`.
- Judgment: Place a comment that explains the policy of an entire compound guard immediately before the conditional; keep a comment inside the expression only when it intentionally documents one subexpression.
- Reviewer intent: Make the scope of a policy explanation apparent without interrupting a compound condition.
- Desired quality: Comments are positioned so readers can distinguish explanations of an entire control-flow decision from notes about one subexpression.
- Rationale: Embedding a whole-policy explanation among several clauses makes it look attached to only one operand and makes an already complex predicate harder to scan. Placement should follow the comment's semantic referent, not a mechanical ban on comments inside conditions.
- Scope: Compound guards in nearby vectorizer C++ sources where a comment explains the guard's overall policy. The historical acknowledgement is not implementation evidence because the captured revision retained the disputed placement, and the frozen-source search found no exact API hit. This is therefore a narrow placement taste rather than a universal formatting rule.
- Applies by paths: `gcc/tree-vect-slp.cc`, `gcc/tree-vect-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `if`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Read the comment and identify whether its claim governs the whole branch or one specific clause.
  - If it governs the branch, place it directly before the conditional and verify that the intervening code does not create a different apparent referent.
  - If it governs one clause, keep it adjacent to that clause and make the wording identify the local relationship.
  - Re-read the formatted predicate and confirm the comment no longer interrupts clause grouping or indentation.
- Counterexamples:
  - A comment explaining why one exceptional subexpression is present belongs next to that subexpression, not above the entire conditional.
  - A distant comment separated from the guard by unrelated statements does not clearly introduce the guard even if it describes the same policy.
- Taste dimensions: `comment_scope_clarity`, `readable_control_flow`
- Source intents: `hgcc:60125:0820d190_dd4f7070`

## `HG-EXP-E1F399AEA0D90642` - Keep product identity consistent across environment-module metadata

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Request correction when the label contradicts product-selecting identifiers; treat merely stylistic naming differences as advisory.`.
- Judgment: A product-specific environment module's descriptive label should agree with the identifiers that determine which product the module configures.
- Reviewer intent: Prevent an environment module from presenting one product identity while its filename, load directive, or environment variables select another.
- Desired quality: Accurate and internally consistent product identification in build-environment metadata.
- Rationale: Conflicting identities can make users load the wrong toolchain and leave maintainers unsure whether a generic label is intentional or stale copied metadata.
- Scope: Environment-module files and adjacent packaging metadata whose product identity is expressed in multiple fields. Frozen-source matches for the architecture token occur in unrelated upstream documentation and build files, so they do not validate the product-specific naming judgment.
- Applies by paths: `build-script/pkg-config/env/*_module`, `build-script/pkg-config/env/hgcc_module`
- Applies by languages: `text`
- Applies by ir: `NONE`
- Applies by keywords: `x86_64`, `hgcc`
- Applies by change_kinds: `build`, `documentation`
- Checks:
  - Compare the module title or header with its filename, load directive, home-variable names, and selected executable paths.
  - Load the module in an isolated environment and identify which compiler executable and installation root it selects.
  - Compare sibling module files to determine whether the differing label represents a documented naming convention or an isolated mismatch.
- Counterexamples:
  - Do not replace a generic compiler name in an installation path when that path accurately names the underlying compiler distribution rather than the environment module's product identity.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:57907:b6b60cef_dd5338c3`

## `HG-EXP-E27BC817A4837A73` - Remove adjacent comments that repeat the same fact

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `low-risk cleanup suggestion`.
- Judgment: When adjacent comments state the same fact, retain one at the location that best explains the branch and remove duplicate wording unless it supplies distinct local rationale.
- Reviewer intent: Keep branch commentary concise by retaining one informative explanation rather than duplicate nearby labels.
- Desired quality: Comments add distinct context or rationale instead of visual noise and independently editable copies.
- Rationale: Duplicate comments interrupt reading and can diverge during later edits. Verification found no exact current-source match, and the available IPA evidence establishes only subsystem context rather than a comment rule, so this remains a narrow cleanup preference.
- Scope: Adjacent branch comments in C++ IPA implementation code.
- Applies by paths: `hcc1/ipa-branch-reorder.cc`, `hcc1/*ipa*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `NULL`
- Applies by change_kinds: `documentation`
- Checks:
  - Compare the propositions made by adjacent leading and inline comments, ignoring punctuation and capitalization.
  - Temporarily omit each comment in turn and verify that one remaining comment preserves all useful context for the condition.
  - Retain both only if each communicates a distinct fact, rationale, or local interpretation.
  - Inspect the final diff to confirm that removing prose does not alter the condition or its formatting.
- Counterexamples:
  - A leading comment explains why the branch exists while an inline comment identifies a non-obvious operand or state.
  - Similar wording documents two separate generated interfaces or independently visible contexts that cannot share one explanation.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:63087:bdbfdab9_ead8b46e`
- Related cards: `HG-EXP-0AD4B748B12E581D`, `HG-EXP-993A34DFE5D391E7`, `HG-EXP-C3ABBA384937B25B`, `HG-EXP-CC86B53A45383373`

## `HG-EXP-E526A9E4D48E956D` - Explain non-obvious target type fallbacks

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory documentation request; it becomes approval-relevant only when an otherwise hidden interface invariant is at risk.`.
- Judgment: When target selection logic retains or reconstructs a truth type for a special mode and otherwise falls back, document the semantic invariant behind the special case and the boundary at which fallback is used.
- Reviewer intent: Protect a target type-selection invariant from accidental change by making the reason for its special case and fallback explicit.
- Desired quality: Target-selection code whose comments explain why a truth type is retained or reconstructed and when fallback behavior applies.
- Rationale: A reader who sees only the branch mechanics may simplify the code and break an implicit type or mode contract. Verification found no exact upstream API hit, and the available authoritative source supplies only general target and documentation checks, so this draft does not claim that the specific hook or fallback exists in current GCC.
- Scope: Special-case truth-type or mask-mode selection in a target backend and its companion default or hook contract; excludes ordinary direct mode forwarding.
- Applies by paths: `gcc/config/i386/i386.cc`, `gcc/config/*/*.cc`, `gcc/targhooks.cc`, `gcc/target.def`
- Applies by languages: `c++`, `text`
- Applies by ir: `TARGET`
- Applies by keywords: `preferred_truth_type`
- Applies by change_kinds: `documentation`, `implementation`, `interface`
- Checks:
  - Trace every return path and record the input type or mode, the special condition, the selected result, and the fallback result.
  - Verify that the explanation states why retaining or reconstructing the truth type is necessary rather than translating the conditional into prose.
  - Compare the backend implementation, companion default function, and hook contract for consistent terminology and fallback semantics.
  - Reject rationale that is not supported by the code paths, caller expectations, or relevant tests.
- Counterexamples:
  - A direct target query with one obvious return and no special-case or fallback invariant does not require a separate rationale comment.
  - A comment that merely says a fallback is used when the condition is false does not provide the semantic explanation this judgment seeks.
- Taste dimensions: `semantic_comments`, `auditability`, `complete_migrations`
- Source intents: `hgcc:60596:093ad4b0_6b737656`
- Related cards: `HG-EXP-1B4B49412CAC44A9`, `HG-EXP-41D32F2B84071E60`, `HG-EXP-A8259E45B97DCF57`, `HG-EXP-B125229C2B0DD915`

## `HG-EXP-E5428ACFD03A8A20` - Correct Typos Without Rewriting Member Contracts

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Minor explicit editorial correction.`.
- Judgment: Correct an unambiguous spelling error in a member-role comment without silently changing identifiers, ownership claims, or runtime behavior.
- Reviewer intent: Remove unambiguous spelling defects from member-role comments while preserving the documented relationship and identifiers.
- Desired quality: Legible, accurate internal documentation beside data-structure interfaces.
- Rationale: A typo in a terse relationship comment makes an already compact contract harder to interpret and leaves avoidable documentation debt beside the interface. The frozen upstream search found no exact API, so it cannot verify the member relationship or the historical fix; no available authoritative evidence establishes a broader spelling invariant.
- Scope: Unambiguous spelling corrections in comments adjacent to C++ data-structure members; excludes identifier renames and substantive ownership-contract edits.
- Applies by paths: `hcc1/include/**/*.h`, `hcc1/include/ipa-struct-reorg.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `curret`
- Applies by change_kinds: `documentation`, `interface`
- Checks:
  - Run a spelling check over changed comments adjacent to member declarations.
  - Compare the corrected sentence with the member type, initialization, and uses to ensure that the described relationship remains accurate.
  - Confirm that the diff changes only the erroneous comment token unless a separately justified identifier or contract change is intended.
- Counterexamples:
  - The comment quotes an externally defined identifier whose unusual spelling must remain exact.
  - The sentence's ownership or base-object relationship is ambiguous; a spelling-only edit must not substitute for semantic investigation.
- Taste dimensions: `documentation_legibility`, `ownership_clarity`
- Source intents: `hgcc-plugin:63210:78895e6b_07af5105`
- Related cards: `HG-EXP-7EF87F5629AC1575`

## `HG-EXP-E57CBBFA05502232` - Tie fixed-point progress to the set mutation

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory behavior-preserving refactor contingent on the insertion API and PHI invariant.`.
- Judgment: When any tracked PHI argument makes the PHI result valid immediately and set insertion reports novelty, insert at that point, update changed from the insertion result, and stop scanning that PHI.
- Reviewer intent: Make fixed-point convergence state reflect the operation that actually expands the closure, avoiding duplicate membership state and scans.
- Desired quality: Concise propagation with mutation-coupled convergence tracking.
- Rationale: Coupling changed to successful insertion prevents a separate flag and membership lookup from drifting away from the actual mutation. The frozen upstream search found no exact API hit and excluded testsuite; that absence is a limitation, not proof that this local refactoring applies to current GCC containers.
- Scope: Fixed-point PHI propagation into a set when one qualifying argument immediately establishes the result.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `PHI`, `SSA`, `IPA`
- Applies by keywords: `arg_in_chain`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Confirm from the current container API that insertion reports whether the element was newly added.
  - Confirm that finding any one tracked PHI argument is sufficient to validate the result and that later arguments carry no additional required diagnostics or state.
  - Exercise three cases: no tracked argument, a newly inserted result, and an already-present result; verify both set contents and changed.
  - Check that terminating the argument scan after the first qualifying argument preserves fixed-point convergence.
- Counterexamples:
  - Keep scanning when all PHI arguments must be validated or collected for diagnostics.
  - Do not derive changed from insertion when the API returns an iterator or status with different semantics.
- Taste dimensions: `test_oracle_quality`
- Source intents: `hgcc-plugin:63228:d89c14ee_c4baddd4`
- Related cards: `HG-EXP-7660710CAAC0A325`, `HG-EXP-78F476054E9F643B`

## `HG-EXP-E5869EC963C8537A` - Reject unsupported combinations where their true inputs first converge

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Actionable maintainability request when dependency analysis proves the declaration irrelevant; otherwise a review question rather than a correctness blocker.`.
- Judgment: Place capability rejection at the earliest cohesive point where all of its true inputs are available; do not make the decision depend on a constructed declaration when it uses only the function and vector shape.
- Reviewer intent: Keep capability policy near the earliest complete set of inputs and avoid coupling it to derived declarations that do not affect the decision.
- Desired quality: Explicit, cohesive capability gating with minimal dependency on later processing artifacts.
- Rationale: Deferring an input-only decision scatters the accepted-domain policy and makes it appear dependent on later declaration processing. A competing maintainability view is that a later block can keep temporary restrictions easy to remove. Early-exit guidance supports the general value of prompt rejection, but frozen verification found no exact implementation hit and does not resolve that placement tradeoff, so this remains a limited taste.
- Scope: i386 vector-library capability checks where function and vector shape fully determine an unsupported combination before declaration lookup.
- Applies by paths: `gcc/config/i386/*.cc`, `gcc/config/i386/i386.cc`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `fndecl`, `AVX512`, `HVML`
- Applies by change_kinds: `implementation`
- Checks:
  - List every value read by the later rejection block and locate the first program point at which all of those values are available.
  - Trace declaration lookup or construction for side effects, diagnostics, and additional metadata to determine whether the capability decision genuinely depends on it.
  - Move or model the check at the earlier point and compare supported and unsupported function, precision, and lane-count outcomes.
  - Inspect the resulting control flow for duplicated policy, scattered exceptions, or a less cohesive removal path.
- Counterexamples:
  - Keep the check after declaration lookup when eligibility genuinely depends on declaration attributes, linkage, symbol availability, or another value unavailable earlier.
  - A single centralized support table used by several later consumers may be clearer than duplicating an early condition, even when some inputs are already available.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:62027:a40fde24_dfbafa3c`
- Related cards: `HG-EXP-D6CF8F56FC337B20`

## `HG-EXP-E66545163BCB3E78` - Place rejecting checks at the earliest dependency-safe point

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `tentative refactoring question; require dependency evidence before relocation`.
- Judgment: For a legality check that can reject candidates, ask whether it can run at the earliest point where all inputs are valid and no required intervening analysis is skipped; relocate it only after auditing those dependencies.
- Reviewer intent: Clarify analysis ordering and avoid work on candidates that an independent legality check can already reject.
- Desired quality: A legality pipeline whose checks run as early as their real dependencies permit and remain grouped with related analysis.
- Rationale: Earlier rejection can avoid unnecessary analysis and make phase dependencies easier to understand, but moving a check across a producer or observable side effect can change behavior. Neither the full historical dependency window nor an exact upstream implementation hit is available, so this remains a tentative ordering question rather than a mandatory placement rule.
- Scope: Ordering changes within IPA legality pipelines where an apparently independent check can reject transformation candidates.
- Applies by paths: `**/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `GIMPLE`, `SSA`
- Applies by keywords: `legality_check`
- Applies by change_kinds: `implementation`
- Checks:
  - List every value and analysis result read by the check and identify the statement that makes each one valid.
  - Inspect operations between the proposed and current locations for state mutation, diagnostics, caching, or candidate-set changes.
  - After a trial relocation, compare pass dumps, rejection counts, and focused test results with the original ordering.
  - Request the omitted context instead of recommending a move when the dependency audit cannot be completed from the patch.
- Counterexamples:
  - Keep the check later when it consumes state produced by intervening analysis.
  - Do not move a check when its relative ordering intentionally controls diagnostics, caching, or the set of candidates examined by another phase.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63228:4c9ba637_b491473c`

## `HG-EXP-E69DCDB48E9CB7D2` - Omit behaviorless terminal returns in void functions

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory, low-strength readability cleanup; request removal only after verifying the exact terminal shape and every structural exception.`.
- Judgment: Prefer natural fallthrough at the end of a void function; remove an unconditional final bare return only when it adds no behavior, structural requirement, cleanup boundary, or useful control-flow emphasis.
- Reviewer intent: Keep control flow concise and make explicit returns identify meaningful exits while preserving every return with a behavioral, structural, or communicative purpose.
- Desired quality: Uncluttered void-function control flow in which natural fallthrough replaces no-op terminal statements and meaningful exits remain visually distinct.
- Rationale: Falling through the closing brace and executing a final bare return are equivalent for an ordinary void function, while the extra statement can imply a nonexistent exit distinction. The available evidence does not establish a project-wide style rule, so this remains a narrow readability preference.
- Scope: Void C++ compiler functions whose final reachable statement is an unconditional bare return at the natural fallthrough point.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-tensor-hoist.cc`, `gcc/tree-vect-*.cc`, `gcc/tree-vect-isomorphic-branches-slp.cc`, `hcc1/*.cc`, `hcc1/tree-loop-type-promotion.cc`, `hcc1/tree-small-loop-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `return`, `void`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm from the signature that the function returns void and that the bare return is the unconditional final reachable statement at natural fallthrough.
  - Inspect surrounding conditions, labels, macros, generated-code patterns, conditional compilation, cleanup boundaries, and other structural conventions for a role that requires or meaningfully emphasizes the return.
  - Compare every other return in the function and retain all early, conditional, value-bearing, or otherwise meaningful exits.
  - Remove the terminal return in a trial diff, compile the affected unit, and confirm unchanged syntax, diagnostics, control-flow graph, destruction behavior, and runtime behavior.
- Counterexamples:
  - An early or conditional return in a guard or error path skips later work or cleanup and materially expresses control flow.
  - A non-void function must return its required value.
  - A return needed after a label or by a macro, generated-code template, conditional-compilation shape, or other demonstrated structural contract is not redundant.
  - A terminal return that usefully clarifies otherwise ambiguous branching falls outside this cleanup preference.
- Taste dimensions: `concise_control_flow`, `control_flow_minimalism`, `explicit_invariants`, `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63219:98bc333e_41d55dc9`, `hgcc-plugin:63331:bdeb47f1_6751493b`, `hgcc:59832:42650d5c_a091d8d1`, `hgcc:63443:5e849138_1dddda32`
- Related cards: `HG-EXP-293F4185DC879BD8`, `HG-EXP-42BDACA408EE9BCC`, `HG-EXP-731AF665BCEF5410`, `HG-EXP-BF475E3A3ECC7B3B`

## `HG-EXP-E79EE66D8DC311A2` - Use plural names for local statement vectors when cardinality matters

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory local naming suggestion; it does not establish a project-wide pluralization rule.`.
- Judgment: For a local \`auto_vec\` of peer statements in this IPA analysis code, prefer a plural name when a singular statement-like name can be mistaken for one element; do not require plural grammar when an established role name already conveys collection semantics.
- Reviewer intent: Make a local statement-vector name reveal that it denotes a collection rather than one statement.
- Desired quality: Local names that make statement-vector cardinality clear at their uses.
- Rationale: The reviewed local was a vector of statement pointers with a singular statement-like name, and the reviewer requested a plural rename that the author acknowledged. General naming guidance and the supplied mixed current-source names do not establish a wider pluralization rule, and the frozen context does not show the reported rename.
- Scope: Local statement-pointer vectors introduced or renamed in C++ IPA analysis files within the same plugin code family.
- Applies by paths: `hcc1/ipa-linked-list-mempool-opt.cc`, `hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `auto_vec`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Inspect the declaration and every use in the complete function to determine whether the local represents multiple peer statements or one semantic object.
  - Read the name at helper calls, insertions, and iterations; request a plural name only if the singular form can reasonably be read as one element.
  - For a rename, search the touched scope for stale uses and verify that the edited code still builds.
- Counterexamples:
  - Keep an established collective role name such as \`worklist\` or \`rhs\` when surrounding code already makes its collection meaning clear.
  - Do not apply this lesson to a single statement pointer or to a container used deliberately as one aggregate object.
- Taste dimensions: `local_consistency`, `cardinality_clarity`
- Source intents: `hgcc-plugin:63925:f9982943_12bb5c3f`
- Related cards: `HG-EXP-04FE09083361186F`, `HG-EXP-5C15DF81813050A5`, `HG-EXP-CF8E36D01425BDC7`, `HG-EXP-F859C68301A8572B`

## `HG-EXP-E86BD32BC8E18A1B` - Collapse identical copyright range endpoints to one year

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-priority metadata-format nit; never collapse distinct ranges or rewrite protected third-party text.`.
- Judgment: Render a copyright span as one year when its two endpoints are identical; retain range notation when the endpoints genuinely differ.
- Reviewer intent: Keep legal metadata precise and conventional without altering genuine multi-year coverage.
- Desired quality: Copyright notices whose year notation represents their actual endpoints without redundant range syntax.
- Rationale: An identical-endpoint range looks mechanically generated or erroneous and weakens metadata precision, while collapsing a genuine multi-year range would misrepresent the notice.
- Scope: Copyright notices in hand-maintained plugin headers whose encoded range endpoints are the same year; excludes genuine multi-year ranges, verbatim third-party notices, and generated files.
- Applies by paths: `plugin/hcc1/**/*.h`, `plugin/hcc1/ipa-alias-walker.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `Copyright`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Parse the notice's year field and confirm that both range endpoints are numerically identical before editing it.
  - Replace only the redundant range with its single endpoint, leaving attribution and license wording unchanged.
  - Compare the result with the applicable local notice template.
  - Recheck every other edited notice and preserve ranges whose endpoints differ.
- Counterexamples:
  - A notice covering distinct start and end years.
  - Third-party or vendored text that must be preserved verbatim even if its notation differs from local style.
  - A generated notice whose format must be corrected in the generator rather than the generated header.
- Taste dimensions: `local_consistency`, `metadata_precision`
- Source intents: `hgcc:60121:f61dafdd_8625b265`
- Related cards: `HG-EXP-0BB5776EC85853A6`, `HG-EXP-32FDD1183EBA533D`, `HG-EXP-6B713429C60A2AC2`, `HG-EXP-AA5E0561FBBC3117`

## `HG-EXP-E8A708E609F8EEB2` - Treat a validated PHI result as its SSA definition

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required cleanup`.
- Judgment: Once a statement has been validated as a GIMPLE PHI, do not add an \`SSA_NAME\` type test solely around its result accessor; retain the validation that the statement is a PHI and then use its result as the SSA definition it produces.
- Reviewer intent: Remove branches for result shapes excluded by the validated GIMPLE PHI contract.
- Desired quality: IR-aware code whose branches represent possible states.
- Rationale: A redundant result-type test suggests valid PHIs can produce an unsupported result shape and obscures the checks that matter. The authoritative SSA excerpt describes PHI results as SSA versions, while the supplied current-source excerpt only confirms that \`GIMPLE_PHI\` is a distinct statement kind and does not independently establish the result invariant; the card therefore remains narrow and limited.
- Scope: Helpers consuming the result of an already validated GIMPLE PHI in tree-SSA loop manipulation; not arbitrary PHI operands or malformed IR.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-loop-manip.cc`
- Applies by languages: `c++`
- Applies by ir: `PHI`, `SSA`
- Applies by keywords: `GIMPLE_PHI`, `PHI_RESULT`, `SSA_NAME`, `gimple_phi_result`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the result accessor back to a validated \`gphi\` or \`GIMPLE_PHI\` check.
  - Find any immediate \`SSA_NAME\` rejection applied only to that result and remove it without weakening validation of the statement itself.
  - Run SSA verification and tests containing PHIs with multiple incoming edges.
- Counterexamples:
  - A PHI argument or arbitrary tree operand is not covered and may require its own kind check.
  - Casting an unvalidated GIMPLE statement to a PHI still requires a statement-kind guard.
- Taste dimensions: `explicit_invariants`, `signal_to_noise`
- Source intents: `hgcc:62594:032c4940_b38da7b7`
- Related cards: `HG-EXP-144DDFD4B2B3D726`, `HG-EXP-7D06CA33724397A4`, `HG-EXP-8C70DE425BEC72C0`, `HG-EXP-900FFED397435D63`, `HG-EXP-B3E68FD6E296CC47`

## `HG-EXP-E8FC01A7A0160269` - Align Post-Block Statements with Their Actual Scope

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Tentative minor formatting nit.`.
- Judgment: A statement following a switch's closing brace should use the indentation of the enclosing block, not the indentation of the switch body.
- Reviewer intent: Make visual nesting agree with lexical block structure so readers can identify fallback control flow without reconstructing it from braces.
- Desired quality: GNU-style indentation that accurately communicates the scope of statements following an inner control block.
- Rationale: Incorrect indentation can make a fallback statement appear nested inside a switch even though C++ semantics place it outside, increasing review and maintenance errors. Authoritative style evidence requires GNU two-space indentation and consistency with surrounding code. The supplied no-exact-hit record cannot establish the current state of the plugin source.
- Scope: C++ plugin edits that add a fallback statement immediately after a switch or another closed inner block.
- Applies by paths: `plugin/**/*.cc`, `plugin/hccx/fast-optimize.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `checkcode`
- Applies by change_kinds: `implementation`
- Checks:
  - For every statement added after a closing brace, trace that brace to its matching opener and determine the statement's lexical nesting depth.
  - Compare the statement's leading whitespace with existing sibling statements at the same brace depth and require the same indentation.
  - Count indentation by GNU two-space levels unless the unchanged surrounding code establishes a narrower local exception.
  - Review the hunk with whitespace visible and confirm that the indentation does not visually imply membership in the closed block.
- Counterexamples:
  - A return genuinely inside a switch case or another inner block should retain the deeper indentation.
  - A continuation line aligned under an expression is not a sibling statement and follows continuation formatting instead.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:59959:76485eb7_1715193e`

## `HG-EXP-EA728D91E3A99DD6` - Remove Result Locals Only When They Carry No Independent Meaning

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor cleanup suggestion; reject only rewrites that add needless state or skip required cleanup.`.
- Judgment: Prefer returning a boolean condition directly after mandatory cleanup when a local merely carries that condition from one branch and has no independent meaning; retain the local when it merges paths or is needed to defer return until cleanup completes.
- Reviewer intent: Remove bookkeeping that carries no independent meaning, but only after proving cleanup and exit semantics remain intact.
- Desired quality: Minimal local state and direct boolean control flow without skipped cleanup or changed behavior.
- Rationale: A one-purpose result local can obscure the actual success condition, while an over-aggressive rewrite can bypass required restoration. No exact current upstream API hit was found, so this is a narrow cleanup preference rather than a current-source rule.
- Scope: One-use boolean result locals in IPA routines with cleanup or state restoration after result computation; excludes accumulators that merge multiple paths.
- Applies by paths: `gcc/ipa-branch-hoist.cc`, `gcc/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `SSA`
- Applies by keywords: `bool`, `return`
- Applies by change_kinds: `implementation`
- Checks:
  - Count the local's assignments and uses and determine whether it carries one condition or combines several control-flow outcomes.
  - Identify cleanup or restoration between the result computation and final return.
  - Construct the simplified control flow and verify that cleanup still executes before the return on every path.
  - Compare the pre-change and proposed return values for success, failure, and early-exit paths.
- Counterexamples:
  - A result variable that merges several branches, is modified repeatedly, or communicates independent state should not be removed merely because it is returned once.
  - If the local is needed to defer return until required restoration completes, replacing it with an immediate return is unsupported.
- Taste dimensions: `minimal_local_state`, `control_flow_clarity`
- Source intents: `hgcc:61737:c495f5eb_9edecfe6`
- Related cards: `HG-EXP-3161A61F99DED628`, `HG-EXP-42BDACA408EE9BCC`, `HG-EXP-6800BE87E9144554`, `HG-EXP-993A34DFE5D391E7`, `HG-EXP-BF475E3A3ECC7B3B`

## `HG-EXP-EAA8F8574D726D5E` - State the invariants of non-obvious pass collections

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `Make a direct documentation request; elevate it to a correctness concern when consumers rely on an unstated positional invariant.`.
- Judgment: Document a non-obvious pass-state collection at its declaration with the meaning of each element, its ordering and lifetime, and any positional relationship to parallel collections; the comment should add an invariant rather than restate the type or name.
- Reviewer intent: Expose the semantic contents and positional relationships of pass-state collections so producers and consumers cannot silently disagree.
- Desired quality: Generic collection types are paired with clear element, ordering, ownership, lifetime, and cross-collection invariants.
- Rationale: Types such as tree and tree_code do not reveal what their entries represent or whether equal indexes across collections describe the same loop state. An unstated positional invariant can lead later code to append, erase, or consume entries inconsistently.
- Scope: New pass-local collections in IPA loop code where generic element types or parallel indexing hide semantic meaning.
- Applies by paths: `plugin/hcc1/**/*.cc`, `plugin/hcc1/ipa-heap-array-elimination.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `LOOP`
- Applies by keywords: `tree_code`
- Applies by change_kinds: `implementation`
- Checks:
  - For each new collection, trace all producers and consumers and record the element meaning, index unit, order, ownership, and lifetime.
  - When collections share indexes, inspect every append, erase, clear, and resize path for lockstep updates; add or verify size and index assertions where a mismatch would associate the wrong data.
  - Confirm that the declaration comment states the recovered invariant instead of merely repeating the element type or variable name.
  - Run focused pass tests that exercise empty, single-entry, and multiple-entry state when those shapes are reachable.
- Counterexamples:
  - A collection whose concrete element type and descriptive name already make its contents and ownership unambiguous does not need a restating comment.
  - Using a keyed record or structure that encodes formerly parallel values together can make a separate positional-invariant comment redundant.
- Taste dimensions: `explicit_invariants`, `local_consistency`, `ownership_clarity`
- Source intents: `hgcc:59997:27e4adea_af820998`
- Related cards: `HG-EXP-3B1A309760EC160A`, `HG-EXP-4D4476CD03A76525`, `HG-EXP-72C495D9B15D3256`, `HG-EXP-A533E263EFC407B9`, `HG-EXP-C399A7A44AE36B9F`

## `HG-EXP-ED04EDEE4879873E` - Document Non-Obvious Analysis Helper Contracts

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory maintainability convention; request a useful contract comment where inference cost is material, but do not require redundant prose.`.
- Judgment: Give a new or materially changed analysis helper a concise function-level comment when its preconditions, return meaning, or analysis boundary are not evident from its signature, and apply that standard consistently within the edited helper group.
- Reviewer intent: Keep analysis helpers navigable by documenting non-obvious contracts consistently while avoiding comments that merely restate code.
- Desired quality: Consistent, concise documentation of analysis preconditions and return semantics.
- Rationale: Small analysis helpers can encode assumptions that otherwise require reconstructing their bodies and callers. A useful contract comment reduces that cost and discourages misuse, whereas a syntactic paraphrase adds maintenance burden. The frozen upstream snapshot has no exact helper hit, and the available authoritative material supplies only general review and coding guidance, so this is not evidence for a repository-wide requirement.
- Scope: New or materially changed C++ analysis helpers in loop-pass implementation files, especially helpers with hidden preconditions or non-obvious Boolean results.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-group-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `check_op_def_form`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Enumerate the new and materially changed helpers in the diff and identify which have non-obvious inputs, preconditions, return meanings, or failure cases.
  - For each such helper, verify that the immediately associated comment states the semantic contract rather than repeating control flow or the function name.
  - Compare documentation coverage across the edited helper group and justify any similar helper left undocumented.
- Counterexamples:
  - A trivial accessor or forwarding wrapper has a signature and established name that fully expose its behavior and constraints.
  - An existing group-level comment already states the shared contract precisely and each helper's deviation is evident locally.
  - A proposed comment would only translate the function body into prose and would become a second source of truth.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:59470:802bb9a9_0d8fc416`
- Related cards: `HG-EXP-3180F36FECA1171B`, `HG-EXP-656F5561C16BF144`, `HG-EXP-6A1735D9F146340B`, `HG-EXP-973B88EF9F68EF4F`, `HG-EXP-AE6F912F62C09D44`

## `HG-EXP-ED4AA72BFE238990` - Name numeric access-mode states

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `optional readability nit`.
- Judgment: When a numeric \`mode\` field represents a closed set of access states, use named constants or a type-safe enum so assignments and comparisons reveal the state semantics.
- Reviewer intent: Make read, write, and combined access states self-documenting at every assignment and comparison.
- Desired quality: Readable, maintainable state logic whose values expose their semantics and valid combinations.
- Rationale: Repeated raw values force readers to decode state meanings and make accidental substitution harder to spot. The current-source search found no exact API hit, so it supplies no evidence that this representation still exists; the judgment applies only while the numeric state field remains in the design.
- Scope: Loop-analysis code that encodes a closed read/write access-state set in a numeric mode field.
- Applies by paths: `hcc1/tree-loop-type-promotion.cc`, `hcc1/tree-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `mode`
- Applies by change_kinds: `implementation`
- Checks:
  - Search every read, write, comparison, and combination of the mode field and enumerate all reachable numeric values.
  - Verify that named constants or an enum cover read, write, and combined states without changing bitwise or equality semantics.
  - Build and run cases for each state and enable compiler warnings that detect incomplete enum handling when applicable.
  - Confirm that a concurrent redesign has not removed the field; if it has, drop the naming request instead of adding obsolete constants.
- Counterexamples:
  - The mode field has been removed, so introducing names for its former values adds dead abstraction.
  - A type-safe representation already names every state.
  - The number is an arithmetic quantity rather than an encoded state, even if its value happens to be one, two, or three.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63331:7a1ac137_5d54d665`
- Related cards: `HG-EXP-3B1A309760EC160A`, `HG-EXP-5B42D84FB0D0E65C`, `HG-EXP-CA6EC8BD5D3A3934`

## `HG-EXP-EE70F1F92250F792` - Make alternate MEM_REF branch labels explanatory

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Nonblocking readability suggestion in the supplied thread; assess comment detail independently of the separately discussed delimiter preference and do not treat it as a correctness rule.`.
- Judgment: When newly added one-line comments label alternate \`MEM_REF\` construction branches only by operation, ask for enough detail to connect each label to the adjacent condition or branch distinction.
- Reviewer intent: Ask that terse comments on both alternate \`MEM_REF\` construction paths contain more detail, independently of the separate delimiter preference.
- Desired quality: Short branch comments that convey the selection criterion or semantic distinction rather than only naming an operation.
- Rationale: The supplied diff adds two terse labels around a type-compatibility branch and a field-offset construction path, and the review asks for more detail on both. The reply addresses delimiter choice only, so the source does not establish that semantic detail was added or that either concern outranks the other. The current-source hit confirms only that \`MEM_REF\` occurs in conditional code, not the plugin branch meaning or comment convention.
- Scope: New one-line comments adjacent to alternate \`MEM_REF\` construction branches in plugin IPA C++ transformations.
- Applies by paths: `plugin/hcc1/ipa-*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `MEM_REF`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Locate newly added one-line comments beside alternate \`MEM_REF\` construction branches.
  - Compare each comment with the adjacent predicate and branch body, and determine whether it records a selection criterion or distinction beyond merely naming the operation.
  - If more detail is requested, derive it from the actual condition and body and verify that it accurately distinguishes both paths.
  - Inspect content changes separately from delimiter changes; do not infer that a reply about one concern resolves the other.
- Counterexamples:
  - A one-line comment already states the condition or invariant selecting the branch, so this semantic-detail concern is satisfied.
  - The condition and action are sufficiently self-explanatory and no explanatory comment is added; this lesson does not require a new comment.
  - A disagreement only about \`//\` versus block delimiters is a separate style judgment and does not establish whether the comment is detailed enough.
- Taste dimensions: `semantic_clarity`, `comment_explanatory_value`
- Source intents: `hgcc:59977:3edf892c_ae17c73f`
- Related cards: `HG-EXP-00C683F597466A05`, `HG-EXP-72C495D9B15D3256`, `HG-EXP-8F2D3BA376912D46`, `HG-EXP-CC86B53A45383373`, `HG-EXP-CFEC35269DD53A92`, `HG-EXP-F0EE0F391EA5094B`, `HG-EXP-F303A0DECB7E784A`

## `HG-EXP-EED5223433D3E7E5` - Keep single-loop iterators inside the loop

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory local style preference, not a behavioral requirement or universal auto rule.`.
- Judgment: Prefer declaring an iterator in the initializer of the only loop that uses it; use inferred typing when the initializer makes the type unambiguous and surrounding conventions support it.
- Reviewer intent: Declare an iterator in the initializer of its only loop and infer its type when that improves locality without hiding useful information.
- Desired quality: Concise iterator code whose declaration, lifetime, and owning traversal are visible together.
- Rationale: Narrow scope prevents iterator state from surviving beyond its traversal and removes redundant type spelling. Current source confirms loop-local gsi_start_phis declarations but also contains explicit iterator types and wider declarations, so it does not establish a GCC-wide requirement to use auto.
- Scope: Single-loop PHI traversals in tree-SSA implementation code where the iterator has no lifetime outside that traversal.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-tensor-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `PHI`, `SSA`
- Applies by keywords: `gsi_start_phis`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the iterator declaration and enumerate all uses; confirm they are confined to one loop.
  - Move the declaration into the for-loop initializer in a review sketch and verify that no use, post-loop state, or control-flow edge requires the iterator afterward.
  - Confirm the initializer determines one unambiguous type and compare the proposed spelling with nearby traversal code.
  - Compile the affected translation unit to detect deduction, overload, or scope errors.
- Counterexamples:
  - The iterator is initialized once and deliberately reused across multiple loops or control-flow regions.
  - Post-loop logic inspects the iterator's final state.
  - An explicit type communicates a material distinction that deduction would obscure, or surrounding code consistently requires that spelling.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:59832:40fb97d6_ae52b796`
- Related cards: `HG-EXP-846A3D170020679B`

## `HG-EXP-EFA01D52F9F4B7CA` - Document Semantic Call-Count Eligibility Limits

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required_documentation`.
- Judgment: Document a numeric eligibility threshold when it encodes a semantic support boundary, stating the underlying assumption and why cases beyond the threshold are rejected.
- Reviewer intent: Make a count-based optimization filter reveal the supported-call assumption that the threshold protects.
- Desired quality: Explicit, maintainable documentation of an optimization's eligibility boundary.
- Rationale: Without an explanation, a bare count comparison can look like incidental bookkeeping, inviting accidental relaxation or confusion about missed optimizations. The current-source search found no exact hit and therefore proves neither presence nor absence of the historical pattern; call-graph evidence supplies context but does not establish this particular at-most-one-call boundary.
- Scope: C++ plugin optimization filters where a counter threshold rejects candidates participating in multiple relevant calls.
- Applies by paths: `plugin/hcc1/*.cc`, `plugin/hcc1/tree-reference-argument-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `it.second`
- Applies by change_kinds: `documentation`
- Checks:
  - Trace every increment of the relevant candidate counter and identify exactly which calls contribute to it.
  - Evaluate the eligibility predicate for zero, one, and multiple relevant calls, then verify that the comment states the supported multiplicity and why the first unsupported case is rejected.
  - Confirm that a documentation-only change leaves the threshold and optimization behavior unchanged.
  - If the threshold is changed, require tests or other evidence for both the newly supported case and the first still-unsupported case.
- Counterexamples:
  - An ordinary arithmetic comparison that does not encode a domain support boundary does not require a comment explaining the literal.
  - A well-named predicate or constant may already express the supported multiplicity clearly enough that an additional comment would only restate it.
- Taste dimensions: `explicit_invariants`, `eligibility_boundary`, `optimization_maintainability`
- Source intents: `hgcc:59504:a7cde027_d4661f37`
- Related cards: `HG-EXP-27EA0233EA820886`, `HG-EXP-351AA9E4C1CD1A1E`, `HG-EXP-4D816F3ECFDCE1FC`

## `HG-EXP-F0EE0F391EA5094B` - Keep numbered stage comments internally coherent

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `nit: non-blocking documentation-consistency issue`.
- Judgment: Numbered stage comments should form a coherent sequence that matches actual processing; if no stable staged design exists, remove the numbering consistently rather than preserving gaps or inventing artificial stages.
- Reviewer intent: Prevent explanatory comments from implying missing logic or a staged design that the implementation does not actually have.
- Desired quality: Accurate, internally consistent processing annotations that reflect the function's real organization.
- Rationale: A gap or duplicate in a numbered sequence can make readers suspect omitted logic or misunderstand dependencies between blocks. Inventing a label merely to close a gap is equally misleading. Frozen upstream verification found no exact counterpart, so this is a case-local documentation smell rather than a current GCC-wide convention.
- Scope: C++ plugin-pass functions that explicitly number adjacent processing stages in comments.
- Applies by paths: `plugin/hcc1/ipa-lu-data-layout.cc`, `plugin/hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `Phase`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Within each changed function, collect all numbered stage comments and extract their numbers in source order.
  - Compare the labels with the actual processing blocks and verify that every number denotes a real, stable stage.
  - Resolve gaps, duplicates, or reversals by documenting a genuine missing stage, renumbering the whole sequence, or removing numbering consistently.
  - Rescan the complete function after the edit to ensure that no stale numbered label remains.
- Counterexamples:
  - Ordinary unnumbered comments that describe adjacent code without claiming a complete sequence.
  - Nonconsecutive identifiers imposed by an external protocol or design document, where the omitted identifiers and cross-reference are explicitly explained.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:60135:fee40ddb_bed76f8a`
- Related cards: `HG-EXP-2B8A2C45FDED93FF`, `HG-EXP-6A1735D9F146340B`, `HG-EXP-EE70F1F92250F792`

## `HG-EXP-F1751DA767C9A369` - Keep loop-nest eligibility filters explicit

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `advisory_preference`.
- Judgment: After traversal identifies candidate loops, encode required nesting depth and sibling constraints as explicit filters rather than relying on incidental recursion shape.
- Reviewer intent: Expose the structural assumptions that make a loop nest eligible instead of burying them in traversal mechanics.
- Desired quality: Auditable candidate selection that names required nesting depth and sibling exclusions.
- Rationale: Separating traversal from eligibility makes accepted and rejected loop shapes visible and testable. No exact current-source API hit verifies the historical implementation, so the lesson is limited to the evidenced innermost-nest selection shape.
- Scope: Innermost-loop candidate selection that requires a minimum nesting depth and excludes relevant sibling branches.
- Applies by paths: `hcc1/tree-small-loop-precunroll.cc`, `**/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `loop`
- Applies by change_kinds: `implementation`
- Checks:
  - Write down the accepted loop-tree shape, including minimum depth, whether deeper nests are allowed, and which levels may have siblings.
  - Inspect the selection predicate and verify that each structural requirement has a direct check independent of traversal order.
  - Test a depth-one loop, an eligible nested loop, a deeper nest, and sibling-bearing nests at each relevant level.
  - Compare the selected candidate set before and after refactoring to detect omissions or newly accepted shapes.
- Counterexamples:
  - The analysis intentionally accepts sibling branches or non-innermost loops.
  - The traversal API itself guarantees a property under a documented contract, making an identical local check redundant.
- Taste dimensions: `explicit_invariants`, `focused_patches`
- Source intents: `hgcc-plugin:63219:2f133cca_47c32ba9`
- Related cards: `HG-EXP-0D114CF31F562CB5`, `HG-EXP-2B792CC3B2C08895`, `HG-EXP-9EBDA88C10663333`, `HG-EXP-BB7C977DF73722C0`, `HG-EXP-F3891B80CB4004C8`, `HG-EXP-FB833211492850AC`

## `HG-EXP-F28A41A3454A0DA0` - Qualify ambiguous positional IR locals

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory naming-consistency request; raise only when concrete local ambiguity is visible.`.
- Judgment: In a scope that manipulates several kinds of GIMPLE objects, qualify a positional local name with its object role when the unqualified name makes later checks, casts, or uses ambiguous.
- Reviewer intent: Keep dense IR-manipulation code readable by making a positional local reveal the kind of compiler object it denotes.
- Desired quality: Role-bearing local names that communicate both position and IR-object kind without redundant decoration.
- Rationale: Dense matcher code can contain blocks, statements, PHIs, operands, and conditions simultaneously, so a bare positional name makes readers repeatedly recover its type. Frozen-source hits show last_stmt used for statement-valued locals elsewhere, but those unrelated examples do not establish a universal suffix rule.
- Scope: Positional locals in dense GIMPLE or loop-matching functions where multiple IR-object kinds coexist; this is not a blanket suffix rule.
- Applies by paths: `plugin/hcc1/tree-loop-distribute-math-patterns.cc`, `plugin/hcc1/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `gimple`, `gcond`
- Applies by change_kinds: `rename`, `implementation`
- Checks:
  - Inspect each added or renamed positional local and list the distinct IR-object kinds visible in the surrounding function; flag an unqualified name only when competing kinds make its role ambiguous.
  - Compare the declaration and later null checks, casts, and operand uses with analogous locals in the same function; verify the proposed name exposes the object role without duplicating already-obvious type information.
  - Re-scan all references after a rename to ensure the role-bearing name is used consistently and no shadowed or similarly named local remains.
- Counterexamples:
  - A short scope containing only one homogeneous statement sequence can make a local named last unambiguous.
  - A role suffix is redundant when the object kind is already explicit in the base name and every use is adjacent to the declaration.
- Taste dimensions: `semantic_naming`, `local_consistency`, `review_proportionality`
- Source intents: `hgcc:60584:c4027554_f174e209`
- Related cards: `HG-EXP-39FFC08AF0FA2122`, `HG-EXP-50EC2E634B1A8913`, `HG-EXP-83CF83997A730476`, `HG-EXP-C529B61E080800C8`, `HG-EXP-F567F942EB8DE874`

## `HG-EXP-F303A0DECB7E784A` - Remove a redundant identical-arm ternary

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Direct local maintainability cleanup for the identical-arm ternary shape; not a project-wide rule for C or statement conditionals.`.
- Judgment: For the evidenced C++ expression shape, replace a ternary with its shared arm when both written arms are identical and evaluating the condition is not itself needed.
- Reviewer intent: Remove a local C++ ternary whose identical arms advertise a value-selection distinction that is absent from the expression.
- Desired quality: A direct expression rather than a redundant local conditional distinction.
- Rationale: The supplied code demonstrates one C++ ternary whose arms perform the same type query on the same operand. The resolved review supports that local simplification, but it does not establish a rule for C, statement-form conditionals, broad searches, generalized testing duties, or the safety purpose of unrelated guards.
- Scope: C++ ternary expressions in IPA implementation code whose two arms repeat the same type-query expression.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `MEM_REF`, `TREE_TYPE`
- Applies by change_kinds: `implementation`
- Checks:
  - In a changed C++ ternary around a type query, compare both arms as written and confirm that they use the same operation and operand.
  - Before proposing removal, determine whether evaluating the condition has an intentional effect independent of selecting an arm.
  - Verify that the proposed replacement is exactly the shared arm and leaves the surrounding expression unchanged.
- Counterexamples:
  - A ternary with merely similar arms is outside this lesson when its operands, operations, or conversions differ.
  - Replacing the ternary is unsupported when evaluating its condition is intentionally required.
  - Duplicate bodies in an if/else statement are a different patch shape and are not covered by this singleton evidence.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:63228:d3c69870_86b4effe`
- Related cards: `HG-EXP-EE70F1F92250F792`

## `HG-EXP-F36E6779AC3BCA09` - Keep operation words accurate in algorithm comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking editorial correction; escalate only when the wording materially misstates behavior.`.
- Judgment: Correct misspelled or incorrect operation words in comments that explain why a field-chain branch creates or omits a field.
- Reviewer intent: Protect readers from having to infer the operation described by a comment in a non-obvious control-flow branch.
- Desired quality: Readable, trustworthy comments that name field-construction operations precisely.
- Rationale: Algorithm comments guide maintenance around non-obvious branches; an incorrect operation word can obscure the explanation even when executable code is unchanged. The frozen upstream search found no exact API hit, so this is a narrow historical taste judgment rather than a claim about current GCC text.
- Scope: Comments in C++ IPA or plugin code that explain empty or newly constructed field-chain branches.
- Applies by paths: `hcc1/ipa-struct-reorg.cc`, `hcc1/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `newfields`, `create`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Compare every operation verb in an added or modified field-chain comment with the adjacent control flow.
  - Run a source-comment spell checker over the changed lines, then manually validate technical terms and identifiers.
  - Confirm that an editorial correction does not silently alter executable behavior.
- Counterexamples:
  - Do not rewrite a correctly spelled project identifier, quoted diagnostic, or API name merely because a general dictionary does not recognize it.
  - Do not infer a defect in field-chain behavior when the evidence concerns only comment wording.
- Taste dimensions: `documentation_precision`
- Source intents: `hgcc-plugin:63210:3d0a2ed4_fdfb6363`

## `HG-EXP-F3891B80CB4004C8` - Document mutation-sensitive snapshots at the work-list boundary

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Documentation requirement protecting a correctness-sensitive design choice; no algorithm change is implied when the snapshot is already correct.`.
- Judgment: When a pass snapshots its initial loop work set because later processing can mutate the loop forest, document that reason next to the snapshot or traversal boundary.
- Reviewer intent: Prevent maintainers from simplifying away a correctness-sensitive snapshot whose purpose is not apparent from its mechanics.
- Desired quality: A locally documented iteration invariant that remains understandable during later refactoring.
- Rationale: Snapshot-then-pop code can look needlessly indirect when its mutation-sensitive purpose is unstated, inviting a seemingly simpler live traversal that changes pass semantics. No exact current-source API hit verifies that this pattern remains upstream, so the documentation requirement applies only after the mutation reason is confirmed in the changed code.
- Scope: Nonobvious snapshot-based loop traversals where the snapshot protects an initial work set from mutations performed during processing.
- Applies by paths: `gcc/tree-loop-tile.cc`, `gcc/tree-loop*.cc`, `gcc/tree-ssa-loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `loop`, `pop`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Confirm by call-graph or data-flow inspection that processing can mutate the loop forest and that the snapshot preserves the intended initial population.
  - Check for a nearby comment that states both the possible mutation and why newly created loops are excluded from the current work set.
  - Verify that the comment describes the invariant rather than merely narrating collection and popping operations.
  - After refactoring the traversal, recheck that the comment and implementation still express the same work-set semantics.
- Counterexamples:
  - A read-only traversal over a stable loop forest does not need a warning about mutation that cannot occur.
  - A snapshot used solely for ordering or convenience needs documentation of that actual reason, not a mutation rationale copied from another pass.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:63074:402d8011_e31268f9`
- Related cards: `HG-EXP-03771F8EA515A7AB`, `HG-EXP-0D114CF31F562CB5`, `HG-EXP-ADACCEAB0453637D`, `HG-EXP-F1751DA767C9A369`

## `HG-EXP-F4BC2D874649DD75` - Keep branch-local temporaries in their owning branch

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `explicit maintainability nit, not a behavioral defect`.
- Judgment: Declare and initialize a temporary in the smallest switch arm or lexical block that contains all of its uses; widen its scope only when data must cross branches or survive the conditional.
- Reviewer intent: Expose a temporary's true ownership and prevent accidental coupling by colocating its declaration, initialization, and uses in the narrowest branch.
- Desired quality: Minimal variable scope and close coupling between a temporary's declaration, initialization, and use.
- Rationale: A broader declaration hides branch ownership, increases reading distance, and permits unrelated code added later to use or mutate the value accidentally.
- Scope: Plugin optimization code where a temporary is declared before a switch but initialized and consumed entirely within one arm.
- Applies by paths: `plugin/hcc1/tree-minloc-opt.cc`, `plugin/**/tree-*-opt.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `matched`
- Applies by change_kinds: `implementation`
- Checks:
  - Search the containing function for every read, write, address escape, and capture of the temporary and identify their smallest common lexical block.
  - When all uses belong to one switch arm, add an arm-local block if necessary and place initialization at the first valid use point.
  - Compile with the applicable warnings and run focused tests to verify that narrower scope does not introduce a jump-over-initialization error or remove a required cross-arm value.
- Counterexamples:
  - A value produced in several arms and consumed after the switch requires a scope enclosing those definitions and uses.
  - Moving a nontrivial object below case labels without adding a safe block can violate C++ initialization rules; narrower scope must remain structurally legal.
- Taste dimensions: `focused_patches`, `minimal_scope`
- Source intents: `hgcc:60893:48dd4ef9_9b99ee9b`
- Related cards: `HG-EXP-60A0E7296B0E6C79`, `HG-EXP-9416685EF660A76B`

## `HG-EXP-F567F942EB8DE874` - Explain Parallel Output Roles at the Interface

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory documentation nit; request clarification when the roles cannot be recovered reliably from the interface and nearby uses.`.
- Judgment: Document the semantic distinction between parallel same-typed output collections when the declaration and names alone do not reveal their different insertion or consumption roles.
- Reviewer intent: Make same-typed parallel outputs distinguishable by contract so callers and reviewers can audit their routing.
- Desired quality: Role-transparent helper interfaces whose parallel outputs reveal where and when their contents are consumed.
- Rationale: Several vectors or maps with compatible types can be wired incorrectly while still compiling. A concise role-level contract lets reviewers compare the promised regions with the implementation without narrating obvious mechanics.
- Scope: Loop-transformation helper interfaces with multiple same-typed outputs representing different CFG regions.
- Applies by paths: `plugin/hcc1/tree-loop-*.cc`, `plugin/hcc1/tree-loop-distribute-math-patterns.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `iv_exit_map`, `iv_exit_stmts`, `iv_preheader_map`, `iv_preheader_stmts`
- Applies by change_kinds: `documentation`, `implementation`, `interface`
- Checks:
  - Read the declaration, function comment, and all changed call sites and verify that a reviewer can identify the CFG role of every parallel output without inspecting unrelated code.
  - Compare the documented role of each output with the collection actually written by the helper.
  - Require comments to explain the semantic distinction and required placement, not merely restate parameter names or container types.
  - Check that any role-revealing names and the interface comment use the same terminology.
- Counterexamples:
  - A single output with an obvious role does not need a comment that repeats its type.
  - Parallel outputs with distinct strong types, unambiguous role-revealing names, and immediately evident uses may already communicate the contract without additional prose.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:60584:7d9a1aa1_a3f9ba70`
- Related cards: `HG-EXP-0DB507B7A41D7E47`, `HG-EXP-328C9C2388FD476F`, `HG-EXP-5AB44481B98A5F6D`, `HG-EXP-700FA0FD8CA386DD`, `HG-EXP-95169585C1ACF06C`, `HG-EXP-B6244CC0DA9FB380`, `HG-EXP-F28A41A3454A0DA0`

## `HG-EXP-F5DD770B7EDA2311` - Give meaningful IR operands semantic names

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Treat as a minor documentation correction and request it only when the implementation gives the operand a stable semantic role.`.
- Judgment: Name a pseudocode or IR-example operand for its semantic role when recognition depends on that role; use an anonymous placeholder only when the operand is genuinely irrelevant to the explanation.
- Reviewer intent: Make an IR-pattern example reveal the same operand role on which the recognizer depends.
- Desired quality: Self-explanatory IR documentation whose example values map directly to implemented data flow.
- Rationale: An opaque placeholder forces readers to reconstruct the operand's purpose from implementation details and weakens the comment as a specification of the accepted pattern. No exact upstream hit verifies this example, while the authoritative material supports careful reasoning about SSA value flow rather than a particular placeholder spelling.
- Scope: Pseudocode or IR-pattern comments adjacent to SSA recognizers where an operand has a stable role in matching or value flow.
- Applies by paths: `plugin/hcc1/ipa*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `xxx`, `base_ssa`
- Applies by change_kinds: `documentation`
- Checks:
  - Map each operand in the documented pattern to the recognizer input or SSA definition that consumes it.
  - Mark which operands affect matching or later value flow and replace opaque placeholders for those operands with role names.
  - Compare the revised example with the implementation's def-use traversal and verify that the same name denotes the same role throughout the comment.
- Counterexamples:
  - Keep a conventional anonymous placeholder when any value is accepted and its identity has no bearing on the pattern.
  - Do not assign a specific semantic name to an operand whose role intentionally varies across accepted forms, because that would overstate the recognizer's constraint.
- Taste dimensions: `semantic_documentation`
- Source intents: `hgcc:60493:be02aa26_37de5e70`
- Related cards: `HG-EXP-64647D419DCEE988`, `HG-EXP-C4EBD9CB7529F116`, `HG-EXP-C6C8EFD2E7BB49D8`, `HG-EXP-CFEC35269DD53A92`, `HG-EXP-D1B81708F4C50D89`

## `HG-EXP-F6110A1C92DE3C81` - Remove lookup temporaries with no semantic role

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory simplification when purity and single-use preconditions are demonstrated.`.
- Judgment: Prefer a side-effect-free lookup directly in an adjacent Boolean predicate when its result is used once only to test presence.
- Reviewer intent: Keep local state only when it conveys information beyond an adjacent existence test.
- Desired quality: Concise predicates whose visible dataflow matches the value's actual use.
- Rationale: A one-use local makes readers search for a later pointer role that does not exist and separates the lookup from the condition it answers. The verification set contains no exact current-source API hit, so this is a narrow clarity preference rather than evidence of a repository-wide lookup convention.
- Scope: Adjacent cleanup predicates in C++ loop-pass code where a map-like lookup result is stored locally, tested once for presence, and never otherwise consumed. No exact current-source match was returned for the historical lookup shape.
- Applies by paths: `gcc/*loop*.cc`, `gcc/tree-loop-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `find`
- Applies by change_kinds: `implementation`
- Checks:
  - Count every use of the temporary within the function and confirm that its sole use is a nullness or truth test in the immediately following predicate.
  - Inspect the lookup contract and confirm that inlining it preserves side effects, evaluation count, sequencing, lifetime, and iterator validity.
  - Confirm that neither the returned object nor the temporary's name communicates information used later in the condition or cleanup block.
  - Substitute the lookup expression into the predicate and compile the changed translation unit with the project's normal warning settings.
- Counterexamples:
  - Retain the local when the result is dereferenced, reused, expensive to recompute, or named to clarify a materially complex predicate.
  - Do not inline a lookup that mutates state, transfers ownership, changes lifetime, or would be evaluated more than once after substitution.
- Taste dimensions: `semantic_clarity`, `minimal_state`
- Source intents: `hgcc:63074:647fe2d5_cd46dc1c`
- Related cards: `HG-EXP-36E6FB88701188FD`, `HG-EXP-8199F1403650BF3B`, `HG-EXP-C73880507F15BCAC`

## `HG-EXP-F6370F528CFBB248` - Correct operation names in explanatory IR comments

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Request as a low-severity editorial correction without escalating it into an unsupported correctness finding.`.
- Judgment: When a comment introduces generated IR, its operation name should agree with the following statements; correct ordinary spelling errors without inferring that a comment typo alone proves a semantic IR defect.
- Reviewer intent: Keep explanatory comments trustworthy by making their operation names accurately describe the generated IR immediately below them.
- Desired quality: Accurate and polished comments around generated GIMPLE.
- Rationale: Even a one-character error interrupts reading and reduces confidence in comments meant to distinguish similar operations. Current-source verification found no exact field or API hit, so it cannot establish that the typo or surrounding code exists today.
- Scope: Comments immediately introducing generated GIMPLE field operations in plugin IPA implementation code.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `FIELD_VAL_LAYOUT_DEF_COUNT`
- Applies by change_kinds: `documentation`
- Checks:
  - Read the changed comment together with the generated statements it introduces and verify that the verb and object describe the actual operation.
  - Compare parallel comments around similar field operations to catch a misspelling that changes or obscures their distinction.
  - Run the project's available spelling check on changed comments, then manually review identifiers and compiler terminology that a dictionary may not recognize.
- Counterexamples:
  - The unusual spelling is an exact identifier, diagnostic fragment, or malformed-input fixture that must be quoted verbatim.
  - The comment is misspelled but the following GIMPLE is semantically correct; the typo alone does not justify changing the IR.
- Taste dimensions: `documentation_accuracy`, `polish`
- Source intents: `hgcc:60135:b17171c0_faf55f27`
- Related cards: `HG-EXP-2B8A2C45FDED93FF`, `HG-EXP-5B6B9A1060E152D8`, `HG-EXP-805D7564CA8DF847`

## `HG-EXP-F64C4B80835E246D` - Make path-sensitive success cases auditable

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory unless obscurity masks an unproven successful return; do not require the exact suggested layout when another form is equally auditable.`.
- Judgment: Prefer a conservative false default and explicit branches or comments when compact return logic hides distinct success proofs. An equally clear structure is acceptable if it exposes the same facts and truth table.
- Reviewer intent: Expose the distinct facts behind successful path-sensitive returns without treating one syntactic refactoring as mandatory.
- Desired quality: Maintainable predicate structure in which reviewers can identify why every successful return is safe.
- Rationale: Making proof cases visible reduces the chance that a later edit adds an unjustified success path. The value lies in auditability, not in a particular variable initialization or branch ordering.
- Scope: Maintainability of path-sensitive early-abort predicates with endpoint-dependent success proofs. Generic current-source end_bb matches do not demonstrate that the historical clarity refactor was applied.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-abortinsert.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `SSA`
- Applies by keywords: `end_bb`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Annotate each successful return with the dereference, redefinition, side-effect, and reachability facts it relies on.
  - Translate the implementation into a truth table and check that the code and comments cover the same rows.
  - Verify that a proposed clarity refactor preserves the predicate's truth table.
  - Check whether names and comments distinguish endpoint-reached and endpoint-unreached cases without requiring control-flow reconstruction by the reader.
- Counterexamples:
  - A short expression directly names both proof predicates and is clearer than an expanded branch tree.
  - Comments merely restate obvious syntax and add no invariant or decision-boundary information.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:62896:f807d6fe_4951f6ba`
- Related cards: `HG-EXP-106B57C8ACB3835B`, `HG-EXP-1949D1175B0C42F9`, `HG-EXP-48A3580D72C0E6E1`, `HG-EXP-8C7B0334E48556EF`

## `HG-EXP-F6B68A3DB73D6582` - Question legacy pass names after an apparent scope broadening

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Exploratory consistency question; the evidence does not establish that a rename is mandatory or identify a complete rename set.`.
- Judgment: When a pass change is presented as broadening its responsibility but nearby pass and file names retain a narrower identity, ask whether the responsibility truly changed and align the directly related names only if that broader boundary is established.
- Reviewer intent: Clarify whether related pass and file names should change when a patch presents the optimization under a broader concept.
- Desired quality: Pass and file terminology that accurately communicates the responsibility established by the implementation.
- Rationale: Within the supplied diff, a change described as generalized sits beside an entry comment, source filename, pass-data name, class name, and timevar that retain a narrower loop-specific identity. That visible mismatch supports a naming question, but neither the thread nor the no-exact-hit verification proves the pass's final responsibility or justifies an exhaustive subsystem rename.
- Scope: Vectorizer pass changes where a broader optimization identity is introduced while directly related pass declarations and source organization retain a narrower loop-specific identity.
- Applies by paths: `gcc/tree-vect-loop-multi-exit-condition.cc`, `gcc/tree-vect-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `multi_exit_loop_slp`, `meloopslp`, `TV_TREE_MELOOPSLP`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Compare the optimization identity stated by the patch with the nearby pass entry comment, source filename, pass-data name, class name, and timevar visible in the changed context.
  - Ask the author to establish whether the implemented responsibility now extends beyond the boundary named by the existing artifacts.
  - If a broader responsibility is established, review the directly related pass and file names shown or changed by the patch for consistency.
  - If the narrower boundary remains accurate, retain its terminology or revise the broader description instead of requiring a rename.
- Counterexamples:
  - A broader technique can be used only within the existing narrow pass boundary; in that case, the legacy name may remain precise.
  - An implementation-only refactor that does not change the pass's responsibility does not justify a pass or file rename.
- Taste dimensions: `local_consistency`, `discoverability`
- Source intents: `hgcc:60290:0989650b_798679d0`
- Related cards: `HG-EXP-4D6A2F882A4B16D9`, `HG-EXP-799A58107A6DD9DB`, `HG-EXP-B124AC09908CC679`

## `HG-EXP-F6BA674B8F441238` - Do not deduce a counter from a discarded initializer

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory readability correction unless the workaround masks a real conversion defect.`.
- Judgment: Do not initialize an auto-deduced loop counter from its bound and immediately overwrite it with the real start solely to acquire the bound's type; declare a deliberate compatible type or use decltype on the bound with the true initial value.
- Reviewer intent: Give a counted loop its true initial value while selecting a type deliberately compatible with the bound.
- Desired quality: Honest loop initialization, type-consistent comparison, and warning-free code without a dummy assignment.
- Rationale: A value discarded before use falsely suggests semantic importance and hides the loop's actual starting state. Frozen upstream excerpts show meaningful zero initialization and direct loop bounds involving num_nodes, but they do not contain the discarded-initializer pattern, so they do not establish a broader current convention.
- Scope: C++ counted loops whose bound is used only as a type-inference seed before the counter is reset to zero.
- Applies by paths: `hcc1/*.cc`, `hcc1/aremap-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `num_nodes`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the counter's definition and first use to determine whether its initializer is overwritten before any read.
  - Inspect the bound's declared type and choose a counter declaration that preserves its comparison domain while using the loop's real initial value.
  - Build with the repository's normal warnings and confirm that the revised comparison has no signedness or narrowing diagnostic.
  - Check whether the loop can instead use range iteration without a positional counter.
- Counterexamples:
  - Auto is appropriate when its initializer is the counter's genuine first value.
  - A dependent bound may justify decltype or another contract-derived type even when a concrete type would be shorter.
  - Range iteration is preferable when the body does not need a counter at all.
- Taste dimensions: `diagnostic_precision`, `honest_initialization`
- Source intents: `hgcc-plugin:63087:301efe27_dd357fd1`
- Related cards: `HG-EXP-1E8B4BCE24FA0709`, `HG-EXP-40B149200127D1B2`, `HG-EXP-65BAC7B9D6C2410A`, `HG-EXP-BADEB9A53B46DA0B`

## `HG-EXP-F859C68301A8572B` - Prefer element-oriented traversal when positions are irrelevant

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `Non-blocking maintainability recommendation; request the simplification only when semantic equivalence is directly demonstrated, and accept indexed or specialized traversal whenever its additional behavior is needed.`.
- Judgment: When a C++ loop visits every container entry and position has no semantic role, prefer element-oriented traversal, using range iteration or an established direct iterator such as FOR_EACH_EDGE; retain indexed or specialized traversal when position, stepping, ordering, mutation, or macro-provided semantics matter.
- Reviewer intent: Make traversal syntax express element processing directly and remove incidental positional state without changing ordering, element semantics, or specialized traversal behavior.
- Desired quality: Concise, readable traversal with narrowly scoped elements and no unnecessary index, count, or type-inference machinery.
- Rationale: Unused index and count state obscures value-only intent and introduces avoidable type coupling and bound maintenance. Current evidence shows that direct CFG traversal and explicit indexed or macro-based APIs coexist, so this is a conditional simplification rather than a claim that indexed loops or FOR_EACH_VEC_ELT are obsolete. Several no-exact-hit records further limit the judgment to the demonstrated patch shape.
- Scope: Full-container traversals in GCC-style plugin C++ implementation code, including vector and CFG edge collections, where every element is visited and the index has no independent semantic role.
- Applies by paths: `hcc1/*.cc`, `hcc1/ipa-branch-reorder.cc`, `hcc1/ipa-struct-reorg.cc`, `hcc1/tree-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `IPA`, `NONE`
- Applies by keywords: `EDGE_COUNT`, `EDGE_SUCC`, `FOR_EACH_EDGE`, `FOR_EACH_VEC_ELT`, `auto_vec`, `decltype`, `length`, `targets`, `types`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate every use of the loop index, count temporary, inferred type, and predeclared element variable in the loop body and following code; apply the simplification only when none carries positional, diagnostic, lookup, mutation, or control-flow meaning.
  - Confirm that the loop performs a complete forward traversal rather than reverse traversal, partial traversal, selective stepping, or traversal that intentionally observes container growth.
  - Verify that the container supports the proposed range or direct-iterator form and that element value, pointer or reference qualification, constness, copying, lifetime, and mutation behavior remain unchanged.
  - Check whether the loop erases, appends, reallocates, reorders, or otherwise structurally mutates the traversed container, and preserve any macro-specific filtering or mutation-safe traversal contract.
  - For CFG edge traversal, compare count-and-index access with FOR_EACH_EDGE and verify that edge order, iterator validity, and any correspondence with other data remain unchanged.
  - When removing a count temporary or decltype-based index, confirm that no exact dependent type, narrowing boundary, or range difference is required for correctness.
  - Remove declarations made unused by the conversion, compile the affected component with its warning configuration, and run the relevant analysis or CFG tests.
  - Compare traversal order, element coverage, and observable analysis results before and after the rewrite on a case containing multiple elements.
- Counterexamples:
  - Keep indexed traversal when the position selects a parallel container, appears in diagnostics, determines insertion or mutation position, or is retained for later logic.
  - Keep an explicit loop for reverse traversal, partial traversal, non-unit stepping, or traversal that intentionally responds to container growth.
  - Do not convert a traversal that erases, reallocates, or reorders entries unless the replacement preserves iterator validity and any specialized safe-iteration behavior.
  - Do not use a copying range variable when the original access mutates elements, preserves identity, or avoids a material copy.
  - Indexed CFG access remains appropriate when successor position, stable ordering, or pairing with another vector is part of the algorithm.
  - The presence of FOR_EACH_VEC_ELT is not independently a defect when its index or specialized traversal semantics are used.
- Taste dimensions: `direct_expression_of_intent`, `directness`, `explicit_invariants`, `idiomatic_api_use`, `incidental_complexity`, `incidental_state_minimization`, `local_consistency`, `readability`, `reuse_existing_abstractions`, `type_safety`
- Source intents: `hgcc-plugin:63087:3c67e197_ae0eff98`, `hgcc-plugin:63087:6a9e1fe8_1a65576c`, `hgcc-plugin:63087:a9131357_6cb779a9`, `hgcc-plugin:63087:f8a00093_ace1fca2`, `hgcc-plugin:63210:2b3293fb_dc2a1456`, `hgcc-plugin:63210:4bae553a_d61a4ec0`, `hgcc-plugin:63210:69b6c447_0d2e2331`, `hgcc-plugin:63210:d458f870_4a76f719`, `hgcc-plugin:63219:010857be_cd741dc3`, `hgcc-plugin:63228:83729cb9_583a6704`, `hgcc-plugin:63228:b21f7a0b_dcf57f53`
- Related cards: `HG-EXP-1E8B4BCE24FA0709`, `HG-EXP-2C092AA405A05275`, `HG-EXP-4F2C9F0DC174AB7A`, `HG-EXP-778EA28B58D5D003`, `HG-EXP-8E3507ED309C13D8`, `HG-EXP-9CE719FF1CCE6B52`, `HG-EXP-AF741C21FAE1336A`, `HG-EXP-E015F38F532253BA`, `HG-EXP-E79EE66D8DC311A2`

## `HG-EXP-F87E5EDCC1929A0A` - Use One Proven Conversion for Equivalent Constant Cases

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `recommended_after_equivalence_check`.
- Judgment: When an INTEGER_CST is reduced to its low eight bits for byte-fill semantics, use the same masking expression for zero and nonzero constants unless zero has distinct behavior.
- Reviewer intent: Remove a branch that gives zero no distinct semantics when the ordinary low-byte conversion already produces the required value.
- Desired quality: Direct constant-byte construction with no semantically redundant control flow.
- Rationale: Masking a constant to one byte ordinarily maps zero to zero, so a separate zero branch increases control flow without changing the intended value. The cited current-source hit establishes only current INTEGER_CST usage, not the behavior or suitability of the historical low-word accessor in this construction; type and value equivalence must therefore be demonstrated locally.
- Scope: Constant byte-fill construction in a GIMPLE memory specialization where the input is already known to be an integer constant.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `INTEGER_CST`, `TREE_INT_CST_LOW`, `memset`
- Applies by change_kinds: `implementation`
- Checks:
  - Evaluate the existing branch and the proposed uniform expression for zero, one, 255, and constants with bits above the low byte; compare both value and resulting tree type.
  - Verify that sign, width, overflow, and host-width behavior do not differ between the two constructions.
  - Run byte-fill tests for zero, nonzero, and truncated constants and compare the relevant GIMPLE dump or runtime oracle before and after simplification.
- Counterexamples:
  - Retain distinct handling when zero is a sentinel or selects behavior beyond ordinary byte truncation.
  - This simplification does not apply to nonconstant values without a separately proven conversion.
  - Do not combine branches when the uniform expression changes the constructed node's type, overflow flags, or target semantics.
- Taste dimensions: `minimal_control_flow`
- Source intents: `hgcc-plugin:63281:ee7a8fb7_1fcec672`
- Related cards: `HG-EXP-3B250996388AB216`, `HG-EXP-9C8F0E03C79979D7`, `HG-EXP-CE8D220644FF4459`

## `HG-EXP-FAFA9BF6B22B2760` - Remove Empty-Input Branches Already Expressed by Loop Fallthrough

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory simplification after exact behavioral equivalence is established.`.
- Judgment: Remove an explicit empty-input branch when the following range loop naturally executes zero iterations and reaches exactly the same common result, provided emptiness performs no distinct cleanup, state change, or observable behavior.
- Reviewer intent: Eliminate an empty-container special case when zero loop iterations already produce the identical result.
- Desired quality: Minimal control flow that states the success condition once without redundant branches.
- Rationale: A behaviorally redundant branch adds a maintenance point and can obscure that only a successful iteration produces the alternate result. The frozen upstream search found no exact helper, so this is a narrow simplification rather than a general rule against empty checks.
- Scope: Boolean tree-SSA helpers that scan a vector or range, return success from a matching iteration, and otherwise share a false tail result.
- Applies by paths: `gcc/tree-ssa-abortinsert.cc`, `gcc/tree-ssa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `empty`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the helper with an empty container and record range initialization, loop-body executions, state changes, cleanup, and the final return value.
  - Compare that trace with the explicit empty branch and remove it only if all observable results and state are identical.
  - Run focused cases for empty input, one non-matching element, and one matching element, checking both return values and side effects.
  - If the branch is claimed as a fast path, measure or document its purpose before treating it as redundant.
- Counterexamples:
  - Empty input may require a distinct result, cleanup action, diagnostic, or state transition.
  - A measured hot-path optimization or a guard protecting work outside normal iteration can justify an explicit empty check.
  - A branch that merely resembles loop fallthrough but avoids evaluating an effectful range expression is not redundant.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:62896:c8dd29ea_67fa20ce`
- Related cards: `HG-EXP-327F996E7D836190`, `HG-EXP-63425A95B143F32F`

## `HG-EXP-FB833211492850AC` - Fail early when an empty prerequisite makes success impossible

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `advisory_suggestion`.
- Judgment: Return failure early when an empty prerequisite collection makes every remaining success path impossible, but only after proving that skipped work has no required side effects or state updates.
- Reviewer intent: Expose decisive failure preconditions and avoid analysis work that cannot contribute to success.
- Desired quality: Efficient matching logic whose impossible cases are explicit and whose early exits preserve required effects.
- Rationale: Continuing to construct and scan dependent collections cannot produce a match when all success paths require membership in an empty prerequisite. An early exit makes that invariant visible and avoids needless work. The frozen upstream search found no exact API hit, so the rule remains a narrow heuristic conditioned on an explicit control- and data-flow proof.
- Scope: Loop-matching routines in which every successful continuation requires membership in a prerequisite collection.
- Applies by paths: `hcc1/tree-small-loop-precunroll.cc`, `**/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `outer_rvs`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every return-success path and verify that each requires membership in the prerequisite collection.
  - Inspect all skipped calls and iterations for mutation, caching, diagnostics, cleanup, or other required side effects.
  - Add focused tests for an empty prerequisite, a nonempty prerequisite with no match, and a successful match.
  - If performance motivates the change, instrument or otherwise confirm that the dependent collection and scan are skipped on the empty case.
- Counterexamples:
  - An empty collection means unconstrained matching or a wildcard rather than impossible success.
  - Later processing can succeed independently of membership or must update state even when no match is possible.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc-plugin:63219:3fcf7538_ee17816a`
- Related cards: `HG-EXP-5112FE2BC65037FE`, `HG-EXP-70855C311F516874`, `HG-EXP-F1751DA767C9A369`

## `HG-EXP-FC1067F9CA074FF4` - Replace truncated placeholders with the branch's local contract

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Direct maintainability request to complete the missing explanation, not a broad mandate to comment every branch.`.
- Judgment: A truncated placeholder preceding a non-obvious analysis branch should be replaced with a complete local contract that explains why the branch exists; do not add narration to self-explanatory statements.
- Reviewer intent: Preserve the reason for a non-obvious analysis branch so later maintainers do not collapse semantically distinct pointer-layer paths.
- Desired quality: Changed non-obvious control flow has a complete local explanation of its condition, data source, and invariant.
- Rationale: Without the missing rationale, a maintainer could incorrectly merge caller-propagated and type-derived pointer-layer paths. No exact upstream source hit or authoritative page verifies the plugin implementation or mandates particular wording, so the lesson is confined to the evidenced incomplete explanation.
- Scope: Changed pointer-layer initialization logic in plugin IPA analysis where a placeholder precedes a special dataflow path.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `TODO`, `set_init_node`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Search changed hunks for truncated sentences, placeholder-only comments, or TODO markers adjacent to non-obvious branches.
  - Trace the branch's inputs and outcomes, then verify that the replacement comment states why the caller-propagated and type-derived paths differ.
  - Compare the completed comment with every branch outcome and remove wording that merely restates syntax or promises unsupported behavior.
- Counterexamples:
  - A self-explanatory assignment does not need a comment merely because it is newly added.
  - A complete actionable TODO with a clear future task is not the same smell as a truncated placeholder hiding the current branch contract.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:64289:10f5f489_1b978261`
- Related cards: `HG-EXP-0536E42A85AE5841`, `HG-EXP-13A4108C6A697FFA`, `HG-EXP-32A0C566A3A5B58E`, `HG-EXP-4BFBB3BAF5363D7D`, `HG-EXP-6D49A16B1CACB073`, `HG-EXP-81E95C2B815FECDF`, `HG-EXP-864AB9C7FD5FEB17`

## `HG-EXP-FC806C9F5EDC56D4` - Keep stride comments coupled to the implemented formula

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor but explicit documentation-correctness correction; fix or remove a misleading comment before approval.`.
- Judgment: A comment beside address or offset arithmetic should describe the derived stride used by the code; it should not present a fixed multiplier unless the implementation guarantees that constant.
- Reviewer intent: Prevent an explanatory comment from substituting a fixed example for a type- or data-reference-derived stride.
- Desired quality: Comments describe the actual invariant and remain correct for every supported element stride.
- Rationale: A hard-coded example can be mistaken for the algorithm's invariant and mislead later changes or debugging when other element widths are supported. Removing a redundant comment is preferable to preserving a false formula.
- Scope: Comments adjacent to stride-derived loop address and offset calculations. It does not demand commentary for self-evident arithmetic. The frozen source search found no exact upstream API hit; the authoritative material supports derived loop-step terminology but does not verify the historical comment or its correction.
- Applies by paths: `**/*loop*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `step`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare every constant and named quantity in the changed comment with the operands and definitions in the adjacent offset calculation.
  - If the comment states a fixed stride, locate the dominating type restriction, assertion, or constant construction that guarantees it for every path.
  - Check at least two supported element widths or strides in the relevant dump or test input when the comment claims to describe generalized behavior.
  - Remove the comment if it merely restates syntax and cannot express the invariant more accurately.
- Counterexamples:
  - The code and its dominating type constraint genuinely guarantee an eight-byte element stride, so stating that constant is accurate.
  - The arithmetic is self-evident and has no non-obvious invariant, so omitting a comment is clearer than adding a parameterized paraphrase.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63331:682a3670_1868c066`
- Related cards: `HG-EXP-191E51B0B1BBF820`, `HG-EXP-CB920BC841D98AE2`, `HG-EXP-D444765110C09169`

## `HG-EXP-FE7DE6934037E90E` - Explain encoded machine-description attribute alternatives

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `direct requested improvement for semantic documentation`.
- Judgment: A newly introduced machine-description attribute whose alternatives encode operand roles, positions, or widths but lack an adjacent semantic explanation is a review smell; require the mapping before predicates depend on those alternatives.
- Reviewer intent: Make terse backend metadata understandable without requiring maintainers to reverse-engineer every predicate that consumes it.
- Desired quality: Machine-description attributes whose encoded alternatives have an adjacent, accurate semantic mapping.
- Rationale: Unexplained alternatives make future contributors infer meaning from scattered uses and increase the risk of selecting the wrong operand or width. Current-source hits for the same token are an unrelated local variable in another backend, not the reviewed attribute form, so they do not validate an upstream documentation convention.
- Scope: New non-obvious x86 machine-description attributes whose terse alternatives encode operand roles or widths and are consumed by scheduling predicates.
- Applies by paths: `gcc/config/i386/*.md`, `gcc/config/i386/chengdu.md`
- Applies by languages: `text`
- Applies by ir: `RTL`, `TARGET`
- Applies by keywords: `define_attr`, `op_reg`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Locate the attribute declaration and enumerate every allowed alternative.
  - Trace each alternative through the predicates and scheduling constructs that consume it, recording the operand role, position, register class, or width it represents.
  - Verify that a comment or compact mapping beside the declaration explains every non-obvious alternative before its first use.
  - Compare the explanation with actual consumers and reject labels whose documented meaning disagrees with their uses.
  - Build or regenerate the affected machine-description artifacts to ensure a documentation-only correction did not alter syntax.
- Counterexamples:
  - A standard attribute whose alternatives are already self-evident from established machine-description terminology does not need a duplicate explanation.
  - An authoritative explanation already adjacent to the declaration makes another comment redundant.
  - A comment that merely repeats terse alternative spellings without explaining their semantics does not resolve the smell.
- Taste dimensions: `ownership_clarity`
- Source intents: `hgcc:60130:0c9e74f1_f6810974`
- Related cards: `HG-EXP-25A9B58F46B14EB7`, `HG-EXP-45B475FC9F47DF31`, `HG-EXP-48DEB36D6F2BCD9E`, `HG-EXP-8AAF3DC0475749D7`

## `HG-EXP-FF7948E229ED3F25` - Explain non-obvious duplicate-driven candidate pruning

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-priority maintainability recommendation, not a demonstrated correctness blocker. The no-exact-hit record prevents asserting that current source still lacks the explanation.`.
- Judgment: When an analysis gathers candidates and later removes entries because duplicates violate eligibility, add a focused comment at the transition explaining the disqualification invariant.
- Reviewer intent: Make a pruning transition expose the invariant that duplicate observations disqualify an optimization candidate.
- Desired quality: Maintainable analysis code whose candidate-elimination rationale is apparent to future readers.
- Rationale: Without the reason for the second-stage erasure, correctness-preserving filtering can look like incidental cleanup and be removed or generalized incorrectly. No subsequent diff or exact current-source hit confirms the comment, so this remains a narrow maintainability judgment rather than a claim about current code.
- Scope: Plugin optimization analyses that populate a candidate map and later erase entries after duplicate assignments or clobbers are detected.
- Applies by paths: `plugin/hcc1/tree-reference-argument-promotion.cc`, `plugin/hcc1/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `erase`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace data flow from candidate insertion through duplicate detection to erasure and state the eligibility invariant in one sentence.
  - Verify that the adjacent comment explains why duplicates invalidate a candidate rather than narrating the loop syntax.
  - Inspect nearby names and helper boundaries; if they already make the invariant explicit, avoid adding a redundant comment.
- Counterexamples:
  - An erase operation immediately follows a plainly named duplicate-invalidates-candidate predicate, making the reason self-evident.
  - A comment merely repeats that the loop erases map entries without explaining the eligibility rule.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59504:0f4f5aea_e71f89be`
- Related cards: `HG-EXP-27EA0233EA820886`, `HG-EXP-351AA9E4C1CD1A1E`, `HG-EXP-4D816F3ECFDCE1FC`, `HG-EXP-CF7308752BA0FEB5`
