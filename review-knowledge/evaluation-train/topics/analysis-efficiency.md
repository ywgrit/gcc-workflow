# analysis_efficiency

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-D3F2E5F5829DDC94` - Avoid repeated derivation of one iterator step

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Substantive refactoring suggestion to remove the demonstrated duplicate derivation, without mandating failure semantics or claiming a verified final form.`.
- Judgment: When one loop-metadata path obtains the same iterator step through overlapping analyses or extractors, derive it once and reuse it within that path.
- Reviewer intent: Remove overlapping computations of the same iterator step within one loop-metadata construction path.
- Desired quality: Iterator metadata construction that derives each required step once without redundant analysis or extraction.
- Rationale: Deriving one iterator's step through overlapping helper paths repeats analysis and extraction work. The evidence supports eliminating that duplication, but it does not establish freshness constraints, failure-atomic outputs, inconsistent results, or the completed form of the refactoring.
- Scope: Pre-unroll loop-analysis code in which overlapping helper paths derive the step for the same iterator while assembling one set of loop metadata.
- Applies by paths: `hcc1/tree-precunroll.cc`, `hcc1/*precunroll*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `simple_iv`
- Applies by change_kinds: `implementation`
- Checks:
  - Within one loop-metadata construction path, list every operation that obtains an iterator step and identify the loop and iterator used by each.
  - Flag only derivations that obtain the same step for the same iterator within that path.
  - Inspect the proposed refactoring to confirm that the duplicate analyses or extractions are removed without requiring a particular helper name or output contract.
- Counterexamples:
  - Analyses for two different loops or iterator values remain distinct even when they call the same API.
  - A helper that may leave already-written fields populated on failure is outside this lesson; duplicate-step removal does not impose transactional output semantics.
- Taste dimensions: `analysis_efficiency`, `avoid_redundant_work`
- Source intents: `hgcc-plugin:63219:698cf25d_1edb9bd8`
- Related cards: `HG-EXP-349D9B53D7088BD9`, `HG-EXP-91606FC0AFEB14E9`, `HG-EXP-C6600435317136A5`, `HG-EXP-E3577AB02AF8E2B8`
