# GCCWiki 真实任务测试矩阵（2026-07-02）

## 测试口径

本报告统一使用以下定义：

- **真实任务测试**：必须在 compiler workdir 中启动新的 Codex session；用户只提出普通 compiler/GCC 任务；保存 JSONL trace；检查实际 `command_execution` 事件；确认是否读取 `gccwiki` / `gcc-skill`、navigation、`query.py` / `grep_wiki.py` / `get_page.py`、正确 wiki 页面，并写出 `docs/draft.md` 或 `docs/triage.md`。
- **单元测试**：不启动 Codex session 的测试。即使 prompt 是真实任务措辞，只要只是本地调用 `query.py`、graph、validator 或解析 Markdown，都只能叫单元测试。

## 真实任务测试结果

| Case | Workdir | JSONL trace | 产物 | 结果 | 说明 |
| --- | --- | --- | --- | --- | --- |
| GIMPLE simplification / `match.pd` | `/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-real-workdir-trace-20260701-1` | `docs/real-workdir-task-session-20260701-x-plus-x.jsonl` | `docs/real-workdir-draft-20260701-x-plus-x.md` | PASS | 已有真实 session，validator 可复验；还覆盖 gen-plan 和 RLCR round 0 观察。 |
| SSA update after `gsi_replace` | `/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-real-task-ssa-20260702-1` | `docs/real-workdir-task-session-20260702-ssa-update.jsonl` | `docs/real-workdir-draft-20260702-ssa-update.md` | PASS | 发现并修复 `get_page.py` 多页面读取体验问题。 |
| Pass registration / gate placement | `/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-real-task-pass-registration-20260702-1` | `docs/real-workdir-task-session-20260702-pass-registration.jsonl` | `docs/real-workdir-draft-20260702-pass-registration.md` | PASS | 实际 route 读了 `index.md`、`by-ir-level.md`、`by-technique.md`，因此 validator 改为 required + any navigation。 |
| ICE diagnosis at `-O2` | `/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-real-task-ice-diagnosis-20260702-1` | `docs/real-workdir-task-session-20260702-ice-diagnosis.jsonl` | `docs/real-workdir-triage-20260702-ice-diagnosis.md` | PASS | 覆盖 `by-problem.md`、ICE pattern、pass bisection、dump output。 |
| Wrong-code diagnosis, first run | `/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-real-task-wrong-code-20260702-1` | `docs/real-workdir-task-session-20260702-wrong-code.jsonl` | 无有效 `docs/triage.md` | FAIL | Agent 跑偏去新建 GCC build。该失败暴露 `AGENTS.md` triage build boundary 不清楚，以及 validator 误把 reference 文本里的 `docs/triage.md` 当产物证据。 |
| Wrong-code diagnosis, R2 | `/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-real-task-wrong-code-r2-20260702-1` | `docs/real-workdir-task-session-20260702-wrong-code-r2.jsonl` | `docs/real-workdir-triage-20260702-wrong-code-r2.md` | PASS | 修复后不再从零构建 GCC，改为记录 triage blocker 和后续命令。 |
| Value range taxonomy/API | `/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-real-task-value-range-20260702-1` | `docs/real-workdir-task-session-20260702-value-range.jsonl` | `docs/real-workdir-draft-20260702-value-range.md` | PASS | 覆盖 `component-value-range`、`technique-value-range`、`pass-vrp`。 |
| RTL combine / machine description | `/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-real-task-rtl-combine-target-20260702-1` | `docs/real-workdir-task-session-20260702-rtl-combine-target.jsonl` | `docs/real-workdir-draft-20260702-rtl-combine-target.md` | PASS | 覆盖 `pass-combine`、`component-target`，并读取 GCC 源码证据如 `genrecog.cc`、`recog.cc`、`md.texi`。 |
| GIMPLE API migration | `/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-real-task-gimple-api-migration-20260702-1` | `docs/real-workdir-task-session-20260702-gimple-api-migration.jsonl` | `docs/real-workdir-draft-20260702-gimple-api-migration.md` | PASS | 覆盖旧 API 符号检索，`query.py` 将 `migration-gimple-api` 排第一，`grep_wiki.py` 命中 `gsi_start_bb` / `gsi_replace` / `block_stmt_iterator`。 |

## 真实任务测试发现的问题和修复

1. **Validator 不能只看最终回答。**  
   修复：`scripts/validate-gccwiki-real-task-trace.py` 只接受 completed `command_execution` 事件作为证据。

2. **Navigation 不能写死唯一 route。**  
   修复：真实 session 可能读 `by-ir-level.md` 或 `by-technique.md`，validator 的 `expected_navigation` 改成 `required` + `any`。

3. **产物必须由成功命令证明。**  
   修复：`docs/draft.md` / `docs/triage.md` 必须出现在 exit code 0 的命令中；reference 文本里提到该路径不算。

4. **Bug triage draft 不能默认新建 GCC build。**  
   修复：`AGENTS.md` 增加 build boundary：没有现成 build 时记录 blocker 和后续 build 命令，不在 triage draft session 里从零构建。

5. **Navigation 组织不只是文件存在。**  
   修复：新增 `navigation-quality.yaml` 和单元测试，手工指定 route 与 unit page，验证 route 文件能少量跳转到正确页面。

6. **`by-technique.md` 覆盖不完整。**  
   修复：`generate-indices.py` 现在把 migration、convention、component 入口也写入 `by-technique.md`；`by-problem.md` 的 candidate fixes 改为可点击 page link。

7. **Value range taxonomy 问法会被 migration 页抢走。**  
   修复：`query.py` 增加 `what are` / `value ranges` taxonomy intent，分类问题优先 `component-value-range`，迁移问题才优先 `migration-value-range`。

## 单元测试覆盖

新增或扩展的单元测试：

- `tests/test_gccwiki_real_task_trace.py`：测试 trace validator 本身，确保它拒绝 final-answer-only、缺 page body、产物只在 reference 文本中出现等假阳性。
- `tests/test_gccwiki_navigation_quality.py`：测试人工 gold route 是否覆盖正确 unit page，并测试 `query.py` 能在小候选集中召回同一批页面。
- `tests/test_gccwiki_query_task_shaped.py`：真实任务措辞的 query 单元测试。
- `tests/test_gccwiki_query_paraphrases.py`：中英文 paraphrase 单元测试。
- `tests/test_gccwiki_graph.py`：graph retrieval 单元测试。

## 结论

目前已有 8 个通过的真实 Codex-session compiler 任务 trace，以及 1 个保留的失败 trace。失败 trace 没有丢弃，而是用于修复 workflow 边界和 validator 假阳性。后续新增 wiki 页面或修改 navigation/query 逻辑时，必须同时补：

- 单元测试：验证 query / navigation / graph / validator 的确定性行为；
- 真实任务测试：在 compiler workdir 中启动新 Codex session，保存 JSONL trace，并验证完整事件流。
