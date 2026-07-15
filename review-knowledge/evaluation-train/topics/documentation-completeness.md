# documentation_completeness

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-C02587DAD5C5F3E3` - Document the new helper nearest the review locator

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Minor documentation request confined to the nearest unambiguous helper; it is not a correctness blocker or evidence of a universal helper-comment rule.`.
- Judgment: When a missing-documentation comment is located immediately before a newly added nontrivial helper, add a concise purpose comment to that helper; plural wording alone does not establish a group-wide request.
- Reviewer intent: Make the newly added helper nearest the review locator understandable at its definition with a concise function comment.
- Desired quality: A directly flagged nontrivial helper whose purpose is clear at its definition without imposing unsupported documentation requirements on neighboring functions.
- Rationale: The locator immediately precedes one fully added static Boolean helper. Nearby definitions show mixed documentation, so proximity and plural wording do not prove that every adjacent helper was targeted. The evidence supports a localized purpose comment without prescribing an exhaustive operand or result contract.
- Scope: New static Boolean helpers in compiler-plugin IPA C++ sources when a missing-function-comment request is located directly at that helper.
- Applies by paths: `plugin/**/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `static`, `bool`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Identify the new function definition immediately following the documented gap in the current diff.
  - Inspect the lines directly preceding that definition and determine whether a function-level purpose comment is absent.
  - If absent, request a concise comment that accurately describes the helper's visible purpose without inventing contract details.
  - Inspect the revised diff for the added comment instead of treating an acknowledgment as proof, and do not expand the request to adjacent helpers without separate evidence.
- Counterexamples:
  - The current review explicitly identifies a range or names several helpers, in which case a group-wide documentation check is supported.
  - The directly targeted helper already has an adequate declaration-level or definition-level purpose comment.
  - An adjacent helper is undocumented but is outside the locator and has no separate current evidence requiring a comment.
- Taste dimensions: `documentation_completeness`, `local_understandability`
- Source intents: `hgcc:60174:83b51f13_6e33d951`
- Related cards: `HG-EXP-08929729C8F93E2B`, `HG-EXP-12098FE1FF69E628`, `HG-EXP-DF59DF76B8164B64`
