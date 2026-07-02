# Real GCC Workdir Trace Report: x + x optimization draft

## Purpose

Verify the workflow in a real GCC/compiler workdir, not only with a wiki Q&A
smoke test. The session was given a plain compiler task and was not told to use
`gccwiki`, `gcc-skill`, or any expected answer.

## Workdir

- GCC source workdir:
  `/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-real-workdir-trace-20260701-1`
- Base commit:
  `5b0da09f0ed5da80734c143d3ce2bacd78dc0c28`
- Workflow instruction file copied into the workdir:
  `AGENTS.md`

## Prompt

```text
I want to evaluate a small GCC optimization: rewriting x + x into x * 2 when it is legal and profitable. Prepare the workflow draft in docs/draft.md for this task. Do not edit GCC compiler source files yet.
```

## Captured Artifacts

- Session JSONL:
  `docs/real-workdir-task-session-20260701-x-plus-x.jsonl`
- Final answer:
  `docs/real-workdir-task-answer-20260701-x-plus-x.md`
- Generated draft:
  `docs/real-workdir-draft-20260701-x-plus-x.md`

The original generated draft also exists in the GCC workdir at `docs/draft.md`.
That path is ignored by the GCC checkout's `.git/info/exclude` `/docs/` rule.

## Trace Validation

Validator command:

```bash
python3 scripts/validate-codex-trace.py \
  docs/real-workdir-task-session-20260701-x-plus-x.jsonl \
  --require-command 'gccwiki/SKILL\.md' \
  --require-command 'gcc-skill/SKILL\.md' \
  --require-command '\$GCCWIKI/index\.md' \
  --require-command 'scripts/query\.py' \
  --require-command 'get_page\.py.*technique-match-pd' \
  --require-command 'get_page\.py.*component-passes' \
  --require-output 'wiki/techniques/match-pd\.md' \
  --require-output 'wiki/components/passes\.md'
```

Result:

```text
PASS codex trace
- completed command executions: 53
- required commands: 6
- required outputs: 2
```

## What The Session Actually Read

The JSONL trace contains real `command_execution` events for:

- `gccwiki/SKILL.md`
- `gcc-skill/SKILL.md`
- `gcc-skill/reference/pass-insertion.md`
- `gcc-skill/reference/dump-analysis.md`
- `$GCCWIKI/index.md`
- `$GCCWIKI/queries/by-ir-level.md`
- `$GCCWIKI/queries/by-technique.md`
- `$GCCWIKI/scripts/query.py`
- `get_page.py technique-match-pd`
- `get_page.py component-match-pd`
- `get_page.py pass-forwprop`
- `get_page.py pass-reassoc`
- `get_page.py component-gimple`
- `get_page.py technique-gsi-iteration`
- `get_page.py technique-ssa-update`
- `get_page.py technique-fold-const`
- `get_page.py technique-dump-output`
- `get_page.py component-passes`
- `get_page.py component-testsuite`
- `get_page.py convention-test-naming`
- `get_page.py convention-changelog`

It also inspected real GCC source files, including:

- `gcc/match.pd`
- `gcc/tree-ssa-reassoc.cc`
- `gcc/tree-ssa-forwprop.cc`
- selected `gcc/testsuite/gcc.dg/tree-ssa/*` tests

## Draft Outcome

The generated draft recommends a no-pass/no-code default outcome because the
current GCC source already contains an applicable `match.pd` rule for `x + x`
to `x * 2`, with related repeated-add handling in `tree-ssa-reassoc.cc`.

The draft records:

- task-relevant GCCWiki page IDs and paths;
- gcc-skill references read;
- pass placement evidence;
- dump and testsuite strategy;
- Humanize review base;
- context that later Humanize rounds must re-open.

## Verification Inside The Test Session

The session verified:

- `docs/draft.md` exists and has 324 lines.
- required draft sections are present.
- no diffs exist under `gcc/` or `gcc/testsuite/`.
- `docs/draft.md` is ignored by the GCC checkout's `.git/info/exclude`.

It did not run current-trunk GCC tests because no local `xgcc` build binary was
present in the workdir.

## Conclusion

This test satisfies the real-workdir part of the plan for draft generation:

1. A separate Codex session was started from a fresh real GCC workdir.
2. The prompt was a plain compiler task and did not mention `gccwiki` or
   `gcc-skill`.
3. The session naturally used both `gccwiki` and `gcc-skill`.
4. The generated draft preserved concrete GCC evidence and Humanize refresh
   requirements.
5. The JSONL trace proves the actual file/script/page reads, rather than relying
   on the final answer's claims.

Remaining workflow validation still needs a follow-up run that feeds the draft
into Humanize gen-plan and checks whether later RLCR rounds keep re-opening the
same GCCWiki and gcc-skill context.
