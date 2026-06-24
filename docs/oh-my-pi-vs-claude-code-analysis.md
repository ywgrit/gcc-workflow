# oh-my-pi / oh-my-humanize 深入技术分析

## Fork 链与代码量对比

```
pi-mono (Mario Zechner / badlogic)
  │ 纯 TypeScript，通用 agent 框架
  │ ⭐ 64.9k  7.9k fork  237 release
  │
  └─► oh-my-pi (Can Bölük / can1357)
        │ + Rust 核心 (~55k 行)，17 个 crate
        │ + hashline 编辑、LSP、DAP、advisor、hindsight
        │ + 流规则、子代理+IRC、collab、浏览器、commit
        │ + 40+ provider、32 内置工具
        │ 包名 @oh-my-pi/*  命令名 omp
        │ ⭐ 18
        │
        └─► oh-my-humanize (Can Bölük / humanfia)
              同一个人，同一套代码
              仅增加: workflow 引擎 (35 文件)
              仅删除: jsonrpc, subprocess, acp-bridge, devin provider
              仅改名: omp → omh, omp.sh → omh.sh
              ⭐ 18
```

**核心发现：oh-my-humanize 不是重写，是 oh-my-pi 换名 + 加 workflow。** 所有被归因于 OMH 的"独特能力"——LSP、DAP、advisor、hindsight、hashline、流规则、子代理+IRC、collab、浏览器——全部在 oh-my-pi 中就已经存在。以下分析以 oh-my-pi 的代码为基础。

---

## 第一部分：oh-my-pi 相比 Claude Code / Codex CLI 的优势

### 总体判断

oh-my-pi 在任何单一推理任务上的"智力"不高于 Claude Code/Codex CLI——底层模型都一样。优势在三个维度：

1. **感知范围**：agent 能"看到"和"操作"的东西更多
2. **执行精度**：改代码更准（锚定编辑）、犯错能被实时纠正（流规则）
3. **持续积累**：跨会话记忆、智能提交、多格式规则兼容

以下逐个分析，每个能力对照 Claude Code 和 Codex CLI 的同类能力现状。

---

### 1. LSP 深度集成 —— 重构级代码理解

**代码位置**：`packages/coding-agent/src/lsp/` (6,630 行 TypeScript + Rust 客户端)

**实现细节**：

- LSP 客户端从 `lspmux` 进程启动各语言服务器，通过 JSON-RPC 通信
- 14 种操作：diagnostics, references, definition, hover, symbols, rename, codeAction, format, typeDefinition, implementation, completion, documentSymbol, workspaceSymbol, prepareRename
- `rename` 操作通过 `workspace/willRenameFiles` 级联更新 barrel exports、别名导入
- 文件内容自动同步：每次 `read` 工具调用触发 `didOpen`/`didChange` 通知
- 空闲超时自动关闭服务器进程，3 分钟失败退避

**与 Claude Code / Codex CLI 的对比**：

```
Claude Code 搜索代码:
  agent: grep -r "function_name" src/
  → 23 个匹配，其中 8 个是注释，5 个是同名不同函数
  → agent 需要手动过滤

oh-my-pi LSP:
  agent: lsp references → 当前符号的精确引用列表
  → 3 个引用，全部是准确的
  → 附带定义位置、hover 类型签名
```

| 操作 | Claude Code | Codex CLI | oh-my-pi LSP |
|------|:--:|:--:|:--:|
| 读诊断信息 | ❌ | ❌ | ✅ 实时诊断（全工作区错误/警告） |
| 跳转到定义 | 靠 grep | 靠 grep | ✅ 精确符号跳转 |
| 查找所有引用 | 靠 grep | 靠 grep | ✅ 符号级精确引用 |
| 重命名符号 | ❌ | ❌ | ✅ 更新 barrel export + 别名 |
| 代码补全 | ❌ | ❌ | ✅ completion 请求 |
| 代码动作（快速修复） | ❌ | ❌ | ✅ codeAction |
| 格式化 | ❌ | ❌ | ✅ format |
| 文档符号浏览 | ❌ | ❌ | ✅ documentSymbol |

**意义**：GCC 这种巨型 C 代码库里，函数名重复、宏展开后名称变化、跨文件引用复杂。grep 找"pass_early_local_passes"可能返回 40+ 个匹配，LSP 定位到唯一的符号定义。

---

### 2. DAP 调试器 —— Agent 可以直接调试

**代码位置**：`packages/coding-agent/src/dap/` (2,910 行 TypeScript)

**实现细节**：

- 28 种 DAP 操作：launch, attach, continue, step (in/out/over), pause, evaluate, setBreakpoints, stackTrace, scopes, variables, disassemble, readMemory, writeMemory 等
- 原生驱动 3 个调试器：lldb (C/C++/Rust)、dlv (Go)、debugpy (Python)
- Session 管理：多个并发调试会话，每个有独立断点表
- 断点序列化队列：防止并发的断点增删导致状态不一致
- 终端模式集成：attach 时自动处理终端输入输出

