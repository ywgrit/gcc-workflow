# GCCWiki 查询效果评估与后续改进设计

本文记录这次围绕 `gccwiki` 查询能力的讨论、实验结果、问题归因和下一步测试设计。

核心结论：
- 当前 `gccwiki` 的英文技术查询效果已经比较可靠。
- 49 个手工确认答案位置的 gold query，当前都能把正确 primary page 排第一。
- 混合中文/英文的口语查询已经能覆盖不少场景，但仍有一些中文意图词识别不稳定。
- 查询不准的主要原因不是 wiki 大目录组织方式，而是 query 脚本和页面检索字段还不够完善。


## 1. 当前 GCCWiki 是如何查找页面的

用户在 Codex 中问一个 GCC internals 问题时，理想流程是：

1. 先根据问题读 `skills/gccwiki/index.md`。
2. 根据问题类型读对应 query index：
   - `skills/gccwiki/queries/by-ir-level.md`
   - `skills/gccwiki/queries/by-pass-type.md`
   - `skills/gccwiki/queries/by-problem.md`
   - `skills/gccwiki/queries/by-technique.md`
1. ==如果人工导航不明显== @@ 怎么判定？，再运行：

```bash
python3 skills/gccwiki/scripts/query.py "<question>" --compact --limit 10
```

`query.py` 做的是本地检索，不调用 LLM。

它会读取：
- wiki 页面 frontmatter
- 页面标题
- 页面 tags
- 页面 type，例如 `component`、`technique`、`pass`、`pattern`
- 页面正文
- `skills/gccwiki/data/aliases.yaml`
然后给每个页面打分，按分数排序。

注意：当前主仓库版本的 `query.py` 没有 `--expand-graph` 参数，也不会直接读取 `graph/graph.json` 做扩展；图谱扩展属于后续增强方向或 worktree 中的实验能力。

### 1.1 查询不是只依靠 `query.py`

需要区分两层：

1. 脚本层：负责找候选页面。
2. 当前 Codex / agent 层：负责判断候选结果、继续读页面、追证据并综合回答。

所以实际链路不是：

```text
用户问题 -> query.py -> 直接答案
```

而是：

```text
用户问题
  -> Codex 判断查询策略
  -> index.md / queries/*.md / query.py / grep_wiki.py 找候选页面
  -> get_page.py 或直接读取具体 wiki 页面
  -> 必要时继续追 related / sources / graph 邻居
  -> Codex 综合回答
  -> 有沉淀价值时保存为 synthesis
```

也就是说，`query.py` 的职责是“召回和排序可能相关的页面”，不是“生成最终答案”。

### 1.2 GCCWiki 和 KernelWiki 在查询入口上的差异

GCCWiki 当前查询入口主要包括：

- `index.md`：总入口。
- `queries/by-ir-level.md`、`queries/by-pass-type.md`、`queries/by-problem.md`、`queries/by-technique.md`：人工导航索引。
- `scripts/query.py`：自然语言或关键词检索。
- `scripts/get_page.py`：按页面 id/path 读取具体页面。
- `scripts/grep_wiki.py`：正则搜索正文。
- `graph/graph.json` + 图谱扩展：属于后续增强方向或 worktree 实验；当前主仓库 `query.py` 尚未提供 `--expand-graph`。

KernelWiki 也是类似的两层设计，不是只靠 `query.py`。它的 `SKILL.md` 里把查询分成多条路径：

- unified search：`scripts/query.py`。
- specific page fetch：`scripts/get_page.py`。
- regex search：`scripts/grep_wiki.py`。
- pre-built query indices：`queries/by-problem.md`、`queries/by-technique.md`、`queries/by-hardware-feature.md`、`queries/by-kernel-type.md`、`queries/by-language.md`、`queries/by-repo.md`。
- primer/schema/examples：用于让 agent 先理解 wiki 的主题图、schema 和典型查询模式。

因此两者的共同点是：

- 脚本只负责检索、过滤、排序或读取页面。
- 最终答案由当前 agent 生成。
- 高质量回答依赖 agent 继续读页面正文、追 sources，并判断 confidence / verified 之类的证据强度。

两者的主要差别是：

- KernelWiki 的查询入口更偏结构化检索，特别强调 `--repo`、`--language`、`--architecture`、`--symptom`、`--has-code` 等 frontmatter/资产过滤。
- GCCWiki 的查询入口更偏 GCC internals 自然语言问题，强调 pass、IR level、API/symbol、testsuite、value-range、migration、graph 邻居和 synthesis 沉淀。
- GCCWiki 后续如果要继续提升，应该保留当前自然语言排序能力，同时借鉴 KernelWiki 的更多结构化入口和 query indices。

## 1.3 重新核对后的准确查询链路

这里重新按当前主仓库实现核对一次，避免把“脚本检索”和“LLM 读取回答”混成一件事。

核对对象是：

```text
/home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gccwiki/SKILL.md
/home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gccwiki/scripts/query.py
/home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gccwiki/scripts/get_page.py
/home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gccwiki/scripts/grep_wiki.py
```

当前主仓库的准确结论是：

