# Agent Instructions

GCC Workflow Agents — automated GCC pass development and bug fixing. Runtime: **Codex CLI**.

## Repository Rules

- Use English for all repository-facing files, commits, and documentation.
- Generated outputs → `runs/`, `outputs/`, `profile/` (gitignored).
- Do NOT commit GCC build artifacts.
- Patches must include a GCC changelog entry.
- Study existing passes for patterns; reuse GPL-compatible patterns with attribution.
- **Never** submit to gcc-patches or Bugzilla unattended. Upstream requires explicit human approval.

## Expected Agent Workflow

### Pass Development

1. Create a fresh GCC source checkout per task.
2. Read the task prompt under `prompts/gcc-pass-dev/`.
3. Use GCCWiki for research on GIMPLE, RTL, IPA, pass manager, and GCC coding conventions.
4. Use gcc-analysis-skill for determining pass insertion position and analyzing compilation performance.
5. Determine the pass insertion position — never hardcode. Verify with dump file comparison.
6. Study existing similar passes in the GCC source tree for patterns and idioms.
7. Draft the implementation plan in `docs/draft.md` inside the active workspace.
8. Implement the pass following the plan. Verify at each tier (Quick → Standard → Full).
9. Record every candidate patch in `patch-log.jsonl` with parent links.
10. Record compile-time measurements in `benchmark.csv`.
11. If compile-time overhead exceeds 5%, use `prompts/gcc-pass-dev/optimize.md`.

### Bug Fixing

1. Create a fresh GCC source checkout per task.
2. Read the task prompt under `prompts/gcc-bug-fix/triage.md`.
3. Reproduce the bug. Validate the test oracle.
4. Identify the triggering pass. Create a minimal reproducer.
5. Analyze the root cause using GDB, dump files, and source inspection.
6. Write the diagnosis report to `docs/triage.md`. Do NOT modify code in this phase.
7. Read `prompts/gcc-bug-fix/fix.md`. Develop and test the fix.
8. Record every attempt in `patch-log.jsonl`. Verify via tiered testing.
9. For upstream preparation, use `prompts/gcc-bug-fix/upstream.md`.

## Skills

Skills provide domain knowledge. Use them — don't guess.

| Skill | Purpose |
|-------|---------|
| **GCCWiki** | GCC internals: GIMPLE, RTL, IPA, pass manager, APIs, conventions |
| **gcc-analysis-skill** | Compilation profiling, pass insertion, diagnosis playbook |
| **creduce-skill** | Test case reduction: C-Reduce/CVise |

## Target

- Primary: x86_64-linux-gnu
- Secondary: aarch64-linux-gnu
- GCC version: trunk (`https://gcc.gnu.org/git/gcc.git`)
- Build config: `--enable-languages=c,c++ --enable-checking=yes --disable-multilib`

## Quality Gates

- Quick (every change): compile single file, run, check dump output
- Standard (when stable): relevant testsuite subset, no regressions
- Full (final only): bootstrap + `make check-gcc` + aarch64 smoke
- No new `-Wall -Wextra` warnings
- Changelog follows GCC conventions
- Pass: compile-time overhead measured in `benchmark.csv`
- Bug fix: test case suitable for `gcc/testsuite/`
