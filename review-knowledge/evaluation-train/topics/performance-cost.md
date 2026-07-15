# performance_cost

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-07F36DD07BF06687` - Trace displaced ownership on map replacement

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Correctness question requiring ownership evidence; blocking only when a replacement leak is demonstrated.`.
- Judgment: When a map value owns a raw pointer and insertion can replace an existing key, trace the displaced object to destruction or ownership transfer before concluding that replacement is safe.
- Reviewer intent: Prevent repeated-key insertion from making an owned allocation unreachable while avoiding a leak claim when the container or caller already reclaims it.
- Desired quality: Leak-free, auditable ownership across first insertion, replacement, teardown, and early-exit paths.
- Rationale: Allocating a new record before overwriting an owning raw pointer can leak the old record if no other owner or reclamation hook remains. The historical reply claimed reclamation, but the supplied window did not expose its mechanism. The frozen upstream record has no exact hit for the custom type, so it cannot resolve the ownership contract; the review checklist supports tracing ownership rather than presuming a defect.
- Scope: IPA plugin maps that store owning raw pointers to dynamically allocated analysis records and permit duplicate-key insertion.
- Applies by paths: `plugin/hcc1/ipa_ifcombine.cc`, `plugin/**/ipa_*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `array_def`, `put`, `new`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the map declaration and document whether its value type owns, borrows, or automatically manages the pointed-to object.
  - Inspect the insertion operation for both absent and existing keys, including whether it deletes, returns, transfers, or silently overwrites the displaced value.
  - Construct or identify a duplicate-key path and follow the old allocation through replacement, map teardown, successful completion, and early returns.
  - Report a leak only if replacement can occur and the displaced object has neither a remaining owner nor a reachable destruction path.
- Counterexamples:
  - The map stores non-owning pointers whose lifetime is managed by another object.
  - The value uses managed ownership that destroys the displaced object automatically.
  - The insertion API returns the displaced pointer and the caller visibly deletes or transfers it before it becomes unreachable.
  - Control flow proves that each key is inserted at most once.
- Taste dimensions: `ownership_clarity`, `explicit_invariants`
- Source intents: `hgcc:60493:03105aff_981149c5`
- Related cards: `HG-EXP-3A3AE97A71B0E34D`, `HG-EXP-7688B7AD80ADA1FD`, `HG-EXP-CCEF47B5B602A9BE`

## `HG-EXP-11297B5C49D1118E` - Bound incremental post-dominator walks at the prior layer

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Review-required performance and maintainability correction once the unchanged-predicate premise is proven.`.
- Judgment: When successive post-dominator searches use the same predicates and state, stop each later backward walk at the preceding post-dominator so it visits only the newly introduced region.
- Reviewer intent: Prevent a layered control-flow analysis from repeatedly traversing a region already validated under unchanged conditions.
- Desired quality: A bounded, nonredundant traversal whose visited region corresponds to the newly introduced post-dominator layer.
- Rationale: Revisiting an already validated region adds compiler work and obscures the incremental-layer invariant without changing the result. The frozen current-source match only shows a common true_bb identifier in other CFG code and does not corroborate this layered search, so the lesson remains limited to the evidenced traversal shape.
- Scope: Successive backward CFG searches over adjacent post-dominator layers with unchanged evaluation conditions.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-abortinsert.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `SSA`
- Applies by keywords: `true_bb`, `prev_post_bb`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare the predicates, analysis state, and inputs used by consecutive layers and prove that the previously visited region would be evaluated identically.
  - Record the basic blocks visited by two consecutive layers and verify that the later layer stops when it reaches the preceding post-dominator.
  - Test a first layer, a deeper layer, and a no-result case, comparing the analysis result before and after introducing the boundary.
  - Measure or count visited blocks to confirm that the change removes rescanning rather than merely moving it.
- Counterexamples:
  - A later layer uses different predicates or accumulated state that requires reevaluating the earlier region.
  - The analysis result depends on visiting every block in the complete region on every iteration.
  - The proposed boundary does not dominate or post-dominate the relevant paths under all supported CFG shapes.
- Taste dimensions: `explicit_invariants`, `evidence_for_cost_decisions`
- Source intents: `hgcc:62896:6bf3f168_94708ab7`
- Related cards: `HG-EXP-E0569FAF9A23DCB4`, `HG-EXP-E9D86AA5934BCE9C`, `HG-EXP-EC1EF5847495A6C2`

## `HG-EXP-114B913DBAFDF268` - Prefer Frontier Traversal for Fixed-Point SSA Discovery

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory performance recommendation. A one-pass, hard-bounded, or measured-immaterial scan may remain; when an unbounded rewrite is deferred, record a targeted performance TODO.`.
- Judgment: For a fixed-point SSA analysis that discovers new names over multiple rounds, treat a complete function rescan per round as a compile-time risk and prefer a worklist that follows the definitions or uses of newly discovered names; retain the scan only when it is independently bounded or measured to be immaterial.
- Reviewer intent: Bound compile-time amplification in transitive SSA discovery by directing work to newly reachable dependencies while preserving the original closure semantics.
- Desired quality: Analysis cost proportional to the relevant def-use graph rather than the product of function size and propagation depth.
- Rationale: Repeated whole-function scans multiply statement visits by discovery depth, whereas dependency-directed traversal confines work to the relevant frontier. A cheaper traversal is acceptable only if it preserves all closure edges and classifications. No exact current-source implementation was verified, so the judgment remains limited to this analysis shape.
- Scope: Transitive SSA closure or derived-name discovery in C++ IPA transformations where accepting a new SSA name can trigger another complete basic-block or statement scan. Excludes one-pass and independently bounded traversals.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `SSA`
- Applies by keywords: `SSA_NAME`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the fixed-point loop, count the complete basic-block or statement walks that can follow newly discovered SSA names, and express worst-case cost in terms of function size and propagation rounds.
  - Trace a dependency chain of depth d and determine whether the implementation revisits the whole function d times or enqueues only relevant reachable definitions or uses.
  - Verify that a frontier traversal includes every dependency class handled by the original scan, including applicable PHIs, abnormal edges, and cross-function cases.
  - Instrument or measure total statement visits on large functions and compare the repeated-scan and dependency-directed designs.
  - Compare closure membership before and after a frontier rewrite on long def-use chains and large functions using pass dumps, assertions, or equivalent checks.
  - If the rescan remains, obtain measurements or a hard bound supporting its cost and record a targeted performance TODO when deferral is accepted.
- Counterexamples:
  - A single whole-function scan with no discovery-driven repetition does not justify def-use worklist machinery.
  - A statically or independently bounded number of rounds with demonstrated negligible compile-time cost may be clearer than a more complex dependency tracker.
  - A frontier rewrite that omits relevant PHIs, edges, or cross-function dependencies is not justified merely because it is asymptotically cheaper.
- Taste dimensions: `evidence_for_cost_decisions`
- Source intents: `hgcc-plugin:63228:6bcb2eb2_b20dee63`, `hgcc-plugin:63228:e5d458cc_57de1747`
- Related cards: `HG-EXP-A8E95557B49E3B8A`, `HG-EXP-DB126CF58CC9A82B`, `HG-EXP-E19C45D8B8550372`, `HG-EXP-FE772FBE6879B0B5`

## `HG-EXP-11D2B50978E0BA7B` - Keep microarchitecture costs behind target selection

- Lifecycle: `active`; kind: `invariant`; generality: `subsystem`; enforcement: `required architecture-level correction`.
- Judgment: Resource masks, latencies, and weights that materially vary by microarchitecture belong in target-selected cost or tuning data; shared algorithms should consume the selected values rather than hard-code one processor family's model.
- Reviewer intent: Keep microarchitecture-dependent tuning data behind target selection instead of embedding one processor model in shared heuristic code.
- Desired quality: Correct, explainable, and extensible target-aware profitability modeling.
- Rationale: A shared literal suitable for one processor can misestimate throughput and reverse profitability decisions for another, while embedding such values in the algorithm makes target extension harder. Verified review guidance independently favors target hooks and cost models for heuristic data. Frozen source produced no exact API match, so this card does not assert how any current x86 cost fields are selected or initialized.
- Scope: X86 backend throughput and profitability heuristics shared by microarchitectures with materially different execution resources.
- Applies by paths: `gcc/config/i386/*.cc`, `gcc/config/i386/*.h`, `gcc/config/i386/i386-features.cc`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `ix86_cost`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - For each literal weight, latency, or port mask in shared heuristic code, identify whether it is an algorithmic invariant or a measured microarchitecture property.
  - Trace every supported target-selection route to the cost object consumed by the heuristic and verify that contrasting microarchitectures can select distinct values.
  - Audit initializers and defaults so every supported target receives a complete and dimensionally compatible value set.
  - Use a focused dump, model test, or decision-level regression to show that changing selected cost data affects the intended heuristic without changing unrelated targets.
- Counterexamples:
  - A literal derived from an ISA-wide encoding rule and invariant across all supported processors need not be moved into per-target tables merely because it appears in backend code.
  - Moving a value into a table without wiring target selection or initializing every target does not make the model target-aware.
- Taste dimensions: `evidence_for_cost_decisions`, `explicit_invariants`
- Source intents: `hgcc:62082:f2623927_7a69edb8`
- Related cards: `HG-EXP-30AD55DA16881510`, `HG-EXP-4D3E7AA85B1DC2B7`, `HG-EXP-4E099BC1381463C1`, `HG-EXP-675BA4DAF13D8D41`, `HG-EXP-6A126871B931B2E0`, `HG-EXP-CE4C34490321DAD6`

## `HG-EXP-13A4108C6A697FFA` - Record accepted repeated-scan debt concretely

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking fallback only after the performance work is explicitly accepted for deferral.`.
- Judgment: When a known repeated-scan cost is consciously deferred from an otherwise acceptable change, leave an adjacent, concrete TODO that names the costly behavior and the dependency-directed replacement.
- Reviewer intent: Keep an accepted out-of-scope traversal cost visible and actionable rather than allowing review resolution to erase it.
- Desired quality: Focused patches that preserve a precise trail for known compile-time debt.
- Rationale: A precise local deferral preserves the performance concern without forcing unrelated implementation work into the patch; an absent or vague note makes accepted debt easy to lose.
- Scope: Known repeated whole-function scans in iterative SSA discovery when the performance improvement is intentionally outside the accepted patch scope. The frozen upstream search found no exact API hit, so this card governs explicit deferral practice, not current upstream behavior.
- Applies by paths: `hcc1/ipa-struct-reorg.cc`, `hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`, `IPA`
- Applies by keywords: `TODO`
- Applies by change_kinds: `implementation`
- Checks:
  - Verify that the TODO is adjacent to the iterative scan it qualifies.
  - Confirm that the TODO identifies both the repeated whole-function traversal and the intended def-use or worklist replacement.
  - Check that review explicitly permits deferral; a blocking compile-time regression cannot be discharged by a TODO.
  - Remove or update the TODO if the patch already implements the dependency-directed traversal.
- Counterexamples:
  - Do not retain a performance TODO after the repeated scan has been removed.
  - Do not add debt commentary for a bounded scan whose cost has been shown negligible.
  - A TODO is not an acceptable substitute when the current change introduces a demonstrated blocking compile-time regression.
- Taste dimensions: `focused_patches`, `explicit_invariants`
- Source intents: `hgcc-plugin:63228:e5d458cc_57de1747`
- Related cards: `HG-EXP-0536E42A85AE5841`, `HG-EXP-D590E32DEC259CBD`, `HG-EXP-FC1067F9CA074FF4`

## `HG-EXP-14A1F013F78A1DCE` - Measure repeated overlapping analysis before adding reuse

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `exploratory performance question`.
- Judgment: When overlapping candidates repeatedly traverse the same blocks, measure the repeated work and consider reuse only with a cache key or skip proof that preserves every decision-relevant property of the candidate start.
- Reviewer intent: Look for avoidable repeated CFG analysis while requiring a semantic-equivalence proof before caching or skipping work.
- Desired quality: Lower compiler analysis cost without changing the candidate set, insertion points, or profitability decisions.
- Rationale: Repeated traversal can add compile-time cost, but overlap in visited blocks does not make two candidates equivalent when their starts, insertion points, or profitability inputs differ. The historical discussion quantified no compile-time cost and frozen verification found no exact current implementation, so this remains an exploratory review question rather than a mandate to add state.
- Scope: X86 label-alignment scans that repeatedly analyze overlapping CFG ranges from different candidate starts.
- Applies by paths: `gcc/config/i386/*.cc`, `gcc/config/i386/i386-features.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `TARGET`
- Applies by keywords: `current_bb`
- Applies by change_kinds: `implementation`
- Checks:
  - Instrument candidate starts, block visits, and analysis time on a workload with dense labels to determine whether repeated traversal is material.
  - Enumerate every decision input, including candidate start, insertion point, window boundary, target-cost state, and prior transformations; require a reuse key to distinguish any differing input.
  - Compare the original and proposed traversal on successful and failed candidates and verify identical candidates and decisions in each case.
  - Include an overlapping-window regression where reuse would be incorrect if keyed only by the blocks visited.
- Counterexamples:
  - Do not add memoization when the scan is demonstrably cheap and the cache would add comparable state, invalidation, or lookup cost.
  - Candidates that visit overlapping blocks but begin at different labels are not reusable results unless their decision inputs and effects are proven equivalent.
- Taste dimensions: `evidence_for_cost_decisions`, `explicit_invariants`
- Source intents: `hgcc:62082:f0a76176_bfbfa393`
- Related cards: `HG-EXP-35608B532E0E642A`, `HG-EXP-4A6B1FA5DAAFC719`, `HG-EXP-E10C499EC13065D1`

## `HG-EXP-17CDDB42C24FC45F` - Hoist Stable CFG Lookups Out of Inner Traversals

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `Advisory performance and readability cleanup; do not request hoisting until edge stability, common identity, lifetime validity, and repeated need are proven.`.
- Judgment: Compute a latch, preheader, or comparable CFG edge once outside an inner PHI or statement traversal only after proving that every relevant iteration needs the same edge and no operation before its final use can invalidate it.
- Reviewer intent: Expose and reuse traversal-invariant CFG facts so repeated PHI processing avoids identical queries without caching stale or candidate-dependent state.
- Desired quality: Economical and understandable loop-transformation code whose query placement makes structural invariants explicit.
- Rationale: Repeatedly querying an unchanged edge adds compiler work and hides a structural invariant. Hoisting becomes unsafe when the traversal mutates the CFG, selects edges from per-candidate state, or must observe an edge created by a preceding iteration. No exact current API match was verified, so this remains a narrow conditional heuristic.
- Scope: Inner PHI or statement traversals in loop transformations that repeatedly query an unchanged latch, preheader, or analogous CFG edge. Excludes traversals that mutate or invalidate the edge, choose it per candidate, or need it only conditionally.
- Applies by paths: `gcc/tree-ssa-loop*.cc`, `gcc/tree-ssa-loop-manip.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`, `PHI`, `SSA`
- Applies by keywords: `PHI`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify each edge query inside the inner traversal and verify that its arguments, loop identity, and required edge are unchanged across iterations.
  - Trace every iteration and confirm that candidate selection cannot change which latch, preheader, or analogous edge is required.
  - Inspect the traversal body and directly called helpers for edge redirection, splitting, removal, block creation or deletion, loop-structure mutation, and analysis invalidation.
  - Confirm that a cached edge remains valid from computation through final use and is never consumed after an invalidating transformation.
  - Verify that every relevant iteration needs the edge so unconditional precomputation does not add work for a rare branch.
  - Inspect the revised control flow to confirm that discovery occurs once, then run loop and SSA tests with checking enabled and compare dumps for stale-edge or argument-selection failures.
- Counterexamples:
  - The traversal splits, redirects, removes, or recreates the relevant edge, so a cached result can become stale.
  - Each iteration intentionally queries an edge created or changed by the preceding iteration.
  - The required edge is selected from per-candidate state and can differ between iterations.
  - Only a rare traversal branch needs the edge, and unconditional precomputation would add work without improving clarity.
- Taste dimensions: `avoid_redundant_work`, `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:62594:3485bf39_c215b809`, `hgcc:62594:cb0fb152_23e0f249`
- Related cards: `HG-EXP-1A55655AA48AF078`, `HG-EXP-8A01EA388C39C316`, `HG-EXP-AA7F3DA852D9FE09`, `HG-EXP-BE9D890A38E78955`, `HG-EXP-D6D6361026083061`, `HG-EXP-FE772FBE6879B0B5`

## `HG-EXP-189751C08CD32170` - Aggregate profitability when one transformation affects multiple loops

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `nonblocking_if_documented`.
- Judgment: When a field or type transformation is selected globally but its benefits and costs accrue across multiple loops, review aggregate weighted evidence for every affected loop rather than unioning independent local selections.
- Reviewer intent: Challenge whether per-loop recommendations predict net benefit when one global structure transformation changes every affected loop.
- Desired quality: A profitability decision whose evidence covers the full scope and avoids cross-loop optimization regressions.
- Rationale: Different loops can favor conflicting field subsets. Unioning their local choices can impose extra accesses or layout costs on an important loop that rejected the transformation, even though other loops nominated the same fields.
- Scope: Field-selection heuristics for a structure transformation whose decision is global while access patterns are loop-specific. Frozen upstream source has no exact implementation hit; the cited material supports cost-model review generally but does not validate this plugin's profitability model.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `LOOP`
- Applies by keywords: `loop`, `field`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - List every loop affected by the global field choice, its selected fields, its actual accesses, and its execution weight when profile information is available.
  - Show how the heuristic aggregates benefit and cost across those loops, or document the conservative proxy used when exact estimates are unavailable.
  - Construct divergent loops in which one loop favors a subset and another hot loop accesses all globally selected fields; compare generated code, size, and representative performance with the choice enabled and disabled.
  - Review transformation legality separately so a profitability deferral cannot conceal an unsafe case.
- Counterexamples:
  - A transformation applied and paid for independently per loop can use a loop-local profitability decision.
  - No aggregation issue exists when all affected loops provide consistent signals and the global choice introduces no additional cost for any loop.
  - A proven cost-neutral transformation does not need a speculative weighted model merely because several loops are present.
- Taste dimensions: `evidence_for_cost_decisions`
- Source intents: `hgcc-plugin:63228:680fd231_4434db02`

## `HG-EXP-1BA4E3CEB2AE3499` - Use one scalar control for a scalar profitability boundary

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `design suggestion`.
- Judgment: When an optimization policy is fully represented by comparing one aggregate scalar cost with a cutoff, prefer one adjustable numeric threshold over a separate unlimited-mode flag, unless the flag has behavior that no threshold can represent.
- Reviewer intent: Keep equivalent profitability modes on one configurable decision path instead of combining a hard-coded cutoff with a redundant unlimited-mode switch.
- Desired quality: A coherent, tunable, and extensible optimization cost policy.
- Rationale: A sufficiently large threshold can represent an effectively unlimited mode while finite values expose useful tuning and keep ordinary execution on the same cost-model path. The current-source lookup found no exact implementation hit. The available review checklist favors cost models, options, or parameters over unexplained constants, and the IPA inlining reference demonstrates threshold-like growth controls, but neither proves that every boolean mode is redundant.
- Scope: IPA-plugin profitability logic represented by one aggregate scalar cost and a cutoff, where a boolean unlimited mode appears behaviorally equivalent to an extreme threshold.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `threshold`, `unlimited`
- Applies by change_kinds: `implementation`, `option`
- Checks:
  - Build a behavior table for the boolean mode and every meaningful threshold class, including the default, a finite cutoff, and the largest supported value.
  - Determine whether each boolean-mode result can be produced by a numeric threshold without changing observable optimization policy.
  - Trace the default configuration and verify that it exercises the ordinary cost comparison rather than bypassing the model.
  - Measure or inspect whether the separate mode avoids material computation or controls an orthogonal behavior; retain it if either distinction is real.
  - Check that the numeric setting's range, default, and boundary behavior are documented wherever the option is declared.
- Counterexamples:
  - A disable switch that prevents an expensive analysis from running before its cost can be computed is not necessarily representable by a high threshold.
  - A flag that changes legality, diagnostics, or another policy independent of profitability should remain separate from a cost threshold.
- Taste dimensions: `evidence_for_cost_decisions`, `option_model_coherence`
- Source intents: `hgcc:60493:0bed0995_7f63d363`
- Related cards: `HG-EXP-1DA1AE827D91605E`, `HG-EXP-2ECB9C40D913B72B`, `HG-EXP-6A126871B931B2E0`

## `HG-EXP-1D546EDEA160543E` - Check new vector widths against neighboring performance exclusions

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Required review follow-up for newly added widths that overlap routines singled out by neighboring performance exclusions; the evidence method is context-dependent, and unaffected mappings are outside the gate.`.
- Judgment: When a vector-library mapping adds lane counts beside routine-and-width-specific performance exclusions, ask whether those exclusions also apply to the new widths and require support for any eligibility change without imposing an unevidenced universal benchmark protocol.
- Reviewer intent: Prompt a focused performance check when new vector widths intersect existing function-and-width-specific exclusions.
- Desired quality: Vector-library eligibility changes whose affected widths are supported by appropriately scoped performance evidence.
- Rationale: The diff adds lane-count cases near exclusions for particular mathematical routines and widths. The reviewer asked whether the new widths required corresponding treatment; the response reported consultation and SPEC observations, followed by a request to reflect any broader change in the commit record. The supplied evidence contains neither raw measurements nor a visible revised message or resulting exclusion edit, and the frozen current-source search found no exact implementation. The reusable judgment is therefore a focused performance question, not a prescribed measurement method or an established profitability result.
- Scope: i386 vector-library mapping changes that add lane counts near static performance exclusions for particular mathematical routines and widths.
- Applies by paths: `gcc/config/i386/*.cc`, `gcc/config/i386/i386.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `TARGET`
- Applies by keywords: `BUILT_IN_SINH`, `BUILT_IN_ERFF`, `BUILT_IN_EXPM1`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify newly added lane counts and the neighboring static exclusions that name the same routines or precisions.
  - For overlaps between the additions and existing exclusions, inspect whether the supplied performance confirmation addresses the new width or the existing restriction being changed.
  - Verify that an eligibility edit is limited to the routines and widths supported by that confirmation rather than extrapolated from another mapping.
  - If changing an existing exclusion makes the patch broader than its stated width-enablement purpose, verify that the commit message describes that broader eligibility change.
  - Do not require fallback comparisons, repetition counts, or a particular benchmark suite unless the current patch or an established project rule makes that method necessary.
- Counterexamples:
  - An unaffected routine with no related performance exclusion does not require a new performance exercise merely because it appears in the same mapping table.
  - A demonstrated target hook or cost model that already decides the exact profitability boundary can make another static width gate or bespoke benchmark protocol redundant.
  - A focused project-specific confirmation can answer the review question; this lesson alone does not require exhaustive measurements for every routine-and-width tuple.
- Taste dimensions: `evidence_for_cost_decisions`
- Source intents: `hgcc:62027:17d659c6_0ebe7dc0`
- Related cards: `HG-EXP-2CF12BE356BE9B12`

## `HG-EXP-1DA1AE827D91605E` - Ask Whether an Analysis Cutoff Is Empirical or Defensive

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Non-blocking clarification and suggestion; neither benchmark evidence nor an additional comment is mandatory unless the patch makes an empirical claim that needs support or preservation.`.
- Judgment: When a new or changed IPA analysis-work cutoff has a non-obvious numeric value, ask whether it came from measurements or was chosen as a defensive ceiling. Suggest preserving benchmark provenance only when it exists; otherwise describe the cutoff without implying empirical tuning.
- Reviewer intent: Clarify whether a non-obvious analysis-cost value came from measurements or is simply a defensive guardrail, without inventing provenance for it.
- Desired quality: An honestly described analysis-cost cutoff whose claimed basis matches the available support.
- Rationale: A bare numeric ceiling can look empirically tuned even when it merely bounds analysis overhead. Asking about its basis prevents invented provenance and indicates whether a brief explanation would help future readers. The record supplies one historical example, and the no-hit current-source evidence establishes no current GCC-wide practice.
- Scope: New or changed, non-obvious numeric ceilings controlling analysis work in IPA implementation files.
- Applies by paths: `gcc/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `threshold`, `cost`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate new or changed numeric cutoffs that limit analysis work and inspect their names, nearby comments, and patch description for a stated basis.
  - If the basis is unclear, ask whether the value reflects benchmark observations or is only a defensive ceiling against excessive analysis.
  - When the value is described as empirical, check that the patch does not claim measurements more specific than the supplied evidence and suggest preserving the supported provenance.
  - When the value is defensive, check that its description does not imply benchmark tuning; do not demand benchmark results solely because a ceiling exists.
- Counterexamples:
  - A correctness bound derived directly from an algorithm or external representation is already explained by that derivation.
  - A defensive analysis ceiling is already clearly identified as such, so asking whether it is benchmark-derived would be redundant.
  - A changed numeric value does not limit analysis work and therefore falls outside this lesson.
- Taste dimensions: `evidence_for_cost_decisions`
- Source intents: `hgcc:61737:cd5b7469_c87a2c51`
- Related cards: `HG-EXP-1BA4E3CEB2AE3499`, `HG-EXP-2ECB9C40D913B72B`, `HG-EXP-6A126871B931B2E0`, `HG-EXP-F7D7DF4913DD4C2D`

## `HG-EXP-1F4B9230B6F6916A` - Justify specialization bucket granularity with cost evidence

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory: request explicit cost evidence and a documented tradeoff; do not require finer buckets when the coarser design is justified.`.
- Judgment: For runtime-length memory specialization, evaluate bucket granularity as a measured tradeoff: finer aligned buckets improve threshold fidelity, while coarser buckets may be preferable when they materially reduce runtime dispatch comparisons.
- Reviewer intent: Require runtime-length bucketing policy to expose and justify its tradeoff between option fidelity and dispatch cost.
- Desired quality: A measured bucketing policy with bounded threshold overshoot and no avoidable comparison explosion.
- Rationale: Coarse rounding can specialize operations beyond the configured threshold, but finer intervals can add enough branches to outweigh that precision. Neither granularity is inherently correct without evidence from the resulting dispatch structure and generated code.
- Scope: Runtime-length bucketing heuristics in memory-specialization passes. The frozen upstream source search found no exact implementation, so this is a narrow review question for analogous plugin code rather than a claim about current upstream behavior.
- Applies by paths: `hcc1/specialize-mem.cc`, `**/*mem*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `specialize-mem`
- Applies by change_kinds: `implementation`, `option`, `test`
- Checks:
  - Extract every configured threshold and resulting rounded bucket from the changed code, then tabulate the maximum overshoot.
  - Inspect pass dumps or generated control flow for representative lengths immediately below, at, and above each boundary; count the comparisons produced by each proposed scheme.
  - Measure compile-time and generated-code effects at representative hot call sites, and record why the selected comparison count is acceptable.
  - Verify boundary tests distinguish the configured threshold from the effective rounded threshold.
