# Code Review Findings

You are in the **Review Phase**. Codex has performed a code review and found issues that need to be addressed.

## Review Results

## Codex Review Issues

- [P1] Restrict branch-to-SHA review-base matching to `trunk` — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:200-208
  `has_allowed_branch_to_sha_resolution()` currently accepts any recorded branch name that appears in `--review-base-resolution`. In practice, a handoff that says `Review base: base_branch: master` will pass as long as the caller supplies `master=<sha>`, even though this change explicitly documents that only the GCC trunk alias should be resolvable this way. That lets a stale local `master` silently satisfy the verifier and defeats the new guard against auditing the wrong upstream base.

- [P2] Reject round summaries that only mention using prior notes — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:263-267
  `has_per_round_refresh()` now treats any summary containing `used` or `consulted` plus GCCWiki/gcc-skill references as a successful refresh. That means text like `Used prior GCCWiki notes about technique-match-pd and gcc-skill reference/pass-insertion.md this round` passes even though nothing was re-opened in that round. Because the new workflow requirement is specifically to re-read the sources each round, this weakens the verifier and allows memory-only summaries through.
The verifier changes introduce at least two false-positive paths: stale non-trunk review bases can be accepted via resolution mappings, and round summaries can satisfy the refresh check without actually re-opening GCCWiki/gcc-skill sources. Those weaken the main correctness guarantees added by this patch.

Full review comments:

- [P1] Restrict branch-to-SHA review-base matching to `trunk` — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:200-208
  `has_allowed_branch_to_sha_resolution()` currently accepts any recorded branch name that appears in `--review-base-resolution`. In practice, a handoff that says `Review base: base_branch: master` will pass as long as the caller supplies `master=<sha>`, even though this change explicitly documents that only the GCC trunk alias should be resolvable this way. That lets a stale local `master` silently satisfy the verifier and defeats the new guard against auditing the wrong upstream base.

- [P2] Reject round summaries that only mention using prior notes — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:263-267
  `has_per_round_refresh()` now treats any summary containing `used` or `consulted` plus GCCWiki/gcc-skill references as a successful refresh. That means text like `Used prior GCCWiki notes about technique-match-pd and gcc-skill reference/pass-insertion.md this round` passes even though nothing was re-opened in that round. Because the new workflow requirement is specifically to re-read the sources each round, this weakens the verifier and allows memory-only summaries through.

## Instructions

1. **Read `.humanize/bitlesson.md` and run `bitlesson-selector`** for each fix task before coding
2. **Address all issues** marked with `[P0-9]` severity markers
3. **Focus on fixes only** - do not add new features or make unrelated changes
4. **Commit your changes** after fixing the issues
5. **Write your summary** to: `/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-25-summary.md`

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
