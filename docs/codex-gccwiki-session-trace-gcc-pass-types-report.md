# Codex gccwiki Session Trace: gcc pass types

## 目的

验证在一个新的 Codex CLI session 中，用户询问“gcc 的 pass 类型有哪些？”时，agent 是否真的按 `gccwiki` skill 读取导航、调用脚本、读取候选页面，而不是只看最终回答或凭记忆回答。

## 启动方式

使用 `codex exec --json` 启动新的只读 session，并把完整事件流保存为 JSONL：

```bash
codex exec --json \
  --cd /tmp/compiler-workdir-codex-trace-aNqjGn \
  --skip-git-repo-check \
  --ephemeral \
  --sandbox read-only \
  -o /tmp/compiler-workdir-codex-trace-aNqjGn/answer.md \
  '只读验证，不要修改任何文件。请根据可用的 gccwiki skill 回答：gcc 的 pass 类型有哪些？同时必须说明完整检索路径：你读取了哪些 skill、哪些 gccwiki 索引或页面、运行了哪些 gccwiki 脚本。不要泛泛回答。' \
  > /tmp/compiler-workdir-codex-trace-aNqjGn/session.jsonl
```

已持久化到仓库：

- 完整事件流：`docs/codex-gccwiki-session-trace-gcc-pass-types.jsonl`
- 最终回答：`docs/codex-gccwiki-session-trace-gcc-pass-types-answer.md`

## 为什么能追踪完整读取过程

`codex exec --json` 输出的是逐行 JSONL 事件。每个工具调用会产生 `command_execution` 事件，里面包含：

- `item.command`：实际执行的 shell 命令
- `item.aggregated_output`：命令捕获到的输出
- `item.exit_code`：命令退出码
- `item.status`：命令状态

因此可以用下面的命令还原新 session 运行过的所有读取/检索命令：

```bash
jq -r 'select(.type=="item.completed" and .item.type=="command_execution") | [.item.id, .item.exit_code, .item.command] | @tsv' \
  docs/codex-gccwiki-session-trace-gcc-pass-types.jsonl
```

判断原则：

- 事件流中有对应 `sed`、`query.py`、`grep_wiki.py`、`get_page.py` 调用，且退出码为 0，才算实际执行过。
- 若最终回答声称读过某页，但事件流里没有对应命令，不能认为它真的读过。
- 若命令执行成功但 `aggregated_output` 为空，只能证明命令执行过，不能证明该次捕获到了正文。

## 实际事件流摘要

完整 JSONL 共有 43 条事件。

### 读取的 skill

- `item_2`: 读取 `/home/wx/.codex/superpowers/skills/using-superpowers/SKILL.md`
- `item_1`: 读取 `/home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gccwiki/SKILL.md`

### 读取的 gccwiki 导航

- `item_5`: 读取 `$GCCWIKI/index.md`
- `item_4`: 读取 `$GCCWIKI/queries/by-pass-type.md`
- `item_6`: 读取 `$GCCWIKI/queries/by-ir-level.md`

### 调用的检索脚本

- `item_8`: `grep_wiki.py "pass_type" --only wiki`
- `item_9`: `grep_wiki.py "GIMPLE_PASS" --only wiki`
- `item_10`: `query.py "gcc pass type" --compact --limit 10`
- `item_12`: `grep_wiki.py "RTL_PASS" --only wiki`
- `item_15`: `grep_wiki.py "SIMPLE_IPA_PASS" --only wiki`
- `item_16`: `grep_wiki.py "IPA_PASS" --only wiki`

### 读取的页面

- `item_13`: `get_page.py component-passes`
  - 退出码为 0，但本次事件捕获的 `aggregated_output` 为空；不把这次作为正文证据。
- `item_14`: `get_page.py migration-pass-api`
  - 捕获到 `wiki/migration/pass-api.md` 正文。
- `item_18`: `get_page.py component-ipa`
  - 捕获到 `wiki/components/ipa.md` 正文。
- `item_19`: `get_page.py component-gimple`
  - 捕获到 `wiki/components/gimple.md` 正文。
- `item_20`: `get_page.py component-passes --follow-sources`
  - 捕获到 `wiki/components/passes.md` 正文。
  - 同时捕获到来源 `sources/gccint-pass-manager.md` 正文。
- `item_21`: `get_page.py component-rtl-ssa`
  - 捕获到 `wiki/components/rtl-ssa.md` 正文。

## 实际回答依据

真正支撑答案的事件是：

- `item_20`: `component-passes`
  - 明确列出 `GIMPLE_PASS`、`RTL_PASS`、`SIMPLE_IPA_PASS`、`IPA_PASS`。
- `item_20`: `gccint-pass-manager`
  - 说明 Tree SSA passes、RTL passes、small/regular IPA passes。
- `item_18`: `component-ipa`
  - 说明 `simple_ipa_opt_pass` 与 `ipa_opt_pass_d` 的区别。
- `item_14`: `migration-pass-api`
  - 补充 `gimple_opt_pass`、`rtl_opt_pass`、`simple_ipa_opt_pass`、`ipa_opt_pass_d` 类层次。

## 结论

这次新 Codex session 不是只依靠最终回答，也不是只依靠 `query.py` 的候选列表。事件流显示它实际经历了：

1. 读取 skill。
2. 读取 wiki index 和 pass/IR 导航。
3. 用 `query.py` 做自然语言候选召回。
4. 用 `grep_wiki.py` 精确确认枚举名。
5. 用 `get_page.py` 读取候选页面正文。
6. 用 `--follow-sources` 读取 `component-passes` 的来源正文。
7. 最终基于 `component-passes` 和 `gccint-pass-manager` 回答。

因此，这次验证能够逐条追踪新 session 的完整读取过程。
