# ir_assumption_validation

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-15234A8EA9FA4008` - Ask for a concrete witness of a surprising assignment shape

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Investigative request: resolve the shape question after a concrete witness addresses it; this is not a general width-query mandate.`.
- Judgment: When a width-query change is justified by the claim that a GIMPLE assignment left-hand side can have an array type, ask for a small concrete GIMPLE example that exhibits that exact shape and the observed query result.
- Reviewer intent: Test the non-obvious claim that a GIMPLE assignment left-hand side can have the array type motivating a width-query change.
- Desired quality: Evidence-backed review of the exact GIMPLE shape on which a width-query change depends.
- Rationale: An unusual IR-shape assertion is a premise of the patch's justification. A concrete contrasting witness lets the reviewer validate that premise without turning the observation into a general rule about the correct replacement query or additional failure modes.
- Scope: Loop type-promotion width-accounting changes whose justification relies on an array-typed MEM_REF assignment left-hand side.
- Applies by paths: `hcc1/tree-loop-type-promotion.cc`, `**/*type*promotion*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `GIMPLE_ASSIGN`, `MEM_REF`, `TYPE_PRECISION`, `TYPE_SIZE`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect whether the change's justification actually depends on an array-typed GIMPLE assignment left-hand side rather than only ordinary scalar assignments.
  - Request or inspect a small GIMPLE example showing the claimed assignment left-hand side and its type.
  - Record the observed TYPE_PRECISION result for that witness and, when useful, contrast it with a scalar MEM_REF example.
  - Stop at validating the claimed shape and observation; do not infer replacement-query correctness or other failure modes without separate evidence.
- Counterexamples:
  - The changed path is explicitly limited to scalar assignment left-hand sides, so an array-typed witness is outside the patch's supported input shape.
  - The patch already supplies an inspectable example showing the exact array-typed assignment and observed query result, making another witness request redundant.
- Taste dimensions: `evidence_quality`, `explicit_ir_assumptions`
- Source intents: `hgcc-plugin:64836:7dc01ae7_29821bed`
- Related cards: `HG-EXP-03D957580EB29C88`, `HG-EXP-6C12A78271769EBD`, `HG-EXP-8D99E700251B7B9F`, `HG-EXP-A311B30644FB96BE`, `HG-EXP-BDBF5D458525C139`, `HG-EXP-D02DA9883FBB7F35`
