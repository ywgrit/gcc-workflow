# dependency_hygiene

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-07C6E1B7AB2EF0F4` - Audit a new C++ source's include block

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `advisory cleanup request; this experience does not mandate removal of any particular header`.
- Judgment: When a patch adds a C++ translation unit with a large include block, ask whether exact duplicate directives and headers with no apparent use should be removed, and verify the resulting cleanup in the submitted diff.
- Reviewer intent: Prompt a focused audit of a new C++ translation unit's include list for duplicate or apparently unnecessary headers.
- Desired quality: An include block with exact repetitions removed and each remaining entry plausibly needed by the translation unit.
- Rationale: Exact repeated include directives were visible in the reviewed block, while the reviewer only suggested that additional headers might be unnecessary. The reply reports a tool-assisted revision but does not show the resulting include set, so the history supports an advisory audit rather than any mandatory analysis method or claim that a particular header is removable.
- Scope: New plugin C++ translation units with a large include block containing visible repetitions or credible unused-header candidates.
- Applies by paths: `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `#include`
- Applies by change_kinds: `implementation`, `new_file`
- Checks:
  - Scan the changed include block for exact repeated include directives.
  - For each additional header questioned as unnecessary, inspect the complete translation unit for a concrete use before proposing its removal.
  - When cleanup is reported, inspect the follow-up diff to identify the include changes actually made rather than inferring the result from a tool-use acknowledgment.
- Counterexamples:
  - A short or unchanged include block with no visible repetition or credible unused-header candidate is outside this patch shape.
  - A header with a concrete use in the translation unit should not be removed merely to reduce the include count.
- Taste dimensions: `dependency_hygiene`, `diff_verifiability`
- Source intents: `hgcc-plugin:63219:ff1acf80_06a58da9`

## `HG-EXP-FB9289106CD32FC7` - Question an apparently unused vector header

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Nit-level advisory question; absence from a partial review window is insufficient for a removal demand, and the evidence does not support claiming reviewer verification of a later revision.`.
- Judgment: When a new C++ source includes \`\<vector\>\` but the visible code shows only project \`vec\` types, ask whether the header is used and request removal only after checking the complete translation unit.
- Reviewer intent: Challenge a newly added \`\<vector\>\` include when it appears unused, and request removal only after nonuse is established.
- Desired quality: A new C++ translation unit that does not retain \`\<vector\>\` when none of its code requires that header.
- Rationale: The frozen window shows \`\<vector\>\` and several project \`vec\` uses but no visible standard-vector use. Because that window covers only part of the translation unit, it cannot prove nonuse; the review thread supports a narrow nit-level question and an author-reported removal, not a broader dependency rule or a claim that a revised diff was inspected.
- Scope: New C++ sources under \`plugin/hcc1/\` that add \`\<vector\>\` while the visible added code uses project \`vec\` types and does not establish a standard-vector use; a complete-file check is required.
- Applies by paths: `plugin/hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `<vector>`, `vec`
- Applies by change_kinds: `implementation`, `new_file`
- Checks:
  - When a matching new source adds \`\<vector\>\`, inspect the complete translation unit for code that requires the header.
  - Identify the actual referenced types and facilities rather than treating the similar spelling of project \`vec\` types as proof either that \`\<vector\>\` is used or that it is unused.
  - If the complete-file inspection finds no required use, raise removal as a nit-level question; retain the header when such a use is found.
- Counterexamples:
  - Retain \`\<vector\>\` when the translation unit contains code that requires the header.
  - Do not conclude that \`\<vector\>\` is unused merely because no use appears in a partial diff window.
- Taste dimensions: `minimal_dependencies`
- Source intents: `hgcc:60135:2f09238f_2d1cc26d`

## `HG-EXP-FB97E7DB66009044` - Audit a visibly repetitive include block

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory cleanup question; removal is requested only for entries established as unnecessary in the reviewed change.`.
- Judgment: When a newly added C++ plugin source has a long include block with exact repeated directives, ask for an include audit and request removal only of entries confirmed unnecessary.
- Reviewer intent: Prompt a focused audit of a large new include block that visibly repeats header directives, removing only entries found unnecessary.
- Desired quality: A newly added include block has no exact repetitions or other entries that the review establishes as unnecessary.
- Rationale: Exact repetitions provide concrete grounds for questioning the include block, but the source comment is tentative and the supplied context does not show the resulting removals. No broader preprocessing, tool-behavior, or configuration-build rule is established.
- Scope: New C++ plugin translation units whose added include block visibly repeats one or more header directives.
- Applies by paths: `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `INCLUDE`
- Applies by change_kinds: `implementation`, `new_file`
- Checks:
  - Scan the newly added include block for exact repetitions of the same header directive.
  - Use visible repetitions and headers with no evident connection to the reviewed code as candidates for an author question rather than asserting that every candidate is unused.
  - Inspect the revised diff to see which include directives changed before recording the audit as completed.
- Counterexamples:
  - A header with an evident use in the reviewed source is not unnecessary merely because the include block is long.
  - Two distinct headers with similar names are not duplicate directives.
- Taste dimensions: `minimal_dependencies`, `local_clarity`
- Source intents: `hgcc-plugin:63219:ff1acf80_06a58da9`
