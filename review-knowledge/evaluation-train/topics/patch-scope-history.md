# patch_scope_history

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-02187B983CD5D286` - Keep causal commit prose grammatically unambiguous

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor prose nit supported by exact local substitutions; keep enforcement local to demonstrated agreement errors.`.
- Judgment: Correct subject-verb agreement in causal commit prose when a number mismatch makes it unclear which noun performs an action, and keep the edit confined to the ambiguous clause.
- Reviewer intent: Make the subjects and actions in a dense commit explanation unambiguous by correcting number agreement in the affected clauses.
- Desired quality: Grammatical, precise prose that remains useful as permanent diagnostic and maintenance history.
- Rationale: Agreement errors can obscure antecedents in explanations that relate several data objects and actions. The amended wording is not available, and the no-exact current-source result is a limitation rather than evidence about prose quality. The available patch-format material supports maintaining a detailed change explanation but does not independently establish the exact grammatical judgment.
- Scope: Explanatory commit-message clauses where subject-verb disagreement creates real antecedent ambiguity. This does not authorize broad stylistic rewriting or imply any code-behavior problem.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `which`
- Applies by change_kinds: `commit_message`
- Checks:
  - For each affected relative clause, identify its grammatical subject, determine whether it is singular or plural, and compare that number with the verb form.
  - Read the amended sentence in full and verify that every relative pronoun still has a single clear antecedent.
  - Diff the commit body before and after the correction and confirm that unrelated explanatory prose was not rewritten.
- Counterexamples:
  - Do not rewrite a grammatically valid sentence merely because another phrasing is preferred.
  - A coordinated plural subject or a deliberately singular collective noun must be analyzed on its own grammar rather than forced into the historical substitution pattern.
- Taste dimensions: `focused_patches`
- Source intents: `hgcc:61148:be35d813_2eaf65c1`

## `HG-EXP-025EE33122B68A40` - Treat a stated merge target as patch-local coordination

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Time-sensitive coordination request, not a correctness rule or standing merge-deadline policy.`.
- Judgment: A stated merge target should prompt a current readiness check and timely escalation of blockers, but it is patch-local and is neither a standing deadline nor permission to bypass requested review.
- Reviewer intent: Surface review blockers promptly enough to support the stated integration target without weakening review requirements.
- Desired quality: Time-sensitive patch coordination is explicit, current, and subordinate to the patch's review and correctness gates.
- Rationale: A target date is useful only while it remains current and its prerequisites are visible. No current-source or authoritative evidence establishes the historical target as project policy, and the resolved thread does not show whether integration occurred on schedule.
- Scope: Patch-level scheduling for a plugin IPA safety change with an explicit near-term integration target.
- Applies by paths: `/PATCHSET_LEVEL`, `hcc1/ipa-*.cc`, `testsuite/g++.dg/hcc1/ipa/*.C`
- Applies by languages: `none`, `c++`
- Applies by ir: `IPA`, `TESTSUITE`
- Applies by keywords: `merge`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Locate the latest stated integration target in patch-level discussion and verify that it has not been superseded.
  - List outstanding requested reviews, test results, and correctness blockers before assessing readiness against the target.
  - Distinguish a missed coordination target from a technical defect, and do not mark review requirements satisfied solely because the target is near.
- Counterexamples:
  - An outdated or explicitly revised target should not continue to drive readiness decisions.
  - A same-week aspiration does not authorize merging an unreviewed safety change or create a deadline for unrelated patches.
- Taste dimensions: `ownership_clarity`
- Source intents: `hgcc-plugin:64215:65828090_44afebe2`
- Related cards: `HG-EXP-2C4D0233DCF9291B`, `HG-EXP-8790EA5500856145`, `HG-EXP-91641639795A5EC3`, `HG-EXP-C5F9F4948A5D65B7`

## `HG-EXP-07E6810ED0493562` - Preserve bounded external-issue provenance

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Informational provenance annotation; no code change or unsupported technical claim is implied.`.
- Judgment: When a compiler change is explicitly motivated by tracked external reports, preserve stable links in patch-set metadata and state only the relationship supported by available evidence; URLs alone do not prove ticket contents, status, equivalence, or resolution.
- Reviewer intent: Keep issue provenance discoverable without allowing bare links to overstate what has been verified.
- Desired quality: Navigable patch history with explicit, evidence-bounded relationships to tracked reports.
- Rationale: Persistent provenance lets later reviewers find constraints and validation history, while an explicit evidence boundary prevents metadata from turning an unexamined link into a technical claim.
- Scope: Patch-set metadata for compiler changes explicitly tied to tracked external reports. Neither ticket contents nor current repository practice was verified; the frozen-source result is only a no-exact-hit limitation.
- Applies by paths: `/PATCHSET_LEVEL`, `gcc/**/*`
- Applies by languages: `none`
- Applies by ir: `NONE`
- Applies by keywords: `http://`, `https://`
- Applies by change_kinds: `commit_message`
- Checks:
  - Enumerate each external report referenced by the patch and verify that persistent patch-set metadata contains a stable link plus a minimal relationship such as motivates, reproduces, or tracks.
  - Compare claims such as fixed, duplicate, affected version, or resolved against evidence included in the review; remove or qualify any claim that the link alone cannot establish.
  - Verify that provenance is retained at patch-set level rather than existing only in a transient inline discussion.
  - When multiple reports are linked, record their relationships separately unless supplied evidence establishes that they represent the same issue.
- Counterexamples:
  - The change is an internal cleanup with no identified external report, so inventing an issue link would add false provenance.
  - A bare URL is present but its contents and relationship to the patch are unavailable; reviewers may preserve the link but must not infer ticket status or equivalence from it.
- Taste dimensions: `traceable_history`, `evidence_bounded_claims`, `review_navigability`
- Source intents: `hgcc:60537:7a11ae64_1ce54169`

## `HG-EXP-098C974F77398AA4` - Explain coordinated feature mechanics in commit history

- Lifecycle: `active`; kind: `heuristic`; generality: `gcc_domain`; enforcement: `advisory`.
- Judgment: For a feature patch assembled from several dependent optimization components, make the commit message identify the material components, explain how they work together, and state the intended observable effect.
- Reviewer intent: Make a multi-part feature understandable from durable history by documenting the components, their coordination, and the intended effect.
- Desired quality: Commit messages for coordinated compiler features are self-contained enough for future reviewers to reconstruct scope and mechanism.
- Rationale: A generic subject and component inventory do not explain why several transformations belong in one change or how they produce the claimed effect. Authoritative patch-format guidance calls for a detailed explanation. Frozen-source verification does not inspect the final commit-message revision, so the historical final wording remains unverified.
- Scope: Commit messages for multi-component, performance-oriented compiler features.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `performance`
- Applies by change_kinds: `commit_message`
- Checks:
  - Enumerate the behaviorally necessary components visible in the diff and compare that list with the commit-message body.
  - Verify that the body explains the dependency or data flow between the components rather than merely naming them.
  - Identify the intended compiler or generated-code effect and confirm that the message distinguishes it from implementation details.
  - Check that the durable commit message contains the explanation instead of relying only on a review-thread or cover-letter discussion.
- Counterexamples:
  - A localized one-component bug fix whose mechanism is already clear from a concise description.
  - A mechanical rename or formatting-only change with no coordinated runtime behavior.
  - An exhaustive file-by-file inventory that adds length without explaining the feature's causal structure.
- Taste dimensions: `self_contained_history`, `scope_clarity`
- Source intents: `hgcc:59381:c3bf7b42_00381f07`
- Related cards: `HG-EXP-1B82C4498C42A03B`, `HG-EXP-3718286581C0A509`

## `HG-EXP-0D3A0BDAA19A0719` - Question hunks whose purpose belongs to a companion patch

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Tentative patch-placement question accepted by the author, not a correctness rejection.`.
- Judgment: When a hunk in a patch series appears independently motivated by a companion patch, verify its logical owner and move it only if the current patch does not need it to build or behave correctly.
- Reviewer intent: Clarify logical ownership before allowing a small source hunk to blur the boundary between companion patches.
- Desired quality: Cohesive patches with explicit intent, dependencies, and ownership boundaries.
- Rationale: Putting a hunk under its semantic owner improves review, bisection, backporting, and reversion while avoiding misleading history. Current-source verification found no exact upstream hit, so the apparent ownership and final move remain unconfirmed.
- Scope: Tentative ownership review for small metadata hunks in x86 machine-description patch series; no exact current-source evidence or post-move diff establishes the historical placement.
- Applies by paths: `gcc/config/i386/mmx.md`, `gcc/config/i386/*.md`, `/COMMIT_MSG`, `/PATCHSET_LEVEL`
- Applies by languages: `text`, `commit-message`, `none`
- Applies by ir: `NONE`
- Applies by keywords: `prefix`
- Applies by change_kinds: `implementation`, `commit_message`
- Checks:
  - Compare the hunk's effect with the stated purpose of the current patch and every companion patch; identify which patch introduces the behavior or metadata that explains it.
  - Require dependency evidence before moving the hunk: verify whether the current patch builds and meets its behavioral contract without it.
  - Inspect the revised series after any move and confirm that no patch references metadata or behavior before the owning patch introduces it.
- Counterexamples:
  - Do not move a hunk merely because a companion patch touches related code when the current patch requires the hunk for a valid build or for its advertised behavior.
- Taste dimensions: `focused_patches`, `ownership_clarity`, `dependency_ordering`
- Source intents: `hgcc:60130:d583ede7_40a4cc8d`
- Related cards: `HG-EXP-255056122D7CED79`, `HG-EXP-601B044F2E34E2DF`, `HG-EXP-A0D3EA802C21B0B1`, `HG-EXP-A2F52DAA8456A03A`, `HG-EXP-FF24B65B46985653`

## `HG-EXP-10FF114D36B9D609` - Separate urgency from release inclusion

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Explicit release-scope directive for the affected fix; inclusion and exclusion elsewhere require fresh evidence.`.
- Judgment: Treat urgency and release inclusion as separate review questions: establish affectedness, applicability, dependencies, and backport risk for each proposed branch, and record exclusions as case-specific decisions.
- Reviewer intent: Keep release scope evidence-based so an urgent fix is not backported to unaffected branches.
- Desired quality: Minimal-risk release targeting limited to affected branches.
- Rationale: Unnecessary backports add stabilization risk, while urgency in one development line does not demonstrate that every release is affected. The historical evidence does not show that its proposed exclusion was carried out, and the available verification does not define a current release policy.
- Scope: Release-target triage for urgent compiler fixes, limited to branches whose affectedness and backport risk can be evaluated.
- Applies by paths: `/PATCHSET_LEVEL`, `/COMMIT_MSG`, `gcc/*.cc`
- Applies by languages: `commit-message`, `c++`, `none`
- Applies by ir: `NONE`
- Applies by keywords: `backport`
- Applies by change_kinds: `commit_message`, `implementation`
- Checks:
  - For every proposed release branch, determine whether the faulty code is present and reachable and record the supporting history, reproducer, or test result.
  - Create an explicit inclusion and exclusion list with a reason for each branch rather than deriving scope from the patch's urgency label.
  - For included branches, inspect prerequisite commits, conflicts, testing coverage, and stabilization risk before approving the backport.
- Counterexamples:
  - Absence of a reproduced failure alone does not prove that a branch lacking equivalent test coverage is unaffected.
  - A security, ABI, or published support policy may independently require a backport despite the local urgency assessment.
  - A historical exclusion note without current branch or code evidence is not a reusable release policy.
- Taste dimensions: `scope_discipline`, `risk_proportionality`
- Source intents: `hgcc:63443:a6ea1af7_49a694ee`
- Related cards: `HG-EXP-D41027DE7A2C5D01`, `HG-EXP-D7D84EB6165D7F76`

## `HG-EXP-191E6F7243C1A47A` - Make Multi-Category Machine-Description Corrections Explicit in the Commit Message

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required only when an equivalent repository-local title gate or review convention applies to this patch shape; otherwise this is an advisory history-quality check, not a cross-project rule.`.
- Judgment: For a machine-description patch correcting several instruction-attribute categories under an equivalent local review convention, ask for a specific title and a concise category-by-category body.
- Reviewer intent: Help reviewers and later readers see which instruction-attribute categories a multi-part machine-description correction addresses while honoring the applicable local title convention.
- Desired quality: A locally compliant, specific title identifies the correction, and the body accounts for each attribute category actually changed.
- Rationale: A generic title and undifferentiated body can conceal distinct correction categories. The source supports requesting greater specificity for this patch shape, but it does not establish the resulting wording or a universal commit-message rule.
- Scope: Commit metadata accompanying a correction to several categories of instruction attributes in a machine-description file, where an equivalent repository-local title convention applies. It does not establish a required template for unrelated projects, other kinds of multi-part patches, or single-category corrections.
- Applies by paths: `/COMMIT_MSG`, `/PATCHSET_LEVEL`, `**/*.md`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `prefix`, `type`, `mode`
- Applies by change_kinds: `commit_message`
- Checks:
  - Identify from the diff the materially distinct instruction-attribute categories being corrected.
  - Check the subject against the repository's applicable title convention and verify that it identifies the correction rather than merely saying a file was modified.
  - Check that the body gives a concise account of every materially changed attribute category and does not claim categories absent from the diff.
- Counterexamples:
  - A single-category correction already described by a specific subject and short body does not need an artificial category list.
  - A repository without an equivalent local title convention cannot be required to use the source project's title format.
- Taste dimensions: `history_quality`, `metadata_specificity`
- Source intents: `hgcc:60123:7d1c3000_aab4d8db`
- Related cards: `HG-EXP-1A428819AD0F8E79`, `HG-EXP-8103DB962B9227CE`, `HG-EXP-E45D99888E604A3C`, `HG-EXP-F1A3E0055D038E85`

## `HG-EXP-1A428819AD0F8E79` - Name the failing testcase and explain the added check

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required for reviewability in this patch shape.`.
- Judgment: When a commit message says an added check fixes a testcase failure, name the failing testcase and state why the check is needed.
- Reviewer intent: Make a check motivated by a testcase failure reviewable by recording the concrete failed case and why the check was introduced.
- Desired quality: Specific, evidence-bound commit history for patches that add a check to address a testcase failure.
- Rationale: A generic testcase-failure title omits the two facts needed to review the change: which case failed and why the check was added. The supplied record contains neither a revised commit message nor implementation context, so it supports no directive-specific rule, technical mechanism, or claimed later resolution. The current-source no-hit record does not fill those gaps.
- Scope: Commit-message diffs for testcase-failure fixes where a check is added but the message does not identify the failed case or explain the check.
- Applies by paths: `/COMMIT_MSG`, `**/testsuite/**`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `testcase`
- Applies by change_kinds: `commit_message`, `test`
- Checks:
  - Determine whether the patch is described as adding a check in response to a testcase failure; if not, do not apply this lesson.
  - Read the commit subject and body and identify both a concrete failing testcase and an explanation of why the check is needed.
  - Inspect the actual revised commit message after an update rather than treating a resolution acknowledgment as proof that the requested details were added.
- Counterexamples:
  - The commit message already names the failing testcase and explains why the check is necessary.
  - The patch is not adding a check in response to a testcase failure.
  - The available diff does not establish the technical cause; request clarification instead of inventing a harness or capability explanation.
- Taste dimensions: `focused_patches`, `traceable_history`
- Source intents: `hgcc-plugin:63193:dc4d9f9f_650402cd`
- Related cards: `HG-EXP-191E6F7243C1A47A`, `HG-EXP-1AB0A0F7D59A05EB`, `HG-EXP-4893E282D33ED032`, `HG-EXP-4A739EBA6907FF22`, `HG-EXP-507990C5285C4C37`, `HG-EXP-5AE5E1923E6716CC`, `HG-EXP-601B044F2E34E2DF`, `HG-EXP-629DB28C473B2AF0`, `HG-EXP-7681F83F56D6F7BE`, `HG-EXP-A0D3EA802C21B0B1`, `HG-EXP-F6C84EB702A30680`

## `HG-EXP-1AB0A0F7D59A05EB` - Mention specifically identified bundled vectorizer adjustments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `non_blocking_nit`.
- Judgment: When a vectorizer feature patch visibly bundles a distinct follow-up change to the loop information used by an existing check, mention that adjustment in the commit message; describe other identified adjustments only at the factual level established by their visible diffs.
- Reviewer intent: Have the commit message acknowledge identifiable follow-up adjustments bundled with a headline vectorizer feature without inferring semantics absent from the diff.
- Desired quality: A concise, evidence-bound commit record of distinct follow-up adjustments included with a vectorizer feature.
- Rationale: The visible hunk establishes a change in the loop-information object consulted by an existing alignment check, and the reviewer explicitly presents the requested commit-message mention as a non-blocking nit. Another depth-related adjustment is identified in the discussion, but its implementation and the revised commit message are not supplied, so its mechanics, effects, and completed documentation are unverified. The vectorizer reference supplies subsystem context, while the no-exact-hit record explicitly cannot establish implementation presence, absence, or history.
- Scope: Vectorizer feature patches that visibly bundle a distinct follow-up change to the loop-information source used by an alignment or epilogue check.
- Applies by paths: `/COMMIT_MSG`, `gcc/tree-vect*.cc`, `gcc/tree-vect-data-refs.cc`
- Applies by languages: `c++`, `commit-message`
- Applies by ir: `LOOP`
- Applies by keywords: `LOOP_VINFO_MAIN_LOOP_INFO`, `LOOP_VINFO_ORIG_LOOP_INFO`
- Applies by change_kinds: `commit_message`, `implementation`
- Checks:
  - Compare the commit message with visible vectorizer hunks that change the loop-information source used by an existing check, and determine whether a distinct bundled adjustment is omitted.
  - If another follow-up adjustment is identified during review, locate it in the supplied diff before requesting wording about its mechanics or effects.
  - Keep the request concise and proportional; this lesson does not establish an exhaustive per-hunk narrative, separate testing obligation, or purpose explanation.
  - Verify any claimed commit-message update from the revised message itself rather than from an acknowledgement alone.
- Counterexamples:
  - The commit message already mentions the identifiable bundled adjustment.
  - The loop-information change is the fully described headline change rather than a separate follow-up.
  - A mechanical rename or formatting-only edit does not require its own narrative entry.
  - An adjustment absent from the reviewed diff cannot support claims about its calculation, location, or behavioral effect.
- Taste dimensions: `traceable_history`, `proportional_documentation`
- Source intents: `hgcc:62337:154901aa_30fcb3b5`
- Related cards: `HG-EXP-1A428819AD0F8E79`, `HG-EXP-4A739EBA6907FF22`, `HG-EXP-629DB28C473B2AF0`, `HG-EXP-F6C84EB702A30680`

## `HG-EXP-1B82C4498C42A03B` - Explain a reviewer-identified parameter in the commit record

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required documentation correction when review identifies an unexplained added parameter; any exact formatting prescription requires separate local evidence.`.
- Judgment: When review identifies an added parameter whose purpose is absent from the commit message, revise the message to explain that purpose; do not infer implementation behavior or a specific message layout that the review evidence does not establish.
- Reviewer intent: Make the purpose of an added parameter understandable from permanent history without inventing implementation details.
- Desired quality: A commit message that records the purpose of the parameter identified during review at the level supported by the patch evidence.
- Rationale: The observed commit record contains only a terse branch-addition statement, and the reviewer explicitly requested both a formatting correction and an explanation of the added parameter. An acknowledgment was recorded, but the revised wording is not visible. Neither the supplied context nor the no-hit verification establishes shell mechanics or an exact local commit-message layout, so the transferable lesson is limited to correcting the documented omission.
- Scope: Commit-message revisions following a specific review finding that an added parameter's purpose is not explained.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `parameter`
- Applies by change_kinds: `commit_message`
- Checks:
  - Identify the exact parameter explicitly shown by the current patch or named in its review discussion; do not apply this lesson when neither provides one.
  - Read the commit message and verify that it states the identified parameter's purpose rather than merely announcing that a branch or control was added.
  - Cross-check any described effect against evidence present in the current patch, removing claims about defaults, forwarding, or branching that the patch does not show.
  - Inspect the revised commit-message patch set itself rather than treating an acknowledgment reply as proof that the explanation was added.
  - If a precise formatting change is requested, verify it against an explicit local convention or current review direction; this lesson alone does not prescribe a layout.
- Counterexamples:
  - A terse commit message for a patch that introduces no parameter is not evidence that a parameter explanation is missing.
  - When the commit message already explains the identified parameter's purpose accurately, line-by-line narration of unshown implementation mechanics is unnecessary.
  - A particular subject/body separator, component label, or wrapping rule cannot be required from this lesson without separate evidence of that convention.
- Taste dimensions: `self_contained_history`
- Source intents: `hgcc:63096:1dd09680_d3a03262`
- Related cards: `HG-EXP-098C974F77398AA4`, `HG-EXP-3718286581C0A509`, `HG-EXP-83FD048C59670C07`

## `HG-EXP-22038C7D60278E26` - Confirm Expected Sign-Off Metadata in Commit Messages

- Lifecycle: `active`; kind: `review_question`; generality: `cross_cutting`; enforcement: `The records support requesting the metadata but not a uniform blocking classification; treat it as a review question unless separate current policy supplies stronger enforcement.`.
- Judgment: When current submission guidance or an explicit review expectation calls for a Signed-off-by entry, inspect each reviewed commit message and request the entry if it is absent; otherwise raise the matter as a question rather than a blocking defect.
- Reviewer intent: Check that reviewed commits carry the sign-off metadata expected by their submission workflow, while requiring evidence before assigning policy or blocking strength.
- Desired quality: Commit messages that include expected sign-off metadata, with enforcement calibrated to current workflow evidence.
- Rationale: Multiple independent threads show a recurring request to add sign-off metadata, but the supplied records contain no sign-off policy and do not establish parser behavior, integration rejection, or uniformly mandatory enforcement. Reported amendments are also not visible in the supplied commit-message snapshots. The transferable lesson is therefore to check and ask, with stronger enforcement requiring separate current evidence.
- Scope: Commit-message review across contribution workflows, limited to submissions for which a current sign-off expectation can be identified.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `Signed-off-by:`
- Applies by change_kinds: `commit_message`
- Checks:
  - Inspect every in-scope commit message for a Signed-off-by entry.
  - Check current repository, branch, and submission guidance, or a clearly stated current review expectation, to determine whether the entry is expected for this submission.
  - If the entry is missing and the expectation is established, request it without asserting syntax or identity requirements not stated by that guidance.
  - After an author reports an amendment, inspect a later commit-message revision before recording the entry as present.
- Counterexamples:
  - The applicable workflow explicitly uses different contribution metadata or states that sign-off is not expected.
  - The expected sign-off entry is already visible in each reviewed commit message.
  - No current sign-off expectation can be identified; historical requests alone do not support treating absence as a blocking defect.
- Taste dimensions: `metadata_consistency`, `provenance_visibility`, `evidence_calibration`
- Source intents: `hgcc-plugin:63331:0632b8a0_48b919a4`, `hgcc:60751:863b050e_6d9c31af`, `hgcc:60769:c8d81992_7e696be2`, `hgcc:61074:2f3c845f_4714d591`, `hgcc:61874:d3454965_b9c15e07`

## `HG-EXP-255056122D7CED79` - Keep companion edits with their semantic owner

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required scope correction for the reviewed series, but organizational rather than a claimed runtime-correctness blocker.`.
- Judgment: When an edit's semantic purpose is owned by another patch in the same series, place it with that owner unless the current patch needs the edit to build or behave correctly.
- Reviewer intent: Protect patch-series cohesion by assigning each edit to the patch whose stated purpose and dependencies explain it.
- Desired quality: Focused, independently reviewable patches with clear ownership and reversible dependencies.
- Rationale: Logical ownership makes review, regression attribution, application, and reversion more reliable. Current-source verification found no exact upstream hit, so this remains a narrow patch-shape lesson rather than evidence about present target code.
- Scope: Patch-series placement of small metadata edits in x86 machine-description changes when the series itself demonstrates a different logical owner; current verification does not confirm the historical target-specific placement.
- Applies by paths: `gcc/config/i386/mmx.md`, `gcc/config/i386/*.md`, `/COMMIT_MSG`, `/PATCHSET_LEVEL`
- Applies by languages: `text`, `commit-message`, `none`
- Applies by ir: `NONE`
- Applies by keywords: `prefix`
- Applies by change_kinds: `implementation`, `commit_message`
- Checks:
  - Compare the challenged hunk with the current commit subject and body and with each companion patch; identify which patch first introduces the metadata or behavior served by the hunk.
  - Verify from build, test, or dependency evidence whether the current patch still satisfies its stated purpose without the hunk; retain the hunk when it is a real prerequisite.
  - If the hunk is moved, inspect the revised series and confirm that the owning patch contains the hunk and associated test or ChangeLog material and that each affected patch remains independently applicable.
