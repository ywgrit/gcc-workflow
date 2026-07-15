# ir_readability

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-2C1A5EAA20C5473F` - Prefer direct edge-role access for loop PHI inputs

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory nit only; do not treat positional access or value comparison as a correctness defect without separate evidence.`.
- Judgment: When a two-input loop PHI is already interpreted by preheader and latch roles, prefer selecting each input through the corresponding recognized edge when that is clearer than scanning fixed positions or comparing against another fetched operand.
- Reviewer intent: Make loop-PHI code express which input comes from the preheader or latch without recovering that role through a fixed-position scan or conditional value comparison.
- Desired quality: Concise loop-PHI handling whose preheader and latch roles are visible in the operand lookup.
- Rationale: Direct role-based selection can make the intended preheader/latch distinction visible and remove local scan or conditional-selection indirection. The evidence does not establish that positional selection is incorrect or that the suggested post-review form was implemented, so this remains an advisory clarity preference.
- Scope: C++ loop analysis in IPA-style plugin code where a two-input GIMPLE PHI is already interpreted as carrying distinct preheader and latch inputs.
- Applies by paths: `plugin/hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `LOOP`, `PHI`, `SSA`
- Applies by keywords: `PHI_ARG_DEF_FROM_EDGE`, `gimple_phi_arg_def`, `loop_latch_edge`, `loop_preheader_edge`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify whether the diff assigns distinct preheader or latch meaning to particular PHI inputs and confirm that the surrounding loop shape provides those roles.
  - Compare any fixed-index scan or conditional selection with a lookup through the already available role-specific edge; prefer the direct form only when it preserves the admitted PHI cases and improves local clarity.
  - Verify that each role-specific lookup uses the intended edge and that the subsequent predicate is unchanged by the refactor.
- Counterexamples:
  - A generic PHI walk that applies the same operation to every incoming value does not need preheader- or latch-specific lookup.
  - A PHI whose incoming edges are not classified as the canonical preheader and latch requires general predecessor handling rather than this two-role form.
  - Positional access can remain reasonable when the local construction contract deliberately establishes that order and the positional expression is clearer than introducing edge lookup.
- Taste dimensions: `control_flow_readability`, `local_simplicity`, `semantic_clarity`
- Source intents: `hgcc:60135:c7a645f6_2f512190`, `hgcc:60135:fc95ad4f_4db351ae`
- Related cards: `HG-EXP-41D9A93FDDE221D9`, `HG-EXP-478958CDBF95E764`, `HG-EXP-69D96D7545DDB96E`, `HG-EXP-72F65CD3742308B6`, `HG-EXP-8DF77EBE9DD5111A`, `HG-EXP-A23260707868480C`, `HG-EXP-C6D050FB11611E3D`, `HG-EXP-DC1CDF91C333C7DC`
