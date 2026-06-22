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

When the user asks to develop a GCC pass:

1. **Brainstorm** — use the brainstorming skill. Read `~/gcc-workflow-agents/prompts/gcc-pass-dev/main.md` during brainstorming to ensure GCC-specific design concerns are covered (insertion position, legality checks, SSA update, verification).
2. **Design** — write the design to `docs/draft.md` in the GCC workspace.
3. Create a fresh GCC source checkout per task.
4. Use GCCWiki for research on relevant IR, passes, techniques, and conventions.
5. Use gcc-analysis-skill for insertion position and performance analysis.
6. Determine the insertion position — never hardcode. Verify with dump comparison.
7. Implement following the design. Verify at each tier (Quick → Standard → Full).
8. Record every patch in `patch-log.jsonl`, compile times in `benchmark.csv`.
9. If overhead exceeds 5%, use `~/gcc-workflow-agents/prompts/gcc-pass-dev/optimize.md`.

### Bug Fixing

When the user asks to fix a GCC bug:

1. Read the prompt at `~/gcc-workflow-agents/prompts/gcc-bug-fix/triage.md`.
2. Create a fresh GCC source checkout.
3. Reproduce the bug. Validate the test oracle.
4. Identify the triggering pass. Create a minimal reproducer.
5. Analyze the root cause. Write `docs/triage.md`. Do NOT modify code yet.
6. Read `~/gcc-workflow-agents/prompts/gcc-bug-fix/fix.md`. Develop the fix.
7. Record every attempt in `patch-log.jsonl`. Verify via tiered testing.
8. For upstream prep, read `~/gcc-workflow-agents/prompts/gcc-bug-fix/upstream.md`.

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
