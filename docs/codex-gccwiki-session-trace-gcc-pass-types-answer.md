根据 gccwiki 的可验证页面，GCC `pass_data.type` 的 pass 类型是这 4 个：

| pass type | 含义 | IR / 层级 | 典型基类 |
|---|---|---|---|
| `GIMPLE_PASS` | Tree SSA / GIMPLE 优化 pass | GIMPLE | `gimple_opt_pass` |
| `RTL_PASS` | RTL 优化 pass | RTL | `rtl_opt_pass` |
| `SIMPLE_IPA_PASS` | 简单 inter-procedural pass，只执行 execute 阶段，无 summary hooks | IPA | `simple_ipa_opt_pass` |
| `IPA_PASS` | 完整 inter-procedural pass，支持 WHOPR/LTO summary 阶段 | IPA | `ipa_opt_pass_d` |

补充区分：gccwiki 的导航还把 pass 按实现层级归为 Tree SSA/GIMPLE、RTL、IPA 三大类；但在 `pass_data` 结构里的具体 `type` 值是上面四个。IPA 内部还可按行为分为 Small IPA、Regular IPA、Late IPA，其中 Small/Late 对应 `simple_ipa_opt_pass`，Regular 对应 `ipa_opt_pass_d`。

**完整检索路径**

只读读取的 skill：

- `/home/wx/.codex/superpowers/skills/using-superpowers/SKILL.md`
- `/home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gccwiki/SKILL.md`

只读读取的 gccwiki 索引：

- `$GCCWIKI/index.md`
- `$GCCWIKI/queries/by-pass-type.md`
- `$GCCWIKI/queries/by-ir-level.md`

运行的 gccwiki 脚本：

```bash
python3 "$GCCWIKI/scripts/query.py" "gcc pass type" --compact --limit 10
python3 "$GCCWIKI/scripts/grep_wiki.py" "pass_type" --only wiki
python3 "$GCCWIKI/scripts/grep_wiki.py" "GIMPLE_PASS" --only wiki
python3 "$GCCWIKI/scripts/grep_wiki.py" "RTL_PASS" --only wiki
python3 "$GCCWIKI/scripts/grep_wiki.py" "IPA_PASS" --only wiki
python3 "$GCCWIKI/scripts/grep_wiki.py" "SIMPLE_IPA_PASS" --only wiki
python3 "$GCCWIKI/scripts/get_page.py" component-passes
python3 "$GCCWIKI/scripts/get_page.py" migration-pass-api
python3 "$GCCWIKI/scripts/get_page.py" component-passes --follow-sources
python3 "$GCCWIKI/scripts/get_page.py" component-gimple
python3 "$GCCWIKI/scripts/get_page.py" component-ipa
python3 "$GCCWIKI/scripts/get_page.py" component-rtl-ssa
```

实际依据页面：

- `component-passes`, path `wiki/components/passes.md`, confidence `verified`: 明确列出 `GIMPLE_PASS`、`RTL_PASS`、`SIMPLE_IPA_PASS`、`IPA_PASS`。
- `gccint-pass-manager`, path `sources/gccint-pass-manager.md`, confidence `verified`: 说明 pass manager、Tree SSA passes、RTL passes、IPA small/regular passes。
- `component-ipa`, path `wiki/components/ipa.md`, confidence `verified`: 说明 Small IPA / Regular IPA / Late IPA 与 `simple_ipa_opt_pass`、`ipa_opt_pass_d` 的关系。
- `migration-pass-api`, path `wiki/migration/pass-api.md`, confidence `inferred`: 补充 GCC 版本中 `gimple_opt_pass` / `rtl_opt_pass` / `simple_ipa_opt_pass` / `ipa_opt_pass_d` 层级信息。