# optimization_profitability

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-4E96A857B3D0F88C` - Keep unroll eligibility within the proven loop form

- Lifecycle: `active`; kind: `case_lesson`; generality: `subsystem`; enforcement: `Required review gate for the transformation's current preconditions and profitability boundary.`.
- Judgment: A nested-loop versioning and complete-unroll matcher should admit only loop forms whose initialization, step, dependency, and post-versioning trip counts have been demonstrated; broader affine forms require their own bound and profitability checks.
- Reviewer intent: Prevent speculative broadening of a versioning-and-unrolling matcher beyond loop forms with demonstrably small post-specialization trip counts.
- Desired quality: Conservative, auditable eligibility that makes the transformation predictable and controls unnecessary versioning and code growth.
- Rationale: Making a bound computable does not make it small, and versioning does not make unrelated initial values constant. Broad matching can therefore select loops that still cannot be completely unrolled or that would grow excessively. Historical evidence is inconsistent about one numeric lower-bound value, and no exact current upstream matcher was found, so the reusable lesson is to make the supported form explicit rather than canonizing that disputed literal.
- Scope: Candidate selection for nested-loop versioning intended to enable complete unrolling; excludes unrelated loop optimizations and independently proven generalized forms.
- Applies by paths: `hcc1/tree-*.cc`, `hcc1/tree-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `affine_iv`
- Applies by change_kinds: `implementation`
- Checks:
  - Write down the supported outer and inner induction forms, including each initial value, step, exit operand, and cross-loop dependency, and compare every matcher predicate with that contract.
  - Prove that versioning makes both relevant trip counts constant and acceptable under an existing unroll or code-growth limit; otherwise retain the narrower demonstrated form.
  - Add negative tests for a dynamic initial value, an unrelated runtime endpoint, and a rapidly growing expression derived from the enclosing induction value; verify that none selects the transformation.
  - Compare implementation predicates, comments, and tests for agreement on the supported initial value and resolve any numeric mismatch before approval.
- Counterexamples:
  - A broader matcher is supportable when dedicated range and cost analysis proves acceptable post-versioning trip counts and positive, boundary, and rejection tests cover the new forms.
  - An optimization that does not require complete unrolling need not inherit this exact eligibility boundary.
- Taste dimensions: `explicit_invariants`, `focused_patches`, `test_oracle_quality`
- Source intents: `hgcc-plugin:63219:899fbb7f_d3262f9c`
- Related cards: `HG-EXP-502C92CFA99D01A2`, `HG-EXP-88897A7F94DE73F3`, `HG-EXP-CA06C191ACCEC3DF`, `HG-EXP-D832CAEB453765D3`

## `HG-EXP-864AB9C7FD5FEB17` - Assess aggregate profitability when loop-local choices become global

- Lifecycle: `conflicted`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Raise as a substantive profitability concern; it may remain nonblocking only when legality is unaffected and the missing aggregate assessment is explicitly bounded as follow-up work.`.
- Judgment: When per-loop heuristics update one transformation-wide set of fields, review whether the combined choice is profitable across the affected loops; a missing aggregate assessment may be deferred only as an explicit, bounded profitability follow-up.
- Reviewer intent: Ensure that a transformation-wide field choice reflects benefits and costs across affected loops when their local selection signals differ.
- Desired quality: A global field-selection decision justified by aggregate profitability evidence, without presenting deferred modeling work as implemented.
- Rationale: The supplied diff scans loops independently while recording candidates on shared field state, and the review thread describes loops that favor conflicting field subsets. Local thresholds therefore do not by themselves justify the combined transformation-wide choice. The author reported adding a follow-up marker for aggregate profitability work, but the supplied diff window does not verify that marker. The no-exact-hit record also does not establish a current implementation. This evidence concerns profitability, not transformation legality.
- Scope: Structure-field transformations in which loop-local nominations feed a shared field-selection decision and affected loops can favor different subsets.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `LOOP`
- Applies by keywords: `peeling_candidate`, `peeling_count`, `loops_list`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Trace how each loop's observations update shared candidate state and determine whether nominations from other loops can override a loop-local rejection.
  - Inspect or construct a divergent-access case in which affected loops nominate different overlapping subsets, then determine the final transformation-wide field set.
  - Identify the aggregate benefit-versus-cost evidence for the combined choice, including costs borne by loops that did not locally favor it.
  - If aggregate assessment is deferred, verify that the diff itself records the conflicting multi-loop scenario and the missing profitability decision.
  - Confirm that any deferral is profitability-only and that the patch does not describe an absent cost model or follow-up marker as implemented.
- Counterexamples:
  - A transformation whose field decisions remain local to each loop does not create this cross-loop aggregation concern.
  - When all affected loops provide consistent selection signals, the evidenced contradictory-signal concern is absent.
  - A patch that already evaluates the combined choice across affected loops does not need a deferral-specific follow-up.
  - An unresolved transformation-legality condition cannot be accepted or deferred under this profitability lesson.
- Taste dimensions: `evidence_for_cost_decisions`
- Source intents: `hgcc-plugin:63228:680fd231_4434db02`
- Related cards: `HG-EXP-00B2DA45F1DE0856`, `HG-EXP-0536E42A85AE5841`, `HG-EXP-72CE2629D86FC133`, `HG-EXP-FC1067F9CA074FF4`
- Conflicting cards: `HG-EXP-D590E32DEC259CBD`
