# Skills for GCC Workflow Agents

The GCC Workflow depends on three domain-specific skills. These are designed as standalone git repositories that can be installed as Claude Code skills, analogous to `KernelWiki` and `ncu-report-skill` in the Kernel Design Agents workflow.

## Skill Overview

| Skill | Purpose | Analogous to |
|---|---|---|
| `gcc-internals-skill` | GCC internals knowledge base: GIMPLE, RTL, IPA, pass manager, target hooks, coding conventions | KernelWiki |
| `gcc-analysis-skill` | Compilation profiling & analysis: `-ftime-report`, dump files, perf, pass interactions | ncu-report-skill |
| `creduce-skill` | Automated test case reduction: C-Reduce / CVise integration for bug triage | *(GCC-specific)* |

## Installation Layout

```
~/.claude/
  skills/
    gcc-internals-skill/
    gcc-analysis-skill/
    creduce-skill/
```

## Skill Skeleton Repositories

Create these three repositories and populate them as described below. The paths in `.gitmodules` should point to your actual hosted repositories.

---

## 1. gcc-internals-skill

**Repository:** `git@github.com:<your-org>/gcc-internals-skill.git`

This is the GCC analogue of KernelWiki — a structured knowledge base that agents consult during planning and implementation.

### Required Directory Structure

```
gcc-internals-skill/
├── CLAUDE.md                     # Skill entry point for Claude Code
├── README.md
├── gimple/
│   ├── index.md                  # GIMPLE IR overview
│   ├── ssa.md                    # Static Single Assignment form
│   ├── statements.md             # GIMPLE statement kinds
│   ├── control-flow.md           # CFG, basic blocks, edges
│   └── pass-walkthrough.md       # Walkthrough of tree-ssa-math-opts.cc
├── rtl/
│   ├── index.md                  # RTL IR overview
│   ├── insn-patterns.md          # RTL instruction patterns
│   ├── register-allocation.md    # RA, LRA, reload
│   └── pass-walkthrough.md       # Walkthrough of combine.cc
├── ipa/
│   ├── index.md                  # Inter-procedural analysis
│   ├── call-graph.md             # cgraph, call graph construction
│   └── inline.md                 # Inlining heuristics
├── pass-manager/
│   ├── index.md                  # Pass manager architecture
│   ├── pass-ordering.md          # passes.def and ordering rules
│   └── writing-a-pass.md         # Step-by-step guide to writing a new pass
├── target-hooks/
│   ├── index.md                  # Target hook system
│   ├── x86_64-costs.md           # x86_64 cost model
│   └── aarch64-costs.md          # aarch64 cost model
├── debugging/
│   ├── index.md                  # Debugging GCC
│   ├── dump-files.md             # -fdump-* flags
│   ├── debug-counters.md         # -fdbg-cnt
│   └── gdb-workflow.md           # Debugging cc1 with GDB
├── conventions/
│   ├── index.md                  # GCC coding conventions
│   ├── changelog.md              # Changelog format
│   └── patch-checklist.md        # Upstream patch requirements
├── testsuite/
│   ├── index.md                  # GCC testsuite (DejaGnu)
│   ├── dg-directives.md          # DejaGnu directives
│   └── writing-tests.md          # How to write test cases
└── references/
    ├── index.md                  # External references
    └── gccint-reading-guide.md   # What to read in gcc/doc/gccint.texi
```

### Sample `gimple/pass-walkthrough.md` (excerpt)

```markdown
# Walkthrough: tree-ssa-math-opts.cc

## Purpose
Performs arithmetic simplification on GIMPLE: reciprocals, sincos, pow expansion, etc.

## Key API Usage
- `gimple_stmt_iterator` — iteration over GIMPLE statements
- `is_gimple_call()` — detect builtin calls
- `gimple_call_fn()`, `gimple_call_arg()` — extract call arguments
- `update_stmt()`, `gsi_replace()` — modify IR

## Pass Registration (from passes.def)
```
NEXT_PASS (pass_cse_sincos);
NEXT_PASS (pass_optimize_bswap);
NEXT_PASS (pass_late_math_opts);
```

## Execution Flow
1. Gate: `optimize` flag enabled
2. Execute: walk BBs, match patterns, rewrite
3. Dump: `-fdump-tree-math` for debugging
```

---

## 2. gcc-analysis-skill

**Repository:** `git@github.com:<your-org>/gcc-analysis-skill.git`

This is the GCC analogue of `ncu-report-skill` — tools and workflows for profiling compilation and analyzing output.

### Required Directory Structure

```
gcc-analysis-skill/
├── CLAUDE.md                     # Skill entry point
├── README.md
├── ftime-report/
│   ├── index.md                  # Interpreting -ftime-report output
│   ├── key-metrics.md            # Which columns matter
│   └── example-reports/          # Annotated example reports
├── dump-files/
│   ├── index.md                  # GCC dump file analysis
│   ├── tree-dumps.md             # -fdump-tree-* interpretation
│   ├── rtl-dumps.md              # -fdump-rtl-* interpretation
│   └── diffing-dumps.md          # Comparing dump files between versions
├── perf-profiling/
│   ├── index.md                  # Profiling cc1 with perf
│   ├── flame-graphs.md           # Generating flame graphs
│   └── common-hotspots.md        # Common GCC hotspots
├── pass-interaction/
│   ├── index.md                  # Testing pass interactions
│   └── disable-passes.md         # -fdisable-* systematic testing
├── memory-profiling/
│   ├── index.md                  # Massif/callgrind on cc1
│   └── ggc-memory.md             # GCC's garbage-collected memory
└── benchmark-integration/
    ├── index.md                  # Integrating with benchmark suites
    ├── spec-cpu.md               # SPEC CPU workflow
    └── custom-benchmarks.md      # Custom benchmark harness
```