- Counterexamples:
  - A power-of-two scheme is not deficient merely because finer buckets exist when its bounded overshoot is intentional and evidence shows that it substantially reduces dispatch comparisons.
  - A finer scheme whose additional branches erase its specialization benefit is not an improvement in threshold fidelity.
- Taste dimensions: `evidence_for_cost_decisions`
- Source intents: `hgcc-plugin:63281:14725533_508ebc7c`
- Related cards: `HG-EXP-7546D5583E0BE57D`, `HG-EXP-AB808AB3A0277354`, `HG-EXP-E945B963D35DEBE6`

## `HG-EXP-1F8FAB4B3DD258E5` - Keep Generated Work Under the Replaced Use's Control Flow

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `Substantive performance concern; require use-site placement or profitability evidence, but do not label it a correctness failure absent semantic effects.`.
- Judgment: Place each generated per-use computation where the replaced use would execute unless dominance and cost evidence show that hoisting does not add meaningful work on paths that skip that use.
- Reviewer intent: Avoid turning conditionally executed replacement work into unconditional generated-code cost.
- Desired quality: A transformation that preserves path-sensitive execution cost unless explicit profitability evidence justifies speculation.
- Rationale: Emitting every replacement near a common definition can execute computations on paths where the original uses never ran. Use-site placement preserves the original control dependence but can duplicate code, so shared placement may still be preferable with concrete cost evidence. No exact current upstream API hit was found, and the available authoritative evidence establishes only the general need to consider generated-code performance.
- Scope: Tree-SSA transformations that generate computations for uses distributed across different or conditional basic blocks.
- Applies by paths: `gcc/tree-vpinsr.cc`, `gcc/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `SSA`
- Applies by keywords: `conversion`
- Applies by change_kinds: `implementation`
- Checks:
  - Map every replaced use to its basic block and record the insertion block chosen for its generated computation.
  - Find a feasible path that reaches the insertion block but bypasses the corresponding use; if one exists, count the added dynamic executions.
  - Compare per-use placement with shared placement for dynamic instruction count, duplicated code size, and available profile or cost-model evidence.
  - Use a branch-sensitive test to inspect the relevant dump or generated code, and benchmark representative paths when the cost is material.
- Counterexamples:
  - Every path reaching the insertion point necessarily executes all replaced uses.
  - A cost model or representative profile shows that shared hoisting is profitable despite speculative execution.
  - Per-use placement would duplicate an expensive computation enough to outweigh the additional executions.
  - The inserted operation is deliberately speculative under an established profitability policy.
- Taste dimensions: `evidence_for_cost_decisions`, `path_sensitive_cost`
- Source intents: `hgcc:62758:5918d542_8a13f702`

## `HG-EXP-222290320F782F9F` - Prove that an early eligibility check actually prunes work

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `conditional performance review question`.
- Judgment: Before moving a cheap eligibility predicate ahead of a detailed recognizer, establish that it independently rejects candidates before costly work; do not reorder it when successful detailed matching already implies the predicate or evaluating it requires the same traversal.
- Reviewer intent: Require evidence that an early eligibility check independently avoids work before reordering a recognizer for performance.
- Desired quality: Evidence-based compile-time optimization without duplicated checks or weakened exact matching.
- Rationale: An early rejection is useful only when it changes the work performed. In an exact recognizer, a terminal-return condition can be implied by the already-required full statement match, making reordering ineffective or duplicative. Current-source evidence confirms GIMPLE_RETURN checks exist but does not establish the ordering or cost of this recognizer; the performance conclusion therefore requires local proof or measurement.
- Scope: Exact GIMPLE recognizers where a terminal or structural eligibility predicate is proposed as an early compile-time filter.
- Applies by paths: `hccx/*.cc`, `hccx/elunswitch.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`
- Applies by keywords: `GIMPLE_RETURN`, `gsi_last_bb`, `gsi_end_p`
- Applies by change_kinds: `implementation`
- Checks:
  - Write down whether successful detailed matching logically implies the proposed early predicate.
  - Instrument candidate counts, early rejections, and statements visited before and after the proposed ordering.
  - Benchmark representative inputs when the static implication is inconclusive or the scan is plausibly hot.
  - Verify that the early check does not repeat a traversal, alter exact-match semantics, or inspect invalid iterator state.
  - Recommend reordering only when the predicate rejects a meaningful candidate set before the expensive work.
- Counterexamples:
  - If a one-block exact matcher already consumes every statement and success entails a terminal GIMPLE_RETURN, moving the return check provides no independent pruning.
  - An apparently cheap predicate that requires the same full scan as the matcher does not save compile time.
  - A correctness precondition may belong early even without a performance benefit; this card addresses performance justification only.
- Taste dimensions: `evidence_for_cost_decisions`
- Source intents: `hgcc-plugin:63272:66d37fbe_dbdc5d31`
- Related cards: `HG-EXP-19DFFB401489F784`, `HG-EXP-E6EAB9785FABD1EB`

## `HG-EXP-23425B34F908475B` - Do not request helper outputs a caller discards

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `An accepted efficiency and clarity recommendation, conditional on the output being optional and genuinely unused.`.
- Judgment: When a helper explicitly permits an omitted output and a caller needs only the primary result, omit the unused output and ensure the helper skips constructing it.
- Reviewer intent: Align helper calls with the values that actually participate in the caller's decision and avoid needless output construction.
- Desired quality: Call sites and helper contracts that expose and compute only consumed results.
- Rationale: An unused output local misleadingly suggests that the value participates in the decision and can impose avoidable folding or allocation work. Merely passing null is insufficient if the helper still computes the discarded value. The frozen source search found no exact current helper occurrence, so this card does not claim that the current implementation retains the call shape.
- Scope: Base-and-offset decomposition call sites in loop-fusion legality code where only the base affects the decision.
- Applies by paths: `gcc/tree-loop*.cc`, `gcc/tree-loop-group-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `GIMPLE`
- Applies by keywords: `split_base_and_offset`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Build a def-use list for every helper output at the changed call site and identify outputs that are never read on any successor path.
  - Verify from the helper contract and implementation that the unused output may legally be null or omitted.
  - Trace the null-output branch and confirm that it prevents construction or folding of the omitted value rather than merely suppressing assignment.
  - Run or inspect the affected legality test and confirm that the base-only decision is unchanged after removing the unused local.
- Counterexamples:
  - The caller compares, diagnoses, caches, or otherwise consumes both base and offset.
  - The helper must compute the secondary value to validate or derive the primary result, so omission would not avoid work.
  - The interface requires every output to be non-null and changing that contract would create disproportionate complexity.
- Taste dimensions: `reuse_existing_abstractions`, `avoid_unnecessary_work`, `interface_truthfulness`
- Source intents: `hgcc:63074:b7e7dd19_69beea96`
- Related cards: `HG-EXP-8E7391F8AFB3A680`, `HG-EXP-F158C3EC2B0B9134`

## `HG-EXP-252AFD32B6655FC5` - Question Repeated Derivable Worklist Metadata

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `advisory_smell`.
- Judgment: A worklist that stores the same dispatch value for many candidates is a review smell when that value can be derived cheaply from each candidate; remove it only with a representation that preserves traversal semantics.
- Reviewer intent: Reduce per-candidate storage when dispatch information is repeated and derivable, without weakening the isolation between candidate discovery and mutation.
- Desired quality: Lean worklists whose entries carry only occurrence-specific state needed for correct deferred processing.
- Rationale: Repeated handler metadata may consume avoidable memory, but eliminating it is useful only when dispatch remains unambiguous and the alternative does not turn deferred transformation into unsafe immediate mutation. No exact current upstream implementation was found, so this is a narrow design question rather than a general container rule.
- Scope: Deferred worklists used by mutable-CFG memory specializations where many entries repeat a handler or operation tag.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`
- Applies by keywords: `memcpy`
- Applies by change_kinds: `implementation`
- Checks:
  - Count worklist entries and distinct dispatch values, then verify whether the dispatch value is deterministically derivable from each stored candidate.
  - Identify every field that carries occurrence-specific state and separate it from values shared by all candidates of one builtin kind.
  - Compare the current and proposed representations for memory use, dispatch cost, and code complexity while keeping the same discovery and mutation phases.
  - Run mixed-operation tests to verify that deriving dispatch cannot select the wrong transformation for any queued candidate.
- Counterexamples:
  - Retain dispatch metadata when it captures occurrence-specific state or cannot be derived unambiguously from the candidate.
  - A small bounded worklist does not justify a more complex representation without measurable benefit.
  - Do not remove metadata by dispatching immediately when mutation can expose new matches to the active traversal.
- Taste dimensions: `evidence_for_cost_decisions`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63281:f2e54f56_f089b90d`
- Related cards: `HG-EXP-BA05CC18E9A92725`, `HG-EXP-BEFB2CDC4DE1BDD1`, `HG-EXP-FF47701F0103F90D`

## `HG-EXP-2A39B5E79583AF10` - Remove State the Matching Path Does Not Consume

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Requested simplification only after a complete use audit proves the state redundant.`.
- Judgment: After auditing all consumers of a loop-matching path, omit record members that are never read and do not build an intermediate reduction collection when the downstream decision never queries it.
- Reviewer intent: Avoid producing and maintaining loop-analysis state that has no live consumer in the matching decision.
- Desired quality: A minimal dataflow with no unused record members, intermediate collections, or producer work.
- Rationale: Unconsumed state adds traversal, initialization, and maintenance cost while implying semantic responsibilities the path does not have. The frozen source evidence only confirms the availability of an alternative set representation; it does not show the private collection or prove its fields unused, so removal requires a complete local audit.
- Scope: A loop carried-variable matching pipeline whose proposed record fields and intermediate reduction collection appear unconsumed.
- Applies by paths: `**/*unroll*.cc`, `hcc1/tree-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `m_reductions`
- Applies by change_kinds: `implementation`
- Checks:
  - Build a producer-to-consumer map for every record member and intermediate collection, including dump, debug, failure, and later-analysis paths.
  - For each proposed deletion, verify that no read remains and that the producer traversal or initialization work is removed as well.
  - Compile with warnings enabled and run the affected loop tests and detailed dumps after each deletion.
  - Compare transformation decisions before and after the simplification, including unsupported and no-match cases.
- Counterexamples:
  - A field is read only by a valid detailed-dump path and therefore does have a live consumer.
  - A later legality check consumes reduction step, type, or producer information.
  - The intermediate collection preserves ordering or multiplicity required by a later decision.
- Taste dimensions: `local_consistency`, `test_oracle_quality`
- Source intents: `hgcc-plugin:63219:065862e0_4cbbb87f`
- Related cards: `HG-EXP-C0DB21EA9A6D33DE`

## `HG-EXP-30AD55DA16881510` - Match direction-specific costs to the modeled transfer

- Lifecycle: `active`; kind: `invariant`; generality: `subsystem`; enforcement: `Correctness-level request; a demonstrated correction elsewhere in the same reviewed series may satisfy it, but an assumed future fix may not.`.
- Judgment: For a direction-specific register-transfer cost, select the field whose documented source and destination match the modeled movement.
- Reviewer intent: Prevent profitability decisions from charging the cost of the opposite register-transfer direction.
- Desired quality: Semantically accurate x86 cost estimates whose selected field matches the modeled source and destination register classes.
- Rationale: Opposite register-transfer directions can have different costs, so reversing the selector can distort optimization profitability. Frozen current source directly documents distinct \`sse_to_integer\` and \`integer_to_sse\` fields and shows direction-based selection; it does not establish the ordering or contents of the historical patch series.
- Scope: x86 target cost-model code that prices transfers between integer or GPR values and SSE or XMM registers, including vectorization profitability paths.
- Applies by paths: `gcc/config/i386/*.cc`, `gcc/config/i386/*.h`, `gcc/config/i386/i386.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `TARGET`
- Applies by keywords: `sse_to_integer`, `integer_to_sse`, `processor_costs`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - For each changed transfer-cost expression, derive the source and destination register classes from the controlling predicates and compare that direction with the selected field's declaration comment.
  - Run \`rg -n '(sse_to_integer|integer_to_sse)' gcc/config/i386\` and inspect changed uses for agreement between branch direction and field name.
  - Exercise or inspect focused target tests for both transfer directions and confirm that vectorization or other profitability dumps charge the intended field.
  - Review the complete ordered series before reporting a duplicate defect when another patch is claimed to supply the correction.
- Counterexamples:
  - A transfer from SSE to an integer register legitimately uses \`sse_to_integer\`; this judgment is not a blanket replacement with \`integer_to_sse\`.
  - Memory load or store costs and same-class register moves use different cost categories and cannot be classified solely from the presence of an SSE operand.
- Taste dimensions: `semantic_cost_modeling`, `evidence_for_cost_decisions`
- Source intents: `hgcc:63942:778ff03a_991d7a1e`
- Related cards: `HG-EXP-11D2B50978E0BA7B`

## `HG-EXP-329E02C836F11108` - Qualify ccache speed claims with measured reuse conditions

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory request to quantify and explain the claim, with no explicit blocker severity.`.
- Judgment: When a commit message claims that ccache reduces build time, include the observed elapsed-time comparison and identify that the faster result reused cached work; qualify the claim when broader changes may invalidate much of that work.
- Reviewer intent: Give maintainers a measured indication of a claimed ccache build-time benefit and enough cache-reuse context to understand when that observation may transfer.
- Desired quality: Evidence-backed performance wording that reports the observed magnitude and clearly bounds it by the measured build and cache-reuse conditions.
- Rationale: The discussed reduction was observed for a particular build on a particular machine while reusing cached outputs. The same discussion notes that patch scope affects how much work can be reused, so an unqualified speedup can create expectations that the evidence does not support. The supplied verification records establish no broader ccache benchmarking protocol.
- Scope: Commit-message claims about build-time reduction from ccache under a measured cache-reuse condition.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `ccache`
- Applies by change_kinds: `commit_message`
- Checks:
  - Identify any commit-message claim that ccache makes builds faster and check whether it gives a measured comparison rather than only an unquantified assertion.
  - Check that the comparison identifies what was built, relevant machine context, and that the faster result reused cached outputs.
  - Check whether the wording accounts for reduced reuse when a patch invalidates more compilation work instead of presenting the observation as a general guarantee.
- Counterexamples:
  - The commit message makes no claim about ccache improving build time; this lesson does not create an unrelated benchmarking requirement.
  - The claim already reports a bounded cache-reuse observation without generalizing it; this evidence does not justify requiring commands, repeated trials, or variance measurements.
- Taste dimensions: `evidence_for_cost_decisions`, `precision_about_measurement_conditions`
- Source intents: `hgcc:64901:95c2de1e_d257d2c9`
- Related cards: `HG-EXP-CB623ABC1689168E`, `HG-EXP-FC6F718A9556D746`

## `HG-EXP-336B3A14609490B1` - Construct path-local trees only on consuming paths

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `recommended_for_efficiency`.
- Judgment: If a derived tree value is first used only after an early-exit guard, construct it after that guard unless construction contributes to the decision, has required effects, or is needed on every path.
- Reviewer intent: Align construction and lifetime of compiler tree values with the control-flow paths that consume them.
- Desired quality: Rejected or fast paths avoid unnecessary tree construction, and local lifetimes reveal ownership and use.
- Rationale: Eager construction can consume compiler time and memory on a path that immediately exits while obscuring the value's true lifetime. The frozen upstream search found no exact API match, so construction cost and path-locality must be verified in the current diff.
- Scope: Tree-transformation code with an early-exit path and a derived value consumed solely afterward; no matching current upstream implementation was verified.
- Applies by paths: `**/*loop*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `unshare_expr`
- Applies by change_kinds: `implementation`
- Checks:
  - Build the value's def-use map over the local CFG and identify the earliest path on which every use occurs.
  - Inspect the initializer for allocations, statement-sequence creation, ownership changes, diagnostics, or other required effects before moving it.
  - Exercise both the early-exit and consuming paths and compare relevant dumps to verify unchanged semantics and absence of construction on the early path.
