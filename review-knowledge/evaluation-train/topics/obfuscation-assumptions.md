# obfuscation_assumptions

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-EB79D965298D57E9` - Clarify Whether Obfuscation Covers Added Literals

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Clarification only; no concealment mandate or corrective action is established.`.
- Judgment: When a transformation embeds recognizable function-name strings and the review discusses code obfuscation, ask whether that process covers those literals; do not infer a concealment requirement or a result from thread resolution.
- Reviewer intent: Surface whether recognizable function-name literals remain visible after the obfuscation process being discussed.
- Desired quality: An explicit, evidence-calibrated account of whether the relevant obfuscation stage transforms newly added recognizable literals.
- Rationale: The diff shows plaintext function-name strings used for matching. The thread asks whether they remain visible after obfuscation, and the reply indicates that source-code obfuscation apparently is not performed. No resulting visibility, concealment requirement, or mitigation is supplied, so the reusable lesson is a clarification question only.
- Scope: New recognizable function-name string tables in an obfuscation-related C++ transformation review; excludes general string tables, mandatory concealment, and security guarantees.
- Applies by paths: `hccx/*unswitch*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `x264`
- Applies by change_kinds: `implementation`, `new_file`
- Checks:
  - Locate newly added tables or comparisons that embed recognizable function-name literals.
  - Ask which, if any, discussed obfuscation stage applies to those literals and whether the supplied patch evidence answers the visibility question.
  - Record post-obfuscation visibility as unknown when the discussion supplies neither an applicable mechanism nor an observation; do not convert the question into a concealment mandate.
- Counterexamples:
  - An ordinary string-based lookup with no obfuscation or concealment claim does not by itself justify demanding hidden literals.
  - A resolved discussion without changed source or visibility evidence does not demonstrate that the strings became concealed.
- Taste dimensions: `assumption_clarity`, `evidence_calibration`
- Source intents: `hgcc-plugin:63272:6135ceba_5efc31d8`
