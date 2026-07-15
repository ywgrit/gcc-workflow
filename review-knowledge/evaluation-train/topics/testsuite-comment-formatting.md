# testsuite_comment_formatting

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-9C95ABA2C86D0F4E` - Review alignment of a changed wrapped test description

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking formatting suggestion limited to an observed continuation-alignment issue.`.
- Judgment: When a changed numbered description in a C test is manually split across comment lines, align the continuation with the first line's prose only when the two lines clearly form one item.
- Reviewer intent: Make the continuation of a manually wrapped numbered test description visually read as part of the same item.
- Desired quality: Readable test-description prose whose indentation makes a wrapped item's structure clear.
- Rationale: One thread explicitly presents continuation alignment as a minor formatting suggestion. The other uses only a shorthand cross-reference; its matching two-line comment shape and the reply reporting a formatting change support, but do not independently prove, the same interpretation. Both supplied anchored revisions still show the unaligned continuation, so the reported edits are not verified. The cited checklist supplies only general formatting support and does not establish a broader testsuite convention.
- Scope: Changed, manually wrapped numbered prose in C testsuite comments where the continuation visibly fails to read as part of the same item; no paired-test or wider testsuite convention is established.
- Applies by paths: `gcc/testsuite/gcc.dg/tree-ssa/*.c`, `gcc/testsuite/gcc.dg/tree-ssa/ltile-30.c`
- Applies by languages: `c`
- Applies by ir: `NONE`
- Applies by keywords: `dg-final`
- Applies by change_kinds: `test`
- Checks:
  - Show whitespace for each changed numbered description that wraps onto another comment line, and compare the continuation's text column with the first line's prose column.
  - Confirm that the second line continues the same prose item rather than starting a new item or a separately structured fragment.
  - Verify that the proposed adjustment changes indentation only and preserves the comment text and any testsuite directives.
  - Confine the suggestion to changed instances that actually exhibit this shape; similar filenames or feature labels do not establish that other tests need the same edit.
- Counterexamples:
  - A second line that starts a new numbered item should retain its own list indentation.
  - Generated, verbatim, tabular, or syntax-controlled text may intentionally use a different continuation column.
  - A neighboring test without a changed wrapped description is not evidence for a family-wide cleanup.
- Taste dimensions: `comment_readability`, `visual_structure`
- Source intents: `hgcc:59339:2cb17731_fd1299fe`, `hgcc:59339:3b836338_14512332`