- Counterexamples:
  - Keep construction before the guard when the guard reads the value or the initializer establishes state required by either branch.
  - Do not defer an object whose constructor, destructor, or evaluation has required observable or ownership effects.
- Taste dimensions: `minimal_work_on_rejected_paths`, `narrow_variable_lifetime`
- Source intents: `hgcc-plugin:63331:27920d36_9482a1de`
- Related cards: `HG-EXP-13E70533B57B019C`, `HG-EXP-82E8A9614965E77B`, `HG-EXP-E6EAB9785FABD1EB`

## `HG-EXP-35608B532E0E642A` - Do not turn calls into alignment boundaries without safe padding placement

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `defer call handling until placement and performance evidence are available`.
- Judgment: An alignment scan may treat terminal jumps or returns as address-discontinuity boundaries, but it should not classify calls the same way unless the design can align the callee entry without emitting executable padding after the call inside the caller's basic block.
- Reviewer intent: Separate terminal-transfer fragment boundaries from call-target alignment and defer call handling until padding can be placed at the callee entry without adding executable bytes to the caller's return path.
- Desired quality: A performance-safe alignment policy that distinguishes terminal discontinuities, calls, and function-entry placement.
- Rationale: Padding emitted after a call executes when the callee returns, consumes code size and front-end bandwidth, and does not necessarily align the callee symbol. Call-target alignment therefore has a different placement boundary from terminal-transfer handling.
- Scope: Target label-alignment scans considering calls as fragment boundaries. Current next_bb hits confirm only the block-chain API; they do not verify the historical call-placement policy, performance report, or final implementation.
- Applies by paths: `gcc/config/i386/i386-features.cc`, `gcc/config/**/*.cc`, `gcc/testsuite/gcc.target/**/*.c`
- Applies by languages: `c++`, `c`
- Applies by ir: `CFG`, `TARGET`
- Applies by keywords: `next_bb`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - For every proposed boundary kind, identify the exact instruction address discontinuity and the location where padding bytes would be emitted.
  - Disassemble call sites and callee entries to verify whether padding precedes the callee symbol or follows the call on the caller's return path.
  - Measure trigger count, code size, and relevant front-end performance with call handling enabled and disabled on a representative workload.
  - Test terminal jumps, returns, calls, and fall-through blocks separately so the oracle distinguishes their placement semantics.
- Counterexamples:
  - A final-emission, assembler, or linker mechanism that aligns the callee symbol before entry without adding return-path padding may safely incorporate calls.
  - An unconditional terminal jump or return that creates the modeled address discontinuity may legitimately bound the scanned fragment.
  - Treating every control transfer uniformly is unsupported when the emitted padding occupies different execution paths.
- Taste dimensions: `evidence_for_cost_decisions`, `safe_code_placement`, `test_oracle_quality`
- Source intents: `hgcc:62082:85e85031_90d81185`
- Related cards: `HG-EXP-14A1F013F78A1DCE`, `HG-EXP-4E099BC1381463C1`, `HG-EXP-76D78ECEF296C260`

## `HG-EXP-3901B9B9C4AFCCAE` - Avoid copying map-owned sets when a stable view is sufficient

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Conditional refactoring requested and accepted in one review. Treat it as a case-specific review question, not a general requirement, until snapshot need, mutation, lifetime, and the local API contract have been checked.`.
- Judgment: When a map lookup returns a pointer or reference to a stored set, traverse that stored object directly only if the owner and entry remain valid, the traversal does not mutate them, and no independent snapshot is required.
- Reviewer intent: Have reviewers distinguish an accidental value copy from an intentional snapshot when a checked lookup result can safely support traversal.
- Desired quality: Explicit borrowed-versus-snapshot semantics with no unnecessary local set copy.
- Rationale: The reviewed patch shape copied a dereferenced set into a local value before iteration; the accepted refactor instead guarded and traversed the lookup result. This supports removing that separate copy and making borrowed access explicit. The evidence does not establish the lookup implementation, invalidation rules, or a current upstream container contract, so it cannot support claims about hashing or a general requirement to traverse map storage directly.
- Scope: IPA C++ loops that obtain a stored set through a map lookup and only read it while the owner and entry remain stable.
- Applies by paths: `hcc1/ipa-array-remap.cc`, `hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `hash_set`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate map results that are dereferenced into a non-reference local set immediately before iteration, and determine whether that initialization creates an independent copy.
  - Bind and check the exact lookup result that would be traversed, then trace the owning map and entry lifetime through the complete loop.
  - Inspect the loop body and called functions for mutation, removal, or replacement of either the owning map entry or the stored set.
  - Determine whether later behavior relies on snapshot isolation or an independently owned value, and inspect the current container contract before recommending borrowed traversal.
- Counterexamples:
  - The traversal or a called helper mutates the owning map or stored set, so direct iteration has not been shown safe.
  - The algorithm intentionally needs a snapshot isolated from later changes.
  - The copied set must outlive the map entry or cross an ownership boundary.
  - The current container contract does not guarantee that the returned pointer or reference remains valid for the traversal.
- Taste dimensions: `explicit_invariants`, `evidence_for_cost_decisions`, `ownership_clarity`
- Source intents: `hgcc-plugin:64799:865a55b3_f60659ad`
- Related cards: `HG-EXP-977B9536FF088232`, `HG-EXP-CEE965241E608687`, `HG-EXP-ED7CD88313F5B06F`

## `HG-EXP-3EF1B4ACF2E740F8` - Memoize repeated fusion-stability classifications

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `performance recommendation contingent on demonstrated repeated work`.
- Judgment: When fusion legality repeatedly classifies the same expression under an unchanged loop and memory context, cache the result for that analysis lifetime using a key that captures every context on which the answer depends.
- Reviewer intent: Avoid repeating recursive tree, SSA, and alias analysis when fusion legality asks the same contextual question more than once.
- Desired quality: Bounded compile-time analysis cost with cache keys and lifetimes that preserve legality results.
- Rationale: Repeated recursive expression and alias walks can multiply compile time without improving the proof. A cache is safe only while the governing loop context, memory state, and analyzed IR remain unchanged. The frozen current-source snapshot has no exact API hit, so neither repeated work nor a current cache implementation is independently established.
- Scope: A single fusion-analysis invocation that performs repeated recursive stability queries over unchanged expressions, loops, and memory state.
- Applies by paths: `gcc/tree-loop*.cc`, `gcc/tree-loop-group-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `is_loop_invariant_p`, `VDEF`, `VUSE`
- Applies by change_kinds: `implementation`
- Checks:
  - Count classification call sites and enclosing iterations to demonstrate that identical expression-and-context queries can recur.
  - List every input affecting the classification and verify that the cache key distinguishes different loop pairs or memory contexts when necessary.
  - Confirm that the cache is created and destroyed with one analysis invocation and cannot survive an IR or CFG mutation that invalidates its entries.
  - Instrument cache hits or compare compiler timing on a stress case to verify that memoization removes repeated walks.
  - Run legality tests with the same expression queried in distinct contexts to detect an under-keyed cache.
- Counterexamples:
  - The predicate is called once per expression or is constant-time, so a cache adds state without a demonstrated benefit.
  - The IR or alias context changes between queries and the cache has no invalidation or contextual key, making reuse unsound.
- Taste dimensions: `evidence_for_cost_decisions`, `bounded_analysis_work`, `cache_scope_clarity`
- Source intents: `hgcc:63074:ed95e385_b1093038`
- Related cards: `HG-EXP-E9D86AA5934BCE9C`, `HG-EXP-F7BBC5E6FBE0808E`

## `HG-EXP-44B13CAB6942B3DC` - Remove local owned arrays that have no computational use

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Request removal when the complete function establishes this exact dead-acquisition shape; if a live use or transfer remains possible, request ownership evidence instead.`.
- Judgment: When a complete helper body shows that a newly acquired local array is never read, passed, returned, or otherwise used by the computation, remove its acquisition and associated cleanup together.
- Reviewer intent: Remove a newly introduced owned array when the complete helper body shows that it contributes nothing to the computation, instead of adding cleanup for dead state.
- Desired quality: Loop-pass helpers contain no owned temporary array that adds work and an ownership obligation without affecting the result.
- Rationale: The supplied helper acquires an array whose value is not consumed and releases it on only one return path. Removing that dead state addresses both needless work and its cleanup obligation, but the evidence does not establish a broader exactly-once lifetime rule. The supplied current-source records contain no exact hit and therefore do not establish present upstream behavior.
- Scope: New local owned arrays in C++ loop-pass helpers where the complete function shows an acquire-without-use patch shape.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `get_loop_body_in_dom_order`, `free`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the complete modified helper and enumerate every reference to the result of the local acquisition.
  - Confirm that no computation, call, return value, or ownership transfer depends on either the acquired value or the acquisition itself.
  - If the only remaining operations are acquisition and cleanup, verify that the diff removes the declaration, acquisition, and every associated cleanup operation.
  - If a live use is found, stop applying the deletion lesson and instead inspect every return path for the appropriate cleanup.
- Counterexamples:
  - Keep an acquired array that is indexed, passed to another operation, returned, or otherwise contributes to the helper's result.
  - When the allocation is semantically required but one exit omits cleanup, repair the lifetime defect rather than deleting the allocation.
- Taste dimensions: `minimal_state`, `ownership_clarity`
- Source intents: `hgcc:62809:149c9503_2691619c`, `hgcc:62809:b5a3e592_99baf505`
- Related cards: `HG-EXP-69D30EB9D6E0084B`, `HG-EXP-80773E776AC54F94`, `HG-EXP-B4BCF030BF766F5C`, `HG-EXP-CCEF47B5B602A9BE`, `HG-EXP-F158C3EC2B0B9134`

## `HG-EXP-4578FDC426BA543E` - Condition deferred pass maintenance on accumulated changes

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Request this structure only after establishing both a reachable no-transform path and safe deferred maintenance; treat it as a patch-specific efficiency and clarity requirement, not a universal correctness invariant.`.
- Judgment: For a multi-loop pass that may transform no loops, accumulate a function-level changed flag and use it to request pass-manager maintenance at return when that maintenance is needed only after successful transformations and can safely be deferred.
- Reviewer intent: Accumulate whether any loop transformation modified the function so deferred SSA and CFG maintenance can be requested once and omitted when every loop is skipped.
- Desired quality: A multi-loop pass makes one evidence-based decision about deferred IR maintenance after traversal, without requesting mutation-dependent maintenance for an all-skipped execution.
- Rationale: The reviewer sought to avoid mutation-dependent maintenance on an all-skipped traversal while retaining one deferred request after any successful loop transformation. The supplied revision still returns the maintenance bits unconditionally, and its acknowledgment does not show the reported follow-up. The cited guidance describes batch TODO maintenance but does not establish a universal requirement to gate it, and no exact current-source implementation was found.
- Scope: C++ GIMPLE loop-pass execute methods that visit multiple loops, may transform none, and can defer mutation-dependent SSA or CFG maintenance until return.
- Applies by paths: `**/tree-loop-*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`, `CFG`
- Applies by keywords: `TODO_update_ssa`, `TODO_cleanup_cfg`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the loop traversal and determine whether all candidates can be skipped without any function-body mutation.
  - Identify every successful mutation path and verify that it contributes to one function-level changed result, including when later iterations continue or break.
  - Confirm that later loop analysis does not require SSA or CFG repair immediately after an earlier transformation.
  - Determine which returned maintenance bits are caused by transformation and which, if any, are independently required on a no-change path.
  - Inspect every execute return path to ensure a prior mutation cannot lose its accumulated result.
- Counterexamples:
  - Do not defer maintenance until pass return when analysis of a later loop requires SSA or CFG repaired after an earlier mutation.
  - Do not suppress maintenance that is independently required even when the pass makes no transformation.
  - A pass guaranteed to mutate on every execution does not need a conditional flag solely to distinguish an unreachable no-change path.
- Taste dimensions: `avoid_redundant_work`, `explicit_change_tracking`
- Source intents: `hgcc-plugin:63331:994d3d55_21b50cfb`
- Related cards: `HG-EXP-4DCE46C050BF5382`, `HG-EXP-76AED6E993F1D16D`, `HG-EXP-98EDF60D27DB8AC7`, `HG-EXP-B3922DC53937E560`, `HG-EXP-E236FDEC504C17EC`, `HG-EXP-E2C4A414F7629D8F`, `HG-EXP-F8B1EBC3E9640823`

## `HG-EXP-4645C65BA32C26AD` - Require a Consumer for Post-Dominator Setup

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Conditional, non-blocking review question; removal is warranted only after a complete consumer trace.`.
- Judgment: Before computing post-dominator information in an IPA pass, identify a concrete query or invariant that consumes it before cleanup; if none exists on any reachable path, remove both its setup and corresponding lifecycle state.
- Reviewer intent: Challenge post-dominator computation whose consumer is not evident, removing it only after tracing the complete analysis lifetime.
- Desired quality: Minimal pass setup with every analysis dependency justified by a concrete query or invariant.
- Rationale: Unused analysis adds compile-time work and misleading state that implies a dependency the pass does not have. The review checklist supports avoiding needless analysis recomputation, but verification found no exact current-source API hit and therefore does not prove either the setup or the absence of consumers in current code.
- Scope: Post-dominator setup and cleanup within an IPA pass where no direct consumer is visible in the reviewed analysis lifetime.
- Applies by paths: `plugin/hcc1/ipa_ifcombine.cc`, `**/ipa*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `IPA`
- Applies by keywords: `post_dominator`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the post-dominator setup and enumerate every post-dominator query from that point through cleanup on all control-flow paths.
  - Follow calls made within that lifetime and search their implementations for indirect post-dominator consumers rather than checking only the containing function.
  - If no consumer exists, remove the setup and matching cleanup or state, then run the affected tests and a checking build.
  - If a consumer or validation invariant exists, document it near setup so the analysis dependency is visible during later review.
- Counterexamples:
  - A legality check, transformation decision, or verifier that queries post-dominance is a concrete consumer.
  - A shared helper may consume post-dominator state indirectly even when the containing function has no obvious query.
  - Setup required by a documented API contract should remain until that contract is changed, even if direct queries are sparse.
- Taste dimensions: `evidence_for_cost_decisions`, `explicit_invariants`
- Source intents: `hgcc:60493:e438c66c_db37c451`
- Related cards: `HG-EXP-E19C45D8B8550372`, `HG-EXP-EC1EF5847495A6C2`

## `HG-EXP-4BB5507217D1F9B8` - State the scenario and effect behind a targeted optimization heuristic

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory documentation recommendation, elevated when the heuristic cannot be evaluated from the existing message and tests.`.
- Judgment: A commit message for a targeted optimization heuristic should identify the triggering scenario and the observable optimization or code-generation effect it is intended to change.
- Reviewer intent: Give future maintainers enough evidence to connect a heuristic change to the optimization behavior that justified it.
- Desired quality: Traceable scope and motivation for targeted optimization changes.
- Rationale: A generic description of cost-estimate changes does not reveal which behavior justified the heuristic, making later validation, regression analysis, and removal decisions speculative.
- Scope: Commit messages for targeted IPA cost or inlining heuristics whose behavioral motivation would otherwise be unclear. The frozen upstream scan found no exact candidate API, so it does not prove the vendor-specific scenario or historical message contents.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `IPA`
- Applies by keywords: `cost`, `inline`, `inlining`
- Applies by change_kinds: `commit_message`
- Checks:
  - Derive the affected input shape, optimization pass, and target boundary from the diff and tests.
  - Verify that the commit body states the motivating scenario and the expected optimization or generated-code effect.
  - Match each behavioral claim in the message to a test, dump, benchmark, or other evidence included with the change.
  - Check that the wording does not imply effects on passes or targets outside the demonstrated scope.
- Counterexamples:
  - A behavior-preserving refactor need not invent an optimization impact, though its non-behavioral purpose should still be clear.
  - Do not repeat scenario details already stated unambiguously in the same commit body solely to satisfy a fixed template.
- Taste dimensions: `evidence_for_cost_decisions`, `explicit_invariants`
- Source intents: `hgcc:59319:72f8e8d4_375fb4a8`
- Related cards: `HG-EXP-13E508B8EA414ED5`, `HG-EXP-6B160A4B14D54E07`, `HG-EXP-DC2EE2287B3E8F94`, `HG-EXP-F7D7DF4913DD4C2D`

## `HG-EXP-4D3E7AA85B1DC2B7` - Verify units in operation-cache accounting

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `model-validation clarification`.
- Judgment: For each resource-accounting literal, verify that its unit matches the accumulator and capacity limit; a charge of one is justified only where it means one modeled slot and target data separately supplies the compatible slots-per-entry capacity.
- Reviewer intent: Demand dimensionally explicit resource accounting and validate unit assumptions for each target and instruction form.
- Desired quality: Explainable capacity accounting in which charges and limits use compatible units.
- Rationale: Confusing instruction slots with whole cache entries can greatly overstate resource consumption and distort profitability. The historical explanation covered ordinary non-fused instructions on only a limited set of target models. Frozen source found no exact API match, so neither that one-slot rule nor the reported capacity is generalized to current GCC, other instruction forms, or other processors.
- Scope: X86 operation-cache simulations for non-fused instructions where selected tuning data defines instruction slots per cache entry.
- Applies by paths: `gcc/config/i386/*.cc`, `gcc/config/i386/i386-features.cc`
- Applies by languages: `c++`
- Applies by ir: `RTL`, `TARGET`
- Applies by keywords: `insn_need`
- Applies by change_kinds: `implementation`
- Checks:
  - Annotate the units of every charge, accumulator, capacity field, comparison, and conversion in the simulation and verify dimensional compatibility.
  - Trace the capacity value from selected target tuning data to the calculation; confirm that the same selection governs the instruction charge.
  - Hand-calculate resource use immediately below, at, and above an entry boundary and compare it with the implementation.
  - Exercise non-fused, fused, and otherwise exceptional instruction forms on each claimed target and require evidence before applying the one-slot rule to them.
- Counterexamples:
  - A model that explicitly charges one whole entry per operation can validly use a literal one when both accumulator and capacity are expressed in entries.
  - Evidence for ordinary non-fused instructions on one processor family does not establish the same charge for fused forms or unrelated microarchitectures.
- Taste dimensions: `evidence_for_cost_decisions`
- Source intents: `hgcc:62082:f3d3fe78_cf03ee81`
- Related cards: `HG-EXP-11D2B50978E0BA7B`, `HG-EXP-675BA4DAF13D8D41`, `HG-EXP-CE4C34490321DAD6`

