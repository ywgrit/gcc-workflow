# GCC Patch Review Playbook

Use this playbook for GCC and Hygon GCC patch review. Current source and tests
are authoritative. GCCWiki and historical Gerrit comments help locate risks;
they do not establish that the current patch is wrong.

## Evidence Order

Use evidence in this order:

1. The intended review base, task description, and task-only diff.
2. Current callers, definitions, invariants, tests, dumps, and build results.
3. Current GCC history and neighboring implementations.
4. Authoritative GCC documentation and task-relevant GCCWiki page bodies.
5. Private historical review threads.

Historical comments are retrieval hints, not findings. APIs, invariants, and
project policy can change. Report a problem only after current file and line
evidence shows that it still applies.

## 1. Establish Scope

Record the base before reviewing. Prefer the active trunk ref or an explicit
tested commit over a possibly stale local `master`.

```bash
git status --short
git merge-base HEAD <review-base>
git diff --stat <review-base>...HEAD
git diff --find-renames <review-base>...HEAD
```

Confirm that the diff contains only the requested work. Read the commit message
and test changes before deciding what the implementation intends to guarantee.

## 2. Build an Interface Inventory

Inventory every added or visibility-expanded function, method, type, macro,
parameter, option, target hook, pass, and externally visible variable. Include
wrappers and helpers even when they are declared `static`.

For each symbol, search exact current callers and declarations with `rg`. Then
search by operation and IR concept, not just by the proposed name. Inspect
nearby passes, shared utility files, `match.pd`, target hooks, and pass-manager
facilities. Use history when a helper may have been renamed or removed:

```bash
rg -n --glob '*.{cc,h,def,md,opt}' '\bNEW_SYMBOL\b' gcc
rg -n --glob '*.{cc,h}' 'domin|single_pred|virtual.*phi' gcc
git log -S'NEW_SYMBOL' --all --oneline -- gcc
git log -G'RELATED_PATTERN' --all --oneline -- gcc
```

Every new interface must have a Novelty Evidence row in the review notes:

| New interface | Current callers | Candidates searched | Why reuse is insufficient |
|---|---|---|---|
| `example` | definition plus call sites | APIs, passes, history | current-tree reason |

Treat a missing row as incomplete review evidence. Investigate especially:

- a wrapper with one caller;
- a parameter that is unused or receives one constant at every call site;
- a public declaration used only in one translation unit;
- repeated logic or ownership code;
- a condition already guaranteed by the caller or API contract;
- a transformation already implemented by a pass or `match.pd`;
- a target-specific constant that an existing hook, cost model, option, or
  `--param` should express.

Common historical reuse leads include `stmt_dominates_stmt_p`,
`auto_var_in_fn_p`, `extract_true_false_edges_from_block`,
`gimple_assign_single_p`, `integer_zerop`, `expr_invariant_in_loop_p`,
`single_pred_p`, `single_exit`, `simple_iv`, `loops_list`, `cfun_context`,
`walk_tree`, `walk_aliased_vdefs`, `types_compatible_p`, `safe_dyn_cast`,
`gimple_call_builtin_p`, `auto_vec`, `auto_delete_vec`, and `auto_bitmap`.
These are search candidates only; verify signatures and semantics in the
current checkout.

## 3. Retrieve Domain Evidence

Open task-relevant GCCWiki page bodies, not just search results. Typical review
topics include the pass manager, SSA updates, CFG manipulation, loop forms,
alias analysis, target hooks, testsuite conventions, and coding style.

When the private corpus exists, query it with the changed API names, IR terms,
and file area. Resolve the installed skill before locating the workflow root:

```bash
GCC_SKILL=$(readlink -f "${CODEX_HOME:-$HOME/.codex}/skills/gcc-skill")
GCC_WORKFLOW_ROOT=$(cd "$GCC_SKILL/../.." && pwd -P)
python3 "$GCC_WORKFLOW_ROOT/scripts/query_gerrit_reviews.py" \
  'stmt_dominates_stmt_p dominance helper' \
  --corpus "$GCC_WORKFLOW_ROOT/review-data" \
  --category reuse_redundancy --limit 10
```

Do not quote private text, identities, Jira links, or internal source excerpts
in repository-facing output. If the corpus is unavailable, record that private
retrieval was unavailable and continue with current-tree and GCCWiki review.

## 4. Apply Review Gates

### Existing API and Redundancy

- Complete the interface inventory and Novelty Evidence table.
- Compare semantics, not names, with current helpers and passes.
- Remove unused parameters, duplicate checks, one-use wrappers, and dead state
  unless they enforce a documented boundary.
- Prefer established pass-manager flags and IR helpers over manual replicas.

### Correctness and Legality

- Validate every assumed tree/GIMPLE/RTL kind before casting or dereferencing.
- Do not assume `SSA_NAME_VAR`, a defining statement, an assignment lhs, or a
  base object has a particular form unless current invariants prove it.
- Check virtual PHIs, VDEF/VUSE, aliases, volatile accesses, side effects,
  trapping behavior, overflow rules, control dependence, and loop-carried
  dependence where relevant.
- Cover abnormal and EH edges, irreducible or multi-exit loops, indirect calls,
  recursion, LTO stages, target modes, and ISA guards as applicable.
- Check deterministic output when pointer-keyed maps or sets affect traversal.

### SSA, CFG, and Analysis State

- Verify iterator validity and CFG edge updates after each transformation.
- Prefer the pass manager's TODO and property mechanisms when they provide the
  required SSA update, cleanup, or verification.
- Identify analyses invalidated by the patch and where they are recomputed.
- Run focused dumps or checking builds when structural reasoning is uncertain.

### Resource Lifetime

- Trace ownership across every exit, including early returns and failure paths.
- Check allocations returned by loop, data-reference, bitmap, vector, and hash
  APIs against their current ownership contract.
- Prefer established RAII types such as `auto_vec`, `auto_delete_vec`, and
  `auto_bitmap` when their semantics fit.

### Tests

- Require positive, negative, boundary, and unsupported cases as applicable.
- Prove that test options actually enable and reach the changed pass.
- Use dump counts when mere pattern presence would miss over-optimization.
- Avoid undefined behavior, dead computations, unstable floating comparisons,
  and uninitialized values in the oracle.
- Check target selectors, unsupported-target behavior, reduced ICE regressions,
  runtime results, and bootstrap or testsuite scope appropriate to the risk.

### Performance and Cost Models

- Look for repeated whole-function or whole-loop scans and repeated dominance,
  SSA, or alias computations in hot compiler paths.
- Check both compile-time cost and generated-code performance.
- Require benchmark evidence for new heuristics. Prefer target hooks, cost
  models, options, or `--param` over unexplained constants.

### Interface, Build, Diagnostics, and Style

- Keep file-local declarations `static`; put shared declarations in the proper
  header and avoid nullable defaults that the implementation dereferences.
- Review configure/build paths and generated files for supported configurations.
- Make dump output actionable and use the established dump classification.
- Apply current GCC formatting, naming, comments, documentation, and patch
  decomposition conventions after behavioral review.

## 5. Report Findings

Lead with actionable findings ordered by severity. Each finding must include:

- current file and line evidence;
- the violated invariant or concrete failure mode;
- why existing tests or guards do not cover it;
- a focused repair direction and, where useful, a test that exposes it.

Do not turn a historical preference into a finding. Do not report a possible
API reuse until the candidate's current contract has been compared with the new
code. If no actionable issue remains, say so and list residual test or platform
risk separately.
