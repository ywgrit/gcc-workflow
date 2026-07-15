# build_diagnosis

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-263C635A9C6DB101` - Diagnose a template header move before prescribing inline

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory evidence request. Do not mandate inline, header placement, explicit instantiation, or a linkage scheme from this history alone; ask for the diagnostic and a successful build of the actual uses before claiming a build remedy.`.
- Judgment: When moving a C++ function-template helper from a feature source file to a utility header is reported to cause a build failure, capture the diagnostic and verify the moved form at its actual uses before attributing success to inline. The accepted combination of a header move and inline does not by itself establish which change was necessary.
- Reviewer intent: Explore utility placement for a local function template without turning an undiagnosed try-inline outcome into a general build rule.
- Desired quality: An evidence-backed placement and build decision for the helper, limited to its actual uses and diagnostic.
- Rationale: The thread contains a tentative utility-placement suggestion, an unspecified build-error report, a suggestion to try inline by analogy with nearby template helpers, and acceptance after both placement and inline changed. It supplies neither the diagnostic nor evidence of multiple consumers or causal isolation. The no-hit current-source record does not fill those gaps, so explicit-instantiation, linkage, duplicate-emission, and cross-translation-unit requirements are unsupported here.
- Scope: The same patch shape in which a local C++ function-template helper is proposed for a related utility header after an unspecified build failure; no multiple-consumer or cross-translation-unit premise is assumed.
- Applies by paths: `hcc1/*.cc`, `hcc1/*.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `template`, `inline`, `vec`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Locate the helper definition and every actual call site in the changed source and destination header; do not assume additional consumers.
  - Capture or reproduce the precise compiler or build diagnostic associated with the proposed move.
  - Where practical, evaluate placement and inline separately; if both change together, report that their individual necessity remains unproven.
  - Build the affected target with the resulting header-defined form and compare that form with the nearby template pattern cited by the patch.
- Counterexamples:
  - A one-use template remains in its feature source file and builds successfully, so this history does not require relocating or marking it inline.
  - A reproduced diagnostic identifies a cause unrelated to inline, so adding inline is not an evidence-backed remedy.
  - An ordinary non-template helper is being moved solely for ownership reasons; this template-build question does not determine its linkage strategy.
- Taste dimensions: `build_correctness`, `evidence_calibration`
- Source intents: `hgcc-plugin:63087:2d7495da_4f5eba4d`
- Related cards: `HG-EXP-47B0FA87CC5BCA83`
