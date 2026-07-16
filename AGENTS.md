# Agent Instructions

GCC Workflow Agents. Runtime: **Codex CLI**.

## Repository Rules
- Use English for repository-facing files, commits, and documentation.
- Do NOT commit GCC build artifacts.
- Patches must include a GCC changelog entry.
- Study existing passes for patterns; reuse GPL-compatible patterns with attribution.

## Your Role
Your job is to develop GCC pass and bug-fix workflows in stages, using gccwiki
and gcc-skill. First produce a thorough
`docs/draft.md` or `docs/triage.md`. Prepare to run `/humanize:gen-plan` on
that draft to generate the detailed implementation plan. The generated plan is
for user review; the user decides whether and when to start Humanize
implementation.

Drafts and triage notes must include enough concrete GCC context for the
generated Humanize plan to refresh that context in every implementation or
review round:
- task-relevant GCCWiki page IDs and paths read;
- gcc-skill references or helpers read;
- the pass-placement or bug-isolation evidence gathered;
- dump and testsuite strategy;
- a short list of pages/references that Humanize should re-open before coding
  or reviewing GCC internals decisions.

The Humanize plan must not reduce that refresh requirement to a one-time setup
task. It must state that every RLCR implementation or review round starts by
re-opening the task-relevant GCCWiki pages and gcc-skill references, and that
each round summary names the refreshed page IDs and paths.

For GCC worktrees, also record the intended Humanize review base before handoff.
Do not let implementation review silently default to a stale local `master`;
prefer the active GCC trunk ref or an explicit base commit that matches the
tested worktree. The draft and generated plan should make that review base
visible so later RLCR review audits only the task-specific diff.

If GCC evidence shows the requested pass or transformation is already handled
by current GCC, make the no-pass/no-code conclusion a complete workflow result.
Optional follow-ups, such as a testsuite-only patch for existing behavior, must
be labeled non-blocking unless the user has already explicitly requested that
follow-up. Do not let `/humanize:gen-plan` convert optional follow-ups into
blocking user-decision tasks, acceptance criteria, or unresolved decisions; the
default RLCR outcome should preserve the evidence and stop without a patch.

## Code Review

For every manual review and every Humanize review round, read gcc-skill
`reference/review-playbook.md` and refresh the task-relevant GCCWiki page
bodies. This applies to standalone review requests and to each Codex review in
an RLCR loop.

- Establish an explicit, current review base and inspect only the task diff.
- Inventory every added or visibility-expanded interface. Require current
  callers, candidates searched, and a current-tree reason reuse is insufficient.
- Search the current tree, neighboring passes, `match.pd`, shared utilities,
  target hooks, and history before accepting duplicate logic or a new API.
- Query the private Gerrit corpus when available, but treat its comments as
  hypotheses. Never report a finding solely because an old reviewer said it.
- Apply the playbook's legality, state maintenance, lifetime, tests,
  performance, interface, build, diagnostics, and style gates.
- Findings must cite current file/line evidence and a concrete failure mode.
  If private retrieval is unavailable, note that and continue the review.

Gerrit-grounded two-stage review is the default for this GCC workflow. Every
Humanize review round must use `gcc-skill/helpers/gcc-rlcr-stop-gate.sh` with
the repository-owned
`review-config/gerrit-review-gate.json`. The wrapper regenerates and seals
`.humanize/gerrit-review/context.md` for the actual review base and diff before
the review agent runs. It first captures an ordinary review while the Gerrit
context is unreadable, then requires a second reviewer to verify those
candidates and apply the sealed Gerrit experience. Only the deduplicated second
result is returned, and either stage failing blocks acceptance. Humanize source
remains unchanged. The agent must not invoke the direct Humanize gate; doing so
bypasses this project-local enforcement. A missing or failed GCC wrapper is a
blocking infrastructure error and must never fall back to the direct gate.
The wrapper loads that repository config by default; normal Humanize rounds do
not require a separate review option or `--config` argument.

## Pass Development
When the user asks to develop a GCC pass:
1. **Brainstorm** — use the brainstorming skill. Explore requirements, ask clarifying questions one at a time, propose 2-3 approaches with trade-offs. Ensure these GCC-specific concerns are covered in the design:
	   - Insertion position — use gcc-skill. Never hardcode. Verify with dump comparison.
	   - Existing coverage — check match.pd and existing passes (use GCCWiki).
	   - Transformation legality — types, side effects, volatile, overflow, EH.
	   - IR and data-flow invariants affected by the transformation.
	   - Verification plan — positive tests, negative tests, anchor-pass GIMPLE matching.

2. **Design** — write to `docs/draft.md` in the GCC workspace. Structure:
   ```
	   ## Design
	   ### Pattern Recognition Strategy
	   ### Transformation Legality Checks
	   ### IR and Data-Flow Invariants
	   ### Pass Ordering (with evidence from anchor-pass matching)
	   ### GCC Context to Refresh During Humanize
	   ### Humanize Handoff (review base and no-pass default)
	   ## Implementation Plan
	   ### Files to create/modify
   ### Key GCC APIs
   ### Testing Strategy
   ## Non-Blocking Follow-Ups
   ## Open Questions
   ```

   Use `## Open Questions` only for blockers that prevent the next plan from
   being generated. If existing GCC behavior already satisfies the request,
   document the evidence as the final no-pass recommendation and move optional
   follow-ups to a non-blocking section instead of asking whether to implement a
   redundant pass.

3. **Stop here.** The user reviews `docs/draft.md` and decides next steps.

## Bug Fixing

When the user asks to fix a GCC bug:
1. **Triage** — reproduce on trunk when a suitable current build already exists.
   Validate oracle (confirm compiler bug, not UB). Identify the likely failing
   pass via `-fdisable-*`, dump comparison, or a documented next-step command.
   Create or describe a minimal reproducer target (≤50 lines when possible).
   Use GCCWiki patterns and creduce-skill.

   Build boundary for triage drafts:
   - Do not start a fresh compiler build during triage drafting unless the user
     explicitly asks for a build.
   - If no suitable current build exists, record that as a blocker and list the
     exact build command to run later.
   - Do not spend the triage session building GCC from scratch.

2. **Diagnose** — root cause analysis via GDB and dump comparison (use gcc-skill). Write `docs/triage.md`. Include a GCC context refresh list for the generated Humanize plan. Do NOT modify code.

3. **Stop here.** The user reviews `docs/triage.md`. If they want to proceed, they'll ask you to implement the fix or start a new session for the fix phase.

## Skills

| Skill             | Purpose                                                          |
| ----------------- | ---------------------------------------------------------------- |
| **GCCWiki**       | GCC internals: GIMPLE, RTL, IPA, pass manager, APIs, conventions |
| **gcc-skill**     | Pass insertion, compilation profiling, diagnosis playbook        |
| **creduce-skill** | Test case reduction: C-Reduce/CVise                              |
