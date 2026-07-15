# defensive_correctness

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-8DFA025A8AE7939C` - Match lookup guards to the exact dereferenced key

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Review-blocking only when a reachable dereference lacks a valid same-key guarantee and can receive an absent result; no additional guard is required where the proof already dominates.`.
- Judgment: For each dereferenced lookup in a comparison branch, trace the exact map and key to a dominating presence proof. Add conservative failure only when that result can be absent on a supported path; do not duplicate a guard that already proves the same unchanged key.
- Reviewer intent: Determine whether every dereferenced map result in the comparison branch has a same-key presence proof, adding conservative rejection only for genuinely optional missing entries.
- Desired quality: Key-specific lookup safety without duplicate guards or unsupported assumptions about nullability.
- Rationale: The source branch dereferences several results from the same map. The base-derived lookup attached to the review has a dominating null check for the same key, so the supplied window does not demonstrate that this access can be absent; a different lookup in the branch would require its own proof. The current-source citation shows an unrelated MEM_REF use and does not verify the plugin map contract.
- Scope: C++ GIMPLE or IPA plugin comparison branches that derive a map key from MEM_REF and dereference multiple hash-map lookup results after a nearby presence check.
- Applies by paths: `hcc1/ipa-struct-reorg.cc`, `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `IPA`
- Applies by keywords: `MEM_REF`, `hash_map`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate every lookup result dereferenced in the changed branch and record its map and key expression.
  - For each dereference, locate a dominating proof for the same map and key and verify that no intervening mutation invalidates it.
  - Keep adjacent keys distinct when deciding whether a nearby presence check applies.
  - For a lookup without a proof, trace map population and reachable exceptional paths to determine whether absence is possible.
  - If supported absence is possible, verify that the branch rejects the case before dereference; if absence violates an internal invariant, expose that invariant instead of silently treating it as an ordinary unsupported case.
- Counterexamples:
  - A same-map, same-key presence check dominates the dereference and no intervening mutation can remove the entry, so another guard is redundant.
  - The lookup operation has a locally established contract that cannot represent absence.
  - Returning a conservative result would conceal an internal consistency failure that the surrounding code is expected to diagnose.
- Taste dimensions: `explicit_invariants`, `conservative_failure`
- Source intents: `hgcc-plugin:64289:cb155d5e_4bda74aa`
- Related cards: `HG-EXP-53AA26744FEFA526`
