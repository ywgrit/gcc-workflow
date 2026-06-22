# GCC Bug Fix — Fix & Verify

Implement a fix based on the diagnosis in `docs/triage.md`.

## Context

Read `docs/triage.md` for the root cause analysis and minimal reproducer.

## Steps

1. **Design the fix** — minimal change, defensive assertions, edge cases covered.
2. **Implement** — follow GCC coding conventions. → GCCWiki: `wiki/conventions/coding-style.md`
3. **Verify** — tiered: Quick (minimal reproducer) → Standard (testsuite subset) → Full (bootstrap).
4. **Record** — every attempt in `patch-log.jsonl`.

## Acceptance

- [ ] Fix resolves the bug on minimal reproducer
- [ ] No regressions in testsuite
- [ ] Bootstrap + full testsuite pass
- [ ] No new `-Wall -Wextra` warnings

After verification, use `upstream.md` for patch preparation.
