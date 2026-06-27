# Review Round 38 Summary

## Work Completed
- Fixed `[P2] Preserve GIMPLE technique hits for IPA pass queries`.
  Non-GIMPLE suppression now treats RTL queries more strictly than IPA queries:
  IPA still suppresses the known match.pd onboarding false positives, but keeps
  useful GIMPLE technique results such as dominator walks.
- Fixed `[P2] Accept equivalent per-round refresh wording in plan checks`.
  Plan refresh validation now accepts wording such as `Implementation and
  review rounds start by re-opening...` and `consulting...` in addition to
  `every/each round` wording.

## Files Changed
- `scripts/verify-workflow-task.py`
- `skills/gccwiki/scripts/query.py`
- `tests/test_workflow_quality.py`
- `测试增强/真实任务测试.md`
- `.humanize/rlcr/2026-06-26_10-53-44/round-38-summary.md`

## Validation
- Read `.humanize/bitlesson.md`; no lessons are present.
- Ran `bitlesson-selector "round 38 ipa dominator walk plan refresh equivalent
  wording consult"`; it is not on `PATH`, so no BitLesson was selected.
- Targeted regression tests passed for IPA dominator-walk routing, RTL
  simplification suppression, equivalent plan refresh wording, and negated plan
  refresh rejection.
- `python3 skills/gccwiki/scripts/query.py "dominator walk in ipa pass" --type
  technique --compact --limit 5` returned `technique-dom-walk`.
- `python3 skills/gccwiki/scripts/query.py "how do I add simplification in rtl"
  --type technique --compact --limit 10` returned `No results found.`
- `python3 -m unittest tests.test_workflow_quality` passed: 87 tests.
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
