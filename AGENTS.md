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

1. **Brainstorm** — use the brainstorming skill to explore requirements, ask clarifying questions, and propose approaches. During brainstorming, ensure GCC-specific concerns are covered:
   - Insertion position (use gcc-analysis-skill: never hardcode, verify with dump comparison)
   - Existing coverage check (match.pd, existing passes)
   - Transformation legality (types, side effects, volatile, overflow)
   - SSA update strategy (update_stmt vs TODO_update_ssa)
   - Verification plan (positive/negative tests, anchor-pass GIMPLE matching)

2. **Design** — write to `docs/draft.md` in the GCC workspace.

3. Create a fresh GCC source checkout per task.

4. Use GCCWiki for research on relevant IR, passes, techniques, and conventions.

5. Use gcc-analysis-skill for insertion position and performance analysis.

6. Implement following the design. Verify at each tier (Quick → Standard → Full).

7. Record every patch in `patch-log.jsonl` (DAG), compile times in `benchmark.csv`.

8. If compile-time overhead exceeds 5%, use gcc-analysis-skill diagnosis playbook to optimize.

### Bug Fixing

When the user asks to fix a GCC bug:

1. **Triage** — reproduce, validate oracle (confirm compiler bug, not UB), identify failing pass via `-fdisable-*`, create minimal reproducer. Use GCCWiki patterns and creduce-skill. Write `docs/triage.md`. Do NOT modify code.

2. **Fix** — based on `docs/triage.md`, design and implement the fix. Follow GCC conventions (see GCCWiki). Verify via tiered testing. Record every attempt in `patch-log.jsonl`.

3. **Upstream prep** — regression testing, test case integration, changelog, patch formatting (see GCCWiki conventions). Never submit unattended.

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
