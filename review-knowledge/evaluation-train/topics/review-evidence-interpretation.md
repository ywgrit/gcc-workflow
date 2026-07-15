# review_evidence_interpretation

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-6941692AF39556E3` - Keep patch-set claims distinct from review requirements

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Interpretive limitation only; it imposes no code-change, coverage, or validation requirement.`.
- Judgment: When a patch-set message groups multiple observed cases under one problem and separately reports a trigger adjustment, treat those as claims to inspect. The message alone does not establish a common mechanism, successful coverage, or a required validation method.
- Reviewer intent: Preserve a descriptive loop-pass update as an unverified statement of intended patch scope without turning it into a reviewer-imposed coverage rule.
- Desired quality: A traceable distinction between what a patch summary claims and what the diff or review establishes.
- Rationale: A standalone implementation summary can describe intended scope, but without a request, discussion, relevant code context, or validation it does not show that a reviewer required or accepted that scope. Keeping the claims separate preserves useful context without inventing enforcement.
- Scope: Patch-set-level summaries accompanying C++ loop-pass changes that group observed cases and mention a separate trigger adjustment, where the complete thread states no request and the supplied context does not show the relevant implementation.
- Applies by paths: `/PATCHSET_LEVEL`, `hcc1/tree-loop-type-promotion.cc`, `hcc1/tree-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `tree-loop-type-promotion.cc`
- Applies by change_kinds: `implementation`
- Checks:
  - Read the complete patch-set thread and determine whether the message is an explicit review request or only a descriptive update.
  - Record each stated claim separately, including any grouped problem cases and any distinct trigger adjustment, without inferring that they share an implementation mechanism.
  - Inspect the relevant implementation diff and supplied validation for evidence of the claimed relationships and outcomes.
  - If no request or supporting evidence is present, retain the statements as unverified context and derive no coverage, testing, or implementation requirement from them.
- Counterexamples:
  - An explicit reviewer request to cover every stated case establishes a review obligation that should be preserved.
  - A diff, explanation, and relevant validation can establish that several cases share one mechanism and support a broader coverage judgment.
  - A separately explained trigger change with its own evidence may support an independent review concern rather than remaining an unverified summary item.
- Taste dimensions: `evidence_discipline`
- Source intents: `hgcc-plugin:64836:c6a097c2_04acab89`
- Related cards: `HG-EXP-19DFFB401489F784`, `HG-EXP-6BE168CA646730CF`, `HG-EXP-EC6A42B226F90A2A`

## `HG-EXP-6B75E334886DDB9C` - Leave name-only patch-set comments uninterpreted

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Evidence classification only; it imposes no technical or workflow requirement.`.
- Judgment: A patch-set-level message containing only a name or salutation establishes no explicit technical or workflow requirement. Without other direct evidence, leave its purpose indeterminate.
- Reviewer intent: Preserve the uncertainty of a patch-set comment containing only a name or salutation; no technical, routing, or ownership purpose is recoverable from that text alone.
- Desired quality: Historical review evidence represented without an invented request, action, or ownership claim.
- Rationale: The complete threads contain only an addressee or salutation and no explanatory reply. Those facts establish the absence of an expressed request, but neither the reason for naming the person nor any resulting action; resolution state adds no missing meaning.
- Scope: Name-only or salutation-only patch-set messages accompanying C++ compiler or compiler-plugin implementation changes, where the complete thread contains no request or explanation.
- Applies by paths: `/PATCHSET_LEVEL`, `hcc1/*.cc`, `gcc/*.cc`, `gcc/**/*.cc`
- Applies by languages: `none`
- Applies by ir: `NONE`
- Applies by keywords: `PATCHSET_LEVEL`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm that the comment is attached at patch-set level rather than to a code line.
  - Read the complete message and thread for an explicit action, defect, code reference, technical criterion, routing statement, or ownership assignment.
  - If none is present, record the purpose as indeterminate and derive no technical, routing, or ownership rule.
  - Treat resolution without an explanatory reply as thread state, not evidence that the addressee reviewed, acted, or owned the affected code.
- Counterexamples:
  - A patch-set-level message names a person and explicitly asks that person to review or perform an action; preserve the stated coordination purpose.
  - A salutation followed by a concrete request for a test or implementation change contains a substantive review requirement.
  - An inline comment addresses a participant while identifying a code defect; it is a technical finding rather than this ambiguous metadata shape.
- Taste dimensions: `evidence_discipline`
- Source intents: `hgcc-plugin:63219:b70deb91_709a0fd8`, `hgcc:63698:e2ffef06_ed339101`
- Related cards: `HG-EXP-33D8C72E09DCD41D`, `HG-EXP-929BA2ED43F2E682`, `HG-EXP-D15A856186E9E174`

## `HG-EXP-6BE168CA646730CF` - Do not infer rules from vague structural-change summaries

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Interpretive limitation only; no code-change, correctness, or testing requirement follows from the summary alone.`.
- Judgment: A patch-set message that only reports a simplified data structure and adjusted conditions does not identify the affected members, predicates, semantics, or required outcome. Treat it as an implementation summary, not a reusable implementation or test rule.
- Reviewer intent: Preserve a patch-set implementation update as a pointer to inspect the diff without assigning an unstated cleanup, gating, correctness, or testing purpose.
- Desired quality: Review conclusions tied to observable edits or an explicit request.
- Rationale: A broad update identifies classes of edits but supplies no exact before-and-after code, explanation, failure mode, or reviewer-requested outcome. Inferring why state changed, which inputs changed disposition, or what validation is required would add facts not present in the source.
- Scope: Patch-set-level summaries accompanying reduction-related C++ loop-transformation changes when the message names only broad structural and conditional adjustments and supplies no explicit request or relevant before-and-after code.
- Applies by paths: `/PATCHSET_LEVEL`, `hcc1/tree-*.cc`
- Applies by languages: `c++`, `none`
- Applies by ir: `LOOP`
- Applies by keywords: `reduction`
- Applies by change_kinds: `implementation`
- Checks:
  - Read the complete patch-set thread for an explicit request, explanation, failure mode, or expected outcome.
  - Locate the relevant data-structure declaration and each changed conditional expression in the diff before describing the revision.
  - Record observable member and expression changes separately from any proposed explanation of their purpose or semantic effect.
  - If the relevant diff or explanation is unavailable, retain only the broad update and derive no implementation, correctness, or testing requirement.
- Counterexamples:
  - A thread identifies an exact unnecessary member, explains why it is unnecessary, and shows its removal; that evidence can support a targeted state-cleanup judgment.
  - Before-and-after predicates, an explanation, and relevant cases establish which inputs change disposition; that evidence can support a specific predicate-review judgment.
  - A patch-set message containing a concrete requested outcome is not merely an implementation summary, even if it also summarizes completed edits.
- Taste dimensions: `evidence_discipline`
- Source intents: `hgcc-plugin:63219:5990485e_5b8b3619`
- Related cards: `HG-EXP-6941692AF39556E3`, `HG-EXP-71D2B7A978B7F542`, `HG-EXP-7641D835D3A35DCE`, `HG-EXP-87B5A62AAE0C6D30`, `HG-EXP-D832CAEB453765D3`