- Counterexamples:
  - Keep a metadata adjustment in the current patch when that adjustment is required for the patch to build, enables the behavior being introduced, or cannot be applied independently.
- Taste dimensions: `focused_patches`, `ownership_clarity`, `independent_revertibility`
- Source intents: `hgcc:60130:a107b52c_caf0b26c`
- Related cards: `HG-EXP-0D3A0BDAA19A0719`, `HG-EXP-A2F52DAA8456A03A`

## `HG-EXP-25C64EB860A66D50` - Scope target-limited fixes in commit subjects

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Requested documentation and traceability correction, not a program-behavior requirement.`.
- Judgment: For a target-limited ICE fix, identify the affected component or target in the commit subject instead of presenting the symptom as universal.
- Reviewer intent: Keep history searchable and accurate by distinguishing a target-limited failure from a universal compiler failure in the commit subject.
- Desired quality: A concise subject that names the affected component or target and does not overstate the defect's scope.
- Rationale: The subject line is a primary history and regression-search key; omitting a known target boundary makes later searches less reliable and can overstate the fix. Verification found no exact upstream API hit, and that limitation neither proves the platform scope nor reveals the final historical wording, so this remains a narrow commit-history lesson.
- Scope: Commit subjects for target-limited RTL or plugin crash fixes whose generic symptom could otherwise imply a compiler-wide failure.
- Applies by paths: `/COMMIT_MSG`, `plugin/**/rtl-*.cc`, `plugin/hcc1/rtl-setmxcsr.cc`
- Applies by languages: `commit-message`, `c++`
- Applies by ir: `RTL`
- Applies by keywords: `ICE`, `setmxcsr`
- Applies by change_kinds: `commit_message`
- Checks:
  - Compare the subject with the changed subsystem, reproducer, and target guards to determine whether the failure is target-limited.
  - Verify that the subject names the relevant component or target while retaining the concrete symptom or operation.
  - Read the subject in an oneline history view and confirm that its scope remains understandable without the commit body.
  - Check that the subject does not imply broader affected targets than the available evidence supports.
- Counterexamples:
  - The defect and fix are demonstrated across all supported targets, so a target qualifier would inaccurately narrow the subject.
  - The subject already names a component whose definition unambiguously supplies the same scope; adding another qualifier would be redundant.
- Taste dimensions: `scope_precision`, `history_searchability`
- Source intents: `hgcc:60894:833c6737_1590cf5c`
- Related cards: `HG-EXP-00C1E707E7960A4A`, `HG-EXP-7BBA52689C4C5BA4`, `HG-EXP-9202EE51EE364017`, `HG-EXP-A2F52DAA8456A03A`

## `HG-EXP-2C4D0233DCF9291B` - Close explicitly requested peer review before integrating a safety change

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Explicit patch-local review request, without evidence of permanent ownership or proof that the requested reviews were completed.`.
- Judgment: When patch-level discussion explicitly requests designated peer review for a transform-safety change, treat those reviews as a gate for that patch unless the request is withdrawn or superseded.
- Reviewer intent: Obtain the named peer perspectives on a transform-safety change before the patch moves to integration.
- Desired quality: The latest material revision receives the explicitly requested review coverage for both safety logic and tests.
- Rationale: A requested specialist review can expose unchecked legality or test gaps, but the request does not establish permanent reviewer ownership. The frozen upstream search found no exact source hit, and the historical outcome does not prove that the reviews occurred.
- Scope: Patch-level coordination for a plugin IPA transform-safety change whose implementation and tests were explicitly assigned to peers for pre-integration review.
- Applies by paths: `/PATCHSET_LEVEL`, `hcc1/ipa-*.cc`, `testsuite/g++.dg/hcc1/ipa/*.C`
- Applies by languages: `none`, `c++`
- Applies by ir: `IPA`, `TESTSUITE`
- Applies by keywords: `reviewer`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Read the latest patch-level discussion and identify each explicit review request, withdrawal, or superseding assignment.
  - Confirm that each still-requested reviewer evaluated the latest materially changed patch set rather than only an earlier revision.
  - Check that the collected reviews cover both the transform-safety logic and the tests named by the request; flag any uncovered part before integration.
- Counterexamples:
  - A one-time request does not establish a standing ownership rule for later patches in the subsystem.
  - A review request that the requester explicitly withdraws or replaces is not an unresolved gate.
- Taste dimensions: `ownership_clarity`, `test_oracle_quality`
- Source intents: `hgcc-plugin:64215:65828090_44afebe2`
- Related cards: `HG-EXP-025EE33122B68A40`, `HG-EXP-383B4714CBA09A4F`, `HG-EXP-8790EA5500856145`, `HG-EXP-90C48D84D7707C62`, `HG-EXP-C5F9F4948A5D65B7`, `HG-EXP-D48A71D5EED4A1BA`

## `HG-EXP-2CF12BE356BE9B12` - Reflect eligibility-scope expansion in the commit message

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Require a commit-message correction only when the same diff demonstrably changes legacy eligibility beyond its advertised new-width support.`.
- Judgment: If a target vector-library patch both enables new widths and changes pre-existing routine-and-width exclusions, its commit message should describe both parts of the implementation scope.
- Reviewer intent: Keep the commit message accurate when a new-width patch also changes pre-existing routine-and-width eligibility restrictions.
- Desired quality: Commit history whose stated scope matches the target eligibility changes actually present in the diff.
- Rationale: A message framed only as new-width support would omit another behavior-affecting eligibility change. The review requested that such broader scope be reflected, but the supplied context does not show a resulting exclusion change or revised message, so this lesson requires scope alignment without prescribing measurement summaries or patch splitting.
- Scope: Commit-message review for i386 target vector-library patches that advertise new lane widths and also alter existing routine-and-width eligibility gates.
- Applies by paths: `/COMMIT_MSG`, `gcc/config/i386/*.cc`
- Applies by languages: `commit-message`, `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `AVX512`, `BUILT_IN_SINH`, `BUILT_IN_ERFF`, `BUILT_IN_EXPM1`
- Applies by change_kinds: `commit_message`, `implementation`
- Checks:
  - Compare the commit subject and body with the eligibility-gate diff and determine whether the implementation only adds new-width mappings or also deletes or relaxes an existing routine-and-width rejection.
  - When the same diff changes an existing exclusion, verify that the commit message mentions that eligibility change in addition to the new-width support.
  - Verify that the message does not claim a legacy eligibility expansion when the corresponding gate remains unchanged in the diff.
- Counterexamples:
  - A patch that adds new-width mappings while leaving every pre-existing exclusion unchanged may accurately describe only the new-width support.
  - A mechanical reorganization that preserves all accepted routine-and-width combinations does not constitute an eligibility-scope expansion.
  - Performance discussion without a corresponding implementation change does not by itself justify claiming that a legacy restriction was removed.
- Taste dimensions: `commit_message_accuracy`, `scope_visibility`
- Source intents: `hgcc:62027:17d659c6_0ebe7dc0`
- Related cards: `HG-EXP-05F23406EFE247F8`, `HG-EXP-1D546EDEA160543E`, `HG-EXP-442BF5C9F54FDE03`, `HG-EXP-629DB28C473B2AF0`, `HG-EXP-A0D3EA802C21B0B1`, `HG-EXP-A2F52DAA8456A03A`, `HG-EXP-DC2EE2287B3E8F94`, `HG-EXP-F1A3E0055D038E85`

## `HG-EXP-2D6BE2670F8F212F` - Describe multi-pass warning cleanup by pass

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required documentation improvement in the evidenced multi-pass case; apply proportionally in future reviews.`.
- Judgment: For warning-cleanup changes spanning multiple compiler passes, the commit body should name the affected passes and summarize the warning class or code pattern addressed in each.
- Reviewer intent: Expose the structure of a broad warning-cleanup patch by naming its affected passes and summarizing the warning-producing code changed in each.
- Desired quality: A reviewable and durable commit history that distinguishes mechanical cleanup from potentially behavior-affecting changes across passes.
- Rationale: A generic cleanup summary cannot show reviewers or future investigators where the patch acts or whether all changes are mechanical. The revised message is unavailable, and the frozen API search cannot validate historical commit wording, so the lesson remains limited to broad, multi-pass cleanup commits.
- Scope: Commit bodies for warning cleanup spanning multiple C++ compiler-plugin passes.
- Applies by paths: `/COMMIT_MSG`, `plugin/**/*.cc`, `plugin/**/*.h`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `warning`, `warnings`
- Applies by change_kinds: `commit_message`, `implementation`
- Checks:
  - List the passes and warning-producing edits represented in the diff, then verify that each materially affected pass is identifiable in the commit body.
  - For each named pass, confirm that the description states the warning class, triggering code pattern, or representative correction.
  - Compare wording with the diff to ensure that behavior-affecting edits are not described as purely mechanical cleanup.
  - Remove redundant per-line detail while retaining enough component and warning information for history searches.
- Counterexamples:
  - A single-pass, self-explanatory edit whose subject names both the pass and exact warning does not require a redundant pass-by-pass body.
  - A uniform generated-file refresh should be described according to its generation boundary rather than as separate hand-edited warning fixes.
- Taste dimensions: `diagnostic_precision`
- Source intents: `hgcc:61360:7ebca0f5_2a6ab93f`
- Related cards: `HG-EXP-3ACA3919C7D32AB8`, `HG-EXP-8B437084118DD222`, `HG-EXP-D6F37742BF87BDD1`, `HG-EXP-DDE3B21E4E45E82A`

## `HG-EXP-2EE2E8C296834F70` - Expose Separable Prerequisites in Patch Structure

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Non-blocking scope recommendation with a preference for an earlier prerequisite commit when independent review and testing are feasible.`.
- Judgment: When a feature patch also generalizes existing subsystem behavior and that work can compile, test, and stand on its own, place it in an earlier prerequisite commit; if it is inseparable, explain the dependency and necessity in the commit message.
- Reviewer intent: Make reusable collateral subsystem work independently reviewable, while permitting an explicit dependency explanation when separation is genuinely impractical.
- Desired quality: A traceable commit series in which each patch has a coherent purpose and reviewers can distinguish prerequisite work from the feature that consumes it.
- Rationale: Unexplained collateral edits obscure scope and prevent reviewers from distinguishing reusable groundwork from feature-specific implementation. Historical evidence leaves open whether the accepted remedy was a split, a commit-log expansion, or both, and current verification has no exact source hit or resulting series, so the card preserves both remedies and the preference boundary.
- Scope: IPA feature series that extend pre-existing pass facilities outside the feature's primary implementation and offer a plausible standalone prerequisite boundary.
- Applies by paths: `/PATCHSET_LEVEL`, `/COMMIT_MSG`, `plugin/hcc1/ipa-alignment-prop.cc`, `**/ipa*.cc`
- Applies by languages: `c++`, `commit-message`
- Applies by ir: `IPA`
- Applies by keywords: `IPA_PASS`
- Applies by change_kinds: `commit_message`, `implementation`
- Checks:
  - Classify each changed file and hunk as core feature work, reusable extension of existing behavior, or unavoidable interface adaptation.
  - Build a dependency ordering: determine whether each reusable extension can compile, be tested, and have a coherent purpose before the consuming feature lands.
  - Move independently viable groundwork into a prerequisite commit and review that commit's diff and message on its own.
  - For inseparable edits, verify that /COMMIT_MSG names the collateral behavior and explains why the feature requires it.
  - Inspect /PATCHSET_LEVEL to ensure the series order makes dependencies apparent and no later patch silently supplies a prerequisite.
- Counterexamples:
  - An atomic interface migration that cannot compile in intermediate states need not be split solely because it touches several files.
  - A cross-file bug fix with one indivisible behavioral purpose is not collateral prerequisite work.
  - A mechanical edit caused directly by the feature can remain in the feature patch when its necessity is obvious and it has no standalone value.
- Taste dimensions: `focused_patches`, `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:60493:e0e3d685_750abe3a`
- Related cards: `HG-EXP-497E1B9E2E62F1F0`, `HG-EXP-4EF25B857B085F2C`, `HG-EXP-E16A42B5FA18A22C`

## `HG-EXP-31186F94D5780DB7` - Make imported-change provenance self-contained

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required review documentation for the import's background and exact origins; metadata-tag spelling is handled separately because the historical request was tentative on that point.`.
- Judgment: When a commit imports or backports existing changes, its message should state why the import is needed and identify the originating commits precisely enough to audit without reconstructing an earlier review thread.
- Reviewer intent: Protect later auditing and backport maintenance by making imported provenance independently recoverable from the commit record.
- Desired quality: A self-contained commit history that identifies both the reason for an import and its exact origins.
- Rationale: A message that describes an import only by reference to an earlier patch obscures provenance, duplicate detection, maintenance decisions, and later backports. The frozen source search found no exact API signal, while the available convention material supports detailed commit explanations but does not establish a particular backport-metadata syntax.
- Scope: Commit messages for patches that import or backport one or more existing changes, especially when the patch description otherwise depends on prior review context.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `backport`, `backported`
- Applies by change_kinds: `commit_message`
- Checks:
  - Inspect the commit-message body for an explicit explanation of why existing work is being imported.
  - Verify that every claimed origin is identified by a revision or other repository-resolvable identifier rather than a vague reference to a previous patch.
  - Resolve each recorded origin in the available history and compare it with the imported changes.
  - Read the message without its review thread and confirm that the provenance and local motivation remain understandable.
- Counterexamples:
  - The change is original work and has no imported provenance to record.
  - The change refers to an issue or design discussion but does not incorporate an earlier commit; do not invent source revisions merely to satisfy this check.
- Taste dimensions: `auditable_history`, `self_contained_rationale`
- Source intents: `hgcc:63698:75d7b229_4157d5d0`
- Related cards: `HG-EXP-6ED9D09DF1D19EFB`, `HG-EXP-8B46B7A368DC869F`, `HG-EXP-8EF3C9256DD25145`, `HG-EXP-B45BA3895F12023E`, `HG-EXP-D7D84EB6165D7F76`, `HG-EXP-F5946F3F0661352A`

## `HG-EXP-33D8C72E09DCD41D` - Treat deadline reminders as patch-set coordination

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `time-sensitive workflow priority only; never a code-quality blocker`.
- Judgment: When a patch-set discussion records a concrete submission target and designated reviewers, surface unresolved reviewer work early enough to protect that target; treat the reminder as workflow coordination, not as a code-quality rule or permission to relax review.
- Reviewer intent: Protect a stated submission target by surfacing outstanding reviewer work without converting scheduling pressure into code guidance.
- Desired quality: Timely, explicitly scoped review coordination and honest submission-readiness tracking.
- Rationale: Delayed feedback can block a planned submission, but resolution of a coordination thread does not prove that review completed by the target. Current-source API evidence is inapplicable, and the cited checklist explicitly treats historical review material as a lead rather than proof about current code.
- Scope: Patch-set-level coordination with an explicit submission target and designated reviewers; it does not apply to a code path or coding practice.
- Applies by paths: `/PATCHSET_LEVEL`, `**/PATCHSET_LEVEL`
- Applies by languages: `none`
- Applies by ir: `NONE`
- Applies by keywords: `PATCHSET_LEVEL`
- Applies by change_kinds: `commit_message`
- Checks:
  - Confirm that the stated target is concrete, still current, and recorded at patch-set level.
  - List designated reviewers and unresolved review actions, then determine whether reviewer completion is actually the gating item.
  - Check the eventual review or submission timestamp before claiming that the target was met.
  - Keep any resulting reminder separate from findings about implementation correctness, tests, or style.
- Counterexamples:
  - Do not emit a deadline reminder when the target has been withdrawn or superseded, review is already complete, or no concrete target exists.
  - Scheduling urgency does not justify bypassing required validation or treating an author-side testing blocker as reviewer delay.
- Taste dimensions: `submission_readiness`, `timely_coordination`
- Source intents: `hgcc-plugin:63925:489a720f_377b3346`
- Related cards: `HG-EXP-6B75E334886DDB9C`

## `HG-EXP-3718286581C0A509` - Request Detail for a Bare Commit Message

- Lifecycle: `active`; kind: `taste`; generality: `cross_cutting`; enforcement: `Advisory documentation nit; do not treat the missing detail as demonstrated functional incorrectness.`.
- Judgment: When a commit message contains only a subject and metadata, request a concise explanatory body; this lesson does not prescribe a fixed checklist of topics.
- Reviewer intent: Ensure that a commit message contains more than a terse subject when review finds it underexplained.
- Desired quality: A commit message with a concise explanatory body sufficient for review.
- Rationale: The captured message has no explanatory body, and the reviewer explicitly requested more detail without identifying which details were missing. The supplied patch-format convention supports including a detailed explanation, but neither the thread nor the current-source no-hit supports a mandatory behavior, motivation, or scope formula.
- Scope: Commit-message review when the message contains a subject and metadata but no explanatory body.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `Change-Id`
- Applies by change_kinds: `commit_message`
- Checks:
  - Read the subject and body, treating metadata such as Change-Id as metadata rather than explanatory prose.
  - Determine whether the message has an explanatory body; do not infer a specific missing-topic checklist from this lesson alone.
  - If more detail is requested, inspect the revised commit message directly instead of treating an acknowledgment as proof that it was added.
- Counterexamples:
  - A concise body already explains the change; requesting more solely because it is short would be unsupported.
  - A demand for separate behavior, motivation, and scope sections exceeds this source unless other applicable guidance requires them.
  - File-level ChangeLog formatting is a separate review question from whether the commit message has an explanatory body.
- Taste dimensions: `self_contained_history`, `reviewability`
- Source intents: `hgcc:60118:9e3bf626_ba7012d0`
- Related cards: `HG-EXP-098C974F77398AA4`, `HG-EXP-1B82C4498C42A03B`, `HG-EXP-7BBA52689C4C5BA4`, `HG-EXP-F6C84EB702A30680`

## `HG-EXP-3938D8EAA747C557` - Prefer corrective action over a symptom fragment

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory subject-line nit; accept any accurate grammatical action wording rather than requiring one fixed verb.`.
- Judgment: When the prose after a fix classification tag begins with a bare symptom fragment, prefer an action-oriented clause that says what the patch corrects; do not mechanically add a word when the subject already states corrective action.
- Reviewer intent: Make a fix subject immediately and grammatically communicate what corrective action the patch takes.
- Desired quality: A concise, action-oriented subject whose wording distinguishes a correction from a bare failure description.
- Rationale: A bare failure phrase can read as an incomplete symptom description and leave the patch's action ambiguous. Current verification found no exact API hit, and the cited format guidance supports concise subjects without mandating any particular verb.
- Scope: Fix commit subjects whose prose after an optional classification tag starts with a bare failure or symptom fragment. Excludes subjects that already state the corrective action.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `fail`, `failure`
- Applies by change_kinds: `commit_message`
- Checks:
  - Remove any classification tag temporarily and inspect whether the remaining subject begins with an action that describes the patch or merely names a symptom.
  - Rewrite the subject with the smallest grammatical corrective clause and verify that its meaning matches the diff.
  - Check that the amendment does not duplicate an existing action verb or falsely claim a broader fix than the patch implements.
- Counterexamples:
  - The subject already begins with an action such as prevent, correct, avoid, or fix.
  - A non-fix commit intentionally describes an addition, refactoring, or investigation rather than corrective action.
  - Adding the word “Fix” would create a redundant or ungrammatical subject.
- Taste dimensions: `commit_subject_clarity`, `action_oriented_history`
- Source intents: `hgcc:61626:f3048153_5833a838`
- Related cards: `HG-EXP-A5253F50D79C0104`

## `HG-EXP-3ACA3919C7D32AB8` - Describe the substantive scope of mixed warning cleanups

- Lifecycle: `active`; kind: `case_lesson`; generality: `gcc_domain`; enforcement: `Minor commit-documentation request; require clarification for mixed or multi-class warning cleanups, not exhaustive prose for a single obvious edit.`.
- Judgment: When a warning-cleanup patch addresses multiple diagnostic classes or mixes warning fixes with formatting-only edits, its commit message should identify the diagnostic classes and distinguish the incidental cleanup.
- Reviewer intent: Make warning-cleanup history auditable by exposing the diagnostic problems addressed and separating them from incidental formatting work.
- Desired quality: Precise commit history that distinguishes substantive warning fixes from mechanical cleanup.
- Rationale: A generic warning-fix subject forces later readers to reconstruct which changes fixed build diagnostics and which merely changed presentation.
- Scope: GCC commit messages for warning-cleanup patches with multiple diagnostic classes or mixed substantive and formatting edits. The available current-source search was API-oriented and cannot verify final historical wording or establish a literal message template.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `warning`
- Applies by change_kinds: `commit_message`
- Checks:
  - Compare the commit message with the diff and enumerate each distinct diagnostic class addressed by a code change.
  - Identify formatting-only edits and verify that the message does not present them as functional warning fixes.
  - Read the subject and body without the diff and confirm that they reveal the patch's substantive scope.
  - Check that the explanation describes the change at a useful category level without copying every edited line.
- Counterexamples:
  - A single, self-evident warning fix whose subject uniquely identifies the diagnostic and affected work.
  - A formatting-only patch that does not claim to correct any diagnostic class.
- Taste dimensions: `diagnostic_precision`, `history_clarity`
- Source intents: `hgcc:61815:f6bb528f_031b24c6`
- Related cards: `HG-EXP-126F62F570236D74`, `HG-EXP-2D6BE2670F8F212F`, `HG-EXP-6C3DAB136B01237F`, `HG-EXP-8B437084118DD222`, `HG-EXP-D6F37742BF87BDD1`, `HG-EXP-DDE3B21E4E45E82A`

## `HG-EXP-3ADEDC0F0A20C20E` - Clarify Unfamiliar Classification Labels in Commit Subjects

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Clarification question only; a sufficient explanation resolves the concern, and the evidence does not support requiring a subject or documentation change.`.
- Judgment: When a commit subject uses a project-specific classification label whose meaning is unclear to its audience, ask what it classifies; a precise explanation that matches the patch can resolve the question without a wording or documentation change.
- Reviewer intent: Resolve ambiguity in commit categorization through explanation without presuming that the subject must change.
- Desired quality: Commit metadata whose classification is consistently understandable in review, search, and later history inspection.
- Rationale: An unexplained label can obscure the change's purpose and weaken history searchability, while a shared convention or a precise author explanation may make further action redundant. The implementation-tree no-hit cannot validate commit-label policy, and the authoritative material documents subject structure but not the meaning of this label.
- Scope: Commit subjects containing a project-specific classification label whose meaning is unclear to the intended review audience. This does not apply to labels with a clear shared convention and is not a universal ban on bracketed labels.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `validation`
- Applies by change_kinds: `commit_message`
- Checks:
  - Extract the subject label and inspect the commit body and current contribution guidance for an established meaning.
  - Search nearby project history for the same label and determine whether it has one clear, shared use.
  - If its meaning remains unclear, ask the author what artifact or workflow state the label classifies and verify that the explanation matches the patch content.
  - Treat a precise explanation as sufficient to resolve the question; do not require a subject rewrite or convention documentation solely because the label was initially unfamiliar.
- Counterexamples:
  - The label is defined in current contributor documentation and used consistently in nearby history.
  - The token is a conventional component prefix whose meaning is clear to the intended audience.
  - The author supplies a precise explanation consistent with the patch, resolving the concern without changing the subject.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:59518:6a850173_6cd74984`
- Related cards: `HG-EXP-4E361E7D091EFFBE`, `HG-EXP-82C68B3049C30A3E`, `HG-EXP-D980527C802AD633`, `HG-EXP-E58D37E46E7024FF`

## `HG-EXP-3BEAAE488313A919` - Verify immutable backport provenance

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Ask for verification first; require a commit-message correction only after the cited origin is shown to be wrong.`.
- Judgment: When a commit message claims a backport or cherry-pick by immutable revision, verify that the cited revision resolves to the actual originating change before accepting it or proposing a replacement.
- Reviewer intent: Protect reconstructable patch history by checking that immutable upstream citations identify the change actually being carried.
- Desired quality: Accurate, auditable provenance for claimed backports and cherry-picks.
- Rationale: A wrong revision can misdirect review, comparison, and later backports. The available frozen-source no-hit record proves neither the historical citation nor its proposed replacement, so the reusable judgment is to verify provenance rather than trust either assertion.
- Scope: Commit-message edits that claim a backport or cherry-pick and include a concrete immutable upstream revision.
- Applies by paths: `/COMMIT_MSG`, `**/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `backport`, `cherry-pick`
- Applies by change_kinds: `commit_message`
- Checks:
  - For each added or changed backport citation, resolve the revision in the stated upstream repository and compare its subject and diff with the code being carried.
  - If a replacement revision is proposed, resolve and compare both revisions instead of accepting the replacement from review history alone.
  - Confirm that the citation identifies the originating change rather than a related follow-up, revert, or downstream port.
  - Treat a frozen-source no-hit result as unresolved provenance, not as proof that either revision is correct.
- Counterexamples:
  - Original local work that makes no upstream-origin claim does not require an upstream revision citation.
  - A link supplied only as background need not identify the exact carried commit if the message does not present it as provenance.
  - An alternative revision inferred solely from an old comment is not sufficient evidence for replacing the existing citation.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:60757:247e31a9_5ab7e19e`
