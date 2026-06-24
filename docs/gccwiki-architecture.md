# GCCWiki 架构

## 设计动机

GCC 内部手册（gccint.texi）是开发 GCC pass 和修复 GCC bug 的核心参考资料，但它有 64,000+ 行，按章节线性组织，对 LLM Agent 不友好——Agent 很难在海量文字中快速定位到"怎么写 GIMPLE 迭代器"或"CCP pass 怎么注册"这样的具体答案。

GCCWiki 把这份手册重新组织为**三层结构**：原始参考 → 合成知识页 → 交叉引用索引，每一层为上一层提供更精炼、更可检索的视图。

**设计参考**: KernelWiki（kernel-design-agents）+ Karpathy LLM-wiki 模式（`https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f`）

---

## 目录结构

```
skills/gccwiki/
│
├── SKILL.md                    ← Codex 技能入口
├── CLAUDE.md                   ← Schema 定义 + 三层架构说明
├── index.md                    ← 人工策划的顶级导航页
│
├── data/
│   └── tags.yaml               ← 受控词汇表，所有标签的唯一注册源
│
├── sources/                    ← Layer 1 — 原始参考资料（13 个文件）
│   ├── gccint.md               ← 完整 gccint 手册（64k 行，兜底参考）
│   ├── gccint-pass-manager.md  ← Ch.9  pass 管理器，完整 pass 列表
│   ├── gccint-gimple.md        ← Ch.12 GIMPLE IR 类型、语句、GSI
│   ├── gccint-analysis-ssa.md  ← Ch.14 SSA 操作数、dom walk、别名
│   ├── gccint-generic.md       ← Ch.11 GENERIC tree 类型系统
│   ├── gccint-rtl.md           ← Ch.15-16 RTL 表示、CFG
│   ├── gccint-loops.md         ← Ch.17 循环表示、SCEV、依赖分析
│   ├── gccint-machine-desc.md  ← Ch.18 机器描述（define_insn 等）
│   ├── gccint-target-hooks.md  ← Ch.19 目标钩子速查
│   ├── gccint-match-pd.md      ← Ch.27 match.pd 模式语言
│   ├── gccint-lto.md           ← Ch.26 LTO/WHOPR
│   ├── gccint-static-analyzer.md← Ch.28 静态分析器内部
│   └── gccint-diagnostics.md   ← Ch.29 诊断与 UX 指南
│
├── wiki/                       ← Layer 2 — 合成知识页（61 个页面）
│   ├── passes/                 ← 20 个优化 pass：ccp, vrp, dom, vect, ira...
│   ├── techniques/             ← 10 个实现技术：gsi-iteration, ssa-update...
│   ├── patterns/               ← 5 个诊断模式：ICE, wrong-code, bisection...
│   ├── conventions/            ← 5 个编码规范：changelog, test-naming...
│   ├── components/             ← 16 个子系统：gimple, ssa, ipa, alias...
│   └── migration/              ← 3 个 API 迁移指南
│
├── queries/                    ← Layer 3 — 自动生成索引（4 个）
│   ├── by-ir-level.md          ← 按 GIMPLE / RTL / IPA 层级
│   ├── by-pass-type.md         ← 按 pass 类型分类
│   ├── by-problem.md           ← 按症状 → 诊断模式
│   └── by-technique.md         ← 按技术 → 实现参考
│
├── scripts/                    ← 5 个 Python 工具
│   ├── query.py                ← 全文搜索 + 标签/类型/IR 过滤
│   ├── get_page.py             ← 按 ID 获取页面，可跟随 source 链
│   ├── grep_wiki.py            ← 正则搜索 wiki 正文
│   ├── validate.py             ← 校验 frontmatter 合规性
│   └── generate-indices.py     ← 自动生成 queries/ 索引
│
└── references/                 ← 使用指南
    ├── primer.md               ← 主题地图
    ├── schema.md               ← Frontmatter 模式定义
    └── examples.md             ← 查询示例
```

---

## 三层架构详解

### Layer 1 — sources/（为什么需要它）

**缘由**: gccint 手册按章节线性组织，一个"怎么写 GIMPLE pass"的问题可能横跨 Ch.9（pass 管理器）、Ch.12（GIMPLE IR）、Ch.14（SSA 分析）。Agent 每次从头读 64k 行不现实。

**做法**: 把手册按主题拆成 12 个专题参考文件，每个聚焦一个领域，提取核心 API、数据结构、代码示例。保留完整手册作为兜底。

**如何被使用**: 不直接面向用户，而是被 Layer 2 页面的 `sources:` 字段引用。当 Agent 通过 `get_page.py --follow-sources` 获取一个 wiki 页面时，自动展开到对应的 source 文件。

---

### Layer 2 — wiki/（为什么需要它）

**缘由**: Layer 1 是"手册说了什么"，Layer 2 是"你应该怎么做"。手册不会告诉你"写一个 GIMPLE pass 需要继承 `gimple_opt_pass`、实现 `gate()` 和 `execute()`、在 `passes.def` 注册"。Layer 2 把这些分散的知识点合成为一个可操作的页面。

**做法**: 每个页面有 YAML frontmatter（id、type、tags、confidence、sources、related），形成类型化的、可被脚本检索的结构化文档。

**页面分类及设计缘由**:

