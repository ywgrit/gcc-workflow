# Code Review Findings

You are in the **Review Phase**. Codex has performed a code review and found issues that need to be addressed.

## Review Results

## Codex Review Issues

- [P2] Preserve GIMPLE technique hits for IPA pass queries — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gccwiki/scripts/query.py:135-141
  Any query that mentions `ipa` now drops every GIMPLE technique page unless the text also spells out `gimple`/`gsi`. For example, `scripts/query.py "dominator walk in ipa pass" --type technique` currently returns no results even though `technique-dom-walk` scores highly before `suppress_for_non_gimple_query()` filters it out. IPA passes often still operate on GIMPLE, so this change hides the best match for legitimate technique lookups instead of only avoiding misleading `match.pd` suggestions.

- [P2] Accept equivalent per-round refresh wording in plan checks — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:411-414
  The new plan refresh matcher only recognizes wording with `every|each ... round` plus verbs like `re-open`/`read`. A plan that says `Implementation and review rounds start by re-opening ...` or `... must consult ...` still meets the AGENTS requirement, but `verify-workflow-task.py` rejects it with `plan must require per-round GCC context refresh`. That makes the verifier brittle to normal phrasing changes from Humanize-generated plans and will fail valid workflows.
The patch adds useful checks, but it also introduces one search regression that suppresses valid IPA/GIMPLE technique results and one verifier regression that rejects semantically valid plan wording. Either issue can break legitimate GCC workflow runs.

Full review comments:

- [P2] Preserve GIMPLE technique hits for IPA pass queries — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gccwiki/scripts/query.py:135-141
  Any query that mentions `ipa` now drops every GIMPLE technique page unless the text also spells out `gimple`/`gsi`. For example, `scripts/query.py "dominator walk in ipa pass" --type technique` currently returns no results even though `technique-dom-walk` scores highly before `suppress_for_non_gimple_query()` filters it out. IPA passes often still operate on GIMPLE, so this change hides the best match for legitimate technique lookups instead of only avoiding misleading `match.pd` suggestions.

- [P2] Accept equivalent per-round refresh wording in plan checks — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:411-414
  The new plan refresh matcher only recognizes wording with `every|each ... round` plus verbs like `re-open`/`read`. A plan that says `Implementation and review rounds start by re-opening ...` or `... must consult ...` still meets the AGENTS requirement, but `verify-workflow-task.py` rejects it with `plan must require per-round GCC context refresh`. That makes the verifier brittle to normal phrasing changes from Humanize-generated plans and will fail valid workflows.

## Instructions

1. **Read `.humanize/bitlesson.md` and run `bitlesson-selector`** for each fix task before coding
2. **Address all issues** marked with `[P0-9]` severity markers
3. **Focus on fixes only** - do not add new features or make unrelated changes
4. **Commit your changes** after fixing the issues
5. **Write your summary** to: `/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-38-summary.md`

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
