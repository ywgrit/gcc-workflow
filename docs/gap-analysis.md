# GCC Workflow Agents 差距分析与改进方案

## 概述

GCC Workflow Agents 在架构层面参考了 Kernel Design Agents（KDA），但两个项目的领域本质差异巨大——KDA 做 GPU 内核优化，GCC Workflow Agents 做编译器 pass 开发和 bug 修复。本文档全面分析两个项目的差异，识别 GCC Workflow Agents 中的设计问题，并提出改进方案。

---

## 第一部分：两个领域的本质差异

| 维度          | GPU 内核优化 (KDA)              | GCC Pass 开发                                   | GCC Bug 修复               |
| ----------- | --------------------------- | --------------------------------------------- | ------------------------ |
| **修改什么**    | 一个独立的 .cu/.py 文件（200-2000行） | 编译器本身（修改 GCC 源码树中的多个文件）                       | 编译器本身（通常几行到几十行）          |
| **正确性定义**   | 输出数值在容差范围内                  | 不能错误编译任何合法程序                                  | 修掉 bug 且不引入新 bug         |
| **正确性验证**   | 跑 benchmark，对比输出（秒到分钟）      | Bootstrap + 10万+ 测试用例（小时）                     | Bootstrap + 回归测试（分钟到小时）  |
| **编译/测试周期** | 秒级（编译一个 kernel）             | **小时级**（GCC bootstrap 2-4小时）                  | 分钟到小时级                   |
| **优化目标**    | 单一：降低延迟/提高吞吐量               | **可选**：降低编译时间开销 或 提高生成代码质量                    | 无（修 bug 不引入回归即可）         |
| **标准测试平台**  | flashinfer-bench（开箱即用）      | 无——用户自己搭建 GCC 构建环境                            | 无                        |
| **标准数据集**   | 下载即可（19 个 workload UUID）    | 无——用户自己找 benchmark                            | 无——用户提供 bug 复现用例         |
| **迭代速度**    | 5-15 分钟一个循环                 | **数小时**一个循环（如果需要 bootstrap）                   | 30 分钟到数小时                |
| **入门门槛**    | 需要 CUDA 知识                  | 需要理解 GIMPLE IR、SSA、pass manager、200+ pass 的交互 | 需要 GDB、dump 文件、bisect 技能 |

---

## 第二部分：三阶段映射问题

### 2.1 KDA 的三阶段（GPU 内核优化）

```
Phase 1: 写出正确版本      → 跑 8 个代表性 workload，输出在容差范围内
Phase 2: 性能优化          → NCU profiling → 找到瓶颈 → 用硬件特性降低延迟
Phase 3: shape 特化        → 分析不同 seq_len 的表现 → 针对不同 shape 分组优化
```

每个阶段有明确的、可度量的目标。Phase 1→2→3 是递增的：先正确，再快，再针对不同场景特化。

### 2.2 GCC Pass 开发的三阶段（当前设计）

```
Phase 1: 写出正确版本      → 需要 bootstrap + 全量 testsuite 通过（小时级）
Phase 2: 性能优化          → 优化什么？编译时间？还是生成的代码质量？两个不同方向
Phase 3: "程序类别特化"    → 编译器 pass 不应该针对特定程序特化！
```

### 2.3 问题分析

**问题 1：Phase 1 的"正确"验证太重**

GPU kernel 的正确性验证是"跑 8 个 workload，输出在容差范围内"——秒级完成。GCC pass 的正确性验证是"bootstrap GCC + make check-gcc 无回归"——需要几小时。而且一旦失败，debug 极其困难（可能是你的 pass 错误编译了某个 GCC 自身的源文件，或者某个已有测试用例的输出变了）。

**问题 2：Phase 2 的双目标模糊**

GPU kernel 的 Phase 2 只有一个目标：降低延迟。GCC pass 的 Phase 2 有两个可能互相矛盾的目标：
- 降低 pass 自身的编译时间开销
- 提高 pass 生成的代码质量

降低编译时间可能意味着少做分析、少做变换——这可能导致代码质量下降。Prompt 里没有明确这个优先级。

**问题 3：Phase 3 的"特化"对编译器 pass 无意义**

