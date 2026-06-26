# Round 7 Summary

## Issues Fixed

- Fixed `[P2] Keep pass-registration boosts for RTL/IPA registration queries`.
  `fast_path_boosts()` now distinguishes IR-qualified registration questions
  from IR-qualified optimization questions. If the query mentions RTL or IPA
  and also asks about registration, only `component-passes` is boosted. If it
  mentions RTL or IPA without a registration intent, no GIMPLE match.pd boost is
  applied.

## Validation

- Read `.humanize/bitlesson.md`; no lessons are present.
- Ran `bitlesson-selector "Fix review finding: keep pass registration boost for
  RTL IPA registration queries without boosting match.pd"`; it is not on
  `PATH`, so no BitLesson was selected.
- `python3 -m py_compile skills/gccwiki/scripts/query.py` passed.
- `python3 skills/gccwiki/scripts/validate.py` passed with 61 valid pages and
  0 errors.
- `python3 skills/gccwiki/scripts/query.py "where do I register an RTL pass"
  --compact --limit 5` now returns `component-passes` first.
- `python3 skills/gccwiki/scripts/query.py "new optimization rtl" --compact
  --limit 5` still returns RTL-oriented results first and does not boost
  match.pd above them.
- `python3 skills/gccwiki/scripts/query.py "how do I add my own optimization"
  --compact --limit 5` still returns `component-passes`,
  `technique-match-pd`, and `component-match-pd` as the first three results.
- `python3 skills/gccwiki/scripts/query.py "x + x" --compact --limit 5` still
  returns `technique-match-pd` first.
- `git diff --check` passed.

## Remaining Items

- None known.

## BitLesson Delta

Action: none
Lesson ID(s): NONE
Notes: The BitLesson KB is empty and the selector command is unavailable on
PATH.
