# commit_message_rationale

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-A7467FA6349819AC` - Explain why a special escape treatment is needed

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Substantive commit-message rationale request for this patch shape; it establishes no separate implementation-correctness requirement.`.
- Judgment: When a commit subject announces a special escape treatment but the message has no explanatory body, request a rationale grounded in the patch; do not infer a correctness failure, policy boundary, or operand exception that the available implementation evidence does not establish.
- Reviewer intent: Make the commit log explain why the specially described escape treatment is needed without inventing that reason from the title.
- Desired quality: A commit message that records the patch-evidenced motivation for a non-obvious escape treatment.
- Rationale: The captured message is title-only and names a special escape check without explaining its purpose. The reviewer substantively requested an explanation, but the supplied context contains neither the implementation diff nor a revised message. It therefore supports a commit-log rationale request, not any particular technical cause, behavior, or completion claim; the terminology suggestion in the same thread was tentative.
- Scope: Title-only commit messages that name a special pointer-related escape treatment without an explanatory body; no implementation-language, analysis-domain, or correctness boundary is established by the supplied evidence.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `escape`, `void`
- Applies by change_kinds: `commit_message`
- Checks:
  - Read the commit body and determine whether it explains why the special treatment named by the subject is needed rather than merely restating the mechanism.
  - Use the implementation diff to identify only motivations and triggering conditions that the patch actually demonstrates before proposing explanatory text.
  - Keep any tentative terminology suggestion separate from the rationale request unless the patch establishes the intended term.
  - Inspect the current patch-set message directly; an acknowledgment or resolved thread does not prove that an explanatory body was added.
- Counterexamples:
  - Do not request another explanation when the commit body already states the patch-evidenced reason for the treatment.
  - A wording-only rename with no demonstrated behavioral decision calls for terminology review, not an invented design rationale.
  - When implementation evidence does not reveal the reason, ask the author for it instead of supplying a speculative correctness story.
- Taste dimensions: `historical_explainability`, `evidence_discipline`
- Source intents: `hgcc:60467:0858ca6e_9dc66ddd`
- Related cards: `HG-EXP-6026D9A625A3C581`, `HG-EXP-9202EE51EE364017`, `HG-EXP-A6B26276FE6835EA`, `HG-EXP-E45D99888E604A3C`
