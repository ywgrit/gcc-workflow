# Skills for GCC Workflow Agents

Three domain-specific skills complement the prompt workflow. GCCWiki is partially populated in this repository; the other two are specifications for future standalone git repositories.

## Skill Overview

| Skill | Status | Purpose |
|---|---|---|
| GCCWiki | **Partially populated** | GCC internals knowledge: GIMPLE, RTL, pass manager, conventions |
| gcc-analysis-skill | Specification | Compilation profiling: `-ftime-report`, dump files, perf, pass interaction |
| creduce-skill | Specification | Test case reduction: C-Reduce / CVise for bug triage |

## Installation

```bash
mkdir -p ~/.claude/skills

# GCCWiki (included in this repo)
ln -sfn "$PWD/skills/GCCWiki" ~/.claude/skills/GCCWiki

# gcc-analysis-skill and creduce-skill (not yet published; create from specifications below)
# Clone commands will work once repositories are published:
# gcc-analysis-skill and creduce-skill are not yet published as standalone repos.
# Create them from the specifications below, then clone into ~/.claude/skills/.
```

---

## GCCWiki

Structured LLM-native knowledge base following the KernelWiki + Karpathy LLM-wiki pattern.

```
GCCWiki/
├── SKILL.md                  # Claude Code skill entry point
├── CLAUDE.md                 # Schema, conventions, 3-layer architecture
├── index.md                  # Curated top-level navigation
├── data/
│   └── tags.yaml             # Controlled vocabulary
├── wiki/
│   ├── techniques/           # 10 implementation techniques
│   │   ├── gsi-iteration.md
│   │   ├── ssa-update.md
│   │   ├── dump-output.md
│   │   ├── debug-counter.md
│   │   ├── pass-gating.md
│   │   ├── match-pd.md
│   │   ├── value-range.md
│   │   ├── dom-walk.md
│   │   ├── fold-const.md
│   │   └── scev.md
│   ├── passes/               # 5 pass reference pages
│   │   ├── ccp.md
│   │   ├── vrp.md
│   │   ├── forwprop.md
│   │   ├── dom.md
│   │   └── combine.md
│   ├── patterns/             # 5 problem → solution patterns
│   │   ├── ice-diagnosis.md
│   │   ├── wrong-code-narrowing.md
│   │   ├── pass-bisection.md
│   │   ├── regression-isolation.md
│   │   └── compile-time-regression.md
│   ├── conventions/          # 5 GCC conventions
│   │   ├── coding-style.md
│   │   ├── changelog.md
│   │   ├── test-naming.md
│   │   ├── patch-format.md
│   │   └── review-checklist.md
│   └── components/           # 5 key subsystems
│       ├── passes.md
│       ├── gimple.md
│       ├── ssa.md
│       ├── cfg.md
│       └── value-range.md
├── queries/                  # 4 cross-referenced indices
│   ├── by-problem.md
│   ├── by-technique.md
│   ├── by-ir-level.md
│   └── by-pass-type.md
└── references/               # Agent reference material
    ├── primer.md
    ├── schema.md
    └── examples.md
```

Every page has YAML frontmatter with typed IDs, controlled vocabulary tags, confidence levels, and cross-references. The knowledge base follows a three-layer architecture: sources → wiki synthesis → query indices.

---

## gcc-analysis-skill (Specification)

### Directory Layout

```
gcc-analysis-skill/
├── CLAUDE.md
├── ftime-report/
│   └── key-metrics.md            # Which columns matter, quick analysis one-liners
├── dump-files/
│   ├── tree-dumps.md             # -fdump-tree-* interpretation
│   └── diffing-dumps.md          # Comparing dumps between versions
├── perf-profiling/
│   └── flame-graphs.md           # Profiling cc1 with perf
├── pass-interaction/
│   └── disable-passes.md         # -fdisable-* systematic testing matrix
└── benchmark-integration/
    └── open-benchmarks.md        # CoreMark, Embench, PolyBench workflows
```

### Sample Entry: key-metrics.md

```markdown
# Key Metrics in -ftime-report

## Quick Analysis
gcc -ftime-report -O2 test.c -o test 2>&1 | \
  awk '/TOTAL/ {print $2, $3}' | sort -rn | head -20

## Columns
- `phase name` — which pass or compiler phase
- `usertime` — CPU seconds
- `wall time` — elapsed real time
- `mem (ggc)` — garbage-collected memory in kB
- `overhead` — % of total compilation time

## What to Watch
- Passes > 5% of total time: optimization candidates
- GGC memory spikes: excessive IR allocation
- Trend across commits: is Phase 2/3 reducing overhead?
```

---

## creduce-skill (Specification)

### Directory Layout

```
creduce-skill/
├── CLAUDE.md
├── creduce-workflow/
│   └── interestingness.md        # Writing interestingness tests for GCC
├── cvise-workflow/
│   └── passes.md                 # CVise reduction passes
├── gcc-specific/
│   ├── ice-reduction.md          # Reducing Internal Compiler Errors
│   ├── miscompile-reduction.md   # Reducing miscompilation cases
│   └── timeout-reduction.md      # Reducing compiler timeout cases
└── templates/
    ├── interestingness-ice.sh    # Template for ICE
    └── interestingness-miscompile.sh  # Template for wrong-code
```

### Sample Entry: interestingness-ice.sh

```bash
#!/bin/bash
# Does GCC still ICE on this input?
# Usage: creduce ./interestingness.sh test.c
set -e; ulimit -t 30
gcc -O2 -c test.c -o /dev/null 2>&1 | grep -q "internal compiler error"
# Exit 0 = interesting (still ICE), Exit 1 = not interesting
```
