# diagnostics_ux

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-0286B1A505E89269` - Make a diagnostic helper's output channel discoverable

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Low-severity clarification; request a rename or contract explanation, not a correctness block.`.
- Judgment: When a helper emits output exclusively through the pass-dump channel, make that role apparent in its name or contract. If it is debugger-facing or supports multiple channels, preserve a name that accurately expresses that broader behavior.
- Reviewer intent: Clarify whether a diagnostic helper serves pass dumps, debugger use, or another channel, and align its naming and contract with the answer.
- Desired quality: Diagnostic utilities whose names, gates, and output destinations consistently reveal how maintainers should invoke them.
- Rationale: A generic debug name can conceal dump gating and mislead callers about when output appears. Current-source examples establish normal dump_file gating patterns, but they neither contain the historical helper nor reveal its final accepted name, so the evidence supports a naming question rather than a mandatory project-wide convention.
- Scope: Compiler-pass helpers in IPA implementation files whose formatted output is controlled by the pass-dump infrastructure. The current matches verify that infrastructure, not the disposition of the historical helper.
- Applies by paths: `gcc/ipa-*.cc`, `gcc/ipa-branch-outline.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `IPA`
- Applies by keywords: `dump_file`, `dump_flags`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - Enumerate every output side effect and caller of the helper, recording whether output is always gated by dump_file or dump flags.
  - Run the pass once with its dump disabled and once with it enabled, and confirm that the observed channel matches the helper's stated role.
  - Compare the helper's name with nearby dump-producing and debugger-facing utilities in the same subsystem.
  - If the helper is renamed, search declarations and call sites to verify that the interface change is complete.
- Counterexamples:
  - A debugger-callable printer with an explicit debugger contract need not be renamed as a dump helper merely because one caller passes dump_file.
  - A helper that emits both user diagnostics and dump details should not be labeled as dump-only.
  - A computation helper that accepts an output stream incidentally is not necessarily a diagnostic helper.
- Taste dimensions: `diagnostic_precision`, `local_consistency`
- Source intents: `hgcc:59464:87c63155_fadb2bbb`
- Related cards: `HG-EXP-037F46453C65CDC9`, `HG-EXP-356D851BE53BDCA2`, `HG-EXP-605F63D95B45EF56`, `HG-EXP-BDE02B8BAFBBE4B5`, `HG-EXP-E56D5FBB44832FF8`, `HG-EXP-FB1EA112B3E5F870`

## `HG-EXP-037F46453C65CDC9` - Classify optimization outcomes at material decision points

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Substantive pass-wide completeness request rather than a line-level logging preference.`.
- Judgment: For a new optimization pass, make every material outcome observable in the appropriate category: successful transformations as optimization successes, expected legality or profitability rejections as misses, and genuinely anomalous conditions as warnings.
- Reviewer intent: Make a pass auditable by exposing what transformed, why expected opportunities were rejected, and which conditions were genuinely anomalous.
- Desired quality: Complete, actionable, and consistently classified optimization diagnostics.
- Rationale: Partial or ad hoc reporting prevents users and compiler developers from distinguishing a pass that did not run, a normal rejected opportunity, a successful transformation, and an unexpected failure condition.
- Scope: New or substantially expanded IPA-pass diagnostics. Verification found no exact upstream API hit, and the historical evidence did not expose the revised sites, so this card does not prescribe a particular current GCC diagnostic interface.
- Applies by paths: `gcc/ipa-*.cc`, `gcc/ipa-branch-outline.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `DIAGNOSTICS`
- Applies by keywords: `dump_file`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate the pass's material decision points and exits, then map each success, expected rejection, and anomalous condition to a diagnostic category or document why silence is intentional.
  - Run a positive transformation case and representative legality and profitability rejection cases; inspect enabled pass diagnostics for the expected category, location, and actionable reason.
  - Exercise an anomalous path when safely reproducible, or inspect it directly when it is not; verify warnings are reserved for anomalies rather than normal misses.
  - Check that low-level debug traces need not be duplicated as user-facing outcomes and that ordinary candidate rejection does not produce warning noise.
- Counterexamples:
  - Low-level tracing that does not describe a material pass outcome need not appear in every diagnostic category.
  - An expected unprofitable or illegal candidate is a miss, not a warning-worthy compiler anomaly.
  - Reporting every inner-loop probe separately can be excessive when one material decision record already explains the outcome.
- Taste dimensions: `diagnostic_precision`, `test_oracle_quality`, `local_consistency`
- Source intents: `hgcc:59464:5c0e9f84_2621c59b`
- Related cards: `HG-EXP-0286B1A505E89269`, `HG-EXP-42F7B34ADF4F752E`, `HG-EXP-605F63D95B45EF56`, `HG-EXP-A4EF0632BA3328FE`, `HG-EXP-E56D5FBB44832FF8`, `HG-EXP-E93B61A0BEDDDDA5`

## `HG-EXP-078CBED7D3D46238` - Keep Unused Suppression Truthful

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required localized cleanup once unconditional use and separable suppression semantics are proven`.
- Judgment: Remove the unused-warning-suppression portion of a declaration once the declaration is unconditionally referenced in every applicable compilation path; retain suppression where the entity can genuinely remain unreferenced.
- Reviewer intent: Preserve useful warning coverage by removing unused annotations from declarations that are demonstrably referenced while retaining any independent storage-class semantics.
- Desired quality: Declarations whose warning-suppression attributes accurately reflect their possible use across preprocessing and compilation contexts.
- Rationale: Redundant suppression adds noise and can hide a useful warning if later edits make the declaration dead, while indiscriminately removing a compound macro can accidentally change linkage or storage duration.
- Scope: Limited to local C or C++ declarations in the logging-header class where use can be proven across all relevant preprocessing paths. The frozen upstream snapshot has no exact macro hit, so the macro's expansion and portability role must be established locally.
- Applies by paths: `hclog/hygon-logger.h`, `hclog/*.h`
- Applies by languages: `c`, `c++`
- Applies by ir: `DIAGNOSTICS`
- Applies by keywords: `STATIC_UNUSED`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the definition and conditional expansions of \`STATIC_UNUSED\` and separate its warning attribute from any \`static\`, linkage, visibility, or portability behavior.
  - Follow every preprocessing path containing the declaration and verify that a same-scope reference is compiled whenever the declaration is compiled.
  - Compile the affected configurations with the relevant unused warnings enabled after removing only the suppression; confirm that the live declaration emits no warning.
  - Temporarily remove or disable the reference in a diagnostic check and confirm that the now-unused declaration is reported rather than silently suppressed.
- Counterexamples:
  - A header-defined helper or object is referenced in some translation units but intentionally unused in others.
  - The apparent reference is removed by the same conditional compilation path that still emits the declaration.
  - The macro also supplies required storage-class or linkage semantics; replacing the entire macro instead of only its unused attribute would change behavior.
- Taste dimensions: `diagnostic_precision`, `explicit_invariants`
- Source intents: `hgcc:62519:16294a0d_31c037c6`
- Related cards: `HG-EXP-87BA26BF251B63D6`, `HG-EXP-F141573D5F04EBA9`

## `HG-EXP-07AD8B640E0E1017` - Name both operands in comparison-failure diagnostics

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Require correction when a touched rejection message misnames or omits a clearly identifiable operand; keep the request wording-only unless logic evidence exists.`.
- Judgment: A diagnostic emitted by a failed comparison should name both operand roles as the code uses them and state their relationship in a complete, unambiguous sentence.
- Reviewer intent: Make an optimization rejection actionable by identifying the compared operand roles and their failed relationship without changing the comparison.
- Desired quality: Grammatical failure diagnostics that let a developer map each named operand back to the rejecting condition.
- Rationale: When the message is the immediate explanation for rejecting an optimization, vague or malformed operand names make the failed condition harder to reconstruct. The current-source record found no exact candidate API, and the authoritative dump documentation does not validate any particular sentence, so this remains limited to comparison-failure messages with clear operand roles.
- Scope: Missed-optimization or debug messages emitted immediately after comparing an original data reference with the currently analyzed reference.
- Applies by paths: `**/tree-ssa-*.cc`, `hcc1/tree-ssa-enhancement-loop-unswitch.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `original`, `current`
- Applies by change_kinds: `implementation`
- Checks:
  - Read the rejecting condition and map its left and right operands to the semantic roles used by the surrounding analysis.
  - Verify that the diagnostic names both roles with the same terminology used in nearby code or messages.
  - Force or construct a test that reaches the unequal-operand branch and inspect the emitted rejection text.
  - Review the final diff to ensure only message text changed unless a separate logic defect was demonstrated.
- Counterexamples:
  - The diagnostic intentionally summarizes a failure without exposing operand identities and remains unambiguous for its audience.
  - The operands have no distinct semantic roles and assigning original/current labels would be misleading.
  - The comparison logic itself is wrong; rewriting its message alone would conceal rather than fix the defect.
- Taste dimensions: `diagnostic_precision`, `explicit_invariants`
- Source intents: `hgcc-plugin:63097:6fb3ef7e_76322429`
- Related cards: `HG-EXP-271323319E1D980C`, `HG-EXP-D2B6F074F45B4357`

## `HG-EXP-0A7A271FF5EFD8F5` - Gate redundant analysis without bypassing shared diagnostics

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory implementation lesson; preserve reporting behavior and accept eager evaluation when complete operand diagnostics are required.`.
- Judgment: When a validation function reports outcomes at a shared tail, prefer gating only the now-irrelevant analysis over returning early if an early return would suppress the shared report.
- Reviewer intent: Preserve end-of-function diagnostic summaries while avoiding a later validation check whose Boolean result can no longer change validity.
- Desired quality: No needless semantic work and no loss of useful validation reporting.
- Rationale: An immediate return can remove computational work but also bypass reporting deliberately centralized after several checks. Gating only the redundant operation preserves that structure. The frozen source excerpts establish analogous invariance variables but do not show the historical shared reporter, while the authoritative dump evidence establishes infrastructure rather than a requirement for any particular message; this is therefore a narrow historical lesson.
- Scope: Plugin loop-validation functions that combine operand results and emit a shared diagnostic summary after the individual checks.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/tree-ssa-enhancement-loop-unswitch.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `lhs_invariant`, `rhs_invariant`
- Applies by change_kinds: `implementation`
- Checks:
  - List the statements between the newly decisive failure and every return, and mark shared diagnostics, cleanup, and state aggregation that an early return would bypass.
  - Run the validation with the first operand false and compare its final summary or dump output before and after the change.
  - Instrument the later semantic check to verify that it is skipped while the shared reporting path still executes exactly once.
- Counterexamples:
  - If no required reporting, cleanup, or aggregation follows the failed check, an immediate return can be clearer than adding a gate.
  - If the shared report requires an independently computed result for every operand, suppressing the later check would reduce diagnostic completeness.
- Taste dimensions: `diagnostic_precision`, `explicit_invariants`
- Source intents: `hgcc:60686:d0f30362_94c2ed6b`
- Related cards: `HG-EXP-A82D3AB7AAB4FCAE`, `HG-EXP-E56D5FBB44832FF8`

## `HG-EXP-0CCAD57EF18670B1` - Report Assigned Partitions from Canonical CFG State

- Lifecycle: `active`; kind: `invariant`; generality: `gcc_domain`; enforcement: `required when output claims to represent assigned partition state`.
- Judgment: When a GCC diagnostic claims to report an already assigned basic-block partition, derive its label from BB_PARTITION rather than recomputing coldness with probably_never_executed_bb_p.
- Reviewer intent: Keep diagnostic labels tied to the state they claim to describe instead of substituting a related execution-likelihood heuristic.
- Desired quality: Hot and cold labels that faithfully represent assigned CFG partition metadata and reuse its canonical accessor.
- Rationale: An execution-likelihood estimate and an assigned partition answer different questions and can diverge. Re-derivation duplicates classification logic, while a separate boolean-to-label mapping adds an inversion risk. Frozen current source defines BB_PARTITION and also uses it alongside probably_never_executed_bb_p, supporting their semantic distinction, but it does not establish that the historically challenged diagnostics remain present.
- Scope: GCC C++ dumps, trace messages, and diagnostics that describe an already assigned hot or cold CFG partition; excludes prediction and partition-decision logic.
- Applies by paths: `gcc/**/*.cc`, `gcc/bb-reorder.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `DIAGNOSTICS`
- Applies by keywords: `BB_PARTITION`, `BB_HOT_PARTITION`, `BB_COLD_PARTITION`, `probably_never_executed_bb_p`
- Applies by change_kinds: `implementation`
- Checks:
  - Read the diagnostic's wording and classify whether it promises assigned partition state or predicted execution likelihood.
  - Trace where the block's partition flags are assigned, then verify that a partition label reads those flags through BB_PARTITION without an independent likelihood classification.
  - Exercise or construct a case where assigned partition and execution likelihood need not coincide, and compare the emitted label with the recorded partition.
  - Check both hot and cold mappings directly so an intermediate boolean or ternary cannot invert the displayed label.
- Counterexamples:
  - A pre-partitioning heuristic that predicts whether a block is likely to execute may legitimately call probably_never_executed_bb_p.
  - Output explicitly labeled as likelihood, rarity, or execution prediction need not use assigned partition metadata.
  - Code deciding whether to create or change a partition is not merely reporting an already assigned partition.
- Taste dimensions: `diagnostic_precision`, `reuse_existing_abstractions`
- Source intents: `hgcc:63642:55a465b1_30d5f071`, `hgcc:63642:7353850f_f3a62ec1`
- Related cards: `HG-EXP-ADDECB7C0B04E447`, `HG-EXP-E3A7ABB8395521D8`

## `HG-EXP-0F3E2D240CE5C0BE` - Remove unread side-effect-free cached values

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `low-severity nit`.
- Judgment: Remove a local value that is unread on every path when its initialization and lifetime have no required side effects.
- Reviewer intent: Keep loop-construction code warning-free and intention-revealing by challenging cached values that have no consumer.
- Desired quality: Local declarations have an observable purpose and do not create avoidable unused-variable diagnostics.
- Rationale: An unread declaration creates diagnostic noise and sends readers searching for a nonexistent purpose. Current-source hits confirm that TREE_TYPE remains used, but do not demonstrate an unread declaration or the historical fix, so this remains a narrow cleanup judgment.
- Scope: Cached tree-type locals in C++ loop-construction utilities.
- Applies by paths: `hcc1/lblock-utils.cc`, `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `TREE_TYPE`
- Applies by change_kinds: `implementation`
- Checks:
  - Search the modified function for every reference to the declared identifier and verify that no control-flow path reads it.
  - Inspect the initializer and the declared type for required construction, destruction, volatile access, or other side effects.
  - Remove the declaration in a trial diff and compile the affected source with unused-variable warnings enabled.
- Counterexamples:
  - The value is consumed only on a conditional or error path.
  - Initialization, destruction, volatile access, or another side effect is required even though the stored value is unread.
- Taste dimensions: `diagnostic_precision`
- Source intents: `hgcc-plugin:63087:b30d706d_7bea0d37`
- Related cards: `HG-EXP-AEEBAD36FA7CBD04`

