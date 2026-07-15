# redundancy_simplicity

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-CAEB96D075BFF4AC` - Question Redundant Candidate Rediscovery

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Maintainability suggestion: remove or explain the repeated lookup, without imposing a particular number of phases or an iterator-safety proof obligation.`.
- Judgment: When a pass records a statement for later transformation, question a second scan from the beginning of its block whose only purpose is to find that same statement. Remove or justify the duplicate lookup; separate discovery and transformation loops are not themselves the concern.
- Reviewer intent: Eliminate repeated lookup of an already collected transformation candidate while allowing a deliberate collection phase to remain separate from mutation.
- Desired quality: Compact transformation staging that reuses collected candidate information and makes the purpose of each phase clear.
- Rationale: An already retained candidate identifies the operation of interest, so rescanning its block solely to relocate it repeats discovery and obscures what information the later stage actually needs. A separate first phase can still be appropriate when its stated purpose is candidate collection.
- Scope: GIMPLE memory-call specialization passes that collect candidate calls and later rescan each candidate's block before performing a block-splitting transformation.
- Applies by paths: `hcc1/specialize-mem.cc`, `**/*specialize*mem*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`
- Applies by keywords: `builtin_calls`, `gsi_start_bb`, `split_block`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace what each candidate record stores during discovery and what the later transformation loop recomputes.
  - Inspect any per-candidate block scan and determine whether it obtains information beyond locating the statement already retained by the pass.
  - If the scan only relocates the retained statement, ask whether the existing candidate data can be reused or augmented instead.
  - If discovery and transformation remain separate, verify from the diff that each phase has a distinct purpose rather than treating the phase count itself as a defect.
- Counterexamples:
  - A later traversal that analyzes additional statements or derives new block context is not merely rediscovering the retained candidate.
  - A mutation-free collection loop followed by a transformation loop is outside this concern when the second loop does not repeat the original lookup.
  - The evidence does not require phase fusion when the patch provides a concrete reason for keeping collection and transformation separate.
- Taste dimensions: `avoid_redundancy`, `dataflow_clarity`
- Source intents: `hgcc-plugin:63281:175e87ec_ceb06f67`
- Related cards: `HG-EXP-AAD00A4520DBC75A`, `HG-EXP-B16543D1971D86C9`, `HG-EXP-BA05CC18E9A92725`, `HG-EXP-D3BAE11165DB92C9`
