# GIMPLE 结构一致/语义一致 — 实现分析

## 脚本能做到什么（`compare_gimple_dumps.py`）

### 1. SSA 归一化后逐语句比较

原始 dump A：
```c
_1 = a_2(D) + 3;
_3 = _1 * 2;
if (_3 > 0)
```

原始 dump B：
```c
_5 = x_6(D) + 3;
_7 = _5 * 2;
if (_7 > 0)
```

归一化后（`_N → _X`）：
```
A:  _X = a_X(D) + 3;    _X = _X * 2;    if (_X > 0)
B:  _X = x_X(D) + 3;    _X = _X * 2;    if (_X > 0)
```

结果：**结构上等价** ✅ —— GIMPLE 代码序列相同，只是 SSA 名字不同。

### 2. BB 结构比较

脚本检查：
- BB 数量是否相同
- 每个 BB 的语句数是否相同
- PHI 节点数是否相同
- PHI 参数数是否相同

### 3. GIMPLE 代码序列比较

脚本提取每个语句的 **操作码**（第一个词），归一化 SSA 名后逐条比较：

```
BB2:  _X = _X(D) + 3;     ← GIMPLE_ASSIGN, PLUS_EXPR
      _X = _X * 2;        ← GIMPLE_ASSIGN, MULT_EXPR
      if (_X > 0)          ← GIMPLE_COND, GT_EXPR
```

如果两条 dump 的 BB2 都有 `PLUS→MULT→GT` 序列，就算结构等价。

### 4. 脚本能可靠判断的场景

| 场景 | 判断 |
|------|------|
| SSA 版本号不同，其余相同 | ✅ 等价 |
| 语句数不同 | ❌ 不等价 |
| GIMPLE 操作码不同（PLUS vs MULT） | ❌ 不等价 |
| BB 数不同 | ❌ 不等价 |
| PHI 节点数不同 | ❌ 不等价 |

---

## 脚本做不到的（需要 Agent 判断）

### 1. 语义等价但结构不同

```c
// Dump A:
_1 = x_2(D) * 2;
_3 = y_4(D) + _1;

// Dump B: (reordered — semantically same if no dependence)
_3 = y_4(D) + x_2(D) * 2;   // folded into one statement
```

脚本判断：**不等价** ❌（语句数不同）
Agent 判断：**等价** ✅（gimple_simplify 把两条合并为一条，语义不变）

### 2. 交换律

```c
// Dump A:
_1 = a_2(D) + b_3(D);

// Dump B:
_1 = b_3(D) + a_2(D);
```

脚本判断：**归一化后仍不等价** ❌（操作数顺序不同）
Agent 判断：**等价** ✅（PLUS_EXPR 满足交换律）

### 3. SSA def-use 链是否同构

```c
// Dump A:  _1 = a_2(D) + 3;   _3 = a_2(D) * 2;   ← 两个语句都用了 a_2
// Dump B:  _5 = x_6(D) + 3;   _7 = x_6(D) * 2;   ← 两个语句都用了 x_6
```

归一化后脚本显示"相同操作码，操作数不同"。

Agent 需要判断：def-use 结构是否一致（A 中两处引用同一个 `a_2`，B 中两处引用同一个 `x_6`）。**这是同构的。**

如果 B 是这样的：
```c
// Dump B:  _5 = x_6(D) + 3;   _7 = y_8(D) * 2;   ← 用了不同的变量
```
**这就不是同构的** — B 从两个不同的变量取值，而 A 从同一个变量取值。

### 4. 内存操作（VDEF/VUSE）的差异是否有意义

```c
// Dump A:
# .MEM_5 = VDEF <.MEM_4>
a = 1;

// Dump B:
a = 1;    ← 无 VDEF（因为 a 不是地址逃逸的）
```

脚本可能标记为"VDEF 存在性不同"。

Agent 需要判断：这个差异是否影响语义。如果 a 在 B 中不是地址逃逸的，差异是合法的优化结果。

---

## 改进建议：脚本可以做得更多

### 可添加：交换律归一化

对满足交换律的操作码（PLUS_EXPR, MULT_EXPR, BIT_IOR_EXPR, BIT_XOR_EXPR, EQ_EXPR, NE_EXPR），按字典序排列操作数：

```python
COMMUTATIVE_OPS = {'+', '*', '&', '|', '^', '==', '!='}

def normalize_commutative(stmt):
    """Sort operands of commutative operations."""
    # 简单实现：如果操作码是交换的，把操作数排序
    pass
```

### 可添加：def-use 链的启发式检查

提取每个 SSA 定义的"使用次数"和"使用位置"，比较两边的分布：

```python
def compare_def_use(bbs_a, bbs_b):
    """Heuristic: compare def-use statistics."""
    # 统计每边的 SSA def count 和 per-def use count
    # 如果分布显著不同，标记为需要 agent 审查
    pass
```

### 可添加：差异分级

```
PASS  → 完全一致
REVIEW → 结构一致但操作数不同（可能需要 agent 判断）
FAIL  → 语句数/BB数/PHI数不同（确定有问题）
```

这样可以减少 agent 需要审查的假阳性。

---

## 工作分工总结

| 工作 | 脚本 | Agent |
|------|------|-------|
| SSA 归一化比较 | ✅ | — |
| BB/语句计数比较 | ✅ | — |
| GIMPLE 操作码序列比较 | ✅ | — |
| PHI 节点结构比较 | ✅ | — |
| **交换律识别** | 🔧 可添加 | ✅ 当前 |
| **def-use 同构判断** | 🔧 可添加启发式 | ✅ 关键判断 |
| **操作数差异的语义分析** | ❌ 无法自动化 | ✅ 必须 Agent |
| **内存模型等价性** | ❌ 无法自动化 | ✅ 必须 Agent |
| **控制流等价性（不同结构同语义）** | ❌ 无法自动化 | ✅ 必须 Agent |

### 结论

脚本能覆盖 **~70%** 的等价性判断（纯结构比较）。剩余 **~30%** 需要 Agent 的语义理解。实用做法是：

1. 脚本先跑 → 如果 PASS，大概率等价
2. 如果 REVIEW/FAIL → Agent 介入分析具体差异
3. 最终验证永远通过 testsuite（bootstrap + make check-gcc）确认语义正确
