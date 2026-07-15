# control_flow_style

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-6F7D8AB5160493A8` - Brace Touched Multiline Loops Around Nested Control Flow

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `minor_style_nit`.
- Judgment: For a touched multiline \`for\` loop whose sole body statement is another control construct, prefer explicit braces around the loop body so nesting remains unambiguous under later edits.
- Reviewer intent: Keep touched loop nesting visually explicit and resistant to later statements being added outside the intended body.
- Desired quality: Locally consistent, change-safe control-flow structure.
- Rationale: An unbraced loop containing a nested conditional is structurally legal but fragile: a later statement can appear associated with the loop while executing outside it. The frozen-source record contains no matching API or source-shape evidence, and the authoritative checklist provides only general coding-style guidance rather than a universal braces rule. The judgment therefore remains a case-specific style preference.
- Scope: Touched multiline C++ for-loops in IPA plugin pass code whose single body statement is another control construct.
- Applies by paths: `plugin/hcc1/ipa-*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `for`, `if`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect every added or modified multiline \`for\` loop in the matched files and identify whether its body is another control statement.
  - Verify that opening and closing braces delimit the intended loop body and that nested indentation agrees with those delimiters.
  - Compare the braced and original forms to confirm that no statement moved into or out of the loop.
  - Run \`git diff --check\` after the brace-only edit to catch incidental whitespace damage.
- Counterexamples:
  - Do not infer a repository-wide mandate for untouched compact one-line loops, generated constructs, or files whose established style explicitly permits the simple unbraced form.
- Taste dimensions: `local_consistency`, `change_safety`
- Source intents: `hgcc:60174:a1973dca_c490bb08`
- Related cards: `HG-EXP-D216F88C7A40E35C`