### Sample `ftime-report/key-metrics.md` (excerpt)

```markdown
# Key Metrics in -ftime-report

## Columns
- `phase name` — which pass or compiler phase
- `usertime` — CPU seconds (wall time × cores used)
- `sys time` — kernel time
- `wall time` — elapsed real time
- `mem (ggc)` — garbage-collected memory
- `overhead` — % of total compilation time

## What to Watch
- **Passes > 5% of total time**: candidates for optimization
- **Trend over optimizer iterations**: is Phase 2/3 reducing overhead?
- **GGC memory spikes**: indicates excessive IR allocation

## Quick Analysis Script
```bash
gcc -ftime-report -O2 test.c -o test 2>&1 | \
  awk '/TOTAL/ {print $2, $3}' | sort -rn | head -20
```
```

---

## 3. creduce-skill

**Repository:** `git@github.com:<your-org>/creduce-skill.git`

Dedicated to automated test case reduction — critical for GCC bug fixing.

### Required Directory Structure

```
creduce-skill/
├── CLAUDE.md                     # Skill entry point
├── README.md
├── creduce-workflow/
│   ├── index.md                  # End-to-end reduction workflow
│   ├── interestingness.md        # Writing interestingness tests
│   └── common-pitfalls.md        # Common reduction mistakes
├── cvise-workflow/
│   ├── index.md                  # CVise (successor to C-Reduce)
│   └── passes.md                 # CVise reduction passes
├── gcc-specific/
│   ├── index.md                  # GCC-specific reduction strategies
│   ├── ice-reduction.md          # Reducing Internal Compiler Errors
│   ├── miscompile-reduction.md   # Reducing miscompilation cases
│   └── timeout-reduction.md      # Reducing compiler timeout cases
└── templates/
    ├── interestingness.sh        # Template for GCC ICE interestingness
    ├── interestingness-miscompile.sh
    └── reduce.sh                 # One-shot reduction script
```

### Sample `templates/interestingness.sh` (excerpt)

```bash
#!/bin/bash
# Interestingness test: does GCC still ICE on this input?
# Usage: creduce ./interestingness.sh test.c

set -e
ulimit -t 30  # 30-second timeout per test

# Compile the reduced file
gcc -O2 -c test.c -o /dev/null 2>&1 | grep -q "internal compiler error"

# Exit 0 = interesting (still triggers ICE)
# Exit 1 = not interesting (no ICE)
```

---

## Setting Up as Git Submodules

Add these to your `.gitmodules` in the workflow repository:

```ini
[submodule "skills/gcc-internals-skill"]
    path = skills/gcc-internals-skill
    url = git@github.com:<your-org>/gcc-internals-skill.git

[submodule "skills/gcc-analysis-skill"]
    path = skills/gcc-analysis-skill
    url = git@github.com:<your-org>/gcc-analysis-skill.git

[submodule "skills/creduce-skill"]
    path = skills/creduce-skill
    url = git@github.com:<your-org>/creduce-skill.git
```

Installation:

```bash
# After cloning with --recurse-submodules
mkdir -p ~/.claude/skills
ln -sfn "$PWD/skills/gcc-internals-skill" ~/.claude/skills/gcc-internals-skill
ln -sfn "$PWD/skills/gcc-analysis-skill" ~/.claude/skills/gcc-analysis-skill
ln -sfn "$PWD/skills/creduce-skill" ~/.claude/skills/creduce-skill
```

---

## Implementation Plan

Since these skills do not yet exist as repositories, the recommended order is:

### Step 1: Start Without Skills (MVP)

Begin using the workflow with just the prompts. The agent will rely on:
- The GCC source tree itself as reference
- GCC internals manual (`gcc/doc/gccint.texi`)
- Web search for GCC development resources
- Direct execution of analysis commands (`-ftime-report`, `perf`, etc.)

### Step 2: Build gcc-internals-skill (Highest ROI)

This skill provides the most value because:
- GCC internals have a steep learning curve
- The knowledge is stable and well-documented
- It prevents the agent from "hallucinating" GCC APIs

Populate it by distilling:
- GCC internals manual sections
- The GCC wiki (https://gcc.gnu.org/wiki/)
- Blog posts and talks about GCC pass development
- Actual pass implementations as annotated examples

### Step 3: Build gcc-analysis-skill

This becomes important in Phase 2/3 when profiling and optimization begin. Populate it with:
- Annotated `-ftime-report` outputs from real compilations
- Common performance anti-patterns in passes
- Shell one-liners for quick analysis

### Step 4: Build creduce-skill

This is essential for bug fixing. Populate it with:
- C-Reduce / CVise invocation patterns
- GCC-specific interestingness test templates
- Examples of reduced vs. original test cases
