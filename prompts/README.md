# Prompt Design Philosophy

This directory exists for documentation purposes only. GCC Workflow Agents does NOT use prompt files.

## Why No Prompt Files?

GCC tasks are not fixed. Unlike KDA (which has 5 pre-defined kernels from MLSys 2026), every GCC pass development or bug fix is different. Pre-written prompts cannot cover all possible tasks.

Instead, all knowledge is in the skills and wiki:

| Knowledge Type | Where It Lives |
|---------------|---------------|
| How to write GIMPLE passes | GCCWiki: `wiki/techniques/gsi-iteration.md`, `wiki/techniques/ssa-update.md`, etc. |
| How to determine pass insertion position | gcc-analysis-skill: `reference/06-pass-insertion.md` |
| How to diagnose compile-time issues | gcc-analysis-skill: `reference/04-diagnosis-playbook.md` |
| How to fix GCC bugs | AGENTS.md workflow + GCCWiki patterns + creduce-skill |
| GCC coding conventions | GCCWiki: `wiki/conventions/` |
| Acceptance criteria | AGENTS.md: Quality Gates |
| Verification strategy | AGENTS.md: tiered verification |

## How It Works

1. User describes their task conversationally: "I want a pass that folds x*2 to x+x in GIMPLE"
2. Agent uses the brainstorming skill to explore requirements
3. Agent references GCCWiki and gcc-analysis-skill for domain knowledge
4. Agent writes a design to `docs/draft.md`
5. Humanize reads `docs/draft.md` for plan generation

No prompt file is read, edited, or pasted.

## Humanize Integration (User-Facing)

These are user-side orchestration commands, not part of the agent workflow:

- `/humanize:gen-plan` — convert `docs/draft.md` into detailed implementation plan
- `/humanize:start-rlcr-loop` — start implementation + Codex review loop
