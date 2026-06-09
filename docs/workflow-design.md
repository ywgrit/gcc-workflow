# GCC Workflow Agents — 用途与使用方式

## 概述

GCC Workflow Agents 是一套**借鉴 Kernel Design Agents（MLSys 2026）方法论** 的 AI agent 驱动工作流，用于：

1. **GCC Pass 开发** — 从零开发一个新的 GCC 优化/分析 pass
2. **GCC Bug 修复** — 对 GCC 编译器的 bug 进行定位、分析和修复

核心理念：将 GCC 工具链开发中的「研究→实现→Profiling→迭代→上游化」流程，通过 **结构化 prompt + Humanize agent 循环 + 领域 skill** 实现自动化驱动。

---

## 1. 与 Kernel Design Agents 的对应关系

Kernel Design Agents 成功地在 MLSys 2026 NVIDIA 赛道中取得了 MoE 第 1、DSA 第 2、GDN 第 3 的成绩。GCC Workflow 对其方法论进行了领域迁移：

| 维度 | Kernel Design Agents | GCC Workflow Agents |
|---|---|---|
| **优化对象** | GPU kernel（CUDA/Triton） | GCC pass / bug fix patch |
| **目标硬件** | NVIDIA B200 (Blackwell) | x86_64 / aarch64 CPU |
| **基准平台** | flashinfer-bench | GCC testsuite + SPEC CPU |
| **性能分析** | NCU (Nsight Compute) | `-ftime-report`, perf, callgrind |
| **知识库** | KernelWiki (GPU 内核知识) | gcc-internals-skill (GCC 内部知识) |
| **分析技能** | ncu-report-skill | gcc-analysis-skill |
| **专用技能** | — | creduce-skill (测试用例简化) |
| **编排框架** | Humanize (gen-plan + RLCR loop) | Humanize (gen-plan + RLCR loop) |
| **三阶段流水线** | Phase 1→2→3 | Phase 1→2→3 |

### 核心架构图

```
┌─────────────────────────────────────────────────────────┐
│                    GCC Workflow Agents                    │
├─────────────────────────────────────────────────────────┤
│  Prompts (prompts/)        Skills (skills/)              │
│  ┌─────────────────┐      ┌──────────────────────┐      │
│  │ gcc-pass-dev/    │      │ gcc-internals-skill  │      │
│  │  phase1.md       │      │  (GCC 内部知识库)     │      │
│  │  phase2.md       │      ├──────────────────────┤      │
│  │  phase3.md       │      │ gcc-analysis-skill   │      │
│  ├─────────────────┤      │  (编译性能分析)        │      │
│  │ gcc-bug-fix/     │      ├──────────────────────┤      │
│  │  phase1.md       │      │ creduce-skill        │      │
│  │  phase2.md       │      │  (测试用例简化)        │      │
│  │  phase3.md       │      └──────────────────────┘      │
│  └─────────────────┘                                     │
│                                                          │
│  Scripts (scripts/)       Humanize (外部插件)              │
│  ┌─────────────────┐      ┌──────────────────────┐      │
│  │ build-gcc.sh    │      │ /humanize:gen-plan   │      │
│  │ verify-pass.sh  │      │ /humanize:start-     │      │
│  │ verify-bug-fix.sh│     │   rlcr-loop          │      │
│  └─────────────────┘      └──────────────────────┘      │
└─────────────────────────────────────────────────────────┘
```

---

## 2. 用途

### 2.1 GCC Pass 开发

从零开发一个新的 GCC 优化或分析 pass。典型场景：

- **新的 GIMPLE 优化 pass**：如代数简化、死代码消除、循环变换
- **新的 RTL 优化 pass**：如指令合并、寄存器分配改进
- **新的 IPA 分析 pass**：如跨过程常量传播、函数属性分析

适用对象：
- 编译器研究者需要快速原型验证一个优化想法
- GCC 贡献者需要系统化地开发一个新 pass
- 学生/研究人员学习 GCC pass 开发的最佳实践

### 2.2 GCC Bug 修复

系统化地定位、分析、修复 GCC 编译器缺陷。典型场景：

- **ICE (Internal Compiler Error)**：编译器崩溃
- **Wrong Code**：生成错误的目标代码
- **Rejects-Valid**：合法代码被拒绝编译
- **Accepts-Invalid**：非法代码被接受
- **Compile-Time Hang**：编译器无限循环或超时

适用对象：
- GCC 开发者处理 Bugzilla 报告
- 需要高效定位 GCC bug 的研究人员

---

## 3. 三阶段流水线详解

### 3.1 GCC Pass 开发流程