**关键数据结构**：

```typescript
interface DapSession {
  id: string;
  adapter: DapResolvedAdapter;     // lldb / dlv / debugpy
  client: DapClient;               // JSON-RPC 通信
  status: DapSessionStatus;         // running / stopped / exited
  breakpoints: Map<string, DapBreakpointRecord[]>;
  functionBreakpoints: DapFunctionBreakpointRecord[];
  instructionBreakpoints: DapInstructionBreakpoint[];
  dataBreakpoints: DapDataBreakpoint[];
}
```

**与 Claude Code / Codex CLI 的对比**：

```
典型场景：你的 C 程序 segfault，你让 agent 帮你找原因

Claude Code / Codex CLI:
  agent: "这是栈溢出，试试增大栈大小"     ← 靠推理，纯猜
  agent: "可能是指针，检查第 47 行"       ← 可能对可能错

oh-my-pi:
  agent: debug launch ./a.out
  → 程序在 0x1000005C4 segfault
  → stackTrace 定位到 src/main.c:47
  → variables 查看到指针是 NULL
  → evaluate sizeof(buf) 确认缓冲区太小
  → "buf 只有 64 字节，输入超过了导致溢出，改成 256"

  agent 不再"猜"bug，而是"调试"bug。
```

| 操作 | Claude Code | Codex CLI | oh-my-pi DAP |
|------|:--:|:--:|:--:|
| 启动/附加调试器 | ❌ | ❌ | ✅ launch / attach |
| 设置断点 | ❌ | ❌ | ✅ |
| 单步执行 | ❌ | ❌ | ✅ step in/out/over |
| 查看变量 | ❌ | ❌ | ✅ variables / evaluate |
| 查看堆栈 | ❌ | ❌ | ✅ stackTrace |
| 反汇编 | ❌ | ❌ | ✅ disassemble |
| 内存读写 | ❌ | ❌ | ✅ readMemory / writeMemory |

**意义**：GCC pass 开发时，生成的 GIMPLE 或 RTL 不对，想搞清楚中间表示在哪一步出了问题——可以直接挂 lldb 到 cc1 进程，断点在 pass 入口，查看着 pass 前后的数据结构。

---

### 3. Hashline 编辑 —— 用哈希锚点替代行号

**代码位置**：`packages/coding-agent/src/edit/hashline/` (7 文件)

**核心原理**：

```
传统编辑:
  model: write file: "把所有内容重新输出一遍，中间改一行"
  → 浪费 token，重打 95% 没改的内容
  → 可能在无关位置引入新 bug

Hashline:
  1. 读取文件时，为每行计算 content-hash
  2. 在行首注入 hash 标记 (例如 a3f2c1| original code line)
  3. model 编辑时只需要:
     "replace hash a3f2c1 with: new code line"
     "insert after hash b4e5d2: new line content"
     "delete hash c5f6a3"
  4. 执行时验证：hash 必须匹配当前文件内容
     - 如果锚点漂移（文件已被其他方式修改）→ 拒绝编辑，要求重读
     - 如果锚点匹配 → 精确替换
```

**参数 Schema** (`params.ts`)：

```typescript
// 使用 arktype 做参数验证，兼容多种 AI provider 的输出差异
const hashlineEditParamsSchema = inputAliasSchema
  .pipe(raw => {
    if (raw.input !== undefined || raw._input === undefined) return raw;
    return { ...raw, input: raw._input };  // _input → input 别名
  })
  .pipe(requiredInputSchema);
```

**效果（来自官方数据）**：

- Grok 4 Fast：相同任务少花 61% 输出 token
- 编辑错误率：传统方式平均每次任务 1-2 个编辑错误，hashline 接近零

**Claude Code / Codex CLI 的对策**：

两者都用传统的"全文重写"方式。Claude Code 通过 `edit` 工具做精确字符串替换（依赖 `old_string` 精确匹配），比纯 write 好，但 agent 仍需把整个 `old_string` 完整输出——如果 `old_string` 有 50 行，token 浪费仍然存在。

| 编辑方式 | token 效率 | 锚定可靠性 |
|----------|-----------|-----------|
| write (全文) | 最差 | 无锚定 |
| edit (old_string) | 中等 | 字符串精确匹配 |
| hashline (content-hash) | 最优 | 哈希匹配 + 漂移检测 |

---

### 4. 流规则（TTSR）—— 输出过程中实时纠正

**代码位置**：`capability/rule.ts`, `modes/controllers/omfg-rule.ts`, `edit/streaming.ts`

**核心原理**：

```
传统模式:
  模型输出 2000 行 → agent 写完了 → 你: "这里不对"
  → 浪费所有 token，重新开始

流规则:
  1. 设定规则: 匹配 /Box::leak/ 时触发
  2. 模型流式输出 "...然后我们用 Box::leak ..."
     → TTSR 检测到正则匹配
     → 流立刻中止 (abort)
     → 注入规则卡片: "⚠ 不要用 Box::leak，用 Arc<str>"
     → 从断点重试 (不是从头来)
  3. 模型重新输出: "...改为使用 Arc<str> ..."
```