- Related cards: `HG-EXP-6ED9D09DF1D19EFB`, `HG-EXP-8B46B7A368DC869F`, `HG-EXP-8EF3C9256DD25145`, `HG-EXP-A6B26276FE6835EA`

## `HG-EXP-3C4F4F2A02146720` - Pair In-Tree Generated Test Copies with Narrow Ignore Coverage

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Direct companion-change requirement, with narrowness verified against canonical sources.`.
- Judgment: If a build or test step deliberately copies canonical tests into a generated destination inside the tracked worktree, either relocate that destination outside the worktree or add a narrowly scoped ignore rule in the same change; never ignore canonical authored tests.
- Reviewer intent: Keep generated or mirrored test destinations out of source-control status while preserving visibility of canonical authored tests.
- Desired quality: Build and test workflows that leave a clean working tree and clearly distinguish generated copies from maintained test sources.
- Rationale: Unignored generated copies pollute status and invite accidental commits, whereas an overly broad ignore rule can hide real test changes. Historical metadata showed that an ignore file changed but did not expose the resulting entry. The frozen upstream search excluded the testsuite and returned no exact API hit; the cited testsuite evidence establishes directory organization, not the required ignore pattern, so the lesson remains narrow and check-driven.
- Scope: Build or test scripts that copy canonical test sources into generated destinations under the tracked GCC testsuite, together with their ignore-file changes.
- Applies by paths: `build-script/build-plugin.sh`, `**/build-*.sh`, `.gitignore`, `**/.gitignore`, `gcc/testsuite/**`
- Applies by languages: `none`, `shell`, `text`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `cp`
- Applies by change_kinds: `build`, `new_file`, `script`, `test`
- Checks:
  - Derive the exact generated destination from every copy or materialization command in the changed workflow.
  - Run the workflow from a clean checkout, then run git status --short --untracked-files=all and assert that generated destinations do not appear.
  - For each generated path, run git check-ignore -v and verify that the matching rule covers only the generated destination.
  - Run git check-ignore against representative canonical source tests and require that they remain visible to version control.
- Counterexamples:
  - Canonical tests intentionally authored under the testsuite must remain tracked and must not be hidden by the companion rule.
  - A generated destination already located outside the worktree needs no ignore entry.
  - Ignoring an entire testsuite subtree to suppress one generated directory is broader than the evidenced concern.
- Taste dimensions: `complete_migrations`, `focused_patches`
- Source intents: `hgcc:57561:c2514022_fafebdd2`
- Related cards: `HG-EXP-A2F52DAA8456A03A`

## `HG-EXP-431C9461B83BF087` - Surface Existing Design Provenance for Broad Feature Reviews

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Informational review-context request, not a code-change blocker unless project policy independently requires the provenance.`.
- Judgment: For a broad feature patch with existing design and tracking records, include stable references in the review context and summarize the essential rationale in the patch itself.
- Reviewer intent: Give reviewers direct access to existing design rationale and tracked work that define a broad feature's intended scope.
- Desired quality: Reviewable feature patches with traceable rationale, scope, and deferred work.
- Rationale: Direct references let reviewers verify assumptions and deferred work without reconstructing the feature's purpose from a large implementation diff, while an in-patch summary prevents inaccessible or mutable links from becoming the sole specification. The frozen source scan has no exact API hit and cannot validate external artifacts; the linked historical contents were unavailable, so this is a provenance lesson rather than evidence for any technical requirement in those documents.
- Scope: Multi-file feature changes for which relevant design and issue-tracking artifacts already exist; it does not impose external-document requirements on ordinary small patches.
- Applies by paths: `/PATCHSET_LEVEL`, `/COMMIT_MSG`, `gcc/**/*.cc`, `gcc/**/*.h`, `gcc/testsuite/**/*`
- Applies by languages: `commit-message`, `none`, `c++`, `c`
- Applies by ir: `NONE`
- Applies by keywords: `PR`
- Applies by change_kinds: `commit_message`, `implementation`, `interface`, `test`
- Checks:
  - Inspect the patch-set description and commit message for stable references to any pre-existing design record and tracked work item that materially define the feature.
  - Verify that each reference is accessible to the intended reviewers, identifies a stable or versioned artifact, and corresponds to the submitted scope.
  - Confirm that the commit message still summarizes the feature's rationale, boundaries, and important assumptions without requiring the external page to understand the change.
  - Match deferred work named in the patch against the linked tracker and flag stale, unrelated, or contradictory references.
- Counterexamples:
  - Do not require a new external design document for a small, self-contained change whose rationale and scope are complete in the patch.
  - An inaccessible, mutable, or unexplained link is not a substitute for describing the technical rationale and cannot prove that the implementation is correct.
- Taste dimensions: `focused_patches`, `explicit_invariants`
- Source intents: `hgcc:62770:db03aa8d_fea01b26`
- Related cards: `HG-EXP-4057D41E494F138E`, `HG-EXP-497E1B9E2E62F1F0`, `HG-EXP-4EF25B857B085F2C`, `HG-EXP-54C21457A9EDD4C0`, `HG-EXP-5A672066C67021CF`, `HG-EXP-601B044F2E34E2DF`, `HG-EXP-7BBA52689C4C5BA4`

## `HG-EXP-44CF9CF021F62D8B` - Explain Non-Obvious Target Scheduling Changes

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Require commit-message rationale for each non-obvious behavioral scheduling change, while treating mechanical edits as out of scope; missing rationale is a reviewability defect and does not by itself prove the implementation incorrect.`.
- Judgment: For a non-obvious x86 machine-description scheduling change, require the commit message to explain the technical cause, behavioral effect, necessity, and relationship to the headline fix rather than merely restating changed reservation tokens or predicates.
- Reviewer intent: Make non-obvious behavioral scheduling edits reviewable by recording their technical cause, necessity, effect, and relationship to the patch's stated purpose.
- Desired quality: Traceable target-scheduling history that supports informed review, maintenance, backporting, and reversion decisions.
- Rationale: Instruction predicates and resource reservations can change which schedules are available even when an edit looks ancillary. Without its cause and intended effect, reviewers and later maintainers cannot reliably assess, backport, or revert it. Current authoritative material supports the role of machine descriptions in target scheduling, but the exact historical conditions and their current form remain unverified.
- Scope: Non-obvious behavioral changes to x86 machine-description reservations, predicates, or execution-resource alternatives, together with the commit messages that justify them.
- Applies by paths: `/COMMIT_MSG`, `gcc/config/i386/*.md`, `gcc/config/i386/chengdu.md`
- Applies by languages: `commit-message`, `none`, `text`
- Applies by ir: `RTL`, `TARGET`
- Applies by keywords: `insertx`, `reservation`, `scheduler`, `sselog`, `sselog1`
- Applies by change_kinds: `commit_message`, `implementation`
- Checks:
  - Classify each changed scheduling hunk as behavioral or mechanical by comparing the accepted resources, predicates, and reservation conditions before and after the change.
  - Enumerate every non-obvious reservation, predicate, or resource-condition edit that is not directly implied by the patch subject.
  - For each such edit, identify the scheduling decision or resource availability it can affect.
  - Compare every non-obvious behavioral edit with the commit message and verify that each has a corresponding explanation of its necessity and relationship to the main fix.
  - Require the explanation to identify a technical cause such as a failure, design constraint, test result, or scheduling requirement; a restatement of changed tokens does not pass.
  - Confirm that formatting, comment-only, mechanically equivalent, or fully generated edits are not burdened with invented semantic rationale.
- Counterexamples:
  - A whitespace-only reflow, comment correction, or mechanically equivalent predicate rewrite leaves accepted scheduling resources unchanged.
  - The only scheduling change is the headline fix, and the commit message already explains its purpose and effect.
  - A generated edit is fully determined by its source update and introduces no independent scheduling decision to justify.
- Taste dimensions: `auditable_history`, `non_obvious_rationale`, `reviewable_history`, `target_model_reviewability`, `traceable_change_rationale`
- Source intents: `hgcc:63745:0963ad3d_c09b2be5`, `hgcc:63745:cbb2786f_2b59901d`
- Related cards: `HG-EXP-7BBA52689C4C5BA4`, `HG-EXP-A5253F50D79C0104`, `HG-EXP-F4105F8ECE258DDE`, `HG-EXP-F5946F3F0661352A`

## `HG-EXP-4893E282D33ED032` - Explain removal of coverage whose trigger disappeared

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `implemented test-scope decision with an explanatory history expectation`.
- Judgment: When deleting a regression because an upstream optimization change made its trigger unreachable or unstable, record the broken activation assumption and identify what meaningful coverage remains.
- Reviewer intent: Preserve an auditable explanation when a regression is removed because its activation assumption stopped being dependable.
- Desired quality: Patch history that distinguishes justified test-scope correction from unexplained loss of coverage.
- Rationale: Without an explanation, reviewers cannot tell whether deletion removes obsolete noise or silently abandons coverage. The frozen source search found no exact API hit, so this card preserves only the documentation lesson associated with the historical scope decision and makes no claim about a current deleted test.
- Scope: Patch revisions that delete a loop-vectorization regression after its claimed transformation path can no longer be reached reliably.
- Applies by paths: `gcc/testsuite/**/*.c`, `/COMMIT_MSG`, `/PATCHSET_LEVEL`
- Applies by languages: `c`, `commit-message`, `none`
- Applies by ir: `LOOP`, `TESTSUITE`
- Applies by keywords: `deleted`, `removed`
- Applies by change_kinds: `commit_message`, `delete_file`, `test`
- Checks:
  - For every deleted regression file, inspect the commit message or patch-level rationale for the specific activation assumption that ceased to hold.
  - Verify the explanation against the before-and-after optimization path rather than accepting a generic claim that the test became difficult.
  - Check that the rationale identifies replacement coverage or states the remaining uncovered behavior explicitly.
  - Confirm that the deletion is not actually a rename, move, or consolidation whose history should be described differently.
- Counterexamples:
  - A pure rename or move with unchanged execution and oracle does not need an instability rationale.
  - Do not claim a trigger is unreachable when a stable forcing mechanism can still exercise the intended behavior.
- Taste dimensions: `focused_patches`, `test_oracle_quality`
- Source intents: `hgcc:62337:a05a301b_66091c9a`
- Related cards: `HG-EXP-1A428819AD0F8E79`, `HG-EXP-507990C5285C4C37`, `HG-EXP-5AE5E1923E6716CC`, `HG-EXP-601B044F2E34E2DF`, `HG-EXP-6B8356CD37DEC0D6`, `HG-EXP-89D1EC9EA913EA2F`

## `HG-EXP-497E1B9E2E62F1F0` - Renew review after a material design rewrite

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `required_before_acceptance`.
- Judgment: Has every materially redesigned data structure, ownership path, and legality predicate been reviewed against the latest patch set before acceptance?
- Reviewer intent: Reset review coverage when a later patch materially changes the data flow or legality model on which earlier feedback depended.
- Desired quality: Acceptance is based on review of the latest design, its invariants, and its legality decisions rather than superseded patch structure.
- Rationale: Large structural or legality-analysis changes can invalidate earlier assumptions and introduce risks that incremental spot checks miss. The historical record provides no confirmed follow-up review, and frozen upstream verification found no exact implementation match, so this card records a review gate rather than a current defect.
- Scope: Patch series in which a later iteration materially rewrites loop-transformation data flow or legality analysis; minor edits preserving the reviewed design are excluded.
- Applies by paths: `/PATCHSET_LEVEL`, `**/*loop*.cc`
- Applies by languages: `c++`, `none`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `Patch-set`
- Applies by change_kinds: `implementation`
- Checks:
  - Diff the latest patch set against the last fully reviewed set and inventory changed data structures, ownership transitions, supported loop forms, and legality predicates.
  - Re-trace each changed invariant through success, rejection, and failure paths, including analysis invalidation and unsupported forms.
  - Require focused positive, negative, boundary, and unsupported-case tests for redesigned legality decisions, and verify explicit review resolution on the latest design.
- Counterexamples:
  - A formatting-only update, mechanical rename, or local refactor that preserves reviewed data flow and legality does not by itself require a full design re-review.
  - Resolving an old thread is not evidence that a later material rewrite was reviewed.
- Taste dimensions: `explicit_invariants`, `review_scope_fidelity`
- Source intents: `hgcc-plugin:63331:336b1b3d_32a3a51b`
- Related cards: `HG-EXP-2EE2E8C296834F70`, `HG-EXP-431C9461B83BF087`, `HG-EXP-B07DE0DAD6CB516B`

## `HG-EXP-4A739EBA6907FF22` - Make multi-fix commit messages behaviorally specific

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `requested documentation improvement`.
- Judgment: For a commit that bundles several fixes, state the affected platform or component and describe each corrected behavior concretely; a generic claim that something was fixed is insufficient.
- Reviewer intent: Protect future readers from a vague history by making each independently changed behavior and its affected platform or component identifiable from the commit message.
- Desired quality: A precise, self-explanatory, and traceable commit history.
- Rationale: When a multi-fix message does not map its claims to observable behavioral changes, later readers cannot determine which platform path, hook, parameter, or operation changed.
- Scope: Multi-fix commit messages whose subject or body does not distinguish the affected platform, component, or separate behavioral corrections.
- Applies by paths: `/COMMIT_MSG`, `*COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `shuffle_fusion`
- Applies by change_kinds: `commit_message`
- Checks:
  - List the independently changed behaviors in the diff and map each one to an explicit sentence or clause in the commit message; flag every unmatched change or unsupported claim.
  - Compare target or platform guards touched by the diff with the scope stated in the subject and body; verify that the message names the affected scope or accurately states that the change is target-independent.
  - For each broad fix claim, identify the before-and-after behavior from the diff and verify that the message makes that delta recoverable without requiring implementation-level narration.
- Counterexamples:
  - A precise single-purpose commit whose subject names the component and exact behavioral delta does not need a separate catalogue of implementation details.
  - Unchanged implementation details that do not help identify the patch's behavior or purpose need not be repeated in the message.
- Taste dimensions: `traceable_history`, `technical_precision`
- Source intents: `hgcc:60769:c3d040f1_b46dfff1`
- Related cards: `HG-EXP-1A428819AD0F8E79`, `HG-EXP-1AB0A0F7D59A05EB`, `HG-EXP-1F82FEA9285009A1`, `HG-EXP-629DB28C473B2AF0`, `HG-EXP-6DC7C74E65C50D5E`, `HG-EXP-F6C84EB702A30680`

## `HG-EXP-4EF25B857B085F2C` - Record the optimization idea and improved benchmarks

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Requested commit-message clarification for an otherwise description-free optimization change; limited to the main idea and benchmarks actually reported to improve.`.
- Judgment: For a commit that introduces an optimization, use the body to summarize the main optimization idea and, when improvements are reported, identify the benchmarks for which they were observed.
- Reviewer intent: Make an optimization commit understandable from history by summarizing its main idea and naming the benchmarks reported to improve.
- Desired quality: A self-contained commit record that states the optimization idea and ties any reported improvement to named benchmarks without inventing unmeasured claims.
- Rationale: The reviewed message contained only a subject and metadata, while the reviewer specifically requested the optimization idea and the benchmarks that improved. The revised body is unavailable, so the evidence supports those requested contents but not a baseline, configuration, metric, enabling-condition description, or broader reporting protocol.
- Scope: Commit messages for newly introduced IPA optimizations whose proposed body omits the main optimization idea or the benchmarks reported to improve.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `IPA`
- Applies by keywords: `optimization`
- Applies by change_kinds: `commit_message`
- Checks:
  - Read the commit body and confirm that it describes the main optimization idea rather than providing only a subject and metadata trailers.
  - If the message reports a performance improvement, confirm that it identifies the benchmark or benchmarks associated with that improvement.
- Counterexamples:
  - A mechanical, formatting-only, or correctness-only change with no optimization idea does not need an optimization narrative.
  - An optimization with no reported benchmark result should not name speculative improvements; document the idea without inventing performance claims.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:60135:0a8f2b41_2bdad6b1`
- Related cards: `HG-EXP-2EE2E8C296834F70`, `HG-EXP-431C9461B83BF087`, `HG-EXP-85A528319FB9D88C`, `HG-EXP-E16A42B5FA18A22C`, `HG-EXP-E45D99888E604A3C`

## `HG-EXP-507990C5285C4C37` - Explain pass-isolation options in durable change history

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `explicit_documentation_requirement`.
- Judgment: When non-default options determine whether an earlier pass consumes an optimization opportunity, document that causal pass interaction in the commit message and, when needed for future maintenance, beside the test directive.
- Reviewer intent: Preserve the causal connection between unusual test options and the pass interaction they are intended to isolate.
- Desired quality: Self-explanatory change history and test configuration that maintainers can modify without silently changing which pass receives the optimization opportunity.
- Rationale: Without the rationale, maintainers cannot distinguish an essential pass-isolation control from an accidental workaround and may remove or copy it incorrectly. The supplied historical context did not independently show the claimed explanation, and the frozen upstream search found no exact matching API.
- Scope: Commit messages and ivreduce tests whose results depend on disabling or bounding ivopts through non-default options.
- Applies by paths: `/COMMIT_MSG`, `gcc/testsuite/gcc.dg/tree-ssa/ivreduce*.c`
- Applies by languages: `c`, `commit-message`, `gcc-option`
- Applies by ir: `LOOP`, `SSA`, `TESTSUITE`
- Applies by keywords: `--param`, `-fno-ivopts`, `iv-max-considered-uses`, `ivopts`, `ivreduce`
- Applies by change_kinds: `commit_message`, `option`, `test`
- Checks:
  - Identify every changed option that disables, bounds, or redirects ivopts before ivreduce executes.
  - Run the affected case with and without each control and compare the ivopts and ivreduce dumps to establish its causal role.
  - Verify that the commit-message body states which pass would otherwise consume the opportunity and why the selected control is necessary.
  - Check that any non-obvious directive has durable local commentary if removing or copying it could change pass attribution.
- Counterexamples:
  - A routine optimization level that neither gates nor redirects pass selection does not need an ivopts-versus-ivreduce explanation.
  - A change that only reformats an already documented directive without changing its pass-selection behavior does not need to restate the rationale.
- Taste dimensions: `deterministic_configuration`, `focused_patches`, `test_oracle_quality`
- Source intents: `hgcc:60158:7f2f5722_c7c5596a`
- Related cards: `HG-EXP-1A428819AD0F8E79`, `HG-EXP-4893E282D33ED032`, `HG-EXP-65E89BA6F290D687`, `HG-EXP-B44BE5C4EDDDB143`, `HG-EXP-E45D99888E604A3C`

## `HG-EXP-54C21457A9EDD4C0` - Ask for durable provenance on non-obvious cost decisions

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `informational provenance`.
- Judgment: When a small cost-model diff does not reveal why the decision exists, ask whether the change record contains stable references to the originating problem and supporting analysis, together with enough local summary to remain useful if a reference is unavailable.
- Reviewer intent: Make the motivation and supporting analysis for a non-obvious performance or cost-model decision recoverable from the change record.
- Desired quality: A durable review record that connects the implementation decision to the observed problem and its supporting analysis without relying on reviewer memory.
- Rationale: A compact implementation diff can conceal its relationship to a performance report or design investigation. References make that relationship auditable, but the available evidence does not show their contents or establish that every change requires both kinds of link. The frozen source search found no exact API hit, so this remains an informational, patch-shaped review question.
- Scope: Patch-set metadata for a small compiler cost-model or performance change whose motivation is not evident from the diff. This is not a universal requirement for issue and design links.
- Applies by paths: `/PATCHSET_LEVEL`, `gcc/**`
- Applies by languages: `c++`, `none`
- Applies by ir: `RTL`
- Applies by keywords: `IRA`
- Applies by change_kinds: `implementation`
- Checks:
  - Read the diff and commit text and identify any cost or heuristic decision whose motivation cannot be reconstructed locally.
  - Resolve each supplied issue or analysis reference and verify that it identifies the same performance problem and decision under review.
  - Check that the change record summarizes the relevant conclusion rather than depending entirely on a private or ephemeral link.
  - If no external reference exists, determine whether the local explanation is sufficient instead of requiring an invented link.
- Counterexamples:
  - A self-contained mechanical correction with complete motivation in the commit body and no originating issue does not need fabricated provenance links.
  - A private link without a durable local summary does not by itself make the decision context recoverable.
- Taste dimensions: `evidence_for_cost_decisions`, `explicit_invariants`
- Source intents: `hgcc:64081:57e87738_659520e5`
- Related cards: `HG-EXP-431C9461B83BF087`

## `HG-EXP-5A672066C67021CF` - Separate follow-on work from current acceptance scope

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory scope clarification; deferred correctness and required-test work remains blocking.`.
- Judgment: For a broad time-constrained patch, identify planned follow-ons separately and state whether each is non-blocking or required for the current change.
- Reviewer intent: Prevent deferred extensions from silently expanding current acceptance criteria or being mistaken for already accepted work.
- Desired quality: An explicit boundary between what the current patch promises and what remains future work.
- Rationale: Separating future extensions keeps review and testing focused on the submitted diff without concealing genuine prerequisites. Current authoritative guidance supports limiting review to the task diff, but no exact source hit can confirm whether the historical follow-ons or schedule were completed.
- Scope: Broad compiler feature patches discussed at patchset level when planned extensions could be confused with current acceptance criteria.
- Applies by paths: `/PATCHSET_LEVEL`, `/COMMIT_MSG`, `gcc/**/*`
- Applies by languages: `none`, `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `follow-up`, `follow-on`, `scope`
- Applies by change_kinds: `commit_message`, `implementation`, `interface`, `test`
- Checks:
  - Create separate current-scope and follow-on lists from the patch description, review discussion, and changed files.
  - For every deferred item, determine whether current correctness, supported behavior, or required test coverage depends on it.
  - Confirm that the current acceptance criteria and tests do not implicitly promise an extension labeled as future work.
- Counterexamples:
  - The proposed follow-on is necessary to prevent a miscompile or to cover behavior the current interface already exposes; it cannot be scoped away.
  - The submitted patch deliberately includes the extension, so labeling it as future work would make the scope inaccurate.
- Taste dimensions: `focused_patches`, `explicit_invariants`
- Source intents: `hgcc:62809:0b3dc3cf_f36bed6b`
- Related cards: `HG-EXP-431C9461B83BF087`, `HG-EXP-5AE5E1923E6716CC`, `HG-EXP-601B044F2E34E2DF`, `HG-EXP-A17511F32FECA311`, `HG-EXP-A2F52DAA8456A03A`

## `HG-EXP-5AE5E1923E6716CC` - Match commit-subject components to a tests-only payload

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Commit-message convention recommendation, not a correctness blocker; require a specific component only when the repository's documented vocabulary supports it. The no-exact-hit record is a current-source limitation, not evidence for a present tag taxonomy.`.
- Judgment: For a tests-only plugin patch, choose subject components that distinguish testsuite work from core implementation and identify the owning plugin when the project's tag vocabulary supports that distinction.
- Reviewer intent: Keep history searchable and review routing accurate by making subject components reflect a tests-only plugin payload.
- Desired quality: Commit subjects that communicate component ownership and patch scope at a glance.
- Rationale: Component labels act as routing and retrieval metadata; an overly broad feature label can misclassify a tests-only change. The frozen current-source search returned no exact hit and does not establish the project's current plugin tag taxonomy, so the documented local subject convention remains the decision boundary.
- Scope: Commit-message subjects for patches whose ordinary changed files are confined to a plugin testsuite.
- Applies by paths: `/COMMIT_MSG`, `plugin/testsuite/**`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`, `TESTSUITE`
- Applies by keywords: `plugin`, `testsuite`
- Applies by change_kinds: `commit_message`, `test`
- Checks:
  - List every changed ordinary path and confirm that the payload is tests-only before selecting subject components.
  - Compare the subject prefix with the repository's documented component vocabulary; verify that it distinguishes testsuite work from core implementation.
  - Search history using each proposed component token and confirm that analogous maintenance changes are discoverable under those tokens.
- Counterexamples:
  - A mixed patch changes both plugin implementation and tests, so a testsuite-only subject would understate its scope.
  - The documented subject vocabulary has a testsuite component but no plugin-specific component; inventing an unsupported tag would reduce consistency.
- Taste dimensions: `local_consistency`, `focused_patches`
- Source intents: `hgcc:59472:090603c5_8c152dd9`
- Related cards: `HG-EXP-00C1E707E7960A4A`, `HG-EXP-1A428819AD0F8E79`, `HG-EXP-4893E282D33ED032`, `HG-EXP-4E361E7D091EFFBE`, `HG-EXP-5A672066C67021CF`, `HG-EXP-601B044F2E34E2DF`, `HG-EXP-7681F83F56D6F7BE`, `HG-EXP-82C68B3049C30A3E`, `HG-EXP-CC60C941782A6755`

## `HG-EXP-6026D9A625A3C581` - Explain type-sensitive IR choices in change history

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Requested documentation change: require the explanation when the semantic reason is not evident; do not demand narration of mechanical spelling changes.`.
- Judgment: When a correctness fix makes a non-obvious choice of conversion node or constant type, the commit explanation should state the invariant that choice preserves and connect it to the failure being repaired.
- Reviewer intent: Make non-obvious conversion and constant-type choices reviewable by connecting them to the correctness invariant they preserve.
- Desired quality: A durable commit explanation that distinguishes semantically required IR typing from incidental mechanical churn.
- Rationale: Conversion construction and operand types can affect folding, GIMPLE legality, value flow, and loop semantics. Without the reason, later reviewers cannot tell whether the choice is essential. Current-source matches show unrelated uses of the conversion code but do not verify the plugin-specific typing decision or the accompanying history.
- Scope: Type-sensitive GIMPLE loop fixes in plugin implementation and their accompanying commit text, especially changes to explicit conversions or induction-variable constants whose necessity is not evident locally.
- Applies by paths: `/COMMIT_MSG`, `plugin/hcc1/tree-ssa-loop-eliminate-condition-branch.cc`, `plugin/**/*.cc`
- Applies by languages: `c++`, `commit-message`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `NOP_EXPR`, `iv_type`
- Applies by change_kinds: `commit_message`, `implementation`
- Checks:
  - Compare the old and new conversion codes, result types, operand types, and typed constants at every affected use site.
  - Determine whether folding, overflow behavior, signedness, precision, or GIMPLE type validity changes; identify the specific invariant when it does.
  - Read the commit body and verify that it connects the type-sensitive choice to the bug rather than merely listing edited identifiers.
  - Run the focused regression under checking and inspect the relevant dump to confirm that the documented type relationship is present.
