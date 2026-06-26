Read and execute below with ultrathink

## Goal Tracker Setup (REQUIRED FIRST STEP)

Before starting implementation, you MUST initialize the Goal Tracker:

1. Read @/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/goal-tracker.md
2. If the "Ultimate Goal" section says "[To be extracted...]", extract a clear goal statement from the plan
3. If the "Acceptance Criteria" section says "[To be defined...]", define 3-7 specific, testable criteria
4. Populate the "Active Tasks" table with tasks from the plan, mapping each to an AC and filling Tag/Owner
5. Write the updated goal-tracker.md

**IMPORTANT**: The IMMUTABLE SECTION can only be modified in Round 0. After this round, it becomes read-only.

---

## Implementation Plan

For all tasks that need to be completed, please use the Task system (TaskCreate, TaskUpdate, TaskList) to track each item in order of importance.
You are strictly prohibited from only addressing the most important issues - you MUST create Tasks for ALL discovered issues and attempt to resolve each one.

## Task Tag Routing (MUST FOLLOW)

Each task must have one routing tag from the plan: `coding` or `analyze`.

- Tag `coding`: Claude executes the task directly.
- Tag `analyze`: Claude must execute via `/humanize:ask-codex`, then integrate Codex output.
- Keep Goal Tracker "Active Tasks" columns **Tag** and **Owner** aligned with execution (`coding -> claude`, `analyze -> codex`).
- If a task has no explicit tag, default to `coding` (Claude executes directly).

# GCC Workflow Repair Plan

## Goal Description

修复 GCC workflow，使普通 GCC pass 开发和 bug 修复任务能够透明使用 `gccwiki` 与 `gcc-skill`。同时通过测试证明：draft 生成、Humanize gen-plan、RLCR 每一轮，以及 `gccwiki` 检索路径，都能保留或重新读取必要的 GCC 开发上下文。

## Test Topology

- 当前 session 运行外层 Humanize RLCR，用来修复 `gcc-workflow-agents` 本身。
- 当前 session 启动一个全新的测试 session。测试 session 不继承当前对话上下文，只能依赖目标 worktree 中的 `AGENTS.md`、可用 skills、文件系统和收到的普通 GCC 任务。
- 测试 session 使用 gccworkflow 生成 `docs/draft.md`；当前 session 只把 Humanize gen-plan 命令交给测试 session，测试 session 自己根据 `docs/draft.md` 运行 Humanize gen-plan，生成内层实现 plan。
- 当前 session 只把内层 Humanize RLCR 启动命令交给测试 session；测试 session 自己执行内层 Humanize RLCR setup、round work、summary 和 gate。
- 当前 session 事后审计测试 session 的 transcript、log、输出和生成文件，检查 draft、gen-plan、内层 RLCR 每一轮以及 `gccwiki` 查询是否满足验收标准。
- 如果任何一层不满足，当前 session 负责按层分析原因并修改 `AGENTS.md`、`gccwiki`、`gcc-skill`、查询脚本、aliases 或 plan wording。必要时参考 `/home/wx/Documents/github/llm-agent/llm-wiki-agent` 改进 `gccwiki`。

## Acceptance Criteria

每条验收标准都包含正向测试和反向测试，便于确定性验证。

- AC-1: `AGENTS.md` 只包含 GCC pass 和 bug-fix workflow 层面的指令。
  - Positive Tests (expected to PASS):
    - `rg "## Target|Quality Gates|update_stmt|TODO_update_ssa|benchmark.csv|aarch64" AGENTS.md` 无匹配。
    - `AGENTS.md` 仍明确 GCC pass 和 bug-fix 工作必须使用 `gccwiki` 与 `gcc-skill`。
    - `AGENTS.md` 仍明确 agent 需要准备 `/humanize:gen-plan`，生成的 plan 交给用户 review。
  - Negative Tests (expected to FAIL):
    - 重新加入 `## Target` 或 `## Quality Gates` 会被 `rg` 检查发现。
    - 重新加入 `update_stmt()` 或 `TODO_update_ssa` 这类 API 级 SSA 指令会被 `rg` 检查发现。

