# KDA KernelWiki Skill 安装与查询实测记录

日期：2026-07-01

## 结论

之前那次 KernelWiki 查询实测不能作为“KernelWiki skill 如何工作”的证据，因为当时 `~/.codex/skills` 里没有安装 `KernelWiki` 软链接，Codex 新 session 不可能自动触发 `KernelWiki/SKILL.md`。

已修正安装链路：

- canonical skill link：`/home/wx/.codex-config/agents/skills/KernelWiki`
- 指向：`/home/wx/Documents/github/llm-agent/kernel-design-agents/KernelWiki`
- bootstrap 后实际链接：
  - `/home/wx/.codex/skills/KernelWiki`
  - `/home/wx/.codex-163/skills/KernelWiki`
  - `/home/wx/.codex-gzj/skills/KernelWiki`
  - `/home/wx/.codex-yyl/skills/KernelWiki`
  - `/home/wx/.codex-yyl2/skills/KernelWiki`

## 新 session 实测

事件流：

`docs/kda-installed-skill-session-20260701-low-sm.jsonl`

测试问题：

```text
My B200 kernel has low SM utilization and tail effects. Which wiki pages should I read first, and what is the diagnostic path?
```

这个问题没有显式要求“使用 KernelWiki skill”，但包含 `B200`、`low SM utilization`、`tail effects`，满足 `KernelWiki/SKILL.md` 的触发描述。

## 实际读取和调用顺序

实测事件流中，Codex 的实际动作是：

1. 读取 `KernelWiki/SKILL.md`
2. 读取 `superpowers/using-superpowers/SKILL.md`
3. 读取 `queries/by-problem.md`
4. 读取 `references/primer.md`
5. 运行：

```bash
python3 scripts/query.py --symptom tail-effect --compact
python3 scripts/query.py "low SM utilization B200 tail effects" --compact
```

6. 读取页面正文：

```bash
python3 scripts/get_page.py pattern-low-sm-utilization
python3 scripts/get_page.py pattern-tail-effect
python3 scripts/get_page.py technique-tile-scheduling
python3 scripts/get_page.py technique-persistent-kernels
python3 scripts/get_page.py hw-clc
python3 scripts/get_page.py pattern-pipeline-stalls
python3 scripts/get_page.py pattern-register-pressure
python3 scripts/get_page.py pattern-compute-bound
```

7. 额外用脚本查询 pipeline 分支：

```bash
python3 scripts/query.py --symptom pipeline-stalls --compact
```

## 确定性回答

安装 KernelWiki skill 之后，一个 B200/Blackwell kernel 性能问题丢给 Codex agent，实测处理路径不是单纯 `query.py -> answer`，也不是 agent 全库乱读，而是：

```text
自然语言问题
-> 触发 KernelWiki skill
-> 读取 KernelWiki/SKILL.md
-> 根据 skill 先读 route/navigation 文档
   - queries/by-problem.md
   - references/primer.md
-> 用 query.py 做结构化召回
-> 用 get_page.py 读取少量候选页面正文
-> agent 综合回答
```

因此 KDA 的实际工作方式是 skill-guided hybrid retrieval：

- `SKILL.md` 决定什么时候用 KernelWiki，以及有哪些查询路径；
- `queries/*.md` / `references/primer.md` 负责人工可读的导航；
- `query.py` 负责可重复的脚本召回；
- `get_page.py` 负责按 page id 读取正文证据；
- agent 最后做语义判断和答案组织。

## 对旧结论的修正

旧 trace 中 agent 没有读 `KernelWiki/SKILL.md`，而是直接用 `rg` / `sed` 搜索页面。现在确认原因不是 KDA workflow 本身一定如此，而是当时没有把 KernelWiki 安装进 Codex skills。

旧 trace 只能说明：

```text
KernelWiki skill 未安装/未触发时，agent 会退化成普通文件搜索。
```

不能说明：

```text
KernelWiki skill 已安装并触发时，KDA 的标准查询流程是什么。
```