## `HG-EXP-126F62F570236D74` - Name the diagnostic class in warning-cleanup history

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory documentation improvement; escalate only when the ambiguity prevents meaningful review of patch scope.`.
- Judgment: Treat a warning-cleanup message that says only that warnings were fixed as a documentation smell; ask it to identify the diagnostic class or affected construct when that information is not already clear.
- Reviewer intent: Make warning-cleanup history specific enough to review its scope and find the change later.
- Desired quality: A concise, searchable message that identifies the warning option, diagnostic class, or affected construct.
- Rationale: A generic warning label can cover unrelated diagnostics and prevents reviewers from judging scope or locating the fix later. Current verification found no exact API hit, so it does not confirm any particular warning; the cited guidance supports detailed, scope-aware commit messages only in general.
- Scope: Commit messages for warning-cleanup patches with a generic subject and an empty or nonspecific body. Excludes messages that already identify the warning class or affected construct.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `DIAGNOSTICS`
- Applies by keywords: `warning`, `warnings`
- Applies by change_kinds: `commit_message`
- Checks:
  - Inspect the subject and body for a warning option, diagnostic text or class, or a concrete affected construct.
  - Compare the named warning with changed diagnostic sites, test directives, or build output in the patch and correct any mismatch.
  - If the patch addresses multiple unrelated warning classes, require the message to enumerate them or otherwise make the combined scope explicit.
  - Do not request additional detail when the subject already names the diagnostic precisely.
- Counterexamples:
  - The subject already names the warning option or diagnostic class unambiguously.
  - The body identifies the affected construct and diagnostic precisely even though the subject uses a shorter summary.
  - A non-diagnostic cleanup happens to contain the word “warning” only in quoted context.
- Taste dimensions: `diagnostic_precision`, `focused_patches`
- Source intents: `hgcc:61631:82e00dc6_2543c497`
- Related cards: `HG-EXP-3ACA3919C7D32AB8`, `HG-EXP-8B437084118DD222`, `HG-EXP-D6F37742BF87BDD1`, `HG-EXP-DDE3B21E4E45E82A`

## `HG-EXP-128A21936DEE9466` - Punctuate complete notes by local diagnostic category

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor local-consistency request; do not enforce a global punctuation rule from the message category alone.`.
- Judgment: Within one newly added diagnostic group, complete \`MSG_NOTE\` sentences should use the same terminal punctuation as comparable local notes, while other diagnostic categories may follow a different local terminator.
- Reviewer intent: Make adjacent complete diagnostic messages read consistently while preserving category-specific output conventions.
- Desired quality: Polished, category-aware dump output with consistent endings inside one diagnostic family.
- Rationale: Consistent endings help readers distinguish complete messages from fragments. Current source also uses \`MSG_NOTE\` for unpunctuated metrics and descriptive lines, so the API token alone does not establish a GCC-wide period rule; the judgment is limited to comparable complete messages in one local family.
- Scope: New \`MSG_NOTE\` strings and companion diagnostic categories within one target loop-analysis output family.
- Applies by paths: `gcc/config/i386/i386-features.cc`, `gcc/config/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `LOOP`, `TARGET`
- Applies by keywords: `MSG_NOTE`
- Applies by change_kinds: `implementation`
- Checks:
  - Join adjacent literal fragments and classify each changed \`MSG_NOTE\` output as a complete sentence, fragment, metric, label, or heading.
  - Compare complete notes only with neighboring complete notes in the same output family and check other diagnostic categories separately.
  - Exercise the focused dump path and inspect the emitted character immediately before each newline.
  - Search exact-output tests for affected strings and update them only if the local punctuation normalization is intended.
  - Use current unpunctuated metric-style \`MSG_NOTE\` examples as a boundary against generalizing the local sentence convention to every note.
- Counterexamples:
  - A note reports a metric such as a name-value pair rather than a prose sentence.
  - A string is a heading ending in a colon or an incomplete fragment composed with later text.
  - An established machine-readable output format intentionally omits sentence punctuation.
  - A missed-optimization category follows a distinct local terminator from notes.
- Taste dimensions: `diagnostic_precision`, `local_consistency`
- Source intents: `hgcc:60757:a084caab_1975c9c5`
- Related cards: `HG-EXP-7EDE44CC305F0FBD`, `HG-EXP-D3A22899CE1FD525`, `HG-EXP-E77B27B94EF03A7D`, `HG-EXP-F3A29A0998D82A87`

## `HG-EXP-1A74AA8B4C2BAABA` - Couple Logging Provenance to Function-Context Establishment

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Optional design advice: centralization or a no-argument wrapper is acceptable only after confirming the invariant for all relevant callers.`.
- Judgment: Does every relevant caller derive logging provenance from the current-function state established by the same initialization operation? If so, establish the logging location in that abstraction or a no-argument wrapper instead of repeating an exposed current-function argument at each caller.
- Reviewer intent: Keep diagnostic provenance synchronized with current-function establishment without repeated caller boilerplate.
- Desired quality: Consistent function locations in logs with one explicit abstraction boundary and fewer omission-prone call-site steps.
- Rationale: Repeated instrumentation setup is easy to omit after a context switch, leaving stale diagnostic locations; coupling invariant setup keeps analysis context and logging provenance synchronized.
- Scope: IPA plugin initialization flows where logging location is invariantly derived from newly established current-function state.
- Applies by paths: `hcc1/ipa-heap-array-elimination.cc`, `hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `DIAGNOSTICS`
- Applies by keywords: `fia_init_loop`, `cfun`, `HCLOG_SET_LOCATION`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Enumerate callers of the context-establishing helper and determine whether each immediately sets logging location from the same current function.
  - Verify the invariant across exceptional callers before centralizing; retain an explicit override for any caller that intentionally logs a different function.
  - After centralization, search callers for redundant location setup and confirm that removing it does not change non-instrumentation state.
  - Exercise a caller after a context switch and verify that emitted location data names the function established for that analysis, not stale prior state.
  - If a no-argument wrapper is used, inspect that it reads the current context at invocation time rather than a captured or pre-switch value.
- Counterexamples:
  - The initialization helper is intentionally logging-neutral or is reused where logging is unavailable.
  - A caller deliberately attributes a message to a function other than the current analysis function.
  - Logging provenance has a different lifetime from current-function state and therefore cannot safely be coupled to the same scope.
- Taste dimensions: `diagnostic_precision`, `explicit_invariants`, `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:64141:8d75f056_4803de59`
- Related cards: `HG-EXP-0AED83EC41D9CD26`, `HG-EXP-697B947B83473099`, `HG-EXP-FEBF765146391126`

## `HG-EXP-1C7EFCE0996873FF` - Establish Nullable-Location Fallback Before Choosing a Log Form

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Clarification request; do not prescribe an overload or branch removal until the logger contract is verified.`.
- Judgment: Before choosing between location-aware and locationless logging based on a nullable location, verify the location-aware API's null-input contract and preserve the intended default-location behavior explicitly.
- Reviewer intent: Determine whether a location-aware logger accepts a null location and substitutes the active default before manually selecting a locationless form.
- Desired quality: Intentional, consistent diagnostic attribution without redundant fallback branches or accidental loss of useful context.
- Rationale: Forwarding null may either preserve a useful default or violate the API, while switching forms may silently discard attribution. The frozen current-source search found no exact API hit, so it does not establish the logger's current nullable-location contract; the card remains a clarification question rather than a defect claim.
- Scope: Location-aware versus locationless diagnostic calls in direct-edge inlining-failure paths where the location may be derived from a callee.
- Applies by paths: `gcc/ipa-inline.cc`, `gcc/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `DIAGNOSTICS`
- Applies by keywords: `HCLOG`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the logger declaration, implementation, and overloads and record the documented or implemented behavior for a null location.
  - Trace each branch choosing the location-aware or locationless form and identify which location would be used in every case.
  - Exercise or unit-test the logger with an explicit location and a null location, then compare the emitted attribution with the current default.
  - Remove manual fallback logic only if the verified API behavior preserves the intended output and remains null-safe.
- Counterexamples:
  - The logger contract rejects null and the locationless form is its required safe fallback; the explicit branch should remain.
  - The caller always has a proven valid explicit location and never selects a fallback; nullable-location behavior is irrelevant to that site.
- Taste dimensions: `diagnostic_precision`, `explicit_invariants`
- Source intents: `hgcc:64095:dfcee119_bbc71c9d`
- Related cards: `HG-EXP-2E234630F5BB0C4F`, `HG-EXP-449F40F151D3C169`, `HG-EXP-75E7288DD6A1064A`

## `HG-EXP-215DE618E68BA383` - Separate diagnostic explanation from remediation

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `suggested diagnostic cleanup; require an edit only after proving that the companion suggestion reliably carries the duplicated remedy`.
- Judgment: When one event emits adjacent reason and remediation diagnostics, put the failure explanation in the primary message and the corrective action in the suggestion without repeating the same remedy in both. Retain enough guidance in the primary message whenever the suggestion is not guaranteed to appear.
- Reviewer intent: Keep a rejection diagnostic focused on the reason for failure while a guaranteed companion suggestion carries the corrective action.
- Desired quality: Concise, nonduplicative diagnostics whose levels have distinct roles and remain actionable.
- Rationale: Repeating one remedy in adjacent messages adds noise and obscures the distinction between explanatory and suggestive levels. The frozen current-source search found no exact API hit, so this remains a narrow diagnostic-design lesson rather than evidence of a current GCC-wide convention.
- Scope: Adjacent diagnostic emissions for one rejected transformation when a reason message and a separately leveled suggestion may be produced from the same event.
- Applies by paths: `hcc1/tree-fold-branch.cc`, `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`
- Applies by keywords: `diagnostic`, `suggestion`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the emission control flow and confirm that the reason and suggestion are produced for the same event under the same conditions.
  - Compare the formatted messages and identify any repeated option, command, or remediation text rather than treating merely related messages as duplicates.
  - Exercise paths where suggestions are enabled, filtered, or suppressed and confirm that any independently emitted primary diagnostic remains actionable.
- Counterexamples:
  - If the primary diagnostic can be emitted without its companion suggestion, removing its only remediation may make the failure unactionable.
  - Adjacent messages that prescribe different corrective actions or explain distinct failures are not duplicates merely because they share terminology.
- Taste dimensions: `diagnostic_precision`, `focused_patches`
- Source intents: `hgcc-plugin:63251:4bfb6c70_e1c74f10`
- Related cards: `HG-EXP-836793790F16A56F`, `HG-EXP-BD82F3497D9465E1`, `HG-EXP-CFCCBE92DBD7A9F8`

## `HG-EXP-26F9799D9E1355A9` - Make standalone dump headings identify their producer

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Non-blocking diagnostic-labeling request unless ambiguity prevents reliable attribution or automated dump inspection.`.
- Judgment: A standalone heading written to a shared dump stream should identify the producing pass and execution stage when surrounding context cannot do so; subordinate lines may rely on an established unambiguous heading.
- Reviewer intent: Keep shared compiler dump output attributable without forcing readers to reconstruct the producing pass and execution stage from surrounding lines.
- Desired quality: Searchable, self-identifying dump output with enough context at standalone entry points and no redundant prefixing.
- Rationale: Generic stage labels collide when several passes or LTO phases write into related dump output, impeding search and comparison. Current documentation establishes dump infrastructure and WPA staging, but verification found no exact current source hit for the historical producer or its accepted final label.
- Scope: Entry banners and independently emitted messages from IPA plugin code that can appear in shared dump output, particularly during whole-program analysis.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-alias-walker.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `IPA`, `LTO`
- Applies by keywords: `dump_file`, `WPA`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate added or changed standalone dump strings and verify that each can be attributed to a pass and stage when read without preceding lines.
  - Run the relevant dump mode and search the combined output for the heading, confirming that it is distinguishable from headings emitted by other passes or LTO stages.
  - Inspect each nearby multiline diagnostic block and add context only at its entry or independently searchable lines rather than mechanically prefixing every continuation.
- Counterexamples:
  - Continuation lines immediately below a unique pass-and-stage heading need not repeat the same prefix.
  - A stream provably isolated to one producer and one execution stage may already provide sufficient attribution.
- Taste dimensions: `diagnostic_precision`, `local_consistency`
- Source intents: `hgcc:60121:48102d64_86105eab`
- Related cards: `HG-EXP-605F63D95B45EF56`, `HG-EXP-75E7288DD6A1064A`, `HG-EXP-E56D5FBB44832FF8`, `HG-EXP-E6807E34FA7BF3C9`

## `HG-EXP-271323319E1D980C` - Keep rejection output relevant before fixing its wording

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Direct correction within the evidenced patch shape: omit the record based only on internal loop-processing state and correct the retained operand-type rejection text. No broader audience, routing, assertion, or testing rule is established.`.
- Judgment: When adding an HCLOG record to a rejection branch in a GIMPLE loop pass, first determine whether the guard rejects a property of the compiled code or IR or merely observes pass-maintained bookkeeping. Omit the latter from code-related output; for the former, make the retained text describe the failed predicate.
- Reviewer intent: Distinguish internal pass state from code-related rejection reasons, then ensure that each retained reason matches the predicate that failed.
- Desired quality: Relevant and accurate optimization output that separates input or IR limitations from pass bookkeeping.
- Rationale: One evidenced rejection branch checked operand types but reported the successful condition, while a separate record described a loop-processing sentinel check that the reviewer identified as unrelated to the compiled code and asked to omit. Together these comments support a narrow sequence: decide whether the output is relevant, then validate the wording of what remains. They do not establish that the channel is user-facing or prescribe assertions, alternate routing, or cross-guard tests.
- Scope: New HCLOG records on early-return guards in GIMPLE loop-pass files, specifically analogous operand-type rejections and pass-maintained sentinel-state checks. This lesson does not define the channel's audience or an alternate destination for internal failures.
- Applies by paths: `hcc1/tree-ssa-loop-*.cc`, `hcc1/tree-ssa-loop-array-widen-compare.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `GIMPLE`, `LOOP`
- Applies by keywords: `HCLOG_MISS_LOC_DISTANT_AUTO`, `INTEGER_TYPE`, `aux`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate each added HCLOG_MISS_LOC_DISTANT_AUTO call on a failing guard and trace its operands to determine whether they represent source or IR properties or state maintained solely by the pass.
  - For a guard that only observes pass bookkeeping or sentinel state, verify in the revised diff that the code-related HCLOG record is omitted.
  - For a retained record about a source or IR precondition, evaluate the branch condition and compare the text's polarity, quantifiers, and named operands with the condition that reaches the record.
  - Make the relevance decision before reviewing wording; if the record is removed, do not request a polarity-only rewrite.
- Counterexamples:
  - A rejection caused by an unsupported operand type concerns an IR property, so another record's bookkeeping origin does not justify suppressing it when its wording is accurate.
  - A bookkeeping record that is removed needs no wording correction even if its former text contradicted the guard.
  - A record emitted on a success path may correctly state the positive predicate rather than the rejection condition.
  - A pass-local value that directly encodes an input or IR property is not proven to be mere bookkeeping by its storage location alone; trace its provenance first.
- Taste dimensions: `diagnostic_precision`, `signal_to_noise`, `separation_of_concerns`
- Source intents: `hgcc-plugin:63292:5aa36897_0c70e9a4`, `hgcc-plugin:63292:8897f055_073ba590`
- Related cards: `HG-EXP-07AD8B640E0E1017`, `HG-EXP-3C8C8C36DF62AB2F`, `HG-EXP-7C5F4EB90FA5D877`, `HG-EXP-A6147B64A00A58AD`, `HG-EXP-A81CE61D5E604160`, `HG-EXP-AEBD4F63B43F9FE1`, `HG-EXP-DE8C00FE00131FEF`, `HG-EXP-E3A7ABB8395521D8`, `HG-EXP-F7B1CB1208E6E847`

