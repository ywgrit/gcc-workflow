# ssa_maintenance

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-7BC93CFC4B6D5D09` - Trace virtual-SSA impact before deciding on renaming

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Review question only: request evidence identifying the affected virtual-SSA relationship; the supplied case does not establish that the renaming operation must be retained or removed.`.
- Judgment: When a GIMPLE transformation rewires basic-block edges and requests virtual-operand renaming, ask which VUSE, VDEF, or virtual-PHI relationship the changed edges can invalidate. Neither the absence of new memory statements nor an unsupported assertion about existing memory establishes whether renaming is needed.
- Reviewer intent: Determine whether CFG edge rewiring actually changes memory-related SSA relationships before retaining or removing virtual-operand renaming.
- Desired quality: Evidence-backed virtual-SSA maintenance for CFG rewrites without relying on the presence or absence of newly inserted memory statements as a proxy.
- Rationale: The supplied diff shows edge splitting and insertion followed by virtual-operand renaming and an SSA update. The reviewer inferred that renaming was unnecessary because no memory operation was added, while the author asserted that existing memory operations made the edge changes relevant. No reviewer acknowledgment, dump, or other supplied evidence demonstrates the affected relationship. The current-source record also found no exact API hit, so this remains an open, patch-local evidence question and does not establish that retention, removal, cost, or any current API behavior is correct.
- Scope: GIMPLE transformation diffs that both rewire basic-block edges around existing memory effects and explicitly request virtual-operand renaming.
- Applies by paths: `hccx/*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `SSA`
- Applies by keywords: `mark_virtual_operands_for_renaming`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate the split, added, redirected, or reflagged edges in the changed region and trace any virtual PHIs and VUSE/VDEF relationships whose predecessor or reaching-definition paths cross those edges.
  - Inspect before-and-after GIMPLE or SSA dumps, or checking-build diagnostics, for concrete evidence that the virtual SSA web becomes invalid or requires reconstruction because of those edge changes.
  - Inspect the compiler version's implementation or documented contract for the exact renaming and SSA-update operations in the diff before claiming that one is required, redundant, or subsumed by the other.
- Counterexamples:
  - If a dump or checking failure demonstrates that edge rewiring breaks a virtual-PHI or VUSE/VDEF relationship, do not demand removal merely because the transformation inserted no new memory statement.
  - Existing memory operations somewhere in a function do not by themselves justify renaming when the affected edges do not change their verified virtual-SSA relationships.
  - An edit limited to statement operands with no relevant edge rewiring is outside this lesson and should use the update decision appropriate to that distinct patch shape.
- Taste dimensions: `evidence_based_review`, `explicit_invariants`
- Source intents: `hgcc-plugin:63272:41ff3710_f533aae5`
- Related cards: `HG-EXP-D17F542A0FFCE920`, `HG-EXP-E79B2AB6DFC8120A`, `HG-EXP-F8B1EBC3E9640823`

## `HG-EXP-A942192C6DD41380` - Question broad SSA repair inside an active rewrite traversal

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Actionable placement challenge for the matching call-site shape: require justification or removal; the evidence supports neither a global ban nor a prescribed alternative boundary.`.
- Judgment: When an explicit \`update_ssa\` is added immediately after GIMPLE insertion or removal inside a statement traversal, require that placement to be justified by visible SSA-validity needs or remove it. Do not infer a later repair boundary or a blanket prohibition from this case.
- Reviewer intent: Remove or justify an explicit broad SSA repair placed immediately after a statement mutation within an ongoing traversal.
- Desired quality: SSA maintenance whose placement is justified by the transformation's visible validity requirements.
- Rationale: The supplied code places the call inside a nested statement traversal immediately after an insertion and removal. The thread requests deletion and later acknowledges it but gives no engineering reason or post-change code. The cited records describe available SSA-repair mechanisms without determining why this location was rejected or where any replacement repair belongs.
- Scope: Explicit broad SSA-repair calls placed immediately after GIMPLE insertion or removal within an ongoing statement traversal in loop-oriented tree-SSA implementation files; no later repair boundary is established by the case.
- Applies by paths: `gcc/tree-ssa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `update_ssa`, `gsi_remove`, `gsi_insert_before`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate each changed \`update_ssa\` call and determine whether the surrounding statement traversal continues after it.
  - Map the visible insertions, removals, SSA consumers, pass TODO flags, and other repair mechanisms before and after the call.
  - Ask which visible operation requires repaired SSA at that exact point and how required consistency is maintained if the call is removed.
  - Inspect the revised code and relevant checking evidence; do not treat a deletion acknowledgement as proof of the resulting repair placement.
- Counterexamples:
  - An explicit repair after a completed traversal is a different placement from the inner-traversal call addressed here.
  - A visible downstream operation that immediately requires rebuilt SSA may justify repair before the traversal continues.
  - A targeted per-statement operand update is not automatically equivalent to the broader repair call questioned in this case.
- Taste dimensions: `repair_placement`, `evidence_discipline`
- Source intents: `hgcc:59832:57807490_13727d16`
- Related cards: `HG-EXP-488DCE739A12D92E`, `HG-EXP-725A68BE2B162758`, `HG-EXP-87E7E84E00A0CF3D`, `HG-EXP-BF30AC2A98991FEE`, `HG-EXP-F8B1EBC3E9640823`

## `HG-EXP-BF30AC2A98991FEE` - Ask whether SSA repair can move to the final mutation boundary

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Tentative performance and maintenance question; request justification or consolidation evidence, but do not reject an early repair when an intervening consumer needs it.`.
- Judgment: When related CFG or GIMPLE edits continue after an SSA repair, ask whether the repair can move to the final mutation boundary; defer it only after proving that no intervening operation requires valid SSA.
- Reviewer intent: Make the placement of SSA repair an explicit consumer-driven decision when a transformation performs several related CFG or GIMPLE edits.
- Desired quality: Efficient and coherent SSA maintenance after a completed batch of related IR changes.
- Rationale: Moving repair later can avoid reconstruction that subsequent edits immediately invalidate, but correctness depends on the needs of intervening consumers. Current GCC contains examples that call update_ssa before loop simplification, verification, or other transforms, so current-source evidence expressly limits this to a review question rather than a universal scheduling rule.
- Scope: Sequences of related CFG or GIMPLE edits in which SSA repair currently occurs before the last mutation.
- Applies by paths: `gcc/tree-ssa-*hoist*.cc`, `gcc/tree-ssa-loop-precomp-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `update_ssa`, `TODO_update_ssa`
- Applies by change_kinds: `implementation`
- Checks:
  - List the edits before and after each update_ssa call and mark the first intervening operation that reads SSA names, PHIs, def-use links, dominance-derived state, or another repaired analysis.
  - If no intervening consumer exists, move or consolidate the repair in a test patch and compare checking-build results and relevant dumps.
  - If an intervening consumer exists, document that validity boundary and verify that later mutations receive their own required repair.
  - Check whether the pass manager's TODO flags can express the final repair instead of an explicit intermediate call.
- Counterexamples:
  - An update immediately before loop simplification or SSA verification can be required because that consumer expects repaired form.
  - An explicit repair may remain appropriate when control returns to a caller whose SSA requirements are not otherwise guaranteed.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:59832:740b7897_1ea5f13f`
- Related cards: `HG-EXP-A942192C6DD41380`, `HG-EXP-BEBCEB27537E5133`, `HG-EXP-D031F19A20C92379`, `HG-EXP-E79B2AB6DFC8120A`, `HG-EXP-F8B1EBC3E9640823`
