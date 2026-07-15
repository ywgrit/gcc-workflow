# ir_canonicalization

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-F1FF9BD7E553C3DB` - Remove transformation-created IV forms when the copy is redundant

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory simplification, contingent on local def-use evidence that the copied definition and its recognition case serve no other purpose.`.
- Judgment: When a loop transformation copies an existing induction-variable update solely to feed a new exit condition, check whether the condition can reuse the existing update; if local def-use analysis shows that it can, remove both the copy and the recognition case needed only for the copied form.
- Reviewer intent: Trace an extra induction-variable form back to the transformation that creates it and simplify away a redundant copied update instead of preserving a recognizer exception.
- Desired quality: Loop transformations that introduce only the SSA forms needed to express their result.
- Rationale: The thread identified the extra recognized form as a fresh SSA name produced while normalizing a loop and later reported that the condition could use the original update, allowing the copy and its recognition case to be removed. This supports a case-specific simplification lesson. It does not establish that analysis and transformation phases must accept identical forms or that the removed form could bypass legality checks. The frozen source search found no exact current implementation match.
- Scope: Loop SSA transformations that copy an existing induction-variable update into a generated exiting block and add recognition specifically for the resulting condition operand.
- Applies by paths: `gcc/tree-ssa-loop-*.cc`, `gcc/tree-ssa-loop-manip.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `SSA_NAME`, `PHI`
- Applies by change_kinds: `implementation`
- Checks:
  - For each new IV-related SSA definition in the diff, trace its defining statement and uses to determine whether it duplicates an existing update only for a generated condition.
  - Compare any new recognizer branch with the representation created by the transformation and determine whether the branch has a purpose beyond that generated artifact.
  - Before replacing a copied name, verify from the CFG and def-use context that the existing update is available at the condition and supplies the intended value and type.
  - If the copy is removed, inspect the revised diff or loop dump to confirm that the condition uses the existing update and that the artifact-only recognition case is also gone.
- Counterexamples:
  - The new definition computes or converts a distinct value rather than duplicating the existing update.
  - The existing update is not available at the generated condition, so reuse would require a separate transformation change.
  - The recognized form can also arise independently of the redundant copy; deleting it on the basis of this lesson would be unsupported.
- Taste dimensions: `canonical_ir_representation`, `avoid_self_created_special_cases`
- Source intents: `hgcc:63979:0a0d8aed_c48ed004`
- Related cards: `HG-EXP-92C1712A7672BFC6`, `HG-EXP-CD55369C974C0B2C`, `HG-EXP-F2BA1F4829780B0A`, `HG-EXP-F970224939B50CCB`
