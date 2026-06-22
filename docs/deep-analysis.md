# GCC Workflow Agents 深度分析 — 对照 KDA 参考实现

## 概述

本文档从**领域本质差异**（GPU 内核优化 vs 编译器开发）出发，对照 KDA 的三个核心子系统——KernelWiki、ncu-report-skill、prompt 设计——逐项分析 GCC Workflow Agents 当前实现的问题。

---

## 第一部分：GCCWiki vs KernelWiki

### 1.1 三层架构：已对齐但深度不足

两个 Wiki 都遵循 sources → wiki → queries 三层架构，脚本工具也基本对应：

| 维度                  | KernelWiki | GCCWiki | 状态  |
| ------------------- | ---------- | ------- | --- |
| SKILL.md            | ✅ 完整       | ✅ 完整    | 对齐  |
| CLAUDE.md           | ✅ 完整       | ✅ 完整    | 对齐  |
| index.md            | ✅ 完整       | ✅ 完整    | 对齐  |
| validate.py         | ✅          | ✅       | 对齐  |
| query.py            | ✅          | ✅       | 对齐  |
| get_page.py         | ✅          | ✅       | 对齐  |
| grep_wiki.py        | ✅          | ✅       | 对齐  |
| generate-indices.py | ✅          | ✅       | 对齐  |
| tags.yaml           | ✅ 80+ 标签   | ✅ 较少标签  | ⚠️  |
| aliases.yaml        | ✅ 有        | ❌ 无     | 缺失  |

### 1.2 Layer 1 的数据来源：人工 vs 自动

这是两个 Wiki 最根本的差异。

