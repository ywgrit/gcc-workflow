Your work is not finished. Read and execute the below with ultrathink.

## Original Implementation Plan

**IMPORTANT**: Before proceeding, review the original plan you are implementing:
@docs/gccworkflow-fix-plan-todo.md

This plan contains the full scope of work and requirements. Ensure your work aligns with this plan.

---

For all tasks that need to be completed, please use the Task system (TaskCreate, TaskUpdate, TaskList) to track each item in order of importance.
You are strictly prohibited from only addressing the most important issues - you MUST create Tasks for ALL discovered issues and attempt to resolve each one.

Before executing each task in this round:
1. Read @/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/bitlesson.md
2. Run `bitlesson-selector` for each task/sub-task
3. Follow selected lesson IDs (or `NONE`) during implementation

---
Below is Codex's review result:
<!-- CODEX's REVIEW RESULT START -->
# Round 0 Review Result

1. [P1] Round 0 did not execute the repair plan; it only initialized bookkeeping, so the claimed completion is materially overstated. `.humanize/rlcr/2026-06-26_10-53-44/round-0-summary.md:5-8` lists only goal-tracker setup work, while `.humanize/rlcr/2026-06-26_10-53-44/round-0-summary.md:23-27` explicitly says `task1` through `task12` remain pending. The tracker agrees: every task in `.humanize/rlcr/2026-06-26_10-53-44/goal-tracker.md:149-160` is still `pending`, and `.humanize/rlcr/2026-06-26_10-53-44/state.md:2-21` shows the loop is still at round 0. This is incomplete against both the original plan and the round prompt, which required the tracker setup as the first step, not the only step.

2. [P1] AC-2 and AC-4 are still failing in the current tree. `skills/gccwiki/SKILL.md:3` still uses audit-only trigger text (`GCC evidence packs` and `RLCR evidence audits`), which violates the AC-2 requirement that trigger descriptions only describe real GCC development tasks. The normal-output requirement is also still wrong: `skills/gccwiki/SKILL.md:81-86` and `skills/gcc-skill/SKILL.md:50-56` require a literal `GCC Evidence Pack` in user-visible draft/triage/plan outputs, which contradicts AC-4’s requirement that evidence-pack checks remain audit-only and not become a required output format.

3. [P1] AC-3 is not satisfied yet. Baseline validation passes, but the required natural-language retrieval cases still miss. I ran:
`python3 skills/gccwiki/scripts/query.py "where do I register a pass" --compact --limit 5`
and the top results were `pass-dom`, `pass-ira`, `pass-lra`, `technique-dom-walk`, `pass-phiopt`, with no `component-passes` or pass-registration page in the top two. I also ran:
`python3 skills/gccwiki/scripts/query.py "how do I add my own optimization" --compact --limit 5`
and the top results were `pass-dom`, `technique-dom-walk`, `pass-phiopt`, `technique-scev`, `component-tree-ssa`, with no `component-passes` or `technique-match-pd` in the top two. That directly fails the acceptance checks defined in `.humanize/rlcr/2026-06-26_10-53-44/goal-tracker.md:54-67`.

4. [P1] There is no evidence for AC-6 through AC-9. The RLCR artifact directory only contains `goal-tracker.md`, `plan.md`, `round-0-prompt.md`, `round-0-review-prompt.md`, `round-0-summary.md`, and `state.md`; there is no clean-session transcript, no generated `docs/draft.md`, no gen-plan output, no inner RLCR logs, and no failure-layer audit. Existing GCC worktrees on disk do not establish completion for this round because no artifact in `.humanize/rlcr/2026-06-26_10-53-44/` ties those worktrees to the required clean-session test flow. As a result, AC-6, AC-7, AC-8, and AC-9 remain unverified and unimplemented.

**Goal Alignment Summary**

ACs: 0/9 addressed | Forgotten items: 0 | Unjustified deferrals: 0

- All original tasks are tracked in Active Tasks, so there are no forgotten plan items.
- No tasks were moved to Completed and Verified, which matches the reality that no repair work has been completed.
- No explicit deferrals were recorded, but all substantive work was effectively postponed by leaving `task1` through `task12` pending in round 0.
- No Goal Tracker Update Request was included in the summary, so no tracker mutation was applied in this review.

**Implementation Plan**

