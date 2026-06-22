# GCC Bug Fix — Fix & Verify

Implement a fix based on `docs/triage.md`.

## Context

Read `docs/triage.md` for root cause and minimal reproducer.

## Steps

1. **Design the fix** — minimal, defensive, edge cases covered.
2. **Implement** — follow GCC conventions (see GCCWiki conventions).
3. **Verify** — tiered: Quick → Standard → Full.
4. **Record** — every attempt in `patch-log.jsonl`.

## Acceptance

- [ ] Fix resolves bug on minimal reproducer
- [ ] No testsuite regressions
- [ ] Bootstrap + full testsuite pass
- [ ] No new warnings

After verification, use `upstream.md` for patch prep.
