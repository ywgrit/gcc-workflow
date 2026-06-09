# Agent Instructions

This repository is the GCC Workflow Agents prompt and workflow release for automated GCC pass development and GCC bug fixing.

## Repository Rules

- Use English for all repository-facing files, comments, documentation, prompts, and commit messages.
- Generated outputs belong in `runs/`, `outputs/`, or `profile/`; these paths are ignored by git.
- Do NOT commit GCC build artifacts to version control.
- All patches must include a proper GCC changelog entry.
- Study existing GCC passes for patterns and idioms; reuse public GPL-compatible patterns with attribution. Do not copy-paste large blocks of GPL code without understanding and attribution.
- Do NOT submit patches to gcc-patches, Bugzilla comments, force-pushes, or perform any unattended remote actions. Upstream submission requires explicit human approval.

## Expected Agent Workflow

### For GCC Pass Development

1. Set up the GCC build environment from `README.md`.
2. Create a fresh GCC source checkout per task (analogous to KDA's fresh workspace from starter-kit).
3. Read the task prompt under `prompts/gcc-pass-dev/`.
4. Understand the pass requirements: the IR level (GIMPLE, RTL, IPA), the optimization pattern, and correctness constraints.
5. Study existing similar passes in the GCC source tree for patterns and idioms.
6. Read the GCC internals manual (`gcc/doc/gccint.texi`) sections relevant to the IR level.
7. Use GCCWiki for research on GIMPLE, RTL, IPA, pass manager, target hooks, and GCC coding conventions.
8. Use gcc-analysis-skill for `-ftime-report`, dump file, and perf profiling analysis.
9. Draft the implementation plan in `docs/draft.md` inside the active agent workspace.
10. Run `/humanize:gen-plan` to convert the draft into a detailed implementation plan.
11. Run `/humanize:start-rlcr-loop` to start the implementation and Codex review loop.
12. Record every compile-time and benchmark measurement in `benchmark.csv`.
13. Record every candidate patch in `patch-log.jsonl` with parent links as a DAG.
14. Keep profiling records (`-ftime-report`, perf, callgrind) for each major iteration.

### For GCC Bug Fixing

1. Set up the GCC build environment from `README.md`.
2. Create a fresh GCC source checkout per task.
3. Read the task prompt under `prompts/gcc-bug-fix/`.
4. Reproduce the bug with the provided test case on GCC trunk.
5. Create a minimal reproducer via C-Reduce / CVise or manual reduction.
6. Use creduce-skill for automated test case reduction workflows.
7. Optionally bisect to find the introducing commit.
8. Analyze the root cause using GDB, dump files, and source inspection.
9. Verify the test oracle: confirm the symptom is a compiler bug, not undefined behavior, implementation-defined behavior, or environmental flakiness.
10. Develop and test the fix.
11. Draft the fix plan in `docs/draft.md`.
12. Run `/humanize:gen-plan` on the draft.
13. Run `/humanize:start-rlcr-loop` for fix implementation and review.
14. Record every attempt in `patch-log.jsonl`.
15. Ensure no regressions via `make check-gcc`.

## Humanize Integration

This workflow depends on the Humanize Claude Code plugin:

- `/humanize:gen-idea` — (optional) generate initial idea draft from loose thoughts
- `/humanize:gen-plan` — convert `docs/draft.md` into a detailed implementation plan
- `/humanize:refine-plan` — (optional) refine an annotated plan before implementation
- `/humanize:start-rlcr-loop` — start the implementation and Codex review loop
- `/humanize:ask-codex` — consult Codex as an independent expert for analysis tasks
- `/humanize:ask-gemini` — (optional) consult Gemini for deep web research

User invokes these commands; the agent does NOT invoke them autonomously.

## External Skills

Install these separately as git repositories and link into `~/.claude/skills/`:

- `humanize`: `git@github.com:PolyArch/humanize.git` — Claude Code plugin for plan generation and RLCR loop
- `GCCWiki`: GCC internals knowledge base covering GIMPLE, RTL, pass manager, target hooks, and coding conventions
- `gcc-analysis-skill`: Skills for analyzing GCC compilation performance (`-ftime-report`, dump-file analysis, perf profiling of cc1)
- `creduce-skill`: Automated test case reduction with C-Reduce / CVise

## Target

- Primary target: x86_64-linux-gnu
- Secondary target: aarch64-linux-gnu
- GCC version: trunk (development branch from `https://gcc.gnu.org/git/gcc.git`)
- Build configuration: `--enable-languages=c,c++ --enable-checking=yes --disable-multilib`

## Quality Gates

Before calling a pass or fix "done":
- The change compiles and bootstraps GCC (full tier) or compiles without regressions (quick/standard tier).
- The relevant GCC testsuite subset passes without regressions.
- No new warnings with `-Wall -Wextra`.
- Changelog entry follows GCC conventions.
- For pass development: compile-time overhead is measured and documented in `benchmark.csv`.
- For bug fixes: the reduced test case is suitable for `gcc/testsuite/`.