**KernelWiki 的 Layer 1（sources/）**：
- `sources/prs/` — 2179 个 PR 页面，通过 `refresh_candidate_ledger.py` + `generate-pr-pages.py` **自动从 GitHub 抓取生成**
- `sources/blogs/` — 20 个博客摘要
- `sources/docs/` — 11 个 NVIDIA 文档摘要
- `sources/contests/` — 7 个比赛方案
- **176 个 assets**（verbatim PR diff 文件），由 `extract_blog_code.py`、`fetch_pr_diff.py` 等脚本自动提取
- **candidates/** 目录包含 4,222 个 PR 的分类账本

KernelWiki 的设计哲学：**数据从上游自动流入，agent 负责合成 wiki 页面。**

**GCCWiki 的 Layer 1（sources/）**：
- 13 个手动创建的 gccint 消化文件
- 没有自动抓取脚本
- 没有 PR/补丁 跟踪
- 没有博客或文档摘要

GCCWiki 的设计：**数据由人工手动整理，然后 agent 合成 wiki 页面。**

**这是否构成问题？**

对于 GCC 领域来说，人工整理是合理的选择，因为：
- GCC 没有等同于"GitHub PR 流"的数据源——GCC 使用邮件列表（gcc-patches），没有标准化的 API
- gccint 手册更新频率低（每年一次），不像 GitHub PR 那样每天都有
- GCC 的知识结构更稳定，不需要持续 ingest

但有一个隐性风险：**当 gccint 更新或 GCC 新增重要 pass 时，没有自动机制提醒更新 wiki**。

### 1.3 工具的丰富度

| 脚本 | KernelWiki | GCCWiki | 用途 |
|------|-----------|---------|------|
| `query.py` | ✅ | ✅ | 搜索 |
| `get_page.py` | ✅ | ✅ | 页面获取 |
| `grep_wiki.py` | ✅ | ✅ | 正则搜索 |
| `validate.py` | ✅ | ✅ | 校验 |
| `generate-indices.py` | ✅ | ✅ | 索引生成 |
| `refresh_candidate_ledger.py` | ✅ | ❌ | 刷新 PR 分类账本 |
| `generate-pr-pages.py` | ✅ | ❌ | 生成 PR 页面 |
| `fetch_pr_diff.py` | ✅ | ❌ | 获取 PR diff |
| `extract_blog_code.py` | ✅ | ❌ | 提取博客代码 |
| `verify_core_prs.py` | ✅ | ❌ | 验证核心 PR |
| `check_version_freshness.py` | ✅ | ❌ | 版本新鲜度检查 |
| `verify_verbatim.py` | ✅ | ❌ | 验证逐字引用 |

KernelWiki 有 17 个脚本（含数据管道），GCCWiki 有 5 个脚本（仅查询和校验）。GCC 不需要 PR 管道脚本，但缺少一个关键脚本：**版本新鲜度检查**——提醒 wiki 何时需要根据新版 gccint 更新。

### 1.4 规模差异

| | KernelWiki | GCCWiki |
|---|---|---|
| Layer 1 源文件 | 2265 个（2179 PR + 20 blog + 11 doc + 7 contest） | 13 个 |
| Layer 2 wiki 页面 | 48 个 | 60 个 |
| Layer 3 查询索引 | 6 个 | 4 个 |
| assets（原始代码） | 176 个 | 0 个 |
| candidates 分类 | 4,222 个 PR | 无 |

GCCWiki 的 wiki 页面数（60）实际上比 KernelWiki（48）多。差距主要在 Layer 1 的数据量——这是因为两个领域的数据源不同，而非设计缺陷。

### 1.5 GCCWiki 的改进建议

| 优先级 | 改进项 |
|--------|--------|
| P1 | 添加 `aliases.yaml`，映射 GCC 术语的同义词（如 `gsi` = `gimple_stmt_iterator`） |
| P2 | 添加版本新鲜度检查脚本，标记哪些源文件引用了旧版 gccint |
| P3 | 将 GCCWiki 独立为 git 仓库，通过 submodule 引入（与 KDA 保持一致） |

---

## 第二部分：gcc-analysis-skill vs ncu-report-skill

### 2.1 差距是全方位的

ncu-report-skill 不是一个"说明文档"，而是一套**完整的可执行方法**。对比：

| 维度 | ncu-report-skill | gcc-analysis-skill | 差距 |
|------|-----------------|-------------------|------|
| **文件数** | 18 个（不含 .git） | 5 个 | 3.6x |
| **SKILL.md** | 详细的工作流指令（93 行） | 基础触发条件 + 导航 | ⚠️ |
| **工作流** | 明确的 7 步流程（Profile → Diagnose → Plan） | 无结构化工作流 | ❌ |
| **诊断指南** | 10 个诊断模式（Pattern A-J），每个含信号→原因→修复→例外 | 无 | ❌ |
| **可执行脚本** | 7 个 Python helper + 1 个 C++ harness 模板 | 0 | ❌ |
| **参考深度** | 10 个 reference 文档，每个 50-100 行 | 4 个基本页面，每个 30-50 行 | ⚠️ |
| **独立仓库** | 是（git submodule） | 否（嵌入在项目中） | ⚠️ |

### 2.2 具体差距分析

**ncu-report-skill 的诊断指南（`reference/06-diagnosis-playbook.md`）**：

这是该 skill 的核心价值所在。每个诊断模式包含：

```
Pattern A — Small grid / SM idle
  Signals: launch__waves_per_multiprocessor < 0.5, ...
  Why: fewer CTAs than SMs → idle SMs
  First-line fix: increase grid size (split-K, grid-stride loops)
  Deeper fixes: persistent kernel, fuse adjacent kernels
  Exceptions: LLM decode (batch=1), final reduction stages
```

Agent 拿到 NCU 报告后，可以**逐模式匹配**，找到对应的修复方向。这不是"给你一份 perf 教程"，而是"看到这个信号→做这个修复"。

**gcc-analysis-skill 的当前内容**：

- `ftime-report/key-metrics.md`：列了 `-ftime-report` 的列含义和"看什么"，但**没有诊断模式**
- `dump-files/tree-dumps.md`：说明 dump 文件怎么读，但**没有"看到哪种差异意味着什么 bug"**
- `perf-profiling/profiling-cc1.md`：说明 perf 怎么跑，但**没有"这个热点函数意味着什么优化方向"**

**gcc-analysis-skill 缺少的核心内容**：

1. **诊断模式库**：类似 ncu-report-skill 的 Pattern A-J，gcc-analysis 应该有：
   - "pass 消耗 >5% 总时间" → 信号 + 原因 + 修复方向
   - "GGC 内存尖峰" → 原因 + 修复方向
   - "某个基础设施函数（domwalk/update_ssa）成为热点" → 意味着你的 pass 触发了过多维护工作
   - "编译时间增加但 pass 自身不热" → 可能是与其他 pass 的交互问题

2. **可执行脚本**：
   - `extract_pass_times.py`：从 `-ftime-report` 输出中提取各 pass 时间，生成排序表格
   - `compare_ftime.py`：对比两个版本的 `-ftime-report` 输出，高亮差异
   - 不需要 harness 模板（因为 GCC 本身就是"harness"），但需要**分析命令模板**

3. **结构化工作流**：ncu-report-skill 有清晰的 golden rule（Profile → Diagnose → Plan），gcc-analysis 也应该有

### 2.3 gcc-analysis-skill 的改进方案

**新的目录结构**：

```
gcc-analysis-skill/
├── SKILL.md                           ← 结构化工作流指令
├── reference/
│   ├── 01-ftime-report.md             ← -ftime-report 完整解读
│   ├── 02-dump-files.md               ← dump 文件分析
│   ├── 03-perf-profiling.md           ← perf 分析 cc1
│   ├── 04-diagnosis-playbook.md       ← ★ 诊断模式库（核心）
│   └── 05-pass-interaction.md         ← pass 交互测试方法
└── helpers/
    ├── extract_pass_times.py           ← 提取各 pass 时间
    ├── compare_ftime.py                ← 对比两个 -ftime-report
    └── find_first_divergence.sh        ← 找到 dump 文件首次发散点
```

**SKILL.md 应包含的结构化工作流**：

```
1. 收集数据：-ftime-report、perf record、dump 文件
2. 诊断：匹配诊断模式，找到瓶颈
3. 规划：按影响排序优化方向
4. 验证：before/after 对比
```

**诊断模式库（核心价值）**：

```
Pattern A — Pass 自身消耗过高
  Signals: -ftime-report 中 pass >5% total
  Why: pass 的计算本身太重
  Fix: gate 收紧、提前退出、减少分析

Pattern B — SSA 更新开销高
  Signals: tree SSA incremental >10% total
  Why: pass 触发了全局 SSA 重建
  Fix: 使用 update_stmt() 代替 TODO_update_ssa

Pattern C — GC 内存尖峰
  Signals: GGC 内存单个 pass >50%
  Why: 创建了过多临时 tree 节点
  Fix: 减少 tree 分配、复用已有结构

Pattern D — 基础设施函数成为热点
  Signals: perf 中 domwalk/bitmap/htab 占比高
  Why: pass 的数据结构选择不当
  Fix: 检查是否过度使用了昂贵的分析框架
```

---

## 第三部分：Prompt 设计

### 3.1 diagnose.md 应拆分为两个 prompt

用户在 `docs/README.md` 中明确指出：**diagnose.md 应该拆分为问题定位和修复两个 prompt**。

这是正确的。重新审视 KDA 的设计：

KDA 的 bug 修复流程虽然不是我之前分析的重点，但 KDA 的每个 task 也是分 phase 的。Phase 1（调研+正确性）和 Phase 2（性能优化）是分开的——因为它们是不同的思维模式，有不同的成功标准。

GCC bug 修复同理：

**Phase A：问题定位（Triage & Diagnose）**
- 目标：精确理解 bug
- 思维模式：侦探式——复现、分类、缩小范围、定位
- 使用技能：creduce-skill、GCCWiki patterns（ice-diagnosis、pass-bisection）
- 成功标准：最小复现用例 + 确认的根因 + 引入 commit
- 不对代码做任何修改

**Phase B：开发修复（Fix & Verify）**
- 目标：正确的修复
- 思维模式：工程式——设计修复、实现、验证
- 使用技能：GCCWiki techniques、conventions
- 成功标准：修复通过 bootstrap + testsuite + 无回归
- 可以修改代码

**分开的理由**：
1. Phase A 不需要 `/humanize:gen-plan`——诊断是探索性的，不适合预先规划
2. Phase A 的输出（根因分析）是 Phase B 的输入——有明确的交接点
3. 两者有不同的人类检查点——Phase A 完成后人类可以判断"是否值得修"或"是否要提交 Bugzilla"
4. Phase A 不涉及代码修改，Phase B 涉及——Codex 审查只在 Phase B 有意义

### 3.2 改进后的 Prompt 结构

```
prompts/
├── gcc-pass-dev/
│   ├── main.md                 ← 实现正确的 pass
│   └── optimize.md             ← (可选) 编译时间优化
└── gcc-bug-fix/
    ├── triage.md               ← 问题定位：复现、分类、根因分析
    ├── fix.md                  ← 开发修复：实现修复、验证
    └── upstream.md             ← 上游准备：回归测试、补丁格式化
```

---

## 第四部分：技能管理方式

### 4.1 嵌入 vs 独立仓库（Submodule）

KDA 的三个外部依赖都以独立 git 仓库管理：
- `KernelWiki` — git submodule
- `ncu-report-skill` — git submodule
- `humanize` — 独立插件

GCC 的当前做法：
- `GCCWiki` — 嵌入在项目中
- `gcc-analysis-skill` — 嵌入在项目中
- `creduce-skill` — 嵌入在项目中

两种方式的优劣：

| | 嵌入 | 独立仓库（Submodule） |
|---|---|---|
| **安装复杂度** | 简单（clone 即可） | 需要 `--recurse-submodules` |
| **版本管理** | 与主项目绑定 | 可独立版本和发布 |
| **跨项目复用** | 不方便 | 可以独立被其他项目引用 |
| **开发迭代** | 直接修改 | 需要在子仓库中 commit 再更新主仓库 |
| **KDA 的一致性** | 不一致 | 一致 |

**建议**：GCCWiki 规模足够大（89 个文件），且有独立的使用价值（可被不依赖 gcc-workflow-agents 的其他项目使用），应该独立为 git 仓库。gcc-analysis-skill 和 creduce-skill 如果内容丰富到一定程度，也应该独立。

---

## 第五部分：问题汇总与优先级

| 优先级 | 问题 | 说明 |
|--------|------|------|
| **P0** | diagnose.md 拆分为 triage.md + fix.md | 用户明确要求，诊断和修复是不同的思维模式 |
| **P1** | gcc-analysis-skill 添加诊断模式库 | 对照 ncu-report-skill 的 playbook，这是最核心的缺失 |
| **P1** | gcc-analysis-skill 添加 SKILL.md 结构化工作流 | 当前的 SKILL.md 只是触发条件 + 导航，缺少方法论 |
| **P2** | GCCWiki 添加 aliases.yaml | 映射术语同义词，提升搜索体验 |
| **P2** | 添加 helper 脚本 | extract_pass_times.py, compare_ftime.py 等 |
| **P3** | GCCWiki 独立为 git 仓库 | 与 KDA 保持一致，便于独立维护和复用 |
| **P3** | GCCWiki 添加版本新鲜度检查 | 提醒 gccint 更新后需要更新 wiki |

---

## 第六部分：与 KDA 的最终对照表

| KDA 组件 | GCC 组件 | 对齐度 | 关键差距 |
|----------|---------|--------|---------|
| KernelWiki (submodule, 2265页) | GCCWiki (嵌入, 89文件) | ⚠️ | 规模合理但缺 aliases、版本检查、独立仓库 |
| ncu-report-skill (18文件, 含诊断playbook) | gcc-analysis-skill (5文件, 无诊断模式) | ❌ | **核心缺失**：无诊断模式库、无结构化工作流 |
| prompts/*/phase1-3.md (5 kernel × 3) | prompts/*/main+optimize / diagnose+upstream | ⚠️ | diagnose 应拆分，其余已对齐 |
| Skills 管理 (git submodule) | Skills 管理 (嵌入) | ⚠️ | GCCWiki 规模足够独立但未独立 |
| verify.py + download_data.sh | verify-pass.sh + verify-bug-fix.sh + build-gcc.sh | ✅ | 对齐 |
| pyproject.toml + uv | 无 | ⚠️ | GCC 不需要 Python 环境管理（脚本是 bash） |
