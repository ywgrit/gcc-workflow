# correctness_robustness

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-E8E8A3A3B43F603A` - Normalize supported wrappers before matching iteration expressions

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Substantive robustness recommendation for this matcher shape, not a GCC-wide wrapper-stripping invariant.`.
- Judgment: When an OMP iteration-count matcher expects a \`PLUS_EXPR\`, normalize the supported no-op wrapper placement before testing the operator and operands instead of maintaining separate wrapper-specific shape branches.
- Reviewer intent: Make loop-count shape recognition insensitive to supported no-op wrapper placement.
- Desired quality: One consistent classification path for equivalent supported iteration-count representations.
- Rationale: The diff classified an outer \`NOP_EXPR\` and a separately wrapped operand through distinct branches. The reviewer proposed stripping supported no-op wrappers before analysis, and the author agreed, but no later code verifies the implementation. The supplied current-source occurrence shows only one locally guarded wrapper peel and does not establish a GCC-wide conversion policy.
- Scope: OMP loop iteration-count matchers in plugin IPA code that extract terms from a \`PLUS_EXPR\` while accepting specific \`NOP_EXPR\` placement.
- Applies by paths: `plugin/hcc1/ipa-heap-array-elimination.cc`, `plugin/hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `GIMPLE`
- Applies by keywords: `NOP_EXPR`, `PLUS_EXPR`, `INTEGER_CST`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the complete matcher and enumerate the supported locations in which a no-op wrapper may surround the candidate expression or its symbolic operand.
  - Verify that supported wrappers are normalized before the matcher tests for \`PLUS_EXPR\` and assigns operand roles.
  - Compare the matcher result for the same supported expression in wrapped and unwrapped form; both should extract the same symbolic term and remainder.
  - Confirm that the chosen stripping operation applies to the exact wrapper forms being accepted; do not treat unrelated conversions as removable merely to expose the desired shape.
- Counterexamples:
  - Do not peel a conversion whose semantic irrelevance has not been established for this matcher.
  - Do not apply wrapper normalization to make a different operator or unsupported operand shape appear equivalent.
  - Retain a wrapper when the matcher intentionally uses that node to distinguish representations.
- Taste dimensions: `semantic_robustness`, `normalization_consistency`
- Source intents: `hgcc:59997:dc0c21a8_264d9169`
- Related cards: `HG-EXP-1E799B339CAA5E47`, `HG-EXP-90A9E9F5B9DB2496`, `HG-EXP-EEDEF80F05EB02E3`
