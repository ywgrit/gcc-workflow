# documentation_style

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-C9AEE79F98F4F2FE` - Capitalize ordinary prose in leading helper comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory documentation polish limited to the capitalization request.`.
- Judgment: When a newly added leading helper comment begins with ordinary prose, capitalize its opening word; preserve lowercase when the first token is a literal identifier, code fragment, or directive.
- Reviewer intent: Capitalize the opening prose in a newly added helper's leading comment.
- Desired quality: Polished leading helper comments that retain the spelling of literal identifiers and syntax.
- Rationale: Capitalizing ordinary opening prose makes a leading comment read as deliberate documentation. The evidence supports an advisory capitalization edit, but it does not establish sentence-completeness, punctuation, companion-declaration, or canonical-placement rules.
- Scope: Leading comments for newly added C++ helpers in plugin utility implementation files, limited to capitalization of opening prose.
- Applies by paths: `hcc1/*utils*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `get_oldest_affine_ssa`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Inspect the first lexical token of each added or revised leading helper comment and classify it as ordinary prose or a literal identifier, code fragment, or directive.
  - If ordinary prose begins with a lowercase word, request capitalization of that opening word and verify that the edit does not alter identifiers or code.
  - Do not add requirements about sentence completeness, punctuation, documentation placement, or consistency with an unseen declaration unless the diff supplies separate evidence for them.
- Counterexamples:
  - The first token is a lowercase identifier whose spelling must be preserved.
  - The text is generated, structured, or directive-like rather than an ordinary prose comment.
- Taste dimensions: `documentation_polish`
- Source intents: `hgcc-plugin:63925:418c1385_42780dd8`
- Related cards: `HG-EXP-07B2E7FCDAB67896`
