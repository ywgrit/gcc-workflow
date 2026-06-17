---
name: creduce-skill
description: Use when reducing GCC test cases with C-Reduce or CVise — writing interestingness tests, choosing reduction strategies, or diagnosing why reduction stalls. Do NOT use for general C debugging or non-GCC compilers.
argument-hint: "[natural-language-question]"
allowed-tools: "Bash Read Grep Glob"
---

# creduce-skill — GCC Test Case Reduction

Automated test case reduction using C-Reduce and CVise for GCC bug triage.

## When To Use This Skill

- Reducing an ICE (Internal Compiler Error) test case
- Reducing a wrong-code miscompilation test case
- Reducing a compiler timeout/hang test case
- Writing interestingness tests for C-Reduce
- Choosing CVise passes for GCC-specific reduction

Do NOT use for: general C debugging, non-GCC compilers, reducing runtime crashes.

## How To Query

### Path 1: Interestingness templates

Read `templates/interestingness-ice.sh` for ICE reduction.
Read `templates/interestingness-wrong-code.sh` for wrong-code reduction.

### Path 2: Reduction strategies

Read `gcc-specific/reduction-strategies.md` for GCC-specific CVise strategies.

## Output Pattern

1. Provide the correct interestingness script for the symptom type
2. Suggest CVise passes to enable/disable based on the GCC bug type
3. Explain expected reduction time and when to stop
