# patch_series_structure

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-3FBE294DD56E7F07` - Reconsider a series when a field is used before it is added

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory ordering suggestion for the observed dependency; this lesson alone does not justify blocking on exhaustive prefix builds or rebuilt-series evidence.`.
- Judgment: If one patch is shown to use a field that a later patch adds, suggest reordering or repartitioning those patches so the declaration accompanies or precedes that use.
- Reviewer intent: Notice a concrete declaration-and-use dependency across patches and suggest ordering the declaration no later than the dependent use.
- Desired quality: An ordering for the implicated patches that does not leave the shown dependent use without its field declaration.
- Rationale: A declaration that follows its shown dependent use is a concrete reason to question the local series order. The supplied evidence does not show an intermediate build diagnostic or establish broader review, bisection, or selective-application benefits; the remaining current-source hit confirms a current use, not the historical order or repair.
- Scope: Target-backend C++ patch series where the supplied comparison shows a field used in one patch and declared only in a later patch.
- Applies by paths: `gcc/config/*/*.h`, `gcc/config/*/*.cc`, `/PATCHSET_LEVEL`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `processor_costs`
- Applies by change_kinds: `interface`, `implementation`
- Checks:
  - Compare the relevant patches to identify the exact owning type, field declaration, dependent use, and their order in the series.
  - Inspect the stated base and earlier patches for an existing declaration available to the dependent patch.
  - Distinguish the exact member path from similarly named fields in other nested or enclosing structures.
  - After a proposed reorder or repartition, inspect the affected patches to confirm that the declaration no longer follows the shown use; do not treat an acknowledgment alone as proof.
- Counterexamples:
  - No reorder is supported when the declaration is already present on the stated base or in an earlier patch.
  - A similarly named field under a different owning structure is not evidence that the reviewed declaration and use are the same interface.
  - The lesson does not apply when the declaration and its first dependent use are introduced together in one patch.
- Taste dimensions: `dependency_order_clarity`, `independent_patch_buildability`
- Source intents: `hgcc:63944:c209f93a_5cfecba5`
