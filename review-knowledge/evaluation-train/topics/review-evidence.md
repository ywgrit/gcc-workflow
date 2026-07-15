# review_evidence

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-4A0595983697A947` - Keep vague patch-set notices evidentially narrow

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Informational evidence-handling guidance only; the notice establishes neither a code defect nor a required re-review action.`.
- Judgment: A patch-set notice that only reports a code adjustment establishes no specific changed scope, linked finding, or required review action; do not infer those details from the notice alone.
- Reviewer intent: Preserve the distinction between what a nonspecific patch-set status notice states and what remains unknown.
- Desired quality: Review claims that do not exceed the explicit content of patch-set metadata.
- Rationale: The source message reports only that code was adjusted. It names no affected area, prior finding, review consequence, or requested action, and the supplied context contains no comparison with the preceding revision. The transferable lesson is therefore limited to evidence handling; a revision-comparison or re-review workflow would be unsupported.
- Scope: Nonspecific patch-set-level metadata that reports a code adjustment without identifying affected areas, linked findings, or a requested review action.
- Applies by paths: `/PATCHSET_LEVEL`
- Applies by languages: `none`
- Applies by ir: `NONE`
- Applies by keywords: `PATCHSET_LEVEL`
- Applies by change_kinds: `implementation`
- Checks:
  - Read the patch-set notice and identify whether it explicitly names an affected file or component, a finding, or a requested review action.
  - When those details are absent, record them as unknown rather than supplying them from the notice's generic wording.
  - For any claim about changed hunks, materiality, or review impact, locate and cite separate evidence in the current diff or review thread.
  - Confirm that the notice is not being used by itself to reopen, invalidate, retain, or resolve an earlier finding.
- Counterexamples:
  - A patch-set notice explicitly identifies the changed component and requests reconsideration of a named finding; those stated details need not be treated as unknown, although code claims still require supporting evidence.
  - A current diff or linked review comment independently demonstrates the affected code and its review consequence; a vague status notice does not negate that separate evidence.
- Taste dimensions: `evidence_discipline`
- Source intents: `hgcc-plugin:63219:8194ec66_623fe86d`
- Related cards: `HG-EXP-929BA2ED43F2E682`

## `HG-EXP-A6B26276FE6835EA` - Treat backport analysis pointers as review leads

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Informational only: use the pointer as a review lead; this evidence alone does not require an edit, permanent placement, or an external reference.`.
- Judgment: When review discussion provides an analysis-document pointer for a compatibility-scoped vectorizer backport, use it as a lead for the current review; do not infer its contents, durability, required placement, or an acceptance condition unless the evidence states them.
- Reviewer intent: Surface the location of identified analysis for a scoped vectorizer backport without assigning the pointer an unstated permanence, placement, or acceptance requirement.
- Desired quality: Evidence-bounded use of supplemental analysis when reviewing a compatibility-driven scope reduction.
- Rationale: The source comment supplies only a document location and makes no request. The visible description already identifies the upstream relationship, the retained subset, and the compatibility reason. The evidence therefore supports treating the pointer as a review lead, not claiming that permanent provenance is missing or that the described scope is otherwise unauditable. The no-exact-hit record does not validate the document's contents or establish a placement policy.
- Scope: Commit-message review of vectorizer backports that visibly narrow an upstream change for compatibility and whose review discussion includes an informational analysis pointer.
- Applies by paths: `/COMMIT_MSG`, `gcc/tree-vect-*.cc`
- Applies by languages: `commit-message`, `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `backport`, `upstream`
- Applies by change_kinds: `commit_message`
- Checks:
  - Read the visible commit message and patch first, identifying the stated upstream relationship, retained subset, and compatibility reason without relying on external material.
  - If review discussion supplies an analysis pointer, distinguish claims actually supported by accessible material from assumptions about what the document contains.
  - Check the thread and cited project guidance for an explicit request or acceptance condition before requiring the pointer to be copied into permanent history.
- Counterexamples:
  - An explicit request to add a particular reference to the commit message is not merely an informational pointer and should be evaluated against that stated condition.
  - A description that already states the retained scope and compatibility reason is not shown to be unauditable merely because a reviewer also supplies an analysis location.
  - A routine backport whose review contains no analysis pointer does not match this lesson.
- Taste dimensions: `evidence_discipline`, `scope_precision`
- Source intents: `hgcc:64504:fbd75d11_ece3b9b5`
- Related cards: `HG-EXP-3BEAAE488313A919`, `HG-EXP-6920B00F7A858F7E`, `HG-EXP-6ED9D09DF1D19EFB`, `HG-EXP-8B46B7A368DC869F`, `HG-EXP-8EF3C9256DD25145`, `HG-EXP-A7467FA6349819AC`, `HG-EXP-A748977638D2C18E`, `HG-EXP-D41027DE7A2C5D01`, `HG-EXP-D7D84EB6165D7F76`, `HG-EXP-E58D37E46E7024FF`