```
Phase 1 ──────────► Phase 2 ──────────► Phase 3
  研究 & 正确性      性能迭代             生产就绪
```

#### Phase 1 — 研究与正确性

**目标**：理解 GCC 内部机制，产出一个正确可工作的 pass。

```
Agent 任务：
  ├── 阅读 GCC internals 文档 (gccint.texi)
  ├── 研究类似 pass 的源码 (tree-ssa-*.cc / rtl-*.cc)
  ├── 理解 pass manager 的生命周期和注册机制
  ├── 写出第一版 pass 实现
  ├── 验证 bootstrap 和 make check-gcc 无回归
  └── 在微测试上验证正确性
```

**交付物**：
- 可编译、可注册的 pass 代码
- `docs/draft.md` — 设计文档
- 第一个正确的 `patch-log.jsonl` 候选

#### Phase 2 — 性能迭代

**目标**：系统性优化 pass 的编译时间开销和生成代码质量。

```
Agent 任务：
  ├── 使用 -ftime-report 分析编译时间分布
  ├── 使用 perf 识别 cc1 热点函数
  ├── 使用 callgrind/massif 分析内存行为
  ├── 探索优化方向（算法复杂度、内存分配、提前退出）
  ├── 每个方向最多 5 次迭代
  └── 记录 before/after 数据
```

**优化方向**：

| 类别 | 具体方向 |
|---|---|
| 编译时间 | 算法复杂度、内存池化、提前 gate、缓存复用 |
| 代码质量 | 模式覆盖度、别名分析精度、pass 排序、迭代次数 |
| 工程质量 | debug counter、dump 文件、`--param` 调优参数 |

**交付物**：
- `benchmark.csv` — 编译时间和运行时性能记录
- `profile/` — 性能分析 traces
- 更新的 `patch-log.jsonl`

#### Phase 3 — 生产就绪

**目标**：目标架构特化、交互测试、上游补丁准备。

```
Agent 任务：
  ├── x86_64 / aarch64 目标特化
  ├── 与相邻 pass 的交互测试 (-fdisable-*)
  ├── 边界情况覆盖 (volatile, asm, setjmp, LTO)
  ├── -Os / -O3 行为验证
  ├── 集成测试用例到 gcc/testsuite/
  └── 准备 upstream patch (changelog + 文档)
```

**交付物**：
- 可直接提交 upstream 的格式化 patch
- 完整的 testsuite 集成
- `docs/draft.md` 最终版本

### 3.2 GCC Bug 修复流程

```
Phase 1 ──────────► Phase 2 ──────────► Phase 3
  复现 & 分类      根因 & 修复        回归测试 & 上游
```

#### Phase 1 — 复现与分类

- 在 trunk 上确认 bug
- 定位触发条件（优化级别、flags、pass）
- 生成最小测试用例（手动或 C-Reduce）
- 可选：git bisect 定位引入 commit

#### Phase 2 — 根因与修复

- 收集诊断数据（GDB backtrace、dump files、diff）
- 分析根因（missing check / pattern error / type error / alias bug / ...）
- 开发修复
- 在最小测试用例上验证

#### Phase 3 — 回归测试与上游

- 完整 testsuite 回归测试
- 交叉目标验证（aarch64）
- 测试用例集成到 gcc/testsuite/
- 准备 upstream patch（changelog + 格式）
- 可选：提交到 gcc-patches / Bugzilla

---

## 4. 使用方式

### 4.1 环境搭建

#### 前置条件

- Linux 机器（推荐 Ubuntu 22.04+ / Debian 12+）
- GCC 编译依赖：`build-essential`, `flex`, `bison`, `libgmp-dev`, `libmpfr-dev`, `libmpc-dev`, `libisl-dev`, `texinfo`
- Claude Code + Humanize 插件
- (推荐) C-Reduce / CVise（用于 bug 修复的测试用例简化）

#### Step 1: 安装系统依赖

```bash
# Debian/Ubuntu
sudo apt install -y build-essential flex bison \
  libgmp-dev libmpfr-dev libmpc-dev libisl-dev texinfo \
  autoconf automake libtool dejagnu

# 可选：C-Reduce 和 CVise
sudo apt install -y creduce cvise
```

#### Step 2: 构建 GCC

```bash
cd gcc-workflow
bash scripts/build-gcc.sh --bootstrap
```

这会：
- 克隆 GCC trunk 到 `/tmp/gcc-src`
- 配置开发选项（`--enable-checking=yes`）
- 执行 3-stage bootstrap build
- 安装到 `/tmp/gcc-install`

