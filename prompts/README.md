# Prompt Release Notes

This directory stores the released prompts for reproducing the agent workflow.

Prompts are organized by task type and by phase:

```text
prompts/
  gcc-pass-dev/
    phase1.md   # Research & first correct pass
    phase2.md   # Profile, optimize compile-time & code quality
    phase3.md   # Program-category specialization & upstream hardening
  gcc-bug-fix/
    phase1.md   # Reproduce, triage, bisect
    phase2.md   # Root cause analysis & fix development
    phase3.md   # Regression testing & upstream preparation
```

## Common Workflow

Each phase follows the same high-level interaction pattern:

1. Start from a GCC source tree (clone from `https://gcc.gnu.org/git/gcc.git` or use the path from `scripts/build-gcc.sh`).
2. Paste the phase prompt from this directory into the agent session.
3. Ask the agent to investigate the GCC source, existing passes or related bugs, documentation, test infrastructure, and public resources.
4. Require the agent to write its plan draft to `docs/draft.md`.
5. Run `/humanize:gen-plan` to convert `docs/draft.md` into a detailed implementation plan.
6. (Optional) Run `/humanize:refine-plan` to refine the plan after human annotation.
7. Run `/humanize:start-rlcr-loop` to start the implementation and Codex review loop.
8. Record compile-time measurements (for passes), patch candidates (for both), and test results inside the active experiment workspace.

Because LLM responses, search order, profiling noise, and implementation choices are not deterministic, this prompt release cannot guarantee that a future run will reproduce the exact same patches or optimization path. The goal of this release is to document the workflow. In our experience, this workflow is sufficient to produce correct passes and bug fixes with good compile-time and code-quality characteristics, even when the exact generated code differs from a prior run.

## Iterative Prompt Refinement

The prompts in this directory are starting points, not fixed scripts. Future users can progressively add stronger requirements as the work matures. In particular, we encourage users to run multiple rounds of Phase 2 and Phase 3 for any pass or bug fix. Between rounds, the user can re-invoke the relevant phase prompt with a gradually higher target bar: lower compile-time overhead, wider pattern coverage, stricter regression-testing requirements, or additional target architectures.

Human guidance is useful and should be written directly into the prompt when available. Examples include:

- Which GCC IR level is appropriate for the pass (GIMPLE vs RTL vs IPA).
- Which existing passes to study as reference patterns.
- Known interactions or ordering constraints with other passes.
- Which benchmarks best represent the target workload (SPEC CPU, CoreMark, custom).
- Known-risky implementation directions or GCC API pitfalls.
- Target-specific concerns (x86_64 `lea` cost model, aarch64 addressing modes, `-Os` size constraints).

These extra constraints and hints can be given when invoking `/humanize:gen-plan` from the CLI or Claude Code session. The key is to make the human intent explicit before the detailed plan is generated.

## Language Constraints

All prompts target GCC pass development and bug fixing in C++. The implementation language is C++ (GCC's implementation language). Follow GCC coding conventions strictly.

## Shared Requirements

All task prompts should preserve these requirements unless a specific phase overrides:

- The pass or fix must compile GCC cleanly (bootstrap build).
- The pass or fix must not introduce testsuite regressions (`make check-gcc`).
- Patches must follow the GCC coding conventions (`gcc/codingconventions.html`).
- Use `git format-patch` style commits with proper changelog entries.
- Record all candidates in `patch-log.jsonl` with parent links.
- Use gcc-internals-skill for research on GCC internals (GIMPLE, RTL, IPA, pass manager, target hooks, coding conventions).
- Use gcc-analysis-skill when interpreting `-ftime-report` output, profiling cc1, or analyzing dump files. For GCC bug fixing, also use creduce-skill for test case reduction.
- Keep final submission patches separate from fresh agent workspaces.

## Phase Semantics

### GCC Pass Development

Phase 1 focuses on research and producing a correct pass that bootstraps GCC and passes the testsuite.

Phase 2 focuses on profiling-guided compile-time and code-quality optimization. Users may repeat Phase 2 multiple times with progressively higher targets for compile-time overhead reduction and benchmark speedup.

Phase 3 focuses on program-category analysis and specializing the pass for different types of input programs (straight-line code, simple loops, deeply nested loops, integer-heavy, fp-heavy). Users may also repeat Phase 3 after each successful optimization round, again raising the target bar or adding target architectures.

### GCC Bug Fix

Phase 1 focuses on reproduction, reduction, and triage — understanding what triggers the bug and producing a minimal test case. Do not attempt to fix the bug in this phase.

Phase 2 focuses on root cause analysis and fix development. Produce a correct fix on the minimal test case with no obvious regressions.

Phase 3 focuses on comprehensive regression testing, cross-target validation, test case integration, and upstream patch preparation.
