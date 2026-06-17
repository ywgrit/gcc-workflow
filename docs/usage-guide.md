# GCC Workflow Agents 使用流程

本文档以一个具体场景——在 `~/hgcc` 下已有 GCC 源码，要开发一个新的 GIMPLE 优化 pass——演示 GCC Workflow Agents 的完整使用流程。

---

## 关键概念：两个仓库的职责

| 仓库 | 位置 | 放什么 | 谁产生 |
|------|------|--------|--------|
| **gcc-workflow-agents** | `~/gcc-workflow-agents` | prompt 模板、GCCWiki 知识库、技能、验证脚本 | 人工维护 |
| **GCC 源码工作区** | `~/hgcc-worktree` | pass 源码、draft.md、benchmark.csv、patch-log.jsonl | **Agent 在 Claude Code 会话中产生** |

GCC Workflow Agents **不需要拷贝到 `~/hgcc` 下**。它独立存放，通过以下方式被引用：
- `SKILL.md` 和 `CLAUDE.md` 被 Claude Code 自动读取
- GCCWiki 等技能通过符号链接安装
- 验证脚本通过绝对路径调用

## 关键概念：Prompt 是模板，需要用户改写

`prompts/gcc-pass-dev/main.md` 里写的是一个**示例 pass**（名叫 `tree-canon`，把 `x*2` 变成 `x+x`）。这当然不是你真正要做的 pass。

Prompt 的作用是提供一个**结构骨架**。用户拿到后把自己的实际需求填进去。

**用户需要改写的内容**：

| 模板中的占位内容 | 你需要改成 |
|-----------------|-----------|
| `tree-canon` (example seed, replace with your actual pass) | 你的 pass 名称 |
| `x * 2` → `x + x` | 你要匹配和替换的实际 GIMPLE 模式 |
| `(x > y) \|\| (x < y)` → `x != y` | 你的第二个变换规则 |
| 插入在 pass_ccp 和 pass_forwprop 之间 | 你的 pass 在 pipeline 中的正确位置 |
| canon-mul2-1.c 等测试文件 | 你的测试用例 |

**不需要改的内容**（骨架部分）：
- 工作流结构（调研 → 实现 → 验证）
- draft.md 的结构模板
- 分层验证策略（Quick → Standard → Full）
- 使用 GCCWiki 调研、使用 verify-pass.sh 验证、记录 benchmark.csv 等要求
- `/humanize:gen-plan` → `/humanize:start-rlcr-loop` 的流程

---

## 前置条件

| 条件 | 说明 |
|------|------|
| GCC 源码 | `~/hgcc`，GCC trunk，已配置并构建 |
| GCC 构建目录 | 如 `~/hgcc/build` |
| GCC Workflow Agents | 克隆到 `~/gcc-workflow-agents` |
| Claude Code | 已安装 |
| Humanize 插件 | 已安装（`/plugin install humanize@PolyArch`） |
| GCCWiki 技能 | 已链接到 `~/.claude/skills/GCCWiki` |

---

## 第一步：环境准备

### 1.1 确认 GCC 构建可用

```bash
ls ~/hgcc/gcc/tree-ssa-forwprop.cc   # 应该存在
ls ~/hgcc/build/gcc/xgcc              # 编译器二进制
~/hgcc/build/gcc/xgcc --version       # 应输出 GCC trunk 版本号
```

如果尚未构建：

```bash
bash ~/gcc-workflow-agents/scripts/build-gcc.sh \
  --src ~/hgcc --build ~/hgcc/build --prefix /tmp/gcc-install \
  --bootstrap --languages c,c++
```

### 1.2 安装技能

```bash
ln -sfn ~/gcc-workflow-agents/skills/GCCWiki ~/.claude/skills/GCCWiki
ln -sfn ~/gcc-workflow-agents/skills/gcc-analysis-skill ~/.claude/skills/gcc-analysis-skill
ln -sfn ~/gcc-workflow-agents/skills/creduce-skill ~/.claude/skills/creduce-skill
```

这是一次性操作。之后 Claude Code 检测到对话涉及 GIMPLE/RTL/pass 开发等关键词时，自动加载对应技能。

### 1.3 创建 GCC 源码工作区

```bash
# 推荐：git worktree（共享 .git，快速创建）
cd ~/hgcc
git worktree add ../hgcc-worktree master
```

### 1.4 进入工作区，启动 Claude Code

```bash
cd ~/hgcc-worktree
claude
```

---

## 第二步：改写 Prompt 并粘贴

### 2.1 改写 main.md

打开 `~/gcc-workflow-agents/prompts/gcc-pass-dev/main.md`，把示例内容替换为自己的实际需求：
- Pass 名称（替换 `tree-canon`）
- 变换规则（替换 `x*2 → x+x`）
- 插入位置（确认在 pipeline 中的正确位置）
- 测试用例（用自己的测试文件）

