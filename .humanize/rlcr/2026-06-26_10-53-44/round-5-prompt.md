# Code Review Findings

You are in the **Review Phase**. Codex has performed a code review and found issues that need to be addressed.

## Review Results

## Codex Review Issues

- [P2] Add explicit handoff slots to the required draft template — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/AGENTS.md:64-69
  The prose above now requires two new pieces of handoff data — the intended Humanize review base and a non-blocking place for optional follow-ups when GCC already handles the transformation — but the mandatory `docs/draft.md` structure still has no heading for either. An agent that follows this template verbatim can therefore omit the review base or keep optional work under `## Open Questions`, which recreates the stale-`master` review-scope failure and the blocking-user-decision failure this patch is trying to eliminate.

- [P2] Keep optimization-onboarding queries from ranking unrelated passes — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gccwiki/data/aliases.yaml:16-19
  With these new aliases, `python3 skills/gccwiki/scripts/query.py "how do I add my own optimization" --compact --limit 5` currently returns `[component-passes]`, then `[pass-dom]`, and only then `[technique-match-pd]`. That means the exact onboarding query this change is meant to improve still steers users to a random optimization pass before the generic pass-writing guidance, because the shared broad phrases in both alias groups swamp the scorer.
The workflow documentation is improved, but two important guarantees are still not encoded reliably: the required draft template omits the new handoff fields, and the alias update still misranks the new optimization-onboarding query. Those gaps mean future sessions can reproduce the same review-scope and lookup failures this patch set out to fix.

Full review comments:

- [P2] Add explicit handoff slots to the required draft template — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/AGENTS.md:64-69
  The prose above now requires two new pieces of handoff data — the intended Humanize review base and a non-blocking place for optional follow-ups when GCC already handles the transformation — but the mandatory `docs/draft.md` structure still has no heading for either. An agent that follows this template verbatim can therefore omit the review base or keep optional work under `## Open Questions`, which recreates the stale-`master` review-scope failure and the blocking-user-decision failure this patch is trying to eliminate.

- [P2] Keep optimization-onboarding queries from ranking unrelated passes — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gccwiki/data/aliases.yaml:16-19
  With these new aliases, `python3 skills/gccwiki/scripts/query.py "how do I add my own optimization" --compact --limit 5` currently returns `[component-passes]`, then `[pass-dom]`, and only then `[technique-match-pd]`. That means the exact onboarding query this change is meant to improve still steers users to a random optimization pass before the generic pass-writing guidance, because the shared broad phrases in both alias groups swamp the scorer.

## Instructions

1. **Read `.humanize/bitlesson.md` and run `bitlesson-selector`** for each fix task before coding
2. **Address all issues** marked with `[P0-9]` severity markers
3. **Focus on fixes only** - do not add new features or make unrelated changes
4. **Commit your changes** after fixing the issues
5. **Write your summary** to: `/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-5-summary.md`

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
