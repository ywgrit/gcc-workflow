# GCC Bug Fix — Fix & Verify

Implement a fix based on `docs/triage.md`.

## Workflow

1. **Read** `docs/triage.md` for root cause and minimal reproducer.
2. **Design the fix** — minimal, defensive, edge cases covered.
3. **Implement** — follow GCC conventions (see GCCWiki).
4. **Verify** — tiered: Quick → Standard → Full.
5. **Record** — every attempt in `patch-log.jsonl`.

## Acceptance

- [ ] Fix resolves bug on minimal reproducer
- [ ] No testsuite regressions
- [ ] Bootstrap + full testsuite pass
- [ ] No new warnings

After verification, use `upstream.md`.
