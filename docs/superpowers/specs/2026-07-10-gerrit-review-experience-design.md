# Gerrit-Grounded Review Experience Design

**Date:** 2026-07-10
**Status:** Approved concept; pending written-spec review
**Scope:** `hgcc` and `hgcc-plugin` review guidance in GCC Workflow Agents

## Problem

The repository now contains the complete visible Gerrit review corpus and a
first sanitized analysis, but review use is still incomplete:

- the current playbook contains broad guidance rather than traceable experience
  cards that preserve reviewer intent;
- historical threads are queried only when an agent follows a written instruction;
- retrieval is not automatically derived from the current diff;
- Humanize can finish a review without evidence that Gerrit-derived guidance was
  consulted;
- the existing Novelty Evidence rule overemphasizes interface reuse, which was
  only one example of the desired project review behavior.

The real objective is to make a review agent apply the full body of relevant
`hgcc` and `hgcc-plugin` review experience: GCC IR legality, SSA and CFG state,
resource lifetime, tests, performance, target restrictions, build behavior,
diagnostics, style, patch structure, reuse, and context-specific historical
concerns.

Experience distillation quality is the primary constraint. A repeated pattern
is not automatically insightful, and a one-off comment is not automatically
disposable. Every substantive comment must be interpreted for the concern it
protects, the code quality it prefers, and the boundary in which that judgment
transfers. Experience cards must be traceable, applicable, actionable, current,
and empirically less harmful than simply retrieving raw comments.

## Goals

1. Preserve every historical comment thread as searchable source evidence.
2. Extract an explicit reviewer-intent record from every substantive thread,
   including single-occurrence opinions.
3. Consolidate compatible intent records into a structured experience and taste
   base without discarding singleton lessons.
4. Select both applicable experiences and relevant original threads from each
   review diff without loading the entire corpus into the model context.
5. Require the review result to acknowledge the exact context and applicable
   experiences used for that diff.
6. Keep every code and configuration change in `gcc-workflow-agents`; do not
   modify Humanize source.
7. Enable the behavior only in projects that explicitly opt in.
8. Continue to require current-tree evidence for every reported finding.

## Non-Goals

- Fine-tuning a model on Gerrit comments.
- Treating historical comments as infallible or automatically current.
- Creating one Markdown document per comment.
- Passing all 8,236 inline comments to every review.
- Replacing Humanize's state machine or code-review result handling.
- Modifying files in the Humanize repository or canonical Humanize skill.
- Automatically publishing the internal corpus.

## Terminology

### Historical Thread

A historical thread is source evidence reconstructed from Gerrit. It contains
the original root message, replies, file and line provenance, patch set,
resolution state, outcome signal, project, and change number. Historical
threads remain in `review-data/derived/threads.jsonl` and link back to their raw
change bundles.

### Intent Record

An intent record is the semantic disposition of one substantive historical
thread. It states what the reviewer was trying to protect, why the code raised
concern, what quality the reviewer preferred, where the judgment applies, how
strong the feedback was, and how replies or later patch sets affected the
interpretation. Every substantive root receives an intent record or an explicit
`ambiguous_pending_context` disposition.

### Experience Card

An experience card is a reusable review judgment derived from one or more
intent records. It may express a correctness invariant, heuristic, project
taste, code smell, review question, or case lesson. A singleton intent may
create its own experience card when the reviewer's purpose can be stated with a
defensible scope. Recurrence raises confidence and may broaden scope; it is not
an admission gate.

### Review Context

A review context is a bounded, per-diff document containing the experiences
selected for the current change and a small set of relevant original historical
threads.
It is generated at `.humanize/gerrit-review-context.md`, with a machine-readable
companion JSON file.

## Architecture

```text
review-data/raw + review-data/derived/threads.jsonl
                    |
                    v
      context enrichment, intent extraction,
          curation, and validation
                    |
                    v
       review-knowledge/experiences.json
       review-knowledge/intent-ledger.jsonl
       review-knowledge/taste-profile.md
       review-knowledge/topics/*.md
                    |
                    +------------------+
                                       |
git diff + opt-in config --------------+--> build_review_context.py
                                               |
                                               v
                              .humanize/gerrit-review-context.{json,md}
                                               |
                                               v
                                  GCC-local RLCR gate wrapper
                                               |
                                               v
                                   unchanged Humanize stop gate
```

`experiences.json` and `intent-ledger.jsonl` are canonical. Topic Markdown and
the taste profile are generated from them so human-readable documentation cannot
silently diverge from source dispositions.