## `HG-EXP-4E01EB5B547B1422` - Justify fixed loop-shape eligibility thresholds

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory review question: require rationale and boundary tests, but require removal only after confirming that the cutoff lacks a correctness, profitability, or compile-time basis; do not prescribe a universal numeric threshold.`.
- Judgment: For each fixed loop-depth, nesting, or hoist-distance threshold, determine whether it is a semantic prerequisite or a tuning heuristic; retain it only with a documented invariant or evidence-based cost rationale, and otherwise remove, relax, parameterize, or cost-model it after boundary testing.
- Reviewer intent: Prevent unexplained fixed nesting or hoist-distance constants from suppressing legal optimization candidates while preserving genuine legality and profitability constraints.
- Desired quality: Optimization eligibility has an explicit boundary between semantic prerequisites and evidence-based profitability or compile-time heuristics.
- Rationale: An unsupported threshold can exclude structurally valid candidates without providing correctness, profitability, or compile-time value. Current-source verification found no exact candidate API, so this judgment questions unexplained gates rather than asserting that a historical gate remains or prescribing a universal replacement value.
- Scope: Fixed nesting-depth or hoist-distance candidate filters in tree-SSA loop-hoisting implementations.
- Applies by paths: `gcc/tree-ssa-*-hoist.cc`, `gcc/tree-ssa-tensor-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `loop_depth`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate every comparison between candidate loop depth, nesting, or hoist distance and a fixed cutoff, then trace every dependent use.
  - Classify each threshold-dependent condition as semantic legality, compile-time control, profitability, or coverage, and identify which shallower candidates it rejects.
  - Require a documented transformation invariant, algorithm or dependence precondition, existing cost model, target hook, option, parameter, or representative measurement that explains both the threshold and its boundary.
  - Construct cases immediately below, at, and above the threshold; verify legality independently and inspect optimization dumps for the eligibility boundary.
  - Before retaining a target-independent constant, examine generated-code and compile-time evidence, including whether newly admitted cases are unprofitable or unacceptably expensive to compile.
  - If no correctness or profitability basis exists, remove, relax, parameterize, or cost-model the gate and retest correctness, generated-code effects, and compile-time behavior.
- Counterexamples:
  - Retain a minimum depth or nesting requirement that follows from a proved transformation precondition, dependence proof, or safety invariant.
  - A threshold derived from an established cost model, target hook, documented option, parameter, or representative measurement is not an unexplained magic constant.
  - Do not lower a threshold merely to increase match counts when the newly admitted cases are unprofitable or make compile time unacceptable.
- Taste dimensions: `evidence_for_cost_decisions`, `explicit_invariants`, `focused_patches`
- Source intents: `hgcc:59832:2c6d37b6_3abb430d`, `hgcc:59832:8a1e57e3_7ddce929`
- Related cards: `HG-EXP-DEFBE88992809B53`, `HG-EXP-FC6F718A9556D746`

## `HG-EXP-4E099BC1381463C1` - Explain Fixed Divisors in Target Throughput Models

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `clarification question with no automatic code-change requirement`.
- Judgment: Treat an unexplained fixed divisor in a target throughput calculation as a clarification question: identify the modeled resource width, verify the value for every enabled processor, and do not generalize a confirmed value to processors with different resources.
- Reviewer intent: Expose the microarchitectural quantity represented by a fixed normalization divisor before relying on the resulting cost bound.
- Desired quality: Auditable throughput normalization whose units and processor assumptions are understandable and target-faithful.
- Rationale: A divisor that does not match usable execution width skews the theoretical bound, while an unexplained value is easy to reuse outside its valid target. Verification found no exact current-source hit for the calculation, and the available cost-model evidence supports target specificity only in general, so no automatic parameterization or code change is implied.
- Scope: Target-specific alignment or throughput heuristics normalized by a fixed execution-resource count.
- Applies by paths: `gcc/config/i386/i386-features.cc`, `gcc/config/*/*.cc`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `throughput`
- Applies by change_kinds: `implementation`
- Checks:
  - Annotate the numerator, divisor, and result with units and verify that the division is dimensionally meaningful.
  - Trace the divisor to a documented execution width, tuning field, target hook, or other named processor property.
  - Enumerate every processor that can execute the calculation and compare its usable units with the fixed value.
  - Recompute representative and boundary costs with the documented width and check whether profitability decisions change.
- Counterexamples:
  - The divisor is a pure unit conversion established by dimensional analysis rather than a processor execution width.
  - A target hook already supplies the per-processor width and the visible constant only normalizes an internal fixed-point representation.
- Taste dimensions: `evidence_for_cost_decisions`, `reuse_existing_abstractions`
- Source intents: `hgcc:62082:2075de93_b83098b1`
- Related cards: `HG-EXP-11D2B50978E0BA7B`, `HG-EXP-35608B532E0E642A`, `HG-EXP-675BA4DAF13D8D41`, `HG-EXP-CE4C34490321DAD6`

## `HG-EXP-56606E7ED4793E41` - Normalize sparse dispatch keys only with a proven closed domain

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: Consider replacing a sparsely direct-indexed table with a dense normalized table only when reachable keys form a validated small closed set and the normalization cost is acceptable for the path.
- Reviewer intent: Make a small constrained dispatch domain explicit and avoid mostly unused table storage without silently imposing an unjustified indexing cost or validity assumption.
- Desired quality: Compact dispatch representation with validated indexing and no material regression on a critical path.
- Rationale: Dense indexing can reveal a power-of-two or enumerated-key invariant and remove unused static entries. It also adds computation and relies on validation; without proof of the domain, normalization can collide, index out of range, or slow a hot operation.
- Scope: Runtime dispatch tables indexed by a small validated width-like domain. Current verification found no exact upstream API hit, and the available authoritative material supports evidence-based performance decisions rather than this specific mapping.
- Applies by paths: `hrt/static/*.cc`, `hrt/static/nontemporal-store.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `dispatch_table`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate every reachable key from validation through lookup and prove that the normalization maps each valid key to one unique in-range dense index.
  - Trace invalid, zero, non-power-of-two, and out-of-range inputs and verify that they are rejected before normalization or table access.
  - Compare the sparse and dense table byte sizes with the instructions, branches, or helper calls introduced by normalization.
  - Benchmark or profile a representative workload when the lookup is on a critical path; retain the sparse form if normalization causes a material regression.
- Counterexamples:
  - The key domain is open-ended, contains arbitrary widths, or is not validated before lookup.
  - Unused table slots carry sentinel semantics or preserve a stable externally visible index.
  - The lookup is sufficiently hot that measurement shows the added normalization costs more than the saved storage.
  - The table is generated and its sparse layout is required by another consumer.
- Taste dimensions: `evidence_for_cost_decisions`, `explicit_invariants`
- Source intents: `hgcc-plugin:63087:0f973104_4f6bf148`

## `HG-EXP-5F79E07622303E99` - Measure repeated SCEV lifecycle churn

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Exploratory compile-time optimization; not a blocker without cost evidence and a safe wider boundary.`.
- Judgment: Repeated SCEV initialization and finalization inside a per-function loop is a performance smell worth measuring; move lifecycle work outward only when a wider valid lifetime is demonstrated.
- Reviewer intent: Identify avoidable repeated analysis setup and teardown, then amortize it only across a lifecycle boundary shown to be both useful and safe.
- Desired quality: Low compiler-analysis overhead supported by measurements rather than assumed lifecycle widening.
- Rationale: Repeated setup and teardown can add compiler-time cost, but the historical thread did not establish the final placement or quantify the overhead. The frozen current-source search found no exact project API hit, while the available SCEV and compile-time material supports only the general need to measure analysis cost.
- Scope: An analysis phase that iterates over functions and performs SCEV setup and teardown for each iteration. No current project implementation was verified, so the card identifies a measurement target rather than prescribing a placement.
- Applies by paths: `hcc1/ipa-array-remap.cc`, `hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `cfun`, `scev_finalize`, `scev_initialize`
- Applies by change_kinds: `implementation`
- Checks:
  - Instrument or count scev_initialize and scev_finalize calls for representative inputs containing one and many processed functions.
  - Measure the affected pass with compiler timing or profiling before treating the repeated lifecycle as material overhead.
  - Prototype the narrowest enclosing lifetime and run checking builds plus affected loop and IPA tests before accepting it.
- Counterexamples:
  - Do not widen the lifecycle when only one function is processed or measurement shows setup cost is immaterial.
  - Per-function setup remains appropriate when initialization deliberately resets function-specific state required for isolation.
- Taste dimensions: `evidence_for_cost_decisions`
- Source intents: `hgcc-plugin:63087:d3c50f07_7a459cd5`
- Related cards: `HG-EXP-E19C45D8B8550372`

## `HG-EXP-6225DDE5A3BB49DA` - Audit Repeated Dominator Rebuilds Across Safe Deferral Windows

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Exploratory, evidence-gated performance review: do not require deferral without material repeated cost and a proven consumer-free window. If repair is moved, correct invalidation, no-change handling, and final dominance state are required.`.
- Judgment: When a pass fully rebuilds dominators after each of several CFG-changing candidates or chains, count and profile the rebuilds, then defer repair to the latest safe point only if the repeated cost is material and no intermediate operation requires fresh dominance information.
- Reviewer intent: Challenge repeated whole-function dominator rebuilding while preserving every intermediate dominance requirement and requiring workload evidence before changing correct repair placement.
- Desired quality: Correctly timed dominance maintenance with low CFG-transformation overhead and no speculative recomputation change unsupported by measurement or dependency analysis.
- Rationale: Repeated function-wide repair can duplicate work, but deferral is safe only across an interval with no dominance-dependent legality check, placement decision, or traversal. Typical workloads may transform only one unit, making per-unit rebuilding immaterial, and no exact current-source implementation was found. The evidence therefore supports an audit question and conditional optimization, not a general assertion that existing placement is inefficient.
- Scope: C++ CFG passes that can transform multiple candidates or chains within one function and currently perform a full dominator repair between units. The judgment is limited to measuring repeated work and proving a consumer-free deferral window; it does not establish a current API or universal repair schedule.
- Applies by paths: `hcc1/*.cc`, `hcc1/ipa-branch-reorder.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`
- Applies by keywords: `CDI_DOMINATORS`, `calculate_dominance_info`, `free_dominance_info`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate every handler that can change blocks or edges and verify that each successful mutation updates any batch-level change flag used to guard final repair.
  - Instrument or inspect the pass to count transformed candidates or chains and full dominator rebuilds for representative and adversarial inputs.
  - Profile a multi-unit workload to determine whether recomputation is a material part of pass time.
  - Search the entire interval between the first possible mutation and proposed final repair for every dominance query or transformation whose legality, placement, or traversal depends on fresh dominators.
  - Exercise a function containing multiple transformable units under a checking build and verify the final CFG and dominance information.
  - Measure repair invocations before and after a proposed change to confirm that it removes repeated work rather than merely relocating it.
- Counterexamples:
  - Repair must occur earlier when a later candidate uses dominance information for legality, placement, or traversal.
  - No repair should run when the batch makes no CFG change.
  - A supported incremental repair may be preferable when it is cheaper and supplies information required between mutations.
  - Per-chain recomputation is reasonable when one chain is typical and its cost is immaterial.
- Taste dimensions: `evidence_for_cost_decisions`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63087:d833bebe_ba134930`, `hgcc-plugin:63281:f1491c9e_654d678a`
- Related cards: `HG-EXP-7CC6D49635A142CA`, `HG-EXP-AEEC57BAA5894863`, `HG-EXP-E79B2AB6DFC8120A`

## `HG-EXP-63B4F4112510BF53` - Use inline vector capacity only for a proven small bound

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `advisory unless allocation or footprint requirements make the trade-off mandatory`.
- Judgment: For a scope-local auto_vec with a proven small maximum occupancy, consider an inline capacity that covers that bound; derive the capacity from all reachable pushes and account for element size and hot-path cost rather than copying a convenient constant.
- Reviewer intent: Expose and exploit a genuinely tiny collection bound without turning one observed execution shape into an unsupported invariant.
- Desired quality: Low-allocation temporary storage whose inline capacity is justified by reachable occupancy and acceptable stack cost.
- Rationale: A justified inline capacity can avoid routine heap allocation while retaining automatic cleanup and growth behavior. An unproven or oversized capacity can instead waste stack space, conceal an incorrect bound, or add cost where allocation was already rare.
- Scope: Small, non-escaping temporary GCC vectors with a locally provable occupancy bound. Current examples demonstrate inline-capacity syntax but do not establish that any particular capacity is optimal, so the capacity choice remains an evidence-dependent heuristic.
- Applies by paths: `gcc/*.cc`, `gcc/tree-loop-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `auto_vec`, `safe_push`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate every push, append, and conditional insertion on every path and prove the maximum simultaneous element count used to select the inline capacity.
  - Calculate the inline byte footprint from element size and capacity, considering recursion, nesting, and the frequency with which the declaration is instantiated.
  - Test occupancy at the claimed bound and, when exceeding it is legal, immediately above the bound to verify correct fallback growth.
  - If the code is hot or the normalization adds work, compare allocation counts or representative runtime before and after the capacity change.
- Counterexamples:
  - The collection size depends on input or loop structure and has no small proven maximum.
  - Elements are large or the declaration is deeply nested or recursive, making the proposed stack footprint undesirable.
  - The path is cold and measurements show no meaningful allocation benefit.
  - The collection's storage must escape or remain stable under an ownership contract incompatible with the scoped container.
- Taste dimensions: `explicit_invariants`, `evidence_for_cost_decisions`
- Source intents: `hgcc:63074:9d7fa1df_942c224e`
- Related cards: `HG-EXP-5378BF1A4BDBEB99`, `HG-EXP-7C86A0CF71BD98F9`

## `HG-EXP-650DFCDDD3B1AFE5` - Use the existing unroll budget as the policy source of truth

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Accepted design suggestion favoring the existing policy mechanism unless contrary evidence is supplied.`.
- Judgment: When the only requested difference is the maximum permitted unrolled size, express it through the established configurable instruction budget rather than a second bypass path.
- Reviewer intent: Keep permitted unrolled size explicit and configurable through the established budget rather than a parallel bypass path.
- Desired quality: One inspectable and tunable source of truth for loop-unroll size policy.
- Rationale: Parallel mechanisms for disabling the same guard can diverge across callers and make compile-time and code-size policy difficult to audit. Current source shows the budget defined as an optimization parameter, consumed by the legality helper, and tunable for a target; it does not establish that the parameter can represent every future policy.
- Scope: Loop-unroll changes where a caller's only special requirement is a different maximum instruction count. Current evidence supports the existing budget channel but not its adequacy for unrelated policies.
- Applies by paths: `gcc/tree-ssa-loop-*.cc`, `gcc/tree-ssa-loop-manip.cc`, `gcc/loop-unroll.cc`, `gcc/config/*/*.cc`, `gcc/params.opt`
- Applies by languages: `c++`, `gcc-option`
- Applies by ir: `LOOP`, `SSA`, `TARGET`
- Applies by keywords: `can_unroll_loop_p`, `no_cost_model`, `param_max_unrolled_insns`
- Applies by change_kinds: `implementation`, `option`, `interface`
- Checks:
  - Trace every read and write of the unroll instruction budget in the changed scope and identify any early return that bypasses it.
  - Test estimates below, at, and above the configured threshold and verify that the helper's result changes at the documented boundary.
  - For caller- or target-specific tuning, show whether setting the existing parameter reaches the requested path without weakening other legality checks.
- Counterexamples:
  - The requested behavior is unrelated to final loop size, such as a distinct unsupported CFG form or iteration-count legality condition.
  - Changing the shared parameter would affect unrelated transformations while a documented per-invocation policy is required.
- Taste dimensions: `evidence_for_cost_decisions`, `reuse_existing_abstractions`
- Source intents: `hgcc:62809:86e1fb75_52496b5c`
- Related cards: `HG-EXP-8F2B9906E0A04718`

## `HG-EXP-675BA4DAF13D8D41` - Require Hardware Evidence for Resource Substitution

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `verification required before accepting the model assumption`.
- Judgment: Before accepting a cost model that substitutes one finite hardware resource for another, require evidence for the substitution direction and ratio and restrict it to targets that support that behavior.
- Reviewer intent: Ensure that a target cost model's resource-exchange rule represents supported microarchitectural behavior rather than a convenient arithmetic assumption.
- Desired quality: Target profitability decisions grounded in documented resource constraints and correctly gated processor capabilities.
- Rationale: An unsupported exchange ratio can distort entry counts and profitability even when the bookkeeping is internally consistent. Available authoritative evidence establishes only that scheduling models use target-specific resource constraints, while current verification found no exact source hit for this particular substitution rule.
- Scope: Target operation-cache cost models that exchange instruction slots for immediate-storage capacity.
- Applies by paths: `gcc/config/i386/i386-features.cc`, `gcc/config/*/*.cc`, `gcc/config/*/*.md`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `insn_convert`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate a processor manual, tuning specification, pipeline description, or established target hook that states the substitution behavior and ratio.
  - Check the units and direction of the documented exchange against the implementation's arithmetic.
  - Enumerate supported processors and options, then verify that unsupported targets cannot activate the rule.
  - Test at least one supported and one unsupported processor configuration and compare the modeled capacity decision.
- Counterexamples:
  - The calculation is a dimension-preserving algebraic identity rather than a claim that hardware resources can substitute for one another.
  - An existing target hook already supplies a documented per-processor ratio and the new code merely consumes that established value unchanged.
- Taste dimensions: `evidence_for_cost_decisions`
- Source intents: `hgcc:62082:1907b7fa_3cd63672`
- Related cards: `HG-EXP-11D2B50978E0BA7B`, `HG-EXP-4D3E7AA85B1DC2B7`, `HG-EXP-4E099BC1381463C1`, `HG-EXP-CE4C34490321DAD6`

## `HG-EXP-69D30EB9D6E0084B` - Delay loop-body acquisition until it is needed

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Recommended when it removes avoidable work; cleanup remains required on every path after acquisition.`.
- Judgment: When get_loop_body feeds only a later scan, run cheaper body-independent rejection checks first, then acquire the body immediately before its first use and release it on every subsequent exit.
- Reviewer intent: Avoid constructing and owning a loop-body array for candidates that body-independent checks can reject first.
- Desired quality: Short resource lifetimes, complete cleanup, and no avoidable loop-body construction on rejection paths.
- Rationale: Early acquisition performs avoidable work for rejected loops and extends explicitly managed storage across more exit paths. Current source confirms get_loop_body remains available and shows a caller pairing it with free, but the excerpts do not establish its cost or ownership pattern for every caller; the placement judgment therefore remains limited to the evidenced early-rejection shape.
- Scope: GCC loop-analysis routines with body-independent early rejections before a get_loop_body-backed scan.
- Applies by paths: `gcc/tree-ssa-tensor-hoist.cc`, `gcc/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`
- Applies by keywords: `get_loop_body`, `free`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the acquired body value to its first use and list every preceding rejection check; verify that none of those checks consumes the body.
  - Enumerate every return, failure, and success path after acquisition and confirm that each releases the body or transfers ownership to an automatic owner.
  - Move acquisition immediately before first use in a proposed rewrite, then compare call counts or compiler timing on inputs rejected by the earlier checks.
  - Run checking and affected loop tests to confirm that changing the acquisition point does not alter validation order or traversal results.
- Counterexamples:
  - Do not delay acquisition when an earlier validation step genuinely needs the body.
  - No placement change is needed when an established lazy or RAII owner already avoids construction and guarantees cleanup across every exit.
  - Moving acquisition is counterproductive if it causes repeated construction on paths that reuse the same body.
- Taste dimensions: `ownership_clarity`, `evidence_for_cost_decisions`
- Source intents: `hgcc:59832:38d2c491_c429dd15`
- Related cards: `HG-EXP-44B13CAB6942B3DC`, `HG-EXP-80773E776AC54F94`

## `HG-EXP-6A126871B931B2E0` - Do Not Hide Target Tuning in Source Literals

