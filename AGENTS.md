# Agent Instructions

This repository is the GCC Workflow Agents prompt and workflow release for automated GCC pass development and GCC bug fixing. The primary agent runtime is **Codex CLI**.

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
3. Read the task prompt under `prompts/gcc-pass-dev/main.md` (user has already customized it for their specific pass).
4. Understand the pass requirements: the IR level (GIMPLE, RTL, IPA) and the optimization pattern.
5. **Determine the pass insertion position** using the anchor-pass GIMPLE matching methodology. Use `gcc-analysis-skill`: `reference/06-pass-insertion.md`. Do NOT hardcode a position.
6. Study existing similar passes in the GCC source tree for patterns and idioms.
7. Use GCCWiki for research on GIMPLE, RTL, IPA, pass manager, target hooks, and GCC coding conventions.
8. **Write the implementation plan** to `docs/draft.md` in the active workspace BEFORE implementing.
9. **User runs `/humanize:gen-plan`** to convert the draft into a detailed implementation plan.
10. **User runs `/humanize:start-rlcr-loop`** to start the implementation and Codex review loop.
    - **Must follow tiered verification**: Quick tier (single file compile+run, 30s) after every change → Standard tier (testsuite subset, 10-30min) when stable → Full tier (bootstrap + full testsuite, 2-4h) only for final validation.
11. Record every candidate patch in `patch-log.jsonl` with parent links as a DAG.
12. Record compile-time measurements in `benchmark.csv`.
13. If compile-time overhead exceeds 5% of total compilation time and the user wants to optimize, use `prompts/gcc-pass-dev/optimize.md`.

### For GCC Bug Fixing

**Phase A — Triage & Diagnose (do NOT modify code):**

1. Set up the GCC build environment.
2. Create a fresh GCC source checkout per task.
3. Read the task prompt under `prompts/gcc-bug-fix/triage.md`.
4. Reproduce the bug. Validate the test oracle.
5. Identify the triggering pass via `-fdisable-*` binary search.
6. Create a minimal reproducer via C-Reduce/CVise or manual reduction.
7. Optionally bisect to find the introducing commit.
8. Analyze the root cause using GDB, dump files, and source inspection.
9. Write the diagnosis report to `docs/triage.md`. **Do NOT make code changes.**

**Phase B — Fix & Verify:**

10. Read the diagnosis report at `docs/triage.md`.
11. Read the task prompt under `prompts/gcc-bug-fix/fix.md`.
12. Develop and test the fix.
13. Record every attempt in `patch-log.jsonl`.
14. Verify no regressions via tiered testing.

**Phase C — Upstream Preparation:**

15. Use `prompts/gcc-bug-fix/upstream.md`.

## Humanize Integration

This workflow depends on the Humanize plugin for plan generation and RLCR loop orchestration:

- `/humanize:gen-idea` — (optional) generate initial idea draft from loose thoughts
- `/humanize:gen-plan` — convert `docs/draft.md` into a detailed implementation plan
- `/humanize:refine-plan` — (optional) refine an annotated plan before implementation
- `/humanize:start-rlcr-loop` — start the implementation and Codex review loop
- `/humanize:ask-codex` — consult Codex as an independent expert for analysis tasks

**User invokes these commands; the agent does NOT invoke them autonomously.**

## Skills

Skills are in `skills/` and provide domain knowledge.

| Skill | Purpose |
|-------|---------|
| **GCCWiki** (`skills/GCCWiki/`) | GCC internals: GIMPLE, RTL, IPA, pass manager, internal APIs, coding conventions |
| **gcc-analysis-skill** (`skills/gcc-analysis-skill/`) | Compilation profiling: `-ftime-report`, dump files, perf, pass insertion, diagnosis playbook |
| **creduce-skill** (`skills/creduce-skill/`) | Test case reduction: C-Reduce/CVise workflows, interestingness templates |

## Target

- Primary target: x86_64-linux-gnu
- Secondary target: aarch64-linux-gnu
- GCC version: trunk (`https://gcc.gnu.org/git/gcc.git`)
- Build config: `--enable-languages=c,c++ --enable-checking=yes --disable-multilib`

## Quality Gates

- Quick tier (after every change): compile single file, run, check dump output
- Standard tier (when stable): relevant testsuite subsets pass without regressions
- Full tier (once before declaring done): bootstrap + `make check-gcc`
- No new warnings with `-Wall -Wextra`
- Changelog entry follows GCC conventions
- For pass development: compile-time overhead measured and documented
- For bug fixes: reduced test case suitable for `gcc/testsuite/`