GPU kernel 的 shape 特化是合理的——seq_len=1 和 seq_len=14107 需要完全不同的 kernel 策略。但编译器 pass 不应该"针对某些程序类别特化"——一个好的编译器 pass 应该对所有合法程序都正确且有效。GCC 社区也不会接受一个"对 CoreMark 特化"的 pass。

**结论：GCC Pass 开发不需要三个 Phase。大多数 pass 开发只需要保证正确性，Phase 2 的编译时间优化是可选的额外工作，Phase 3 的"特化"不适用。**

### 2.4 GCC Bug 修复的三阶段（当前设计）

```
Phase 1: 复现、分类、最小化    → 合理，bug 修复的第一步就是精确理解 bug
Phase 2: 根因分析 + 开发修复    → 合理，但根因分析和修复通常是一体的
Phase 3: 回归测试 + 上游准备    → 合理
```

Bug 修复的三阶段比 pass 开发的更自然。但有一个问题：**Phase 1 和 Phase 2 的边界很模糊**。当你用 GDB 和 dump 文件定位到根因时，修复方案通常已经显而易见了。可以考虑合并 Phase 1 和 Phase 2。

---

## 第三部分：RLCR 循环的可行性

### 3.1 迭代速度对比

| | KDA（GPU 内核） | GCC Pass 开发 |
|---|---|---|
| 修改代码 | 分钟 | 分钟到小时 |
| 增量编译 | 秒 | 分钟（cc1 重编译） |
| 跑测试 | 分钟（8 个 workload） | 分钟到小时（testsuite 子集到全量） |
| Bootstrap | 不需要 | **2-4 小时** |
| 完整循环 | 5-15 分钟 | **数小时** |

GCC pass 开发中，如果每次迭代都跑 bootstrap + 全量 testsuite，一个 RLCR 循环可能需要半天。这在实际使用中是不可行的。

### 3.2 解决方案：分层验证（AC-7 已定义但未强制）

| 验证层级 | 内容 | 耗时 | 何时使用 |
|---------|------|------|---------|
| **快速层** | 单文件编译 + 运行 + dump 检查 | 30 秒 | 每次代码修改后 |
| **标准层** | 相关 testsuite 子集 | 10-30 分钟 | 功能稳定后 |
| **完整层** | Bootstrap + 全量 testsuite | 2-4 小时 | Phase 结束前 |

Prompt 中应该强制执行这个分层策略：Agent 在快速层通过之前不允许跑完整层。

---

## 第四部分：Skills 生态差距

| Skill        | KDA 状态                               | GCC 状态                               | 差距         |
| ------------ | ------------------------------------ | ------------------------------------ | ---------- |
| **知识库**      | KernelWiki：2265 页面，2179 PR 参考，完整查询脚本 | GCCWiki：60 页面，12 个 source 参考，5 个查询脚本 | 规模差距大但架构对齐 |
| **分析 Skill** | ncu-report-skill：有实际内容，能解读 NCU 报告    | gcc-analysis-skill：只有目录结构规格          | ❌ **不存在**  |
| **简化 Skill** | 无（不需要）                               | creduce-skill：只有目录结构规格               | ❌ **不存在**  |

**gcc-analysis-skill 的缺失是严重问题。** KDA 的 Phase 2 严重依赖 ncu-report-skill 解读性能数据。GCC 的 Phase 2 同样需要解读 `-ftime-report` 输出、perf 数据、callgrind 报告——但没有对应的 skill。

**creduce-skill 的缺失影响 bug 修复流程。** Bug 修复的 Phase 1 需要创建最小复现用例——creduce-skill 应该提供 interestingness 测试模板和 CVise 配置。

---

## 第五部分：用户准备工作差距

### KDA 用户准备（约 30 分钟）

1. 克隆 KDA 仓库
2. `uv sync`（自动安装所有依赖）
3. 下载 dataset（一个脚本）
4. 从 starter kit 创建工作区
5. 粘贴 prompt → 开始

### GCC 用户准备（约 2-4 小时首次）

1. 克隆 GCC 源码（git clone gcc.gnu.org — 大仓库，慢）
2. 配置并构建 GCC（1-2 小时首次构建）
3. 确认构建可用
4. 克隆 gcc-workflow-agents
5. 安装 GCCWiki
6. 安装 Humanize
7. 改写 prompt
8. 创建工作区
9. 粘贴 prompt → 开始