- Lifecycle: `active`; kind: `heuristic`; generality: `gcc_domain`; enforcement: `Manual design review requiring either a supported control mechanism or a documented invariant and evidence.`.
- Judgment: Treat a hardware-dependent performance constant as a target query, cost-model input, option, or validated parameter rather than an unexplained source literal, unless it is a true algorithmic invariant.
- Reviewer intent: Classify hardware-sensitive performance values as target facts, cost-model inputs, or experimental controls and expose them through the appropriate existing mechanism.
- Desired quality: Portable, reproducible optimization behavior whose target assumptions and tuning inputs can change without unrelated source edits.
- Rationale: A baked-in hardware assumption can be wrong for another target, while source edits and rebuilds make experimental comparisons difficult to reproduce. Although the frozen source contains no exact setting hit, the authoritative checklist directly favors target hooks, cost models, options, or parameters over unexplained target-independent heuristic constants.
- Scope: Compiler optimizations containing target-sensitive or experimentally varied heuristic constants that influence profitability or transformation shape.
- Applies by paths: `hcc1/include/aremap-utils.h`, `**/*remap*.cc`, `**/*remap*.h`, `gcc/tree-*.cc`, `gcc/ipa-*.cc`, `**/*.opt`
- Applies by languages: `c++`, `gcc-option`
- Applies by ir: `TARGET`, `IPA`
- Applies by keywords: `L1_SET_WAYS`
- Applies by change_kinds: `implementation`, `interface`, `option`, `test`
- Checks:
  - Classify each new performance constant as a mathematical invariant, target property, cost heuristic, or experiment knob.
  - Search existing target hooks, cost models, options, and parameters for the same property before adding a new control surface.
  - For a user-settable value, verify its range validation, default, documentation, and behavior at at least two valid values and one invalid value.
  - For a target-derived value, verify that different supported targets can supply the relevant property without editing the optimization.
  - Record performance or profitability evidence for the default and confirm that changing the value does not bypass legality checks.
- Counterexamples:
  - A mathematical bound required for correctness should remain an explicit invariant rather than a tuning parameter.
  - A value already derived reliably from an existing target hook does not need a duplicate user option.
  - A stable on-disk format constant is not a performance heuristic merely because it is numeric.
- Taste dimensions: `evidence_for_cost_decisions`, `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63087:f428b0f1_61b69a28`
- Related cards: `HG-EXP-11D2B50978E0BA7B`, `HG-EXP-1BA4E3CEB2AE3499`, `HG-EXP-1DA1AE827D91605E`, `HG-EXP-2ECB9C40D913B72B`, `HG-EXP-A047CB20B000D5B9`

## `HG-EXP-72F65CD3742308B6` - Do not hoist a PHI edge index without an ordering contract

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Minor optimization question contingent on a proven IR invariant.`.
- Judgment: Treat a predecessor's argument index as PHI-local unless the current IR contract and verification demonstrate that every PHI in the block uses the same predecessor-to-position mapping.
- Reviewer intent: Avoid repeated PHI argument scans only when a current IR invariant proves that one predecessor index is valid for every PHI being processed.
- Desired quality: Efficient PHI traversal that preserves the correct predecessor-to-argument mapping.
- Rationale: Hoisting may save repeated scans, but reusing the wrong index selects the wrong PHI operand. The historical discussion raised the possibility of differing positions and retained the per-PHI search. Current reference material documents indexed access but no shared-ordering guarantee, and verification found no exact current-source hit establishing one.
- Scope: C++ loop and SSA plugin refactors that propose computing one predecessor or latch argument index for multiple PHIs in a basic block.
- Applies by paths: `plugin/hcc1/tree-ssa-loop-matrix-exp.cc`, `plugin/hcc1/tree-ssa-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`, `PHI`, `SSA`
- Applies by keywords: `gimple_phi_arg_edge`, `gimple_phi_num_args`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Inspect the current PHI representation and construction contract for an explicit block-wide predecessor ordering guarantee.
  - For every PHI in the target block, enumerate each index and gimple_phi_arg_edge result and compare the target predecessor's position.
  - Before hoisting, add a checking assertion or focused regression covering multiple PHIs and multiple predecessors.
  - Measure or otherwise demonstrate that the repeated scan matters only after legality is established; retain the clearer per-PHI lookup when the gain is unsupported.
- Counterexamples:
  - A verified current contract plus an assertion that all processed PHIs share the same ordering can justify computing the index once.
  - When PHIs can order incoming edges differently, or the guarantee is unverified, the per-PHI search is required despite its repeated cost.
- Taste dimensions: `evidence_for_cost_decisions`, `explicit_invariants`
- Source intents: `hgcc:61073:d4b4e5a9_84465ec6`
- Related cards: `HG-EXP-2C1A5EAA20C5473F`, `HG-EXP-69D96D7545DDB96E`, `HG-EXP-DC1CDF91C333C7DC`, `HG-EXP-E9D86AA5934BCE9C`

## `HG-EXP-7546D5583E0BE57D` - Demand balanced evidence for widened vector size buckets

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Inquiry only: request a balanced profitability justification, but do not mandate a narrower implementation from store count alone.`.
- Judgment: Treat widening a fixed-width vector memory-operation size bucket as a profitability question whenever smaller inputs execute the wider schedule; justify it with evidence covering both dispatch savings and the added resource costs.
- Reviewer intent: Challenge widened size buckets when saved dispatch work may be offset by extra memory operations or live vector state, and request target- and workload-aware evidence.
- Desired quality: Performance decisions that account for dispatch cost, exposed parallelism, executed stores, register pressure, boundary lengths, and target behavior together.
- Rationale: A wider bucket can reduce branching and expose more parallel work, but smaller members of the bucket can execute unnecessary stores and extend vector live ranges. The frozen upstream search found no exact implementation match, so this is an evidence request for analogous patch shapes rather than a claim about a current GCC path or a presumption that fewer stores always wins.
- Scope: Fixed-width or unrolled vector implementations of memory operations where a size bucket deliberately executes a wider schedule for a smaller subrange.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `TARGET`
- Applies by keywords: `memset`
- Applies by change_kinds: `implementation`
- Checks:
  - List every affected size subrange before and after the change, then count dispatch comparisons, vector stores, and simultaneously live vector values for each subrange.
  - Inspect generated code and benchmark the affected boundary lengths on each supported target using a representative size and alignment distribution.
  - Check whether an existing target hook or cost model captures the trade-off; if not, identify the evidence supporting a target-independent cutoff.
- Counterexamples:
  - Do not reject a wider schedule merely because it performs more stores when target measurements show that reduced dispatch and greater parallelism produce a stable net benefit.
  - Do not apply this question to a bucket change that performs no additional work or consumes no additional live resources for the smaller lengths.
- Taste dimensions: `evidence_for_cost_decisions`, `explicit_invariants`
- Source intents: `hgcc-plugin:63281:2951ac9b_756c2faa`
- Related cards: `HG-EXP-1F4B9230B6F6916A`, `HG-EXP-35ED8DDA96DED5CC`, `HG-EXP-E945B963D35DEBE6`

## `HG-EXP-76062C87C6925513` - Require an independent basis for repeated profitability gates

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Clarification challenge: require a distinct cost explanation or remove or consolidate the gate; a demonstrated distinction satisfies the review.`.
- Judgment: When a loop transformation applies more than one profitability rejection to the same candidate, each gate should represent a demonstrably distinct cost; otherwise remove or consolidate the redundant gate.
- Reviewer intent: Determine whether adjacent profitability gates price distinct effects, requiring removal or evidence instead of accepting duplicated heuristics.
- Desired quality: A coherent, evidence-backed profitability model in which every rejection gate represents a distinct cost.
- Rationale: Equivalent gates increase compiler complexity and can reject profitable loops. A separate gate is justified when it measures overhead absent from the earlier alternative, such as additional statements or memory traffic. The current-source search found no exact implementation, so this remains a narrowly scoped review question rather than a claim about current upstream behavior.
- Scope: Loop-optimization code with multiple cost comparisons for the same transformation decision, especially comparisons between promoted and alternative versions. The frozen current-source search found no exact implementation, so the card asks for evidence and does not assert that current upstream code contains the duplication.
- Applies by paths: `**/tree-loop-*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `new_count`, `old_count`
- Applies by change_kinds: `implementation`
- Checks:
  - List each profitability rejection in execution order, expand its operands into named cost components, and compare the component sets and thresholds.
  - Add or identify a loop whose buffer or data-reference overhead changes only the later decision, then inspect pass dumps or temporary counters to confirm that the gates produce different outcomes.
  - Temporarily bypass the later gate and run focused optimization tests; if no independently justified case changes, treat the gate as redundant.
- Counterexamples:
  - A later gate that prices buffer creation and memory traffic absent from an earlier unrolled-alternative estimate is not redundant merely because both compare counts.
  - A legality guard and a profitability guard at different phases are not duplicate cost gates even when they reject some of the same loops.
- Taste dimensions: `evidence_for_cost_decisions`, `nonredundant_heuristics`
- Source intents: `hgcc-plugin:63331:7c3c064c_40d5269a`
- Related cards: `HG-EXP-19DFFB401489F784`, `HG-EXP-61D56F0D8DC55290`, `HG-EXP-9CB1335F21A6AA68`, `HG-EXP-B216C0EE7D7055AE`, `HG-EXP-C3663F165E15284D`, `HG-EXP-E6EAB9785FABD1EB`

## `HG-EXP-7CC6D49635A142CA` - Repair localized dominance effects without sacrificing validity

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `advisory optimization; valid dominance information remains a blocking requirement`.
- Judgment: Prefer incremental dominance repair after localized, well-understood CFG mutations only when every affected relationship can be enumerated and verified; otherwise discard or recompute dominance information conservatively.
- Reviewer intent: Avoid whole-function dominance reconstruction after local CFG edits when the affected relationships can be repaired and verified precisely.
- Desired quality: Low CFG-transformation overhead with dominance information that remains correct for every downstream consumer.
- Rationale: Global reconstruction can perform substantially more work than a local edit requires, but stale or incorrectly repaired dominance data is a correctness defect. The historical optimization was accepted as deferrable, and no exact current-source implementation hit was found, so incremental maintenance is not mandatory without a concrete correctness and cost case.
- Scope: Localized GIMPLE CFG mutations for which affected dominator relationships can be enumerated. With no exact current-source hit, full recomputation remains the safe baseline until both correctness and cost are demonstrated.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-tensor-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `SSA`
- Applies by keywords: `CDI_DOMINATORS`, `dominated_by_p`, `get_immediate_dominator`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate each added, removed, and redirected CFG edge and identify the dominator nodes whose immediate-dominator relationship can change.
  - In a checking or diagnostic build, compare the incrementally repaired dominator relation with a clean full recomputation across representative CFG shapes.
  - Run CFG, SSA, and dominance verification immediately after the mutation boundary and before any downstream analysis consumer.
  - Measure pass compile time on sufficiently large functions before replacing a full recomputation; retain the simpler rebuild if the saving is immaterial.
- Counterexamples:
  - The transformation rewrites broad or data-dependent regions, making the complete set of affected dominators difficult to prove.
  - A full recomputation is required by the current analysis contract or is cheaper and clearer than maintaining a complex incremental repair.
- Taste dimensions: `evidence_for_cost_decisions`, `preserve_analysis_correctness`
- Source intents: `hgcc:59832:78ce53ab_a25769e7`
- Related cards: `HG-EXP-6225DDE5A3BB49DA`

## `HG-EXP-82E8A9614965E77B` - Reject independent ineligibility before avoidable loop analysis

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory refactoring recommendation; apply more strongly only when the avoidable work is materially costly or the existing ordering obscures a correctness precondition, and require proof that behavior and cleanup are preserved.`.
- Judgment: Evaluate a conclusive loop-eligibility guard before traversal, allocation, or analysis when the guard uses only already-available facts and moving it cannot bypass required behavior or cleanup.
- Reviewer intent: Make loop-transformation eligibility order explicit and avoid traversal or analysis that cannot affect the decision, without suppressing validation, observable behavior, diagnostics, or cleanup.
- Desired quality: Auditable, fail-fast eligibility control flow that avoids unnecessary work while preserving behavior and resource safety.
- Rationale: Front-loading an independent rejection exposes the decision boundary and avoids work for an already-ineligible loop. Reordering is unsafe when later work supplies predicate facts, validates input, produces observable output, or establishes cleanup obligations. No exact current implementation match was verified, so the judgment remains limited to analogous loop-pass pipelines.
- Scope: Loop-transformation eligibility routines with an independent input or shape predicate followed by collection traversal, allocation, body acquisition, or data-reference analysis; excludes predicates that require those results and reorderings that bypass validation, observable effects, or cleanup.
- Applies by paths: `hcc1/*loop*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `loop_type_promotion`, `precision_count_map`
- Applies by change_kinds: `implementation`
- Checks:
  - List every eligibility guard and the facts it consumes; verify that any moved guard uses only values already available and unchanged at the earlier point.
  - Order guards based only on existing loop or CFG metadata before checks that depend on body, dependence, data-reference, or traversal results.
  - Trace allocations, loop-body acquisition, data-reference analysis, and collection traversal to confirm that an already-ineligible loop skips the avoidable operations.
  - Inspect the deferred work and its callees for mutation, validation, logging, dump output, side effects, and diagnostics that rejected inputs must still receive.
  - Verify every early-return and failure path still performs cleanup required by work completed before the return.
  - Trace a rejected input before and after reordering and confirm that its result and required diagnostics remain unchanged.
  - Exercise a structurally ineligible loop and use an existing dump, counter, or call trace to confirm that the deferred analysis or traversal does not run.
- Counterexamples:
  - The traversal validates malformed entries or emits required per-entry diagnostics even when transformation is impossible.
  - The rejection predicate depends on counts or state accumulated by the traversal.
  - The guard depends on dependence, data-reference, or body facts produced by the preceding analysis.
  - Moving the return would bypass cleanup for resources acquired by an earlier phase.
  - A no-exact-hit current-source record does not prove that the historical implementation pattern persists or is absent.
- Taste dimensions: `diagnostic_precision`, `explicit_invariants`, `performance_awareness`
- Source intents: `hgcc-plugin:63331:04f73a35_86915382`, `hgcc-plugin:63331:35bedacc_ffa6a705`
- Related cards: `HG-EXP-336B3A14609490B1`, `HG-EXP-EE5AC7433DD9F71D`, `HG-EXP-F8B1EBC3E9640823`

## `HG-EXP-8EC3A285D1AA569C` - Stop monotonic walks at an irreversible result

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory efficiency and clarity improvement after monotonicity and absence of required remaining work are proved.`.
- Judgment: When a traversal's classification changes monotonically and later elements cannot restore success, exit as soon as failure becomes conclusive.
- Reviewer intent: Make terminal decisions visible and avoid needless compiler traversal after no later element can change the result.
- Desired quality: Clear and efficient control flow with prompt exit after a conclusive classification failure.
- Rationale: Continuing after an irreversible negative result consumes compile time and obscures the decisive condition without improving the result. Current-source matches for array_index occur in unrelated BPF and JSON code and do not verify a comparable monotonic walk, so this remains a narrow historical taste judgment rather than a claim about current GCC code.
- Scope: Nested array-reference classification walks in tree-SSA hoisting code whose negative state is monotonic.
- Applies by paths: `gcc/tree-ssa-*-hoist.cc`, `gcc/tree-ssa-tensor-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `array_index`
- Applies by change_kinds: `implementation`
- Checks:
  - Find every assignment to the classification state and prove that no transition after failure can restore success.
  - Inspect the remainder of the loop for required side effects, cleanup, diagnostics, or data collection before introducing an early exit.
  - Compare return values and observable effects with and without an immediate break or return for both matching and mismatching inputs.
  - Use a deeply nested input with an early mismatch and confirm that no later elements are visited after the decision becomes terminal.
- Counterexamples:
  - Do not exit early when a later element can restore, override, or refine the classification.
  - Retain traversal needed for cleanup, diagnostics, validation of all elements, or other observable side effects even after the primary flag becomes false.
- Taste dimensions: `evidence_for_cost_decisions`, `minimal_control_flow`
- Source intents: `hgcc:59832:994a35bb_0fc31676`
- Related cards: `HG-EXP-E9D86AA5934BCE9C`

## `HG-EXP-9CB1335F21A6AA68` - Weigh both cost and benefit in mixed-width promotion

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `substantive modeling concern; require the trade-off to be addressed without prescribing a formula`.
- Judgment: For mixed-width pre-vectorization type promotion, treat an absolute count alone as a weak profitability justification; review separately the operations that incur promotion work and the width populations expected to supply vectorization benefit.
- Reviewer intent: Challenge an absolute-count profitability rule and require the mixed-width promotion decision to reflect both added promotion work and expected vectorization benefit across the width populations.
- Desired quality: A plugin-local profitability decision that represents the mixed-width trade-off instead of treating one absolute operation count as sufficient evidence.
- Rationale: Reducing a width distribution to one total loses which population pays the added promotion cost and which contributes the expected benefit, so different width mixes can receive the same decision despite different trade-offs. The reply reports a revised model, but the supplied diff and current-source record do not show that formula; the generic verification sources do not establish it either.
- Scope: The profitability predicate in a plugin-local pre-vectorization type-promotion implementation when a patch summarizes multiple operation widths into a count; excludes generic loop passes, target code, testsuite changes, and transformation legality.
- Applies by paths: `hcc1/*type-promotion*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `precision_count_map`, `TYPE_PRECISION`
- Applies by change_kinds: `implementation`, `new_file`
- Checks:
  - Inspect the changed profitability predicate and record which width populations contribute to its count or score.
  - Identify separately the operations expected to incur added promotion work and the populations expected to provide vectorization benefit; check that the decision is not based only on one undifferentiated absolute count.
  - Compare two hypothetical mixed-width distributions with the same aggregate count but different proportions to determine whether the proposed decision can distinguish their trade-offs.
  - If a reply says the model was revised, review the actual formula in the patch before concluding that the concern is resolved.
- Counterexamples:
  - Do not mandate a ratio: the review offered it as one possible model, and another explained formulation may represent the trade-off.
  - A single-width loop has no mixed-width population trade-off and is outside this lesson.
  - A correctness or legality rejection is not evidence about the quality of this profitability model.
- Taste dimensions: `evidence_for_cost_decisions`, `cost_benefit_alignment`
- Source intents: `hgcc-plugin:63331:f3769fec_e6fa8e2d`
- Related cards: `HG-EXP-19DFFB401489F784`, `HG-EXP-76062C87C6925513`, `HG-EXP-B216C0EE7D7055AE`, `HG-EXP-EE5AC7433DD9F71D`, `HG-EXP-F93D00FE19B180A2`

## `HG-EXP-AA7F3DA852D9FE09` - Reuse an analysis result only while its state is current

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `advisory review question`.
- Judgment: When a later loop-analysis phase derives an SCC value that may already be available, first prove that the earlier value describes the unchanged graph and numbering; reuse it if so, otherwise refresh or recompute it.
- Reviewer intent: Determine whether a later SCC consumer can reuse an earlier result instead of rescanning a dependence graph, while requiring proof that both results refer to the same graph state and numbering.
- Desired quality: Efficient analysis with one authoritative derivation of shared state and explicit invalidation boundaries.
- Rationale: A redundant traversal adds compiler cost and creates derivations that can drift, but reusing stale analysis can misclassify partitions after graph mutation or SCC renumbering.
- Scope: Loop-analysis changes that carry SCC results across dependence-graph phases. Frozen-source matches cover generic store_stmt identifiers outside this patch shape and do not establish slp_scc_num, the historical rescan, or result validity, so the reviewed data flow must supply the proof.
- Applies by paths: `gcc/*loop*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `slp_scc_num`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every definition of the candidate SCC value and every graph mutation or SCC recomputation between its definition and use; verify that the earlier definition dominates the use.
  - Compare the graph identity, graph generation, and SCC-numbering convention at the two derivation points rather than assuming equal types imply equal state.
  - Inspect the diff for a second vertex scan or SCC derivation and remove it only after the state-equivalence proof succeeds.
  - Exercise cases that mutate and do not mutate the dependence graph, then compare the resulting partition decisions or detailed dumps.
- Counterexamples:
  - The earlier value was computed before vertex insertion, edge mutation, graph rebuilding, or SCC renumbering; recomputation is then required.
  - The similarly named earlier value describes a different graph, partition, or analysis phase, so reuse would conflate distinct state.
- Taste dimensions: `evidence_for_cost_decisions`, `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:62809:295bae62_c9e06a37`
- Related cards: `HG-EXP-17CDDB42C24FC45F`, `HG-EXP-F025C5BC45E6684C`

## `HG-EXP-AEEC57BAA5894863` - Prove an analysis refresh redundant before removing it

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Evidence-gated performance review: question apparent redundancy, but retain the analysis when producer-consumer evidence shows downstream recomputation is incomplete.`.
- Judgment: Treat an apparently redundant analysis refresh as removable only after tracing what metadata it produces, what intervening transformations invalidate, and whether downstream recomputation restores every field the consumer reads. Retain or narrow the refresh when missing metadata demonstrably changes the optimization result.
- Reviewer intent: Avoid redundant analysis cost while retaining metadata that a downstream optimization actually needs.
- Desired quality: Explicit analysis ownership, minimal recomputation, and preservation of consumer-required loop metadata.
- Rationale: Repeated whole-function analysis can increase compile time and obscure ownership, but deleting an earlier refresh can lose cached bounds that a later consumer does not reconstruct. The historical cleanup request was reversed after producer-consumer evidence favored retention. Current-source verification found no exact pipeline hit, so that outcome is not a claim about current upstream behavior.
- Scope: An apparently redundant whole-function loop-analysis refresh before a downstream consumer that may not reconstruct all cached metadata after intervening CFG or SSA changes; the exact current pipeline is not verified.
- Applies by paths: `hcc1/tree-*.cc`, `hcc1/tree-small-loop-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `estimate_numbers_of_iterations`
- Applies by change_kinds: `implementation`
- Checks:
  - Name every metadata field produced by the early analysis and every corresponding field read by the downstream consumer.
  - Compare the later recomputation's write set with the consumer's read set, including cached upper-bound fields and unknown-state markers.
  - Trace intervening CFG and SSA changes and identify where analysis results become invalid or cease to be rediscoverable.
  - Disable or remove the early refresh in a controlled comparison, then inspect downstream dumps and tests for changed trip-count recognition or unrolling.
  - Measure or otherwise bound the compile-time cost of retaining the refresh, and prefer a narrower computation when it preserves the same required metadata.
- Counterexamples:
  - When downstream analysis authoritatively reconstructs every consumed field after the last invalidating transformation, the earlier whole-function refresh is redundant.
  - Evidence that one cached field matters does not justify retaining unrelated analysis work when a narrower supported query can produce that field.
- Taste dimensions: `evidence_for_cost_decisions`, `ownership_clarity`
- Source intents: `hgcc-plugin:63219:5d2ba700_4df43913`
- Related cards: `HG-EXP-6225DDE5A3BB49DA`, `HG-EXP-C10AC0B592B0320D`, `HG-EXP-E6EAB9785FABD1EB`

## `HG-EXP-B216C0EE7D7055AE` - Test the fallback case of enabling optimizations

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Blocking profitability question with implementation latitude; a reliable gate or credible fallback-path evidence can discharge it.`.
- Judgment: Before accepting a pre-vectorization transformation whose added work is repaid only by later vectorization, require either a reliable gate for that outcome or measurements and tests showing acceptable behavior when vectorization is rejected.
- Reviewer intent: Require evidence that a speculative enabling transformation remains profitable when its downstream optimization does not fire.
- Desired quality: No uncompensated generated-code or compile-time regression on the fallback path.
- Rationale: Promotion, buffering, narrowing, and bookkeeping can remain after vectorization fails, leaving cost without benefit. Verification found no exact upstream API hit, and the historical evidence did not establish that a strengthened screening proxy predicts eventual vectorization, so this remains a narrow, unresolved profitability question.
- Scope: Speculative GIMPLE loop transformations performed before vectorization whose expected benefit depends on vectorization succeeding.
- Applies by paths: `hcc1/tree-loop-type-promotion.cc`, `**/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `vectorization`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - List the operations and compile-time analyses added before downstream vectorization and identify which costs remain if it rejects the loop.
  - Construct representative eligible-looking loops for which downstream vectorization is deliberately rejected, then compare generated code and runtime with the transformation disabled.
  - Measure compile-time and generated-code effects for both vectorized and unvectorized cases rather than using trigger frequency alone.
  - Validate any proposed screening proxy with positive, negative, and boundary cases and record false-positive cases where it admits an unvectorized loop.