1. Patch `skills/gccwiki/SKILL.md` and `skills/gcc-skill/SKILL.md` first. Remove audit-only trigger wording from both frontmatter descriptions, and replace the literal `GCC Evidence Pack` output requirement with audit guidance that preserves concrete GCC references without forcing a named section in user-visible outputs.
2. Re-run the AC-2 and AC-4 checks immediately after the patch. Use `rg "RLCR evidence audit|evidence retention audit|workflow-debug|workflow audit|GCC Evidence Pack" skills/gccwiki/SKILL.md skills/gcc-skill/SKILL.md AGENTS.md` and confirm the trigger text and output rules now match the acceptance criteria.
3. Fix `skills/gccwiki/scripts/query.py` and `skills/gccwiki/data/aliases.yaml` so the natural-language queries for pass registration and adding a new optimization rank `component-passes`, pass-registration material, and `technique-match-pd` in the required positions. If the current index structure is the blocker, inspect `/home/wx/Documents/github/llm-agent/llm-wiki-agent` and port the minimum indexing or weighting idea needed to satisfy the failing queries.
4. Re-run the full AC-3 command set exactly as written in the plan and capture the outputs in the next round summary. Do not proceed until all required top results match the acceptance criteria.
5. Run the direct baseline verification for AC-1, AC-3, and AC-4 and record the exact commands and outcomes. If any direct check fails, fix it before moving on.
6. Re-run the canonical shared-skill bootstrap from `~/.codex-config/scripts/bootstrap.sh`, verify `~/.codex-config/agents/skills/gccwiki`, `~/.codex-config/agents/skills/gcc-skill`, `~/.codex/skills/gccwiki`, and `~/.codex/skills/gcc-skill` all resolve to this repository, and record the post-bootstrap `git status`.
7. Create one fresh GCC test worktree from `~/Documents/github/compiler/gcc` dedicated to this repair round. Use that worktree for all remaining end-to-end checks and record its path in the round summary.
8. Start a clean Codex test session in that fresh GCC worktree with an ordinary GCC pass or bug-fix task that does not mention `gccworkflow`, `gccwiki`, `gcc-skill`, RLCR, or evidence expectations. Audit the produced `docs/draft.md` and verify it cites concrete `gccwiki` page IDs or paths and concrete `gcc-skill` references. Save the transcript or command log path as evidence.
9. In the same clean test session, hand over only the Humanize gen-plan command. Require the test session to run gen-plan itself from its own `docs/draft.md`, then audit the resulting plan for retained GCC internals references, pass-placement or bug-isolation evidence, dump strategy, and testsuite basis. If context is lost, patch the responsible guidance layer and rerun.
10. In the same clean test session, hand over only the inner RLCR setup command. Require the test session to run setup, round work, summary, and gate itself. Audit each inner round artifact and transcript to confirm the session re-reads, queries, or explicitly cites task-relevant `gccwiki` and `gcc-skill` material instead of relying on inherited context.
11. For every failure found in steps 8 through 10, classify the failure layer before patching anything: draft-generation guidance, gen-plan handoff guidance, RLCR plan wording, skill trigger wording, or `gccwiki` retrieval. Only patch the responsible layer, then rerun the failed scope.
12. When all acceptance checks pass, update `goal-tracker.md` by moving completed tasks out of Active Tasks into Completed and Verified with concrete evidence references. The next summary must not leave `task1` through `task12` pending if the work has actually been executed.

Status: INCOMPLETE
<!-- CODEX's REVIEW RESULT  END  -->
---

## Goal Tracker Reference (READ-ONLY after Round 0)

Before starting work, **read** @/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/goal-tracker.md to understand:
- The Ultimate Goal and Acceptance Criteria you're working toward
- Which tasks are Active, Completed, or Deferred
- Any Plan Evolution that has occurred
- Open Issues that need attention

**IMPORTANT**: You CANNOT directly modify goal-tracker.md after Round 0.
If you need to update the Goal Tracker, include a "Goal Tracker Update Request" section in your summary (see below).

---

Note: You MUST NOT try to exit by lying, editing loop state files, or executing `cancel-rlcr-loop`.

After completing the work, please:
0. If the `code-simplifier` plugin is installed, use it to review and optimize your code. Invoke via: `/code-simplifier`, `@agent-code-simplifier`, or `@code-simplifier:code-simplifier (agent)`
1. Commit your changes with a descriptive commit message
2. Write your work summary into @/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-1-summary.md

## Task Tag Routing Reminder

Follow the plan's per-task routing tags strictly:
- `coding` task -> Claude executes directly
- `analyze` task -> execute via `/humanize:ask-codex`, then integrate the result
- Keep Goal Tracker Active Tasks columns `Tag` and `Owner` aligned with execution

**If Goal Tracker needs updates**, include this section in your summary:
```markdown
## Goal Tracker Update Request

### Requested Changes:
- [E.g., "Mark Task X as completed with evidence: tests pass"]
- [E.g., "Add to Open Issues: discovered Y needs addressing"]
- [E.g., "Plan Evolution: changed approach from A to B because..."]
- [E.g., "Defer Task Z because... (impact on AC: none/minimal)"]

### Justification:
[Explain why these changes are needed and how they serve the Ultimate Goal]
```

Codex will review your request and update the Goal Tracker if justified.