### 2.2 粘贴到 Claude Code

将改写后的 prompt 粘贴到 Claude Code 会话中。

---

## 第三步：Agent 调研——GCCWiki 发挥作用

Agent 收到 prompt 后自动执行调研。以下是 GCCWiki 被使用的具体场景：

**场景 A：学习 GIMPLE pass 怎么写**

Agent 的思考路径：
1. "我要写一个 GIMPLE pass" → 读 `queries/by-ir-level.md` → GIMPLE 小节
2. 需要 GIMPLE 语句迭代 → 读 `wiki/techniques/gsi-iteration.md` — 得到 `FOR_EACH_BB_FN` + `gsi_replace` 的代码模式
3. 需要 SSA 更新 → 读 `wiki/techniques/ssa-update.md` — 得到 `update_stmt()` 和 `TODO_update_ssa` 的使用时机
4. 需要 pass 注册 → 读 `wiki/components/passes.md` — 得到 `pass_data` 结构、`passes.def` 注册方式

**场景 B：参考类似的现有 pass**

1. "我的 pass 插入在 pass_ccp 和 pass_forwprop 之间" → 读 `wiki/passes/ccp.md` 和 `wiki/passes/forwprop.md`
2. 了解它们的源码位置、注册方式、dump 标志
3. 通过 `related:` 字段发现相关技术页面

**场景 C：需要 gccint 手册原文**

wiki 页面不够详细时，通过 `sources:` 字段追踪到 Layer 1：
1. 读 `sources/gccint-pass-manager.md` — 完整 pass 列表和注册模式
2. 读 `sources/gccint-gimple.md` — GIMPLE 语句类型完整 API

**场景 D：用脚本搜索特定 API**

```bash
python3 ~/gcc-workflow-agents/skills/GCCWiki/scripts/query.py "gsi_replace" --type technique
```

---

## 第四步：编写实现草案 `docs/draft.md`

### 谁写？Agent 写

Agent 完成调研后，在 `~/hgcc-worktree/docs/draft.md` 中编写实现计划草案。

### draft.md 结构

```
docs/draft.md
├── Design
│   ├── Pattern Recognition Strategy   ← 如何匹配目标模式
│   ├── Transformation Legality Checks  ← 安全检查（副作用、volatile、类型）
│   ├── SSA Update Strategy             ← update_stmt + TODO_update_ssa
│   └── Pass Ordering                   ← 为什么在这个位置
├── Implementation Plan
│   ├── Files to create/modify          ← tree-ssa-xxx.cc, passes.def, Makefile.in
│   ├── Key GCC APIs                    ← gimple_stmt_iterator, gsi_replace, ...
│   └── Testing Strategy                ← 合成测试 + 开源 benchmark
└── Open Questions                       ← 待澄清的设计决策
```

---

## 第五步：生成详细计划

**用户手动执行**：

```
/humanize:gen-plan
```

Humanize 读取 `docs/draft.md`，生成分步骤的实现任务列表和验收标准。

⚠️ 必须用户手动调用，Agent 不会自动执行。

---

## 第六步：实现与审查循环

**用户手动启动**：

```
/humanize:start-rlcr-loop
```

Humanize 启动 RLCR 循环：

```
循环：
  1. Agent 实现当前任务（创建/修改 GCC 源码）
  2. Agent 运行 Quick 层验证（单文件编译 + 运行 + dump 检查）
  3. 功能稳定后运行 Standard 层验证（testsuite 子集）
  4. Codex 独立审查变更
  5. Agent 根据审查意见修复
  6. 记录 benchmark.csv 和 patch-log.jsonl
  7. 判断是否通过 → 继续下一个任务
```

### 分层验证策略

| 层级 | 内容 | 耗时 | 何时运行 |
|------|------|------|---------|
| **Quick** | 单文件编译 + 运行 + dump 检查 | 30 秒 | 每次代码修改后 |
| **Standard** | 相关 testsuite 子集 | 10-30 分钟 | 功能稳定后 |
| **Full** | Bootstrap + 全量 testsuite | 2-4 小时 | 最终确认前 |

**Agent 必须按此顺序验证，不能跳过 Quick 直接跑 Full。**

### 验证脚本

```bash
# Quick 层
bash ~/gcc-workflow-agents/scripts/verify-pass.sh \
  --gcc ~/hgcc/build/gcc/xgcc --test-file test.c --expect-output "42"

# 检查 dump 文件
bash ~/gcc-workflow-agents/scripts/verify-pass.sh \
  --gcc ~/hgcc/build/gcc/xgcc --test-file test.c \
  --dump-flag "-fdump-tree-canon" --dump-must-contain "Replaced"

# Standard 层
bash ~/gcc-workflow-agents/scripts/verify-pass.sh \
  --gcc ~/hgcc/build/gcc/xgcc --testsuite
```

