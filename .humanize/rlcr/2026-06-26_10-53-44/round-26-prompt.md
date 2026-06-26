# Code Review Findings

You are in the **Review Phase**. Codex has performed a code review and found issues that need to be addressed.

## Review Results

## Codex Review Issues

- [P1] Count repo-relative GCCWiki paths as evidence — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:97-99
  The new guidance and `GCCWIKI_CONTEXT_PATTERNS` accept citations like `wiki/components/passes.md`, but `find_wiki_refs()` still only counts page IDs or `skills/gccwiki/...` paths. A draft/plan that follows the updated “page IDs and paths” wording with repo-relative `wiki/...` links is now rejected with `draft must cite at least 3 GCCWiki pages` / `plan must carry GCCWiki evidence from the draft`, so valid workflows fail verification.

- [P1] Reject summaries that only cite references read in earlier rounds — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:250-269
  `has_per_round_refresh()` returns true as soon as it sees any refresh verb plus GCCWiki/gcc-skill citations, so a summary like `Used ... that I read in round 0` is accepted even though the current round did not re-open anything. That lets later RLCR rounds satisfy the new per-round refresh audit with stale context, which is the exact failure mode this verifier was meant to catch.

- [P2] Ignore negated review-base prose when extracting the handoff base — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:138-139
  The prose pattern also matches warnings such as `Do not use branch master as the Humanize review base`, so `extract_review_base_values()` records `master` even when the draft/plan never names a real base. In that scenario the new “must record a Humanize review base” check passes, making cautionary text indistinguishable from an actual handoff.

- [P2] Fail when Humanize artifacts omit the actual review base — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:509-513
  If the selected RLCR run has markdown artifacts but no `state.md` or terminal `base_*` metadata, `humanize_bases` stays empty and the consistency check is skipped entirely. That means a run can pass even though the verifier has no evidence of which base RLCR actually reviewed, so the new review-base guarantee is not enforced for older or pruned artifact directories.
The verifier changes regress some valid workflows and still let several invalid RLCR artifacts pass. In particular, repo-relative GCCWiki citations are rejected, while the new per-round refresh and review-base audits can be bypassed by common wording or missing metadata.

Full review comments:

- [P1] Count repo-relative GCCWiki paths as evidence — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:97-99
  The new guidance and `GCCWIKI_CONTEXT_PATTERNS` accept citations like `wiki/components/passes.md`, but `find_wiki_refs()` still only counts page IDs or `skills/gccwiki/...` paths. A draft/plan that follows the updated “page IDs and paths” wording with repo-relative `wiki/...` links is now rejected with `draft must cite at least 3 GCCWiki pages` / `plan must carry GCCWiki evidence from the draft`, so valid workflows fail verification.

- [P1] Reject summaries that only cite references read in earlier rounds — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:250-269
  `has_per_round_refresh()` returns true as soon as it sees any refresh verb plus GCCWiki/gcc-skill citations, so a summary like `Used ... that I read in round 0` is accepted even though the current round did not re-open anything. That lets later RLCR rounds satisfy the new per-round refresh audit with stale context, which is the exact failure mode this verifier was meant to catch.

- [P2] Ignore negated review-base prose when extracting the handoff base — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:138-139
  The prose pattern also matches warnings such as `Do not use branch master as the Humanize review base`, so `extract_review_base_values()` records `master` even when the draft/plan never names a real base. In that scenario the new “must record a Humanize review base” check passes, making cautionary text indistinguishable from an actual handoff.

- [P2] Fail when Humanize artifacts omit the actual review base — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:509-513
  If the selected RLCR run has markdown artifacts but no `state.md` or terminal `base_*` metadata, `humanize_bases` stays empty and the consistency check is skipped entirely. That means a run can pass even though the verifier has no evidence of which base RLCR actually reviewed, so the new review-base guarantee is not enforced for older or pruned artifact directories.

## Instructions

1. **Read `.humanize/bitlesson.md` and run `bitlesson-selector`** for each fix task before coding
2. **Address all issues** marked with `[P0-9]` severity markers
3. **Focus on fixes only** - do not add new features or make unrelated changes
4. **Commit your changes** after fixing the issues
5. **Write your summary** to: `/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-26-summary.md`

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
