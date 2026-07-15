# ir_design

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-F970224939B50CCB` - Question SSA copies created only for transformed loop guards

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory simplification review; a copied definition is acceptable when it is necessary, and phase-specific representation differences are not correctness blockers by themselves.`.
- Judgment: When loop reshaping copies an induction-variable update solely to feed a newly created condition, consider using the existing SSA value if it is valid at that use; remove a special recognition case only when it exists solely for the redundant copy.
- Reviewer intent: Avoid retaining an extra induction-variable definition and a special recognizer form when both exist only because loop reshaping copied an update for a new guard.
- Desired quality: A simple loop SSA representation in which each new definition and recognition case has an independent purpose.
- Rationale: Checks performed before and after loop reshaping may legitimately encounter different loop forms, so differences in accepted forms do not by themselves establish inconsistent legality or unsoundness. A fresh SSA definition and its dedicated recognition branch are nevertheless avoidable complexity when the existing update can legally supply the same condition value. The no-exact-hit record does not establish the current implementation.
- Scope: GIMPLE loop reshaping that creates an exit or guard condition by copying an existing induction-variable update and adds recognition for the resulting SSA form.
- Applies by paths: `gcc/tree-ssa-loop-*.cc`, `gcc/tree-ssa-loop-manip.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `SSA_NAME`, `PHI`
- Applies by change_kinds: `implementation`
- Checks:
  - For each condition added while reshaping a loop, trace its operands to their SSA definitions and identify any copied induction-variable update.
  - Check whether the existing update's SSA name is valid on every path reaching the new condition and denotes the required value; retain a distinct definition when either condition fails.
  - Locate any recognition branch introduced for the copied form and determine whether it serves another transformation shape before proposing its removal.
- Counterexamples:
  - Keep a distinct definition when the original update does not dominate the new use or represents a different value.
  - Keep a recognition form that handles independently produced IR rather than only a copied update artifact.
  - Do not infer a defect merely because an earlier legality phase and a later transformation phase inspect different loop forms.
- Taste dimensions: `canonical_ir_representation`, `avoid_transformation_artifacts`
- Source intents: `hgcc:63979:0a0d8aed_c48ed004`
- Related cards: `HG-EXP-1A2F55340D01CAB4`, `HG-EXP-5DC499FA6AD60EAD`, `HG-EXP-CD55369C974C0B2C`, `HG-EXP-F1FF9BD7E553C3DB`, `HG-EXP-F2BA1F4829780B0A`
