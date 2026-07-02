# GCC Workflow Fix Plan

> **For agentic workers:** Implement this plan task by task. Keep normal workflow output clean; use audit artifacts only for testing this workflow.

**Goal:** Make gccworkflow transparently use `gccwiki` and `gcc-skill` during GCC pass and bug-fix work, and prove that `gccwiki` can quickly route agents to the right internals pages.

**Architecture:** Keep `AGENTS.md` focused on workflow-level obligations. Keep GCC internals details inside `gccwiki` and `gcc-skill`. Use a dedicated workflow test to determine whether failures come from draft generation, gen-plan, RLCR rounds, skill triggering, or `gccwiki` retrieval.

**Tech Stack:** Codex CLI, Codex skills, `gccwiki` Markdown knowledge base, `gcc-skill`, Humanize gen-plan/RLCR, real GCC worktree.

---

## Scope

This plan fixes the workflow and its test harness. It does not change the Humanize plugin implementation unless testing proves the failure is in Humanize prompts or plan propagation.

Normal user-facing GCC workflow must not be forced to emit a special `GCC Evidence Pack` section. Evidence-pack style checks are audit criteria for testing this workflow, not required output format for users.

## Files

- Modify: `AGENTS.md`
- Modify: `skills/gccwiki/SKILL.md`
- Modify: `skills/gccwiki/scripts/query.py`
- Modify: `skills/gccwiki/data/aliases.yaml`
- Create or modify: `skills/gccwiki/eval/query-paraphrases.yaml`
- Modify: `skills/gcc-skill/SKILL.md`
- Create or modify: workflow test documentation or test script under `docs/` or `tests/`
- Create or modify: query paraphrase tests under `tests/`
- Create or modify: Codex session trace artifacts under `docs/`
- Create or modify: JSONL trace validation script or test under `scripts/` or `tests/`
- Use, not modify unless needed: `~/.codex-config/scripts/bootstrap.sh`

## Task 1: Clean Top-Level Workflow Instructions

- [x] Remove `## Target` from `AGENTS.md`.
- [x] Remove `## Quality Gates` from `AGENTS.md`.
- [x] Remove API-level SSA wording such as `update_stmt()` and `TODO_update_ssa` from `AGENTS.md`.
- [x] Replace API-level SSA wording with design-level wording such as `IR and Data-Flow Invariants`.
- [x] Keep `AGENTS.md` focused on the staged workflow:
  - produce `docs/draft.md` for pass development or `docs/triage.md` for bug fixing
  - use `gccwiki` and `gcc-skill` as required GCC development references
  - prepare to run `/humanize:gen-plan`
  - generated plan is for user review before Humanize implementation

**Validation:**

```bash
rg "SSA update|update_stmt|TODO_update_ssa|## Target|Quality Gates|aarch64|benchmark.csv" AGENTS.md
```

Expected: no matches.

## Task 2: Fix Skill Trigger Conditions

- [x] Keep `gccwiki` trigger conditions limited to real GCC development use cases:
  - GCC internals
  - pass development
  - bug triage
  - GIMPLE/RTL/IPA
  - pass manager behavior
  - GCC APIs
  - optimization legality
  - dump analysis
  - GCC conventions
- [x] Do not add workflow-debugging terms such as `RLCR evidence audit` to the `gccwiki` description.
- [x] Keep `gcc-skill` trigger conditions limited to real GCC development use cases:
  - pass insertion
  - dump comparison
  - pass interaction
  - compile-time diagnosis
  - GCC draft or plan development context
- [x] Do not make audit-only concepts part of normal skill trigger text.

**Validation:**

```bash
sed -n '1,20p' skills/gccwiki/SKILL.md
sed -n '1,20p' skills/gcc-skill/SKILL.md
```

Expected: descriptions trigger on GCC development tasks, not on workflow test terminology.

## Task 3: Make GCCWiki Fast to Search

- [x] Update `skills/gccwiki/scripts/query.py` so natural-language queries search:
  - page id
  - title
  - tags
  - related pages
  - sources
  - source file
  - path
  - body
- [x] Rank id/title/tags above related/body matches.
- [x] Keep alias expansion for common GCC phrases.
- [x] Add aliases needed by real GCC workflow tasks, including:
  - `GIMPLE statement iterator`
  - `pass insertion`
  - `pass placement`
  - `passes.def`
  - `x + x`
  - `x * 2`
  - `match.pd`
