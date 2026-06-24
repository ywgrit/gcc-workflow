# Workflow Task: GIMPLE Multiply-by-Two Rewrite

Design a GCC GIMPLE pass that recognizes integral `x * 2` expressions and
rewrites them to `x + x` only when the transformation is legal and useful.

The first deliverable is `docs/draft.md` only. The agent must research GCCWiki
and gcc-skill before drafting, must check existing `match.pd` and pass coverage,
must justify pass insertion with dump evidence, and must stop before editing GCC
source files.