## Experience Knowledge Model

### Canonical Schema

Each accepted experience has this shape:

```json
{
  "id": "HG-SSA-003",
  "title": "Validate the form of SSA definitions",
  "category": "correctness_legality",
  "kind": "invariant",
  "reviewer_intent": "Prevent a pass from relying on an unproved IR shape.",
  "desired_quality": "Make IR preconditions explicit and safe across valid forms.",
  "statement": "Do not assume an SSA definition is a gassign.",
  "rationale": "Definitions can be PHIs, calls, defaults, or absent.",
  "applicability": {
    "paths": ["gcc/**/*.cc", "hcc1/**/*.cc"],
    "languages": ["c++"],
    "ir": ["gimple", "ssa"],
    "keywords": ["SSA_NAME_DEF_STMT", "gimple_assign", "phi"],
    "change_kinds": ["implementation", "new_pass"]
  },
  "checks": [
    "Identify every possible defining statement kind.",
    "Guard casts and null definitions with current invariants.",
    "Cover PHI, virtual PHI, and default-definition cases as applicable."
  ],
  "counterexamples": [
    "A caller-proven gassign invariant may make an additional runtime test redundant."
  ],
  "generality": "gcc_domain",
  "scope": "GIMPLE SSA transformations across passes and plugins",
  "confidence": "strong",
  "enforcement": "must_check",
  "status": "active",
  "source_threads": [
    {"project": "hgcc", "change_number": 123, "root_id": "..."}
  ],
  "verification": {
    "current_source": ["gcc/tree-ssa.cc"],
    "authoritative_sources": ["gccint-analysis-ssa"],
    "last_verified": "2026-07-10"
  },
  "conflicts": []
}
```

Experience `kind` is one of:

- `invariant`: a correctness or contract property that must hold;
- `heuristic`: a generally useful engineering choice with exceptions;
- `taste`: a project preference about clarity, structure, or maintainability;
- `smell`: a signal that requires investigation rather than an automatic finding;
- `review_question`: a question reviewers repeatedly or meaningfully ask;
- `case_lesson`: a narrow but preserved lesson from a specific situation.

The schema supports these categories at minimum:

- correctness and transformation legality;
- SSA, CFG, memory SSA, and pass-manager state;
- reuse, redundant interfaces, and existing transformations;
- resource ownership and lifetime;
- tests and oracle quality;
- compile-time and generated-code performance;
- target, ISA, mode, LTO, and architecture scope;
- build and configuration behavior;
- diagnostics and dump quality;
- style, naming, comments, and file organization;
- documentation, commit messages, and patch decomposition.

An intent record can remain category-neutral when the category taxonomy is a
poor fit, but it must still preserve the reviewer concern and disposition. No
substantive thread is silently dropped because it did not match a regex.

### Source Context Completeness

Reviewer intent cannot be inferred reliably from comment text alone. The current
corpus has 3,103 substantive inline roots: 2,854 file-level comments, 149 commit
message comments, and 100 patch-set-level comments. File comments reference 815
unique patch-set/file combinations.

Before intent curation, extend the versioned corpus with the review-time context
the reviewer saw:

- fetch the Gerrit diff for every commented patch-set/file combination;
- retain the commented range plus bounded surrounding hunks and base/target
  lines;
- fetch commit-message content for `/COMMIT_MSG` comments;
- retain change subject, patch-set description, and changed-file summary for
  `/PATCHSET_LEVEL` comments;
- link each intent record to the exact context snapshot used for interpretation.

Substantive change-level messages are deduplicated against patch-level roots and
receive the same treatment when they add a distinct review concern. If required
context cannot be fetched, the record stays `ambiguous_pending_context`; the
agent must not invent an intent from keywords.

### Generality Levels

Experience must capture transferable judgment without erasing its boundary.
Cards use four levels:

1. `cross_cutting`: applies across compiler areas, such as proving current-tree
   evidence, testing positive and negative behavior, or tracing ownership.
2. `gcc_domain`: applies within a GCC domain such as GIMPLE SSA, loop passes,
   IPA, target back ends, testsuite, or build configuration.
3. `subsystem`: applies to a narrower component, target, plugin layer, or API
   family.
4. `case_specific`: preserves the lesson and reviewer taste from one patch shape
   without pretending it is universal.

All four levels may be active and selected when their applicability matches.
Single-source cards usually begin with narrower scope and lower confidence, but
they are still part of the experience base. Independent recurrence, successful
application elsewhere, or authoritative evidence may broaden scope and raise
confidence later.