```text
query.py 会扫描 wiki 页面用于打分，但不会把所有页面正文输出给 LLM。
query.py 输出的是候选页面的 id、title、type、tags、related、sources、file 等元数据。
LLM 要回答问题，必须再读取具体页面正文，例如用 get_page.py、直接 Read 文件，或用 grep_wiki.py 看命中片段。
```

所以它不是：

```text
用户问题 -> query.py 检索所有页面 -> LLM 自动读完所有页面 -> 回答
```

而是：

```text
用户问题
  -> Codex 根据 SKILL.md 选择查询入口
  -> 先看 index.md / queries/*.md，或运行 query.py 找候选页
  -> query.py 只做本地过滤、打分、排序，输出候选页元数据
  -> Codex 再用 get_page.py / Read / grep_wiki.py 读取真正相关的页面内容
  -> Codex 追 related / sources，判断 confidence 和证据强度
  -> Codex 综合回答；有沉淀价值时再写 synthesis
```

### 1.3.1 SKILL.md 定义的是 agent 查询策略

`SKILL.md` 不是查询脚本，但它决定 Codex 应该怎么查。

它要求：

1. 先从 `index.md` 开始。
2. 根据问题类型选择人工导航索引：
   - pass 设计：`queries/by-ir-level.md`
   - 研究现有 pass：`queries/by-pass-type.md`
   - ICE / wrong-code / regression：`queries/by-problem.md`
   - API 或调试技术：`queries/by-technique.md`
3. 当“不知道该读哪页”时，才运行 `scripts/query.py`。
4. 打开页面后，要继续跟 `related:` 和 `sources:`。
5. 回答时要引用 page id，不要只引用文件名。

这说明 GCCWiki 的查询不是纯脚本自动化，而是：

```text
人工导航规则 + 本地检索脚本 + Codex 继续读页面和追证据
```

### 1.3.2 query.py 的真实职责

当前主仓库 `query.py` 的职责是候选页召回和排序。

它做的事情：

1. `load_all_pages()` 只扫描：

```text
skills/gccwiki/wiki/**/*.md
```

2. 只收集 frontmatter 里有 `id` 的页面。
3. 读取：
   - `id`
   - `title`
   - `tags`
   - `type`
   - `ir_level`
   - `pass_category`
   - `source_file`
   - `_path`
   - `related`
   - `sources`
   - 页面正文
4. 读取 `data/aliases.yaml` 做关键词扩展。
5. 应用命令行过滤：
   - `--type`
   - `--ir-level`
   - `--tag`
   - `--confidence`
6. 用关键词给页面打分：
   - primary metadata 命中：`+10`
   - secondary metadata 命中：`+3`
   - body 命中：`+1`
7. 对一些常见任务 query 做 fast-path boost，例如 `add optimization` 这类问题会提升 `component-passes`、`technique-match-pd`、`component-match-pd`。
8. 对 RTL/IPA 问题压制 GIMPLE-only 页面，避免非 GIMPLE 问题被 `match.pd` 等页面带偏。
9. 按分数降序排序，默认输出前 20 个。

它不做的事情同样重要：

```text
不调用 LLM。
不生成答案。
不输出完整页面正文。
不自动读取 top-N 页面正文。
不自动追 related/sources。
当前主仓库版本没有 --expand-graph 参数。
```

因此 `query.py` 的输出只是“下一步应该读哪些页面”的候选列表。

### 1.3.3 get_page.py 才负责读取完整页面

`get_page.py` 的职责是按页面 id 或相对路径取页面正文。

它支持：

```bash
python3 skills/gccwiki/scripts/get_page.py pass-ccp
python3 skills/gccwiki/scripts/get_page.py wiki/passes/ccp.md
python3 skills/gccwiki/scripts/get_page.py pass-ccp --body-only
python3 skills/gccwiki/scripts/get_page.py pass-ccp --follow-sources
```

默认输出包括：

- title
- id
- type
- ir_level
- confidence
- tags
- related
- sources
- file
- 页面正文

`--follow-sources` 会继续读取该页 frontmatter 里的 `sources:`，并把 source 页完整打印出来。

所以当 Codex 需要基于证据回答时，合理流程是：

```text
query.py 找到 page id/path
get_page.py 读取完整页面
必要时 get_page.py --follow-sources 追源页面
Codex 再综合回答
```

### 1.3.4 grep_wiki.py 是正则定位工具，不是排序工具

`grep_wiki.py` 会在 `wiki/` 和 `sources/` 下做正则搜索。

它输出的是：

- 文件路径
- 行号
- 命中行，最多截断到 200 字符

它适合查：

```text
update_stmt
gsi_replace
scan-tree-dump
TODO_update_ssa
dump_printf_loc
```

但它不理解页面类型、frontmatter、confidence，也不做语义排序。

所以它更像“精确符号定位器”，不是自然语言检索器。

### 1.3.5 query.py / grep_wiki.py / get_page.py 的职责和顺序

这三个脚本不是平级替代关系，而是一条工具链：

```text
query.py      = 粗找候选页面，适合自然语言问题
grep_wiki.py  = 精确找符号 / 字符串出现位置
get_page.py   = 读取完整页面，作为回答证据
```

推荐顺序通常是：

