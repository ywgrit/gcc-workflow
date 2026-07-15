# boolean_logic_clarity

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-318A9730279EBDC3` - Resolve Local Guard Semantics Before Helper Extraction

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory helper refactoring; semantic clarification and equivalence are prerequisites, and no reuse requirement is established.`.
- Judgment: When a compound guard mixes escape classification with a mode restriction and is difficult to read, first establish its intended outcomes; then consider a well-named helper if it makes the local decision clearer without changing those outcomes.
- Reviewer intent: Reduce misreading of a local compound condition by considering a named helper without changing unsettled escape-state or mode semantics.
- Desired quality: A locally readable guard whose name, polarity, and control flow match the intended escape-propagation behavior.
- Rationale: The review offered helper extraction as an optional clarity improvement. However, the formula quoted in the discussion and the captured diff differ in operator and polarity, while the reply explains only the broad propagation intent and a temporary mode limitation. The supplied evidence shows neither a final helper nor repeated equivalent call sites, and the current-source record reports no exact API hit. The transferable lesson is therefore local semantic clarification followed by optional, equivalence-preserving extraction—not a subsystem-wide reuse policy or a particular disputed formula.
- Scope: A local structure-reorganization IPA guard that combines return-only escape classification with a layout-mode restriction; the evidence does not establish repeated call sites or a subsystem-wide policy.
- Applies by paths: `hcc1/ipa-struct-reorg.cc`, `hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `only_escape_return`, `current_layout_opt_level`, `STRUCT_SPLIT`
- Applies by change_kinds: `implementation`
- Checks:
  - For the changed guard, record the intended continue-or-propagate result for each combination of the relevant escape state and layout mode; ask for clarification if the patch contract or tests do not settle a combination.
  - If a helper is proposed, expand it at the call site and compare its result with the established outcomes, checking every negation and branch polarity.
  - Choose a helper name that describes when the predicate is true, then read the resulting conditional to confirm that it is clearer than the inline expression.
  - If reuse is offered as justification, search the matched files for exact semantic matches and verify them individually; otherwise keep the justification local to the reviewed guard.
- Counterexamples:
  - A simple one-off condition whose meaning and polarity are already obvious does not need a helper merely to rename its syntax.
  - When the intended outcomes are unresolved, extracting either disputed formula would conceal rather than remove the ambiguity.
  - Similar-looking guards that intentionally use different mode boundaries should not be forced through one helper.
- Taste dimensions: `local_readability`, `boolean_polarity`, `evidence_proportionality`
- Source intents: `hgcc-plugin:64107:5bb02a64_bb859b76`
- Related cards: `HG-EXP-684CCF018A56E0FC`, `HG-EXP-E9B38FC103A5E6F7`