#### Step 3: 安装 Skills

```bash
# 将 skill 仓库克隆到 Claude Code skills 目录
mkdir -p ~/.claude/skills

# gcc-internals-skill
git clone git@github.com:<your-org>/gcc-internals-skill.git \
  ~/.claude/skills/gcc-internals-skill

# gcc-analysis-skill
git clone git@github.com:<your-org>/gcc-analysis-skill.git \
  ~/.claude/skills/gcc-analysis-skill

# creduce-skill
git clone git@github.com:<your-org>/creduce-skill.git \
  ~/.claude/skills/creduce-skill
```

> 注：skill 仓库需要自行创建。详细设计见 `skills/README.md`。在 skill 仓库就绪前，agent 可以依赖 GCC 源码树中的文档和直接执行的分析命令进行工作。

### 4.2 GCC Pass 开发流程

#### Step 1: 选择 Pass 需求

明确你要开发的 pass：
- **优化类型**：如强度削减、死代码消除、循环展开、向量化增强
- **IR 层级**：GIMPLE（树优化）、RTL（指令级优化）、IPA（过程间优化）
- **目标效果**：预期的运行时加速比或代码缩减率

#### Step 2: 启动 Phase 1

```bash
cd /tmp/gcc-src
# 在 Claude Code 中粘贴 prompts/gcc-pass-dev/phase1.md
# 或根据需求修改后粘贴
```

Agent 会：
1. 研究 GCC 内部文档和类似 pass
2. 写出设计草案到 `docs/draft.md`
3. 等待 `/humanize:gen-plan` 生成详细计划
4. 等待 `/humanize:start-rlcr-loop` 进行实现审查循环

#### Step 3: 人工审查与指导

在 `/humanize:gen-plan` 之前，可以添加额外约束：

```
# 示例：添加到 prompt 的额外指导

Hardware considerations:
- 优先考虑 x86_64 上的指令选择，尤其是 BMI2/TBM 指令
- 注意 L1/L2 cache 行为（-mtune=native）

Known risks:
- tree-ssa-strlen.cc 中类似的 pass 在 -O3 下有已知的性能退化
- 避免与 pass_ccp 的交互问题（参考 PR 98765）

Human judgment:
- Phase 1 先只处理整数运算，浮点版本留到 Phase 2
```

#### Step 4: 进入 Phase 2（性能迭代）

Phase 1 完成后，用 Phase 2 prompt：

```bash
# 粘贴 prompts/gcc-pass-dev/phase2.md
```

Agent 会使用 profiling 工具系统性优化编译时间和代码质量。

#### Step 5: 进入 Phase 3（生产就绪）

```bash
# 粘贴 prompts/gcc-pass-dev/phase3.md
```

Agent 会完成目标特化、全面测试、和上游准备。

### 4.3 GCC Bug 修复流程

#### Step 1: 准备 Bug 信息

从 Bugzilla 或自行发现中收集：
- Bug 报告编号和描述
- 触发要求的 GCC 版本和 flags
- 原始测试用例

#### Step 2: 启动 Phase 1

```bash
cd /tmp/gcc-src
# 替换 prompt 中的 Bug Information 部分
# 粘贴 prompts/gcc-bug-fix/phase1.md
```

Agent 会复现 bug、生成最小测试用例、定位触发 pass/commit。

#### Step 3: Phase 2 — 根因与修复

```bash
# 粘贴 prompts/gcc-bug-fix/phase2.md
```

Agent 使用 GDB、dump files 分析根因，开发修复。

#### Step 4: Phase 3 — 回归测试与上游

```bash
# 粘贴 prompts/gcc-bug-fix/phase3.md
```

Agent 运行完整测试、交叉验证、准备上游 patch。

### 4.4 使用验证脚本

```bash
# 验证一个 pass
bash scripts/verify-pass.sh \
  --gcc /tmp/gcc-install/bin/gcc \
  --test-file gcc/testsuite/gcc.dg/my-test.c \
  --testsuite

# 验证一个 bug 修复
bash scripts/verify-bug-fix.sh \
  --gcc /tmp/gcc-install/bin/gcc \
  --test minimal-reproducer.c \
  --testsuite
```

---

## 5. Skills 设计

### 5.1 gcc-internals-skill（GCC 内部知识库）

类比 KernelWiki，提供结构化的 GCC 内部知识：