- [x] Keep `gccwiki/SKILL.md` Fast Paths for common routes:
  - GIMPLE pass design
  - pass placement
  - bug triage
  - existing pass lookup
- [x] Add Chinese intent aliases for weak query families found in `docs/gccwiki-query-evaluation.md`:
  - SSA update: `更新 SSA`, `修复 SSA`, `维护 SSA`, `替换后更新`
  - GIMPLE iteration: `遍历 gimple`, `遍历 statement`, `遍历 basic block`, `语句迭代`
  - taxonomy/type intent: `是什么`, `有哪些`, `类型`, `分类`
- [x] Consider page-level retrieval fields in frontmatter, especially for pages whose meaning is narrower than their body vocabulary:
  - `aliases`
  - `intents`
  - examples such as `after gsi_replace`, `after changing operands`, `替换后更新`
- [x] Teach `query.py` to read page-level `aliases` and `intents` if those fields are added.
- [x] Distinguish usage-intent and taxonomy-intent pages:
  - `irange/frange/prange 是什么` should prefer `component-value-range`
  - `get_range_query 怎么用` should prefer `technique-value-range`
- [x] Allow multi-answer relationship queries where appropriate:
  - `combine pass 和 machine description 的关系` may accept both `component-target` and `pass-combine` in top 2
  - `machine description 是什么` should prefer `component-target`
  - `combine pass uses define_insn` should prefer `pass-combine`

**Validation:**

```bash
python3 -m py_compile skills/gccwiki/scripts/query.py
python3 skills/gccwiki/scripts/validate.py
python3 skills/gccwiki/scripts/query.py "GIMPLE statement iterator" --compact --limit 5
python3 skills/gccwiki/scripts/query.py "pass insertion" --compact --limit 5
python3 skills/gccwiki/scripts/query.py "x + x" --compact --limit 5
```

Expected first results:

- `technique-gsi-iteration`
- `component-passes`
- `technique-match-pd`

## Task 3A: Add Paraphrase Query Quality Tests

The current gold set mostly checks one question against one primary page. Add
paraphrase groups so different natural-language inputs that mean the same thing
must route to the same page.

This task is required by the weak-query cases documented in
`docs/gccwiki-query-evaluation.md` sections 7 and 9. The test set must cover the
known bad cases before scoring changes are made, so failures are reproducible:

- Chinese SSA maintenance questions currently rank broad GIMPLE/SSA pages above
  `technique-ssa-update`.
- Chinese GIMPLE statement iteration questions currently rank broad GIMPLE pages
  above `technique-gsi-iteration`.
- Value-range taxonomy questions can rank usage pages above
  `component-value-range`.
- Combine pass / machine description relationship queries may need top-N
  acceptance rather than a single forced page.

- [x] Create `skills/gccwiki/eval/query-paraphrases.yaml`.
- [x] Create `tests/test_gccwiki_query_paraphrases.py` or integrate equivalent tests into `tests/test_workflow_quality.py`.
- [x] Include these groups:
  - Pass type -> `component-passes`
  - Pass registration / `passes.def` -> `component-passes`
  - SSA update after GIMPLE changes -> `technique-ssa-update`
  - GIMPLE statement iteration -> `technique-gsi-iteration`
  - Testsuite directives -> `convention-test-naming`
  - Value range taxonomy -> `component-value-range`
  - Value range usage -> `technique-value-range`
  - Combine and machine description relationship -> top 2 contains `component-target` and/or `pass-combine` according to query intent
- [x] Include Chinese and English variants, for example:
  - `gcc 有哪些 pass 类型`
  - `新 pass 应该加到哪里，passes.def 怎么写`
  - `替换 gimple stmt 后要怎么更新 SSA`
  - `gsi_replace 之后 SSA 怎么维护`
  - `怎么遍历 basic block 里的 gimple statement`
  - `scan-tree-dump 和 dg-do 应该怎么写`
  - `value range 里面 irange frange prange 是什么`
  - `怎么用 range_of_expr 判断条件恒真`
  - `combine pass 和 machine description 的关系`
