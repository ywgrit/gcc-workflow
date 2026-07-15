# patch_scope_and_interface

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-45122CA3A531830B` - Require a Reachable Consumer for New Boolean-Controlled Modes

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `required patch-scope justification; remove or defer when no consumer exists`.
- Judgment: Treat a newly introduced mode as unjustified when no in-scope caller can select it and no test exercises it; remove or defer the mode unless a concrete consumer establishes its need.
- Reviewer intent: Keep optional modes out of a patch unless a concrete caller can select them and a test exercises their distinct behavior.
- Desired quality: A minimal, reachable, and reviewable interface without dormant feature paths.
- Rationale: An unselectable branch adds interface, review, and maintenance complexity without contributing behavior or supplying a path that can validate it. The authoritative checklist requires callers and purposes for new or constant-valued interface parameters, but the frozen source search found no exact API hit and therefore does not prove that the named mode or its dead path exists today.
- Scope: Boolean-controlled helper modes added to vectorizer implementation paths without an evident enabling caller.
- Applies by paths: `gcc/tree-vect-loop.cc`, `gcc/tree-vect*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `result_only_p`
- Applies by change_kinds: `implementation`, `interface`, `test`
- Checks:
  - Search the full tree for every direct and indirect caller and tabulate the argument values that can reach the new mode.
  - If every caller supplies the default or disabling value, remove the parameter and dependent branch or identify the concrete consumer included in the reviewed scope.
  - Add a focused test that selects the enabled mode and has an observable oracle distinguishing its behavior from the existing path.
  - Inspect wrappers, default arguments, function pointers, and generated registration before concluding that a simple textual absence proves unreachability.
- Counterexamples:
  - The reviewed series is treated as one unit and a later patch in that same unit supplies a real caller and focused test before the interface is committed.
  - Indirect dispatch or generated code can select the mode, and the patch provides concrete reachability evidence even though a simple call search does not.
- Taste dimensions: `minimal_patch_scope`, `exercised_interfaces`, `test_oracle_quality`
- Source intents: `hgcc:62809:68b04ce5_4b93a167`