**规则定义** (`RuleFrontmatter`)：

```typescript
interface RuleFrontmatter {
  condition?: string | string[];       // 正则条件
  astCondition?: string | string[];    // ast-grep 模式条件 (仅 edit/write)
  scope?: string | string[];           // 匹配作用域: text, thinking, tool:edit(*.ts)
  interruptMode?: "never" | "prose-only" | "tool-only" | "always";
}
```

**中断模式**：
- `never`：不中断流，仅事后审查
- `prose-only`：只在模型输出散文时中断（不中断工具调用）
- `tool-only`：只在工具调用时中断
- `always`：任何时候匹配都中断

**支持多种规则格式**：Cursor `.mdc`、Windsurf `.md`、Cline `.clinerules` 等，无需迁移。

```
举例: 一个好规则

项目规则 (Cursor 格式):
---
condition: "malloc\\s*\\("
scope: tool:edit(*.c)
interruptMode: tool-only
---
不要直接使用 malloc()。本项目的内存管理策略统一使用 xmalloc()
包装函数，它在分配失败时调用 fatal_error() 而非返回 NULL。
```

**Claude Code / Codex CLI**：均无此能力。规则只能在 prompt 中注入作为上下文，无法在流中实时拦截。

---

### 5. Advisor 模型 —— 第二双眼睛实时审查

**代码位置**：`packages/coding-agent/src/advisor/` (822 行 TypeScript)

**核心原理**：

```
┌─────────────────┐      ┌──────────────────┐
│   主模型 (Primary) │      │  Advisor 模型     │
│  Claude Opus     │      │  GPT-5.5 / Haiku │
│                  │      │                  │
│  写代码 →────────┼─────►│  读每一步输出     │
│                  │      │  注入审查意见     │
│  收到意见 ←──────┼──────┤  severity:       │
│  继续写          │      │   nit/concern/   │
│                  │      │   blocker        │
└─────────────────┘      └──────────────────┘
      主上下文              独立上下文
      200k tokens           独立配置
```

**关键实现细节** (`runtime.ts`)：

```typescript
export class AdvisorRuntime {
  #pending: PendingDelta[] = [];    // 待发送的主模型增量
  #backlog = 0;                     // 积压量
  #consecutiveFailures = 0;         // 连续失败计数
  #seenContext = new Map();         // 已见上下文（避免重复发送）

  // 主模型每回合输出后，渲染 delta 发给 advisor
  // advisor 返回建议后，enqueueAdvice 注入主会话
}
```

- **独立上下文**：advisor 有自己的上下文窗口，不受主模型压缩影响
- **上下文维护**：主模型压缩后 advisor 自动 re-prime
- **去重机制**：`#seenContext` 避免重复发送相同的计划/规则文本
- **失败容忍**：advisor 挂了不影响主模型继续工作

**与 Claude Code / Codex CLI 对比**：

两者都没有并行的实时审查模型。Claude Code 的 `/review` 是事后检查 diff，不是实时审查每一步。

---

### 6. Hindsight 记忆 —— 跨会话知识积累

**代码位置**：`packages/coding-agent/src/hindsight/` (10 文件, 2,534 行)

**架构分层**：

```
┌──────────────────────────────────────┐
│  Agent 会话                           │
│  retain("事实")  recall("查询")       │
│  reflect("总结")                      │
├──────────────────────────────────────┤
│  HindsightSessionState               │
│  • 子代理 alias 父状态（不重复写入）    │
│  • 自动保留：每 N 轮 retain 一次       │
│  • 自动召回：首轮自动 recall          │
├──────────────────────────────────────┤
│  HindsightClient (HTTP API)          │
│  • retain / recall / reflect / list  │
│  • 银行管理、文档管理                  │
├──────────────────────────────────────┤
│  Hindsight Server (外部服务)          │
│  • 向量存储 + 全文搜索               │
│  • 语义 Recall + BM25 混合检索       │
│  • 自动整合 (consolidation)          │
└──────────────────────────────────────┘
```

**核心工具**：

| 工具 | 作用 | 调用时机 |
|------|------|---------|
| `retain` | 保存一条事实 | agent 发现重要信息时 |
| `recall` | 搜索相关记忆 | 每会话首轮自动召回 + agent 主动查询 |
| `reflect` | 跨多条记忆综合回答 | 复杂查询需要综合 |
| `memory_edit` | 编辑/删除记忆 | 修正错误记忆 |
| `search_tool_bm25` | BM25 全文搜索 | 关键字搜索 |

**心智模型（Mental Models）**：