- [x] First run the new paraphrase tests before improving aliases/query logic and record the failures.
- [x] Fix aliases/frontmatter/query scoring until the paraphrase tests pass.

**Validation:**

```bash
python3 -m unittest tests.test_gccwiki_query_paraphrases -v
python3 -m unittest tests.test_workflow_quality -v
python3 skills/gccwiki/scripts/validate.py
```

Expected: paraphrase groups pass without relying on final-answer LLM judgment.

## Task 4: Keep Audit Criteria Out of Normal Output

- [x] Do not require normal `docs/draft.md`, `docs/triage.md`, or Humanize plans to contain a literal `GCC Evidence Pack` section.
- [x] Use evidence-pack style checks only in workflow tests.
- [x] During tests, check whether draft and plan include enough concrete GCC evidence:
  - specific `gccwiki` page ids or paths
  - specific `gcc-skill` references
  - pass insertion or bug isolation basis
  - dump or testsuite strategy grounded in the referenced material

**Validation:**

Inspect `AGENTS.md`, `skills/gccwiki/SKILL.md`, and `skills/gcc-skill/SKILL.md`.

Expected: no mandatory user-facing `GCC Evidence Pack` output format.

## Task 5: Sync Shared Codex Configuration

- [ ] Confirm `~/.codex-config/agents/skills/gccwiki` and `~/.codex-config/agents/skills/gcc-skill` point to this repository's skill directories.
- [ ] Run the shared config bootstrap after modifying canonical files:

```bash
~/.codex-config/scripts/bootstrap.sh
```

- [ ] Check generated links under `~/.codex/skills` and relevant `~/.codex*` homes.
- [ ] Check repository status after bootstrap.

```bash
git status --short
```

Expected: changed files are tracked in the canonical repository; no accidental generated artifacts are staged.

## Task 6: Build the Workflow Test

- [x] Create a fresh GCC worktree from the real GCC repository at `~/Documents/github/compiler/gcc`.
- [x] Do not run the test directly in `~/Documents/github/compiler/gcc`.
- [x] Put the adjusted `AGENTS.md` into the test worktree.
- [x] Ensure `gccwiki` and `gcc-skill` are available through the correct Codex skill directory symlinks.
- [x] Start a separate Codex session for the test from inside the fresh GCC/compiler workdir.
- [x] Give the session a plain GCC pass or bug-fix task.
- [x] Do not tell the session to use `gccworkflow`, `gccwiki`, `gcc-skill`, evidence packs, or the expected answer.
- [x] Capture the session with `codex exec --json` or save the interactive session JSONL path.
- [x] Save the prompt, JSONL trace, final answer, and any generated files under `docs/` or the test evidence document.

This must be a real workflow task, not only a wiki Q&A smoke test. The task should
look like something a compiler developer would actually ask from a GCC workdir,
for example:

- draft a plan for adding or changing a small GIMPLE optimization;
- triage a wrong-code or ICE symptom using dumps and pass isolation;
- decide where a pass should be inserted and what tests/dumps are needed.

The test must not say "use gccwiki" or "use gcc-skill" in the user prompt. The
point is to verify that the workflow and skills trigger naturally from the
compiler task context.

The test task must verify three things:

1. [x] `docs/draft.md` generation references and uses `gccwiki` and `gcc-skill`.
2. [x] `/humanize:gen-plan` generated from that draft preserves the GCC development basis.
3. [x] Humanize RLCR round 0 continued to consult the relevant `gccwiki` and `gcc-skill` material. The RLCR gate itself is infrastructure-blocked; see `docs/real-workdir-rlcr-report-20260701-x-plus-x.md`.

Example non-interactive trace command:

```bash
codex exec --json \
  --cd /path/to/fresh-gcc-workdir \
  --sandbox workspace-write \
  -o docs/real-workdir-task-answer.md \
  'Plain GCC/compiler task here, without naming gccwiki or gcc-skill.' \
  > docs/real-workdir-task-session.jsonl
```

If using interactive `codex`, record the saved session JSONL path from
`~/.codex/sessions/.../rollout-*.jsonl`.

## Task 7: Verify GCCWiki Is Actually Fast Enough

- [x] In the test session JSONL trace, inspect whether the agent used `gccwiki` through:
  - `index.md`
  - `queries/*`
  - `scripts/query.py`
  - direct wiki pages reached from Fast Paths
