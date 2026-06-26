# Code Review Findings

You are in the **Review Phase**. Codex has performed a code review and found issues that need to be addressed.

## Review Results

## Codex Review Issues

- [P1] Exclude gcc-skill paths from GCCWiki refresh detection — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:68-68
  The new per-round refresh check can be bypassed because `GCCWIKI_CONTEXT_PATTERNS` treats any `pass-*` token as a wiki page ID. A summary that only mentions gcc-skill refs like `reference/pass-insertion.md` now satisfies `has_per_round_refresh()`, so RLCR rounds that never re-open a GCCWiki page still pass the verifier. That undercuts the main AC-8 tightening this patch is trying to add.

- [P2] Accept paraphrased per-round refresh wording in plans — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:211-213
  This regex only accepts very specific `Every ... round ... re-open` phrasing, so a semantically equivalent plan like `Before each implementation or review round, revisit the relevant GCCWiki pages and gcc-skill references` is rejected with `plan must require per-round GCC context refresh`. Since `/humanize:gen-plan` can paraphrase the instruction, the verifier will fail compliant plans based on wording alone.

- [P2] Recognize review bases described in natural prose — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:128-135
  The new review-base parser only recognizes `base_commit:`/`base_branch:`-style tokens after a colon. A draft or plan that clearly records the base in prose—for example, `Use branch trunk as the Humanize review base`—now fails with `workflow must record a Humanize review base in draft or plan`, even though it satisfies the AGENTS requirement. This makes the guard depend on one fixture spelling instead of the actual handoff semantics.
The verifier changes introduce both false positives and false negatives: it can miss RLCR rounds that omit GCCWiki refreshes, and it can reject valid plans or handoffs when they use different but compliant wording. Because these checks are central to the new workflow guarantees, the patch should not be considered correct yet.

Full review comments:

- [P1] Exclude gcc-skill paths from GCCWiki refresh detection — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:68-68
  The new per-round refresh check can be bypassed because `GCCWIKI_CONTEXT_PATTERNS` treats any `pass-*` token as a wiki page ID. A summary that only mentions gcc-skill refs like `reference/pass-insertion.md` now satisfies `has_per_round_refresh()`, so RLCR rounds that never re-open a GCCWiki page still pass the verifier. That undercuts the main AC-8 tightening this patch is trying to add.

- [P2] Accept paraphrased per-round refresh wording in plans — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:211-213
  This regex only accepts very specific `Every ... round ... re-open` phrasing, so a semantically equivalent plan like `Before each implementation or review round, revisit the relevant GCCWiki pages and gcc-skill references` is rejected with `plan must require per-round GCC context refresh`. Since `/humanize:gen-plan` can paraphrase the instruction, the verifier will fail compliant plans based on wording alone.

- [P2] Recognize review bases described in natural prose — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:128-135
  The new review-base parser only recognizes `base_commit:`/`base_branch:`-style tokens after a colon. A draft or plan that clearly records the base in prose—for example, `Use branch trunk as the Humanize review base`—now fails with `workflow must record a Humanize review base in draft or plan`, even though it satisfies the AGENTS requirement. This makes the guard depend on one fixture spelling instead of the actual handoff semantics.

## Instructions

1. **Read `.humanize/bitlesson.md` and run `bitlesson-selector`** for each fix task before coding
2. **Address all issues** marked with `[P0-9]` severity markers
3. **Focus on fixes only** - do not add new features or make unrelated changes
4. **Commit your changes** after fixing the issues
5. **Write your summary** to: `/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-14-summary.md`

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
