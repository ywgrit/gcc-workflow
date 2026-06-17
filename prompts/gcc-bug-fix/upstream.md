# GCC Bug Fix — Upstream Preparation Prompt

The fix has been developed and verified. Now prepare it for upstream submission (dry-run only — no unattended submission).

## Context

You have a working fix from the `diagnose.md` prompt. It passes bootstrap and testsuite. Now ensure it meets upstream quality standards.

## Tasks

### 1. Full Regression Testing

```bash
# Full bootstrap
make bootstrap

# Full testsuite on x86_64
make check-gcc

# Cross-target smoke test (if applicable)
/path/to/aarch64-gcc/xgcc -B/path/to/aarch64-gcc/gcc -O2 -c test-min.c
```

### 2. Test Case Integration

The minimal test case must be integrated into `gcc/testsuite/`:

```c
/* { dg-do run } */
/* { dg-options "-O2" } */

__attribute__((noipa)) int
compute (int x, int y)
{
  // ... minimal reproducer ...
}

int main ()
{
  if (compute (...) != expected_value)
    __builtin_abort ();
  return 0;
}
```

Use GCCWiki: `wiki/conventions/test-naming.md`

### 3. Changelog Entry

Write a proper GCC ChangeLog entry:

```
gcc/ChangeLog:

	* tree-vrp.cc (function_name): Fix incorrect range computation
	when ... (brief description of root cause).
	(range_fold): Add missing check for ...

gcc/testsuite/ChangeLog:

	* gcc.dg/torture/prNNNNN.c: New test.
```

Use GCCWiki: `wiki/conventions/changelog.md`

### 4. Patch Formatting

```bash
git format-patch -1 HEAD
# Or for multi-commit series:
git format-patch origin/master..HEAD
```

Use GCCWiki: `wiki/conventions/patch-format.md`

### 5. Review Checklist

Before considering the fix complete:

- [ ] Fix compiles without warnings (`-Wall -Wextra`)
- [ ] Fix handles edge cases (zero, negative, boundary values, null pointers)
- [ ] Fix does not introduce new `-Wuninitialized` or `-Wmaybe-uninitialized` warnings
- [ ] Test case is minimal (≤50 lines, single function)
- [ ] Test case uses `__attribute__((noipa))` or `__attribute__((noinline))` to prevent unrelated optimization
- [ ] Changelog follows GCC conventions
- [ ] Patch applies cleanly to current GCC trunk
- [ ] Bootstrap + full testsuite pass
- [ ] aarch64 cross-compilation does not break

Use GCCWiki: `wiki/conventions/review-checklist.md`

## What NOT to Do

- Do NOT submit the patch to gcc-patches mailing list
- Do NOT attach the patch to Bugzilla
- Do NOT force-push any branches
- Do NOT perform any unattended remote actions

**Upstream submission requires explicit human approval.** This prompt only prepares the patch to submission quality.

## Goal

Produce an upstream-quality patch with integrated test case, proper ChangeLog, and full verification. The patch should be ready for human review and submission.