- Counterexamples:
  - A purely mechanical type-alias spelling change whose semantics are evident from the diff does not need line-by-line narration.
  - An unrelated current-source occurrence of the same conversion code does not establish why a different transformation needs it.
  - A commit message need not explain every unchanged or automatically inferred operand type.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:61210:df696c7f_b7693174`
- Related cards: `HG-EXP-6920B00F7A858F7E`, `HG-EXP-9202EE51EE364017`, `HG-EXP-A7467FA6349819AC`, `HG-EXP-AA7AC298C89EBE4D`, `HG-EXP-E45D99888E604A3C`

## `HG-EXP-629DB28C473B2AF0` - Describe the behavioral delta, not pre-existing support

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `non-blocking wording correction with a consequential technical-accuracy concern`.
- Judgment: When a patch changes target eligibility for an existing feature, the commit message must distinguish pre-existing support from the newly gated case and name the affected target scope; it must not present existing behavior as the new fix.
- Reviewer intent: Prevent misleading history by distinguishing behavior already supported from the target eligibility actually changed by the patch.
- Desired quality: A technically accurate commit explanation that matches the patch's behavioral and architectural scope.
- Rationale: Misdescribing an established path as newly added obscures the actual predicate change and can send later regression diagnosis toward the wrong type, mode, or target.
- Scope: Commit messages for target-gated support changes where the patch modifies recognition of one existing kind, mode, or case rather than adding the broader feature.
- Applies by paths: `/COMMIT_MSG`, `*COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `TARGET`
- Applies by keywords: `minloc`
- Applies by change_kinds: `commit_message`
- Checks:
  - Compare the relevant pre-patch and post-patch conditions and tabulate which values and targets were accepted before and after.
  - Map every behavioral claim in the message to that table and flag claims that describe unchanged support as newly added, removed, or substituted.
  - Verify that the message names only architectures established by the guard or tests and does not generalize target availability beyond the evidence.
- Counterexamples:
  - If the patch genuinely removes one implementation and introduces its replacement across all supported targets, substitution language may accurately describe the delta.
  - A concise subject need not enumerate every pre-existing case when the body accurately identifies the changed predicate and target scope.
- Taste dimensions: `technical_precision`, `traceable_history`
- Source intents: `hgcc:60893:2120ed12_545aaaac`
- Related cards: `HG-EXP-1A428819AD0F8E79`, `HG-EXP-1AB0A0F7D59A05EB`, `HG-EXP-2CF12BE356BE9B12`, `HG-EXP-4A739EBA6907FF22`, `HG-EXP-6DC7C74E65C50D5E`

## `HG-EXP-6920B00F7A858F7E` - Make commit-message IR conclusions self-contained

- Lifecycle: `active`; kind: `case_lesson`; generality: `gcc_domain`; enforcement: `Minor documentation-accuracy request: require enough displayed information for the stated conclusion, without demanding an unfiltered dump or unrelated-statement pruning.`.
- Judgment: When a commit message uses a GIMPLE or SSA excerpt to claim a constant value, determined branch, or other dataflow result, include the definition or stated precondition for every operand material to that conclusion.
- Reviewer intent: Ensure that an IR excerpt used as evidence contains the definitions or preconditions needed to audit its stated dataflow conclusion.
- Desired quality: Commit documentation in which every asserted IR result follows from the displayed definitions or explicitly stated preconditions.
- Rationale: The historical excerpt asserted a constant result although a material operand had no displayed definition or precondition, so the shown operations did not establish the conclusion. A reply described a correction, but the captured revision still omitted it. Authoritative material supports def-use reasoning and detailed change explanations, but it does not make full-dump fidelity or removal of noncontributing statements part of this lesson; the frozen source record also does not verify the historical correction.
- Scope: GCC commit messages that use GIMPLE or SSA snippets as evidence for a dataflow-dependent conclusion.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `GIMPLE`, `SSA`
- Applies by change_kinds: `commit_message`
- Checks:
  - Identify every value or branch result that the commit-message prose claims follows from the displayed IR.
  - Trace each material operand backward within the excerpt until it reaches a displayed definition, an input, or an explicitly stated precondition.
  - Evaluate the displayed operations and confirm that the claimed result follows; otherwise request the missing definition or qualify the prose, and verify that the submitted commit message itself contains the correction.
- Counterexamples:
  - A local definition is unnecessary for an external input when the prose explicitly states the precondition on which the conclusion depends.
  - An omitted producer is immaterial when the displayed operation makes its input unable to affect the claimed result.
  - A commit message that makes no IR-based dataflow claim does not need an SSA excerpt.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:61238:a8f94954_6cf2520c`
- Related cards: `HG-EXP-6026D9A625A3C581`, `HG-EXP-A6B26276FE6835EA`, `HG-EXP-AA7AC298C89EBE4D`, `HG-EXP-E45D99888E604A3C`

## `HG-EXP-6B8356CD37DEC0D6` - Ask for a compact trigger when a bug-fix message stays abstract

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Optional advisory documentation improvement, conditioned on a compact example materially improving understanding and being practical to verify.`.
- Judgment: When a compiler bug-fix message leaves its trigger abstract, ask whether the smallest verified source, pseudocode, or narrative example would make the defect and correction reconstructable; request one only when it adds information beyond clear prose or an existing reproducer.
- Reviewer intent: Help reviewers and future maintainers connect a non-obvious compiler-analysis defect or guard to the concrete input and failure it addresses.
- Desired quality: A self-contained, accurate, and reproducible commit-message explanation connecting input shape, relevant state, mistaken decision, and resulting failure without dumping an entire testcase.
- Rationale: A compact example can expose the decisive input or state distinction and clarify why a corrected condition or guard matters. The available evidence supports an optional review question when prose remains insufficient, not a universal example requirement; related current-source matches do not verify the historical failures.
- Scope: Commit messages for non-obvious compiler bug fixes, including subtle SSA or guarded-operation failures, where the trigger remains unclear after reading the prose and a compact verified example can resolve it.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`, `SSA`
- Applies by keywords: `DECL_FUNCTION_CODE`, `abort`, `pointer`
- Applies by change_kinds: `commit_message`
- Checks:
  - Read the commit message without the diff and identify the triggering source shape, relevant object state, operation, mistaken analysis decision, and resulting failure.
  - Consider an example only when one or more of those elements cannot be recovered accurately from the prose.
  - Prefer reducing an existing reproducer or regression test to the smallest valid expression; otherwise use compact pseudocode or a narrative scenario whose facts can be verified.
  - Compare every detail of the proposed example with the patch, tests, and reproduction evidence, and confirm that it reaches the corrected behavior without relying on undefined or unsupported semantics.
  - Ensure the example explains why the changed condition or guard matters, removes irrelevant detail, and does not merely paste a full testcase.
- Counterexamples:
  - The message already contains an adequate reproducer or concrete expression and explains how it reaches the corrected behavior.
  - A simple or mechanical fix whose trigger and effect are already concrete in concise prose does not need an example.
  - An unverified or misleading reduction should not replace a larger but accurate reproducer.
  - A full regression testcase is unnecessary when one short verified sentence or scenario makes the triggering state and failing operation clear.
- Taste dimensions: `self_contained_explanation`, `test_oracle_quality`
- Source intents: `hgcc:60741:dc3c999c_b08d05d6`, `hgcc:61626:4d6d8178_1cb41d45`
- Related cards: `HG-EXP-4893E282D33ED032`, `HG-EXP-A5253F50D79C0104`

## `HG-EXP-6DC7C74E65C50D5E` - Name the affected build artifact precisely

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `explicit terminology nit`.
- Judgment: In a build-change commit message, name the artifact that is built or linked when the broader component name could refer to more than one output.
- Reviewer intent: Make build-change history identify the actual output artifact rather than an ambiguous containing component.
- Desired quality: Technically precise and readily traceable commit-message prose.
- Rationale: Conflating a plugin, source component, and produced library can leave readers unable to determine which build artifact the patch changes.
- Scope: Commit messages for build changes where a component label could refer either to a plugin as a whole or to a particular library artifact.
- Applies by paths: `/COMMIT_MSG`, `*COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `hgfortran`
- Applies by change_kinds: `commit_message`
- Checks:
  - Inspect the changed build-target definitions and record the output target or library affected by the patch.
  - Compare that established artifact name with the commit message and flag wording that identifies only a broader component with multiple possible outputs.
  - Verify that any proposed replacement name already exists in build metadata or project usage rather than inventing a new canonical term.
- Counterexamples:
  - A component with one established output may be named by its unambiguous component name without redundant expansion.
  - A reviewer should not require a speculative artifact label when the repository does not establish it as canonical.
- Taste dimensions: `technical_precision`, `traceable_history`
- Source intents: `hgcc:60772:896bb358_c7afc1ff`
- Related cards: `HG-EXP-4A739EBA6907FF22`, `HG-EXP-629DB28C473B2AF0`

## `HG-EXP-6ED9D09DF1D19EFB` - Use the local backport marker for identifiable upstream imports

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Non-blocking metadata nit and clarification request, conditional on establishing both the import provenance and the relevant local tag convention.`.
- Judgment: When a commit is explicitly presented as an import of an identifiable upstream change, use the repository's established backport subject marker instead of a feature or optimization marker. Evaluate any additional target tag separately, asking whether it has an established purpose such as selecting tests for target data changed by the patch.
- Reviewer intent: Make the subject classify a confirmed upstream import using the repository's backport marker while evaluating any separate target tag according to its explicitly stated test-routing purpose.
- Desired quality: Commit metadata separates upstream provenance from target test selection without treating either as implied by code scope alone.
- Rationale: The supplied discussions support replacing feature or optimization classification when the change is identified as an upstream import. One discussion accepted a separate target tag because it selected testing for target data changed by the patch, not merely because the target was technically affected. That clarification occurred in review discussion, so this lesson does not require adding it to the commit body. The verification records do not establish a universal marker.
- Scope: Commit subjects for compiler patches explicitly identified as upstream imports in a repository where a backport marker is already established; the exact marker and any independent target-routing tags remain local conventions.
- Applies by paths: `/COMMIT_MSG`, `gcc/**`
- Applies by languages: `c++`, `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `backport`, `feat`, `opt`
- Applies by change_kinds: `commit_message`
- Checks:
  - Read the commit body and supplied provenance to determine whether the change is an identifiable upstream import rather than original local work.
  - Inspect accepted backport subjects in the same repository to confirm the current marker before requesting its exact spelling.
  - Compare the confirmed provenance with the subject classification and request replacement of a feature or optimization marker when it misclassifies the import.
  - If another target tag remains, ask whether local tooling uses it to select tests and whether the patch changes the target data those tests cover; do not require that explanation in the commit body without separate evidence of such a convention.
  - Inspect the latest available commit-message revision to verify a claimed tag change rather than relying solely on an acknowledgment.
- Counterexamples:
  - Original local work is not labeled as a backport merely because related upstream work exists.
  - Touching target-specific data alone does not establish that a potentially scope-misleading target tag should remain; its local purpose must also be clarified.
  - A target tag explicitly used to select tests for target data changed by the patch can coexist with a backport provenance marker.
- Taste dimensions: `explicit_invariants`, `focused_patches`
- Source intents: `hgcc:63053:cb4c6430_2e09cc41`, `hgcc:64081:f6d5487d_273cc977`
- Related cards: `HG-EXP-31186F94D5780DB7`, `HG-EXP-3BEAAE488313A919`, `HG-EXP-8B46B7A368DC869F`, `HG-EXP-8EF3C9256DD25145`, `HG-EXP-A6B26276FE6835EA`, `HG-EXP-A748977638D2C18E`, `HG-EXP-B45BA3895F12023E`

## `HG-EXP-7472C8A5112A224C` - Keep URL scheme delimiters contiguous in reviewable prose

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required correction when the text intends a usable link; otherwise contextual review.`.
- Judgment: When commit metadata or documentation intends to provide an HTTP or HTTPS link, keep the scheme delimiter contiguous as \`://\`; whitespace inside it turns the reference into prose fragments rather than one mechanically recognizable URL.
- Reviewer intent: Preserve mechanically recognizable provenance links so readers can navigate directly from permanent prose to the cited source.
- Desired quality: Syntactically valid, copyable, and linkifiable references in commit metadata and documentation.
- Rationale: A split scheme delimiter prevents ordinary link detection and reliable copy-and-paste navigation, weakening traceability to the cited material. The current-source no-hit record concerns implementation API matching and provides no independent validation of prose URL syntax.
- Scope: Commit-message and documentation prose that introduces or edits an intended HTTP or HTTPS provenance link.
- Applies by paths: `/COMMIT_MSG`, `**/*.md`, `**/*.texi`
- Applies by languages: `commit-message`, `markdown`, `text`
- Applies by ir: `NONE`
- Applies by keywords: `http:`, `https:`
- Applies by change_kinds: `commit_message`, `documentation`
- Checks:
  - Extract every added or modified HTTP or HTTPS reference and reject whitespace between the scheme colon and the two slashes when the text intends one URL.
  - Pass the exact reference text to a URL parser or the repository's renderer and confirm that it is recognized as one URI rather than separate tokens.
  - After removing accidental whitespace, compare the parsed target with the intended citation and confirm that no other prose was joined into the URL.
- Counterexamples:
  - A code example intentionally demonstrates a malformed URL and labels it as invalid.
  - Prose discusses the \`https:\` scheme and the \`//\` delimiter as separate syntax elements rather than presenting a navigable link.
  - Whitespace occurs outside the actual URI as ordinary prose or wrapping.
- Taste dimensions: `link_integrity`, `history_navigability`, `mechanical_recognizability`
- Source intents: `hgcc:60751:9a9ad0af_9651cbfe`

## `HG-EXP-763032FA91E2FE96` - Make every functional-patch hunk accountable

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Non-blocking nit unless the churn obscures behavior or creates a concrete correctness or merge risk.`.
- Judgment: Treat an isolated behavior-neutral edit in a functional patch as review noise unless it has an explicit, scoped maintenance purpose.
- Reviewer intent: Protect review focus and history integrity by making every changed hunk accountable to the patch's declared purpose.
- Desired quality: Focused diffs with minimal unexplained churn and useful blame history.
- Rationale: Unexplained churn consumes review attention, hides substantive changes, pollutes blame, and increases conflict risk. Because the parent hunk and follow-up patch are unavailable and the current search found no exact hit, this is a review smell rather than proof that a particular edit is a no-op.
- Scope: Functional compiler-source patches containing an isolated behavior-neutral edit to pre-existing code without a stated cleanup objective.
- Applies by paths: `gcc/tree-if-conv.cc`, `gcc/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `git_diff`
- Applies by change_kinds: `implementation`
- Checks:
  - Classify every changed hunk as required behavior, test support, documentation, or deliberate cleanup, and map it to the stated patch purpose.
  - Compare the before and after expression or statement for semantic, diagnostic, and generated-code effects before labeling it behavior-neutral.
  - Run a whitespace-error check on the diff; request removal, justification, or a separate cleanup patch for an otherwise unaccounted hunk.
- Counterexamples:
  - A mechanical cleanup is explicitly declared, consistently applied, and intentionally reviewed as part of the patch.
  - A nearby formatting adjustment is required to keep a substantively modified construct compliant and does not obscure the behavioral change.
- Taste dimensions: `focused_patches`, `local_consistency`
- Source intents: `hgcc:62809:08efac70_0a1825c6`
- Related cards: `HG-EXP-89D1EC9EA913EA2F`, `HG-EXP-C85F10C25A386FC5`, `HG-EXP-EBEB915D790C7E41`

## `HG-EXP-7681F83F56D6F7BE` - Match testsuite-only subject markers to the complete diff

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Request correction when the mixed-scope mismatch is established. The evidence supports an explicit correction request, but not a particular replacement marker or a claim that a later edit occurred.`.
- Judgment: When a repository's subject taxonomy uses a marker to mean testsuite-only, revise that marker if the same diff also changes production implementation or interfaces.
- Reviewer intent: Prevent a testsuite-only subject classification from understating production implementation changes in the same patch.
- Desired quality: Scope-accurate subject metadata that reflects every material category of changed files.
- Rationale: The reviewed file inventory contained production source and interface changes alongside tests while the subject carried a testsuite marker, and the reviewer explicitly requested correction. This supports the scope-mismatch lesson, but the supplied evidence neither establishes a universal replacement marker nor contains a later revision proving that the subject changed.
- Scope: Patches with an explicit testsuite-only subject classification whose diff may combine production compiler or plugin code with tests; the replacement classification remains repository-specific.
- Applies by paths: `/COMMIT_MSG`, `/PATCHSET_LEVEL`, `hcc1/**`, `**/testsuite/**`
- Applies by languages: `commit-message`, `c`, `c++`
- Applies by ir: `NONE`
- Applies by keywords: `[testsuite]`
- Applies by change_kinds: `commit_message`, `implementation`, `interface`, `test`
- Checks:
  - Determine from the repository's current subject convention whether the marker claims testsuite-only scope.
  - Inventory the complete diff and separate production implementation or interface files from tests and test metadata.
  - When a testsuite-only claim conflicts with production changes, request a scope-accurate subject without inferring an unsupported replacement marker.
  - If a revised patch is supplied, verify its actual subject against its actual file inventory; do not treat an acknowledgement or resolved thread as proof of the edit.
- Counterexamples:
  - The diff changes only tests and their associated test metadata, so a testsuite-only marker accurately describes its material scope.
  - The repository's documented taxonomy does not use the marker to claim testsuite-only scope, so a mixed diff does not establish this mismatch.
- Taste dimensions: `patch_scope_accuracy`, `metadata_precision`
- Source intents: `hgcc-plugin:64799:88fc2a8d_7e210af8`
- Related cards: `HG-EXP-1A428819AD0F8E79`, `HG-EXP-4353D19B0CB1298A`, `HG-EXP-5AE5E1923E6716CC`, `HG-EXP-601B044F2E34E2DF`

## `HG-EXP-7A090653E1CA278D` - Explain the causal chain in attribute-copy fixes

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Documentation improvement expected for review completion; the message quality is not evidence that the code itself is correct.`.
- Judgment: For a bug fix to declaration-attribute propagation, the commit body should identify the affected attribute class, explain how its omission causes the failure, and connect the change to that cause.
- Reviewer intent: Make bug-fix history sufficient for a future maintainer to reconstruct the omitted state, observed failure, and corrective mechanism.
- Desired quality: Self-contained commit messages that distinguish a failure mechanism from a generic enhancement.
- Rationale: A generic subject does not let future maintainers recognize related regressions or determine which propagation behavior mattered. Official patch guidance supports a detailed explanatory body, but the frozen source search found no exact API and the available history does not name the omitted attributes, so those details must be recovered from the patch rather than invented.
- Scope: Commit-message review for C++ bug fixes that change copying or propagation of variable-declaration attributes.
- Applies by paths: `/COMMIT_MSG`, `**/*.cc`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `attribute`
- Applies by change_kinds: `commit_message`
- Checks:
  - Compare the commit body with the changed copy or propagation logic and identify the specific attribute class affected by the fix.
  - Verify that the body contains a complete cause chain: omitted state, resulting failure, and how the new behavior prevents it.
  - Ask whether a maintainer reading the message without the review thread could recognize a regression involving the same propagation mechanism.
- Counterexamples:
  - A routine refactor with no changed attribute semantics or observable failure does not need an invented causal narrative.
  - An exhaustive list of unrelated attributes adds noise and is not a substitute for naming the affected class.
  - A message that already explains the mechanism and consequence need not repeat low-level implementation details.
- Taste dimensions: `diagnostic_precision`
- Source intents: `hgcc:59976:10464e72_532e07e7`

## `HG-EXP-7BBA52689C4C5BA4` - Preserve cause and remedy in nontrivial bug-fix history

- Lifecycle: `active`; kind: `heuristic`; generality: `gcc_domain`; enforcement: `Expected correction when a nontrivial fix omits both cause and remedy; require the missing content, not an arbitrary message length.`.
- Judgment: When a bug-fix message names only the symptom, add enough explanation to identify both the underlying cause and the corrective approach.
- Reviewer intent: Make a nontrivial bug-fix commit independently reviewable by recording why the failure occurred and how the patch addresses it.
- Desired quality: Self-contained commit history that preserves the causal and corrective reasoning behind a nontrivial fix.
- Rationale: The frozen message contains a symptom-only subject and no explanatory body, and the reviewer explicitly requested the cause and solution. The later acknowledgment does not expose revised text, so it evidences the request rather than observed compliance. For analogous nontrivial fixes, recording both points lets reviewers compare the stated remedy with the diff and preserves the reasoning in commit history.
- Scope: GCC commit-message review for nontrivial bug fixes whose subject reports a symptom but omits the cause and corrective approach.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `ICE`
- Applies by change_kinds: `commit_message`
- Checks:
  - Read the subject and body and, for a nontrivial bug fix, identify the text that states both the failure's cause and the corrective approach.
  - Compare the causal and remedial claims with the changed logic and tests; flag claims that are absent, contradicted by the diff, or available only in review discussion.
  - Before requesting more prose, determine whether the existing concise message already communicates both points clearly.
- Counterexamples:
  - A mechanical correction whose concise message already makes both the cause and remedy unambiguous does not need a separate narrative body.
  - A body that merely repeats the symptom or lists touched files is a near-miss, not evidence that the missing causal and corrective reasoning was supplied.
- Taste dimensions: `reviewable_history`, `explicit_rationale`
- Source intents: `hgcc:60669:c7656b89_4042a30e`
- Related cards: `HG-EXP-25C64EB860A66D50`, `HG-EXP-3718286581C0A509`, `HG-EXP-431C9461B83BF087`, `HG-EXP-44CF9CF021F62D8B`, `HG-EXP-A5253F50D79C0104`

## `HG-EXP-8103DB962B9227CE` - Summarize multi-operation dependency changes accurately

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Explicit corrective wording request, with flexibility over exact phrasing that preserves the operations.`.
- Judgment: For a dependency-manifest commit containing multiple semantic operations, make the subject name each operation with accurate verbs and objects, remove low-signal filename fragments, and correct spelling errors.
- Reviewer intent: Make commit history communicate the semantic operations in a dependency-manifest change without forcing readers to inspect the diff.
- Desired quality: Concise, accurate, readable, and searchable commit subjects.
- Rationale: The subject is the primary compact index for review and later history searches; omitting or misstating an operation obscures patch scope. Patch-format evidence supports a brief descriptive subject, but the current-source record does not verify the final downstream wording.
- Scope: Commit subjects for patches that combine dependency removal with a separate dependency version update. The evidence does not make the proposed historical wording a template for unrelated commits.
- Applies by paths: `/COMMIT_MSG`, `build-script/requirements.txt`, `**/requirements.txt`
- Applies by languages: `commit-message`, `text`
- Applies by ir: `NONE`
- Applies by keywords: `FFTW`, `HML`
- Applies by change_kinds: `commit_message`
- Checks:
  - Derive a list of dependency additions, removals, and version updates from the manifest diff and verify that every material operation appears in the subject.
  - Compare every dependency token and action verb in the subject with the diff and reject misspellings or inaccurate operation types.
  - Run the repository's commit-message lint or spelling check when available, then confirm that history searches using the affected dependency names would find the commit.
