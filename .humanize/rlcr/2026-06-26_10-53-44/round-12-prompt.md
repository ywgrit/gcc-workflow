# Code Review Findings

You are in the **Review Phase**. Codex has performed a code review and found issues that need to be addressed.

## Review Results

## Codex Review Issues

- [P2] Order RLCR runs by actual timestamp, not pathname — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:190-200
  `select_humanize_scope()` now picks the "latest" completed run by lexicographically sorting directory names, but this repository already has both `YYYY-MM-DD_HH-MM-SS` and `YYYYMMDD-HHMMSS` run formats. With mixed formats, an older run like `20260624-000000` sorts after a newer run like `2026-06-26_10-53-44`, so the verifier can audit stale artifacts instead of the accepted rerun and either miss a regression or fail a good run based on the wrong directory.

- [P2] Don't expand RTL/IPA optimization queries to `match.pd` — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gccwiki/data/aliases.yaml:19-19
  Adding generic phrases like `add my own optimization` and `new optimization` to the `match-pd` alias makes non-GIMPLE searches resolve to the GIMPLE-only `technique-match-pd` page. For example, `python3 skills/gccwiki/scripts/query.py "how do i add my own optimization in rtl" --type technique --compact` now returns `technique-match-pd` first, which sends RTL/IPA work to the wrong mechanism even though `query.py` explicitly tries to suppress that path for non-GIMPLE queries.

- [P2] Reject current-HEAD review bases, not just missing markers — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:121-129
  `has_review_base()` only checks that some `base_commit:`/`base_branch:` token exists, so a handoff like `Review base: base_commit: <current HEAD>` still passes verification. That still produces the bad review behavior this patch is trying to prevent—RLCR reviews the empty or task-misaligned diff—so the guard needs to distinguish a real pre-change base from the worktree's current commit instead of accepting any syntactically present marker.
The patch adds useful guardrails, but the verifier can still select the wrong RLCR run, accept semantically invalid review bases, and the new aliasing misroutes non-GIMPLE wiki queries. Those issues leave the new workflow checks unreliable.

Full review comments:

- [P2] Order RLCR runs by actual timestamp, not pathname — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:190-200
  `select_humanize_scope()` now picks the "latest" completed run by lexicographically sorting directory names, but this repository already has both `YYYY-MM-DD_HH-MM-SS` and `YYYYMMDD-HHMMSS` run formats. With mixed formats, an older run like `20260624-000000` sorts after a newer run like `2026-06-26_10-53-44`, so the verifier can audit stale artifacts instead of the accepted rerun and either miss a regression or fail a good run based on the wrong directory.

- [P2] Don't expand RTL/IPA optimization queries to `match.pd` — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gccwiki/data/aliases.yaml:19-19
  Adding generic phrases like `add my own optimization` and `new optimization` to the `match-pd` alias makes non-GIMPLE searches resolve to the GIMPLE-only `technique-match-pd` page. For example, `python3 skills/gccwiki/scripts/query.py "how do i add my own optimization in rtl" --type technique --compact` now returns `technique-match-pd` first, which sends RTL/IPA work to the wrong mechanism even though `query.py` explicitly tries to suppress that path for non-GIMPLE queries.

- [P2] Reject current-HEAD review bases, not just missing markers — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:121-129
  `has_review_base()` only checks that some `base_commit:`/`base_branch:` token exists, so a handoff like `Review base: base_commit: <current HEAD>` still passes verification. That still produces the bad review behavior this patch is trying to prevent—RLCR reviews the empty or task-misaligned diff—so the guard needs to distinguish a real pre-change base from the worktree's current commit instead of accepting any syntactically present marker.

## Instructions

1. **Read `.humanize/bitlesson.md` and run `bitlesson-selector`** for each fix task before coding
2. **Address all issues** marked with `[P0-9]` severity markers
3. **Focus on fixes only** - do not add new features or make unrelated changes
4. **Commit your changes** after fixing the issues
5. **Write your summary** to: `/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-12-summary.md`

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
