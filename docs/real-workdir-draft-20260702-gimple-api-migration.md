# GIMPLE Iterator API Migration Draft

## Design

### Pattern Recognition Strategy

The old code uses pre-GSI block statement iterator APIs such as
`block_stmt_iterator` and `bsi_start`.  The migration should first inventory the
target file or patch for the full deprecated API surface, then convert each use
to the current GIMPLE statement iterator API without changing compiler behavior.

Evidence read:

- GCCWiki `migration-gimple-api`, `wiki/migration/gimple-api.md` maps
  `block_stmt_iterator` to `gimple_stmt_iterator`, `bsi_start (bb)` to
  `gsi_start_bb (bb)`, `bsi_stmt` to `gsi_stmt`, `bsi_next` to `gsi_next`,
  `bsi_remove` to `gsi_remove (&i, true)`, and `bsi_replace` to
  `gsi_replace (&i, stmt, true)`.
- GCCWiki `technique-gsi-iteration`, `wiki/techniques/gsi-iteration.md`
  documents the current traversal pattern:
  `for (gsi = gsi_start_bb (bb); !gsi_end_p (gsi); gsi_next (&gsi))`.
- Local source evidence in `gcc/gimple-iterator.h` shows
  `struct gimple_stmt_iterator` and the current insertion/replacement/removal
  declarations, including `gsi_replace`, `gsi_insert_before`,
  `gsi_insert_after`, `gsi_remove`, and `gsi_for_stmt`.
- Local source evidence in `gcc/gimple-iterator.h` shows `gsi_start_bb`,
  `gsi_end_p`, `gsi_next`, `gsi_stmt`, `gsi_after_labels`,
  `gsi_start_nondebug_bb`, and `gsi_start_nondebug_after_labels_bb`.
- Local source evidence in `gcc/tree-vectorizer.cc` shows current patterns for
  walking a basic block, replacing a statement with `gsi_replace (&i, g, true)`,
  removing a statement with `gsi_remove (&i, true)`, and locating a statement
  with `gsi_for_stmt`.
- A local search under `gcc/` for `block_stmt_iterator`, `bsi_start`,
  `bsi_stmt`, `bsi_next`, `bsi_remove`, and `bsi_replace` found no current
  compiler-source uses, so the migration should follow GSI patterns instead of
  preserving compatibility with BSI names.

Recommended approach: perform a semantic API migration, not just a blind rename.
Most traversal calls are direct substitutions, but removals, replacements,
insertions, EH metadata movement, virtual operands, and SSA updates need
statement-by-statement review.

Alternatives considered:

- Mechanical replacement only: fastest, but likely to miss changed signatures
  such as the `bool` EH argument on `gsi_remove` and `gsi_replace`.
- Compatibility wrappers or typedefs for old BSI names: rejected because current
  GCC source has moved to GSI, and wrappers would preserve obsolete API surface.
- Semantic migration with focused verification: recommended because it matches
  current GCC idioms while keeping the patch scoped to API modernization.

### Transformation Legality Checks

This task should not introduce a new optimization or alter GIMPLE semantics.
Legality review is therefore about preserving the original statement-sequence
behavior and GCC invariants:

- Iterator movement: `gsi_remove` advances the iterator to the next statement;
  `gsi_replace` leaves the iterator at the replacement statement. Loops that
  manually advance after removal must be audited to avoid skipping statements.
- EH metadata: use the `true` argument for `gsi_remove` and `gsi_replace` when
  replacing/removing normal statements and the old behavior intended EH cleanup
  or movement. Check unusual cases against nearby GCC code before choosing
  `false`.
- Side effects and volatile accesses: do not remove or reorder statements while
  migrating the iterator API. Any old code that removes statements still needs
  its original side-effect and volatile checks preserved.
- Virtual operands: if a statement with a VDEF is removed, preserve required
  cleanup patterns such as `unlink_stmt_vdef` when the surrounding code already
  needs it.
- SSA operands: after in-place operand changes, call `update_stmt`; for broader
  changes, use pass TODO flags such as `TODO_update_ssa` according to the
  containing pass.
- Debug and label handling: if old code used label-skipping or debug-skipping
  helpers, choose `gsi_after_labels`, `gsi_start_nondebug_bb`, or
  `gsi_start_nondebug_after_labels_bb` instead of plain `gsi_start_bb`.

### IR and Data-Flow Invariants

The migrated code must preserve:

- Statement order within each `basic_block`.
- Basic block ownership and statement sequence links maintained by GSI helpers.
- SSA use/def links and operand caches after changes.
- Virtual operand consistency for memory statements.
- CFG structure unless the old code already intentionally inserted, removed, or
  moved control-flow statements.
- Existing pass properties and TODO flags unless verification shows the old BSI
  code relied on a now-explicit SSA or CFG cleanup.

GCCWiki `component-gimple`, `wiki/components/gimple.md` identifies current
GIMPLE statement kinds and APIs such as `is_gimple_assign`,
`is_gimple_call`, `gimple_assign_rhs*`, `gimple_build_assign`, and
`gimple_build_call`.  GCCWiki `technique-ssa-update`,
`wiki/techniques/ssa-update.md` documents `update_stmt`,
`TODO_update_ssa`, `TODO_cleanup_cfg`, and SSA-name creation considerations.

### Pass Ordering (with evidence from anchor-pass matching)

No new pass should be added for this task.  The migration is an API
modernization inside existing code, so pass insertion is not applicable.

gcc-skill `reference/pass-insertion.md` was read for workflow discipline.  Its
anchor-pass GIMPLE matching method applies when adding or relocating a pass, but
this draft's default outcome is no pass and no behavioral transformation.  If a
later implementation discovers that the old BSI code is part of an unfinished
new optimization rather than a pure migration, stop and create a separate pass
design draft before editing `gcc/passes.def` or pass data.