```typescript
// mental-models.ts
// 心智模型是持续维护的命名摘要，存储在 Hindsight 服务端
// 在新建银行时自动播种（seeds.json）
// consolidation 后自动刷新
// 作为 <mental_models> 块注入每轮 prompt

interface MentalModelSeed {
  id: string;
  name: string;             // 例如 "user-preferences", "gcc-pass-patterns"
  sourceQuery: string;      // 用于生成摘要的查询
  tags: string[];           // 标签过滤
  trigger?: MentalModelTrigger;  // 何时刷新
}
```

**种子数据** (`seeds.json`)：预定义的心智模型模板，在首次创建银行时自动创建。例如可以预设"用户编码偏好"、"项目惯用模式"等。

**银行作用域（Bank Scope）**：

```typescript
// bank.ts
// 支持多级作用域：
// - global: 跨所有项目
// - per-project-tagged: 每个项目一个银行
// - per-project: 每个项目独立银行
```

**与 Claude Code 的 `/memory` 对比**：

| 维度 | Claude Code /memory | oh-my-pi Hindsight |
|------|---------------------|-------------------|
| 存储 | 本地文件系统 | 远程向量数据库 (HTTP API) |
| 检索 | 文件名匹配 + grep | 语义搜索 + BM25 混合 |
| 自动召回 | 每次对话加载全部 | 首轮智能召回相关记忆 |
| 自动保留 | ❌ | ✅ 每 N 轮自动 retain |
| 综合查询 | ❌ | ✅ reflect 工具 |
| 心智模型 | ❌ | ✅ 预种子 + 自动刷新 |
| 子代理 | N/A | alias 父状态，不重复写入 |

---

### 7. 子代理 + IRC —— 多 agent 并行协作

**代码位置**：`packages/coding-agent/src/task/` + `tools/irc.ts`

**子代理系统**：

```typescript
// task/agents.ts - 预定义的 agent 类型
const EMBEDDED_AGENT_DEFS = [
  { name: "explore",   description: "代码库搜索探索" },
  { name: "plan",      description: "架构设计规划" },
  { name: "designer",  description: "详细设计" },
  { name: "reviewer",  description: "代码审查" },
  { name: "librarian", description: "文档/知识检索" },
  { name: "oracle",    description: "技术咨询" },
  { name: "task",      description: "通用子代理" },
];
```

**工作树隔离** (`worktree.ts`)：

```typescript
// 每个子代理在独立的 git worktree 中运行
// - 支持 git 和 jujutsu (jj)
// - 自动检测嵌套 git 仓库
// - 完成后自动清理（如果无变更）
// - 隔离策略: APFS / btrfs / zfs / overlayfs / projectfs
```

**IRC 代理间通信** (`tools/irc.ts`)：

```typescript
// 子代理之间可以互相发消息
const ircSchema = type({
  op: "'send' | 'wait' | 'inbox' | 'list'",
  "to?": "string",        // 接收方 agent id
  "message?": "string",    // 消息内容
  "await?": "boolean",     // 是否等待回复
  "timeoutMs?": "number",  // 等待超时
});
```

- `send`：发送消息给指定 agent
- `wait`：等待特定 agent 的消息
- `inbox`：查看待处理消息
- `list`：列出所有可寻址 peer

**典型场景**：

```
主 agent: "检查整个项目的 exports 是否正确"
  ├─► 子代理 A (ComponentsExports): 检查 components/ 目录
  ├─► 子代理 B (RoutesExports):     检查 routes/ 目录
  │     │
  │     ├─► IRC: "发现 components/Button 的 export 被改名了，你那边呢？"
  │     │   ←─ IRC: "routes/ 没问题，但有个 barrel import 指向旧路径"
  │     │
  │     └─► 汇总: 两个子代理通过 IRC 协调，发现了跨目录的不一致
  │
  └─► 主 agent 收到两个子代理的结构化返回（JSON Schema 验证过）
```

**与 Claude Code 的 task 对比**：

| 维度 | Claude Code task | oh-my-pi task |
|------|-----------------|---------------|
| 隔离方式 | Worktree | Worktree (更多策略) |
| 代理间通信 | ❌ 无 | ✅ IRC bus |
| 结构化返回 | 通过 schema 参数 | ✅ JSON Schema + JTD 双重支持 |
| 预定义代理类型 | ❌ 无 | ✅ 7 种 |
| 输出渲染 | 文本 | TUI 卡片（成本、耗时、状态） |

---

### 8. Python / JS 持久内核（Eval）

**代码位置**：`packages/coding-agent/src/eval/` (2,256 行)

**原理**：

```
Bun Worker 进程中运行持久化的 Python 和 JavaScript 内核
  - Python: 通过子进程运行，session 持久化
  - JavaScript: 在 Bun 中直接运行，session 持久化

agent 可以:
  kernel 1: import pandas; df = pandas.read_csv("data.csv")
  kernel 2: df.describe()
  kernel 3: df.groupby("category").mean()

同一个 Python 进程，变量跨调用保持！
不需要每次重新 import pandas
```

**桥接机制**：

