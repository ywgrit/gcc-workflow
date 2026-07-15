# patch_set_summary_scope

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-05A7B1F2CF02337B` - Keep mixed-change patch-set summaries informational

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Informational only; it imposes no mandatory hunk-classification workflow and establishes no technical acceptance.`.
- Judgment: A patch-set-level note that broadly mentions comment or formatting cleanup together with unspecified logic changes is only a coarse description of the revision; by itself it neither identifies nor validates any individual edit.
- Reviewer intent: Preserve a patch-set update as a broad notice that the revision includes presentation cleanup and unspecified logic adjustments, without inferring a narrower technical request or outcome.
- Desired quality: Patch-set summaries whose evidentiary limits remain clear when they name only broad categories of changes.
- Rationale: The source names broad presentation and logic categories but supplies no file, hunk, failure mode, test result, or technical discussion, and it closes without a reply. It therefore supports a narrow caution about the limits of such summaries, not a mandatory hunk-classification or re-review workflow.
- Scope: Patch-set-level status notes for plugin C++ revisions that broadly report both presentation cleanup and unspecified logic changes.
- Applies by paths: `/PATCHSET_LEVEL`, `hcc1/*.cc`, `hcc1/include/*.h`
- Applies by languages: `none`
- Applies by ir: `NONE`
- Applies by keywords: `logic`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Confirm that the record is a patch-set-level update rather than an inline technical finding.
  - Check whether the note identifies concrete files, hunks, tests, or failure modes; if it does not, retain only its category-level scope.
  - Before using the note to support a specific technical conclusion, verify that conclusion independently against the applicable current diff; do not infer it from the note's closed state.
- Counterexamples:
  - A line-specific review thread describing a concrete defect and supporting evidence should be curated as that technical judgment, not as this summary lesson.
  - A detailed revision note that identifies exact edits and test results may support narrower conclusions that a category-only note cannot.
  - A revision described and verified as presentation-only does not match this mixed presentation-and-logic patch shape.
- Taste dimensions: `scope_traceability`, `evidentiary_limits`
- Source intents: `hgcc-plugin:63219:78e988e2_61806e28`
- Related cards: `HG-EXP-A5D3C4DA3CE53B1B`, `HG-EXP-F5946F3F0661352A`
