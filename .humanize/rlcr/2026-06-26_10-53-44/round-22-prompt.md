# Code Review Findings

You are in the **Review Phase**. Codex has performed a code review and found issues that need to be addressed.

## Review Results

## Codex Review Issues

- [P1] Don't treat `trunk` as matching an arbitrary recorded SHA — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:178-179
  If the handoff records `Use branch trunk as the Humanize review base`, `has_branch_to_sha_resolution()` accepts **any** SHA found in the RLCR artifacts. That means a run which actually reviewed against the current worktree HEAD or some unrelated detached commit still passes the new base-consistency check, so the recommended `trunk` handoff no longer protects review from auditing the wrong diff.

- [P2] Require the review base to come from the handoff, not any prose — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:418-419
  `extract_review_base_values()` is applied to the entire draft+plan body, so a stray example like `base_branch: master` inside `Negative Tests` or explanatory prose satisfies `if not review_bases`. In that scenario the verifier accepts a workflow that never actually records the base reviewers should use, which defeats the new handoff requirement.

- [P2] Reject round summaries that explicitly skip GCC refresh — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:213-216
  `has_per_round_refresh()` returns true as soon as the summary contains any refresh verb plus one GCCWiki and one gcc-skill reference anywhere in the text. A summary such as `Did not refresh GCCWiki ... this round; used memory instead` still passes because `used` matches the positive verb set and the function only rejects a couple of exact memory-only phrasings. That lets RLCR rounds that explicitly skipped the required refresh satisfy the new audit gate.

- [P2] Reject plans whose per-round refresh instruction is negated — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:223-226
  `has_plan_per_round_refresh()` only checks for a chunk containing `every/each ... round` plus a `re-open/read/refresh` verb, without checking whether the instruction is affirmative. A plan line like `Before every round, do not re-open GCCWiki ...` still passes, so the validator can approve a plan that explicitly waives the per-round refresh rule it is meant to enforce.
The new workflow verifier has multiple false-positive paths: it can accept missing or mismatched review-base handoffs, and both the plan-level and round-level refresh checks can be satisfied by text that explicitly says no refresh occurred. Those gaps undermine the main guarantees this patch is adding.

Full review comments:

- [P1] Don't treat `trunk` as matching an arbitrary recorded SHA — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:178-179
  If the handoff records `Use branch trunk as the Humanize review base`, `has_branch_to_sha_resolution()` accepts **any** SHA found in the RLCR artifacts. That means a run which actually reviewed against the current worktree HEAD or some unrelated detached commit still passes the new base-consistency check, so the recommended `trunk` handoff no longer protects review from auditing the wrong diff.

- [P2] Require the review base to come from the handoff, not any prose — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:418-419
  `extract_review_base_values()` is applied to the entire draft+plan body, so a stray example like `base_branch: master` inside `Negative Tests` or explanatory prose satisfies `if not review_bases`. In that scenario the verifier accepts a workflow that never actually records the base reviewers should use, which defeats the new handoff requirement.

- [P2] Reject round summaries that explicitly skip GCC refresh — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:213-216
  `has_per_round_refresh()` returns true as soon as the summary contains any refresh verb plus one GCCWiki and one gcc-skill reference anywhere in the text. A summary such as `Did not refresh GCCWiki ... this round; used memory instead` still passes because `used` matches the positive verb set and the function only rejects a couple of exact memory-only phrasings. That lets RLCR rounds that explicitly skipped the required refresh satisfy the new audit gate.

- [P2] Reject plans whose per-round refresh instruction is negated — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:223-226
  `has_plan_per_round_refresh()` only checks for a chunk containing `every/each ... round` plus a `re-open/read/refresh` verb, without checking whether the instruction is affirmative. A plan line like `Before every round, do not re-open GCCWiki ...` still passes, so the validator can approve a plan that explicitly waives the per-round refresh rule it is meant to enforce.

## Instructions

1. **Read `.humanize/bitlesson.md` and run `bitlesson-selector`** for each fix task before coding
2. **Address all issues** marked with `[P0-9]` severity markers
3. **Focus on fixes only** - do not add new features or make unrelated changes
4. **Commit your changes** after fixing the issues
5. **Write your summary** to: `/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-22-summary.md`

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
