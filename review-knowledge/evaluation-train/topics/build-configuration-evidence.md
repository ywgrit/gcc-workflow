# build_configuration_evidence

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-DD308E42CD40C4CA` - Require fresh support for a dependency deletion

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Direct deletion request in the source case; review-question only for analogous manifests because the source gives no transferable reason.`.
- Judgment: What target-specific evidence supports deleting the requirements entry? A prior request that gives no reason is not sufficient support for applying the same deletion elsewhere.
- Reviewer intent: Remove the challenged dependency entry from a particular target manifest; no transferable reason for the correction is recorded.
- Desired quality: Target-local dependency decisions whose basis is visible in the current change rather than inferred from an earlier unexplained deletion request.
- Rationale: The source records a direct deletion request and an acknowledgment, but supplies neither a reason for the request nor a revised manifest showing the result. It therefore establishes only a target-local correction, not that the dependency is unused or inappropriate in analogous environments.
- Scope: Requirements-style build manifests where a dependency entry is removed or omitted by analogy to an unexplained target-local review request.
- Applies by paths: `build-script/requirements.txt`, `**/requirements.txt`
- Applies by languages: `text`
- Applies by ir: `NONE`
- Applies by keywords: `fftw`
- Applies by change_kinds: `build`, `new_file`
- Checks:
  - For a new requirements-manifest diff that deletes or omits the matched entry, identify the build target and locate an explicit rationale in the current change.
  - Distinguish current target evidence from a prior review request or acknowledgment; the latter does not establish why the entry should be absent here.
  - Inspect the revised manifest itself to confirm the requested deletion instead of treating a reply as proof of file contents.
- Counterexamples:
  - The current change independently supplies target-specific evidence supporting the deletion; evaluate that evidence rather than relying on the historical request.
  - The current target requires the entry, so copying an unexplained deletion from another target would be unsupported.
  - The diff corrects a package identifier while retaining the dependency; that is a naming correction, not this deletion question.
- Taste dimensions: `evidence_discipline`, `scope_precision`
- Source intents: `hgcc:62357:e7ff10f1_2b775156`
