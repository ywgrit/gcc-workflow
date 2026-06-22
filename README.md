# GCC Workflow Agents

面向 AI Agent 的 GCC pass 开发与 GCC bug 修复的工作流发布仓库。设计参考 [Kernel Design Agents](https://github.com/mit-han-lab/kernel-design-agents)，针对 GCC 编译器开发做了深度适配。

**核心理念**：知识在 skills 和 wiki 中，不在 prompt 中。用户口头描述需求，Agent 基于领域知识自主工作。

## 仓库结构

```
gcc-workflow-agents/
├── skills/                    ← 领域知识（Agent 的知识来源）
│   ├── GCCWiki/               ← GCC 内部知识库（三层架构，60 页）
│   ├── gcc-analysis-skill/    ← 编译性能分析 + pass 插入 + 诊断 playbook
│   └── creduce-skill/         ← 测试用例简化
│
├── scripts/                   ← 验证和构建工具
│   ├── build-gcc.sh           ← GCC bootstrap 构建
│   ├── verify-pass.sh         ← Pass 开发验证
│   ├── verify-bug-fix.sh      ← Bug 修复验证
│   ├── verify-records.py      ← 记录文件校验
│   └── smoke-test.sh          ← 基础设施冒烟测试
│
├── docs/                      ← 设计和使用文档
│   ├── usage-guide.md         ← 使用流程（含完整流程图）
│   ├── testing-guide.md       ← 测试指南（分层测试策略）
│   ├── gccwiki-architecture.md← GCCWiki 架构详解
│   └── ...
│
├── AGENTS.md                  ← Agent 行为指令
├── .gitignore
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
pip install pyyaml  # GCCWiki 脚本依赖
```

### 3. 开始工作

```bash
# 创建 GCC 工作区
cd ~/hgcc && git worktree add ../hgcc-worktree master
cd ~/hgcc-worktree && codex

# 口头描述你的需求:
#   "我要写一个 GIMPLE pass, 把 x*2 变成 x+x"
#   "我要修一个 bug, -O2 下这段代码输出错误"
```

Agent 会自动：brainstorming → 参考 GCCWiki → 写 `docs/draft.md` → 实现 → 验证。

## 工作流

| 任务 | 流程 |
|------|------|
| **Pass 开发** | brainstorming → 设计 → 调研(GCCWiki+gcc-analysis) → 实现 → 分层验证 → 记录 |
| **Bug 修复** | 复现 → 定位 → 诊断 → 修复 → 分层验证 → 上游准备 |

无需提示词文件。Agent 从 AGENTS.md + skills + wiki 中获取全部工作流和领域知识。

## Skills

| Skill | 用途 |
|------|------|
| **GCCWiki** | GCC 内部：GIMPLE, RTL, IPA, pass 管理器, API, 编码规范 |
| **gcc-analysis-skill** | 编译性能分析, pass 插入位置, 诊断 playbook |
| **creduce-skill** | 测试用例简化: C-Reduce/CVise |

## 目标平台

- x86_64-linux-gnu (主要), aarch64-linux-gnu (次要)
- GCC trunk. `--enable-languages=c,c++ --enable-checking=yes --disable-multilib`

## 质量门禁

- **Quick** (每次修改): 编译单文件 + 运行 + dump 检查
- **Standard** (功能稳定后): testsuite 子集无回归
- **Full** (最终确认): bootstrap + `make check-gcc` + aarch64 冒烟

## 发布边界

本仓库是工作流发布——不包含生成的 GCC 补丁、基准测试历史或性能分析记录。这些在工作区中产生，不提交到这里。
