# GCC Bug Fix — Triage & Diagnose

Diagnose a GCC bug. **Do NOT modify code.** Output: `docs/triage.md`.

## Bug Information

- **Symptom**: wrong-code at `-O2`, correct at `-O0` (example seed — replace)
- **Triggering flags**: `-O2`
- **Test case**: (example seed — replace)

```c
/* Example seed — replace */
int compute(int x, int y) {
    if (x < 0) return 0;
    unsigned ux = (unsigned)x;
    int result = ux * y;
    if (result < 0) return -1;
    return result;
}
```

## Steps

1. **Reproduce** on GCC trunk. Validate oracle: confirm compiler bug (not UB).
2. **Identify failing pass** — `-fdisable-*` binary search. Use GCCWiki patterns.
3. **Create minimal reproducer** — ≤50 lines. Use `creduce-skill`.
4. **Root cause analysis** — GDB, dump comparison. Use `gcc-analysis-skill`.
5. **Write `docs/triage.md`** — symptom, failing pass, root cause, reproducer.

No code changes in this phase.
