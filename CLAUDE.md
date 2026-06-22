# Agent Instructions (Deprecated — see AGENTS.md)

> **Note**: This file is kept for reference. The primary agent runtime is Codex CLI. See `AGENTS.md` for the current agent instructions.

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
3. Read the task prompt under `prompts/gcc-pass-dev/main.md` (user has already customized it for their specific pass).
4. Understand the pass requirements: the IR level (GIMPLE, RTL, IPA) and the optimization pattern.
5. **Determine the pass insertion position** using the anchor-pass GIMPLE matching methodology. Use `gcc-analysis-skill`: `reference/06-pass-insertion.md`. Do NOT hardcode a position — verify with dump file comparison.
6. Study existing similar passes in the GCC source tree for patterns and idioms.
7. Use GCCWiki for research on GIMPLE, RTL, IPA, pass manager, target hooks, and GCC coding conventions.
8. Draft the implementation plan in `docs/draft.md` inside the active agent workspace.
8. Run `/humanize:gen-plan` to convert the draft into a detailed implementation plan.
9. Run `/humanize:start-rlcr-loop` to start the implementation and Codex review loop.
   - **Must follow tiered verification**: Quick tier (single file compile+run) after every change → Standard tier (testsuite subset) when stable → Full tier (bootstrap + full testsuite) only for final validation.
10. Record every candidate patch in `patch-log.jsonl` with parent links as a DAG.
11. Record compile-time measurements in `benchmark.csv`.
12. If compile-time overhead exceeds 5% of total compilation time and the user wants to optimize, use `prompts/gcc-pass-dev/optimize.md`.

### For GCC Bug Fixing

**Phase A — Triage & Diagnose:**

1. Set up the GCC build environment from `README.md`.
2. Create a fresh GCC source checkout per task.
3. Read the task prompt under `prompts/gcc-bug-fix/triage.md` (user has already customized it for their specific bug).
4. Reproduce the bug with the provided test case on GCC trunk.
5. Validate the test oracle: confirm the symptom is a compiler bug, not undefined behavior, implementation-defined behavior, or environmental flakiness.
6. Identify the triggering pass via `-fdisable-*` binary search.
7. Create a minimal reproducer via C-Reduce / CVise or manual reduction.
8. Optionally bisect to find the introducing commit.
9. Analyze the root cause using GDB, dump files, and source inspection.
10. Write the diagnosis report to `docs/triage.md`. Do NOT make code changes in this phase.

**Phase B — Fix & Verify:**

11. Read the diagnosis report at `docs/triage.md`.
12. Read the task prompt under `prompts/gcc-bug-fix/fix.md`.
13. Develop and test the fix.
14. Record every attempt in `patch-log.jsonl`.
15. Verify no regressions via tiered testing: Quick → Standard → Full.

**Phase C — Upstream Preparation:**

16. For upstream patch preparation, use `prompts/gcc-bug-fix/upstream.md`.

## Humanize Integration

This workflow depends on the Humanize Claude Code plugin:

- `/humanize:gen-idea` — (optional) generate initial idea draft from loose thoughts
- `/humanize:gen-plan` — convert `docs/draft.md` into a detailed implementation plan
- `/humanize:refine-plan` — (optional) refine an annotated plan before implementation
- `/humanize:start-rlcr-loop` — start the implementation and Codex review loop
- `/humanize:ask-codex` — consult Codex as an independent expert for analysis tasks
- `/humanize:ask-gemini` — (optional) consult Gemini for deep web research

**User invokes these commands; the agent does NOT invoke them autonomously.**

## Skills

Install these into `~/.claude/skills/`:

| Skill | Status | Purpose |
|-------|--------|---------|
| **GCCWiki** | Included in `skills/GCCWiki/` | GCC internals: GIMPLE, RTL, IPA, pass manager, internal APIs, coding conventions |
| **gcc-analysis-skill** | Included in `skills/gcc-analysis-skill/` | Compilation profiling: `-ftime-report` interpretation, dump file analysis, perf profiling |
| **creduce-skill** | Included in `skills/creduce-skill/` | Automated test case reduction: C-Reduce / CVise workflows, interestingness templates |

Installation:

```bash
ln -sfn "$PWD/skills/GCCWiki" ~/.claude/skills/GCCWiki
ln -sfn "$PWD/skills/gcc-analysis-skill" ~/.claude/skills/gcc-analysis-skill
ln -sfn "$PWD/skills/creduce-skill" ~/.claude/skills/creduce-skill
```

## Target

- Primary target: x86_64-linux-gnu
- Secondary target: aarch64-linux-gnu
- GCC version: trunk (development branch from `https://gcc.gnu.org/git/gcc.git`)
- Build configuration: `--enable-languages=c,c++ --enable-checking=yes --disable-multilib`

## Quality Gates

Before calling a pass or fix "done":

- Quick tier (run after every change): compile single file, run, check dump output
- Standard tier (run when stable): relevant testsuite subsets pass without regressions
- Full tier (run once before declaring done): bootstrap + `make check-gcc`
- No new warnings with `-Wall -Wextra`
- Changelog entry follows GCC conventions
- For pass development: compile-time overhead is measured and documented in `benchmark.csv`
- For bug fixes: the reduced test case is suitable for `gcc/testsuite/`
