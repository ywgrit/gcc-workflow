# transformation_legality

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-2EB27D9640133E20` - Make all-path legality proofs explicit

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `The semantic path condition was presented strongly, but the preference for a dominance-free traversal remained a design recommendation and was not shown to have been adopted.`.
- Judgment: For early-abort insertion justified by a later pointer access, make the universal path obligation explicit; direct traversal is one option, but dominance or post-dominance is appropriate when the new diff shows how it proves the same boundary and bounds the search.
- Reviewer intent: Prefer a control-flow analysis whose structure makes the required all-continuation legality condition straightforward to audit, while allowing dominance-based formulations that clearly prove the same condition.
- Desired quality: An auditable early-abort legality proof that is distinct from optional expansion of the pointer-expression cases the analysis recognizes.
- Rationale: Moving an abort earlier can suppress intervening behavior, so the proof must account for every continuation from the insertion point. The reviewer proposed a direct forward traversal, while the author defended post-dominance as a way to limit searching; the discussion does not establish that either algorithm replaced the other. The supplied current-source record found no exact implementation, so this lesson expresses a reviewable design boundary rather than claiming present pass behavior.
- Scope: Control-flow analysis used to decide whether an unconditional abort may be inserted on a null-comparison branch because a qualifying pointer access is inevitable.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-abortinsert.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `SSA`
- Applies by keywords: `abort`
- Applies by change_kinds: `implementation`
- Checks:
  - State the transformation's all-continuation obligation independently of its implementation: where each continuation must stop and which intervening effects make insertion invalid.
  - Map each traversal stop, dominance or post-dominance predicate, side-effect or redefinition check, and specially permitted read in the new diff to the part of that obligation it proves.
  - Inspect how the analysis accounts for reachable exits, joins, and cycles, and flag any continuation for which success or rejection is not established.
  - Treat constant- versus variable-offset recognition as a coverage decision separate from soundness, and report only the behavior demonstrated by the new diff.
- Counterexamples:
  - Do not demand a separate forward traversal when existing dominance information provides a concise and complete proof of the same path condition.
  - A simple visited-block traversal is insufficient when the required fact depends on path-specific state.
  - The lesson does not require support for variable-offset forms; declining an unproved form can reduce coverage without weakening the legality boundary.
- Taste dimensions: `explicit_invariants`, `auditable_analysis`
- Source intents: `hgcc:62896:9b1d8a45_4551ac29`
- Related cards: `HG-EXP-1B3A314071762FED`, `HG-EXP-A32F83FC2864B388`

## `HG-EXP-CEC6CCA05AC2964A` - Limit the address-repeatability gate to hoisted accesses

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Non-blocking future-design question; do not require relaxation until the selected access set and repeatability proof are defined.`.
- Judgment: When a hoisting pass uses SCEV analyzability as an address-repeatability gate, ask whether that gate is applied only to memory accesses selected for hoisting; an unselected access should not fail this particular gate.
- Reviewer intent: For future generalization, apply the address-repeatability or SCEV subcheck to accesses selected for hoisting instead of every memory reference in the loop.
- Desired quality: A conservative address-repeatability check evaluated on the transformed access set without letting unrelated references fail that particular subcheck.
- Rationale: The property discussed is that the same relevant loop-index inputs reproduce the address of an access being hoisted. Applying its proxy to every loop reference can reject the transformation because of an address that is not moved. The broader design was deferred, so this question neither requires immediate relaxation nor governs other legality checks.
- Scope: The address-repeatability or SCEV subcheck in loop-hoisting patches that inspect all loop memory references while moving only a subset.
- Applies by paths: `gcc/tree-ssa-*hoist*.cc`, `gcc/tree-ssa-tensor-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `find_data_references_in_loop`, `POLYNOMIAL_CHREC`
- Applies by change_kinds: `implementation`
- Checks:
  - At each changed SCEV-based address rejection, identify the memory reference being tested and verify whether the patch actually hoists or precomputes that reference.
  - If this gate rejects because of a reference left in place, ask why that reference belongs to the hoisted-address repeatability question; keep the inquiry separate from other legality gates.
- Counterexamples:
  - A selected access whose address repeatability cannot be established may still be rejected conservatively.
  - An unselected access may remain relevant to a separate dependence, alias, or side-effect check; this lesson only limits the address-repeatability gate.
- Taste dimensions: `explicit_invariants`, `focused_patches`
- Source intents: `hgcc:59832:5deb1390_0094fd5b`
- Related cards: `HG-EXP-84B62A14F8799C57`, `HG-EXP-D0C6E0C332B55AD6`, `HG-EXP-ED7B43712A6FBCCC`

## `HG-EXP-D0C6E0C332B55AD6` - Separate address repeatability from SCEV coverage

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Non-blocking future-design guidance; the current patch need not broaden acceptance, and conservative rejection remains appropriate without an alternative proof.`.
- Judgment: When generalizing the address-repeatability subcheck for a selected hoist candidate, distinguish the required property—a pure mapping that yields the same address for the same relevant loop-index inputs—from whether SCEV can represent the expression.
- Reviewer intent: For future generalization, apply the address-repeatability subcheck only to accesses selected for hoisting and assess their deterministic index mapping rather than SCEV expressibility alone.
- Desired quality: A future address-repeatability subcheck that remains conservative without rejecting a selected access solely because a pure, repeatable index mapping lies outside SCEV's representation.
- Rationale: The reviewer explicitly limited this subcheck to accesses selected for hoisting and described pure nonlinear or immutable-lookup mappings as potentially repeatable. The proof method and transformed-access selection mechanism were left as a future TODO, so this lesson is neither a rule for every memory-legality rejection nor permission to accept an unknown expression. The supplied SCEV overview is contextual only, and the current-source records are no-hit limitations.
- Scope: Future generalization of the address-repeatability subcheck for selectively hoisted or precomputed loop accesses, especially pure nonlinear index mappings.
- Applies by paths: `gcc/tree-ssa-*hoist*.cc`, `gcc/tree-ssa-tensor-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `verify_array_ref`, `analyze_scalar_evolution`, `POLYNOMIAL_CHREC`, `scev`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the memory accesses that the transformation actually selects for hoisting before applying this address-repeatability review.
  - For each selected access, state the relevant loop-index inputs and invariant lookup inputs, then assess whether equal inputs imply an equal address under a pure computation.
  - Separate rejection caused by demonstrated non-repeatability from rejection caused only by SCEV's inability to represent the expression.
  - If broader acceptance is proposed, require an explicit alternative repeatability proof; otherwise retain conservative rejection.
- Counterexamples:
  - An access not selected for hoisting should not be governed by this particular repeatability subcheck.
  - When SCEV cannot represent an expression and no alternative proof is supplied, conservative rejection remains appropriate.
  - A mapping that depends on an input that can change between the executions being equated is not covered by the pure-repeatability argument.
  - Proving address repeatability does not decide other transformation-legality questions.
- Taste dimensions: `explicit_invariants`, `conservative_legality`
- Source intents: `hgcc:59832:5deb1390_0094fd5b`
- Related cards: `HG-EXP-145E6CA8E2193522`, `HG-EXP-32D0062772634CC8`, `HG-EXP-84B62A14F8799C57`, `HG-EXP-CEC6CCA05AC2964A`, `HG-EXP-ED7B43712A6FBCCC`

## `HG-EXP-EBAC357701AEB6EE` - Treat Address-Taken Eligibility as Pass-Specific

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Targeted correctness clarification; no exhaustive escape audit or test matrix is established.`.
- Judgment: For a global-remapping candidate with address-taken state, ask whether the pass supports the concrete stored-or-passed address pattern at issue; the summary flag alone does not establish either acceptance or rejection.
- Reviewer intent: Determine whether a global-remapping pass supports the concrete ways a candidate's address is stored or passed before using address-taken state as an eligibility filter.
- Desired quality: Eligibility decisions aligned with the address-taking patterns the transformation is intended to support.
- Rationale: The reviewer explicitly made this condition depend on whether the optimization permits an address to be saved or passed. The reply cited one pass-as-argument use and the thread closed, but the supplied evidence does not demonstrate support for that use or for other escape forms. The frozen upstream records describe the flag but do not establish this remapping pass's contract, so the lesson supports a targeted question rather than an exhaustive escape taxonomy or test matrix.
- Scope: Candidate selection in an IPA global-remapping pass when address-taken state is being considered and the patch relies on a concrete stored-or-passed address use.
- Applies by paths: `hcc1/*remap*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `address_taken`
- Applies by change_kinds: `implementation`
- Checks:
  - In a changed global-candidate filter, note whether address-taken state is used or deliberately omitted.
  - Identify the concrete address-taking pattern on which the patch relies and ask whether the transformation is intended to preserve that stored-or-passed use.
  - Limit the conclusion to the pattern actually explained; do not infer support for other address escapes from one pass-as-argument example.
- Counterexamples:
  - A candidate whose address is never taken does not require this address-specific eligibility question.
  - One intended address passed to a function does not establish support for storing the address or for all other address-taken uses.
  - A pass that deliberately and explicitly rejects every address-taken candidate is not required by this lesson to admit them.
- Taste dimensions: `legality_boundary`, `evidence_calibration`
- Source intents: `hgcc-plugin:63087:f12faa03_f1444e2c`
- Related cards: `HG-EXP-0BB369D8BB7E962B`

## `HG-EXP-ED7B43712A6FBCCC` - Do not use predecessor count as a relevance proof

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Correctness-blocking for the matching patch shape: analyze the condition or provide an independent irrelevance proof; predecessor count alone is insufficient.`.
- Judgment: In loop-hoisting legality analysis, do not exclude a conditional block solely because it has multiple predecessors; include it unless a separate reachability or dependence proof establishes that it cannot affect the transformation.
- Reviewer intent: Require loop-hoist condition discovery to follow actual incoming reachability and data or control dependence so that ordinary CFG joins are not silently omitted.
- Desired quality: Complete and sound control-flow dependency checking before loop hoisting.
- Rationale: A multi-predecessor conditional can remain on relevant incoming control flow or define values used by the transformed region, so a shape-based omission can authorize an unsafe hoist. The frozen upstream snapshot has no exact API hit for the reviewed pass, so this draft does not claim that the same pass or defect exists in current upstream GCC.
- Scope: Loop-hoisting legality routines that discover incoming conditions across nontrivial CFG predecessor shapes.
- Applies by paths: `gcc/tree-ssa-*hoist*.cc`, `gcc/tree-ssa-tensor-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`, `SSA`
- Applies by keywords: `single_pred_p`
- Applies by change_kinds: `implementation`
- Checks:
  - For every conditional omitted by the legality walk, trace reachability from the relevant loop header and trace definitions into the transformed region; require an irrelevance proof independent of predecessor count.
  - Construct a CFG test in which a safety-relevant conditional has at least two predecessors, then inspect the pass dump or runtime oracle to confirm that the condition is analyzed and an unsafe hoist is rejected.
  - Change only the predecessor shape of an otherwise relevant conditional and compare legality results; the shape change must not make the condition disappear without a new proof.
- Counterexamples:
  - A join block may be excluded when it is proven unreachable from the relevant incoming region and none of its definitions can affect the transformation; the proof, not its predecessor count, justifies exclusion.
  - A single-predecessor conditional outside the relevant control and data slice need not be analyzed merely because its CFG shape is simple.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59832:4ae3d4b2_b112b079`
- Related cards: `HG-EXP-84B62A14F8799C57`, `HG-EXP-B6F8C131561863E0`, `HG-EXP-CEC6CCA05AC2964A`, `HG-EXP-D0C6E0C332B55AD6`