| 类型 | 目录 | 数量 | 解决什么问题 |
|------|------|------|-------------|
| **pass** | `wiki/passes/` | 20 | "CCP 怎么工作的？源码在哪？怎么注册一个类似的 pass？" |
| **technique** | `wiki/techniques/` | 10 | "怎么遍历 GIMPLE 语句？怎么更新 SSA 形式？" |
| **pattern** | `wiki/patterns/` | 5 | "遇到 ICE 怎么诊断？怎么二分定位出问题的 pass？" |
| **convention** | `wiki/conventions/` | 5 | "ChangeLog 格式是什么？测试怎么命名？" |
| **component** | `wiki/components/` | 16 | "GIMPLE IR 是什么？别名分析怎么用？" |
| **migration** | `wiki/migration/` | 3 | "旧 API 被废弃了，新 API 是什么？" |

**如何被使用**: Agent 通过 Layer 3 索引定位到相关页面，阅读正文中的代码示例和操作步骤。页面中的 `related:` 字段指向相关知识页，`sources:` 字段指向 Layer 1 原始参考。

---

### Layer 3 — queries/（为什么需要它）

**缘由**: 61 个 wiki 页面散落在 6 个目录中，Agent 需要快速按"我想写 GIMPLE pass"或"我遇到了 ICE"找到正确的入口。

**做法**: `generate-indices.py` 扫描所有 wiki 页面的 frontmatter，按 type、ir_level、tags 自动分组，生成 4 个索引文件。**不可手动编辑**——每次新增/修改 wiki 页面后运行脚本重新生成。

**如何被使用**: 这是 Agent 的主要入口。典型路径：`index.md` → 选择合适的 `queries/by-*.md` → 定位到具体的 wiki 页面 → 跟随 `related:` 和 `sources:` 深入。

---

## 三种搜索路径

### 路径 1：Skill 自动触发（面向 Codex Agent）

当对话中出现 GIMPLE/RTL/IPA/pass 开发等关键词时，`SKILL.md` 自动加载。Agent 被告知按以下路线导航：

| 我想...           | 从这里开始                                                   |
| --------------- | ------------------------------------------------------- |
| 写一个 GIMPLE pass | `index.md` → `queries/by-ir-level.md` → GIMPLE → pass 页 |
| 调试 ICE          | `index.md` → `queries/by-problem.md` → ice-diagnosis    |
| 学某个技术           | `index.md` → `queries/by-technique.md` → technique 页    |
| 研究现有 pass       | `index.md` → `queries/by-pass-type.md` → pass 页         |
| 追踪到源码           | 任意 wiki 页 → `sources:` → Layer 1                        |

### 路径 2：Python 脚本（面向终端用户）

```bash
# 全文搜索，按标签/类型/IR级别/置信度过滤
python3 scripts/query.py "gsi_replace" --type technique --ir-level gimple

# 按 ID 获取页面，跟随 source 链
python3 scripts/get_page.py pass-ccp --follow-sources

# 正则搜索
python3 scripts/grep_wiki.py "gimple_build" --only wiki
```

### 路径 3：直接导航（面向人类浏览）

从 `index.md` 出发，按 IR 层级 → 子系统 → pass 页面 → 技术页面的层次手动点击。

---

## 知识管理：新增页面的完整流程

```
1. 确定页面类型（pass/technique/pattern/convention/component/migration）
2. 检查标签：所需标签是否已在 data/tags.yaml 中注册？
   → 未注册则先添加到 tags.yaml
3. 创建 wiki/<category>/<page>.md
   → 写入 YAML frontmatter（id, type, tags, confidence, sources, related）
   → 写入正文（概述、关键 API、代码示例）
4. 如需添加 Layer 1 参考，在 sources/ 下创建对应文件
5. 运行 python3 scripts/validate.py   ← 校验 frontmatter 合规
6. 运行 python3 scripts/generate-indices.py  ← 更新 queries/
7. 检查 index.md 是否需要添加导航链接
```

## 质量约束

- **受控词汇**: `data/tags.yaml` 是标签的唯一注册源，validator 拒绝未知标签
- **置信度分级**: `verified`（手册+源码） > `source-reported`（wiki/邮件列表） > `inferred`（综合推断）
- **交叉引用**: 每个页面通过 `sources:`（→ Layer 1）和 `related:`（→ Layer 2）形成引用网络
- **自动校验**: `validate.py` 检查 ID 前缀、必需字段、标签合法性、YAML 语法、重复 ID、`sources:` 断链和 `related:` 断链
- **自动索引**: `generate-indices.py` 从 frontmatter 生成 queries/，保持索引与页面同步

## 当前规模

| 层级 | 文件数 | 说明 |
|------|--------|------|
| Layer 1 sources/ | 13 | 1 个完整手册 + 12 个专题参考 |
| Layer 2 wiki/ | 61 | pass 20 + technique 10 + pattern 5 + convention 6 + component 16 + migration 3 |
| Layer 3 queries/ | 4 | 自动生成，按 IR/类型/问题/技术四个维度 |
| scripts/ | 5 | query, get_page, grep_wiki, validate, generate-indices |
| data/ | 2 | 标签词表和 alias 映射 |
| references/ | 3 | primer、schema、examples |
| root files | 5 | README、SKILL、AGENTS、CLAUDE、index 等入口文件 |
| 总计 | 93 | validator 61/61 通过，零死链 |
