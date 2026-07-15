# regression_testing

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-69D9DC5A404CBB9B` - Keep an available reduced ICE input as regression coverage

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory review request: recommend preserving the available reproducer and clarifying its no-error purpose, without imposing an unevidenced language, harness, directive, option, or destination.`.
- Judgment: When review identifies an available reduced input for an internal compiler error associated with the change, recommend adding that input to the testsuite and explicitly identify absence of the error as the intended oracle.
- Reviewer intent: Preserve an available reduced crash reproducer and make clear that the regression's purpose is preventing the reported internal compiler error.
- Desired quality: Durable, clearly explained coverage for a previously reproducible compiler crash.
- Rationale: The historical thread establishes that a reduced issue-tracker input was available and that the reviewer requested its inclusion with a no-error explanation. It does not reveal the input language, options, directives, destination, or final test, so those details must be determined from the new diff rather than inferred from this lesson.
- Scope: Changes associated with a known compiler internal error where review points to an available reduced input but the presented patch does not make its regression coverage visible.
- Applies by paths: `/COMMIT_MSG`, `gcc/testsuite/**/*`
- Applies by languages: `commit-message`, `none`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `ICE`
- Applies by change_kinds: `implementation`, `test`, `commit_message`
- Checks:
  - Follow the review or issue reference and confirm that a reduced input is available and is reported to reproduce the internal compiler error; do not infer missing language or option details.
  - Inspect the changed tests for that input or a clearly traceable reduction and for an oracle or explanation that makes the no-error purpose visible.
  - If the presented patch does not expose the reported test, ask the author to identify it rather than prescribing a particular testsuite directory, directive, option, or test language.
- Counterexamples:
  - No reduced input or reproducible internal compiler error is identified, so this lesson does not justify inventing a regression case.
  - The diff already contains the referenced reduced input and clearly identifies the no-error purpose, making another request redundant.
  - A reproducer has a stronger observable failure such as wrong output; reducing its oracle to absence of an internal compiler error would lose supported coverage.
- Taste dimensions: `test_oracle_quality`, `regression_durability`
- Source intents: `hgcc:60706:93484e57_69cef7b1`
- Related cards: `HG-EXP-291C3CD475456283`, `HG-EXP-5B2C07E388685A99`, `HG-EXP-9DBF99552A9622E7`, `HG-EXP-EFE808397F7FA399`, `HG-EXP-F9AF624670F29909`
