- [P2] Require the review base in the handoff docs, not only later RLCR output — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:266-267
  The new check accepts a review base from `humanize_text`, so a task still passes if `docs/draft.md` and the generated plan both omit the base and some later RLCR artifact happens to mention one. That misses the regression this change is trying to prevent: Humanize chooses the review base before or during plan/RLCR startup, so the base must be recorded in the handoff documents themselves to avoid silently reviewing against stale `master`.

- [P2] Don't treat the newest RLCR directory as the authoritative run — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:187-195
  `select_humanize_scope()` now validates only the lexicographically last run under `.humanize/rlcr`. In practice Humanize reruns often leave a newer, partial directory after an interrupted retry, so a completed task with a valid earlier run will start failing this verifier as soon as a later abandoned run exists. The scope selection needs to ignore incomplete reruns or otherwise identify the accepted run instead of assuming the newest timestamp is correct.
The workflow verifier now has one false-negative path for missing review-base handoff and one false-positive path when a newer abandoned RLCR run exists. Those issues undermine the main quality gate added by this patch.

Full review comments:

- [P2] Require the review base in the handoff docs, not only later RLCR output — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:266-267
  The new check accepts a review base from `humanize_text`, so a task still passes if `docs/draft.md` and the generated plan both omit the base and some later RLCR artifact happens to mention one. That misses the regression this change is trying to prevent: Humanize chooses the review base before or during plan/RLCR startup, so the base must be recorded in the handoff documents themselves to avoid silently reviewing against stale `master`.

- [P2] Don't treat the newest RLCR directory as the authoritative run — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:187-195
  `select_humanize_scope()` now validates only the lexicographically last run under `.humanize/rlcr`. In practice Humanize reruns often leave a newer, partial directory after an interrupted retry, so a completed task with a valid earlier run will start failing this verifier as soon as a later abandoned run exists. The scope selection needs to ignore incomplete reruns or otherwise identify the accepted run instead of assuming the newest timestamp is correct.
