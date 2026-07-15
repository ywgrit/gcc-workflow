# predicate_naming

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-EBF9A103C9761622` - Use Predicate Form for a Target-Call Classifier

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory naming nit for this helper shape; not a subsystem suffix requirement.`.
- Judgment: When a pure Boolean helper answers whether a statement is an eligible target call, consider a positive predicate-form name that reads as that question at call sites.
- Reviewer intent: Expose both target-call meaning and the Boolean result in a classifier's name.
- Desired quality: A helper name that makes its Boolean target-call classification clear at call sites.
- Rationale: The supplied helper returns a Boolean and its body classifies eligible call statements; the reviewer proposed a target-call predicate name as a nit. The same context contains other Boolean helpers with check-style names, and the supplied patch window still shows the original name, so the evidence supports one local semantic naming preference rather than a subsystem-wide suffix convention or a verified rename.
- Scope: A newly introduced Boolean statement classifier whose body selects eligible non-builtin target calls; excludes action routines, status-returning validation, and unrelated Boolean helpers.
- Applies by paths: `plugin/hcc1/tree-reference-argument-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `stmt_check`, `target_call_p`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Read the helper's return type and body and confirm that it only classifies whether a statement is the target kind of call.
  - Read representative call sites and decide whether a positive target-call predicate name describes the Boolean result more directly than the generic check name.
  - Treat the suggestion as local to this helper shape; do not infer that every Boolean helper in the component must use the same suffix.
  - If the rename appears in the diff, verify that its declaration, definition, and references use one name.
- Counterexamples:
  - A helper that mutates statements or returns a status or diagnostic result is not a pure target-call predicate merely because callers test its result.
  - A Boolean helper that checks basic-block or parameter validity should not be renamed as a target-call predicate merely to share a suffix.
  - Mixed nearby naming does not establish a subsystem-wide predicate-suffix rule.
- Taste dimensions: `semantic_precision`, `predicate_readability`
- Source intents: `hgcc:59504:694f5ebe_378f894d`
- Related cards: `HG-EXP-48C38652440C89F4`, `HG-EXP-6FBB9625C50C7C80`, `HG-EXP-D28AE448CEBB73E1`, `HG-EXP-F32A4B07F01599D8`
