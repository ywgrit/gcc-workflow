# Draft: Replace a GIMPLE Statement with `gsi_replace` While Preserving SSA

## Design

This draft defines the GCC workflow for replacing one GIMPLE statement through
`gsi_replace` without leaving stale SSA operand state, EH metadata, or invalid
use-def links. It is a planning artifact only; compiler source files must not be
edited until the Humanize plan generated from this draft has been reviewed.

### Pattern Recognition Strategy

Prefer the narrowest implementation that matches the intended transformation:

1. Use `match.pd` if the rewrite is a single-statement simplification with no
   pass-ordering sensitivity or extra analysis requirement.
2. Add logic to a nearby existing GIMPLE pass if the rewrite naturally belongs
   to that pass's responsibility and can reuse its existing analysis.
3. Add a new GIMPLE pass only if the rewrite is multi-statement, requires
   specific analysis or pass placement, or would make an existing pass less
   coherent.

For direct `gsi_replace` use, pattern recognition should iterate with
`gimple_stmt_iterator` over basic blocks and match only the statement kinds the
transformation owns. The initial matching plan should classify each candidate
statement by:

- statement kind (`GIMPLE_ASSIGN`, `GIMPLE_CALL`, `GIMPLE_COND`, or another
  specific kind);
- whether the replacement preserves the same LHS SSA name;
- whether the original statement can throw or carries EH region metadata;
- whether the statement has virtual operands, memory side effects, volatile
  operands, or debug uses that need special handling;
- whether downstream passes already perform the same rewrite.

Evidence read:

- `technique-gsi-iteration` (`wiki/techniques/gsi-iteration.md`) says GSI is the
  standard mechanism for traversing and modifying GIMPLE statement sequences
  and that `gsi_replace` keeps the iterator at the replacement statement.
- `technique-match-pd` (`wiki/techniques/match-pd.md`) says `match.pd` is the
  preferred home for single-statement simplifications and that a new pass is for
  multi-statement or analysis-sensitive transformations.
- `pass-forwprop` (`wiki/passes/forwprop.md`) shows that forward propagation can
  consume and simplify single-use SSA definitions, so a proposed replacement
  must first check whether forwprop already handles the pattern.

### Transformation Legality Checks

The replacement must preserve the observable semantics of the original
statement. Before calling `gsi_replace`, the implementation plan must require
checks for:

- identical or deliberately transferred result type and precision;
- no removal or reordering of volatile accesses;
- no dropped side effects, calls, traps, or EH behavior;
- no invalid signed-overflow, trapping-math, floating-point, or target-specific
  semantic change;
- correct virtual operand handling when replacing memory-affecting statements;
- correct LHS handling: if the replacement assigns to a different SSA name, all
  uses of the old SSA name, including debug uses, must already be removed;
- CFG effects: if `gsi_replace` reports EH edge cleanup is required, the pass
  must purge or record EH cleanup and return `TODO_cleanup_cfg` when needed.

Local trunk evidence:

- `gcc/gimple-iterator.cc:441` defines `gsi_replace` as returning `bool`, not
  `void` in this checkout. The return value reports whether EH edge cleanup is
  required.
- `gcc/gimple-iterator.cc:449` asserts that replacing a statement with a
  different LHS is valid only when the old LHS is completely unused.
- `gcc/gimple-iterator.cc:453` through `gcc/gimple-iterator.cc:470` copies the
  original location and basic block to the replacement, optionally transfers EH
  information, delinks immediate uses from the old statement, installs the new
  statement, marks it modified, and calls `update_modified_stmt`.
- `gcc/tree-ssa-dse.cc:1334` checks the boolean return from `gsi_replace` and
  records a basic block needing EH cleanup.
- `gcc/tree-ssa-loop-im.cc:1014` shows an existing pattern that inserts one
  statement and then replaces the original with another while preserving EH
  information.
- `gcc/tree-ssa-math-opts.cc:3207` through `gcc/tree-ssa-math-opts.cc:3215`
  shows an existing replacement followed by further folding and `update_stmt`
  after the folded statement changes again.

### IR and Data-Flow Invariants

The transformed function must remain in valid GIMPLE SSA form:

- each SSA name has one defining statement;
- each use points to the correct defining statement;
- PHI arguments still match their incoming CFG edges;
- virtual operands preserve memory ordering;
- EH edges and throwing statements remain consistent;
- debug statements do not retain references to removed SSA names;
- the iterator remains positioned on the replacement statement after
  `gsi_replace`, so loop advancement must avoid rescanning or skipping.

SSA maintenance strategy:

- If the new statement preserves the same LHS and only replaces the RHS or call
  details, `gsi_replace` in this checkout already marks and updates the
  replacement statement. If later code mutates operands again, call
  `update_stmt` on the final statement.