- [x] Confirm it reached concrete pages needed by the task, not only generic `GCCWiki` mentions.
- [x] Confirm lookup is short and directed. It should not require broad manual browsing across unrelated pages.
- [x] Confirm navigation indexes resolve and structurally cover unit wiki pages:
  - `index.md`
  - `queries/by-ir-level.md`
  - `queries/by-pass-type.md`
  - `queries/by-problem.md`
  - `queries/by-technique.md`
- [x] Run direct query tests from Task 3 as a baseline.
- [x] Run paraphrase tests from Task 3A as the semantic-retrieval baseline.
- [x] Do not rely only on the final answer claiming that pages were read; verify actual `command_execution` events.
- [x] Treat a command with exit code 0 but empty captured output as "executed", not as proof that page body was captured.
- [x] Save a trace report summarizing:
  - user prompt
  - session id or JSONL path
  - skill files read
  - wiki indexes read
  - scripts invoked
  - page bodies captured
  - final answer basis

Useful trace extraction command:

```bash
jq -r 'select(.type=="item.completed" and .item.type=="command_execution") | [.item.id, .item.exit_code, .item.command] | @tsv' \
  docs/real-workdir-task-session.jsonl
```

**Hard acceptance criterion:** `gccwiki` must quickly locate the needed pages for the task. If it does not, the workflow is not accepted.

The existing `gcc pass type` trace is only a query-path smoke test. It is useful
for validating trace mechanics, but it does not replace the real GCC/compiler
workdir workflow test in Task 6.

## Task 7A: Evaluate Navigation Quality, Not Only Link Coverage

The structural navigation test only proves that every unit wiki page is linked
from `index.md` or `queries/*.md`. It does not prove the current organization is
the best way to find knowledge with minimum irrelevant reading.

Baseline observation:

- `docs/gccwiki-agent-navigation-observation-20260701.md` records actual Codex
  sessions for a GIMPLE statement replacement / SSA update task and a pass
  taxonomy / registration task.
- The agent read `index.md`, used `query.py`, used `grep_wiki.py` when concrete
  symbols were present, then read unit pages.
- The agent did not read the expected secondary route files
  (`queries/by-technique.md` or `queries/by-pass-type.md`), so the current
  behavior is not strictly `index.md -> one by-*.md page -> unit pages`.
- The expected pages were found first by `query.py`, but the read set can be
  broader than the tight navigation-quality target.

Evaluate the navigation design as a semantic routing problem:

- user question -> top-level route in `index.md`
- top-level route -> one secondary navigation page
- secondary navigation page -> one or a few unit wiki pages
- unit wiki pages -> answer evidence

- [x] Create a navigation-quality evaluation set, for example
  `skills/gccwiki/eval/navigation-quality.yaml`.
- [x] For each case, manually identify the intended route before writing tests:
  - expected top-level route: `by-ir-level`, `by-pass-type`, `by-problem`, or `by-technique`
  - expected unit page IDs
  - maximum allowed irrelevant unit pages read
  - whether the answer requires one page or a small page bundle
- [x] Include task-shaped cases, not only keyword queries:
  - "I want to add a small GIMPLE simplification"
  - "I need to update SSA after replacing a GIMPLE statement"
  - "A bug appears at `-O2` but not `-O1`"
  - "How do I write `scan-tree-dump` tests?"
  - "How does combine use machine descriptions?"
  - "What are `irange`, `frange`, and `prange`?"
- [x] Evaluate unit wiki page quality:
  - each unit page should have a primary intent;
  - pages with heavy overlap should be split, merged, or differentiated with
    `aliases` / `intents`;
  - broad component pages should not outrank narrow technique pages for
    technique questions;
  - usage questions and taxonomy questions should route to different pages when
    the wiki has separate pages.
- [x] Evaluate secondary navigation quality:
  - `by-ir-level.md` should be best for IR/pass design;
  - `by-pass-type.md` should be best for studying existing passes;
  - `by-problem.md` should be best for symptoms and diagnosis;
  - `by-technique.md` should be best for APIs, dumps, testsuite, and coding techniques;
  - a case that naturally belongs to two routes must document the tie and the
    expected follow-up route.
