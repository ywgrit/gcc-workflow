# naming_clarity

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-8345FAEEE06A930D` - Treat a longer repository name as a non-blocking clarity suggestion

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Non-blocking naming suggestion; the source does not support requiring a rename after the name is stated to be decided.`.
- Judgment: When review explicitly questions an abbreviated repository name, ask whether a stated longer alternative communicates the repository identity better, while keeping the request non-blocking if the name has already been decided.
- Reviewer intent: Invite consideration of a more descriptive repository name when the current name appears overly abbreviated.
- Desired quality: A repository name whose descriptiveness has been considered without turning one naming preference into a mandatory policy.
- Rationale: The source contains one preference for a longer repository name and a response that the existing name was already decided. It supports this narrow naming question and its non-blocking strength, but not claims about ambiguity in listings, public references, compatibility costs, or a general rename policy.
- Scope: Review discussions that explicitly compare an abbreviated repository name with a specific longer alternative; excludes naming decisions for branches, packages, executables, and internal identifiers.
- Applies by paths: `/COMMIT_MSG`, `**/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `repository`
- Applies by change_kinds: `commit_message`
- Checks:
  - Confirm that the discussion concerns the repository name itself rather than a branch, package, executable, or internal identifier.
  - Compare the names only for the additional identity conveyed by the proposed alternative; do not assert collisions or user confusion without evidence in the reviewed materials.
  - If maintainers state that the repository name has already been decided, leave the proposal non-blocking unless separate current policy supplied in the review requires a change.
- Counterexamples:
  - The abbreviated token names a branch, package, executable, or internal symbol rather than the repository.
  - The longer alternative merely adds generic length without conveying a clearer identity.
  - The repository name is outside the reviewed change's control and maintainers state that the naming decision is already fixed.
- Taste dimensions: `naming_clarity`, `review_restraint`
- Source intents: `hgcc:57561:e827ed14_75c10885`

## `HG-EXP-904AA8A1DF383D06` - Clarify Obsolete Abbreviations on Visibility-Expanded Helpers

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Clarification-level finding: ask what the abbreviation means, and request alignment only after the review establishes that it is an obsolete pass label.`.
- Judgment: When a helper is made non-file-local and its name contains an unexplained abbreviation that differs from surrounding pass terminology, clarify what the abbreviation denotes; if it denotes only a former pass name, align the helper name with the current term.
- Reviewer intent: Keep a helper name intelligible when its visibility expands by clarifying an unexplained abbreviation and aligning it with current pass terminology if it denotes only a former pass name.
- Desired quality: Visibility-expanded helper names that are understandable and consistent with the current terminology of their owning pass.
- Rationale: The reviewed declaration lost file-local linkage while retaining an abbreviation the reviewer could not interpret; the reply identified it as a former pass name and reported adopting the current term. This supports clarifying that changed identifier. The supplied current-source record is only a no-exact-hit limitation, so it does not support a broader terminology sweep.
- Scope: Visibility-expanding helper declarations in C++ heap-array-elimination plugin code when the helper abbreviation is unexplained locally and may reflect a former pass name.
- Applies by paths: `plugin/hcc1/*heap-array-elimination*.cc`, `plugin/hcc1/tree-heap-array-elimination.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `static`
- Applies by change_kinds: `interface`, `implementation`
- Checks:
  - For a declaration that loses file-local linkage, compare abbreviations in the helper name with pass terminology visible in the file and included headers.
  - If an abbreviation is not explained by the surrounding code, ask what it denotes and whether it remains current or refers only to a former pass name.
  - When the abbreviation is confirmed to be only a former pass name, inspect the revised declaration and confirm that its name uses the current pass terminology.
- Counterexamples:
  - An abbreviation that is explained nearby and remains the pass's current term does not need renaming under this lesson.
  - An unchanged file-local helper in a patch that changes neither its name nor its visibility does not justify a wider naming inventory.
- Taste dimensions: `naming_clarity`, `terminology_consistency`
- Source intents: `hgcc:59504:de134cc5_a2cb7132`
- Related cards: `HG-EXP-3AF88DCDF75909AE`
