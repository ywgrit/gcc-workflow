# Sanitized Gerrit Review Analysis

## Scope and Completeness

This analysis covers every published review item visible to the authenticated
account for the exact Gerrit projects `hgcc` and `hgcc-plugin` at export time.
It does not claim access to deleted comments, other users' drafts, or changes
hidden from that account.

| Project | Changes | Changes with inline comments | Inline comments |
|---|---:|---:|---:|
| `hgcc` | 476 | 267 | 5,270 |
| `hgcc-plugin` | 203 | 90 | 2,966 |
| **Total** | **679 changes** | **357** | **8,236 published inline comments** |

The independent validator found 679 expected bundles, 679 complete bundles,
8,236 stored inline comments, and zero failures. The export also contains
30,356 change-level review messages and no robot comments returned by the
Gerrit robot-comment endpoint. The combined normalization produced **38,592
normalized records**.

The 679 changes comprise 360 merged, 211 abandoned, and 108 open changes.
Substantive inline threads span 2025-09-22 through 2026-07-09.

## Method

1. Query exact Gerrit project names with pagination.
2. Fetch change detail, published comments, and robot comments independently.
3. Validate every listed change against one atomic local bundle and reconcile
   Gerrit's reported inline-comment count.
4. Normalize messages and inline replies while preserving project, change,
   patch set, file, line, parent, resolution, and outcome provenance.
5. Retain automation, votes, acknowledgements, and procedural messages, but
   exclude them from rule mining.
6. Apply transparent multi-label patterns, then perform a thematic reading of
   each high-value category and the uncategorized substantive roots.

The corpus contains 3,307 human inline root threads. After excluding trivial
and procedural roots, **3,103 substantive root comments** remain. Of these,
2,611 received a concise acceptance acknowledgement, 281 were resolved after
discussion, 84 were resolved without a reply, and 127 remained unresolved.
Those states are useful adoption signals, but they are not ground truth about
technical correctness. Automation, procedural markers, and acknowledgements
can overlap: their counts must not be added as disjoint populations.

All 1,555 uncategorized substantive roots were included in the thematic pass.
They were usually patch-specific questions that did not justify a global rule.

## Category Results

Categories are multi-label, so their counts do not sum to 3,103.
"Accepted/discussed" combines acknowledgement and discussion outcomes; it is a
weak promotion signal, not proof that the suggestion was correct.

| Category | Roots | Accepted/discussed | Unresolved |
|---|---:|---:|---:|
| Style, naming, and comments | 856 | 839 | 15 |
| Tests and coverage | 261 | 234 | 12 |
| Correctness and legality | 244 | 228 | 7 |
| Documentation and commit structure | 193 | 185 | 5 |
| Reuse and redundancy | 124 | 116 | 7 |
| Build and configuration | 82 | 69 | 12 |
| Resource lifetime | 61 | 58 | 3 |
| Diagnostics | 45 | 42 | 3 |
| Performance and cost models | 36 | 24 | 5 |
| Architecture and patch scope | 18 | 14 | 3 |
| Interface design | 12 | 12 | 0 |

Frequency is not severity. Style is common because it is easy to comment on;
legality, ownership, and redundant interfaces have a smaller count but a much
larger behavioral impact.

## Promoted Review Guidance

### Reuse and redundancy

The most consistent gap is failure to prove that new code is novel. Reviewers
repeatedly redirected patches to existing CFG, dominance, GIMPLE predicate,
tree walking, alias walking, loop, type, builtin, and RAII helpers. Other common
findings were unused parameters, one-caller wrappers, duplicated helpers,
non-static file-local declarations, checks guaranteed by callers, and manual
work already supported by pass-manager TODO flags.

The review workflow therefore requires a per-interface Novelty Evidence table:
current callers, candidates searched, and a current-tree explanation of why
reuse is insufficient. Exact symbol search alone is inadequate; reviewers must
also search by operation and IR concept, neighboring passes, `match.pd`, shared
utilities, target hooks, and history.

### Correctness and GCC legality

Recurring failures came from assuming an SSA name has a useful
`SSA_NAME_VAR`, assuming a definition is a `gassign`, or assuming an lhs, base,
edge, or loop form is non-null and of one shape. High-value checks include
virtual PHIs, VDEF/VUSE, aliasing, volatile and side effects, trapping and
overflow, control dependence, loop-carried dependence, EH and abnormal edges,
indirect recursion, LTO stages, target modes, and deterministic traversal.

Manual SSA/CFG maintenance was a repeated risk. Review must determine whether
the pass manager already supplies the required update or verification and must
identify every invalidated analysis.

### Resource lifetime

Reviewers repeatedly found ownership problems in loop-body arrays,
data-reference vectors, bitmaps, hash structures, and manually allocated
objects, especially across early exits. The rule is to trace the current API's
ownership contract and all exits, then prefer the established GCC RAII type
when it matches the lifetime.

### Tests

The strongest test pattern is not merely "add a test." A useful patch normally
needs positive, negative, boundary, and unsupported cases; options that really
activate the pass; dump counts where presence is ambiguous; target selectors;
reduced ICE regressions; and runtime or code-generation oracles free of
undefined behavior and dead computations.

### Performance and cost models

Reviews challenged repeated whole-function scans, analysis recomputation in
loops, and hard-coded target-independent thresholds. Both compiler time and
generated-code performance matter. New heuristics need evidence, and tunable
code-generation decisions should use the established target hook, cost model,
option, or `--param` mechanism.

### Style and patch process

Formatting, comments, and naming dominate the raw category count. Recurrent
topics include indentation and spaces, lower-case underscore names, line
length, useful English comments, file headers, and separating prerequisite or
unrelated changes. Commit messages should explain rationale and performance
evidence where relevant.

The previous local GCCWiki statement that function opening braces stay on the
same line was incorrect. GCC adds its own rules to the GNU coding standards:
GCC caps lines at 80 columns, while GNU function definitions put the function
name and opening brace at column one on separate lines. See the
[GCC coding conventions](https://gcc.gnu.org/codingconventions.html) and
[GNU formatting rules](https://www.gnu.org/prep/standards/html_node/Formatting.html).

## Confidence and Use

- **Mandatory workflow:** correct base, task-only diff, interface inventory,
  Novelty Evidence, and current file/line support for every finding.
- **Strong recurring gates:** reuse, legality, analysis invalidation, ownership,
  negative tests, compile-time cost, and GCC formatting.
- **Retrieval-only leads:** a particular helper name, historical invariant, or
  Hygon-specific preference until verified in the current checkout.
- **Rejected as rules:** isolated preferences, conflicting discussion, and
  statements contradicted by current GCC source or authoritative docs.

No reviewer identities, emails, Jira IDs, verbatim comments, or internal source
excerpts appear in this document. The complete raw and normalized source corpus
is versioned separately under `review-data/` by explicit user direction; it is
not copied into this narrative analysis or into agent findings.
