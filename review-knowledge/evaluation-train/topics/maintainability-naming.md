# maintainability_naming

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-1D5352CF56ED456A` - Name nontrivial locals by their operational role

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `naming_nit`.
- Judgment: Give a nontrivial local object a role-revealing name when its construction and behavioral uses are separated; retain a short name only when established local convention makes the role immediately clear.
- Reviewer intent: Make the relationship between an object's construction and its later behavior apparent without requiring readers to reconstruct it from type information.
- Desired quality: Local names reveal the role of nontrivial analysis objects and remain consistent with nearby code.
- Rationale: A role-revealing name reduces the effort needed to connect an object with later method calls and remains understandable as surrounding logic grows.
- Scope: Nontrivial local analysis objects in IPA plugin implementations whose construction and later method calls are separated. Frozen upstream verification found no exact plugin API hit, and the historical follow-up does not show the reported rename, so the preferred spelling remains advisory and locally determined.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-lap.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `lap_alias_walker`, `bb_walk`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the declaration and every use of the local, then state the operational role conveyed by its current spelling without relying solely on its type.
  - Compare the spelling with analogous objects and naming conventions in the surrounding function and file.
  - After a rename, search the changed scope and compile it to detect stale references or accidental shadowing.
- Counterexamples:
  - A conventional loop index has a tiny scope and an immediately obvious role.
  - A short mathematical temporary is used only in one adjacent expression and matches established local notation.
- Taste dimensions: `role_revealing_names`, `local_consistency`
- Source intents: `hgcc:60121:953b34c7_4687dc38`
- Related cards: `HG-EXP-6800BE87E9144554`
