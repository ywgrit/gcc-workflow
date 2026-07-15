# multi_outcome_fix_coverage

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-19DFFB401489F784` - Require evidence for both claimed loop-pass outcomes

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Both outcomes are required completion criteria for a change making both claims. The evidence does not establish a particular threshold value, cost model, validation method, or broader loop-pass policy.`.
- Judgment: When a loop type-promotion change claims both a defect shared by analogous workload cases and a separate nonactivation addressed through a threshold change, require evidence for both outcomes before treating the change as complete.
- Reviewer intent: Ensure that a loop type-promotion patch claiming both a shared defect fix and restored threshold-based activation addresses both outcomes rather than only one.
- Desired quality: A two-objective loop type-promotion fix that establishes both the shared defect correction and restoration of the claimed activation without treating either result as evidence for the other.
- Rationale: The source states two patch objectives, and the metadata shows that the loop type-promotion implementation changed. It provides no implementation diff, reproducer, threshold definition, or result demonstrating either outcome. The evidence therefore supports retaining both outcomes as completion criteria, but not inventing a threshold mechanism, cost rationale, test form, or successful result.
- Scope: Loop type-promotion implementation changes that simultaneously claim to correct one defect shared by analogous workload cases and restore a separately missed transformation through a threshold edit.
- Applies by paths: `**/tree-loop-type-promotion.cc`, `hcc1/tree-loop-type-promotion.cc`, `/PATCHSET_LEVEL`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `tree-loop-type-promotion`
- Applies by change_kinds: `implementation`
- Checks:
  - Read the new change description and implementation diff and identify the edits intended to address each of the two claimed outcomes.
  - For the shared-defect claim, inspect the supplied reproducer, test, or result and determine whether it covers the analogous affected shapes rather than assuming that one observed success covers both.
  - For the activation claim, verify from the new code that the edited threshold lies on the reported rejection path and inspect evidence that the previously missed case now reaches the pass.
  - If either outcome lacks inspectable evidence, record that outcome as unestablished without supplying a mechanism or validation result absent from the diff.
- Counterexamples:
  - A patch that claims only a defect correction or only restored activation need not satisfy an unclaimed second objective.
  - If the missed activation is traced to legality, pattern recognition, or another non-threshold gate, a threshold-specific completion criterion is the wrong diagnosis.
  - Evidence for one transformed workload does not establish both outcomes unless it demonstrably exercises the shared defect and the separately claimed activation path.
- Taste dimensions: `complete_fix_scope`, `outcome_coverage`, `evidence_boundaries`
- Source intents: `hgcc-plugin:64836:c6a097c2_04acab89`
- Related cards: `HG-EXP-222290320F782F9F`, `HG-EXP-6941692AF39556E3`, `HG-EXP-76062C87C6925513`, `HG-EXP-9CB1335F21A6AA68`, `HG-EXP-EE5AC7433DD9F71D`
