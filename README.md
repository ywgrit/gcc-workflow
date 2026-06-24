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
| **gcc-skill** | Pass 开发, bug 修复, 性能分析, pass 插入, 诊断 playbook |
| **creduce-skill** | 测试用例简化: C-Reduce/CVise |

## 目标平台

x86_64-linux-gnu (主要), aarch64-linux-gnu (次要). GCC trunk.
`--enable-languages=c,c++ --enable-checking=yes --disable-multilib`

## 质量门禁

- **Quick**: 编译单文件 + 运行 + dump 检查
- **Standard**: testsuite 子集无回归
- **Full**: bootstrap + `make check-gcc` + aarch64 冒烟