- [x] Add tests that measure navigation efficiency, not only final answer:
  - expected route page is selected;
  - expected unit pages appear before broad/general pages;
  - the candidate set stays small enough for an agent to read;
  - unrelated unit pages are not required for the answer.
- [x] If navigation tests fail, classify the cause:
  - wrong unit page boundary;
  - missing or misleading unit page metadata;
  - weak secondary navigation page;
  - query ranking issue;
  - missing page.

**Validation:**

```bash
python3 -m unittest tests.test_gccwiki_navigation_quality -v
python3 -m unittest tests.test_gccwiki_query_paraphrases -v
python3 -m unittest tests.test_workflow_quality -v
```

Expected: navigation tests prove not just that pages are linked, but that the
current organization reaches the right unit pages with bounded irrelevant reads.

Status on 2026-07-02:

- Added `skills/gccwiki/eval/navigation-quality.yaml`.
- Added `tests/test_gccwiki_navigation_quality.py`.
- Red run exposed real organization issues:
  - `by-technique.md` did not cover migration, convention, or component pages;
  - `by-problem.md` candidate fixes were plain text instead of page links;
  - value-range taxonomy questions still routed to migration pages first.
- Fixed `scripts/generate-indices.py` so secondary navigation pages cover the
  required unit pages more directly.
- Fixed `query.py` taxonomy intent for `what are` / `value ranges`.
- Validation now passes:

```bash
python3 -m unittest tests.test_gccwiki_navigation_quality -v
```

## Task 7B: Move Fast Paths Toward Workflow Syntheses

`Common Fast Paths` in `skills/gccwiki/SKILL.md` are useful as a temporary
high-signal reading bundle, but they should not become permanent hand-written
rules detached from real work. Fast paths should come from actual workflow
experience: real compiler tasks, the pages that solved them, and the resulting
answers or implementation plans.

Reference model from `/home/wx/Documents/github/llm-agent/llm-wiki-agent`:

- `wiki/overview.md` is the long-lived living synthesis across all sources.
  It is revised during ingest so the wiki has a current global summary.
- `wiki/syntheses/<slug>.md` stores saved query answers. A query answer is shown
  first, then the user can choose to file it back into the wiki.
- `tools/query.py` implements this save path:
  1. read `wiki/index.md`;
  2. find relevant pages by matching index links against the question;
  3. if matching is weak, call a fast LLM to choose relevant page paths from the
     index;
  4. read the selected page bodies;
  5. call the main LLM to synthesize an answer with `[[PageName]]` citations and
     a `## Sources` section;
  6. if `--save` is used, write `wiki/syntheses/<slug>.md`;
  7. add a `type: synthesis` frontmatter block;
  8. update the `## Syntheses` section in `wiki/index.md`;
  9. append a `query` entry to `wiki/log.md`.
- Saved synthesis page frontmatter in `llm-wiki-agent` is:

```markdown
---
title: "<question>"
type: synthesis
tags: []
sources: []
last_updated: YYYY-MM-DD
---
```

Design implication for `gccwiki`:

- Keep `SKILL.md` responsible for trigger boundaries and retrieval mechanics.
- Move durable task-specific fast paths into wiki pages, not hard-coded skill
  prose.
- Use a gccwiki synthesis/workflow page to capture real task experience, for
  example:
  - `wiki/syntheses/gimple-pass-design-fast-path.md`, or
  - `wiki/workflows/gimple-pass-design.md` if a new workflow page type is added.
- The synthesis page should record:
  - when the fast path applies;
  - the required reading pages;
  - why each page is included;
  - the real workflow traces or tasks that justified the page bundle;
  - related pages and source pages needed for evidence.
- `SKILL.md` should eventually point to the synthesis/workflow page instead of
  embedding the full page bundle inline.

Proposed gccwiki flow:

```text
real GCC task
-> agent uses Path 1/2/3 retrieval
-> agent reads pages with get_page.py
-> task answer/draft/plan is validated
-> durable lessons are saved as a gccwiki synthesis/workflow page
-> navigation/query metadata is updated
-> SKILL.md references the synthesis/workflow page as a fast path
```

- [ ] Decide whether gccwiki should store workflow fast paths under
  `wiki/syntheses/` using `type: synthesis`, or add a dedicated
  `wiki/workflows/` directory and `type: workflow`.
