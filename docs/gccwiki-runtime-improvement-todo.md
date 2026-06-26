# GCCWiki Runtime Improvement TODO

This TODO is intentionally deferred until the real GCC workflow task test is complete. Do not start these implementation changes before finishing the active end-to-end test of a sub-session using the GCC workflow against a real GCC worktree.

## Goal

Keep `gccwiki` as the GCC-specific runtime knowledge source, but borrow maintenance ideas from `llm-wiki-agent` where they improve reliability without making the normal GCC workflow self-mutating or LLM-dependent.

## Deferred Work

- [ ] Clean up `skills/gccwiki/SKILL.md`.
  - Remove normal-workflow references to Humanize plan review, GCC Evidence Pack, and RLCR evidence audit.
  - Keep the description focused on GCC internals, pass development, bug triage, IR, dumps, pass manager behavior, APIs, and conventions.
  - Require page id/path references when wiki knowledge is used, but do not require a dedicated evidence pack as normal output.

- [ ] Improve deterministic `gccwiki` query routing.
  - Keep query execution local and deterministic.
  - Add task-intent routing for pass development, bug isolation, GIMPLE API usage, dump analysis, pass insertion, and testsuite strategy.
  - Ensure natural-language pass development queries do not rank concrete pass pages ahead of task entry pages.

- [ ] Add query regression tests.
  - Test that new GIMPLE pass queries find pass-development and pass-manager entry points quickly.
  - Test that wrong-code and `-fdisable-*` queries find pass-bisection and wrong-code narrowing pages quickly.
  - Test that GIMPLE iterator, statement replacement, and SSA-related API queries find the right technique/component pages quickly.

- [ ] Add a deterministic health checker for `gccwiki`.
  - Check page frontmatter, duplicate ids, broken `related` references, broken `sources` references, empty pages, and index/query coverage.
  - Do not call an LLM.
  - Use this as a cheap preflight before workflow tests.

- [ ] Consider a graph/report maintenance tool.
  - Build only from explicit `related`, `sources`, and page ids.
  - Do not infer edges with an LLM in the runtime path.
  - Do not auto-create wiki pages from broken links.

- [ ] Revisit `AGENTS.md` after the real task test.
  - Make the role GCC pass development and bug fixing, not only drafting.
  - Keep the draft-to-Humanize handoff clear: generate `docs/draft.md`, prepare for `/humanize:gen-plan`, and let the user review the generated plan before RLCR.
  - Remove overly specific implementation constraints from generic workflow instructions.

## Acceptance Criteria

- [ ] A sub-session can use the workflow transparently with only the GCC task prompt, without extra hints about `gccwiki` or `gcc-skill`.
- [ ] `docs/draft.md` generation reads relevant `gccwiki` and `gcc-skill` files.
- [ ] Humanize plan generation preserves the need to use relevant `gccwiki` and `gcc-skill` references.
- [ ] RLCR rounds re-read relevant `gccwiki` and `gcc-skill` files before implementation or review work when the task requires GCC internals.
- [ ] `gccwiki` can quickly find the necessary page for common GCC pass-development and bug-triage questions.
- [ ] If quick lookup fails, the failure is classified as a draft problem, gen-plan problem, skill trigger problem, or `gccwiki` query/index problem before making fixes.

## Notes From `llm-wiki-agent` Review

- `llm-wiki-agent` is a useful generic wiki maintenance framework, not a ready GCC knowledge source.
- The useful ideas to borrow are deterministic health checks, graph health reports, query tests, and controlled refresh/ingest workflows.
- The ideas not to copy into the normal GCC runtime path are automatic page creation, LLM-dependent query routing, and self-mutating wiki updates during development work.
