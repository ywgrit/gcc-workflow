---
id: convention-patch-format
title: GCC Patch Formatting for Submission
type: convention
convention_type: patch-format
tags:
  - changelog
confidence: verified
sources:
  - gccint-contribute
related:
  - convention-changelog
  - convention-review-checklist
---

## Patch Generation

```bash
git format-patch -1 HEAD
```

## Patch Structure

```
0001-<brief-description>.patch
├── Commit message (50-char subject, blank line, body wrapped at 72)
├── gcc/ChangeLog entry
├── Source changes
├── gcc/testsuite/ChangeLog entry (if adding tests)
└── New test files (if any)
```

## Commit Message

```
<component>: <brief description>

<Detailed explanation of the change. Wrap at 72 columns.>

<Optional: PR reference>

<Optional: testsuite summary>
```

## Before Submission Checklist

- Bootstrap completes on x86_64-linux-gnu
- `make check-gcc` passes with zero regressions
- New tests are added for the change
- ChangeLog follows the exact format
- Code follows GCC coding conventions
- No new `-Wall` warnings

## Submission Methods

- **gcc-patches mailing list**: `git send-email --to gcc-patches@gcc.gnu.org 0001-*.patch`
- **Bugzilla**: Attach the patch to the relevant PR

Note: The workflow agent must NOT submit patches unattended. Submission requires explicit human approval.
