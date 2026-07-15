# analysis_coverage

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-D0B036E3B2C826F7` - Inspect alias flow through call results

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Evidence-seeking review question; a displayed propagation path or an explicit conservative exclusion resolves it, while the supplied thread does not establish blocking severity.`.
- Judgment: For alias propagation split by GIMPLE statement kind, ask whether a supported pointer-valued call can return a tracked argument and, if so, how the result enters the alias state.
- Reviewer intent: Determine whether a pointer-valued call result can carry the alias of a tracked pointer argument into subsequent analysis.
- Desired quality: An explicit, inspectable account of how supported pointer-valued call results affect tracked alias state.
- Rationale: The supplied window shows propagation through PHIs and assignments, while the reviewer asks about a call returning its pointer argument. The reply says a call with a left-hand side is routed to a call-result branch, but that handler is not displayed. Routing therefore does not demonstrate what alias relationship the handler records. The cited GIMPLE reference supplies statement-kind terminology, not evidence of this walker's call-result behavior.
- Scope: Alias-propagation walkers that dispatch by GIMPLE statement kind and process supported pointer-valued calls with a left-hand side and a tracked pointer argument.
- Applies by paths: `plugin/hcc1/ipa-alias-walker.cc`, `plugin/**/ipa-alias-walker*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`, `IPA`
- Applies by keywords: `GIMPLE_CALL`, `gimple_call_result`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the statement-kind dispatch and follow pointer-valued calls with a left-hand side into the actual result handler.
  - Under the analysis's supported-call assumptions, trace whether a result that may be a tracked argument is represented in the same alias state.
  - Inspect the handler body rather than treating its name or mere selection as proof of propagation.
  - Check whether unproved call-result relationships are propagated, conservatively classified as unknown, or explicitly excluded; request focused context or evidence when the diff does not show the answer.
- Counterexamples:
  - A call has no left-hand side or has a nonpointer result.
  - No tracked pointer is passed to the call, or the supported callee contract establishes that the result is fresh.
  - The analysis explicitly excludes the call form or conservatively reports it as unknown instead of claiming alias coverage.
- Taste dimensions: `analysis_coverage`, `evidence_quality`
- Source intents: `hgcc:60121:e4f274c2_23721b9a`
- Related cards: `HG-EXP-0D7CEC8EEDEF3FF9`, `HG-EXP-6466C662DE57EE5D`, `HG-EXP-858FED11DA2039BC`
