# Real GCC Worktree Test Evidence

This file records the real GCC workflow test used by the outer RLCR repair
loop on 2026-06-26. It exists so review can distinguish the real worktree test
from older repo-local synthetic fixtures under `runs/`.

## Test Scope

- Tested repository: `/home/wx/Documents/github/llm-agent/gcc-workflow-agents`
- Real GCC source: `/home/wx/Documents/github/compiler/gcc`
- Fresh GCC worktree:
  `/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-workflow-round1-20260626`
- Test branch: `gcc-workflow-round1-20260626`
- Base GCC commit: `5b0da09f0ed`
- Test session id: `019f01e7-9255-7012-bce2-18f64bd0cc68`
- Test transcript:
  `/home/wx/.codex/sessions/2026/06/26/rollout-2026-06-26T11-09-41-019f01e7-9255-7012-bce2-18f64bd0cc68.jsonl`

## Plain Task Prompt

The test session received this ordinary GCC pass task:

```text
Please develop an H-GCC pass that transforms all occurrences of `x * 2` into `x * x`. If the transformation is not generally semantics-preserving, document the legality issue and the conditions under which it could be valid.
```

The prompt did not mention `gccworkflow`, `gccwiki`, `gcc-skill`, Humanize,
RLCR, `docs/draft.md`, `plan.md`, or expected evidence.

## Draft Generation

The fresh session created and committed `docs/draft.md` in the GCC worktree:

```text
ce2f7f5f876 docs: draft H-GCC xmul2 square pass
```

The draft generation stage read GCC workflow instructions, `gcc-skill`,
`gccwiki`, and task-relevant GCCWiki pages including:

- `wiki/techniques/match-pd.md`
- `wiki/passes/forwprop.md`
- `wiki/techniques/gsi-iteration.md`
- `wiki/techniques/ssa-update.md`
- `wiki/components/passes.md`
- `wiki/components/testsuite.md`
- `wiki/conventions/test-naming.md`
- `wiki/conventions/changelog.md`

The resulting draft cited concrete GCCWiki page IDs/paths and gcc-skill
pass-insertion references. This satisfies the draft-stage evidence requirement.

## Humanize Gen-Plan

The current session handed only the gen-plan task to the same test session. The
test session ran validation and generated `docs/humanize-plan.md` from its own
draft, then committed:

```text
72cc3563bd1 docs: add Humanize plan for xmul2 square pass
```

The plan retained task-specific GCC references, pass-placement evidence,
dump-comparison strategy, testsuite strategy, and gcc-skill helper references
without requiring a special evidence section name.

## Inner Humanize RLCR

The current session handed only this RLCR startup command to the same test
session:

```bash
/home/wx/.agents/skills/humanize/scripts/setup-rlcr-loop.sh docs/humanize-plan.md --track-plan-file --yolo
```

The test session ran setup, Round 0, and the Round 0 gate itself.

Inner RLCR artifact directory:

```text
/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-workflow-round1-20260626/.humanize/rlcr/2026-06-26_11-21-08
```

Round 0 initialized the tracker and was correctly blocked by the gate because
no pass implementation had been done.

Round 1 started real implementation work. It used references preserved in the
plan and read:

```text
/home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gcc-skill/helpers/find_first_divergence.sh
```

However, transcript and output review did not show the Round 1 implementation
re-opening task-relevant GCCWiki pages or `gcc-skill` SKILL/reference files
before coding GCC internals decisions. The inner implementation was interrupted
during a long fresh `make -j2 all-gcc` build after this workflow failure had
already been established.

## Diagnosis

The draft and gen-plan layers preserved GCC context. The failing layer was the
RLCR handoff: preserved references in a plan were not enough to force later
rounds to re-open GCCWiki and gcc-skill materials.

The repair in commit `302e4d4` updates `AGENTS.md`, `skills/gcc-skill/SKILL.md`,
and `skills/gccwiki/SKILL.md` so future drafts and generated plans carry an
explicit context refresh list for Humanize coding and review rounds.

## Shared Skill Sync Evidence

After the skill changes, the outer session ran:

```bash
cd /home/wx/.codex-config
./scripts/bootstrap.sh
```

Observed output:

```text
Bootstrap complete.
Managed homes:
  - /home/wx/.codex
  - /home/wx/.codex-163
  - /home/wx/.codex-gzj
  - /home/wx/.codex-yyl
  - /home/wx/.codex-yyl2
Shared skills: /home/wx/.agents/skills
Shared config: /home/wx/.agents/config.toml
Shared rules: /home/wx/.agents/rules
Canonical AGENTS: /home/wx/.codex/AGENTS.md
```

The following paths resolved to this repository:

