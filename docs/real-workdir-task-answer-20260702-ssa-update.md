Prepared [docs/draft.md](/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-real-task-ssa-20260702-1/docs/draft.md:1).

It includes the GCC workflow plan, `gsi_replace`/SSA evidence, pass-ordering method, dump/test strategy, Humanize refresh requirements, and review base. I did not edit compiler source files.

Verification:
- `docs/draft.md` reads back as 303 lines with all required sections.
- `git diff --name-only` is empty, confirming no tracked compiler source changes.
- Note: this checkout locally ignores `/docs/` via `.git/info/exclude`, so Git does not show `docs/draft.md` as untracked unless force-added later.