Dump strategy for this migration:

- Compile a focused before/after testcase with the containing pass dump enabled.
- Compare the relevant pre-migration and post-migration dumps for structural
  equivalence at the pass that owns the migrated code.
- Also compare `-fdump-tree-optimized` for representative inputs to confirm the
  final GIMPLE is unchanged.

GCCWiki `component-passes`, `wiki/components/passes.md`, was read to confirm
pass manager concepts and TODO-flag placement, but no pass registration change
is planned.

### GCC Context to Refresh During Humanize

Every RLCR implementation or review round must start by re-opening the
task-relevant GCCWiki pages and gcc-skill references below.  Each round summary
must name the refreshed page IDs and paths.

Re-open GCCWiki pages:

- `migration-gimple-api`, `wiki/migration/gimple-api.md`
- `technique-gsi-iteration`, `wiki/techniques/gsi-iteration.md`
- `technique-ssa-update`, `wiki/techniques/ssa-update.md`
- `component-gimple`, `wiki/components/gimple.md`
- `component-passes`, `wiki/components/passes.md`
- `component-testsuite`, `wiki/components/testsuite.md`
- `convention-test-naming`, `wiki/conventions/test-naming.md`
- `convention-changelog`, `wiki/conventions/changelog.md`

Re-open gcc-skill references:

- `reference/pass-insertion.md`
- `reference/dump-analysis.md`
- `reference/pass-interaction.md`

Local source references to re-open:

- `gcc/gimple-iterator.h`
- `gcc/tree-vectorizer.cc` for current GSI removal/replacement idioms
- The target old-code file once identified

### Humanize Handoff (review base and no-pass default)

Intended Humanize review base: `origin/trunk` /
`5b0da09f0ed5da80734c143d3ce2bacd78dc0c28` from the tested checkout.  The
current worktree is detached at the same commit.  Do not let Humanize review
against local `master`, which is behind `origin/master` in this checkout.

Default outcome: a scoped source migration from BSI to GSI APIs, with no new
pass and no intended GIMPLE behavior change.  If evidence shows the target code
is unnecessary or already migrated on trunk, preserve the evidence and stop
without a compiler patch.  Optional cleanup or testsuite-only follow-ups are
non-blocking unless explicitly requested.

## Implementation Plan

### Files to create/modify

- Modify only the target compiler source file(s) that still contain
  `block_stmt_iterator`, `bsi_start`, `bsi_stmt`, `bsi_next`, `bsi_remove`,
  `bsi_replace`, or related old BSI helpers.
- Add or update focused tests only if the migrated code has observable behavior
  that is not already covered.
- Add a GCC ChangeLog entry for each modified file.
- Do not edit `gcc/passes.def`, pass registration, or build-system files unless
  later evidence proves this is not a pure API migration.

### Key GCC APIs

Migration map:

- `block_stmt_iterator` -> `gimple_stmt_iterator`
- `bsi_start (bb)` -> `gsi_start_bb (bb)`
- `bsi_stmt (i)` -> `gsi_stmt (i)`
- `bsi_next (&i)` -> `gsi_next (&i)`
- `bsi_remove (&i)` -> `gsi_remove (&i, true)` after confirming EH cleanup is
  correct for the statement
- `bsi_replace (&i, stmt)` -> `gsi_replace (&i, stmt, true)` after confirming
  EH metadata should move to the replacement
- label-skipping starts -> `gsi_after_labels (bb)`
- debug-skipping starts -> `gsi_start_nondebug_bb (bb)` or
  `gsi_start_nondebug_after_labels_bb (bb)`
- single-statement lookup -> `gsi_for_stmt (stmt)`
- sequence insertion -> `gsi_insert_before`, `gsi_insert_after`,
  `gsi_insert_seq_before`, or `gsi_insert_seq_after` with the appropriate
  `GSI_*` iterator update mode
- operand maintenance -> `update_stmt (stmt)` or pass-level `TODO_update_ssa`

### Testing Strategy

Quick gate:

- Build the touched compiler object or `make all-gcc` in an existing configured
  build directory.
- Compile a focused testcase that exercises the migrated path.
- Enable the relevant tree dump and confirm the owning pass still emits the same
  GIMPLE shape.

Standard gate:

- Run the narrow DejaGnu suite for the affected area, for example
  `make check-gcc RUNTESTFLAGS="tree-ssa.exp=<pattern>"` when the migrated code
  is a tree-SSA pass.
- Run any existing test that already covers the migrated file or pass.
- Compare `-fdump-tree-optimized` before/after on representative tests.

Full gate:

- Run `make check-gcc` if the migrated code is shared or difficult to isolate.
- For broad iterator changes, also run plugin or language-specific tests if the
  target file is used outside normal C tree-SSA optimization.

Testsuite notes from GCCWiki:

- `component-testsuite`, `wiki/components/testsuite.md` documents DejaGnu
  layout and directives.
- `convention-test-naming`, `wiki/conventions/test-naming.md` places GIMPLE
  dump tests under `gcc/testsuite/gcc.dg/tree-ssa/`.
- `convention-changelog`, `wiki/conventions/changelog.md` requires a ChangeLog
  line per modified file and function.

## Non-Blocking Follow-Ups

- Add a focused testsuite-only patch if the migrated path is important but
  currently lacks direct coverage.
- Document any repeated migration idioms in a local developer note after the
  first real migration patch is complete.
- Search older downstream branches for similar BSI uses after the trunk-targeted
  migration is done.

## Open Questions

None for plan generation.  The implementation phase should begin by locating
the exact old-code file or patch that contains the BSI APIs.