- Counterexamples:
  - The enabling transformation is independently profitable even when no downstream vectorization occurs, and measurements demonstrate that result.
  - A proven precondition or shared analysis guarantees that every transformed loop reaches the downstream optimization.
  - The transformation is cost-neutral on the rejected path and tests establish that no added work survives.
- Taste dimensions: `evidence_for_cost_decisions`, `test_oracle_quality`
- Source intents: `hgcc-plugin:63331:14ce4643_86fc60ca`
- Related cards: `HG-EXP-76062C87C6925513`, `HG-EXP-9CB1335F21A6AA68`, `HG-EXP-C3663F165E15284D`, `HG-EXP-EE5AC7433DD9F71D`

## `HG-EXP-B3952A1D420A7A63` - Put cheap necessary exclusions before repeated set lookups

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `targeted performance recommendation after the semantic implication is proved`.
- Judgment: In a frequently executed GIMPLE traversal, test a cheap necessary condition before probing a hash set when failure of that condition proves membership irrelevant and reordering the checks cannot change the result.
- Reviewer intent: Avoid accumulating needless hash probes in a frequently executed IR traversal when a cheaper condition can soundly exclude irrelevant statements first.
- Desired quality: Lower compiler traversal cost without changing membership decisions or transformation results.
- Rationale: A small avoidable probe can become material when repeated for many operands and statements. The ordering is sound only if the preliminary condition is genuinely necessary; current-source verification found no exact candidate API, so both the implication and the hotness must be demonstrated in the changed code.
- Scope: Repeated GIMPLE operand or statement traversal in loop-pass implementations where virtual-use absence is proposed as a necessary exclusion before a tracked-object lookup. No exact current upstream implementation was verified.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `VUSE`
- Applies by change_kinds: `implementation`
- Checks:
  - Prove for every handled statement kind that absence of the virtual-use signal makes tracked-set membership irrelevant.
  - Count or instrument hash probes before and after reordering on a representative large function and confirm that the early exclusion removes repeated work.
  - Run the affected testsuite subset and compare relevant dumps or collected results before and after the reorder to establish semantic equivalence.
  - Inspect the preliminary check itself for hidden analysis, allocation, or repeated traversal costs that could make it more expensive than the lookup.
- Counterexamples:
  - Do not short-circuit when set membership can affect the result even without a virtual use.
  - A cold path with one lookup does not justify complicating otherwise clearer code without measured or evident benefit.
  - A preliminary condition that performs comparable analysis or has side effects is not a cheap exclusion.
- Taste dimensions: `cost_ordering`
- Source intents: `hgcc:62809:7d49b3de_b5e0d52e`

## `HG-EXP-B4BCF030BF766F5C` - Close ownership on temporary generated-name buffers

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required_resource_lifetime_fix`.
- Judgment: When a generated-name helper returns an owned heap buffer, verify that the consumer copies or interns the spelling and then release the buffer exactly once on every path where ownership does not escape.
- Reviewer intent: Prevent transient generated-name storage from leaking across repeated compiler operations.
- Desired quality: Explicit, leak-free ownership from name construction through identifier creation on every exit path.
- Rationale: Repeated name generation can accumulate unreleased buffers throughout compilation. Making the producer, consumer, and release points explicit prevents both leaks and premature frees.
- Scope: Applies to transient generated-identifier spellings in compiler C++ code. Frozen current evidence demonstrates an automatic-storage alternative but does not establish the ownership contract of every concatenation helper, so producer and consumer contracts must be confirmed in the patch.
- Applies by paths: `**/*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `concat`, `free`, `get_identifier`
- Applies by change_kinds: `implementation`
- Checks:
  - Read the producer and consumer contracts and establish whether the returned spelling is owned and whether identifier creation retains a copy rather than the pointer.
  - Enumerate normal returns, early returns, error paths, and ownership transfers between allocation and last use; confirm exactly one release on every non-escaping path.
  - Stress repeated name creation under a leak checker or allocation counter and verify that outstanding transient allocations do not grow.
- Counterexamples:
  - Do not free a buffer when the consumer retains the original pointer rather than copying or interning it.
  - Garbage-collected, arena-owned, automatic, or RAII-managed storage must follow its own lifetime contract and should not receive an extra manual free.
  - A buffer deliberately returned to the caller transfers the release obligation instead of closing it locally.
- Taste dimensions: `explicit_invariants`, `ownership_clarity`
- Source intents: `hgcc-plugin:63210:ab0c4ec0_4474b900`
- Related cards: `HG-EXP-44B13CAB6942B3DC`, `HG-EXP-46B0277A6973FF50`, `HG-EXP-80773E776AC54F94`, `HG-EXP-A4165F88044C4BBA`

## `HG-EXP-B538FB45DF9B599A` - Measure Runtime Byte Replication Alternatives

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Performance recommendation contingent on reproducible target-specific validation.`.
- Judgment: For runtime fill-byte replication on a small inline path, compare multiplication-based construction with a dependent shift-and-OR chain and choose between them using generated code and target measurements.
- Reviewer intent: Avoid an avoidable serial dependency chain on a latency-sensitive inline path while keeping the decision target-driven.
- Desired quality: Lower generated-code latency supported by reproducible target evidence.
- Rationale: Successive dependent operations may lengthen the critical path, while multiplication can form the pattern in one operation on targets where it is cheap. The historical report lacks its benchmark configuration and revised code, and the frozen source search found no exact implementation hit. Current guidance supports evidence-based, target-sensitive cost decisions but does not establish multiplication as universally faster.
- Scope: Runtime fill-byte replication for small inlined memory-fill operations.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `TARGET`
- Applies by keywords: `memset`
- Applies by change_kinds: `implementation`
- Checks:
  - Compile representative runtime fill values and relevant small sizes for each supported target, then compare the emitted instruction sequence and dependency chain.
  - Benchmark both constructions with documented compiler options, target, input sizes, alignment, and repetition method.
  - Record latency, throughput, and code-size effects separately, and distinguish runtime fill values from compile-time constants.
  - Verify that the selected form remains correct for all guarded widths and that backend optimization does not already make both forms equivalent.
- Counterexamples:
  - Compile-time fill constants may be folded completely and do not justify changing the runtime construction.
  - A target with expensive multiplication, a backend that already recognizes the shift pattern, or a code-size regression may favor the existing sequence.
- Taste dimensions: `evidence_for_cost_decisions`, `target_sensitivity`
- Source intents: `hgcc-plugin:63281:c667f44b_e5e89ef1`

## `HG-EXP-BC35004B26A9A97B` - Elide generated min/max only with a valid ordering proof

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `bounded should: perform the simplification when the proof and remaining benefit are demonstrated`.
- Judgment: When the operands of a generated MIN_EXPR or MAX_EXPR have a provable order under their actual types and overflow rules, select the known operand at compile time instead of leaving a redundant runtime min/max expression.
- Reviewer intent: Avoid generating redundant min/max work when operand ordering can be established without weakening range-bound correctness.
- Desired quality: Lower generated runtime overhead while preserving the exact range bounds.
- Rationale: A proved selection can remove generated work, but the proof—not the expression's superficial algebraic shape—authorizes the optimization. Current source confirms that MIN_EXPR and MAX_EXPR are constructed in GCC, but it does not establish the relevant aggregation path, its runtime cost, or this proof boundary.
- Scope: Generated min/max range bounds in tree loop transformations where a local, type-aware ordering proof is available.
- Applies by paths: `gcc/tree-loop-tile.cc`, `gcc/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `MAX_EXPR`, `MIN_EXPR`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Write down the ordering proof using the operands' actual integer types, ranges, and overflow behavior before replacing the min/max node.
  - For a common-base additive pattern, verify that cancellation and constant ordering remain valid for every representable input under the implemented arithmetic semantics.
  - Compile a focused boundary test and inspect an optimization dump to confirm that the min/max expression disappears only in the proved case and that the selected bound is unchanged.
  - Check whether existing folding already removes the expression; require a demonstrated remaining benefit before adding duplicate simplification logic.
- Counterexamples:
  - Unknown operand ordering must leave MIN_EXPR or MAX_EXPR intact.
  - If existing folding already removes the node at the same stage, another manual simplification has no demonstrated benefit.
  - A mathematical order that ignores machine overflow is not a valid proof.
- Taste dimensions: `evidence_for_cost_decisions`, `explicit_invariants`
- Source intents: `hgcc:63074:281413db_f41b3187`
- Related cards: `HG-EXP-190F1A5891C0A350`, `HG-EXP-DCAB92ED529A8D53`

## `HG-EXP-C10AC0B592B0320D` - Remove scalar-evolution work with no semantic consumer

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `required cleanup after a complete consumer audit proves the call has no required effect; otherwise a review question`.
- Judgment: A scalar-evolution query whose result has no semantic consumer is suspicious; remove it unless the call has a documented required effect independent of its return value.
- Reviewer intent: Make analysis cost and validation obligations correspond to a real downstream decision.
- Desired quality: Loop analysis that performs only consumed work and makes every retained result's role visible.
- Rationale: Unused analysis adds compile-time work and advertises a dependency and validation obligation that the algorithm does not actually have.
- Scope: Changed C++ loop-analysis code that invokes scalar-evolution analysis or instantiation and appears to discard the resulting recurrence.
- Applies by paths: `hcc1/tree-small-loop-precunroll.cc`, `**/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `analyze_scalar_evolution`, `instantiate_scev`
- Applies by change_kinds: `implementation`
- Checks:
  - For every changed query, trace the assigned result through aliases, returns, diagnostics, and control predicates to determine whether any semantic consumer exists.
  - If no consumer exists, remove the query and its setup, then build and run the affected loop-pass tests to confirm behavior and dumps are unchanged.
  - If the call is retained for caching or another effect, locate the current API contract documenting that effect and verify the effect is required on every executed path.
- Counterexamples:
  - The result is consumed indirectly through a returned aggregate, callback, macro, or diagnostic outside the reviewed line window.
  - The API contract documents a required cache-population or state effect when the return value is discarded.
- Taste dimensions: `evidence_for_cost_decisions`, `explicit_invariants`
- Source intents: `hgcc-plugin:63219:ecf57b45_33f6294a`
- Related cards: `HG-EXP-AEEC57BAA5894863`, `HG-EXP-DC9CAE10AE3FFB1B`, `HG-EXP-E6EAB9785FABD1EB`

## `HG-EXP-C3663F165E15284D` - Make profitability counters measure transformation work

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required_for_cost_model_correctness`.
- Judgment: When a profitability counter represents references requiring conversion to a selected destination precision, include every differing-precision reference and exclude references already at that precision unless the model explicitly charges them.
- Reviewer intent: Tie each profitability metric to the operations or references the guarded transformation will actually process.
- Desired quality: Threshold decisions use a population that faithfully represents transformation cost or benefit.
- Rationale: Counting the wrong map entries can invert or distort a threshold decision, enabling transformations with too little relevant work or rejecting profitable candidates. Frozen upstream verification found no exact implementation hit, so the intended population must be derived from the current model rather than assumed.
- Scope: Ordered width maps used by loop-promotion profitability logic where one selected precision is the no-conversion destination; no corresponding frozen upstream implementation was identified.
- Applies by paths: `**/*loop*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `TARGET`
- Applies by keywords: `count`
- Applies by change_kinds: `implementation`
- Checks:
  - Write down the semantic meaning of the counter and trace every increment back to an operation or data reference that the transformation performs.
  - For a mixed-width example, hand-compute the entries requiring promotion and compare that result with the implemented iteration bounds and exclusions.
  - Add tests immediately below, at, and above the profitability threshold, including a case dominated by references already at destination precision.
- Counterexamples:
  - Counting all references is valid when the documented cost model intentionally charges every reference, including destination-width entries.
  - A weighted model may include destination-width entries when it assigns them a distinct verified setup, movement, or bookkeeping cost.
- Taste dimensions: `evidence_for_cost_decisions`
- Source intents: `hgcc-plugin:63331:2e38bc21_094e5768`
- Related cards: `HG-EXP-76062C87C6925513`, `HG-EXP-B216C0EE7D7055AE`

## `HG-EXP-CC37E6F69742C1F2` - Reuse stable declaration lookups

- Lifecycle: `active`; kind: `heuristic`; generality: `gcc_domain`; enforcement: `Review-required compile-time efficiency change when repeated whole-graph scans are demonstrated; not established as a semantic-correctness blocker.`.
- Judgment: When a fixed set of declaration names is queried repeatedly while the candidate-function set is stable, collect the name-to-declaration associations once and reuse them instead of traversing the whole function graph for every query.
- Reviewer intent: Avoid multiplying compiler work when repeated queries share a stable search universe.
- Desired quality: Repeated declaration lookup has predictable cost and an explicit reusable association between supported names and declarations.
- Rationale: Repeating a whole-graph traversal and string comparison for each supported name multiplies compile-time work without adding information. Current review guidance explicitly cautions against repeated whole-function scans, but the frozen source snapshot found no exact candidate API and the historical result is not shown; applicability therefore depends on proving that the collection remains stable.
- Scope: GCC pass code that repeatedly resolves a fixed name set against an unchanged collection of functions with relevant bodies.
- Applies by paths: `hccx/elunswitch.cc`, `**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `FOR_EACH_FUNCTION`, `FOR_EACH_DEFINED_FUNCTION`, `cgraph_node`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify every lookup call site and count how many complete function-graph traversals can occur during one pass execution.
  - Verify that the candidate-function set and relevant declaration names cannot change between collection and the last query.
  - Instrument traversal counts or inspect pass diagnostics for multiple supported names and confirm that one collection replaces per-query scans.
  - Check that missing names, duplicate names, aliases, and declarations without bodies have explicit table semantics.
- Counterexamples:
  - A declaration is queried only once, so building and maintaining a table would not remove repeated work.
  - Functions or declarations can be added, cloned, renamed, or removed after collection without a defined invalidation or refresh point.
  - A query depends on per-call context that cannot be represented by a stable name-to-declaration association.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63272:d8919f78_4c551fce`
- Related cards: `HG-EXP-E19C45D8B8550372`

## `HG-EXP-CCEF47B5B602A9BE` - Treat unconsumed raw-owned local state as a removal-or-integration smell

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Direct cleanup request for the matched pattern; accept either removal or a demonstrated consumer with correct lifetime management.`.
- Judgment: A newly allocated and populated local container with no read, ownership transfer, or destruction before scope exit is a removal-or-integration smell: remove it, or connect it to an observable consumer and make its lifetime explicit.
- Reviewer intent: Prevent dead analysis state from adding lifetime risk and work while falsely implying that filtering affects results.
- Desired quality: Resource-safe analysis code in which allocated state has an observable purpose and explicit ownership.
- Rationale: Write-only state performs needless work, can leak when raw-owned, and misleads maintainers into believing the analysis uses information that never affects its result.
- Scope: New raw-owned containers introduced in C++ IPA-plugin analysis functions, populated locally, and apparently neither consumed nor transferred before an exit; excludes consumed state, RAII-owned state, and documented ownership transfers.
- Applies by paths: `plugin/hcc1/ipa-*.cc`, `plugin/hcc1/ipa-alias-walker.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `alias_type`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the allocation and enumerate every use through every function exit, classifying each as mutation, read, ownership transfer, or destruction.
  - If the object is only populated, remove the allocation and dependent initialization, then rebuild and run the affected plugin tests.
  - If it is retained, trace a concrete consumer to an analysis result and verify that destruction, RAII ownership, or an explicit transfer covers every exit path.
- Counterexamples:
  - A local RAII container is read later in the same scope and its destructor provides cleanup.
  - The object is returned, moved, or passed to a documented owner before the local scope ends.
  - A staging container is consumed by a later callback whose lifetime and ownership contract is explicit.
- Taste dimensions: `ownership_clarity`, `purposeful_state`
- Source intents: `hgcc:60121:bec861eb_e78741f4`
- Related cards: `HG-EXP-07F36DD07BF06687`, `HG-EXP-44B13CAB6942B3DC`

## `HG-EXP-CE4C34490321DAD6` - Validate independent cost-model triggers

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `review question requiring architecture evidence`.
- Judgment: For a disjunctive cache-entry rule, require evidence that each resource or branch-limit term is independently sufficient to allocate a new entry.
- Reviewer intent: Require microarchitectural evidence that every disjunct in a resource-allocation model independently crosses the modeled boundary.
- Desired quality: A compiler cost model whose allocation decisions follow the intended microarchitecture rather than implementation convenience.
- Rationale: One incorrect independent trigger can miscount entries and distort downstream profitability decisions. The historical discussion supplied an explanation but no independent hardware validation, and the frozen current-source search found no exact implementation hit.
- Scope: Disjunctive operation-cache entry allocation in an x86 alignment cost estimator for one intended microarchitecture.
- Applies by paths: `gcc/config/i386/*.cc`, `gcc/config/i386/i386-features.cc`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `prefetch_block`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate every operand of the allocation disjunction and identify the modeled hardware resource for each one.
  - For each operand, construct or inspect a boundary case where only that operand is true and compare the predicted entry count with an architecture specification, measured behavior, or an independently validated model.
  - Trace how an entry-count change affects alignment or profitability decisions and test the resulting boundary cases.
- Counterexamples:
  - Do not transfer an allocation rule to another cache or microarchitecture merely because it uses similarly named resources; independently documented triggers already satisfy the review question.
- Taste dimensions: `evidence_for_cost_decisions`, `explicit_invariants`
- Source intents: `hgcc:62082:98ddbea0_623d64d7`
- Related cards: `HG-EXP-11D2B50978E0BA7B`, `HG-EXP-4D3E7AA85B1DC2B7`, `HG-EXP-4E099BC1381463C1`, `HG-EXP-675BA4DAF13D8D41`, `HG-EXP-F93D00FE19B180A2`

## `HG-EXP-CEE965241E608687` - Reuse a checked map lookup when its pointer remains valid

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Requested and accepted as a local refactor; conditional on proving pointer lifetime and mutation safety.`.
- Judgment: Do not query the same map and key twice merely to separate a presence test from immediate value access; bind and reuse the returned pointer when no intervening operation can invalidate it.
- Reviewer intent: Detect paths that query the same map and key separately for presence and immediate value access, then require reuse of the checked result when its lifetime is safe.
- Desired quality: Single-lookup map access with an explicit validity invariant and no redundant hashing.
- Rationale: A repeated query adds avoidable lookup work and separates the proof of presence from the pointer later dereferenced. Frozen current-source verification found no exact candidate API, so this remains a narrow historical smell rather than evidence of a current universal GCC map rule.
- Scope: Pointer-returning map lookups in plugin IPA code where the checked entry is consumed immediately on a mutation-free path.
- Applies by paths: `hcc1/**/*.cc`, `hcc1/ipa-array-remap.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `hash_map`
- Applies by change_kinds: `implementation`
- Checks:
  - Count map queries using the same receiver and key along the successful control-flow path.
  - Trace every operation between lookup and dereference for insertion, removal, rehashing, or other pointer invalidation.
  - Verify that the bound pointer's successful check dominates every dereference in the branch.
  - Compare behavior for missing and present keys after consolidating the lookup.