- Counterexamples:
  - A commit performs only one dependency operation, so requiring a two-operation subject would misstate its scope.
  - A filename is necessary to distinguish among multiple manifests with different roles; removing it would make the subject less precise.
- Taste dimensions: `focused_patches`
- Source intents: `hgcc:62421:d15534d5_0730e6d5`
- Related cards: `HG-EXP-191E6F7243C1A47A`, `HG-EXP-4057D41E494F138E`

## `HG-EXP-81042DC1BAF0BC1E` - Separate a Commit Subject from Its Body

- Lifecycle: `active`; kind: `invariant`; generality: `cross_cutting`; enforcement: `Required minor formatting correction when a body is present.`.
- Judgment: When a commit message includes an explanatory body, put a blank line after its one-line subject so the subject remains a distinct first paragraph.
- Reviewer intent: Keep commit subjects concise and reliably distinguishable from explanatory text by readers and tooling.
- Desired quality: A readable, tooling-compatible commit message with a stable one-line subject and distinct body.
- Rationale: Commit and log tooling commonly treats the first paragraph as the subject, so an adjoining body can become an overlong or unstable summary. Current patch-format guidance explicitly shows a subject, blank line, and body. The frozen source search has no corresponding implementation hit and therefore provides no evidence about source behavior.
- Scope: Commit messages containing both a one-line subject and explanatory body.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `subject`
- Applies by change_kinds: `commit_message`
- Checks:
  - Inspect the commit message: when text follows the one-line subject, verify that line two is empty and the body begins afterward.
  - Render or parse the message with the project's patch or log tooling and verify that the extracted subject excludes explanatory body text.
  - Verify that correcting the separator does not turn an overlong subject into several subject lines; shorten the subject separately when needed.
- Counterexamples:
  - A subject-only commit message does not need an otherwise empty body separator.
  - Blank lines inserted within what should be a single concise subject do not satisfy this judgment.
- Taste dimensions: `message_structure`, `tooling_compatibility`
- Source intents: `hgcc-plugin:63281:b9ace287_0ceb7b95`
- Related cards: `HG-EXP-5B0A9AFD22EF18B9`, `HG-EXP-9768FB54594F03D0`

## `HG-EXP-82C68B3049C30A3E` - Expose Script Scope in Categorized Commit Subjects

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory repository convention; request the prefix only after establishing both the current convention and the patch's dominant script scope.`.
- Judgment: For a script-focused patch in a repository with categorized commit subjects, use the locally established script-area prefix rather than an unclassified subject.
- Reviewer intent: Make a script-focused change recognizable in review queues and history through the repository's established component-prefix convention.
- Desired quality: Consistently scoped, readily classifiable commit subjects whose component prefix accurately represents the complete patch.
- Rationale: A stable area prefix improves history scanning and filtering, but neither one historical spelling nor a generic component-prefix convention establishes the exact local token. Reviewers must derive that spelling from current repository guidance or accepted history and ensure it represents the patch's dominant scope.
- Scope: Commit-message review for shell-script-focused patches in repositories where current local evidence demonstrates categorized subjects; the exact category spelling remains locally determined.
- Applies by paths: `**/*.sh`, `/COMMIT_MSG`
- Applies by languages: `commit-message`, `shell`
- Applies by ir: `NONE`
- Applies by keywords: `[script]:`, `script`
- Applies by change_kinds: `commit_message`, `script`
- Checks:
  - Classify the changed files and verify that scripts are the patch's sole or dominant component.
  - Inspect current submission guidance and recent accepted subjects for script changes to identify the exact local component-prefix syntax.
  - Verify that the subject begins with that exact prefix and that the prefix describes the complete diff rather than one incidental file.
  - For a patch spanning independently reviewable areas, determine whether local convention calls for a broader prefix or separate commits.
  - Render the final subject in a one-line history view and confirm that the component remains visible and unambiguous.
- Counterexamples:
  - Do not introduce an area prefix when the repository does not use categorized subjects.
  - Do not use a script-only prefix for a mixed compiler-and-script change when it would conceal the compiler component.
  - A patch that mechanically touches a helper script while implementing a feature owned by another component may correctly use the feature component's prefix.
  - Do not require bracketed syntax when the repository uses a different established component-prefix form.
  - One historical review spelling is insufficient to declare that spelling canonical when current guidance or accepted history differs.
- Taste dimensions: `focused_patches`, `local_consistency`
- Source intents: `hgcc:57561:002904ee_7895a4fd`, `hgcc:57907:d7af3f75_d915850d`
- Related cards: `HG-EXP-3ADEDC0F0A20C20E`, `HG-EXP-4E361E7D091EFFBE`, `HG-EXP-5AE5E1923E6716CC`, `HG-EXP-C9AD8997AFA5677F`, `HG-EXP-D980527C802AD633`, `HG-EXP-E58D37E46E7024FF`

## `HG-EXP-85A528319FB9D88C` - Explain an extra call statement used for an absent call edge

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Non-blocking commit-message request only.`.
- Judgment: When a patch is explicitly described as adding an extra call statement to handle the absence of a call edge, non-blockingly ask the commit message to state that reason.
- Reviewer intent: Keep the commit log explicit about why a patch adds a call statement when no call edge is available.
- Desired quality: A self-contained commit history that records this non-obvious reason without asserting behavior the diff does not show.
- Rationale: The reviewer requested a brief commit-log explanation of this design choice. The supplied line window shows nearby IPA factoring but not the extra call statement or its effects, and the current-source search found no exact API hit; therefore the lesson does not establish a downstream failure, protected invariant, test obligation, or current GCC behavior.
- Scope: Commit-message rationale for IPA implementation patches whose diff or author description explicitly identifies an extra call statement as handling an absent call edge.
- Applies by paths: `/COMMIT_MSG`, `gcc/ipa-sra.cc`, `gcc/ipa-*.cc`
- Applies by languages: `commit-message`, `c++`
- Applies by ir: `IPA`
- Applies by keywords: `call`
- Applies by change_kinds: `commit_message`, `implementation`
- Checks:
  - Confirm that the reviewed diff or author description explicitly connects an added call statement with an absent call edge; do not infer this scenario from generic IPA call handling.
  - Read the commit message and verify that it briefly records the same connection.
  - Keep the request documentary and non-blocking; do not demand an unshown failure mode or invariant as part of this lesson.
- Counterexamples:
  - The patch handles ordinary calls and adds no fallback call statement.
  - An extra call statement is added for a different stated reason, so an absent-edge explanation would be inaccurate.
  - The patch only factors shared IPA machinery; the rationale for that extraction is a separate lesson.
- Taste dimensions: `maintainable_history`, `rationale_visibility`
- Source intents: `hgcc:61737:788bf684_40c0f6d8`
- Related cards: `HG-EXP-4EF25B857B085F2C`, `HG-EXP-E16A42B5FA18A22C`

## `HG-EXP-89D1EC9EA913EA2F` - Distinguish Deferred Optimization Coverage from Correctness

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Non-blocking follow-up when the omission is only missed optimization; blocking when behavior is incorrect or the patch claims the omitted support.`.
- Judgment: Ask whether an omitted input shape causes incorrect behavior or only a missed optimization; when it is only the latter, state the supported boundary and record a precise follow-up without automatically expanding the current patch.
- Reviewer intent: Make an acknowledged optimization-coverage boundary visible without forcing a separable extension into a focused patch.
- Desired quality: Explicitly bounded recognizer coverage with actionable follow-up for valid but unsupported shapes.
- Rationale: Forcing every nearby extension into an initial patch increases review and regression risk, while silently omitting a known valid shape can make partial coverage look complete. A precise boundary and follow-up preserve both focus and future discoverability. The frozen current-source scan reported no exact API hit, so this card does not claim that current GCC supports or lacks the mixed-update shape.
- Scope: Loop-reduction recognizers that support conditional update chains but omit a mixed form containing a later unconditional update to the same loop-carried value.
- Applies by paths: `gcc/tree-if-conv.cc`, `gcc/tree-*conv*.cc`, `gcc/testsuite/gcc.dg/vect/**/*`
- Applies by languages: `c++`, `c`
- Applies by ir: `GIMPLE`, `LOOP`, `TESTSUITE`
- Applies by keywords: `TODO`
- Applies by change_kinds: `implementation`, `documentation`, `test`
- Checks:
  - Construct a loop in which one accumulator receives conditional updates followed by an unconditional update in the same iteration, then inspect runtime behavior and the relevant optimization dump.
  - Determine whether the omitted shape produces wrong code, violates advertised support, or merely remains unoptimized.
  - Compare comments, diagnostics, and tests with the implemented recognizer boundary and identify any claim of complete coverage that the omitted shape contradicts.
  - When deferral is appropriate, verify that the TODO or tracked follow-up describes the accumulator, update ordering, and expected extension rather than using a generic completeness note.
  - Confirm that supported conditional-chain cases remain tested and that unrelated unconditional reductions are unaffected.
- Counterexamples:
  - Do not defer a case that produces wrong code, an ICE, or a regression inside the patch's advertised support; that is a current correctness issue.
  - Avoid a vague TODO for a speculative shape with no clear validity, implementation direction, or intended support boundary.
- Taste dimensions: `focused_patches`, `explicit_invariants`
- Source intents: `hgcc:62770:6b167a0b_e3f52da0`
- Related cards: `HG-EXP-383B4714CBA09A4F`, `HG-EXP-4893E282D33ED032`, `HG-EXP-4B8231A8F77718B7`, `HG-EXP-601B044F2E34E2DF`, `HG-EXP-763032FA91E2FE96`

## `HG-EXP-8B46B7A368DC869F` - Record the exact upstream origin of imported patches

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `metadata nit`.
- Judgment: For a direct upstream import, record a stable reference to the exact source patch or commit in the commit body, following the repository's established backport convention.
- Reviewer intent: Keep a directly imported compiler change traceable to the exact upstream patch from the commit record.
- Desired quality: Durable provenance that lets reviewers and maintainers locate, compare, and audit the upstream source.
- Rationale: A classification marker says that work was imported but does not identify which revision supplied it. The exact source is needed to audit local adaptations and later divergence. The captured outcome does not show the final reference, and neither the current-source no-hit nor the patch-format page establishes repository-specific link syntax.
- Scope: Commit bodies for directly imported upstream compiler changes. It does not require an upstream link for independent local work or establish a universal URL format.
- Applies by paths: `/COMMIT_MSG`, `gcc/**`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `backport`
- Applies by change_kinds: `commit_message`
- Checks:
  - Resolve the recorded upstream reference and verify that it identifies one exact patch or commit rather than a project homepage or broad issue.
  - Compare the local diff with the referenced revision and document material adaptations.
  - Check that the reference is stored in the commit body and remains meaningful without access to the review thread.
  - Confirm the reference format matches recent accepted backports in the same repository.
- Counterexamples:
  - Locally developed work with no identifiable upstream source does not require an upstream-patch reference.
  - A link to a broad issue or mailing-list index is not a substitute when the exact imported revision can be identified.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:64081:f6d5487d_273cc977`
- Related cards: `HG-EXP-31186F94D5780DB7`, `HG-EXP-3BEAAE488313A919`, `HG-EXP-6ED9D09DF1D19EFB`, `HG-EXP-8EF3C9256DD25145`, `HG-EXP-A6B26276FE6835EA`, `HG-EXP-B45BA3895F12023E`

## `HG-EXP-8EF3C9256DD25145` - State backport scope accurately

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `A required provenance correction when comparison establishes a complete backport; no semantic wording change is justified without that comparison.`.
- Judgment: Backport provenance should distinguish a complete port from a deliberate subset; do not describe a complete upstream import as partial.
- Reviewer intent: Make provenance communicate whether a referenced upstream change was imported completely or only in part.
- Desired quality: Accurate, searchable commit history that does not invent omitted upstream material.
- Rationale: Calling a complete import partial sends future maintainers looking for differences that may not exist and obscures the actual relationship to upstream. The frozen implementation search found no exact match and therefore cannot establish the imported scope; reviewers must compare the referenced upstream change with the target diff.
- Scope: GCC backport commit metadata that claims a full or partial port of a referenced upstream change.
- Applies by paths: `/COMMIT_MSG`, `gcc/**`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `Paritial`, `Partial`, `Port`, `backport`
- Applies by change_kinds: `commit_message`
- Checks:
  - Resolve the referenced upstream change and compare its substantive files and hunks with the target-branch diff, accounting separately for mechanical context adaptations.
  - List any omitted upstream behavior or tests; use partial wording only when an omission is deliberate and material.
  - If all substantive changes are represented, replace partial-scope wording with full-port wording and recheck the provenance reference for searchability.
- Counterexamples:
  - The target patch deliberately carries only selected upstream hunks, so correctly spelled partial-port wording is accurate.
  - Target-branch context requires mechanically different code while preserving every substantive upstream change; textual nonidentity alone does not prove a partial port.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:63153:78233fb7_feac3de7`
- Related cards: `HG-EXP-31186F94D5780DB7`, `HG-EXP-3BEAAE488313A919`, `HG-EXP-6ED9D09DF1D19EFB`, `HG-EXP-7AFB264FDB630847`, `HG-EXP-8B46B7A368DC869F`, `HG-EXP-A6B26276FE6835EA`, `HG-EXP-A748977638D2C18E`, `HG-EXP-D7D84EB6165D7F76`

## `HG-EXP-90C48D84D7707C62` - Recheck claimed EOF blank-line deletions in the selected patch

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory verification for this cosmetic patch shape; the evidence does not support a blocking or universal thread-resolution rule.`.
- Judgment: When a completion reply reports that an added empty line at EOF was deleted but the selected diff still shows that line, re-open the exact revision and hunk before recording the deletion as demonstrated.
- Reviewer intent: Verify that a reported removal of a superfluous terminal empty line is visible in the patch being reviewed, without treating thread resolution as proof of the edit.
- Desired quality: Cosmetic EOF-cleanup assessments that accurately describe the selected patch revision.
- Rationale: A completion reply and its selected diff can disagree, while an EOF-only cleanup is directly observable by comparing the final lines with the parent. Every supplied revision still displays the disputed added empty line, so none demonstrates removal; final thread acceptance does not resolve that discrepancy. The checklist supports using an explicit current review base but does not establish a general rule for when a thread must remain unresolved, and the no-exact-hit record supplies no additional source confirmation.
- Scope: EOF-only whitespace additions in C or C++ testsuite diffs where a reply reports deletion but the selected revision continues to display the added empty line.
- Applies by paths: `gcc/testsuite/**/*.c`, `gcc/testsuite/**/*.C`, `gcc/testsuite/g++.dg/tree-ssa/ltile-unswitch-37.C`, `gcc/testsuite/g++.dg/tree-ssa/ltile-unswitch-38.C`, `gcc/testsuite/gcc.dg/tree-ssa/ltile-36.c`
- Applies by languages: `c`, `c++`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `Done`
- Applies by change_kinds: `test`
- Checks:
  - Compare the parent and selected revision at EOF and determine whether the revision still adds an empty physical line after the final construct.
  - Confirm that the completion reply and displayed hunk refer to the same patch revision; if a different revision is identified, inspect that revision directly.
  - Distinguish an extra empty physical line from the file's terminating newline and from intentional blank separation inside the file.
  - Describe only the observable state: removed in the inspected revision, still present there, or not verifiable from the supplied revision.
- Counterexamples:
  - A file ending with its required terminating newline but no additional empty physical line does not exhibit this patch shape.
  - An internal blank line that separates logical sections is not an EOF-only addition.
  - If an explicitly identified later revision visibly removes the line, the stale revision is not evidence that the later edit failed.
  - If the cosmetic request is explicitly waived, the absence of an edit is not a completion mismatch, though it should not be described as an applied deletion.
- Taste dimensions: `focused_patches`, `evidence_aligned_review`
- Source intents: `hgcc:63074:03ee4a99_89c7e31b`, `hgcc:63074:3d1cf8dc_377d73eb`, `hgcc:63074:5cbc1e38_cc185ea9`
- Related cards: `HG-EXP-2C4D0233DCF9291B`, `HG-EXP-601B044F2E34E2DF`

## `HG-EXP-9202EE51EE364017` - Record Supported Platform Context Without Expanding Its Meaning

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `A concrete documentation recommendation for the evidenced patch shape; acknowledgement supports requesting the revision, but the unavailable final message does not establish exact wording.`.
- Judgment: For a vector-mode fix whose review record identifies a platform on which the problem was observed, include that observation alongside an accurate summary of the reviewed changes without presenting it as an independently proven cause or scope limit.
- Reviewer intent: Preserve the reviewer-identified platform observation in the commit body while keeping the description bounded by the available evidence.
- Desired quality: A commit body that records supported observation context and accurately describes every material part of the reviewed fix.
- Rationale: The supplied commit body describes only one change, while the reviewer proposed adding the reported platform context and the omitted replacement of hardcoded modes with derived selection. The author acknowledged revising the message, but neither the final text nor an implementation diff is supplied; therefore this lesson establishes documentation completeness, not platform causality or implementation-level IR applicability.
- Scope: Commit-message revisions for vector-mode fixes matching the evidenced guard-plus-mode-derivation patch shape and carrying supported platform-observation context.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `VECTOR_MODE_P`, `mode_for_vector`
- Applies by change_kinds: `commit_message`
- Checks:
  - Compare the commit body with the reviewed hunks and issue evidence and identify each material change that needs to be described.
  - For this patch shape, verify that the body covers both the mode-kind guard and the replacement of hardcoded vector modes with derived selection.
  - Include a platform observation only when it is present in the issue, reproducer, or review record, and phrase it as an observation rather than an unsupported cause.
  - Accept a concise paragraph when it is complete; a numbered list is not required.
- Counterexamples:
  - A patch containing only one material change should not acquire a second change merely to fit this lesson.
  - A speculative platform relationship should be omitted rather than turned into a causal narrative.
  - A complete concise description does not need to be reformatted as an enumeration.
- Taste dimensions: `evidence_bounded_history`, `description_completeness`, `scope_precision`
- Source intents: `hgcc:60895:3b315380_21ea7af6`
- Related cards: `HG-EXP-25C64EB860A66D50`, `HG-EXP-6026D9A625A3C581`, `HG-EXP-A7467FA6349819AC`, `HG-EXP-AA7AC298C89EBE4D`

## `HG-EXP-929BA2ED43F2E682` - Separate re-review handoff from technical proof

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `informational coordination only; not evidence for closing technical findings`.
- Judgment: A feedback-driven revision should explicitly signal readiness for re-review, but patch-set status metadata alone does not prove that any particular technical concern was resolved.
- Reviewer intent: Preserve an explicit handoff from author revision to reviewer reassessment without letting a generic status claim stand in for technical evidence.
- Desired quality: Clear review-state coordination with evidence-based resolution of individual concerns.
- Rationale: Reviewers need to distinguish a response to feedback from an unrelated upload. A generic announcement can provide that coordination signal without identifying the changed behavior, tests, or affected threads. Frozen current-source verification found no exact upstream counterpart for this workflow metadata, so the lesson remains narrowly scoped and cannot substantiate code-level resolution.
- Scope: Feedback-driven revisions whose patch-set-level metadata announces a transition back to reviewer assessment.
- Applies by paths: `/PATCHSET_LEVEL`, `**/PATCHSET_LEVEL`
- Applies by languages: `text`
- Applies by ir: `NONE`
- Applies by keywords: `PATCHSET_LEVEL`
- Applies by change_kinds: `commit_message`
- Checks:
  - Inspect the patch-set-level message and verify that it identifies the upload as a response to feedback and as ready for reassessment.
  - Compare the new diff with the preceding revision before concluding that a requested technical change was made.
  - Require code, test, or thread-specific evidence for each concern marked resolved; do not infer resolution from the status message alone.
- Counterexamples:
  - An upload with no preceding review feedback does not need a feedback-complete re-review handoff.
  - Thread-specific replies and an inspectable diff may carry the technical evidence; the patch-set-level message need not enumerate every edit when it is used only for coordination.
- Taste dimensions: `focused_patches`
- Source intents: `hgcc-plugin:64412:bcfc668d_a33ca64a`
- Related cards: `HG-EXP-4A0595983697A947`, `HG-EXP-6B75E334886DDB9C`

## `HG-EXP-9768FB54594F03D0` - Keep shortened subjects informative

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `required within a requested subject rewrite, while exact wording remains discretionary`.
- Judgment: When shortening an overlong subject, retain the component, action, or distinguishing behavior needed to identify the change; passing the length check alone is not enough.
- Reviewer intent: Retain the central purpose of a change while editing its subject to meet formal limits.
- Desired quality: A brief subject that still distinguishes the change in one-line history.
- Rationale: A subject is useful only if its brevity preserves the change's distinguishing purpose. The patch-format evidence calls for a component and brief description, but the frozen implementation search supplies no exact current-source support for semantic sufficiency. This remains a limited singleton taste judgment.
- Scope: Rewrites of overlong English commit subjects where shortening could erase the change's distinguishing purpose.
- Applies by paths: `/COMMIT_MSG`, `**/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `subject`
- Applies by change_kinds: `commit_message`
- Checks:
  - Compare the original and shortened subjects; identify the component, action, and affected behavior, then verify that the revision retains enough of them to distinguish the change.
  - Read the revised subject with the body hidden and verify that it identifies the change rather than merely stating a generic action.
  - Count the revised subject and verify that preserving meaning did not reintroduce a length violation.
- Counterexamples:
  - Do not rewrite a subject that is already concise, within the limit, and sufficiently distinctive.
  - Detailed motivation needed only to justify the change belongs in the body and need not be retained in the subject.
- Taste dimensions: `concise_change_history`, `semantic_precision`
- Source intents: `hgcc:63226:5adf700b_2fa63c0d`
- Related cards: `HG-EXP-5B0A9AFD22EF18B9`, `HG-EXP-81042DC1BAF0BC1E`, `HG-EXP-EB08C96B59B8B69D`

## `HG-EXP-A0D3EA802C21B0B1` - Account for every substantive hunk in the change narrative

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Action-seeking scope question: require either an explicit relationship or a separated change, while leaving the choice open because the historical preferred resolution is unknown.`.
- Judgment: Map every substantive implementation hunk to the stated patch purpose in the commit body; explain an essential relationship, or split an unrelated hunk instead of hiding it behind an after-the-fact description. Purely mechanical edits need not be enumerated.
- Reviewer intent: Expose an otherwise unexplained functional hunk so reviewers can determine whether it is essential to the stated fix or unrelated scope that should be separated.
- Desired quality: A cohesive, complete patch whose substantive modifications are reviewable, traceable, and independently reversible when necessary.
- Rationale: An unexplained functional change is difficult to audit, diagnose, or revert and may conceal either a necessary part of the fix or bundled unrelated work. The preferred historical resolution and revised message are unavailable. The frozen current-source hit is only a same-spelled identifier in unrelated code and does not verify the historical modification or broaden this lesson; the patch-format evidence supports a detailed description but not the hunk's particular semantics.
- Scope: Commit-message and implementation review for plugin C++ patches containing an additional substantive hunk whose relationship to the advertised fix is not evident. The lesson does not require narrating mechanical edits, and current source did not verify the historical hunk.
- Applies by paths: `/COMMIT_MSG`, `plugin/**/*.cc`, `plugin/hcc1/tree-ssa-loop-eliminate-condition-branch.cc`
- Applies by languages: `commit-message`, `c++`
- Applies by ir: `NONE`
- Applies by keywords: `LCSSA`
- Applies by change_kinds: `commit_message`, `implementation`
- Checks:
  - Classify each changed hunk as semantic, interface-affecting, test-only, or mechanical, then map every substantive hunk to a specific claim in the commit body.
  - For each unmatched substantive hunk, identify its data or control dependency on the primary fix and determine whether the patch remains correct without it.
  - If the hunk is essential, amend the message to state the relationship; if it is independent, separate it and verify each resulting change on its own.
  - Review the final diff and commit body together to confirm that no substantive type, allocation, SSA, or behavior change remains unexplained.
- Counterexamples:
  - Whitespace-only formatting, spelling corrections, and other mechanical edits do not require sentence-by-sentence enumeration.
  - A hunk already covered by a clear broader semantic explanation is not undocumented merely because every edited identifier is not named.
- Taste dimensions: `focused_patches`, `explicit_invariants`
- Source intents: `hgcc:61210:7061efcf_0f6d9537`
- Related cards: `HG-EXP-0D3A0BDAA19A0719`, `HG-EXP-1A428819AD0F8E79`, `HG-EXP-2CF12BE356BE9B12`, `HG-EXP-DC2EE2287B3E8F94`, `HG-EXP-E45D99888E604A3C`, `HG-EXP-FF24B65B46985653`

## `HG-EXP-A17511F32FECA311` - Disclose deferred tests when a commit claims coverage

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Nit-level commit-message correction unless missing dependency information prevents meaningful coverage review.`.
- Judgment: When a commit message claims test support but the corresponding tests intentionally land elsewhere, state that the coverage is deferred and identify its companion location without implying that the current diff already contains it.
- Reviewer intent: Let reviewers distinguish intentionally separated coverage from accidentally omitted tests and locate the companion validation work.
- Desired quality: Commit descriptions accurately report test coverage and make cross-change dependencies traceable.
- Rationale: A coverage claim without tests or a deferral note makes the patch appear incomplete and prevents reviewers and later readers from locating validation. No such note is needed when the tests are present or the message makes no coverage claim.
- Scope: Plugin implementation patches whose commit message claims test support while no corresponding plugin testsuite files are present in the same diff.
- Applies by paths: `/COMMIT_MSG`, `plugin/hcc1/**/*.cc`, `plugin/testsuite/gcc.dg/hcc1/**/*`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `support`, `test`, `tests`
- Applies by change_kinds: `commit_message`, `implementation`, `test`
- Checks:
  - Compare every commit-message claim about test support with the files present in the diff under the applicable testsuite paths.
  - When claimed coverage is absent, verify whether a companion change contains it and ensure the message records the deferral and dependency without claiming present coverage.
  - When tests are included in the same diff or no companion coverage is claimed, mark the deferral-note check as not applicable.