```text
先 query.py 找候选
如果问题里有明确 API / macro / dump flag / testsuite directive，再 grep_wiki.py 辅助定位
最后 get_page.py 读取真正相关页面
```

但不是每次都要三个脚本都用。核心原则是：

```text
query.py 和 grep_wiki.py 负责“找”，get_page.py 负责“读证据”。
```

#### 例子 1：询问 pass 类型

用户问：

```text
gcc 的 pass 类型有哪些？
```

这是自然语言分类问题，先用 `query.py`：

```bash
GCCWIKI="${CODEX_HOME:-$HOME/.codex}/skills/gccwiki"
python3 "$GCCWIKI/scripts/query.py" "gcc pass type" --compact --limit 5
```

期望候选里出现：

```text
[component-passes] Pass Manager Architecture
```

然后不能只靠 `query.py` 输出回答，因为它只给候选页和元数据。下一步应该读完整页面：

```bash
python3 "$GCCWIKI/scripts/get_page.py" component-passes
```

读完页面正文后，再回答 `GIMPLE_PASS`、`RTL_PASS`、`SIMPLE_IPA_PASS`、`IPA_PASS` 等类型。

这个场景通常不需要 `grep_wiki.py`。

#### 例子 2：询问 update_stmt

用户问：

```text
update_stmt 什么时候用？
```

这里有明确 GCC API：`update_stmt`。可以先用 `grep_wiki.py` 精确定位：

```bash
python3 "$GCCWIKI/scripts/grep_wiki.py" "update_stmt" --only wiki
```

它会告诉 Codex 哪些页面、哪些行出现了 `update_stmt`。

然后再用 `query.py` 看主题页排序：

```bash
python3 "$GCCWIKI/scripts/query.py" "update_stmt after changing gimple operands" --compact --limit 5
```

期望找到类似：

```text
[technique-ssa-update] ...
```

最后读取完整页面：

```bash
python3 "$GCCWIKI/scripts/get_page.py" technique-ssa-update
```

如果该页的结论需要追源，可以继续：

```bash
python3 "$GCCWIKI/scripts/get_page.py" technique-ssa-update --follow-sources
```

#### 例子 3：询问 scan-tree-dump

用户问：

```text
scan-tree-dump 怎么写？
```

这是 testsuite directive，适合 `grep_wiki.py` 和 `query.py` 配合：

```bash
python3 "$GCCWIKI/scripts/grep_wiki.py" "scan-tree-dump" --only wiki
python3 "$GCCWIKI/scripts/query.py" "dg-do scan-tree-dump dg-final directive" --compact --limit 5
```

如果候选是：

```text
[convention-test-naming] ...
[component-testsuite] ...
```

再读完整页面：

```bash
python3 "$GCCWIKI/scripts/get_page.py" convention-test-naming
python3 "$GCCWIKI/scripts/get_page.py" component-testsuite
```

最后再回答测试文件命名、`dg-do`、`dg-final`、`scan-tree-dump` 的用法。

#### 例子 4：询问如何写 GIMPLE pass

用户问：

```text
我想写一个 GIMPLE pass，应该先看什么？
```

这是 workflow 型问题，不一定先跑脚本。`SKILL.md` 应该直接给出 fast path，让 Codex 读固定页面：

```bash
python3 "$GCCWIKI/scripts/get_page.py" technique-match-pd
python3 "$GCCWIKI/scripts/get_page.py" technique-gsi-iteration
python3 "$GCCWIKI/scripts/get_page.py" technique-ssa-update
python3 "$GCCWIKI/scripts/get_page.py" component-passes
python3 "$GCCWIKI/scripts/get_page.py" component-testsuite
```

这里 `query.py` 不是必须，因为 skill 已经知道常见路径。

#### 对 SKILL.md 的要求

因此 `SKILL.md` 应该把三者写成明确流程：

```text
1. 已知任务类型：先读 index.md / queries/*.md / fast path 页面。
2. 不知道页面在哪：用 query.py 找候选。
3. 有明确 API、宏、dump flag、directive：用 grep_wiki.py 精确定位。
4. 找到候选后：必须用 get_page.py 或直接 Read 读取完整页面。
5. 回答时引用 page id/path，不能只根据 query.py 输出回答。
```

另外，由于真实 workflow 是在 GCC workdir 中启动 Codex，而 `gccwiki` 被安装到 `~/.codex/skills/`，命令示例不应该假设当前目录有 `skills/gccwiki`。更稳妥的写法是：

```bash
GCCWIKI="${CODEX_HOME:-$HOME/.codex}/skills/gccwiki"
python3 "$GCCWIKI/scripts/query.py" "..." --compact
python3 "$GCCWIKI/scripts/grep_wiki.py" "..." --only wiki
python3 "$GCCWIKI/scripts/get_page.py" <page-id>
```

### 1.3.6 自然语言总结

GCCWiki 的查询方式可以概括成一句话：

```text
Codex 先按 SKILL.md 选择人工索引或 query.py 找候选页；query.py 只负责本地扫描、过滤、打分和排序，输出候选页元数据；随后 Codex 必须再读取具体 wiki 页面、related 页面和 sources 页面，最后才综合回答。
```

如果用更白话的方式说：

