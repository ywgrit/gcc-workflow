# Agent Instructions

This directory contains the GCC Workflow Agents prompt and workflow release for automated GCC pass development and GCC bug fixing. The workflow follows the same three-phase optimization pattern as Kernel Design Agents: research & correctness → profiling & iteration → specialization & hardening.

## Repository Rules

- Use English for all repository-facing files, code comments, documentation, prompts, and commit messages.
- Generated outputs belong in the active experiment workspace under `runs/`, `outputs/`, or `profile/`.
- Do NOT commit GCC build artifacts to version control.
- All patches must include a proper GCC changelog entry.
- Do NOT copy code from existing GCC passes directly; study them for patterns and idioms only.

## Expected Agent Workflow

### For GCC Pass Development

1. Set up the GCC build environment using `scripts/build-gcc.sh`.
2. Read the task prompt under `prompts/gcc-pass-dev/`.
3. Understand the pass requirements: the IR level (GIMPLE, RTL, IPA), the optimization pattern, and the correctness constraints.
4. Study existing similar passes in the GCC source tree for patterns and idioms (`gcc/tree-ssa-*.cc`, `gcc/rtl-*.cc`).
5. Read the GCC internals manual (`gcc/doc/gccint.texi`) sections relevant to the IR level.
6. Use gcc-internals-skill for research on GIMPLE, RTL, IPA, pass manager, target hooks, and GCC coding conventions.
7. Use gcc-analysis-skill for `-ftime-report`, dump file, and perf profiling analysis.
8. Draft the implementation plan in `docs/draft.md` inside the active agent workspace.
9. Run `/humanize:gen-plan` to convert the draft into a detailed implementation plan.
10. Run `/humanize:start-rlcr-loop` to start the implementation and Codex review loop.
11. Record every compile-time and benchmark measurement in `benchmark.csv`.
12. Record every candidate patch in `patch-log.jsonl` with parent links as a DAG.
13. Keep profiling records (`-ftime-report`, perf, callgrind) for each major iteration.

### For GCC Bug Fixing

1. Set up the GCC build environment using `scripts/build-gcc.sh`.
2. Read the task prompt under `prompts/gcc-bug-fix/`.
3. Reproduce the bug with the provided test case on GCC trunk.
4. Create a minimal reproducer via C-Reduce / CVise or manual reduction.
5. Use creduce-skill for automated test case reduction workflows.
6. Optionally bisect to find the introducing commit.
7. Analyze the root cause using GDB, dump files, and source inspection.
8. Develop and test the fix.
9. Draft the fix plan in `docs/draft.md`.
10. Run `/humanize:gen-plan` on the draft.
11. Run `/humanize:start-rlcr-loop` for fix implementation and review.
12. Record every attempt in `patch-log.jsonl`.
13. Ensure no regressions via `make check-gcc`.

## External Skills

Install these separately as git repositories and link into `~/.claude/skills/`:

- `humanize`: `git@github.com:PolyArch/humanize.git` — Claude Code plugin providing `/humanize:gen-plan`, `/humanize:start-rlcr-loop`, `/humanize:gen-idea`, `/humanize:refine-plan`, `/humanize:ask-codex`, `/humanize:ask-gemini`.
- `gcc-internals-skill`: GCC internals knowledge base covering GIMPLE, RTL, pass manager, target hooks, and coding conventions.
- `gcc-analysis-skill`: Skills for analyzing GCC compilation performance (`-ftime-report`, dump-file analysis, perf profiling of cc1).
- `creduce-skill`: Automated test case reduction with C-Reduce / CVise.

## Target

- Primary target: x86_64-linux-gnu
- Secondary target: aarch64-linux-gnu
- GCC version: trunk (development branch from `https://gcc.gnu.org/git/gcc.git`)
- Build system: standard GCC `configure && make bootstrap`

## Quality Gates

Before calling a pass or fix "done":
- The change compiles and bootstraps GCC.
- The relevant GCC testsuite subset passes without regressions.
- No new warnings with `-Wall -Wextra`.
- Changelog entry follows GCC conventions.
- For pass development: compile-time overhead is measured and documented in `benchmark.csv`.
- For bug fixes: the reduced test case is suitable for `gcc/testsuite/`.
