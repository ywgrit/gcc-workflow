# Skills for GCC Workflow Agents

Three domain-specific skills complement the prompt workflow.

## Skill Overview

| Skill | Status | Purpose |
|-------|--------|---------|
| GCCWiki | **Complete** (89 files) | GCC internals: GIMPLE, RTL, IPA, pass manager, internal APIs, conventions |
| gcc-analysis-skill | **Minimal** | Compilation profiling: `-ftime-report`, dump files, perf |
| creduce-skill | **Minimal** | Test case reduction: C-Reduce / CVise workflows |

## Installation

```bash
mkdir -p ~/.claude/skills

ln -sfn "$PWD/GCCWiki" ~/.claude/skills/GCCWiki
ln -sfn "$PWD/gcc-analysis-skill" ~/.claude/skills/gcc-analysis-skill
ln -sfn "$PWD/creduce-skill" ~/.claude/skills/creduce-skill

# GCCWiki Python dependencies
pip install pyyaml
```

## GCCWiki

Structured LLM-native knowledge base following the KernelWiki + Karpathy LLM-wiki pattern. Three-layer architecture:

| Layer | Directory | Contents |
|-------|-----------|----------|
| Sources | `sources/` | 13 digested gccint manual references |
| Wiki | `wiki/` | 60 cross-referenced knowledge pages |
| Queries | `queries/` | 4 auto-generated indices |

**Wiki contents**: 20 passes, 10 techniques, 5 patterns, 5 conventions, 16 components, 3 migration guides.

**Query tools**: `scripts/query.py`, `scripts/get_page.py`, `scripts/grep_wiki.py`, `scripts/validate.py`, `scripts/generate-indices.py`.

See `GCCWiki/README.md` for full documentation.

---

## gcc-analysis-skill

Compilation performance analysis for GCC pass development.

```
gcc-analysis-skill/
├── SKILL.md
├── ftime-report/
│   └── key-metrics.md       ← Interpreting -ftime-report output
├── dump-files/
│   ├── tree-dumps.md        ← -fdump-tree-* interpretation
│   └── diffing-dumps.md     ← Comparing dumps between versions
└── perf-profiling/
    └── profiling-cc1.md     ← Profiling cc1 with perf
```

---

## creduce-skill

Automated test case reduction for GCC bug fixing.

```
creduce-skill/
├── SKILL.md
├── templates/
│   ├── interestingness-ice.sh        ← ICE reproduction template
│   └── interestingness-wrong-code.sh ← Wrong-code detection template
└── gcc-specific/
    └── reduction-strategies.md       ← GCC-specific CVise strategies
```
