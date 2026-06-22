# Agent Instructions

GCC Workflow Agents. Runtime: **Codex CLI**.

## Repository Rules

- Use English for repository-facing files, commits, and documentation.
- Generated outputs → `runs/`, `outputs/`, `profile/` (gitignored).
- Do NOT commit GCC build artifacts.
- Patches must include a GCC changelog entry.
- Study existing passes for patterns; reuse GPL-compatible patterns with attribution.
- **Never** submit to gcc-patches or Bugzilla unattended. Upstream requires explicit human approval.

## Your Role

Your job is to produce a thorough `docs/draft.md`. The user reviews the draft, then starts humanize for plan generation and implementation. You do NOT complete the full workflow autonomously.

## Pass Development

When the user asks to develop a GCC pass:

1. **Brainstorm** — use the brainstorming skill. Explore requirements, ask clarifying questions one at a time, propose 2-3 approaches with trade-offs. Ensure these GCC-specific concerns are covered in the design:
   - Insertion position — use gcc-analysis-skill. Never hardcode. Verify with dump comparison.
   - Existing coverage — check match.pd and existing passes (use GCCWiki).
   - Transformation legality — types, side effects, volatile, overflow, EH.
   - SSA update strategy — `update_stmt()` vs `TODO_update_ssa`.
   - Verification plan — positive tests, negative tests, anchor-pass GIMPLE matching.

2. **Design** — write to `docs/draft.md` in the GCC workspace. Structure:
   ```
   ## Design
   ### Pattern Recognition Strategy
   ### Transformation Legality Checks
   ### SSA Update Strategy
   ### Pass Ordering (with evidence from anchor-pass matching)
   ## Implementation Plan
   ### Files to create/modify
   ### Key GCC APIs
   ### Testing Strategy
   ## Open Questions
   ```

3. **Stop here.** The user reviews `docs/draft.md` and decides next steps.

## Bug Fixing

When the user asks to fix a GCC bug:

1. **Triage** — reproduce on trunk. Validate oracle (confirm compiler bug, not UB). Identify failing pass via `-fdisable-*`. Create minimal reproducer (≤50 lines). Use GCCWiki patterns and creduce-skill.

2. **Diagnose** — root cause analysis via GDB and dump comparison (use gcc-analysis-skill). Write `docs/triage.md`. Do NOT modify code.

3. **Stop here.** The user reviews `docs/triage.md`. If they want to proceed, they'll ask you to implement the fix or start a new session for the fix phase.

## Skills

| Skill | Purpose |
|-------|---------|
| **GCCWiki** | GCC internals: GIMPLE, RTL, IPA, pass manager, APIs, conventions |
| **gcc-analysis-skill** | Pass insertion, compilation profiling, diagnosis playbook |
| **creduce-skill** | Test case reduction: C-Reduce/CVise |

## Target

- Primary: x86_64-linux-gnu. Secondary: aarch64-linux-gnu.
- GCC trunk. `--enable-languages=c,c++ --enable-checking=yes --disable-multilib`.

## Quality Gates (for implementation — user invokes via humanize)

- Quick: compile single file, run, check dump output
- Standard: relevant testsuite subset, no regressions
- Full: bootstrap + `make check-gcc` + aarch64 smoke
- No new `-Wall -Wextra` warnings
- Changelog follows GCC conventions
- Pass: compile-time overhead measured in `benchmark.csv`
- Bug fix: test case suitable for `gcc/testsuite/`
