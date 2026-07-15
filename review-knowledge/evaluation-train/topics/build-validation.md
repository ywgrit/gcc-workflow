# build_validation

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-9DF84C1A15A476CB` - State the intent of stronger debug-build checking

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory motivation for the evidenced debug-build change; it establishes no diagnostic experiment, performance gate, release policy, or proven root cause.`.
- Judgment: When a build-setup patch is intended to enable additional validity checks for routine developer debug builds, make the \`--enable-checking\` change explicit and describe earlier feedback as the goal; do not present a prior internal compiler error as proof that omitted checking caused it.
- Reviewer intent: Motivate enabling additional validity checking in routine developer debug builds so suspected consistency problems have a chance to surface earlier, without claiming that omitted checking caused a prior compiler failure.
- Desired quality: A routine debug configuration that explicitly requests the intended validity checking and labels its causal motivation as speculative.
- Rationale: The patch subject and file summary support an intent to enable more validity checks in a debug build, while the comment explicitly presents the connection to an observed compiler failure as a guess. The supplied context omits the changed line, exact checking mode, prior effective configuration, behavior, and cost evidence, so it supports neither a root-cause conclusion nor a broader configuration policy.
- Scope: Build-setup changes intended to enable additional \`--enable-checking\` validity checks in routine developer or debug configurations.
- Applies by paths: `/PATCHSET_LEVEL`, `build-script/*.sh`, `build-script/build-setup.sh`
- Applies by languages: `shell`, `gcc-option`, `none`
- Applies by ir: `CONFIGURE`
- Applies by keywords: `--enable-checking`
- Applies by change_kinds: `build`, `option`, `script`
- Checks:
  - Inspect the before-and-after configure invocation and record the exact \`--enable-checking\` argument changed by the diff.
  - Confirm that the changed invocation belongs to the developer or debug configuration named by the patch's purpose.
  - Check that any reference to an earlier compiler failure is presented as motivation or hypothesis unless separate evidence establishes causality.
  - Limit conclusions to the configuration shown in the diff; do not infer checking defaults, mode behavior, overhead, or policy for other presets.
- Counterexamples:
  - A change to a release preset is outside this lesson merely because it also edits a configure command.
  - A build-script patch that does not alter validity-checking configuration does not inherit this rationale from an unrelated compiler failure.
  - When direct evidence establishes a particular failure cause, review that evidence on its own rather than treating the cause as merely this speculative motivation.
- Taste dimensions: `fast_feedback`, `explicit_invariants`, `evidence_precision`
- Source intents: `hgcc:63634:7b87ccc7_4590fede`
- Related cards: `HG-EXP-CB623ABC1689168E`, `HG-EXP-D73C3F9A9A7DF676`