- Counterexamples:
  - A patch that includes the claimed tests in the same diff does not need a separate deferral note.
  - A commit message that makes no assertion about companion coverage should not be forced to mention unrelated test work.
- Taste dimensions: `complete_migrations`, `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:59997:0a593342_208d6cfc`
- Related cards: `HG-EXP-5A672066C67021CF`, `HG-EXP-601B044F2E34E2DF`

## `HG-EXP-A2F52DAA8456A03A` - Clarify and isolate off-topic patch hunks

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory scope and provenance review question. Confirmation may resolve it, and this lesson does not make a reproducer, output oracle, or proof of build, test, backport, or revert independence a blocking condition.`.
- Judgment: When review identifies a hunk in a feature patch as an earlier correction or unrelated maintenance, ask the author to clarify its purpose and placement; recommend a separate patch when the author confirms that it falls outside the feature's scope.
- Reviewer intent: Keep patch purpose traceable by clarifying whether an apparently off-topic hunk belongs to an earlier correction or unrelated maintenance and suggesting isolation when it falls outside the feature's scope.
- Desired quality: A focused patch history in which each hunk's purpose is clear and separately scoped work is not obscured by feature changes.
- Rationale: An unexplained hunk addressing a prior issue or different concern makes the reason for the patch harder to follow. Topic mismatch alone does not prove functional independence or a correctness defect, so clarification must precede a split suggestion. The available evidence does not establish an earlier failure mode, a correctness oracle, a dependency analysis, or every final patch placement.
- Scope: Feature patches containing x86 machine-description or testsuite-harness hunks that review identifies as addressing an earlier issue or a concern different from the patch topic.
- Applies by paths: `/COMMIT_MSG`, `/PATCHSET_LEVEL`, `gcc/config/i386/*.md`, `gcc/testsuite/lib/*.exp`
- Applies by languages: `commit-message`, `text`
- Applies by ir: `NONE`, `RTL`, `TARGET`, `TESTSUITE`
- Applies by keywords: `define_insn`, `gfortran_link_flags`
- Applies by change_kinds: `build`, `commit_message`, `implementation`, `test`
- Checks:
  - Compare the commit subject and body with each machine-description or testsuite-harness hunk; identify any hunk whose apparent purpose is a prior correction or a different maintenance topic.
  - Ask the author whether the hunk belongs to the current feature, addresses an earlier issue, or has already been placed elsewhere in the series.
  - If the author reports that the hunk was split or re-isolated, inspect the available revision or series to locate it; if that placement is not supplied, record it as unverified rather than inferring an outcome.
  - Recommend separation only after the scope clarification shows that the hunk represents different work; keep the comment advisory when the evidence supports only a nit-level organization concern.
- Counterexamples:
  - The author explains that the hunk directly implements the feature described by the patch, despite touching a different file or subsystem.
  - A companion machine-description or harness edit is part of the same stated behavior, so topic comparison does not establish that it is separate work.
  - The hunk is merely unexplained; that supports asking for provenance, not asserting a prior defect or demanding a split.
- Taste dimensions: `focused_patches`, `traceable_history`, `proportional_enforcement`
- Source intents: `hgcc:60130:7cb9ba22_7e3cf3f8`, `hgcc:60130:aee230a6_69ed9a75`, `hgcc:63226:d6271db6_1d3da13d`
- Related cards: `HG-EXP-05F23406EFE247F8`, `HG-EXP-0D3A0BDAA19A0719`, `HG-EXP-255056122D7CED79`, `HG-EXP-25C64EB860A66D50`, `HG-EXP-2CF12BE356BE9B12`, `HG-EXP-3C4F4F2A02146720`, `HG-EXP-5A672066C67021CF`, `HG-EXP-601B044F2E34E2DF`

## `HG-EXP-A5253F50D79C0104` - Explain opaque bug-fix subjects in the commit body

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required documentation follow-up for an otherwise opaque fix message, but not by itself a code-correctness blocker.`.
- Judgment: When a bug-fix subject is only a generic failure label or opaque test identifier and the body adds no explanation, add enough body text to identify the failed behavior and the correction.
- Reviewer intent: Leave enough context for a future reader to understand the failed behavior and the correction without reconstructing the entire patch.
- Desired quality: A self-contained, reviewable change history that records what failed and what the patch changes.
- Rationale: A numeric identifier or generic failure label may locate a report without preserving the defect or its resolution. Current source verification produced no exact API hit and therefore supplies no proof about the underlying implementation; the cited guidance supports detailed commit explanations only at a general level.
- Scope: Bug-fix commit messages whose subject is generic or identifier-only and whose body is empty or uninformative. Excludes messages that already make the defect and correction self-contained.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `fix`, `fail`
- Applies by change_kinds: `commit_message`
- Checks:
  - Read the subject and body and determine whether they identify both the behavior that failed and what the patch changes.
  - Compare the explanation with the implementation and tests in the same patch; reject claims that are contradicted by the diff or merely repeat an opaque identifier.
  - Ask whether a maintainer could understand the correction from the message without reading every hunk; request the smallest missing explanation if the answer is no.
- Counterexamples:
  - The subject and existing body already state the affected behavior and correction, even if they also include a test or issue identifier.
  - A trivial, accurately described edit needs no additional body merely to satisfy a fixed amount of prose.
- Taste dimensions: `reviewable_history`, `self_contained_explanation`
- Source intents: `hgcc:61466:32069e66_e258f71b`
- Related cards: `HG-EXP-3938D8EAA747C557`, `HG-EXP-44CF9CF021F62D8B`, `HG-EXP-6B8356CD37DEC0D6`, `HG-EXP-7BBA52689C4C5BA4`

## `HG-EXP-A5D3C4DA3CE53B1B` - Prefer atomic patches for independent cleanup

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory project-taste guidance for future patch construction, not a categorical acceptance requirement.`.
- Judgment: Prefer a separate patch for pre-existing cleanup when it can be applied, reviewed, tested, and reverted independently; keep it bundled when separation would create an invalid intermediate state or obscure an inseparable relationship.
- Reviewer intent: Preserve independent review, backport, revert, and blame boundaries for cleanup that is not required by a functional change.
- Desired quality: Atomic patch history in which separable functional work and pre-existing cleanup can be evaluated and maintained independently.
- Rationale: Separating independent cleanup reduces the proof surface of the functional fix and preserves useful maintenance boundaries. This was advisory future guidance rather than a demonstrated requirement for the historical patch, and the frozen source search supplies no current implementation evidence.
- Scope: Pre-existing cleanup discovered while preparing a functional change in an x86 machine-description file, where independence can be tested directly.
- Applies by paths: `/COMMIT_MSG`, `gcc/config/i386/*.md`, `gcc/config/i386/chengdu.md`
- Applies by languages: `commit-message`, `none`
- Applies by ir: `NONE`
- Applies by keywords: `cleanup`, `typo`
- Applies by change_kinds: `commit_message`, `implementation`
- Checks:
  - Attempt to revert the cleanup while retaining the functional edit and determine whether the patch still builds and preserves its intended behavior.
  - Attempt to apply the cleanup independently and determine whether it has a coherent purpose and test surface.
  - Compare the review, backport, and revert boundaries produced by one patch versus two.
  - Request a separate patch when independence is demonstrated and the split leaves valid intermediate revisions.
  - Keep the edits together, with an explicit explanation, when the separation test demonstrates real coupling.
- Counterexamples:
  - Splitting the edits would leave an uncompilable or behaviorally invalid intermediate revision.
  - The apparent cleanup changes the same token whose correction is necessary to implement the functional fix.
  - A generated update cannot be meaningfully separated from the source change that produces it.
- Taste dimensions: `atomic_patch_scope`, `maintenance_boundaries`
- Source intents: `hgcc:63745:250bb711_8e1b1ba9`
- Related cards: `HG-EXP-05A7B1F2CF02337B`, `HG-EXP-F5946F3F0661352A`

## `HG-EXP-A748977638D2C18E` - Disclose material omissions in an adapted upstream change

- Lifecycle: `active`; kind: `case_lesson`; generality: `cross_cutting`; enforcement: `Advisory but substantive documentation correction; it does not require implementing behavior that the target cannot support.`.
- Judgment: When an upstream change is only partially transplanted because the target lacks a required API, builtin, or facility, describe it as partial or adapted and name both the omitted behavior and the limiting prerequisite.
- Reviewer intent: Keep imported-change provenance auditable by identifying behavior intentionally omitted because the target revision lacks a prerequisite.
- Desired quality: Accurate commit documentation that makes the boundary between upstream behavior and the adapted target implementation explicit.
- Rationale: Calling an adapted change a complete port can cause later reviewers to assume behavioral parity and misread fixes or merge conflicts. Current evidence shows BUILT_IN_UNREACHABLE_TRAP in the verified upstream snapshot, but it cannot prove that an older target revision lacked it or establish the historical divergence. Generic patch-format evidence supplies a place for detailed explanation but does not prescribe partial-port wording.
- Scope: Commit documentation for partial upstream ports or backports whose target revision cannot implement a material portion because a prerequisite is missing.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `BUILT_IN_UNREACHABLE_TRAP`, `backport`, `upstream`, `partial`
- Applies by change_kinds: `commit_message`, `documentation`
- Checks:
  - Diff the imported change against its named upstream revision and enumerate omitted behavioral hunks, APIs, and builtins.
  - Inspect the exact target revision to confirm whether each omitted prerequisite is unavailable rather than relying on a newer upstream snapshot.
  - Assess whether each omission changes behavior, diagnostics, target support, or future merge expectations.
  - Verify that the commit message labels the adaptation accurately and names the material omission and its reason.
- Counterexamples:
  - The backport is behaviorally complete and differs only in mechanical context needed to apply cleanly.
  - The target provides an equivalent facility and the adapted implementation preserves the upstream behavior.
  - A current upstream occurrence of the prerequisite is used as proof that the historical target revision also supported it.
- Taste dimensions: `provenance_clarity`, `explicit_boundaries`
- Source intents: `hgcc:62767:a9a8e3d1_27bfdebf`
- Related cards: `HG-EXP-6ED9D09DF1D19EFB`, `HG-EXP-8EF3C9256DD25145`, `HG-EXP-A6B26276FE6835EA`, `HG-EXP-E58D37E46E7024FF`

## `HG-EXP-AA7AC298C89EBE4D` - Describe each substantive part of a multi-part change

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Concrete advisory request to revise documentation for the matching multi-part change; no implementation change or mandatory list format is implied.`.
- Judgment: When review establishes that a patch contains multiple substantive edits but its commit body mentions only one, revise the body to cover the omitted edits and relevant observed context; use a list only when it improves clarity.
- Reviewer intent: Revise the commit body to record the observed platform context and both substantive edits identified in review.
- Desired quality: A commit body that covers the material changes and relevant observed context established by the review evidence.
- Rationale: The visible commit body contains one terse change statement, while the reviewer proposes an observed platform context and two distinct edits. The author reports revising the message, but neither the resulting body nor an implementation diff is supplied. The evidence therefore supports a documentation-completeness lesson, not implementation, IR, portability-causation, or vectorizer-scope claims.
- Scope: Commit-message review for a patch whose visible body describes one change while review evidence identifies at least one additional substantive edit or relevant observed context. This record establishes no implementation-path or IR applicability.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `VECTOR_MODE_P`, `mode_for_vector`
- Applies by change_kinds: `commit_message`
- Checks:
  - Compare the complete diff with the commit body and identify independently meaningful behavioral edits that the body omits.
  - Include problem or platform context only when it is established by the patch or review evidence.
  - Check that each substantive edit is described accurately without inferring implementation semantics absent from the diff.
  - Use bullets or numbering only when they make multiple edits easier to distinguish, and inspect the revised message before recording resolution.
- Counterexamples:
  - Several mechanical hunks that implement one inseparable semantic change can be covered by one concise description.
  - A genuinely single-change patch does not need a synthetic multi-item list.
  - Do not add a platform or causal claim merely because it would make the narrative more detailed.
- Taste dimensions: `history_completeness`, `review_scope_visibility`
- Source intents: `hgcc:60895:3b315380_21ea7af6`
- Related cards: `HG-EXP-6026D9A625A3C581`, `HG-EXP-6920B00F7A858F7E`, `HG-EXP-9202EE51EE364017`, `HG-EXP-E45D99888E604A3C`

## `HG-EXP-B07DE0DAD6CB516B` - Review the revision rebased to the required baseline

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required correction when the review identifies a conflict with an explicitly required integration baseline.`.
- Judgment: When review identifies conflicts with an explicitly required baseline, require the patch set to be rebased to that baseline and the conflicts resolved before completing integration review.
- Reviewer intent: Ensure the reviewed patch set is the revision that can be integrated into an explicitly required target baseline after its conflicts are resolved.
- Desired quality: An integration-ready revision whose relationship to the named baseline and conflict resolution can be reviewed directly.
- Rationale: A revision based on different history does not demonstrate that the change applies to the required baseline. The source supports the conditional rebase-and-resolve request and its acknowledged completion, while the cited current-source search cannot verify repository ancestry or mergeability.
- Scope: Patch-set-level integration review when an explicitly named target baseline exposes conflicts. It does not establish a general requirement to rebase every revision.
- Applies by paths: `/PATCHSET_LEVEL`, `plugin/**/*`
- Applies by languages: `none`
- Applies by ir: `NONE`
- Applies by keywords: `rebase`, `conflict`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the target baseline named in the review record and inspect the reviewed revision's ancestry or application against that baseline.
  - Confirm that the revision under review applies without unresolved conflicts to the named baseline.
  - If rebasing changes the patch, inspect the resulting revision and conflict-resolution diff rather than treating an acknowledgment alone as evidence of the resulting code.
- Counterexamples:
  - The reviewed revision is already based on the explicitly required baseline and applies without conflicts.
  - The review record names no target baseline and reports no conflict; this lesson does not independently justify refreshing the revision's history.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59381:7a23e184_77815e4d`
- Related cards: `HG-EXP-497E1B9E2E62F1F0`, `HG-EXP-B929D986F713C793`, `HG-EXP-D41027DE7A2C5D01`

## `HG-EXP-B45BA3895F12023E` - Verify backport metadata before enforcing its spelling

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Review question and tentative metadata guidance; do not enforce a spelling until current convention evidence establishes it.`.
- Judgment: Before requesting a particular backport tag, verify the repository's current accepted spelling; regardless of tag syntax, require the message itself to retain the origin and rationale.
- Reviewer intent: Keep imported changes discoverable through project-recognized metadata without turning an unverified tag suggestion into policy.
- Desired quality: Backport metadata that follows a current repository convention and complements, rather than replaces, substantive provenance.
- Rationale: A standardized tag can improve retrieval, but an invented or obsolete spelling creates inconsistency and cannot substitute for meaningful provenance. No authoritative evidence in this comparison set defines a current backport tag, and the frozen source search is not evidence of submission convention.
- Scope: Commit-message review where a patch imports existing work and a reviewer is considering a project-specific backport tag.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `backport`, `Backport`
- Applies by change_kinds: `commit_message`
- Checks:
  - Search current submission conventions and accepted backport commits for a consistently recognized metadata token.
  - Confirm that the proposed tag has the same semantics as the imported relationship being documented.
  - If no current convention can be established, request explicit provenance without blocking on a guessed tag spelling.
  - Verify that a valid tag does not replace the message's origin identifiers or explanation.
- Counterexamples:
  - An original change with no imported provenance does not need backport metadata.
  - A repository with no established tag convention should not reject an otherwise complete provenance record for failing to use an invented spelling.
- Taste dimensions: `auditable_history`, `convention_evidence`
- Source intents: `hgcc:63698:75d7b229_4157d5d0`
- Related cards: `HG-EXP-31186F94D5780DB7`, `HG-EXP-6ED9D09DF1D19EFB`, `HG-EXP-8B46B7A368DC869F`, `HG-EXP-F5946F3F0661352A`

## `HG-EXP-B929D986F713C793` - Keep conclusions from a scoped review note within its boundary

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `An interpretive constraint on claims attributed to the scoped note; it creates no technical approval, rejection, or mandatory routing decision for other portions of the patch.`.
- Judgment: When a review note expressly covers only a named technical area, limit conclusions attributed to that note accordingly and inspect separate review evidence before characterizing coverage of the rest of the change.
- Reviewer intent: Make an expressly partial review recognizable as partial without erasing separate review activity or treating the note as a whole-change judgment.
- Desired quality: Review summaries that distinguish the coverage of one scoped note from the coverage established by other comments or review events.
- Rationale: A scoped note establishes the reach of that note, not the absence of other review. Separate inline threads may cover additional concerns, while thread resolution and patch size establish neither whole-change approval nor a wholly unreviewed remainder.
- Scope: Patch-set-level scope notes accompanying large new tree-SSA transformation changes, especially when the same review record contains separate technical threads.
- Applies by paths: `/PATCHSET_LEVEL`, `gcc/tree-ssa-*.cc`
- Applies by languages: `none`
- Applies by ir: `NONE`
- Applies by keywords: `legality`
- Applies by change_kinds: `implementation`, `new_file`
- Checks:
  - Read the patch-set-level note and identify the technical area it expressly says was examined.
  - Keep every conclusion attributed to that note within the named area and distinguish it from conclusions supported by separate threads.
  - Inspect related review roots and later comments before stating that another area was reviewed, unreviewed, approved, or rejected.
  - Do not treat resolution of the scope note as technical approval of the whole patch.
- Counterexamples:
  - Patch size is the only indication of limited attention; without an explicit boundary or other coverage evidence, size alone does not establish a partial review.
  - Separate review threads cover additional concerns, so describing all material outside the scoped note as unreviewed would contradict the record.
  - The reviewer expressly documents examination of all material areas, so labeling the review partial would be inaccurate.
- Taste dimensions: `review_scope_precision`, `evidence_traceability`
- Source intents: `hgcc:59832:bb7e2611_23a71e91`
- Related cards: `HG-EXP-B07DE0DAD6CB516B`, `HG-EXP-D48A71D5EED4A1BA`

## `HG-EXP-BDCE178D4E45C8A2` - Record dependent review stages when delivery has a fixed window

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `change_specific_process_direction`.
- Judgment: When a patch has dependent review stages and a fixed submission window, record the stage order, submission target, and deadline in patch-level review metadata.
- Reviewer intent: Reduce coordination gaps by making a patch's required review sequence and submission window explicit.
- Desired quality: Predictable, auditable delivery of a patch with dependent review stages.
- Rationale: An explicit sequence prevents later review steps from being assumed complete and makes a time-bound submission plan visible. The historical process note was resolved without a reply, so the evidence does not show that the schedule was followed. The current API-search miss says nothing about delivery, and the authoritative material does not establish this sequence as a general project workflow.
- Scope: The same patch shape in which a loop-legality enhancement has multiple dependent review stages and a time-bound submission plan.
- Applies by paths: `gcc/tree-loop-*.cc`, `/PATCHSET_LEVEL`
- Applies by languages: `c++`, `none`
- Applies by ir: `NONE`
- Applies by keywords: `deadline`, `submission`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect patch-level metadata for an ordered list of dependent review stages, a submission target, and a concrete deadline.
  - Compare the current thread status with each stated stage and identify any prerequisite that remains unresolved.
  - Revalidate or update the plan when a new revision or missed deadline makes the recorded sequence stale.
- Counterexamples:
  - A small patch with no dependent reviewers or delivery window does not need a staged schedule.
  - A linked authoritative tracker can carry the schedule when the patch metadata clearly points to it and remains synchronized.
  - An expired historical deadline should be updated rather than enforced mechanically.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:63074:06dede10_228daa9f`
- Related cards: `HG-EXP-91641639795A5EC3`, `HG-EXP-9ABA39FC4BC4E394`, `HG-EXP-C5F9F4948A5D65B7`, `HG-EXP-D3030A108CD26B30`, `HG-EXP-FFEC38F9E37017A6`

