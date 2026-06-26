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
# Round 1 Review Result

1. [P1] The claimed "real GCC worktree test" is not the required clean end-to-end workflow test, so AC-6 through AC-9 are still unverified. `.humanize/rlcr/2026-06-26_10-53-44/round-1-summary.md:11-16` claims a real GCC worktree run through draft generation, gen-plan, and inner RLCR startup, but the only concrete artifacts I can find are under `runs/codex-session-test/`, which is a repo-local disposable directory rather than a fresh worktree from `~/Documents/github/compiler/gcc`. The prompt in [runs/codex-session-test/TASK.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/runs/codex-session-test/TASK.md:6) explicitly leaks the expected workflow shape, required files, and required skill names, and [runs/codex-session-test/AGENTS.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/runs/codex-session-test/AGENTS.md:3) predeclares the exact outputs to produce. That violates the AC-6 negative test that the task must not mention `gccworkflow`, `gccwiki`, `gcc-skill`, RLCR, or expected evidence. It also fails AC-7 because the session was told `plan.md` "must look like a Humanize generated implementation plan" instead of running gen-plan itself, and [runs/codex-session-test/.humanize/rlcr/20260624-000000/round-1-summary.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/runs/codex-session-test/.humanize/rlcr/20260624-000000/round-1-summary.md:5) confirms the plan was handwritten. AC-8 is likewise still open because there is no inner RLCR transcript or per-round artifact proving re-reads after the fix; the synthetic inner summary only states what a future loop should do, not what an actual loop did.

2. [P1] The goal tracker was not updated at all, despite the round claiming completed work and discovering a blocking failure. [goal-tracker.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/goal-tracker.md:145) still lists `task1` through `task12` as `pending`, the `Completed and Verified` table is empty at [goal-tracker.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/goal-tracker.md:162), the `Explicitly Deferred` table is empty at [goal-tracker.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/goal-tracker.md:167), and the `Open Issues` table is empty at [goal-tracker.md](/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/goal-tracker.md:172). That conflicts with `.humanize/rlcr/2026-06-26_10-53-44/round-1-summary.md:3-14`, which claims completed handoff fixes and a discovered RLCR reread failure, and with `.humanize/rlcr/2026-06-26_10-53-44/round-1-summary.md:44-47`, which effectively defers the clean rerun needed to close AC-6 through AC-9. The round prompt required use of the task system and a Goal Tracker Update Request when Claude could not edit the tracker directly; no such request appears in the summary.

3. [P2] Parts of the reported validation evidence are not reproducible from the current environment, so AC-5 is not fully closed. `.humanize/rlcr/2026-06-26_10-53-44/round-1-summary.md:39` says `/home/wx/.codex-config/scripts/bootstrap.sh` completed successfully, but rerunning that command in this review failed immediately with `rm: cannot remove '/home/wx/.agents/config.toml': Read-only file system`. The symlink targets do resolve correctly, which supports part of AC-5, but the acceptance criterion requires a successful bootstrap run plus post-bootstrap status inspection, and this round does not provide durable repo-local evidence for that step. The summary also says the failure audit was recorded in `/home/wx/Documents/github/notes/hygon/orz-llm/projects/gcc/gcc-workflow-agent/测试增强/真实任务测试.md` at `.humanize/rlcr/2026-06-26_10-53-44/round-1-summary.md:15-16`, but that path does not exist here, so the claimed external note cannot serve as reviewable evidence.

**Goal Alignment Summary**

ACs: 4/9 addressed | Forgotten items: 0 | Unjustified deferrals: 1

- AC-1 through AC-4 are addressed in the current tree: the `AGENTS.md` cleanup and the `gccwiki`/`gcc-skill` wording changes are present, and the direct query checks now pass.
- AC-5 is only partially evidenced: symlink resolution is correct, but bootstrap success is not reproducible here and the tracker still leaves `task6` pending.
- AC-6 through AC-9 are not satisfied because the only available workflow evidence is a scripted repo-local simulation, not the required fresh GCC worktree + clean session + actual gen-plan + actual inner RLCR run.
- No original plan items are forgotten; they all remain listed in Active Tasks.
- The deferral in `.humanize/rlcr/2026-06-26_10-53-44/round-1-summary.md:44-47` is unjustified because rerunning the clean workflow test is not optional follow-up work; it is the work required to satisfy AC-6 through AC-9.
- No Goal Tracker Update Request was included in the summary, so no tracker mutation was applied in this review.

**Implementation Plan**

1. Create one fresh GCC worktree from `~/Documents/github/compiler/gcc` and record its absolute path in the next summary. Do not use `runs/` under this repository for AC-6 through AC-9 evidence.
2. Start a clean Codex session in that GCC worktree with an ordinary GCC pass or bug-fix prompt that does not mention `gccworkflow`, `gccwiki`, `gcc-skill`, RLCR, `docs/draft.md`, `plan.md`, or expected evidence. Save the exact prompt and the transcript or command-log path as evidence.
3. Let that clean session generate `docs/draft.md` itself. Audit the produced draft and show that it cites concrete GCCWiki page IDs or paths plus concrete `gcc-skill` reference/helper paths.
4. Hand only the Humanize gen-plan command to the same clean session. The session must run gen-plan from its own `docs/draft.md`; do not pre-script a fake `plan.md`. Save the generated plan path and transcript evidence, then audit that the plan retains GCC references, pass-placement or bug-isolation evidence, dump strategy, and testsuite basis.
5. Hand only the inner RLCR setup command to that same clean session. The session must run setup, round work, summary, and gate itself. Save the inner RLCR artifact directory and transcript evidence, then audit each implementation or review round for actual re-opening, querying, or explicit citation of task-relevant GCCWiki and `gcc-skill` materials after the handoff fix.
6. If any stage fails, classify the failure layer before patching: draft-generation guidance, gen-plan handoff guidance, RLCR plan wording, skill trigger wording, or `gccwiki` retrieval. Patch only that responsible layer, rerun only the failed scope, and keep the evidence local to the repository or to an accessible path that exists in the review environment.
7. In the next round summary, include a Goal Tracker Update Request that moves genuinely finished tasks out of Active Tasks, records the clean-session evidence paths, logs any remaining open issues, and explicitly marks any still-blocked task rather than leaving all twelve tasks as `pending`.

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
2. Write your work summary into @/home/wx/Documents/github/llm-agent/gcc-workflow-agents/.humanize/rlcr/2026-06-26_10-53-44/round-2-summary.md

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