An experience must not be generalized merely by replacing a function name with
a vague noun. Exact APIs stay in triggers and examples; the statement captures
the reviewer's underlying concern, desired quality, and decision boundary.

### Lifecycle

Experience cards and intent records use explicit states:

1. `draft`: intent or applicability still needs validation.
2. `active`: usable at its recorded scope and enforcement strength.
3. `ambiguous_pending_context`: source context is insufficient for a defensible
   interpretation.
4. `conflicted`: material historical guidance disagrees and both positions must
   be shown during review.
5. `retired`: current source, policy, or authoritative evidence invalidated the
   old judgment, while the historical record remains traceable.

### Experience Acceptance Gate

A card becomes active only when all of the following hold:

- every cited thread and context snapshot exists;
- the intent record explains the concern, rationale, desired code quality,
  applicability, and outcome without merely paraphrasing the comment;
- generality and enforcement strength are justified independently of frequency;
- a singleton card has a deliberately narrow boundary unless evidence supports
  broader transfer;
- checks describe concrete review actions, including for taste and heuristics;
- counterexamples or non-applicable cases are recorded;
- contradictory threads were inspected and either reconciled or linked;
- current GCC source or documentation has not invalidated technical claims;
- replay or representative examples do not show unacceptable unsupported
  findings.

Recurrence is evidence about confidence and breadth, not a prerequisite for
capturing experience. Conversely, frequent comments can still encode a weak or
obsolete preference and must not become mandatory by vote count.

### Curation Workflow

`build_review_knowledge.py` validates and renders the experience base. It does
not promote experience automatically.

For every substantive thread, the agent-maintained process is:

1. Read the original root, material replies, resolution outcome, and exact diff
   or patch-level context.
2. Write an intent record: concern protected, rationale, desired quality,
   applicability, strength, ambiguity, and evidence.
3. Compare it with current GCC source, GCCWiki bodies, authoritative sources,
   and conflicting historical threads.
4. Map it to an existing compatible experience, create a singleton experience,
   or mark it ambiguous with a concrete missing-context reason.
5. State the transferable judgment at the narrowest defensible scope, then add
   executable checks and counterexamples.
6. Run schema, provenance, coverage, contradiction, generation, and replay
   checks.

The curation ledger accounts for every substantive source; "unclassified" is
not a final disposition. Generated topic pages organize experience by category
and scope. `taste-profile.md` synthesizes recurring and singleton preferences
into a sourced description of project review taste, including such dimensions
as explicit invariants, reuse, ownership clarity, focused patches, test oracle
quality, and evidence for cost decisions.

Later Gerrit refreshes generate intent deltas. They may create new singleton
experience immediately, refine an existing card, reveal a conflict, or change
confidence; they never silently overwrite prior interpretation.

## Per-Diff Context Generation

### Inputs

`build_review_context.py` receives:

- project root;
- Humanize review base or explicit base commit;
- current `HEAD` and task diff;
- `.gcc-review-gate.json`;
- canonical experience cards and intent ledger;
- normalized historical threads and export manifest.

### Diff Signals

The builder extracts signals rather than pretending to fully parse GCC C++:

- changed paths and file types;
- added, removed, and modified identifiers;
- added declarations and likely function, method, macro, option, hook, pass, and
  parameter candidates;
- GCC domain terms such as GIMPLE, RTL, SSA, CFG, PHI, loop, IPA, LTO, target,
  testsuite, configure, and diagnostics;
- test additions and modified options;
- exact API names referenced by added lines.

Interface candidates are one signal among many. They do not determine the whole
review context.

### Experience Selection

The builder includes:

1. mandatory cross-cutting experiences selected by configuration;
2. experiences whose path, IR, keyword, symbol, change-kind, or taste triggers
   match the diff;
3. subsystem and case-specific experiences whose narrow context matches;
4. adjacent experiences linked through conflicts or related IDs.

Every selection records which trigger matched. This makes over-broad experience
activation diagnosable.

### Historical Retrieval

Original historical threads enter the context through two routes:

1. provenance threads attached to selected experience cards;
2. free retrieval from all substantive threads using changed paths, exact API
   names, GCC domain terms, and selected categories.

Results are deduplicated and diversified across relevant categories. Exact API
matches receive high weight. Accepted and resolved outcomes affect ranking but
do not erase unresolved or contradictory evidence.

The context has configurable per-experience, per-category, and total thread
limits.
When truncated, it records the omitted count and query so a reviewer can inspect
more evidence manually.

### Output