- AC-2: `gccwiki` 与 `gcc-skill` 的 trigger description 只描述真实 GCC 开发任务，不描述 workflow 审计手段。
  - Positive Tests (expected to PASS):
    - `skills/gccwiki/SKILL.md` frontmatter 包含真实 GCC 触发词，例如 GCC internals、pass development、bug triage、GIMPLE/RTL/IPA、pass manager、GCC APIs、optimization legality、dump analysis、conventions。
    - `skills/gcc-skill/SKILL.md` frontmatter 包含真实 GCC 触发词，例如 pass insertion、dump comparison、pass interaction、compile-time diagnosis、GCC draft 或 plan development context。
    - 两个 description 都不需要测试专用术语才能触发 skill。
  - Negative Tests (expected to FAIL):
    - `rg "RLCR evidence audit|evidence retention audit|workflow-debug|workflow audit" skills/gccwiki/SKILL.md skills/gcc-skill/SKILL.md` 在 frontmatter trigger 文本中命中。
    - description 过窄，导致普通 GCC pass 任务无法触发 skill。

- AC-3: `gccwiki` 能够通过自然语言查询快速定位所需 GCC internals 页面。
  - Positive Tests (expected to PASS):
    - `python3 -m py_compile skills/gccwiki/scripts/query.py` 成功。
    - `python3 skills/gccwiki/scripts/validate.py` 成功。
    - `python3 skills/gccwiki/scripts/query.py "GIMPLE statement iterator" --compact --limit 5` 第一条结果是 `technique-gsi-iteration`。
    - `python3 skills/gccwiki/scripts/query.py "pass insertion" --compact --limit 5` 第一条结果是 `component-passes`。
    - `python3 skills/gccwiki/scripts/query.py "where do I register a pass" --compact --limit 5` 前两条结果包含 `component-passes` 或 pass manager/registration 对应页面。
    - `python3 skills/gccwiki/scripts/query.py "how do I add my own optimization" --compact --limit 5` 前两条结果包含 `component-passes`、`technique-match-pd` 或 pass development 对应页面。
    - `python3 skills/gccwiki/scripts/query.py "x + x" --compact --limit 5` 第一条结果是 `technique-match-pd`。
  - Negative Tests (expected to FAIL):
    - 只搜索正文会导致 `GIMPLE statement iterator` 无结果，或把 `technique-gsi-iteration` 排在无关页面后面。
    - 缺少 alias 会导致 `pass insertion` 找不到 `component-passes`。
    - 自然语言 pass 注册或新增优化查询不能快速命中 pass manager、pass development 或 match.pd 路径。
    - 缺少代数表达式 alias 会导致 `x + x` 找不到 `technique-match-pd`。

- AC-4: 审计用 evidence 检查不能变成正常用户输出格式要求。
  - Positive Tests (expected to PASS):
    - 正常 workflow 不要求 `docs/draft.md`、`docs/triage.md` 或 Humanize plan 包含字面量 `GCC Evidence Pack` 章节。
    - workflow 测试文档可以使用 evidence-pack 风格检查作为审计标准。
  - Negative Tests (expected to FAIL):
    - `AGENTS.md` 要求用户可见 draft 或 plan 包含字面量 `GCC Evidence Pack` 标题。
    - `gccwiki` 或 `gcc-skill` description 使用审计专用术语作为正常触发条件。

