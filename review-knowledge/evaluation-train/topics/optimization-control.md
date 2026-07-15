# optimization_control

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-6FEC0BF52BFCF8D2` - Gate a Vectorization-Related Loop Pass on Vectorization

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Require vectorization-dependent gating for this narrow pass pattern; an equivalent enclosing gate satisfies the concern, while a dedicated pass option remains advisory.`.
- Judgment: For a loop pass explicitly presented as vectorization-related, gate its activation on vectorization being enabled rather than enabling it unconditionally.
- Reviewer intent: Prevent a loop pass whose reviewed purpose is tied to vectorization from being activated when vectorization is disabled.
- Desired quality: Pass activation that reflects the evidenced vectorization dependency without turning a separate control option into a mandatory requirement.
- Rationale: The reviewer tied the new loop pass to vectorization and objected to unconditional activation, while describing a dedicated pass option only as preferable. The supplied revision window does not show the reported gate change, and the frozen current-source record contains no exact hit for the candidate. The authoritative excerpts provide general vectorization and pass-gate background but do not establish vectorization optionality or a rule for other loop transformations, so this lesson remains limited to the evidenced patch shape.
- Scope: C++ GIMPLE loop-pass patches in which the pass is explicitly presented as serving vectorization and its activation is added or changed.
- Applies by paths: `**/*loop*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `gate`, `gimple_opt_pass`
- Applies by change_kinds: `implementation`, `option`, `test`
- Checks:
  - Establish from the patch's purpose and code that the pass is tied to vectorization before applying this lesson.
  - Trace pass registration, its local gate, and any enclosing gates to determine whether the pass can execute when vectorization is disabled.
  - Compare pass dumps or equivalent execution evidence with vectorization enabled and disabled to confirm the intended activation boundary.
  - Keep the required vectorization gate distinct from the reviewer's advisory suggestion for a dedicated pass-specific option.
- Counterexamples:
  - A loop transformation remains necessary or independently useful when vectorization is disabled, so this source does not support gating it out.
  - An enclosing activation condition already makes the pass unreachable when vectorization is disabled, making another local gate redundant.
  - The pass is correctly gated on vectorization but lacks a dedicated option; this gate lesson alone does not make that advisory option mandatory.
- Taste dimensions: `explicit_activation_conditions`, `configuration_consistency`, `enforcement_calibration`
- Source intents: `hgcc-plugin:63331:f8ff3e28_b658660e`
- Related cards: `HG-EXP-405760617EA0C6AB`, `HG-EXP-A7112479B4670E71`
