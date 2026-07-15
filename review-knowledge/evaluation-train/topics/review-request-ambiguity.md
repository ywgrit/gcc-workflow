# review_request_ambiguity

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-9DBF99552A9622E7` - Recover the referent of a bare repeat request

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Clarification question only; the evidence establishes no enforceable technical requirement, blocking defect, completed check, or result.`.
- Judgment: A bare patch-level request to check again supports only the fact that another check was wanted. Recover or ask for its referent before deriving any code, test, validation, or completion requirement.
- Reviewer intent: Request that something be checked again, while leaving its subject, method, and expected result unspecified.
- Desired quality: Faithful handling of an unresolved repeat request without assigning it an unevidenced technical meaning.
- Rationale: The sole message is an unexplained repeat request. The complete patch-level context supplies a change subject and file list but no antecedent, checker, prior result, artifact, requested method, or reply. Those metadata do not identify the request's referent, and the resolved state does not demonstrate that any particular check occurred.
- Scope: Patch-level review threads whose only substantive content is an unqualified repeat request and whose complete surrounding context supplies no antecedent; no implementation, test, or validation domain is established.
- Applies by paths: `/PATCHSET_LEVEL`
- Applies by languages: `none`
- Applies by ir: `NONE`
- Applies by keywords: `recheck`
- Applies by change_kinds: `implementation`
- Checks:
  - Read the complete surrounding thread and patch-set description for an explicit antecedent identifying what should be checked again.
  - If no antecedent exists, ask for the code, test, artifact, review action, or result to which the request refers before recording a technical requirement.
  - Keep the patch subject and changed-file metadata separate from the request's meaning; they do not establish a validation method or failure by themselves.
  - Require an actual reply, result, or subsequent diff before recording that a check was performed; resolution metadata alone is insufficient.
- Counterexamples:
  - When an immediately preceding discussion names a specific check, a short repeat request can refer to that check without further interpretation.
  - An explicit request naming a test, configuration, and expected result should be evaluated directly rather than treated as referent-free.
  - A compiler-fix subject alone does not convert an unexplained repeat request into a rerun or regression-testing mandate.
- Taste dimensions: `evidence_precision`, `review_traceability`
- Source intents: `hgcc:65131:face03f5_8b745d45`
- Related cards: `HG-EXP-291C3CD475456283`, `HG-EXP-69D9DC5A404CBB9B`, `HG-EXP-F9AF624670F29909`
