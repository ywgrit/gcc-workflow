# local_redundancy

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-A62F4432DBE8AD22` - Reuse already-derived loop values when the query is unchanged

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Maintainability cleanup when equivalence is visible in the diff; otherwise ask for a local justification rather than imposing reuse.`.
- Judgment: When a loop pass derives induction and bound values, versions the same loop, and immediately repeats the same derivation without evidence that different facts are needed, reuse the earlier values.
- Reviewer intent: Remove an immediately repeated derivation of induction and bound values when the earlier values for the same loop are still the intended inputs.
- Desired quality: Clear, nonredundant local data flow through the affected loop-versioning transformation.
- Rationale: The review exchange supports a local maintainability judgment that the second derivation was redundant. The supplied versioning evidence shows structural mutation but does not establish the validity of these particular values, so it supports a narrow equivalence check rather than a subsystem-wide invalidation or testing rule.
- Scope: Loop-pass patches that derive induction and bound values, invoke loop versioning on the same loop, and immediately repeat those derivations for the subsequent local use.
- Applies by paths: `hcc1/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`, `SSA`
- Applies by keywords: `loop_version`, `ite_var`, `bound_var`
- Applies by change_kinds: `implementation`
- Checks:
  - Within the changed function, locate induction or bound values derived before loop versioning and the corresponding queries afterward.
  - Compare the loop object, query inputs, and intended consumer to determine whether the later calls repeat the earlier derivation.
  - If the query and intended values are unchanged, request reuse of the existing variables and inspect their intervening assignments for accidental modification.
  - If recomputation is retained, identify a concrete changed input, different loop identity, or need to observe the transformed loop that makes the later values distinct.
- Counterexamples:
  - The later query intentionally targets the copied or otherwise different loop produced by versioning.
  - The intervening transformation changes or invalidates an input needed by the derivation.
  - The calls look similar but use different loop objects, SSA values, or analysis context.
- Taste dimensions: `avoid_redundancy`, `local_data_flow`
- Source intents: `hgcc-plugin:63219:eb4a18e4_6491c65d`
- Related cards: `HG-EXP-341D0367C3F59944`, `HG-EXP-D4294DCDFB3DC817`, `HG-EXP-D5C85DF41E94A50E`