- Counterexamples:
  - Only presence is needed and no stored value is read.
  - An intervening mutation can invalidate the returned pointer or intentionally requires a fresh lookup.
  - The map API does not return a stable pointer suitable for reuse.
- Taste dimensions: `reuse_existing_abstractions`, `evidence_for_cost_decisions`, `explicit_invariants`
- Source intents: `hgcc-plugin:64799:4f6afbb6_ddbd6f38`
- Related cards: `HG-EXP-3901B9B9C4AFCCAE`, `HG-EXP-C691443E9B0F204E`

## `HG-EXP-CF82204559CE9153` - Propagate a specialized loop bound through the copied SSA region

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Substantive transformation request; require def-use and downstream-optimization evidence while accepting an alternative implementation that proves the same specialization boundary.`.
- Judgment: In a guarded specialized loop copy, introduce the fixed bound through SSA definition or replacement machinery so every relevant use in that specialized region observes the constant. Preserve the original bound in the runtime guard, fallback copy, and unrelated uses.
- Reviewer intent: Make a fixed bound consistently visible throughout a specialized SSA region and to downstream unrolling without changing the guard or fallback.
- Desired quality: An SSA-consistent specialized loop whose fixed trip bound reaches every relevant use and remains visible to later analysis.
- Rationale: Changing only an exit-condition operand can leave other def-use sites unspecialized and prevent later analysis from recognizing a constant trip count. Authoritative evidence supports maintaining SSA links and verifying transformed IR, but current-source verification found no exact pipeline hit, so this lesson does not assert how current upstream code implements specialization.
- Scope: Guarded loop versioning that specializes an SSA upper bound in one copy for downstream complete-unroll analysis while leaving the guard, fallback, and unrelated uses unspecialized; the exact current pipeline is not verified.
- Applies by paths: `hcc1/tree-*.cc`, `hcc1/tree-small-loop-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `SSA_NAME`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate the bound SSA name's definition and every use before rewriting, then classify each use as belonging to the specialized copy, runtime guard, fallback copy, or unrelated code.
  - Inspect the transformed def-use graph and confirm that every intended specialized use receives the fixed value while guard, fallback, and unrelated uses retain the original value.
  - Run SSA verification in a checking build and inspect the downstream loop dump for a recognized constant trip count.
  - Use positive and negative cases to confirm that complete unrolling becomes available only for the guarded specialized copy.
  - Compare any condition-only alternative against the SSA-wide rewrite and require proof that no other relevant use remains unspecialized.
- Counterexamples:
  - A condition-only replacement is sufficient when def-use enumeration proves that the condition is the sole relevant use in the specialized copy.
  - A global replacement that also changes the runtime guard, fallback copy, or uses outside the specialized dominance region violates this lesson.
- Taste dimensions: `local_consistency`, `test_oracle_quality`
- Source intents: `hgcc-plugin:63219:5ad6438c_28ecbdfc`

## `HG-EXP-DCAB92ED529A8D53` - Reduce runtime-guard cost without weakening pair coverage

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Guard-cost reduction is advisory; coverage of every required potentially aliasing pair is mandatory.`.
- Judgment: When runtime versioning is derived from unresolved alias pairs, preserve the baseline pair relation while building per-object ranges; generate checks from retained edges or a sound grouping, prove that every relevant pair remains covered, and justify any broader conservative comparisons.
- Reviewer intent: Avoid unnecessary runtime alias comparisons while preserving every relation required for transformation legality.
- Desired quality: A sound and auditable runtime guard that avoids unnecessary comparisons without obscuring its pair-coverage proof.
- Rationale: Discarding relation edges while aggregating ranges can turn a sparse may-alias graph into an all-pairs guard, increasing runtime cost and reducing profitability. Grouping can reduce comparisons but may introduce conservative checks or erase disjoint subranges. Cost reduction is advisory and can never justify omitting a required legality relation.
- Scope: Loop transformations that derive runtime alias or non-overlap guards from unresolved data-reference pairs and multiple per-object address ranges.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `alias`, `range`, `ranges`, `versioning`
- Applies by change_kinds: `implementation`
- Checks:
  - Record the complete baseline set of unresolved or potentially aliasing base-object pairs before range aggregation or comparison reduction.
  - Map every generated guard comparison back to the baseline relation; verify that every recorded pair remains covered and that each additional pair has a stated conservative reason.
  - Count generated comparisons for representative sparse relations and worst-case inputs, and compare the result with the direct all-pairs form.
  - Determine whether retaining edge metadata materially reduces the guard for sparse relations.
  - Verify that coalescing or grouping minimum and maximum ranges does not erase distinctions or disjoint subranges needed to cover a recorded pair safely, and document its profitability effect.
- Counterexamples:
  - When the unresolved relation is complete, retaining a separate sparse graph may add complexity without reducing checks.
  - For a small compile-time-bounded range set, direct pairwise checks can be clearer and cheaper than an additional compressed representation.
  - A deliberately conservative all-pairs guard is acceptable when its bounded cost is demonstrated and transformation profitability remains adequate.
  - Pair metadata or aggregation must not omit any relation that dependence analysis recorded as potentially aliasing.
- Taste dimensions: `evidence_for_cost_decisions`, `explicit_invariants`
- Source intents: `hgcc:63074:cdb38321_8ba00a38`, `hgcc:63074:d5fc420f_2f76337a`
- Related cards: `HG-EXP-6365E2D26A44294E`, `HG-EXP-BC35004B26A9A97B`

## `HG-EXP-DEFBE88992809B53` - Gate conclusive no-work cases before pass setup

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `advisory performance recommendation`.
- Judgment: When a function-level predicate can conclusively rule out every candidate without initialized analysis state, evaluate it before dominance, loop, scalar-evolution, allocation, or other pass setup.
- Reviewer intent: Protect compiler time by placing cheap, conclusive no-work gates ahead of avoidable analysis initialization.
- Desired quality: Low pass overhead on functions that cannot contain a legal transformation candidate.
- Rationale: Initializing analyses before an inevitable rejection wastes compile time and creates needless state churn. The gate must remain after setup if it depends on that setup or cannot prove absence of work. Current-source verification found no exact implementation or API hit, so it does not establish whether current GCC already follows this ordering.
- Scope: GIMPLE loop-pass changes with a cheap function-level loop-count predicate that conclusively rejects all work before analysis setup. The missing exact current-source hit limits this to the evidenced pass shape.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-tensor-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `execute`, `pass_tree_tensor_hoist`, `tensor_hoist`
- Applies by change_kinds: `implementation`
- Checks:
  - At the pass entry, enumerate every operation before the no-work predicate and identify analysis initialization, allocation, and whole-function traversal.
  - Prove the predicate uses only pre-initialization state and rules out every legal transformation candidate.
  - Compile zero-loop, one-loop, and eligible multi-loop inputs with pass timing or instrumentation; confirm rejected inputs avoid dominance, loop, and scalar-evolution setup while eligible inputs still reach transformation.
  - Run checking tests and inspect pass return flags to verify that the earlier return leaves no partially initialized state.
- Counterexamples:
  - The predicate requires initialized loop or scalar-evolution information, so moving it earlier would query invalid state.
  - The predicate is only a heuristic and can reject a function that still contains a legal candidate.
- Taste dimensions: `explicit_invariants`, `avoid_needless_pass_work`
- Source intents: `hgcc:59832:76e778b1_1759d0bd`
- Related cards: `HG-EXP-4E01EB5B547B1422`, `HG-EXP-EC1EF5847495A6C2`

## `HG-EXP-E10C499EC13065D1` - Move exclusion guards before analysis they make irrelevant

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `localized code-ordering request`.
- Judgment: In a hot instruction scan, place a proven exclusion guard before operand walks and size or cost analysis whose results are unused on the excluded path, provided the guard is already computable and moving it preserves all side effects and accounting.
- Reviewer intent: Make unconditional exclusions visible before operand traversal and cost analysis whose results are unused on the excluded path, while preserving dependencies, side effects, and resource accounting.
- Desired quality: Efficient, explicit control flow that performs analysis only for instructions able to consume its results.
- Rationale: Performing analysis before an unconditional exit wastes compiler work and obscures the invariant that the excluded instruction consumes no separately modeled result. Moving the guard is safe only when the skipped operations are observationally irrelevant.
- Scope: Target-backend compare-and-jump fusion scans with a side-effect-free analysis immediately preceding an unconditional exclusion. No exact current-source API hit verifies that this fast path remains upstream.
- Applies by paths: `gcc/config/i386/i386-features.cc`, `gcc/config/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `RTL`, `TARGET`
- Applies by keywords: `continue`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every operand of the exclusion condition and verify that its definitions dominate the proposed earlier location.
  - List each operation that would be skipped and verify that it has no side effects, volatile access, trap, state mutation, cache population, or required resource accounting.
  - Exercise excluded and retained instruction forms and compare decisions, diagnostics, and accumulated model state before and after reordering.
  - Instrument or inspect the fast path to confirm that the excluded form no longer performs the operand walk or size analysis.
- Counterexamples:
  - The guard depends on an instruction size or operand property computed by the analysis being moved.
  - The skipped operation updates resource state or validates an invariant even when its returned value is unused.
  - Reordering across a potentially trapping or observable operation is not justified by the unused-result argument.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:62082:71baf0e8_59edf854`
- Related cards: `HG-EXP-14A1F013F78A1DCE`

## `HG-EXP-E19C45D8B8550372` - Key cached analysis by every varying input

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `exploratory performance and correctness review question`.
- Judgment: Before hoisting or caching a unit-wide scan called from a per-function pass, enumerate its explicit and implicit inputs; compute it once only if the result is invariant across current functions, otherwise key the cache by the varying function identity or retain per-function evaluation.
- Reviewer intent: Prevent an attempt to eliminate repeated cross-function scans from reusing a result that depends on the current function.
- Desired quality: Reduced repeated analysis cost without cross-function cache contamination.
- Rationale: Repeated unit-wide scans can be expensive, but a one-time result is incorrect when the query is implicitly parameterized by the current declaration. Verification found no exact current upstream API hit for this implementation, while the authoritative material supports examining repeated whole-function work and IPA context; both the dependency and the cost must therefore be established locally.
- Scope: Per-function plugin-pass code that repeatedly scans unit-wide reference information and may consult current-function state.
- Applies by paths: `hccx/*.cc`, `hccx/elunswitch.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `cfun`, `cgraph_node`
- Applies by change_kinds: `implementation`
- Checks:
  - List every explicit argument, global read, current-function value, pass-stage value, and unit state that influences the scan result.
  - Run or reason through the query for at least two functions with different reference sets and compare the results.
  - Measure invocation count and compile-time contribution before adding cache complexity.
  - If results vary, key stored results by the complete function identity and invalidate them when relevant unit state changes.
  - If results are invariant, compute once at a stage where all required data is available and document that invariant.
- Counterexamples:
  - A result derived solely from immutable unit-global reference data may be safely computed once after its dependencies are complete.
  - A cheap scan with negligible measured cost may not justify cache state and invalidation complexity.
  - A cache keyed only by compilation unit is incorrect when the result also depends on the current function.
- Taste dimensions: `evidence_for_cost_decisions`, `cache_key_integrity`
- Source intents: `hgcc-plugin:63272:6a99728b_e838884e`
- Related cards: `HG-EXP-114B913DBAFDF268`, `HG-EXP-4645C65BA32C26AD`, `HG-EXP-5F79E07622303E99`, `HG-EXP-CC37E6F69742C1F2`

## `HG-EXP-E6EAB9785FABD1EB` - Reject ineligible loop candidates before costly analysis

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory efficiency recommendation; request reordering only after dependency, semantic-equivalence, and plausible avoided-cost assumptions are demonstrated.`.
- Judgment: Place an inexpensive, decisive rejection guard before costlier loop analysis only when the guard is independent, side-effect-free, and likely to avoid material work without changing eligibility, diagnostics, or generated code.
- Reviewer intent: Avoid expensive loop analysis for candidates that an already available, inexpensive guard can definitively reject without changing observable behavior.
- Desired quality: A semantics-preserving loop-candidate pipeline that performs only the analysis needed to establish rejection and retains expensive results when they are genuinely shared or required.
- Rationale: Early rejection can reduce compiler work, but only when the guard needs no facts or initialization from the preceding analysis and that analysis is not cached, shared, or required later. No exact current implementation or quantified cost evidence is available, so independence, cost, and rejection power must be established in the reviewed change.
- Scope: Loop-optimization eligibility pipelines with an already available, inexpensive, decisive exclusion before materially costlier independent analysis.
- Applies by paths: `**/*loop*.cc`, `hcc1/tree-loop-type-promotion.cc`, `hcc1/tree-small-loop-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `constant_bound`, `number_of_latch_executions`, `trip_count`
- Applies by change_kinds: `implementation`
- Checks:
  - List the eligibility predicates in execution order and build a dependency graph covering their operands, initialization, caches, diagnostics, shared state, and mutations.
  - Confirm that the proposed early guard is already available, definitively rejects the same candidates, and does not change emitted diagnostics, rejection reasons, memoization, or other observable state.
  - Measure or instrument predicate cost and rejection frequency on representative inputs, accounting for results cached, shared across candidates, required by later phases, or duplicated after reordering.
  - Reorder the guard in a trial change, confirm that rejected candidates no longer invoke the avoidable analyses, and run positive and negative optimization tests to verify unchanged accepted and rejected sets, diagnostics, generated code, and output.
- Counterexamples:
  - The guard consumes loop facts, initialization, or cached state produced by the analysis it would precede.
  - Evaluating the guard has side effects, emits diagnostics, mutates shared state, or changes which rejection reason is reported.
  - The earlier analysis is cached, shared across candidates, or required later regardless of the guard result, so its apparent cost is not avoidable.
  - The guard has comparable cost, negligible rejection power, harms locality, or duplicates work, leaving no supported efficiency benefit.
- Taste dimensions: `evidence_for_cost_decisions`
- Source intents: `hgcc-plugin:63219:d0cf6576_5cd9428a`, `hgcc-plugin:63331:1f3433a4_ad20696a`
- Related cards: `HG-EXP-222290320F782F9F`, `HG-EXP-336B3A14609490B1`, `HG-EXP-76062C87C6925513`, `HG-EXP-AEEC57BAA5894863`, `HG-EXP-C10AC0B592B0320D`

## `HG-EXP-E79B2AB6DFC8120A` - Skip analysis maintenance after a no-op pass

- Lifecycle: `active`; kind: `heuristic`; generality: `gcc_domain`; enforcement: `Review-required compiler-efficiency and analysis-preservation change; not identified as a semantic-correctness blocker when redundant maintenance is otherwise valid.`.
- Judgment: When a pass may make no change, condition SSA repair, CFG cleanup, and dominance invalidation on a mutation signal that every transformation path updates; run maintenance unconditionally only when it is independently required.
- Reviewer intent: Preserve valid analysis state and compile time when a transformation pass makes no function-body change.
- Desired quality: SSA, CFG, and dominance maintenance runs exactly when mutation or an independent pass contract requires it.
- Rationale: Repairing SSA or discarding dominance information for an unchanged function wastes compile time and invalidates reusable state without a correctness benefit. Current review guidance warns against needless analysis recomputation, and SSA guidance ties repair to transformations. The frozen source snapshot found no exact candidate API and the historical conditional implementation is not shown, so the card remains a review heuristic rather than proof about a current pass.
- Scope: GCC transformation passes that can finish without modifying a function but perform SSA, CFG, or dominance maintenance after their transformation loop.
- Applies by paths: `hcc1/specialize-mem.cc`, `**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`, `CFG`
- Applies by keywords: `TODO_update_ssa`, `TODO_cleanup_cfg`, `TODO_verify_ssa`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the pass's mutation signal and verify that every handler sets or returns it on each path that changes statements, SSA operands, edges, blocks, or dominance-relevant structure.
  - Run the pass on an input with no eligible transformation and use pass dumps, checking hooks, or temporary counters to confirm that repair and invalidation operations are skipped.
  - Run a transforming input and confirm that all required SSA, CFG, and dominance maintenance still executes.
  - Verify SSA and CFG consistency in a checking build for both no-op and mutating executions.
  - Audit helper calls for hidden mutations before trusting an unchanged result.
- Counterexamples:
  - The pass contract guarantees that every execution mutates the function, making a no-op guard unreachable and unnecessary.
  - A maintenance or verification pass intentionally recomputes analysis regardless of local mutation.
  - A preceding operation invalidates the analysis independently of whether the transformation loop finds a match.
  - A helper may mutate but cannot report that fact; conservative maintenance is justified until its contract is made explicit.
- Taste dimensions: `evidence_for_cost_decisions`, `explicit_invariants`
- Source intents: `hgcc-plugin:63281:11431992_3de05b24`
- Related cards: `HG-EXP-6225DDE5A3BB49DA`, `HG-EXP-7BC93CFC4B6D5D09`, `HG-EXP-BF30AC2A98991FEE`, `HG-EXP-F8B1EBC3E9640823`

