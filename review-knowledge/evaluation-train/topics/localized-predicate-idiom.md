# localized_predicate_idiom

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-19D427126D3F3A1C` - Prefer the dedicated predicate for a guarded zero-tree test

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `A localized preference evidenced by one replacement request; no behavioral failure, blocking severity, null-input contract, or broader enforcement rule is established.`.
- Judgment: For the narrow shape of an existing non-null guard followed by an integer-tree equality test against a zero node, prefer the dedicated integer-zero predicate only after current API inspection confirms operand suitability. Preserve the guard, evaluation order, and every unrelated condition term.
- Reviewer intent: Express a guarded integer-tree zero test with the dedicated predicate while leaving the guard and surrounding condition intact.
- Desired quality: A direct semantic spelling of the zero test with no unintended change to control behavior.
- Rationale: The direct evidence is a predicate-substitution request followed by an acknowledgment. This establishes a localized expression preference, not a demonstrated defect, predicate contract, or repository-wide rule. The supplied current-source excerpts show guarded uses elsewhere but do not define accepted inputs, so suitability must be checked in the new context.
- Scope: Loop-pass implementation edits with an already guarded tree-valued step tested for equality with a zero node through a general constant comparator.
- Applies by paths: `**/tree-loop-*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `DR_STEP`, `tree_int_cst_compare`, `size_zero_node`, `integer_zerop`
- Applies by change_kinds: `implementation`
- Checks:
  - Find a changed condition that already guards a tree-valued step and uses a general constant comparator solely for equality with a zero node.
  - Inspect the operand's construction and the current predicate declaration or implementation before concluding that the dedicated predicate accepts that operand.
  - Compare the complete boolean expression before and after the substitution, preserving the non-null guard, short-circuit order, and all unrelated terms.
  - Inspect the resulting diff itself; a reply acknowledging the suggestion does not establish which expression was committed.
- Counterexamples:
  - An ordering comparison, nonzero relation, or comparison of an operand unsuitable for the integer predicate is outside this preference.
  - A rewrite that removes or reorders the existing guard is not justified by the predicate-substitution request.
  - Examples of the predicate in another subsystem do not establish a repository-wide preference or its contract for the operand under review.
- Taste dimensions: `semantic_directness`, `behavior_preservation`, `evidence_boundaries`
- Source intents: `hgcc:62809:ba5bd90a_43b4745e`
- Related cards: `HG-EXP-2D7D9C29C03B98A6`, `HG-EXP-4A4502CD0C945E9F`, `HG-EXP-7E7B46230A7AA3FD`
