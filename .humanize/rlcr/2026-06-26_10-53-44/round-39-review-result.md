- [P1] Accept Markdown-linked GCC evidence references — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:124-127
  If a draft, plan, or round summary cites GCCWiki/gcc-skill material using normal Markdown links such as `[technique-match-pd](...)` or `[reference/pass-insertion.md](...)`, `find_known_refs` misses every citation because `]` is not accepted as a valid delimiter after the reference token. In that scenario the verifier falsely reports missing GCCWiki/gcc-skill evidence (and can also fail the per-round refresh check) even though the references are present, so valid Markdown artifacts are rejected.

- [P2] Parse `Review base: branch trunk` handoffs correctly — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:179-179
  The fallback `review base` regex only captures the first token after the colon, so prose like `Review base: branch trunk.` or `Review base: commit abc123.` is parsed as `branch` or `commit` instead of `trunk`/`abc123`. With that perfectly natural wording, the verifier later flags a review-base mismatch against Humanize’s recorded base even though the handoff is correct.
The new verifier rejects valid workflow artifacts in at least two common cases: Markdown-linked evidence citations and natural prose review-base handoffs. Those are functional regressions in the added validation logic.

Full review comments:

- [P1] Accept Markdown-linked GCC evidence references — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:124-127
  If a draft, plan, or round summary cites GCCWiki/gcc-skill material using normal Markdown links such as `[technique-match-pd](...)` or `[reference/pass-insertion.md](...)`, `find_known_refs` misses every citation because `]` is not accepted as a valid delimiter after the reference token. In that scenario the verifier falsely reports missing GCCWiki/gcc-skill evidence (and can also fail the per-round refresh check) even though the references are present, so valid Markdown artifacts are rejected.

- [P2] Parse `Review base: branch trunk` handoffs correctly — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:179-179
  The fallback `review base` regex only captures the first token after the colon, so prose like `Review base: branch trunk.` or `Review base: commit abc123.` is parsed as `branch` or `commit` instead of `trunk`/`abc123`. With that perfectly natural wording, the verifier later flags a review-base mismatch against Humanize’s recorded base even though the handoff is correct.