## `HG-EXP-C247DF7692156A35` - Describe material diagnostic-output changes in the commit message

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Documentation recommendation; request an amendment when a material output change is demonstrated, but do not claim that the historical amendment was verified.`.
- Judgment: When a patch materially adds, removes, or changes dump, log, or diagnostic output, account for that behavior in the commit message as well as describing the primary implementation change.
- Reviewer intent: Make changes to emitted logging or diagnostic behavior visible in the permanent change narrative instead of hiding them behind the primary transformation.
- Desired quality: A complete, traceable commit description that identifies every material change in externally observable or developer-facing output.
- Rationale: Output changes affect how a pass is inspected and can matter during test analysis and regression diagnosis, so omitting them can misstate the patch scope. The recorded acknowledgement does not include the amended text, and the frozen current-source search returned only a no-exact-hit limitation; neither verifies completion nor establishes a current upstream mandate. The available dump reference establishes only that dump output is mode-controlled behavior.
- Scope: Commit-message review for compiler patches that materially change dump, log, or diagnostic behavior in addition to implementation logic. This does not extend to unchanged output or uncommitted development instrumentation, and no current source site was verified.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `DIAGNOSTICS`
- Applies by keywords: `dump_file`, `dump_printf`
- Applies by change_kinds: `commit_message`, `implementation`
- Checks:
  - Search added and deleted implementation lines for output calls and changed message literals, then map each material output change to a sentence in the commit body.
  - Compare supported output modes before and after the patch and identify whether content, enablement, destination, or severity changes.
  - Re-read the final commit message beside the complete diff and verify that it distinguishes the output change from the primary transformation.
- Counterexamples:
  - A refactor that leaves emitted output unchanged does not need a new logging discussion.
  - Temporary local debugging that is absent from the submitted diff is not part of the permanent change narrative.
- Taste dimensions: `diagnostic_precision`
- Source intents: `hgcc:61074:f0e4da5c_dd6b6db7`
- Related cards: `HG-EXP-C63141FE99C79062`, `HG-EXP-D6F37742BF87BDD1`, `HG-EXP-E4F4990E4B216EC6`, `HG-EXP-E56D5FBB44832FF8`

## `HG-EXP-C5F9F4948A5D65B7` - Make specialist review coverage and sequencing explicit

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory, time-sensitive coordination plan rather than a technical correctness gate.`.
- Judgment: For a deadline-driven patch spanning distinct technical areas, record who covers each area, which reviews depend on others, and the intended submission target.
- Reviewer intent: Make responsibility, dependencies, and timing visible so a broad patch receives appropriate expertise before its target submission.
- Desired quality: Complete, nonduplicative specialist coverage with a review sequence that reflects real dependencies.
- Rationale: An explicit coverage matrix reduces gaps and duplicated effort while exposing schedule risk. The historical outcome does not show that the proposed plan occurred, and the supplied verification establishes no general requirement for a particular review order, so this remains a narrow coordination lesson.
- Scope: Deadline-driven, multi-file compiler feature patches whose touched areas require different specialist reviewers.
- Applies by paths: `/PATCHSET_LEVEL`, `/COMMIT_MSG`, `gcc/**/*`
- Applies by languages: `none`, `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `reviewer`, `deadline`, `submission`
- Applies by change_kinds: `commit_message`, `implementation`, `interface`, `test`
- Checks:
  - Enumerate the touched subsystems and map each to a named reviewer or unresolved coverage gap.
  - Draw the dependency order between reviews and remove sequencing constraints that do not have a technical or scheduling reason.
  - Record the target date and check whether unresolved specialist feedback is visible before submission.
- Counterexamples:
  - A small single-area patch has an obvious reviewer and no material schedule constraint.
  - Independent areas can be reviewed in parallel; imposing a serial order would only delay feedback.
- Taste dimensions: `ownership_clarity`, `focused_patches`
- Source intents: `hgcc:62809:0b3dc3cf_f36bed6b`
- Related cards: `HG-EXP-025EE33122B68A40`, `HG-EXP-2C4D0233DCF9291B`, `HG-EXP-91641639795A5EC3`, `HG-EXP-9ABA39FC4BC4E394`, `HG-EXP-BDCE178D4E45C8A2`, `HG-EXP-D48A71D5EED4A1BA`

## `HG-EXP-C85F10C25A386FC5` - Remove Incidental Whitespace Churn from Functional Patches

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Minor nit; request removal only when a hunk is demonstrably unrelated and provides no required local-formatting or structural-clarity benefit.`.
- Judgment: Treat whitespace-only modifications to untouched neighboring code as a review smell in a functional GCC C++ patch; remove them unless they are required by the touched structure or local convention, and separate deliberate cleanup when it would obscure the semantic change.
- Reviewer intent: Keep substantive compiler patches easy to review and trace by excluding whitespace-only changes that do not serve the intended edit.
- Desired quality: A focused, low-noise diff whose hunks contribute to the functional change, necessary local formatting, or structural clarity.
- Rationale: Incidental whitespace churn consumes review attention, obscures behavior, adds blame history, expands merge-conflict surface, and makes accidental token changes harder to spot. The available source evidence does not establish a universal initializer layout or repository-wide ban on whitespace changes, so the enforceable common boundary is unrelated churn in GCC C++ implementation diffs.
- Scope: Whitespace-only changes adjacent to substantive edits in GCC C++ tree-pass and x86 pass-metadata implementation sources.
- Applies by paths: `gcc/config/i386/*.cc`, `gcc/config/i386/i386-features.cc`, `gcc/tree-*.cc`, `gcc/tree-iv-reduce.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `pass_data`, `whitespace`, `whitespace-only`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare the normal diff with \`git diff -w\` and identify hunks whose only effect is blank lines, indentation, or other whitespace.
  - Run \`git diff --check\` to identify whitespace errors independently of patch-scope review.
  - For each whitespace-only hunk, identify the edited construct, documented formatting rule, or structural clarity purpose that requires it; remove the hunk when none exists.
  - For pass-metadata or initializer edits, compare the base and patched hunk token by token and identify unchanged fields whose formatting alone moved.
  - Restore unrelated formatting-only changes or move a deliberate cleanup into a separately reviewable change when mixing it would obscure functional review.
  - Regenerate the patch and inspect it both normally and with whitespace ignored, confirming that every remaining hunk serves the stated change and that no semantic token was lost.
  - Remove a suspected unrelated hunk and confirm that the intended functional change remains complete.
- Counterexamples:
  - Reformatting lines already being materially edited to satisfy a demonstrated surrounding convention is not unrelated churn.
  - A blank line that separates newly created logical phases and materially improves readability may serve the touched structure.
  - An explicitly scoped formatting-only or whitespace-cleanup patch should be reviewed as such rather than treated as accidental noise.
  - Indentation must change when a semantic edit changes nesting or moves the affected construct.
  - Whitespace in generated files should be addressed through the generator rather than edited or discarded mechanically.
- Taste dimensions: `focused_patches`, `local_consistency`
- Source intents: `hgcc:61226:696b1335_9bb1f21b`, `hgcc:62082:5dcbfc86_d91997e8`, `hgcc:62809:818222f5_5e500bb9`
- Related cards: `HG-EXP-763032FA91E2FE96`, `HG-EXP-EBEB915D790C7E41`

## `HG-EXP-C9AD8997AFA5677F` - Terminate complete commit-body sentences

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor, non-blocking prose nit with no implication for code correctness.`.
- Judgment: A complete declarative sentence in explanatory commit-message body prose should end with a period.
- Reviewer intent: Distinguish explanatory prose from structural commit-message elements and correct incomplete sentence termination without imposing punctuation on fragments.
- Desired quality: Polished commit-message bodies with clear sentence and paragraph boundaries.
- Rationale: Missing terminal punctuation makes otherwise complete release-history prose look accidentally truncated. Patch-format evidence identifies the body as detailed explanatory text but does not mandate this punctuation rule, and the no-exact-hit record cannot demonstrate a current commit-message defect; the judgment remains a narrow polish preference.
- Scope: Complete declarative sentences in explanatory commit-message body paragraphs.
- Applies by paths: `/COMMIT_MSG`, `**/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `.`
- Applies by change_kinds: `commit_message`
- Checks:
  - Reconstruct wrapped body paragraphs after the subject and classify the changed text as prose, a list item, code, a trailer, or an intentional fragment.
  - For each complete declarative prose sentence, locate its semantic end across wrapped lines and verify that it ends with a period.
  - Check that punctuation is placed after any closing inline-code marker or reference belonging to the sentence.
  - Do not flag intermediate wrapped lines merely because the physical line lacks terminal punctuation.
- Counterexamples:
  - A commit subject, bullet label, code fragment, trailer, or deliberate sentence fragment does not require a period under this judgment.
  - A wrapped sentence continues on the next physical line, so punctuation is required only at the end of the reconstructed sentence.
- Taste dimensions: `commit_history_polish`, `grammatical_consistency`, `local_consistency`
- Source intents: `hgcc:62828:e53615fd_25919759`
- Related cards: `HG-EXP-82C68B3049C30A3E`, `HG-EXP-ACA22C259E7A163C`

## `HG-EXP-D15A856186E9E174` - Keep whole-change issue linkage scope-correct

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Informational workflow coordination only; do not block code approval or impose technical requirements absent explicit relationship metadata.`.
- Judgment: When review infrastructure records work-item links for an entire change, preserve those links at patch-set scope rather than attributing them to a code line. Describe only the association unless the review explicitly labels a stronger relationship such as a prerequisite or duplicate.
- Reviewer intent: Preserve review provenance at the scope where it applies while avoiding unsupported claims about the relationship between a change and referenced work items.
- Desired quality: Traceable, accurately scoped workflow metadata with no invented dependency semantics.
- Rationale: Patch-level linkage helps reviewers and maintainers find coordinating work without turning workflow metadata into an unsupported technical claim. The absence of a current code/API hit is expected for review metadata and proves neither the workflow convention nor the meaning of any link.
- Scope: Review-system metadata linking an entire change to work items. Current-source verification contains no code evidence and cannot establish the meaning of any referenced issue.
- Applies by paths: `/PATCHSET_LEVEL`
- Applies by languages: `text`
- Applies by ir: `NONE`
- Applies by keywords: `PATCHSET_LEVEL`
- Applies by change_kinds: `commit_message`
- Checks:
  - Inspect patch-set-level messages and confirm that each work-item reference applies to the whole change rather than a particular source line.
  - Record the relationship labels actually present in the review metadata; if it only supplies links, use association language and do not infer prerequisite, duplicate, or implementation-requirement status.
  - Check that technical findings remain attached to their relevant diff locations instead of being moved to patch-level metadata merely because they mention a work item.
  - If project policy also requires a commit-message reference, verify that independently rather than treating patch-set linkage as proof of that requirement.
- Counterexamples:
  - A work item explicitly labeled as a prerequisite may be recorded as a dependency; reducing an explicit relationship to a vague association would lose evidence.
  - A defect tied to one changed statement should remain an inline technical finding even if the same comment includes an issue reference.
  - An optional PR reference in a commit message can coexist with patch-set linkage and is not contradicted by this lesson.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59470:562facef_f48ce79b`
- Related cards: `HG-EXP-4057D41E494F138E`, `HG-EXP-6B75E334886DDB9C`

## `HG-EXP-D3030A108CD26B30` - Make urgent integration plans explicit

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Operational coordination directive for similarly evidenced urgent fixes, not a general merge deadline.`.
- Judgment: For a compiler fix with multiple reproducible checking-build failures, record review owners, dependencies, and a target landing window at patch level; do not infer a general deadline from one urgent case.
- Reviewer intent: Turn demonstrated checking-build urgency into explicit review ownership and a bounded landing plan.
- Desired quality: Timely, accountable integration grounded in reproducible failure evidence.
- Rationale: Failures across checking builds can warrant prompt handling, but urgency without owners, prerequisites, or a target date is not actionable. The historical resolution does not show that its plan was executed, and the frozen-source no-hit does not establish a current integration workflow.
- Scope: Patch-level planning for compiler implementation fixes with several reproducible checking-build failures.
- Applies by paths: `/PATCHSET_LEVEL`, `/COMMIT_MSG`, `gcc/*.cc`
- Applies by languages: `commit-message`, `c++`, `none`
- Applies by ir: `NONE`
- Applies by keywords: `bootstrap`
- Applies by change_kinds: `build`, `commit_message`, `implementation`
- Checks:
  - List each affected checking configuration with a reproducer or failure log and distinguish confirmed failures from suspected ones.
  - Record the required reviewers or owners, review dependencies, blocking prerequisites, and the intended landing window in patch-level metadata.
  - Before approval or submission, compare actual status with the plan and update stale urgency, ownership, or schedule claims.
- Counterexamples:
  - A single unverified failure report does not justify an expedited landing date.
  - A routine independent patch does not need an artificial reviewer sequence merely because another fix did.
  - One case-specific target date does not establish a standing deadline for unrelated patches.
- Taste dimensions: `review_coordination`, `explicit_invariants`
- Source intents: `hgcc:63443:a6ea1af7_49a694ee`
- Related cards: `HG-EXP-BDCE178D4E45C8A2`, `HG-EXP-E10A42E98CD0C07C`, `HG-EXP-FFEC38F9E37017A6`

## `HG-EXP-D41027DE7A2C5D01` - State release exclusions as change-specific scope decisions

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `change_specific_scope_direction`.
- Judgment: When a reviewed enhancement is deliberately unnecessary for a release, record that exclusion as a decision for the current change rather than leaving readers to infer its backport scope.
- Reviewer intent: Prevent reviewers and release maintainers from inferring an unintended backport or release-inclusion obligation.
- Desired quality: Explicit and controlled release scope for a particular legality enhancement.
- Rationale: Naming a non-target release prevents accidental inclusion expectations, but one release decision does not establish policy for other changes or versions. The historical note has no demonstrated delivery outcome, and the available current-source and authoritative evidence does not verify or generalize the release decision.
- Scope: The same loop-legality patch shape when review metadata explicitly excludes one release from the delivery plan.
- Applies by paths: `gcc/tree-loop-*.cc`, `/PATCHSET_LEVEL`
- Applies by languages: `c++`, `none`
- Applies by ir: `NONE`
- Applies by keywords: `release`, `backport`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect patch-level and commit metadata for an explicit target-release or non-target-release statement.
  - Compare branch, version, and backport labels with the recorded release boundary and flag contradictory metadata.
  - If no release decision has been made, request a decision rather than converting uncertainty into an exclusion.
  - Keep the wording change-specific unless a separately cited release policy establishes a broader rule.
- Counterexamples:
  - A documented project-wide backport policy need not be restated as a novel change-specific rule when the patch clearly falls under it.
  - A pending release decision should remain open rather than being recorded prematurely as an exclusion.
  - A later release with different legality requirements must be evaluated independently.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:63074:06dede10_228daa9f`
- Related cards: `HG-EXP-10FF114D36B9D609`, `HG-EXP-A6B26276FE6835EA`, `HG-EXP-B07DE0DAD6CB516B`

## `HG-EXP-D6F37742BF87BDD1` - Clarify the Warning Type in a Generic Cleanup Message

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory documentation nit; request only a brief clarification and do not treat an exhaustive inventory or diagnostic count as mandatory.`.
- Judgment: When a warning-cleanup commit has only a generic subject and no explanatory body, ask for a brief description of the warning type addressed; qualify or omit any tentative claim about which type dominates unless the patch supports it.
- Reviewer intent: Make a generic warning-cleanup message specific enough to identify the kind of warning addressed without turning a tentative guess about the patch into fact.
- Desired quality: A brief, accurate commit description that names the relevant warning type at the level supported by the diff.
- Rationale: The supplied commit message contains a generic warning-fix subject and an empty body, while the reviewer floated one possible warning category. That supports asking for clarification and avoiding speculation, but not requiring an exhaustive category inventory, diagnostic counts, or a claim about the actual warning mix.
- Scope: Commit-message review for warning-cleanup patches whose generic subject is not accompanied by a body identifying the warning type.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `DIAGNOSTICS`
- Applies by keywords: `warning`, `warnings`, `unused-variable`
- Applies by change_kinds: `commit_message`
- Checks:
  - Read the subject and body; if they say only that warnings were fixed, inspect the changed warning sites, warning-option names, or compiler output available in the patch to identify a supported warning type.
  - Ask for a short body naming that supported type, or for neutral wording when the diff does not establish a single type.
  - If the message characterizes one type as the main or predominant cleanup, check whether the visible patch supports that characterization; otherwise ask to qualify or remove it without demanding exact counts.
- Counterexamples:
  - A subject or body that already identifies the warning type accurately needs no additional category list.
  - A cleanup spanning several warning types can use a neutral summary; this lesson does not require selecting a dominant type or enumerating every diagnostic.
- Taste dimensions: `diagnostic_precision`
- Source intents: `hgcc:61632:9396aa16_f7acdbca`
- Related cards: `HG-EXP-126F62F570236D74`, `HG-EXP-2D6BE2670F8F212F`, `HG-EXP-3ACA3919C7D32AB8`, `HG-EXP-8B437084118DD222`, `HG-EXP-C247DF7692156A35`, `HG-EXP-DDE3B21E4E45E82A`

## `HG-EXP-D7D84EB6165D7F76` - Consider rebasing before carrying a redundant release backport

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory and maintainer-contingent; never require a rebase without ancestry, compatibility, and ownership evidence.`.
- Judgment: Before carrying an isolated downstream backport, ask whether a final, frozen upstream release already contains the change and whether branch owners can safely rebase to that baseline.
- Reviewer intent: Surface branch-baseline consolidation as a maintainer decision when a completed upstream release already contains a proposed downstream fix.
- Desired quality: Traceable downstream ancestry with minimal redundant backport maintenance and no loss of downstream constraints.
- Rationale: A safe rebase can inherit both the fix and the completed release state while reducing downstream divergence, but upstream inclusion, release finality, downstream compatibility, and owner agreement are all required. The no-exact-hit evidence does not establish any branch ancestry or patch equivalence, so it supports only this review question, not a conclusion that rebasing is currently appropriate.
- Scope: Maintenance of downstream GCC release branches when a proposed standalone fix may already be present in a completed upstream release line.
- Applies by paths: `/COMMIT_MSG`, `**/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `backport`, `rebase`
- Applies by change_kinds: `commit_message`
- Checks:
  - Record the downstream base commit and proposed upstream release tip, then verify from release metadata that the upstream line is final and no longer moving.
  - Use ancestry and patch-equivalence evidence to prove that the desired change is already reachable from the proposed upstream baseline.
  - Inventory downstream-only commits, configuration differences, ABI constraints, and expected conflicts; document anything a rebase would drop or alter.
  - Obtain explicit agreement from the responsible branch owner before replacing the standalone backport with a rebase.
  - After a proposed rebase, verify that the fix is inherited through ancestry, the redundant patch is absent, and downstream-specific changes remain represented.
- Counterexamples:
  - The upstream branch is active or its final state has not been established, so rebasing would introduce an unstable baseline.
  - The downstream branch has incompatible toolchain, ABI, product, or release constraints that make the isolated backport safer than absorbing the full upstream release.
  - The responsible maintainer has not approved a history-changing rebase.
- Taste dimensions: `history_traceability`, `minimize_downstream_divergence`, `reuse_upstream_baselines`
- Source intents: `hgcc:62828:bfa71673_4a67fed8`
- Related cards: `HG-EXP-10FF114D36B9D609`, `HG-EXP-31186F94D5780DB7`, `HG-EXP-8EF3C9256DD25145`, `HG-EXP-A6B26276FE6835EA`

## `HG-EXP-D980527C802AD633` - Do not repeat the same component scope in a commit subject

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-severity convention nit, applied only after confirming the repository's established subject format.`.
- Judgment: When a commit subject already carries the repository's established structured scope tag, omit a free-form prefix that names the same scope unless the accepted format requires both.
- Reviewer intent: Preserve subject-line information density by detecting when two formatting layers communicate the same component scope.
- Desired quality: Concise, convention-aligned commit subjects whose scope markers add distinct information.
- Rationale: Duplicate scope markers consume limited subject space and make categorization noisier without improving meaning. The available patch-format evidence supports a compact component-led subject but does not establish a universal bracketed-tag convention, and the no-exact-hit record cannot validate current repository history; reviewers must confirm the local format before applying this taste.
- Scope: Commit subjects in repositories that combine a structured bracketed tag with a free-form component prefix.
- Applies by paths: `/COMMIT_MSG`, `**/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `[`, `]`
- Applies by change_kinds: `commit_message`
- Checks:
  - Split the subject into structured tags and the leading free-form prefix, normalize case and punctuation, and compare the represented component scopes.
  - Inspect the repository's accepted subject template or recent accepted history to verify which scope marker is canonical.
  - Request removal only when both markers identify the same layer and the retained marker preserves all scope information.
  - Recheck the resulting subject for a clear change description and compliance with the repository's subject-length convention.
- Counterexamples:
  - A structured tag identifies the testsuite while a textual prefix identifies a target backend; the two markers describe distinct layers.
  - An established submission or release tool requires both markers, so removing either would break the accepted format.
- Taste dimensions: `information_density`, `local_consistency`, `single_scope_categorization`
- Source intents: `hgcc:62828:224c43c5_530be8c5`
- Related cards: `HG-EXP-3ADEDC0F0A20C20E`, `HG-EXP-82C68B3049C30A3E`, `HG-EXP-E58D37E46E7024FF`

## `HG-EXP-DC2EE2287B3E8F94` - Describe material companion cost-model changes

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory documentation question; request an update when the diff demonstrates that an omitted companion change is material.`.
- Judgment: When a feature patch also changes a cost-model input or instruction handling in a way that can affect compiler decisions, check that the commit body names the companion semantic change and its rationale; purely mechanical details need not be enumerated.
- Reviewer intent: Keep patch history auditable by making a commit description cover material cost-affecting behavior beyond the headline feature.
- Desired quality: A complete, technically accurate commit narrative that explains substantive behavior and performance-model changes.
- Rationale: Omitting a decision-affecting companion change hides part of the patch's behavior and frustrates review, audit, and selective backporting. The frozen source does not establish the particular mechanism, so materiality must be proven from the current diff rather than inferred from historical wording.
- Scope: Commit-message edits for a feature patch that also changes instruction handling or a performance-cost input.
- Applies by paths: `/COMMIT_MSG`, `**/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `cost`
- Applies by change_kinds: `commit_message`
- Checks:
  - Inventory diff hunks that alter compiler decisions, instruction interpretation, or performance-cost inputs, including changes outside the headline feature's main code path.
  - Map each substantive behavior change to the commit body and identify any decision-affecting companion change that is omitted.
  - Ask whether removing the companion hunk would alter generated code, pass decisions, or the modeled cost; if not, treat it as a possible mechanical detail.
  - Validate any stated rationale against the code, tests, or performance evidence rather than adding speculative motivation.
  - Because current verification found no exact mechanism, inspect the patch diff before asserting any specific prefix or cost behavior.
- Counterexamples:
  - A rename, formatting edit, or mechanical refactor leaves behavior and cost calculations unchanged.
  - A low-level implementation detail is already implied by an accurately described semantic change and adds no useful history.
  - A speculative performance rationale lacks supporting code or measurements and should not be added as fact.
- Taste dimensions: `complete_migrations`, `evidence_for_cost_decisions`, `explicit_invariants`
- Source intents: `hgcc:60757:9d140203_6825479a`
- Related cards: `HG-EXP-2CF12BE356BE9B12`, `HG-EXP-442BF5C9F54FDE03`, `HG-EXP-4BB5507217D1F9B8`, `HG-EXP-A0D3EA802C21B0B1`, `HG-EXP-E45D99888E604A3C`, `HG-EXP-F4105F8ECE258DDE`

## `HG-EXP-DDE3B21E4E45E82A` - Make broad warning cleanups discoverable in history

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Nit-level advisory documentation improvement.`.
- Judgment: When a warning-cleanup commit covers multiple warning classes or non-obvious edits, its body should name concise categories or representative corrections so its scope can be understood without reconstructing the diff.
- Reviewer intent: Make a warning-cleanup commit understandable from its history by identifying concise categories or representative corrections when the summary alone does not reveal the work.
- Desired quality: A precise, searchable commit record whose detail is proportional to the breadth and obscurity of the warning cleanup.
- Rationale: A generic warning-fix statement provides little durable context for review or later maintenance. The frozen source/API search cannot validate commit-message wording, and the revised historical text is unavailable, so this card captures only the narrow traceability preference demonstrated by the review.
- Scope: Commit bodies accompanying multi-file or non-obvious warning cleanups in C and C++ compiler sources.
- Applies by paths: `/COMMIT_MSG`, `**/*.c`, `**/*.cc`, `**/*.h`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `warning`, `warnings`
- Applies by change_kinds: `commit_message`, `implementation`
- Checks:
  - Inventory the warning categories, named options, or recurring correction patterns in the diff and compare that inventory with the commit body.
  - Verify that a multi-category cleanup names each category or gives representative examples sufficient to distinguish its scope.
  - Search the commit text for stable warning options, affected components, or identifiers when those signals are present in the diff.
  - Confirm that the requested detail remains concise and does not enumerate every diagnostic instance or edited line.
- Counterexamples:
  - A singular change whose subject already names the exact warning option and correction does not need a redundant body listing the same fact.
  - A commit body that concisely groups many identical mechanical edits by one accurate category need not enumerate every affected file.
- Taste dimensions: `diagnostic_precision`
- Source intents: `hgcc:61294:830db2f0_d38d5781`
- Related cards: `HG-EXP-126F62F570236D74`, `HG-EXP-2D6BE2670F8F212F`, `HG-EXP-3ACA3919C7D32AB8`, `HG-EXP-8B437084118DD222`, `HG-EXP-D6F37742BF87BDD1`

## `HG-EXP-E10A42E98CD0C07C` - Put testcase build-mode boundaries in the message body

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory, explicitly nit-level clarification of the detailed commit description; acknowledgment does not prove the revised wording.`.
- Judgment: When review evidence identifies a testcase-specific build-mode boundary, state that boundary in the detailed commit-message description even if the subject already names the mode.
- Reviewer intent: Make the detailed commit description state the testcase-specific bootstrap boundary even when the subject already names the build mode.
- Desired quality: A commit-message body that explicitly records the configuration boundary needed to understand the reported testcase failure.
- Rationale: The supplied subject identifies a debug build, while the body describes a later-stage bootstrap error without tying the testcase to that mode. The review asks for that relationship to be explicit in the body. The revised text and independent reproduction evidence are absent, so the lesson establishes no broader configuration boundary.
- Scope: Commit-message bodies for testcase-related bootstrap failures where the subject names a build mode but the detailed description does not connect that mode to the testcase trigger.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `CONFIGURE`
- Applies by keywords: `bootstrap`, `debug`
- Applies by change_kinds: `commit_message`
- Checks:
  - Review the subject and body separately; do not treat a mode named only in the subject as proof that the detailed testcase description is explicit.
  - Inspect the available change and review evidence to determine whether the boundary applies to the testcase, bootstrap stage, or overall build, and request only the supported relationship.
  - Check that the revised body explicitly connects the testcase trigger to the identified mode instead of inferring the update from an acknowledgment.
  - Avoid exclusivity wording when the evidence shows only that the failure was observed in one mode rather than limited to it.
- Counterexamples:
  - The body already ties the testcase failure explicitly to the relevant bootstrap mode, so another qualifier adds no information.
  - The failure was merely observed in one mode and the evidence does not establish a mode-specific boundary; do not add an exclusive claim.
  - The configuration qualifier applies to the overall build but not specifically to the testcase; do not recast it as a testcase-only trigger.
- Taste dimensions: `change_history_clarity`, `scope_precision`
- Source intents: `hgcc:60741:687c91d3_2a6e9099`
- Related cards: `HG-EXP-4353D19B0CB1298A`, `HG-EXP-D3030A108CD26B30`

## `HG-EXP-E16A42B5FA18A22C` - Describe Substantial New Passes at Decision Level

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory documentation recommendation, strengthened when the terse message prevents reviewers from identifying the patch's principal behavior.`.
- Judgment: A commit introducing a substantial, multi-faceted compiler pass should name the pass and summarize its purpose, major analyses, and principal decisions at a level sufficient to distinguish it from existing passes.
- Reviewer intent: Make the commit record identify a substantial new pass, its purpose, and its principal analysis and decision behavior without cataloguing implementation trivia.
- Desired quality: An accurate commit message that supports immediate review, later discovery, and code archaeology.
- Rationale: A terse summary makes the intended boundary of a large pass hard to review and obscures the origin of important behavior later. Verification found no exact upstream API hit and did not examine a resulting commit message; the available sources establish pass structure but do not validate any particular wording, so this is a narrow documentation taste.
- Scope: Commit messages accompanying the introduction of a substantial IPA pass with several analysis or transformation responsibilities.
- Applies by paths: `/COMMIT_MSG`, `plugin/hcc1/ipa_ifcombine.cc`, `**/ipa*.cc`
- Applies by languages: `c++`, `commit-message`
- Applies by ir: `IPA`
- Applies by keywords: `IPA_PASS`, `pass_data`
- Applies by change_kinds: `commit_message`, `new_file`
- Checks:
  - Derive a short checklist of externally meaningful analyses and decisions from the new pass implementation, tests, and registration, excluding helper-level details.
  - Compare /COMMIT_MSG with that checklist and verify that it identifies the pass, states its optimization purpose, and covers each principal behavior.
  - Check whether the message distinguishes the new pass from similarly named or pre-existing passes without relying on readers to inspect the implementation.
  - Trace every behavioral claim in the message to changed code or tests and remove speculative or exhaustive implementation detail.
