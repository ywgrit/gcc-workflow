# review_process

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-383B4714CBA09A4F` - Separate a review solicitation from demonstrated coverage

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Explicit request for peer review, not a mandatory gate, a technical finding, or evidence that review was completed.`.
- Judgment: When a patch-level thread explicitly solicits review of a new loop optimization, record the request as a desire for peer scrutiny and inspect the ensuing discussion before claiming that review occurred or that any technical area was covered.
- Reviewer intent: Obtain peer scrutiny of a newly introduced loop optimization without treating the request itself as evidence that scrutiny occurred.
- Desired quality: An accurate account of requested and demonstrated peer review for a new optimization patch.
- Rationale: The only patch-level comment asks peers to review the named optimization, and the thread is resolved without a reply. Although the patch metadata shows new implementation and supporting files, the source does not identify their size or layout as the reason for requesting review. The supported lesson is the distinction between a solicitation and demonstrated review, not a general trigger based on patch attributes.
- Scope: Patch-set-level solicitations that explicitly ask peers to review a newly introduced C++ loop optimization; the lesson does not assign review weight from incidental patch size or file topology.
- Applies by paths: `/PATCHSET_LEVEL`, `hcc1/tree-*.cc`, `hcc1/include/tree-*.h`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `precunroll`
- Applies by change_kinds: `implementation`, `new_file`
- Checks:
  - Confirm that the patch-level discussion explicitly solicits peer review of the optimization.
  - Inspect replies and review events separately, and record only the technical topics or review activity they actually demonstrate.
  - Do not infer the reason for the solicitation from file count, line count, or patch layout unless the discussion states that connection.
- Counterexamples:
  - A large or multi-file optimization patch with no explicit review solicitation does not evidence this historical process intent merely because its shape is similar.
  - Substantive technical replies can support a separate conclusion about actual review coverage and should not be reduced to a mere solicitation.
  - An inline comment identifying a concrete defect supports that specific engineering concern rather than only a generic request for scrutiny.
- Taste dimensions: `independent_scrutiny`, `evidence_discipline`
- Source intents: `hgcc-plugin:63219:5124f67c_af30834c`
- Related cards: `HG-EXP-2C4D0233DCF9291B`, `HG-EXP-89D1EC9EA913EA2F`, `HG-EXP-B2800964FD1097FD`, `HG-EXP-EC6A42B226F90A2A`