## `HG-EXP-29D3936C66A67B49` - Name Both Endpoints in CFG Relationship Dumps

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory low-severity diagnostic-usability request.`.
- Judgment: A dump line asserting dominance, post-dominance, or another relationship between CFG nodes should identify both endpoints and name the relationship, unless immediately surrounding output makes the omitted endpoint unambiguous.
- Reviewer intent: Make control-flow debugging output identify enough context to reconstruct the relationship being checked.
- Desired quality: Self-contained and interpretable internal diagnostics for CFG analysis.
- Rationale: A single block identifier is ambiguous when the analysis processes several origins, forcing developers to infer state that may no longer be adjacent after filtering or interleaving output. Current verification establishes GCC's dump infrastructure but found no exact implementation hit for this diagnostic, so the wording judgment remains narrow and advisory.
- Scope: Detailed dump messages emitted while a tree-SSA pass compares multiple basic-block pairs.
- Applies by paths: `gcc/tree-ssa-abortinsert.cc`, `gcc/tree-ssa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `DIAGNOSTICS`
- Applies by keywords: `dump_printf`, `dump_printf_loc`, `TDF_DETAILS`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect each changed relationship-dump format string and confirm its arguments identify both CFG endpoints or an explicit unambiguous grouping context.
  - Compile an input containing at least two qualifying origin blocks with the pass-specific details dump enabled, then verify that every relationship line can be understood in isolation.
  - Filter or reorder the resulting dump lines and confirm that the originating and candidate blocks remain distinguishable.
- Counterexamples:
  - A header may identify one origin once and structurally group all following indented relationship lines beneath it; repeating that endpoint on every line can be redundant.
  - A diagnostic about a property of one node rather than a relation between two nodes does not need a second identifier.
- Taste dimensions: `diagnostic_precision`
- Source intents: `hgcc:62896:a9b48055_1d6bc2da`
- Related cards: `HG-EXP-3B9D2BD0E3781318`, `HG-EXP-57A8A8F0863D4A69`, `HG-EXP-605F63D95B45EF56`, `HG-EXP-836793790F16A56F`, `HG-EXP-8C6F9672D235F938`, `HG-EXP-ADDECB7C0B04E447`, `HG-EXP-AE2B9DCA6461C7A9`, `HG-EXP-E418A1F8B0B1697F`, `HG-EXP-E56D5FBB44832FF8`, `HG-EXP-E6807E34FA7BF3C9`

## `HG-EXP-2FB04ABB0F8C9DD9` - Sanitize release metadata without erasing development diagnostics

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required for release artifacts, with an explicit development-mode exception`.
- Judgment: For externally distributed compiler builds, prevent transient source, build, and staging paths from entering user-visible configuration metadata, while allowing development builds to retain paths justified by diagnostic use.
- Reviewer intent: Keep packaged compiler metadata free of transient internal paths while preserving useful concrete diagnostics in development builds.
- Desired quality: Stable release metadata that does not disclose repository or workspace topology and a mode-specific policy that retains useful development diagnostics.
- Rationale: Compiler configuration output can preserve its configure invocation and installation prefix, making absolute CI paths externally visible and release metadata dependent on one machine. The captured context demonstrated a relative configure invocation but supplied no installed compiler output proving complete sanitization; the frozen current-source no-hit likewise establishes neither current behavior nor a prohibition.
- Scope: Release and packaging scripts controlling compiler configure invocations or installation prefixes when resulting metadata is externally visible; excludes non-distributed development builds unless they produce release artifacts.
- Applies by paths: `build-script/build-setup.sh`, `**/build-*.sh`
- Applies by languages: `shell`
- Applies by ir: `CONFIGURE`, `DIAGNOSTICS`
- Applies by keywords: `configure`, `--prefix`, `-v`
- Applies by change_kinds: `build`, `script`
- Checks:
  - Build a release from deliberately distinctive absolute source, build, and staging directories; run the installed compiler with -v and search its output for each transient root and internal repository name.
  - Inspect packaged binaries and metadata for the same transient roots, distinguishing an intended public installation prefix from a private CI staging path.
  - Repeat the release build from a different workspace and compare user-visible configuration metadata; machine-specific topology should not change the release identity.
  - Build in development mode and confirm that any paths explicitly retained for diagnostics remain available, proving that sanitization is mode-specific rather than a blanket deletion.
- Counterexamples:
  - A local development build that is not distributed may retain concrete paths when they materially aid diagnosis.
  - An absolute path that is the documented public installation prefix is not an internal leak merely because it is absolute.
  - A deliberately published debugging artifact may retain build roots under an explicit policy; it should not silently inherit the release rule.
- Taste dimensions: `deterministic_configuration`, `diagnostic_precision`
- Source intents: `hgcc:57561:67bf9923_b327dad3`

## `HG-EXP-34425D060597CE89` - Keep Target Status Labels Aligned with Selection

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required correction when an emitted canonical name contradicts the selected branch`.
- Judgment: When configuration output repeats a canonical target name, require the emitted name to agree with the selected branch and compile definition; a deliberately different display label is acceptable only when its mapping is explicit.
- Reviewer intent: Protect the trustworthiness of configure-time feedback by making a reported target agree with the configuration branch and definition actually selected.
- Desired quality: Accurate, internally consistent target-selection diagnostics.
- Rationale: Developers use configuration output to confirm build mode and diagnose target-specific behavior. A transposed or copied name can direct investigation toward the wrong configuration even when compilation receives the correct definition. The frozen upstream search found no exact project-specific API, so this remains a narrow historical lesson and makes no claim about current GCC behavior.
- Scope: CMake target-selection branches that emit a canonical target identifier during configuration; excludes generic status text and intentionally different labels with an explicit mapping.
- Applies by paths: `CMakeLists.txt`, `**/CMakeLists.txt`
- Applies by languages: `cmake`
- Applies by ir: `NONE`
- Applies by keywords: `PLUGIN_TARGET_GNU`
- Applies by change_kinds: `build`
- Checks:
  - Compare every changed target branch's condition, selected option value, compile definition, and emitted status label token for exact agreement.
  - Run the configuration step for each changed target value and compare the reported target with the resulting cache value and compile definitions.
  - Inspect sibling target branches for copied labels and verify that each label maps to its own branch.
- Counterexamples:
  - A deliberately human-readable label that differs from an internal identifier is acceptable when the mapping is explicit beside the option or message.
  - Generic output such as "target enabled" does not repeat a canonical target name and is not evidence of a naming mismatch.
- Taste dimensions: `deterministic_configuration`, `diagnostic_precision`, `local_consistency`
- Source intents: `hgcc-plugin:62861:30aef14e_72d6a323`

## `HG-EXP-356D851BE53BDCA2` - Gate Success-Oriented Loop Dumps with Eligibility

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Requested change when the earlier output implies transformation success; otherwise review the diagnostic semantics case by case.`.
- Judgment: In a loop-duplication path, evaluate the duplication eligibility predicate before emitting output that announces the transformation or doing preparation used only by eligible candidates. Retain earlier output only when it explicitly describes consideration or rejection.
- Reviewer intent: Ensure rejection prerequisites dominate success-oriented output and preparation so dumps describe only transformations that can proceed.
- Desired quality: Prerequisite-first control flow, trustworthy dump output, and no eligibility-dependent work for rejected loops.
- Rationale: Misordered output can claim progress for a loop that is immediately rejected and can perform needless setup. Frozen current sources confirm that can_duplicate_loop_p is a prerequisite for duplication, but they do not establish the historical pass's diagnostic ordering, so this remains a narrow lesson.
- Scope: Loop-unrolling or loop-duplication implementation paths where a feasibility predicate can reject a candidate before success-oriented dump output or preparatory work.
- Applies by paths: `**/*unroll*.cc`, `hcc1/tree-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `CFG`, `DIAGNOSTICS`
- Applies by keywords: `can_duplicate_loop_p`, `dump_file`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every early rejection from can_duplicate_loop_p and verify that it dominates success-oriented dump messages and eligibility-dependent setup.
  - Exercise an ineligible loop with detailed dumps enabled and verify that the output does not announce a transformation that will not run.
  - Exercise an eligible loop and verify that moving the predicate does not suppress its transformation message or required setup.
  - If output precedes the predicate, verify that its wording explicitly identifies a considered or rejected candidate rather than implying success.
- Counterexamples:
  - A diagnostic intentionally records every rejected candidate and clearly labels the rejection reason.
  - Data produced before the predicate is required to evaluate that predicate rather than being transformation-only setup.
- Taste dimensions: `diagnostic_precision`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63219:042b76ef_f1954896`
- Related cards: `HG-EXP-0286B1A505E89269`, `HG-EXP-42F7B34ADF4F752E`, `HG-EXP-7D0E1327704EA291`, `HG-EXP-C642BDEF46D17048`, `HG-EXP-E56D5FBB44832FF8`, `HG-EXP-E6807E34FA7BF3C9`

## `HG-EXP-3B9D2BD0E3781318` - Preserve Interpretive State in Debug Dumps

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `actionable diagnostic-observability request`.
- Judgment: Before deleting an apparently unused derived value from diagnostic code, determine whether it carries state needed to interpret the dump; retain or recompute signedness for POEV output unless the remaining representation already makes it unambiguous.
- Reviewer intent: Keep diagnostic dumps self-sufficient when a derived value is needed to interpret the state being printed.
- Desired quality: Complete, unambiguous debugging output that distinguishes semantically different POEV states.
- Rationale: Signedness changes how offsets and values are interpreted. Removing the local computation without preserving that information in the dump can make distinct states indistinguishable during debugging.
- Scope: POEV diagnostic routines and closely analogous SSA debugging output where signedness affects interpretation. The frozen current-source search found no exact print routine, so this card does not claim that the diagnostic or omission exists in current GCC.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-poev.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `SSA`
- Applies by keywords: `print_poev`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the deleted value to identify the semantic distinction it represented and whether any remaining dump field carries the same information.
  - Produce or inspect dumps for otherwise comparable signed and unsigned states and verify that a reader can distinguish them without source-level reconstruction.
  - If the local is removed, verify that equivalent sign information is recomputed or obtained from authoritative state at the print site.
  - Check that the field label and rendered value identify signedness unambiguously rather than relying on an undocumented convention.
- Counterexamples:
  - An explicit type or field already printed in every record may encode signedness unambiguously, making a separate sign field redundant.
  - A local value that affects neither emitted output nor interpretation of any printed field can be removed as genuinely unused.
- Taste dimensions: `diagnostic_precision`, `explicit_invariants`
- Source intents: `hgcc:59959:05e27b2e_54e33550`
- Related cards: `HG-EXP-29D3936C66A67B49`, `HG-EXP-AE2B9DCA6461C7A9`, `HG-EXP-BD82F3497D9465E1`

## `HG-EXP-3C8C8C36DF62AB2F` - Make prerequisite diagnostics describe the failed predicate

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Request correction when the message states a different condition from the guard; broader diagnostic redesign remains advisory.`.
- Judgment: A prerequisite-failure diagnostic should describe the condition that the guard established, such as a missing file, rather than a different operation with similar spelling.
- Reviewer intent: Ensure a user can infer the actual prerequisite failure from the message paired with a shell guard.
- Desired quality: Clear and semantically accurate build diagnostics.
- Rationale: A condition-message mismatch sends users toward the wrong diagnosis and can make an ordinary missing dependency look like a control-flow failure.
- Scope: Shell prerequisite checks whose user-facing failure text can be compared directly with an existence predicate. The frozen upstream scan found no exact corresponding API or script, so it does not establish the current wording.
- Applies by paths: `build-script/**/*.sh`, `build-script/build-setup.sh`
- Applies by languages: `shell`
- Applies by ir: `NONE`
- Applies by keywords: `-e`, `exit`, `exist`
- Applies by change_kinds: `implementation`, `script`
- Checks:
  - Read the complete guard expression and translate its success and failure branches into plain predicates.
  - For each prerequisite, run the script in an isolated environment with that prerequisite absent and capture the emitted text and exit status.
  - Verify that the message identifies the absent prerequisite and does not describe script termination unless termination itself is the problem.
  - Check nearby diagnostics for copied wording that could repeat the same predicate mismatch.
- Counterexamples:
  - A diagnostic may correctly use the word exit when it reports an actual process termination or exit-status failure.
  - Do not rewrite a message solely because it uses different wording when that wording remains semantically equivalent to the tested predicate.
- Taste dimensions: `diagnostic_precision`, `test_oracle_quality`
- Source intents: `hgcc:57907:fe9314d8_5416a34e`
- Related cards: `HG-EXP-271323319E1D980C`, `HG-EXP-4EB8D3C9FCF96D7B`, `HG-EXP-4FFE33F63D8A76D5`

## `HG-EXP-42F7B34ADF4F752E` - Report the metrics that explain loop selection

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `optional diagnostic-improvement nit`.
- Judgment: A selected-loop dump should report the already-computed metrics that jointly gate selection, including both loop size and branch count, when those values are needed to explain the decision.
- Reviewer intent: Make an acceptance dump sufficient to reconstruct a selected candidate's gating decision.
- Desired quality: Actionable, self-explanatory optimization diagnostics.
- Rationale: Printing only one gating metric prevents developers from reconstructing why a candidate qualified or comparing it with threshold-related rejections. Authoritative evidence confirms GCC's dump infrastructure and the value of evidenced cost decisions, but it does not establish this exact summary format; the frozen source search also found no exact API hit.
- Scope: Loop-pass dump summaries for accepted candidates selected jointly by loop-size and branch-count gates.
- Applies by paths: `hcc1/*.cc`, `hcc1/tree-small-loop-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `DIAGNOSTICS`
- Applies by keywords: `dump_file`
- Applies by change_kinds: `implementation`
- Checks:
  - List the predicates that gate selection and identify which metric values are already computed when the accepted-candidate message is emitted.
  - Run the pass on an accepted candidate and verify that the dump reports the selected loop, loop size, and branch count with values matching the selection computation.
  - Confirm that the added output respects the existing dump-detail level and does not introduce analysis performed solely for logging.
- Counterexamples:
  - Branch count does not participate in the decision and is not useful for interpreting the reported event.
  - The message is a deliberately compact production diagnostic and the relevant metrics already appear together in an adjacent detailed dump record.
- Taste dimensions: `diagnostic_precision`, `evidence_for_cost_decisions`
- Source intents: `hgcc-plugin:63219:95576278_98440a96`
- Related cards: `HG-EXP-037F46453C65CDC9`, `HG-EXP-356D851BE53BDCA2`, `HG-EXP-E56D5FBB44832FF8`

## `HG-EXP-449F40F151D3C169` - Name the exact callgraph condition in inliner diagnostics

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `diagnostic-clarity request`.
- Judgment: For an early-inliner miss caused by a cycle composed of always_inline edges, name the cyclic always_inline condition directly rather than saying only that cycle prevention occurred.
- Reviewer intent: Make an early-inliner miss message identify the precise callgraph condition evaluated by its guard.
- Desired quality: Reader-facing inliner diagnostics whose terminology maps directly to the condition that inhibited optimization.
- Rationale: A generic cycle-prevention phrase leaves readers guessing what is cyclic and can be mistaken for a different compiler mechanism. Exact terminology connects the message to the guarded callgraph condition. Current-source hits confirm that always_inline remains an inlining-related attribute, but they do not verify this branch or its diagnostic wording.
- Scope: Reader-facing early-inliner log or dump branches that reject a callgraph cycle made from always_inline edges. Available current-source evidence establishes only attribute usage elsewhere.
- Applies by paths: `gcc/ipa-*.cc`, `gcc/ipa-inline.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `CFG`, `DIAGNOSTICS`
- Applies by keywords: `always_inline`, `HCLOG`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the diagnostic branch's guard and list the exact edge and cycle properties that cause it to fire.
  - Construct or locate a cyclic callgraph made of always_inline edges and run the relevant inliner dump or log to confirm that the branch and message are reached.
  - Exercise a cycle that does not satisfy the always_inline condition and verify that the specialized phrase is not emitted for it.
  - Read the message without surrounding source and confirm that it identifies both the cyclic property and the relevant edge class.
- Counterexamples:
  - A cycle-prevention mechanism involving other edge kinds should not be labeled cyclic always_inline.
  - A branch with several unrelated rejection causes should not name only one cause unless the guard has already distinguished it.
- Taste dimensions: `diagnostic_precision`, `focused_patches`
- Source intents: `hgcc:64095:023c3ef4_f2f1fa4c`
- Related cards: `HG-EXP-1C7EFCE0996873FF`, `HG-EXP-93E305430DE1A645`, `HG-EXP-AEBD4F63B43F9FE1`, `HG-EXP-E93B61A0BEDDDDA5`, `HG-EXP-FB1EA112B3E5F870`

## `HG-EXP-4FFE33F63D8A76D5` - Validate Recovery Guidance Before Printing It

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Direct removal request with an unverified premise; current validation determines whether removal or replacement is required.`.
- Judgment: When a build failure prints a command or location for obtaining prerequisites, verify that the referenced resource is active and accessible in the supported environment; remove or replace the hint when that cannot be established.
- Reviewer intent: Prevent build failures from directing users to retired environment-specific resources while retaining valid prerequisite detection.
- Desired quality: Accurate, actionable diagnostics whose recovery commands and locations remain available in supported environments.
- Rationale: A stale recovery command can leave users blocked after they follow apparently authoritative guidance, while removing a still-maintained resource would reduce diagnostic value. The historical removal request rested on a belief that the endpoint had expired, no revised snapshot demonstrated the result, and the frozen upstream search found no exact API. The cited checklist supports current evidence for findings but does not verify the endpoint, so the card remains a question with conditional correction.
- Scope: Failure-path text in shell build scripts that tells users how or where to obtain missing prerequisites, especially environment-specific filesystem or network locations.
- Applies by paths: `build-script/build-setup.sh`, `**/build-*.sh`
- Applies by languages: `shell`
- Applies by ir: `DIAGNOSTICS`
- Applies by keywords: `NFS`, `nfs`
- Applies by change_kinds: `build`, `script`
- Checks:
  - Trigger the missing-prerequisite branch in a clean supported environment and capture every printed recovery command and endpoint.
  - Execute or probe each referenced command or location with ordinary user credentials and verify that it resolves to the expected maintained prerequisite.
  - If a resource cannot be validated, identify an owned replacement or remove only the stale hint, then rerun the failure path and inspect the resulting message.
- Counterexamples:
  - A maintained resource with documented ownership and a passing availability check should not be removed merely because it is environment-specific.
  - The prerequisite check itself may remain valid even when one recovery hint is obsolete.
- Taste dimensions: `diagnostic_precision`
- Source intents: `hgcc:57561:91bdba99_0972adb9`
- Related cards: `HG-EXP-3C8C8C36DF62AB2F`

## `HG-EXP-57A8A8F0863D4A69` - Ask whether a new failure dump needs more detail

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory review question; the evidence records a suggestion and acknowledgment, not a mandatory diagnostic-content contract.`.
- Judgment: When a newly added internal dump reports failure of loop dependence computation and already names the operation and loop, ask whether an additional locally meaningful detail would improve that specific message. This source does not establish which detail is required.
- Reviewer intent: Invite a more detailed internal failure dump at the reviewed loop dependence-computation branch without prescribing the missing detail.
- Desired quality: A locally useful internal failure message whose detail is chosen from the information actually available at the failure branch.
- Rationale: The supplied diagnostic already names the failing helper and includes a loop identifier, yet the reviewer suggested making it more detailed. The thread does not identify the desired additional content, and the reported revision is absent from the supplied code window. No dump tests, multi-cause experiment, legality taxonomy, or subsystem-wide rule is evidenced; the no-exact-hit record also establishes nothing about the current upstream form.
- Scope: A newly added internal failure dump around loop dependence computation in loop-tiling implementation code; excludes other dump branches, prescribed semantic fields, and testsuite-oracle requirements.
- Applies by paths: `gcc/tree-loop-tile*.cc`, `gcc/tree-loop-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `dump_file`, `fprintf`, `tree_loop_compute_ddrs`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the changed failure message and record what it already reports, including the named operation and loop identifier.
  - Inspect values immediately available at that failure branch and ask whether one concrete, relevant value would clarify the failure; do not impose a predetermined diagnostic schema.
  - Verify the actual revised message in the diff before claiming that the request was satisfied or describing what detail was added.
- Counterexamples:
  - If the message already supplies the context needed for its intended internal investigation and no additional relevant value is available, this singleton suggestion does not require extra verbosity.
  - Routine traces and other transformation-rejection branches are not covered merely because they emit internal dumps.
  - This advisory request does not create a stable user-facing diagnostic contract or require dump-based tests.
- Taste dimensions: `diagnostic_detail`, `local_context`, `evidence_bounded_scope`
- Source intents: `hgcc:63074:082a4249_9835c6b5`
- Related cards: `HG-EXP-29D3936C66A67B49`, `HG-EXP-836793790F16A56F`, `HG-EXP-ADDECB7C0B04E447`, `HG-EXP-E56D5FBB44832FF8`

## `HG-EXP-605F63D95B45EF56` - Polish dump messages as debugging interfaces

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory, low-priority wording nit.`.
- Judgment: Treat developer-facing dump messages as debugging interfaces: correct their grammar and state decision reasons clearly while preserving fixed identifiers and externally defined literals.
- Reviewer intent: Keep optimization explanations readable and trustworthy for developers diagnosing pass decisions.
- Desired quality: Human-readable compiler output with correct grammar and unambiguous rejection reasons.
- Rationale: Dump text is used to understand and search optimization decisions. Even small wording errors make that interface less readable and can impede reliable diagnosis.
- Scope: Human-language dump text introduced or modified in IPA pass source. The no-exact-hit record does not verify the historical literal or correction; the dump-output page establishes the debugging role of dumps but not particular wording.
- Applies by paths: `gcc/ipa-*.cc`, `gcc/ipa-branch-outline.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `IPA`
- Applies by keywords: `dump_file`, `dump_printf`, `dump_printf_loc`, `fprintf`
- Applies by change_kinds: `implementation`
- Checks:
  - Extract every added or modified human-language string passed to dump or output functions and read the fully substituted message as a sentence.
  - Run the focused pass with its detailed dump enabled and inspect the message in surrounding output for grammar, clarity, and an unambiguous decision reason.
  - Search tests and tools for the exact old string before editing it; preserve machine-consumed tokens or update dependent oracles deliberately.
- Counterexamples:
  - Externally specified literal text, stable machine-parsed tokens, and identifiers should not be rewritten merely to read like prose.
  - Concise IR mnemonics or format fragments are not grammatical sentences and should be judged by their documented syntax.
- Taste dimensions: `diagnostic_precision`
- Source intents: `hgcc:59464:154559cb_1769b54e`
- Related cards: `HG-EXP-0286B1A505E89269`, `HG-EXP-037F46453C65CDC9`, `HG-EXP-26F9799D9E1355A9`, `HG-EXP-29D3936C66A67B49`, `HG-EXP-7D2A5248378DA03F`, `HG-EXP-8C6F9672D235F938`

## `HG-EXP-75E7288DD6A1064A` - Define the attribution target before changing PHI location precedence

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Require a semantic explanation or focused test before approving a precedence change; do not mandate one universal location source.`.
- Judgment: Before preferring a PHI operand's source location over the PHI node's own location, establish which entity the consumer intends to identify; select an in-loop operand only when induction-variable attribution is part of that contract.
- Reviewer intent: Require location-selection code to identify the compiler entity that a diagnostic or log entry is meant to attribute before overriding an available location.
- Desired quality: Source-location attribution that consistently points to the intended semantic entity.
- Rationale: A PHI and its operands can refer to different source constructs, so choosing merely any available location can misattribute output. Verification found no exact current-source API hit; the authoritative dump documentation confirms that locations affect emitted output but does not establish a universal PHI precedence policy, so this remains a focused review question.
- Scope: Location selection for multi-argument loop-header PHIs in GCC-facing diagnostic or logging helpers.
- Applies by paths: `hclog/*-gcc.h`, `hclog/hygon-logger-gcc.h`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `GIMPLE`, `PHI`, `LOOP`
- Applies by keywords: `PHI`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the candidate locations from the PHI node and each operand to the diagnostic or logging consumer, and identify the entity the message is intended to name.
  - Construct or locate a multi-argument loop-header PHI whose node and in-loop operand have different source locations, then verify that emitted or dumped output uses the intended one.
  - Inspect unknown-location and fallback cases separately so mere availability does not silently determine semantic precedence.
  - Require a focused comment or test when a known PHI location is overridden to obtain an induction-variable location.
