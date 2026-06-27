- [P1] Reject placeholder review-base values — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:141-141
  The new catch-all `review base:` pattern accepts any token after the colon, so drafts/plans like `Review base: TBD.` or `Review base: later.` now satisfy the handoff check. In that scenario `main()` no longer reports a missing Humanize review base, which defeats the safety requirement this patch is trying to enforce and still lets RLCR fall back to an unintended default branch.

- [P2] Compare resolved actual review bases as well as recorded ones — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:202-213
  `has_allowed_branch_to_sha_resolution()` only resolves the handoff side. If the draft/plan records an explicit `base_commit: <sha>` but an in-progress RLCR run has only `state.md` with `base_branch: trunk`, the verifier now reports `humanize artifacts must use the recorded Humanize review base` even when `--review-base-resolution trunk=<sha>` is supplied. That creates a false failure for valid active runs that record the actual base as a branch name first and only resolve it to a SHA later.

- [P3] Allow refreshed summaries to mention prior notes — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:307-311
  The new blacklist rejects any round summary containing phrases like `previous notes` or `prior notes`, even if the same summary explicitly says it re-opened the GCCWiki pages and gcc-skill references this round. A summary such as “This round I re-opened `technique-match-pd` and `reference/pass-insertion.md`, then compared them with previous notes” is valid per the documented workflow, but it now fails the verifier.
The verifier changes introduce both false negatives and a hole in the new review-base enforcement. In particular, placeholder review bases can pass validation, while valid RLCR runs and summaries can be rejected due to overly narrow comparison and refresh heuristics.

Full review comments:

- [P1] Reject placeholder review-base values — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:141-141
  The new catch-all `review base:` pattern accepts any token after the colon, so drafts/plans like `Review base: TBD.` or `Review base: later.` now satisfy the handoff check. In that scenario `main()` no longer reports a missing Humanize review base, which defeats the safety requirement this patch is trying to enforce and still lets RLCR fall back to an unintended default branch.

- [P2] Compare resolved actual review bases as well as recorded ones — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:202-213
  `has_allowed_branch_to_sha_resolution()` only resolves the handoff side. If the draft/plan records an explicit `base_commit: <sha>` but an in-progress RLCR run has only `state.md` with `base_branch: trunk`, the verifier now reports `humanize artifacts must use the recorded Humanize review base` even when `--review-base-resolution trunk=<sha>` is supplied. That creates a false failure for valid active runs that record the actual base as a branch name first and only resolve it to a SHA later.

- [P3] Allow refreshed summaries to mention prior notes — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:307-311
  The new blacklist rejects any round summary containing phrases like `previous notes` or `prior notes`, even if the same summary explicitly says it re-opened the GCCWiki pages and gcc-skill references this round. A summary such as “This round I re-opened `technique-match-pd` and `reference/pass-insertion.md`, then compared them with previous notes” is valid per the documented workflow, but it now fails the verifier.
