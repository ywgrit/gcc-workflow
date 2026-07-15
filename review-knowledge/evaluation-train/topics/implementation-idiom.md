# implementation_idiom

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-16AFA3485D5508F4` - Use a named conversion predicate only after proving an exact match

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory local-consistency nit, conditional on demonstrated equivalence.`.
- Judgment: When matching analysis sites repeat a two-code conversion test involving NOP_EXPR and CONVERT_EXPR, consider CONVERT_EXPR_CODE_P only after its definition in the targeted source is shown to match the codes and behavior those sites require.
- Reviewer intent: Keep repeated conversion-code tests concise and locally consistent without changing the set of accepted tree codes.
- Desired quality: Matching GIMPLE and SSA analysis paths express the same conversion-code decision consistently, without accidentally widening it.
- Rationale: Using one verified spelling for the same decision can make matching sites easier to compare, but a predicate name alone does not establish equivalence. The two source threads come from one file and one review, and the supplied verification does not define CONVERT_EXPR_CODE_P; they therefore support only a conditional local consistency preference.
- Scope: Matching sites in a narrowly related plugin GIMPLE and SSA implementation that repeat the same two-code conversion test. The evidence does not establish a convention for other IPA files or for conversion classification generally.
- Applies by paths: `hcc1/ipa-linked-list-mempool-*.cc`, `hcc1/ipa-linked-list-mempool-opt.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`, `IPA`
- Applies by keywords: `CONVERT_EXPR_CODE_P`, `CONVERT_EXPR`, `NOP_EXPR`, `gimple_assign_rhs_code`
- Applies by change_kinds: `implementation`
- Checks:
  - Find each changed condition that mentions both NOP_EXPR and CONVERT_EXPR, then compare its type guards, operands, and downstream handling with the other occurrences.
  - Inspect the targeted source definition of CONVERT_EXPR_CODE_P and enumerate the codes it accepts; do not infer equivalence from its name or from the historical request.
  - Request the substitution only when the accepted sets and use-site intent match, then confirm that matching local occurrences changed without altering adjacent control flow.
- Counterexamples:
  - The explicit two-code test deliberately excludes another code accepted by CONVERT_EXPR_CODE_P.
  - Visually similar conditions have different type or representation constraints, so applying the same substitution at both would change one site's behavior.
  - The targeted source version lacks the predicate or defines it differently from the required two-code test.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63925:68bdef8e_0a60de1a`, `hgcc-plugin:63925:b5d127df_cc2b5516`
- Related cards: `HG-EXP-197AB2300B5A46AE`, `HG-EXP-23CB7CD41C135596`, `HG-EXP-4E936D336403B7D0`, `HG-EXP-B51795B897533E8E`, `HG-EXP-D8C4CEF29057C82E`, `HG-EXP-E9B38FC103A5E6F7`
