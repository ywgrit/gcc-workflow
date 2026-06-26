# Review Round 27 Summary

## Work Completed
- Fixed `[P1] Honor non-trunk review-base resolution mappings`.
  Explicit task-specific branch/ref mappings such as
  `gcc-workflow-nopass-base-20260626-1=<sha>` are now accepted when Humanize
  records only a resolved `base_commit`. Stale default aliases `master` and
  `main` remain disallowed.
- Fixed `[P2] Resolve branch handoffs before comparing against current HEAD`.
  Review-base values are expanded through explicit resolution mappings before
  current-HEAD comparison, so `trunk=<current-head-sha>` is rejected.
- Fixed `[P2] Keep extracting review bases from warning+handoff prose`.
  Review-base extraction now skips only the negated match itself instead of the
  whole semantic chunk, so wording like `Do not let review default to master;
  use branch trunk as the Humanize review base` still records `trunk`.

## Files Changed
- `scripts/verify-workflow-task.py`
- `tests/test_workflow_quality.py`
- `测试增强/真实任务测试.md`
- `.humanize/rlcr/2026-06-26_10-53-44/round-27-summary.md`

## Validation
- Read `.humanize/bitlesson.md`; no lessons are present.
- Ran `bitlesson-selector "round 27 review base resolution non trunk current
  head warning handoff prose"`; it is not on `PATH`, so no BitLesson was
  selected.
- Targeted regression tests passed for stale `master=<sha>` rejection,
  task-specific branch resolution acceptance, warning+handoff prose acceptance,
  resolved current-HEAD rejection, and negated review-base prose rejection.
- `python3 -m unittest tests.test_workflow_quality` passed: 61 tests.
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
