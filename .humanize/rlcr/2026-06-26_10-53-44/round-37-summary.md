# Review Round 37 Summary

## Work Completed
- Fixed `[P1] Ignore free-form finalize summaries when extracting terminal
  state`. Actual Humanize review-base extraction now uses only terminal state
  files (`complete-state.md`, `cancel-state.md`, `maxiter-state.md`) plus setup
  `state.md`, not free-form `finalize-summary.md`.
- Fixed `[P2] Skip setup-only round-0 summaries in per-round refresh checks`.
  `round-0-summary.md` is ignored for per-round GCC context refresh
  enforcement, while later rounds still require refresh evidence.
- Fixed `[P2] Do not suppress GIMPLE technique pages for all IPA queries`.
  Non-GIMPLE suppression now yields to explicit GIMPLE/GSI wording, so IPA
  questions that ask for GIMPLE statement iteration still return relevant
  GIMPLE pages.

## Files Changed
- `scripts/verify-workflow-task.py`
- `skills/gccwiki/scripts/query.py`
- `tests/test_workflow_quality.py`
- `测试增强/真实任务测试.md`
- `.humanize/rlcr/2026-06-26_10-53-44/round-37-summary.md`

## Validation
- Read `.humanize/bitlesson.md`; no lessons are present.
- Ran `bitlesson-selector "round 37 terminal state base round 0 setup ipa
  gimple query"`; it is not on `PATH`, so no BitLesson was selected.
- Targeted regression tests passed for IPA+GIMPLE query routing, round-0 setup
  summary skipping, and finalize-summary exclusion from actual review-base
  extraction.
- `python3 skills/gccwiki/scripts/query.py "gimple statement iterator in ipa
  pass" --type technique --compact --limit 5` returned
  `technique-gsi-iteration`.
- `python3 skills/gccwiki/scripts/query.py "how do I add simplification in rtl"
  --type technique --compact --limit 10` returned `No results found.`
- `python3 -m unittest tests.test_workflow_quality` passed: 85 tests.
- `python3 -m py_compile scripts/verify-workflow-task.py
  skills/gccwiki/scripts/query.py` passed.
- `python3 skills/gccwiki/scripts/validate.py` passed with 61 valid pages and
  0 errors.
- `git diff --check` passed.

## Remaining Items
- None known.

## BitLesson Delta
- Action: none
- Lesson ID(s): NONE
- Notes: The project BitLesson KB is empty and the selector command is
  unavailable on `PATH`.
