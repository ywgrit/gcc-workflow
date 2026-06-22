# GCC Bug Fix — Upstream Preparation

Prepare a verified fix for upstream submission (dry-run only — no unattended submission).

## Steps

1. **Full regression test** — bootstrap + `make check-gcc` + aarch64 smoke test.
2. **Integrate test case** into `gcc/testsuite/`. → GCCWiki: `wiki/conventions/test-naming.md`
3. **Write ChangeLog**. → GCCWiki: `wiki/conventions/changelog.md`
4. **Format patch** — `git format-patch`. → GCCWiki: `wiki/conventions/patch-format.md`
5. **Review checklist**. → GCCWiki: `wiki/conventions/review-checklist.md`

## What NOT to do

Do NOT submit to gcc-patches or Bugzilla. Upstream submission requires explicit human approval.