- Counterexamples:
  - If the consumer describes the PHI definition itself, preferring an operand solely because it is inside the loop is unsupported.
  - If the PHI has no usable location and the documented fallback is an operand location, this question does not require retaining an unknown location.
- Taste dimensions: `diagnostic_precision`, `explicit_invariants`
- Source intents: `hgcc:62519:8cd56733_7852187c`
- Related cards: `HG-EXP-1C7EFCE0996873FF`, `HG-EXP-26F9799D9E1355A9`

## `HG-EXP-7C5F4EB90FA5D877` - Describe loop exits by normalized semantics

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Direct precision request, but any exact replacement wording remains conditional on proving the guard's actual semantics.`.
- Judgment: When equivalent loop-exit behavior can be represented by different comparison operators or by reversing CFG-edge polarity, phrase rejection diagnostics in terms of the normalized exit semantics and verify the wording against the exact guard.
- Reviewer intent: Make a loop-exit rejection message describe the semantic relation validated by the guard rather than an operator-shaped shorthand.
- Desired quality: Precise diagnostics that remain correct across equivalent comparison encodings and CFG-edge polarities.
- Rationale: Operator spelling alone can misdescribe accepted behavior when the exit edge reverses the condition or multiple comparison codes encode the same relation. The historical proposed replacement was not verified against the shown guard, and frozen upstream verification found no exact counterpart; this card therefore requires semantic normalization without endorsing that replacement.
- Scope: Loop-exit rejection diagnostics whose accepted semantics can be represented by different comparison opcodes or opposite CFG-edge polarities.
- Applies by paths: `hcc1/tree-ssa-loop-*.cc`, `hcc1/tree-ssa-loop-array-widen-compare.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `DIAGNOSTICS`, `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `EDGE_TRUE_VALUE`, `EDGE_FALSE_VALUE`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate every comparison code accepted by the guard and identify whether the analyzed CFG edge is the true or false edge for each case.
  - Normalize each accepted representation into the condition under which the loop exits, then compare that relation with every noun, operator, and polarity claim in the proposed message.
  - Run equivalent loop tests using inverted comparisons and swapped branch orientation; confirm that rejection messages remain semantically accurate.
- Counterexamples:
  - Operator-specific wording is adequate when the guard accepts only that literal opcode and a fixed edge orientation, and the message does not claim broader semantics.
  - A diagnostic for an unrelated loop-shape check should not be generalized to describe the exit relation.
- Taste dimensions: `diagnostic_precision`, `explicit_invariants`, `focused_patches`
- Source intents: `hgcc-plugin:63292:8a1d4c7c_5a3b894b`
- Related cards: `HG-EXP-271323319E1D980C`, `HG-EXP-AEBD4F63B43F9FE1`

## `HG-EXP-7D2A5248378DA03F` - Do Not Report an Optimization Miss After a Fatal Error

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Request removal when the extra record merely labels the short circuit as an optimization miss; retain distinct actionable diagnostics.`.
- Judgment: An early return caused by an already-recorded compilation error should not also emit an optimization-miss message unless that message identifies a distinct, actionable cause.
- Reviewer intent: Keep compilation-error short circuits from being presented as ordinary optimization decisions while preserving useful reasons on normal rejection paths.
- Desired quality: Low-noise diagnostic output with accurate causal attribution.
- Rationale: Once a primary error has made compilation fail, a routine optimization-miss record can misstate why processing stopped and obscure the useful diagnostic. Frozen source evidence contains error-gated early returns and an explicit instruction not to emit during error recovery, but it does not show the historical inliner message itself.
- Scope: IPA optimization logging immediately before a seen-error-guarded early return.
- Applies by paths: `gcc/ipa-inline.cc`, `gcc/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `DIAGNOSTICS`
- Applies by keywords: `seen_error`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate every output operation between the error-state test and its early return and classify whether it adds a cause not already reported.
  - Compile an intentionally erroneous input with IPA detail logging enabled and confirm that primary errors remain while the ordinary optimization-miss line is absent.
  - Compile a valid input that reaches a normal no-inline decision and confirm that its specific rejection reason is still emitted.
  - Verify that removing the output does not remove the early return or alter error recovery.
- Counterexamples:
  - The secondary message identifies a distinct compiler failure or gives an action needed to correct it; suppressing it would lose useful information.
  - No compilation error has been recorded and the path represents an ordinary inlining rejection; its specific reason should remain visible.
- Taste dimensions: `diagnostic_precision`
- Source intents: `hgcc:64095:b83aad49_f492a9c9`
- Related cards: `HG-EXP-605F63D95B45EF56`, `HG-EXP-93E305430DE1A645`, `HG-EXP-E93B61A0BEDDDDA5`

## `HG-EXP-7EDE44CC305F0FBD` - Resolve punctuation from the complete local message

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Minor style question; request punctuation only when the complete current message and same-category neighbors support it.`.
- Judgment: For a newly written sentence-like successful-optimization dump message, verify whether comparable messages in the same local output family use terminal punctuation and match that convention without changing wording or stable output gratuitously.
- Reviewer intent: Keep a newly added successful-optimization message consistent without inferring unsupported wording changes from an ambiguous style request.
- Desired quality: Locally consistent, visibly complete optimization diagnostics and stable test oracles.
- Rationale: An absent antecedent supports only the narrow punctuation concern, not a broader rewrite or global convention. The frozen upstream search found no exact implementation hit, so current local messages and tests must decide whether a terminator is appropriate.
- Scope: A newly added sentence-like successful-optimization message in a target loop-alignment dump path.
- Applies by paths: `gcc/config/i386/i386-features.cc`, `gcc/config/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `LOOP`, `TARGET`
- Applies by keywords: `success`
- Applies by change_kinds: `implementation`
- Checks:
  - Reconstruct the complete emitted text from all adjacent string literals and identify its diagnostic category.
  - Compare the message with complete successful-optimization messages in the same local output family, not merely with nearby strings from other categories.
  - Exercise the focused dump path and verify the intended punctuation immediately precedes the newline without duplication.
  - Search test oracles for the exact text and preserve or update them deliberately.
  - Treat the frozen-source no-hit result as a limitation; it does not establish a current project-wide punctuation rule.
- Counterexamples:
  - A string is only a fragment that is completed by a later call or literal.
  - A label, heading, metric, or machine-readable token follows a non-sentence format.
  - A stable externally consumed message cannot be changed as an incidental style cleanup.
  - Nearby messages belong to a different diagnostic category with a different local convention.
- Taste dimensions: `diagnostic_precision`, `local_consistency`, `test_oracle_quality`
- Source intents: `hgcc:60757:b1f9ca6c_ebed0d1a`
- Related cards: `HG-EXP-128A21936DEE9466`, `HG-EXP-CFCCBE92DBD7A9F8`, `HG-EXP-D3A22899CE1FD525`, `HG-EXP-E77B27B94EF03A7D`