## `HG-EXP-E945B963D35DEBE6` - Require frequency-weighted evidence for dispatch tradeoffs

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory review question; require neither branch removal nor retention without representative cost evidence.`.
- Judgment: Before removing or retaining a small-length dispatch branch, compare the frequency-weighted costs of every alternative, including comparisons, mispredictions, fallback calls, inlining, and code size. Do not infer the better layout solely from an unsupported claim that one length class is rare.
- Reviewer intent: Evaluate hot-path dispatch choices by total expected cost rather than optimizing either a common comparison or a rare fallback in isolation.
- Desired quality: Low expected runtime overhead across the measured distribution of operation lengths.
- Rationale: A comparison paid on common paths and a call paid on rare paths contribute differently to expected cost. The available discussion supplies competing qualitative estimates but no profile or cost measurement, while verification found no exact current upstream implementation; this supports a review question rather than either branch layout as a rule.
- Scope: Hot small-memory-operation dispatch generated by a compiler plugin when tiny lengths and a fallback call compete. No exact current-source match establishes probabilities, instruction costs, or the preferred layout.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `len`
- Applies by change_kinds: `implementation`
- Checks:
  - Collect representative execution frequencies for each dispatched length class, or document a target cost-model source that provides equivalent evidence.
  - Inspect generated code for each alternative and record the comparison, branch, call, inlining, and code-size costs on affected targets.
  - Calculate expected cost as the sum of each path's measured frequency multiplied by its path cost, including fallback-call overhead.
  - Benchmark both layouts with representative inputs and separately exercise zero-length, one-byte, boundary, and common-length cases to expose distribution-sensitive regressions.
- Counterexamples:
  - Zero- and one-byte operations are not demonstrably cold, and the fallback call costs more than the retained comparison; removing the branch can increase expected cost.
  - The fallback is inlined or the comparison is folded or predicated on a target, invalidating a cost estimate based on an out-of-line call and a taken branch.
  - A synthetic benchmark heavily weights a length distribution unlike production; its result does not justify a general dispatch change.
- Taste dimensions: `evidence_for_cost_decisions`, `test_oracle_quality`
- Source intents: `hgcc-plugin:63281:887387d3_9cfac26a`
- Related cards: `HG-EXP-1F4B9230B6F6916A`, `HG-EXP-7546D5583E0BE57D`

## `HG-EXP-E9D86AA5934BCE9C` - Share compatible loop traversals

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory: require evidence of duplicated work before requesting consolidation.`.
- Judgment: Repeated full-region traversals by adjacent legality checks are a review smell; collect or traverse once when the checks cover the same region and can safely share the result.
- Reviewer intent: Avoid repeated traversal work by reusing loop-body information across compatible legality checks.
- Desired quality: Efficient legality analysis with measured traversal costs and no unnecessary recomputation.
- Rationale: Multiple walks multiply compile-time cost for every candidate even when they recover the same facts. Consolidation is justified only after establishing compatible traversal order, lifetime, and early-exit behavior. Current-source verification found no exact hit for the pass-specific scans and therefore does not establish a present compile-time regression.
- Scope: Compile-time-sensitive Tree SSA loop eligibility code with multiple scans of the same candidate region.
- Applies by paths: `gcc/tree-ssa-tensor-hoist.cc`, `gcc/tree-ssa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `verify_hoist`
- Applies by change_kinds: `implementation`
- Checks:
  - Count full loop or statement traversals executed along each accepted and rejected candidate path.
  - For every repeated traversal, compare its region, order requirements, mutation behavior, and collected facts to determine whether data can be shared.
  - Use timing or traversal instrumentation on representative accepted and rejected inputs to verify that the proposed sharing removes work without increasing another hot path.
- Counterexamples:
  - Separate traversals are justified when they visit different loop levels, require different orders, or an earlier traversal mutates state consumed by the next one.
  - Combining scans can be worse when most candidates fail a cheap first scan and the combined traversal eagerly performs expensive later analysis.
- Taste dimensions: `evidence_for_cost_decisions`, `reuse_existing_abstractions`
- Source intents: `hgcc:59832:148a0b8d_dbe53bb5`
- Related cards: `HG-EXP-11297B5C49D1118E`, `HG-EXP-1919AB586567BA0E`, `HG-EXP-3EF1B4ACF2E740F8`, `HG-EXP-72F65CD3742308B6`, `HG-EXP-8EC3A285D1AA569C`, `HG-EXP-EC1EF5847495A6C2`, `HG-EXP-FEEDF3EF3AF23A55`

## `HG-EXP-EC1EF5847495A6C2` - Ask whether ordered analysis can short-circuit

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory efficiency and structure question; require equivalence and work-reduction evidence before restructuring.`.
- Judgment: For an ordered post-dominator chain consumed only until the first decisive result, consider discovering and evaluating one adjacent region at a time instead of precollecting the complete chain.
- Reviewer intent: Avoid constructing analysis state for deeper post-dominator regions when the nearest decisive region can terminate the search.
- Desired quality: A short-circuiting control-flow analysis whose work and retained state are limited to regions actually consumed.
- Rationale: Eager collection performs traversal and storage work that is discarded whenever an early region succeeds, while incremental consumption makes the stopping rule and region boundaries explicit. Verification found no exact current-source API hit, which neither proves nor refutes that this opportunity exists in current upstream; the suggestion remains a narrow review question.
- Scope: Single-use, nearest-first post-dominator searches that stop after the first decisive regional result.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-abortinsert.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `SSA`
- Applies by keywords: `post_dominator`, `post_dominators`
- Applies by change_kinds: `implementation`
- Checks:
  - Prove that candidates are consumed in a stable nearest-first order and that the first decisive result makes every deeper candidate irrelevant.
  - Search uses of the collected chain and verify that no later operation reuses it independently.
  - Instrument or count post-dominator steps, inspected regions, and retained elements for first-region success, middle success, and no-result cases.
  - Compare analysis results before and after incrementalization across those cases and verify that only work and temporary state change.
- Counterexamples:
  - Every candidate must be examined to combine results or validate a global property.
  - The complete chain is reused by another operation after the first search.
  - Discovering candidates incrementally would repeat a more expensive computation or alter state needed by later regions.
- Taste dimensions: `evidence_for_cost_decisions`, `explicit_invariants`
- Source intents: `hgcc:62896:99e322a3_08c84cdc`
- Related cards: `HG-EXP-11297B5C49D1118E`, `HG-EXP-4645C65BA32C26AD`, `HG-EXP-DEFBE88992809B53`, `HG-EXP-E9D86AA5934BCE9C`, `HG-EXP-FC6F718A9556D746`

## `HG-EXP-ED1740C4191B6A2C` - Report material performance movement symmetrically

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `Required when measured performance is the stated basis for the change; otherwise a request to clarify whether performance evidence is relevant.`.
- Judgment: When a backend cost or scheduler change is justified by performance, report the benchmark setup and every material movement in both directions using a declared threshold; do not report only improvements.
- Reviewer intent: Make performance-sensitive model decisions auditable by recording material gains and regressions rather than only favorable results.
- Desired quality: Balanced, reproducible performance evidence tied to the backend decision it justifies.
- Rationale: Selective or context-free measurements hide regression risk and leave future maintainers unable to reassess the model. The source requested movements beyond one percent but supplied neither results nor a current policy threshold, so the reusable judgment requires an explicit threshold instead of canonizing that historical number.
- Scope: The same patch shape as a performance-justified target scheduling or cost-model rewrite with measurable benchmark consequences; trivial and non-performance edits are excluded.
- Applies by paths: `/COMMIT_MSG`, `gcc/config/**/*.md`
- Applies by languages: `commit-message`, `text`
- Applies by ir: `TARGET`
- Applies by keywords: `benchmark`, `performance`
- Applies by change_kinds: `commit_message`, `implementation`
- Checks:
  - Record the compiler revision, target, benchmark suite, options, baseline, aggregation method, and declared materiality threshold.
  - Compare the complete result table with the movements listed in the commit body and flag omitted gains or regressions beyond the declared threshold.
  - Separate compile-time measurements from generated-code performance and identify noise or uncertainty that affects interpretation.
  - Verify that each performance claim is tied to a material model change rather than merely coincident with the patch.
- Counterexamples:
  - A non-performance correctness fix with no claimed or expected metric effect does not require a benchmark-movement table.
  - Movements below a predeclared noise threshold need not be itemized as material changes, provided the threshold and methodology are visible.
- Taste dimensions: `evidence_for_cost_decisions`, `symmetric_reporting`
- Source intents: `hgcc:60130:46e7100a_5701830b`
- Related cards: `HG-EXP-13E508B8EA414ED5`, `HG-EXP-6B160A4B14D54E07`, `HG-EXP-A047CB20B000D5B9`, `HG-EXP-F93D00FE19B180A2`

## `HG-EXP-ED7CD88313F5B06F` - Verify container transfer cost before returning populated values

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `performance-focused change request conditional on verified container semantics`.
- Judgment: When a helper returns a populated GCC container by value, verify its current copy, move, and elision behavior. If the return path performs a material deep copy without an efficient transfer guarantee, prefer populating a caller-owned destination or another contract-supported transfer form.
- Reviewer intent: Avoid hidden whole-container copies while choosing an ownership-transfer interface that matches the current GCC container contract.
- Desired quality: Evidence-based, efficient, and ownership-clear transfer of populated containers.
- Rationale: A by-value result can hide allocation and entry-copying work, but the cost depends on the exact container implementation and language guarantees. Frozen-source snippets show hash_set passed through pointers and auto_vec used as local storage, yet they do not expose either container's copy or move constructors. The draft therefore requires contract and cost verification instead of asserting that hash_set currently deep-copies or that auto_vec always moves.
- Scope: C++ helpers that construct populated GCC container values for a caller, especially hash-backed sets in utility implementations.
- Applies by paths: `hcc1/aremap-utils.cc`, `**/*utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `hash_set`, `auto_vec`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Locate the container class declaration at the review base and record its copy constructor, move constructor, assignment, and ownership behavior.
  - Trace every helper return and caller to determine whether the populated object is copied, moved, or elided in the supported build modes.
  - Search the current tree for established transfer patterns using the same container and comparable ownership lifetime.
  - If an output parameter is proposed, verify its required initial state, behavior on early return, and whether existing contents are cleared, preserved, or appended.
  - For a hot or large path, measure or instrument construction and transfer counts before treating the interface choice as a performance blocker.
- Counterexamples:
  - Scalar values and containers with a documented cheap or guaranteed transfer path do not justify an output parameter merely for stylistic uniformity.
  - A small cold-path container may favor a clearer by-value API when no material copy cost is demonstrated.
  - Changing to an output parameter can be worse when it obscures ownership, permits partially initialized results, or changes append-versus-replace semantics.
- Taste dimensions: `evidence_for_cost_decisions`, `ownership_clarity`, `api_clarity`
- Source intents: `hgcc-plugin:63087:ac80e469_b96da766`
- Related cards: `HG-EXP-3901B9B9C4AFCCAE`, `HG-EXP-8E3507ED309C13D8`, `HG-EXP-D8FDD04284C6589E`

## `HG-EXP-EE5AC7433DD9F71D` - Preflight benefit-defeating unsupported operations

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Strong performance-validity requirement before selecting or applying the transformed version.`.
- Judgment: Before rewriting or selecting a promoted loop version, establish that every unsupported narrower operation capable of constraining vectorization is absent or handled; otherwise retain the original unless a validated model proves partial promotion beneficial.
- Reviewer intent: Avoid selecting transformed versions that cannot deliver the performance benefit used to justify them.
- Desired quality: Transformation eligibility and version selection aligned with the optimization's measurable intended benefit.
- Rationale: Leaving a relevant narrow operation behind can preserve the vectorization factor and register pressure that promotion was intended to improve. Discovering this during rewriting is too late to make a coherent version-selection decision. Current evidence confirms only general vectorizer and cost-model behavior, not this all-or-nothing promotion policy.
- Scope: Loop type-promotion or version-selection logic whose promised vectorization benefit depends on eliminating relevant narrow operations. No exact current implementation was found, so the all-or-nothing boundary remains tied to this patch shape.
- Applies by paths: `**/tree-loop-*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `vectorization`, `promotion`
- Applies by change_kinds: `implementation`
- Checks:
  - Before mutation, enumerate narrower statements in the candidate loop and classify whether each is supported and capable of affecting vectorization factor or register pressure.
  - Run a focused case containing a benefit-defeating unsupported narrow operation and inspect vectorization dumps to confirm that the promoted version is not selected.
  - For any allowed partial-promotion path, identify the profitability term that accounts for remaining narrow operations and run a case demonstrating a benefit despite their presence.
  - Verify that rejection or original-version selection happens before irreversible statement rewriting.
- Counterexamples:
  - An unpromoted statement that cannot influence vectorization decisions or register pressure does not justify rejecting the transformation.
  - A separately validated cost model may support partial promotion when measured benefits remain despite an unsupported operation.
  - A transformation whose purpose is correctness or canonicalization rather than vectorization benefit is outside this decision boundary.
- Taste dimensions: `explicit_invariants`, `performance_validity`
- Source intents: `hgcc-plugin:63331:882bef59_6416e101`
- Related cards: `HG-EXP-19DFFB401489F784`, `HG-EXP-82E8A9614965E77B`, `HG-EXP-9CB1335F21A6AA68`, `HG-EXP-B216C0EE7D7055AE`

## `HG-EXP-F158C3EC2B0B9134` - Do not compute dependence information that no decision uses

- Lifecycle: `active`; kind: `smell`; generality: `subsystem`; enforcement: `strong_recommendation`.
- Judgment: A dependence analysis should not run merely as a success check when its produced relations are ignored; consume the information needed for a decision or remove the redundant computation.
- Reviewer intent: Remove or reuse an earlier dependence computation when its produced relations do not participate in the transformation decision.
- Desired quality: A direct legality path without needless analysis work or unused ownership obligations.
- Rationale: Unused dependence computation adds compiler cost and can introduce allocation and cleanup obligations without strengthening legality. Current source shows loop code that passes both data references and dependence relations to consumers, but it does not establish that a superficially similar computation is redundant; reviewers must trace actual result use before requesting removal.
- Scope: Loop-transformation code where dependence information is computed before a canonical data-reference legality gate. The smell applies only after data-flow inspection proves that the relations and required side effects are unused.
- Applies by paths: `**/*loop*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `data_reference_p`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate each dependence-analysis invocation added or retained by the patch and trace every produced relation to its consumers.
  - If only a success flag is inspected, identify the exact property that flag proves and verify whether a later canonical-reference guard already proves the required property.
  - Account for allocations, auxiliary state, and cleanup introduced by the computation, then remove it when neither its result nor its side effects are required.
  - Re-run the relevant transformation tests after removal or reuse to confirm that the legality and eligibility decisions are unchanged.
- Counterexamples:
  - Dependence relations used later for direction, distance, scheduling, or diagnostics are not redundant even when an early success check is also present.
  - A computation intentionally cached for a documented downstream consumer should not be removed merely because the current function does not inspect every relation.
- Taste dimensions: `reuse_existing_abstractions`, `ownership_clarity`
- Source intents: `hgcc-plugin:63331:4e177070_b3d41591`
- Related cards: `HG-EXP-23425B34F908475B`, `HG-EXP-44B13CAB6942B3DC`, `HG-EXP-7BE90C4810E18B20`, `HG-EXP-86CA5D291138F79C`, `HG-EXP-C5DD6F13DB396BB3`, `HG-EXP-D5AA5B734936BE93`

## `HG-EXP-F7D7DF4913DD4C2D` - Prove whether a traversal bound is policy

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory review question; blocking parameterization is justified only after demonstrating a policy-sensitive effect.`.
- Judgment: Does changing the traversal bound alter analysis coverage, optimization decisions, or compile-time cost? If so, give the limit a named policy owner and reuse an existing parameter mechanism where appropriate; if it is only a safety guard with no relevant behavioral effect, a local constant may suffice.
- Reviewer intent: Distinguish tunable analysis policy from a purely internal recursion guard before expanding configuration or retaining duplicated literals.
- Desired quality: Analysis limits with evidence-backed ownership, appropriate configurability, and explicit cost-versus-coverage behavior.
- Rationale: An unnamed bound can silently trade coverage for cost and make consistent tuning difficult, while unnecessary parameterization creates interface and maintenance costs. The historical discussion asserted that the bound was behavior-neutral but supplied no independent proof. Current-source verification found no exact API; the authoritative sources show that heuristic and recursive limits can be policy-managed, not that this particular bound must be configurable.
- Scope: Fixed traversal or recursion limits in downstream IPA plugin analysis where the bound might control coverage or compilation cost. The exact downstream API has no verified upstream counterpart.
- Applies by paths: `plugin/hcc1/ipa-lap-dp.cc`, `plugin/**/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `generate_poev_depth`
- Applies by change_kinds: `implementation`
- Checks:
  - Run representative analysis tests with lower, default, and higher bounds and compare returned facts, selected candidates, transformations, and compile time.
  - Trace the traversal to determine whether reaching the bound merely stops recursive implementation work or prunes states that could affect the analysis result.
  - Search existing options, --param entries, target hooks, and named constants for an established owner before adding a new configuration surface.
  - If results vary, centralize the bound and add boundary tests; if they do not, document the invariant that makes the local guard behavior-neutral.
- Counterexamples:
  - Varying the guard across boundary values is proven not to change returned analysis facts, generated-program behavior, or relevant compile-time policy; a public parameter would add unsupported interface surface.
  - The algorithm requires a fixed correctness bound rather than a tuning knob; it may need a named invariant but should not be exposed as user configuration.
- Taste dimensions: `evidence_for_cost_decisions`, `explicit_invariants`, `ownership_clarity`, `reuse_existing_abstractions`
- Source intents: `hgcc:62443:0d73a2a0_236d2e5f`
- Related cards: `HG-EXP-13E508B8EA414ED5`, `HG-EXP-1DA1AE827D91605E`, `HG-EXP-4BB5507217D1F9B8`

## `HG-EXP-FE772FBE6879B0B5` - Use SSA definitions instead of repeated PHI scans

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required efficiency and clarity refactoring in the historical case, conditional on validating the SSA operand precondition.`.
- Judgment: When each rewritten operand is an SSA name, use its defining statement to decide whether it is a relevant header PHI instead of rescanning every header PHI for every operand.
- Reviewer intent: Avoid repeatedly searching every header PHI when an SSA operand already identifies its defining statement directly.
- Desired quality: Efficient expression rewriting with lookup work proportional to visited operands rather than operands multiplied by all candidate PHIs.
- Rationale: Nested operand and PHI scans add avoidable work and obscure the actual relation being tested. The frozen current-source evidence verifies walk_tree usage but not the project-specific direct-definition optimization or its measured complexity, so this lesson stays limited to the evidenced rewrite shape.
- Scope: Expression rewrites replacing results of loop-header PHIs where operands are SSA names with directly inspectable definitions. It does not cover arbitrary tree operands or analyses requiring a set of possible definitions.
- Applies by paths: `hcc1/aremap-utils.cc`, `hcc1/*-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `PHI`, `SSA`
- Applies by keywords: `PHI`, `walk_tree`
- Applies by change_kinds: `implementation`
- Checks:
  - For every candidate operand, verify that it is an SSA name and identify its defining statement without scanning the complete header PHI list.
  - Count or profile operand-to-PHI comparisons before and after the lookup change on loops with many header PHIs.
  - Test operands defined outside the header, non-PHI definitions, and non-SSA tree nodes to ensure the direct path rejects them safely.
- Counterexamples:
  - A non-SSA operand or analysis that intentionally combines multiple possible definitions cannot be replaced by one defining-statement lookup.
  - A pre-indexed PHI set with constant-time membership and demonstrated negligible cost is not the repeated linear-scan shape addressed here.
- Taste dimensions: `evidence_for_cost_decisions`, `explicit_invariants`
- Source intents: `hgcc-plugin:63087:d42dde8c_2b110917`
- Related cards: `HG-EXP-114B913DBAFDF268`, `HG-EXP-17CDDB42C24FC45F`, `HG-EXP-92C1712A7672BFC6`

## `HG-EXP-FEEDF3EF3AF23A55` - Detect cumulative rescans while walking loop ancestors

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory performance investigation; require measurement or a clear complexity bound before alleging a defect.`.
- Judgment: An ancestor-loop walk that scans each loop's cumulative body is a compile-time performance smell because descendant blocks can be revisited at every nesting level; measure or bound the duplicate work before accepting the traversal.
- Reviewer intent: Identify repeated visits to overlapping descendant blocks when an analysis ascends a loop nest and scans each ancestor's cumulative body.
- Desired quality: Scalable nested-loop analysis whose work does not multiply unnecessarily with loop depth.
- Rationale: Cumulative loop bodies overlap by construction, so a nested block may be scanned once per ancestor. Verification found no exact current-source API hit for this implementation pattern; authoritative material supports avoiding repeated compiler-path scans but does not prove this specific occurrence, so the smell remains narrowly scoped.
- Scope: Loop-hoist analyses that ascend nested loops while repeatedly enumerating cumulative loop bodies.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-tensor-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`, `SSA`
- Applies by keywords: `basic_block`, `loop_father`
- Applies by change_kinds: `implementation`
- Checks:
  - Map the outer ancestor iteration and inner body enumeration, and determine whether an inner block appears in more than one scanned body.
  - Derive the maximum visit count per block from loop depth or instrument the traversal on a deeply nested-loop test.
  - Separate the cost of repeated block visits from required per-ancestor aggregation and document any intentional repetition.
  - Check whether a one-time traversal, visited set, or precomputed summary can preserve the query while reducing duplicate visits.
- Counterexamples:
  - The analysis scans one loop body only once.
  - Each iteration scans disjoint regions or blocks directly owned by that loop by contract.
  - Per-ancestor recomputation is semantically required and the measured cost is acceptably bounded.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc:59832:42eeaf31_c85185fc`
- Related cards: `HG-EXP-AAD00A4520DBC75A`, `HG-EXP-E9D86AA5934BCE9C`
