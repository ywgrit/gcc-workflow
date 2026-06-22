# GCC Bug Fix — Upstream Preparation

Prepare a verified fix for submission. Dry-run only — no unattended submission.

## Steps

1. **Full regression** — bootstrap + `make check-gcc` + aarch64 smoke.
2. **Integrate test case** into `gcc/testsuite/` (see GCCWiki conventions).
3. **Write ChangeLog** (see GCCWiki conventions).
4. **Format patch** — `git format-patch` (see GCCWiki conventions).
5. **Review checklist** (see GCCWiki conventions).

Never submit unattended. Upstream requires explicit human approval.