## `HG-EXP-836793790F16A56F` - Make overlapping rejection diagnostics deliberate

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Raise as a review question until overlap is established; correction is required when control-flow tracing proves that the same entity and cause are emitted more than once.`.
- Judgment: When cause-specific, per-item, fallback, or aggregate rejection paths may report the same event, prove the paths mutually exclusive or make deduplication and distinct-cause reporting explicit.
- Reviewer intent: Prevent one rejection from producing repeated or ambiguous diagnostics while preserving messages that represent distinct causes, entities, audiences, or scopes.
- Desired quality: Deterministic, non-duplicative diagnostic output that identifies each intended entity-and-cause pair and supports stable test oracles.
- Rationale: Repeated output can make one failure resemble several, obscure the operative cause, and destabilize dump-count expectations. Deduplication must not suppress a necessary fallback or a deliberately separate cause or summary. The available current-source records do not verify the questioned overlap, so the concern remains a narrow review question until control-flow tracing demonstrates duplication.
- Scope: Array-remap analysis paths in which cause-specific or per-item rejection reporting may overlap a generic fallback or post-loop aggregate report for the same entity during one invocation.
- Applies by paths: `**/*array*remap*.cc`, `hcc1/ipa-array-remap.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `IPA`
- Applies by keywords: `dump_printf`, `dump_printf_loc`, `loop_last`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Trace one rejected entity through cause-specific helpers, per-item branches, fallback branches, and post-loop aggregate paths; enumerate every diagnostic side effect.
  - Construct a truth table for the reporting predicates, including whether multiple predicates can hold for the same entity and cause.
  - Run or create a focused input that reaches each potentially overlapping path and count emitted records by entity and reason.
  - Exercise a path where a helper records failure state without emitting output, ensuring that a required downstream diagnostic remains.
  - If paths overlap, verify either a shared deduplication key or intentionally distinct reason codes with deterministic ordering.
  - Exercise genuinely different causes and separate aggregate summaries to ensure deduplication does not silence them.
  - Use exact-count dump tests when pattern presence alone would not detect accidental duplicates.
- Counterexamples:
  - A cause-specific message and a deliberately separate aggregate summary serve different audiences or scopes.
  - A helper records rejection state but emits no message, so a downstream diagnostic remains necessary.
  - Two diagnostics intentionally encode different actionable causes and the output and tests distinguish those causes.
  - Control-flow analysis proves the reporting predicates mutually exclusive, making added deduplication redundant.
- Taste dimensions: `diagnostic_precision`, `reuse_existing_abstractions`, `test_oracle_quality`
- Source intents: `hgcc-plugin:64799:9a9c710f_1c5a22f2`, `hgcc-plugin:64799:c91768be_3ec2e67e`
- Related cards: `HG-EXP-215DE618E68BA383`, `HG-EXP-29D3936C66A67B49`, `HG-EXP-57A8A8F0863D4A69`, `HG-EXP-ADDECB7C0B04E447`, `HG-EXP-E56D5FBB44832FF8`

## `HG-EXP-87BA26BF251B63D6` - Treat blanket unused suppression as a diagnostic-hygiene smell

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Expected diagnostic-hygiene cleanup, but not presented as a correctness blocker.`.
- Judgment: An unused-suppression annotation introduced by a blanket declaration rewrite is a review smell: remove it from a static helper only after all relevant compilation contexts establish that the helper is used, and retain it where a header-defined helper may legitimately be unreferenced.
- Reviewer intent: Keep unused-suppression annotations semantically honest so useful diagnostics remain enabled for helpers that are expected to be referenced.
- Desired quality: Annotations that accurately describe per-translation-unit usage and do not conceal newly dead code.
- Rationale: Mechanical suppression can misdescribe expected use and hide future dead-code regressions, while indiscriminate removal can create legitimate warnings for header-local definitions. The frozen current-source snapshot contains no exact macro or helper hit, so local macro semantics and translation-unit coverage must be established rather than inferred from upstream practice.
- Scope: Header-defined static helpers affected by the same mechanical annotation rewrite, with application limited to compilation contexts whose inclusion and usage can be inspected.
- Applies by paths: `hclog/hygon-logger.h`, `hclog/**/*.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `STATIC_UNUSED`, `preprocess_format`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Inspect the annotation's local macro definition to determine exactly which warning or attribute it controls.
  - Use symbol search and build metadata to enumerate every translation unit that receives the static header definition and determine whether each one references it.
  - Review the surrounding diff for a blanket replacement of static declarations and inspect every affected helper individually.
  - Compile representative translation units with unused-function diagnostics enabled both before and after removing the suppression.
- Counterexamples:
  - A static helper defined in a shared header may be called by one translation unit but legitimately unused in another; a single observed caller does not justify removing suppression everywhere.
  - A declaration whose suppression macro has no unused-warning semantics is not covered merely because the macro name looks similar.
- Taste dimensions: `diagnostic_precision`
- Source intents: `hgcc:62519:f7c99360_279fbd8a`
- Related cards: `HG-EXP-078CBED7D3D46238`, `HG-EXP-AEEBAD36FA7CBD04`

## `HG-EXP-93E305430DE1A645` - Surface the recorded reason in inliner failure diagnostics

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Concrete diagnostic-improvement recommendation for this patch shape, conditional on a valid stored reason and a suitable formatter.`.
- Judgment: When an inliner diagnostic handles an edge whose \`inline_failed\` value identifies the rejection, use an available reason formatter to report that value; do not infer fatal severity from the name \`CIF_FINAL_ERROR\` alone.
- Reviewer intent: Have an inliner failure diagnostic report the specific reason already recorded on the call edge instead of replacing it with a generic or severity-laden label.
- Desired quality: Accurate, cause-specific inliner diagnostics without unsupported severity language.
- Rationale: The reviewed branch retained a full edge failure value while testing its broader final-error class. The reviewer requested rendering the stored value through the available failure-string helper, and the author confirmed that the fatal wording was a typo and that final was only part of the code name. The supplied current-source excerpt shows only an assignment to \`inline_failed\`; it does not establish a current formatter, diagnostic branch, or output mechanism.
- Scope: Inliner diagnostic branches that classify a rejection through \`CIF_FINAL_ERROR\` while retaining a fuller \`inline_failed\` value on the same edge; formatter availability must be checked in the targeted revision.
- Applies by paths: `gcc/ipa-inline*.cc`, `gcc/ipa-inline.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `DIAGNOSTICS`
- Applies by keywords: `inline_failed`, `CIF_FINAL_ERROR`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the changed diagnostic branch and confirm that \`inline_failed\` has a valid value on every path before it is formatted.
  - Inspect the targeted revision for a supported mapping from the stored failure value to text, and verify that the full value rather than only its broad class is supplied.
  - Compare each modified output form with the recorded rejection cause and confirm that the rendered reason is actually included.
  - Remove any fatal-severity characterization derived only from the spelling of \`CIF_FINAL_ERROR\` unless a separate condition establishes that severity.
- Counterexamples:
  - A branch that establishes one precise cause and has no reliable stored failure value can use a direct, accurate literal.
  - If the stored value can be unset or stale at the diagnostic point, establish or guard that invariant instead of printing it blindly.
- Taste dimensions: `diagnostic_precision`
- Source intents: `hgcc:64095:366959ba_e7b62fc5`
- Related cards: `HG-EXP-449F40F151D3C169`, `HG-EXP-7D2A5248378DA03F`, `HG-EXP-F82700F233EF1561`, `HG-EXP-FB1EA112B3E5F870`

## `HG-EXP-A4EF0632BA3328FE` - Classify outcome-bearing optimization dumps consistently

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Direct diagnostic-consistency request covering the pass's outcome-bearing dump output.`.
- Judgment: Give result-bearing dump records a stable category that distinguishes performed transformations from missed opportunities; do not force neutral IR or structural traces into either outcome.
- Reviewer intent: Make pass dumps distinguish successful transformations from rejected opportunities while leaving structural debug output in an appropriate neutral category.
- Desired quality: Consistent, filterable optimization diagnostics that support both human diagnosis and stable test oracles.
- Rationale: Unclassified result messages obscure whether a candidate was transformed, rejected, or merely described, making dumps harder to scan and tests less discriminating. The current-source record has no exact hit, and the available checklist supports clear dump-based oracles but does not establish this particular label vocabulary.
- Scope: Result-bearing dump messages emitted by a single optimization pass and consumed by developers or dump-based tests.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/tree-reference-argument-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `GIMPLE`, `SSA`
- Applies by keywords: `opt:`, `miss:`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Inventory changed dump-emission sites and classify each as successful transformation, rejected opportunity, or neutral structural information.
  - Run one input that transforms and one that is rejected; verify that their result records carry distinct, stable categories.
  - Update or add dump assertions that independently detect a success and a miss instead of accepting any shared message fragment.
  - Verify that raw statements, CFG descriptions, and other neutral traces are not mislabeled as optimization outcomes.
- Counterexamples:
  - A raw GIMPLE statement printed solely for structural debugging need not be labeled as either a success or a miss.
  - An unconditional pass-start banner is not an optimization result.
  - A diagnostic framework that already encodes outcome in structured metadata need not duplicate the category in free-form text.
- Taste dimensions: `diagnostic_precision`, `local_consistency`, `test_oracle_quality`
- Source intents: `hgcc:59504:c392656f_54d254de`
- Related cards: `HG-EXP-037F46453C65CDC9`, `HG-EXP-A6147B64A00A58AD`

## `HG-EXP-A6147B64A00A58AD` - Distinguish pass non-applicability from a missed opportunity

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory diagnostic cleanup; request a change when non-applicability is reported as a missed optimization, but do not treat it as a transformation-correctness blocker.`.
- Judgment: A loop pass should not emit a missed-optimization record from an early return reached before any real loop or candidate is available; reserve miss records for opportunities the pass actually assessed and rejected.
- Reviewer intent: Protect optimization-reporting signal by separating cases with no candidate from candidates that were assessed and rejected.
- Desired quality: Accurate optimization diagnostics in which actionable rejection reasons are not obscured by non-applicability noise.
- Rationale: Reporting non-applicability as a miss misrepresents pass behavior and makes legality, profitability, and target rejections harder to find. Frozen current-source verification found no exact upstream match, so this lesson does not establish a GCC-wide diagnostic convention.
- Scope: Early-return paths in C++ loop-optimization passes before a real loop or optimization candidate is discovered. Excludes paths that assessed a candidate and rejected it for legality, profitability, or target support.
- Applies by paths: `hcc1/tree-ssa-loop-array-widen-compare.cc`, `hcc1/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `LOOP`
- Applies by keywords: `dump_printf_loc`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace each missed-optimization emission backward and verify that loop discovery and candidate assessment occurred before it.
  - Run the pass on one function with no real loop and one loop rejected by an actionable constraint; confirm that only the assessed candidate produces a missed-optimization record.
  - Verify that suppressing the record does not remove the early return or suppress rejection reasons emitted after candidate analysis.
- Counterexamples:
  - A real loop reaches candidate analysis and is rejected for a legality, profitability, or target constraint; a missed-optimization record with that reason is appropriate.
  - A debug or summary note explicitly describing pass non-applicability is not a missed-opportunity claim and need not be removed.
- Taste dimensions: `diagnostic_precision`
- Source intents: `hgcc-plugin:63292:f3ad032c_439766b3`
- Related cards: `HG-EXP-271323319E1D980C`, `HG-EXP-A4EF0632BA3328FE`, `HG-EXP-ADDECB7C0B04E447`, `HG-EXP-DE8C00FE00131FEF`

## `HG-EXP-A81CE61D5E604160` - Keep Paired Rejection Diagnostics Semantically Aligned

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory minor semantic-consistency request: require equivalent reasons only for the same event when no documented audience, verbosity, or summary distinction applies; do not require identical wording.`.
- Judgment: When the same optimization-rejection event is emitted through both structured logging and legacy dump channels, make each channel convey the same specific cause; wording and supplemental detail may differ, and a documented concise-summary contract may instead lead reliably to the detailed reason.
- Reviewer intent: Preserve the same actionable, branch-specific rejection cause in every supported diagnostic channel that reports one optimization event.
- Desired quality: Consistent and actionable rejection explanations across structured logging and legacy dump output.
- Rationale: If only one channel identifies the actual failure, diagnosis depends on which output a developer enables and another channel may appear generic or misleading. Semantic alignment applies only to emissions for the same event and does not require byte-for-byte text or identical presentation for distinct audiences. Current-source searches found no exact plugin API hit, and the resulting legacy text was not available, so the lesson remains narrow.
- Scope: Paired structured-log and legacy-dump emissions for the same rejection event in a changed GIMPLE or SSA reference-argument-promotion branch.
- Applies by paths: `hcc1/tree-*argument-promotion*.cc`, `hcc1/tree-reference-argument-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`
- Applies by keywords: `HCLOG`, `dump_file`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect every diagnostic call in the changed rejection branch and identify the reason-bearing information emitted by each channel.
  - Trigger the rejection with each supported output mode and compare whether the same branch-specific cause is observable.
  - If the channels differ, verify that the patch or surrounding contract documents an audience, verbosity, or formatting reason for the difference.
  - For each changed rejection branch, map both emissions to their controlling condition and compare the semantic failure reason and relevant operands they report.
  - Exercise a case that reaches the rejection with both channels enabled, capture both outputs, and verify that neither channel substitutes a generic reason for the specific failure.
  - Allow channel-specific prefixes, locations, and detail, but reject wording that contradicts or omits the branch's actual reason.
  - Search analogous rejection paths in the same pass for the same generic-versus-specific mismatch.
- Counterexamples:
  - Two messages for different rejection events need not use identical reasons merely because they occur in the same pass.
  - A deliberately concise user diagnostic and a detailed developer dump may differ when both remain sufficient for their intended audiences.
  - The two emissions describe different events or different stages of processing despite being adjacent in the source.
  - One channel is intentionally a concise summary and links or leads to a detailed reason available through the other channel.
  - Byte-for-byte wording differs while both messages still communicate the same specific cause and neither is misleading.
- Taste dimensions: `diagnostic_precision`, `local_consistency`
- Source intents: `hgcc-plugin:64145:a94efae9_7075626c`, `hgcc-plugin:64145:b199d283_e8fc378e`
- Related cards: `HG-EXP-271323319E1D980C`, `HG-EXP-D2B6F074F45B4357`, `HG-EXP-E56D5FBB44832FF8`, `HG-EXP-F7B1CB1208E6E847`

## `HG-EXP-A8897730355D4D0F` - Match elaborated class keys to the declared type

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Focused corrective request after the canonical class key is verified.`.
- Judgment: When a declaration explicitly uses an elaborated type specifier for a known C++ type, match the canonical declaration's class key; limit the edit to the use-site spelling unless a separate semantic change is justified.
- Reviewer intent: Keep explicit type spellings faithful to the canonical declaration so readers are not given conflicting type-kind cues.
- Desired quality: Focused C++ declarations whose elaborated class key matches the known type declaration without changing program logic.
- Rationale: Matching the explicit class key removes a misleading local inconsistency even where the language accepts the alternate spelling. Frozen upstream verification found no exact API hit, and the available authority establishes only general declaration consistency, so the lesson is limited to the verified use pattern rather than treated as a broad legality rule.
- Scope: Explicit pointer declarations for the known loop-analysis class in the plugin's C++ implementation; not aliases or type definitions.
- Applies by paths: `hcc1/*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `loop`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the canonical definition or forward declaration of the named type and record whether it is declared with \`class\` or \`struct\`.
  - Inspect nearby declarations of the same type and verify the proposed use-site spelling follows the established form.
  - Compile the affected translation unit with its normal warning configuration after changing only the elaborated class key.
  - Confirm that the variable name, pointer type, initialization, and control-flow behavior are unchanged.
- Counterexamples:
  - A typedef or alias that cannot legally be introduced by the proposed elaborated specifier is not covered.
  - Changing the actual type definition from \`struct\` to \`class\` can alter default member or base access and is not a spelling-only application of this lesson.
  - If the canonical declaration cannot be located, asserting that one class key is required is unsupported.
- Taste dimensions: `diagnostic_precision`, `explicit_invariants`
- Source intents: `hgcc-plugin:63210:37935e0a_fff6a260`

## `HG-EXP-ADDECB7C0B04E447` - Gate transformation diagnostics on the result they describe

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required`.
- Judgment: Emit a distribution-success dump message only when the pass produced the loops or calls reported by that message; a different mutation must not reuse the same diagnostic gate.
- Reviewer intent: Keep pass dump messages truthful by gating each success message on the transformation output named in that message.
- Desired quality: Diagnostics that accurately identify what the pass produced and never report unrelated mutations as distribution success.
- Rationale: A generic changed condition can print a distribution message with zero distribution outputs when only an auxiliary transformation occurred, misleading debugging and optimization analysis.
- Scope: Result-specific dump output in a loop-distribution pass with an independent tiling outcome. The exact current condition was not found in the frozen upstream snapshot.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `LOOP`
- Applies by keywords: `pass_loop_distribution`, `dump_printf`, `dump_printf_loc`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify every value interpolated into the message and prove that its gating condition implies the reported output exists.
  - Run representative tiling-only and distribution-producing cases with the pass dump enabled; compare emitted messages and output counts.
  - Check that a generic mutation message, if desired, is worded to cover all transformations rather than borrowing a result-specific success message.
  - Verify combined outcomes report each transformation once without suppressing or duplicating messages.
