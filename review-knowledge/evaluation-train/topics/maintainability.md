# maintainability

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-7D0E1327704EA291` - Inline a one-use reduction record into its container

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Optional maintainability suggestion after confirming that the local has no independent semantic role; no behavioral or diagnostic defect is implied.`.
- Judgment: When a reduction record is aggregate-constructed, used only by an adjacent dump, and then unconditionally appended, consider constructing it directly in the container and passing the inserted element to the dump. Keep the local when it has a validation, mutation, conditional-insertion, reuse, or identity role.
- Reviewer intent: Remove a named reduction value when it only stages an aggregate for immediate container insertion and an adjacent dump.
- Desired quality: A direct construction-and-insertion sequence without an unnecessary local or repeated type reference.
- Rationale: In this patch shape, the named value only stages fields between construction and insertion, so direct insertion removes a declaration and an extra name to follow. This is a readability simplification, not evidence that pre-insertion and post-insertion diagnostics can diverge.
- Scope: Loop-reduction aggregate values constructed near an unconditional container append and otherwise used only by an adjacent dump or inspection.
- Applies by paths: `**/*unroll*.cc`, `hcc1/tree-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `dump_reduction`, `m_reductions`, `safe_push`
- Applies by change_kinds: `implementation`
- Checks:
  - List every use of the named reduction value and confirm that it is only constructed, passed to the adjacent dump, and unconditionally appended.
  - Verify that the value is not validated, mutated, conditionally inserted, reused, or address-observed before removing the local.
  - Confirm that the insertion API accepts direct aggregate construction and that the newly appended element can be referenced safely by the adjacent call.
  - If the dump moves after insertion, verify from the actual control flow that insertion is unconditional and that the accessor denotes the element just appended.
  - Inspect the changed lines to confirm that direct insertion and the corresponding adjacent use are both present.
- Counterexamples:
  - Keep the local when its fields are populated or validated in multiple steps before insertion.
  - Keep the local when insertion is conditional or when the container accessor does not necessarily identify the newly inserted element.
  - A value reused after insertion or observed by address has a role beyond staging and does not match this simplification.
  - A separately created pointer or owned object requires its allocation and identity semantics to be reviewed before applying this value-aggregate pattern.
- Taste dimensions: `implementation_simplicity`, `data_flow_clarity`
- Source intents: `hgcc-plugin:63219:7aa3f8ec_14c9a27b`
- Related cards: `HG-EXP-356D851BE53BDCA2`, `HG-EXP-87B5A62AAE0C6D30`, `HG-EXP-C0DB21EA9A6D33DE`, `HG-EXP-C642BDEF46D17048`
