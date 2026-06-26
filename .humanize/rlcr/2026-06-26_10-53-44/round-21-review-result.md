- [P1] Don't treat any branch/SHA pair as the same review base — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:175-176
  The new mismatch check is bypassed whenever the handoff records any branch name and the Humanize artifacts record any SHA, because `has_branch_to_sha_resolution()` only tests for `non-hex` vs `hex`. In the failure mode this patch is trying to catch, a draft/plan can still say `base_branch: master` while RLCR actually reviewed a SHA from `trunk`, and the verifier will incorrectly pass the run instead of flagging the stale-base mismatch.

- [P2] Accept bullet-listed per-round refresh evidence in plans — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:219-225
  `has_plan_per_round_refresh()` now requires the every-round wording, the refresh verb, and both GCCWiki/gcc-skill citations to appear in one semantic chunk. A semantically valid plan that says “every round must refresh context” and then lists the page IDs and `reference/*.md` paths in following bullets fails validation purely because the evidence is split across paragraphs, which is a common Humanize plan layout.
The verifier now has at least one false negative in review-base matching and one false positive in per-round refresh validation. Those issues can both invalidate the workflow audit results that this patch is meant to enforce.

Full review comments:

- [P1] Don't treat any branch/SHA pair as the same review base — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:175-176
  The new mismatch check is bypassed whenever the handoff records any branch name and the Humanize artifacts record any SHA, because `has_branch_to_sha_resolution()` only tests for `non-hex` vs `hex`. In the failure mode this patch is trying to catch, a draft/plan can still say `base_branch: master` while RLCR actually reviewed a SHA from `trunk`, and the verifier will incorrectly pass the run instead of flagging the stale-base mismatch.

- [P2] Accept bullet-listed per-round refresh evidence in plans — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:219-225
  `has_plan_per_round_refresh()` now requires the every-round wording, the refresh verb, and both GCCWiki/gcc-skill citations to appear in one semantic chunk. A semantically valid plan that says “every round must refresh context” and then lists the page IDs and `reference/*.md` paths in following bullets fails validation purely because the evidence is split across paragraphs, which is a common Humanize plan layout.
