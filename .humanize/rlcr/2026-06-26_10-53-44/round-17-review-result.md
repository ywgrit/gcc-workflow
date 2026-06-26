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