```text
query.py 不是回答机器，它只是帮 Codex 找“可能该读哪几页”。
真正回答问题的是当前 Codex session。
Codex 需要拿着 query.py 给出的 page id/path，再去读页面正文和证据来源。
```

配图如下：

![GCCWiki 查询流程](./gccwiki-query-flow-1920x1080.png)

## 2. 这次评测是怎么做的

这次不是直接相信 `query.py` 的输出。

正确做法是先人工确认答案在哪里，再用测试验证 query 能不能找出来。

具体步骤：

1. 先提出自然语言问题。
2. 人工阅读 `index.md` 和 `queries/by-*.md`。
3. 打开候选 wiki 页面。
4. 阅读正文，而不是只看标题和 tags。
5. 判断哪个页面是真正直接回答问题的 primary page。
6. 把人工判断写入：
```text
skills/gccwiki/eval/query-gold.yaml
```

7. 再写自动测试：
```text
tests/test_gccwiki_query_quality.py
```
测试命令：
```bash
python3 -m unittest tests.test_gccwiki_query_quality -v
```
当前结果：
```text
gold_cases=49 pass=49 fail=0 pass_rate=100.0%
```
也就是说，49 个手工确认答案位置的问题，当前 `query.py` 都能把正确 primary page 排第一。

## 3. 已验证效果比较好的查询
下面这些问题都能找到真正需要的页面。

| 问题                                                        | 正确页面                      | 当前第一结果                    |
| --------------------------------------------------------- | ------------------------- | ------------------------- |
| `gcc pass type`                                           | `component-passes`        | `component-passes`        |
| `gcc 有哪些 pass 类型`                                         | `component-passes`        | `component-passes`        |
| `where do I register a gcc pass in passes.def`            | `component-passes`        | `component-passes`        |
| `新 pass 应该加到哪里，passes.def 怎么写`                            | `component-passes`        | `component-passes`        |
| `update_stmt after changing gimple operands`              | `technique-ssa-update`    | `technique-ssa-update`    |
| `gimple statement iterator replace statement gsi_replace` | `technique-gsi-iteration` | `technique-gsi-iteration` |
| `SSA PHI nodes use def chains in GIMPLE`                  | `component-ssa`           | `component-ssa`           |
| `match.pd simplify pattern integer_pow2p`                 | `technique-match-pd`      | `technique-match-pd`      |
| `dg-do scan-tree-dump dg-final directive`                 | `convention-test-naming`  | `convention-test-naming`  |
| `gimple_call_builtin_p BUILT_IN fold_builtin_n`           | `component-builtins`      | `component-builtins`      |
| `ICE 了怎么用 cc1 和 gdb 定位`                                   | `pattern-ice-diagnosis`   | `pattern-ice-diagnosis`   |
| `O2 错 O0 对，怎么找是哪个优化 pass 搞坏的`                             | `pattern-pass-bisection`  | `pattern-pass-bisection`  |

这说明，对于包含 GCC 技术词的问题，当前检索已经能比较稳定地找到正确页面。

## 4. 之前为什么 `gcc pass type` 没有把 `component-passes` 排第一

最初的问题是：
```text
gcc pass type
```

答案实际在：
```text
skills/gccwiki/wiki/components/passes.md
```

该页面里有：
```markdown
## Pass Types

GIMPLE_PASS
RTL_PASS
SIMPLE_IPA_PASS
IPA_PASS
```

但旧 query 排序没有把它放第一。
根因不是 wiki 页面内容错了，而是 query 评分方式有问题：
- 它把 title/frontmatter 里的 `gcc`、`pass` 命中看得很重。
- 它没有识别 `pass types` 这个短语。
- 它没有把 Markdown heading `## Pass Types` 当成强信号。
- 它把正文里的 `types` 当成普通正文命中，只给很低分。

所以 `migration-pass-api` 这种页面会因为 title/frontmatter 里有 `GCC`、`Pass`、`API` 等词而得高分。
但它讲的是 pass API 迁移，不是 pass 类型分类。
修复方向不是写死：
```text
if query == "gcc pass type": return component-passes
```

而是改成通用规则：
- 能识别相邻短语，例如 `pass types`
- Markdown heading 命中要比普通正文更重要
- 问 `type/types/kind/category` 这类分类问题时，component 页面应更优先

## 5. 这次对 query.py 做了哪些改进

### 5.1 修复 alias 子串误匹配
旧逻辑容易把一个词里的子串当成 alias。

例子：
```text
irange
```

里面包含：
```text
ira
```

旧逻辑可能误以为用户在问 IRA register allocator，于是把 `pass-ira` 抬高。

还有：
```text
scan-tree-dump
```

里面包含 `tree`，旧逻辑可能误触发 `tree-ssa` alias，把 `component-tree-ssa` 抬高。
现在改成完整词/完整短语匹配。

也就是说：
- `ira` 可以匹配 IRA。
- `irange` 不会误匹配 IRA。
- `tree ssa` 可以匹配 Tree SSA。
- `scan-tree-dump` 不会因为里面有 `tree` 就误匹配 Tree SSA。

### 5.2 提升 API / symbol 命中权重

