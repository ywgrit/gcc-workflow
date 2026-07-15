# maintainability_state_modeling

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-17869E1B1751AA00` - Remove only locally redundant reduction-type predicates

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Recommended local cleanup once the single-type population path is established; removing the data-structure field requires separate evidence that no remaining consumer needs it.`.
- Judgment: Remove a reduction-type predicate from a local scan only when the visible population path admits that single type; that local redundancy alone does not justify deleting the type field.
- Reviewer intent: Eliminate a repeated type distinction in a local reduction matcher while preserving type state still used by diagnostics.
- Desired quality: Local matching predicates reflect reachable states without erasing information required by other consumers.
- Rationale: When a local population path fixes a reduction type, testing that type again in its consuming scan represents an alternative that the path cannot produce. Removing only the repeated predicate clarifies the local invariant, while a diagnostic or other consumer may still justify retaining the underlying field.
- Scope: Local loop-reduction scans in tree-based unroll code where the patch exposes a single-type population path and proposes removing only the repeated type predicate.
- Applies by paths: `hcc1/tree-precunroll.cc`, `hcc1/tree-*unroll*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `DOUBLE_RTYPE`, `m_reductions`
- Applies by change_kinds: `implementation`
- Checks:
  - Within the changed producer-to-scan path, identify each insertion into the scanned reduction sequence and verify that every inserted record receives the same type.
  - Confirm that the proposed edit removes only the already-fixed type predicate and preserves independent eligibility checks on the scanned value.
  - Inspect other reads of the type field; if diagnostics or another consumer still use it, limit the cleanup to the redundant predicate.
- Counterexamples:
  - An alternate insertion path can add records of another reduction type.
  - The scan deliberately validates records received from a producer whose type contract is not locally established.
  - The patch removes the type field even though diagnostic or behavioral consumers still read it.
- Taste dimensions: `explicit_invariants`, `minimal_state`
- Source intents: `hgcc-plugin:63219:fa9b9d93_54c0b492`
- Related cards: `HG-EXP-70C131FC4F41F73D`, `HG-EXP-BF4B574D7CD7C8ED`, `HG-EXP-C642BDEF46D17048`, `HG-EXP-EE78055EAAD05C6D`