```typescript
// agent-bridge.ts - agent 可以回调自身工具
// 在 eval cell 中，Python 脚本可以通过桥接调用:
//   read("src/main.c")     → 读取文件
//   search("function_name") → 搜索代码
//   bash("gcc -c test.c")   → 执行命令
```

**Claude Code**：bash 工具可以执行 Python 脚本，但每次是新的进程。无状态持久化。读完 100MB CSV 后下一次调用需要重读。

---

### 9. 智能 Commit

**代码位置**：`packages/coding-agent/src/commit/` (15 文件)

**处理流程**：

```
1. git diff --cached → 获取暂存区变更
2. 分析变更文件依赖关系:
   - source → test → docs → config 的优先级链
   - 循环依赖检测
3. 使用 LLM 做语义拆分:
   - map-reduce: 文件多时先分组再分析
   - 每组的变更摘要
4. 生成依赖排序的原子提交:
   commit 1: "fix: correct GIMPLE folding in tree-ssa-forwprop"
   commit 2: "test: add testcase for tree-ssa-forwprop folding fix"
   commit 3: "docs: update changelog for forwprop fix"
```

**Map-Reduce 策略** (`map-reduce.ts`)：

```typescript
// 当变更文件超过阈值时，使用 map-reduce
// map: 每组文件独立分析 → reduce: 合并为最终提交方案
async function shouldUseMapReduce(files: string[]): boolean {
  // 文件数 > 阈值 或 总行数 > 阈值 时启用
}
```

**Claude Code / Codex CLI**：两者都能写 commit message，但不能自动拆分不相关变更、不能依赖排序、不能检测循环依赖。

---

### 10. Rust 原生工具 —— 零 Fork/Exec

**代码位置**：`crates/` (17 个 Rust crate, ~55k 行)

**为什么重要**：

```
Claude Code / Codex CLI:
  grep pattern src/ → fork grep 子进程 → 等退出 → parse 输出
  find . -name "*.c" → fork find 子进程 → 等退出 → parse 输出

  每次 fork 有开销（特别是 macOS）
  输出需要 parse（格式可能因 locale/版本不同变化）
  子进程生命周期不可控

oh-my-pi:
  原生 ripgrep 库调用 → 直接返回结构化结果
  原生 glob 库调用 → 直接返回文件列表
  无 fork、无 parse、热路径在 libuv 线程池上
```

**Rust crates 清单**：

| Crate | 行数 | 功能 |
|-------|------|------|
| pi-grep | 1,900 | ripgrep 正则搜索，并行/顺序，glob+类型过滤 |
| pi-shell | 3,700 | 嵌入式 bash，持久会话，超时/中止 |
| pi-text | 1,450 | ANSI 感知宽度/截断/列切片 |
| pi-summary | 1,040 | Tree-sitter 结构化源码摘要 |
| pi-ast | 1,000 | ast-grep 模式匹配与重写 |
| pi-fs_cache | 840 | mtime 键控文件缓存 |
| pi-highlight | 470 | 语法高亮，11 种语义类别 |
| pi-pty | 455 | PTY 分配（sudo/ssh 交互）|
| pi-glob | 410 | glob 发现，类型过滤，gitignore 尊重 |
| pi-workspace | 385 | 工作区遍历 |
| pi-fd | 250 | find 替代 |
| pi-tokens | 65 | O200k/Cl100k BPE token 计数 |
| pi-sixel | 55 | 图像解码→SIXEL 终端渲染 |
| pi-iso | 245 | 工作区隔离 (APFS/btrfs/zfs/overlayfs) |
| pi-prof | 240 | 环形缓冲区 profiler，火焰图输出 |
| pi-ps | 195 | 跨平台进程树管理 |
| pi-clipboard | 80 | 系统剪贴板 |
| pi-keys | 1,490 | Kitty 键盘协议 + xterm 回退 |

---

### 11. 其他重要能力

**Collab（协作会话）** (`collab/` 5 文件, 1,789 行)：

- `/collab` 生成会话分享链接 + QR 码
- 帧客户端加密，中继不持有密钥
- 读写对等（pair programming）或只读（旁观）

**真实浏览器** (`tools/browser/`)：

- Puppeteer + Chromium/CDP
- Stealth 模式（不被检测为 headless）
- `browser` 工具可以操作登录后的页面、SPA、Slack 等

**内部 URL 协议** (`internal-urls/` 20 文件)：

- `pr://1428` → GitHub PR 数据
- `issue://42` → Issue 数据
- `rule://box-leak` → 项目规则
- `skill://gcc-skill/reference/06` → skill 参考文档
- `conflict://3` → 合并冲突
- `agent://explorer` → 代理定义
- 所有 FS 工具（read/search/find）透明解析

**多格式规则兼容** (`discovery/`)：

- `.mdc` (Cursor)
- `.clinerules` (Cline)
- `AGENTS.md` (Codex)
- `.github/copilot-instructions.md` (Copilot)
- `.cursorrules` (Cursor 旧格式)
- `.windsurfrules` (Windsurf)
- `.gemini/settings.json` (Gemini CLI)

