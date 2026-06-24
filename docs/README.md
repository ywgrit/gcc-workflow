# GCC Workflow Agents Documentation

GCC Workflow Agents is a Codex-oriented workflow for GCC pass design and GCC bug
triage. The repository provides instructions, GCC internals knowledge, and helper
scripts. It does not contain task templates that users copy and edit.

## Current Workflow

1. The user starts Codex inside a GCC worktree and describes the task in natural
   language.
2. The agent researches GCC internals through `skills/gccwiki`, `gcc-skill`, and
   `creduce-skill`.
3. For pass development, the agent writes `docs/draft.md` and stops.
4. For bug work, the agent writes `docs/triage.md` and stops.
5. The user reviews the document and decides whether to start Humanize for plan
   generation and implementation.

This boundary is intentional. GCC changes require careful human review,
target-specific validation, and explicit approval before upstream submission.

## Repository Layout

```text
gcc-workflow-agents/
├── AGENTS.md
├── README.md
├── docs/
│   ├── usage-guide.md
│   ├── testing-guide.md
│   ├── workflow-design.md
│   ├── gccwiki-architecture.md
│   └── upstream-checklist.md
├── scripts/
│   ├── build-gcc.sh
│   ├── smoke-test.sh
│   ├── verify-bug-fix.sh
│   ├── verify-pass.sh
│   ├── verify-records.py
│   └── verify-workflow-task.py
└── skills/
    ├── GCCWiki/
    ├── gcc-skill/
    └── creduce-skill/
```

## Key Documents

| Document | Purpose |
|---|---|
| `usage-guide.md` | How to run the draft-first workflow |
| `testing-guide.md` | Infrastructure and workflow verification |
| `workflow-design.md` | Design rationale and Humanize integration |
| `gccwiki-architecture.md` | Knowledge-base structure and governance |
| `upstream-checklist.md` | Checks before any human-approved upstream work |

## Quality Expectations

- GCCWiki cross-references must validate.
- Helper scripts must pass shell/Python syntax checks.
- Operational docs must describe the current natural-language workflow.
- GCC implementation phases must use tiered verification: Quick, Standard, Full.
