# test_oracle_clarity

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-291C3CD475456283` - State an otherwise implicit no-ICE test oracle

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory test-documentation guidance; request a comment only when the no-ICE oracle is established and otherwise implicit.`.
- Judgment: For a compile-only C crash regression whose only expected result is successful compilation without an internal compiler error, add a concise purpose comment stating that no-ICE oracle when the directives, assertions, and harness metadata do not already make it explicit.
- Reviewer intent: Make an otherwise implicit no-ICE success condition explicit without adding unsupported explanation.
- Desired quality: An understandable compile-only regression oracle with no redundant or speculative documentation.
- Rationale: The supplied test diffs are compile-only and show no diagnostic, dump, assembly, or runtime oracle; their review threads ask for a short no-ICE purpose note. A separate commit-message thread makes the same suggestion while requesting a reduced crash test, but does not expose the resulting test file. The supplied revisions do not verify that the comments were ultimately added, and the cited guidance describes test directives without mandating such prose, so this is narrow advisory guidance rather than a testsuite-wide requirement.
- Scope: New compile-only C crash reproducers whose directives and assertions expose no expected outcome beyond successful compilation; ordinary-path evidence is limited to plugin structure tests.
- Applies by paths: `plugin/testsuite/gcc.dg/hcc1/struct/*.c`, `plugin/testsuite/gcc.dg/hcc1/struct/jira-806-2.c`, `plugin/testsuite/gcc.dg/hcc1/struct/jira-1147.c`, `plugin/testsuite/gcc.dg/hcc1/struct/jira-971-3.c`
- Applies by languages: `c`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `dg-do`, `ICE`
- Applies by change_kinds: `new_file`, `test`
- Checks:
  - Inspect the test's DejaGnu directives, expected diagnostics, dump or assembly scans, and runtime assertions to identify its actual oracle.
  - Confirm from the change context that the test guards a compiler crash; the absence of other assertions alone does not prove a no-ICE purpose.
  - If successful compilation without an ICE is the only oracle and it remains implicit, request a concise purpose comment stating that fact.
  - Reject comment text that asserts a particular trigger or root cause not established by the diff or supplied change context.
- Counterexamples:
  - A test with an expected diagnostic, dump scan, assembly scan, or runtime assertion has a different explicit oracle and should describe that outcome instead.
  - A directive or established harness annotation that already identifies the crash-regression oracle makes duplicate prose unnecessary.
  - A compile-only test not established as a crash regression should not be labeled a no-ICE test merely because it lacks other assertions.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:59976:ea996005_1050cf03`, `hgcc:60184:7b1b5cea_528586da`, `hgcc:60467:e21eb6e8_3f70761d`, `hgcc:60706:93484e57_69cef7b1`
- Related cards: `HG-EXP-1D33E521BDE2B315`, `HG-EXP-4277C36793756A41`, `HG-EXP-58DED39E0E317766`, `HG-EXP-69D9DC5A404CBB9B`, `HG-EXP-9DBF99552A9622E7`, `HG-EXP-BEEA14F49F41669D`, `HG-EXP-F9AF624670F29909`
