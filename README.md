# GCC Workflow Agents

面向 AI Agent 的 GCC pass 开发与 GCC bug 修复的 prompt 和工作流发布仓库，设计参考 [Kernel Design Agents](https://github.com/mit-han-lab/kernel-design-agents)。

## 仓库结构

```
gcc-workflow-agents/
├── prompts/                   ← 任务 prompt（模板，用户改写后使用）
│   ├── gcc-pass-dev/
│   │   ├── main.md            ← Pass 开发：实现正确的 pass
│   │   └── optimize.md        ← 可选：降低编译时间开销
│   └── gcc-bug-fix/
│       ├── triage.md          ← Bug 修复：问题定位（不修改代码）
│       ├── fix.md             ← Bug 修复：开发修复
│       └── upstream.md        ← Bug 修复：上游补丁准备
│
├── skills/                    ← 领域知识技能
│   ├── GCCWiki/               ← GCC 内部知识库（89 个文件）
│   ├── gcc-analysis-skill/    ← 编译性能分析
│   └── creduce-skill/         ← 测试用例简化
│
├── scripts/                   ← 验证和构建工具
│   ├── build-gcc.sh           ← GCC bootstrap 构建
│   ├── verify-pass.sh         ← Pass 开发验证
│   ├── verify-bug-fix.sh      ← Bug 修复验证
│   └── verify-records.py      ← 记录文件校验
│
├── docs/                      ← 设计与使用文档
│   ├── usage-guide.md         ← 使用流程（含完整流程图）
│   ├── gap-analysis.md        ← 与 KDA 的差距分析
│   ├── gccwiki-architecture.md← GCCWiki 架构详解
│   └── workflow-design.md     ← 工作流设计说明
│
├── CLAUDE.md                  ← Agent 行为指令
├── .gitignore
└── README.md
```

## 快速开始

### 1. 克隆仓库并搭建 GCC

```bash
git clone https://github.com/<user>/gcc-workflow-agents.git
cd gcc-workflow-agents

# 构建 GCC（或使用已有的 GCC 构建）
bash scripts/build-gcc.sh --bootstrap --prefix /tmp/gcc-install
```

### 2. 安装技能

```bash
ln -sfn "$PWD/skills/GCCWiki" ~/.claude/skills/GCCWiki
ln -sfn "$PWD/skills/gcc-analysis-skill" ~/.claude/skills/gcc-analysis-skill
ln -sfn "$PWD/skills/creduce-skill" ~/.claude/skills/creduce-skill
pip install pyyaml  # GCCWiki 脚本依赖
```

### 3. 安装 Humanize 插件

```bash
# 在 Claude Code 中执行：
/plugin marketplace add git@github.com:PolyArch/humanize.git
/plugin install humanize@PolyArch
```

### 4. 改写 prompt 并开始

```bash
# 创建 GCC 源码工作区
cd ~/hgcc && git worktree add ../hgcc-worktree master
cd ~/hgcc-worktree && claude

# 改写对应 prompt 并粘贴到 Claude Code：
#   prompts/gcc-pass-dev/main.md    （pass 开发）
#   prompts/gcc-bug-fix/diagnose.md （bug 修复）
```

## 工作流

| 任务 | 主 Prompt | 可选 Prompt |
|------|----------|------------|
| **Pass 开发** | `main.md` — 实现正确的 pass | `optimize.md` — 降低编译时间开销 |
| **Bug 修复** | `triage.md` → `fix.md` — 定位 + 修复 | `upstream.md` — 上游补丁准备 |

Pass 开发的重点是**正确性**——编译器 pass 首先要保证不引入错误编译。编译时间优化仅在有需要时使用 `optimize.md`。

每个 prompt 是**模板**——用户替换示例内容为自己的实际需求后粘贴。详见 `prompts/README.md`。

## Agent 工作流

完整工作流在 Claude Code 中配合 Humanize 运行：

1. **改写 prompt** → 用户替换示例 pass/bug 为自己的实际需求
2. **粘贴 prompt** → Agent 调研（使用 GCCWiki），编写 `docs/draft.md`
3. **规划** → 用户执行 `/humanize:gen-plan` 生成详细实现计划
4. **实现** → 用户执行 `/humanize:start-rlcr-loop` 启动迭代实现 + Codex 审查
5. **验证** → 分层验证：Quick（30秒）→ Standard（30分钟）→ Full（2-4小时）
6. **记录** → 每个补丁记入 `patch-log.jsonl`，每次测量记入 `benchmark.csv`

### Humanize 命令

| 命令 | 用途 |
|------|------|
| `/humanize:gen-idea` | 从零散想法生成初始草案（可选） |
| `/humanize:gen-plan` | 将 `docs/draft.md` 转换为详细实现计划 |
| `/humanize:refine-plan` | 优化带标注的计划（可选） |
| `/humanize:start-rlcr-loop` | 启动实现与 Codex 审查循环 |
| `/humanize:ask-codex` | 向 Codex 咨询，作为独立专家意见 |

**这些命令由用户手动调用，Agent 不会自动执行。**

## 技能

| 技能 | 用途 |
|------|------|
| **GCCWiki** | GCC 内部知识：GIMPLE、RTL、IPA、pass 管理器、API、编码规范。三层架构（sources → wiki → queries），60 个知识页 |
| **gcc-analysis-skill** | 编译性能分析：`-ftime-report` 解读、dump 文件对比、perf 分析 cc1 |
| **creduce-skill** | 测试用例简化：C-Reduce/CVise 工作流、interestingness 脚本模板 |

## 目标平台

- **主要目标**: x86_64-linux-gnu
- **次要目标**: aarch64-linux-gnu
- **GCC 版本**: trunk（`https://gcc.gnu.org/git/gcc.git`）
- **构建配置**: `--enable-languages=c,c++ --enable-checking=yes --disable-multilib`

## 过程记录

在工作区中生成（不提交到本仓库）：

- `benchmark.csv` — 每次提交的编译时间
- `patch-log.jsonl` — 每个补丁候选，含父节点链接（DAG）
- `profile/` — 性能分析记录（`-ftime-report`、perf、callgrind）

## 质量门禁

分层验证，必须按顺序通过：

| 层级 | 内容 | 耗时 | 频率 |
|------|------|------|------|
| **Quick** | 单文件编译 + 运行 + dump 检查 | 30 秒 | 每次代码修改后 |
| **Standard** | 相关 testsuite 子集 | 10-30 分钟 | 功能稳定后 |
| **Full** | Bootstrap + 全量 testsuite + aarch64 冒烟 | 2-4 小时 | 最终确认 |

- 无新增 `-Wall -Wextra` 警告
- Changelog 条目遵循 GCC 规范
- Pass 开发：编译时间开销已测量并记录
- Bug 修复：简化后的测试用例适合放入 `gcc/testsuite/`

## 发布边界

本仓库是工作流和 prompt 的发布——不包含生成的 GCC 补丁、基准测试历史或性能分析记录。这些是工作流在全新 GCC 源码工作区中产生的输出。Prompt 记录的是方法论；不同运行可能产生不同但质量等价的成果。
