# diagnostic_precision

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-E9E3F7836A466432` - Do not warn for an expected repaired state

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory simplification; the source treated it as non-blocking and did not expose the resulting code.`.
- Judgment: Suppress a warning for a CFG shape that is an expected input to an immediate deterministic repair; retain diagnostics for unhandled, failed, or contract-violating states.
- Reviewer intent: Reserve diagnostics for anomalous states that require investigation or action, not expected states that the transformation immediately repairs.
- Desired quality: Quiet, actionable diagnostics that distinguish handled transformation states from genuine failures.
- Rationale: Warning about a state the same path immediately normalizes can make dumps noisy and imply a defect that requires no action. The supplied current-source evidence contains generic GIMPLE_COND sites but does not show the local repair helper, its warning, or the resulting patch, so this is a narrow diagnostic-taste judgment rather than a claim about current upstream behavior.
- Scope: Loop-transformation branches that immediately normalize an expected one-successor conditional CFG state.
- Applies by paths: `gcc/tree-*loop*.cc`, `gcc/tree-loop-group-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `DIAGNOSTICS`, `GIMPLE`, `LOOP`
- Applies by keywords: `GIMPLE_COND`, `strip_cond_and_mark_fallthru`
- Applies by change_kinds: `implementation`
- Checks:
  - For each warning on the repair branch, follow every exit and determine whether the state is expected and the repair always completes before return.
  - Run the targeted transformation case with diagnostic or dump capture and verify that the expected repair path emits no warning.
  - Exercise an intentionally unhandled or failed-repair case and verify that any retained diagnostic identifies a condition requiring investigation.
  - Search callers and tests for reliance on the warning as an oracle or contract signal before removing it.
- Counterexamples:
  - Keep a diagnostic when the state indicates an upstream invariant violation even if execution can recover.
  - Keep a diagnostic when repair can fail, loses information, or requires user or developer action.
  - A checking assertion may still be appropriate for an impossible state even when a user-facing warning would be noise.
- Taste dimensions: `diagnostic_precision`, `focused_patches`
- Source intents: `hgcc:65009:8f772764_40c92672`
- Related cards: `HG-EXP-4F0343E6840AC71A`, `HG-EXP-7393D242CCA2E27A`

## `HG-EXP-F82700F233EF1561` - Use the Stored Inlining Failure Reason

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Concrete diagnostic-improvement recommendation, conditional on verifying a compatible current converter and a populated failure field on the logged path.`.
- Judgment: When a custom inliner log branch already has a populated \`inline_failed\` value, use a verified subsystem conversion from that value to text rather than describing the failure-code category with a generic literal.
- Reviewer intent: Report the concrete reason represented by an inlining edge's failure code and reuse a compatible code-to-text facility instead of substituting a generic label.
- Desired quality: An inliner diagnostic that preserves the stored failure code's specific meaning through one verified code-to-text mapping.
- Rationale: The supplied branch classifies a structured inlining-failure value but emits a generic severity-style description. The review proposes obtaining the concrete reason through an existing conversion facility, and the follow-up reports switching to a concrete error type. The cited current-source excerpt confirms only an assignment to \`inline_failed\`; it does not establish the converter, tests of the field, or availability of the custom logging path through a standard inliner dump.
- Scope: Custom inliner logging branches that classify a populated call-edge failure code and need to render its concrete reason.
- Applies by paths: `gcc/ipa-*.cc`, `gcc/ipa-inline.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `DIAGNOSTICS`
- Applies by keywords: `inline_failed`, `CIF_FINAL_ERROR`, `cgraph_inline_failed_string`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the logged edge's \`inline_failed\` value to the assignments that can reach the changed branch and confirm that the diagnostic reads the same edge and code.
  - Search the current inlining and callgraph sources by the failure field, representative enum values, and reason-string operations; inspect any converter's signature and input domain before requiring reuse.
  - Inspect the changed custom logging macro and its call site to verify that the converted reason is passed through without being replaced by a generic category or severity label.
  - If several concrete codes can reach the branch, verify their output through that custom logging path; do not assume that a standard detailed dump exercises the same code.
- Counterexamples:
  - A direct literal is reasonable when the branch represents one precise cause, states it accurately, and has no reusable structured reason.
  - Do not require an existing converter when its input domain excludes the stored code or its output omits context required by this diagnostic.
  - If the failure field is not populated on the logged path, formatting it is not a substitute for repairing or explicitly handling that data flow.
- Taste dimensions: `diagnostic_precision`, `reuse_existing_abstractions`, `evidence_scope`
- Source intents: `hgcc:64095:366959ba_e7b62fc5`
- Related cards: `HG-EXP-3A8A3A4D0D372182`, `HG-EXP-93E305430DE1A645`
