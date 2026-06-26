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
