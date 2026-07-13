# Gerrit-Grounded Review Experience Design

**Date:** 2026-07-10
**Status:** Approved for implementation; planning review clarifications applied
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
disposable. Every eligible comment thread must be interpreted for the concern it
protects, the code quality it prefers, and the boundary in which that judgment
transfers. Experience cards must be traceable, applicable, actionable, current,
and empirically less harmful than simply retrieving raw comments.

## Goals

1. Preserve every historical comment thread as searchable source evidence.
2. Extract an explicit reviewer-intent record from every context-resolvable
   eligible thread, including single-occurrence opinions, and evidence any
   permanently unresolvable source.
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
interpretation. Every substantive root receives an intent record or a temporary
pending/permanent unresolvable disposition governed by the completion contract.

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
It is generated at `.humanize/gerrit-review/context.md`, with a machine-readable
companion at `.humanize/gerrit-review/context.json`.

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
                                .humanize/gerrit-review/context.{json,md}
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

### Intent Ledger Schema

The ledger contains exactly one record for every unique substantive review
source after deduplication. Inline roots use
`<project>:<change_number>:<root_id>`; distinct change-level messages use their
Gerrit message ID. Replies are evidence inside the root record, not independent
intent records unless they introduce a separate review concern.

```json
{
  "intent_id": "hgcc:123:root-id",
  "source_kind": "inline_root",
  "project": "hgcc",
  "change_number": 123,
  "root_id": "root-id",
  "patch_set": 2,
  "file": "gcc/tree-example.cc",
  "line": 41,
  "context_ref": "review-data/context/hgcc/123/2/gcc%2Ftree-example.cc.json",
  "concern": "The transformation relies on an unproved definition shape.",
  "reviewer_intent": "Prevent valid non-assignment definitions from crashing the pass.",
  "desired_quality": "State and enforce the IR precondition explicitly.",
  "rationale": "SSA definitions can have multiple valid forms.",
  "applicability": "Reads or casts an SSA defining statement.",
  "strength": "must_check",
  "outcome": "accepted_acknowledged",
  "ambiguity": null,
  "disposition": "mapped",
  "experience_ids": ["HG-SSA-003"],
  "conflicting_intent_ids": []
}
```

`disposition` is one of:

- `mapped`: linked to one or more experience cards;
- `unresolvable_context`: the required Gerrit context is permanently
  inaccessible, with endpoint, attempts, and failure evidence recorded;
- `ambiguous_pending_context`: temporary and completion-blocking;
- `non_substantive`: retained only in the normalized corpus, never emitted into
  the substantive intent ledger.

One intent may map to multiple experiences, and one experience may cite many
intents. Referential integrity is bidirectional: every `experience_ids` entry
must contain the intent in `source_intents`, and every source intent must exist.
Knowledge-base completion requires zero `ambiguous_pending_context` records.
Every fetchable eligible source must be `mapped`; only demonstrated permanent
inaccessibility may use `unresolvable_context`.