### 过程记录

写入 `~/hgcc-worktree/`：

**benchmark.csv**：
```csv
commit,pass,total_time,pass_time,overhead_pct
abc123,tree-canon,12.34s,0.12s,0.97%
```

**patch-log.jsonl**：
```json
{"id":"patch-001","parent":null,"description":"Initial pass skeleton","status":"superseded"}
{"id":"patch-002","parent":"patch-001","description":"Add mul2 pattern","status":"current"}
```

---

## 第七步（可选）：编译时间优化

仅当 pass 的编译时间开销 >5% 总时间时才需要。

**改写** `prompts/gcc-pass-dev/optimize.md`，粘贴到 Claude Code。Agent 会：
1. 测量 baseline 编译时间
2. 依次尝试：gate 函数收紧 → 提前退出 → 减少冗余分析 → perf 热点修复
3. 每步记录 before/after 到 benchmark.csv

GCCWiki 在此阶段的使用：
- `wiki/techniques/pass-gating.md` — gate 函数优化
- `wiki/techniques/dump-output.md` — `-ftime-report` 解读
- `wiki/patterns/compile-time-regression.md` — 诊断流程

gcc-analysis-skill 在此阶段的使用：
- `ftime-report/key-metrics.md` — 指标解读
- `perf-profiling/profiling-cc1.md` — perf 分析 cc1

---

## Bug 修复流程

Bug 修复使用另一套 prompt：

1. **改写** `prompts/gcc-bug-fix/diagnose.md`，粘贴 → Agent 复现 → 分类 → 诊断 → 修复
2. **改写** `prompts/gcc-bug-fix/upstream.md`，粘贴 → Agent 准备上游补丁

GCCWiki 在 bug 修复中的使用：
- `wiki/patterns/ice-diagnosis.md` — ICE 诊断
- `wiki/patterns/pass-bisection.md` — pass 二分定位
- `wiki/techniques/debug-counter.md` — 调试计数器

creduce-skill 在 bug 修复中的使用：
- `templates/interestingness-ice.sh` — ICE 复现测试
- `templates/interestingness-wrong-code.sh` — 错误代码检测

---

## 完整流程图

