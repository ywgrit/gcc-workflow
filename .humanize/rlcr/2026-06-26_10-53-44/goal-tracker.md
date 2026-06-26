# Goal Tracker

<!--
This file tracks the ultimate goal, acceptance criteria, and plan evolution.
It prevents goal drift by maintaining a persistent anchor across all rounds.

RULES:
- IMMUTABLE SECTION: Do not modify after initialization
- MUTABLE SECTION: Update each round, but document all changes
- Every task must be in one of: Active, Completed, or Deferred
- Deferred items require explicit justification
-->

## IMMUTABLE SECTION
<!-- Do not modify after initialization -->

### Ultimate Goal

修复 GCC workflow，使普通 GCC pass 开发和 bug 修复任务能够透明使用 `gccwiki` 与 `gcc-skill`。同时通过测试证明：draft 生成、Humanize gen-plan、RLCR 每一轮，以及 `gccwiki` 检索路径，都能保留或重新读取必要的 GCC 开发上下文。

## Test Topology

- 当前 session 运行外层 Humanize RLCR，用来修复 `gcc-workflow-agents` 本身。
- 当前 session 启动一个全新的测试 session。测试 session 不继承当前对话上下文，只能依赖目标 worktree 中的 `AGENTS.md`、可用 skills、文件系统和收到的普通 GCC 任务。
- 测试 session 使用 gccworkflow 生成 `docs/draft.md`；当前 session 只把 Humanize gen-plan 命令交给测试 session，测试 session 自己根据 `docs/draft.md` 运行 Humanize gen-plan，生成内层实现 plan。
- 当前 session 只把内层 Humanize RLCR 启动命令交给测试 session；测试 session 自己执行内层 Humanize RLCR setup、round work、summary 和 gate。
- 当前 session 事后审计测试 session 的 transcript、log、输出和生成文件，检查 draft、gen-plan、内层 RLCR 每一轮以及 `gccwiki` 查询是否满足验收标准。
- 如果任何一层不满足，当前 session 负责按层分析原因并修改 `AGENTS.md`、`gccwiki`、`gcc-skill`、查询脚本、aliases 或 plan wording。必要时参考 `/home/wx/Documents/github/llm-agent/llm-wiki-agent` 改进 `gccwiki`。

### Acceptance Criteria
<!-- Each criterion must be independently verifiable -->
<!-- Claude must extract or define these in Round 0 -->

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

---

## MUTABLE SECTION
<!-- Update each round with justification for changes -->

### Plan Version: 1 (Updated: Round 0)

#### Plan Evolution Log
<!-- Document any changes to the plan with justification -->
| Round | Change | Reason | Impact on AC |
|-------|--------|--------|--------------|
| 0 | Initial plan | - | - |

#### Active Tasks
<!-- Map each task to its target Acceptance Criterion and routing tag -->
| Task | Target AC | Status | Tag | Owner | Notes |
|------|-----------|--------|-----|-------|-------|
| task1: clean `AGENTS.md` workflow scope | AC-1 | pending | coding | claude | Remove target/quality/API-level constraints while preserving staged GCC workflow language. |
| task2: correct `gccwiki` and `gcc-skill` trigger descriptions | AC-2 | pending | coding | claude | Keep descriptions tied to real GCC development tasks, not audit-only terms. |
| task3: improve `gccwiki` natural-language retrieval | AC-3 | pending | coding | claude | Update ranking, aliases, or indices; reference `llm-wiki-agent` only if retrieval remains weak. |
| task4: remove user-visible evidence-pack requirements | AC-4 | pending | coding | claude | Keep audit checks in tests without forcing normal draft/plan headings. |
| task5: run direct validation checks | AC-1, AC-3, AC-4 | pending | coding | claude | Verify `AGENTS.md`, `gccwiki`, and query baselines. |
| task6: sync shared Codex skill configuration | AC-5 | pending | coding | claude | Update canonical config first if needed, run bootstrap, and inspect status. |
| task7: create real GCC test worktree | AC-6 | pending | coding | claude | Use a fresh worktree from `~/Documents/github/compiler/gcc`, not the canonical checkout. |
| task8: run clean test session for draft generation | AC-6 | pending | analyze | codex | Give a normal GCC task without mentioning workflow, skills, or expected evidence. |
| task9: hand gen-plan command to test session and audit result | AC-7 | pending | analyze | codex | Test session runs gen-plan from `docs/draft.md`; current session audits retained context. |
| task10: hand inner RLCR command to test session and audit every round | AC-8 | pending | analyze | codex | Test session runs setup/round/summary/gate; current session audits evidence use. |
| task11: diagnose and patch any failing layer | AC-9 | pending | coding | claude | Classify failures by draft, gen-plan, RLCR, skill trigger, or retrieval before patching. |
| task12: rerun failing checks and record final result | AC-1..AC-9 | pending | analyze | codex | Repeat only the failing scope until all acceptance criteria are verified. |

### Completed and Verified
<!-- Only move tasks here after Codex verification -->
| AC | Task | Completed Round | Verified Round | Evidence |
|----|------|-----------------|----------------|----------|

### Explicitly Deferred
<!-- Items here require strong justification -->
| Task | Original AC | Deferred Since | Justification | When to Reconsider |
|------|-------------|----------------|---------------|-------------------|

### Open Issues
<!-- Issues discovered during implementation -->
| Issue | Discovered Round | Blocking AC | Resolution Path |
|-------|-----------------|-------------|-----------------|