## `HG-EXP-B2393B94727C919D` - Treat a bare inspection request as coordination evidence only

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Evidence classification only; the source establishes neither blocking nor non-blocking priority and cannot support a technical finding.`.
- Judgment: A patch-set-level message that only solicits inspection establishes that review was requested and nothing more. Do not infer technical quality, readiness, ownership, response, priority, or blocking status without separate evidence.
- Reviewer intent: Request human inspection of the submitted patch set without making a technical claim.
- Desired quality: Evidence-disciplined interpretation of patch-set-level coordination.
- Rationale: The source contains one bare request to inspect the whole patch set, no reply, and resolution metadata. It supplies no technical criterion, workflow decision, priority, or evidence that inspection occurred. The generic checklist and no-hit record add no rule about the request's enforcement effect.
- Scope: Patch-set-level threads containing only a whole-change inspection request and no substantive reply; excludes technical findings, approvals, assignments, readiness statements, and priority rules.
- Applies by paths: `/PATCHSET_LEVEL`
- Applies by languages: `none`
- Applies by ir: `NONE`
- Applies by keywords: `PATCHSET_LEVEL`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm that the message is attached at patch-set level and contains only a request for whole-change inspection.
  - Read the complete thread for any separate technical finding, assignment, acknowledgement, readiness statement, priority, or approval.
  - Classify the bare message only as evidence that inspection was requested; support other conclusions with their own diff or workflow evidence.
  - Do not infer satisfaction, rejection, or enforcement priority from resolved-without-reply metadata.
- Counterexamples:
  - A patch-set-level comment that identifies a concrete defect supplies technical content requiring separate evaluation.
  - An explicit approval, reviewer assignment, readiness statement, or priority decision can support conclusions absent from a bare solicitation.
  - A substantive reply or revised diff may establish an outcome that the original request alone does not.
- Taste dimensions: `evidence_discipline`, `review_coordination`
- Source intents: `hgcc:61593:cf767514_a7b78387`

## `HG-EXP-CB623ABC1689168E` - Do Not Add a Diagnosis to a Bare Rerun Request

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Direct operational request only; no blocking severity, technical defect, validation policy, or acceptance condition is evidenced.`.
- Judgment: When a patch-set-level comment only asks for another run, record it as an unspecified rerun request. Do not infer a failing check, stale result, revision-provenance rule, acceptance condition, or completed outcome unless the thread supplies that evidence.
- Reviewer intent: Request another patch-set-level run without supplying a checker, reason, result, or technical diagnosis.
- Desired quality: Faithful handling of an operational review request without upgrading it into unsupported technical or policy evidence.
- Rationale: An unqualified rerun request does not identify what should run, why another run is wanted, what happened previously, or what followed. Thread-resolution metadata does not fill those gaps, so the transferable lesson is to keep the operational request distinct from technical findings and validation conclusions.
- Scope: Patch-set-level operational rerun requests attached to a build-cache shell-script change when the request itself supplies no checker, reason, diagnostic, or outcome.
- Applies by paths: `/PATCHSET_LEVEL`, `build-script/build-setup.sh`, `**/*.sh`
- Applies by languages: `none`, `shell`
- Applies by ir: `NONE`
- Applies by keywords: `ccache`
- Applies by change_kinds: `build`, `script`
- Checks:
  - Read the complete thread and patch-set context and note whether they name a check, prior result, reason for rerunning, expected condition, or follow-up result.
  - When those details are absent, classify the comment only as an operational rerun request and leave the missing details unknown.
  - Look for an actual result or diagnostic before recording a pass, failure, implementation defect, or validation-provenance conclusion.
  - If the request must be made actionable, ask for the check identifier or result rather than selecting a workflow from the surrounding build files.
- Counterexamples:
  - A thread that names a failed job and supplies its diagnostic log supports investigation of that specific failure.
  - A recorded automation result explicitly associated with the request can support the outcome stated by that result.
  - Independent evidence in the diff may support a technical finding, but that finding should not be attributed to the bare rerun request.
- Taste dimensions: `evidence_discipline`, `diagnostic_precision`
- Source intents: `hgcc:64901:a03ce568_3969b779`, `hgcc:64901:de4ce7c1_ee24457f`, `hgcc:64901:de4dee88_de06a9bb`
- Related cards: `HG-EXP-329E02C836F11108`, `HG-EXP-656B0508161B74D3`, `HG-EXP-6D8700DCDCD1632C`, `HG-EXP-9DF84C1A15A476CB`
