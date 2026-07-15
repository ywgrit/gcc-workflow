# interface_design

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-4973EE1680C20552` - Ask whether related helper parameters form one concept

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Tentative design question only; no structure is required unless the patch demonstrates a coherent, clearer grouping.`.
- Judgment: When a C++ analysis helper has many parameters, ask whether a coherent subset represents one concept that would be clearer as a named structure; do not infer cohesion from parameter count alone.
- Reviewer intent: Consider encapsulating related parameters of a long analysis-helper declaration in a named structure when that grouping makes the interface clearer.
- Desired quality: Readable helper interfaces whose parameter grouping names a real analysis concept rather than merely shortening a declaration.
- Rationale: The source shows a declaration with several alias-analysis operands and containers and a tentative request to consider a structure. It does not supply the helper definition, callers, ownership or lifetime evidence, or a later diff demonstrating encapsulation, so it supports a conditional interface-clarity question but no claim about positional bugs, state-propagation failures, or a completed refactor. The supplied current-source records are unrelated same-spelled labels and therefore do not verify an analogous interface.
- Scope: C++ IPA plugin helper-interface changes where one declaration contains several analysis operands and containers and their possible conceptual grouping can be evaluated from the changed definition and callers.
- Applies by paths: `plugin/hcc1/ipa-*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `check_alias`
- Applies by change_kinds: `interface`, `implementation`
- Checks:
  - Read the changed declaration and label each parameter's apparent role from its type, name, and nearby code, marking relationships that cannot be established from the diff as unknown.
  - Inspect the helper definition and available callers to determine whether a proposed subset is consistently used together as one nameable concept.
  - Compare direct parameters with the proposed structure and verify that its name and members expose a relationship rather than merely reducing the visible argument count.
  - If a structure is introduced, inspect the changed declaration, definition, and callers for consistent construction and use without inferring ownership or lifetime changes that the patch does not establish.
- Counterexamples:
  - Keep parameters direct when they serve independent roles and the proposed structure would conceal those dependencies.
  - A long declaration alone does not justify a wrapper when no coherent subset can be identified from the implementation and uses.
  - Do not force independently optional values into one structure merely because they appear in the same helper signature.
- Taste dimensions: `interface_clarity`, `conceptual_cohesion`, `evidence_boundaries`
- Source intents: `hgcc:60174:8cdd41db_b72d20da`
- Related cards: `HG-EXP-08929729C8F93E2B`
