# testsuite_documentation

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-2D468AD2D6315393` - Describe the behavior each affected test exercises

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `An advisory maintainability request for the affected descriptions that may be followed through in review; the evidence supports concrete purpose and correction of an identified formatting defect, but not a fixed or testsuite-wide formatting mandate.`.
- Judgment: For new or revised descriptive headers across affected GCC testsuite files, state the particular semantic behavior or decision boundary each test exercises instead of paraphrasing its DejaGnu directives. If formatting is questioned, identify the actual mismatch in the revised text or an established local convention before prescribing a correction.
- Reviewer intent: Make each affected test description identify its distinct semantic purpose, and resolve observable presentation problems without inferring an unsupported testsuite-wide format.
- Desired quality: Specific and reviewable testsuite descriptions that distinguish the behavior under test from harness mechanics and keep formatting claims proportional to available evidence.
- Rationale: A header that says only how DejaGnu runs the test and scans its result does not explain what distinguishes that test, while the source explicitly extends the concrete-description request to peer tests. The supplied context does not show the final revised descriptions or identify a rule for placement, delimiters, capitalization, punctuation, spacing, or wrapping. The authoritative evidence documents testsuite organization and directives rather than prose-header formatting, and the no-exact-hit record supplies no additional convention.
- Scope: New or revised descriptive headers across GCC testsuite source files, including peer tests in other test families or supported languages, when the prose otherwise restates harness mechanics instead of the distinct semantic scenario.
- Applies by paths: `gcc/testsuite/**/*`, `gcc/testsuite/gcc.dg/tree-ssa/ltile-*.c`, `gcc/testsuite/gcc.dg/tree-ssa/ltile-38.c`
- Applies by languages: `c`, `c++`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `Description:`, `dg-do`, `dg-options`, `dg-final`
- Applies by change_kinds: `test`
- Checks:
  - Enumerate every new or revised descriptive header in the changed testsuite files, including peer tests outside the initially noticed family or language directory.
  - Compare each description with the test code and result checks, and identify the particular legality, profitability, transformation, or other semantic condition that distinguishes the case.
  - Flag descriptions that merely restate how \`dg-do\`, \`dg-options\`, or \`dg-final\` runs or checks the test without explaining its specific purpose.
  - When formatting is challenged, inspect the actual revised text and point to a visible mismatch or a demonstrable neighboring convention before prescribing placement, delimiters, punctuation, or wrapping.
  - Review the revised descriptions themselves before resolving the concern; an acknowledgment alone does not establish their final wording or format.
- Counterexamples:
  - A malformed DejaGnu directive is a harness-syntax defect, not evidence for a prose-header convention.
  - A test with no new or revised descriptive prose is outside this lesson's focused transfer boundary.
  - If a description already identifies a concrete test focus and no visible mismatch or governing local rule can be established, arbitrary restyling is unsupported.
- Taste dimensions: `semantic_specificity`, `evidence_proportionality`
- Source intents: `hgcc:63074:b743f804_5c6bae09`
- Related cards: `HG-EXP-C1562A981A2A4F1B`, `HG-EXP-D386CD0A75E188A5`
