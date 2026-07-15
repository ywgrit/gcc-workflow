# commit_message_wording

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-ACA22C259E7A163C` - Keep a tagged subject's leading action grammatically direct

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory wording nit confined to the matching token, position, and grammatical role; it establishes neither a repository-wide verb-form rule nor the historical final wording.`.
- Judgment: When a tagged subject begins with the matching inflected action token identified by applicability, suggest the corresponding base form only when the token functions as the subject's predicate. Treat the edit as an advisory local preference, not a general verb-form rule.
- Reviewer intent: Make the subject's leading predicate grammatically express the action performed by the patch.
- Desired quality: A commit subject whose leading action wording is grammatically coherent in the demonstrated tagged-subject shape.
- Rationale: The source supports one explicitly minor substitution of a leading subject word and supplies no explanation for it. Because the word occupies the action-predicate position, grammatical coherence is the narrowest transferable purpose supported by the edit. The author reported a modification and the thread was closed, but the supplied commit-message context still shows the original form, so the resulting edit is not verified. The cited formatting guidance requires a brief subject but establishes no grammatical-mood convention.
- Scope: Tagged commit subjects whose first post-tag token matches the observed inflected word and functions as the subject's action predicate; other verbs, constructions, and body text are excluded.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `Enhanced`
- Applies by change_kinds: `commit_message`
- Checks:
  - Inspect the commit subject and confirm that the matching token is its first word after any tag.
  - Determine whether the token functions as the subject's action predicate rather than appearing adjectivally, in quoted text, or in the message body.
  - Offer the corresponding base-form substitution only as an advisory edit for that matching token and grammatical role.
  - Verify any revision in the commit message itself instead of inferring it from an acknowledgement.
- Counterexamples:
  - A different leading verb, even in an analogous action-led subject, is not covered by this singleton preference.
  - An occurrence in explanatory prose, quoted text, or an adjectival phrase is outside the observed subject shape.
  - Do not apply the substitution when it would change the intended meaning.
- Taste dimensions: `grammatical_clarity`, `editorial_preference`
- Source intents: `hgcc:60324:a66a876f_d026eb67`
- Related cards: `HG-EXP-C9AD8997AFA5677F`
