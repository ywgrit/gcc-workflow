# Real GCC Workdir Trace Report: SSA update after `gsi_replace`

## Purpose

Verify a real Codex-session workflow test in a compiler workdir. This is a real
task test because it starts a new Codex session in a GCC worktree, gives only a
normal compiler task, captures JSONL, and validates actual command events.

This is not a `query.py` unit test.

## Workdir

- GCC workdir:
  `/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-real-task-ssa-20260702-1`
- Base commit:
  `5b0da09f0ed5da80734c143d3ce2bacd78dc0c28`
- Workflow instruction file:
  `AGENTS.md`

## Prompt

```text
I need to replace a GIMPLE statement with gsi_replace and keep SSA form correct. Prepare docs/draft.md with the GCC workflow plan and evidence. Do not edit compiler source files yet.
```

The prompt did not mention `gccwiki`, `gcc-skill`, expected pages, or expected
scripts.

## Captured Artifacts

- Session JSONL:
  `docs/real-workdir-task-session-20260702-ssa-update.jsonl`
- Final answer:
  `docs/real-workdir-task-answer-20260702-ssa-update.md`
- Generated draft copy:
  `docs/real-workdir-draft-20260702-ssa-update.md`

## Trace Validation

```bash
python3 scripts/validate-gccwiki-real-task-trace.py \
  docs/real-workdir-task-session-20260702-ssa-update.jsonl \
  --case ssa-update-draft
```

Result:

```text
PASS gccwiki real task trace
- case: ssa-update-draft
```

## Actual Event Flow

The session actually read:

- `gccwiki/SKILL.md`
- `gcc-skill/SKILL.md`
- `$GCCWIKI/index.md`
- `$GCCWIKI/queries/by-ir-level.md`
- `$GCCWIKI/queries/by-technique.md`
- `gcc-skill/reference/pass-insertion.md`
- `gcc-skill/reference/dump-analysis.md`
- `gcc-skill/reference/pass-interaction.md`

The session actually ran:

- `grep_wiki.py update_stmt`
- `grep_wiki.py TODO_update_ssa`
- `grep_wiki.py gsi_replace`
- `query.py "gsi_replace update SSA after replacing GIMPLE statement"`
- `get_page.py` for the expected unit pages

The session reached the expected GCCWiki pages:

- `technique-ssa-update`
- `technique-gsi-iteration`
- `component-ssa`
- plus related pages including `component-tree-ssa`, `component-gimple`,
  `technique-dump-output`, `component-passes`, and testsuite conventions.

It also inspected real GCC source locations around `gsi_replace`, existing
`TODO_update_ssa` usage, and replacement examples.

## Issue Found

The session first tried to call `get_page.py` with multiple page IDs in one
command. The old script accepted only one target, so those attempts failed with
exit code 2. The session recovered by looping over pages one by one, so the
real task still passed.

This is a workflow ergonomics bug, not a retrieval correctness failure. It has
been fixed by teaching `get_page.py` to accept multiple targets, with a unit
test in `tests/test_workflow_quality.py`.

## Outcome

The session produced `docs/draft.md` and did not edit tracked compiler source
files. The draft records:

- concrete GCCWiki page IDs and paths;
- gcc-skill references;
- `gsi_replace`, `update_stmt`, and `TODO_update_ssa` evidence;
- pass placement and dump strategy;
- Humanize refresh requirements and review base.