GCC 查询里很多词不是普通词，而是非常明确的 API 或符号。
例如：
```text
update_stmt
gsi_replace
dg-do
scan-tree-dump
dump_printf_loc
gimple_call_builtin_p
BUILT_IN
define_insn
```

这些词命中页面时，应该比普通正文词更重要。

例如用户问：
```text
gimple_call_builtin_p BUILT_IN fold_builtin_n
```
人一看就知道应该去 builtin 页面：
```text
component-builtins
```
旧逻辑把这些 API 当成普通正文词，权重太低。
现在如果词长得像 API、宏、dump flag、directive，即使命中正文也会给较高分。

### 5.3 增加 schema 级 intent 加权

这里不是写死某个 query 对应某个页面，而是根据 wiki schema 做通用判断。

#### testsuite intent

如果问题里有：

```text
dg-do
dg-final
scan-tree-dump
check-gcc
gcc.dg
c-torture
```

那么 `tags: testsuite` 的页面应该更靠前。

所以：

```text
scan-tree-dump 和 dg-do 应该怎么写
```

能找到：

```text
convention-test-naming
component-testsuite
```

#### taxonomy / type intent

如果问题在问：

```text
type
types
kind
category
taxonomy
```

通常是在问分类/体系，component 页面更应该靠前。

所以：

```text
gcc pass type
```

应该优先找：

```text
component-passes
```

#### migration intent

如果问题没有问：

```text
migration
deprecated
API changes
old API
new API
GCC versions
```

那么 migration 页面不应该因为命中一些泛词就排太高。

例如：

```text
gcc pass type
```

不应该被：

```text
migration-pass-api
```

抢走第一名。

#### value-range intent

如果问题包含：

```text
value range
irange
frange
prange
vrange
get_range_query
range_of_expr
```

那么 `tags: value-range` 的页面应该更靠前。

### 5.4 支持 `use-def` 和 `use def` 这类写法差异

文档里可能写：

```text
use-def chains
```

用户可能问：

```text
use def chains
```

旧逻辑可能觉得不是同一个短语。

现在会把：

```text
_
-
.
```

在短语匹配时近似当成空格处理。

所以这些能互相匹配：

```text
use-def
use def

tree-ssa
tree ssa

scan-tree-dump
scan tree dump
```

### 5.5 收窄 `gimple` alias

之前 `aliases.yaml` 里大概是：

```yaml
gimple: [tree, tree-ssa, "GIMPLE", "tree SSA"]
```

这太宽了。

只要用户提到 GIMPLE，就会顺便把 Tree SSA 也抬高。

例子：

```text
SSA PHI nodes use def chains in GIMPLE
```

真正直接答案是：

```text
component-ssa
```

但旧 alias 会把：

```text
component-tree-ssa
```

抬得太高。

现在收窄成：

```yaml
gimple: ["GIMPLE"]
```

如果用户真的问 `tree ssa`，仍然可以通过独立 alias 找到 `component-tree-ssa`。

## 6. 加知识图谱后，对查询有什么提升

知识图谱不是用来替代关键词搜索，也不是用来凭空猜答案。

它的价值是：

```text
先找到核心页面，再把相关页面带出来。
```

### 例子 1：pass 类型

问题：

```text
gcc pass type
```

核心页面是：

```text
component-passes
```

图谱知道它和这些页面有关：

```text
technique-pass-gating
pass-ccp
gccint-pass-manager
component-ipa
```

所以回答时不只知道 pass 类型，还能补充：

- pass 怎么注册
- gate/execute 怎么运行
- 真实 pass 例子是什么
- IPA pass 有哪些特殊分类

### 例子 2：GIMPLE 语句替换

问题：

```text
gimple statement iterator replace statement
```

核心页面是：

```text
technique-gsi-iteration
```

图谱能补出：

```text
technique-ssa-update
component-gimple
pass-forwprop
```

这很有用。

因为替换 GIMPLE statement 时，光知道 `gsi_replace` 不够，还要知道：

- 替换后是否需要 `update_stmt`
- 是否需要 `TODO_update_ssa`
- GIMPLE statement 本身有哪些 API
- 真实 pass 里怎么用

### 例子 3：debug counter / pass bisection

问题：

```text
debug counter pass bisection
```

核心页面可能是：

```text
technique-debug-counter
pattern-pass-bisection
```

图谱能带出：

```text
technique-dump-output
pattern-wrong-code-narrowing
```

这样 bug triage 的回答就更完整：

1. 先找出哪个 pass 出错。
2. 再用 debug counter 缩小到第几次 transformation。
3. 再用 dump output 看 IR 变化。

### 图谱的边界

图谱不能修正错误的第一名。

如果基础 query 把错误页面排第一，图谱可能沿着错误页面继续扩展，反而带偏。

所以顺序应该是：

```text
先把 query 基础排序做好
再用 graph 扩展上下文
```

这也是为什么先做 gold query 测试，再谈图谱扩展。

### 6.1 worktree 中的图谱增强版 GCCWiki

当前 `.worktrees/gccwiki-graph-synthesis` 里的 `gccwiki` 已经实现了一个更完整的增强版。

它和主仓库当前版本的区别是：

