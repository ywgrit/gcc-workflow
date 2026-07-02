Prepared [docs/draft.md](/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-real-task-gimple-api-migration-20260702-1/docs/draft.md). It includes the GSI migration evidence, no-pass/default handoff, review base, Humanize refresh requirements, API map, and testing strategy.

Verification:
- `docs/draft.md` exists and is 243 lines.
- `git diff --name-only` is empty, so no tracked compiler source files were edited.
- Note: this checkout ignores `/docs/` via `.git/info/exclude`, so the draft exists on disk but does not appear in `git status`.