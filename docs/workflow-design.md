# GCC Workflow Agents — Design Document

## Overview

GCC Workflow Agents is a prompt-driven AI agent workflow for GCC pass development and bug fixing, inspired by the Kernel Design Agents (KDA) three-phase methodology proven in MLSys 2026 FlashInfer NVIDIA track.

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
| Phase 1→2→3 prompts | Phase 1→2→3 prompts |
| `/humanize:gen-plan` + `/humanize:start-rlcr-loop` | Same |
| Fresh workspace from starter-kit | Fresh GCC source checkout per task |

---

## Three-Phase Semantics

### GCC Pass Development

#### Phase 1 — Research & Correctness

The agent researches existing GCC passes, understands the IR level (GIMPLE/RTL/IPA), and produces a first correct implementation. The pass must:
- Bootstrap GCC
- Pass `make check-gcc` with zero regressions
- Correctly apply the target transformation on micro-tests
- Integrate cleanly into the pass pipeline

#### Phase 2 — Compile-Time & Code-Quality Optimization

Bifurcated optimization: the agent profiles **compile-time overhead** (`-ftime-report`, `perf` on cc1) and **generated-code quality** (benchmark runtime) as separate dimensions. Each optimization direction gets at most 5 iterations. Domain-specific directions include pattern coverage, early-exit heuristics, pass interaction testing, SCEV integration, and target cost model sensitivity.

#### Phase 3 — Specialization & Upstream

Four objectives:
- **Program-category specialization**: analyze workloads by loop depth and operation mix
- **Pass interaction testing**: systematic `-fdisable-*` matrix
- **Target sensitivity**: x86_64 `lea` cost, aarch64 addressing, `-Os` vs `-O3`
- **Upstream patch preparation**: changelog, testsuite integration, documentation

### GCC Bug Fixing

#### Phase 1 — Reproduction & Triage

Reproduce the bug, identify the triggering pass via `-fdisable-*`, create a minimal reproducer (manually or via C-Reduce/CVise), validate the test oracle (confirm it's a compiler bug, not UB), and optionally bisect.

#### Phase 2 — Root Cause & Fix

Analyze via GDB, dump file comparison (`-fdump-tree-all`, `-fdump-rtl-all`), source inspection. Develop a fix and verify on the minimal test case.

#### Phase 3 — Regression Testing & Upstream

Full testsuite run, cross-target validation, test case integration into `gcc/testsuite/`, upstream patch formatting (dry-run only — no unattended submission).

---

## Skill Design

Three skills follow the KDA pattern: standalone git repos with structured knowledge directories, symlinked to `~/.claude/skills/`.

### GCCWiki

GCC internals knowledge base. Included partially in `skills/GCCWiki/` with 4 concrete entries:

| Entry | File | Content |
|---|---|---|
| GIMPLE pass walkthrough | `gimple/pass-walkthrough.md` | Annotated walkthrough of `tree-ssa-math-opts.cc` |
| Pass registration guide | `pass-manager/writing-a-pass.md` | Step-by-step: create, register, build, dump, test |
| Coding conventions | `conventions/coding-rules.md` | Formatting, naming, changelog, test patterns |
| RTL pattern example | `rtl/pattern-example.md` | RTL codes, defining an RTL pass, dump flags |

### gcc-analysis-skill (Specification)

Knowledge base for GCC compilation analysis:
- `ftime-report/` — interpreting `-ftime-report` output, key metrics
- `dump-files/` — tree/rtl dump analysis, diffing between versions
- `perf-profiling/` — profiling cc1 with perf, flame graphs
- `pass-interaction/` — systematic `-fdisable-*` testing
- `benchmark-integration/` — CoreMark, Embench, PolyBench workflows

### creduce-skill (Specification)

Knowledge base for test case reduction:
- `creduce-workflow/` — end-to-end reduction, interestingness scripts
- `cvise-workflow/` — CVise passes and configuration
- `gcc-specific/` — ICE, miscompile, and timeout reduction strategies
- `templates/` — ready-to-use interestingness script templates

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

- Between Phase 2 rounds: higher target speedup, stricter compile-time budgets
- Between Phase 3 rounds: additional program categories, more target architectures
- Human guidance in prompts: "exploit TMA-like features", "avoid this direction", "focus on these workloads"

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

Both approaches are documented. The agent asks the user which path to take at the start of Phase 1. Plugin-mode build instructions are included in the GCC documentation; this workflow's `build-gcc.sh` supports in-tree builds with `--bootstrap` for development.