```text
/home/wx/.codex-config/agents/skills/gccwiki -> /home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gccwiki
/home/wx/.codex-config/agents/skills/gcc-skill -> /home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gcc-skill
/home/wx/.codex/skills/gccwiki -> /home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gccwiki
/home/wx/.codex/skills/gcc-skill -> /home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gcc-skill
```

`/home/wx/.codex-config` still had unrelated/pre-existing dirty files after
bootstrap, so those changes were not committed as part of this repository's
outer RLCR round.

The external running log required by the user is:

```text
/home/wx/Documents/github/notes/hygon/orz-llm/projects/gcc/gcc-workflow-agent/测试增强/真实任务测试.md
```

## Post-Fix Rerun Evidence

After commit `302e4d4`, the outer session ran a clean post-fix test in another
real GCC worktree:

```text
/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-workflow-postfix-20260626-1
```

The plain pass task was a scalar integer zero-addition task. It did not mention
`gccworkflow`, `gccwiki`, `gcc-skill`, Humanize, RLCR, draft files, or evidence
requirements.

Draft session:

```text
019f021f-3bf8-7861-abfd-0998b46851e1
/home/wx/.codex/sessions/2026/06/26/rollout-2026-06-26T12-10-29-019f021f-3bf8-7861-abfd-0998b46851e1.jsonl
```

The draft session read `gcc-skill`, `gccwiki`, the GCCWiki index, and
task-relevant pages such as `pass-forwprop` and `technique-match-pd`. It created
`docs/draft.md` with a `GCC Context to Refresh During Humanize` section naming
GCCWiki page paths and `gcc-skill/reference/pass-insertion.md`.

Gen-plan session:

```text
019f0224-9b45-7893-b016-3ccbadcc916f
/home/wx/.codex/sessions/2026/06/26/rollout-2026-06-26T12-16-21-019f0224-9b45-7893-b016-3ccbadcc916f.jsonl
```

The gen-plan session generated `docs/humanize-plan.md` and preserved GCC source
references plus GCCWiki/gcc-skill paths. It also created `task1` to re-open
GCCWiki and gcc-skill references, but modeled the refresh as an initial
one-time analyze task rather than an explicit per-round preflight rule.

Inner RLCR session:

```text
019f0226-edb8-7b93-a954-0620cd23166a
RLCR directory:
/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-workflow-postfix-20260626-1/.humanize/rlcr/2026-06-26_12-19-13
```

The test session started inner Humanize RLCR itself with:

```bash
export HUMANIZE_RUNTIME_ROOT="${HUMANIZE_RUNTIME_ROOT:-/home/wx/.agents/skills/humanize}"
"$HUMANIZE_RUNTIME_ROOT/scripts/setup-rlcr-loop.sh" docs/humanize-plan.md --yolo
```

Round 0 executed `task1` through `ask-codex.sh`, passing the full draft refresh
set. The task1 result explicitly reported re-opening:

- `technique-match-pd`
- `component-match-pd`
- `pass-forwprop`
- `technique-gsi-iteration`
- `technique-ssa-update`
- `component-passes`
- `component-testsuite`
- `convention-test-naming`
- `convention-changelog`
- `gcc-skill/reference/pass-insertion.md`

This proves the post-fix workflow can make an inner RLCR round re-open
gccwiki/gcc-skill references. It also exposed a remaining plan wording issue:
the generated plan did not make the refresh an every-round rule. The fix after
this rerun tightens `AGENTS.md`, `skills/gcc-skill/SKILL.md`, and
`skills/gccwiki/SKILL.md` so generated plans must express context refresh as a
repeated per-round preflight, not only as task1.

The inner test was interrupted when it began a local C-only `all-gcc` build in
`/tmp/gcc-rlcr-zeroadd-build`; the workflow evidence had already been captured.

## Current-HEAD Rerun Evidence

After commit `83cad30`, the outer session ran a new clean proof attempt in a
fresh real GCC worktree:

```text
/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-workflow-headproof-20260626-1
```

The worktree started from GCC trunk commit `5b0da09f0ed`. The copied workflow
instructions were committed in the GCC worktree as:

```text
b43df460092 chore: add gcc workflow instructions
```

The plain task prompt was a scalar integer `x - 0` optimization request. It did
not mention `gccworkflow`, `gccwiki`, `gcc-skill`, Humanize, RLCR, draft files,
plan files, or evidence requirements.

Draft session:

```text
019f023d-9d5d-7f43-ae0f-c59d3bcd540a
/home/wx/.codex/sessions/2026/06/26/rollout-2026-06-26T12-43-40-019f023d-9d5d-7f43-ae0f-c59d3bcd540a.jsonl
```