- If the pass performs several related replacements, creates new SSA names, or
  rewrites uses across multiple statements, set pass-level `TODO_update_ssa` or
  return it from `execute` when changes occur.
- If PHIs or loop-closed SSA are affected, the implementation plan must decide
  whether plain `TODO_update_ssa` is sufficient or whether a loop-specific SSA
  helper is required.
- If virtual operands are unlinked or memory behavior changes, preserve or
  repair VUSE/VDEF state and use the appropriate SSA update mode.

Evidence read:

- `technique-ssa-update` (`wiki/techniques/ssa-update.md`) distinguishes
  per-statement `update_stmt` from batch `TODO_update_ssa` and documents
  creation of new SSA names with `make_ssa_name`.
- `component-ssa` (`wiki/components/ssa.md`) records the one-definition SSA
  invariant, use-def chains, PHI nodes, and verification options.
- `component-tree-ssa` (`wiki/components/tree-ssa.md`) identifies the operand
  scanner, SSA construction, PHI management, and Tree SSA pass pipeline.
- `component-gimple` (`wiki/components/gimple.md`) lists relevant GIMPLE
  statement kinds, construction APIs, and SSA operand iteration APIs.
- `gcc/gimple-isel.cc:385`, `gcc/tree-ssa-math-opts.cc:913`, and
  `gcc/tree-ssa-math-opts.cc:6560` show existing GIMPLE passes finishing with
  `TODO_update_ssa` after statement replacement or related rewrites.

### Pass Ordering (with evidence from anchor-pass matching)

No concrete source transformation or reproducer was supplied with this draft,
so there is not yet a valid anchor-pass dump comparison. Do not hardcode a pass
position from intuition.

The Humanize implementation plan must choose pass placement with
`gcc-skill/reference/pass-insertion.md`:

1. First check whether `match.pd`, forwprop, folding, or an existing nearby pass
   already performs the requested rewrite.
2. If a source-modified reference exists, compile baseline and modified sources
   with `-O2 -fdump-tree-all`, run `helpers/find_first_divergence.sh`, and
   insert the pass before the first divergent anchor pass.
3. After implementation, compare the compiler-pass dump after the new pass with
   the source-modified dump at the anchor pass using
   `helpers/compare_gimple_dumps.py`.
4. Compare final `optimized` dumps, then run tests. Structural GIMPLE
   equivalence is necessary placement evidence, not semantic proof.
5. If no source-modified reference exists, evaluate candidate positions by IR
   form, required analyses, downstream consumers, and conflict risk, then verify
   with focused dumps and testsuite coverage.

Candidate placement will depend on the specific rewrite:

- Use an existing simplification/folding point when replacing one expression
  with an equivalent one.
- Use a pass near forwprop, CCP, DOM, or DCE when the rewrite creates
  propagation or cleanup opportunities.
- Use a loop pass only when the replacement relies on loop facts or changes
  loop-carried SSA.
- Avoid late placement if downstream passes need to consume the simpler GIMPLE.

Evidence read:

- `component-passes` (`wiki/components/passes.md`) describes pass registration,
  `pass_data`, lifecycle, properties, and finish TODO flags.
- `convention-gimple-equivalence`
  (`wiki/conventions/gimple-equivalence.md`) distinguishes structural and
  semantic equivalence and requires testsuite verification after dump matching.
- `gcc-skill/reference/pass-insertion.md` defines anchor-pass GIMPLE matching
  and requires insertion before the first divergent pass.
- `gcc-skill/reference/dump-analysis.md` documents tree dump names and flags.
- `gcc-skill/reference/pass-interaction.md` documents follow-up diagnostics when
  a new pass perturbs downstream passes.

### GCC Context to Refresh During Humanize

Every RLCR implementation or review round must re-open the task-relevant
GCCWiki pages and gcc-skill references before making or approving GCC internals
decisions. Each round summary must name the refreshed page IDs and paths.

Re-open these GCCWiki pages:

- `technique-gsi-iteration` — `wiki/techniques/gsi-iteration.md`
- `technique-ssa-update` — `wiki/techniques/ssa-update.md`
- `component-ssa` — `wiki/components/ssa.md`
- `component-tree-ssa` — `wiki/components/tree-ssa.md`
- `component-gimple` — `wiki/components/gimple.md`
- `component-passes` — `wiki/components/passes.md`
- `technique-match-pd` — `wiki/techniques/match-pd.md`
- `pass-forwprop` — `wiki/passes/forwprop.md`
- `technique-dump-output` — `wiki/techniques/dump-output.md`
- `component-testsuite` — `wiki/components/testsuite.md`
- `convention-test-naming` — `wiki/conventions/test-naming.md`
- `convention-changelog` — `wiki/conventions/changelog.md`
- `convention-gimple-equivalence` —
  `wiki/conventions/gimple-equivalence.md`
