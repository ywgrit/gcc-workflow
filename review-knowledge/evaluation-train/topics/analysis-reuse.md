# analysis_reuse

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-496FA63A8BA89873` - Compare manual memory-reference parsing with shared analysis

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Investigative review question: ask for an interface-fit explanation, but do not mandate replacement, cross-checking, assertions, dump inspection, or shape-specific tests.`.
- Judgment: When a GIMPLE trap-analysis path manually derives a base and offset from a \`MEM_REF\`, compare their roles with \`DR_BASE_ADDRESS\`, \`DR_INIT\`, and \`DR_OFFSET\` and ask whether shared analysis can provide the specific potentially trapping operand as a tree; manual parsing may remain justified when it cannot.
- Reviewer intent: Evaluate whether shared data-reference components correspond to locally extracted memory-reference values and fit the operand representation required by the trap consumer.
- Desired quality: A deliberate choice between shared data-reference analysis and local \`MEM_REF\` parsing based on the consumer's actual representation needs.
- Rationale: The discussion established only a possible overlap: shared data-reference analysis was said to derive a \`MEM_REF\` base, while the consumer was said to require a particular potentially trapping operand in tree form. It did not establish a component mapping, a defect in the manual extraction, or that adopting shared analysis was feasible.
- Scope: C++ plugin GIMPLE code that manually recognizes array-shaped \`MEM_REF\` address components for a consumer identifying potentially trapping operands.
- Applies by paths: `plugin/hcc1/**/*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `MEM_REF`, `DR_BASE_ADDRESS`, `DR_INIT`, `DR_OFFSET`, `gimple_could_trap_without_operand_check`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the manual \`MEM_REF\` base and offset extraction in the changed code and identify how the resulting trees are consumed by the trapping decision.
  - Compare the roles of those local values with \`DR_BASE_ADDRESS\`, \`DR_INIT\`, and \`DR_OFFSET\` rather than assuming correspondence from their names.
  - Ask whether the shared analysis can return the specific potentially trapping operand in the form required by the consumer; if the record does not establish that fit, leave replacement open rather than demanding it.
- Counterexamples:
  - The consumer requires the exact potentially trapping operand as a tree and the available shared analysis does not supply that representation; retaining local parsing can be a reasoned outcome.
  - Code that merely constructs or inspects a \`MEM_REF\` without manually extracting address components for a trapping decision is outside this question.
- Taste dimensions: `reuse_before_specialization`, `representation_fidelity`
- Source intents: `hgcc:60493:449a5b93_e28f50d7`
- Related cards: `HG-EXP-03D957580EB29C88`, `HG-EXP-635DF7A3F553070D`, `HG-EXP-7B0FC9EDBA7B287A`, `HG-EXP-FE270D9B148A7C16`
