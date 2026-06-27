# Code Review Findings

You are in the **Review Phase**. Codex has performed a code review and found issues that need to be addressed.

## Review Results

## Codex Review Issues

- [P1] Reject placeholder review-base values — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:141-141
  The new catch-all `review base:` pattern accepts any token after the colon, so drafts/plans like `Review base: TBD.` or `Review base: later.` now satisfy the handoff check. In that scenario `main()` no longer reports a missing Humanize review base, which defeats the safety requirement this patch is trying to enforce and still lets RLCR fall back to an unintended default branch.

- [P2] Compare resolved actual review bases as well as recorded ones — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:202-213
  `has_allowed_branch_to_sha_resolution()` only resolves the handoff side. If the draft/plan records an explicit `base_commit: <sha>` but an in-progress RLCR run has only `state.md` with `base_branch: trunk`, the verifier now reports `humanize artifacts must use the recorded Humanize review base` even when `--review-base-resolution trunk=<sha>` is supplied. That creates a false failure for valid active runs that record the actual base as a branch name first and only resolve it to a SHA later.

- [P3] Allow refreshed summaries to mention prior notes — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:307-311
  The new blacklist rejects any round summary containing phrases like `previous notes` or `prior notes`, even if the same summary explicitly says it re-opened the GCCWiki pages and gcc-skill references this round. A summary such as “This round I re-opened `technique-match-pd` and `reference/pass-insertion.md`, then compared them with previous notes” is valid per the documented workflow, but it now fails the verifier.
The verifier changes introduce both false negatives and a hole in the new review-base enforcement. In particular, placeholder review bases can pass validation, while valid RLCR runs and summaries can be rejected due to overly narrow comparison and refresh heuristics.

Full review comments:

- [P1] Reject placeholder review-base values — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:141-141
  The new catch-all `review base:` pattern accepts any token after the colon, so drafts/plans like `Review base: TBD.` or `Review base: later.` now satisfy the handoff check. In that scenario `main()` no longer reports a missing Humanize review base, which defeats the safety requirement this patch is trying to enforce and still lets RLCR fall back to an unintended default branch.

- [P2] Compare resolved actual review bases as well as recorded ones — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:202-213
  `has_allowed_branch_to_sha_resolution()` only resolves the handoff side. If the draft/plan records an explicit `base_commit: <sha>` but an in-progress RLCR run has only `state.md` with `base_branch: trunk`, the verifier now reports `humanize artifacts must use the recorded Humanize review base` even when `--review-base-resolution trunk=<sha>` is supplied. That creates a false failure for valid active runs that record the actual base as a branch name first and only resolve it to a SHA later.

- [P3] Allow refreshed summaries to mention prior notes — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:307-311
  The new blacklist rejects any round summary containing phrases like `previous notes` or `prior notes`, even if the same summary explicitly says it re-opened the GCCWiki pages and gcc-skill references this round. A summary such as “This round I re-opened `technique-match-pd` and `reference/pass-insertion.md`, then compared them with previous notes” is valid per the documented workflow, but it now fails the verifier.

## Instructions

1. **Read `.humanize/bitlesson.md` and run `bitlesson-selector`** for each fix task before coding
2. **Address all issues** marked with `[P0-9]` severity markers
3. **Focus on fixes only** - do not add new features or make unrelated changes
4. **Commit your changes** after fixing the issues
5. **Write your summary** to: `/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-30-summary.md`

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
