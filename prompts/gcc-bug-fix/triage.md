# GCC Bug Fix — Triage & Diagnose

Diagnose a GCC bug. **Do NOT modify code in this phase.** The output is `docs/triage.md`.

## Bug Information

- **Symptom**: wrong-code at `-O2`, correct at `-O0` (example seed — replace)
- **Triggering flags**: `-O2`
- **Test case**: (example seed — replace with your actual reproducer)

```c
/* Example seed — replace with your actual bug reproducer */
int compute(int x, int y) {
    if (x < 0) return 0;
    unsigned ux = (unsigned)x;
    int result = ux * y;
    if (result < 0) return -1;  /* eliminated at -O2 */
    return result;
}
```

## Steps

1. **Reproduce** on GCC trunk. Validate oracle: confirm compiler bug (not UB — check with `-fsanitize=undefined`).
2. **Identify failing pass** — `-fdisable-*` binary search. → GCCWiki: `wiki/patterns/pass-bisection.md`
3. **Create minimal reproducer** — ≤50 lines, single function. → `creduce-skill`
4. **Root cause analysis** — GDB, dump file comparison. → `gcc-analysis-skill`: `reference/02-dump-files.md`, `helpers/find_first_divergence.sh`
5. **Write `docs/triage.md`** — symptom, failing pass, root cause, minimal reproducer, conceptual fix direction.

## Deliverable

`docs/triage.md` — serves as input to `fix.md`. No code changes.