**GCC 的首次构建本身就是一道门槛**，文档应该诚实说明。

---

## 第六部分：改进方案

### 6.1 Pass 开发：从三阶段简化为单阶段 + 可选优化

**核心理念**：Pass 开发的首要且通常是唯一目标是**正确性**。编译时间优化是可选的额外工作。

**新结构**：

```
prompts/gcc-pass-dev/
├── main.md              ← 主 prompt：实现正确的 pass
└── optimize.md          ← 可选 prompt：编译时间优化（仅在需要时使用）
```

**main.md 的工作流**：

```
粘贴 main.md（用户已改写为自己的 pass 需求）
  → Agent 调研（GCCWiki）
  → Agent 写 docs/draft.md
  → /humanize:gen-plan
  → /humanize:start-rlcr-loop
    → 快速层验证（每次修改）
    → 标准层验证（功能稳定后）
    → 完整层验证（最终确认）
```

**optimize.md 仅在有编译时间要求时使用**：如果用户的 pass 引入的编译时间开销超过可接受范围，才使用 optimize.md 进行针对性的编译时间优化。

### 6.2 Bug 修复：合并 Phase 1 和 Phase 2

**新结构**：

```
prompts/gcc-bug-fix/
├── diagnose.md          ← 诊断 + 修复（合并原 Phase 1 + Phase 2）
└── upstream.md          ← 回归测试 + 上游准备（原 Phase 3）
```

**合并理由**：Bug 修复中，当你定位到根因时，修复方案通常已经显而易见。把诊断和修复分成两个 Phase 是人为割裂了一个连续的过程。

### 6.3 补齐缺失的 Skills

#### gcc-analysis-skill 最小可用版本

在 `skills/` 下创建 `gcc-analysis-skill/`，至少包含：

```
gcc-analysis-skill/
├── SKILL.md                          ← Codex 技能入口
├── ftime-report/
│   └── key-metrics.md                ← -ftime-report 关键指标解读
│       - 各列含义（usertime, wall time, mem ggc, overhead）
│       - 快速分析一行命令
│       - 什么算"异常"（pass >5% 总时间、GGC 内存尖峰）
│       - 跨版本对比方法
├── dump-files/
│   ├── tree-dumps.md                 ← -fdump-tree-* 解读
│   └── diffing-dumps.md              ← 跨版本 dump 对比
└── perf-profiling/
    └── flame-graphs.md               ← 用 perf 分析 cc1
```

#### creduce-skill 最小可用版本

```
creduce-skill/
├── SKILL.md                          ← Codex 技能入口
├── templates/
│   ├── interestingness-ice.sh        ← ICE 复现模板
│   └── interestingness-wrong-code.sh ← 错误代码复现模板
└── gcc-specific/
    └── ice-reduction.md              ← GCC ICE 专用的 CVise 策略
```

### 6.4 分层验证强制化

在 prompt 中明确要求：

```
验证顺序（Agent 必须遵守）：
1. 快速层：每次代码修改后，编译单文件 + 运行 + 检查 dump 输出
   → 通过后才能进入下一层
2. 标准层：功能稳定后，运行相关 testsuite 子集
   → 通过后才能进入下一层
3. 完整层：Phase 结束前，bootstrap + 全量 testsuite
```

### 6.5 改进后的完整目录结构

```
gcc-workflow-agents/
├── prompts/
│   ├── README.md                     ← Prompt 使用说明 + 改写指南
│   ├── gcc-pass-dev/
│   │   ├── main.md                   ← 主 prompt：实现正确的 pass
│   │   └── optimize.md               ← 可选：编译时间优化
│   └── gcc-bug-fix/
│       ├── diagnose.md               ← 诊断 + 修复
│       └── upstream.md               ← 回归测试 + 上游准备
│
├── skills/
│   ├── GCCWiki/                      ← GCC 知识库（89 文件，完整）
│   ├── gcc-analysis-skill/           ← 编译性能分析（待实现）
│   │   ├── SKILL.md
│   │   ├── ftime-report/
│   │   ├── dump-files/
│   │   └── perf-profiling/
│   ├── creduce-skill/                ← 测试用例简化（待实现）
│   │   ├── SKILL.md
│   │   ├── templates/
│   │   └── gcc-specific/
│   └── README.md
│
├── scripts/
│   ├── build-gcc.sh
│   ├── verify-pass.sh
│   ├── verify-bug-fix.sh
│   └── verify-records.py
│
├── docs/
│   ├── usage-guide.md                ← 使用流程（已修正）
│   ├── gap-analysis.md               ← 本文档
│   ├── gccwiki-architecture.md
│   ├── workflow-design.md
│   └── upstream-checklist.md
│
├── CLAUDE.md
├── README.md
└── .gitignore
```

