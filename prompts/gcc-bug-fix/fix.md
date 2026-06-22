# GCC Bug Fix — Fix & Verify Prompt

Develop and verify a fix for a GCC bug. The diagnosis is already complete — you have a minimal test case, an identified failing pass, and a documented root cause. Now implement the fix.

## Context

Read the triage report at `docs/triage.md` for the full diagnosis. Key facts:

- **Symptom**: (from triage report)
- **Failing pass**: (from triage report)
- **Root cause**: (from triage report)
- **Minimal test case**: (from triage report)
- **Introducing commit**: (from triage report, if found)

## Step 1: Develop the Fix

Based on the root cause analysis, implement a minimal fix. Common fix patterns:

| Root Cause | Typical Fix |
|-----------|-------------|
| Incorrect condition in optimization | Add missing legality check |
| Missing bounds check | Add null check / bounds check |
| Missing case in switch | Add the missing case |
| Incorrect assumption | Add guard for the violated assumption |
| Pass interaction issue | Add check for IR state or reorder passes |

### Principles

- **Minimal**: fix only what's broken, don't refactor
- **Defensive**: add assertions for invariants that matter
- **Upstreamable**: follow GCC coding style, keep the diff small

### Design the Fix

Before implementing, write a brief fix plan:

```
## Fix Strategy
### Proposed Change (specific code location and logic)
### Why This Fix Is Correct
### Edge Cases the Fix Must Handle
### Potential Side Effects / Regression Risks
```

## Step 2: Verify the Fix

### Quick Tier (after each code change)

```bash
# Compile and test on the minimal reproducer
./xgcc -B. -O2 test-min.c -o test && ./test

# Verify no ICE
./xgcc -B. -O2 -c test-min.c
```

### Standard Tier (when fix is stable)

```bash
# Run the relevant testsuite subsets
make check-gcc RUNTESTFLAGS="tree-ssa.exp dg.exp"

# If the fix is in a specific pass, test that pass's tests
make check-gcc RUNTESTFLAGS="tree-ssa.exp=<pass-name>*"
```

### Full Tier (before declaring done)

```bash
# Full bootstrap
make bootstrap

# Full testsuite
make check-gcc

# Cross-target smoke test
/path/to/aarch64-gcc/xgcc -B/path/to/aarch64-gcc/gcc -O2 -c test-min.c
```

## Step 3: Record

Write every fix attempt to `patch-log.jsonl`:

```json
{"id":"fix-001","parent":null,"description":"Initial fix: add null check","commit":"abc1234","status":"regression"}
{"id":"fix-002","parent":"fix-001","description":"Fix: add null check + bounds check","commit":"def5678","status":"correct"}
```

## Acceptance Criteria

- [ ] Fix compiles without warnings (`-Wall -Wextra`)
- [ ] Fix resolves the bug on the minimal test case
- [ ] Fix handles edge cases (zero, negative, boundary, null)
- [ ] No regressions in relevant testsuite subsets
- [ ] Bootstrap + full testsuite pass
- [ ] aarch64 cross-compilation does not break
- [ ] Fix does not introduce new `-Wuninitialized` or `-Wmaybe-uninitialized` warnings

## Workflow Requirements

- Use GCCWiki for techniques and conventions: `wiki/techniques/`, `wiki/conventions/`
- Use `gcc-analysis-skill` for comparing dump files before/after the fix
- Record every attempt in `patch-log.jsonl` with parent links
- Follow GCC coding conventions

## Deliverable

A verified fix, ready for upstream preparation via `upstream.md`. Do NOT submit the patch unattended — upstream submission requires explicit human approval.
