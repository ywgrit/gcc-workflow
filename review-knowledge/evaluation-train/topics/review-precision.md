# review_precision

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-4BF88E42DEB2253F` - Check nearby uses before calling a local unused

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `verify_before_finding`.
- Judgment: When a new local returned by \`get_or_insert\` appears unused at its declaration, inspect the immediately following statements and enclosing block for uses of that binding before raising an unused-local finding.
- Reviewer intent: Verify that a seemingly unused local is not consumed immediately afterward before reporting it.
- Desired quality: Accurate unused-local findings based on the binding's full nearby lexical context.
- Rationale: The supplied revision uses the questioned binding inside the immediately following loop, so inspecting only its declaration would produce a false positive. This supports a narrow nearby-use check, not conclusions about missing bookkeeping, downstream effects, or the correctness of the surrounding mapping.
- Scope: C++ implementation changes in plugin compiler sources that introduce a local binding from \`get_or_insert\` whose first use may occur in the immediately following statement or loop.
- Applies by paths: `hcc1/*.cc`, `hcc1/ipa-array-remap.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `get_or_insert`
- Applies by change_kinds: `implementation`
- Checks:
  - Search the enclosing block for the newly declared identifier, starting with the statements and loop body immediately after the declaration.
  - For each occurrence, confirm that it refers to the same local and constitutes a use, such as a method call, read, or mutation; if it does, do not describe the local as unused.
  - If no use is present, keep the finding limited to the unused binding; require separate evidence before alleging omitted bookkeeping or downstream behavior.
- Counterexamples:
  - The complete enclosing block contains no reference to the local after its declaration; a nearby-use check does not rebut an unused-local finding in that shape.
  - The review question concerns whether an observed use has the correct semantic effect; locating a nearby reference resolves only the unused-local question and does not prove correctness.
- Taste dimensions: `review_precision`, `evidence_quality`
- Source intents: `hgcc-plugin:64799:b1746a5f_2c4e33e2`
