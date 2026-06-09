# GCC Workflow Agents

This repository releases the prompts, workflow documentation, and verification tools for GCC Workflow Agents — a prompt-driven AI agent workflow for **GCC pass development** and **GCC bug fixing**, inspired by [Kernel Design Agents](https://github.com/mit-han-lab/kernel-design-agents).

The workflow follows the same three-phase optimization pattern: research & correctness → profiling & iteration → specialization & hardening, adapted from GPU kernel optimization to GCC toolchain development.

## Contents

| Path | Purpose |
|---|---|
| `prompts/` | Prompt templates and task-specific prompts for each workflow type. |
| `skills/` | Skill specifications: GCCWiki (GCC internals knowledge), gcc-analysis-skill, creduce-skill. |
| `scripts/` | Verification scripts: build-gcc.sh, verify-pass.sh, verify-bug-fix.sh. |
| `CLAUDE.md` | Agent instructions for Claude Code. |
| `docs/workflow-design.md` | Comprehensive workflow design rationale. |

## Quick Start

### 1. Clone and set up GCC

```bash
git clone https://github.com/<user>/gcc-workflow-agents.git
cd gcc-workflow-agents

# Build GCC (or use an existing GCC build)
bash scripts/build-gcc.sh --bootstrap --prefix /tmp/gcc-install
```

### 2. Install required skills

```bash
mkdir -p ~/.claude/skills

# GCCWiki (GCC internals knowledge base)
ln -sfn "$PWD/skills/GCCWiki" ~/.claude/skills/GCCWiki

# gcc-analysis-skill and creduce-skill: follow skills/README.md
```

### 3. Install Humanize

```bash
# In Claude Code:
/plugin marketplace add git@github.com:PolyArch/humanize.git
/plugin install humanize@PolyArch
```

### 4. Choose a task and start

```bash
# Create a fresh GCC source workspace
git clone https://gcc.gnu.org/git/gcc.git /tmp/gcc-src
cd /tmp/gcc-src

# Paste the phase prompt into Claude Code:
#   prompts/gcc-pass-dev/phase1.md  (for pass development)
#   prompts/gcc-bug-fix/phase1.md    (for bug fixing)
```

## Agent Workflow Dependencies

The full workflow depends on Claude Code and Codex:

- **Humanize** (`git@github.com:PolyArch/humanize.git`) — Claude Code plugin for plan generation and RLCR loop
- **GCCWiki** — GCC internals knowledge base (included in `skills/GCCWiki/`)
- **gcc-analysis-skill** — Compilation profiling and analysis (see `skills/README.md`)
- **creduce-skill** — Automated test case reduction (see `skills/README.md`)

## Three-Phase Workflow

| Phase | GCC Pass Development | GCC Bug Fixing |
|---|---|---|
| **Phase 1** | Research & first correct pass | Reproduce, triage, reduce |
| **Phase 2** | Profiling-guided optimization | Root cause analysis & fix |
| **Phase 3** | Program-category specialization & upstream | Regression testing & upstream patch |

Each phase prompt is a starting point — the user adds human guidance (target goals, known-risky directions, benchmark focus) before running `/humanize:gen-plan`.

## Record Keeping

- `benchmark.csv` — compile-time and runtime performance per commit
- `patch-log.jsonl` — every patch candidate with parent links (DAG)
- `profile/` — profiling traces (`-ftime-report`, perf, callgrind)

Validate record files with:

```bash
python3 scripts/verify-records.py --benchmark-csv benchmark.csv
python3 scripts/verify-records.py --patch-log patch-log.jsonl
```

## Release Boundary

This repository is a workflow and prompt release — it does not contain generated GCC patches, benchmark histories, or profiling traces. Those artifacts are workflow outputs produced in a fresh GCC source workspace.

Running the full workflow is not bitwise deterministic: search order, profiling noise, and model behavior can change. The prompts document the methodology; individual runs may produce different but quality-equivalent results.