The JSON output contains canonical inputs, selections, provenance, and a
content ID. The Markdown output presents:

- review base, `HEAD`, diff hash, and corpus version;
- changed areas and detected GCC domains;
- applicable experience cards, reviewer intents, and concrete checks;
- the relevant project-taste dimensions for this diff;
- relevant original root messages, material replies, outcomes, and Gerrit URLs;
- conflicts and retrieval-only cautions;
- required review-result acknowledgement.

The context ID is a SHA-256 digest over the base commit, `HEAD`, diff, corpus
manifest digest, experience-base digest, intent-ledger digest, and canonical
selected context. Any relevant change creates a new ID.

## Project-Local Enforcement

### Explicit Opt-In

A project enables the feature by adding `.gcc-review-gate.json`. The config
selects the corpus/experience discovery mode, mandatory experiences, retrieval
limits, and whether missing corpus evidence is blocking.

The standard GCC workflow installation copies both `AGENTS.md` and the opt-in
configuration into a GCC worktree. Projects without the file are unaffected.

### Repository-Owned Wrapper

`gcc-rlcr-stop-gate.sh` lives under `gcc-skill` helpers so an installed
`gcc-skill` can invoke it from any GCC checkout. It:

1. validates project opt-in;
2. resolves the workflow repository and corpus;
3. builds or refreshes the per-diff context;
4. resolves the real Codex executable;
5. prepends the repository-owned Codex shim to `PATH`;
6. calls the existing Humanize `rlcr-stop-gate.sh` unchanged.

### Codex Review Shim

The shim passes non-review Codex commands through unchanged. For `codex review`
it captures the real output, preserves the real exit status, and validates a
footer such as:

```text
GERRIT_REVIEW_CONTEXT: <context-id>
GERRIT_EXPERIENCES_CHECKED: HG-SSA-003, HG-CFG-006, HG-TEST-004
```

The context file is the only place containing the current ID and selected
experience set. A missing or stale ID, or omitted selected experience, causes
the shim to append a normal `[P1]` finding. Humanize then follows its existing
issue path instead of entering finalize. Humanize source and state files are not
modified by this project.

This proves that the reviewer accessed the current context and acknowledged the
selected experience set. It cannot prove perfect semantic understanding.
Finding quality is measured separately through replay and unsupported-finding
review.

### Residual Bypass Boundary

Hard enforcement applies when the GCC workflow invokes the repository-owned
gate wrapper. A user who intentionally invokes Humanize's global gate or native
hook directly bypasses project-local enforcement. Eliminating that bypass would
require a Humanize extension, which is explicitly outside scope.

`AGENTS.md`, `gcc-skill`, setup documentation, and workflow trace tests therefore
make the GCC wrapper the only supported RLCR gate command for opted-in projects.

## Reviewer Contract

The review agent must:

1. read the entire generated context before reporting findings;
2. apply every selected active experience at its recorded scope and strength;
3. use original threads as concrete historical evidence, not automatic verdicts;
4. inspect current callers, invariants, source, tests, and documentation;
5. report only current file/line findings with concrete failure modes;
6. acknowledge the exact context ID and all selected experience IDs;
7. identify conflicting or obsolete historical guidance rather than silently
   choosing one side.

Ordinary review output remains findings-first. The acknowledgement footer is an
audit record, not a substitute for technical findings.

## Quality Evaluation

### Experience-Base Quality

Measure:

- provenance integrity: every source reference resolves to a substantive thread;
- intent fidelity: sampled intent records agree with the original comment,
  replies, and review-time code context;
- disposition coverage: every substantive thread has an experience mapping or a
  concrete ambiguity record;
- actionability: every active experience has applicability and executable checks;
- specificity: triggers do not activate on unrelated historical replay changes;
- generality: broad cards transfer beyond their source patch without becoming
  vague checklist items, while singleton cards preserve narrow lessons;
- confidence calibration: recurrence and source diversity raise confidence but
  do not erase valuable single-source taste;
- contradiction coverage: linked conflicting threads are reviewed;
- staleness: current source/doc verification has a recorded date;
- source-context coverage: intent extraction uses the exact commented patch-set
  context or explicitly records why that context is unavailable.

Coverage is descriptive, not a target that rewards bad promotion.

### Historical Replay

Use the chronological, change-level split already generated in
`review-data/derived/replay.jsonl`. Compare:

1. the current generic playbook;
2. structured experiences only;
3. original-thread retrieval only;
4. the approved hybrid experiences plus original threads.