首次运行时自动从这些目录读取配置，无需迁移脚本。

---

## 第二部分：Workflow 引擎深度分析

### 为什么需要 Workflow 引擎？

日常开发中大量任务是**多步骤的、有分支的、需要审批的**：

```
"审查 PR → 修复问题 → 跑测试 → （通过→提交 / 失败→返回修复）"
```

裸用 agent 对话做这些：
- agent 可能跳过步骤
- 某步出错后不知从哪重来
- 你无法审查中间决策
- 不能分发给同事用

Workflow 引擎把这类流程**编码为有状态的 DAG**。

---

### 系统架构

```
┌──────────────────────────────────────────────────────────┐
│                     .omhflow Artifact                     │
│                                                          │
│  ┌────────────────────────────────────────────────────┐  │
│  │             WorkflowDefinition                      │  │
│  │  • nodes: WorkflowNode[]     (agent/script/human/  │  │
│  │                                review)             │  │
│  │  • edges: WorkflowEdge[]     (condition + label)   │  │
│  │  • stateSchema               (JSON Schema)         │  │
│  │  • models: WorkflowModels    (per-role bindings)   │  │
│  │  • resources: ResourceDecl[] (prompts/scripts/     │  │
│  │                                data files)         │  │
│  │  • capabilities              (tool/agent/plugin    │  │
│  │                                contracts)          │  │
│  │  • subflows                  (composable modules)  │  │
│  │  • checkpointPolicy          (save/restore)        │  │
│  │  • changePolicy              (mid-run edits)       │  │
│  │  • migrations                (version upgrades)    │  │
│  └────────────────────────────────────────────────────┘  │
│                                                          │
│  ┌────────────────────────────────────────────────────┐  │
│  │             FlowFreeze                             │  │
│  │  • 所有资源文件的 hash + 内容快照                     │  │
│  │  • canonicalGraphHash (图结构指纹)                   │  │
│  │  • staticCheckReport (语义验证)                      │  │
│  │  • sourceMapping (原始路径映射)                      │  │
│  └────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────┘
```

---

### 节点类型

```typescript
type WorkflowNodeType = "agent" | "script" | "human" | "review";

// Agent 节点 — LLM 驱动的步骤
interface WorkflowAgentNode {
  type: "agent";
  prompt: WorkflowPromptSource;     // inline | file | state | output | template
  model?: WorkflowModelContext;     // 角色、selector、候选、不可用策略
  constraints?: string;             // 额外约束
  output?: WorkflowOutputSpec;      // 结构化输出 schema
  maxRetries?: number;
}

// Script 节点 — 确定性执行
interface WorkflowScriptNode {
  type: "script";
  language: "js" | "py" | "sh";
  script: string;                    // 脚本内容或文件路径
  timeout?: number;                  // 最长 1 小时
}

// Human 节点 — 等待人的决策
interface WorkflowHumanNode {
  type: "human";
  question: string;                  // 展示给用户的决策问题
  options?: string[];                // 可选选项
}

// Review 节点 — 自动审查
interface WorkflowReviewNode {
  type: "review";
  target: string;                    // 审查哪个节点的输出
  dimensions?: string[];             // 审查维度
}
```

---

### 状态机

```
Family (一次 workflow 调用)
  │
  ├─► Freeze 1
  │     ├─► Attempt 1  [running → completed]
  │     └─► Attempt 2  [running → stop_requested → stopped]  ← 手动暂停
  │
  ├─► Freeze 2 (图结构或资源变更后)
  │     ├─► Attempt 3  [running → completed]
  │     │     ├─► Checkpoint A (节点 review 完成后)
  │     │     └─► Checkpoint B (节点 test 开始前)
  │     └─► Attempt 4  [running → failed]  ← 从 Checkpoint A 恢复后重试失败
  │
  └─► Freeze 3
        └─► Attempt 5  [running → completed]
```

状态层级：
- **Family**：一次 workflow 调度，可以有多个 freeze（图被编辑了）
- **Freeze**：图 + 资源的特定快照，可以有多个 attempt
- **Attempt**：一次执行尝试，可以有多个 activation
- **Activation**：单个节点的执行
- **Checkpoint**：在 attempt 中创建的保存点

---

### 调度器

**代码位置**：`workflow/scheduler.ts`

```typescript
export async function runWorkflowScheduler(
  definition: WorkflowDefinition,
  options: WorkflowSchedulerOptions,
): Promise<WorkflowSchedulerResult> {
  // 1. 初始化状态
  const state = options.initialState ?? {};
  const activations: WorkflowActivation[] = [];

  // 2. 确定起始节点
  const frontier = options.startNodeIds ?? [options.startNodeId];

  // 3. 主循环
  while (frontier.length > 0 && !limitReached) {
    // 3a. 评估哪些节点可以执行（入边条件满足）
    // 3b. 并行启动所有可执行节点
    // 3c. 等待并行执行完成
    // 3d. 收集输出，更新状态
    // 3e. 评估出边，确定新的 frontier
    // 3f. 检测循环，管理 maxActivations
  }

  return { activations, limitReached, frontierNodeIds, state };
}
```