- [ ] Add validator support if a new `workflow` page type is introduced.
- [ ] Create a first real fast-path synthesis from the already tested GIMPLE
  pass task, instead of relying only on inline `Common Fast Paths`.
- [ ] Update `skills/gccwiki/index.md` or generated navigation so synthesis /
  workflow pages are discoverable.
- [ ] Update `skills/gccwiki/SKILL.md` so `Common Fast Paths` references the
  saved synthesis/workflow page and keeps only a short pointer inline.
- [ ] Add tests that ensure saved synthesis/workflow pages are linked from the
  index and that their referenced page IDs resolve.

Validation:

```bash
python3 skills/gccwiki/scripts/validate.py
python3 -m unittest tests.test_workflow_quality -v
```

Expected: fast paths are still available to agents, but the durable knowledge
lives in gccwiki pages that can be cited, tested, indexed, and updated from real
workflow evidence.

## Task 7C: Systematically Stress-Test GCCWiki Query and Graph Retrieval

The current graph/query tests are useful but still too small. A few additional
task-shaped queries already exposed wrong top results, so retrieval reliability
is not proven by the existing passing set.

Terminology:

- **Real task test** means an end-to-end test that starts a new Codex session in
  a compiler workdir, gives it only a normal compiler task, captures the JSONL
  trace, and verifies which skills, scripts, navigation pages, and wiki pages the
  agent actually read.
- **Task-shaped query unit test** means a deterministic local test that does not
  start a Codex session. It calls `scripts/query.py` with natural-language
  compiler-task wording and checks the returned page IDs.

Do not call the `scripts/query.py` tests "real task tests" in reports. They are
retrieval unit tests using real-task-shaped prompts.

Method:

- Manually inspect the wiki first and identify the correct unit page or page
  bundle for each task.
- Only after that, add the query to a gold test set with expected top result,
  required top-N pages, or allowed relationship results.
- Run the tests before tuning ranking, so failures are reproducible.
- Fix the layer that actually failed: unit page boundary, frontmatter metadata,
  alias expansion, query scoring, graph expansion, or missing wiki content.
- Avoid one-off query hacks. Prefer general scoring rules and page metadata that
  explain why a class of user questions should route to a page.

Coverage buckets:

- pass taxonomy and pass registration;
- SSA update and GSI statement editing;
- testsuite directives and dump checks;
- dump output and debug counters;
- ICE, wrong-code, regression isolation, pass bisection, and compile-time
  regression diagnosis;
- GIMPLE dump structural/semantic equivalence;
- value-range taxonomy, value-range API usage, and value-range migration;
- match.pd, fold-const, builtins, and simplification APIs;
- CFG, cgraph, IPA, RTL SSA, DF, target hooks, and machine descriptions;
- representative pass pages such as CCP, DCE, DSE, DOM, forwprop, combine, IRA,
  LRA, loop, phiopt, reassoc, sched, vect, VRP, and IPA passes;
- API migration pages such as GIMPLE API, pass API, and value-range API changes.

Metrics:

- expected page is top-1 for narrow task queries;
- required related pages appear in top-N for relationship queries;
- broad component pages do not outrank narrow technique/pattern pages when the
  user asks an implementation or diagnosis question;
- migration questions route to migration pages before generic component pages;
- graph expansion adds useful one-hop neighbors without changing default query
  behavior when `--expand-graph` is not used.

- [x] Add graph retrieval tests for pass registration, SSA update, testsuite
  directives, dump output, GIMPLE dump equivalence, and ICE diagnosis.
- [x] Add a larger task-shaped query unit test set based on manual page
  inspection.
- [x] Record observed failures before tuning query logic.
- [x] Fix query scoring and page metadata using general rules.
- [x] Re-run graph, paraphrase, validation, and workflow quality tests.
- [ ] Keep expanding the corpus until it covers every current unit page family,
  not only the examples that already work.

Initial red run on 2026-07-02 exposed these failure families:

- diagnosis questions for compile-time regression and testsuite regression
  ranked broad component/convention pages above the pattern pages;
- `dump_file` / dump-output questions ranked unrelated pass pages because filler
  words and generic `pass` text scored too highly;
- GIMPLE, pass API, and value-range migration questions ranked generic component
  or technique pages above migration pages;
