# Review Round 28 Summary

## Work Completed
- Fixed `[P1] Accept refresh summaries that mention previous rounds`.
  The per-round refresh guard no longer rejects every mention of previous or
  earlier rounds; it still rejects claims that the cited references were read in
  an earlier numbered round.
- Fixed `[P1] Ignore negated review-base warnings beyond just do not`.
  Review-base extraction now treats `Never use branch ... as the Humanize
  review base` as negated prose.
- Fixed `[P2] Allow per-round refresh evidence to span adjacent paragraphs`.
  Plan refresh validation now allows an adjacent evidence paragraph or bullet
  block, while skipping headings and requiring that adjacent evidence be
  explicitly tied to refresh/re-open context rather than generic research links.

## Files Changed
- `scripts/verify-workflow-task.py`
- `tests/test_workflow_quality.py`
- `测试增强/真实任务测试.md`
- `.humanize/rlcr/2026-06-26_10-53-44/round-28-summary.md`

## Validation
- Read `.humanize/bitlesson.md`; no lessons are present.
- Ran `bitlesson-selector "round 28 previous rounds refresh never use review
  base adjacent plan paragraphs"`; it is not on `PATH`, so no BitLesson was
  selected.
- Targeted regression tests passed for previous-round note acceptance, adjacent
  paragraph plan refresh evidence, `Never use` review-base negation, earlier
  numbered-round refresh rejection, generic detached plan refresh rejection, and
  the fixture pass.
- `python3 -m unittest tests.test_workflow_quality` passed: 64 tests.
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