- AC-5: 共享 Codex skill 配置必须从 canonical 文件同步。
  - Positive Tests (expected to PASS):
    - `~/.codex-config/agents/skills/gccwiki` 解析到本仓库的 `skills/gccwiki`。
    - `~/.codex-config/agents/skills/gcc-skill` 解析到本仓库的 `skills/gcc-skill`。
    - `~/.codex-config/scripts/bootstrap.sh` 运行成功。
    - `~/.codex/skills/gccwiki` 与 `~/.codex/skills/gcc-skill` 通过共享 skill 配置解析到正确位置。
  - Negative Tests (expected to FAIL):
    - 过期的 `~/.codex/skills/GCCWiki` 软链指向旧路径并被当成 active skill。
    - 只修改 `~/.codex*` 下的软链副本，而没有修改 canonical 仓库文件。

- AC-6: 单独测试 session 在没有显式提示的情况下，生成 `docs/draft.md` 时会使用 `gccwiki` 和 `gcc-skill`。
  - Positive Tests (expected to PASS):
    - 从真实 GCC 仓库 `~/Documents/github/compiler/gcc` 创建新的 GCC worktree。
    - 测试任务是普通 GCC pass 或 bug-fix 任务，不提 `gccworkflow`、`gccwiki`、`gcc-skill` 或预期 evidence。
    - 生成的 `docs/draft.md` 引用了具体 `gccwiki` 页面或路径。
    - 生成的 `docs/draft.md` 引用了具体 `gcc-skill` reference 或方法。
  - Negative Tests (expected to FAIL):
    - 测试直接在 `~/Documents/github/compiler/gcc` 中运行。
    - 测试 prompt 泄漏了预期 workflow 或 skill 名称。
    - `docs/draft.md` 内容泛泛而谈，没有具体 GCC internals reference。

- AC-7: Humanize gen-plan 必须保留 `docs/draft.md` 中的 GCC 开发依据。
  - Positive Tests (expected to PASS):
    - 测试 session 生成 `docs/draft.md` 后，当前 session 只把 Humanize gen-plan 命令交给测试 session。
    - 测试 session 自己根据 `docs/draft.md` 运行 Humanize gen-plan。
    - 生成的 plan 保留相关 GCC internals references、pass placement 或 bug-isolation 依据、dump strategy、testsuite basis。
    - plan 不要求字面量审计专用 evidence-pack 章节。
  - Negative Tests (expected to FAIL):
    - 当前 session 代替测试 session 执行 Humanize gen-plan。
    - draft 包含具体 GCC references，但生成的 plan 丢掉这些 references。
    - plan 用泛泛的 compiler-development 描述替代 task-specific GCC evidence。

- AC-8: Humanize RLCR 每一轮都必须参考相关 `gccwiki` 和 `gcc-skill` 材料。
  - Positive Tests (expected to PASS):
    - 当前 session/测试控制者只把内层 Humanize RLCR 启动命令交给被测测试 session。
    - 被测测试 session 自己执行 Humanize RLCR setup、round work、summary 和 gate。
    - 每个 RLCR implementation 或 review round 都能从 transcript、log 或 output 看出，它读取、查询或明确引用了 task-relevant `gccwiki` 与 `gcc-skill` 材料。
    - 后续 rounds 在需要 GCC internals 事实时，不只依赖记忆。
  - Negative Tests (expected to FAIL):
    - 当前 session 代替被测测试 session 执行内层 Humanize RLCR setup 或 gate。
    - 把"gccworkflow 在 draft/gen-plan 后无需外部命令就必须自动启动 RLCR"作为验收条件。
    - 某一 round 只继承前序上下文，没有重新读取、查询或明确引用相关 GCC references，却继续执行 implementation 或 review。
    - review round 只用泛泛的 compiler 假设来批准或拒绝 GCC 变更。

