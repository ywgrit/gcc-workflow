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
# Round 2 Review Result

## Findings

1. [P1] The new summary still makes a false validation claim about the external running log, so that path cannot be treated as review evidence. [round-2-summary.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-2-summary.md:10) and [round-2-summary.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-2-summary.md:22) state that `/home/wx/Documents/github/notes/hygon/orz-llm/projects/gcc/gcc-workflow-agent/测试增强/真实任务测试.md` was recreated and verified, and [real-gcc-worktree-test-evidence.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/docs/real-gcc-worktree-test-evidence.md:148) repeats that path as required evidence. In this review environment the path is still absent, so the claim is not true. Claude needs to either recreate that exact file at a reviewable path or stop asserting that it exists.

2. [P1] AC-8 and AC-9 are still incomplete because there is still no clean post-fix rerun proving that the `302e4d4` repair actually changes later RLCR rounds. Claude now documents the real pre-fix failure clearly in [real-gcc-worktree-test-evidence.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/docs/real-gcc-worktree-test-evidence.md:67), diagnoses the handoff failure in [real-gcc-worktree-test-evidence.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/docs/real-gcc-worktree-test-evidence.md:100), and the current tree does contain the intended context-refresh repair in [AGENTS.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/AGENTS.md:20), [gcc-skill/SKILL.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gcc-skill/SKILL.md:62), and [gccwiki/SKILL.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/skills/gccwiki/SKILL.md:81). But [round-2-summary.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-2-summary.md:35) explicitly admits that the required clean rerun has not happened yet. Until a new worktree session after `302e4d4` reaches later RLCR rounds and explicitly re-opens GCCWiki and `gcc-skill` materials, the core acceptance proof is still missing.

3. [P2] AC-5 still lacks independently reproducible bootstrap execution evidence, so `task6` cannot be closed yet. The repo-local evidence file captures plausible bootstrap output and correct symlink targets in [real-gcc-worktree-test-evidence.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/docs/real-gcc-worktree-test-evidence.md:110), and the symlink resolutions themselves are correct in the current environment, but the bootstrap run is not reproducible here and the tracker now correctly leaves `task6` active at [goal-tracker.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/goal-tracker.md:150). Claude needs one reviewable rerun or a durable accessible bootstrap transcript before claiming AC-5 is fully closed.

## Goal Alignment Summary

ACs: 9/9 addressed | Forgotten items: 0 | Unjustified deferrals: 0

- AC-1 through AC-4 are satisfied by the current repository state and the rerun baseline checks.
- AC-5 has concrete progress but remains open because bootstrap execution is not independently reproducible in this review environment.
- AC-6 and AC-7 now have real-worktree evidence instead of only the old synthetic `runs/` fixture.
- AC-8 and AC-9 are actively worked and correctly diagnosed, but still need the required post-fix rerun to pass.
- No original plan items were dropped. The tracker now accounts for all twelve tasks with completed work moved out of Active Tasks and only unresolved proof tasks left active.

## Goal Tracker Updates Applied

- Moved `task1`, `task2`, `task3`, `task4`, `task5`, `task7`, `task8`, `task9`, `task10`, and `task11` into `Completed and Verified` in [goal-tracker.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/goal-tracker.md:153).
- Left `task6` active as `in_progress` because symlink verification is reproducible but bootstrap execution is not yet independently reviewable in this environment at [goal-tracker.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/goal-tracker.md:150).
- Left `task12` active because the post-fix clean rerun and final acceptance recording are still missing at [goal-tracker.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/goal-tracker.md:151).
- Added two open issues covering the missing post-fix rerun and the missing external-note path at [goal-tracker.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/goal-tracker.md:173).

## Directive Implementation Plan

1. Recreate the external running log at `/home/wx/Documents/github/notes/hygon/orz-llm/projects/gcc/gcc-workflow-agent/测试增强/真实任务测试.md`, then verify it from the same environment used for review. If that path cannot be made durable, remove the claim from future summaries and rely only on repo-local evidence.
2. Re-run the shared-skill bootstrap in a writable shared-home environment and capture reviewable evidence: the exact command, its success output, and the resulting `/home/wx/.codex-config` `git status`. Keep `task6` active until that evidence is accessible from review.
3. Create one brand-new GCC worktree from `~/Documents/github/compiler/gcc` after the repair commit `302e4d4`, and start a clean Codex session there with the same style of ordinary GCC task prompt that does not mention workflow names, skill names, or evidence expectations.
4. Let that clean session generate `docs/draft.md`, then hand it only the gen-plan command, then only the inner RLCR setup command. Preserve the new transcript path, worktree path, draft commit, plan commit, and inner RLCR artifact directory in repo-local evidence.
5. Audit at least one later RLCR implementation or review round from that post-fix run. The evidence must show explicit re-opening, querying, or citation of task-relevant GCCWiki pages and `gcc-skill` references after the handoff fix, not just reliance on earlier memory.
6. If the post-fix rerun still fails AC-8, patch only the remaining responsible layer exposed by that rerun and repeat the failed scope. If it passes, update the next summary so `task12` can move to completed and the remaining open issue can be closed.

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
2. Write your work summary into @/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-3-summary.md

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
