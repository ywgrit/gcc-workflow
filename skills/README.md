# Skills for GCC Workflow Agents

Three domain-specific skills support the draft-first GCC workflow.

## Skill Overview

| Skill | Status | Purpose |
|-------|--------|---------|
| gccwiki | **Active** (93 files) | GCC internals: GIMPLE, RTL, IPA, pass manager, internal APIs, conventions |
| gcc-skill | **Active** | Compilation profiling, pass insertion, dump comparison, perf |
| creduce-skill | **Active** | Test case reduction: C-Reduce / CVise workflows |

## Installation

```bash
ln -sfn "$PWD/gccwiki" ~/.codex-config/agents/skills/gccwiki
ln -sfn "$PWD/gcc-skill" ~/.codex-config/agents/skills/gcc-skill
ln -sfn "$PWD/creduce-skill" ~/.codex-config/agents/skills/creduce-skill
~/.codex-config/scripts/bootstrap.sh

# GCCWiki Python dependencies
pip install pyyaml
```

## GCCWiki

Structured LLM-native knowledge base following the KernelWiki + Karpathy LLM-wiki pattern. Three-layer architecture:

| Layer | Directory | Contents |
|-------|-----------|----------|
| Sources | `sources/` | 13 digested gccint manual references |
| Wiki | `wiki/` | 61 cross-referenced knowledge pages |
| Queries | `queries/` | 4 auto-generated indices |

**Wiki contents**: 20 passes, 10 techniques, 5 patterns, 6 conventions, 16 components, 3 migration guides.

**Query tools**: `scripts/query.py`, `scripts/get_page.py`, `scripts/grep_wiki.py`, `scripts/validate.py`, `scripts/generate-indices.py`.

See `gccwiki/README.md` for full documentation.

---

## gcc-skill

Compilation performance analysis for GCC pass development. Follows the ncu-report-skill pattern: structured workflow + diagnosis playbook + helper scripts.

```
gcc-skill/
├── SKILL.md                       ← Structured workflow (Profile → Diagnose → Plan)
├── reference/
│   ├── ftime-report.md            ← -ftime-report interpretation
│   ├── dump-analysis.md           ← Tree/RTL dump analysis
│   ├── perf-profiling.md          ← Profiling cc1 with perf
│   ├── diagnosis-playbook.md      ← Signal → cause → fix playbook
│   ├── pass-insertion.md          ← Anchor-pass GIMPLE matching
│   └── pass-interaction.md        ← Pass interaction testing
└── helpers/
    ├── extract_pass_times.py       ← Sort pass times from -ftime-report
    ├── compare_ftime.py            ← Compare two -ftime-report outputs
    ├── compare_gimple_dumps.py     ← Compare normalized GIMPLE dumps
    └── find_first_divergence.sh    ← Find first pass where dumps diverge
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
