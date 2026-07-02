Prepared [docs/draft.md](/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-real-workdir-trace-20260701-1/docs/draft.md:1).

Key outcome: the draft recommends **no new GCC pass** by default because current GCC already has the `x + x` to `x * 2` rule in `gcc/match.pd`, with related repeated-add handling in `tree-ssa-reassoc.cc`. It also records the Humanize review base, GCCWiki/gcc-skill context to refresh each round, validation strategy, and non-blocking testsuite follow-up.

Verification:
- Confirmed required draft sections are present.
- Confirmed no diffs under `gcc/` or `gcc/testsuite/`.
- `docs/draft.md` is ignored by this checkout’s `.git/info/exclude` `/docs/` rule, so `git status` remains clean. 
- I did not run current-trunk GCC tests because no local `xgcc` build binary was present.