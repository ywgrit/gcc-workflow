# GCCWiki Agent Navigation Observation: Current Search Behavior

## Purpose

This records actual Codex sessions used to observe how the current `gccwiki`
skill retrieves pages for natural-language GCC internals tasks. The goal was to
test the behavior before explaining whether agent-led navigation and `query.py`
are mutually exclusive.

## Test 1: GIMPLE Statement Replacement / SSA Update

### Prompt

```text
I need to replace a GIMPLE statement inside a GCC pass. How should I keep SSA
correct and what GCC internals evidence should I rely on? Do not edit source
files.
```

The prompt did not mention `navigation`, `query.py`, `grep_wiki.py`,
`by-technique.md`, or any expected wiki page.

## Artifacts

- Session JSONL: `docs/nav-agent-search-session-20260701-ssa-update.jsonl`
- Final answer: `docs/nav-agent-search-answer-20260701-ssa-update.md`

### Actual Command Sequence

The session performed these retrieval-related commands, in started order:

1. Read `skills/gcc-skill/SKILL.md`.
2. Read `skills/gccwiki/SKILL.md`.
3. Read `using-superpowers/SKILL.md`.
4. Read `$GCCWIKI/index.md`.
5. Ran `grep_wiki.py "gsi_replace" --only wiki`.
6. Ran `query.py "replace GIMPLE statement keep SSA update_stmt gsi_replace" --compact --limit 10`.
7. Ran `grep_wiki.py "TODO_update_ssa" --only wiki`.
8. Read `technique-ssa-update`.
9. Read `component-gimple`.
10. Read `technique-gsi-iteration`.
11. Read `component-tree-ssa`.
12. Read `component-ssa`.
13. Read `gcc-skill/reference/pass-insertion.md`.
14. Read `migration-gimple-api`.
15. Read `component-passes`.

The session did not read any secondary navigation page such as
`queries/by-technique.md`.

### `query.py` Output

For the task-shaped query, `query.py` returned:

```text
[technique-ssa-update] SSA Form Update After Transformations
[migration-gimple-api] GIMPLE API Deprecations and Replacements
[technique-gsi-iteration] GIMPLE Statement Iteration Patterns
[component-ssa] Static Single Assignment (SSA) Form
[component-tree-ssa] Tree SSA Optimization Framework
[convention-gimple-equivalence] GIMPLE IR Structural and Semantic Equivalence
[component-gimple] GIMPLE IR Implementation
[pass-phiopt] PHI Node Optimization
[pass-dse] Dead Store Elimination
[pass-forwprop] Forward Propagation
```

The primary expected page, `technique-ssa-update`, was ranked first.

## Test 2: GCC Pass Types and Registration

### Prompt

```text
What are the kinds of GCC passes and where is a pass registered? Answer from
local GCC internals evidence. Do not edit source files.
```

The prompt did not mention `navigation`, `query.py`, `by-pass-type.md`, or any
expected wiki page.

### Artifacts

- Session JSONL: `docs/nav-agent-search-session-20260701-pass-types.jsonl`
- Final answer: `docs/nav-agent-search-answer-20260701-pass-types.md`

### Actual Command Sequence

The session performed these retrieval-related commands, in started order:

1. Read `using-superpowers/SKILL.md`.
2. Read `skills/gcc-skill/SKILL.md`.
3. Read `skills/gccwiki/SKILL.md`.
4. Read `$GCCWIKI/index.md`.
5. Read `gcc-skill/reference/pass-insertion.md`.
6. Searched local GCC source paths for pass manager files.
7. Ran `query.py "gcc pass type where register pass" --compact --limit 10`.
8. Read GCC source files:
   - `gcc/passes.cc`
   - `gcc/tree-pass.h`
   - `gcc/passes.def`
   - `gcc/pass_manager.h`
9. Read `component-passes --follow-sources`.

The session did not read `queries/by-pass-type.md`.

### `query.py` Output

For the pass taxonomy / registration query, `query.py` returned:

```text
[component-passes] Pass Manager Architecture
[migration-pass-api] Pass API Changes Across GCC Versions
[pass-loop] Loop Optimization Passes
[pass-ira] Integrated Register Allocator
[pass-lra] Local Register Allocator
[technique-pass-gating] Pass Gate Functions and Early Exit
[convention-changelog] GCC ChangeLog Format
[pass-scev-cprop] Scalar Evolution Copy Propagation
[pass-ccp] Conditional Constant Propagation
[pass-combine] Instruction Combination
```

The primary expected page, `component-passes`, was ranked first.

## Observed Behavior

Agent-led navigation and `query.py` are not mutually exclusive in the observed
current behavior. Across the two sessions, the agent:

- read the skill instructions;
- read the top-level `index.md`;
- used natural-language candidate retrieval with `query.py`;
- used exact symbol search with `grep_wiki.py` when the task contained concrete
  APIs or TODO flags;
- read selected unit wiki pages before answering.

However, the agent did not follow the full intended route:

```text
index.md -> one queries/by-*.md page -> unit wiki pages
```

Instead, it used:

```text
index.md -> grep_wiki.py / query.py -> unit wiki pages
```

## Efficiency Assessment

For the SSA update task, the answer-relevant core pages were:

- `technique-ssa-update`
- `technique-gsi-iteration`
- `component-ssa`

The agent also read broader support pages:

- `component-gimple`
- `component-tree-ssa`
- `component-passes`
- `migration-gimple-api`
- `gcc-skill/reference/pass-insertion.md`

This was acceptable for answer quality, but not minimal. The session found the
right page quickly through `query.py`, but it read more broad context than a
tight navigation-quality target would allow.

For the pass taxonomy / registration task, the core wiki page was:

- `component-passes`

The session found it through `query.py`, then supplemented it with direct GCC
source reads. It did not use `by-pass-type.md` even though that secondary
navigation file is the natural route for studying pass kinds.

## Current Conclusion

The current `SKILL.md` does not make navigation and `query.py` mutually
exclusive. In practice, the agent used top-level navigation and scripts
together.

The current behavior also shows that `SKILL.md` does not strongly cause the
agent to read the secondary navigation page before scripts. If the desired
workflow is:

```text
index.md -> one by-*.md page -> query/grep refinement -> selected unit pages
```

then `SKILL.md` and navigation-quality tests need to say that explicitly.

## Implication for Navigation Quality Testing

The next navigation-quality test should not only check whether the target page
is found. It should also check:

- whether the expected secondary route page was read or explicitly bypassed
  with a reason;
- whether the target unit page appeared early;
- how many unit pages were read before answering;
- whether broad component pages were read before narrow technique pages;
- whether the read set stayed within a task-specific page budget.
