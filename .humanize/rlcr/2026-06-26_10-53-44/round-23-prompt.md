# Code Review Findings

You are in the **Review Phase**. Codex has performed a code review and found issues that need to be addressed.

## Review Results

## Codex Review Issues

- [P1] Normalize branch handoffs against Humanize's resolved base SHA — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:165-172
  When the draft/plan records the review base as a branch name such as `trunk`, `values_match()` only accepts an exact string match or a SHA-prefix match. Humanize terminal artifacts often record only the resolved `base_commit`, so a valid run with handoff `trunk` and state `base_commit: <sha>` is now rejected as `humanize artifacts must use the recorded Humanize review base`. I reproduced this by taking the existing prose-review-base fixture and removing `base_branch: trunk` from `complete-state.md`; the verifier fails even though the run used the intended base.

- [P1] Reject memory-only round summaries in refresh validation — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:227-231
  `has_per_round_refresh()` returns true for any summary that mentions a GCCWiki ref, a gcc-skill ref, and a verb like `used`, so summaries that explicitly rely on remembered notes still pass. For example, `Used remembered notes about technique-match-pd and reference/pass-insertion.md` is currently accepted even though it violates the new requirement that each RLCR round re-open the task-relevant materials before proceeding.
The new verifier has two correctness gaps: it rejects valid `trunk` handoffs when Humanize records only the resolved base commit, and it still accepts summaries that rely on memory instead of re-opening GCC references. Both issues undermine the workflow checks this patch is trying to enforce.

Full review comments:

- [P1] Normalize branch handoffs against Humanize's resolved base SHA — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:165-172
  When the draft/plan records the review base as a branch name such as `trunk`, `values_match()` only accepts an exact string match or a SHA-prefix match. Humanize terminal artifacts often record only the resolved `base_commit`, so a valid run with handoff `trunk` and state `base_commit: <sha>` is now rejected as `humanize artifacts must use the recorded Humanize review base`. I reproduced this by taking the existing prose-review-base fixture and removing `base_branch: trunk` from `complete-state.md`; the verifier fails even though the run used the intended base.

- [P1] Reject memory-only round summaries in refresh validation — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:227-231
  `has_per_round_refresh()` returns true for any summary that mentions a GCCWiki ref, a gcc-skill ref, and a verb like `used`, so summaries that explicitly rely on remembered notes still pass. For example, `Used remembered notes about technique-match-pd and reference/pass-insertion.md` is currently accepted even though it violates the new requirement that each RLCR round re-open the task-relevant materials before proceeding.

## Instructions

1. **Read `.humanize/bitlesson.md` and run `bitlesson-selector`** for each fix task before coding
2. **Address all issues** marked with `[P0-9]` severity markers
3. **Focus on fixes only** - do not add new features or make unrelated changes
4. **Commit your changes** after fixing the issues
5. **Write your summary** to: `/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-23-summary.md`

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