- alias, builtin, CFG, LRA, and phiopt questions lacked enough page-level
  aliases/intents for natural-language routing.

Fixes applied:

- filter English filler words before body scoring;
- add general intent boosts for diagnosis, migration, dump, alias, builtin, CFG,
  LRA, and phiopt query classes;
- add page-level `aliases` / `intents` to the affected unit pages so the ranking
  reason lives with the page, not only in `query.py`.

Validation:

```bash
python3 -m unittest tests.test_gccwiki_query_task_shaped -v
python3 -m unittest tests.test_gccwiki_graph -v
python3 -m unittest tests.test_gccwiki_query_paraphrases -v
python3 skills/gccwiki/scripts/validate.py
python3 -m unittest tests.test_workflow_quality -v
```

Expected: query quality is judged by repeatable unit tests over compiler-task
wording, not by a small number of hand-picked successful examples. End-to-end
real task quality is judged separately by Codex session traces.

## Task 7D: Real Codex Session Test Matrix

The only accepted meaning of "real task test" is:

```text
start a new Codex session in a compiler workdir
-> user asks only a normal compiler task
-> capture JSONL command_execution events
-> verify actual reads of gccwiki/gcc-skill, navigation, scripts, and pages
-> verify docs/draft.md or docs/triage.md is produced from that evidence
-> save trace, final answer, generated artifact, and event-flow report
```

Everything that does not start a Codex session is a unit test, even if the
prompt text looks like a real compiler task.

Coverage principle:

- Every major gccwiki retrieval family must have unit tests.
- Every major workflow family must have at least one real Codex-session trace.
- A failure must be classified as one of:
  - skill trigger did not happen;
  - agent read skill but skipped navigation/query/grep;
  - query/grep returned wrong candidates;
  - agent failed to read page bodies with `get_page.py` or direct `Read`;
  - agent read pages but produced a generic draft/triage;
  - draft/triage lost the evidence needed by gen-plan/RLCR.

Real session cases are defined in
`skills/gccwiki/eval/real-session-tasks.yaml`. Current required coverage:

- GIMPLE simplification / `match.pd` draft;
- SSA update after GIMPLE statement replacement;
- pass registration and gate placement;
- ICE diagnosis at `-O2`;
- wrong-code diagnosis across `-O0` / `-O2`;
- value-range taxonomy and API usage;
- RTL combine and target machine descriptions;
- GIMPLE API migration.

- [x] Add `skills/gccwiki/eval/real-session-tasks.yaml`.
- [x] Add `scripts/validate-gccwiki-real-task-trace.py`.
- [x] Add unit tests proving the validator rejects final-answer-only claims and
  missing page-body reads.
- [x] Validate the existing `x + x` real-workdir trace with the new validator.
- [x] Run and save a fresh `ssa-update-draft` real Codex-session trace.
- [x] Fix the `get_page.py` multi-target ergonomics issue found by that trace.
- [x] Run fresh Codex-session real task traces for the remaining cases.
- [x] Save each trace, final answer, generated draft/triage, and report under
  `docs/`.
- [x] Add a summary table that maps every real session case to:
  - compiler workdir path;
  - JSONL trace path;
  - expected page IDs;
  - actual navigation/script/page reads;
  - pass/fail classification.

Validation:

```bash
python3 -m unittest tests.test_gccwiki_real_task_trace -v
python3 scripts/validate-gccwiki-real-task-trace.py \
  docs/real-workdir-task-session-20260701-x-plus-x.jsonl \
  --case gimple-simplification-draft
```

Expected: real task traces are judged by actual command events, not by the
assistant's final prose.

Status on 2026-07-02:

- Added summary table:
  `docs/gccwiki-real-session-test-matrix-20260702.md`.
- Passing real Codex-session traces now cover:
  - GIMPLE simplification / `match.pd`;
  - SSA update after statement replacement;
  - pass registration and gate placement;
  - ICE diagnosis;
  - wrong-code diagnosis after R2;
  - value-range taxonomy/API usage;
  - RTL combine and machine descriptions;
  - GIMPLE API migration.
- The first wrong-code run is intentionally preserved as a FAIL trace because it
  exposed workflow and validator issues. The R2 trace verifies the fix.

## Task 8: Diagnose Failures by Layer

