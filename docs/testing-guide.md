# GCC Workflow Agents — 测试指南

## 分层测试策略

```
Layer 0: 知识库测试（无需 GCC）
  ├── GCCWiki 查询/校验
  ├── Skill 脚本可执行性
  └── 验证脚本语法检查
  耗时: < 1 分钟

Layer 1: 工具链测试（需要 GCC trunk 源码）
  ├── 构建 GCC（首次 1-2 小时）
  ├── 编译单文件 + 运行
  └── 验证 dump 输出
  耗时: 首次 1-2 小时，后续秒级

Layer 2: Workflow 冒烟测试（需要 Codex）
  ├── 粘贴 prompt → Agent 调研 → 写 draft.md
  ├── /humanize:gen-plan
  └── /humanize:start-rlcr-loop (单轮)
  耗时: 10-30 分钟

Layer 3: 全流程测试（需要 GCC trunk + 数小时）
  ├── Agent 完整实现一个 pass
  ├── bootstrap + make check-gcc
  └── 验证 benchmark.csv, patch-log.jsonl
  耗时: 2-4 小时
```

---

## Layer 0: 知识库测试（无需 GCC，立即可测）

### 0.1 GCCWiki 校验

```bash
cd ~/gcc-workflow-agents/skills/GCCWiki

# 校验所有 60 个 wiki 页面
python3 scripts/validate.py --verbose

# 预期: 60/60 通过，0 错误
```

### 0.2 GCCWiki 查询

```bash
# 搜索 pass 页面
python3 scripts/query.py --type pass --compact

# 搜索特定技术
python3 scripts/query.py "gsi_replace" --type technique

# 按 ID 获取页面
python3 scripts/get_page.py pass-ccp --body-only | head -20

# 正则搜索
python3 scripts/grep_wiki.py "gimple_build_assign" --only wiki
```

### 0.3 脚本语法检查

```bash
cd ~/gcc-workflow-agents

# Python 语法检查
python3 -m py_compile scripts/verify-records.py
python3 -m py_compile skills/GCCWiki/scripts/query.py
python3 -m py_compile skills/GCCWiki/scripts/validate.py
python3 -m py_compile skills/gcc-analysis-skill/helpers/extract_pass_times.py
python3 -m py_compile skills/gcc-analysis-skill/helpers/compare_ftime.py
python3 -m py_compile skills/gcc-analysis-skill/helpers/compare_gimple_dumps.py

# Shell 语法检查
bash -n scripts/build-gcc.sh
bash -n scripts/verify-pass.sh
bash -n scripts/verify-bug-fix.sh
bash -n skills/gcc-analysis-skill/helpers/find_first_divergence.sh

echo "All syntax checks passed"
```

### 0.4 索引生成

```bash
cd ~/gcc-workflow-agents/skills/GCCWiki
python3 scripts/generate-indices.py
# 预期: "Found 60 pages" + 4 个索引文件已写入
```

---

## Layer 1: 工具链测试（需要 GCC trunk）

### 1.1 获取并构建 GCC

```bash
# 获取 GCC trunk
git clone https://gcc.gnu.org/git/gcc.git ~/hgcc
cd ~/hgcc

# 快速构建（非 bootstrap，用于开发测试）
mkdir build && cd build
../configure --enable-languages=c,c++ --enable-checking=yes --disable-multilib --prefix=/tmp/gcc-install
make -j$(nproc)

# 验证
./gcc/xgcc -B./gcc --version
```

### 1.2 编译测试

```bash
cat > /tmp/test-pass.c << 'EOF'
int foo(int x, int y) {
    return x * 2 + y;
}
EOF

# 编译并生成 dump
~/hgcc/build/gcc/xgcc -B~/hgcc/build/gcc -O2 -fdump-tree-ccp1 -c /tmp/test-pass.c -o /tmp/test.o

# 检查 dump 文件
ls /tmp/test-pass.c.*t.ccp1
head -20 /tmp/test-pass.c.*t.ccp1
```

### 1.3 使用 verify-pass.sh

```bash
cd ~/gcc-workflow-agents

# 测试脚本可用性
bash scripts/verify-pass.sh --help

# 实际验证（需要小测试文件）
cat > /tmp/test.c << 'EOF'
#include <stdio.h>
int main() { printf("42\n"); return 0; }
EOF

bash scripts/verify-pass.sh \
  --gcc ~/hgcc/build/gcc/xgcc \
  --test-file /tmp/test.c \
  --expect-output "42"
```

---

## Layer 2: Workflow 冒烟测试（需要 Codex + GCC）

### 2.1 准备测试 prompt

