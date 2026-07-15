# ir_assumption_evidence

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-6C12A78271769EBD` - Request an IR witness for a surprising assignment type

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Investigative evidence request when the premise is not otherwise demonstrated; it does not by itself mandate a particular width query or regression test.`.
- Judgment: When an analysis change relies on the claim that a GIMPLE assignment left-hand side can have an unusual aggregate or array type, ask for a reduced or concrete IR example that exhibits that shape.
- Reviewer intent: Require concrete GIMPLE evidence for a non-obvious assignment left-hand-side type used to justify an analysis change.
- Desired quality: Reviewable IR-shape assumptions supported by a concrete witness and an ordinary comparison case.
- Rationale: The review question challenged a non-obvious assignment shape, and contrasting aggregate-like and scalar memory-reference examples supplied evidence for that premise. Those examples establish neither the generally correct width metric nor additional downstream hazards, so the lesson remains an investigative request.
- Scope: GIMPLE assignment analysis in loop type-promotion code when a proposed change is justified by an unusual aggregate-like or array-typed left-hand-side memory reference. It does not establish a rule for condition operands or select a width API.
- Applies by paths: `hcc1/tree-loop-type-promotion.cc`, `**/*type*promotion*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `GIMPLE_ASSIGN`, `MEM_REF`, `TYPE_PRECISION`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the exact assignment left-hand-side type assumption on which the changed analysis depends.
  - Obtain a reduced or concrete GIMPLE example that reaches the affected assignment path and exposes the left-hand-side form and type.
  - Use an ordinary scalar assignment as a comparison when it helps demonstrate why the questioned shape is unusual.
  - Confirm that the witness establishes only the operand-shape premise; review any replacement width operation or additional failure claim using separate evidence.
- Counterexamples:
  - The patch already contains a clear GIMPLE witness exhibiting the exact left-hand-side type, so requesting another example would be redundant.
  - The changed logic does not depend on an unusual assignment left-hand-side type, so an aggregate witness would not test its premise.
  - The affected path is demonstrably restricted to scalar left-hand sides, making the questioned aggregate shape unreachable there.
- Taste dimensions: `evidence_discipline`, `ir_reasoning`
- Source intents: `hgcc-plugin:64836:7dc01ae7_29821bed`
- Related cards: `HG-EXP-15234A8EA9FA4008`, `HG-EXP-8D99E700251B7B9F`, `HG-EXP-A311B30644FB96BE`
