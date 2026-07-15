# interface_documentation

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-76193B1B2BB8CD4F` - Keep positional macro comments aligned with calls

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required when the current fragment demonstrably has no argument corresponding to the documented position; otherwise request clarification before removal.`.
- Judgment: In a hand-maintained macro-list fragment, align the positional parameter comment with the arguments present in the invocations; do not retain a named position that no call supplies.
- Reviewer intent: Remove a parameter name from a macro-list comment when the adjacent invocations have no corresponding argument.
- Desired quality: Hand-maintained interface comments whose positional parameter lists agree with the calls they describe.
- Rationale: A parameter label with no corresponding argument makes the nearby interface description disagree with every visible invocation. The supplied snapshot establishes this review shape but does not verify a later correction or establish a licensing-header policy.
- Scope: Hand-maintained macro invocation lists in include-definition fragments where a nearby positional comment describes each argument.
- Applies by paths: `include/*.def`
- Applies by languages: `text`
- Applies by ir: `NONE`
- Applies by keywords: `PLUGIN_PASS_DEF`
- Applies by change_kinds: `documentation`, `interface`, `new_file`
- Checks:
  - Count the named positions in the parameter comment and the arguments in each invocation, then compare their order and arity.
  - Inspect the macro definition or generator contract for optional, variadic, or implicit positions before declaring a label stale.
  - Verify the documentation correction in the current diff itself; do not treat an acknowledgement as evidence that the file was changed.
- Counterexamples:
  - A macro contract explicitly defines an optional or variadic position that some invocations omit.
  - A generated fragment documents an authoritative schema superset and is not meant to mirror each emitted invocation literally.
- Taste dimensions: `documentation_accuracy`, `local_consistency`
- Source intents: `hgcc-plugin:62861:84e58f05_5c433636`
- Related cards: `HG-EXP-FBA418F0309209F0`

## `HG-EXP-CFD1CEFA5F79DD0F` - Document hidden behavior of a nontrivial search helper

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-severity advisory documentation request when the helper's caller-visible behavior is not inferable; not a blanket function-comment requirement.`.
- Judgment: Consider a concise leading comment for a newly introduced search helper when its signature does not reveal the traversal interval, output update, or boolean-result meaning; document only those caller-visible semantics.
- Reviewer intent: Make a helper's traversal boundary, output-parameter mutation, and result meaning understandable without reconstructing them from its implementation.
- Desired quality: Locally understandable internal helper interfaces.
- Rationale: A signature containing start and end positions, an iterator passed by reference, and a boolean result does not necessarily reveal whether the end is included, how the iterator changes, or what success means. A concise comment can expose those semantics without restating the implementation. The source supports only a low-severity documentation request: the author reported adding a comment and the reviewer acknowledged the reply, but the supplied revision does not show that later edit. The no-exact-hit record does not confirm that the helper or comment exists in current upstream source.
- Scope: New or materially changed nontrivial static search helpers in tree-SSA loop sources whose signatures hide traversal, output, or result semantics.
- Applies by paths: `gcc/tree-ssa-loop-prefetch.cc`, `gcc/tree-ssa-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `find_prefetch_insertion_bb`, `target_bsi`
- Applies by change_kinds: `implementation`, `interface`, `documentation`
- Checks:
  - Read the new helper's signature, body, and changed call sites, and identify any traversal boundary, output mutation, or return meaning that is not evident from its names and types.
  - If such behavior is non-obvious, check for a leading comment that states it accurately and concisely.
  - Verify that the comment describes stable caller-visible behavior rather than narrating individual loop or branch steps.
- Counterexamples:
  - A short helper whose name, types, and expression fully reveal its behavior does not need a comment that merely repeats the code.
  - Internal control-flow details that callers neither observe nor rely on should not be promoted into the documented contract.
- Taste dimensions: `explicit_invariants`, `local_understandability`
- Source intents: `hgcc:60706:6e37d906_a4cc23bb`
