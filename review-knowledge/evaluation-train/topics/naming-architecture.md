# naming_architecture

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-93C60BDC7F11A439` - Name Loop Passes for the Transformation, Not the Initial Workload

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Strong should-level naming guidance rather than a correctness blocker; request the broader name only when the patch's stated contract supports it.`.
- Judgment: When a new loop pass's stated semantics are broader than its initial workload, name it for the stable transformation mechanism rather than that workload.
- Reviewer intent: Avoid embedding an incidental initial workload in a pass name when the stated transformation is more general and its restrictions may be relaxed.
- Desired quality: A pass name that accurately communicates the stable transformation mechanism without claiming unsupported generality.
- Rationale: A workload label can imply a semantic restriction that the intended loop transformation does not have and can become misleading as incidental restrictions are relaxed. The author reported adopting a mechanism-oriented name and the reviewer closed the thread, but no later renamed file or revision is supplied, so the record supports the naming recommendation and acknowledgement only—not independent confirmation that the rename landed.
- Scope: New or renamed Tree SSA loop-optimization passes whose initial workload is narrower than the transformation contract stated in the patch.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-tensor-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `tensor`, `hoist`
- Applies by change_kinds: `implementation`, `new_file`, `rename`
- Checks:
  - Read the pass description and entry conditions and distinguish stable semantic requirements from restrictions of the initial workload.
  - Test the proposed name against a non-workload-specific input satisfying the same stated contract; if the name becomes misleading, prefer a mechanism-oriented term.
  - Before broadening the name, verify that the new term describes the transformation implemented today rather than only an aspirational future capability.
  - Within the rename diff, check that the file, header description, and pass-visible identifiers actually touched by the change use the chosen term consistently.
- Counterexamples:
  - Keep a workload-specific name when correctness genuinely depends on that workload's representation or behavior.
  - Do not choose a broader mechanism name when the pass's current semantic contract remains workload-specific and generalization is only aspirational.
  - A workload word used only in a motivating example need not be removed when the pass name itself accurately describes the mechanism.
- Taste dimensions: `semantic_naming`, `abstraction_stability`, `discoverability`
- Source intents: `hgcc:59832:52e964e5_7f87d652`
