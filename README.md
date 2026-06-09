# GCC Workflow Agents

Inspired by [Kernel Design Agents](https://github.com/mit-han-lab/kernel-design-agents), this repository provides a prompt-driven agent workflow for **GCC pass development** and **GCC bug fixing**. The workflow follows the same three-phase optimization pattern: research & correctness → profiling & iteration → hardening & upstream preparation.

## Key Idea

Just as Kernel Design Agents uses Claude Code + Humanize + domain skills to automate GPU kernel optimization, this workflow automates GCC toolchain development:

| Kernel Design Agents | GCC Workflow Agents |
|---|---|
| GPU kernel | GCC pass / bug fix patch |
| B200 hardware | GCC internals (GIMPLE, RTL, passes) |
| flashinfer-bench | GCC testsuite + custom benchmarks |
| NCU profiling | `-ftime-report`, perf, callgrind |
| KernelWiki | GCC internals knowledge base |
| ncu-report-skill | gcc-analysis-skill, creduce-skill |

## Directory Layout

```text
gcc-workflow/
├── README.md                    # This document
├── CLAUDE.md                    # Agent instructions
├── prompts/
│   ├── README.md                # Prompt usage guide
│   ├── gcc-pass-dev/            # GCC pass development prompts
│   │   ├── phase1.md            #   Research & first correct pass
│   │   ├── phase2.md            #   Profile, optimize, iterate
│   │   └── phase3.md            #   Target specialization & hardening
│   └── gcc-bug-fix/             # GCC bug fixing prompts
│       ├── phase1.md            #   Reproduce, triage, bisect
│       ├── phase2.md            #   Root cause analysis & fix
│       └── phase3.md            #   Regression testing & upstream
├── scripts/
│   ├── build-gcc.sh             # Build GCC from source
│   ├── verify-pass.sh           # Verify a GCC pass
│   └── verify-bug-fix.sh        # Verify a bug fix patch
├── skills/
│   └── README.md                # Required skills and knowledge bases
└── docs/
    └── workflow-design.md       # Detailed workflow design rationale
```

## Quick Start

### Prerequisites

- A Linux machine with sufficient RAM/disk (GCC bootstrap needs ~20GB)
- GCC build dependencies (`build-essential`, `flex`, `bison`, `gmp`, `mpfr`, `mpc`, etc.)
- Claude Code with [Humanize](https://github.com/PolyArch/humanize) installed

### 1. Build GCC once

```bash
./gcc-workflow/scripts/build-gcc.sh --bootstrap
```

This clones GCC trunk, configures with development options, and does a bootstrap build.

### 2. Pick a task

Choose one of the prompt sets:
- `prompts/gcc-pass-dev/` — develop a new GCC optimization/analysis pass
- `prompts/gcc-bug-fix/` — triage and fix a GCC bug

### 3. Start the agent

```bash
cd /path/to/gcc-source
# Paste the Phase 1 prompt into a Claude Code session
```

### 4. Follow the workflow

Each phase follows the same interaction pattern:

1. Agent investigates the GCC source tree, documentation, and test infrastructure
2. Agent writes an implementation plan to `docs/draft.md`
3. Run `/humanize:gen-plan` to convert the draft into a detailed plan
4. Run `/humanize:start-rlcr-loop` to start the implementation and review loop
5. Record results in the workspace: `benchmark.csv`, `patch-log.jsonl`, profiling artifacts

## Requirements for Each Task Type

### GCC Pass Development
- Correctness: pass the GCC testsuite subset for the new pass
- Compile-time overhead: measured via `-ftime-report`
- Generated code quality: measured via benchmark execution time
- Target coverage: x86_64, aarch64 minimum

### GCC Bug Fix
- Correctness: fix the reported failure, no regressions
- Test case: produce a minimal reproducer suitable for the testsuite
- Documentation: changelog entry in GCC format
- Upstream readiness: patch applies to trunk, passes review checklist

## Record Keeping

Every workspace maintains:
- `benchmark.csv` — compile-time and runtime performance per commit
- `patch-log.jsonl` — every patch candidate with parent links (DAG)
- `profile/` — profiling traces (`-ftime-report`, perf, valgrind, etc.)
- `docs/draft.md` — current implementation plan draft
- `docs/plan.md` — generated detailed plan (after `/humanize:gen-plan`)
