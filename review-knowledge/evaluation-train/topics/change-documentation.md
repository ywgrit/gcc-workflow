# change_documentation

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-6B160A4B14D54E07` - Explain how coordinated optimizer changes work together

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory clarity recommendation; request a fuller explanation of the coordinated mechanisms, but do not block solely because quantitative performance figures are absent.`.
- Judgment: When an optimizer feature coordinates a transformation, a memory-behavior change, and supporting analysis or remapping, revise the commit message so it explains each part and how they cooperate. Quantitative performance figures may be useful but are optional.
- Reviewer intent: Make a multi-part optimization change understandable from its commit message by describing each mechanism and the relationship among them, while treating speedup figures as optional context.
- Desired quality: Clear, self-contained history for a coordinated optimization without turning optional benchmark detail into an acceptance gate.
- Rationale: The supplied message briefly listed several components and an intended benefit. The reviewer proposed a fuller, structured explanation and said speedup figures could also be added. The discussion supports a clarity-and-completeness recommendation, not requirements for benchmark provenance, expectation labeling, or quantitative substantiation.
- Scope: Commit-message review for a loop-optimization feature that coordinates a loop transformation, altered store behavior, and a supporting remapping or analysis stage.
- Applies by paths: `/COMMIT_MSG`, `gcc/tree-*.cc`
- Applies by languages: `commit-message`
- Applies by ir: `LOOP`
- Applies by keywords: `strip`, `non-temporal`, `array-data-relayout`
- Applies by change_kinds: `commit_message`
- Checks:
  - Compare the commit body with the change and identify each substantive transformation, memory-behavior change, and supporting analysis or remapping component.
  - Verify that the message explains what the supporting component contributes and how the main optimization uses it, rather than merely listing additions.
  - Check that the subject names the principal feature and that the body explains its intended cache or memory behavior in understandable terms.
  - Treat quantitative speedup figures as optional; do not demand a workload, baseline, configuration, evidence protocol, or expectation relabeling solely from this lesson.
- Counterexamples:
  - A focused change with one mechanism and an already clear explanation does not need a multi-part feature breakdown.
  - A coordinated optimization is already explained clearly; absence of benchmark figures alone is not a defect under this lesson.
  - A request concerned only with benchmark substantiation is a different review question and should not replace the supported clarity request.
- Taste dimensions: `self_explanatory_change_history`, `conceptual_cohesion`
- Source intents: `hgcc:59381:c3bf7b42_00381f07`
- Related cards: `HG-EXP-13E508B8EA414ED5`, `HG-EXP-4BB5507217D1F9B8`, `HG-EXP-ED1740C4191B6A2C`, `HG-EXP-FC6F718A9556D746`
