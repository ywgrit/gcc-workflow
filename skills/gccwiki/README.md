# GCCWiki — GCC 内部知识库

面向 LLM Agent 检索的结构化 GCC 内部知识库。覆盖 GIMPLE、RTL、IPA 三种 IR；优化 pass；内部 API；编码规范；以及 GCC pass 开发和 bug 修复中的问题诊断模式。

**设计参考**: KernelWiki（kernel-design-agents）+ Karpathy LLM-wiki 模式 —— 三层架构，面向 Agent 消费优化。

## 三层架构

```
GCCWiki/
├── sources/          ← 第1层：原始参考资料（13 个文件）
├── wiki/             ← 第2层：合成知识页（61 个页面）
└── queries/          ← 第3层：自动生成索引（4 个文件）
```

| 层级 | 用途 | Agent 读取？ | Agent 修改？ |
|------|------|-------------|-------------|
| **sources/** | 从 gccint 手册按主题消化提取的参考文件，含 API 速查和代码示例 | ✅ 读取 | ❌ 不修改 |
| **wiki/** | 带 YAML frontmatter 的交叉引用知识页 | ✅ 读取 | ✅ 拥有和维护 |
| **queries/** | 由 `scripts/generate-indices.py` 从 wiki frontmatter 自动生成 | ✅ 读取 | ❌ 不修改（自动重新生成） |

每个 wiki 页面都有类型化的 frontmatter（`id`、`type`、`tags`、`confidence`、`sources`、`related`），形成机器可读的知识图谱。

## 快速开始

### 作为 Codex 技能使用

```bash
ln -sfn "$PWD" ~/.codex-config/agents/skills/gccwiki
~/.codex-config/scripts/bootstrap.sh
```

当对话涉及 GIMPLE、RTL、IPA、pass 开发或 GCC 内部机制时，Codex 通过
`SKILL.md` 的触发描述加载技能。

### 作为独立知识库使用

```bash
# 全文搜索，支持标签/类型/IR级别过滤
python3 scripts/query.py "gsi_replace" --type technique --ir-level gimple

# 按 ID 获取页面，可选跟随 source 链
python3 scripts/get_page.py pass-ccp --follow-sources

# 正则搜索 wiki 正文
python3 scripts/grep_wiki.py "gimple_build" --only wiki

# 校验所有页面
python3 scripts/validate.py

# 重新生成查询索引
python3 scripts/generate-indices.py
```

依赖: Python 3 + PyYAML（`pip install pyyaml`）。

## Wiki 内容

| 类别 | 目录 | 页数 | 示例 |
|------|------|------|------|
| Pass | `wiki/passes/` | 20 | ccp, vrp, forwprop, dom, combine, dse, vect, ira, lra, ipa-cp |
| 技术 | `wiki/techniques/` | 10 | gsi-iteration, ssa-update, dump-output, match-pd, scev |
| 诊断模式 | `wiki/patterns/` | 5 | ice-diagnosis, pass-bisection, regression-isolation |
| 编码规范 | `wiki/conventions/` | 5 | coding-style, changelog, test-naming, patch-format |
| 子系统 | `wiki/components/` | 16 | gimple, ssa, cfg, ipa, cgraph, alias, fold-const, rtl-ssa |
| 迁移指南 | `wiki/migration/` | 3 | pass-api, gimple-api, value-range |

## 搜索路径

**路径1 — 按任务**（推荐 Agent 使用）:
```
index.md → queries/by-{ir-level,pass-type,problem,technique}.md → wiki 页面
```

**路径2 — 按脚本**（推荐用户使用）:
```bash
python3 scripts/query.py "<关键词>" [--tag 标签] [--type 类型] [--ir-level IR级别]
```

**路径3 — 直接导航**:
阅读 `index.md` 中的主题地图，跟随链接进入 wiki 页面。

## 新增页面流程

1. 确定页面类型和所属目录（`wiki/passes/`、`wiki/techniques/` 等）
2. 确保所需标签已在 `data/tags.yaml` 中注册
3. 创建 `.md` 文件，写入 YAML frontmatter（必填字段见 `references/schema.md`）
4. 运行 `python3 scripts/validate.py` 检查合规性
5. 运行 `python3 scripts/generate-indices.py` 更新查询索引
6. 可选：在 `index.md` 中添加导航链接

## 质量指标

- **61/61 页面通过校验**，零错误
- `sources:` 和 `related:` 交叉引用由 validator 校验，断链会失败
- 受控词汇表 `data/tags.yaml` —— 所有标签预先注册
- 置信度分级: `verified`（手册+源码） > `source-reported` > `inferred`
- 每个 pass 页面包含可编译的注册代码片段
- 每个 technique 页面包含完整代码示例
- 每个 pattern 页面包含诊断流程
- `index.md` 零死链

## 参考文档

- `SKILL.md` — Codex 技能入口
- `CLAUDE.md` — 历史 schema、受控词汇、架构说明
- `references/primer.md` — 首次导航的主题地图
- `references/schema.md` — Frontmatter 模式定义和置信度规则
- `references/examples.md` — 查询示例
- `../docs/gccwiki-architecture.md` — 完整架构说明（上级仓库中）