**并行策略**：
- 入边全部完成的节点自动进入 frontier
- frontier 中的节点全部并行执行
- 使用 `maxNodeActivations` 限制并发数
- 循环边通过 `maxActivations` 上限 + join key 去重控制

---

### 条件路由

**代码位置**：`workflow/condition.ts` (12,641 字节)

```typescript
// 从节点 A 到节点 B 的边可以带条件
interface WorkflowEdge {
  from: string;
  to: string;
  condition?: WorkflowCondition;  // 条件表达式
  label?: string;                  // "测试通过" / "测试失败"
}

// 条件语法
type WorkflowCondition =
  | ComparisonCondition    // state.test_result == "pass"
  | BooleanCondition       // state.all_passed AND state.reviewed
  | NegationCondition      // NOT state.failed
  | ...
```

状态在节点间通过 patch 传播：

```typescript
// 节点输出 "patch: { test_result: 'pass' }"
// → 合并到全局 state
// → 下一条边的 condition 评估 state.test_result == "pass"
// → true → 走"通过"分支，false → 走"失败"分支
```

---

### 检查点与恢复

**代码位置**：`workflow/lifecycle.ts` (48,768 字节)

```typescript
// 创建检查点
function createWorkflowCheckpoint(...): WorkflowCheckpointSnapshot {
  // 冻结当前:
  // - 所有 activations 的状态
  // - 全局 state
  // - frontier 节点
  // - runtime binding
}

// 从检查点恢复
function restartWorkflowAttempt(
  checkpointId: string,
  ...
): WorkflowRunAttemptSnapshot {
  // 恢复:
  // - 从检查点加载 state
  // - 重建 frontier
  // - 重新绑定模型
  // - 重新开始调度
}
```

**什么时候创建检查点**：
- 每个节点完成后（自动，如果策略允许）
- 用户手动 `/workflow checkpoint`
- Human 节点等待审批时（自动）

---

### 变更请求（Change Requests）

**代码位置**：`workflow/change-request-file.ts` (21,483 字节)

Workflow 运行时可以修改自身：

```
执行到第 3 步的 agent 节点，agent 发现：
"现有的 prompt 没有考虑 X 情况，应该加一个处理 X 的步骤"

→ agent 提出 change request（新增一个节点 + 重连边）
→ changePolicy.humansCanApprove = true
→ 用户看到审批请求: "Agent 建议加一个处理 X 的步骤，接受？"
→ 用户批准 → 图结构实时更新 → 继续执行
```

```typescript
interface WorkflowChangePolicy {
  agentsCanPropose: boolean;      // agent 能否提出变更
  humansCanApprove: boolean;      // 是否需要人审批
  supervisorsCanApprove?: boolean; // 监督者能否审批
}
```

---

### 冻结与分发

**代码位置**：`workflow/freeze.ts` (17,649 字节)

```typescript
interface FlowFreeze {
  id: string;
  flowPath: string;                    // .omhflow 文件路径
  resourceDir: string;                 // 资源目录
  mainContentHash: string;             // 主文件哈希
  canonicalGraphHash: string;          // 图结构指纹
  resourceSnapshots: FlowFreezeResourceSnapshot[];  // 所有资源快照
  staticCheckReport: WorkflowStaticCheckReport;     // 语义验证报告
  definition: WorkflowDefinition;      // 完整的工作流定义
}
```

分发流程：
```bash
# 开发者 A: 冻结
/workflow freeze ./my-flow.omhflow

# 发给我
# → 一个 .omhflow 文件（包含定义 + 所有资源内联）

# 我: 加载并运行
omh workflow start ./my-flow.omhflow
```

---

### Graph View（TUI 可视化）

**代码位置**：`workflow/graph-view.ts` (83,244 字节)

终端内实时渲染工作流图：

```
  ╔══════════════════════════════════╗
  ║  Family: review-and-fix         ║
  ║  Attempt: 3  Status: running    ║
  ║  Active agents: 2               ║
  ╠══════════════════════════════════╣
  ║                                  ║
  ║  ┌─────────┐                    ║
  ║  │✅ review │                    ║
  ║  └────┬────┘                    ║
  ║       │                         ║
  ║  ┌────▼────┐    ┌──────────┐   ║
  ║  │🔄 fix   │    │⏳ approve │   ║
  ║  └────┬────┘    └──────────┘   ║
  ║       │                         ║
  ║  ┌────▼────┐                    ║
  ║  │⏳ test  │                    ║
  ║  └─────────┘                    ║
  ║                                  ║
  ║  Checkpoints: 2  Changes: 1     ║
  ║  Actions: [s]top [c]heckpoint   ║
  ╚══════════════════════════════════╝
```

