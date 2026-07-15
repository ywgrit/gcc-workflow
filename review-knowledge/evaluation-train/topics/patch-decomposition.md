# patch_decomposition

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-B2800964FD1097FD` - Ask whether distinct feature work can be split

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Exploratory and advisory only; the source supports neither a mandatory split nor approval of an unsplit patch.`.
- Judgment: When a patch presents distinct feature areas, ask whether they can be submitted as separate review units. If a direct cross-feature data-structure or interface dependency is cited, inspect that dependency before deciding whether a split is feasible; neither the reply nor thread resolution alone proves the answer.
- Reviewer intent: Make a multi-feature patch easier to review by questioning whether its distinct feature areas can be separated.
- Desired quality: Clear feature boundaries and a coherent review unit without overlooking direct dependencies between the proposed parts.
- Rationale: The exchange supports an exploratory request to split two perceived parts and an author's claim that one part consumes data structures defined by the other. It contains no follow-up validating that dependency or confirming the final decomposition. The transferable lesson is therefore to question mixed feature scope and inspect claimed coupling, not to mandate a split or approve an atomic exception. The frozen source search does not establish the coupling in current upstream code.
- Scope: Patch-set-level review of compiler-plugin implementation and interface changes that appear to combine distinct feature areas, particularly where a claimed data-structure dependency crosses the proposed boundary.
- Applies by paths: `/PATCHSET_LEVEL`, `hcc1/*.cc`, `hcc1/include/*.h`
- Applies by languages: `c++`, `none`
- Applies by ir: `NONE`
- Applies by keywords: `array-remap`, `loop-strip-mining`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Group changed implementation and interface files by the feature or behavior they modify and identify whether the patch presents distinct feature areas.
  - Ask at patch-set level whether those areas can be separate submissions; do not add build, test-oracle, reversion, or intermediate-state requirements unless the current diff independently supports them.
  - If coupling is offered as a reason not to split, trace the cited changed data structure or interface from its definition in one group to its uses in the other.
  - Read the actual follow-up for an explicit decomposition decision; do not treat resolved status as approval either of splitting or of keeping the patch combined.
- Counterexamples:
  - A large change serving one coherent feature is not multi-feature merely because it touches many files or directories.
  - A direct dependency between changing data structures and their consumers can make a proposed boundary non-obvious; this lesson calls for investigation, not an automatic requirement or waiver.
  - Shared terminology or development history alone does not demonstrate that two feature areas cannot be separated.
- Taste dimensions: `reviewability`, `scope_cohesion`
- Source intents: `hgcc-plugin:63087:336d08cd_2e51ec08`
- Related cards: `HG-EXP-383B4714CBA09A4F`, `HG-EXP-601B044F2E34E2DF`