- Counterexamples:
  - The message explicitly and accurately reports both tiling and distribution outcomes.
  - A generic message states only that the pass changed the IR and makes no claim about generated loops or calls.
  - The auxiliary path cannot reach the diagnostic condition by construction, and that exclusion is locally evident.
- Taste dimensions: `diagnostic_precision`
- Source intents: `hgcc:65329:953e583b_906ff556`
- Related cards: `HG-EXP-0CCAD57EF18670B1`, `HG-EXP-29D3936C66A67B49`, `HG-EXP-57A8A8F0863D4A69`, `HG-EXP-836793790F16A56F`, `HG-EXP-A6147B64A00A58AD`, `HG-EXP-E56D5FBB44832FF8`

## `HG-EXP-AE2B9DCA6461C7A9` - State invariant failure without incidental indices

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Treat as a required cleanup only for this evidenced summary shape; require a demonstrated disambiguation need before retaining incidental indices.`.
- Judgment: For a summary emitted when an exiting block fails invariantness analysis, state that the block contains loop-variant computation; omit basic-block and loop indices unless the summary needs them to distinguish otherwise ambiguous failures.
- Reviewer intent: Protect user-facing optimization rejection summaries from formatting noise while preserving identifying detail where debugging actually requires it.
- Desired quality: A concise, grammatical summary that states the failed loop-invariance condition and remains stable across incidental basic-block or loop numbering.
- Rationale: The failed condition explains why the transformation was skipped. Internal indices increase noise and make output sensitive to incidental numbering, while detailed diagnostic output remains the appropriate place for localization data.
- Scope: Summary-level diagnostics around loop-invariance rejection in Tree SSA optimization code. Detailed dumps and diagnostics that need entity identity are outside scope. The frozen upstream snapshot contains no exact project API hit, so this card does not claim a current upstream implementation or convention.
- Applies by paths: `gcc/tree-ssa-multi-exit-liim.cc`, `gcc/tree-ssa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `LOOP`, `SSA`
- Applies by keywords: `evaluate_invariantness`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the summary emitted on the invariantness-failure branch and verify that its rendered text is one grammatical sentence naming the failed condition.
  - Using the patch's reproducer or an existing focused test, trigger the rejection and capture the rendered summary rather than judging only the format string.
  - For every removed identifier, determine whether two failures in the same output could become indistinguishable; retain or move identifiers to detailed output when necessary.
  - Search diagnostic scans and expected-output tests for the old wording and update any oracle that intentionally covers this summary.
- Counterexamples:
  - A detailed dump enumerating several exiting blocks needs block or loop identifiers to localize each result.
  - A summary covering multiple otherwise identical failures may need stable entity names or identifiers to distinguish them.
  - Removing indices is unsupported when no detailed output or surrounding context identifies the rejected entity.
- Taste dimensions: `diagnostic_precision`, `explicit_invariants`
- Source intents: `hgcc:64108:0293b2cb_29424157`
- Related cards: `HG-EXP-29D3936C66A67B49`, `HG-EXP-3B9D2BD0E3781318`, `HG-EXP-BD82F3497D9465E1`, `HG-EXP-E418A1F8B0B1697F`

## `HG-EXP-AEBD4F63B43F9FE1` - Tie loop-bound rejection text to the failed relation

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Require a clear wording correction for the touched rejection path; review any algorithmic or eligibility change separately as a correctness change.`.
- Judgment: When a loop optimization rejects a candidate because an arithmetic relation between bounds fails, describe the unsupported relation or bound form in terms a reader can connect to the loop, without implying that rejected cases are supported.
- Reviewer intent: Make a missed-optimization reason identify the specific loop-bound eligibility check that failed.
- Desired quality: Clear rejection text that distinguishes a failed arithmetic bound relation from unrelated conditional-branch failures.
- Rationale: A generic asymmetry label does not reveal which property the pass tested and may be confused with branch topology. More mathematical wording is not necessarily clearer, so each revision must be checked against the controlling predicate and understandable without surrounding implementation details.
- Scope: Diagnostic wording on a loop condition-branch rejection whose immediate guard tests an arithmetic relation between bounds; excludes unrelated rejection paths and behavioral changes to the eligibility rule.
- Applies by paths: `hcc1/tree-ssa-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `LOOP`
- Applies by keywords: `HCLOG`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the guard immediately controlling the diagnostic and identify whether it tests a bound relation, branch topology, or another property.
  - Derive at least one accepted and one rejected bound pair from the predicate.
  - Replace generic nouns with the stable program property proved by the guard, then read the message without surrounding source to verify that it remains intelligible.
  - Exercise or reason through a bound-relation failure and an unrelated conditional-branch failure to ensure the message distinguishes them.
  - Review every wording revision against the predicate rather than accepting added detail by itself.
  - Confirm that a wording-only correction neither changes the guard nor claims support for asymmetric or otherwise rejected cases.
- Counterexamples:
  - A broader unsupported-bound description is sufficient when it is accurate and the implementation cannot expose a more specific stable relation.
  - A high-level summary can remain when a precise subordinate reason identifies the failed bound check.
  - A branch-topology rejection should describe that topology rather than being relabeled as a bound-relation failure.
  - Improving the diagnostic does not by itself justify changing transformation eligibility.
  - Internal debug text paired immediately with a precise structured reason need not duplicate every arithmetic detail.
  - Stable user-facing terminology is preferable to exposing fragile implementation details.
- Taste dimensions: `diagnostic_precision`, `focused_patches`
- Source intents: `hgcc-plugin:64082:08ff65af_6847088f`, `hgcc-plugin:64082:78aa58c4_387b63dc`
- Related cards: `HG-EXP-271323319E1D980C`, `HG-EXP-449F40F151D3C169`, `HG-EXP-7C5F4EB90FA5D877`, `HG-EXP-D2B6F074F45B4357`, `HG-EXP-DE8C00FE00131FEF`, `HG-EXP-E3A7ABB8395521D8`, `HG-EXP-F7B1CB1208E6E847`

## `HG-EXP-AEEBAD36FA7CBD04` - Remove locals only after whole-function use analysis

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory cleanup nit unless a warning or abandoned correctness path makes the issue substantive.`.
- Judgment: A newly added local with no reads or writes anywhere in its complete function is dead state and should be removed. Absence from one branch or excerpt is insufficient evidence.
- Reviewer intent: Keep compiler-pass functions free of dead local state while requiring complete evidence before declaring a variable unused.
- Desired quality: Warning-free, uncluttered code whose declarations reflect actual data flow.
- Rationale: An unused local can trigger diagnostics and suggest abandoned control-flow logic without affecting behavior. Whole-function analysis prevents a cleanup request from overlooking references in another branch or configuration.
- Scope: A local declaration in a loop instruction-counting helper after complete-function use analysis. Frozen upstream occurrences of the same identifier are declared, assigned, and read in another implementation context; they demonstrate a negative near-match rather than verifying deadness in the historical helper.
- Applies by paths: `hcc1/tree-*precunroll.cc`, `hcc1/tree-small-loop-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `after_exit`, `estimate_loop_insn_num`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the declaration and enumerate every reference within the complete function, including conditionally compiled branches and macro-mediated uses.
  - Classify each reference as a read, write, address escape, or diagnostic-only use; require zero references beyond the declaration before calling the local dead.
  - Build the touched translation unit with the project's normal warnings and confirm whether the declaration produces an unused-variable diagnostic.
  - After removal, run the focused pass tests and inspect nearby control-flow logic to ensure the declaration was not evidence of an unfinished required computation.
- Counterexamples:
  - The variable is used in a branch outside the displayed excerpt, so local absence from one block does not establish deadness.
  - A conditionally compiled reference is active in a supported configuration and must be included in the use analysis.
  - The same identifier is declared, assigned, and read in another function; that occurrence is live and says nothing about the reviewed declaration.
- Taste dimensions: `diagnostic_precision`, `dead_state_hygiene`
- Source intents: `hgcc-plugin:63219:2ac76402_ba6f1244`
- Related cards: `HG-EXP-0F3E2D240CE5C0BE`, `HG-EXP-87BA26BF251B63D6`

## `HG-EXP-BD82F3497D9465E1` - Do not repeat diagnostic classification in message text

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Treat removal as required when the label merely duplicates logger metadata; retain it when review of the rendered output demonstrates an independent semantic or structural role.`.
- Judgment: When diagnostic metadata already identifies an entry as a suggestion or analysis result, begin the message with the condition or action; remove a standalone classification label that adds no meaning.
- Reviewer intent: Keep suggestion text focused on the condition and action when the logging channel already supplies its classification.
- Desired quality: Natural, concise, actionable diagnostic text without a redundant leading category label.
- Rationale: Repeating a category already conveyed by the log level delays the useful content and can make the remaining sentence read like a fragment. Classification words remain appropriate when they contribute semantic meaning rather than duplicating metadata.
- Scope: Suggestion text emitted for Tree SSA loop-analysis results where the logging framework already supplies classification. The frozen upstream snapshot contains no exact project API hit, so the judgment remains project-local and historical.
- Applies by paths: `gcc/tree-ssa-multi-exit-liim.cc`, `gcc/tree-ssa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `LOOP`, `SSA`
- Applies by keywords: `Analysis`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the logging call's level or category metadata and determine whether it already classifies the message.
  - Remove the proposed leading label and read the complete rendered message to verify that it still states both the triggering condition and the suggested action.
  - Exercise the existing low-invariant-ratio path with the patch's reproducer and capture the actual output, including logger-provided prefixes.
  - Search source and diagnostic-output tests for the full old string so that intentional oracles remain synchronized.
- Counterexamples:
  - The word is the grammatical subject of a sentence, such as an explicit statement that an analysis failed, rather than a detachable label.
  - A plain-text output channel supplies no category metadata and needs a heading to distinguish suggestions from errors.
  - A structured report uses the label to delimit a section containing multiple subordinate messages.
- Taste dimensions: `diagnostic_precision`, `reuse_existing_abstractions`
- Source intents: `hgcc:64108:0adc17ee_07eeed5a`
- Related cards: `HG-EXP-215DE618E68BA383`, `HG-EXP-3B9D2BD0E3781318`, `HG-EXP-AE2B9DCA6461C7A9`, `HG-EXP-E418A1F8B0B1697F`

## `HG-EXP-C63141FE99C79062` - Explain non-obvious dump-stream buffering changes

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: When code deliberately changes buffering on a dump or diagnostic stream and its purpose is not self-evident, document the operational reason at the point where the policy is set.
- Reviewer intent: Ask why a dump or diagnostic stream deliberately changes buffering and require a point-of-use explanation when the operational reason is not evident.
- Desired quality: Maintainable diagnostic I/O whose latency policy, debugging purpose, and potential cost are recognizable to later readers.
- Rationale: Buffering affects when diagnostic output becomes observable and may affect I/O cost. Without an explanation, a maintainer can mistake an intentional debugging policy for an accidental call. Current authoritative material describes GCC dump infrastructure but does not establish the specific unbuffered policy, and the frozen source search found no exact API hit, so this remains an advisory lesson rather than a current-source invariant.
- Scope: Non-obvious buffering-policy changes in GCC dump or diagnostic stream setup; ordinary self-explanatory I/O is excluded.
- Applies by paths: `gcc/dumpfile.cc`, `gcc/*dump*.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`
- Applies by keywords: `dump_file`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify added or modified operations that set buffering immediately after a dump or log stream is opened, and compare the stream's before-and-after visibility behavior.
  - Inspect the adjacent explanation and verify that it states the operational purpose of the policy rather than merely restating the operation.
  - Assess whether the explanation acknowledges relevant latency or performance implications and avoids promising behavior not implemented by the code.
- Counterexamples:
  - Ordinary buffered output whose policy is unchanged does not need a new buffering comment.
  - A well-named local abstraction that already makes the unbuffered debugging purpose unambiguous may make a duplicate point-of-use comment redundant.
- Taste dimensions: `diagnostic_precision`, `evidence_for_cost_decisions`
- Source intents: `hgcc:61074:6a650a0f_7f2f89c5`
- Related cards: `HG-EXP-BDE02B8BAFBBE4B5`, `HG-EXP-C247DF7692156A35`, `HG-EXP-E13323110BEE3698`

