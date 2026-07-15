# defensive_programming

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-7EAB7162C9D4906D` - Guard a new GIMPLE classifier before statement inspection

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `An explicit local defensive edit was requested for the matching helper shape; the evidence does not support subsystem-wide blocking requirements, caller-contract changes, or additional test obligations.`.
- Judgment: When adding a boolean GIMPLE classifier in this plugin loop-code patch shape, check its raw statement pointer at entry and return false on null before calling \`gimple_code\`.
- Reviewer intent: Have the newly added boolean classifier return false for a null statement before its first GIMPLE inspection.
- Desired quality: A local, explicit null case at the entry to the new classifier without unevidenced caller-contract requirements.
- Rationale: The diff shows a new boolean classifier passing its raw statement parameter to \`gimple_code\` at entry, and the review explicitly requests a null check at the start of that helper. A neighboring new helper also handles null before inspecting its statement. No supplied caller or API evidence proves that null reaches the reviewed helper, identifies a resulting failure, or establishes an alternative mandatory-input contract, so the lesson remains a local defensive edit.
- Scope: New static boolean classifiers in C++ plugin loop implementation files that accept a raw \`gimple \*\` and begin by inspecting it.
- Applies by paths: `plugin/hcc1/tree-ssa-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `gimple`, `gimple_code`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate an added or modified boolean classifier that accepts a raw \`gimple \*\` in the matching plugin loop implementation class.
  - Read from function entry to the first use of the parameter and determine whether \`gimple_code\` is reached before null handling.
  - If inspection precedes null handling, request an entry guard that returns false for null before the first inspection.
  - Compare the nonnull control flow before and after the edit and verify that the change is confined to the defensive entry guard.
- Counterexamples:
  - The classifier already handles null before its first statement inspection, making another guard redundant.
  - The changed helper does not accept or inspect a raw GIMPLE statement pointer.
  - The patch changes only callers, tests, or unrelated helpers and does not contain the reviewed classifier shape.
  - The finding is used to demand subsystem-wide caller analysis, assertions, or focused tests without independent evidence in the new diff.
- Taste dimensions: `defensive_entry_handling`, `localized_robustness`
- Source intents: `hgcc:60670:e255a53f_740e51ff`
- Related cards: `HG-EXP-179C76FA0AC2F118`, `HG-EXP-50CCEB5857434233`, `HG-EXP-83CF83997A730476`
