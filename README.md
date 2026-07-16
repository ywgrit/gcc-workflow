# GCC Workflow Agents

面向 AI Agent 的 GCC pass 开发与 GCC bug 修复的工作流。设计参考 [Kernel Design Agents](https://github.com/mit-han-lab/kernel-design-agents)。

**核心理念**：知识在 skills 和 wiki 中。用户口头描述需求，Agent 生成 `docs/draft.md`。用户审查后启动 humanize 进行实现。

## 仓库结构

```
gcc-workflow-agents/
├── skills/                    ← 领域知识（Agent 的知识来源）
│   ├── gccwiki/               ← GCC 内部知识库（三层架构，61 页）
│   ├── gcc-skill/             ← 编译性能分析 + pass 插入 + 诊断 playbook
│   └── creduce-skill/         ← 测试用例简化
│
├── scripts/                   ← 验证和构建工具
│   ├── build-gcc.sh
│   ├── verify-pass.sh
│   ├── verify-bug-fix.sh
│   ├── verify-records.py
│   ├── verify-workflow-task.py
│   └── smoke-test.sh
│
├── docs/                      ← 设计和使用文档
│   ├── usage-guide.md
│   ├── testing-guide.md
│   ├── gccwiki-architecture.md
│   └── ...
│
├── review-data/               ← Git 管理的 hgcc/hgcc-plugin review 语料
│   ├── raw/                   ← 每个 Gerrit change 的完整数据
│   └── derived/               ← comments、threads、分类和 replay
│
├── AGENTS.md                  ← Agent 行为指令
└── README.md
```

## 快速开始

### 1. 搭建 GCC

```bash
git clone https://gcc.gnu.org/git/gcc.git ~/hgcc
cd ~/hgcc && mkdir build && cd build
../configure --enable-languages=c,c++ --enable-checking=yes --disable-multilib
make -j$(nproc)
```

### 2. 克隆本仓库

```bash
git clone <repo-url> ~/gcc-workflow-agents
pip install pyyaml
```

### 3. 开始工作

```bash
cd ~/hgcc && git worktree add ../hgcc-worktree master

# 将 workflow 接入 GCC worktree
cp ~/gcc-workflow-agents/AGENTS.md ~/hgcc-worktree/AGENTS.md

# 将 skills 接入 canonical Codex 配置
ln -sfn ~/gcc-workflow-agents/skills/gccwiki ~/.codex-config/agents/skills/gccwiki
ln -sfn ~/gcc-workflow-agents/skills/gcc-skill ~/.codex-config/agents/skills/gcc-skill
ln -sfn ~/gcc-workflow-agents/skills/creduce-skill ~/.codex-config/agents/skills/creduce-skill
~/.codex-config/scripts/bootstrap.sh

cd ~/hgcc-worktree
codex

# 口头描述你的需求:
#   "我要写一个 GIMPLE pass, 把 x*2 变成 x+x"
```

Agent 使用 brainstorming skill → 参考 GCCWiki 和 gcc-skill → 写 `docs/draft.md`。

用户审查 `docs/draft.md`，确认后启动 humanize：

```
/humanize:gen-plan
/humanize:start-rlcr-loop
```

## 如何使用此 workflow

这个 workflow 的边界是：用户负责准备 compiler/GCC 工作目录、提出目标、审查关键设计和决定是否进入实现；workflow 负责安排 Codex agent 查询知识库、沉淀证据、生成 draft/triage，并在用户确认后进入 Humanize 实现循环。

### 用户需要做什么

1. **准备工作目录**
   - 准备 GCC trunk 或其他 compiler 源码目录。
   - 创建独立 worktree / workdir，避免直接污染主源码目录。
   - 把本仓库的 `AGENTS.md` 放到该 workdir 根目录。

2. **安装 / 同步 skills**
   - 将 `gccwiki`、`gcc-skill`、`creduce-skill` 接入 Codex skills 目录。
   - 运行 `~/.codex-config/scripts/bootstrap.sh`，让 Codex 在任意 compiler workdir 中都能触发这些 skills。

3. **启动 Codex 并描述任务**
   - 在 compiler workdir 中运行 `codex`。
   - 用自然语言描述目标，例如：
     - “我要写一个 GIMPLE pass，把 x*2 变成 x+x。”
     - “这个 testcase 在 -O2 wrong-code，帮我定位是哪个 pass 引入的。”
     - “我想知道这个转换应该放在哪个 pass 附近。”

4. **审查 agent 产物**
   - pass 设计任务：审查 `docs/draft.md`。
   - bug 修复任务：审查 `docs/triage.md`。
   - 重点看：GCCWiki 页面引用、gcc-skill 方法引用、pass 插入点证据、dump/testsuite 策略、Humanize 后续需要刷新的上下文。

5. **决定是否进入实现**
   - 如果 draft/triage 不充分，要求 Codex 补充证据。
   - 如果认可设计，再启动：

```text
/humanize:gen-plan
/humanize:start-rlcr-loop
```

### Workflow 会自动安排 agent 做什么

1. **触发合适的 skills**
   - 普通 GCC pass / bug 修复任务会触发 `gccwiki` 和 `gcc-skill`。
   - 涉及 testcase 缩减时会触发 `creduce-skill`。
   - 后续实现循环由 Humanize skills 驱动。

2. **查询 GCC internals 证据**
   - 先按 `gccwiki` 的 `index.md` 和 `queries/*.md` 找方向。
   - 不确定页面时，用 `query.py` 找候选页面。
   - 有明确 API、dump flag、testsuite directive 时，用 `grep_wiki.py` 精确定位。
   - 找到候选后，用 `get_page.py` 或直接读取页面正文，并追 `related:` / `sources:`。

3. **形成设计或诊断文档**
   - pass 开发：生成 `docs/draft.md`，包含 pattern recognition、legality、IR/data-flow invariants、pass ordering、测试策略。
   - bug 修复：生成 `docs/triage.md`，包含复现、oracle/UB 判断、失败 pass 定位、dump/GDB 证据、缩减策略。

4. **保留后续实现需要的上下文**
   - 在 draft/triage 中记录读过的 GCCWiki page IDs 和 paths。
   - 记录读过的 gcc-skill references。
   - 记录 pass 插入点或 bug isolation 的证据。
   - 明确 Humanize 每轮实现 / review 前需要重新打开哪些页面。

5. **在 Humanize 阶段循环实现和审查**
   - `/humanize:gen-plan` 会把 draft/triage 转成结构化实现计划。
   - `/humanize:start-rlcr-loop` 会启动实现、Codex review、修复、再验证的循环。
   - 每一轮都应该刷新 task-relevant GCCWiki / gcc-skill 上下文，而不是只在第一轮读取一次。

### Review policy

Every Humanize review round and every manual review must open
`gcc-skill/reference/review-playbook.md`. The reviewer establishes the current
base, inventories new interfaces, proves current callers and reuse searches,
and reports only findings supported by the current checkout. Historical Gerrit
comments are retrieval hints, never findings by themselves.

Gerrit-grounded two-stage review is the default for every Humanize review round
in this GCC workflow. The agent uses the GCC-owned gate wrapper with the
versioned config from this repository. It regenerates the context for
the actual `codex review` invocation, captures an independent ordinary review
while that context is unreadable, and passes its candidates to a second
Gerrit-grounded verification review. Only the verified, deduplicated second
result is exposed. The installed Humanize gate is called without modifying
Humanize source; calling it directly bypasses the project-local two-stage
enforcement and is forbidden. Wrapper or configuration failure blocks the
round; it must not fall back to the direct Humanize gate.
The wrapper resolves the versioned config from its own repository by default;
normal Humanize use does not need a review flag or `--config` argument.

Do not copy the config, overlay, or shim into a GCC checkout. Keep those files
in `gcc-workflow-agents`; only the ignored, private
`.humanize/gerrit-review/context.json` and `context.md` runtime files belong in
the task worktree.

The private `hgcc` and `hgcc-plugin` review corpus can be refreshed and queried
locally:

```bash
./scripts/export-gerrit-reviews.sh
python3 scripts/export_gerrit_reviews.py --output review-data --validate-only
python3 scripts/analyze_gerrit_reviews.py --corpus review-data
python3 scripts/query_gerrit_reviews.py 'API or IR concept' \
  --corpus review-data --category reuse_redundancy
```

Raw comments and normalized records are versioned under `review-data/` together
with the export manifest. This repository's GitHub remote is public, so corpus
commits must not be pushed without explicit authorization for that push. Agent
findings still use aggregate or task-relevant evidence rather than copying the
whole corpus into context; see `docs/gerrit-review-analysis.md` and
`docs/gerrit-review-evaluation.md`.

### 重要边界

- Agent 在 draft/triage 阶段主要做调研、设计和证据沉淀，不应直接跳过用户审查开始改 GCC 源码。
- `query.py` 只负责候选页面召回和排序；最终回答必须基于 agent 读取过的页面正文和 sources。
- 如果证据显示当前 GCC 已经覆盖目标转换，workflow 的合理结果可以是“无需新增 pass”，而不是强行生成补丁。
- Full 验证如 bootstrap、完整 `make check-gcc` 成本高，应由用户明确决定何时运行。

## 工作流

```
用户口头描述需求
    ↓
Agent: brainstorming → 参考 skills + wiki → 写 docs/draft.md
    ↓
用户审查 draft.md
    ↓
/humanize:gen-plan → /humanize:start-rlcr-loop
    ↓
Agent 实现 → Codex 审查 → 修复 → 循环
```

Agent 只负责到 `docs/draft.md`。后续由用户和 humanize 驱动。

## Skills

| Skill | 用途 |
|------|------|
| **gccwiki** | GCC 内部：GIMPLE, RTL, IPA, pass 管理器, API, 编码规范 |
| **gcc-skill** | Pass 开发, bug 修复, code review, 性能分析, pass 插入, 诊断 playbook |
| **creduce-skill** | 测试用例简化: C-Reduce/CVise |

## 目标平台

x86_64-linux-gnu (主要), aarch64-linux-gnu (次要). GCC trunk.
`--enable-languages=c,c++ --enable-checking=yes --disable-multilib`

## 质量门禁

- **Quick**: 编译单文件 + 运行 + dump 检查
- **Standard**: testsuite 子集无回归
- **Full**: bootstrap + `make check-gcc` + aarch64 冒烟