### 6.6 改进优先级

| 优先级 | 改进项 | 工作量 | 影响 |
|--------|--------|--------|------|
| **P0** | Pass 开发从 3 phase 简化为 main + optional optimize | 小（重写 prompt） | 核心架构修正 |
| **P0** | Bug 修复合并 Phase 1+2 | 小（重写 prompt） | 核心架构修正 |
| **P0** | 删除 `docs/gccint.md`（与 `sources/gccint.md` 重复） | 极小 | 清理垃圾 |
| **P0** | 清理 `docs/` 下未引用的 PNG 文件 | 极小 | 清理垃圾 |
| **P1** | 补齐 gcc-analysis-skill（最小可用版） | 中（写 4-5 个页面） | 解除 Phase 2 的关键依赖 |
| **P1** | 补齐 creduce-skill（最小可用版） | 中（写 3-4 个文件） | 解除 Bug 修复流程的关键依赖 |
| **P1** | Prompt 中强制分层验证策略 | 小（修改 prompt） | 让 RLCR 循环实际可用 |
| **P1** | 更新 CLAUDE.md 反映新工作流 | 小 | Agent 行为一致性 |
| **P1** | 更新 skills/README.md 反映 GCCWiki 现状（60页） | 小 | 文档一致性 |
| **P2** | 更新 workflow-design.md 或标记为历史 | 中 | 文档一致性 |
| **P2** | 更新 usage-guide.md 反映新 prompt 结构 | 小 | 文档一致性 |
| **P2** | 添加 prompt 改写指南（哪些必须改/建议改/不要改） | 小 | 用户体验 |
| **P3** | 将 skill 规格从 skills/README.md 移到各自 skill 目录 | 小 | 结构清晰 |
| **P3** | 提交所有未跟踪的 GCCWiki 扩展文件 | 小 | 版本控制 |

---

## 第七部分：其他发现的问题

### 7.1 gccint.md 重复存储

`docs/gccint.md` 和 `skills/GCCWiki/sources/gccint.md` 是完全相同的文件（64,490 行，各约 3MB）。原始文件在 `docs/` 下，后来拷贝到 `sources/` 但原始文件未删除。应删除 `docs/gccint.md`。

### 7.2 未引用的 PNG 文件

`docs/` 下有 `humanize_gcc_workflow.png` 和 `humanize_kernel_agent_loop.png`（各 1717×916px），未被任何文档引用。应删除或加入 `.gitignore`。

### 7.3 大量未跟踪文件未提交

git status 显示 30+ 个未跟踪文件——GCCWiki 扩展的新页面、sources、scripts 均未提交。

### 7.4 skills/README.md 内容过时

GCCWiki 描述仍然是旧 30 页结构，未反映扩展到 60 页的现状。gcc-analysis-skill 和 creduce-skill 仍标注为"规格说明"。

### 7.5 workflow-design.md 内容过时

包含旧的三阶段语义（Phase 2 "Bifurcated optimization"、Phase 3 "Program-category specialization"）、旧 GCCWiki 描述（"4 concrete entries"）、旧文件引用（`gimple/pass-walkthrough.md` 等已删除文件）。

### 7.6 CLAUDE.md 引用不存在的 skill

第 8 行引用 `gcc-analysis-skill` 但该 skill 尚不存在。第 14 步要求记录 `-ftime-report`、perf、callgrind——对 pass 开发主流程是多余的。

### 7.7 缺少 prompt 改写指南

没有文档告诉用户：
- 哪些部分必须改（pass 名称、变换规则、测试用例）
- 哪些部分建议改（插入位置、IR 级别）
- 哪些部分不需要改（验收标准、工作流要求）
- 改写后应达到什么标准才算"够具体"
