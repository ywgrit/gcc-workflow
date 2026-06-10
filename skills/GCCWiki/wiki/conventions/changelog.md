---
id: convention-changelog
title: GCC ChangeLog Format
type: convention
convention_type: changelog
tags:
  - changelog
confidence: verified
sources:
  - gccint-changelog
related:
  - convention-coding-style
  - convention-patch-format
---

## Format

```
YYYY-MM-DD  Author Name  <email>

    PR <component>/<number>
    * <file1>: (<function>): <description>.
    * <file2>: Likewise.
```

## Rules

- Each modified file gets its own line
- New files are marked "New file" or "New test"
- Functions are listed in parentheses after the filename
- "Likewise" is used when the same description applies to multiple files

## Example

```
2026-06-10  Author Name  <author@example.com>

    PR tree-optimization/99999
    * tree-ssa-canon.cc: New file.
    (pass_data_canon): New pass data.
    (pass_canon::gate): New.
    (pass_canon::execute): New.
    (make_pass_canon): New.
    * passes.def: Add pass_canon after pass_ccp.
    * Makefile.in (OBJS): Add tree-ssa-canon.o.
    * doc/invoke.texi (-ftree-canon): Document.
```

## Common Mistakes

- Describing why instead of what (the why goes in the commit message or PR)
- Missing function names in parentheses
- Using inconsistent date format
