Prepared [docs/draft.md](/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-real-task-pass-registration-20260702-1/docs/draft.md) with the GCC workflow plan and evidence.

It covers pass-placement decision criteria, `match.pd` vs new pass tradeoffs, candidate registration positions, gate structure, SSA/CFG invariants, Humanize refresh requirements, review base, and verification strategy. I did not edit compiler source files.

Verification: read the draft back, confirmed tracked source status is clean. Note: this checkout ignores `/docs/` via `.git/info/exclude`, so `docs/draft.md` exists on disk but does not appear in normal `git status`/`git diff`.