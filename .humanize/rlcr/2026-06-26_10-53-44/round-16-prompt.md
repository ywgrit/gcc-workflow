# Code Review Findings

You are in the **Review Phase**. Codex has performed a code review and found issues that need to be addressed.

## Review Results

## Codex Review Issues

- [P1] Validate the review base actually used by RLCR artifacts — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:340-344
  When `--humanize-dir` is present, this still derives `review_bases` only from `draft.md` and `plan.md`. If the handoff documents record the intended base but the RLCR run later defaults to a different one (for example `complete-state.md` shows `master` because `--base-branch` was omitted), the verifier still returns success. That leaves the stale-review-base regression this patch is meant to prevent undetected in completed runs.

- [P2] Accept plans that refresh via page IDs and reference paths only — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:185-188
  `has_plan_per_round_refresh()` now requires the literal strings `GCCWiki` and `gcc-skill` somewhere in the plan. A plan that correctly says something like “before every round, re-open `technique-match-pd`, `component-passes`, and `reference/pass-insertion.md`” will fail even though the rest of the verifier already treats those page IDs and reference paths as valid evidence. This creates false negatives for otherwise-correct `/humanize:gen-plan` output.

- [P2] Only treat the final RLCR state as a terminal no-pass result — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:265-268
  `is_scope_terminal_no_pass()` scans every `round-*-summary.md`, so a single early summary that says “no-pass/no-code” suppresses the verification-helper requirement for the entire run. If a later round continues with an explicitly requested follow-up patch, missing `compare_gimple_dumps.py`/`verify-pass.sh` evidence is still accepted because the scope is misclassified as documentation-only. The exemption needs to be based on the final terminal state, not any intermediate summary.
The new workflow verifier has two false-pass paths and one false-fail path in the newly added logic. Those issues undermine the review-base and no-pass guarantees this patch is trying to enforce, so the patch should not be considered correct yet.

Full review comments:

- [P1] Validate the review base actually used by RLCR artifacts — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:340-344
  When `--humanize-dir` is present, this still derives `review_bases` only from `draft.md` and `plan.md`. If the handoff documents record the intended base but the RLCR run later defaults to a different one (for example `complete-state.md` shows `master` because `--base-branch` was omitted), the verifier still returns success. That leaves the stale-review-base regression this patch is meant to prevent undetected in completed runs.

- [P2] Accept plans that refresh via page IDs and reference paths only — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:185-188
  `has_plan_per_round_refresh()` now requires the literal strings `GCCWiki` and `gcc-skill` somewhere in the plan. A plan that correctly says something like “before every round, re-open `technique-match-pd`, `component-passes`, and `reference/pass-insertion.md`” will fail even though the rest of the verifier already treats those page IDs and reference paths as valid evidence. This creates false negatives for otherwise-correct `/humanize:gen-plan` output.

- [P2] Only treat the final RLCR state as a terminal no-pass result — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:265-268
  `is_scope_terminal_no_pass()` scans every `round-*-summary.md`, so a single early summary that says “no-pass/no-code” suppresses the verification-helper requirement for the entire run. If a later round continues with an explicitly requested follow-up patch, missing `compare_gimple_dumps.py`/`verify-pass.sh` evidence is still accepted because the scope is misclassified as documentation-only. The exemption needs to be based on the final terminal state, not any intermediate summary.

## Instructions

1. **Read `.humanize/bitlesson.md` and run `bitlesson-selector`** for each fix task before coding
2. **Address all issues** marked with `[P0-9]` severity markers
3. **Focus on fixes only** - do not add new features or make unrelated changes
4. **Commit your changes** after fixing the issues
5. **Write your summary** to: `/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-16-summary.md`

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