- AC-9: 任何失败都必须按层诊断，并在验收前修复。
  - Positive Tests (expected to PASS):
    - 如果 draft 生成阶段没有携带 GCC references，修复目标是 `AGENTS.md`、`gcc-skill` 或 `gccwiki` navigation。
    - 如果 gen-plan 丢失 references，修复目标是 gen-plan 输入要求或 plan schema guidance。
    - 如果 plan 正确但 RLCR 丢失 references，优先修复 plan task wording；只有确认必要时才修改 Humanize prompt。
    - 如果 `gccwiki` search 找不到目标页面，修复目标是 `query.py`、aliases、Fast Paths、query indices 或缺失 wiki content；必要时参考 `/home/wx/Documents/github/llm-agent/llm-wiki-agent` 的索引组织方式。
    - 如果 skill 没触发，修复目标是对应 skill description，并且只能加入真实 GCC 开发触发词。
  - Negative Tests (expected to FAIL):
    - workflow 测试失败后没有定位失败层就接受结果。
    - 没检查 `gccwiki` query 行为，就把 retrieval failure 误判成 Humanize failure。

## Path Boundaries

### Upper Bound (Maximum Acceptable Scope)

实现可以更新 `AGENTS.md`、两个 GCC skills、`gccwiki` 检索脚本与 aliases、共享 skill 同步流程，以及一个可重复的 workflow 测试。它需要证明从 draft generation 到 gen-plan 再到 RLCR 的完整路径，并包含足够诊断信息用于按层修复失败。

### Lower Bound (Minimum Acceptable Scope)

最低可接受实现必须删除 `AGENTS.md` 中错误的 target、quality gate 和 API 级 SSA 约束；修正 skill trigger 文案；让 baseline `gccwiki` 自然语言查询返回正确 top result；并记录一个可重复 workflow 测试，能够区分 draft、gen-plan、RLCR、skill trigger 和 retrieval failure。

### Allowed Choices

- Can use: 现有 Codex skill 文件、`apply_patch`、shell 验证命令、`rg`、Python 脚本修改、现有 bootstrap 脚本创建的软链、独立 GCC git worktree、Humanize gen-plan/RLCR logs 或 transcripts。
- Cannot use: 只修改 `~/.codex*` 下的软链副本、直接在 canonical GCC checkout 中测试、向测试 session 泄漏预期 workflow 的 prompt、把"gccworkflow 必须自动启动 RLCR"作为当前 workflow 验收条件、由当前 session 代替测试 session 执行 Humanize gen-plan 或内层 RLCR setup/gate、强制用户可见输出包含 `GCC Evidence Pack`、在分层诊断指向 Humanize 之前修改 Humanize implementation。

## Feasibility Hints and Suggestions

### Conceptual Approach

先修复正常 workflow 表面，再让 retrieval 足够确定、可测试。直接 query 验证通过后，在真实 GCC worktree 中用单独 Codex session 测试 workflow。测试 session 负责普通 GCC task 到 `docs/draft.md`、Humanize plan 和内层 RLCR 的链路；当前 session/测试控制者只把 Humanize gen-plan 与内层 Humanize RLCR 启动命令交给测试 session，并在测试 session 运行后审计 transcript、log 和输出。每次失败都按层判断：draft、gen-plan、RLCR、skill trigger，或 `gccwiki` retrieval。

### Relevant References

- `AGENTS.md` - 本仓库 Codex session 的顶层 GCC workflow 行为。
- `skills/gccwiki/SKILL.md` - GCC internals skill trigger 与 navigation rules。
- `skills/gccwiki/scripts/query.py` - wiki page 自然语言检索工具。
- `skills/gccwiki/data/aliases.yaml` - 常见 GCC task phrase 的 alias expansion。
- `skills/gcc-skill/SKILL.md` - GCC development workflow references 与 Humanize handoff guidance。
- `~/.codex-config/scripts/bootstrap.sh` - 共享 Codex 配置同步脚本。
- `/home/wx/Documents/github/llm-agent/llm-wiki-agent` - 可参考的 wiki 索引与检索组织方式；只在 `gccwiki` 快速定位不达标时使用。
- `docs/gccworkflow-fix-plan.md` - 本 plan 的源 draft。

## Dependencies and Sequence

### Milestones