- 已经有 `skills/gccwiki/graph/graph.json` 和 `graph.html`。
- 已经有 `scripts/build_graph.py`，可以从 `wiki/` 和 `sources/` 页面构建图谱。
- 已经有 `query.py --expand-graph`，可以在关键词排序后，把 top seed 的一跳邻居插入结果。
- 已经有 `scripts/save_synthesis.py`，可以把当前 Codex 回答沉淀成 `wiki/syntheses/*.md`，并更新 `index.md`。
- 已经有测试覆盖图谱构建、图谱扩展、synthesis 保存和 gold query 排序。

这版图谱的关系来源是确定性的，不是 LLM 猜出来的：

```text
related:       -> RELATED
sources:       -> SOURCE
Markdown 链接  -> MARKDOWN
相同 tags      -> SAME_TAG
相同 ir_level  -> SAME_IR
```

当前验证过的图谱规模是：

```text
74 nodes
926 edges
orphan 1.4%
no fragile bridges
no phantom hubs
49 gold queries OK
9 graph/synthesis/query tests OK
```

这张图概括了 worktree 版 GCCWiki 的整体结构：

![worktree GCCWiki 图谱查询与 synthesis 架构](./gccwiki-graph-query-synthesis-overview-1920x1080.png)

## 7. 仍然查得不好的场景

虽然 49 个 gold query 都通过了，但自由中文/口语查询还有一些不稳定。

### 7.1 替换 GIMPLE stmt 后更新 SSA

查询：

```text
替换 gimple stmt 后要怎么更新 SSA
```

当前结果：

```text
1. convention-gimple-equivalence
2. component-gimple
3. component-ssa
4. technique-ssa-update
```

真正最需要的是：

```text
technique-ssa-update
```

原因：

- query 不认识中文意图词 `替换`、`更新`。
- 当前 alias 认识 `update_stmt`、`TODO_update_ssa`，但不认识 `更新 SSA`、`修复 SSA`、`维护 SSA`。
- 用户没有写 `update_stmt`、`TODO_update_ssa`、`gsi_replace` 这些强英文符号。
- 所以 query 只能抓住 `gimple`、`SSA` 这些泛词，被宽泛页面抢走。

改进方向：

- 增加中文 alias：
  - `更新 SSA`
  - `修复 SSA`
  - `维护 SSA`
  - `替换后更新`
- 增加 paraphrase 测试，要求这些问法都找到 `technique-ssa-update`。

### 7.2 遍历 GIMPLE statement

查询：

```text
怎么遍历 basic block 里的 gimple statement
```

当前结果：

```text
1. convention-gimple-equivalence
2. technique-gsi-iteration
3. component-cfg
4. migration-gimple-api
```

真正最需要的是：

```text
technique-gsi-iteration
```

原因：

- query 不认识中文动词 `遍历`。
- `basic block` 会正确拉出 CFG 相关页面，但用户真正意图是 statement iteration。
- `convention-gimple-equivalence` 因为有宽泛 GIMPLE 内容而得分高，但它不是遍历指南。

改进方向：

- 增加中文 alias：
  - `遍历 gimple`
  - `遍历 statement`
  - `遍历 basic block`
  - `语句迭代`
- 增加 paraphrase group，所有遍历类问法都应该找到 `technique-gsi-iteration`。

### 7.3 value range 类型问题

查询：

```text
value range 里面 irange frange prange 是什么
```

当前结果：

```text
1. technique-value-range
2. component-value-range
3. pass-vrp
4. migration-value-range
```

如果用户问的是“这些类型是什么”，更合适的是：

```text
component-value-range
```

原因：

- query 识别英文 `type/types/kind/taxonomy`，但不识别中文 `是什么`、`有哪些`、`类型`、`分类`。
- `technique-value-range` 里有大量 `get_range_query` 和 folding 用法，所以在使用类问题中很合理。
- 但这里用户问的是类型分类，不是使用方法。

改进方向：

- taxonomy intent 加中文：
  - `是什么`
  - `有哪些`
  - `类型`
  - `分类`
- 区分两类测试：
  - `irange/frange/prange 是什么` -> `component-value-range`
  - `get_range_query 怎么用` -> `technique-value-range`

### 7.4 combine pass 和 machine description 的关系

查询：

```text
combine pass 和 machine description 的关系
```

当前结果：

```text
1. component-target
2. pass-combine
3. pass-fwprop-rtl
4. pass-cse
```

这个结果不算完全错，因为：

- `component-target` 讲 machine description、`define_insn`、target hooks。
- `pass-combine` 讲 combine pass 如何使用 machine description pattern。

但如果用户真正想问：

```text
combine pass 如何使用 machine description
```

那么 `pass-combine` 应该更靠前。

改进方向：

- 不要强行给这个问题族设一个唯一答案。
- 设计分场景测试：
  - `machine description 是什么` -> `component-target`
  - `combine pass uses define_insn` -> `pass-combine`
  - `combine pass 和 machine description 的关系` -> 可以允许 top2 同时包含两者

## 8. 查询不准时，问题主要在哪里

这次讨论后，当前判断是：

```text
3）查询脚本问题：约 70%
2）知识页面 formatter / metadata 问题：约 25%
1）wiki 组织方式问题：约 5%
```

