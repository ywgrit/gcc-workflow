# Code Review Findings

You are in the **Review Phase**. Codex has performed a code review and found issues that need to be addressed.

## Review Results

## Codex Review Issues

- [P1] Tighten the per-round refresh validation — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:182-188
  If a generated plan says something like `Every round summary should list progress` and elsewhere notes that GCCWiki/gcc-skill references were `read during research`, `has_plan_per_round_refresh()` still returns true even though no RLCR round is required to re-open those materials. Because lines 182-188 look for `every.*round`, a refresh verb, GCCWiki refs, and gcc-skill refs independently across the whole flattened document, unrelated sentences can satisfy the new guard and invalid plans will be accepted.

- [P1] Validate the actual Humanize review base instead of any quoted base — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:370-371
  This mismatch check can be bypassed whenever the RLCR run records the wrong base (for example `base_branch: master`) but some other artifact in the same run still quotes the drafted base (for example a copied handoff line in a summary or prompt). `extract_review_base_values(humanize_text)` collects both values from all markdown, so the set intersection passes and the verifier misses the stale review base that it is supposed to catch.
The new verifier logic has two false-negative paths in the areas this patch is meant to enforce: per-round GCC context refresh and review-base consistency. Those gaps allow invalid workflow artifacts to pass the repository guard.

Full review comments:

- [P1] Tighten the per-round refresh validation — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:182-188
  If a generated plan says something like `Every round summary should list progress` and elsewhere notes that GCCWiki/gcc-skill references were `read during research`, `has_plan_per_round_refresh()` still returns true even though no RLCR round is required to re-open those materials. Because lines 182-188 look for `every.*round`, a refresh verb, GCCWiki refs, and gcc-skill refs independently across the whole flattened document, unrelated sentences can satisfy the new guard and invalid plans will be accepted.

- [P1] Validate the actual Humanize review base instead of any quoted base — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:370-371
  This mismatch check can be bypassed whenever the RLCR run records the wrong base (for example `base_branch: master`) but some other artifact in the same run still quotes the drafted base (for example a copied handoff line in a summary or prompt). `extract_review_base_values(humanize_text)` collects both values from all markdown, so the set intersection passes and the verifier misses the stale review base that it is supposed to catch.

## Instructions

1. **Read `.humanize/bitlesson.md` and run `bitlesson-selector`** for each fix task before coding
2. **Address all issues** marked with `[P0-9]` severity markers
3. **Focus on fixes only** - do not add new features or make unrelated changes
4. **Commit your changes** after fixing the issues
5. **Write your summary** to: `/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-17-summary.md`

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
