# Prompt Release Notes

Prompts are organized by task type. They are **templates** — starting points that the user customizes for their specific task.

```text
prompts/
  gcc-pass-dev/
    main.md       # Implement a correct GCC pass
    optimize.md   # Optional: reduce compile-time overhead
  gcc-bug-fix/
    triage.md     # Reproduce, classify, identify root cause (no code changes)
    fix.md        # Develop and verify the fix
    upstream.md   # Regression testing, test case integration, upstream patch prep
```

## Prompt Philosophy

Each prompt contains an **example seed** (a concrete but fictional task) that demonstrates the structure and level of detail needed. The user replaces the seed with their actual task while keeping the workflow structure.

### What the user MUST replace:

| Section | Example seed | Replace with |
|---------|-------------|-------------|
| Pass name | `tree-canon` | Your pass name |
| Transformation rules | `x * 2` → `x + x` | Your actual GIMPLE patterns |
| Test programs | `test-mul2-1.c` etc. | Your test cases |
| Bug report details | Example VRP wrong-code | Your actual bug |

Note: **Pass insertion position is NOT specified by the user.** The Agent determines it using the anchor-pass GIMPLE matching methodology (`gcc-analysis-skill: reference/06-pass-insertion.md`).

### What the user SHOULD NOT change:

- Tiered verification strategy (Quick → Standard → Full)
- `docs/draft.md` structure template
- GCCWiki usage requirements
- Record-keeping requirements (`benchmark.csv`, `patch-log.jsonl`)

- Tiered verification strategy (Quick → Standard → Full)
- `docs/draft.md` structure template
- GCCWiki usage requirements
- Humanize command flow (`/humanize:gen-plan` → `/humanize:start-rlcr-loop`)
- Record-keeping requirements (`benchmark.csv`, `patch-log.jsonl`)

## How Prompts Are Used

Prompts are NOT pasted by the user. The Agent reads them directly:

1. User starts a Codex session in the GCC workspace and says: "I want to develop a pass that folds x*2 to x+x"
2. Agent reads `~/gcc-workflow-agents/prompts/gcc-pass-dev/main.md` to get the task structure
3. Agent combines the prompt structure with the user's specific requirements
4. Agent researches → writes draft → implements → verifies → records

The user does NOT need to edit prompt files or copy-paste anything. The prompts provide the structural template; the user provides the task-specific content conversationally.

## Humanize Integration (User-Facing)

Humanize is an optional orchestration layer:

- `/humanize:gen-plan` — convert `docs/draft.md` into detailed plan
- `/humanize:start-rlcr-loop` — start implementation + Codex review loop

User may invoke these to add structure, but the Agent does NOT invoke them.

## Pass Development: Why Only One Main Prompt

GPU kernel optimization (KDA's domain) benefits from three phases because performance is the primary goal — you iterate from correct → fast → specialized.

GCC pass development is different: **correctness is the primary and usually only goal**. A compiler pass that is correct but not maximally fast is still a valid pass. A pass that is fast but incorrect is a bug.

- `main.md` covers the full pass development workflow with tiered verification.
- `optimize.md` is only used when compile-time overhead is measurable (>5%) and the user wants to reduce it. It is not part of the default workflow.

## Bug Fixing: Why Triage and Fix Are Separate

Bug fixing has two distinct phases with different mindsets and tools:

- **Triage (triage.md)** — Detective work. Reproduce, classify, identify the failing pass with `-fdisable-*`, create a minimal reproducer, analyze the root cause with GDB and dump files. Uses `creduce-skill` and GCCWiki patterns. No code changes.
- **Fix (fix.md)** — Engineering work. Implement the fix based on the root cause analysis, verify correctness, ensure no regressions. Uses GCCWiki techniques and conventions. Code changes are made here.

Separating them provides a clear handoff point — the diagnosis report (`docs/triage.md`) is the input to the fix phase. This also allows a human to review the root cause before committing to a fix direction.

## Iterative Prompt Refinement

Between rounds, the user can add stronger requirements to the prompt:
- More test programs, larger benchmarks
- Additional target architectures
- Stricter compile-time budgets (for optimize.md)
- Known-risky implementation directions to avoid

Human guidance should be written directly into the prompt before pasting it.

## Shared Requirements

- The pass or fix must compile GCC without regressions.
- Patches must follow GCC coding conventions.
- Record all candidates in `patch-log.jsonl` with parent links.
- Use GCCWiki for GCC internals research.
- Use gcc-analysis-skill for profiling analysis (when applicable).
- Use creduce-skill for bug test case reduction (when applicable).
- Do NOT submit patches unattended to gcc-patches or Bugzilla.
