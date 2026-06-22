# Prompt 模板是否必要？—— 分析

## 当前设计

用户改写一个 200+ 行的 prompt 模板 → 粘贴到 Codex → Agent 执行

模板包含的内容占比：

| 内容类别 | 占比 | 应该放在哪里 |
|---------|------|-------------|
| Pass 名称、变换规则、测试用例 | ~20% | Prompt（任务特定） |
| 参考变换步骤、API 列表 | ~20% | GCCWiki（领域知识） |
| 验收标准、工作流要求 | ~25% | AGENTS.md（工作流标准） |
| 验证流程、分层策略 | ~15% | AGENTS.md + verify-pass.sh |
| draft.md 结构模板 | ~20% | AGENTS.md（Agent 行为指令） |

**结论：模板 80% 的内容是冗余的——它们已经存在于 Wiki、Skill 和 AGENTS.md 中。**

## 核心问题

Humanize 通过两个输入生成 plan：
1. **Prompt**（任务定义）
2. **docs/draft.md**（Agent 调研后编写的草案）

如果 Prompt 只包含任务特定的 20%，Agent 从 Wiki+Skill 中获取"怎么做"的知识，写出符合标准的 draft.md，Humanize 是否能生成同样好的 plan？

答案是：**可以，前提是 AGENTS.md 定义了足够的 draft.md 质量标准，且 Wiki 包含了足够的"怎么做"知识。**

## 改进方案

### 方案：标准固化到 AGENTS.md + Wiki，Prompt 极简化

**AGENTS.md 中定义的行为标准**（Agent 每次都会读取）：

```markdown
## Draft Quality Standards

Before calling /humanize:gen-plan, the draft MUST include:

1. Design section with:
   - Pattern recognition strategy (exact GIMPLE codes to match)
   - Transformation legality checks (side effects, volatile, types, overflow)
   - SSA update strategy (update_stmt vs TODO_update_ssa)
   - Pass ordering justification (via anchor-pass GIMPLE matching)

2. Implementation Plan with:
   - Complete file list (source, passes.def, Makefile.in)
   - Key GCC APIs with justification for each
   - Testing strategy covering positive and negative cases

3. Open Questions explicitly stated

If any section is missing or vague, DO NOT proceed to gen-plan.
Fix the draft first.
```

**GCCWiki 中固化的"怎么做"知识**：

```
wiki/techniques/gsi-iteration.md   → Agent 学习如何遍历 GIMPLE 语句
wiki/techniques/ssa-update.md      → Agent 学习如何更新 SSA 形式
wiki/components/passes.md          → Agent 学习如何注册 pass
wiki/patterns/wrong-code.md        → Agent 学习正确性检查模式
wiki/conventions/gimple-equivalence.md → Agent 学习如何验证 GIMPLE 等价性
```

**gcc-analysis-skill 中固化的方法论**：

```
reference/06-pass-insertion.md     → Agent 学习如何确定插入位置
reference/04-diagnosis-playbook.md → Agent 学习如何诊断性能问题
```

**极简 Prompt**（用户只需填写任务特定信息）：

```
Develop a new GCC GIMPLE optimization pass.

Pass name: tree-canon

Pattern: x * 2 → x + x (integral type, constant exactly 2)

Test with synthetic micro-tests at various loop depths and operation mixes,
including cases where the pattern should NOT match.

Write docs/draft.md before implementing.
```

### 为什么这样更好

1. **降低用户负担**：不需要学习 200 行模板的格式
2. **单点维护**：标准改一处（AGENTS.md 或 Wiki），所有任务生效
3. **减少跑偏**：Agent 每次读 AGENTS.md，行为一致；Wiki 提供"怎么做"的具体指导
4. **Humanize 仍然有效**：AGENTS.md 确保 draft.md 质量 → Humanize 生成的 plan 质量更高

### 关键：如何让每一轮不跑偏

**跑偏的根本原因**：Agent 没有持续参考"正确做法"的标准。

**解决方案**：

1. **AGENTS.md 定义"检查点"**：在 write draft 前 → 查 Wiki 的 pass 页面 → 查 gcc-analysis 的插入位置方法论 → 写 draft → 自检 draft 是否完整 → 然后才到 humanize

2. **Wiki 页面增加"反面示例"**：不只告诉 Agent 怎么做，也告诉常见的错误做法和后果

3. **AGENTS.md 定义"每轮自检清单"**：
   ```
   每轮实现前：
   - [ ] 已读 wiki/techniques/gsi-iteration.md
   - [ ] 已读 wiki/techniques/ssa-update.md
   - [ ] 已通过 compare_gimple_dumps.py 验证 GIMPLE 等价性
   - [ ] 已通过 Quick 层验证
   ```

4. **Skill 中包含"done criteria"**：每个 technique 页面不仅告诉你怎么做，还告诉你"做到什么程度算对"

## 实施

### Step 1: 强化 AGENTS.md

在 AGENTS.md 中增加：
- Draft 质量标准（每个 section 必须包含什么）
- 自检清单（每轮实现前必须检查的项目）
- Wiki 参考要求（每个阶段必须阅读的 Wiki 页面列表）

### Step 2: 强化 Wiki 页面

每个 technique 页面增加"反面示例"和"正确性检查清单"。

### Step 3: 极简化 Prompt

将 main.md 从 200 行缩减到 ~30 行，仅保留任务特定信息。