- `migration-gimple-api` — `wiki/migration/gimple-api.md`; use only as
  inferred historical context, and defer to local trunk headers for signatures.

Re-open these gcc-skill references:

- `reference/pass-insertion.md`
- `reference/dump-analysis.md`
- `reference/pass-interaction.md`
- helpers to use when evidence exists:
  `helpers/find_first_divergence.sh` and `helpers/compare_gimple_dumps.py`

Re-check these local source references in the tested worktree:

- `gcc/gimple-iterator.h` and `gcc/gimple-iterator.cc` for the current
  `gsi_replace` signature and semantics.
- Existing replacement examples in `gcc/tree-ssa-dse.cc`,
  `gcc/tree-ssa-loop-im.cc`, `gcc/tree-ssa-math-opts.cc`, and
  `gcc/gimple-isel.cc`.

### Humanize Handoff (review base and no-pass default)

Intended Humanize review base: current tested worktree `HEAD`
(`5b0da09f0ed5da80734c143d3ce2bacd78dc0c28`). This checkout is detached at
`HEAD`; later RLCR review should use this exact base or an explicitly updated
active trunk base that matches the worktree being tested. Do not silently
default review to a stale local `master`.

No-pass default: if the evidence gathered before coding shows that `match.pd`,
forwprop, folding, or another current GCC pass already performs the requested
replacement safely, stop with a documented no-code result. Optional follow-ups,
such as adding a focused testsuite case for existing behavior, are
non-blocking unless the user explicitly requests them.

## Implementation Plan

This section is the proposed content for `/humanize:gen-plan`; it is not a
request to edit compiler source files yet.

### Files to create/modify

Exact files depend on the concrete replacement pattern. A future plan may need:

- an existing GIMPLE pass source if the rewrite naturally belongs there;
- `gcc/match.pd` if the rewrite is a declarative single-statement
  simplification;
- a new `gcc/tree-ssa-*.cc` file only if a new pass is justified;
- `gcc/passes.def` and `gcc/Makefile.in` only for a new pass;
- `gcc/testsuite/gcc.dg/tree-ssa/<passname>-N.c` for dump-based tests;
- `gcc/testsuite/gcc.dg/torture/` or `gcc.c-torture/execute/` for runtime
  correctness tests when semantic risk is non-trivial;
- the relevant GCC ChangeLog entry for every modified file.

### Key GCC APIs

- `gimple_stmt_iterator`, `gsi_start_bb`, `gsi_stmt`, `gsi_next`
- `gsi_replace`
- `gsi_replace_with_seq` if the replacement is a sequence rather than one
  statement
- `gimple_build_assign`, `gimple_build_call`, `gimple_build_call_internal`
- statement accessors such as `gimple_assign_lhs`,
  `gimple_assign_rhs_code`, `gimple_call_lhs`, and `gimple_get_lhs`
- `make_ssa_name` for newly introduced SSA definitions
- `update_stmt` for later per-statement operand mutations
- `TODO_update_ssa`, `TODO_cleanup_cfg`, and targeted SSA update variants when
  needed
- EH helpers such as `maybe_clean_or_replace_eh_stmt` and pass-local EH cleanup
  tracking when `gsi_replace` returns true
- dump helpers guarded by `dump_file` and `TDF_DETAILS`

### Testing Strategy

Quick verification:

- Build the touched compiler component.
- Compile focused before/after examples with `-O2 -fdump-tree-all` or the
  selected pass dump.
- Use `--param=verify-ssa=1` or a checking build to catch stale SSA state.
- Confirm no unexpected EH cleanup or CFG change is left unhandled.

Standard verification:

- Run the focused DejaGnu tests for the pass or directory, for example
  `make check-gcc RUNTESTFLAGS="tree-ssa.exp=<test-pattern>*"`.
- Add positive dump scans for the replacement and negative dump scans for
  volatile, side-effecting, throwing, type-mismatched, or overflow-sensitive
  cases.
- Add runtime tests for cases where structural dump matching is not enough to
  prove semantic equivalence.

Full verification:

- Compare anchor-pass and final optimized dumps with
  `helpers/compare_gimple_dumps.py` when a source-modified reference exists.
- Run broader `make check-gcc` after the focused suite passes.
- If the change is pass-ordering sensitive or compile-time sensitive, use
  `-ftime-report` and `gcc-skill/reference/pass-interaction.md` diagnostics.

## Non-Blocking Follow-Ups

- Add a testsuite-only patch if pre-coding evidence shows current GCC already
  handles the rewrite but lacks a focused regression test.
- Document a short local example of safe `gsi_replace` usage if repeated agent
  work on this task shows the same API pitfalls recurring.

## Open Questions

None that block generating the Humanize implementation plan. The concrete
replacement pattern, its source-modified reference, and exact pass placement
must be established by the plan before any compiler source edits.
