- [P1] Normalize review-base SHA comparisons — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:384-388
  `main()` compares `review_bases`, `current_heads`, and `humanize_bases` as raw strings. If the draft/plan records a short SHA like `abc1234` but `--current-head` or `state.md` contains the full hash for the same commit, the guard will either miss that the review base is the current HEAD or falsely report that Humanize used a different base. GCC worktrees routinely mix abbreviated and full SHAs, so the new review-base validation is unreliable in common runs.

- [P2] Tighten per-round refresh detection — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:183-187
  `has_per_round_refresh()` treats any summary that mentions one GCCWiki reference and one gcc-skill reference as compliant, even if the text says the refresh should happen later or that this round proceeded from memory. A summary like `Next round should refresh technique-match-pd and reference/pass-insertion.md; this round implemented from memory` currently passes, which defeats the new RLCR audit and allows non-compliant runs through the repository guard.

- [P2] Recognize relative GCCWiki paths in refresh checks — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:65-68
  The refresh validators only match `GCCWiki`, `skills/gccwiki/...`, or page IDs, but not the relative `wiki/...` paths used throughout `skills/gccwiki/SKILL.md`. That means a plan or round summary that says `re-open wiki/components/passes.md and reference/pass-insertion.md` is rejected even though it satisfies the documented requirement to record page IDs or paths. This will create false failures for agents that follow the skill's own path format.
The new workflow verifier has correctness issues in its review-base matching and per-round refresh validation. Those problems make the added repository guard both miss invalid artifacts and reject valid ones, so the patch should not be considered correct yet.

Full review comments:

- [P1] Normalize review-base SHA comparisons — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:384-388
  `main()` compares `review_bases`, `current_heads`, and `humanize_bases` as raw strings. If the draft/plan records a short SHA like `abc1234` but `--current-head` or `state.md` contains the full hash for the same commit, the guard will either miss that the review base is the current HEAD or falsely report that Humanize used a different base. GCC worktrees routinely mix abbreviated and full SHAs, so the new review-base validation is unreliable in common runs.

- [P2] Tighten per-round refresh detection — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:183-187
  `has_per_round_refresh()` treats any summary that mentions one GCCWiki reference and one gcc-skill reference as compliant, even if the text says the refresh should happen later or that this round proceeded from memory. A summary like `Next round should refresh technique-match-pd and reference/pass-insertion.md; this round implemented from memory` currently passes, which defeats the new RLCR audit and allows non-compliant runs through the repository guard.

- [P2] Recognize relative GCCWiki paths in refresh checks — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:65-68
  The refresh validators only match `GCCWiki`, `skills/gccwiki/...`, or page IDs, but not the relative `wiki/...` paths used throughout `skills/gccwiki/SKILL.md`. That means a plan or round summary that says `re-open wiki/components/passes.md and reference/pass-insertion.md` is rejected even though it satisfies the documented requirement to record page IDs or paths. This will create false failures for agents that follow the skill's own path format.
