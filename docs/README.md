# GCC Workflow Agents 详细说明

## 项目概述

GCC Workflow Agents 是一套面向 AI Agent 的 GCC 编译器开发工作流。它通过结构化的 prompt、领域知识库和自动化脚本，让 Codex Agent 能够辅助用户完成两类任务：

- **GCC Pass 开发**：在 GCC 编译器中实现新的优化 pass
- **GCC Bug 修复**：诊断并修复 GCC 编译器中的 bug

设计参考 [Kernel Design Agents](https://github.com/mit-han-lab/kernel-design-agents)，但针对 GCC 编译器开发的特点做了深度适配。

---
## 第一部分：项目结构

```
gcc-workflow-agents/
│
├── prompts/                        ← Prompt 模板（用户改写后使用）
│   ├── gcc-pass-dev/
│   │   ├── main.md                 ← Pass 开发主 prompt
│   │   └── optimize.md             ← 可选：编译时间优化
│   └── gcc-bug-fix/
│       ├── triage.md               ← 问题定位：复现、分类、根因分析
│       ├── fix.md                  ← 开发修复：实现修复、验证
│       └── upstream.md             ← 上游补丁准备
│
├── skills/                         ← Codex 技能（Agent 的知识来源）
│   ├── GCCWiki/                    ← GCC 内部知识库（三层架构）
│   ├── gcc-skill/         ← 编译性能分析（诊断 playbook + helpers）
│   └── creduce-skill/              ← 测试用例简化
│
├── scripts/                        ← 验证和构建工具
│   ├── build-gcc.sh                ← GCC 构建脚本
│   ├── verify-pass.sh              ← Pass 验证脚本
│   ├── verify-bug-fix.sh           ← Bug 修复验证脚本
│   └── verify-records.py           ← 记录文件校验
│
├── docs/                           ← 文档
│   ├── usage-guide.md              ← 使用流程（含完整流程图）
│   ├── gap-analysis.md             ← 与 KDA 的差距分析
│   ├── gccwiki-architecture.md     ← GCCWiki 架构说明
│   ├── workflow-design.md          ← 工作流设计
│   └── upstream-checklist.md       ← 上游提交检查清单
│
├── CLAUDE.md                       ← Agent 行为指令
└── README.md                       ← 项目简介
```


## 第二部分：Agent 如何使用
### 2.1 Agent 的知识来源
Agent 在运行时通过以下渠道获取知识：

**GCCWiki 技能（自动触发）**
当对话内容涉及 GIMPLE、RTL、pass 开发、GCC 内部 API 等关键词时，Codex 自动加载 GCCWiki 技能。Agent 通过三层架构获取知识：
```
Layer 3: queries/          ← 自动生成索引，按 IR 级别/问题类型/技术分类
    │
    ▼
Layer 2: wiki/             ← 60 个合成知识页，含代码示例和交叉引用
    │
    ▼
Layer 1: sources/          ← 13 个消化后的 gccint 手册专题参考
```

**gcc-skill（性能分析时使用）**
Agent 需要解读 `-ftime-report` 输出或分析编译性能时，加载此技能获取：
- `-ftime-report` 指标含义和快速分析命令
- dump 文件对比方法
- perf 分析 cc1 的流程

**creduce-skill（测试用例简化时使用）**
Agent 在处理 bug 修复的测试用例简化阶段，使用此技能获取：
- interestingness 测试脚本模板
- CVise 的 GCC 专用 passes 配置

### 2.2 Agent 的工作流程

#### Pass 开发流程

Agent 收到用户粘贴的 prompt（用户已将 `main.md` 改写为自己的实际需求）后，按以下流程工作：
```
Step 1: 调研阶段
├── 读取 prompt 中的 Pass Information
├── 通过 GCCWiki 获取知识
│   ├── 阅读 queries/by-ir-level.md → 确定 IR 级别
│   ├── 阅读 wiki/techniques/gsi-iteration.md → 学习 GIMPLE 迭代
│   ├── 阅读 wiki/techniques/ssa-update.md → 学习 SSA 更新
│   ├── 阅读 wiki/components/passes.md → 学习 pass 注册
│   ├── 阅读 wiki/passes/<similar-pass>.md → 参考类似 pass
│   └── 阅读 sources/gccint-*.md → 查阅手册原文
├── 阅读 GCC 源码中类似 pass 的实现
└── 验证目标模式未被 match.pd 或已有 pass 覆盖

Step 2: 起草阶段
└── 编写 docs/draft.md
    ├── Design（模式识别、安全检查、SSA更新、pass排序）
    ├── Implementation Plan（文件清单、API 列表、测试策略）
    └── Open Questions

Step 3: 实现阶段（用户执行 /humanize:gen-plan 和 /humanize:start-rlcr-loop 后）
├── 创建/修改 GCC 源码文件
├── Quick 验证（每次修改后）：编译单文件 + 运行 + 检查 dump 输出
├── Standard 验证（功能稳定后）：运行 testsuite 子集
├── Full 验证（最终确认前）：bootstrap + 全量 testsuite
├── 记录 benchmark.csv 和 patch-log.jsonl
└── 按 Codex 审查意见修复问题
```

#### Bug 修复流程

Agent 收到用户粘贴的 `diagnose.md` 后：
```
Step 1: 复现与分类
├── 在 GCC trunk 上复现 bug
├── 验证 test oracle：确认是编译器 bug（不是 UB）
├── 用 -fdisable-* 二分定位出问题的 pass
├── 创建最小复现用例（手动或 C-Reduce/CVise）
└── 可选：bisect 找到引入 commit

Step 2: 根因分析与修复
├── 用 GDB 调试 cc1
├── 对比正确和错误编译的 dump 文件
├── 定位根因
└── 开发修复并验证

Step 3: 上游准备（粘贴 upstream.md 后）
├── 完整回归测试
├── 测试用例集成到 gcc/testsuite/
├── 撰写 ChangeLog
└── 格式化补丁
```

### 2.3 Agent 如何使用 GCCWiki

Agent 使用 GCCWiki 的三种路径：

**路径 1：导航式**
```
index.md → queries/by-{ir-level,problem,technique}.md → wiki 页面
```

例如：Agent 收到"写一个 GIMPLE pass"的任务 →
1. 读 `queries/by-ir-level.md` → 找到 GIMPLE 小节
2. 发现需要学习 GIMPLE 迭代 → 读 `wiki/techniques/gsi-iteration.md`
3. 发现需要了解 pass 注册 → 读 `wiki/components/passes.md`
4. 想参考 forwprop → 读 `wiki/passes/forwprop.md`
5. 需要手册原文 → 跟随 `sources: [gccint-pass-manager]` → 读 `sources/gccint-pass-manager.md`

**路径 2：脚本搜索**
```bash
python3 scripts/query.py "gsi_replace" --type technique --ir-level gimple
python3 scripts/get_page.py pass-ccp --follow-sources
python3 scripts/grep_wiki.py "gimple_build_assign"
```

**路径 3：交叉引用追踪**

从任意 wiki 页面：
- `related:` → 相关知识页面
- `sources:` → Layer 1 原始参考资料

### 2.4 Agent 如何使用验证脚本

```bash
# Quick 验证（每次代码修改后）
bash scripts/verify-pass.sh \
  --gcc ~/hgcc/build/gcc/xgcc \
  --test-file test.c \
  --expect-output "42"

# 检查 dump 文件
bash scripts/verify-pass.sh \
  --gcc ~/hgcc/build/gcc/xgcc \
  --test-file test.c \
  --dump-flag "-fdump-tree-mypass" \
  --dump-must-contain "Transformed"

# Standard 验证（功能稳定后）
bash scripts/verify-pass.sh \
  --gcc ~/hgcc/build/gcc/xgcc \
  --testsuite
```

---

## 第三部分：用户如何使用

### 3.1 前置准备

| 步骤 | 命令 | 说明 |
|------|------|------|
| 克隆仓库 | `git clone ...` | 克隆到本地，如 `~/gcc-workflow-agents` |
| 安装技能 | `ln -sfn .../skills/GCCWiki skills/GCCWiki` | 一次性操作 |
| 安装 Humanize | `/plugin install humanize@PolyArch` | 在 Codex 中执行 |
| 构建 GCC | `bash scripts/build-gcc.sh` | 首次构建 1-2 小时 |

### 3.2 完整使用流程（以 Pass 开发为例）

```
┌─────────────────────────────────────────────────────────────────┐
│ 步骤 1: 创建 GCC 工作区                                          │
├─────────────────────────────────────────────────────────────────┤
│ 👤 cd ~/hgcc && git worktree add ../hgcc-worktree master       │
│ 👤 cd ~/hgcc-worktree && codex                                │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ 步骤 2: 改写 Prompt                                             │
├─────────────────────────────────────────────────────────────────┤
│ 👤 打开 prompts/gcc-pass-dev/main.md                             │
│ 👤 替换示例内容为自己的实际需求：                                  │
│    • tree-canon → 你的 pass 名称                                 │
│    • x*2 → x+x → 你的 GIMPLE 变换模式                            │
│    • 插入位置 → 你的 pass 在 pipeline 中的正确位置                │
│    • 测试用例 → 你自己的测试文件                                  │
│ 👤 将改写后的 prompt 粘贴到 Codex 会话中                     │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ 步骤 3: Agent 调研 + 起草（自动）                                 │
├─────────────────────────────────────────────────────────────────┤
│ 🤖 Agent 自动执行：                                              │
│    • 通过 GCCWiki 调研 GIMPLE pass 怎么写                        │
│    • 参考现有类似 pass                                           │
│    • 编写 docs/draft.md 实现计划草案                             │
│                                                                  │
│ 👤 审查 draft.md，确认设计方向                                    │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ 步骤 4: 生成详细计划                                             │
├─────────────────────────────────────────────────────────────────┤
│ 👤 执行: /humanize:gen-plan                                     │
│                                                                  │
│ Humanize 读取 draft.md → 生成分步骤的实现任务列表                  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ 步骤 5: 实现与审查循环                                           │
├─────────────────────────────────────────────────────────────────┤
│ 👤 执行: /humanize:start-rlcr-loop                              │
│                                                                  │
│ 🤖 Agent 自动循环：                                              │
│    • 实现当前任务 → Quick 验证 → Codex 审查 → 修复              │
│    • 记录 benchmark.csv 和 patch-log.jsonl                      │
│    • 直到所有验收标准通过                                         │
│                                                                  │
│ 👤 随时可以介入提供指导或调整方向                                  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ 步骤 6: 最终验证                                                 │
├─────────────────────────────────────────────────────────────────┤
│ 🤖 Agent 执行：bootstrap + make check-gcc + aarch64 冒烟测试     │
│ 👤 审查最终补丁，决定是否提交上游                                  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ 步骤 7 (可选): 编译时间优化                                       │
├─────────────────────────────────────────────────────────────────┤
│ 仅在 pass 开销 >5% 总编译时间时才需要                             │
│ 👤 改写 prompts/gcc-pass-dev/optimize.md，粘贴到 Codex      │
│ 🤖 Agent 依次尝试：gate 收紧 → 提前退出 → 减少分析 → perf 热点    │
└─────────────────────────────────────────────────────────────────┘
```

### 3.3 用户在每个步骤的角色

| 步骤 | 用户做什么 | Agent 做什么 |
|------|-----------|-------------|
| **改写 prompt** | 👤 替换示例为自己的需求 | — |
| **粘贴 prompt** | 👤 粘贴到 Codex | — |
| **调研** | — | 🤖 通过 GCCWiki 学习相关知识 |
| **起草** | 👤 审查 draft.md | 🤖 编写 docs/draft.md |
| **生成计划** | 👤 执行 `/humanize:gen-plan` | — |
| **实现** | 👤 执行 `/humanize:start-rlcr-loop` | 🤖 写代码、验证、修复 |
| **最终审查** | 👤 审查补丁，决定是否提交 | 🤖 输出格式化补丁 |

### 3.4 用户必须手动执行的操作
1. `codex` — 启动 Codex 会话
2. **改写 prompt** — 将模板替换为自己的实际需求
3. **粘贴 prompt** — 将改写后的 prompt 粘贴到会话中
4. `/humanize:gen-plan` — 生成详细实现计划
5. `/humanize:start-rlcr-loop` — 启动实现循环
6. **审查最终补丁** — 决定是否提交

这些操作 Agent 不会自动执行——它们是有意设计的人工检查点。

### 3.5 Agent 自动执行的操作

1. **调研** — 通过 GCCWiki、GCC 源码、gccint 手册获取知识
2. **起草** — 编写 `docs/draft.md`
3. **实现** — 创建/修改 GCC 源码文件
4. **验证** — 按分层验证策略运行测试（Quick → Standard → Full）
5. **记录** — 写入 `benchmark.csv`、`patch-log.jsonl`
6. **修复** — 根据 Codex 审查意见修改代码

### 3.6 分层验证策略

| 层级 | 内容 | 耗时 | 何时运行 | 谁执行 |
|------|------|------|---------|--------|
| **Quick** | 单文件编译 + 运行 + dump 检查 | 30 秒 | 每次代码修改后 | 🤖 Agent 自动 |
| **Standard** | 相关 testsuite 子集 | 10-30 分钟 | 功能稳定后 | 🤖 Agent 自动 |
| **Full** | Bootstrap + 全量 testsuite + aarch64 | 2-4 小时 | 最终确认前 | 🤖 Agent 自动 |

Agent 必须严格按照 Quick → Standard → Full 的顺序执行，不能跳过。

### 3.7 产物位置

| 产物      | 位置                                    | 说明                    |
| ------- | ------------------------------------- | --------------------- |
| Pass 源码 | `~/hgcc-worktree/gcc/tree-ssa-xxx.cc` | 在 GCC 工作区中            |
| 实现草案    | `~/hgcc-worktree/docs/draft.md`       | Agent 编写              |
| 编译时间记录  | `~/hgcc-worktree/benchmark.csv`       | Agent 记录              |
| 补丁历史    | `~/hgcc-worktree/patch-log.jsonl`     | Agent 记录              |
| 格式化补丁   | `~/hgcc-worktree/*.patch`             | `git format-patch` 输出 |

所有产物在 GCC 源码工作区中，不在 gcc-workflow-agents 仓库中。

---

## 第四部分：核心设计决策

### 4.1 为什么 Pass 开发只有一个主 Prompt？

KDA（GPU 内核优化）使用三阶段（正确→快速→特化）是因为 GPU 内核的性能是核心目标。GCC Pass 开发不同：**正确性是核心目标**。一个正确但不够快的 pass 仍然可用；一个快但错误的 pass 是 bug。

因此 Pass 开发简化为：
- `main.md` — 实现正确的 pass（核心）
- `optimize.md` — 降低编译时间开销（可选，仅当开销 >5%）

### 4.2 为什么 Bug 修复合并了诊断和修复？

Bug 修复中，当你用 GDB 和 dump 文件定位到根因时，修复方案通常已经显而易见。把诊断和修复分成两个 prompt 是人为割裂了一个连续的过程。

### 4.3 为什么 Prompt 是模板而非成品？

KDA 的 prompt 是成型的——比赛有 5 个固定的 kernel，用户选一个粘贴即可。GCC Pass 开发的任务天然多样化：每次的 pass 名称、变换规则、pipeline 位置都不同。因此 prompt 提供结构骨架，用户填入自己的内容。


# 一些待确定的方案
- [x] 真的需要prompt模板吗？没有模板的话，怎么控制生成的plan来交给humanize做呢？尽可能让生成的plan详尽以满足我们的标准和需求，还是将我们的标准和需求固化到wiki和skill中，从而让每一round更不容易跑偏呢
	- [x] 目前去掉了模板，prompts下的文件已经很简洁了
- [ ] pass插入位置的skill已经完备了吗？
- [ ] gimple结构一致/语义一致怎么实现的？脚本能够实现多少工作
- [ ] 如何测试现在的workflow？
- [ ] gccanalysis应该改名：gccskill，里面存放gcc所需要的各种各样的skill才对，例如pass开发，bugfix，性能分析
- [ ] workflow的存放位置
	- [ ] KDA是一个完整的任务，即在KDA下工作，并且里面也包含了CLAUDE.md
	- [ ] KDA是agent自动读取prompts的，因为任务已经固定了。gccworkflow呢？gcc 任务是不固定的，该怎么设计prompt？需要用superpowers::brainstorm吗？prompt是用来生成humanize需要的plan的。 使用superpowers::brainstorm时也会参考gccwiki和gccskill生成docs/draft.md
		- [ ] 我觉得gcc-workflow应该拆成三部分
		- 生成docs/draft.md：需要参考gccwiki和gccskill生成humanize所需的docs/draft.md。
			- 触发方式："开发一个gcc pass"/“修复一个gcc bug“时触发此skill
		- gccwiki
		- gccskill