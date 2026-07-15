# correctness_documentation

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-C6DF5CB5C07F3947` - Document the local freshness premise in alias special cases

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Local documentation request for an otherwise implicit premise; not a standalone blocking proof or testing requirement.`.
- Judgment: When an alias or dependence condition relies on a compiler-inserted temporary array being newly created and disjoint from another data reference, document that local premise beside the condition.
- Reviewer intent: Make the local non-aliasing rationale for newly inserted temporary-array storage explicit at the dependence check that relies on it.
- Desired quality: Correctness-sensitive temporary-storage special cases explain their precise local premise without implying a general rule about generated storage.
- Rationale: Without a local explanation, readers must infer why the temporary is treated specially and may accidentally broaden the condition beyond its intended provenance. The evidence supports making this premise visible, but not a lifetime-wide escape proof or a rule for compiler-created storage generally. The supplied current-source search found no exact matching API, so broader applicability is unverified.
- Scope: The reusable patch shape is a GIMPLE or SSA loop-dependence change that recognizes tracked, compiler-inserted temporary-array storage and relies on its local provenance when comparing data references; it does not cover unrelated alias analysis or all generated storage.
- Applies by paths: `gcc/*loop*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`, `LOOP`
- Applies by keywords: `tmp_array_vars`, `DR_BASE_ADDRESS`, `refs_may_alias_p`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect added or modified alias and dependence conditions for a branch keyed to tracked compiler-created temporary-array storage.
  - If the branch relies on that storage being newly inserted and distinct from another data reference, check for a nearby comment stating that precise premise.
  - Compare the comment with the branch predicate and surrounding tracking so it does not claim that all temporaries or all compiler-created storage are non-aliasing.
- Counterexamples:
  - If the result is determined entirely by the ordinary alias query and no hidden freshness premise affects the decision, a freshness comment would be redundant or misleading.
  - User-provided or potentially shared storage cannot be made disjoint merely by adding a comment; that requires a separate correctness justification.
  - An existing adjacent comment that already states the same narrow premise need not be duplicated.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:62809:7e62299f_194318ce`
- Related cards: `HG-EXP-1D4249F056655408`, `HG-EXP-6365E2D26A44294E`, `HG-EXP-B9B342364574E37B`, `HG-EXP-C135FB4C18011186`