| 知识域 | 内容 |
|---|---|
| GIMPLE | IR 概述、SSA 形式、语句类型、控制流、pass 走读 |
| RTL | IR 概述、指令模式、寄存器分配、pass 走读 |
| IPA | 过程间分析、调用图、内联启发式 |
| Pass Manager | 架构、passes.def、pass 排序、写 pass 指南 |
| Target Hooks | 目标钩子系统、x86_64/aarch64 成本模型 |
| Debugging | dump 文件、debug counter、GDB 工作流 |
| Conventions | 编码规范、Changelog 格式、补丁检查清单 |
| Testsuite | DejaGnu 框架、dg 指令、测试编写 |

### 5.2 gcc-analysis-skill（编译性能分析）

类比 ncu-report-skill，提供编译器性能分析能力：

| 分析域 | 内容 |
|---|---|
| `-ftime-report` | 输出解读、关键指标、示例分析 |
| Dump Files | tree/rtl dump 解析、版本间 diff |
| Perf Profiling | cc1 热点分析、火焰图生成 |
| Pass Interaction | pass 交互测试、禁用特定 pass |
| Memory | Massif/callgrind on cc1、GGC 内存 |
| Benchmarks | SPEC CPU 工作流、自定义 benchmark |

### 5.3 creduce-skill（测试用例简化）

GCC bug 修复专用技能：

| 功能域 | 内容 |
|---|---|
| C-Reduce | 端到端的 reduction 工作流、interestingness 脚本 |
| CVise | 新一代 reduction 工具、reduction passes |
| GCC 专用 | ICE/miscompile/timeout 的 reduction 策略 |
| 模板 | 即用型 interestingness 脚本模板 |

### 5.4 Skills 的开发优先级

1. **先不依赖 skill，直接跑**（MVP）— Agent 依赖 GCC 源码和在线文档
2. **构建 gcc-internals-skill**（ROI 最高）— 知识密集，手动查阅成本高
3. **构建 gcc-analysis-skill** — Phase 2/3 需要
4. **构建 creduce-skill** — Bug 修复 Phase 1 需要

---

## 6. 记录规范

### benchmark.csv

```csv
commit,date,pass_name,compile_time_s,compile_time_pct,benchmark,benchmark_runtime_s,speedup
abc1234,2026-06-08,tree-ssa-foo,0.042,1.3%,CoreMark,12.3,1.02x
def5678,2026-06-08,tree-ssa-foo,0.051,1.6%,CoreMark,11.8,1.07x
```

### patch-log.jsonl (DAG)

```jsonl
{"id":"c001","parent":null,"phase":1,"description":"Initial correct pass","commit":"abc1234","status":"correct"}
{"id":"c002","parent":"c001","phase":2,"description":"Add early exit heuristic","commit":"def5678","status":"faster","delta_compile_pct":-0.3}
{"id":"c003","parent":"c002","phase":2,"description":"Widen pattern match","commit":"ghi9012","status":"regression","reason":"PR testsuite fail"}
```

---

## 7. 与 Kernel Design Agents 的差异

| Kernel Design Agents | GCC Workflow | 原因 |
|---|---|---|
| 性能指标：延迟 (ms) | 编译时间 (s) + 运行时加速比 | 编译器开发的双重优化目标 |
| 正确性：数值容差 | 语义等价（zero-diff 或严格行为一致） | 编译正确性是二元的 |
| 工作负载：shape 分布 | 测试程序大小 + 模式种类 | 编译器输入是程序而非张量 |
| Profiling：NCU | perf + -ftime-report + callgrind | 分析对象是编译器本身 + 生成代码 |
| 基准：flashinfer-bench | GCC testsuite + SPEC CPU | 编译器标准基准 |
| Skill 数量：2 | 3（多了一个 creduce-skill） | Bug 修复需要专门的 reduction 能力 |

---

## 8. 总结

GCC Workflow Agents 将 Kernel Design Agents 在 GPU 内核优化中验证成功的方法论迁移到编译器工具链开发领域。核心思路一致：

1. **Prompt 即规范** — pass 需求 / bug 描述全部通过结构化 prompt 表达
2. **三阶段流水线** — 从正确性→性能→生产就绪，逐步递进
3. **Agent 执行** — Claude Code agent 自主研究、实现、profiling、迭代
4. **Humanize 编排** — gen-plan + RLCR loop 确保质量和正确性
5. **领域 Skill 注入** — gcc-internals/analysis/creduce skills 提供领域知识
6. **可复现可迭代** — 非 bitwise 确定，但方法论可复现

该工作流适用于：
- 编译器研究人员快速验证优化想法
- GCC 贡献者系统化开发 pass 和修复 bug
- 学习 GCC 内部机制和编译器开发最佳实践
- 基于模板适配其他编译器（LLVM、Clang）的类似工作流