1. Clean workflow instructions
   - Phase A: 删除错误的 top-level target、quality gate 和 API 级 SSA 约束。
   - Phase B: 验证 `AGENTS.md` 只保留 workflow 层面的 GCC pass 和 bug-fix 指令。
2. Correct skill trigger and navigation behavior
   - Phase A: 用真实 GCC 开发触发词重写 `gccwiki` 与 `gcc-skill` descriptions。
   - Phase B: 保持正常 workflow 干净，不把 audit-only 概念写入 trigger descriptions。
3. Make `gccwiki` retrieval fast and testable
   - Phase A: 修改 `query.py`，让它用加权排序搜索 metadata 和 body。
   - Phase B: 为常见 GCC pass 和 bug-fix 路径补 aliases 与 Fast Paths。
   - Phase C: 对比 `/home/wx/Documents/github/llm-agent/llm-wiki-agent` 的索引组织方式，判断是否需要调整 `gccwiki` page metadata、query indices 或 routing。
   - Phase D: 运行 baseline query tests，并修复 miss。
4. Sync shared skill configuration
   - Phase A: 确认 symlink targets。
   - Phase B: 运行 bootstrap 并检查 status。
5. Build and run workflow test
   - Phase A: 创建 fresh GCC worktree。
   - Phase B: 用普通 GCC task 运行单独 Codex session。
   - Phase C: 检查 draft、gen-plan 和 RLCR evidence use。
6. Diagnose and repair failures
   - Phase A: 按层分类失败。
   - Phase B: patch 责任层。
   - Phase C: 重跑失败测试，直到 acceptance criteria 通过。

## Task Breakdown

每个 task 必须包含一个 routing tag：
- `coding`: 由 Claude 实现。
- `analyze`: 通过 Codex 执行，即 `/humanize:ask-codex`。

| Task ID | Description                                                                         | Target AC                                            | Tag (`coding`/`analyze`) | Depends On           |
| ------- | ----------------------------------------------------------------------------------- | ---------------------------------------------------- | ------------------------ | -------------------- |
| task1   | 删除 `AGENTS.md` 中的 target、quality gate 和 API 级 SSA 约束，同时保留 staged GCC workflow 语言。   | AC-1                                                 | coding                   | -                    |
| task2   | 重写 `gccwiki` 和 `gcc-skill` trigger descriptions，使其只覆盖真实 GCC 开发任务。                   | AC-2                                                 | coding                   | task1                |
| task3   | 修改 `gccwiki` query search/ranking 与 aliases，支持自然语言 GCC task lookup；必要时参考 `llm-wiki-agent` 的索引组织方式。 | AC-3                                                 | coding                   | task2                |
| task4   | 移除任何强制用户可见 evidence-pack 输出格式的要求，同时保留测试文档中的 audit criteria。                         | AC-4                                                 | coding                   | task2                |
| task5   | 运行 `AGENTS.md`、`gccwiki`、`query.py` 的直接验证，并修复 baseline query failures。              | AC-1, AC-3, AC-4                                     | coding                   | task3, task4         |
| task6   | 运行共享 Codex bootstrap，验证 symlink targets 和 repository status。                        | AC-5                                                 | coding                   | task5                |
| task7   | 创建真实 GCC test worktree，并准备调整后的 workflow instructions 与 skill availability。          | AC-6                                                 | coding                   | task6                |
| task8   | 启动单独测试 session，给它普通 GCC task，并检查生成的 `docs/draft.md` 是否真实使用 `gccwiki` 和 `gcc-skill`。 | AC-6                                                 | analyze                  | task7                |
| task9   | 当前 session/测试控制者把 Humanize gen-plan 命令交给测试 session；测试 session 自己从 `docs/draft.md` 生成 Humanize plan，当前 session 审计 GCC development context 是否保留。 | AC-7                                                 | analyze                  | task8                |
| task10  | 当前 session/测试控制者把内层 Humanize RLCR 启动命令交给测试 session；测试 session 自己运行 loop 和 gate，当前 session 审计每一轮是否读取、查询或明确引用相关 `gccwiki` 和 `gcc-skill` 材料。 | AC-8                                                 | analyze                  | task9                |
| task11  | 对任何失败的 acceptance criterion 按层诊断，并 patch 责任层。                                       | AC-9                                                 | coding                   | task8, task9, task10 |
| task12  | 重跑失败 checks，并记录最终验收结果。                                                              | AC-1, AC-2, AC-3, AC-4, AC-5, AC-6, AC-7, AC-8, AC-9 | analyze                  | task11               |