```
👤 = 用户手动操作    🤖 = Agent 自动    📚 = GCCWiki    🔧 = 脚本    🔀 = Codex
```

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                         阶段 0：环境准备（一次性）                              │
├──────────────────────────────────────────────────────────────────────────────┤
│  👤 克隆 gcc-workflow-agents                                                 │
│  👤 安装技能: ln -sfn .../GCCWiki ~/.claude/skills/GCCWiki                   │
│  👤 安装 Humanize: /plugin install humanize@PolyArch                         │
│  👤 确认 GCC 构建: ~/hgcc/build/gcc/xgcc --version                           │
│  👤 创建工作区: cd ~/hgcc && git worktree add ../hgcc-worktree               │
│  👤 cd ~/hgcc-worktree && claude                                             │
└──────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│                     Pass 开发：调研与草案                                      │
├──────────────────────────────────────────────────────────────────────────────┤
│  👤 改写 prompts/gcc-pass-dev/main.md 为自己的实际需求                         │
│  👤 粘贴改写后的 prompt 到 Claude Code                                        │
│                         │                                                    │
│                         ▼                                                    │
│  🤖 Agent 调研                                                                 │
│     ├──→ 📚 index.md → queries/by-ir-level.md → GIMPLE                       │
│     │    ├── 📚 wiki/techniques/gsi-iteration.md   (语句迭代模式)             │
│     │    ├── 📚 wiki/techniques/ssa-update.md      (SSA 更新)                 │
│     │    └── 📚 wiki/components/passes.md           (pass 注册)               │
│     ├──→ 📚 wiki/passes/ccp.md, forwprop.md         (参考类似 pass)           │
│     └──→ 📚 sources/gccint-pass-manager.md          (gccint 原文)             │
│                         │                                                    │
│                         ▼                                                    │
│  🤖 Agent 编写 docs/draft.md（在 ~/hgcc-worktree/docs/）                      │
└──────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│                     生成计划 & 实现循环                                        │
├──────────────────────────────────────────────────────────────────────────────┤
│  👤 /humanize:gen-plan                                                       │
│  👤 /humanize:start-rlcr-loop                                                │
│                         │                                                    │
│                         ▼                                                    │
│  ┌─────────────────────────────────────────────────────────────┐             │
│  │  RLCR 循环（自动迭代）                                        │             │
│  │                                                               │             │
│  │  🤖 实现当前任务 → 修改 gcc/tree-ssa-xxx.cc, passes.def 等    │             │
│  │     │                                                         │             │
│  │     ├── 📚 按需查阅 wiki/techniques/ (代码模式、API 用法)      │             │
│  │     │                                                         │             │
│  │     ├── 🔧 Quick 层验证 (30秒)                                 │             │
│  │     │    verify-pass.sh --test-file --expect-output           │             │
│  │     │                                                         │             │
│  │     ├── 🔧 Standard 层验证 (功能稳定后)                        │             │
│  │     │    verify-pass.sh --testsuite                          │             │
│  │     │                                                         │             │
│  │     ├── 🔀 Codex 独立审查                                     │             │
│  │     │                                                         │             │
│  │     ├── 🤖 修复审查发现的问题                                   │             │
│  │     │                                                         │             │
│  │     └── 🤖 记录 benchmark.csv, patch-log.jsonl                │             │
│  │                                                               │             │
│  │  判断: 所有验收通过？                                           │             │
│  │    ├── 否 → 继续循环                                           │             │
│  │    └── 是 → 完成                                               │             │
│  └─────────────────────────────────────────────────────────────┘             │
│                                                                               │
│  🤖 🔧 Full 层验证（最终确认前）: bootstrap + make check-gcc（2-4小时）        │
└──────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│                   (可选) 编译时间优化                                           │
├──────────────────────────────────────────────────────────────────────────────┤
│  仅在 pass 开销 >5% 时使用                                                     │
│                                                                               │
│  👤 改写 prompts/gcc-pass-dev/optimize.md，粘贴                                │
│                         │                                                    │
│                         ▼                                                    │
│  🤖 依次尝试: gate 收紧 → 提前退出 → 减少分析 → perf 热点                      │
│     ├──→ 📚 wiki/techniques/pass-gating.md                                   │
│     └──→ 📚 gcc-analysis-skill: ftime-report, perf-profiling                 │
│                         │                                                    │
│                         ▼                                                    │
│  👤 /humanize:gen-plan                                                       │
│  👤 /humanize:start-rlcr-loop                                                │
│                         │                                                    │
│                         ▼                                                    │
│  🤖 每步记录 benchmark.csv 中的 before/after                                  │
└──────────────────────────────────────────────────────────────────────────────┘
```

### 用户手动操作汇总

| 步骤 | 操作 | 说明 |
|------|------|------|
| 环境准备 | `git clone`、`ln -sfn`、`/plugin install` | 一次性 |
| 创建工作区 | `git worktree add`、`cd`、`claude` | 每次任务 |
| Pass 开发 | **改写** `main.md`，**粘贴** 到 Claude Code | 启动调研 |
| Pass 开发 | **执行** `/humanize:gen-plan` | 生成详细计划 |
| Pass 开发 | **执行** `/humanize:start-rlcr-loop` | 启动实现循环 |
| 编译时间优化 | **改写** `optimize.md`，**粘贴** | 可选，仅当开销大时 |
| Bug 修复 | **改写** `diagnose.md`，**粘贴** | 诊断 + 修复 |
| Bug 修复 | **改写** `upstream.md`，**粘贴** | 上游准备 |
| 最终 | **审查**补丁，**决定**是否提交 | Agent 不自动提交 |

---

## 附录：目录结构速查

```
~/
├── hgcc/                              ← GCC 原始源码（不动）
│
├── hgcc-worktree/                     ← GCC 工作区（Agent 在此工作）
│   ├── gcc/tree-ssa-xxx.cc           ← 新 pass 源码（Agent 创建）
│   ├── build/                         ← 构建目录
│   ├── docs/draft.md                  ← 实现计划草案（Agent 创建）
│   ├── benchmark.csv                  ← 编译时间记录（Agent 创建）
│   └── patch-log.jsonl                ← 补丁 DAG（Agent 创建）
│
├── gcc-workflow-agents/               ← 工作流定义仓库
│   ├── CLAUDE.md                      ← Agent 行为指令
│   ├── prompts/
│   │   ├── gcc-pass-dev/
│   │   │   ├── main.md                ← Pass 开发主 prompt
│   │   │   └── optimize.md            ← 编译时间优化（可选）
│   │   └── gcc-bug-fix/
│   │       ├── diagnose.md            ← 诊断 + 修复
│   │       └── upstream.md            ← 上游准备
│   ├── skills/
│   │   ├── GCCWiki/                   ← GCC 知识库（89 文件）
│   │   ├── gcc-analysis-skill/        ← 编译性能分析
│   │   └── creduce-skill/             ← 测试用例简化
│   └── scripts/                       ← 验证工具
│
└── .claude/skills/                     ← 技能符号链接
    ├── GCCWiki → ~/gcc-workflow-agents/skills/GCCWiki
    ├── gcc-analysis-skill → ...
    └── creduce-skill → ...
```