## `HG-EXP-CFCCBE92DBD7A9F8` - Spell compiler option tokens exactly

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory_nit`.
- Judgment: An option name in a comment or diagnostic should exactly match the compiler token it describes; when checking mode is intended, use -fchecking rather than a lookalike spelling.
- Reviewer intent: Verify option-like tokens in comments and diagnostics against the actual compiler option so maintenance searches and failure explanations resolve to the intended validation mode.
- Desired quality: Accurate, searchable compiler-option terminology in comments and diagnostic text.
- Rationale: A misspelled option misdirects maintainers and defeats exact searches for the mode associated with a failure. Frozen upstream verification found no exact candidate API hit, while authoritative evidence supports precise option and diagnostic documentation only at a general level, so this remains a narrow plugin-text judgment.
- Scope: Plugin comments or diagnostic text edited in the same patch shape that purport to name GCC checking mode.
- Applies by paths: `plugin/hcc1/**/*.cc`, `plugin/hcc1/**/*.h`, `plugin/hcc1/ipa-array-data-relayout.cc`
- Applies by languages: `c++`, `gcc-option`
- Applies by ir: `NONE`
- Applies by keywords: `-fchecking`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Extract every option-like token from added or modified comments and diagnostics and compare it character-for-character with the option accepted by the relevant invocation or configuration.
  - Search the changed subtree for both the correct token and the suspected misspelling to find analogous touched occurrences.
  - Verify that the edit changes terminology only and does not silently alter checking behavior.
- Counterexamples:
  - Do not replace a different, valid option merely because its name resembles -fchecking.
  - A test intentionally quoting an invalid option to exercise an error path must preserve that invalid spelling.
  - Identifiers that are not claims about a compiler option require separate naming analysis.
- Taste dimensions: `diagnostic_precision`, `focused_patches`
- Source intents: `hgcc:61656:da6cf190_9edf5a52`
- Related cards: `HG-EXP-215DE618E68BA383`, `HG-EXP-7EDE44CC305F0FBD`, `HG-EXP-E77B27B94EF03A7D`

## `HG-EXP-D2B6F074F45B4357` - Match diagnostic number to selection cardinality

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Require a wording correction for a touched diagnostic once branch cardinality is established; do not infer an executable defect from number alone.`.
- Judgment: At a failure point that attempts to select at most one object, use singular terminology consistently across diagnostics reporting that same outcome.
- Reviewer intent: Make a failed selection report the same cardinality and meaning through every diagnostic channel at that decision point.
- Desired quality: Optimization diagnostics whose singular or plural terminology matches the operation and remains locally consistent.
- Rationale: A plural form at a single-object selection point can imply a different operation from a neighboring singular message. The supplied current-source record is only a no-exact-API result, and the authoritative material establishes dump infrastructure rather than this wording, so the lesson does not prescribe terminology for other diagnostics.
- Scope: Optimization-pass failure branches that select at most one predicate and report the same outcome through multiple local diagnostic streams.
- Applies by paths: `**/tree-ssa-*.cc`, `hcc1/tree-ssa-enhancement-loop-unswitch.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `LOOP`, `SSA`
- Applies by keywords: `HCLOG`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the failure branch to determine whether it seeks one object, any member of a collection, or multiple objects.
  - Compare every log or dump message emitted for the same branch and identify singular/plural disagreement.
  - Reach the failure branch in an affected test or dump and inspect the exact emitted message.
  - Confirm that the wording-only edit leaves the selection predicate and return path unchanged.
- Counterexamples:
  - The failure genuinely reports a collection of multiple predicates.
  - Two nearby messages describe different stages or cardinalities despite sharing a noun.
  - Plural wording is required by a stable external diagnostic contract that this patch is not changing.
- Taste dimensions: `diagnostic_precision`, `local_consistency`
- Source intents: `hgcc-plugin:63097:275a0939_6db2470c`
- Related cards: `HG-EXP-07AD8B640E0E1017`, `HG-EXP-A81CE61D5E604160`, `HG-EXP-AEBD4F63B43F9FE1`

## `HG-EXP-D3A22899CE1FD525` - Use category-consistent punctuation in complete missed messages

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Minor review question; require a literal terminator only when current same-category evidence establishes it.`.
- Judgment: A newly added complete missed-optimization sentence should end with the terminator used by comparable messages in that local output category; determine the character from current neighbors rather than assuming every diagnostic uses a period.
- Reviewer intent: Make complete missed-optimization messages visibly finished and consistent with comparable messages in their local output category.
- Desired quality: Readable, polished diagnostic output whose sentence endings convey a consistent local structure.
- Rationale: The historical evidence disagrees on the literal mark for missed messages, and the frozen upstream search found no exact implementation hit. It supports checking for category-consistent terminal punctuation, but not imposing one character across all dump output.
- Scope: New complete missed-optimization messages within a single target loop-alignment diagnostic family.
- Applies by paths: `gcc/config/i386/i386-features.cc`, `gcc/config/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `LOOP`, `TARGET`
- Applies by keywords: `MSG_MISSED_OPTIMIZATION`
- Applies by change_kinds: `implementation`
- Checks:
  - Reconstruct the complete emitted message from all concatenated string fragments and decide whether it is a full sentence or a fragment.
  - Compare its category and terminator with neighboring complete messages from the same output family, excluding labels, metrics, and headers.
  - Exercise the focused dump path and verify that exactly one intended terminator appears before the newline.
  - Search tests for the exact text and update an oracle only when the punctuation change is intentional.
  - Because current verification found no exact hit, inspect the live local implementation rather than treating historical punctuation as a current global convention.
- Counterexamples:
  - A string is an incomplete fragment joined to later text.
  - A diagnostic is a label, heading, metric line, or machine-readable token with an established non-sentence format.
  - A different diagnostic category deliberately uses a different terminator.
  - Externally stable output must remain unchanged unless compatibility and test updates are part of the patch.
- Taste dimensions: `diagnostic_precision`, `local_consistency`
- Source intents: `hgcc:60757:7e3b23c4_994a400f`
- Related cards: `HG-EXP-128A21936DEE9466`, `HG-EXP-7EDE44CC305F0FBD`, `HG-EXP-E77B27B94EF03A7D`

## `HG-EXP-DE8C00FE00131FEF` - Use unsupported-loop wording for a combined IV guard

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Direct local wording request with proposed replacement text; no broader diagnostic policy is evidenced.`.
- Judgment: When one guard rejects several unavailable induction values or a nonconstant step, describe the aggregate rejection as an unsupported loop shape rather than referring to unspecified expectations.
- Reviewer intent: Describe the combined loop-form rejection as an unsupported loop shape rather than as induction information that fails unspecified expectations.
- Desired quality: A clear rejection message at the same level of specificity as the combined guard.
- Rationale: The reviewed guard combines several induction-information checks behind one rejection. The requested generic loop-shape wording matches that combined condition without inventing a single narrower cause. The source does not establish a diagnostic policy for other guards or loop passes.
- Scope: Combined induction-information guards in array-widening loop-pass implementations that emit a rejection message before returning false.
- Applies by paths: `hcc1/tree-ssa-loop-array-widen-*.cc`, `hcc1/tree-ssa-loop-array-widen-compare.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `GIMPLE`, `LOOP`
- Applies by keywords: `HCLOG_MISS_LOC_DISTANT_AUTO`, `record_loop_iv_info`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate a changed rejection message attached to a combined guard for required induction information.
  - Read every condition in that guard and verify that the message describes the aggregate rejection as an unsupported loop shape rather than an unspecified expectation mismatch.
  - Confirm that the requested wording is not imposed on nearby guards that already state a distinct rejection cause.
- Counterexamples:
  - A nearby guard rejects one known step value or type combination and already names that condition; replacing it with generic loop-shape wording would discard supported detail.
  - A diagnostic outside the combined loop-form guard is not covered merely because it appears in the same pass.
- Taste dimensions: `diagnostic_clarity`
- Source intents: `hgcc-plugin:63292:7f8bcea1_08389e82`
- Related cards: `HG-EXP-271323319E1D980C`, `HG-EXP-A6147B64A00A58AD`, `HG-EXP-AEBD4F63B43F9FE1`, `HG-EXP-E3A7ABB8395521D8`, `HG-EXP-F7B1CB1208E6E847`

## `HG-EXP-E3A7ABB8395521D8` - Keep CFG diagnostics within what their predicate proves

- Lifecycle: `active`; kind: `invariant`; generality: `gcc_domain`; enforcement: `require correction when the diagnostic asserts a CFG property not established by its guard; assess transformation eligibility independently`.
- Judgment: A diagnostic emitted directly because single_pred_p fails must report the failed single-predecessor condition or an unsupported CFG shape; it must not report multiple loop exits unless that path independently establishes the exit count.
- Reviewer intent: Prevent a failed predecessor-cardinality check from being reported as an unproven loop-exit count.
- Desired quality: Control-flow diagnostics whose wording states only CFG facts established on the emitting path.
- Rationale: The supplied definition of single_pred_p tests only whether a basic block has exactly one predecessor. The source discussion gives a CFG in which multiple in-loop paths converge on a latch while the loop still has one exit, so predecessor fan-in alone does not establish multiple exits. The author reported changing the description, but the supplied revision still shows the challenged wording and does not verify a correction.
- Scope: GCC and GCC-derived loop or CFG diagnostics emitted directly from a failed single_pred_p check; excludes diagnostics backed by independent loop-exit analysis.
- Applies by paths: `hcc1/tree-ssa-loop-eliminate-condition-branch.cc`, `hcc1/tree-ssa-loop-*.cc`, `gcc/**/*loop*.cc`, `gcc/**/*cfg*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `DIAGNOSTICS`, `LOOP`
- Applies by keywords: `single_pred_p`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the predicate that directly controls each modified diagnostic and inspect its definition to list the CFG facts it establishes.
  - If wording mentions loop exits, trace the emitting path for an independent exit-edge query or count.
  - Test or reason through a loop with multiple in-loop paths converging on one latch and only one exit, then verify that the message remains true.
  - Review rejection eligibility separately from diagnostic wording; an accurate explanation does not by itself establish support for the CFG shape.
- Counterexamples:
  - A multiple-exit diagnostic is supported when independent exit-edge analysis on the emitting path proves more than one exit.
  - A message that reports multiple predecessors or an unsupported latch shape accurately describes failure of the single-predecessor check.
  - The transformation may still reject a multi-predecessor latch for a separately justified limitation.
- Taste dimensions: `diagnostic_precision`, `predicate_semantics`
- Source intents: `hgcc-plugin:64082:a7695752_3452e2cf`
- Related cards: `HG-EXP-0CCAD57EF18670B1`, `HG-EXP-271323319E1D980C`, `HG-EXP-AEBD4F63B43F9FE1`, `HG-EXP-DE8C00FE00131FEF`

## `HG-EXP-E418A1F8B0B1697F` - Mirror failed dominance predicates in rejection summaries

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Require directionally correct predicate wording for this rejection shape; treat identifier removal as conditional on the remaining output being unambiguous.`.
- Judgment: For a rejection immediately caused by dominated_by_p returning false, phrase the summary as the failed dominance relation in the same operand direction; omit repeated execution reasoning and numeric identifiers unless they disambiguate the subjects.
- Reviewer intent: Make a transformation rejection immediately traceable to the dominance predicate that caused it without burdening the summary with incidental execution detail.
- Desired quality: A short, precise diagnostic that expresses the failed dominance relation in the correct operand direction.
- Rationale: Aligning the message with the rejecting predicate reduces the chance of reversing or obscuring the relation. Current evidence confirms the predicate and its argument convention, but it does not establish the project logger's current wording or a general upstream diagnostic policy.
- Scope: Summary diagnostics directly adjacent to failed dominance checks in Tree SSA loop transformations. It does not govern detailed CFG dumps or failures whose immediate cause is not the dominance predicate.
- Applies by paths: `gcc/tree-ssa-multi-exit-liim.cc`, `gcc/tree-ssa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `DIAGNOSTICS`, `LOOP`, `SSA`
- Applies by keywords: `dominated_by_p`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the rejecting dominated_by_p call and map its basic-block and potential-dominator operands before reviewing the message wording.
  - Verify that the rendered summary states the false relation in the same direction as the call rather than reversing the two blocks.
  - Using the patch's reproducer or an existing focused test, trigger the branch and compare the actual output with the predicate that rejected the transformation.
  - Determine whether removing block identifiers makes multiple reported exit-and-latch pairs ambiguous; retain identifying data or provide detailed output when it does.
- Counterexamples:
  - A diagnostic summarizes several exit-and-latch pairs and needs identifiers to distinguish which relation failed.
  - The rejection combines several predicates, so naming only the dominance relation would hide another necessary cause.
  - Detailed CFG output may repeat operands and identifiers because its purpose is structural debugging rather than a concise summary.
- Taste dimensions: `diagnostic_precision`, `explicit_invariants`
- Source intents: `hgcc:64108:3d661f81_0261b506`
- Related cards: `HG-EXP-29D3936C66A67B49`, `HG-EXP-AE2B9DCA6461C7A9`, `HG-EXP-BD82F3497D9465E1`

## `HG-EXP-E56D5FBB44832FF8` - Match pointer-information dumps to the branch that ran

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory nit requesting operation-accurate dump wording without changing transformation semantics`.
- Judgment: For adjacent pointer-information paths that either duplicate existing metadata or synthesize metadata from a declaration, each branch-local dump should name its own operation; a post-join dump should state only a result common to every reaching path.
- Reviewer intent: Ensure pointer-information diagnostics distinguish duplication from synthesis or describe only a result common to both operations.
- Desired quality: Vectorizer dump output whose wording accurately reflects the operation performed on every path that emits it.
- Rationale: The supplied diff shows one branch copying existing pointer information and an adjacent alternative attempting to create pointer information from an associated declaration. The alternative emits a duplication-labeled dump even though that branch does not perform the duplication call, so the wording can send debugging toward the wrong producer. The reply acknowledges the suggestion, but no supplied follow-up revision verifies new placement or wording. The no-exact-API record is only a search limitation and provides no conclusion about whether the historical diagnostic appears in current source.
- Scope: Vectorizer pointer-information updates with adjacent destination-SSA-gated alternatives for copying existing metadata and constructing it from an associated declaration; excludes paths whose distinct guards or outcomes require separate treatment.
- Applies by paths: `gcc/tree-vect-*.cc`, `gcc/tree-vect-data-refs.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `dump_printf_loc`, `DR_PTR_INFO`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace each added or modified pointer-information dump through its exact control-flow placement and list every path that can emit it.
  - For each emitting path, determine whether existing metadata is copied, metadata is synthesized from a declaration, or no update is established.
  - Compare the dump's verb with the operation on that path; if the dump follows a join, verify that its wording states a postcondition common to every incoming path.
  - Exercise or reason through cases with source pointer information present and absent, and with declaration-based synthesis available and unavailable, then inspect the resulting dump text.
- Counterexamples:
  - A duplication-specific message is accurate when it is confined to the branch that actually copies existing pointer information.
  - A post-join message may use operation-neutral update wording when every reaching path establishes that update.
  - When alternative paths have different guards, failure behavior, or reportable outcomes, separate branch-specific diagnostics are clearer than a forced shared message.
- Taste dimensions: `diagnostic_precision`, `control_flow_alignment`
- Source intents: `hgcc:62809:9e54c91f_b1861cec`
- Related cards: `HG-EXP-0286B1A505E89269`, `HG-EXP-037F46453C65CDC9`, `HG-EXP-0A7A271FF5EFD8F5`, `HG-EXP-26F9799D9E1355A9`, `HG-EXP-29D3936C66A67B49`, `HG-EXP-356D851BE53BDCA2`, `HG-EXP-42F7B34ADF4F752E`, `HG-EXP-57A8A8F0863D4A69`, `HG-EXP-836793790F16A56F`, `HG-EXP-A81CE61D5E604160`, `HG-EXP-ADDECB7C0B04E447`, `HG-EXP-BDE02B8BAFBBE4B5`, `HG-EXP-C247DF7692156A35`, `HG-EXP-E6807E34FA7BF3C9`