- Counterexamples:
  - A small mechanical change to an established pass does not need a complete pass overview.
  - A self-explanatory one-purpose pass need not list every helper, data structure, or internal phase.
  - A detailed body is not a substitute for an accurate subject that identifies the affected component.
- Taste dimensions: `focused_patches`, `explicit_invariants`
- Source intents: `hgcc:60493:cd901894_7aa04af8`
- Related cards: `HG-EXP-2EE2E8C296834F70`, `HG-EXP-4EF25B857B085F2C`, `HG-EXP-85A528319FB9D88C`

## `HG-EXP-E45D99888E604A3C` - Make multi-stage optimization commit messages self-contained

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: When a compiler optimization relaxes an analysis constraint and coordinates multiple rewrites, its commit message should identify the former limitation, enabling mode, affected transformations, and motivating case.
- Reviewer intent: Require a substantive optimization commit message to expose the analysis boundary being relaxed, its gate, the coordinated transformations, and the motivating benefit.
- Desired quality: A technically precise change history from which reviewers and future maintainers can reconstruct the feature boundary and purpose without reverse-engineering the entire diff.
- Rationale: A multi-stage transformation is difficult to review or trace when its history omits why it was previously blocked, when it runs, or which operations must change together. Current patch guidance supports detailed explanations, but the frozen upstream search found no exact feature API; this card therefore does not claim that current upstream implements the historical feature or requires this exact narrative for simpler changes.
- Scope: Commit-message review for substantive SSA-oriented optimization changes with a relaxed eligibility rule and multiple coordinated rewrites; trivial or unrelated changes are excluded.
- Applies by paths: `/COMMIT_MSG`, `plugin/**/*.cc`
- Applies by languages: `commit-message`
- Applies by ir: `SSA`
- Applies by keywords: `STRUCT_SPLIT`
- Applies by change_kinds: `commit_message`
- Checks:
  - Cross-check the commit message against the diff and identify an explicit account of the prior escape-analysis restriction, the optimization-mode gate, the return rewrite, the corresponding call rewrite, and the motivating performance case.
  - Verify that each behavior claimed in the message is implemented by the patch and that every coordinated transformation visible in the patch is represented in the message.
  - Check that the mode token is explained as a decision boundary rather than merely named, and flag unsupported performance claims or omitted constraints.
- Counterexamples:
  - A localized mechanical change with no relaxed analysis boundary or coordinated rewrites does not need this multi-part narrative.
  - A commit message should not speculate about transformations or benefits that the diff and available evidence do not establish.
- Taste dimensions: `explicit_invariants`, `evidence_for_cost_decisions`, `focused_patches`
- Source intents: `hgcc:61074:5f31df17_08f97c0e`
- Related cards: `HG-EXP-191E6F7243C1A47A`, `HG-EXP-442BF5C9F54FDE03`, `HG-EXP-4EF25B857B085F2C`, `HG-EXP-507990C5285C4C37`, `HG-EXP-6026D9A625A3C581`, `HG-EXP-6920B00F7A858F7E`, `HG-EXP-A0D3EA802C21B0B1`, `HG-EXP-A7467FA6349819AC`, `HG-EXP-AA7AC298C89EBE4D`, `HG-EXP-DC2EE2287B3E8F94`

## `HG-EXP-E58D37E46E7024FF` - Use established subject metadata to expose imported provenance

- Lifecycle: `active`; kind: `taste`; generality: `cross_cutting`; enforcement: `Advisory local-consistency check, historically low severity; request a prefix change only after verifying the repository convention.`.
- Judgment: When a repository has an established subject prefix for backports, use it for changes imported or adapted from upstream; do not infer that the prefix guarantees a byte-for-byte or behaviorally complete port.
- Reviewer intent: Make upstream-derived work discoverable through the repository's established subject classification rather than forcing provenance reconstruction from the body.
- Desired quality: Locally consistent commit metadata that distinguishes imported work from independently developed fixes.
- Rationale: Dedicated classification can support history searches, release tooling, and provenance review, but prefix syntax is repository-specific. The generic GCC patch-format evidence describes component-style subjects and does not establish a bracketed backport prefix, while the no-exact-hit record is only a current-source limitation. This judgment therefore applies only after local documentation, accepted history, or tooling verifies the convention.
- Scope: Commit subjects for upstream-derived changes in repositories whose established workflow distinguishes backports with dedicated subject metadata.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `[backport]`, `[fix]`, `upstream`
- Applies by change_kinds: `commit_message`
- Checks:
  - Inspect repository documentation, accepted commit history, and subject-parsing tooling to establish the exact provenance prefix and spelling.
  - Verify from the patch body and source comparison that the work is imported or adapted from upstream rather than independently developed.
  - Compare the proposed subject with the established classification and request the dedicated prefix only when the convention is demonstrated.
  - Review the body separately for completeness or divergence; do not treat the subject prefix as evidence of exact parity.
- Counterexamples:
  - The change was independently developed locally even though a similar upstream fix exists.
  - The repository uses component-style subjects or another provenance mechanism and has no dedicated backport prefix.
  - The chosen prefix is correct for provenance, but the body still needs to disclose a material partial port.
- Taste dimensions: `local_consistency`, `provenance_clarity`
- Source intents: `hgcc:62767:9dd5467b_0f95dc86`
- Related cards: `HG-EXP-3ADEDC0F0A20C20E`, `HG-EXP-4E361E7D091EFFBE`, `HG-EXP-82C68B3049C30A3E`, `HG-EXP-A6B26276FE6835EA`, `HG-EXP-A748977638D2C18E`, `HG-EXP-D980527C802AD633`

## `HG-EXP-EB08C96B59B8B69D` - Verify the active commit-subject gate

- Lifecycle: `active`; kind: `review_question`; generality: `cross_cutting`; enforcement: `Blocking only when the current gate rule is identified and violated; otherwise a non-blocking request for policy evidence.`.
- Judgment: Before treating a commit subject as noncompliant, identify the active repository rule and compare the proposed subject with that rule; a historical rejection alone does not establish current syntax.
- Reviewer intent: Prevent submission failures and unsupported policy findings by checking commit subjects against the repository's current gate.
- Desired quality: A policy-compliant commit subject whose accepted form is grounded in a current, cited rule.
- Rationale: The historical request treated gate compliance as mandatory but omitted the exact rule, while frozen-source verification found no exact current match. Verifying current policy preserves the enforcement strength without turning historical wording into authority.
- Scope: Commit-subject review at a repository submission boundary; this covers proof of the active subject rule, not commit-body completeness or technical justification.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `subject`
- Applies by change_kinds: `commit_message`
- Checks:
  - Locate the current gate configuration or submission documentation and record the exact subject constraint it defines.
  - Apply each documented constraint to the first commit-message line, including any required prefix, length, or form.
  - If no current rule can be located, downgrade the finding to an inquiry and do not infer a required syntax from historical outcomes.
- Counterexamples:
  - A subject differs from a historical example but satisfies the currently documented gate.
  - A local draft that is not being submitted through the gated workflow does not establish a gate-compliance failure.
- Taste dimensions: `evidence_before_enforcement`, `policy_compliance`
- Source intents: `hgcc:60130:46e7100a_5701830b`
- Related cards: `HG-EXP-5B0A9AFD22EF18B9`, `HG-EXP-9768FB54594F03D0`

## `HG-EXP-EBEB915D790C7E41` - Investigate unrelated comment mutations in focused fixes

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory nit; remove or correct the text only after confirming that the mutation is accidental or unrelated.`.
- Judgment: An unexplained comment mutation unrelated to a focused implementation change is patch-scope noise until shown intentional; restore it or make the deliberate documentation correction clear.
- Reviewer intent: Keep focused implementation patches free of accidental documentation damage and unexplained unrelated edits.
- Desired quality: A reviewable diff in which comment changes are intentional, accurate, and connected to the patch's functional purpose.
- Rationale: Accidental text edits add review noise, can conceal meaningful changes, and may leave existing explanations less comprehensible. The frozen upstream lookup found no exact hit and the resulting correction is unavailable, so this card identifies a review smell rather than asserting that any current comment is corrupted.
- Scope: Focused plugin implementation diffs that also mutate an unrelated pre-existing comment without an evident functional connection.
- Applies by paths: `plugin/hcc1/*.cc`, `plugin/hcc1/ipa-free-lang-data.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `comment`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Inspect every comment-only change in the implementation diff and determine whether it describes behavior changed by the patch.
  - Compare the old and new wording in surrounding context and verify that the new text is grammatical, comprehensible, and technically accurate.
  - Inspect nearby history or repeated replacements when needed to determine whether the mutation came from an accidental mechanical edit.
  - Restore accidental changes; for an intentional correction, keep the corrected wording and make its connection to the patch reviewable.
  - Re-read the final diff with whitespace ignored and confirm that no unrelated comment mutation remains.
- Counterexamples:
  - A deliberate comment correction that accurately documents behavior changed by the same patch belongs in the diff.
  - A small standalone documentation fix may be appropriate when its purpose is explicit and it does not obscure the functional review.
- Taste dimensions: `focused_patches`
- Source intents: `hgcc:61656:2e2a51a7_b5e970e0`
- Related cards: `HG-EXP-05831747330B05AD`, `HG-EXP-763032FA91E2FE96`, `HG-EXP-C85F10C25A386FC5`

## `HG-EXP-F1A3E0055D038E85` - Keep dependency versions consistent across patch metadata

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required factual-consistency correction when the message names the changed dependency or version; not a request to record unrelated versions.`.
- Judgment: When a patch changes a companion-library requirement, its commit message should name that dependency unambiguously and report a version consistent with the manifest.
- Reviewer intent: Make a dependency-changing patch identify the companion library unambiguously and keep its stated version consistent with the changed manifest.
- Desired quality: Accurate, internally consistent change metadata from which integrators can identify the required dependency release.
- Rationale: An ambiguous library name or contradictory version can direct integrators to the wrong dependency and make the recorded rationale unreliable for later maintenance. Frozen upstream verification found no exact API or dependency hit, and the authoritative pages establish only general patch-message practice, so the judgment is confined to this patch shape.
- Scope: Patches that modify a companion-library constraint in a requirements manifest and describe that compatibility change in the commit message.
- Applies by paths: `/COMMIT_MSG`, `**/requirements.txt`, `build-script/requirements.txt`
- Applies by languages: `commit-message`, `text`
- Applies by ir: `NONE`
- Applies by keywords: `hml`, `HVML`
- Applies by change_kinds: `build`, `commit_message`
- Checks:
  - Extract each added or modified dependency name and version from the requirements-manifest diff.
  - Search the commit message for the changed dependency and compare its stated name and version exactly with the manifest.
  - If product and package names differ, verify that the message explicitly maps the two names rather than relying on an ambiguous generic description.
  - Check that an acknowledged correction is visible in the actual patch-set commit message rather than relying on the review reply alone.
- Counterexamples:
  - An incidental tool version that the patch neither changes nor requires need not be listed in the commit message.
  - A product release and package constraint may legitimately have different versions when the message explicitly identifies both and explains their relationship.
- Taste dimensions: `complete_migrations`, `focused_patches`, `local_consistency`
- Source intents: `hgcc:62027:112b0c51_6a3cc0f1`
- Related cards: `HG-EXP-191E6F7243C1A47A`, `HG-EXP-2CF12BE356BE9B12`, `HG-EXP-CC60C941782A6755`

## `HG-EXP-F4105F8ECE258DDE` - Explain why and what in substantial backend rewrites

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required clarification or commit-message revision when the diff materially replaces a model; advisory for small mechanical edits.`.
- Judgment: For a substantial target cost or scheduling-model rewrite, the commit body should state the design motivation, the prior assumptions being replaced, and the material modeling changes; a file list or terse summary is insufficient.
- Reviewer intent: Leave a self-contained record of the design motivation, replaced assumptions, and material changes in a substantial target model rewrite.
- Desired quality: A commit body from which reviewers and future maintainers can reconstruct the reason, ancestry, and scope of a consequential backend change.
- Rationale: Large model rewrites are difficult to assess or maintain when their design ancestry and behavioral scope are absent from the history. The current review checklist supports explicit scope and evidence, but the frozen-source search did not verify the specific historical model, so this remains a narrow lesson rather than a universal body template.
- Scope: The same patch shape as a substantial target cost-table or scheduler-model rewrite whose commit body is too terse to reveal design ancestry and material changes.
- Applies by paths: `/COMMIT_MSG`, `gcc/config/**/*.md`
- Applies by languages: `commit-message`, `text`
- Applies by ir: `TARGET`
- Applies by keywords: `cost`, `scheduler`
- Applies by change_kinds: `commit_message`, `implementation`
- Checks:
  - Compare the commit body with the diff and enumerate every material cost-table, attribute, pipeline, or scheduling-policy change that lacks a corresponding explanation.
  - Identify the prior model or assumptions being replaced and verify that the body states why they are unsuitable for the new target.
  - Ask a reviewer unfamiliar with the patch to map each material claim in the body to a changed part of the model; revise claims that cannot be mapped.
  - Treat small mechanical edits separately rather than demanding a design narrative disproportionate to their effect.
- Counterexamples:
  - A spelling correction in one scheduling comment does not require a history of the target model.
  - A mechanical rename that preserves all model behavior does not need a detailed account of replaced scheduling assumptions.
- Taste dimensions: `historical_traceability`, `self_contained_change_record`
- Source intents: `hgcc:60130:46e7100a_5701830b`
- Related cards: `HG-EXP-442BF5C9F54FDE03`, `HG-EXP-44CF9CF021F62D8B`, `HG-EXP-DC2EE2287B3E8F94`

## `HG-EXP-F5946F3F0661352A` - Disclose incidental pre-existing corrections

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Disclosure of the bundled correction is required for transparent review; whether to split it is separate advisory guidance.`.
- Judgment: If a functional patch also corrects a pre-existing mistake that is not required by the main fix, disclose that incidental correction in the commit message and distinguish it from the functional change.
- Reviewer intent: Keep the functional scope auditable by distinguishing opportunistic cleanup from changes required by the primary fix.
- Desired quality: A transparent commit record that identifies bundled pre-existing corrections and their relationship to the functional work.
- Rationale: Undisclosed cleanup obscures the minimal fix, complicates review and backporting, and makes later blame or diagnosis ambiguous. General convention evidence supports explicit patch scope and detailed commit explanations, but the frozen source search found no exact hit and cannot verify the historical typo or final message.
- Scope: Functional patches to existing x86 machine descriptions that also repair a pre-existing, independently understandable mistake.
- Applies by paths: `/COMMIT_MSG`, `gcc/config/i386/*.md`, `gcc/config/i386/chengdu.md`
- Applies by languages: `commit-message`, `none`
- Applies by ir: `NONE`
- Applies by keywords: `typo`, `cleanup`
- Applies by change_kinds: `commit_message`, `implementation`
- Checks:
  - Compare the patch with its parent revision and identify corrections to text or code that predate the functional change.
  - Classify each extra edit as required, mechanically entailed, or independent cleanup.
  - Verify that the commit message explicitly identifies every bundled independent correction and does not present it as necessary to the main fix.
  - Check the remainder of the diff for other incidental edits that would otherwise remain undisclosed.
  - If an edit is inseparable, record the coupling rather than mislabeling it as unrelated cleanup.
- Counterexamples:
  - The current patch introduced the mistake, so correcting it in the same patch is part of completing that patch rather than pre-existing cleanup.
  - The correction is necessary for the functional change to compile or behave correctly and is explained as part of that change.
  - A generated-file difference is mechanically entailed by an already documented source edit.
- Taste dimensions: `auditable_history`, `transparent_patch_scope`
- Source intents: `hgcc:63745:250bb711_8e1b1ba9`
- Related cards: `HG-EXP-05A7B1F2CF02337B`, `HG-EXP-31186F94D5780DB7`, `HG-EXP-44CF9CF021F62D8B`, `HG-EXP-A5D3C4DA3CE53B1B`, `HG-EXP-B45BA3895F12023E`

## `HG-EXP-F6C84EB702A30680` - Explain nontrivial repository integration in the commit body

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory low-severity nit; request useful context without blocking trivial self-explanatory patches.`.
- Judgment: When a patch changes nontrivial submodule or repository-integration behavior whose effects are not evident from the subject and diff shape, add a commit-message body explaining the changed integration, its operational effects, and its motivation.
- Reviewer intent: Make the operational scope and motivation of a non-obvious repository-integration change recoverable from its commit message.
- Desired quality: Reviewable and traceable history that records what integration behavior changes and why.
- Rationale: A subject can identify the topic without preserving build-layout, automation, or maintenance consequences, forcing later readers to reconstruct them from the patch. The frozen-source search produced only a no-exact-API record, which cannot verify a current GCC requirement.
- Scope: Nontrivial submodule and closely analogous repository-integration patches; not every small or self-explanatory commit.
- Applies by paths: `**/.gitmodules`, `/COMMIT_MSG`
- Applies by languages: `commit-message`, `text`
- Applies by ir: `NONE`
- Applies by keywords: `.gitmodules`
- Applies by change_kinds: `build`, `commit_message`
- Checks:
  - Inspect the text after the commit-message subject and confirm that it identifies the integration boundary, the operational change, and the reason for the change.
  - Compare the body with changed submodule and integration metadata; list any non-obvious build or automation consequence present in the diff but absent from the explanation.
  - Confirm that the request is proportional: identify at least one consequence that cannot be recovered reliably from a concise subject alone.
- Counterexamples:
  - A trivial metadata correction whose effect and motivation are completely evident from the subject and one-line diff does not need a verbose body.
  - A body that merely repeats the subject without explaining an operational consequence does not satisfy this judgment.
- Taste dimensions: `traceable_history`, `reviewability`, `proportional_documentation`
- Source intents: `hgcc:62872:f4a02946_6b5c119c`
- Related cards: `HG-EXP-1A428819AD0F8E79`, `HG-EXP-1AB0A0F7D59A05EB`, `HG-EXP-3718286581C0A509`, `HG-EXP-4A739EBA6907FF22`

## `HG-EXP-F9937601B8798C3F` - Re-review broad cleanup claims against the new diff

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Request for renewed review, not evidence that a particular remaining defect exists.`.
- Judgment: When a large compiler-pass revision claims to address broad interface and coding-convention feedback, perform a fresh diff review of the affected files before accepting the cleanup as complete.
- Reviewer intent: Require current evidence that a multi-file revision resolved broad interface and style feedback before treating the cleanup as complete.
- Desired quality: A reviewable compiler-pass revision whose claimed cleanup is verified consistently across all affected files.
- Rationale: A self-reported broad cleanup can miss analogous instances or introduce inconsistencies, so renewed review is evidence gathering rather than an assertion that a defect remains. The current-source search found no exact API hit and cannot validate any particular cleanup claim; the authoritative checklist instead supports reviewing the current diff and citing concrete current evidence.
- Scope: Patch-set-level review of a multi-file compiler-pass revision following acknowledged broad interface and coding-style feedback.
- Applies by paths: `/PATCHSET_LEVEL`, `hcc1/**`
- Applies by languages: `none`, `c++`
- Applies by ir: `NONE`
- Applies by keywords: `PatchSet`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Compare the revision with the feedback-bearing baseline and enumerate every touched file and previously identified category of concern.
  - Map each claimed fix to current diff evidence, then search the affected files for analogous interface uses and formatting patterns that the edit may have missed.
  - Review newly introduced or substantially rewritten code for fresh inconsistencies rather than checking only the original comment locations.
  - Record any remaining finding with a current path, location, and failure mode; if none remain, document which files and concern classes were rechecked.
- Counterexamples:
  - A narrow revision changes only one precisely identified occurrence whose correction can be verified directly.
  - An independent fresh review of the same revision already covers every affected file and feedback category with current evidence.
  - The resubmission was not prompted by broad interface or style problems.
- Taste dimensions: `review_completeness`, `evidence_before_acceptance`
- Source intents: `hgcc-plugin:63219:e40b3c8c_6bc960e4`

## `HG-EXP-FF24B65B46985653` - Ask whether repository moves need companion cleanup

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Use as a clarification question. Do not require a companion-change locator or landing-order proof, and do not block solely because those details are absent.`.
- Judgment: When a patch appears to be one side of moving plugin responsibility between repositories, ask whether separate work is expected to move the corresponding source and build integration out of the old repository.
- Reviewer intent: Surface whether a repository split also needs separate work to move the old plugin source and build integration.
- Desired quality: Reviewers can distinguish the current patch's scope from separately planned source, build, or pipeline migration work.
- Rationale: The supplied thread raised this coordination question and closed after a response said pipeline-related work would be submitted separately. It does not show the companion diff, completed removal, dependency metadata, landing order, or an unsafe intermediate repository state.
- Scope: Plugin repository-split patches where the reviewed change may cover only one side and the remaining source or build move may be assigned to separate work.
- Applies by paths: `/COMMIT_MSG`, `**/*plugin*`
- Applies by languages: `commit-message`, `none`
- Applies by ir: `NONE`
- Applies by keywords: `plugin`, `pipeline`
- Applies by change_kinds: `build`, `commit_message`, `delete_file`
- Checks:
  - Read the commit message and changed-file set to determine whether the patch is part of a repository-ownership move rather than a self-contained change.
  - For a matching move, identify whether the old plugin source and build or pipeline integration are handled in the current diff or described as separate work.
  - Ask whether any remaining source and build migration is covered by a companion effort, and record the answer without inventing a companion change or completion state.
  - If no companion diff is supplied, report the cleanup as unverified; do not infer a stable locator, landing order, duplicate active copies, or completed removal.
- Counterexamples:
  - The patch is not moving source or build responsibility between repositories.
  - The current diff itself removes the old source and build integration, so no separate cleanup is expected.
  - A mentioned pipeline follow-up is optional and unrelated to moving the old plugin source or build ownership.
- Taste dimensions: `complete_migrations`, `focused_patches`
- Source intents: `hgcc-plugin:62760:a355a69a_0f87e1d2`
- Related cards: `HG-EXP-0D3A0BDAA19A0719`, `HG-EXP-601B044F2E34E2DF`, `HG-EXP-A0D3EA802C21B0B1`

## `HG-EXP-FFEC38F9E37017A6` - Separate Landing Coordination from Technical Approval

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `advisory coordination request`.
- Judgment: When a patch has a proposed near-term landing window, direct the review request to the responsible reviewers and label the date as tentative until the required approval and validation are complete.
- Reviewer intent: Route a time-sensitive patch to the responsible reviewers while keeping a proposed landing date visibly conditional on review.
- Desired quality: Timely coordination without representing a schedule proposal as approval or project policy.
- Rationale: A visible request and proposed date help reviewers prioritize work, but neither proves technical acceptance. Current-source lookup cannot establish a patch-level coordination outcome, and the available authoritative material does not establish a general merge deadline.
- Scope: Patch-set-level coordination for a GCC loop implementation change with a proposed short-term landing window. The evidence does not show whether review occurred or whether the patch landed on the proposed date.
- Applies by paths: `/PATCHSET_LEVEL`, `gcc/*loop*.cc`
- Applies by languages: `none`, `c++`
- Applies by ir: `NONE`
- Applies by keywords: `review`, `Monday`
- Applies by change_kinds: `implementation`
- Checks:
  - Verify that the patch-level message identifies the responsible reviewer roles and states the landing window as proposed or conditional.
  - Check approval state independently from scheduling language; do not treat a resolved thread, named date, or absence of objections as technical approval.
  - Before landing, confirm that required review and validation gates are complete and update the shared schedule if the proposal changes.
- Counterexamples:
  - A release authority has imposed an explicit project deadline with its own approval process; that date is not merely the author's tentative proposal.
  - No landing window or coordination risk has been raised, so adding an arbitrary deadline would create unsupported pressure rather than useful visibility.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:63979:e9acfb2a_b030da0a`
- Related cards: `HG-EXP-BDCE178D4E45C8A2`, `HG-EXP-D3030A108CD26B30`
