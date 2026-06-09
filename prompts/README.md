# Prompt Release Notes

Prompts are organized by task type and phase:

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

Each phase follows the same interaction pattern:

1. Start from a fresh GCC source checkout (`https://gcc.gnu.org/git/gcc.git`).
2. Paste the phase prompt into the Claude Code session.
3. Ask the agent to investigate the GCC source, existing passes or related bugs, documentation, test infrastructure, GCCWiki, and public resources.
4. Require the agent to write its plan draft to `docs/draft.md`.
5. Run `/humanize:gen-plan` to convert `docs/draft.md` into a detailed implementation plan.
6. (Optional) Run `/humanize:refine-plan` to refine after human annotation.
7. Run `/humanize:start-rlcr-loop` to start the implementation and Codex review loop.
8. Record compile-time measurements, patch candidates, and test results.

## Iterative Prompt Refinement

Prompts are starting points, not fixed scripts. Users can progressively add stronger requirements between rounds:

- Phase 2: higher target speedup, stricter compile-time budgets
- Phase 3: additional program categories, more target architectures, stricter promotion rules

Human guidance should be written directly into the prompt:

- Which GCC IR level is appropriate (GIMPLE vs RTL)
- Which existing passes to study as patterns
- Known interactions or ordering constraints
- Which benchmarks best represent the target workload
- Known-risky implementation directions
- Target-specific concerns (x86_64 `lea` cost, aarch64 addressing, `-Os`)

## Phase Semantics

### GCC Pass Development

- **Phase 1**: Research & correctness. Produce a pass that bootstraps GCC and passes the testsuite.
- **Phase 2**: Compile-time and code-quality optimization. Bifurcated: profile the pass for compile-time overhead AND benchmark the generated code.
- **Phase 3**: Program-category specialization, pass interaction testing, target sensitivity, and upstream patch preparation.

### GCC Bug Fix

- **Phase 1**: Reproduce, reduce, triage. Identify the failing pass. Do NOT fix.
- **Phase 2**: Root cause analysis via GDB + dump diffing. Develop and verify a fix.
- **Phase 3**: Full regression testing, cross-target validation, test case integration, upstream patch (dry-run).

## Shared Requirements

- The pass or fix must compile GCC without regressions.
- Patches must follow GCC coding conventions.
- Record all candidates in `patch-log.jsonl` with parent links.
- Use GCCWiki for GCC internals research.
- Use gcc-analysis-skill for profiling analysis.
- Use creduce-skill for bug test case reduction.
- Do NOT submit patches unattended to gcc-patches or Bugzilla.