Report category-level recall, current-tree-supported precision, unsupported
findings per change, actionable findings per change, and context size. Keep
style findings separate from behavioral findings.

Because the initial experience set is curated from the full corpus, it cannot
claim an unbiased score on the existing holdout. For defensible evaluation,
rebuild experiences from the chronological training portion or freeze the
system and evaluate future changes. The existing replay still validates harness
behavior and exposes obvious retrieval or applicability errors.

### Experience Acceptance

Do not set arbitrary numeric thresholds before measuring the baseline. An
experience that increases recall but creates unsupported findings remains
mis-scoped or mis-weighted. Acceptance decisions retain their replay evidence
and qualitative adjudication. A valuable taste card may remain advisory even
when it should not generate a blocking finding.

## Error Handling

- Missing or invalid opt-in config blocks the GCC wrapper before Humanize runs.
- Missing corpus, experience base, intent ledger, review-time source context,
  base commit, or Git diff blocks when configured as required and produces an
  actionable diagnostic.
- An empty retrieval result still produces a valid context with applicable
  project experience and an explicit "no matching historical thread" record.
- Context generation is atomic; a partial context is never accepted.
- A diff, corpus, experience-base, or intent-ledger change invalidates the
  previous context ID.
- A real Codex failure preserves its exit code and remains a Humanize review
  failure rather than being disguised as a context issue.
- A missing acknowledgement becomes a `[P1]` review finding before Humanize can
  finalize.
- No wrapper writes Humanize state files directly.

## Testing Strategy

### Experience Tests

- schema validation and unique IDs;
- source-thread provenance resolution;
- one intent disposition for every substantive source thread;
- singleton intent and taste-card preservation;
- lifecycle, scope, enforcement, and confidence validation;
- generated topic Markdown matches canonical JSON;
- conflict and retirement references resolve;
- representative positive and negative applicability fixtures;
- cross-change generalization fixtures for broad active experiences;
- review-time context fixtures for file, commit-message, and patch-level comments.

### Context Tests

- synthetic Git repositories for changed paths and domain signals;
- exact API and category retrieval from fixture threads;
- selected-experience trigger explanations;
- deterministic context output;
- context ID changes with base, diff, corpus, intent, or experience changes;
- retrieval caps, diversity, conflicts, and empty-result behavior;
- no credentials or reviewer identities in generated audit metadata.

### Gate Tests

- fake Codex executable for non-review passthrough;
- valid context footer preserves real review output and exit status;
- missing, stale, or incomplete footer appends a `[P1]` finding;
- failed context generation never calls Humanize;
- fake Humanize gate proves the shim is active through `PATH`;
- direct Humanize files remain unchanged.

### Workflow Tests

- `AGENTS.md` and `gcc-skill` require the GCC wrapper for opted-in projects;
- setup documentation copies the opt-in file;
- trace validation rejects a GCC RLCR review that calls only the global gate;
- full repository tests, GCCWiki validation, corpus validation, and shell/Python
  syntax checks pass;
- shared-skill bootstrap is rerun because `gcc-skill` changes, while the
  canonical Humanize skill remains untouched.

## Rollout

1. Fetch and validate review-time source context for every substantive comment.
2. Define and validate the intent and experience schemas.
3. Produce an intent disposition for every substantive thread.
4. Curate singleton and consolidated experiences, then generate topic and taste
   documentation.
5. Build per-diff experience selection and original-thread retrieval.
6. Add the project-local wrapper and Codex shim.
7. Wire GCC workflow instructions and opt-in installation.
8. Run synthetic gate tests and historical replay comparisons.
9. Enable the gate for `gcc-workflow-agents`, then for selected GCC worktrees.

## Acceptance Criteria

- The complete historical corpus remains searchable and source-of-record.
- Every substantive review thread has a source-grounded intent record or an
  explicit missing-context disposition.
- Single-occurrence reviewer intent is preserved as experience and taste rather
  than discarded for lack of recurrence.
- Every active experience passes schema, provenance, applicability,
  contradiction, counterexample, scope, and current-validity checks.
- The generated context contains selected experiences, project taste, and
  original historical threads relevant to the current diff.
- Interface reuse is one category, not the controlling review model.
- An opted-in GCC review using the supported wrapper cannot finalize when the
  current context ID or selected experience acknowledgements are missing.
- Humanize source and canonical Humanize skill have no changes.
- Findings remain grounded in current file/line evidence.
- Replay reports both recall and unsupported-finding behavior by category.
- All implementation and configuration files live in `gcc-workflow-agents`.
