Prepared [docs/draft.md](/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-real-task-rtl-combine-target-20260702-1/docs/draft.md).

It covers how RTL combine reaches generated MD recognizers, how `define_insn`/`define_split`/`define_insn_and_split` affect combine, legality checks, dump strategy, testsuite strategy, and the Humanize handoff with explicit review base `5b0da09f0ed5da80734c143d3ce2bacd78dc0c28`.

Verification:
- `docs/draft.md` exists and contains the required GCCWiki/gcc-skill/source evidence.
- `git diff --name-only -- gcc gcc/config gcc/testsuite gcc/doc gcc/passes.def` produced no output, so compiler sources were not edited.
- Note: this checkout’s `.git/info/exclude` ignores `/docs/`, so `docs/draft.md` will not appear in normal `git status` unless that ignore rule is changed.