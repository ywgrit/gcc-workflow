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

Compilation performance analysis for GCC pass development. Follows the ncu-report-skill pattern: structured workflow + diagnosis playbook + helper scripts.

```
gcc-analysis-skill/
├── SKILL.md                       ← Structured workflow (Profile → Diagnose → Plan)
├── reference/
│   ├── 01-ftime-report.md         ← -ftime-report interpretation
│   ├── 02-dump-files.md           ← Tree/rtl dump analysis
│   ├── 03-perf-profiling.md       ← Profiling cc1 with perf
│   ├── 04-diagnosis-playbook.md   ← ★ Signal → cause → fix playbook (7 patterns)
│   └── 05-pass-interaction.md     ← Pass interaction testing
└── helpers/
    ├── extract_pass_times.py       ← Sort pass times from -ftime-report
    ├── compare_ftime.py            ← Compare two -ftime-report outputs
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