### 8.1 主要是 query 脚本问题

多数失败不是因为页面放错地方，而是 query 没理解用户意图。

例子：

```text
替换 gimple stmt 后要怎么更新 SSA
```

真正意图是：

```text
SSA update after transformation
```

但 query 现在不懂中文 `替换`、`更新`。

再比如：

```text
怎么遍历 basic block 里的 gimple statement
```

真正意图是：

```text
GSI iteration
```

但 query 不懂中文 `遍历`。

这些都应该通过 query 层的 alias、intent detection、paraphrase tests 改进。

### 8.2 其次是页面 formatter / metadata 问题

页面内容是对的，但对检索不够友好。

例如 `technique-ssa-update` 正文讲了：

```text
update_stmt
TODO_update_ssa
SSA form update
```

但 frontmatter 里没有：

```text
更新 SSA
修复 SSA
维护 SSA
替换后更新
after gsi_replace
after changing operands
```

所以可以考虑给页面 frontmatter 增加检索字段：

```yaml
aliases:
  - 更新 SSA
  - 修复 SSA
  - maintain SSA
  - repair SSA
intents:
  - replace gimple statement
  - after gsi_replace
  - after changing operands
```

这样比把所有同义词都塞到全局 `aliases.yaml` 更可控。

### 8.3 wiki 组织方式目前不是主要问题

当前目录结构总体合理：

```text
components/
techniques/
passes/
patterns/
conventions/
migration/
sources/
```

它的语义清楚：

- `components`：系统/架构
- `techniques`：怎么做
- `passes`：具体 pass
- `patterns`：问题诊断流程
- `conventions`：上游规范
- `migration`：版本/API 变化

查询失败时，通常不是页面目录错了，而是 query 没把问题映射到正确页面类型。

## 9. 下一步应该怎么设计测试

当前 gold set 是“一条问题 -> 一个 primary page”。

下一步应该设计 paraphrase group：
```text
不同自然语言输入，但想找的是同一个内容。
```

例如：
```text
update_stmt after changing gimple operands
替换 gimple stmt 后要怎么更新 SSA
gsi_replace 之后 SSA 怎么维护
TODO_update_ssa 什么时候用
modified GIMPLE operands need SSA repair
```

这些都应该找到：
```text
technique-ssa-update
```


## 10. 建议新增的 paraphrase 测试组
### 10.1 Pass 类型

期望页面：

```text
component-passes
```

测试输入：

- `gcc pass type`
- `gcc 有哪些 pass 类型`
- `GCC pass 分几类`
- `GIMPLE_PASS RTL_PASS IPA_PASS 是什么`
- `what kinds of GCC passes exist`

### 10.2 Pass 注册

期望页面：

```text
component-passes
```

测试输入：

- `where do I register a gcc pass in passes.def`
- `新 pass 应该加到哪里，passes.def 怎么写`
- `NEXT_PASS 怎么注册`
- `add new gcc pass passes.def`

### 10.3 SSA 更新

期望页面：

```text
technique-ssa-update
```

测试输入：

- `update_stmt after changing gimple operands`
- `替换 gimple stmt 后要怎么更新 SSA`
- `gsi_replace 之后 SSA 怎么维护`
- `TODO_update_ssa after pass transformation`
- `modified GIMPLE operands need SSA repair`

### 10.4 GIMPLE statement 遍历

期望页面：

```text
technique-gsi-iteration
```

测试输入：

- `gimple statement iterator replace statement gsi_replace`
- `怎么遍历 basic block 里的 gimple statement`
- `FOR_EACH_BB_FN gsi_start_bb gsi_next`
- `遍历 GIMPLE 语句`
- `insert statement before after gsi`

### 10.5 Testsuite 指令

期望页面：

```text
convention-test-naming
```

测试输入：

- `dg-do scan-tree-dump dg-final directive`
- `scan-tree-dump 和 dg-do 应该怎么写`
- `GCC 测试 scan-tree-dump-not 怎么写`
- `tree-ssa test file naming`

### 10.6 Value range 类型体系

期望页面：

```text
component-value-range
```

测试输入：

- `value range irange frange prange types`
- `value range 里面 irange frange prange 是什么`
- `GCC range 类型有哪些`
- `vrange irange frange prange 区别`

### 10.7 Value range 用法

期望页面：

```text
technique-value-range
```

测试输入：

- `get_range_query range_of_expr fold conditional`
- `怎么用 range_of_expr 判断条件恒真`
- `use value range to fold comparison`
- `range_op_handler fold_range 怎么用`

### 10.8 Combine 与 machine description

这里需要分清意图。

如果问 machine description 本身：

```text
component-target
```

如果问 combine pass 如何使用 machine description：

```text
pass-combine
```

测试输入：

- `targetm define_insn machine description target hook` -> `component-target`
- `machine description 是什么` -> `component-target`
- `combine pass uses define_insn` -> `pass-combine`
- `rtl combine instruction machine description define_insn` -> `pass-combine`
- `combine pass 和 machine description 的关系` -> 允许 `component-target` 和 `pass-combine` 都在 top2


## 11. 后续实现建议

建议按这个顺序推进：

1. 新增 paraphrase gold 文件，例如：

