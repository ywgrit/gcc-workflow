---
name: gcc-skill
description: Use when designing, implementing, or reviewing GCC passes and patches, fixing GCC bugs, selecting pass insertion points, comparing GIMPLE dumps, diagnosing pass interactions, measuring compile-time cost, or preparing Humanize gen-plan handoff from draft or triage.
---

# gcc-skill — GCC Development Skills

GCC development requires evidence before implementation. Use this skill with
`gccwiki`: GCCWiki supplies internals evidence; gcc-skill supplies the workflow
for turning that evidence into a draft, triage note, or implementation plan.

## Pass Development Flow

When designing a GCC pass:

1. Check whether `match.pd` or an existing pass already handles the
   transformation. Use GCCWiki pages such as `wiki/techniques/match-pd.md` and
   relevant `wiki/passes/*.md` pages.
2. Identify required IR form and legality checks: types, side effects,
   volatile accesses, trapping behavior, overflow semantics, EH, aliasing, and
   target dependence.
3. Select pass placement with `reference/pass-insertion.md`. Never hardcode a
   position from intuition. Use anchor-pass GIMPLE matching when a
   source-modified reference exists; otherwise document candidate positions,
   required information, and downstream consumers.
4. Document the SSA maintenance strategy with the GCCWiki SSA references. Keep
   the draft at the design level unless the local evidence already requires a
   specific API or TODO flag.
5. Write `docs/draft.md`. The draft must cite GCCWiki page IDs and gcc-skill
   references, including pass insertion evidence and test strategy.

## Bug-Fixing Flow

When triaging a GCC bug:

1. Reproduce on trunk and validate the oracle before assuming a compiler bug.
2. Reduce or isolate the failure; use `creduce-skill` for large reproducers.
3. Find the failing pass with dump comparison or pass disabling. Use
   `reference/dump-analysis.md` and `helpers/find_first_divergence.sh`.
4. Diagnose root cause with GCCWiki problem pages and
   `reference/diagnosis-playbook.md`.
5. Write `docs/triage.md` and stop unless the user explicitly starts a fix
   phase.

## Review Flow

For every manual review and every Humanize review round, open
`reference/review-playbook.md` and the task-relevant GCCWiki page bodies before
approving GCC internals decisions.

1. Establish the explicit review base and task-only diff.
2. Inventory every new or visibility-expanded interface and complete its
   Novelty Evidence: current callers, current-tree candidates searched, and why
   reuse is insufficient.
3. Search current GCC source, neighboring passes, `match.pd`, shared helpers,
   target hooks, and history before accepting a new abstraction.
4. Query task-relevant GCCWiki pages and, when locally available, the private
   Gerrit review corpus. Treat historical comments only as retrieval hints.
5. Apply the legality, SSA/CFG state, ownership, tests, compile-time,
   performance, interface, build, diagnostics, and style gates in the playbook.
6. Report findings only with current file/line evidence and a concrete failure
   mode. Keep unavailable private retrieval and residual test risk separate
   from findings.

Gerrit-grounded two-stage review is the default for this GCC workflow. Every
Humanize review round must invoke `helpers/gcc-rlcr-stop-gate.sh` with
`review-config/gerrit-review-gate.json` from the same pinned
`gcc-workflow-agents` snapshot. The resulting
`.humanize/gerrit-review/context.md` is a per-round input, not a reusable
approval from an earlier diff. The gate captures an ordinary review with that
context unreadable, then gives its untrusted candidates plus the sealed context
to a verification review. The final acknowledgement binds both the context and
the exact candidate digest. Humanize source remains unchanged; calling the
direct Humanize gate bypasses the repository-owned two-stage checks. The agent
must not invoke the direct Humanize gate, and a missing or failed wrapper is a
blocking infrastructure error rather than permission to fall back.
The wrapper loads the same repository's config by default, so normal Humanize
rounds pass only their ordinary gate arguments; `--config` is an explicit
snapshot override, not an opt-in switch.

## Humanize Handoff

Prepare to run `/humanize:gen-plan` on `docs/draft.md` or `docs/triage.md`.
The generated plan is for user review before implementation.

Humanize plans must preserve the GCC development evidence from the draft or
triage note without requiring a fixed section title:

- GCCWiki page IDs and paths read
- gcc-skill references read
- pass insertion or bug-isolation evidence
- dump comparison method and helper scripts
- Quick/Standard/Full verification gates

If a generated or refined plan drops this evidence, fix the plan before asking
the user to review or start implementation.

When the evidence shows that current GCC already handles the requested pass
behavior, the handoff must treat the no-pass/no-code result as complete. The
generated plan may mention optional follow-ups, such as a focused testsuite-only
patch, but those options must not become blocking user-decision tasks,
acceptance criteria, or unresolved decisions unless the user has explicitly
requested that follow-up before plan generation. In unattended or `--yolo`
Humanize runs, the default outcome is to preserve the evidence and stop without
a patch.

For Humanize RLCR implementation, the plan must include a repeated preflight
rule, not a one-time setup task: every coding or review round must re-open the
task-relevant GCCWiki pages and gcc-skill references before making or approving
GCC internals decisions. The task breakdown may include an initial refresh
task, but that is not sufficient by itself; the implementation notes or round
rules must keep the refresh active for each later round. Every round summary
should name the refreshed page IDs and reference paths. This keeps GCC
development context current without requiring a special output section name.

For GCC checkouts, include the intended Humanize review base in the handoff
notes. Many local GCC worktrees have a stale `master` while active development
tracks `trunk`; a wrong review base can cause RLCR review to audit unrelated
upstream changes instead of the task diff. Prefer the active trunk ref or an
explicit base commit matching the worktree under test.

## Reference Map

| Task | Read |
|---|---|
| Pass insertion position | `reference/pass-insertion.md` |
| Dump file analysis | `reference/dump-analysis.md` |
| Pass interaction testing | `reference/pass-interaction.md` |
| Compile-time diagnosis | `reference/diagnosis-playbook.md` |
| `-ftime-report` interpretation | `reference/ftime-report.md` |
| Perf profiling | `reference/perf-profiling.md` |
| GCC/Hygon patch review | `reference/review-playbook.md` |
| First dump divergence | `helpers/find_first_divergence.sh` |
| GIMPLE dump equivalence | `helpers/compare_gimple_dumps.py` |
| Compare `-ftime-report` output | `helpers/compare_ftime.py` |

## Common Mistakes

- Adding a pass without checking `match.pd` and existing passes.
- Choosing a pass insertion point without dump evidence or candidate analysis.
- Treating structural GIMPLE equivalence as semantic proof; still run tests.
- Losing GCCWiki and gcc-skill evidence during Humanize plan generation.
- Accepting a new interface without current caller and reuse-search evidence.
- Repeating a historical Gerrit opinion without proving it in the current diff.
