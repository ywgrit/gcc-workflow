# documentation_quality

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-3343ECE98575988D` - Confirm typos in operational test comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `tentative cosmetic check`.
- Judgment: Confirm and correct a suspected ordinary-language typo in a test-setup comment when the intended wording is unambiguous, without changing exact commands, identifiers, or environment-variable tokens.
- Reviewer intent: Keep test-setup guidance directly usable by correcting malformed prose while preserving exact configuration tokens.
- Desired quality: Operational comments are intelligible, typo-free, and faithful to the commands or environment variables they document.
- Rationale: A typo in an operational instruction can obscure how a test must be run. Verification found no exact current-source occurrence establishing the wording, while the available testsuite evidence only confirms the broader testing context; this is therefore a narrow cosmetic check.
- Scope: Human-readable test-setup comments adjacent to C++ loop-transformation code.
- Applies by paths: `hcc1/tree-loop-strip-mining.cc`, `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `GLIBC_TUNABLES`
- Applies by change_kinds: `documentation`, `test`
- Checks:
  - Read the full setup instruction and confirm that the malformed word has one clear correction in context.
  - Compare every command, option, identifier, and environment-variable token before and after the prose edit byte for byte.
  - Verify that the corrected sentence still states where and when the configuration must be applied.
- Counterexamples:
  - The unusual spelling is an exact command, identifier, environment token, or quoted diagnostic.
  - The intended word is ambiguous and changing it without author confirmation could alter the instruction's meaning.
- Taste dimensions: `deterministic_configuration`, `diagnostic_precision`, `test_oracle_quality`
- Source intents: `hgcc-plugin:63087:b7e02df7_644b7215`

## `HG-EXP-B125229C2B0DD915` - Give terse target-hook descriptions enough context

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Request contextual clarification for an evidenced terse hook description; the source does not establish a universal approval-blocking checklist.`.
- Judgment: When a new or changed DEFHOOK description is too terse to explain the hook, expand it using relevant neighboring descriptions as a guide; the necessary detail depends on the particular hook.
- Reviewer intent: Make a newly added or changed target-hook description understandable and locally consistent with neighboring hook documentation.
- Desired quality: Target-hook prose that communicates the relevant semantics at the level warranted by the hook and surrounding documentation.
- Rationale: The source supports a request for fuller documentation modeled on nearby hooks, but not a universal checklist of required fields, a particular fallback contract, or claims about override compatibility. The authoritative evidence establishes the general API role of target hooks, while the frozen source search found no exact support for the reviewed hook's current semantics.
- Scope: New or materially changed DEFHOOK documentation in target definition files when its description is materially less informative than relevant neighboring entries. This evidence does not establish a fixed subsystem-wide contract checklist.
- Applies by paths: `gcc/target.def`, `gcc/*.def`
- Applies by languages: `text`, `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `DEFHOOK`
- Applies by change_kinds: `interface`, `documentation`
- Checks:
  - Compare the changed description with relevant neighboring DEFHOOK entries and identify important questions about its purpose or signature semantics that the prose leaves unanswered.
  - Check that proposed explanatory details agree with information supported by the definition and do not copy unrelated semantics from a neighboring hook.
  - Confirm that the description follows the surrounding documentation structure and says more than a terse label where additional explanation is needed.
- Counterexamples:
  - A hook description already explains all semantics relevant to its use at the level of comparable neighboring entries; uniform boilerplate would add no clarity.
  - A comment describes an internal helper rather than a DEFHOOK interface, so this target-hook documentation lesson does not apply.
  - Do not invent a default, fallback, or special case merely because another hook documents one.
- Taste dimensions: `interface_clarity`, `documentation_completeness`, `local_consistency`
- Source intents: `hgcc:60596:3505c97e_e19a1654`
- Related cards: `HG-EXP-41D32F2B84071E60`, `HG-EXP-A8259E45B97DCF57`, `HG-EXP-E526A9E4D48E956D`

## `HG-EXP-DAC745BA440A3506` - Validate grammar nits against the whole comment

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Cosmetic, non-blocking clarity question; the evidence does not justify treating the isolated substitution as a proven behavioral or grammatical defect.`.
- Judgment: When a one-word agreement edit is proposed for a fragmentary technical comment, read the complete comment and nearby code to confirm the intended grammatical subject; if the subject remains ambiguous, treat the edit as a clarity prompt rather than a proven grammar correction.
- Reviewer intent: Improve the readability of a dense invariant comment through a cosmetic wording edit.
- Desired quality: Local invariant prose makes its subject and technical condition clear, while cosmetic edits preserve the intended meaning.
- Rationale: The source establishes only a cosmetic one-word suggestion followed by acknowledgements. The visible prose is fragmentary and admits multiple parses, so it does not establish an unambiguous singular-agreement error or a general grammar rule. The transferable lesson is to validate such a micro-edit in its full technical context.
- Scope: C++ utility implementation diffs that add or edit a fragmentary invariant comment and propose a one-word verb-agreement correction.
- Applies by paths: `hcc1/lblock-utils.cc`, `hcc1/*-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `have`
- Applies by change_kinds: `documentation`, `new_file`
- Checks:
  - Read the entire surrounding comment and the code it describes to identify the condition and noun phrase the disputed verb is intended to govern.
  - Compare the complete prose before and after the proposed substitution; if either reading remains ambiguous, request a clearer rephrasing instead of asserting that the isolated replacement is grammatically required.
  - Verify that the edit changes only developer-facing prose and preserves the described technical condition.
- Counterexamples:
  - Retain plural agreement when the complete prose has a clearly plural governing subject.
  - Do not alter identifiers, API names, diagnostic quotations, or externally fixed text to enforce prose grammar.
  - Do not accept a larger rewrite as cosmetic if it changes the invariant described by the comment.
- Taste dimensions: `documentation_clarity`
- Source intents: `hgcc-plugin:63087:b7ccfbb2_14845f0a`
