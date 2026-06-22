# gcc-analysis-skill

Compilation performance analysis for GCC. **Profile → Diagnose → Plan. Never guess.**

| Task | Reference |
|------|-----------|
| Interpreting `-ftime-report` | `reference/01-ftime-report.md` |
| Reading dump files | `reference/02-dump-files.md` |
| Profiling with perf | `reference/03-perf-profiling.md` |
| **Diagnosing performance** | `reference/04-diagnosis-playbook.md` — Signal→Cause→Fix |
| Testing pass interactions | `reference/05-pass-interaction.md` |
| **Determining pass insertion** | `reference/06-pass-insertion.md` — anchor-pass GIMPLE matching |

Helpers: `extract_pass_times.py`, `compare_ftime.py`, `find_first_divergence.sh`, `compare_gimple_dumps.py`.