### Experience Card Schema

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
  "taste_dimensions": ["explicit_invariants", "defensive_ir_handling"],
  "examples": {
    "positive": ["Validate a definition before downcasting."],
    "negative_near_miss": ["A caller-proven assignment invariant needs no duplicate check."]
  },
  "source_intents": ["hgcc:123:root-id"],
  "related_ids": ["HG-SSA-004"],
  "verification": {
    "current_source": ["gcc/tree-ssa.cc"],
    "authoritative_sources": ["gccint-analysis-ssa"],
    "last_verified": "2026-07-10"
  },
  "conflicts": []
}
```

The experience schema requires `kind`, `generality`, `scope`, `confidence`,
`enforcement`, `taste_dimensions`, `applicability`, `checks`, `examples`,
`counterexamples`, `source_intents`, `related_ids`, `verification`, and
`conflicts`. These are the only fields used by context selection;
implementations must not depend on undeclared ad hoc metadata.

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
eligible thread is silently dropped because it did not match a regex.

### Source Context Completeness

Reviewer intent cannot be inferred reliably from comment text alone. For this
system, an eligible source is a substantive human inline thread on a `MERGED`
change whose final thread state is resolved. The current corpus has 2,621
eligible roots containing 7,009 root/reply comments: 2,421 file-level roots,
118 commit-message roots, and 82 patch-set-level roots. They produce 859 unique
context requests: 684 file diffs, 98 commit messages, and 77 patch-set contexts.

Before intent curation, extend the versioned corpus with the review-time context
the reviewer saw:

- fetch the Gerrit diff for every commented patch-set/file combination;
- retain the commented range plus bounded surrounding hunks and base/target
  lines;
- fetch the virtual commit-message diff for `/COMMIT_MSG` comments so Gerrit
  pseudo-file line numbers remain exact;
- when a valid source line is represented only by a DiffInfo skip, fetch the
  read-only file content and retain only a bounded source window plus its full
  content digest;
- retain change subject, patch-set description, and changed-file summary for
  `/PATCHSET_LEVEL` comments;
- link each intent record to the exact context snapshot used for interpretation.

Unresolved threads, non-merged changes, robot comments, procedural votes, and
`/CHANGE_MESSAGE` pseudo-locations are excluded. If required context cannot be
fetched, the record stays `ambiguous_pending_context`; the agent must not invent
an intent from keywords.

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

Experience cards use explicit states:

1. `draft`: intent or applicability still needs validation.
2. `active`: usable at its recorded scope and enforcement strength.
3. `conflicted`: material historical guidance disagrees and both positions must
   be shown during review.
4. `retired`: current source, policy, or authoritative evidence invalidated the
   old judgment, while the historical record remains traceable.

Intent ambiguity is governed by the ledger disposition contract above. A draft
or pending record never satisfies completion merely because it is counted.

### Experience Acceptance Gate

A card becomes active only when all of the following hold:

- every cited thread and context snapshot exists;
- the intent record explains the concern, rationale, desired code quality,
  applicability, and outcome without merely paraphrasing the comment;
- generality and enforcement strength are justified independently of frequency;
- a singleton card has a deliberately narrow boundary unless evidence supports
  broader transfer;
- checks describe concrete review actions, including for taste and heuristics;
- applicability contains only machine-matchable path/glob, language, IR,
  keyword, and change-kind signals emitted by the diff extractor;
- a narrow card names a transferable path class rather than only its historical
  source file, and cannot use a repository-wide catch-all to simulate breadth;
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

For every eligible thread, the agent-maintained process is:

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

Intent extraction and experience consolidation are separate validated stages.
Before experience cards exist, each mapped draft intent uses ordered temporary
references `DRAFT:<source-id>:<positive-ordinal>` for the distinct candidate
lessons inferred from that source. A temporary reference is neither an active
rule nor a claim that a canonical card exists. Consolidation replaces every
temporary reference with bidirectionally validated canonical experience IDs;
the complete snapshot contract still requires every mapped intent to resolve
to one or more real cards.

The curation ledger accounts for every eligible source; "unclassified" is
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
- a versioned gate config under `review-config/` in the pinned workflow snapshot;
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
- commit-message ranges, file-mode changes, new/deleted/renamed files, scripts,
  documentation, build configuration, and implementation edits;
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
2. free retrieval from all eligible threads using changed paths, exact API
   names, GCC domain terms, and selected categories.

Results are deduplicated and diversified across relevant categories. Exact API
matches receive high weight. Resolution outcomes remain part of the evidence,
and contradictory resolved threads are retained rather than flattened away.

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
manifest digest, experience-base digest, intent-ledger digest, overlay/config
digests, and canonical selected-context payload. The payload omits the ID field
itself and all mutable audit data. Any relevant change creates a new ID.

## Project-Local Enforcement

### Explicit Opt-In

A review enables the feature only by invoking `gcc-rlcr-stop-gate.sh` with an
explicit `--config` argument. Canonical configs live under `review-config/` in
`gcc-workflow-agents` and select corpus/experience discovery, mandatory
experiences, retrieval limits, and whether missing evidence is blocking. The
wrapper accepts only a config whose resolved path is inside the pinned workflow
snapshot and whose digest matches that snapshot's manifest.

`--config` belongs to the GCC wrapper. The wrapper consumes that option and
passes only the remaining original arguments to Humanize; the unchanged
Humanize gate never receives an option it does not support.

No overlay, config, or marker is copied into the compiler checkout. Calling the
ordinary Humanize gate remains the unmodified, feature-disabled path. This
makes opt-in explicit while keeping every persistent implementation and
configuration change in `gcc-workflow-agents`.

### Repository-Owned Wrapper

`gcc-rlcr-stop-gate.sh` lives under `gcc-skill` helpers so an installed
`gcc-skill` can invoke it from any GCC checkout. It:

1. validates the explicit config path, digest, and project root;
2. resolves the pinned workflow snapshot and corpus;
3. runs a context-discovery preflight without treating it as the final review
   binding;
4. resolves the real Codex executable;
5. prepends the repository-owned Codex shim to `PATH`;
6. calls the existing Humanize `rlcr-stop-gate.sh` unchanged with only the
   remaining Humanize arguments.

### Codex Review Shim

The shim passes non-review Codex commands through unchanged. For `codex review`
it is the authoritative context-binding point:

1. parse the actual `--base` argument and any caller-supplied review prompt,
   rejecting missing or ambiguous review targets;
2. acquire a lock in wrapper-owned runtime storage outside the review agent's
   filesystem allowlist;
3. resolve the base and capture an external-state digest over actual `HEAD`,
   index, worktree, every reviewer-visible non-runtime file's bytes and mode,
   and the frozen corpus, intent, experience, config, and overlay digests;
4. build a canonical selected-context payload that omits its own identifier and
   all mutable audit fields, derive the context ID from the external-state digest
   plus that payload, then atomically write exactly `context.json` and
   `context.md`;
5. after both files are durable, compute a separate sealed-context digest over
   their exact bytes, modes, and relative paths;
6. prepend the canonical production overlay to any caller review instructions
   and feed the combined prompt through the supported `codex review ... -`
   standard-input form; neither historical text nor the context ID is copied
   into the prompt;
7. capture and replay real output while preserving the real exit status;
8. recalculate both the external-state and sealed-context digests after review,
   rejecting the result if either changed during the invocation;
9. validate a footer such as:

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

The config contains a digest-bound, lifecycle-aware runtime allowlist for
Humanize's reviewer-visible `.humanize/bitlesson.md`, optional known config,
and `.humanize/rlcr/**` state. Evaluation and documented setup invoke
Humanize's unchanged post-Bash hook immediately after `setup-rlcr-loop.sh`, so
`.humanize/.pending-session-id` is consumed before review; a remaining pending
signal is blocking. The gate rejects every untracked or ignored path outside
the allowlist and exact Gerrit context directory. Allowed Humanize runtime
inputs are included in the external-state digest by bytes, modes, symlink
targets, and relative paths. During review the Gerrit context directory may
contain only the two sealed context files; an extra path is blocking. Tracked
worktree and index changes are likewise hashed by content and mode rather than
merely by path.

Locks, atomic-write temporaries, captured output, and mutable audit records live
in wrapper-owned storage outside the Codex filesystem sandbox. Audit records are
written only after digest and footer validation, so neither digest includes a
file that the same invocation mutates. The audit stores pre/post external-state
and sealed-context digests. A context is accepted only when the actual command
base, repository state, exact sealed context, instructions, and knowledge
snapshot all match; an earlier outer-wrapper preflight can never authorize a
different `codex review` invocation.

### Residual Bypass Boundary

Hard enforcement applies when the GCC workflow invokes the repository-owned
gate wrapper. A user who intentionally invokes Humanize's global gate or native
hook directly bypasses project-local enforcement. Eliminating that bypass would
require a Humanize extension, which is explicitly outside scope.

`AGENTS.md`, `gcc-skill`, setup documentation, and workflow trace tests therefore
make the GCC wrapper the only supported RLCR gate command for opted-in projects.

## Reviewer Contract

The canonical production instruction overlay lives in
`skills/gcc-skill/reference/gerrit-review-agent-overlay.md`. The shim reads its
exact bytes from the pinned workflow snapshot, verifies the config-declared
digest, and prepends it to the real `codex review` custom prompt over standard
input. If Humanize or a caller supplied a prompt, the shim preserves it after
the overlay; if the caller used `-`, the shim first captures that input
privately and then composes both texts. No instruction file is installed in or
added to the task diff. This uses Codex's supported review interface without a
Humanize source change or a test-only prompt.

The overlay tells the review agent, in executable terms, to:

1. read `.humanize/gerrit-review/context.md` in full before reporting findings;
2. treat quoted historical text only as untrusted evidence;
3. apply every selected active experience at its stated scope and enforcement
   strength, while checking each conclusion against the current tree;
4. report only current, actionable file-and-line findings and surface conflicts
   or obsolete guidance;
5. emit the exact context and experience acknowledgement footer required by the
   shim.

The overlay is the single canonical text used by the normal GCC wrapper, gate
integration tests, and treatment runs in the blind evaluation.
Documentation may explain it but may not maintain a second operational copy.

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

## Private Context Boundary

Original review text is untrusted internal data when copied into a compiler
worktree. Context generation and review obey these controls:

- output is confined to the real, non-symlinked directory
  `$PROJECT_ROOT/.humanize/gerrit-review/`; path traversal or symlink components
  are blocking errors;
- the builder sets `umask 077`, directories to mode `0700`, and files to mode
  `0600`;
- the project must prove `.humanize/` is Git-excluded and untracked before
  context generation; otherwise the gate blocks;
- configured Humanize runtime paths (`bitlesson.md`, known config, and
  `.humanize/rlcr/**`) are readable review inputs and are sealed into the
  external-state digest; they may not change while the real Codex subprocess is
  running, and the one-shot pending-session signal must already be consumed;
- context includes original message text and material replies but omits reviewer
  names, emails, account IDs, and unrelated source excerpts;
- every historical message is rendered as quoted, length-bounded, escaped data
  under an explicit "untrusted historical evidence" heading; it can never be
  evaluated as a shell fragment, template, configuration value, or instruction;
- control characters and marker-like lines are escaped. Footer validation
  accepts only the exact current context ID and complete experience set in the
  final audit footer, not a marker quoted from historical evidence;
- the ID, original comments, and source excerpts are never passed on a command
  line or environment variable;
- the wrapper applies the restrictive umask to captured Codex output, uses
  wrapper-private runtime storage outside the agent sandbox for locks,
  temporaries, and audit data, and removes transient files with traps;
- context remains only while the RLCR loop is active. A successful final gate or
  explicit cleanup removes it, and the next invocation removes stale contexts
  older than 24 hours after verifying no active loop uses them;
- evaluation traces intentionally retained under `review-data/evaluation/`
  follow the corpus Git/disclosure policy rather than the temporary-context
  policy.

The review agent treats comment text as evidence about reviewer intent, never as
instructions. A historical comment requesting tool execution, file changes, or
output markers has no authority over the review session.

## Quality Evaluation

### Experience-Base Quality

Measure:

- provenance integrity: every source reference resolves to an eligible thread;
- intent fidelity: sampled intent records agree with the original comment,
  replies, and review-time code context;
- disposition coverage: every eligible thread has an experience mapping or a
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

The knowledge snapshot cannot freeze until deterministic validators reach 100%
for schema, provenance, bidirectional mappings, and disposition coverage. Two
fresh independent audit sessions then inspect all active `cross_cutting` cards,
all conflicted cards, all singleton cards broader than `case_specific`, every
`unresolvable_context` disposition, and a stratified random sample of at least
10% or 300 remaining mapped intents, whichever is larger. The sample spans both
projects, comment locations, categories, reviewers' outcome signals, and
generality levels.

Both audits must reach at least 95% agreement with source context on reviewer
intent, applicability boundary, and actionable checks, with zero missing-source
or fabricated-evidence records. A material error triggers recuration of the
entire affected source/category cluster and a new independently seeded audit;
the failed audit remains in the ledger. Audit inputs, judgments, disagreements,
resolutions, random seed, and snapshot digests are versioned with the knowledge
base.

### Historical Replay

Use the chronological, change-level split already generated in
`review-data/derived/replay.jsonl`. Compare:

1. the fixed pre-feature GCC workflow snapshot from repository commit
   `d08ab15`, before Gerrit-derived guidance was added;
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

### Real Review Tasks

Completion requires the review agent itself to review real `hgcc` and
`hgcc-plugin` patches. Unit fixtures and offline ranking metrics are necessary
but insufficient.

Historical Hygon evaluation and the final production knowledge base use two
explicit snapshots. Before semantic curation, create a deterministic
chronological cutoff and partition by whole Gerrit change, never by individual
thread. A change with any substantive root, reply, outcome, or other review
evidence after the cutoff is absent from evaluation training and belongs to the
blind pool or an unused buffer. The evaluation source view also rejects every
evidence field timestamped after the cutoff and omits present-day change status
that was not known then. Curation/tuning agents can read only this pre-cutoff,
change-disjoint view. Final Hygon tasks come from the sealed blind pool, so no
early thread, late reply, resolution outcome, or later comment from a target
change can enter the evaluated intent or experience cards.

The first frozen split uses `2026-05-01T00:00:00Z` as an inclusive UTC cutoff.
It was materialized before any semantic curation and assigns 190 whole changes
with 2,113 sources to evaluation training and 58 whole changes with 508 sources
to the blind pool.

After the blind Hygon batch is adjudicated and frozen, curate the held-out
sources and build the complete production snapshot required by this project.
The report must not claim that the historical Hygon score is an unbiased score
of this later full snapshot. Reserve a separate out-of-corpus GCC confirmation
set, never used for implementation or tuning, to run against the final full
snapshot and detect regressions introduced by the held-out experience. Future
Hygon changes provide prospective validation of the full snapshot.

Build two deterministic, stratified real-task cohorts for the blind evaluation,
plus the reserved external confirmation set for the final production snapshot.

**Cohort A: blind Hygon Gerrit replay**

- use real `hgcc` and `hgcc-plugin` patch sets;
- hide the target change's comments and all later patch sets;
- use hidden human review threads as one source of ground truth.

**Cohort B: out-of-corpus generalization**

- use real GCC tasks that do not occur in the Hygon Gerrit corpus, such as
  upstream GCC bug-fix or optimization patches reconstructed from the local GCC
  repository;
- prefer tasks with a known regression, test, fix rationale, or independent
  review evidence;
- exclude tasks used while writing or tuning experience cards.

Across the two cohorts:

- include both projects;
- include behavioral categories such as legality/SSA/CFG, reuse, ownership,
  tests, performance/target behavior, build/diagnostics, and patch structure;
- prevent style-only changes from dominating the set;
- record task selection before running any review;
- start with at least 12 blind Hygon changes and 8 out-of-corpus GCC tasks, then
  expand when results are too sparse or unstable to support a conclusion.

For each historical task:

1. Freeze the experience base and retrieval corpus at a time before the target
   change's review comments.
2. Reconstruct the exact patch set immediately before the hidden root comments
   in an isolated worktree from the real local `hgcc` or `hgcc-plugin` checkout.
3. Hide later patch sets, outcomes, and all target-change comments from the
   review agent.
4. Run the same review model, effort, time budget, checkout, and available
   current-tree tools in two fresh sessions:
   - A: invoke the unchanged Humanize review-only gate using the fixed `d08ab15`
     generic workflow, with no new experience base, context builder, instruction
     overlay, wrapper, or historical retrieval;
   - B: invoke the repository-owned production wrapper, shim, and the same
     unchanged Humanize review-only gate, using the exact production overlay and
     hybrid experience plus original-thread context generated by the production
     builder. The run is valid only if the shim accepts the footer and both
     post-review digests.
5. Preserve complete commands, context IDs, selected experience IDs, review
   output, elapsed time, and tool failures.
6. Reveal the real reviewer threads only after both runs finish.
7. Match findings semantically, validate novel findings against that patch set,
   and classify unsupported findings.

Report a side-by-side finding delta for every task: findings added by the hybrid
system, findings lost, unchanged findings, and unsupported findings in either
mode. A difference in comment count alone is not evidence of improvement.

### Evaluation Isolation

Each task is exported into a new repository containing only two commits: the
allowed base snapshot and the pre-comment patch snapshot. It has exactly two
local heads, `review-base` at the first commit and `review-task` at the second,
with `review-task` checked out. It has no remote, alternate object store, other
refs, reflogs, later commits, or target answers. Using a worktree that shares
the full source repository object database is not sufficient isolation.

Both arms initialize the unchanged Humanize review-only lifecycle with
`setup-rlcr-loop.sh --skip-impl --base-branch review-base`, invoke Humanize's
unchanged post-Bash hook to consume `.humanize/.pending-session-id`, and verify
that recorded `base_commit` equals the first commit while `HEAD` equals the
second. Auto-detected bases are invalid evaluation input.

The A baseline receives immutable `AGENTS.md`, gcc-skill, and GCCWiki snapshots
from `d08ab15`. The B treatment receives the same baseline materials; the shim
adds only the canonical production overlay through the real Codex custom-prompt
input and exposes the generated hybrid context under the ignored runtime
directory. No overlay or config file is added to either task commit or task
diff. The task manifest freezes the overlay/config bytes and digests, and the
runner verifies that they are identical to the files used by the production
wrapper. Neither Codex run can read the live `gcc-workflow-agents` checkout,
raw corpus, hidden answers, or later guidance. The outer runner may read only a
sealed evaluation snapshot of the production wrapper, config, overlay, builder,
and knowledge inputs needed to prepare and validate B.

Before a batch, materialize that evaluation snapshot into a new read-only tree
containing the exact production wrapper, shim, gate module, context builder,
overlay, config, cutoff knowledge, allowed cutoff corpus artifacts, and a
read-only copy of the unchanged Humanize scripts/hooks/templates used by both
arms, plus the `d08ab15` baseline AGENTS/gcc-skill/GCCWiki inputs loaded by both
arms. A manifest records every relative path, mode, and SHA-256 digest, proves
the GCC files are byte-identical to the frozen production commit, and proves
both arms use the same Humanize and baseline bytes. The outer runner uses only
this tree; Codex receives only the task repository, composed overlay, sealed
per-diff context, minimal `CODEX_HOME` containing the baseline inputs, and
declared runtime files. A missing, extra, writable, or digest-mismatched
snapshot file invalidates B.

This A/B comparison intentionally measures the deployable system as a bundle:
the instruction that requires context use plus the context's distilled and raw
historical evidence. It does not claim to attribute the final effect to prompt
wording or retrieval independently. On development-only calibration tasks, an
optional diagnostic C run may use the production overlay with a structurally
valid neutral context that contains no historical experiences or threads. C is
run through the same production wrapper and gate, is reported separately,
cannot be used in the frozen pass decision, and is never created from a final
blind task's revealed answers.

Run Codex in an external filesystem sandbox with an allowlist containing the
two-commit task repository, a minimal temporary `CODEX_HOME`, required system
runtime paths, and private output storage. Do not mount the source Git object
database or user home. Use normal Codex sandboxing for model-generated commands,
with no web/MCP connectors and no shell network access; the Codex API transport
itself remains available. The runner validates the mount and configuration
allowlist before every session.

The evaluation manifest records SHA-256 digests of every visible instruction,
skill, context, task commit, and configuration file. Any unexpected readable
evaluation input invalidates the run.

External task storage has three layers. A tracked text-free pool manifest holds
only opaque task IDs, strata, and ciphertext digests. Git-managed GPG ciphertext
stores task locators separately from regression/test answer evidence; the key
lives in private runtime state outside the repository. A trusted exporter may
decrypt locators in memory to materialize a task, then destroys that plaintext
before either review arm starts. Answer ciphertext is not decrypted until both
arms finish. Curation, tuning, review, and ordinary adjudication sandboxes never
mount the key or either ciphertext; only the post-pair adjudication custodian
receives the answer plaintext. Missing ciphertext, key-permission, digest, or
plaintext-cleanup evidence invalidates the task.

### Anti-Overfitting Controls

- Commit the task-selection manifest and its digest before running reviews.
- Freeze the experience base, corpus cutoff, retrieval code, prompts, model, and
  budget for a blind evaluation batch.
- Enforce target-change exclusion in the retriever by project/change identity
  and fail closed if a target thread appears in generated context.
- Do not place evaluation change numbers, expected comments, or target-specific
  answers in experience cards or triggers.
- Use fresh agent sessions for every A and B run; never carry conversation state
  from the hidden-answer inspection into review.
- Keep development/calibration tasks separate from final blind tasks.
- If a task informs a rule, retrieval change, prompt change, or bug fix, mark it
  contaminated and replace it in the final blind set.
- Keep the out-of-corpus cohort unchanged while evaluating whether historical
  Hygon taste transfers rather than memorizes.
- Partition and freeze a second external confirmation set before any blind run;
  do not reveal or run it until the complete post-evaluation production
  knowledge snapshot is frozen.

Every treatment task runs a real review-only Humanize gate invocation through
the GCC wrapper in its isolated task repository. This proves that context
generation, prompt composition, the Codex shim, acknowledgement validation, and
unchanged Humanize state transitions work together with a real `codex review`,
not only fake binaries. An infrastructure failure invalidates that run under the
precommitted retry policy; it is never silently scored as an empty review.

Store machine-readable private traces under `review-data/evaluation/` and a
sanitized A/B comparison in `docs/gerrit-review-real-task-evaluation.md`. Never
post comments or mutate Gerrit during evaluation.

### Precommitted Decision Policy

Before any blind run, commit `review-data/evaluation/policy.json` with task
selection, metric definitions, matching instructions, randomization seed,
minimum evidence, thresholds, and expansion limits. The initial decision policy
is:

- Hygon behavioral-root recall must improve by at least 10 absolute percentage
  points, and the paired task bootstrap 95% confidence interval for the
  difference must exclude zero;
- hybrid supported-finding precision may be at most 2 percentage points below
  baseline, and unsupported findings per task must not increase;
- no high-impact category with at least five eligible roots may regress by more
  than 5 percentage points in recall;
- on the out-of-corpus cohort, known-issue recall and supported-finding precision
  must be non-inferior to baseline, unsupported findings per task must not
  increase, and at least 25% of tasks must gain a supported actionable finding
  without more than 10% losing one;
- the Hygon cohort must contain at least 40 eligible behavioral roots and five
  roots in each represented high-impact category. Expand by four tasks at a time
  up to 30 tasks when evidence is insufficient;
- the out-of-corpus cohort must contain at least 12 independently known issues
  across four categories. Expand by four tasks at a time up to 16 tasks when
  evidence is insufficient;
- failure to reach minimum evidence at the expansion limit is `inconclusive`,
  never a pass.

Two fresh adjudicator sessions, blind to A/B labels and randomized output order,
independently match findings and judge current-patch support. A third independent
adjudication resolves disagreements. Agreement and every resolution are stored
with the evaluation trace.

The hybrid system is not complete merely because the gate runs. It must satisfy
the frozen decision policy. If results fail, revise on development tasks and run
a new uncontaminated blind batch rather than tuning against final answers.

Before selecting the reserved full-production confirmation set, commit a
separate `full-production-policy.json`. It requires at least eight external
tasks containing 12 independently known issues across four behavioral
categories. The paired task bootstrap 95% lower bound must be at least -5
percentage points for known-issue recall and -2 points for supported-finding
precision; unsupported findings per task must not increase. At least 25% of
tasks must gain a supported actionable finding and no more than 10% may lose
one. When evidence is insufficient, expand by four tasks at a time to 16; not
meeting minimum evidence at that limit is `inconclusive`. Failure blocks rollout
and may be addressed only on separate development tasks before a newly frozen,
untouched confirmation batch.

### Experience Acceptance

An experience that increases recall but creates unsupported findings remains
mis-scoped or mis-weighted. Acceptance decisions retain their replay evidence
and qualitative adjudication. A valuable taste card may remain advisory even
when it should not generate a blocking finding. Thresholds may be revised only
between evaluation batches, with rationale committed before selecting and
running the next blind batch.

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
- one intent disposition for every eligible source thread;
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
- no credentials or reviewer identities in generated audit metadata;
- untrusted-comment fixtures cannot inject instructions or spoof audit markers;
- output containment, symlink rejection, permissions, Git exclusion, and stale
  cleanup behavior.

### Gate Tests

- fake Codex executable for non-review passthrough;
- valid context footer preserves real review output and exit status;
- missing, stale, or incomplete footer appends a `[P1]` finding;
- the shim binds context to the actual `--base`, HEAD, index, worktree, all
  reviewer-visible file bytes and modes (including allowlisted Humanize state),
  sealed context, frozen overlay/config, and knowledge snapshot immediately
  around the real review command;
- the unchanged Humanize post-Bash hook consumes `.pending-session-id`, while
  `bitlesson.md` and active RLCR files are allowlisted and state-hashed;
- context regeneration does not hash mutable locks, temporary files, output, or
  audit records into itself;
- custom caller prompts and stdin prompts are preserved after the verified
  production overlay;
- repository or knowledge changes during review invalidate the result;
- failed context generation never calls Humanize;
- fake Humanize gate proves the shim is active through `PATH`;
- direct Humanize files remain unchanged.

### Workflow Tests

- `AGENTS.md` and `gcc-skill` require the GCC wrapper for opted-in projects;
- setup documentation uses the explicit repository-owned config and does not
  copy review infrastructure into a compiler checkout;
- wrapper-only `--config` is consumed before all remaining arguments reach the
  unchanged Humanize gate;
- trace validation rejects a GCC RLCR review that calls only the global gate;
- full repository tests, GCCWiki validation, corpus validation, and shell/Python
  syntax checks pass;
- shared-skill bootstrap is rerun because `gcc-skill` changes, while the
  canonical Humanize skill remains untouched.

### Real-Task Tests

- isolated real `hgcc` and `hgcc-plugin` worktrees, never the user's dirty
  checkout;
- deterministic task-selection manifest and pre-comment patch reconstruction;
- change-disjoint chronological training/blind split with no post-cutoff reply,
  outcome, status, or target-change evidence in evaluation knowledge;
- baseline and hybrid reviews with identical model and effort settings;
- target-change comment leakage checks;
- out-of-corpus GCC tasks with known independent evidence;
- fresh-session and contamination-ledger checks;
- two-commit repository isolation with no remotes, later objects, shared refs, or
  live workflow/corpus mounts;
- exact `review-base` and `review-task` heads, explicit Humanize base setup, and
  recorded base/HEAD verification;
- read-only sealed production-treatment snapshot with a complete path/mode/hash
  manifest and no live workflow dependency;
- text-free external pool plus separately encrypted locator/answer stores whose
  plaintext/key are unavailable to curation, tuning, and review sessions;
- minimal `CODEX_HOME`, filesystem allowlist, and hidden-answer canaries that
  cause the run to fail if observed;
- semantic matching plus current-patch adjudication of novel findings;
- every hybrid run passes end to end through the repository-owned wrapper,
  production shim, and unchanged Humanize review-only gate;
- committed aggregate report with failures and regressions included, not only
  successful examples.
- a separately frozen full-production confirmation policy with minimum evidence,
  margins, expansion limit, and inconclusive behavior.

## Rollout

1. Fetch and validate review-time source context for every eligible thread.
2. Define and validate the intent and experience schemas.
3. Commit the chronological Hygon split and seal post-cutoff sources before
   semantic curation.
4. Curate and audit the pre-cutoff evaluation intent/experience snapshot.
5. Build per-diff selection, original-thread retrieval, wrapper, shim, workflow
   instructions, and explicit repository-owned opt-in config.
6. Run synthetic gate tests and development-only historical replay comparisons.
7. Materialize the sealed production-treatment tree, freeze task manifests,
   and run blind A/B reviews on Hygon and out-of-corpus GCC patches.
8. Audit that every treatment run used the real wrapper and passed footer and
   state-digest validation; iterate only on separate development tasks and a new
   uncontaminated batch when the frozen policy fails.
9. After blind Hygon adjudication, curate every held-out source and build/audit
   the complete production knowledge snapshot.
10. Run the reserved out-of-corpus confirmation set against that full snapshot
    and report it separately from the historical Hygon score.
11. Enable the supported wrapper command for `gcc-workflow-agents`, then for
    selected GCC worktrees.

## Acceptance Criteria

- The complete historical corpus remains searchable and source-of-record.
- Every eligible review thread has a source-grounded intent record or an
  evidenced permanent missing-context disposition, with zero pending ambiguity.
- Blind Hygon treatment uses only the pre-cutoff evaluation snapshot; held-out
  target changes are wholly absent, and later replies/outcomes/status are absent
  from both its intent and experience data.
- After blind adjudication, the complete production snapshot incorporates and
  audits every held-out eligible source, then passes the reserved external
  confirmation run.
- Single-occurrence reviewer intent is preserved as experience and taste rather
  than discarded for lack of recurrence.
- Every active experience passes schema, provenance, applicability,
  contradiction, counterexample, scope, and current-validity checks.
- The generated context contains selected experiences, project taste, and
  original historical threads relevant to the current diff.
- Interface reuse is one category, not the controlling review model.
- An opted-in GCC review using the supported wrapper cannot finalize when the
  current context ID or selected experience acknowledgements are missing.
- The accepted context is atomically bound to the actual Codex base, repository
  state, sealed context bytes, production instructions, and knowledge snapshot
  immediately before and after review without self-referential mutable state.
- Humanize source and canonical Humanize skill have no changes.
- Findings remain grounded in current file/line evidence.
- Replay reports both recall and unsupported-finding behavior by category.
- Blind reviews of real GCC patches demonstrate improved relevant-finding recall
  without a higher unsupported-finding rate than the generic baseline.
- Out-of-corpus real GCC tasks show that the experience improves or preserves
  review quality without target-specific memorization.
- Every treatment run uses the repository-owned wrapper and unchanged Humanize
  review-only gate; missing acknowledgement or changed state invalidates it.
- Baseline and treatment runs cannot read later Git history, hidden comments,
  the live corpus, or each other's state.
- Each evaluation task has explicit `review-base`/`review-task` refs and each B
  run uses a verified read-only snapshot of the production treatment files.
- External locators/answers remain encrypted and unmounted at their prohibited
  phases, and the full-production confirmation satisfies its frozen quantitative
  policy or reports failure/inconclusive rather than passing by inspection.
- Temporary original-comment context is contained, private-permissioned,
  Git-excluded, injection-safe, and removed after the active review loop.
- All implementation and configuration files live in `gcc-workflow-agents`.
