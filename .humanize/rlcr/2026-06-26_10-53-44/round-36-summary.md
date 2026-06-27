# Review Round 36 Summary

## Work Completed
- Fixed `[P1] Reject suffixed pseudo-paths when validating GCC evidence refs`.
  Known-reference matching still accepts sentence punctuation, but no longer
  accepts suffixes such as `.old`, `.bak`, or `.tmp` after real wiki/skill
  paths.
- Fixed `[P2] Stop returning unrelated GIMPLE techniques for RTL/IPA queries`.
  Non-GIMPLE technique queries now suppress GIMPLE-only technique pages unless
  the query explicitly asks for match.pd/GIMPLE simplification.

## Files Changed
- `scripts/verify-workflow-task.py`
- `skills/gccwiki/scripts/query.py`
- `tests/test_workflow_quality.py`
- `测试增强/真实任务测试.md`
- `.humanize/rlcr/2026-06-26_10-53-44/round-36-summary.md`

## Validation
- Read `.humanize/bitlesson.md`; no lessons are present.
- Ran `bitlesson-selector "round 36 reject suffixed pseudo paths rtl ipa query
  routing gimple techniques"`; it is not on `PATH`, so no BitLesson was
  selected.
- Targeted regression tests passed for RTL simplification query suppression,
  suffixed pseudo-path rejection, punctuation-terminated path acceptance, and
  non-evidence wiki doc rejection.
- `python3 skills/gccwiki/scripts/query.py "how do I add simplification in rtl"
  --type technique --compact --limit 10` returned `No results found.`
- `python3 -m unittest tests.test_workflow_quality` passed: 82 tests.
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
