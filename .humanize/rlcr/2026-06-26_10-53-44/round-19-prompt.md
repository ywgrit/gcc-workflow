# Code Review Findings

You are in the **Review Phase**. Codex has performed a code review and found issues that need to be addressed.

## Review Results

## Codex Review Issues

- [P1] Prefer the terminal review base over setup state — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:416-418
  When a run records the planned base in `state.md` and the actual base in a terminal file, this check only requires *any* overlap between the handoff base and the set of values extracted from all authoritative files. In that case a stale actual base like `master` is still accepted as long as `state.md` still contains the drafted base, so the new stale-review-base guard can silently pass the exact mismatch it is supposed to catch.

- [P1] Fall back to the final summary for terminal no-pass runs — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:309-319
  As soon as any terminal marker exists, `is_scope_terminal_no_pass()` stops looking at the latest round summary and only scans the terminal files themselves for no-pass wording. Real RLCR `complete-state.md` files are often just metadata such as `complete: true` and `base_commit: ...`, so a valid terminal no-pass run that records the no-pass conclusion only in `round-N-summary.md` is misclassified as an implementation run and then fails the helper-usage check.

- [P2] Require summaries to say the refresh happened this round — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:202-216
  `has_per_round_refresh()` currently returns true for any summary that mentions one GCCWiki reference and one gcc-skill reference unless it literally contains one of the blacklist phrases. A summary like `Will use GCCWiki technique-match-pd and gcc-skill reference/pass-insertion.md in the next step` passes even though it never claims those materials were re-opened in this round, so the per-round audit can miss the regression it was added to prevent.
The new workflow verifier has logic holes in both directions: it can accept RLCR artifacts that used the wrong review base or never actually refreshed context, and it can reject valid terminal no-pass runs. Those issues make the added guardrails unreliable.

Full review comments:

- [P1] Prefer the terminal review base over setup state — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:416-418
  When a run records the planned base in `state.md` and the actual base in a terminal file, this check only requires *any* overlap between the handoff base and the set of values extracted from all authoritative files. In that case a stale actual base like `master` is still accepted as long as `state.md` still contains the drafted base, so the new stale-review-base guard can silently pass the exact mismatch it is supposed to catch.

- [P1] Fall back to the final summary for terminal no-pass runs — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:309-319
  As soon as any terminal marker exists, `is_scope_terminal_no_pass()` stops looking at the latest round summary and only scans the terminal files themselves for no-pass wording. Real RLCR `complete-state.md` files are often just metadata such as `complete: true` and `base_commit: ...`, so a valid terminal no-pass run that records the no-pass conclusion only in `round-N-summary.md` is misclassified as an implementation run and then fails the helper-usage check.

- [P2] Require summaries to say the refresh happened this round — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:202-216
  `has_per_round_refresh()` currently returns true for any summary that mentions one GCCWiki reference and one gcc-skill reference unless it literally contains one of the blacklist phrases. A summary like `Will use GCCWiki technique-match-pd and gcc-skill reference/pass-insertion.md in the next step` passes even though it never claims those materials were re-opened in this round, so the per-round audit can miss the regression it was added to prevent.

## Instructions

1. **Read `.humanize/bitlesson.md` and run `bitlesson-selector`** for each fix task before coding
2. **Address all issues** marked with `[P0-9]` severity markers
3. **Focus on fixes only** - do not add new features or make unrelated changes
4. **Commit your changes** after fixing the issues
5. **Write your summary** to: `/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-19-summary.md`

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