```text
skills/gccwiki/eval/query-paraphrases.yaml
```

2. 新增测试：

```text
tests/test_gccwiki_query_paraphrases.py
```

3. 先让测试失败，确认问题真实存在。
4. 再补中文 alias / frontmatter aliases / intent fields。
5. 再调整 query.py，让它读取页面级 `aliases` / `intents`。
6. 最后跑：

```bash
python3 -m unittest \
  tests.test_workflow_quality \
  tests.test_gccwiki_graph_synthesis \
  tests.test_gccwiki_query_quality \
  tests.test_gccwiki_query_paraphrases \
  -v

python3 skills/gccwiki/scripts/validate.py
```

## 12. 最终结论

当前 `gccwiki` 已经具备通过自然语言找到正确页面的基础能力。

但它的强项是：
- 英文技术词
- GCC API 名称
- pass 名称
- dump/testsuite 术语
- 明确的问题类型

当前弱项是：
- 中文口语动词
- 同一个意图的不同表达
- “是什么 / 有哪些 / 类型 / 分类”这类中文 taxonomy intent
- “X 和 Y 的关系”这种需要判断问题重点的模糊表达

所以接下来最重要的不是重排 wiki 目录，而是：
```text
paraphrase 测试 + 页面级 aliases/intents + query 读取这些字段
```
这样才能让不同自然语言输入稳定地找到同一个真正需要的页面。


## 13. 疑问
- [ ] 现在的页面检索全部交给了query.py脚本，即： 脚本会在本地扫描页面、过滤、打分、排序，llm/agent读取返回的这些页面的内容，能不能让llm/agent自己检索页面呢？是不是这样就更容易理解语义，且检索得更加精准呢？
- [ ] 如何写SKILL.md
	- [ ] 脚本路径参考humanize，设置环境变量
	- [ ] description怎么触发
		- [ ] 非compiler相关的问题不能再触发
	- [ ] navigation怎么做，即现在的组织真的没问题吗？只要最底层的unit wiki page没有太多交集，总是能找到对应的unit wiki page的，那该怎么评估现有的组织方式？
		- [ ] 现有的组织方式下，unit wiki page是否有误？
		- [ ] 现有的组织方式下，各二级navigation页面(by-*-*.md)是否有误？按照这种组织方式是最合理的吗？是搜索到所需知识最高效，读取内容最少（避免读取和问题不相关的知识）的方式吗？
		- index.md
			- by-ir-level
			- by-pass-type
			- by-problem
			- by-technique
				- unit wiki page
	- [ ] 
- [ ] de1


6.30 AI workflow会议
- 代码review
	- 如何确保test case质量
		- 避免workaround：独立agent生成测试用例
	- 代码生成太多，生成速度太快，后续可能会让除了薛老师以及科文老师以外的同事加入review工作
	- 


- [ ] 我觉得让脚本搜索,并且agent按照navigation检索。将得到的两个页面集合全部交给llm读取是一个方式？
- [ ] 你仔细看看navigation/query/get_page/grep_wiki.py的作用，它们并非存在依赖关系？kernelwiki的SKILL.md中提供了脚本使用说明/navigation，但是没有指定使用顺序。把这几个搜索路径作为同等级的，你也说了，query.py的作用是验证和补充 navigation 判断出来的候选页，我们要不要也这样做？指出利弊
	- [ ] 你再看看kernelwiki的 Pre-built cross-reference indices，这是怎么生成的？gccwiki的navigation是怎么生成的？
	- [ ] kernelwiki的unit wiki page是怎么生成的？gccwiki呢？
- [ ] Path 5: Primer, schema, examples和Path 4: Pre-built cross-reference indices的区别是什么？
	- [ ] 
- [ ] 我们是否应该限制wiki的触发？
	- [ ] 但是我们怎么知道llm缺少的知识？
	- [ ] 要不要对output pattern做约束？
- [ ] 的
gccwiki和kernelwiki的wiki是怎么生成的？靠谁来维护？
# kernelwiki解析
## query
- 提供了脚本使用说明/navigation，但是没有指定使用顺序
- Pre-built cross-reference indices：靠脚本生成
- 的

1）用模糊语义评测现有的gccwiki，在这种情况下，navigation可能会给出错误的路由，即找到不合适的页面。但是如果把navigation的层数增大，调整的wiki数量太多，有较高的风险影响其他查找效果已经很好的测试
2）优化对于同义词/同一语句的理解，以及在wiki中匹配，具体做法是：对于symbol/api，直接通过脚本在正文中搜索符号；增加alias，确保同一语义能够match多个自然语言描述
3）之前的搜索模式：先按navigation的路由进行查找，如果不知道该怎么根据路由查找，再通过脚本进行搜索，但是这样做会导致大多数问题都经由navigation进行查找。query.py并不会被使用。（1）navigation通过语义查找，搜索的结果更加符合问题语义，但是页面较少.（2）query.py会搜索wiki的所有页面，涵盖的知识丰富，没有疏漏，但是无法完美根据语义查找。 因此目前改成对于一个问题，两种方式都要查找，得到所有页面的id后，去重丢给agent


计划
开始用真实任务评测：trunk-spec17




















