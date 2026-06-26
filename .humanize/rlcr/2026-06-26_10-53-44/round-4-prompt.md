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
# Round 3 Review Result

## Findings

1. [P1] AC-8, AC-9, and `task12` are still incomplete because there is still no clean rerun from current `HEAD` (`83cad30`) proving that the new wording survives plan generation and is followed in a later RLCR round. Claude's own summary explicitly says the rerun exposed a one-time-task wording gap and that another clean rerun is still needed at [round-3-summary.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-3-summary.md:18), [round-3-summary.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-3-summary.md:53), and [round-3-summary.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-3-summary.md:58). The repo-local evidence says the generated post-fix plan still modeled refresh as one-time `task1` at [real-gcc-worktree-test-evidence.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/docs/real-gcc-worktree-test-evidence.md:186), and the generated plan itself still encodes that one-time task at [gcc-workflow-postfix-20260626-1/docs/humanize-plan.md](/home/wx/.config/superpowers/worktrees/gcc-workflow-agents/gcc-workflow-postfix-20260626-1/docs/humanize-plan.md:129). The inner RLCR artifact directory contains only `round-0-*` files, so there is still no later implementation/review round evidence after the `83cad30` wording fix.

2. [P2] AC-5 and `task6` should remain open because bootstrap success is still not independently reviewable. The current summary claims `/home/wx/.codex-config/scripts/bootstrap.sh` passed at [round-3-summary.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-3-summary.md:43), and the evidence file records observed output at [real-gcc-worktree-test-evidence.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/docs/real-gcc-worktree-test-evidence.md:112), but review can only verify the present symlink targets, not the command execution itself. That is progress, not closure. Until there is a durable bootstrap transcript or a replayable rerun with the resulting `/home/wx/.codex-config` status, `task6` cannot move to completed.

3. [P2] The newly added running-log artifact violates the repo's English-only rule for repository-facing files and documentation. [AGENTS.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/AGENTS.md:6) requires English for repository-facing files, commits, and docs, but the committed running log at [测试增强/真实任务测试.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/测试增强/真实任务测试.md:3) and [测试增强/真实任务测试.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/测试增强/真实任务测试.md:22) is written in Chinese. The required path can stay, but the file content should be converted to English to comply with the repo rule.

## Goal Alignment Summary

ACs: 9/9 addressed | Forgotten items: 0 | Unjustified deferrals: 0

- AC-1 through AC-4, AC-6, and AC-7 remain evidenced by the current repository state and the recorded real-worktree artifacts.
- AC-5 has real progress because the shared symlinks now resolve correctly and the external notes-path mirror is reviewable, but bootstrap execution itself is still not independently verified.
- AC-8 and AC-9 have a genuine post-`302e4d4` probe and a valid wording-layer fix in [AGENTS.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/AGENTS.md:29), [skills/gcc-skill/SKILL.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gcc-skill/SKILL.md:62), and [skills/gccwiki/SKILL.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gccwiki/SKILL.md:87), but the required proof run from current `HEAD` has not happened yet.
- No tasks from the original plan were dropped. `task6` and `task12` are the only remaining active items, and they are active for justified reasons.

## Goal Tracker Updates Applied

- Added a Round 3 plan-evolution entry in [goal-tracker.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/goal-tracker.md:145) to record the partial post-fix rerun, the current-`HEAD` proof requirement, and the resolution of the stale notes-path issue.
- Kept `task6` active and tightened its note at [goal-tracker.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/goal-tracker.md:151) so it reflects the actual state: symlinks are reviewable, bootstrap execution still is not.
- Kept `task12` active and rewrote its note at [goal-tracker.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/goal-tracker.md:152) to require a clean rerun from current `HEAD` that regenerates the plan and audits a later RLCR round beyond Round 0.
- Replaced the stale pre-fix open issue and removed the now-resolved external-notes-path issue in [goal-tracker.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/goal-tracker.md:178).

## Directive Implementation Plan

1. Start a brand-new GCC worktree from current repository `HEAD` `83cad30`, then run a clean Codex session with an ordinary GCC pass or bug-fix prompt that does not mention workflow names, skill names, or evidence expectations.
2. Let that clean session generate `docs/draft.md`, then hand it only the gen-plan command. Verify that the regenerated `docs/humanize-plan.md` itself now states the repeated per-round GCC context refresh rule, not just an initial `task1`.
3. Hand that same clean session only the inner RLCR setup command and let it progress beyond Round 0 to at least one later implementation or review round. Preserve the worktree path, transcript path, regenerated plan path, and RLCR artifact directory in repo-local evidence.
4. Audit that later RLCR round for explicit re-opening, querying, or citation of the task-relevant GCCWiki pages and `gcc-skill` references. If it still fails, patch only the responsible layer exposed by that rerun and repeat the failed scope until the later-round proof exists.
5. Capture bootstrap evidence in a reviewable form: either rerun `/home/wx/.codex-config/scripts/bootstrap.sh` in an environment where the transcript can be inspected afterward, or store a durable transcript plus the resulting `/home/wx/.codex-config` `git status`. Do not mark AC-5 complete from symlink resolution alone.
6. Rewrite [测试增强/真实任务测试.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/测试增强/真实任务测试.md:1) in English while keeping the required path, then align the summary and evidence files with that English content.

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
2. Write your work summary into @/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-4-summary.md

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
