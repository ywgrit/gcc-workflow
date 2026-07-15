# naming_documentation

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-2F09ADD1C127C567` - Correct Conversion-Helper Names and Add Purpose Comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor advisory correction limited to the local spelling and purpose comment.`.
- Judgment: When a newly introduced internal conversion helper has an apparent naming typo and no function comment, correct the spelling consistently and add a concise comment describing the helper's actual purpose.
- Reviewer intent: Correct an unclear or misspelled new conversion-helper name and add a concise function comment so its purpose is evident at the declaration.
- Desired quality: New internal helpers whose names are correctly spelled and whose non-obvious purpose is clear from a local comment.
- Rationale: A misspelled name and absent function comment make a new helper's role harder to recognize. The evidence supports this local naming-and-comment correction, but not a prescribed mutation-and-fallback contract or a broader caller audit.
- Scope: New internal conversion helpers in loop-transformation C++ sources where the diff shows an apparent identifier typo and lacks a concise purpose comment.
- Applies by paths: `plugin/hcc1/tree-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `CONVERT_EXPR`, `FIX_TRUNC_EXPR`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Compare each newly added conversion helper's identifier with its implementation and neighboring helper names, and flag an apparent typo or inconsistent operation term.
  - For a proposed correction, search the changed file for declarations, definitions, and calls using the affected name and verify that the local rename is consistent.
  - Check whether the helper lacks a function-level comment and has a non-obvious purpose; if so, request a concise description grounded in the behavior visible in the diff.
  - Read any added comment against the implementation and remove claims about behavior that the helper does not demonstrate.
- Counterexamples:
  - A correctly spelled, self-explanatory one-line local helper does not need an extra comment merely because it performs a conversion.
  - An established project term used consistently by neighboring interfaces should not be treated as a typo solely because it is unfamiliar.
  - A helper that performs several kinds of normalization should not receive a narrowly directional name based on only one branch.
- Taste dimensions: `naming_clarity`, `local_documentation`, `semantic_accuracy`
- Source intents: `hgcc:60584:a6cf434d_62a2a789`
- Related cards: `HG-EXP-1878CEA2224B0C6F`, `HG-EXP-47F3CA4770D64212`
