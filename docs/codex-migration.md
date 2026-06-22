# Codex 迁移分析

## Claude Code vs Codex 的关键差异

| 维度 | Claude Code | Codex |
|------|------------|-------|
| **项目指令文件** | `CLAUDE.md` | `AGENTS.md` |
| **Skill 格式** | `SKILL.md` + 目录（自动触发） | `SKILL.md` + `AGENTS.md` + `metadata.json` + `rules/` |
| **Skill 触发** | 对话关键词匹配，自动加载 | 通过 SKILL.md frontmatter 的 `name` + `description` |
| **斜杠命令** | `/humanize:gen-plan`, `/humanize:start-rlcr-loop` 等 | **无斜杠命令**——纯 prompt 驱动 |
| **代码审查** | 通过 Humanize Codex 集成 | 原生 `codex review` 子命令 |
| **非交互执行** | 不支持 | `codex exec "prompt"` |
| **Diff 应用** | 不支持 | `codex apply` |
| **插件系统** | `/plugin install` | `codex plugin add` |
| **Humanize 依赖** | 核心工作流依赖 | **不适用** |

## 需要的修改

### 1. CLAUDE.md → AGENTS.md

当前 `CLAUDE.md` 包含 Humanize 命令引用。需要：
- 移除所有 `/humanize:*` 引用
- 将工作流改为"prompt 驱动"而非"斜杠命令驱动"
- 适配 Codex 的 AGENTS.md 格式

### 2. Skills 需要 AGENTS.md

每个 skill 目录需要：
- `SKILL.md`（已有 ✅）
- `AGENTS.md`（新增 ❌）
- `metadata.json`（新增 ❌）

### 3. Prompt 改动

当前 prompt 引用 `/humanize:gen-plan` 和 `/humanize:start-rlcr-loop`。需要改为：
- 告诉 Agent 先写 `docs/draft.md`
- 告诉 Agent 用 `codex review` 做独立审查
- 工作流变为纯 prompt 驱动的迭代循环

### 4. 工作流变化

```
Claude Code 工作流:
  粘贴 prompt → Agent 调研 → 写 draft → /humanize:gen-plan → /humanize:start-rlcr-loop

Codex 工作流:
  粘贴 prompt → Agent 调研 → 写 draft → Agent 实现 → 用户运行 codex review → Agent 修复 → 循环
```

### 5. RLCR 循环在 Codex 下的实现

Codex 有 `codex review` 子命令用于代码审查，但 RLCR 循环的编排需要手动：
1. Agent 实现当前任务
2. 用户运行 `codex review` 审查变更
3. 用户将审查结果粘贴回 Codex 会话
4. Agent 根据反馈修复
5. 重复直到完成

---

## 实施步骤

1. **创建 `AGENTS.md`**：从 CLAUDE.md 改写，移除 Humanize 引用
2. **保留 `CLAUDE.md`**：作为历史参考，标记为 deprecated
3. **为每个 skill 添加 `AGENTS.md`**：GCCWiki、gcc-analysis-skill、creduce-skill
4. **更新所有 prompt**：移除 `/humanize:*` 引用，改为纯 prompt 驱动
5. **更新 README.md 和 docs/**：反映 Codex 工作流
