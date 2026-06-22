# Agent Instructions

GCC Workflow Agents — automated GCC pass development and bug fixing. Runtime: **Codex CLI** + **Humanize**.

## Repository Rules

- Use English for all repository-facing files, commits, and documentation.
- Generated outputs → `runs/`, `outputs/`, `profile/` (gitignored).
- Do NOT commit GCC build artifacts.
- Patches must include a GCC changelog entry.
- Study existing passes for patterns; reuse GPL-compatible patterns with attribution.
- **Never** submit to gcc-patches or Bugzilla unattended. Upstream requires explicit human approval.

## Workflow

### Pass Development

Read the prompt at `prompts/gcc-pass-dev/main.md` (user has customized it).

```
Research → Write docs/draft.md → /humanize:gen-plan → /humanize:start-rlcr-loop
```

Before writing the draft:
- Use GCCWiki (`wiki/techniques/gsi-iteration.md`, `wiki/techniques/ssa-update.md`, `wiki/components/passes.md`) for GIMPLE pass patterns
- Use `gcc-analysis-skill` (`reference/06-pass-insertion.md`) to determine insertion position — never hardcode
- Study similar passes via GCCWiki (`wiki/passes/`) and GCC source

Tiered verification: **Quick** (30s, every change) → **Standard** (10-30min, when stable) → **Full** (2-4h, final only). Never skip tiers.

If compile-time overhead >5%, use `prompts/gcc-pass-dev/optimize.md`.

### Bug Fixing

Read `prompts/gcc-bug-fix/triage.md` (diagnose, no code changes), then `fix.md` (implement fix), then `upstream.md` (prepare patch).

## Humanize

- `/humanize:gen-plan` — convert `docs/draft.md` into detailed plan
- `/humanize:start-rlcr-loop` — start implementation + Codex review loop
- `/humanize:ask-codex` — consult Codex as independent expert

**User invokes these; agent does NOT invoke autonomously.**

## Knowledge

Detailed "how to" knowledge lives in skills and wiki — use them, don't guess.

| Where | What |
|-------|------|
| `skills/GCCWiki/` | GIMPLE, RTL, IPA, pass manager, APIs, conventions. Start at `index.md`. |
| `skills/gcc-analysis-skill/` | `-ftime-report`, dump files, perf, pass insertion, diagnosis playbook. Start at `SKILL.md`. |
| `skills/creduce-skill/` | C-Reduce/CVise, interestingness templates. Start at `SKILL.md`. |

## Target

x86_64-linux-gnu (primary), aarch64-linux-gnu (secondary). GCC trunk. `--enable-languages=c,c++ --enable-checking=yes --disable-multilib`.

## Quality Gates

- Quick: compile single file, run, check dump output
- Standard: relevant testsuite subset, no regressions
- Full: bootstrap + `make check-gcc` + aarch64 smoke test
- No new `-Wall -Wextra` warnings
- Changelog follows GCC conventions
- Pass: compile-time overhead measured in `benchmark.csv`
- Bug fix: test case suitable for `gcc/testsuite/`