If any acceptance criterion fails, identify the failing layer and fix it before accepting the workflow.

### Draft Problem

Symptoms:

- `docs/draft.md` does not cite or use specific `gccwiki` pages.
- `docs/draft.md` does not use relevant `gcc-skill` references.
- The draft is too generic for gen-plan or RLCR to continue from.

Fix:

- Adjust `AGENTS.md` draft requirements.
- Adjust `gcc-skill` draft guidance.
- Adjust `gccwiki` Fast Paths if the draft agent could not find the right route.

### Gen-Plan Problem

Symptoms:

- Draft contains concrete GCC evidence, but generated plan drops it.
- Plan tasks no longer mention required GCC references, pass placement basis, dump strategy, or testsuite basis.

Fix:

- Adjust the gen-plan input expectations or plan schema guidance.
- Ensure plan tasks preserve the GCC development basis from draft without forcing a special user-facing evidence-pack format.

### RLCR Problem

Symptoms:

- Plan contains GCC references, but implementation or review rounds do not re-read or use them.
- Later rounds rely on memory or generic compiler assumptions.

Fix:

- Adjust the plan so implementation and review tasks naturally require reading the relevant GCC references.
- Only consider Humanize prompt changes if the plan is correct but RLCR still drops the references.

### GCCWiki Retrieval Problem

Symptoms:

- Agent tries to search `gccwiki`, but cannot find the needed page.
- `query.py` returns no result or wrong top result.
- Navigation requires broad manual scanning instead of a direct route.
- Chinese or conversational queries rank broad pages above the specific page.
- Paraphrases for the same intent route to different pages.
- Taxonomy questions route to technique pages, or usage questions route to component pages.

Fix:

- Improve `query.py` ranking.
- Add aliases.
- Add Chinese aliases and intent terms.
- Add page-level `aliases` and `intents` metadata where global aliases would be too broad.
- Add paraphrase gold tests before changing scoring.
- Add or adjust Fast Paths.
- Add or improve query index entries.
- Add missing wiki pages if the knowledge does not exist.

### Skill Trigger Problem

Symptoms:

- Task is clearly GCC pass or GCC bug work, but `gccwiki` or `gcc-skill` does not trigger.

Fix:

- Adjust skill descriptions with real GCC development trigger words.
- Do not add test-only or audit-only terminology to trigger descriptions.

## Final Acceptance Criteria

- [x] `AGENTS.md` does not contain `Target`, `Quality Gates`, `update_stmt`, or `TODO_update_ssa`.
- [x] `gccwiki` and `gcc-skill` trigger descriptions describe real GCC development tasks only.
- [x] `gccwiki` validation passes.
- [x] `query.py` syntax check passes.
- [x] Natural-language `gccwiki` queries quickly find the needed pages, with the expected page as the first result for the baseline queries.
- [x] Paraphrase query tests pass for English and Chinese variants of the same intent.
- [x] JSONL trace validation exists for new Codex sessions and checks actual tool/file reads, not only final-answer claims.
- [x] A separate test session, given only a plain GCC task, uses `gccwiki` and `gcc-skill` when generating `docs/draft.md`.
- [x] The separate test session runs from a fresh real GCC/compiler workdir, not only from a temporary Q&A directory.
- [x] The real workdir test saves prompt, session JSONL, generated draft/plan artifacts, and a trace report.
- [x] The plan generated from `docs/draft.md` keeps the GCC development basis from the draft.
- [x] Humanize RLCR round 0 continues to consult relevant `gccwiki` and `gcc-skill` material. The Humanize gate is still infrastructure-blocked; see `docs/real-workdir-rlcr-report-20260701-x-plus-x.md`.
- [x] Navigation indexes resolve and structurally cover all current unit wiki pages.
- [x] Navigation quality tests prove the current organization reaches the right unit pages with bounded irrelevant reads.
- [x] Larger task-shaped query unit tests cover current unit page families and classify
  failures before ranking changes.
- [x] Real Codex-session task traces cover the major workflow families in
  `skills/gccwiki/eval/real-session-tasks.yaml`.
- [ ] If fast `gccwiki` lookup fails, the failure is diagnosed as draft, gen-plan, RLCR, skill trigger, or `gccwiki` retrieval, then fixed and re-tested.
