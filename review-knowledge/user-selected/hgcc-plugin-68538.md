# User-selected review experience: hgcc-plugin 68538

## Status and provenance

- Selected explicitly by the user, independently of Gerrit lifecycle state.
- Captured as `NEW`; all 28 inline threads were open at capture. No acceptance or
  author acknowledgement is inferred.
- Comments target patch set 3. Current-source checks use patch set 6 and are
  evidence about the later source shape, not proof that a review suggestion was
  accepted.
- Exact machine-readable provenance, review-time code, current source, intents,
  and draft cards live under `review-data/user-selected/hgcc-plugin/68538/`.

## Reusable reviewer taste

### Keep one source of truth for analysis state

Question fields that are written but never observed, and question parallel enums
or descriptors that encode the same fact. Remove or consolidate them only after a
whole-tree audit covers reads, address-taking, dumps, diagnostics, indirect uses,
state lifetime, and any real difference in granularity or supported states.

### Make helper boundaries earn their cost

A single caller is a review signal, not an automatic inlining rule. Thin wrappers,
one-use transient-value helpers, and local predicates without an independent
contract deserve scrutiny. Keep helpers that package substantial legality proof,
improve auditability or testing, provide a meaningful semantic boundary, or have
credible reuse.

### Centralize mechanics without merging semantics

Prefer one canonical decoder or traversal when callers use identical IR forms,
normalization, filtering, ordering, and recursion rules. Keep caller policy and
legality constraints above that shared mechanism. Do not merge parsers or walks
whose accepted forms, mutation behavior, early exits, or overflow semantics differ.

### Converge common tails after form-specific validation

When different GIMPLE reference forms produce the same validated inputs, share
descriptor construction and common checks after their distinct extraction and
legality steps. The proof obligation is equivalence of normalized inputs plus
symmetric positive and negative tests.

### Put each invariant at a proven ownership layer

Shared preconditions can move to a dispatcher only when every callee is private,
all entry paths are dominated by the check, and relevant IR or CFG state cannot
change before use. A downstream safety check is removable only when the earlier
invariant mechanically implies it for every supported type, representation, and
target.

### Remove unreachable or overlapping logic by proof

Question branches that cannot reject a reachable state, mode branches no caller can
enter, and early guards whose invalid case is reliably rejected later. Require
caller, dominance, mutation, and truth-table evidence; defensive code remains when
the helper has unchecked callers or a deliberately wider contract.

### Finish cleanup and express real interface contracts

After removing call sites, audit and delete orphaned file-local helpers. If every
current and intended caller requires an output, make that requirement explicit;
retain optional outputs when predicate-only use is supported. Include generated,
macro, address-taking, and configuration-specific consumers in both audits.

## Lifecycle

These are 17 draft cards covering all 28 captured reviewer intents exactly once.
They remain `draft_pending_global_reconciliation`: the global pass may merge them
with equivalent historical experience, preserve them separately where boundaries
differ, or record conflicts before any card becomes active reviewer guidance.
