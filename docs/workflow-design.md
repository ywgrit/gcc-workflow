# GCC Workflow Agents Design

GCC Workflow Agents adapts the Kernel Design Agents idea to GCC development, but
with a different risk boundary. GCC work is correctness-dominated, slow to verify,
and upstream-sensitive, so the default agent deliverable is a design or triage
document rather than an unattended patch.

## Core Flow

```text
User describes task in a GCC worktree
    ↓
Agent researches GCCWiki, gcc-skill, creduce-skill
    ↓
Agent writes docs/draft.md or docs/triage.md
    ↓
Human reviews and edits the document
    ↓
Human starts Humanize plan generation and implementation
    ↓
Implementation uses Quick → Standard → Full verification
```

## Pass Development

The pass-development phase is design-first. The agent must cover:

- Existing coverage in match.pd and nearby passes.
- Transformation legality: types, overflow, side effects, volatile memory, EH.
- SSA update strategy.
- Pass ordering, preferably with anchor-pass dump evidence.
- Positive and negative tests.

The agent stops after `docs/draft.md`. Implementation begins only after human
review.

## Bug Fixing

The bug workflow separates triage from source modification. The agent must:

- Reproduce on trunk.
- Validate the oracle and rule out undefined behavior where relevant.
- Reduce or outline reduction of the reproducer.
- Identify the failing pass or subsystem.
- Record dump/GDB evidence in `docs/triage.md`.

The agent stops before modifying GCC source.

## Humanize Integration

Humanize is used after the reviewable document exists. It converts the reviewed
draft or triage into an implementation plan and drives the code/review loop. This
keeps domain research, human approval, implementation, and review as separate
steps.

The integration is only useful for GCC work if it preserves domain evidence.
Humanize plans should carry forward the GCCWiki pages, gcc-skill references,
anchor-pass dump helpers, acceptance criteria, and verification gates from the
draft. The repository-local `scripts/verify-workflow-task.py` fixture test exists
to catch drift where the draft is GCC-specific but the generated plan or RLCR
artifacts become generic.

## Verification Strategy

| Tier | Purpose |
|---|---|
| Quick | Compile a small test, run it when executable, inspect dumps |
| Standard | Run the relevant GCC testsuite subset |
| Full | Bootstrap, broad testsuite, and target smoke checks |

Agents should not jump to expensive verification before quick checks establish
that the local behavior is plausible.

## Records

Implementation phases should record compile-time and patch lineage when useful:

- `benchmark.csv` for measured compile-time or benchmark changes.
- `patch-log.jsonl` for patch attempts and parent relationships.

Record formats are validated by `scripts/verify-records.py`.
