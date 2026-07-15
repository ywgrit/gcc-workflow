# documentation_precision

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-8B6D59825580925C` - Use formal parameter names consistently in contracts

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory documentation nit when mixed terminology creates a plausible second referent or exposes incidental representation.`.
- Judgment: When a function contract refers to a particular formal parameter, use that parameter's documented name consistently instead of switching to a generic representation term.
- Reviewer intent: Keep the correspondence between a function signature and its documentation unambiguous.
- Desired quality: Precise, internally consistent function documentation that remains resilient to refactoring.
- Rationale: Calling one object by both its formal name and a generic container name can imply that two objects participate in the contract or that representation details are significant. The frozen-source search found no exact API hit, so it does not establish whether the historical helper or terminology remains upstream; the judgment is limited to the evidenced documentation shape.
- Scope: Function comments in tree-SSA loop C++ sources that name a container parameter and later describe the same object.
- Applies by paths: `gcc/tree-ssa-loop-prefetch.cc`, `gcc/tree-ssa-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `find_and_remove_stmt`, `STMTS`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Extract the formal parameter names from the signature and map every contract sentence about an input or output to the parameter it denotes.
  - Search the leading comment for generic aliases and replace only those occurrences that refer to a particular formal parameter.
  - Re-read the contract after a hypothetical parameter or container-type rename to verify that it describes the interface rather than an incidental representation.
- Counterexamples:
  - A generic term such as vector is appropriate when the sentence intentionally describes the abstraction or type rather than one particular parameter.
  - Local prose should not repeat an awkward formal name where no ambiguity exists and the text is explaining the general data structure.
- Taste dimensions: `local_consistency`, `semantic_precision`
- Source intents: `hgcc:60706:be2476cf_80cdc742`
