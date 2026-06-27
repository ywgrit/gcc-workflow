- [P2] Reject nonexistent repo-relative GCCWiki paths — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:97-100
  `find_wiki_refs` now treats any `wiki/...md` or `sources/...md` token as GCCWiki evidence without checking that it corresponds to a real page. In practice, replacing the fixture's real citations with strings like `wiki/not-real-1.md` still makes `verify-workflow-task.py` pass, so this guard can no longer tell whether a draft/plan actually preserved GCCWiki context.

- [P2] Reject arbitrary gcc-skill filenames as valid evidence — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:57-62
  The new generic `reference/*.md` and `helpers/*` patterns are accepted purely by regex, so nonexistent paths count the same as real gcc-skill materials. For example, a draft/plan that only cites `reference/not-real-a.md` and `reference/not-real-b.md` still satisfies the “at least 2 gcc-skill references” gate, which turns this verifier into a false positive for missing skill evidence.

- [P2] Accept round summaries that list refresh sources in separate bullets — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:290-294
  `has_per_round_refresh` only succeeds when the refresh verb and the GCCWiki/gcc-skill citations appear in the same semantic chunk. A summary formatted as “this round refreshed the required GCC context” followed by separate `GCCWiki:` and `gcc-skill:` bullets is rejected, even though it satisfies `AGENTS.md`'s requirement to name the refreshed page IDs and paths. That makes valid Humanize runs fail based on summary formatting alone.
The new workflow verifier can now pass drafts and plans that cite nonexistent GCCWiki or gcc-skill materials, and it can also reject valid RLCR summaries when the refresh action and citations are split across bullets. Those are correctness issues in a repository-level guard, so the patch should not be considered correct.

Full review comments:

- [P2] Reject nonexistent repo-relative GCCWiki paths — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:97-100
  `find_wiki_refs` now treats any `wiki/...md` or `sources/...md` token as GCCWiki evidence without checking that it corresponds to a real page. In practice, replacing the fixture's real citations with strings like `wiki/not-real-1.md` still makes `verify-workflow-task.py` pass, so this guard can no longer tell whether a draft/plan actually preserved GCCWiki context.

- [P2] Reject arbitrary gcc-skill filenames as valid evidence — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:57-62
  The new generic `reference/*.md` and `helpers/*` patterns are accepted purely by regex, so nonexistent paths count the same as real gcc-skill materials. For example, a draft/plan that only cites `reference/not-real-a.md` and `reference/not-real-b.md` still satisfies the “at least 2 gcc-skill references” gate, which turns this verifier into a false positive for missing skill evidence.

- [P2] Accept round summaries that list refresh sources in separate bullets — /home/wx/Documents/github/llm-agent/gcc-workflow-agents/scripts/verify-workflow-task.py:290-294
  `has_per_round_refresh` only succeeds when the refresh verb and the GCCWiki/gcc-skill citations appear in the same semantic chunk. A summary formatted as “this round refreshed the required GCC context” followed by separate `GCCWiki:` and `gcc-skill:` bullets is rejected, even though it satisfies `AGENTS.md`'s requirement to name the refreshed page IDs and paths. That makes valid Humanize runs fail based on summary formatting alone.