## `HG-EXP-E6807E34FA7BF3C9` - Coalesce one uninterrupted dump sequence under one guard

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Tentative, non-blocking cleanup suggestion.`.
- Judgment: Treat adjacent dump emissions with an identical predicate as one guarded region when they form an uninterrupted diagnostic sequence and merging does not change execution point or scope.
- Reviewer intent: Prevent one diagnostic sequence from being fragmented by duplicated control predicates that can drift during maintenance.
- Desired quality: Locally cohesive dump code that expresses one diagnostic emission sequence with one controlling condition.
- Rationale: Repeating the same dump predicate around consecutive pieces of one message obscures their atomic relationship and creates two conditions that can later diverge. Current dump documentation confirms the relevant guard pattern, but no exact source hit demonstrates that the duplication still exists, and the historical context did not show the acknowledged merge.
- Scope: Adjacent detailed dump emissions in loop or SSA pass code with equivalent guards and no intervening control or state change.
- Applies by paths: `gcc/tree-ssa-loop-manip.cc`, `gcc/tree-ssa-loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `LOOP`, `SSA`
- Applies by keywords: `dump_file`, `dump_flags`, `TDF_DETAILS`
- Applies by change_kinds: `implementation`
- Checks:
  - Search the changed hunk for consecutive conditional blocks whose normalized \`dump_file\` and \`dump_flags\` predicates are identical.
  - Verify that no intervening work, early exit, distinct execution point, or required declaration lifetime separates the emissions.
  - If the blocks are merged, run the relevant dump with details enabled and disabled and compare output order, content, and suppression before and after the change.
- Counterexamples:
  - The guards differ by a dump flag or another predicate, so the two emissions intentionally have different visibility.
  - State mutation or an early return occurs between the blocks, making their execution points materially different.
  - Separate scopes intentionally constrain temporary-object lifetime or name visibility.
- Taste dimensions: `diagnostic_precision`, `local_cohesion`
- Source intents: `hgcc:60324:efa2f033_a918509f`
- Related cards: `HG-EXP-26F9799D9E1355A9`, `HG-EXP-29D3936C66A67B49`, `HG-EXP-356D851BE53BDCA2`, `HG-EXP-E56D5FBB44832FF8`

## `HG-EXP-E77B27B94EF03A7D` - Keep diagnostic terminology spelled consistently

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Request a localized correction when the typo is unambiguous; ask for clarification when terminology could be domain-specific or externally stable.`.
- Judgment: For newly edited developer-facing diagnostic prose, correct unambiguous misspellings of established technical terms and keep the vocabulary consistent with adjacent source commentary, without treating syntax-sensitive or compatibility-stable tokens as prose.
- Reviewer intent: Prevent developer-facing output from introducing misspelled or inconsistent names for established compiler concepts.
- Desired quality: Accurate, comprehensible, and searchable dump and diagnostic prose.
- Rationale: A misspelled technical term makes output harder to understand and search and creates two spellings for one concept. The frozen upstream search found no exact implementation hit, so this supports a narrow text-review lesson rather than a claim about current GCC output.
- Scope: New or modified target-backend dump and diagnostic prose that uses an established control-flow term.
- Applies by paths: `gcc/config/i386/i386-features.cc`, `gcc/config/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `DIAGNOSTICS`, `TARGET`
- Applies by keywords: `comtinuous`
- Applies by change_kinds: `implementation`
- Checks:
  - Isolate added or changed human-facing string literals and distinguish their prose from identifiers, option names, and specified output tokens.
  - Search the affected subsystem for both the questioned spelling and the established spelling, and compare adjacent comments that name the same concept.
  - Exercise the focused dump or diagnostic path and confirm that the corrected term appears while placeholders, quoting, and newline behavior remain unchanged.
  - Treat the frozen-source no-hit record as a limitation and verify the current local wording directly before requesting a correction.
- Counterexamples:
  - An intentionally misspelled token is quoted to reproduce user input or a test fixture.
  - An identifier, option, or compatibility-stable machine-readable token must not be renamed merely to improve prose style.
  - Two similar words denote different technical concepts in the local subsystem.
- Taste dimensions: `diagnostic_precision`, `local_consistency`
- Source intents: `hgcc:60757:2742f5dd_64563c69`
- Related cards: `HG-EXP-128A21936DEE9466`, `HG-EXP-7EDE44CC305F0FBD`, `HG-EXP-CFCCBE92DBD7A9F8`, `HG-EXP-D3A22899CE1FD525`

## `HG-EXP-E8ED5E25A56DDC63` - Check named but unused parameters in new plugin functions

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Nit-level, conditional warning-prevention question; require a change only when an actual diagnostic or established local convention supports it.`.
- Judgment: When a diff adds plugin utility functions whose named formal parameters are not referenced, check whether the normal build warns and, if so, use the project's existing unused-parameter form consistently across analogous functions in that diff.
- Reviewer intent: Prevent avoidable unused-parameter warnings and handle matching unused-parameter cases consistently within the same change.
- Desired quality: Warning-clean new plugin utility functions using the established local unused-parameter form when one is needed.
- Rationale: The complete shown body does not reference either named parameter, and the reviewer tentatively asked for an unused annotation while extending the question to analogous cases. The evidence supplies no actual diagnostic, externally fixed signature, accepted annotation spelling, or post-acknowledgment implementation, so none of those facts may be assumed.
- Scope: New C++ functions in plugin pass and dump utilities that name formal parameters not referenced by their complete bodies.
- Applies by paths: `plugin/hcc1/passes-plugin-utils.cc`, `plugin/hcc1/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `gcc_data`, `user_data`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect each complete new or changed function body and identify named parameters that are genuinely unreferenced on every path.
  - Build the affected plugin with its normal warning settings and record whether those parameters produce diagnostics.
  - Inspect neighboring code and build macros for the accepted unused-parameter spelling instead of inferring one from the historical request.
  - If a marker is warranted, apply the same decision to analogous unused parameters in the diff and rebuild to confirm the warning is gone.
- Counterexamples:
  - Do not mark a parameter unused when it is referenced on a conditional or configuration-specific path.
  - Do not mandate an annotation when the normal build is warning-clean and the established local convention does not require one.
  - Do not infer that a function's signature is externally fixed merely because its parameters resemble a common callback shape.
- Taste dimensions: `diagnostic_precision`, `local_consistency`
- Source intents: `hgcc:61250:5503ffde_7523b409`

## `HG-EXP-E93B61A0BEDDDDA5` - State the Consequence Behind an Inlining Rejection

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Request causal wording for the affected rejection branch, but do not mandate a fixed phrase independent of its current predicates.`.
- Judgment: Describe an inlining rejection through the practical consequence and the predicates that jointly cause it, rather than presenting internal cost-model shorthand as the explanation.
- Reviewer intent: Help readers understand why an inlining decision was declined by connecting its predicates to the resulting code-size consequence.
- Desired quality: Causal, bounded optimization diagnostics that are useful without requiring knowledge of internal metric terminology.
- Rationale: A phrase such as positive growth names an internal result but not what the proposed transformation would do. Causal wording is more useful only if it faithfully represents the branch's complete decision condition. The frozen current-source search found no exact hit and does not reveal the resulting message, so current predicates and output must be reverified.
- Scope: The non-hot-call and positive-size-growth rejection branch in IPA inlining diagnostics, excluding other coldness and growth heuristics.
- Applies by paths: `gcc/ipa-inline.cc`, `gcc/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `DIAGNOSTICS`
- Applies by keywords: `growth`, `cold`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the rejection branch and list every predicate required for the message to be emitted.
  - Compile a case reaching that branch with IPA inline-detail output enabled and capture the emitted explanation.
  - Vary or inspect cases where only coldness or only size growth holds and confirm the message does not imply that either condition alone forces rejection.
  - Check that the wording names the transformation and consequence without exposing an unexplained internal metric.
- Counterexamples:
  - A raw cost-model trace intentionally lists metric names alongside a separate causal explanation; preserving the raw values can aid compiler developers.
  - The branch does not establish that inlining increases code size or does not test call-site coldness; asserting either fact would be inaccurate.
- Taste dimensions: `diagnostic_precision`
- Source intents: `hgcc:64095:aa0b8833_61c830b9`
- Related cards: `HG-EXP-037F46453C65CDC9`, `HG-EXP-449F40F151D3C169`, `HG-EXP-7D2A5248378DA03F`, `HG-EXP-F3A29A0998D82A87`, `HG-EXP-FB1EA112B3E5F870`

## `HG-EXP-F141573D5F04EBA9` - Prove a warning before suppressing it

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Question-level warning-hygiene request; require diagnostic evidence but do not claim a demonstrated correctness failure.`.
- Judgment: Before adding \`ATTRIBUTE_UNUSED\` to an iterator-macro output, reproduce the warning and inspect the expansion to establish whether the operand is read, written, or genuinely unused.
- Reviewer intent: Keep warning fixes minimal and evidence-based when macro output operands blur syntactic occurrence and diagnostic-relevant use.
- Desired quality: Suppression annotations that correspond to an observed diagnostic and do not mask useful warnings.
- Rationale: A name appearing in a macro invocation does not establish how the expansion uses it. An unnecessary suppression obscures intent, while removing a necessary one may restore a bootstrap warning. The frozen source search found no exact candidate API and no diagnostic output is available, so current behavior is unverified.
- Scope: Unused-warning changes to output operands of iterator macros in GCC tree implementation code.
- Applies by paths: `gcc/tree-*.cc`, `gcc/tree-vpinsr.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`
- Applies by keywords: `ATTRIBUTE_UNUSED`
- Applies by change_kinds: `implementation`
- Checks:
  - Build the affected translation unit with the patch's warning flags before and after the annotation and capture the exact diagnostic.
  - Preprocess the iterator-macro invocation and trace whether the output parameter is read, only written, or omitted by the expansion.
  - Evaluate the patch variant without the annotation and run the affected bootstrap or warning target; retain suppression only when the warning is reproducible.
- Counterexamples:
  - A captured compiler diagnostic demonstrates that the macro output is genuinely unused and the annotation is the established local remedy.
  - A generated or platform-specific macro contract explicitly requires a placeholder output and documents its suppression convention.
  - The mere occurrence of a name in a macro call is not proof that suppression is unnecessary, because the expansion may only write it.
- Taste dimensions: `diagnostic_precision`, `explicit_invariants`
- Source intents: `hgcc:59959:f1a8ecaf_6f0a0bb3`
- Related cards: `HG-EXP-078CBED7D3D46238`, `HG-EXP-51570A85CF4D42AF`

## `HG-EXP-F3A29A0998D82A87` - Use sentence case for ordinary words in diagnostics

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `minor wording correction posed as a question`.
- Judgment: Within a diagnostic sentence, use normal sentence case for ordinary English nouns unless the word is an acronym, identifier, proper name, or documented formal term.
- Reviewer intent: Keep reader-facing diagnostic sentences consistently capitalized without making ordinary nouns look like formal terms.
- Desired quality: Polished diagnostic text that follows normal sentence casing while preserving meaningful names and identifiers.
- Rationale: Unmotivated mid-sentence capitalization suggests a special meaning that the word does not have and makes nearby diagnostics look inconsistent. The frozen source search found no exact hit, while the authoritative evidence establishes diagnostic output infrastructure but not this casing rule; enforcement should therefore remain a narrow local wording judgment.
- Scope: Ordinary English words inside reader-facing inliner diagnostics emitted from C++ source. It does not govern identifiers, acronyms, proper names, or deliberate headings.
- Applies by paths: `gcc/**/*.cc`, `gcc/ipa-inline.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `DIAGNOSTICS`
- Applies by keywords: `Function`, `Body`
- Applies by change_kinds: `implementation`
- Checks:
  - Extract the complete rendered diagnostic and mark its sentence boundaries before judging capitalization.
  - For each capitalized mid-sentence word, determine whether it is an acronym, identifier, proper name, or documented formal term.
  - Compare neighboring diagnostics in the same subsystem for established casing of the same ordinary noun.
  - Run or inspect the relevant dump or log output after editing and confirm that only presentation, not diagnostic meaning, changed.
- Counterexamples:
  - Acronyms, identifiers, enum names, and proper names retain their meaningful capitalization.
  - A word beginning a new sentence or a separately formatted diagnostic heading is expected to start with a capital letter.
- Taste dimensions: `diagnostic_precision`, `local_consistency`
- Source intents: `hgcc:64095:0bc14247_9d977e3e`
- Related cards: `HG-EXP-128A21936DEE9466`, `HG-EXP-8C6F9672D235F938`, `HG-EXP-E93B61A0BEDDDDA5`, `HG-EXP-FB1EA112B3E5F870`

## `HG-EXP-F7B1CB1208E6E847` - Omit code-related miss output for pass bookkeeping

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Direct request to remove the record; the author acknowledged it, but the supplied context does not show the removal.`.
- Judgment: Omit a code-related missed-optimization record when its guard only detects pass-owned loop-processing state and does not identify a source or IR condition that prevented the transformation.
- Reviewer intent: Remove an optimization-miss record whose condition concerns pass-internal processing state rather than the compiled code.
- Desired quality: Code-related optimization output limited to records that communicate a source or IR condition relevant to the transformation decision.
- Rationale: A pass-owned sentinel can reveal unfinished internal processing, but it does not by itself identify a property of the compiled code. The source reviewer therefore requested omission of the record. The supplied revision still contains it, and frozen verification found no exact upstream counterpart, so the evidence establishes neither the output's audience nor a replacement-channel, assertion, or testing policy.
- Scope: HCLOG missed-optimization additions in loop-pass branches whose predicate is solely a pass-owned lifecycle or bookkeeping sentinel.
- Applies by paths: `hcc1/tree-ssa-loop-array-widen-compare.cc`, `hcc1/tree-ssa-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `GIMPLE`, `LOOP`
- Applies by keywords: `HCLOG_MISS_LOC_DISTANT_AUTO`
- Applies by change_kinds: `implementation`
- Checks:
  - For each added missed-optimization log under a pass guard, trace the guarded values and determine whether they represent source or IR analysis or only pass-owned lifecycle and sentinel state.
  - If the condition is only pass bookkeeping, ask what code-related limitation the record communicates.
  - When no source or IR limitation is established, request removal of that record and verify its absence in the revised diff.
- Counterexamples:
  - A missed-optimization record guarded by an analysis result that directly identifies a source or IR condition preventing transformation is outside this lesson.
  - Output explicitly intended to trace pass-internal state, rather than report a code-related optimization miss, requires its own channel contract and is not decided by this evidence.
- Taste dimensions: `diagnostic_precision`
- Source intents: `hgcc-plugin:63292:8897f055_073ba590`
- Related cards: `HG-EXP-271323319E1D980C`, `HG-EXP-A81CE61D5E604160`, `HG-EXP-AEBD4F63B43F9FE1`, `HG-EXP-DE8C00FE00131FEF`

## `HG-EXP-FB1EA112B3E5F870` - Explain Availability Failures in Semantic Terms

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Request semantic wording when an internal enum is the only explanation; the exact replacement remains branch-dependent.`.
- Judgment: Translate an internal availability value into the semantic reason a body is not a definite inlining target, and keep the no-definition case separately worded.
- Reviewer intent: Make an inlining failure understandable without requiring readers to know an internal availability enumeration.
- Desired quality: Semantically accurate diagnostics that explain the relevant body-availability constraint and distinguish different failure modes.
- Rationale: An enum name exposes implementation mechanics rather than explaining whether a body is absent, replaceable, or otherwise unsuitable. Frozen source evidence assigns the interposable state to replaceable declarations, but it neither shows the reviewed rejection message nor establishes its final wording, so the current emitting branch must still be inspected.
- Scope: Inlining-rejection diagnostics produced by availability checks for replaceable or otherwise non-definite callees.
- Applies by paths: `gcc/ipa-inline.cc`, `gcc/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `DIAGNOSTICS`
- Applies by keywords: `AVAIL_INTERPOSABLE`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every condition that can produce the availability value and list the semantic constraint shared by those paths.
  - Exercise a matching callee with IPA inline-detail output enabled and inspect the emitted rejection line; reject wording whose only explanation is the enum token.
  - Exercise the separate no-definition path and confirm that its message remains distinguishable from an interposable or replaceable-body failure.
- Counterexamples:
  - A deliberately raw developer trace includes the enum for state debugging and also supplies a clear semantic explanation; removing the token is unnecessary.
  - A callee has no definition at all; describing only interposition or replaceability would collapse a materially different failure mode.
- Taste dimensions: `diagnostic_precision`
- Source intents: `hgcc:64095:9b9615c3_1140e909`
- Related cards: `HG-EXP-0286B1A505E89269`, `HG-EXP-449F40F151D3C169`, `HG-EXP-93E305430DE1A645`, `HG-EXP-E93B61A0BEDDDDA5`, `HG-EXP-F3A29A0998D82A87`
