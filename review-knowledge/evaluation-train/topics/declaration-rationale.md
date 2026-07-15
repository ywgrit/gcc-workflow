# declaration_rationale

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-340094E1713ADDE3` - Clarify the purpose of an inline-qualifier request

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `The historical declaration request was direct, but broader application remains a clarification question because its engineering rationale was not supplied.`.
- Judgment: When review requests an inline qualifier for a new implementation-file predicate without explaining why, verify the requested edit and clarify the property the qualifier is intended to protect before applying the request as a reusable convention.
- Reviewer intent: Make the declaration form of a newly added implementation-file predicate deliberate and reviewable, while the supplied evidence leaves the purpose of the inline qualifier unresolved.
- Desired quality: Declaration qualifiers whose intended role is explicit enough to review without creating an unsupported convention for analogous helpers.
- Rationale: The hunk adds a short predicate, and the review supplies only a combined qualifier request followed by an acknowledgment. The captured revision does not demonstrate the edit, and no supplied evidence connects the inline qualifier to performance, local style, linkage, or interface semantics. The transferable lesson is therefore to clarify and verify the declaration decision, not to impose the qualifier on other predicates.
- Scope: Bare inline-qualifier requests for newly added short predicates in plugin structure-transformation C++ implementation files; this concerns unresolved declaration rationale, not a general inlining policy.
- Applies by paths: `hcc1/*struct*reorg*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `inline`
- Applies by change_kinds: `implementation`
- Checks:
  - Read the full declaration discussion and determine whether the inline qualifier has a stated purpose distinct from any accompanying linkage qualifier.
  - Inspect the revised declaration itself to verify whether the requested form was applied; do not treat an acknowledgment as proof of the edit.
  - Before requesting the same qualifier on another helper, identify evidence in that diff or an applicable convention that establishes the same declaration concern.
- Counterexamples:
  - An explicit local convention or documented interface requirement already explains the qualifier and can be reviewed on that independent evidence.
  - A declaration for which no qualifier is being added, removed, or questioned does not trigger this review question.
- Taste dimensions: `declaration_precision`, `evidence_bounded_review`
- Source intents: `hgcc-plugin:63210:6c94d862_dda12810`
- Related cards: `HG-EXP-4CC4A78F658EBD5E`, `HG-EXP-B0496905AD09D80B`
