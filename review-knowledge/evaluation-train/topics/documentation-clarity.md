# documentation_clarity

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-07B2E7FCDAB67896` - Check that a non-obvious SSA helper is clearly introduced

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `advisory documentation nit; request capitalization and additional explanation when a non-obvious helper's leading comment is terse`.
- Judgment: When a patch adds or revises a non-obvious SSA helper, ask whether its leading comment capitalizes its opening and explains behavior that the name alone does not reveal; inspect any nearby comment cited as a model before treating it as analogous documentation.
- Reviewer intent: Make the leading comment for a non-obvious SSA helper readable and informative by capitalizing its opening and expanding its behavior description.
- Desired quality: A capitalized, sufficiently informative leading comment that follows relevant nearby documentation style.
- Rationale: The reviewed helper traversed several SSA forms but had only a terse, lowercase-opening comment, and the reviewer requested both capitalization and expansion. The revised wording and the contents of the referenced header are not supplied, so the evidence supports this narrow documentation question rather than a general placement or duplication policy.
- Scope: Leading comments added or revised for non-obvious SSA-following helpers in plugin utility C++ sources.
- Applies by paths: `hcc1/*utils*.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `SSA_NAME`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Inspect the opening word of the leading function comment and compare its capitalization with nearby leading comments.
  - Read the helper's branches and verify that the comment conveys the non-obvious value-following or selection behavior rather than merely paraphrasing the function name.
  - If a nearby utility header or helper is proposed as a model, inspect its actual comment and use only genuinely analogous wording or detail.
- Counterexamples:
  - An incidental inline comment is outside this lesson.
  - A concise leading comment that already explains a straightforward helper does not need extra detail merely to become longer.
- Taste dimensions: `documentation_sufficiency`, `local_consistency`
- Source intents: `hgcc-plugin:63925:418c1385_42780dd8`
- Related cards: `HG-EXP-B5DCCB116CEDE0B2`, `HG-EXP-C9AEE79F98F4F2FE`

## `HG-EXP-5C15DF81813050A5` - Consider uppercase parameter references in nearby prose

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory comment-style preference within the touched comments; it is neither a correctness blocker nor evidence of a repository-wide rule.`.
- Judgment: In edited prose comments of this patch shape, consider spelling a formal parameter name in uppercase when the prose refers to it as a parameter; do not rename the identifier in code.
- Reviewer intent: Make prose references to formal parameters visually stand out while preserving the identifiers used by the function.
- Desired quality: Function comments in which references to formal parameters are easy to connect to the associated signature.
- Rationale: Uppercasing can make a parameter reference more conspicuous, which is the reviewer's stated purpose. One reviewed file and one current-source occurrence demonstrate the practice, but they do not establish a GCC-wide capitalization convention.
- Scope: Edited plain-prose comments immediately associated with C++ functions in the same optimization-plugin file class and repeating a formal parameter name.
- Applies by paths: `hcc1/ipa-linked-list-mempool-opt.cc`, `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `Return`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Read each edited prose comment together with the immediately associated function signature and identify words that exactly name formal parameters.
  - Where this preference is being applied, uppercase only those prose references and confirm that the signature and body retain the actual identifier spelling.
  - If a patch claims a file-wide cleanup, inspect the other touched comments in that file rather than inferring that untouched files follow the same preference.
  - Before transferring the preference to another file, compare its neighboring function comments for the local presentation used there.
- Counterexamples:
  - An ordinary prose word that is not a formal parameter should not be uppercased under this lesson.
  - A parameter that appears only in the signature or executable code is not a candidate for a comment-style edit.
  - A different file that consistently preserves lowercase parameter references is not overridden by this singleton evidence.
- Taste dimensions: `documentation_traceability`, `local_consistency`
- Source intents: `hgcc-plugin:63925:4a78098d_45fb4769`
- Related cards: `HG-EXP-B1F05E2F971B5042`, `HG-EXP-E79EE66D8DC311A2`

## `HG-EXP-C99BE86602915A55` - Clarify ambiguous comments beside conditional costing

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory documentation clarification; request clearer wording without blocking on an unproven cost-accounting theory.`.
- Judgment: When a patch adds a comment beside conditional statement-cost logic, ensure that the comment identifies its subject and explains its relation to the adjacent condition without requiring the reader to guess.
- Reviewer intent: Request clearer wording when a newly added comment does not make its subject or relation to adjacent conditional-cost logic apparent.
- Desired quality: Explanatory comments around conditional costing that are understandable from their immediate code context.
- Rationale: An ambiguous explanatory comment makes local control flow harder to understand and maintain. The evidence supports only a wording-clarity concern; it does not establish a duplicate charge, an alternate accounting site, or an exact-once cost invariant.
- Scope: Added or revised explanatory comments next to conditional statement-cost logic in loop-vectorizer implementations; the lesson concerns wording clarity only.
- Applies by paths: `gcc/tree-vect*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `record_stmt_cost`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Read the added or revised comment together with the adjacent condition and cost-recording call; identify its subject and claimed relationship using only the shown diff context.
  - Flag wording whose referents or causal connection cannot be resolved without guessing, and request a local rewording that states only what the code supports.
  - Keep the review focused on documentation clarity unless the diff independently exposes a costing defect; do not infer another recording site or require cost-model tests from this lesson alone.
- Counterexamples:
  - The comment's subject and its relation to the adjacent condition are explicit in the nearby code, so no expansion is needed.
  - The patch exposes a concrete missing or duplicate charge; review that implementation concern on its own evidence rather than treating it as a wording-only issue.
- Taste dimensions: `comment_clarity`, `local_reasoning`
- Source intents: `hgcc:62809:6be2046f_a570023c`
