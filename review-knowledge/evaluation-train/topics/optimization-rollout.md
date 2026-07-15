# optimization_rollout

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-EC6A42B226F90A2A` - Keep an unqualified new optimization opt-in

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Acceptance-level for the supplied rollout shape: keep the concern open until the default or control and companion work are addressed. The evidence does not establish a project-wide policy for every pass.`.
- Judgment: When review of a newly added optional plugin optimization shows it is default-on while test-case support and stress testing remain incomplete, request an explicit opt-in control that defaults off and make the option description and companion test change reviewable with the implementation.
- Reviewer intent: Keep a newly introduced optional optimization controllable and non-default until the stated test support and stress qualification are complete, with its companion configuration work visible to reviewers.
- Desired quality: A staged optimization rollout with an explicit default-off control and coordinated option description and test work.
- Rationale: An explicit default-off control permits focused evaluation without making an unfinished feature ambient. In the source, the reviewer tied default-on rollout to completion of test support and stress testing and asked that option configuration, description, and companion tests be coordinated. The supplied file list does not independently demonstrate the reported external artifacts or final default state.
- Scope: Introduction of a new optional GIMPLE loop optimization in plugin code while its enable option, test-case support, stress testing, or configuration description is still being completed.
- Applies by paths: `/PATCHSET_LEVEL`, `plugin/hcc1/*.cc`, `plugin/hcc1/**/*.cc`, `plugin/**/CMakeLists.txt`, `CTests/config/**/*.xml`
- Applies by languages: `c++`, `cmake`, `gcc-option`, `text`
- Applies by ir: `GIMPLE`, `LOOP`, `CONFIGURE`, `TESTSUITE`
- Applies by keywords: `NEXT_PASS`
- Applies by change_kinds: `implementation`, `option`, `build`, `test`, `documentation`
- Checks:
  - Trace the new pass registration, gate, and controlling option to determine whether the optimization is active by default.
  - Check whether the review actually records completion of the test-case support and stress testing that the proposed default-on state relies on.
  - Locate the companion test, option-configuration, and description changes in the diff or a linked review topic, and verify that the documented default agrees with the implementation.
  - Treat work reported only in a reply as unverified until the corresponding artifacts are visible to the reviewer.
- Counterexamples:
  - An established optimization retains an already-qualified default and the patch does not broaden its activation.
  - The transformation is mandatory lowering or required for correctness rather than an optional optimization.
  - The new optimization is already explicitly opt-in and its companion test and configuration work are visible, so the evidenced rollout concern is satisfied.
- Taste dimensions: `deterministic_configuration`, `staged_rollout`, `review_traceability`
- Source intents: `hgcc:59381:2bb42758_20fcc0d1`
- Related cards: `HG-EXP-383B4714CBA09A4F`, `HG-EXP-6941692AF39556E3`