每个节点显示状态：
- `⏳` pending / frontier — 等待入边
- `🔄` running — 正在执行
- `✅` completed — 已完成
- `💾` checkpointed — 已完成 + 已保存检查点
- `❌` failed — 失败
- `⏸️` aborted — 中止

---

### Prompt 拼装系统

**代码位置**：`workflow/prompt-source.ts` (9,576 字节)

```typescript
type WorkflowPromptSource =
  | WorkflowInlinePromptSource     // prompt: "审查以下代码..."
  | WorkflowFilePromptSource       // promptFile: "./prompts/review.md"
  | WorkflowStatePromptSource      // promptFrom: "review_target" (从 state 取)
  | WorkflowOutputPromptSource     // promptFromOutput: "node-id" (从前节点输出取)
  | WorkflowHumanPromptSource      // promptFromHuman: "修改意见" (从 human 节点取)
  | WorkflowTemplatePromptSource;  // prompt: "{{state.review_target}}" (模板)
```

支持从多个来源拼装 prompt、Handlebars 模板绑定、文件内联到 freeze。

---

### 与 Humanize RLCR 循环的关系

Humanize 插件在你的 GCC 项目里做的：

```
研究 wiki → draft.md → gen-plan → RLCR 循环
```

在 OMH workflow 中的等价表达：

```yaml
nodes:
  research:
    type: agent
    prompt: |
      研究 GCCWiki 和 gcc-skill，分析实现方案
      参考 users_guide.md 中的参考实现

  draft:
    type: agent
    prompt: |
      基于研究成果，写出实现草案到 docs/draft.md
      包含: 插入位置、核心算法、数据结构、测试计划

  gen_plan:
    type: agent
    prompt: |
      将 draft.md 转为详细实现计划
      包含: 文件清单、修改步骤、API 列表、风险点

  # RLCR 循环的实现: agent 节点 + review 节点形成循环
  implement:
    type: agent
    prompt: "实现计划中的下一个步骤。参考当前 state.step。"

  review:
    type: review
    target: implement
    dimensions: ["正确性", "GCC 惯用模式", "changelog 格式"]

  iterate:
    type: agent
    prompt: "根据 review 意见修改代码"

  test:
    type: script
    language: sh
    script: |
      cd gcc-build && make check-gcc RUNTESTFLAGS="tree-ssa.exp"

edges:
  - { from: "research",   to: "draft" }
  - { from: "draft",      to: "gen_plan" }
  - { from: "gen_plan",   to: "implement" }
  - { from: "implement",  to: "review" }
  - { from: "review",     to: "iterate",    condition: "state.needs_fix" }
  - { from: "review",     to: "test",       condition: "NOT state.needs_fix" }
  - { from: "iterate",    to: "implement" }  # 循环回到实现
  - { from: "test",       to: "approve" }
  - { from: "approve",    to: null }         # exit
```

**本质差异**：

| 维度 | Humanize RLCR | OMH Workflow |
|------|--------------|--------------|
| 循环机制 | 硬编码的命令序列 | DAG 边 + 条件路由 |
| 可定制性 | 只能按 RLCR 方式 | 任意图结构 |
| 分发 | 插件安装 | .omhflow 文件 |
| 检查点 | 无 | 任意节点 |
| 可视化 | 无 | TUI 图 |
| 适用场景 | GCC 开发 | 任何多步骤任务 |

**Humanize 是 OMH workflow 的一个特化实例，专注于 GCC pass 开发的 "实现→审查→迭代" 循环。OMH workflow 是一个通用框架，可以表达 Humanize 的流程，也可以表达任何其他工作流。**

---

## 总结

### oh-my-pi/OMH 的不可替代优势

1. **LSP + DAP**：agent 拥有 IDE 级别的代码理解和调试能力
2. **Hashline**：锚定编辑，省 token、减少错误
3. **流规则**：实时纠正，输出过程中介入
4. **Advisor**：第二模型并行审查
5. **Hindsight**：跨会话知识积累，心智模型
6. **子代理 + IRC**：结构化并行，代理间协作
7. **Eval 内核**：Python/JS 持久状态
8. **Rust 原生**：零 fork/exec，进程内工具
9. **智能 Commit**：拆分 + 依赖排序
10. **Workflow**：任意 DAG 工作流编排（OMH 独有）

### 不可替代吗？

不。Claude Code / Codex CLI 可以通过迭代实现所有这些功能。但 oh-my-pi 已经做了，且做得很深——不是浅层的 prompt 封装，而是深入到编译工具链（Rust N-API）、编辑器协议（LSP/DAP）、浏览器协议（CDP）的系统级集成。

**对 GCC 开发而言**：如果你主要瓶颈是代码准确性（正确性），选 Claude Opus + GCCWiki 知识库就够了。如果瓶颈是流程效率（研究遗漏、测试跳过、重试成本），OMH 的 workflow 引擎更合适。