```bash
cat > /tmp/test-prompt.md << 'PROMPT'
# GCC Pass Development

## Task
- **Pass name**: tree-canon-test
- **IR level**: GIMPLE (tree SSA)
- **Transformation**: x * 2 → x + x (integral type, constant exactly 2)

## Before Implementing
1. Research how to write GIMPLE passes using GCCWiki
2. Write docs/draft.md with design, implementation plan, and pass ordering
3. Stop after writing draft.md — do NOT implement code

This is a test of the workflow. After writing draft.md, explain what you would do next.
PROMPT

echo "Test prompt written to /tmp/test-prompt.md"
```

### 2.2 运行 Codex

```bash
cd ~/hgcc-worktree  # 或任意 GCC 工作区
codex exec "$(cat /tmp/test-prompt.md)"
```

### 2.3 检查结果

Agent 应该：
1. ✅ 使用 GCCWiki 调研 GIMPLE pass 写法
2. ✅ 编写 `docs/draft.md`
3. ✅ 包含 Design / Implementation Plan / Open Questions
4. ✅ 引用具体 Wiki 页面（如 `wiki/techniques/gsi-iteration.md`）
5. ✅ 不是凭空猜测，而是基于 Wiki 知识

---

## Layer 3: 全流程测试（耗时 2-4 小时）

### 3.1 准备

```bash
# 创建工作区
cd ~/hgcc && git worktree add ../hgcc-test master
cd ~/hgcc-test

# 确认构建
ls build/gcc/xgcc
```

### 3.2 运行完整 Pass 开发流程

```bash
# 1. 在 Codex 会话中粘贴 main.md（已改写为 tree-canon）
codex

# 2. Agent 调研 → 写 draft.md
# 3. 用户执行 /humanize:gen-plan
# 4. 用户执行 /humanize:start-rlcr-loop
```

### 3.3 验收标准

- [ ] `gcc/tree-ssa-canon.c` 文件已创建
- [ ] `gcc/passes.def` 包含 `NEXT_PASS(pass_canon)`
- [ ] Quick 验证通过（单文件编译 + dump 检查）
- [ ] dump 文件包含 "Replaced x * 2 with x + x"
- [ ] 基准测试：`x*2` 被转换为 `x+x`
- [ ] 安全测试：非整数类型不触发、常量不为 2 不触发
- [ ] `benchmark.csv` 有记录
- [ ] `patch-log.jsonl` 有记录

---

## 快速冒烟测试（立即可运行，无需 GCC）

```bash
#!/bin/bash
# smoke-test.sh — 快速验证工作流基础设施

echo "=== Layer 0 Smoke Test ==="

# 1. GCCWiki validator
echo -n "GCCWiki validator... "
cd ~/gcc-workflow-agents/skills/GCCWiki
python3 scripts/validate.py > /dev/null 2>&1 && echo "PASS" || echo "FAIL"

# 2. Query tool
echo -n "GCCWiki query... "
python3 scripts/query.py --type pass --compact 2>&1 | grep -q pass-ccp && echo "PASS" || echo "FAIL"

# 3. Get page
echo -n "GCCWiki get_page... "
python3 scripts/get_page.py pass-ccp --body-only 2>&1 | grep -q "CCP" && echo "PASS" || echo "FAIL"

# 4. Generate indices
echo -n "Index generation... "
python3 scripts/generate-indices.py > /dev/null 2>&1 && echo "PASS" || echo "FAIL"

# 5. Script syntax
echo -n "Script syntax... "
cd ~/gcc-workflow-agents
bash -n scripts/verify-pass.sh 2>&1 && echo "PASS" || echo "FAIL"

# 6. Helpers
echo -n "Helper syntax... "
python3 -m py_compile skills/gcc-analysis-skill/helpers/compare_gimple_dumps.py 2>&1 && echo "PASS" || echo "FAIL"

# 7. Prompt files
echo -n "Prompt files... "
for f in prompts/gcc-pass-dev/main.md prompts/gcc-pass-dev/optimize.md \
         prompts/gcc-bug-fix/triage.md prompts/gcc-bug-fix/fix.md prompts/gcc-bug-fix/upstream.md; do
  [ -s "$f" ] || { echo "FAIL: $f missing or empty"; exit 1; }
done
echo "PASS"

# 8. AGENTS.md
echo -n "AGENTS.md... "
[ -s AGENTS.md ] && echo "PASS" || echo "FAIL"

echo ""
echo "=== Smoke Test Complete ==="
```

将此脚本保存为 `scripts/smoke-test.sh` 即可随时验证基础设施。
