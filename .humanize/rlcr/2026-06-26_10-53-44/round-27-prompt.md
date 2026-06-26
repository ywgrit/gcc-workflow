# Code Review Findings

You are in the **Review Phase**. Codex has performed a code review and found issues that need to be addressed.

## Review Results

## Codex Review Issues

- [P1] Honor non-trunk review-base resolution mappings — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:207-212
  If a draft or plan records an explicit branch/ref such as `gcc-workflow-nopass-base-20260626-1` and Humanize later stores only `base_commit: <sha>`, this verifier still fails even when `--review-base-resolution <ref>=<sha>` is supplied, because `has_allowed_branch_to_sha_resolution()` only accepts the literal alias `trunk`. That makes valid non-trunk handoffs unverifiable whenever RLCR resolves the base to a commit SHA instead of echoing the branch name.

- [P2] Resolve branch handoffs before comparing against current HEAD — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:524-527
  The current-HEAD guard only compares the raw handoff tokens in `review_bases` with `--current-head`, so a handoff like `Use branch trunk as the Humanize review base` passes even when the caller also provides `--review-base-resolution trunk=<current HEAD sha>`. This matters for pre-RLCR validation: the tool misses the exact stale-base case it was added to catch whenever the review base is written as a branch/ref instead of an inline commit.

- [P2] Keep extracting review bases from warning+handoff prose — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:231-233
  Any semantic chunk that matches a negative phrase like `do not ... review base` is skipped wholesale here. As a result, prose such as `Do not let review default to master; use branch trunk as the Humanize review base` yields no extracted base and the verifier reports that the workflow never recorded one. This is a false rejection for natural handoff wording that combines the warning and the explicit base selection in the same sentence or paragraph.
The new review-base verification logic has multiple edge cases where it either rejects valid handoffs or misses invalid ones. These bugs directly affect the new workflow guard, so the patch should not be considered correct yet.

Full review comments:

- [P1] Honor non-trunk review-base resolution mappings — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:207-212
  If a draft or plan records an explicit branch/ref such as `gcc-workflow-nopass-base-20260626-1` and Humanize later stores only `base_commit: <sha>`, this verifier still fails even when `--review-base-resolution <ref>=<sha>` is supplied, because `has_allowed_branch_to_sha_resolution()` only accepts the literal alias `trunk`. That makes valid non-trunk handoffs unverifiable whenever RLCR resolves the base to a commit SHA instead of echoing the branch name.

- [P2] Resolve branch handoffs before comparing against current HEAD — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:524-527
  The current-HEAD guard only compares the raw handoff tokens in `review_bases` with `--current-head`, so a handoff like `Use branch trunk as the Humanize review base` passes even when the caller also provides `--review-base-resolution trunk=<current HEAD sha>`. This matters for pre-RLCR validation: the tool misses the exact stale-base case it was added to catch whenever the review base is written as a branch/ref instead of an inline commit.

- [P2] Keep extracting review bases from warning+handoff prose — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:231-233
  Any semantic chunk that matches a negative phrase like `do not ... review base` is skipped wholesale here. As a result, prose such as `Do not let review default to master; use branch trunk as the Humanize review base` yields no extracted base and the verifier reports that the workflow never recorded one. This is a false rejection for natural handoff wording that combines the warning and the explicit base selection in the same sentence or paragraph.

## Instructions

1. **Read `.humanize/bitlesson.md` and run `bitlesson-selector`** for each fix task before coding
2. **Address all issues** marked with `[P0-9]` severity markers
3. **Focus on fixes only** - do not add new features or make unrelated changes
4. **Commit your changes** after fixing the issues
5. **Write your summary** to: `/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-27-summary.md`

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
