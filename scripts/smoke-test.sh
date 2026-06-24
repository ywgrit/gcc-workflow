#!/bin/bash
# Smoke test for GCC Workflow Agents infrastructure
# Run this after any major change to verify nothing is broken.

set -e
PASS=0
FAIL=0

green() { echo -e "\033[32m$1\033[0m"; }
red()   { echo -e "\033[31m$1\033[0m"; }

check() {
    local desc="$1"; shift
    echo -n "  $desc... "
    if "$@" > /dev/null 2>&1; then
        green "PASS"
        PASS=$((PASS + 1))
    else
        red "FAIL"
        FAIL=$((FAIL + 1))
    fi
}

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
echo "=== GCC Workflow Agents Smoke Test ==="
echo "ROOT: $ROOT"
echo ""

# ── GCCWiki ──────────────────────────────────────────────
echo "── GCCWiki ──"

cd "$ROOT/skills/gccwiki"
check "validate.py"        python3 scripts/validate.py
check "query.py"           python3 scripts/query.py --type pass --compact
check "get_page.py"        python3 scripts/get_page.py pass-ccp --body-only
check "grep_wiki.py"       python3 scripts/grep_wiki.py "gimple_build_assign" --only wiki
check "generate-indices.py" python3 scripts/generate-indices.py

# ── Script syntax ────────────────────────────────────────
echo ""
echo "── Script Syntax ──"

cd "$ROOT"
check "build-gcc.sh"       bash -n scripts/build-gcc.sh
check "verify-pass.sh"     bash -n scripts/verify-pass.sh
check "verify-bug-fix.sh"  bash -n scripts/verify-bug-fix.sh
check "smoke-test.sh"      bash -n scripts/smoke-test.sh

# ── Python helpers ───────────────────────────────────────
echo ""
echo "── Python Helpers ──"

H="$ROOT/skills/gcc-skill/helpers"
check "extract_pass_times.py"    python3 -m py_compile "$H/extract_pass_times.py"
check "compare_ftime.py"         python3 -m py_compile "$H/compare_ftime.py"
check "compare_gimple_dumps.py"  python3 -m py_compile "$H/compare_gimple_dumps.py"
check "find_first_divergence.sh" bash -n "$H/find_first_divergence.sh"

check "verify-records.py" python3 -m py_compile "$ROOT/scripts/verify-records.py"
check "verify-workflow-task.py" python3 -m py_compile "$ROOT/scripts/verify-workflow-task.py"

# ── Regression tests ────────────────────────────────────
echo ""
echo "── Regression Tests ──"

cd "$ROOT"
check "workflow quality" python3 -m unittest tests/test_workflow_quality.py
check "workflow task fixture" python3 scripts/verify-workflow-task.py \
    --task tests/fixtures/workflow-task/gimple-mul2/task.md \
    --draft tests/fixtures/workflow-task/gimple-mul2/draft.good.md \
    --plan tests/fixtures/workflow-task/gimple-mul2/plan.good.md \
    --humanize-dir tests/fixtures/workflow-task/gimple-mul2/.humanize

# ── Docs ────────────────────────────────────────────────
echo ""
echo "── Docs ──"

check "docs/testing-guide.md" test -s "$ROOT/docs/testing-guide.md"
check "docs/usage-guide.md" test -s "$ROOT/docs/usage-guide.md"

# ── AGENTS.md ────────────────────────────────────────────
echo ""
echo "── Config Files ──"

check "AGENTS.md"      test -s "$ROOT/AGENTS.md"
check ".gitignore"     test -s "$ROOT/.gitignore"

# ── Skill AGENTS.md files ────────────────────────────────
echo ""
echo "── Skill AGENTS.md ──"

for skill in gccwiki gcc-skill creduce-skill; do
    check "skills/$skill/AGENTS.md" test -s "$ROOT/skills/$skill/AGENTS.md"
done

# ── Summary ──────────────────────────────────────────────
echo ""
echo "=============================="
echo -n "Result: "
if [ $FAIL -eq 0 ]; then
    green "ALL $PASS TESTS PASSED"
else
    red "$FAIL FAILED, $PASS PASSED"
    exit 1
fi
