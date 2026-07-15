# commit_metadata

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-A8B7AD7FE2BFA153` - Clarify target tags used to request affected-target testing

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Non-blocking scope clarification; the evidence permits resolution in review discussion and establishes no commit-message placement or code-correctness requirement.`.
- Judgment: When a broadly applicable backport carries a target tag that could be read as target-only scope, ask whether the tag is retained to request testing for changed target cost data. In this patch shape, that clarification can resolve the concern in review; it does not establish a general tag-routing rule or require the explanation in the commit message.
- Reviewer intent: Determine whether a target tag on a non-target-specific backport denotes deliberate testing tied to changed target cost data rather than technical scope.
- Desired quality: Reviewers can distinguish broad patch applicability from the stated testing purpose of a target label.
- Rationale: The reviewer identified that the target tag could misstate the scope of a patch described as not target-specific. The author tied retention to both a target-cost change and an intent to test that target, and the reviewer accepted the clarification. This supports that narrow review question, not retention based on technical impact alone. The supplied testsuite material does not define local title-tag routing, and the no-exact-hit record does not verify the named cost mechanism.
- Scope: Non-target-specific backports whose subjects retain a target tag because the author says it requests testing after changing that target's cost data.
- Applies by paths: `/COMMIT_MSG`, `gcc/config/**/*`
- Applies by languages: `commit-message`, `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `backport`, `cost`
- Applies by change_kinds: `commit_message`, `implementation`, `test`
- Checks:
  - Compare the target tag with the implementation's stated applicability and flag the ambiguity when a broadly applicable patch could appear target-only.
  - Ask whether the tag deliberately requests testing for the target and whether the patch changes that target's cost data; require both facts before treating this historical resolution as analogous.
  - Resolve the issue as a clarification unless an explicit project convention or review request requires a metadata edit; do not infer an unshown CI-routing mechanism.
- Counterexamples:
  - A genuinely target-specific patch may use a target tag to state its technical scope without this ambiguity.
  - Merely touching target data, without an established testing purpose for the tag, is not the accepted retention case represented here.
  - A documented project convention that unambiguously defines the tag's routing meaning can answer the question without repeating this discussion in the commit message.
- Taste dimensions: `scope_precision`, `test_intent_clarity`
- Source intents: `hgcc:63053:cb4c6430_2e09cc41`
- Related cards: `HG-EXP-74A5C5344D829DFC`, `HG-EXP-F51874AD72DD0B40`

## `HG-EXP-EABA90AAF53D4E7B` - Correct Clear Typos in Change Subjects

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Minor direct editorial correction; verify the current subject before resolving.`.
- Judgment: When an edited change subject contains an unmistakable ordinary-word misspelling, request the minimal spelling correction without changing technical names or meaning.
- Reviewer intent: Keep the recorded change subject legible by correcting a clear ordinary-word misspelling.
- Desired quality: Legible, accurately spelled change subjects.
- Rationale: The source review identifies one specific subject typo and requests its corrected spelling. The author acknowledged the request, but the only supplied subject still contains the typo, so the evidence supports the editorial correction but not a claim that it was implemented or that repository searches were performed.
- Scope: A clear ordinary-word typo in an edited change subject; excludes semantic rewrites and exact technical names.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `sceanrios`
- Applies by change_kinds: `commit_message`
- Checks:
  - Read the changed subject and confirm that the flagged token is an ordinary word with an unambiguous intended spelling.
  - Request only the spelling substitution and verify that the rest of the subject's meaning and any exact identifiers remain unchanged.
  - Before resolving the comment, compare the current subject metadata with the requested spelling; do not treat an acknowledgment alone as implementation evidence.
- Counterexamples:
  - Do not normalize a token that is an exact identifier or quoted external name merely because it resembles a misspelling.
  - If the intended word is ambiguous, ask for clarification instead of prescribing a spelling.
- Taste dimensions: `editorial_precision`, `metadata_legibility`
- Source intents: `hgcc-plugin:63210:68234f28_6a792593`