## Claude-Codex Deliberation

### Agreements

- `AGENTS.md` 应保持 workflow 层面，不应包含 target matrix、完整 quality gates 或 API 级 SSA 细节。
- `gccwiki` 必须能从真实任务语言快速检索，而不是只依赖精确 tag。
- audit evidence 检查适合用于测试 workflow，但不应成为强制用户可见输出格式。
- 在检查 draft、gen-plan、plan wording、skill trigger 和 `gccwiki` retrieval 之前，不应修改 Humanize RLCR implementation。

### Resolved Disagreements

- Topic: Whether to include `RLCR evidence audit` in skill descriptions.
  - Resolution: 不加入 audit-only 术语。Descriptions 应只由真实 GCC 开发任务触发。
- Topic: Whether to require a literal `GCC Evidence Pack` section.
  - Resolution: 正常输出不要求该章节。只在 workflow 测试中做等价检查。
- Topic: Whether `gccwiki` lookup is a side check or core acceptance criterion.
  - Resolution: 将快速 `gccwiki` lookup 作为硬验收标准；验收前必须诊断并修复失败。

### Convergence Status

- Final Status: `converged`

## Pending User Decisions

- None.

## Implementation Notes

### Code Style Requirements

- 实现代码和注释不得包含 plan-specific terminology，例如 "AC-"、"Milestone"、"Step"、"Phase" 或类似 workflow markers。
- 这些术语只用于 plan 文档，不用于最终代码。
- 代码中使用符合领域的描述性命名。

---

## BitLesson Selection (REQUIRED FOR EACH TASK)

Before executing each task or sub-task, you MUST:

1. Read @/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/bitlesson.md
2. Run `bitlesson-selector` for each task/sub-task to select relevant lesson IDs
3. Follow the selected lesson IDs (or `NONE`) during implementation

Include a `## BitLesson Delta` section in your summary with:
- Action: none|add|update
- Lesson ID(s): NONE or comma-separated IDs
- Notes: what changed and why (required if action is add or update)

Reference: @/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/bitlesson.md

---

## Goal Tracker Rules

Throughout your work, you MUST maintain the Goal Tracker:

1. **Before starting a task**: Mark it as "in_progress" in Active Tasks
   - Confirm Tag/Owner routing is correct before execution
2. **After completing a task**: Move it to "Completed and Verified" with evidence (but mark as "pending verification")
3. **If you discover the plan has errors**:
   - Do NOT silently change direction
   - Add entry to "Plan Evolution Log" with justification
   - Explain how the change still serves the Ultimate Goal
4. **If you need to defer a task**:
   - Move it to "Explicitly Deferred" section
   - Provide strong justification
   - Explain impact on Acceptance Criteria
5. **If you discover new issues**: Add to "Open Issues" table

---

Note: You MUST NOT try to exit `start-rlcr-loop` loop by lying or edit loop state file or try to execute `cancel-rlcr-loop`

After completing the work, please:
0. If you have access to the `code-simplifier` agent, use it to review and optimize the code you just wrote
1. Finalize @/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/goal-tracker.md (this is Round 0, so you are initializing it - see "Goal Tracker Setup" above)
2. Commit your changes with a descriptive commit message
3. Write your work summary into @/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-0-summary.md
