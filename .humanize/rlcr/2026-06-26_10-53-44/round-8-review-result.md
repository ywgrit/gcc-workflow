- [P2] Drop the committed Humanize pending-session signal — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/.pending-session-id:1-2
  `.humanize/.pending-session-id` is an active one-shot signal file for the Humanize bash hook, not a stable project artifact. In a fresh checkout the referenced `.humanize/rlcr/.../state.md` is absent because `state.md` is not committed, so the first Bash tool event will take the hook's cleanup path and `rm -f` this tracked file, immediately leaving the repository dirty for anyone with the Humanize hooks enabled.

- [P2] Restrict the pass-registration regex to registration phrases — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gccwiki/scripts/query.py:43-45
  `PASS_REGISTRATION_QUERY` currently matches any `register`, so `fast_path_boosts()` misclassifies plain RTL searches such as `python3 skills/gccwiki/scripts/query.py "register transfer" --compact` as pass-registration queries and gives `component-passes` a 100-point boost. That now ranks the pass-manager page above RTL-specific results for a common RTL term, which is a concrete retrieval regression introduced by the new fast-path logic.
The query-ranking change introduces a real search regression for RTL terminology, and the committed Humanize signal file will create spurious working-tree modifications in fresh checkouts with the hooks enabled. Those issues are enough to make the patch unsafe to merge as-is.

Full review comments:

- [P2] Drop the committed Humanize pending-session signal — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/.pending-session-id:1-2
  `.humanize/.pending-session-id` is an active one-shot signal file for the Humanize bash hook, not a stable project artifact. In a fresh checkout the referenced `.humanize/rlcr/.../state.md` is absent because `state.md` is not committed, so the first Bash tool event will take the hook's cleanup path and `rm -f` this tracked file, immediately leaving the repository dirty for anyone with the Humanize hooks enabled.

- [P2] Restrict the pass-registration regex to registration phrases — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gccwiki/scripts/query.py:43-45
  `PASS_REGISTRATION_QUERY` currently matches any `register`, so `fast_path_boosts()` misclassifies plain RTL searches such as `python3 skills/gccwiki/scripts/query.py "register transfer" --compact` as pass-registration queries and gives `component-passes` a 100-point boost. That now ranks the pass-manager page above RTL-specific results for a common RTL term, which is a concrete retrieval regression introduced by the new fast-path logic.