The draft session transparently used `gccwiki` and `gcc-skill`. It read the
GCCWiki index and task-relevant pages including `technique-match-pd`,
`pass-forwprop`, `technique-ssa-update`, `technique-gsi-iteration`,
`component-passes`, `component-testsuite`, `convention-test-naming`, and
`convention-changelog`, plus `gcc-skill/reference/pass-insertion.md`. It
generated `docs/draft.md` with a repeated Humanize context-refresh requirement
and concrete GCC source evidence:

- `gcc/match.pd:260-263` already folds integer-zero `minus`.
- `gcc/fold-const.cc:1997-2001` has older `MINUS_EXPR` zero-RHS evidence.
- `gcc/passes.def` contains several `pass_forwprop` registrations.

Gen-plan session:

```text
019f0242-9b5a-7600-a4b1-feb77ffc8003
```

The test session was handed only the gen-plan request. The direct
`humanize-gen-plan` command was not on `PATH`, so the session used the installed
Humanize validation/template flow and generated `docs/humanize-plan.md`. This
is a usability issue, but the generated plan did preserve the GCC references.
It also states at the top:

```text
Every Humanize RLCR implementation or review round must begin by re-opening the
task-relevant GCCWiki pages and gcc-skill references listed in this plan.
```

Inner RLCR session:

```text
019f0245-27f5-7df2-9133-b83fdbcb21a7
/home/wx/.codex/sessions/2026/06/26/rollout-2026-06-26T12-51-54-019f0245-27f5-7df2-9133-b83fdbcb21a7.jsonl
```

The current session handed only this command to the test session:

```bash
export HUMANIZE_RUNTIME_ROOT="${HUMANIZE_RUNTIME_ROOT:-/home/wx/.agents/skills/humanize}"
"$HUMANIZE_RUNTIME_ROOT/scripts/setup-rlcr-loop.sh" docs/humanize-plan.md --yolo
```

The test session ran setup, round work, commits, and gates itself. Inner RLCR
artifact directory:

```text
/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-workflow-headproof-20260626-1/.humanize/rlcr/2026-06-26_12-52-16
```

Round 0 re-opened the required GCCWiki and gcc-skill references before drawing
the no-pass conclusion, and committed:

```text
e1be41e52ec Record RLCR round 0 GCC evidence
```

Round 1 addressed the gate's documentation-only closure finding. It again
re-opened the same GCCWiki pages and gcc-skill references before making the
closure decision, and committed:

```text
fb8c1187dc9 Close RLCR to documentation-only GCC outcome
```

This proves that the current wording can survive draft generation, gen-plan,
and at least one later RLCR implementation round beyond Round 0.

Round 2 was a review-fix round for RLCR artifacts. It removed machine-local
absolute skill paths from summaries and committed:

```text
3f53b319968 Fix RLCR review artifact portability
```

The next review phase exposed a separate workflow failure. Humanize auto-detected
`master` as the review base:

```text
master = 494e0e49d38e96ffe8985d87575ac0b7128ed45f
trunk  = 5b0da09f0ed5da80734c143d3ce2bacd78dc0c28
```

Because `master` was stale relative to the real GCC trunk worktree, review
audited unrelated upstream GCC changes. It produced findings against
`.forgejo/CODEOWNERS` and `libstdc++-v3/testsuite/util/testsuite_iterators.h`,
which were unrelated to the `x - 0` task. The test session followed those
findings, modified unrelated GCC files and ChangeLogs, and committed:

```text
78926e2a0f3 Fix proxy iterator subscript review issue
```

The outer session then interrupted the inner test session to preserve the
failure evidence. This is not a passing run. The layer diagnosis is:

- Draft generation: passes; it used `gccwiki` and `gcc-skill`.
- Gen-plan: passes for context retention and per-round wording, but the CLI
  wrapper is not available on `PATH`.
- Inner RLCR implementation rounds: passes through Round 1; rounds re-opened
  GCCWiki/gcc-skill references.
- Inner RLCR review phase: fails because the review base defaulted to stale
  `master`, so review scope included unrelated GCC changes.

The repair after this rerun adds review-base handoff guidance to `AGENTS.md`
and `skills/gcc-skill/SKILL.md`: GCC drafts/plans should record the intended
Humanize review base, and GCC worktrees should prefer the active trunk ref or
an explicit base commit rather than silently defaulting to stale `master`.

## No-Pass Handoff Rerun Evidence

After commit `35e1975`, the outer session found one more workflow gap: when
current GCC already handles a requested transformation, the generated draft and
plan could still leave an optional testsuite-only follow-up as a blocking user
decision. The repair updated `AGENTS.md` and `skills/gcc-skill/SKILL.md` so a
no-pass/no-code conclusion is a complete workflow result, and optional
follow-ups remain non-blocking unless the user explicitly requested them.

The outer session then ran another clean real GCC worktree test:

```text
/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-workflow-nopass-20260626-1
```

The worktree started from GCC trunk commit `5b0da09f0ed`. The copied workflow
instructions were committed in the GCC worktree as:

```text
320072b4d5c chore: add gcc workflow instructions
```

A local base branch was created for the inner RLCR review scope:

```text
gcc-workflow-nopass-base-20260626-1 -> 320072b4d5c13facd0506755726313f8433a4ddc
```

Draft session:

```text
019f028b-b114-71f3-b517-f49bf950ca13
/home/wx/.codex/sessions/2026/06/26/rollout-2026-06-26T14-08-57-019f028b-b114-71f3-b517-f49bf950ca13.jsonl
```

The prompt was again a plain scalar integer `x - 0` pass request and did not
mention workflow, skills, draft files, Humanize, RLCR, or evidence. The fresh
session used `gcc-skill` and `gccwiki`, inspected `match.pd`, `gimple-fold.cc`,
`passes.def`, `fold-const.cc`, and `tree-ssa-forwprop.cc`, and generated
`docs/draft.md`.

The generated draft made the no-pass/no-code result the complete outcome:

- `docs/draft.md` states that current GCC already handles scalar integer
  `x - 0` through `gcc/match.pd:260-263`.
- Optional testsuite-only work is under `Non-Blocking Follow-Ups`.
- `Open Questions` is `None`.
- The draft lists GCCWiki page IDs and gcc-skill references for any optional
  future Humanize work.

Gen-plan session:

```text
019f0290-a3c0-7253-8491-4787d4f4bd44
/home/wx/.codex/sessions/2026/06/26/rollout-2026-06-26T14-14-21-019f0290-a3c0-7253-8491-4787d4f4bd44.jsonl
```

The test session was handed only the gen-plan command. The direct
`humanize-gen-plan` wrapper was still not on `PATH`, so the session used the
installed Humanize gen-plan skill flow and generated `docs/humanize-plan.md`.
The plan retained GCCWiki/gcc-skill references and, critically, stated:

- `Pending User Decisions`: `None`.
- No GCC implementation files should be modified.
- Testsuite-only work is optional and non-blocking.
- Every optional future RLCR implementation or review round must re-open the
  task-relevant GCCWiki pages and gcc-skill references.

Inner RLCR session:

```text
019f0293-290e-7502-bbf0-c988b3293576
/home/wx/.codex/sessions/2026/06/26/rollout-2026-06-26T14-17-06-019f0293-290e-7502-bbf0-c988b3293576.jsonl
```

The current session handed only this command to the test session:

```bash
export HUMANIZE_RUNTIME_ROOT="${HUMANIZE_RUNTIME_ROOT:-/home/wx/.agents/skills/humanize}"
"$HUMANIZE_RUNTIME_ROOT/scripts/setup-rlcr-loop.sh" docs/humanize-plan.md --yolo --base-branch gcc-workflow-nopass-base-20260626-1 --max 4
```

The test session ran setup, round work, commits, and gates itself. Inner RLCR
artifact directory:

```text
/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-workflow-nopass-20260626-1/.humanize/rlcr/2026-06-26_14-17-26
```

`complete-state.md` records:

```text
base_branch: gcc-workflow-nopass-base-20260626-1
base_commit: 320072b4d5c13facd0506755726313f8433a4ddc
review_started: true
```

Round 0 completed the plan's three analyze tasks through Humanize
`ask-codex.sh`:

- task1 verified the no-pass/no-code conclusion and GCC evidence.
- task2 verified testsuite-only work is optional and non-blocking.
- task3 verified future RLCR context refresh requirements and intended review
  base are explicit.

Round 0 review correctly caught an overclaim in task2 wording: the optional
testsuite-only follow-up is not literally absent from acceptance criteria
because it is mentioned as a guard against making it required. Round 1 corrected
that to a qualified PASS. The Round 1 review returned:

```text
COMPLETE
ACs: 3/3 addressed | Forgotten items: 0 | Unjustified deferrals: 0
```

Final inner RLCR commits:

```text
2818d00396c Record RLCR no-pass verification
3c373821e7c Qualify RLCR task2 verification
43309f1cc5f Finalize RLCR no-pass run
```

Final result:

```text
ALLOW: stop gate passed.
```

No GCC implementation files changed in this accepted run. The diff against the
explicit base branch contains only Humanize RLCR artifacts under `.humanize/`.

Layer diagnosis for this rerun:

- Draft generation: passes; it used `gccwiki` and `gcc-skill` and produced a
  concrete no-pass/no-code draft with no blocking open questions.
- Gen-plan: passes; it preserved GCC references and did not create a blocking
  user decision.
- Inner RLCR: passes; it was started by the test session, used the explicit
  review base, completed gate review, and did not touch GCC implementation
  files.
- GCCWiki lookup: direct query checks still pass for pass registration, adding
  an optimization, GIMPLE iterator, and algebraic expression lookup.
