# Code Review Findings

You are in the **Review Phase**. Codex has performed a code review and found issues that need to be addressed.

## Review Results

## Codex Review Issues

- [P1] Reject suffixed pseudo-paths when validating GCC evidence refs — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:111-114
  `find_known_refs()` currently treats `wiki/techniques/gsi-iteration.md.old` and `reference/pass-insertion.md.bak` as matches for the real repo files because the trailing boundary allows any non-alphanumeric suffix after the known ref. That means `verify-workflow-task.py` can PASS drafts and plans that never cite actual GCCWiki or gcc-skill files, which defeats the new nonexistent-path guard for any artifact using `.old`, `.bak`, `.tmp`, etc.

- [P2] Stop returning unrelated GIMPLE techniques for RTL/IPA queries — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gccwiki/scripts/query.py:130-136
  For non-GIMPLE optimization searches, the new suppression only removes `technique-match-pd` and `component-match-pd`. A query like `python3 scripts/query.py "how do I add simplification in rtl" --type technique --compact --limit 5` still returns GIMPLE-only pages such as `technique-dom-walk` and `technique-scev`, so RTL/IPA users continue to get misleading middle-end guidance instead of no result or IR-appropriate pages. Since this change is explicitly about fixing non-GIMPLE routing, the suppression needs to cover the broader GIMPLE-only technique set or enforce an IR-level match here.
The new verifier can be bypassed with suffixed fake paths, so one of the main quality gates added in this patch does not actually enforce real GCCWiki/gcc-skill evidence. The query routing change also still returns unrelated GIMPLE techniques for RTL/IPA optimization questions.

Full review comments:

- [P1] Reject suffixed pseudo-paths when validating GCC evidence refs — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:111-114
  `find_known_refs()` currently treats `wiki/techniques/gsi-iteration.md.old` and `reference/pass-insertion.md.bak` as matches for the real repo files because the trailing boundary allows any non-alphanumeric suffix after the known ref. That means `verify-workflow-task.py` can PASS drafts and plans that never cite actual GCCWiki or gcc-skill files, which defeats the new nonexistent-path guard for any artifact using `.old`, `.bak`, `.tmp`, etc.

- [P2] Stop returning unrelated GIMPLE techniques for RTL/IPA queries — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gccwiki/scripts/query.py:130-136
  For non-GIMPLE optimization searches, the new suppression only removes `technique-match-pd` and `component-match-pd`. A query like `python3 scripts/query.py "how do I add simplification in rtl" --type technique --compact --limit 5` still returns GIMPLE-only pages such as `technique-dom-walk` and `technique-scev`, so RTL/IPA users continue to get misleading middle-end guidance instead of no result or IR-appropriate pages. Since this change is explicitly about fixing non-GIMPLE routing, the suppression needs to cover the broader GIMPLE-only technique set or enforce an IR-level match here.

## Instructions

1. **Read `.humanize/bitlesson.md` and run `bitlesson-selector`** for each fix task before coding
2. **Address all issues** marked with `[P0-9]` severity markers
3. **Focus on fixes only** - do not add new features or make unrelated changes
4. **Commit your changes** after fixing the issues
5. **Write your summary** to: `/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-36-summary.md`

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
