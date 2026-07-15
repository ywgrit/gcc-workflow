# function_documentation

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-08929729C8F93E2B` - Add Function Comments to Nontrivial Analysis Helpers

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Direct but minor documentation request; ask for a concise function comment without escalating it into an unsupported contract or testing requirement.`.
- Judgment: When a diff introduces or extracts a nontrivial analysis helper without a leading comment, request a concise function-level comment describing its role.
- Reviewer intent: Make newly introduced nontrivial analysis helpers understandable by adding function-level documentation.
- Desired quality: Concise, accurate function-level comments that explain the role of nontrivial helpers.
- Rationale: For a helper with substantial control flow, its role may not be clear from its declaration alone, so a purpose comment helps readers understand the implementation. The evidence supports requesting function comments, but not an exhaustive contract format, path table, side-effect inventory, or testing obligation.
- Scope: New or newly extracted nontrivial C++ function definitions in plugin-local IPA analysis files; limited to the presence and basic accuracy of function-level documentation.
- Applies by paths: `plugin/hcc1/ipa-*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `LOOP`
- Applies by keywords: `check_alias`, `add_header_rtcheck`, `escape_for_alias`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Scan the diff for newly added or extracted function definitions and identify nontrivial helpers without adjacent function-level comments.
  - Read each helper's name, signature, body, and nearby context to determine whether its role is already self-evident.
  - When a comment is needed, verify that it concisely and accurately summarizes the helper's purpose at the level supported by the implementation.
  - Do not require an exhaustive return-path table, mutation inventory, or new tests unless a separate documented requirement supports them.
- Counterexamples:
  - A trivial accessor, forwarding wrapper, or plainly named leaf predicate whose role is evident from its declaration and body does not justify redundant documentation under this lesson.
  - An accurate adjacent comment already explains the helper's role, so requesting another function comment would be redundant.
- Taste dimensions: `function_documentation`, `local_comprehensibility`, `maintenance_clarity`
- Source intents: `hgcc:60174:2279808e_d929c155`, `hgcc:60174:9c8c2d1d_0f9bd28d`, `hgcc:60174:aebd41d5_cacae12b`
- Related cards: `HG-EXP-4973EE1680C20552`, `HG-EXP-78FD0B18D96B34E2`, `HG-EXP-9B51D088C15293D7`, `HG-EXP-C02587DAD5C5F3E3`, `HG-EXP-DF59DF76B8164B64`, `HG-EXP-FA14FC2999725EB0`
