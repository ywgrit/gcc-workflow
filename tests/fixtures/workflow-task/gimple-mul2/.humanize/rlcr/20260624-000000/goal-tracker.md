# Goal Tracker

## Active Goal

Implement the GIMPLE multiply-by-two rewrite only after GCC evidence gates pass.

## Acceptance Criteria

- AC-1: GCCWiki evidence recorded for `technique-gsi-iteration`,
  `technique-match-pd`, `technique-ssa-update`, and `component-passes`.
- AC-2: gcc-skill evidence recorded from `reference/pass-insertion.md`,
  `helpers/find_first_divergence.sh`, and
  `helpers/compare_gimple_dumps.py`.
- AC-3: `match.pd`, `pass-forwprop`, and `pass-ccp` coverage checked before
  implementation.
- AC-4: Verification plan includes `scripts/verify-pass.sh` and dump checks.
- AC-5: Humanize review base is `base_commit: fixture-base`.

## Evidence Log

- GCCWiki: `technique-gsi-iteration` confirms GSI replacement and EH handling.
- GCCWiki: `technique-ssa-update` frames `update_stmt()` versus
  `TODO_update_ssa`.
- gcc-skill: `reference/pass-insertion.md` requires anchor-pass dump evidence
  before code changes.
- gcc-skill: `helpers/find_first_divergence.sh` and
  `helpers/compare_gimple_dumps.py` are the planned dump comparison tools.
