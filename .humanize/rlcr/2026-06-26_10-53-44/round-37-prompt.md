# Code Review Findings

You are in the **Review Phase**. Codex has performed a code review and found issues that need to be addressed.

## Review Results

## Codex Review Issues

- [P1] Ignore free-form finalize summaries when extracting terminal state — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:532-536
  `extract_humanize_actual_review_bases()` now parses every file in `RLCR_TERMINAL_FILES` as if it were authoritative state. Because `finalize-summary.md` is free-form prose, a run whose `complete-state.md` records the wrong base still passes as long as the summary repeats the planned base text. For example, with `complete-state.md` set to `wrongbase` and `finalize-summary.md` containing ``Review base: `base_commit: fixture-base````, the verifier returns `PASS workflow task`. This makes the new review-base gate unsound; only actual state files should drive these checks, or they should take precedence over summaries.

- [P2] Skip setup-only round-0 summaries in per-round refresh checks — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:574-576
  The verifier now requires every `round-*-summary.md` to prove a GCCWiki/gcc-skill refresh, but RLCR commonly emits `round-0-summary.md` for loop setup rather than implementation or review work. In that normal case, a valid run with later rounds refreshing the required context still fails with `round summary missing per-round GCC context refresh` as soon as round 0 only records initialization. This check should exclude round 0 or otherwise distinguish setup summaries from coding/review rounds.

- [P2] Do not suppress GIMPLE technique pages for all IPA queries — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gccwiki/scripts/query.py:132-136
  This suppression treats any query containing `ipa` as non-GIMPLE and drops every GIMPLE technique page. That breaks legitimate IPA questions whose answers are still GIMPLE-specific, e.g. `python3 skills/gccwiki/scripts/query.py "gimple statement iterator in ipa pass" --type technique --compact` now returns `No results found.` even though `technique-gsi-iteration` is the relevant page. The filter should be narrowed to the optimization-onboarding cases it was meant to fix, not every query that mentions IPA.
The new verifier can both miss invalid Humanize runs and reject valid ones, and the new GCCWiki routing suppresses correct results for common IPA/GIMPLE queries. Those issues make the guardrails introduced by this patch unreliable.

Full review comments:

- [P1] Ignore free-form finalize summaries when extracting terminal state — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:532-536
  `extract_humanize_actual_review_bases()` now parses every file in `RLCR_TERMINAL_FILES` as if it were authoritative state. Because `finalize-summary.md` is free-form prose, a run whose `complete-state.md` records the wrong base still passes as long as the summary repeats the planned base text. For example, with `complete-state.md` set to `wrongbase` and `finalize-summary.md` containing ``Review base: `base_commit: fixture-base````, the verifier returns `PASS workflow task`. This makes the new review-base gate unsound; only actual state files should drive these checks, or they should take precedence over summaries.

- [P2] Skip setup-only round-0 summaries in per-round refresh checks — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:574-576
  The verifier now requires every `round-*-summary.md` to prove a GCCWiki/gcc-skill refresh, but RLCR commonly emits `round-0-summary.md` for loop setup rather than implementation or review work. In that normal case, a valid run with later rounds refreshing the required context still fails with `round summary missing per-round GCC context refresh` as soon as round 0 only records initialization. This check should exclude round 0 or otherwise distinguish setup summaries from coding/review rounds.

- [P2] Do not suppress GIMPLE technique pages for all IPA queries — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gccwiki/scripts/query.py:132-136
  This suppression treats any query containing `ipa` as non-GIMPLE and drops every GIMPLE technique page. That breaks legitimate IPA questions whose answers are still GIMPLE-specific, e.g. `python3 skills/gccwiki/scripts/query.py "gimple statement iterator in ipa pass" --type technique --compact` now returns `No results found.` even though `technique-gsi-iteration` is the relevant page. The filter should be narrowed to the optimization-onboarding cases it was meant to fix, not every query that mentions IPA.

## Instructions

1. **Read `.humanize/bitlesson.md` and run `bitlesson-selector`** for each fix task before coding
2. **Address all issues** marked with `[P0-9]` severity markers
3. **Focus on fixes only** - do not add new features or make unrelated changes
4. **Commit your changes** after fixing the issues
5. **Write your summary** to: `/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-37-summary.md`

## Summary Template

Your summary should include:
- Which issues were fixed
- How each issue was resolved
- Any issues that could not be resolved (with explanation)

## Important Notes

- The COMPLETE signal has no effect during the review phase
- You must address the code review findings to proceed
- After you commit and write your summary, Codex will perform another code review
- The loop continues until no `[P0-9]` issues are found

## Task Tag Routing Reminder

Follow the plan's per-task routing tags strictly:
- `coding` task -> Claude executes directly
- `analyze` task -> execute via `/humanize:ask-codex`, then integrate the result
- Keep Goal Tracker Active Tasks columns `Tag` and `Owner` aligned with execution
