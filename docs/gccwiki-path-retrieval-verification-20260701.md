# GCCWiki Path Retrieval Verification

Date: 2026-07-01

## Change

`skills/gccwiki/SKILL.md` now presents retrieval as same-level paths:

- Path 1: navigation indices
- Path 2: unified search with `query.py`
- Path 3: exact text search with `grep_wiki.py`
- Path 4: fetch selected pages with `get_page.py`

The intended behavior is not `navigation -> query.py -> get_page.py` as a hard
pipeline. Path 1, Path 2, and Path 3 are candidate sources; Path 4 reads the
selected page bodies.

## Test 1: Pass Types

Trace:

`docs/gccwiki-path-retrieval-pass-types-20260701.jsonl`

Prompt:

```text
GCC 的 pass 类型有哪些？在哪里能看到 pass 注册或分类信息？
```

Observed commands:

- read `skills/gccwiki/SKILL.md`
- read `gccwiki/index.md`
- read `gccwiki/queries/by-pass-type.md`
- ran `grep_wiki.py "passes.def" --only wiki`
- ran `grep_wiki.py "GIMPLE_PASS" --only wiki`
- ran `query.py "gcc pass type pass registration passes.def tree opt pass ipa rtl gimple" --compact --limit 10`
- ran `get_page.py component-passes --follow-sources`

Validation:

```bash
python3 scripts/validate-codex-trace.py docs/gccwiki-path-retrieval-pass-types-20260701.jsonl \
  --require-command 'gccwiki/SKILL\.md' \
  --require-command 'index\.md' \
  --require-command 'queries/by-pass-type\.md' \
  --require-command 'scripts/query\.py' \
  --require-command 'get_page\.py.*component-passes' \
  --require-output 'wiki/components/passes\.md'
```

Result: PASS.

## Test 2: SSA Update With Exact Symbols

Trace:

`docs/gccwiki-path-retrieval-ssa-update-20260701.jsonl`

Prompt:

```text
在 GCC pass 里替换或修改 GIMPLE statement 后，update_stmt、gsi_replace、TODO_update_ssa 应该如何配合以保持 SSA 正确？
```

Observed commands:

- read `skills/gccwiki/SKILL.md`
- read `gccwiki/queries/by-technique.md`
- read `gccwiki/index.md`
- ran `grep_wiki.py "update_stmt" --only wiki`
- ran `query.py "update_stmt gsi_replace TODO_update_ssa SSA after changing GIMPLE statement" --compact --limit 10`
- ran `grep_wiki.py "TODO_update_ssa" --only wiki`
- ran `grep_wiki.py "gsi_replace" --only wiki`
- ran `get_page.py technique-ssa-update`
- ran `get_page.py technique-gsi-iteration`
- later re-read both with `--follow-sources`

Validation:

```bash
python3 scripts/validate-codex-trace.py docs/gccwiki-path-retrieval-ssa-update-20260701.jsonl \
  --require-command 'gccwiki/SKILL\.md' \
  --require-command 'queries/by-technique\.md' \
  --require-command 'scripts/query\.py' \
  --require-command 'grep_wiki\.py.*update_stmt' \
  --require-command 'get_page\.py.*technique-ssa-update' \
  --require-output 'wiki/techniques/ssa-update\.md'
```

Result: PASS.

