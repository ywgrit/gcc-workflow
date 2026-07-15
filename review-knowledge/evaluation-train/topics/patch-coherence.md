# patch_coherence

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-A9181CB84A69744F` - Verify that a new internal helper has a visible use

- Lifecycle: `conflicted`; kind: `review_question`; generality: `case_specific`; enforcement: `Conditional actionable request: require a demonstrated use or omission only after checking the complete review scope and indirect references.`.
- Judgment: When a new file-local helper appears unreferenced in the displayed diff, search the complete patch for direct and indirect uses. If none is found, ask for its intended integration to be made visible or for the helper to be omitted.
- Reviewer intent: Ensure that each newly added file-local helper contributes to the patch or is omitted.
- Desired quality: A coherent implementation in which added internal helpers have a demonstrated purpose.
- Rationale: The supplied window shows a new file-local helper, and the reviewer reports that it has no call, but the window is not the complete file. The evidence therefore supports a reachability question rather than a definitive claim of non-use. The acknowledgement does not reveal the remedy. The cited checklist supports checking callers and demonstrated purpose, while the no-exact-hit record does not establish the historical helper's current disposition.
- Scope: New file-local helpers in C++ implementation changes where the reviewed material initially shows a definition but no use; the lesson does not establish whole-program reachability or the historical remedy.
- Applies by paths: `**/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `static`, `inline`
- Applies by change_kinds: `implementation`, `new_file`
- Checks:
  - Identify each newly added file-local helper in the diff.
  - Search the complete patch and relevant source for direct calls, address-taking, callback or registration entries, generated references, and conditionally compiled uses.
  - Distinguish a missing reference in the displayed window from an absence of references in the complete review scope.
  - If no supported use is demonstrated, request visible integration or omission and verify the revised code rather than relying on an acknowledgement.
- Counterexamples:
  - A helper referenced through a reachable callback or registration table has a demonstrated use even without a direct call expression.
  - A reference in another hunk or outside the displayed window defeats a conclusion based only on local context.
  - A non-file-local interface intended for external discovery requires a separate support-contract review.
- Taste dimensions: `patch_coherence`, `evidence_before_cleanup`
- Source intents: `hgcc-plugin:63281:25caa070_c0ee8960`
- Related cards: `HG-EXP-1B1DA8C516CA0DDC`
- Conflicting cards: `HG-EXP-5382A8E0B138A1DB`
