- [P2] Stop counting skill docs as GCCWiki evidence — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:90-97
  Because `load_wiki_ids()` now whitelists every Markdown file under `skills/gccwiki`, the verifier accepts non-evidence files like `skills/gccwiki/SKILL.md`, `README.md`, or `index.md` as GCCWiki citations. In practice, a draft/plan that names only those files plus two gcc-skill refs now passes the new "cite 3 GCCWiki pages" gate even though no task-relevant wiki/source page was actually read, which defeats the guard this change is meant to add.

- [P2] Match path citations that end with normal punctuation — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:115-118
  `find_known_refs()` treats `.` as part of the token boundary, so exact refs like `wiki/components/passes.md.` or `skills/gcc-skill/helpers/compare_gimple_dumps.py.` are not recognized when they appear at the end of a sentence. Since this patch moved GCCWiki/gcc-skill validation to exact path matching, otherwise valid drafts, plans, and round summaries will now fail verification whenever a cited path is followed by ordinary sentence punctuation.
The new verifier can both accept workflows without real GCCWiki evidence and reject valid workflows that cite exact paths in normal prose. Those issues undermine the core validation behavior introduced by this patch.

Full review comments:

- [P2] Stop counting skill docs as GCCWiki evidence — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:90-97
  Because `load_wiki_ids()` now whitelists every Markdown file under `skills/gccwiki`, the verifier accepts non-evidence files like `skills/gccwiki/SKILL.md`, `README.md`, or `index.md` as GCCWiki citations. In practice, a draft/plan that names only those files plus two gcc-skill refs now passes the new "cite 3 GCCWiki pages" gate even though no task-relevant wiki/source page was actually read, which defeats the guard this change is meant to add.

- [P2] Match path citations that end with normal punctuation — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:115-118
  `find_known_refs()` treats `.` as part of the token boundary, so exact refs like `wiki/components/passes.md.` or `skills/gcc-skill/helpers/compare_gimple_dumps.py.` are not recognized when they appear at the end of a sentence. Since this patch moved GCCWiki/gcc-skill validation to exact path matching, otherwise valid drafts, plans, and round summaries will now fail verification whenever a cited path is followed by ordinary sentence punctuation.
