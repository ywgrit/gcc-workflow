# GCC Workflow Agents Usage Guide

This workflow is intentionally draft-first. The user describes the GCC task in
natural language, the agent researches GCC internals, and the first deliverable
is a reviewable design document in the GCC worktree.

## Repository Roles

| Repository | Purpose |
|---|---|
| `gcc-workflow-agents` | Agent instructions, GCCWiki, skills, verification helpers |
| GCC worktree | GCC source changes, `docs/draft.md`, `docs/triage.md`, records |

Keep this repository separate from the GCC source tree. Invoke helper scripts by
absolute path or from this repository.

## Prerequisites

- GCC trunk source tree and build directory.
- Codex CLI.
- Humanize plugin for plan generation and implementation loops.
- Skills linked or otherwise available to Codex: `gccwiki`, `gcc-skill`,
  `creduce-skill`.

Typical setup:

```bash
git clone https://gcc.gnu.org/git/gcc.git ~/hgcc
cd ~/hgcc
mkdir build
cd build
../configure --enable-languages=c,c++ --enable-checking=yes --disable-multilib
make -j"$(nproc)"
```

Create a worktree for one task:

```bash
cd ~/hgcc
git worktree add ../hgcc-worktree master
cp ~/gcc-workflow-agents/AGENTS.md ../hgcc-worktree/AGENTS.md
cd ../hgcc-worktree
codex
```

Install the workflow skills through the canonical Codex configuration:

```bash
ln -sfn ~/gcc-workflow-agents/skills/gccwiki ~/.codex-config/agents/skills/gccwiki
ln -sfn ~/gcc-workflow-agents/skills/gcc-skill ~/.codex-config/agents/skills/gcc-skill
ln -sfn ~/gcc-workflow-agents/skills/creduce-skill ~/.codex-config/agents/skills/creduce-skill
~/.codex-config/scripts/bootstrap.sh
```

## Pass Development Flow

Tell Codex what pass you want to design. Include the intended IR level,
transformation, target options, and any example before/after code you already
have.

The agent must stop after writing `docs/draft.md`. That document should cover:

- Pattern recognition strategy.
- Transformation legality checks.
- SSA update strategy.
- Pass ordering with evidence.
- Files and APIs to create or modify.
- Testing strategy.
- Open questions for human review.

After reviewing `docs/draft.md`, the user starts the implementation workflow:

```text
/humanize:gen-plan
/humanize:start-rlcr-loop
```

The generated Humanize plan and RLCR artifacts should keep the same GCC evidence
visible. For pass tasks, that means carrying forward GCCWiki page IDs,
gcc-skill references, anchor-pass dump helpers, acceptance criteria, and the
Quick/Standard/Full verification path. Use
`scripts/verify-workflow-task.py` on representative task artifacts when changing
this repository's workflow rules.

### Gerrit-grounded review gate

Set the canonical workflow checkout once. For normal Humanize use in this GCC
workflow, every review round invokes the repository-owned gate from the GCC
task worktree by default:

```bash
export GCC_WORKFLOW_AGENTS="$HOME/gcc-workflow-agents"
"$GCC_WORKFLOW_AGENTS/skills/gcc-skill/helpers/gcc-rlcr-stop-gate.sh" \
  --project-root "$PWD"
```

The normal path does not require `--config`; the wrapper resolves the versioned
config beside itself. Use an explicit `--config PATH` only to run a deliberately
pinned evaluation snapshot.

The wrapper validates the pinned knowledge and instruction digests, generates
`.humanize/gerrit-review/context.json` and `context.md` for the actual diff,
and invokes the installed Humanize stop gate unchanged. Humanize source remains
unchanged. Calling the direct Humanize gate bypasses these project-local checks
and is forbidden. A missing wrapper or invalid configuration blocks the round;
never fall back to the direct Humanize gate.

Do not copy the config, overlay, or shim into the compiler repository. They stay
in `gcc-workflow-agents`; the ignored `.humanize/gerrit-review/` directory is
the only task-local review input.

## Bug Fix Flow

Tell Codex the symptom, reproducer, GCC revision, target triple, compiler
options, and expected behavior. The agent triages and diagnoses only; it must
not modify GCC source code in this phase.

The agent writes `docs/triage.md` with:

- Reproduction status on trunk.
- Oracle validation, including UB concerns.
- Minimal reproducer status.
- Failing pass or suspected component.
- Dump/GDB evidence.
- Root-cause hypothesis and remaining questions.

The user reviews `docs/triage.md` before starting a separate fix phase.

## GCCWiki Usage

Agents should navigate GCCWiki from:

```text
skills/gccwiki/index.md
skills/gccwiki/queries/by-ir-level.md
skills/gccwiki/queries/by-problem.md
skills/gccwiki/queries/by-technique.md
```

Useful commands:

```bash
cd ~/gcc-workflow-agents/skills/gccwiki
python3 scripts/query.py "gimple_stmt_iterator" --compact
python3 scripts/get_page.py technique-gsi-iteration --follow-sources
python3 scripts/validate.py
```

`validate.py` must pass before trusting cross-reference navigation.

## Verification Helpers

Quick pass check:

```bash
bash ~/gcc-workflow-agents/scripts/verify-pass.sh \
  --gcc ~/hgcc/build/gcc/xgcc \
  --build-dir ~/hgcc/build/gcc \
  --test-file test.c \
  --expect-output "42"
```

Dump check:

```bash
bash ~/gcc-workflow-agents/scripts/verify-pass.sh \
  --gcc ~/hgcc/build/gcc/xgcc \
  --build-dir ~/hgcc/build/gcc \
  --test-file test.c \
  --dump-flag "-fdump-tree-optimized" \
  --dump-must-contain "return"
```

Bug fix check:

```bash
bash ~/gcc-workflow-agents/scripts/verify-bug-fix.sh \
  --gcc ~/hgcc/build/gcc/xgcc \
  --build-dir ~/hgcc/build/gcc \
  --test minimal.c
```

## Responsibility Boundary

Agents do not submit to GCC mailing lists or Bugzilla unattended. Upstream
submission always requires explicit human approval.
