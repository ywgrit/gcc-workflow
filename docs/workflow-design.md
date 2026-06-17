# GCC Workflow Agents — Design Document

> **Note**: This document describes the original design (June 2026). The prompt structure has since been simplified. See `gap-analysis.md` for the rationale and `prompts/README.md` for the current structure.

## Overview

GCC Workflow Agents is a prompt-driven AI agent workflow for GCC pass development and bug fixing, inspired by the Kernel Design Agents (KDA) methodology.

### Mapping from Kernel Design Agents

| Kernel Design Agents | GCC Workflow Agents |
|---|---|
| GPU kernel optimization (CUDA/Triton) | GCC pass development / bug fix patch |
| B200 hardware (TMA, TMEM, tcgen05) | GCC internal APIs (GIMPLE, RTL, IPA, target hooks) |
| flashinfer-bench | GCC testsuite (DejaGnu) + open benchmarks |
| NCU profiling | `-ftime-report`, `perf`, `callgrind`, dump files |
| KernelWiki | GCCWiki |
| ncu-report-skill | gcc-analysis-skill |
| *(none)* | creduce-skill |
| benchmark.csv + solutions.jsonl (DAG) | benchmark.csv + patch-log.jsonl (DAG) |
| 3-phase prompts (per kernel) | main.md + optional optimize.md (pass dev) / diagnose.md + upstream.md (bug fix) |
| `/humanize:gen-plan` + `/humanize:start-rlcr-loop` | Same |
| Fresh workspace from starter-kit | Fresh GCC source checkout per task |

### Key Design Difference from KDA

KDA's three-phase structure (correct → fast → specialized) maps naturally to GPU kernel optimization where performance is the primary goal. GCC pass development is different: **correctness is the primary and usually only goal**. A compiler pass that is correct but not maximally fast is still valid. A pass that is fast but incorrect is a bug.

See `gap-analysis.md` for the full analysis.

---

## Prompt Structure

### Pass Development

| Prompt | Purpose | When to Use |
|--------|---------|------------|
| `main.md` | Implement a correct GCC pass | Always |
| `optimize.md` | Reduce compile-time overhead | Only when pass takes >5% of total compile time |

Pass development focuses on **correctness**. A correct but not maximally fast pass is valid. A fast but incorrect pass is a bug.

### Bug Fixing

| Prompt | Purpose | When to Use |
|--------|---------|------------|
| `diagnose.md` | Reproduce → triage → diagnose → fix | Always |
| `upstream.md` | Regression testing + upstream patch prep | After fix is verified |

Diagnosis and fix are combined because once you identify the root cause, the fix is usually obvious.

### Why Not Three Phases?

KDA's three-phase structure (correct → fast → specialized) maps naturally to GPU kernel optimization where performance is the primary goal. GCC pass development is different:

- **Phase 2 (optimization)** is optional — many passes don't need compile-time optimization
- **Phase 3 (specialization)** doesn't apply — compiler passes should work correctly for all programs, not specialize for specific workloads

See `gap-analysis.md` for the full rationale.

---

## Skill Design

Three skills, symlinked to `~/.claude/skills/`:

| Skill | Status | Contents |
|-------|--------|----------|
| **GCCWiki** | Complete (89 files) | 3-layer architecture: 13 sources + 60 wiki pages + 4 query indices |
| **gcc-analysis-skill** | Minimal | `-ftime-report` metrics, dump file analysis, perf profiling |
| **creduce-skill** | Minimal | Interestingness templates, CVise strategies for GCC bugs |

---

## Humanize Integration

The workflow uses Humanize as the orchestration layer:

```
Human provides: task goals + success criteria + domain hints
    ↓
Agent researches → drafts plan to docs/draft.md
    ↓
Human runs: /humanize:gen-plan --input docs/draft.md --output docs/plan.md
    ↓
Human runs: /humanize:start-rlcr-loop docs/plan.md
    ↓
Agent implements → Codex reviews → Agent fixes → Loop continues
    ↓
Codex outputs COMPLETE → Code review phase → Finalize
```

Key commands (user-invoked, not agent-invoked):
- `/humanize:gen-idea` — optional initial exploration
- `/humanize:gen-plan` — convert draft to structured plan
- `/humanize:refine-plan` — refine after human annotation
- `/humanize:start-rlcr-loop` — implementation + Codex review loop
- `/humanize:ask-codex` — consult Codex for `analyze` tasks
- `/humanize:ask-gemini` — optional Gemini deep research

---

## Iterative Prompt Refinement

Prompts are starting points, not fixed scripts. Users progressively add stronger requirements:

- Users can repeat `optimize.md` rounds with stricter compile-time budgets
- Users can add cross-target requirements in `main.md`
- Human guidance in prompts: "avoid this direction", "focus on these test cases"

The agent should not silently redefine targets. If the user sets a goal that profiling shows is infeasible, the agent explains why with evidence.

---

## Record Keeping

### benchmark.csv

```csv
commit, timestamp, compile_time_s, compile_time_pct, benchmark_name, benchmark_runtime_s, speedup
abc1234, 2026-06-09T10:00:00Z, 0.042, 1.3%, CoreMark, 12.3, 1.02x
```

Columns: commit hash (40-char), ISO 8601 timestamp, compile time in seconds, compile time as percentage of total, benchmark program name, benchmark runtime in seconds, speedup factor relative to baseline.

### patch-log.jsonl (DAG)

```jsonl
{"id":"c001","parent":null,"phase":1,"description":"Initial correct pass","commit":"abc1234","status":"correct"}
{"id":"c002","parent":"c001","phase":2,"description":"Add early exit heuristic","commit":"def5678","status":"faster"}
```

Fields: id (unique string), parent (null or another patch id), phase (1/2/3), description, commit hash, status (correct/faster/regression/rejected), optional delta fields for compile-time and benchmark.

Validate records with:

```bash
python3 scripts/verify-records.py --benchmark-csv benchmark.csv
python3 scripts/verify-records.py --patch-log patch-log.jsonl
```

---

## Tiered Verification

| Tier | Target Time | What It Does |
|---|---|---|
| **Quick** | < 60s | Compile at `-O2`/`-O0`, run, assert output, check dump files |
| **Standard** | < 30 min | Run relevant DejaGnu subset (`tree-ssa.exp`, `rtl.exp`, or `dg.exp=<key>`) |
| **Full** | Hours | Bootstrap, `make check-gcc`, aarch64 cross-target smoke test, open benchmarks |

---

## In-Tree vs Plugin Development

The workflow supports both paths:

**In-tree (default)**: Modify GCC source directly. Register in `passes.def`, add to `Makefile.in`. Bootstrap required for full verification. Most realistic for upstream contribution.

**Plugin**: Build as a shared library loaded at GCC startup. Register via `PLUGIN_PASS_MANAGER_SETUP`. No bootstrap needed — faster iteration. Less representative of final upstream mechanics.

Both approaches are documented. The agent asks the user which path to take at the start. Plugin-mode build instructions are included in the GCC documentation; this workflow's `build-gcc.sh` supports in-tree builds with `--bootstrap` for development.
