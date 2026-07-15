# tests_validation

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-0028CF2DFB157AF0` - Substantiate issue identifiers attached to regression tests

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Conditional: substantiate or remove issue attribution only when the patch claims that relationship.`.
- Judgment: Before attaching a tracked-issue identifier to a test, verify that the test exercises the issue's defining preconditions and failure; nearby pass coverage or general safety coverage is not sufficient.
- Reviewer intent: Prevent test metadata from claiming coverage of a tracked failure that the test does not reproduce.
- Desired quality: Issue traceability accurately describes the failure mode exercised by each regression test.
- Rationale: Unsupported attribution creates false confidence that the original failure is protected. GCC testsuite guidance describes test mechanics and strong oracles, but the frozen source search found no exact test or plugin hit and cannot establish the historical issue-to-test relationship.
- Scope: Plugin IPA tests proposed as evidence for a specific tracked failure, especially failures dependent on LTO stage transitions or CFG mutation.
- Applies by paths: `testsuite/g++.dg/hcc1/ipa/*.C`, `testsuite/g++.dg/hcc1/ipa/ipa-if-combine-20.C`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `IPA`, `LTO`, `TESTSUITE`
- Applies by keywords: `Jira`, `dg-do`, `dg-options`
- Applies by change_kinds: `test`
- Checks:
  - List the tracked issue's necessary configuration, stage ordering, state transition, and observed failure, then map each item to concrete test setup and oracle evidence.
  - Run the test on a known affected revision and a fixed revision when available; confirm that the oracle distinguishes the two for the claimed failure.
  - If reproduction cannot be demonstrated, remove the issue attribution or describe the test narrowly as safety or coverage validation.
- Counterexamples:
  - A test that reaches the same IPA pass but never creates the issue's inter-stage CFG state may be useful coverage without being an issue regression test.
  - A broad safety test does not need an issue identifier when its description makes no claim about that issue.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc-plugin:64215:12d9bf1f_49af5f79`
- Related cards: `HG-EXP-3063744945BE3435`, `HG-EXP-5B2C07E388685A99`, `HG-EXP-8C4766F978E4A8CD`

## `HG-EXP-02FDFA346271FD86` - Keep post-call rejection observations live

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Treat the negative oracle as invalid until the post-call observation is demonstrably live in optimized IR.`.
- Judgment: When a negative optimization test depends on observing an argument after the candidate call, make the observed value affect behavior that remains visible after optimization.
- Reviewer intent: Preserve the post-call observation that is supposed to prohibit promotion so dead-code elimination cannot turn the negative test into a positive scenario.
- Desired quality: A negative optimization test should retain the live data dependence that distinguishes the prohibited post-call-use case.
- Rationale: An unused post-call copy can be deleted, erasing the dependence that should block promotion. The remaining test can then exercise a permitted case while retaining a misleading negative oracle.
- Scope: Negative C++ reference-argument-promotion tests in which a post-call read is intended to prohibit promotion but its copied value is otherwise unused. The frozen upstream implementation search produced no exact API hit and does not establish current upstream behavior.
- Applies by paths: `plugin/testsuite/g++.dg/hcc1/tree-ssa/*reference-argument-promotion*.C`, `plugin/testsuite/g++.dg/hcc1/tree-ssa/tree-reference-argument-promotion-neg-6.C`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `dg-final`, `scan-tree-dump-not`
- Applies by change_kinds: `test`
- Checks:
  - Trace the post-call load or copy to an observable branch, return value, or externally visible store.
  - Inspect optimized GIMPLE and verify that both the post-call read and its consuming use survive before the tested transformation runs.
  - Run the targeted test and confirm that the negative oracle is tied to the surviving post-call dependence rather than another eligibility blocker.
- Counterexamples:
  - No added use is needed when the post-call value already affects observable behavior.
  - This judgment does not apply when removing the post-call observation is intentionally under test.
  - Assigning the observed value to another unused temporary does not make the dependence live.
- Taste dimensions: `test_oracle_quality`
- Source intents: `hgcc:60155:a788861c_7bd1d22b`
- Related cards: `HG-EXP-30FE5190FA4456AD`, `HG-EXP-4AA804DBD554C29D`, `HG-EXP-BD1A9988F6221015`, `HG-EXP-CE5AC33777347511`

## `HG-EXP-0B4717A1B2B7A577` - Define inputs that feed dump-test oracles

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Blocking when an uninitialized read feeds the computation used by the dump oracle; the choice between local initialization and guaranteed static initialization is not prescribed.`.
- Judgment: In a compile-only optimization test that scans a dump for a loop transformation, initialize every automatic object read by the relevant computation before its first read; explicit local initialization and guaranteed static initialization are both valid remedies.
- Reviewer intent: Ensure that uninitialized automatic inputs cannot invalidate the loop computation inspected by an optimization dump oracle.
- Desired quality: A semantically defined test computation whose dump result reflects the intended optimization.
- Rationale: An uninitialized read in the computation under inspection can let optimization remove or reshape that computation for reasons unrelated to the transformation the test intends to observe. The evidence supports correcting those oracle-relevant reads, but does not establish mandatory diagnostic sweeps, pass-on versus pass-off comparisons, or global storage as the required fix.
- Scope: C tree-SSA compile tests whose dump scan depends on preserving or transforming a loop computation that reads automatic test data.
- Applies by paths: `gcc/testsuite/gcc.dg/tree-ssa/*.c`, `gcc/testsuite/gcc.dg/tree-ssa/tensor-hoist.c`
- Applies by languages: `c`
- Applies by ir: `GIMPLE`, `TESTSUITE`
- Applies by keywords: `scan-tree-dump-times`, `dg-final`
- Applies by change_kinds: `test`
- Checks:
  - Start from the loop or expression whose transformation the dump scan is intended to recognize, and trace its inputs to find automatic objects read before any initializing write.
  - For each oracle-relevant uninitialized read, verify that the patch supplies a defined value through explicit initialization or storage with guaranteed initialization.
  - Confirm that the initialization correction leaves the intended computation and dump assertion in place.
- Counterexamples:
  - A local input assigned on every path before the relevant loop does not need to be moved to static storage.
  - An uninitialized declaration that is never read by the computation used for the dump oracle does not trigger this lesson.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:59832:734a4164_d37f0fd1`
- Related cards: `HG-EXP-28A8C062D2BBADE3`, `HG-EXP-4F7AD577D4687B10`, `HG-EXP-71A62B5137CC7209`, `HG-EXP-7C0987BAE2CE9273`, `HG-EXP-90C757666DB36B10`, `HG-EXP-AF03E27CC58760CB`, `HG-EXP-C9C7298B254994CF`

## `HG-EXP-154990E6BC592825` - Make regression oracles distinguish offset variants

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `correctness follow-up; blocking when claimed coverage cannot detect the mismatch`.
- Judgment: A regression claiming coverage of distinct constant-offset variants should drive each distinct matcher path and use an oracle that distinguishes their resulting values; shared coverage is sufficient only when the variants are proven to use the same parameterized path.
- Reviewer intent: Ensure regression coverage would fail when one matcher branch substitutes another branch's constant instead of merely showing that the pass ran.
- Desired quality: Branch-sensitive regression tests with independent oracles for every supported offset variant.
- Rationale: A wrong replacement constant surviving existing validation indicates that the affected branch was not reached or that the oracle could not distinguish the variants. The current-source record contains no exact upstream implementation hit, so it does not verify present coverage for the project-specific pass.
- Scope: Regression coverage associated with constant-offset branches in a plugin modulo-elimination transformation; excludes variants proven equivalent through one parameterized implementation and cases not claimed as supported.
- Applies by paths: `plugin/hcc1/tree-mod-elimination.cc`, `plugin/**/tree-*-elimination.cc`
- Applies by languages: `c`, `c++`
- Applies by ir: `GIMPLE`, `SSA`, `TESTSUITE`
- Applies by keywords: `MOD_EXPR`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Map each test input to the matcher branch it reaches and verify that test options enable the changed pass before another optimization removes the distinguishing expression.
  - For every supported offset, use a runtime result, dump assertion, or other expected value that differs when a neighboring offset is substituted.
  - Perform a local mutation by replacing the branch's constant with a neighboring supported value and confirm that the claimed regression fails; if it does not, strengthen the trigger or oracle.
- Counterexamples:
  - A table-driven test can cover several variants without duplicate files when each row reaches the shared parameterized path and has a distinct expected result.
  - No separate regression is required for a syntactic variant proven equivalent through the same matcher and replacement parameter, provided the proof and existing oracle cover it.
- Taste dimensions: `test_oracle_quality`, `explicit_invariants`
- Source intents: `hgcc:61273:0f5f9c85_9bdb5ebb`
- Related cards: `HG-EXP-36BE509DB3EE4A4D`, `HG-EXP-41B75A7113AD1362`, `HG-EXP-71A62B5137CC7209`, `HG-EXP-BD1A9988F6221015`

## `HG-EXP-19E3AB87509831F1` - Make Positive Profitability Tests Reach the Intended Transformation

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Review-blocking for a test that explicitly claims positive transformation coverage once current dumps demonstrate profitability rejection; specific parameter values remain test-local and evidence-dependent.`.
- Judgment: For a positive loop-parallelization regression with a fixed workload, configure test-only profitability inputs so the intended transformation is reachable; do not report cost-model rejection as a feature failure.
- Reviewer intent: Prevent a positive loop-parallelization regression from stopping at the profitability gate before it exercises the transformation it claims to cover.
- Desired quality: A deterministic positive test whose fixed workload and test-only cost settings make the intended optimization reachable.
- Rationale: If profitability rejects the loop first, the transformation oracle is absent and the test can report a false feature failure. The exact accepted setting is unavailable, and frozen upstream verification found no exact project API, so reviewers should derive values from the current local cost model rather than copy a historical parameter value.
- Scope: Positive fixed-trip-count loop-parallelization tests whose requested parallelism or minimum-work setting controls whether the profitability gate reaches the transformation.
- Applies by paths: `plugin/testsuite/gcc.dg/hcc1/alp/auto-loop-parallelize-25.c`, `plugin/testsuite/gcc.dg/hcc1/alp/auto-loop-parallelize-*.c`
- Applies by languages: `c`, `gcc-option`
- Applies by ir: `LOOP`, `TESTSUITE`
- Applies by keywords: `dg-options`
- Applies by change_kinds: `test`, `option`
- Checks:
  - Read the fixed trip count and all test options controlling requested parallelism or minimum work, then calculate whether the workload satisfies the current profitability threshold.
  - Run the focused test with the relevant optimization dump enabled and verify that execution reaches the transformation rather than ending with a profitability rejection.
  - Change only the proposed test-only cost input and confirm that the positive transformation oracle changes as expected without changing program semantics.
  - Confirm from the test name, directives, and assertions that the case is intended to be positive rather than coverage of cost-model rejection.
- Counterexamples:
  - A negative profitability test intentionally verifies that an otherwise legal loop is rejected for insufficient work.
  - A variable-workload test without a stable threshold does not justify forcing arbitrary parameters merely to obtain a transformation.
  - Production defaults must not be inferred from values chosen solely to make a deterministic regression reach its target path.
- Taste dimensions: `deterministic_configuration`, `evidence_for_cost_decisions`, `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:60141:c8826c42_f7ed9567`
- Related cards: `HG-EXP-6F38D2D61449E06B`, `HG-EXP-71A62B5137CC7209`, `HG-EXP-A0B643105EACD4BE`, `HG-EXP-AF03E27CC58760CB`, `HG-EXP-C4AC2E2B056A678A`

## `HG-EXP-1C60585CE6ABD98F` - Make Executable Optimization Tests Fail on Wrong Results

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Review-blocking when a run test has a deterministic result but no active failure path; not a requirement to convert compile-only or inherently nondeterministic tests into run tests.`.
- Judgment: When an executable optimization test computes a deterministic expected result, make a mismatch observable to the harness through failure status; a dump scan showing that the transformation ran is not a semantic correctness oracle.
- Reviewer intent: Ensure an executable optimization regression detects semantic miscompilation rather than merely showing that a transformation ran.
- Desired quality: A run test with an active deterministic result oracle in addition to any transformation-activity assertion.
- Rationale: A transformation can run and still compute the wrong value. If the result assertion is disabled, printed output may be incorrect while the program exits successfully. The post-fix source and exact project API were not found in current verification, so this lesson is limited to the evidenced run-test shape, while general testsuite guidance supports independent runtime and transformation oracles.
- Scope: Executable struct-transformation regressions that compute a deterministic result while also scanning optimization activity.
- Applies by paths: `gcc/testsuite/gcc.dg/hcc1/struct/struct_split-bug1.c`, `gcc/testsuite/gcc.dg/hcc1/struct/struct_split-*.c`
- Applies by languages: `c`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `dg-do`, `assert`
- Applies by change_kinds: `test`
- Checks:
  - Confirm that the test is executed rather than compile-only and identify the deterministic expected result it computes.
  - Trace the computed result to an active assertion, abort, or nonzero return path that the harness recognizes as failure.
  - Temporarily force a mismatch in the expected result and run the focused test; the harness must report failure.
  - Verify independently that the dump oracle observes transformation activity and the runtime oracle observes program semantics.
  - Check that the runtime computation is live, deterministic, and free of undefined behavior that could invalidate the oracle.
- Counterexamples:
  - A compile-only test cannot use a runtime assertion and needs an appropriate compile-time or dump oracle instead.
  - A test with no stable expected result does not justify inventing a brittle runtime assertion.
  - A narrowly scoped transformation-selection test may rely on a dump oracle when semantic correctness is already covered by a separate executable regression.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`, `semantic_validation`
- Source intents: `hgcc:60147:43fd6543_c66de42a`
- Related cards: `HG-EXP-1D33E521BDE2B315`, `HG-EXP-5B2C07E388685A99`, `HG-EXP-B73BA1F6173069D8`, `HG-EXP-BEEA14F49F41669D`

## `HG-EXP-1C9A9E5B8E06558A` - Prove the intended optimization trigger survives earlier passes

- Lifecycle: `active`; kind: `invariant`; generality: `gcc_domain`; enforcement: `Substantive test-validity requirement: require IR or equivalent compiler evidence that the named trigger reaches the target pass. Do not prescribe a particular option when another reliable mechanism proves it.`.
- Judgment: A regression test must demonstrate that its input reaches the optimization under test with the claimed dynamic properties intact; control or verify earlier folding whenever it could erase the trigger.
- Reviewer intent: Ensure that earlier interprocedural optimization cannot erase the dynamic scenario before the pass under test observes it.
- Desired quality: Regression tests whose compiled IR genuinely exercises the behavior claimed by the test.
- Rationale: A downstream dump pattern can still appear after an earlier pass has replaced dynamic arguments with constants, giving false confidence about support for expression-based bounds. Authoritative review guidance requires test options to reach the changed pass. The no-exact-hit record does not establish that current IPA performs the historical fold, so the invariant concerns test construction rather than a particular current implementation.
- Scope: Optimization regression tests in which LTO or IPA can fold arguments before the pass responsible for dynamic loop-bound handling.
- Applies by paths: `plugin/testsuite/gfortran.dg/hcc1/ipa/ipa-heap-array-elimination-13.f90`, `plugin/testsuite/gfortran.dg/**/*.f90`
- Applies by languages: `none`
- Applies by ir: `GIMPLE`, `IPA`, `LOOP`, `LTO`, `TESTSUITE`
- Applies by keywords: `-fno-ipa-cp`, `dg-options`
- Applies by change_kinds: `test`
- Checks:
  - Compile with the exact harness options and inspect a dump immediately before the target optimization; verify that the relevant bounds remain nonconstant parameters or SSA values.
  - Repeat without the pass-control option to determine whether an earlier pass can erase the trigger; if an option is added, verify that it does not disable the optimization being tested.
  - Create or inspect a constant-bound negative control and verify that the oracle or dump assertions distinguish it from the intended dynamic case.
- Counterexamples:
  - The test is explicitly intended to cover constant bounds or interprocedural constant propagation itself.
  - A pre-pass dump independently proves that the values remain dynamic under every tested option, making an additional pass-disable option redundant.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:59472:5248e0b5_a5643a63`
- Related cards: `HG-EXP-28A8C062D2BBADE3`, `HG-EXP-61E1FCEE09FA6CBC`, `HG-EXP-71A62B5137CC7209`, `HG-EXP-80F22803BFDC5DD6`, `HG-EXP-AF03E27CC58760CB`

## `HG-EXP-1CB648D50FB7ACA5` - Remove subsumed dump-scan assertions

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Minor cleanup; request removal only after establishing that the complete oracle conditions are equivalent.`.
- Judgment: Under identical effective test conditions, a positive exact-count \`scan-rtl-dump-times\` assertion subsumes an otherwise identical \`scan-rtl-dump\` presence assertion; retain both only when they differ in pattern, dump, selector, or intended property.
- Reviewer intent: Keep regression tests minimal by ensuring that every dump-scan directive establishes a distinct property.
- Desired quality: Nonduplicative test oracles with clear, independently useful failure signals.
- Rationale: A strictly positive exact count already proves presence. Repeating the weaker check adds maintenance and failure noise and can drift when the regex or dump name changes, but differing target conditions or deliberately non-counting oracles are not redundant.
- Scope: Target-specific C++ regression tests containing presence and positive exact-count RTL dump scans for the same effective oracle.
- Applies by paths: `gcc/testsuite/g++.target/i386/align-loop.cc`, `gcc/testsuite/g++.target/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `RTL`, `TESTSUITE`
- Applies by keywords: `scan-rtl-dump`, `scan-rtl-dump-times`
- Applies by change_kinds: `test`
- Checks:
  - Compare the two directives' regexes, dump names, target selectors, options, expected-failure conditions, and cleanup phase.
  - Confirm that the \`scan-rtl-dump-times\` count is strictly positive and therefore establishes presence.
  - Remove the weaker duplicate and run the focused testsuite case, confirming that the exact-count oracle remains active and the result is unchanged.
  - Because the frozen upstream search found no exact API hit, confirm current directive semantics from the affected testsuite context rather than treating that search result as proof.
- Counterexamples:
  - The directives scan different regexes or different RTL dump passes.
  - The directives apply under different target selectors, options, or expected-failure conditions.
  - A presence-only check is intentionally used because the exact count is unstable; in that case the count assertion, not the presence assertion, requires justification.
  - A zero-count assertion proves absence and cannot subsume a positive presence check.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`, `test_oracle_quality`
- Source intents: `hgcc:60757:25f38f5a_eff2b5e4`
- Related cards: `HG-EXP-5D65D204012CD306`, `HG-EXP-6DC956A28FDD7806`, `HG-EXP-BF639B09F80617D3`

## `HG-EXP-1D33E521BDE2B315` - Keep Test Descriptions Aligned with Executable Oracles

- Lifecycle: `active`; kind: `invariant`; generality: `case_specific`; enforcement: `Required documentation correction when prose makes a stale or unsupported coverage claim; the exact replacement wording remains the author's choice.`.
- Judgment: A DejaGNU test description must claim only behavior supported by its directives and observable oracle; copied or repurposed prose that names another feature or unsupported execution, option, or final check must be removed or corrected.
- Reviewer intent: Ensure regression-test prose states only the feature, execution mode, options, and results that the test directives and observable oracle establish.
- Desired quality: Trustworthy, self-describing tests whose prose, directives, and oracle describe the same regression.
- Rationale: Stale descriptions overstate regression protection, misdirect maintenance, and can conceal missing coverage by claiming checks the harness never performs. No exact current-source hit verifies the historical tests, but authoritative testsuite guidance supports the boundary between compile, run, and final-scan oracles.
- Scope: New, copied, or repurposed C regression tests in GCC or plugin DejaGNU testsuites that contain human-readable purpose descriptions and harness directives.
- Applies by paths: `gcc/testsuite/**/*.c`, `jira-956-2.c`, `plugin/testsuite/**/*.c`, `plugin/testsuite/gcc.dg/hcc1/struct/jira-956-1.c`
- Applies by languages: `c`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `dg-do`, `dg-final`, `dg-options`, `ipa-struct-reorg`
- Applies by change_kinds: `documentation`, `new_file`, `test`
- Checks:
  - Read \`dg-do\` and classify the test as compile, assemble, link, or run.
  - Map every prose claim about the feature, execution mode, options, and expected result to a concrete directive, assertion, diagnostic, dump scan, or assembler scan.
  - List every \`dg-final\` scan and runtime assertion, and compare \`dg-do\`, \`dg-options\`, and \`dg-final\` with words such as compile, run, execute, optimize, or scan in the description.
  - Search copied or repurposed descriptions for unrelated pass, bug, feature, or test names and verify that every retained name is intentional.
  - For a compile-only test without another assertion, describe only successful compilation, expected diagnostics, or absence of an internal compiler error; remove unsupported runtime or optimization claims.
  - Run the targeted test in its declared mode and confirm that every retained claim has an evaluated oracle that would fail if the claimed behavior regressed.
- Counterexamples:
  - A \`dg-do run\` test with a runtime result check can accurately claim execution behavior.
  - A stable \`dg-final\` dump or assembler scan can support the corresponding optimization-output claim.
  - A compile-only test can accurately claim diagnostic behavior or absence of an internal compiler error when compilation status is the oracle.
  - A reused template header is acceptable when every retained feature name and directive description remains accurate.
  - A clearly labeled provenance note may mention a reproducer's source without claiming that the old feature is what the test covers.
- Taste dimensions: `honest_coverage_claims`, `test_oracle_quality`
- Source intents: `hgcc:60118:59a0e173_a099f725`, `hgcc:60241:016ebb02_7aa2fe53`
- Related cards: `HG-EXP-1C60585CE6ABD98F`, `HG-EXP-24D0BD6E326BA25E`, `HG-EXP-28937444547CAB98`, `HG-EXP-28A8C062D2BBADE3`, `HG-EXP-291C3CD475456283`, `HG-EXP-3063744945BE3435`, `HG-EXP-4277C36793756A41`, `HG-EXP-4ECA1529B61494E5`, `HG-EXP-58DED39E0E317766`, `HG-EXP-AF03E27CC58760CB`, `HG-EXP-D04F9425C620335C`, `HG-EXP-E08F3F92E6C6CAE3`, `HG-EXP-EFE808397F7FA399`, `HG-EXP-F9AF624670F29909`

## `HG-EXP-1D8647A26C2AFC7E` - Test the first over-budget cost boundary

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `recommended negative-boundary coverage`.
- Judgment: When a finite cost threshold gates a transformation, include an otherwise eligible candidate whose relevant measured cost is strictly above the limit and assert that the transformation does not occur.
- Reviewer intent: Prove that a finite transformation-cost ceiling is enforced rather than ignored or applied with an off-by-one error.
- Desired quality: A negative boundary test that rejects an otherwise eligible candidate solely because its measured cost exceeds the configured limit.
- Rationale: Positive or effectively unlimited configurations can continue passing when the threshold is ignored. A deliberately over-budget candidate makes the upper-bound decision observable.
- Scope: C++ plugin IPA tests for a finite numeric threshold where the relevant inner-branch access count exceeds the configured value. The reported added case is absent and the current-source record is only a no-exact-hit limitation, so this card does not assert a current option name or cost formula.
- Applies by paths: `plugin/testsuite/g++.dg/hcc1/ipa/ipa-if-combine-*.C`, `plugin/testsuite/g++.dg/hcc1/ipa/ipa-if-combine-8.C`
- Applies by languages: `c++`, `gcc-option`
- Applies by ir: `IPA`
- Applies by keywords: `dg-options`, `scan-tree-dump-not`
- Applies by change_kinds: `test`, `option`
- Checks:
  - Derive the candidate's relevant inner-branch access count from the pass's accounting rules and configure a finite limit one unit below that count.
  - Demonstrate that the same candidate transforms under a permissive limit so that a no-transform result cannot be attributed to unrelated ineligibility.
  - Use a negative dump oracle or an exact zero count to fail if the over-budget candidate is transformed.
  - Check an at-limit case in the same test family, when available, so the inclusive or exclusive boundary is observable rather than assumed.
- Counterexamples:
  - Default or effectively unlimited operation does not exercise enforcement of a finite upper bound.
  - A candidate already illegal because of unsupported control flow or data dependence cannot prove that cost alone caused rejection.
- Taste dimensions: `deterministic_configuration`, `evidence_for_cost_decisions`, `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:61069:ba81cc4a_a9bf6151`
- Related cards: `HG-EXP-633AD5162F5F33B8`, `HG-EXP-80F22803BFDC5DD6`, `HG-EXP-A636C5206611577F`, `HG-EXP-FDD6036F6610EDA9`

## `HG-EXP-224865EE44A1D3F1` - Exercise data dependencies around branch transformations

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `exploratory coverage request`.
- Judgment: For a branch transformation whose legality depends on value flow, cover dependent computations before, within, and after the candidate region and verify both that the pass acts and that the runtime result remains correct.
- Reviewer intent: Make transformation coverage expose stale-value, reordering, and missed-opportunity errors by exercising related state before, within, and after the candidate branch region.
- Desired quality: A dependency-sensitive test that proves both legal optimization and preservation of the program result.
- Rationale: A dump-only success case can miss stale reads, reordered updates, or changed return values, while a result-only case can pass without showing that the intended transformation was exercised.
- Scope: Run-capable C++ plugin IPA branch-combination tests in which values updated or consumed around nested branches participate in the transformation. The reported companion test is absent, the illustrative expression was not type-correct, and current-source verification found no exact project-specific API; transfer only the dependency topology, not that fragment.
- Applies by paths: `plugin/testsuite/g++.dg/hcc1/ipa/ipa-if-combine-*.C`, `plugin/testsuite/g++.dg/hcc1/ipa/ipa-if-combine-14.C`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `CFG`, `SSA`
- Applies by keywords: `dg-do`, `dg-final`
- Applies by change_kinds: `test`
- Checks:
  - Draw the SSA def-use chain for each value participating in the nested branches and identify the relevant definitions or uses before, within, and after the candidate region.
  - Confirm the test contains dependency-bearing computations in each intended position rather than unrelated arithmetic placed nearby.
  - Run the test with the transformation enabled and check an active runtime oracle derived independently from the source semantics.
  - Inspect the pass dump or diagnostic oracle and confirm that the intended candidate was transformed, not merely that the program returned the expected value.
- Counterexamples:
  - Arithmetic on independent values with no def-use, memory, or control dependence on the candidate region does not establish dependency-sensitive coverage.
  - A compile-only applicability test without a stable runtime result is not required to invent a semantic oracle, though it also does not satisfy this lesson.
- Taste dimensions: `test_oracle_quality`, `explicit_invariants`
- Source intents: `hgcc:61069:b4f1a3e8_b26f36aa`
- Related cards: `HG-EXP-7CCF6015FB43D936`, `HG-EXP-A636C5206611577F`, `HG-EXP-EF6B2F86D41BEB3D`

## `HG-EXP-24D0BD6E326BA25E` - Match dump regex structure to the exercised group shape

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required expectation correction after the current dump line and input-to-slot mapping are established.`.
- Judgment: Encode the expected number and order of populated and empty group slots in a dump regex; do not accept a neighboring shape merely because it contains similar loop text.
- Reviewer intent: Ensure a dump assertion describes the actual ordered composition of the loop group exercised by the test.
- Desired quality: A diagnostic oracle that distinguishes the intended group shape from nearby but materially different shapes.
- Rationale: A structurally mismatched regex can reject correct output or establish the wrong grouping behavior as the test contract. No exact current-source hit verifies the historical dump syntax, so reviewers must inspect the current emitted line before prescribing its escaping or spelling.
- Scope: Loop-group tiling dump tests that represent one populated loop position followed by two empty positions in each asserted group.
- Applies by paths: `gcc/testsuite/gcc.dg/tree-ssa/loop-group-tile-3.c`, `gcc/testsuite/gcc.dg/tree-ssa/loop-group-tile-*.c`
- Applies by languages: `c`
- Applies by ir: `DIAGNOSTICS`, `GIMPLE`, `LOOP`, `LTO`, `SSA`, `TESTSUITE`
- Applies by keywords: `scan-ltrans-tree-dump-times`, `null`
- Applies by change_kinds: `test`
- Checks:
  - Generate the selected dump with the test's existing options and capture the complete group-description line.
  - Map each emitted group position to the test input and label it as a loop entry or an empty slot.
  - Test the DejaGnu regex against the intended line and against nearby wrong shapes; require it to accept only the intended structural shape.
  - Verify the occurrence directive separately so correcting slot order does not silently weaken the expected count.
- Counterexamples:
  - A test containing two actual tiled loops followed by one empty slot should retain that two-loop shape.
  - Ignoring unstable SSA versions or incidental whitespace is appropriate when the regex still fixes the semantically relevant slot count and order.
- Taste dimensions: `diagnostic_precision`, `test_oracle_quality`
- Source intents: `hgcc:59627:4a17d0d9_28754d29`
- Related cards: `HG-EXP-1D33E521BDE2B315`, `HG-EXP-945F51B2A74CA0FA`, `HG-EXP-A0325270B649958D`, `HG-EXP-B73BA1F6173069D8`

## `HG-EXP-275B4237D29B9DF0` - Pair Reproducible Optimization Fixes with Regression Coverage

- Lifecycle: `active`; kind: `invariant`; generality: `subsystem`; enforcement: `required_when_applicable`.
- Judgment: A behavior-changing fix to the mod-elimination optimization with a reproducible failure should include focused regression coverage in the same change unless an existing test already exercises the corrected behavior with an equivalent oracle.
- Reviewer intent: Require a reproducible behavior fix to carry reviewable evidence of the correction and durable protection against recurrence.
- Desired quality: Focused regression coverage whose oracle demonstrates the fix and continues to exercise the affected optimization.
- Rationale: Without a test that fails before the correction and passes afterward, reviewers cannot directly demonstrate the behavioral fix and later changes can reintroduce it unnoticed. General GCC testing guidance supports adding tests for behavioral changes, but the frozen source search returned only a no-exact-hit limitation and does not establish whether this particular subsystem or reproducer exists upstream.
- Scope: Reproducible behavioral fixes in the tree mod-elimination optimization. It excludes changes without testable behavior and changes already protected by demonstrably equivalent focused coverage; the current-source no-hit is a limitation, not evidence that the behavior or test is absent.
- Applies by paths: `/PATCHSET_LEVEL`, `**/tree-mod-elimination.cc`, `gcc/tree-*.cc`, `gcc/testsuite/**/mod-elimination-*.c`
- Applies by languages: `c`, `c++`
- Applies by ir: `GIMPLE`, `TESTSUITE`
- Applies by keywords: `mod-elimination`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Identify the externally observable failure corrected by the implementation diff and map it to a new, modified, or explicitly cited existing testsuite case.
  - Run the focused test against the pre-fix and patched compilers and confirm that its oracle fails before the fix and passes afterward.
  - Inspect the test directives and options to confirm that they reach the changed optimization and distinguish the faulty result from the corrected result.
  - If no test is added, identify the exact existing test and demonstrate that its current oracle covers the same failure mode.
- Counterexamples:
  - A refactoring with no observable behavior change does not by itself require a new behavioral regression test.
  - A focused existing test is sufficient when its options and oracle already reproduce the failure and the reviewer can demonstrate the pre-fix failure.
  - A nominally related test is not sufficient when it reaches a different pass configuration or has an oracle incapable of detecting recurrence.
- Taste dimensions: `test_oracle_quality`, `focused_patches`
- Source intents: `hgcc:59891:e822982f_3dcb9d62`
- Related cards: `HG-EXP-507595F930D3C9BB`, `HG-EXP-BF639B09F80617D3`, `HG-EXP-EFE808397F7FA399`

## `HG-EXP-28937444547CAB98` - Do not make an unneeded dump message contractual

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required: delete only the narrowly evidenced assertion; treat deletion elsewhere as a review question until the intended contract is established`.
- Judgment: In a test whose intended contract does not include a particular outer-loop dump message, remove that one ranged scan assertion while leaving independent runtime and optimization checks unchanged.
- Reviewer intent: Prevent one unsupported dump-message expectation from becoming part of a test's contract while preserving independent runtime and optimization checks.
- Desired quality: A precise test oracle that checks only behavior intentionally required by the narrowly evidenced test case.
- Rationale: A dump scan makes a particular message, count, and source range contractual; if that requirement is unintended, it can cause a false failure even when the intended behavior succeeds. No reason for the historical deletion was preserved, and frozen upstream verification excluded the testsuite, so this card supports no broader conclusion about outer-loop messages or other tests.
- Scope: The same test shape: a ranged final assertion for one outer-loop parallelization message whose contractual role is unsupported by the test's documented purpose.
- Applies by paths: `plugin/testsuite/gcc.dg/hcc1/alp/auto-loop-parallelize-45.c`, `plugin/testsuite/gcc.dg/hcc1/alp/auto-loop-parallelize-*.c`
- Applies by languages: `c`
- Applies by ir: `DIAGNOSTICS`, `LOOP`, `TESTSUITE`
- Applies by keywords: `dg-final`
- Applies by change_kinds: `test`
- Checks:
  - Locate the ranged final scan for the outer-loop message and record the exact regular expression, count, and range it requires.
  - Compare that requirement with the test's documented purpose, source topology, runtime oracle, and remaining optimization assertions.
  - Verify that deleting the scan leaves an oracle that still distinguishes the intended success from under-optimization or a missing transformation.
  - Run the focused test, inspect the relevant dump, and confirm that the diff removes only the unsupported assertion.
- Counterexamples:
  - A test explicitly designed to require outer-loop selection and whose documented contract includes that dump message and count.
  - A dump assertion needed to distinguish a missing transformation from a runtime result that would pass for unrelated reasons.
- Taste dimensions: `diagnostic_precision`, `test_oracle_quality`
- Source intents: `hgcc:60141:132ba4de_5433a806`
- Related cards: `HG-EXP-1D33E521BDE2B315`, `HG-EXP-28A8C062D2BBADE3`, `HG-EXP-58DED39E0E317766`, `HG-EXP-E08F3F92E6C6CAE3`

## `HG-EXP-28A8C062D2BBADE3` - Keep Tested Structure Live Until the Intended Pass

- Lifecycle: `active`; kind: `invariant`; generality: `subsystem`; enforcement: `required`.
- Judgment: A test intended to exercise a later optimization pass must keep the relevant loop or computation live until that pass; give it a defined data-flow or observable role unless deletion is itself the behavior under test.
- Reviewer intent: Prevent an earlier optimization from deleting the program structure that a later-pass regression test claims to exercise.
- Desired quality: The relevant loop or computation reaches the intended optimization stage, and the test oracle fails when that scenario is not exercised.
- Rationale: A side-effect-free, unconsumed loop can disappear during earlier dead-code elimination, allowing the test to pass without covering the intended interaction. Authoritative testsuite guidance independently requires options to reach the changed pass and oracles to avoid dead computations.
- Scope: Tree-SSA loop-optimization tests containing side-effect-free or unconsumed constructs that must survive to a later pass. The captured historical revision still showed an empty loop despite acknowledgement, and frozen-source verification found no exact API hit; neither fact proves the current testcase was fixed. The broader invariant is supported only for tests whose stated oracle depends on pass reachability.
- Applies by paths: `plugin/testsuite/gcc.dg/hcc1/tree-ssa/loop-distribute-math-patterns-run-19.c`, `**/testsuite/**/tree-ssa/*.c`
- Applies by languages: `c`
- Applies by ir: `LOOP`, `SSA`, `TESTSUITE`
- Applies by keywords: `dg-do`, `dg-options`, `dg-final`
- Applies by change_kinds: `test`
- Checks:
  - Identify the optimization pass and the pipeline stage the testcase is intended to exercise from its directives and oracle.
  - Compile with an appropriate dump immediately before the intended pass and confirm that the relevant loop or computation is still present.
  - Trace the tested values through SSA uses to a defined observable result or other role that prevents premature deletion without changing the intended legality conditions.
  - Temporarily remove or bypass the relevant structure and confirm that the test oracle fails or otherwise detects loss of the scenario.
  - Run the focused testsuite case with the intended optimization options after establishing reachability.
- Counterexamples:
  - A test specifically checking dead-code or loop deletion should allow the construct to disappear and use an oracle that verifies that result.
  - No artificial work is needed when existing data flow already keeps the relevant structure live through the intended pass.
  - Adding a volatile access or unrelated side effect that changes transformation legality is not a valid way to preserve the original scenario.
- Taste dimensions: `explicit_invariants`, `pipeline_reachability`, `test_oracle_quality`
- Source intents: `hgcc:60127:5c85b517_6fe0c960`
- Related cards: `HG-EXP-0B4717A1B2B7A577`, `HG-EXP-1C9A9E5B8E06558A`, `HG-EXP-1D33E521BDE2B315`, `HG-EXP-28937444547CAB98`, `HG-EXP-71A62B5137CC7209`, `HG-EXP-AF03E27CC58760CB`

## `HG-EXP-2FD0B76AC530BE0C` - Exclude incidental exception control flow from focused tests

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Require the exception-disabling option when the test's stated isolation premise excludes exception handling and CFG evidence shows it may otherwise be introduced.`.
- Judgment: For a C++ optimization test whose intended eligibility path assumes no exception-handling regions, explicitly disable exceptions when calls can otherwise introduce those regions and exception behavior is outside the test's purpose.
- Reviewer intent: Keep exception-generated CFG regions from deciding a test whose intended subject is function-pointer handling.
- Desired quality: Feature tests should suppress unrelated compiler-generated control flow when the pass eligibility being tested assumes that control flow is absent.
- Rationale: Incidental exception edges can block a transformation or preserve an expected failure for reasons unrelated to the claimed feature, masking both support and regressions.
- Scope: C++ reference-argument-promotion tests for function-pointer calls where incidental exception-handling CFG can independently affect pass eligibility. The frozen upstream implementation search produced no exact API hit and does not confirm the plugin-specific eligibility rule.
- Applies by paths: `plugin/testsuite/g++.dg/hcc1/tree-ssa/*reference-argument-promotion*.C`, `plugin/testsuite/g++.dg/hcc1/tree-ssa/tree-reference-argument-promotion-10.C`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `SSA`
- Applies by keywords: `-fno-exceptions`, `dg-options`
- Applies by change_kinds: `test`
- Checks:
  - Inspect the test's \`dg-options\` and require \`-fno-exceptions\` when its isolation premise excludes exception handling.
  - Dump the CFG at the tested pass entry and verify that no incidental exception-handling blocks or edges determine eligibility.
  - Run the targeted test with the intended option set and confirm that its oracle now measures function-pointer handling rather than exception-related control flow.
- Counterexamples:
  - Do not disable exceptions when exception-aware transformation behavior is the subject of the test.
  - The option is redundant when the compilation mode and call shape are demonstrated not to introduce exception-handling control flow.
  - A combined test may intentionally retain exception edges if its oracle separately distinguishes their effect.
- Taste dimensions: `focused_patches`, `test_oracle_quality`
- Source intents: `hgcc:60155:624ace1c_5e0c5828`
- Related cards: `HG-EXP-71A62B5137CC7209`, `HG-EXP-F9AF624670F29909`

## `HG-EXP-3063744945BE3435` - Ask Whether a Checking-Mode Fix Needs an Explicit Test Option

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Non-blocking review question; the evidence does not support a mandatory test requirement, a general deferral rule, or continuing follow-up enforcement.`.
- Judgment: When a patch is described as fixing an error observed with \`-fchecking\`, ask whether a relevant regression test should add that option explicitly; do not infer from the commit message alone that checking mode is the exclusive trigger or that a test change is mandatory.
- Reviewer intent: Prompt authors of fixes described as checking-mode errors to consider whether a relevant regression case should explicitly enable the reported checking option.
- Desired quality: Regression coverage whose explicit test options reflect the configuration relevant to the reported failure when such coverage is part of the patch.
- Rationale: Two resolved exchanges support raising this as a test-configuration question. Only commit-message contexts are supplied, so they do not establish which tests changed, whether the option is necessary, or whether any configuration supplies it implicitly.
- Scope: Patch descriptions and regression-test changes for compiler errors reported under \`-fchecking\`, limited to asking whether an affected test in that patch should explicitly request the option.
- Applies by paths: `/COMMIT_MSG`, `**/testsuite/**/*`
- Applies by languages: `c`, `c++`, `commit-message`, `gcc-option`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `-fchecking`
- Applies by change_kinds: `commit_message`, `option`, `test`
- Checks:
  - Search the patch description and test changes for \`-fchecking\`, and identify whether the patch adds or modifies a regression case for the reported error.
  - For each relevant changed test, inspect its directives for the option; if it is absent, pose the narrow question of whether that case needs it.
  - If a response says the option was added, inspect the supplied revised test diff before recording the request as implemented.
  - Keep any decision to omit or defer the test specific to the reviewed patch and its stated scope.
- Counterexamples:
  - When test work is explicitly outside the patch and that patch-specific boundary is accepted, this question does not establish a blocker or a general policy permitting future deferrals.
  - A supplied reproduction showing that the same regression is exposed under ordinary options does not support requiring \`-fchecking\` solely because the commit message mentions it.
  - A relevant changed test that already includes the option in its own directive needs no additional request to add it.
- Taste dimensions: `explicit_test_configuration`, `scope_discipline`, `test_relevance`
- Source intents: `hgcc:61736:b2adde45_6578356e`, `hgcc:62215:0d075247_70b4c433`
- Related cards: `HG-EXP-0028CF2DFB157AF0`, `HG-EXP-1D33E521BDE2B315`, `HG-EXP-327B6029C34CDD7C`, `HG-EXP-41B75A7113AD1362`, `HG-EXP-4277C36793756A41`, `HG-EXP-42B4024A56B002FF`, `HG-EXP-4ECA1529B61494E5`, `HG-EXP-5B2C07E388685A99`, `HG-EXP-601B044F2E34E2DF`, `HG-EXP-656B0508161B74D3`, `HG-EXP-74A5C5344D829DFC`, `HG-EXP-89752330E473EE83`, `HG-EXP-91F3D0E083D5FC12`, `HG-EXP-AF03E27CC58760CB`, `HG-EXP-B0323118B1278E2F`, `HG-EXP-EC6F9263E2838900`, `HG-EXP-EE8EF059211082AF`, `HG-EXP-EFE808397F7FA399`, `HG-EXP-F51874AD72DD0B40`, `HG-EXP-F6D0BF5D67D075E6`, `HG-EXP-F9AF624670F29909`

## `HG-EXP-30FE5190FA4456AD` - Align test polarity with evidenced call support

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Require a polarity correction only after support is demonstrated; otherwise require evidence before changing the oracle.`.
- Judgment: When the implementation under review demonstrably supports a directly resolved member-function call form, give that form a positive transformation oracle; reserve negative oracles for call forms whose unsupported status is separately established.
- Reviewer intent: Make the oracle expose whether a directly resolved call form is handled instead of preserving a negative expectation for a form the implementation under review accepts.
- Desired quality: Positive and negative optimization tests should map unambiguously to the demonstrated support boundary.
- Rationale: A negative expectation for supported input can normalize a missed optimization, hide regressions, and misstate pass capability. The support premise must come from implementation or dump evidence because current upstream verification found no exact matching API.
- Scope: C++ reference-argument-promotion tests that distinguish directly resolved member calls from virtual or unresolved indirect calls. The frozen upstream implementation search produced no exact API hit, so this card does not assert present upstream support for the plugin behavior.
- Applies by paths: `plugin/testsuite/g++.dg/hcc1/tree-ssa/*reference-argument-promotion*.C`, `plugin/testsuite/g++.dg/hcc1/tree-ssa/tree-reference-argument-promotion-neg-15.C`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `dg-final`, `scan-tree-dump`, `scan-tree-dump-not`
- Applies by change_kinds: `test`
- Checks:
  - Inspect the call-classification predicates in the implementation under review and confirm that the directly resolved member call reaches the supported transformation path.
  - Compile the case with its declared test options and inspect the relevant pass dump to confirm whether replacement occurs.
  - Check that the DejaGnu assertion expects transformation for the supported form and that a separately justified unsupported form has the negative oracle.
- Counterexamples:
  - Virtual dispatch or an unresolved indirect member call is not a positive case without separate implementation evidence.
  - A directly resolved call that fails another eligibility condition may legitimately remain negative when the test isolates that other condition.
  - Changing polarity solely because of a test filename or historical comment is unsupported without implementation or dump evidence.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:60155:10667092_79dc768b`
- Related cards: `HG-EXP-02FDFA346271FD86`, `HG-EXP-4AA804DBD554C29D`, `HG-EXP-96CA37401F91C3C8`, `HG-EXP-BD1A9988F6221015`, `HG-EXP-CE5AC33777347511`

## `HG-EXP-327B6029C34CDD7C` - Explain options that isolate the pass under test

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory commit-message documentation request.`.
- Judgment: When a compiler test disables a competing optimization so another pass can trigger, explain that causal role in the commit message and keep the explanation consistent with the test oracle.
- Reviewer intent: Keep behaviorally significant test controls from being mistaken for redundant flags by recording why they are needed.
- Desired quality: Maintainable, reproducible compiler tests whose non-obvious pass-control options have durable rationale.
- Rationale: Without a durable explanation, a future maintainer may remove the option or misunderstand which transformation the test isolates, silently changing its effective coverage.
- Scope: Testsuite changes adding a non-obvious option that suppresses a competing transformation to expose another pass. Routine options with self-evident roles are outside scope. The no-exact-hit record does not verify the historical feature or its option interaction in current upstream GCC.
- Applies by paths: `**/testsuite/**/*.c`, `plugin/testsuite/gcc.dg/hcc1/tree-ssa/loop_matrix_exp-1.c`, `/COMMIT_MSG`
- Applies by languages: `c`, `commit-message`, `gcc-option`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `dg-options`, `-fno-tree-vectorize`
- Applies by change_kinds: `test`, `commit_message`, `option`
- Checks:
  - Inspect added or modified dg-options directives and identify options that suppress a pass or competing transformation.
  - Run the focused test with and without each non-obvious suppressing option and inspect the relevant dump or oracle to confirm that the option changes which pass is exercised.
  - Verify that the commit message names the competing transformation, explains why suppression is necessary, and agrees with the actual options and expected result.
- Counterexamples:
  - Routine optimization levels or target options whose purpose is evident from standard testsuite directives do not need a bespoke explanation.
  - An option that disables the very scenario a negative test claims to exercise is a validity defect, not merely an undocumented isolation control.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:59395:3c7fbc1b_f12d17fa`
- Related cards: `HG-EXP-3063744945BE3435`, `HG-EXP-3B53F04873757F89`, `HG-EXP-5B2C07E388685A99`, `HG-EXP-98808F46335EF859`, `HG-EXP-F51874AD72DD0B40`, `HG-EXP-F9AF624670F29909`

## `HG-EXP-3B53F04873757F89` - Question an unexplained testsuite option

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory necessity question; request removal only after the option is identified as incidental.`.
- Judgment: When a newly added C testsuite directive includes \`-g\` without a visible connection to the test's stated purpose, ask whether it is necessary; request omission only when the available patch evidence or author response establishes that it is incidental.
- Reviewer intent: Determine whether \`-g\` has a stated role in the test before retaining it in the test directive.
- Desired quality: Focused tests whose listed compiler options have an identifiable role in the behavior or conditions being tested.
- Rationale: The source supports asking whether \`-g\` is necessary and records a reply that it was not. The supplied revision still contains the option, so it does not demonstrate an applied removal. The cited testsuite material describes \`dg-options\` and appropriate option selection but does not establish \`-g\` behavior or require an A/B experiment; the no-hit record is only a limitation.
- Scope: New or edited GCC-style C tests whose \`dg-options\` includes \`-g\` without a stated connection to the test purpose or reproduction conditions.
- Applies by paths: `**/testsuite/**/*.c`
- Applies by languages: `c`, `gcc-option`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `-g`, `dg-options`
- Applies by change_kinds: `test`, `option`
- Checks:
  - Locate \`-g\` in an added or modified \`dg-options\` directive and identify the test purpose and oracle visible in the diff.
  - Check whether test comments, directives, or the patch explanation state why \`-g\` is part of the required conditions; ask for clarification when they do not.
  - If the author identifies the option as incidental, inspect the latest diff and confirm that the directive itself reflects the agreed removal.
  - If the author says the option is required, assess that explanation on its supplied evidence without imposing an unevidenced experimental protocol.
- Counterexamples:
  - Do not request removal when the patch documents \`-g\` as a necessary condition of the test or reproducer.
  - Do not infer that an unfamiliar option is incidental solely because the test source does not visibly consume it; a harness or reproduction rationale may establish its role.
- Taste dimensions: `focused_patches`, `explicit_invariants`
- Source intents: `hgcc:61199:91d6b9cb_aa6067e6`
- Related cards: `HG-EXP-327B6029C34CDD7C`, `HG-EXP-58DED39E0E317766`, `HG-EXP-77553C9D634EFAB0`, `HG-EXP-98808F46335EF859`, `HG-EXP-F51874AD72DD0B40`

## `HG-EXP-3CD3B698A440585E` - Require a defined oracle for out-of-domain math tests

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `blocking test-validity challenge; remove or redesign the case if no meaningful expectation exists`.
- Judgment: When a transformation test feeds a math function an out-of-domain value under aggressive math options, retain the case only if it states a supported expected behavior and has an oracle that distinguishes a compiler regression from consequences of the input; otherwise remove or redesign the case.
- Reviewer intent: Protect test validity by requiring an out-of-domain math case to state which supported compiler behavior it exercises and how failure is observed.
- Desired quality: Math-transformation tests with valid semantic premises and oracles that separate compiler regressions from domain-error artifacts.
- Rationale: Out-of-domain library behavior and relaxed math assumptions can vary independently of transformation correctness, so compilation without a diagnostic or numerical expectation provides little actionable coverage. The historical follow-up did not demonstrate the reported deletion, and the frozen current-source search excluded the testsuite; this supports only a narrow lesson, not a claim about current upstream tests.
- Scope: C tests for loop or SSA math transformations that call a documented-domain function with an out-of-domain input under options that relax math semantics; excludes cases with an explicit diagnostic, result, or no-crash contract.
- Applies by paths: `**/testsuite/**/*.c`, `plugin/testsuite/gcc.dg/hcc1/tree-ssa/loop-distribute-math-patterns-run-20.c`
- Applies by languages: `c`
- Applies by ir: `LOOP`, `SSA`, `TESTSUITE`
- Applies by keywords: `log`, `-ffast-math`
- Applies by change_kinds: `test`
- Checks:
  - For each changed math call, compare every constructed input with the function's documented domain and identify any out-of-domain execution path.
  - Inspect the test's optimization options and determine whether relaxed math flags weaken the diagnostic, exception, errno, or NaN behavior required by the proposed oracle.
  - Locate an explicit oracle such as an expected diagnostic, result classification, numerical bound, dump property, or stated no-crash condition.
  - Run the affected case with the intended transformation enabled and disabled and confirm that the oracle distinguishes a compiler change from unchanged out-of-domain behavior.
  - If no supported expectation can be stated, request deletion or redesign rather than accepting successful compilation alone as coverage.
- Counterexamples:
  - A test deliberately validating specified domain-error behavior with an explicit diagnostic, exception, NaN, or errno oracle under compatible options already has a meaningful contract.
  - A regression test whose explicit purpose is to reproduce an internal compiler error may use successful compilation as its no-crash oracle even when the source operation has unusual inputs.
  - An in-domain math-transformation test is not subject to this out-of-domain validity challenge.
- Taste dimensions: `diagnostic_precision`, `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:60127:9167651e_24f3f971`
- Related cards: `HG-EXP-695A9F0E1B19E50D`, `HG-EXP-71A62B5137CC7209`, `HG-EXP-84B6368D345AD709`

## `HG-EXP-409FEC1EC4849C93` - Make negative promotion tests semantically discriminating

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `substantive_test_validity_finding`.
- Judgment: For a negative promotion test based on address capture, verify that post-call liveness, aliasing, or observable address identity actually prevents replacement; taking an address alone is not sufficient when synchronization can preserve behavior.
- Reviewer intent: Ensure an address-capture test creates an observable constraint that genuinely makes replacement inapplicable.
- Desired quality: A negative regression oracle derived from program semantics and liveness rather than from a suggestive but insufficient source construct.
- Rationale: Without an observable constraint, a redundant copy or synchronization may leave the transformation legal, causing the test to reject a valid optimizer result. The exact contemplated assignment was not preserved in the historical evidence, and the frozen upstream search found no matching API, so the lesson is deliberately narrow.
- Scope: Reference-argument-promotion negative tests that capture an argument address but lack a direct post-call use of the original value.
- Applies by paths: `plugin/testsuite/g++.dg/hcc1/tree-ssa/tree-reference-argument-promotion-neg-9.C`, `plugin/testsuite/g++.dg/hcc1/tree-ssa/tree-reference-argument-promotion*.C`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`, `TESTSUITE`
- Applies by keywords: `dg-final`, `scan-tree-dump-not`
- Applies by change_kinds: `test`
- Checks:
  - Trace every use of the captured address and the original value after the call, including indirect reads and writes.
  - Determine whether generated synchronization could preserve all observable values and address relationships after replacement.
  - Create a paired variant with a direct post-call use or independently observable alias, then compare transformation dumps and runtime behavior.
  - Reject the negative oracle if no semantic observation distinguishes the transformed and untransformed programs.
- Counterexamples:
  - The pointer escapes to unknown code that can observe storage identity or conflicting writes; address capture may then be a real blocker.
  - A direct post-call use or volatile access makes the original object's state observable in a way synchronization cannot preserve.
- Taste dimensions: `test_oracle_quality`
- Source intents: `hgcc:60155:dec30437_2ee3d9ec`
- Related cards: `HG-EXP-5D65D204012CD306`, `HG-EXP-71A62B5137CC7209`, `HG-EXP-96CA37401F91C3C8`, `HG-EXP-BD1A9988F6221015`

## `HG-EXP-41B75A7113AD1362` - Ask for practical regression cases for a loop repair

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Qualified substantive request: ask for practical focused coverage, but do not require exhaustive variant accounting, mandatory before-and-after execution, or proof for every omitted case.`.
- Judgment: When a change says it repairs loop-transformation breakage involving dominance or loop-closed SSA, ask for regression cases covering the affected bug scenarios where practical.
- Reviewer intent: Seek focused regression cases for the bug scenarios addressed by a loop-transformation repair when those cases can be represented reliably.
- Desired quality: Practical executable coverage of the reported repair without unsupported exhaustive variant accounting.
- Rationale: Focused cases can make the reported repair reviewable and provide regression protection. The source qualifies the request by practicality, does not enumerate distinct failure variants, and supplies no test diff that establishes the number or adequacy of resulting cases; it therefore does not support mandatory per-variant mapping, parent-versus-patched execution, or omission proofs.
- Scope: Commit-message and testsuite review for a reported loop-transformation repair involving dominance or loop-closed SSA, limited to bug scenarios explicitly described by the patch and practical to reproduce.
- Applies by paths: `/COMMIT_MSG`, `gcc/testsuite/**/*.c`
- Applies by languages: `commit-message`, `c`
- Applies by ir: `LOOP`, `SSA`, `TESTSUITE`
- Applies by keywords: `LCSSA`, `rewrite_into_loop_closed_ssa`
- Applies by change_kinds: `commit_message`, `test`
- Checks:
  - Identify only the affected loop or SSA scenarios that the new diff or commit message actually describes; do not invent additional variants.
  - Inspect any accompanying or referenced test and confirm that it exercises a described scenario with options and an oracle appropriate to that test.
  - If no focused case accompanies the repair, ask whether one can be provided reliably and practically.
  - Verify claimed test additions in the current patch instead of treating a review acknowledgement alone as evidence, while avoiding a requirement for one test per unenumerated variant.
- Counterexamples:
  - A nonbehavioral edit that merely mentions loop terminology does not trigger a regression-test request for a repaired bug.
  - A failure that cannot be reproduced reliably may make a testsuite case impractical under the source's qualified request.
  - An existing focused test that already exercises the explicitly described scenario can make another substantially identical case redundant.
- Taste dimensions: `regression_coverage`, `proportional_testing`, `evidence_boundaries`
- Source intents: `hgcc:61210:8828a14c_d5c526c1`
- Related cards: `HG-EXP-154990E6BC592825`, `HG-EXP-3063744945BE3435`, `HG-EXP-AFD404DDB5601160`, `HG-EXP-F9AF624670F29909`

## `HG-EXP-4277C36793756A41` - Prove new regression sources are selected and executed

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Verification-blocking whenever automated regression coverage is claimed; accept either naming alignment or an intentional selector update once discovery and observed execution are demonstrated.`.
- Judgment: Before accepting a new C source as automated regression coverage, prove that its repository path is selected by the intended glob- or list-driven testsuite harness and that a focused run executes its oracle; presence in the tree alone is insufficient.
- Reviewer intent: Prevent a valid regression source from being mistaken for automated coverage when no intended harness discovers and runs it.
- Desired quality: Regression coverage whose driver selection, execution, directives, and oracle are demonstrated rather than inferred from repository presence.
- Rationale: A reproducer provides no dependable regression protection if routine test runs never select it. Directory conventions can guide placement, but the correct destination or selector must be established from the actual harness and observed execution rather than guessed from naming alone.
- Scope: New C regressions claimed as automated coverage in GCC or plugin testsuites whose harness discovers cases through directory placement, filename patterns, or explicit lists; selector edits and renames are in scope only as discoverability corrections.
- Applies by paths: `*.c`, `gcc/testsuite/**/*.c`, `plugin/testsuite/**/*.c`, `plugin/testsuite/**/*.exp`
- Applies by languages: `c`, `text`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `dg-do`, `dg-options`
- Applies by change_kinds: `new_file`, `rename`, `test`
- Checks:
  - Determine whether the change claims automated regression coverage or only supplies a standalone reproducer or fixture.
  - Identify the intended driver, its filename globs and explicit source lists, and the language, feature, or target subdirectory responsible for the new source; match the repository-relative path against every applicable selector.
  - Run the focused harness and confirm that the exact test name appears in its log or summary with an outcome.
  - Temporarily make the test oracle fail and verify that the same focused driver reports the failure, then restore the valid oracle.
  - Verify that required directives, options, and support files remain valid after placement.
  - If discoverability is corrected by renaming the test or changing a selector, enumerate every other file affected and confirm none are unintentionally added, omitted, or assigned different options.
- Counterexamples:
  - A standalone reproducer not presented as automated coverage need not be placed under a collected testsuite path.
  - A helper, documentation fixture, or input explicitly consumed by another test need not be scheduled independently.
  - A suite that automatically discovers every source of the relevant extension needs no additional filename selector.
  - A test selected by a different documented top-level driver need not also match the nearest local driver.
- Taste dimensions: `discoverable_coverage`, `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:60148:68432c9d_2f6eb4d6`, `hgcc:60241:a41e7295_506c2471`
- Related cards: `HG-EXP-1D33E521BDE2B315`, `HG-EXP-291C3CD475456283`, `HG-EXP-3063744945BE3435`, `HG-EXP-4ECA1529B61494E5`, `HG-EXP-58DED39E0E317766`, `HG-EXP-AF03E27CC58760CB`, `HG-EXP-BEEA14F49F41669D`, `HG-EXP-EFE808397F7FA399`

## `HG-EXP-42B4024A56B002FF` - Consider a simple test for an easily represented volatile change

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Non-blocking review question: consider a simple corresponding test when practical, but do not require one when simplicity is not evident.`.
- Judgment: For a compiler change that relaxes a volatile-related restriction, ask whether a small corresponding test is straightforward and suggest one only when that simplicity is evident from the patch.
- Reviewer intent: Prompt consideration of a small accompanying test when behavior affected by a volatile-related compiler change is simple to represent.
- Desired quality: Proportionate regression coverage without turning a conditional suggestion into a test mandate.
- Rationale: The source comment makes an accompanying test conditional on simplicity. The supplied context contains only a commit message and includes neither an implementation diff nor a test diff, so it supports an optional feasibility question but no source-language boundary, particular test oracle, benchmark procedure, configuration matrix, or repeated-run requirement.
- Scope: Commit-message or testsuite review for volatile-related compiler changes where a corresponding affected behavior may be represented compactly; no source-language, pass, implementation-path, benchmark, or test-oracle requirement is established.
- Applies by paths: `/COMMIT_MSG`, `gcc/testsuite/**/*`
- Applies by languages: `commit-message`, `none`
- Applies by ir: `NONE`, `TESTSUITE`
- Applies by keywords: `volatile`
- Applies by change_kinds: `commit_message`, `test`
- Checks:
  - Read the changed commit message and available diff to identify the behavior attributed to the volatile-related restriction change without inventing an implementation path.
  - Ask whether that behavior has an evident compact representation in the compiler testsuite.
  - If a test is included, confirm that it exercises the behavior described by the patch without imposing a source-language or oracle requirement not established by the change.
  - Keep the request non-blocking when a simple corresponding case is not evident.
- Counterexamples:
  - A behavior observable only through a large workload need not be forced into an artificial small test under this lesson.
  - An existing focused test that already exercises the described behavior can make another test unnecessary.
  - When the patch does not identify an affected behavior well enough to derive a representative case, this lesson does not justify inventing one.
- Taste dimensions: `proportional_testing`, `review_scope`, `evidence_boundaries`
- Source intents: `hgcc:63352:89c217eb_faf71b15`
- Related cards: `HG-EXP-3063744945BE3435`, `HG-EXP-5B2C07E388685A99`, `HG-EXP-EFE808397F7FA399`, `HG-EXP-F9AF624670F29909`

## `HG-EXP-4666415139899EF6` - Recalculate exact dump counts when inlining precedes the pass

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required for this patch shape when inlining precedes the tested pass; derive each exact assertion from the normal dump, without inferring a particular replacement count from the historical acknowledgement.`.
- Judgment: For tests with exact tree-dump hit counts whose helper routines are inlined before the tested pass, recalculate the expected counts from the dump produced under the test's normal options rather than from source-level loop counts.
- Reviewer intent: Make exact loop-transformation counts describe the program seen by the tested pass after inlining rather than the routines visible in source.
- Desired quality: Exact dump-hit assertions that match the tested pass's normal input and output after preceding inlining.
- Rationale: The review explicitly tied the need to recalculate exact hits to inlining. The supplied context provides neither revised sibling tests nor final replacement counts, so the transferable lesson is how to derive the assertion, not which numeric value to use.
- Scope: Fortran auto-loop-parallelization tests in the same family that combine inline-eligible helper routines with exact tree-dump hit assertions; no replacement count or behavior outside that family is established.
- Applies by paths: `plugin/testsuite/gfortran.dg/hcc1/auto-loop-parallelize-23.f90`, `**/auto-loop-parallelize-*.f90`
- Applies by languages: `none`
- Applies by ir: `IPA`, `GIMPLE`, `LOOP`, `TESTSUITE`
- Applies by keywords: `scan-tree-dump-times`
- Applies by change_kinds: `test`
- Checks:
  - Locate every exact tree-dump count assertion in the affected test and identify the pass dump it examines.
  - Compile with the test's normal options and inspect whether helper routines have been inlined before that pass.
  - Count the matching transformation diagnostics in that pass's dump and compare the result with each exact assertion.
  - Repeat the calculation for each changed member of the affected test family rather than extrapolating one file's count.
  - Do not prescribe a replacement number unless the corresponding dump or revised test supplies it.
- Counterexamples:
  - The helper is not inlined before the tested pass under the test's normal options, so an inlining-based recount is unsupported.
  - The oracle checks only qualitative presence and does not assert an exact number of hits.
  - The inspected dump is produced before inlining, so later inlining cannot explain its count.
- Taste dimensions: `diagnostic_precision`, `test_oracle_quality`
- Source intents: `hgcc:60141:9583cdc8_1fba1e97`
- Related cards: `HG-EXP-5E7028C1FAD9A509`, `HG-EXP-6A1763EEC366DAFC`, `HG-EXP-8F992A033F0DFC33`, `HG-EXP-AF03E27CC58760CB`

## `HG-EXP-4AA804DBD554C29D` - Keep pre-call rejection reads live

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Treat the negative oracle as invalid until the intended pre-call read is demonstrably live in optimized IR.`.
- Judgment: When a negative optimization test depends on a pre-call read, make the value derived from that read observably live if it would otherwise be unused.
- Reviewer intent: Preserve the pre-call data dependence that is supposed to make a transformation ineligible so the negative test cannot silently become a different scenario after dead-code elimination.
- Desired quality: An optimized negative test should retain the construct responsible for rejection through the point where its oracle is evaluated.
- Rationale: If dead-code elimination removes the sole relevant read, the test no longer exercises the intended rejection condition and may pass or fail for an unrelated reason.
- Scope: Negative C++ reference-argument-promotion tests in which an otherwise unused pre-call copy is the intended rejection trigger. The frozen upstream implementation search produced no exact API hit and does not establish current upstream behavior.
- Applies by paths: `plugin/testsuite/g++.dg/hcc1/tree-ssa/*reference-argument-promotion*.C`, `plugin/testsuite/g++.dg/hcc1/tree-ssa/tree-reference-argument-promotion-neg-4.C`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `dg-final`, `scan-tree-dump-not`
- Applies by change_kinds: `test`
- Checks:
  - Trace the copied value's def-use chain and confirm that it reaches observable control flow, a returned value, or another non-dead effect.
  - Inspect the optimized GIMPLE immediately before the tested pass and verify that the pre-call read and its live use remain present.
  - Run the targeted test at its declared optimization level and confirm that the negative oracle is attributable to the surviving read.
- Counterexamples:
  - No additional liveness device is needed when the copied value already affects a return value, branch, or externally visible store.
  - This judgment does not apply when elimination of the read is itself the behavior being tested.
  - A syntactic use that is also optimized away does not establish that the rejection dependence survives.
- Taste dimensions: `test_oracle_quality`
- Source intents: `hgcc:60155:397b3cb2_c2e678ed`
- Related cards: `HG-EXP-02FDFA346271FD86`, `HG-EXP-30FE5190FA4456AD`, `HG-EXP-96CA37401F91C3C8`, `HG-EXP-BD1A9988F6221015`, `HG-EXP-CE5AC33777347511`

## `HG-EXP-4ECA1529B61494E5` - Keep maintained testcase copies synchronized

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required`.
- Judgment: When repository evidence establishes that a testcase is maintained in both compiler and plugin suites, apply a behavioral correction to every affected copy in the same patch unless the divergence is intentional and documented.
- Reviewer intent: Prevent mirrored compiler and plugin tests from silently diverging when the same behavioral correction applies to both.
- Desired quality: Every maintained copy of a regression scenario exercises the corrected behavior with an appropriate suite-specific oracle.
- Rationale: Updating only one maintained copy leaves another integration path exercising obsolete behavior and weakens regression coverage. Verification found no exact current-source API hit and does not establish that a particular copy relationship still exists, so reviewers must prove that relationship from the current tree or patch rather than assume it from history.
- Scope: Patches correcting a C regression testcase that current repository evidence shows has a maintained counterpart in both compiler and plugin suites.
- Applies by paths: `gcc/testsuite/gcc.dg/hcc1/ipa/ipa-dp-50.c`, `gcc/testsuite/**/*.c`, `plugin/testsuite/**/*.c`
- Applies by languages: `c`
- Applies by ir: `TESTSUITE`, `IPA`, `LOOP`
- Applies by keywords: `ipa-dp-50`
- Applies by change_kinds: `test`
- Checks:
  - Establish the maintained-copy relationship using current file content, repository history, or an explicit suite mapping.
  - Compare the affected scenario and oracle in every established copy and identify which copies require the same behavioral correction.
  - Verify that the patch updates all affected copies or records why a suite-specific divergence is intentional.
  - Run the corresponding compiler and plugin test harnesses and confirm that each corrected oracle exercises the intended path.
- Counterexamples:
  - Tests with similar names but independent inputs, ownership, or purposes are not maintained copies and need not change together.
  - A companion file that is deliberately retired or replaced in the same patch does not need a duplicate behavioral edit.
- Taste dimensions: `complete_migrations`, `local_consistency`, `test_oracle_quality`
- Source intents: `hgcc:60715:118ed5d1_f40f2133`
- Related cards: `HG-EXP-1D33E521BDE2B315`, `HG-EXP-3063744945BE3435`, `HG-EXP-4277C36793756A41`

## `HG-EXP-4F7AD577D4687B10` - Keep the desired optimizer result visible through XFAIL

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Temporary deferred-capability disposition; preserve the desired oracle without treating the implementation gap as permanent behavior.`.
- Judgment: When a transformation is independently established as desirable but a known implementation limitation temporarily prevents it, keep the desired positive assertion and mark it as an expected failure rather than replacing it with an ordinary negative expectation.
- Reviewer intent: Distinguish a known implementation gap from the semantically desired optimizer behavior instead of making the current miss look permanently correct.
- Desired quality: An honest regression oracle that preserves the intended result while exposing deferred optimizer capability.
- Rationale: A normal negative scan blesses the missed transformation, while XFAIL preserves the target behavior and turns later support into XPASS. The historical example did not reconcile a shown observable call with the claimed legality, and the frozen upstream search found no exact implementation, so semantic safety must be established before applying this test policy.
- Scope: Tree SSA dump tests for a known, narrowly identified PHI-edge capability gap after transformation legality has been independently demonstrated.
- Applies by paths: `gcc/testsuite/gcc.dg/tree-ssa/*.c`, `gcc/testsuite/gcc.dg/tree-ssa/insert-abort-48.c`
- Applies by languages: `c`
- Applies by ir: `CFG`, `SSA`, `TESTSUITE`
- Applies by keywords: `scan-tree-dump`, `scan-tree-dump-not`, `xfail`
- Applies by change_kinds: `test`
- Checks:
  - First establish transformation legality by tracing relevant control-flow, PHI provenance, and observable effects; do not infer desired behavior merely from the proposed XFAIL.
  - Inspect the final directive and confirm that it expresses the desired positive result with an expected-failure qualifier rather than requiring the current miss through an ordinary negative scan.
  - Run the targeted testsuite case and confirm that the known gap reports XFAIL, newly implemented support reports XPASS, and a genuinely unsafe case still passes its negative oracle.
  - Record the specific unsupported capability in the test comment or accompanying rationale so the expected failure has a reviewable removal condition.
- Counterexamples:
  - Wrong-code, an intervening observable side effect, or an uninvestigated failure must not be relabeled XFAIL as though the transformation were desired.
  - Once the implementation supports the desired behavior reliably, remove the expected-failure qualification and require an ordinary PASS.
  - A negative scan is appropriate when non-transformation is the semantically required result.
- Taste dimensions: `test_oracle_quality`, `explicit_invariants`, `honest_expectations`
- Source intents: `hgcc:62896:57f2a05f_1081534e`
- Related cards: `HG-EXP-0B4717A1B2B7A577`, `HG-EXP-71A62B5137CC7209`, `HG-EXP-7C0987BAE2CE9273`, `HG-EXP-96CA37401F91C3C8`, `HG-EXP-A0B643105EACD4BE`

## `HG-EXP-507595F930D3C9BB` - Make regression tests reach the fixed internal state

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Record and investigate the coverage limitation; do not automatically demand an artificial test for a state that may be unreachable.`.
- Judgment: Does a proposed regression test demonstrably reach the affected null-or-empty compiler state and fail without the fix? If no supported input reaches that state, record the testability boundary instead of presenting an unrelated passing scenario as direct coverage.
- Reviewer intent: Determine whether a supported compiler input can reach the internal state affected by a fix and require claimed regression coverage to demonstrate that reachability and observe the failure.
- Desired quality: Honest regression coverage whose configuration reaches the corrected boundary and whose oracle distinguishes broken from fixed behavior.
- Rationale: A test that never executes the affected condition cannot guard it against regression, while fabricating an unrelated scenario creates false confidence. Current upstream excerpts show local_decls and an emptiness check elsewhere, but they do not establish reachability of the historical plugin condition or resolve whether a reproducer exists.
- Scope: Analysis fixes whose behavior depends on a null or empty function-local declaration vector and the regression tests claimed for that condition.
- Applies by paths: `/PATCHSET_LEVEL`, `plugin/**/*.cc`, `plugin/testsuite/**`
- Applies by languages: `c++`, `none`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `cfun`, `local_decls`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Identify the exact branch or predicate changed by the fix and use an existing dump, temporary counter, assertion, or debugger observation to prove that the test reaches it.
  - Run the test with the fix disabled or against a known pre-fix build and require the oracle to fail, then require it to pass with the fix.
  - Verify that the test's options and effective-target conditions activate the affected pass and compiler configuration.
  - If no supported input reaches the state, document the inputs and configurations attempted and avoid labeling neighboring coverage as a direct regression test.
- Counterexamples:
  - A state proven unreachable through supported inputs may justify a defensive code check without an artificial end-to-end test, provided that limitation is explicit.
  - A focused unit or self-test that directly constructs the internal state and fails without the fix can supply valid coverage even when an end-to-end testsuite input cannot reach it.
  - An existing test that already proves branch reachability and fails without the fix makes a duplicate test unnecessary.
- Taste dimensions: `deterministic_configuration`, `explicit_invariants`, `focused_patches`, `test_oracle_quality`
- Source intents: `hgcc:61352:ff4b76e4_7ca94372`
- Related cards: `HG-EXP-275B4237D29B9DF0`, `HG-EXP-AE904F2851ACE01C`, `HG-EXP-AF03E27CC58760CB`, `HG-EXP-EFE808397F7FA399`

## `HG-EXP-58DED39E0E317766` - Remove Unexplained Disabled Code from Regression Tests

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Make a non-blocking direct cleanup request for unexplained disabled executable code; retain it when its test-specific explanatory, parser, diagnostic, or harness purpose is documented.`.
- Judgment: Remove commented-out executable or debugging statements from a regression test unless the disabled form is intentional and a nearby explanation, parser role, or harness role makes it part of the test design.
- Reviewer intent: Keep regression tests honest and focused by tying each retained line to the trigger, oracle, harness, or an explicit explanation of the test design.
- Desired quality: Minimal and readable regression tests whose executable setup, assertions, comments, and harness directives unambiguously describe the scenario actually exercised.
- Rationale: A disabled call, assignment, or control-flow statement that affects neither the reproducer nor the oracle adds noise and can falsely suggest intentional coverage, planned reactivation, or accidentally abandoned behavior. General testsuite guidance supports focused oracles, but the current-source records do not establish the state of any particular upstream test.
- Scope: Modified C regression tests in a compiler-plugin structure testsuite that retain commented-out calls, assignments, control flow, or debugging fragments. Harness metadata and comments with a documented test-design role are excluded.
- Applies by paths: `plugin/testsuite/gcc.dg/hcc1/struct/*.c`, `plugin/testsuite/gcc.dg/hcc1/struct/pr59996.c`, `plugin/testsuite/gcc.dg/hcc1/struct/sr_opt_gap_between_lib_and_host2.c`
- Applies by languages: `c`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `dg-do`, `dg-options`, `printf`
- Applies by change_kinds: `test`
- Checks:
  - Scan added and changed test lines for comments containing calls, assignments, or control flow rather than prose or harness directives.
  - Classify each added or retained comment as a harness directive, expected-diagnostic marker, invariant explanation, regression rationale, or disabled source statement.
  - For each disabled statement, trace whether it contributes to the reproducer, oracle, or an explicitly documented alternate form; remove it when it contributes to none of them.
  - Verify that disabled source is not deliberately parser input and is not referenced by an expected-diagnostic marker, harness directive, or other test oracle.
  - Run the focused test before and after cleanup and confirm an identical expected result with its observable oracle and directives unchanged.
- Counterexamples:
  - DejaGnu directives and expected-diagnostic comments are executable test metadata rather than stale source code.
  - Prose explaining the regression trigger, expected result, undefined-behavior avoidance, or a target restriction has continuing value.
  - A deliberately disabled source fragment retained to exercise a parser or diagnostic boundary is supported when its role is explicitly documented.
  - A test intentionally exercising comment parsing may need source-like text inside comments.
- Taste dimensions: `explicit_invariants`, `focused_patches`, `test_oracle_quality`
- Source intents: `hgcc:59996:4f364e21_b9917eb5`, `hgcc:60173:e0f5e879_96062e76`
- Related cards: `HG-EXP-1D33E521BDE2B315`, `HG-EXP-28937444547CAB98`, `HG-EXP-291C3CD475456283`, `HG-EXP-3B53F04873757F89`, `HG-EXP-4277C36793756A41`

## `HG-EXP-5991426E7EE85E54` - Request Only the Pass Dump a Test Actually Scans

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking test-focus nit with a concrete replacement when only one built-in dump is consumed.`.
- Judgment: When a test scans one named built-in tree-pass dump, request that pass's detailed dump rather than all tree dumps; retain broad dumping only when the oracle intentionally spans passes or requires plugin-specific handling.
- Reviewer intent: Keep test artifacts proportional to the oracle so a focused regression test does not depend on unrelated pass output.
- Desired quality: A focused tree-SSA regression test that produces the named dump consumed by its oracle and no unnecessary all-pass dump set.
- Rationale: All-pass dumping creates unnecessary output and couples the test environment to unrelated passes without strengthening a single-pass oracle. No exact current upstream API hit was found for the historical pass, so the changed tree must be checked for the actual pass-specific dump option.
- Scope: G++ tree-SSA regression tests that scan a single named built-in pass dump; excludes multi-pass comparisons and plugin-specific dump workflows.
- Applies by paths: `gcc/testsuite/g++.dg/tree-ssa/tensor-hoist-6.C`, `gcc/testsuite/g++.dg/tree-ssa/*.C`
- Applies by languages: `c++`, `gcc-option`
- Applies by ir: `GIMPLE`, `SSA`, `TESTSUITE`
- Applies by keywords: `dg-options`, `scan-tree-dump`
- Applies by change_kinds: `option`, `test`
- Checks:
  - Read the test's dg-options and dg-final directives and map every dump scan to the pass dump it consumes.
  - If exactly one built-in pass dump is scanned, replace an all-tree dump request with that pass's detailed dump option after confirming the option name in the changed tree.
  - Run the focused testsuite case and verify that the named scan target exists and the assertion still distinguishes success from failure.
  - Check for scans across multiple passes or plugin-specific dump naming before narrowing the option.
- Counterexamples:
  - A test that deliberately compares several pass stages may require multiple dumps.
  - A plugin test whose dump naming or creation is controlled by plugin-specific machinery may need a broader or different dump option.
- Taste dimensions: `diagnostic_precision`, `focused_patches`, `test_oracle_quality`
- Source intents: `hgcc:61768:13c3b06a_36efb550`
- Related cards: `HG-EXP-71A62B5137CC7209`, `HG-EXP-C9C7298B254994CF`

## `HG-EXP-5B2C07E388685A99` - Ask whether a complex IPA change has a small source case

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Non-blocking feasibility question only; this evidence does not support requiring a reduced case for acceptance.`.
- Judgment: When an IPA optimization is known through a larger source program, ask whether a small case can be extracted and attached. Keep the request non-blocking when reduction requires separate test work.
- Reviewer intent: Explore whether a compact source testcase can accompany a newly added IPA optimization without turning difficult reduction into a blocking defect.
- Desired quality: A compact example that makes the optimization's behavior easier to review when producing one is feasible.
- Rationale: A small case can make the reported behavior easier to inspect. The review thread establishes only a feasibility question and a reduction obstacle; neither the closed thread nor the generic testsuite reference establishes that a case was added.
- Scope: Patches adding an IPA optimization whose motivating behavior comes from a larger source program from which a compact case might need to be extracted.
- Applies by paths: `/COMMIT_MSG`, `**/ipa-*.cc`
- Applies by languages: `commit-message`, `c++`
- Applies by ir: `IPA`
- Applies by keywords: `ipa`
- Applies by change_kinds: `implementation`, `commit_message`
- Checks:
  - Inspect the diff and change description for a compact source case associated with the added IPA optimization.
  - If only a larger originating program is available, ask whether a smaller case can feasibly be extracted and treat the response as feasibility information rather than evidence that a case exists.
  - Before concluding that a case was supplied, verify that it appears in the patch; a resolved acknowledgement alone is insufficient.
- Counterexamples:
  - A comment-only or mechanical edit in an IPA source does not match the added-optimization patch shape.
  - If the patch already contains a compact source case for the reported behavior, this lesson does not justify requesting a duplicate.
  - When extraction would require separate test-engineering work, this evidence does not support making the request a condition of acceptance.
- Taste dimensions: `testability`
- Source intents: `hgcc:60135:ba8a1172_d8632734`
- Related cards: `HG-EXP-0028CF2DFB157AF0`, `HG-EXP-1C60585CE6ABD98F`, `HG-EXP-3063744945BE3435`, `HG-EXP-327B6029C34CDD7C`, `HG-EXP-42B4024A56B002FF`, `HG-EXP-633AD5162F5F33B8`, `HG-EXP-69D9DC5A404CBB9B`, `HG-EXP-7CCF6015FB43D936`, `HG-EXP-80F22803BFDC5DD6`, `HG-EXP-9F766EB76EA226DE`, `HG-EXP-A636C5206611577F`, `HG-EXP-B88201BFC0519318`, `HG-EXP-F51874AD72DD0B40`, `HG-EXP-F9AF624670F29909`

## `HG-EXP-5D65D204012CD306` - Remove semantically dead test locals

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `minor cleanup request treated as actionable`.
- Judgment: In a regression test, remove a local that is initialized but never read when construction and traversal use a member or another cursor instead.
- Reviewer intent: Keep regression-test data flow easy to audit by removing declarations that contribute to neither setup, execution, nor the oracle.
- Desired quality: Lean test code in which every local has an observable role in the behavior being exercised.
- Rationale: A dead local can trigger diagnostics and falsely suggest that the test depends on a second cursor, obscuring the data flow that actually drives its oracle. The frozen upstream snapshot contains no exact matching API hit, so this is a narrow test-cleanliness judgment rather than evidence about a current upstream file.
- Scope: C++ IPA regression tests containing an apparently unused local alongside the member or cursor that actually drives traversal. Current-source verification found no exact upstream counterpart.
- Applies by paths: `testsuite/g++.dg/hcc1/ipa/*.C`, `testsuite/g++.dg/hcc1/ipa/ipa-llmp-64.C`
- Applies by languages: `c++`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `linked_list_node`
- Applies by change_kinds: `test`
- Checks:
  - Search the local's full scope and confirm that it appears only in its declaration or initialization and is not referenced by a directive or diagnostic expectation.
  - Trace list construction and traversal to verify that the member field or other cursor supplies the value the dead local appears intended to hold.
  - Remove the local, compile with the test's warning settings, and rerun the same runtime or dump oracle to confirm unchanged coverage.
- Counterexamples:
  - The local intentionally triggers a compile-time diagnostic, controls object lifetime or destruction, performs a volatile access, or has another observable initialization side effect.
  - A testsuite directive or source-location oracle refers to the declaration even though ordinary C++ expressions do not.
- Taste dimensions: `diagnostic_precision`, `test_oracle_quality`
- Source intents: `hgcc-plugin:63925:0e53c975_3915e198`
- Related cards: `HG-EXP-1CB648D50FB7ACA5`, `HG-EXP-409FEC1EC4849C93`

## `HG-EXP-5E7028C1FAD9A509` - Make Every Counted Loop Scenario Structurally Distinct

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: Treat repeated loops with the same nesting, bounds, and effective computation as suspicious when a test uses their combined transformation count to claim varied coverage. Remove the repetition or vary a factor that the transformation actually observes.
- Reviewer intent: Ensure that each expected transformation in a multi-loop regression test corresponds to deliberate coverage rather than duplicated source structure.
- Desired quality: A multi-loop test whose transformation count is attributable to distinguishable loop scenarios.
- Rationale: Duplicated loop structures can inflate dump-hit counts, obscure which scenario regressed, and make a large test appear to cover more forms than it does. Current-source verification found no exact upstream counterpart, so the judgment remains tied to the evidenced test shape.
- Scope: Aggregate loop-transformation tests that count several expected hits and include repeated nested-loop structures. No exact current upstream API or test was established by verification.
- Applies by paths: `plugin/testsuite/gcc.dg/hcc1/alp/auto-loop-parallelize-10.c`, `plugin/testsuite/gcc.dg/hcc1/alp/auto-loop-parallelize-*.c`
- Applies by languages: `c`
- Applies by ir: `GIMPLE`, `LOOP`, `TESTSUITE`
- Applies by keywords: `scan-tree-dump`
- Applies by change_kinds: `test`
- Checks:
  - Normalize each counted loop by nesting depth, bounds, stride, dependencies, and effective body computation, then map every expected dump hit to one distinct row.
  - Remove or alter one apparently duplicated loop in a local test run and verify whether the remaining oracle still covers the claimed scenarios.
  - Run the individual test and inspect the transformation dump so that a failed count can be attributed to a specific structural case.
- Counterexamples:
  - Repeated occurrences are justified when multiplicity, idempotence, or repeated application is itself the explicitly documented test factor.
  - Loops that look similar at source level but have different dependencies, bounds, or transformed IR are not redundant merely because their syntax is alike.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:60141:72f062fd_936fd4f7`
- Related cards: `HG-EXP-4666415139899EF6`, `HG-EXP-71A62B5137CC7209`, `HG-EXP-A0325270B649958D`, `HG-EXP-AC32F6D02A62236F`, `HG-EXP-AF03E27CC58760CB`, `HG-EXP-C4AC2E2B056A678A`, `HG-EXP-F809905E23201C20`

## `HG-EXP-601B044F2E34E2DF` - Ask whether checking-mode fixes are exercised by regression tests

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Non-blocking coverage question in the source; strengthen it only when the current diff and effective test configuration demonstrate a concrete gap.`.
- Judgment: When a patch describes failures observed with \`-fchecking\`, inspect any relevant regression cases and ask whether their effective invocation includes that option; do not require an explicit per-test option unless the current test and harness evidence shows it is necessary and absent.
- Reviewer intent: Surface whether regression cases associated with a checker-exposed failure actually run in the checking mode discussed by the patch.
- Desired quality: Coverage evidence that states whether the relevant regression cases exercise the checker-enabled configuration.
- Rationale: A test for the affected feature may not exercise the same validation mode as the reported failure. The source exchange does not establish that checking is the exclusive trigger, that a harness omits the option, that the patch is configuration-only, or that coverage must be delivered in the same change.
- Scope: Regression-test review for compiler fixes described as addressing failures observed under \`-fchecking\`; limited to asking whether relevant cases exercise that mode, not defining patch-scope or deferral policy.
- Applies by paths: `/COMMIT_MSG`, `**/testsuite/**/*`
- Applies by languages: `c`, `c++`, `commit-message`, `gcc-option`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `-fchecking`
- Applies by change_kinds: `commit_message`, `test`
- Checks:
  - Identify whether the patch says the failure was observed with \`-fchecking\` or proves that the option is required to reproduce it.
  - For each relevant regression test in scope, inspect its directives and applicable harness configuration to determine the effective compiler options.
  - If the diff does not supply relevant tests or harness context, record an unanswered coverage question rather than asserting that the option is absent.
  - Keep any accepted deferral separate from claims about existing coverage, patch classification, or a continuing follow-up obligation.
- Counterexamples:
  - A regression case reproduces the failure without \`-fchecking\`, so an explicit option is unnecessary for that oracle.
  - The applicable test configuration already supplies \`-fchecking\`, making a per-test duplicate unnecessary.
  - A commit-message-only context with no modified-file or harness evidence does not establish that the patch is configuration-only or that repository coverage is absent.
- Taste dimensions: `test_relevance`, `effective_configuration`, `evidence_calibration`
- Source intents: `hgcc:61736:b2adde45_6578356e`
- Related cards: `HG-EXP-0D3A0BDAA19A0719`, `HG-EXP-1A428819AD0F8E79`, `HG-EXP-3063744945BE3435`, `HG-EXP-431C9461B83BF087`, `HG-EXP-4893E282D33ED032`, `HG-EXP-5A672066C67021CF`, `HG-EXP-5AE5E1923E6716CC`, `HG-EXP-7681F83F56D6F7BE`, `HG-EXP-89D1EC9EA913EA2F`, `HG-EXP-90C48D84D7707C62`, `HG-EXP-A17511F32FECA311`, `HG-EXP-A2F52DAA8456A03A`, `HG-EXP-B2800964FD1097FD`, `HG-EXP-FF24B65B46985653`

## `HG-EXP-61E1FCEE09FA6CBC` - Verify lowered call coverage before adding a test

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Conditional coverage request: obtain lowered-GIMPLE and oracle evidence first, and request another test only when the existing case does not demonstrate the condition and reviewed outcome.`.
- Judgment: For a Fortran test intended to exercise runtime-call recognition after lowering, compare its generated GIMPLE with the implementation's callee condition and inspect the test oracle; request another focused case only when the existing test does not reach that condition or does not check the reviewed behavior.
- Reviewer intent: Verify from lowered GIMPLE whether an existing Fortran regression test reaches the runtime-call check, and request another test only if it does not.
- Desired quality: Claims that a Fortran regression reaches a special-case runtime-call path are backed by lowered IR and a relevant oracle, while additional tests provide distinct coverage.
- Rationale: A source-level construct and testsuite location do not by themselves show which runtime call appears after lowering. In the supplied thread, a generated-GIMPLE excerpt answered the reviewer's conditional coverage question, while the test diff supplied a pass-specific oracle. The frozen current-source search found no exact implementation hit, so this remains a lesson for the evidenced test family rather than a broader current recognition contract.
- Scope: Fortran \`.f90\` tests in the reference-argument-promotion plugin family where coverage is claimed for a selected runtime call after GIMPLE lowering.
- Applies by paths: `plugin/testsuite/gfortran.dg/hcc1/tree-reference-argument-promotion-3.f90`, `plugin/testsuite/gfortran.dg/hcc1/*reference-argument-promotion*.f90`
- Applies by languages: `none`
- Applies by ir: `GIMPLE`
- Applies by keywords: `read`, `_gfortran_st_read`
- Applies by change_kinds: `test`
- Checks:
  - Read the recognition branch under review and record the exact runtime callee or GIMPLE property in its condition.
  - Inspect the Fortran test's directives, options, and final scan to confirm that the relevant pass runs and that an oracle checks its result.
  - Generate or inspect the test's lowered GIMPLE and locate the exact callee and containing call statement instead of inferring them from the source construct.
  - Request a focused additional test when the condition is absent or the oracle cannot distinguish the reviewed behavior; otherwise avoid duplicating the demonstrated case.
- Counterexamples:
  - A test in the same Fortran testsuite does not cover the branch when its lowered GIMPLE lacks the recognized runtime call.
  - Finding the runtime call alone is insufficient when the relevant pass does not run or the test has no oracle for its result.
  - Evidence for one runtime callee does not establish coverage of a condition recognizing a different callee.
- Taste dimensions: `evidence_based_coverage`, `avoid_redundant_tests`, `test_oracle_quality`
- Source intents: `hgcc:60155:1de04ad1_9374a397`
- Related cards: `HG-EXP-1C9A9E5B8E06558A`, `HG-EXP-BD1A9988F6221015`, `HG-EXP-CE5AC33777347511`

## `HG-EXP-633AD5162F5F33B8` - Classify explicit controlling-state mutation as a negative case

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Request correction when the explicit mutation and intended negative classification are evident but the final directive still claims success; verify the locally supported negative syntax before prescribing it.`.
- Judgment: In a branch-hoist test where the source explicitly changes the branch-controlling global before a later candidate call, do not retain a final assertion that reports specialization success when the case is intended to be negative.
- Reviewer intent: Align the final expectation with a branch-hoist test that explicitly mutates the global controlling the tested branch before a later call.
- Desired quality: A test's transformation expectation that matches the negative stimulus present in its source.
- Rationale: An explicit write to the same global read by the candidate branch makes the stimulus inconsistent with a success expectation when the case is meant to be negative. The available evidence does not establish effects from mutations hidden in calls or the exact negative directive supported by the pass-specific LTRANS dump.
- Scope: C tests in the IPA branch-hoist numbered-test family where the source explicitly changes the same global used by the candidate branch before a later candidate call.
- Applies by paths: `gcc/testsuite/gcc.dg/ipa/ipa-branch-hoist-*.c`, `gcc/testsuite/gcc.dg/ipa/ipa-branch-hoist-27.c`
- Applies by languages: `c`
- Applies by ir: `IPA`
- Applies by keywords: `dg-final`, `scan-ltrans-ipa-dump`, `branch-hoist`
- Applies by change_kinds: `test`
- Checks:
  - Trace explicit assignments to the global read by the candidate branch and locate each assignment relative to the candidate calls.
  - Determine whether the test presents the later call as a negative branch-hoist case, then compare that classification with the final directive's expected outcome.
  - Flag the mismatch when the explicit mutation is intended to prevent the transformation but the final directive still searches for a success marker.
  - Before suggesting replacement syntax, inspect the local testsuite harness or analogous tests to verify the supported negative form.
- Counterexamples:
  - A positive case in which the controlling global remains stable through the relevant calls may correctly expect a success marker.
  - A write after all candidate calls, or a write to unrelated state, does not justify reclassifying the test.
  - If the transformation is valid despite the visible write under the implementation being reviewed, mutation alone does not support a negative expectation.
- Taste dimensions: `test_oracle_quality`, `stimulus_expectation_alignment`, `explicit_invariants`
- Source intents: `hgcc:61650:29751d91_80f0b5ed`
- Related cards: `HG-EXP-1D8647A26C2AFC7E`, `HG-EXP-5B2C07E388685A99`, `HG-EXP-6A1763EEC366DAFC`, `HG-EXP-8F992A033F0DFC33`, `HG-EXP-FD01C063D9E26569`

## `HG-EXP-656B0508161B74D3` - Refresh validation after behavior and test changes

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `direct operational recheck request without an explicit acceptance condition`.
- Judgment: When a patch-set revision changes both compiler implementation and its regression test, verify that the configured validation ran against that exact revision before relying on earlier results.
- Reviewer intent: Base review readiness on checks executed against the implementation and regression test actually under consideration.
- Desired quality: A current-revision validation result whose provenance covers both the changed compiler behavior and its changed test.
- Rationale: Implementation and test changes can invalidate previous results independently: the behavior may have changed, and the revised test may have a different oracle or trigger. The source named no checker or outcome, and frozen upstream verification supplies no implementation-specific confirmation, so this card asks for current validation without prescribing a particular check.
- Scope: Patch revisions that jointly alter a tree-optimization implementation, its regression test, and associated commit text while available check results belong to an earlier revision.
- Applies by paths: `/PATCHSET_LEVEL`, `/COMMIT_MSG`, `gcc/tree-*.cc`, `gcc/testsuite/**/*`
- Applies by languages: `c`, `c++`, `commit-message`, `none`
- Applies by ir: `LOOP`, `SSA`, `TESTSUITE`
- Applies by keywords: `recheck`
- Applies by change_kinds: `commit_message`, `implementation`, `test`
- Checks:
  - Compare the revision identifier attached to every completed check with the current patch-set revision; do not count results linked only to an earlier revision.
  - If implementation or regression-test hunks changed after the last run, execute the project's already-configured validation against the current revision and inspect its status and diagnostics.
  - Record the check name, tested revision, and result before treating resolution of a recheck request as evidence of readiness.
- Counterexamples:
  - A mechanical commit-message-only edit follows successful validation and tooling proves that the tested source tree is unchanged; rerunning compiler tests may be redundant.
  - An unexplained recheck request with no resulting status is not evidence that validation either passed or failed.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:64863:ae05f4a0_d23eb3d0`
- Related cards: `HG-EXP-3063744945BE3435`, `HG-EXP-AF03E27CC58760CB`, `HG-EXP-AFD404DDB5601160`, `HG-EXP-CB623ABC1689168E`, `HG-EXP-F9AF624670F29909`

## `HG-EXP-65E89BA6F290D687` - Test later-pass eligibility separately from earlier-pass preemption

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `negative_coverage_suggestion`.
- Judgment: When an earlier pass can consume the same optimization opportunity, pair tests that prevent preemption with controls where the earlier pass is allowed to act, so the oracle distinguishes later-pass eligibility from pipeline arbitration.
- Reviewer intent: Add complementary controls that reveal whether a candidate is absent from a later pass because it is ineligible or because an earlier pass already consumed it.
- Desired quality: A controlled test matrix that attributes outcomes to pass precedence under default and threshold-limited configurations.
- Rationale: Testing only after the earlier pass has been artificially constrained cannot show how the default pipeline arbitrates the candidate. The historical reply reported companion cases without exposing their directives or assertions, and the frozen upstream search found no exact matching API, so their coverage is not independently established.
- Scope: Ivreduce tests for candidate shapes that an earlier ivopts pass may consume under defaults or consideration thresholds.
- Applies by paths: `gcc/testsuite/gcc.dg/tree-ssa/ivreduce-neg-12.c`, `gcc/testsuite/gcc.dg/tree-ssa/ivreduce*.c`
- Applies by languages: `c`, `gcc-option`
- Applies by ir: `LOOP`, `SSA`, `TESTSUITE`
- Applies by keywords: `--param`, `iv-max-considered-uses`, `ivopts`, `ivreduce`
- Applies by change_kinds: `option`, `test`
- Checks:
  - Run the same candidate shape under default ivopts settings and under the control that preserves the opportunity for ivreduce.
  - Add a threshold-controlled case in which ivopts is enabled and able to consume the candidate before ivreduce.
  - Inspect both pass dumps to confirm whether the candidate was transformed earlier or actually reached ivreduce.
  - Give each matrix cell an oracle that checks the intended pass interaction rather than only the final optimized output.
- Counterexamples:
  - The program shape is provably outside ivopts under every relevant configuration, so an ivopts-preemption matrix would add no discriminating coverage.
  - The test targets final code generation only and does not attribute the result to ivreduce; pass-precedence assertions would be outside its purpose.
- Taste dimensions: `deterministic_configuration`, `test_oracle_quality`
- Source intents: `hgcc:60158:db663af9_51f18f44`
- Related cards: `HG-EXP-507990C5285C4C37`, `HG-EXP-80F22803BFDC5DD6`, `HG-EXP-B44BE5C4EDDDB143`

## `HG-EXP-6805EEB66E570DEE` - Match an opening test description to its local header form

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory local testsuite-style conformance constrained to related touched tests.`.
- Judgment: When comparable touched regression tests consistently express their DejaGnu header as block comments, format a standalone opening prose description in that same form while preserving role-specific comment forms elsewhere.
- Reviewer intent: Keep a touched family of regression-test headers structurally recognizable and easy to scan without changing metadata, code, or unrelated tests.
- Desired quality: Locally uniform test-header presentation with no DejaGnu, runtime, or unrelated formatting churn.
- Rationale: Consistent opening forms make related test headers easier to scan, but the evidence establishes only a local family pattern and not a repository-wide delimiter rule. Current-source verification found no exact analogue.
- Scope: Standalone opening descriptions in the evidenced C++ IPA regression-test family when adjacent directives and comparable sibling headers consistently use block-comment form.
- Applies by paths: `testsuite/g++.dg/hcc1/ipa/*.C`
- Applies by languages: `c++`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `dg-do`, `dg-options`
- Applies by change_kinds: `documentation`, `test`
- Checks:
  - Inspect the opening prose and adjacent DejaGnu directives to determine the established header form.
  - Compare every touched sibling test serving the same feature and header role before identifying a dominant local form.
  - Verify that normalization changes only comment delimiters or required whitespace and leaves directive contents and test program text unchanged.
  - Review the patch's file list and keep style-only cleanup within the related touched test family.
  - Run the affected DejaGnu subset if changed comment boundaries could affect directive recognition.
- Counterexamples:
  - An unrelated testsuite directory or test family with its own established header layout is outside this cleanup.
  - A line comment beside test-body code may be appropriate even when the metadata header uses block comments.
  - A deliberate role distinction between metadata, opening prose, and in-body explanations should not be normalized blindly.
  - Strings, directive contents, and program semantics must not be modified as part of the delimiter cleanup.
- Taste dimensions: `focused_patches`, `local_consistency`
- Source intents: `hgcc-plugin:63925:414265dd_9cc52d34`, `hgcc-plugin:63925:4748b83a_00b050d6`
- Related cards: `HG-EXP-3EBEFC49745E9B37`

## `HG-EXP-695393A559D90B41` - Verify claimed textual fixes in the latest patchset

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Review-state gate: keep the finding open until the latest visible revision demonstrates the correction or records an explicit alternative disposition.`.
- Judgment: Do not resolve a requested textual correction merely from an acknowledgement; inspect the edited location in the latest patchset and verify that the reported defect is absent.
- Reviewer intent: Ensure that review-thread completion reflects the latest visible patch rather than an acknowledgement alone.
- Desired quality: Review state that is traceable to an observable correction in the revision being evaluated.
- Rationale: A correction can be made in the wrong occurrence, omitted from the uploaded revision, or only claimed in discussion. Closing the finding without checking the patch leaves the known defect and creates false review completion.
- Scope: Follow-up review of a source-comment spelling correction when an author reports it fixed but the latest visible patch may still contain the old token. No exact current upstream counterpart was found; the lesson concerns revision verification rather than upstream code.
- Applies by paths: `/PATCHSET_LEVEL`, `hcc1/ipa-branch-reorder.cc`, `hcc1/*.cc`
- Applies by languages: `c++`, `none`
- Applies by ir: `NONE`
- Applies by keywords: `optimze`, `optimize`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Open the latest visible patchset at the targeted line and confirm the old defective text is gone and the intended replacement is present.
  - Search the latest file or diff for the original token to catch an unchanged or second occurrence.
  - Compare the revision containing the acknowledgement with the revision under review; if no updated revision exposes the correction, keep the finding open.
  - If a different occurrence was edited, identify the remaining location precisely before requesting another revision.
- Counterexamples:
  - Do not report a failed correction solely from a stale viewer cache; first confirm that the latest revision is loaded.
  - When a correction is explicitly deferred to a separate patch, record that disposition rather than marking the current patch as fixed.
  - A search hit in an intentional identifier or quoted example does not prove that the prose correction failed.
- Taste dimensions: `review_traceability`, `verification_discipline`
- Source intents: `hgcc-plugin:63087:001227d2_981cc573`

## `HG-EXP-695A9F0E1B19E50D` - Make negative dump tests assert marker absence

- Lifecycle: `active`; kind: `invariant`; generality: `subsystem`; enforcement: `Direct correctness requirement for the test oracle.`.
- Judgment: When a negative transformation test expects zero occurrences of an identifiable dump marker, use an absence assertion or another demonstrably zero-occurrence oracle; never require that marker to occur.
- Reviewer intent: Ensure that a negative optimization testcase fails when the forbidden transformation appears rather than rewarding that transformation.
- Desired quality: Negative dump-test oracles whose passing condition accurately represents the intended absence of an optimization.
- Rationale: A positive occurrence count for the forbidden marker reverses a negative testcase's oracle and can make the test pass when the unwanted transformation occurs. The source directly applies this correction to analogous negative cases, and the authoritative review checklist requires test oracles to distinguish over- from under-optimization. The frozen current-source record reports only that no exact candidate was found and does not establish the present state of any testcase.
- Scope: DejaGnu negative GIMPLE dump tests whose intended result is zero occurrences of an identifiable transformation marker.
- Applies by paths: `**/testsuite/**/*.c`, `plugin/testsuite/gcc.dg/hcc1/tree-ssa/loop-distribute-math-patterns-run-neg-1.c`
- Applies by languages: `c`
- Applies by ir: `GIMPLE`, `TESTSUITE`
- Applies by keywords: `scan-tree-dump-times`, `scan-tree-dump-not`
- Applies by change_kinds: `test`
- Checks:
  - Determine from the testcase's purpose, name, comments, and expected behavior whether the transformation marker is required or forbidden.
  - For every forbidden marker, inspect the dump directive and verify that its passing condition is zero occurrences rather than a positive count.
  - Confirm that the test options and dump selector reach the intended pass and that the scanned marker identifies the transformation whose absence is expected.
  - Apply the same polarity check to analogous negative cases added or changed by the patch.
- Counterexamples:
  - A positive testcase that intentionally expects a nonzero number of occurrences should retain a positive count assertion.
  - A negative case already validated by an independent runtime, diagnostic, or different dump-property oracle does not automatically need a redundant marker-absence directive.
  - A marker that can also be emitted by an allowed transformation is not a sound absence oracle until the pattern is made specific.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:60127:b61ae2a7_cb5df258`
- Related cards: `HG-EXP-3CD3B698A440585E`, `HG-EXP-71A62B5137CC7209`, `HG-EXP-98808F46335EF859`, `HG-EXP-AC32F6D02A62236F`, `HG-EXP-B73BA1F6173069D8`

## `HG-EXP-6A1763EEC366DAFC` - Make dump assertions aware of alias state

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Direct replacement of an impossible dump expectation, conditional on confirming alias and body state at the tested phase.`.
- Judgment: If a function is a bodyless alias at the observed IPA phase, its dump oracle should verify the pass's alias-handling outcome rather than require a per-alias body transformation that cannot occur.
- Reviewer intent: Assert behavior that is possible for each symbol at the observed IPA phase, accounting for aliases that no longer own a transformable body.
- Desired quality: Phase-aware dump tests whose oracle distinguishes body transformation from correct alias handling.
- Rationale: An impossible per-alias success assertion can fail even when the pass handles the alias relationship correctly. The available authoritative material supports phase-sensitive and alias-aware verification generally, but the frozen upstream lookup did not confirm this downstream pass's alias state or diagnostic wording.
- Scope: IPA branch-hoist dump tests where identical functions may have been represented as aliases before the pass stage observed by the oracle.
- Applies by paths: `gcc/testsuite/gcc.dg/ipa/ipa-branch-hoist-*.c`, `gcc/testsuite/gcc.dg/ipa/ipa-branch-hoist-12.c`
- Applies by languages: `c`
- Applies by ir: `IPA`
- Applies by keywords: `alias`, `dg-final`, `scan-tree-dump`
- Applies by change_kinds: `test`
- Checks:
  - Generate or inspect the dump at the exact phase named by the test and map every asserted symbol to its alias status and body ownership at that phase.
  - Retain per-symbol transformation assertions only for nodes that still own transformable bodies.
  - For a bodyless alias, identify a stable pass outcome that demonstrates correct alias handling and assert that outcome instead of an impossible transformation.
  - Run the focused test and verify that the revised oracle still fails when alias handling is removed or the required source transformation is absent.
- Counterexamples:
  - Distinct function nodes that retain their own bodies at the observed phase may each require a transformation assertion.
  - An alias created only after the tested pass does not invalidate a per-function assertion at the earlier phase.
- Taste dimensions: `diagnostic_precision`, `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:61650:3737f032_9b970a47`
- Related cards: `HG-EXP-4666415139899EF6`, `HG-EXP-633AD5162F5F33B8`, `HG-EXP-8F992A033F0DFC33`

## `HG-EXP-6D8700DCDCD1632C` - Ask whether deferred branch scripts affect pending testing

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Non-blocking coordination question; prompt work was suggested only if feasible, and deferral was accepted once the pending test was said to be unaffected.`.
- Judgment: When build-script changes leave corresponding work for another compiler branch and a pending test is named, ask whether that test depends on doing the branch work now. Keep the request non-blocking when the existing test path is reported unaffected.
- Reviewer intent: Surface whether branch-specific build-script work is needed for a pending test, while allowing it to remain follow-up work when that test already has an unaffected path.
- Desired quality: Build-script scheduling reflects the concrete test need discussed for an affected branch without expanding the current patch when that test can already proceed.
- Rationale: Branch-specific script work can matter when testing is waiting, but the supplied discussion supports only a timing question: alignment was deferred after the current test was said to be unaffected. It does not establish script-parity dimensions, follow-up ownership, or milestone requirements, and the verification records add no such policy.
- Scope: Patches that add or reorganize build scripts in a multi-branch compiler repository while review discussion identifies a pending branch test; limited to asking whether that test depends on corresponding script work.
- Applies by paths: `/PATCHSET_LEVEL`, `build-script/**/*.sh`
- Applies by languages: `none`, `shell`
- Applies by ir: `NONE`
- Applies by keywords: `PATCHSET_LEVEL`
- Applies by change_kinds: `build`, `script`
- Checks:
  - From the patch description and review thread, identify only the compiler branches explicitly tied to pending testing.
  - Inspect the changed build-script set and ask whether the named test needs corresponding branch-script work now or can use an existing path.
  - If deferral is proposed, verify that the response addresses the named test's immediate ability to proceed; do not infer ownership, a milestone, or detailed script parity that the evidence does not provide.
- Counterexamples:
  - No pending branch test is identified, so this lesson does not justify immediate alignment of every historical branch.
  - The named test can proceed through an existing unaffected path, so deferred alignment remains non-blocking.
  - The patch changes build tooling for a single branch and makes no corresponding multi-branch work relevant.
- Taste dimensions: `complete_migrations`, `focused_patches`
- Source intents: `hgcc:57561:eace5632_c56cd05a`
- Related cards: `HG-EXP-CB623ABC1689168E`

## `HG-EXP-6DC956A28FDD7806` - Keep assembly scans tied to transformation preconditions

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required regression-suite adaptation with explanatory evidence`.
- Judgment: An instruction-scan expectation is justified only while the test creates the semantic operand relationship that requires that instruction; when allocation removes that precondition, update the oracle instead of forcing the former output.
- Reviewer intent: Revalidate target scan expectations when allocator or cost-model changes alter the operand relationship that enables a false-dependency-clearing transformation.
- Desired quality: Regression tests whose assembly or dump oracles detect the intended transformation without freezing incidental register allocation.
- Rationale: Register allocation can legitimately make a destination and source identical, eliminating the false dependency that a clearing instruction would address. Keeping the former scan would turn incidental allocation into the contract. The frozen current-source search found no exact API hit and the available record lacks post-update results, so reviewers must re-establish the operand facts from generated output.
- Scope: Target assembly-scan regressions accompanying register-allocation or cost-model changes where operand identity controls destination clearing. The frozen current-source evidence does not establish the present target behavior.
- Applies by paths: `/PATCHSET_LEVEL`, `gcc/testsuite/**`
- Applies by languages: `c`, `c++`, `none`
- Applies by ir: `RTL`, `TARGET`, `TESTSUITE`
- Applies by keywords: `vperm`, `vxorps`
- Applies by change_kinds: `test`
- Checks:
  - Compile each affected test with its declared options and inspect generated assembly or RTL to record whether the relevant destination and source operands are identical.
  - For every scan expecting vxorps, trace the tested vperm operand relationship and demonstrate that a false dependency exists when the scan is expected to match.
  - Run the targeted DejaGNU cases before and after the test-only adjustment and compare results; do not accept a textual rewrite without execution.
  - Review the test diff for unrelated pressure changes introduced solely to recover former assembly.
- Counterexamples:
  - A scan for an instruction required by the ISA or ABI regardless of operand allocation should not be relaxed merely because allocation changed.
  - A runtime correctness oracle that does not depend on incidental register identity does not require this scan-specific adaptation.
- Taste dimensions: `test_oracle_quality`, `explicit_invariants`, `evidence_for_cost_decisions`
- Source intents: `hgcc:64081:56832f9b_a215a5fe`
- Related cards: `HG-EXP-1CB648D50FB7ACA5`, `HG-EXP-89752330E473EE83`, `HG-EXP-AE904F2851ACE01C`, `HG-EXP-AF03E27CC58760CB`, `HG-EXP-BF639B09F80617D3`

## `HG-EXP-700E6C41D68BF1D2` - Check Before Defining a Fallback Testsuite Procedure

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Require the potential same-name case to be handled for this fallback-after-support-load pattern; the evidence supports an existence guard but not broader collision tests, load-order claims, or override requirements.`.
- Judgment: In a DejaGNU driver that loads shared support before adding a global fallback procedure, check whether that procedure already exists and define the fallback only when it is absent.
- Reviewer intent: Resolve a potential same-name collision before adding a global fallback procedure after shared test support has been loaded.
- Desired quality: A fallback procedure installed only when a same-named global procedure is absent.
- Rationale: The diff loads a support library and then adds a global procedure. The reviewer did not establish what duplicate definitions do; the comment asked that question and suggested checking whether the procedure already exists, after which the author reported adding such a check. The revised form is absent from the captured context, and the supplied verification establishes neither duplicate-procedure semantics nor the scope of the no-hit search. The reusable lesson is therefore the narrow existence guard, not an asserted overwrite or load-order failure mechanism.
- Scope: DejaGNU \`.exp\` drivers that load shared support and then introduce a global procedure intended as a fallback when the same name may already exist.
- Applies by paths: `**/*.exp`, `testsuite/gcc.dg/hcc1/tree-ssa/tree-ssa.exp`
- Applies by languages: `text`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `load_lib`, `proc`
- Applies by change_kinds: `script`, `test`
- Checks:
  - In a new \`.exp\` diff, locate global procedure definitions that follow shared-support loading and determine whether they are intended as fallbacks.
  - Verify that the existence query occurs before the fallback definition and that the definition is reached only when the name is absent.
  - Confirm that the patch does not depend on a particular duplicate-definition outcome unless that behavior is established by separate evidence.
- Counterexamples:
  - The new procedure is confined to a private namespace where it cannot collide with a loaded global support procedure.
  - The patch modifies an existing procedure rather than introducing a second fallback definition.
  - The change deliberately implements replacement under a separately established contract; this historical case does not decide that policy.
- Taste dimensions: `defensive_composition`, `explicit_assumptions`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63193:37542d64_e46a7e66`
- Related cards: `HG-EXP-F51874AD72DD0B40`

## `HG-EXP-71A62B5137CC7209` - Make gated optimization tests non-vacuous

- Lifecycle: `active`; kind: `invariant`; generality: `subsystem`; enforcement: `Require correction or direct activation evidence when a pass-specific test's visible configuration leaves the target pass gated off or permits its oracle to pass without executing the pass.`.
- Judgment: A tree-SSA dump test intended to exercise a gated optimization must use test directives that satisfy the pass's current gate. When its oracle is only a negative dump assertion, require independent evidence that the pass ran so the assertion cannot succeed merely because the gate stayed closed.
- Reviewer intent: Ensure an optimization test reaches the gated pass before interpreting its pass-specific dump oracle.
- Desired quality: Regression coverage that exercises the claimed optimization path instead of succeeding while the pass remains disabled.
- Rationale: A pass-specific assertion does not test transformation behavior when the pass never executes, and a negative scan is especially vulnerable to such vacuous success. Determine activation conditions from the current implementation and visible test configuration; a reported follow-up edit or resolved discussion does not establish the contents of the captured revision.
- Scope: GCC DejaGnu C and C++ tree-SSA tests intended to exercise a gated optimization through a pass-specific dump oracle; deliberate gate-disabled tests and general runtime-only tests are excluded.
- Applies by paths: `gcc/testsuite/gcc.dg/tree-ssa/*.c`, `gcc/testsuite/gcc.dg/tree-ssa/tensor-hoist.c`, `gcc/testsuite/g++.dg/tree-ssa/*.C`, `gcc/testsuite/g++.dg/tree-ssa/tensor-hoist-6.C`
- Applies by languages: `c`, `c++`, `gcc-option`
- Applies by ir: `GIMPLE`, `TESTSUITE`
- Applies by keywords: `dg-options`, `scan-tree-dump`, `scan-tree-dump-not`
- Applies by change_kinds: `option`, `test`
- Checks:
  - Locate the target pass's current gate and compare its conditions with the test's dg-options, effective-target directives, and relevant harness defaults.
  - Run the focused test with its declared configuration and inspect the relevant pass dump or diagnostic for evidence that the pass executed.
  - For a negative-only dump assertion, verify an execution witness or companion observation that would not succeed if the pass remained disabled.
- Counterexamples:
  - A test whose stated purpose is to verify that the pass remains disabled without a prerequisite should not be forced to enable it.
  - Do not demand a particular additional option when the existing directives or demonstrated harness defaults already satisfy the current gate.
  - A runtime semantic test that makes no pass-specific claim need not prove that this optimization pass ran.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:59832:f011747b_8e28f19d`, `hgcc:61768:cc45b247_34c6f3af`
- Related cards: `HG-EXP-0B4717A1B2B7A577`, `HG-EXP-154990E6BC592825`, `HG-EXP-19E3AB87509831F1`, `HG-EXP-1C9A9E5B8E06558A`, `HG-EXP-28A8C062D2BBADE3`, `HG-EXP-2FD0B76AC530BE0C`, `HG-EXP-3CD3B698A440585E`, `HG-EXP-409FEC1EC4849C93`, `HG-EXP-4F7AD577D4687B10`, `HG-EXP-5991426E7EE85E54`, `HG-EXP-5E7028C1FAD9A509`, `HG-EXP-695A9F0E1B19E50D`, `HG-EXP-7C0987BAE2CE9273`, `HG-EXP-8C4766F978E4A8CD`, `HG-EXP-AF03E27CC58760CB`, `HG-EXP-BD1A9988F6221015`, `HG-EXP-C9C7298B254994CF`, `HG-EXP-D04F9425C620335C`

## `HG-EXP-74A5C5344D829DFC` - Keep Target CI Routing Metadata in the Commit Subject

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required only while the current scheduler mapping and target-coverage need are both confirmed.`.
- Judgment: Where precheckin configuration maps \`\[chengdu\]\` in the commit subject to required target machines, include that exact tag for changes that need that environment before treating normal validation as complete.
- Reviewer intent: Ensure a target-relevant change automatically reaches the machine environment needed to expose platform-specific failures.
- Desired quality: Commit metadata that reliably selects the intended target-machine precheckin coverage.
- Rationale: Omitting scheduler-consumed metadata can silently skip the platform where a target-specific failure would appear. The frozen implementation-tree search did not verify this routing convention, and the authoritative sources support target-aware testing without documenting the tag, so enforcement must remain limited to repositories where the current scheduler mapping is confirmed.
- Scope: A repository precheckin workflow that currently uses a commit-subject token to route target-relevant changes to Chengdu machines.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `TARGET`, `TESTSUITE`
- Applies by keywords: `[chengdu]`
- Applies by change_kinds: `commit_message`
- Checks:
  - Classify whether the diff changes target-dependent behavior or otherwise requires the Chengdu machine environment.
  - Inspect the current precheckin routing configuration or documented job-selection rule and confirm that \`\[chengdu\]\` is still the exact consumed subject token.
  - Parse the commit subject and verify that the exact token is present when the routing condition applies.
  - Inspect the scheduled or completed precheckin jobs and confirm that the intended machine environment was actually selected.
- Counterexamples:
  - The current scheduler no longer consumes the subject tag; adding historical metadata would not route a job.
  - The change is target-independent and the standard matrix already supplies sufficient coverage.
  - The required machine job is selected explicitly through another current mechanism, making the subject tag redundant.
- Taste dimensions: `test_oracle_quality`
- Source intents: `hgcc-plugin:63331:f9d81ee0_ef3610b2`
- Related cards: `HG-EXP-3063744945BE3435`, `HG-EXP-A8B7AD7FE2BFA153`

## `HG-EXP-77553C9D634EFAB0` - Ask whether a reliable failure can be reduced

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory review question; the source supports requesting a reduction but not mandating a flaky isolated case or broader fallback obligations.`.
- Judgment: When a bug-fix diff contains no focused regression testcase, ask whether the failing scenario can be reduced to a case that still reproduces reliably. An isolated file that fails only intermittently does not demonstrate a successful stable reduction.
- Reviewer intent: Determine whether a reliably reproduced bug can be captured in a smaller regression testcase without losing reproducibility.
- Desired quality: A focused regression testcase when reliable reduction is feasible, without presenting an intermittent isolated case as a completed reduction.
- Rationale: The source shows a production-only bug-fix diff, a direct request for a reduced regression testcase, and a report that the failure was consistent only in a larger system test but intermittent after single-file isolation. It does not show a reduced testcase, existing automated integration coverage, or any obligation to add fallback coverage, document dependencies, or continue reduction.
- Scope: Bug-fix patches without a focused regression testcase where a reliably observed larger scenario may become intermittent under single-file reduction. The lesson supports asking about reliable reduction, not imposing an unevidenced fallback-testing or documentation policy.
- Applies by paths: `/PATCHSET_LEVEL`, `gcc/**/*.cc`, `**/testsuite/**`
- Applies by languages: `c`, `c++`, `none`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `regression`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Check whether the bug-fix diff adds or updates a focused regression testcase for the reported failure.
  - If no focused testcase is present, ask whether the reliably failing scenario can be reduced without changing its reproduction behavior.
  - If isolation is reported to make the failure intermittent, do not count that isolated file as a demonstrated stable regression testcase or infer unshown fallback coverage.
- Counterexamples:
  - A focused testcase already reproduces the failure reliably, so an additional larger reproducer is not required by this lesson.
  - Isolation has been shown to make the failure intermittent; requiring that flaky file merely because it is smaller would not satisfy the reduction goal.
  - A change is not a bug fix and has no reported failing scenario to reduce, so this review question is unsupported.
- Taste dimensions: `test_minimization`, `test_reproducibility`
- Source intents: `hgcc:60125:bfa37f08_12e94dcf`
- Related cards: `HG-EXP-3B53F04873757F89`, `HG-EXP-84B6368D345AD709`, `HG-EXP-AF03E27CC58760CB`, `HG-EXP-BF639B09F80617D3`, `HG-EXP-EFE808397F7FA399`

## `HG-EXP-7C0987BAE2CE9273` - Prove Observable-Effect Ordering in Early-Abort Tests

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Blocking when CFG evidence permits an observable operation before the original dereference; otherwise an evidentiary review question.`.
- Judgment: When a test is used to justify moving an inserted abort earlier on paths ending in a null dereference, confirm from the pre-transformation CFG that no observable operation lies between the proposed insertion point and the original dereference. Source order alone is not proof; if such an operation can execute in that interval, the test exposes a change under the pass's preservation contract.
- Reviewer intent: Make CFG evidence determine whether an inserted abort can suppress an observable operation before the access that justifies termination.
- Desired quality: Tests and review evidence that distinguish safe abort placement from behavior-changing placement.
- Rationale: An earlier abort can suppress output or another observable action, while the objection does not apply if CFG ordering places that action only after the dereference or makes it unreachable. The captured history and frozen source do not independently establish the disputed ordering. Because executing a null dereference is an unstable runtime oracle, the ordering claim should be validated primarily with CFG and transformation dumps.
- Scope: Tree-SSA tests reviewing where a null-dereference-driven abort transformation may place termination relative to observable calls.
- Applies by paths: `gcc/testsuite/gcc.dg/tree-ssa/insert-abort-47.c`, `gcc/testsuite/gcc.dg/tree-ssa/*.c`
- Applies by languages: `c`
- Applies by ir: `CFG`, `SSA`, `TESTSUITE`
- Applies by keywords: `abort`
- Applies by change_kinds: `test`
- Checks:
  - Compile the test with a CFG dump immediately before the transformation and record the blocks and edges containing the proposed insertion point, observable operations, and dereference.
  - Create a negative compile-only variant with an observable call provably before the dereference and verify through the pass dump that early insertion is rejected.
  - Create a positive variant in which the observable call is reachable only after the dereference and verify the intended transformation separately.
  - Do not use output from an execution that reaches undefined null dereference as the sole runtime oracle; use dump assertions or a defined proxy path.
- Counterexamples:
  - If CFG evidence proves every observable operation is reachable only after the original dereference, early insertion does not suppress that operation on the relevant path.
  - An observable-looking statement that is dead or unreachable before the insertion point does not establish a preservation failure.
  - A runtime test that executes undefined behavior and treats a particular output sequence as guaranteed is not a reliable near-miss oracle.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:62896:cb8835e8_e9c1fc01`
- Related cards: `HG-EXP-0B4717A1B2B7A577`, `HG-EXP-4F7AD577D4687B10`, `HG-EXP-71A62B5137CC7209`

## `HG-EXP-7CCF6015FB43D936` - Give run-mode optimizer tests an active semantic oracle

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required for this patch shape when a deterministic run test lacks any active semantic failure condition; the oracle's form is flexible, and a redundant in-source assertion is unnecessary when the harness already checks the same result.`.
- Judgment: A deterministic run-mode optimizer test that checks a pass dump should also make an incorrect program result an active harness failure through an independently validated assertion, abort condition, exit status, or output comparison.
- Reviewer intent: Pair evidence that an optimization occurred with an independently derived runtime check that fails when transformed code computes the wrong result.
- Desired quality: A deterministic, self-checking runtime regression test with separate transformation-presence and semantic-correctness oracles.
- Rationale: A dump scan proves that a transformation fired but not that behavior was preserved. Computing or printing a value, or leaving an assertion commented out, is not a semantic oracle unless the harness compares the result with a justified expectation and fails on disagreement.
- Scope: Deterministic C++ IPA if-combine run tests that compute a stable result and also use a pass-action or dump oracle.
- Applies by paths: `plugin/testsuite/g++.dg/hcc1/ipa/ipa-if-combine-*.C`, `plugin/testsuite/g++.dg/hcc1/ipa/ipa-if-combine-12.C`, `plugin/testsuite/g++.dg/hcc1/ipa/ipa-if-combine-13.C`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `assert`, `dg-do`, `dg-output`
- Applies by change_kinds: `test`
- Checks:
  - Confirm from harness metadata that the test runs, then identify the live computed value whose correctness should be observed and its reachable failure path.
  - Derive the expected result independently from program semantics, inputs, initialization, branch conditions, and updates rather than copying a commented or unexplained assertion.
  - Add or enable an active assertion, abort condition, exit-status check, or dg-output comparison and run the targeted test with options that reach the transformation.
  - Run an appropriate reference configuration where available and require the same expected result while separately confirming that the transformation-presence oracle triggers.
  - Temporarily perturb the expected value or condition, confirm that the harness reports failure, and then restore the correct oracle.
  - Verify that the observed computation is live, deterministic, and free of undefined, implementation-defined, or unstable behavior.
- Counterexamples:
  - A compile-only test whose sole purpose is an IR-shape or diagnostic check has no stable runtime result and does not need a fabricated runtime assertion.
  - A run test already checked by an external harness against exact output or exit status does not need a redundant in-source assertion when that oracle detects the same wrong result.
  - If the expected result is ambiguous or depends on undefined, implementation-defined, or unstable behavior, repair or narrow the test before adding an oracle rather than guessing a value.
- Taste dimensions: `deterministic_configuration`, `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:61069:3a7e5036_815a7b2d`, `hgcc:61069:c1407c06_1fbd704e`
- Related cards: `HG-EXP-224865EE44A1D3F1`, `HG-EXP-5B2C07E388685A99`, `HG-EXP-B88201BFC0519318`, `HG-EXP-EF6B2F86D41BEB3D`

## `HG-EXP-80F22803BFDC5DD6` - Cover configuration-sensitive optimization boundaries

- Lifecycle: `active`; kind: `case_lesson`; generality: `subsystem`; enforcement: `Advisory nit requesting concrete opposite-side coverage or a verified pointer to equivalent existing coverage.`.
- Judgment: When a nondefault threshold or optimization control determines whether a transformation is observable, cover both sides of that boundary or identify an existing test that already supplies the opposite-side oracle.
- Reviewer intent: Demonstrate both the configuration under which an optimization is observable and the opposite boundary where it must not occur.
- Desired quality: Focused positive and negative coverage for parameters or optimization options that materially determine the expected transformation.
- Rationale: A test exercised only under one hand-shaped configuration cannot distinguish a true precondition from incidental scaffolding. Authoritative testsuite guidance supports applicable boundary and negative cases, but the frozen upstream lookup did not establish which threshold or inlining settings affect this downstream transformation.
- Scope: IPA branch-hoist tests whose thresholds or inlining controls materially determine whether the expected transformation can be observed.
- Applies by paths: `gcc/testsuite/gcc.dg/ipa/ipa-branch-hoist-*.c`, `gcc/testsuite/gcc.dg/ipa/ipa-branch-hoist-1.c`
- Applies by languages: `c`
- Applies by ir: `IPA`
- Applies by keywords: `dg-options`, `--param`
- Applies by change_kinds: `test`, `option`
- Checks:
  - Vary each suspected configuration control independently across the relevant boundary and record whether the transformation marker changes.
  - Search the same testsuite class for existing opposite-side coverage and verify that it exercises the same transformation boundary, not merely the same option token.
  - If coverage is absent, add a focused negative case whose oracle fails when the transformation incorrectly occurs beyond the boundary.
  - Run the positive and negative cases together and confirm that their oracles discriminate the two configurations.
- Counterexamples:
  - No additional variant is needed when changing the option cannot affect the expected transformation.
  - An already maintained test that exercises the same boundary and has a discriminating opposite-side oracle makes another variant redundant.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:61650:72357e0f_aac69470`
- Related cards: `HG-EXP-1C9A9E5B8E06558A`, `HG-EXP-1D8647A26C2AFC7E`, `HG-EXP-5B2C07E388685A99`, `HG-EXP-65E89BA6F290D687`, `HG-EXP-9F766EB76EA226DE`, `HG-EXP-B44BE5C4EDDDB143`, `HG-EXP-FD01C063D9E26569`

## `HG-EXP-84B6368D345AD709` - Require a justified oracle for computed floating-point results

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Raise as a proof-or-tolerance review question. Require a reasoned oracle, but do not mandate a tolerance when exactness is demonstrated or prescribe an epsilon unsupported by the computation.`.
- Judgment: Use exact equality for a computed floating-point result only when every relevant operation, intermediate, and permitted evaluation order is proved exact or exact representation is the intended contract; otherwise use a justified absolute, relative, combined, or ULP tolerance.
- Reviewer intent: Distinguish material numerical regressions from benign floating-point variation by requiring either a complete exactness proof or a discriminating, justified tolerance.
- Desired quality: Portable floating-point runtime tests whose acceptance bounds reflect their numerical contract and still reject representative defects.
- Rationale: Optimization, target arithmetic, library behavior, evaluation order, and reduction association can change low-order bits without making a computation incorrect. Conversely, an arbitrary or copied tolerance can hide the regression under test. Integer-valued operands alone do not prove that every floating intermediate or partial sum is exact, and the evidence establishes no universal epsilon formula.
- Scope: C and Fortran plugin runtime tests that directly compare computed floating-point calculations or reductions and may encounter legitimate target-, optimization-, library-, evaluation-order-, or association-dependent variation.
- Applies by paths: `plugin/testsuite/gcc.dg/**/*.c`, `plugin/testsuite/gcc.dg/hcc1/ipa/ipa-heap-array-elimination-1.c`, `plugin/testsuite/gcc.dg/hcc1/ipa/ipa-heap-array-elimination-2.c`, `plugin/testsuite/gcc.dg/hcc1/tree-ssa/loop-distribute-math-patterns-run-13.c`, `plugin/testsuite/gfortran.dg/**/*.f90`, `plugin/testsuite/gfortran.dg/hcc1/ipa/ipa-heap-array-elimination-17.f90`
- Applies by languages: `c`, `none`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `epsilon`, `fabs`, `reduction`
- Applies by change_kinds: `test`
- Checks:
  - Trace how expected and actual values are produced, including declared types, floating operations, library calls, transformations, evaluation-order choices, and every permitted reduction association.
  - Determine whether the test contract is numerical closeness, exact representability, a prescribed rounding result, or a particular bit pattern before changing the comparison.
  - For an exact oracle, bound every operand, intermediate, and partial sum under all permitted evaluation trees and record why each remains exactly representable.
  - If exactness cannot be proved, derive an absolute, relative, combined, or ULP bound from the expected magnitude, behavior near zero, operation count, and error budget.
  - Compare a sibling test's tolerance only after verifying analogous operand ranges, operation counts, result magnitudes, and numerical contracts.
  - Perturb the result inside and beyond the proposed bound and confirm that benign variation passes while a representative material error fails.
  - Run the oracle under the relevant optimization and target configurations, and apply the same policy to sibling cases only where their numerical contracts are equivalent.
- Counterexamples:
  - A conformance test for a specified IEEE encoding, bit pattern, or rounding result must retain its exact oracle.
  - Equality is justified when all operands, intermediates, partial sums, and permitted evaluation orders are proved exactly representable.
  - A tolerance wide enough to admit the material error or faulty result targeted by the test is weaker than the exact comparison and must be rejected.
  - Copying an epsilon from a sibling test with a substantially different magnitude or arithmetic does not justify the oracle.
- Taste dimensions: `deterministic_configuration`, `explicit_invariants`, `local_consistency`, `test_oracle_quality`
- Source intents: `hgcc:59472:40b71d87_a53b87a8`, `hgcc:59472:69b371f8_0f368b1e`, `hgcc:59472:7cc58668_6b93efd1`, `hgcc:60127:fc3676dc_9f6f99c7`
- Related cards: `HG-EXP-3CD3B698A440585E`, `HG-EXP-77553C9D634EFAB0`, `HG-EXP-BEEA14F49F41669D`

## `HG-EXP-89752330E473EE83` - Prove companion tests execute the changed RTL path

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `conditional test-coverage request`.
- Judgment: Accept a related or backported regression test as coverage only after its generated RTL is shown to satisfy the changed branch conditions; upstream association alone does not prove reachability.
- Reviewer intent: Evaluate a proposed companion test against the actual RTL guard and adapt it when necessary so it executes the changed allocator path.
- Desired quality: Regression coverage that demonstrably enters the altered control path instead of passing solely because it accompanied a related upstream change.
- Rationale: A test can compile and pass while never entering the guarded code. For an allocator path conditioned on REG_EQUIV, the generated note and surrounding RTL shape are the relevant proof. Current-source evidence confirms that REG_EQUIV remains semantically significant in RTL, but it does not locate or verify the reviewed allocator guard, so reachability must be checked in the actual patch.
- Scope: Selection or adaptation of a GCC RTL regression test intended to cover an allocator cost path whose reachability depends on REG_EQUIV. Current exact hits establish only the note's general role, not the specific guard.
- Applies by paths: `/COMMIT_MSG`, `gcc/testsuite/**`
- Applies by languages: `c`, `commit-message`
- Applies by ir: `RTL`, `TESTSUITE`
- Applies by keywords: `REG_EQUIV`
- Applies by change_kinds: `commit_message`, `test`
- Checks:
  - Identify every condition guarding the changed allocator path, including the required REG_EQUIV state.
  - Compile the candidate test with its declared dg-options and inspect the detailed IRA RTL dump for the required note and value flow.
  - Use dump evidence, a debug counter, instrumentation, or a controlled test variant to demonstrate that the changed branch is entered rather than inferring coverage from PASS alone.
  - If the upstream test misses the guard, adapt the input minimally and recheck both branch reachability and the final oracle.
  - Run the targeted DejaGNU case and confirm that the oracle fails when the changed behavior is deliberately disabled or otherwise absent.
- Counterexamples:
  - A prerequisite test that passes but generates pointer-derived RTL without REG_EQUIV does not cover a branch guarded by that note.
  - A test associated with the same upstream series need not be copied when it exercises behavior independent of the backported change.
- Taste dimensions: `test_oracle_quality`, `explicit_invariants`, `evidence_for_cost_decisions`
- Source intents: `hgcc:64081:8235eea1_82f14701`
- Related cards: `HG-EXP-3063744945BE3435`, `HG-EXP-6DC956A28FDD7806`, `HG-EXP-F9AF624670F29909`

## `HG-EXP-8C4766F978E4A8CD` - Exercise the inter-stage mutation claimed by an IPA regression test

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Conditional: required when the test or patch claims coverage of the inter-stage failure; otherwise retain a narrower coverage claim.`.
- Judgment: A test claimed to cover a failure arising between whole-program analysis and function transformation must exercise that stage ordering and intervening state mutation; merely executing the affected pass does not prove regression coverage.
- Reviewer intent: Ensure a regression claim covers the temporal compiler state that made the safety failure possible.
- Desired quality: An IPA regression test reaches the relevant LTO stages, creates the required CFG transition, and has an oracle sensitive to the unsafe transform.
- Rationale: A coverage-only case can pass while the temporal failure remains unmodeled. GCC guidance confirms distinct LTO stages and the need for discriminating test oracles, but no exact upstream source hit verifies this plugin scenario.
- Scope: Plugin IPA regression claims involving a CFG change after whole-program analysis and before a later transform.
- Applies by paths: `testsuite/g++.dg/hcc1/ipa/*.C`, `testsuite/g++.dg/hcc1/ipa/ipa-if-combine-20.C`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `IPA`, `LTO`, `TESTSUITE`
- Applies by keywords: `-flto`, `dg-options`
- Applies by change_kinds: `test`
- Checks:
  - Verify that test directives and options actually select LTO and reach both the analysis and transform stages involved in the claim.
  - Inspect appropriate dumps or checking output to confirm that the relevant CFG state changes between the two stages.
  - Demonstrate that the oracle fails under the known unsafe behavior or an equivalent controlled mutation, rather than passing solely because compilation completes.
- Counterexamples:
  - A compile-only test that exercises the helper without the inter-stage CFG mutation is valid safety coverage but not proof of the temporal regression.
  - A failure confined to a single non-LTO pass execution does not require modeling WPA-to-transform state.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc-plugin:64215:12d9bf1f_49af5f79`
- Related cards: `HG-EXP-0028CF2DFB157AF0`, `HG-EXP-71A62B5137CC7209`, `HG-EXP-F9AF624670F29909`

## `HG-EXP-8F992A033F0DFC33` - Match stable dump semantics, not generated suffixes

- Lifecycle: `active`; kind: `case_lesson`; generality: `subsystem`; enforcement: `Requested robustness correction for affected and analogous scans, unless exact spelling is semantically relevant.`.
- Judgment: When a dump test verifies a transformation rather than an exact clone name, match the stable function-name prefix and surrounding diagnostic while allowing legal pass-generated suffixes.
- Reviewer intent: Keep transformation scans discriminating while tolerating legal name suffixes introduced by preceding IPA passes.
- Desired quality: Stable dump tests that identify the intended function and outcome without depending on nonsemantic clone spelling.
- Rationale: Hard-coding a generated name couples the oracle to preceding cloning and propagation passes, producing false regressions when only a suffix changes. The frozen upstream lookup did not confirm the current suffix set or diagnostic, so the affected dump must establish which text is stable; this judgment does not justify an unrestricted wildcard.
- Scope: IPA branch-hoist and branch-outline dump scans whose function names may acquire nonsemantic suffixes from preceding IPA transformations.
- Applies by paths: `gcc/testsuite/gcc.dg/ipa/ipa-branch-*.c`, `gcc/testsuite/gcc.dg/ipa/ipa-branch-outline-1.c`
- Applies by languages: `c`
- Applies by ir: `IPA`
- Applies by keywords: `constprop`, `dg-final`, `scan-tree-dump`
- Applies by change_kinds: `test`
- Checks:
  - Inspect dumps produced under the test's normal pipeline and separate the stable function prefix and outcome text from generated suffixes.
  - Constrain the scan pattern to the stable prefix, the suffix position, and the surrounding transformation diagnostic rather than replacing the whole name with an unrestricted wildcard.
  - Run the test in configurations that do and do not produce the observed clone suffix, when both are supported, and require the same semantic outcome.
  - Test the pattern against a nearby unrelated function or diagnostic to confirm that the relaxed expression remains discriminating.
  - Search analogous tests for the same hard-coded suffix assumption and change only cases with the same semantic boundary.
- Counterexamples:
  - An exact full name should remain required when clone naming is itself the behavior under test.
  - A full name may be necessary when the stable prefix and surrounding diagnostic cannot distinguish the intended node from another transformed node.
- Taste dimensions: `diagnostic_precision`, `test_oracle_quality`
- Source intents: `hgcc:61650:8cbaa0a2_6f20656b`
- Related cards: `HG-EXP-4666415139899EF6`, `HG-EXP-633AD5162F5F33B8`, `HG-EXP-6A1763EEC366DAFC`

## `HG-EXP-90C757666DB36B10` - Keep executable-test divisors provably nonzero

- Lifecycle: `active`; kind: `invariant`; generality: `subsystem`; enforcement: `Blocking for an executable path with a zero-capable divisor; the specific remediation remains a local design choice.`.
- Judgment: An executable test must not reach division or remainder with a divisor that can be zero; establish a nonzero divisor for every reachable execution of the tested expression.
- Reviewer intent: Ensure that an executable transformation test cannot reach division or remainder with a zero divisor.
- Desired quality: Runtime tests whose arithmetic remains defined so failures remain attributable to the compiler behavior under test.
- Rationale: The supplied test executes remainder with rand as its divisor, and the reviewer directly identified that zero may be produced. A zero divisor makes the arithmetic invalid and can determine the test outcome instead of the optimization under test. The supplied checklist independently requires runtime oracles to avoid undefined behavior. The thread accepted a reported adjustment intended to avoid zero, but the visible window remains the pre-adjustment version, and the evidence does not support an additional range or overflow objection to that accepted remedy.
- Scope: Executable C tests for plugin loop transformations whose division or remainder divisors come from rand or another input evidenced to include zero.
- Applies by paths: `plugin/testsuite/gcc.dg/hcc1/tree-ssa/lsm-1.c`, `plugin/testsuite/gcc.dg/hcc1/tree-ssa/*.c`
- Applies by languages: `c`
- Applies by ir: `LOOP`, `TESTSUITE`
- Applies by keywords: `rand`
- Applies by change_kinds: `test`
- Checks:
  - Search changed executable tests for division and remainder expressions on reachable paths.
  - Trace each divisor through its constants, guards, initialization, and evidenced input range to determine whether zero can reach the operation.
  - When zero is possible, inspect the proposed guard or normalization and verify that its resulting divisor is nonzero for the test inputs represented by the patch.
  - Verify that the arithmetic remains live, the changed pass is reached, and the test oracle can still distinguish the intended transformation result.
  - Exercise a zero-producing source case or otherwise demonstrate how that case becomes a nonzero divisor.
- Counterexamples:
  - A compile-only test in which the division or remainder expression is never executed is outside this runtime concern.
  - A dominating guard or evidenced input range that excludes zero already establishes the required property.
  - A constant nonzero divisor that cannot be changed by test inputs needs no additional normalization.
- Taste dimensions: `test_oracle_quality`, `explicit_invariants`, `defined_test_execution`
- Source intents: `hgcc:59381:c26a5f79_69d3a75d`
- Related cards: `HG-EXP-0B4717A1B2B7A577`

## `HG-EXP-91989EB19325DD54` - Keep post-normalization CFG predicates internally consistent

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `correctness requirement for this normalized CFG shape`.
- Judgment: After normalizing an allowed empty connector to its predecessor, validate the resulting header identity; do not additionally require an edge whose endpoints normalization makes identical unless a self-edge is part of the accepted topology.
- Reviewer intent: Prevent a structural check from rejecting an accepted empty-connector loop nest by testing a relationship that normalization has already changed.
- Desired quality: A minimal CFG-shape predicate whose conditions describe the same canonical topology and distinguish supported from unsupported nests.
- Rationale: Once normalization makes the candidate block equal to the expected outer header, identity proves the intended relationship. An additional edge query can instead ask for a self-edge and create a false rejection. Current exact hits establish that find_edge looks up an edge between two blocks, but they do not verify the historical loop-nest recognizer or its current topology.
- Scope: Perfect-loop-nest recognition that accepts either adjacent headers or one empty connector and then normalizes that connector through its predecessor.
- Applies by paths: `gcc/tree-loop*.cc`, `gcc/tree-loop-group-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`
- Applies by keywords: `find_edge`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Symbolically trace the normalized block value for directly adjacent headers and for one allowed empty connector.
  - Write down the endpoints passed to every find_edge call after normalization and verify that they represent a required edge rather than an accidental self-edge.
  - Run recognition tests for direct adjacency, one empty connector with the expected predecessor, a non-empty connector, and a connector with ambiguous predecessors.
  - Remove each structural conjunct independently and confirm through negative tests which unsupported topology it excludes.
- Counterexamples:
  - Normalization leaves two distinct blocks and direct edge existence is itself part of the accepted shape, so find_edge supplies information not implied by identity.
  - A connector can have multiple predecessors or contain meaningful statements, requiring additional structural checks beyond normalized header equality.
- Taste dimensions: `explicit_invariants`, `local_consistency`, `test_oracle_quality`
- Source intents: `hgcc:63074:f02dfbea_5efd15ae`
- Related cards: `HG-EXP-B8C1E0BBF619EBC5`

## `HG-EXP-91F3D0E083D5FC12` - Match a Regression Driver's Mode to the Reproduced Defect

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Treat this as a concrete correction when review evidence shows that the lower mode reproduces the same defect; otherwise raise it as a verification question.`.
- Judgment: When review evidence shows that a regression reproduces at a lower ordered transformation mode, configure its dedicated driver entry for that mode instead of a higher one; retain the higher mode when higher-mode behavior is part of the defect.
- Reviewer intent: Keep a focused regression associated with the transformation level that the review evidence says reproduces the defect.
- Desired quality: A testsuite-driver entry whose selected transformation mode matches the demonstrated defect boundary.
- Rationale: Placing a dedicated regression under a higher mode can misattribute the failure and add transformations unrelated to the demonstrated trigger. The thread records an acknowledged correction to a lower mode, but the supplied diff does not contain the revised hunk, so the boundary must be confirmed from evidence available in each new review.
- Scope: Dedicated regression entries in testsuite drivers that group struct-transformation cases by ordered feature mode.
- Applies by paths: `plugin/testsuite/gcc.dg/hcc1/struct/*.exp`, `plugin/testsuite/gcc.dg/hcc1/struct/struct-reorg.exp`
- Applies by languages: `text`, `gcc-option`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `gcc-dg-runtest`
- Applies by change_kinds: `test`, `option`
- Checks:
  - Identify each new or changed regression-selection rule and compare its option with the neighboring mode sections.
  - Use the reproducer, issue, or focused results supplied in review to determine the lowest mode shown to reproduce the same defect.
  - If a lower mode is asserted but not demonstrated, request a focused comparison rather than lowering the option from numeric ordering alone.
  - Before moving a case, confirm that behavior enabled only by the higher mode is not part of the regression.
- Counterexamples:
  - A failure that appears only when a higher mode enables an additional transformation belongs under that higher mode.
  - A driver intentionally exercising the same case across multiple modes for broad coverage need not assign it to only the lowest mode.
  - Numeric ordering alone does not justify lowering an option when no evidence shows the same failure at the lower mode.
- Taste dimensions: `feature_level_attribution`, `test_configuration_precision`, `test_oracle_quality`
- Source intents: `hgcc:60147:9dbab25d_4a0d510f`
- Related cards: `HG-EXP-3063744945BE3435`, `HG-EXP-A0B643105EACD4BE`, `HG-EXP-B0323118B1278E2F`

## `HG-EXP-96CA37401F91C3C8` - Do not turn unsupported optimization cases into correctness oracles

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `non_blocking_optimization_coverage_question`.
- Judgment: A negative optimization test should require non-transformation only when program semantics justify rejection; if it captures a current analysis limitation, label and justify that limitation instead of presenting it as a legality rule.
- Reviewer intent: Keep negative regression expectations from freezing an unexplained analysis limitation as required compiler behavior.
- Desired quality: Negative optimization tests whose oracles distinguish semantic illegality from incomplete optimization coverage.
- Rationale: A hard negative dump assertion can preserve a missed opportunity indefinitely and later reject a safe improvement. The frozen upstream search found no exact matching API and therefore cannot establish whether the limitation still exists or is required.
- Scope: Negative reference-argument-promotion dump tests whose expected non-transformation may reflect analysis coverage rather than a semantic prohibition.
- Applies by paths: `plugin/testsuite/g++.dg/hcc1/tree-ssa/tree-reference-argument-promotion-neg-5.C`, `plugin/testsuite/g++.dg/hcc1/tree-ssa/tree-reference-argument-promotion*.C`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`, `TESTSUITE`
- Applies by keywords: `dg-final`, `scan-tree-dump-not`
- Applies by change_kinds: `test`
- Checks:
  - For every negative dump assertion, identify the source-level behavior that would be changed if promotion occurred.
  - Compare the asserted exclusion with the implementation guard and determine whether the guard expresses proven legality or unsupported analysis.
  - If the case is only unsupported, record that limitation explicitly and ensure the oracle can be revised when support is added.
  - Add or retain an observable correctness oracle so a future optimization cannot silently introduce wrong code.
- Counterexamples:
  - A demonstrated alias, escape, volatile access, or observable side effect makes promotion illegal; a hard negative transformation oracle is then appropriate.
  - A diagnostic or compile-failure test does not make an assertion about optimization eligibility and is outside this lesson.
- Taste dimensions: `test_oracle_quality`
- Source intents: `hgcc:60155:d18db7c0_3beb0a40`
- Related cards: `HG-EXP-30FE5190FA4456AD`, `HG-EXP-409FEC1EC4849C93`, `HG-EXP-4AA804DBD554C29D`, `HG-EXP-4F7AD577D4687B10`, `HG-EXP-AC32F6D02A62236F`, `HG-EXP-CE5AC33777347511`

## `HG-EXP-98808F46335EF859` - Make negative pass tests exercise the excluded scenario

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Substantive test-validity concern requiring correction.`.
- Judgment: A negative pass test must present the prerequisite or competing transformation named by its rationale; an option that disables that scenario makes a non-triggering oracle vacuous.
- Reviewer intent: Prevent negative optimization tests from passing vacuously without presenting the scenario they claim is unsupported.
- Desired quality: Semantically valid negative coverage with coherent options, input shape, documentation, and expected pass behavior.
- Rationale: The absence of a transformation proves nothing about an unsupported interaction when the test configuration prevents that interaction from arising in the first place.
- Scope: Negative tests for an optimization expected not to trigger after another optimization is allowed to act. Positive isolation controls are outside this rule. The no-exact-hit record does not verify the feature, final test revision, or option interaction in current upstream GCC.
- Applies by paths: `**/testsuite/**/*.c`, `plugin/testsuite/gcc.dg/hcc1/tree-ssa/loop_matrix_exp-neg-9.c`
- Applies by languages: `c`, `gcc-option`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `dg-options`, `scan-tree-dump-not`, `-fno-tree-vectorize`
- Applies by change_kinds: `test`, `option`
- Checks:
  - Map the test's stated exclusion to the options and input properties required to create that scenario; flag any directive that disables a prerequisite.
  - Run the prerequisite transformation's dump and confirm that the input reaches the claimed shape before checking that the pass under test does not trigger.
  - Run a positive or boundary control showing that the target pass can trigger, and verify that the negative oracle specifically distinguishes its absence.
  - Temporarily toggle the suspected disabling option and compare dumps to establish whether the original negative result was vacuous.
- Counterexamples:
  - A test explicitly checking behavior when a prerequisite is disabled may retain the disabling option when that disabled state is itself the documented subject.
  - A positive isolation test may deliberately suppress a competing optimization when its oracle verifies that the target pass then triggers.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:59395:7864c59e_54f6c9ee`
- Related cards: `HG-EXP-327B6029C34CDD7C`, `HG-EXP-3B53F04873757F89`, `HG-EXP-695A9F0E1B19E50D`, `HG-EXP-AF03E27CC58760CB`

## `HG-EXP-9F766EB76EA226DE` - Remove obsolete pass-disabling test workarounds

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Direct suite cleanup, conditional on demonstrating that the options are obsolete rather than intentional test controls.`.
- Judgment: Remove pass-disabling options from an optimization test when their sole purpose was to avoid an interaction that has been repaired; retain them when the test intentionally isolates a pass or covers disabled-pass behavior.
- Reviewer intent: Exercise the repaired IPA pipeline under representative optimization settings instead of preserving constraints introduced only for a resolved pass interaction.
- Desired quality: Optimization tests that retain pass-disabling options only when those options are part of the behavior being isolated or tested.
- Rationale: A stale disabling option suppresses cooperation present in normal optimized builds and can hide regressions in that cooperation. The frozen upstream lookup found no exact API hit, so the claimed repair and each option's purpose must be established from current patch evidence before removal.
- Scope: IPA branch-hoist and branch-outline tests carrying -fno-ipa-cp or -fno-ipa-sra solely as a workaround for an interaction claimed to be repaired.
- Applies by paths: `gcc/testsuite/gcc.dg/ipa/ipa-branch-*.c`, `gcc/testsuite/gcc.dg/ipa/ipa-branch-outline-1.c`
- Applies by languages: `c`
- Applies by ir: `IPA`
- Applies by keywords: `dg-options`, `-fno-ipa-cp`, `-fno-ipa-sra`
- Applies by change_kinds: `test`, `option`
- Checks:
  - Search the affected and analogous test class for -fno-ipa-cp and -fno-ipa-sra and inventory each occurrence.
  - For each occurrence, identify whether the option tests disabled-pass behavior, deliberately isolates one pass, or merely records an old workaround.
  - Run the focused tests with and without each candidate option and confirm that the normal pipeline reaches the intended pass and satisfies the existing oracle.
  - Remove only options whose obsolete-workaround purpose is demonstrated, then rerun the affected test group and compare results with its baseline.
- Counterexamples:
  - A test explicitly verifying behavior with IPA-CP or IPA-SRA disabled should retain the corresponding option.
  - A pass-isolation test may legitimately suppress neighboring optimizations even when those passes otherwise cooperate correctly.
- Taste dimensions: `test_oracle_quality`
- Source intents: `hgcc:61650:31ce7252_e5365745`
- Related cards: `HG-EXP-5B2C07E388685A99`, `HG-EXP-80F22803BFDC5DD6`, `HG-EXP-FD01C063D9E26569`

## `HG-EXP-A0325270B649958D` - Question Loop-Level-Specific Dump Oracles

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `required`.
- Judgment: For a test with several eligible loop levels, require an exact outer-level dump marker only when loop-level selection is part of the behavior under test. Otherwise retain an oracle that proves the essential transformation without fixing its incidental placement.
- Reviewer intent: Prevent a correct transformation from failing a test solely because the pass chose a different eligible loop level than an unnecessary exact scan expected.
- Desired quality: A focused, stable oracle that proves the required transformation without pinning incidental loop placement.
- Rationale: An unnecessary loop-level-specific scan can turn valid compiler behavior into a false failure. Because the historical request did not explain whether the marker was incorrect, redundant, or unstable, the reusable judgment remains a review question. The no-exact-hit current-source evidence supplies no independent upstream confirmation.
- Scope: Multi-level C loop-parallelization tests containing an exact outer-loop diagnostic scan when outer-level selection is not otherwise established as the required behavior. No exact current upstream counterpart was verified.
- Applies by paths: `plugin/testsuite/gcc.dg/hcc1/alp/auto-loop-parallelize-44.c`, `plugin/testsuite/gcc.dg/hcc1/alp/auto-loop-parallelize-*.c`
- Applies by languages: `c`
- Applies by ir: `LOOP`, `TESTSUITE`
- Applies by keywords: `scan-tree-dump`
- Applies by change_kinds: `test`
- Checks:
  - Map each exact dump scan to the behavior named by the test and identify whether outer-loop selection is an explicit requirement.
  - Evaluate the individual test with the outer-level scan disabled while retaining its runtime and remaining dump checks; verify that those checks still fail when the essential transformation is absent.
  - Inspect the transformation dump for other eligible loop levels and determine whether choosing one of them preserves the intended runtime behavior and legality boundary.
- Counterexamples:
  - Retain an exact outer-loop marker when the regression specifically concerns outer-loop selection, legality, or profitability.
  - Do not weaken the oracle if remaining checks would allow complete non-transformation or an invalid inner-loop transformation to pass.
- Taste dimensions: `diagnostic_precision`, `focused_patches`, `test_oracle_quality`
- Source intents: `hgcc:60141:b1aa7cc3_9f738073`
- Related cards: `HG-EXP-24D0BD6E326BA25E`, `HG-EXP-5E7028C1FAD9A509`, `HG-EXP-AC32F6D02A62236F`, `HG-EXP-AF03E27CC58760CB`

## `HG-EXP-A0B643105EACD4BE` - Constrain path-specific vectorizer tests

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Strong requirement for this patch shape when the test is explicitly intended to exercise the selected epilogue path and a competing strategy has been identified; otherwise the lesson does not apply.`.
- Judgment: When a target vectorizer test uses dump widths to exercise a particular epilogue strategy, constrain the test against a review-identified competing strategy that could otherwise change those dumps as compiler support evolves.
- Reviewer intent: Prevent a competing vectorization strategy from bypassing the path that a dump-based regression test is intended to exercise.
- Desired quality: A deterministic vectorizer test whose configuration selects the path asserted by its dump oracle.
- Rationale: A fixed-width dump oracle is coupled to strategy selection. If another strategy becomes available, the compiler can take a different path and make the scan fail without demonstrating that the intended capability regressed. Frozen verification found no exact current API match, so this lesson does not prescribe a parameter name, default, or current target capability.
- Scope: Target-specific C vectorizer tests whose fixed-width dump assertions are intended to exercise an unmasked epilogue path and for which review identifies masked partial vectorization as a competing future path.
- Applies by paths: `gcc/testsuite/gcc.target/*/*.c`
- Applies by languages: `c`, `gcc-option`
- Applies by ir: `LOOP`, `TARGET`, `TESTSUITE`
- Applies by keywords: `dg-options`, `scan-tree-dump`
- Applies by change_kinds: `option`, `test`
- Checks:
  - Read the test options and dump scans together; determine whether the asserted vector widths require a particular main-loop and epilogue path.
  - For a competing strategy identified in review, verify through the tested compiler invocation or an isolated vectorizer dump that the proposed constraint actually excludes that strategy.
  - Run the isolated test with the constraint and inspect the vectorizer dump to confirm that the expected widths come from the intended path.
  - When a suitable toolchain is available, compare constrained and unconstrained runs; check whether selecting the competing strategy changes only the path-specific oracle rather than demonstrating failure of the feature under test.
- Counterexamples:
  - The test is intended to exercise the competing masked strategy.
  - The oracle deliberately accepts either strategy or checks a property shared by both paths.
  - No competing strategy has been identified for the configurations on which the test runs, so adding a speculative constraint would not protect an evidenced invariant.
- Taste dimensions: `deterministic_configuration`, `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:62337:61d9950a_f0c7589a`
- Related cards: `HG-EXP-19E3AB87509831F1`, `HG-EXP-4B4462800B77C093`, `HG-EXP-4F7AD577D4687B10`, `HG-EXP-91F3D0E083D5FC12`, `HG-EXP-AF03E27CC58760CB`, `HG-EXP-B0323118B1278E2F`, `HG-EXP-B81BA5C6540A52FF`, `HG-EXP-EE8EF059211082AF`

## `HG-EXP-A636C5206611577F` - Use exact counts to test selective threshold filtering

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `recommended option-semantics coverage`.
- Judgment: For per-candidate cost filtering across nested opportunities, construct one test with candidates on both sides of a finite threshold and assert the exact number transformed.
- Reviewer intent: Show that a finite cost threshold filters nested transformation opportunities individually rather than being ignored or suppressing all opportunities together.
- Desired quality: Deterministic evidence that each nested candidate is judged against the configured cost limit.
- Rationale: A single success or failure cannot distinguish correct per-candidate accounting from an ignored threshold or all-or-nothing filtering. An exact count over mixed-cost candidates can.
- Scope: C++ plugin IPA tests containing multiple nested combination opportunities with different costs under one finite threshold. The companion case and derivation of its reported count are absent, while current-source verification found no exact API; no historical numeric threshold or expected count is carried forward.
- Applies by paths: `plugin/testsuite/g++.dg/hcc1/ipa/ipa-if-combine-*.C`, `plugin/testsuite/g++.dg/hcc1/ipa/ipa-if-combine-11.C`
- Applies by languages: `c++`, `gcc-option`
- Applies by ir: `IPA`
- Applies by keywords: `dg-options`, `dg-final`
- Applies by change_kinds: `test`, `option`
- Checks:
  - Enumerate every transformation opportunity in the test and derive each candidate's relevant cost independently from the expected dump count.
  - Choose a finite threshold that leaves at least one candidate eligible and at least one candidate over budget.
  - Use an exact-count dump oracle and map every expected transformation back to an enumerated candidate.
  - Repeat or reason through permissive and restrictive threshold settings to show that the oracle would detect both an ignored threshold and global all-or-nothing filtering.
- Counterexamples:
  - A single-candidate no-transform test belongs to simple boundary coverage and cannot demonstrate selective filtering across opportunities.
  - An exact dump count is unsupported when unrelated optimizations or unstable candidate ordering can change the number without violating the threshold semantics.
- Taste dimensions: `deterministic_configuration`, `evidence_for_cost_decisions`, `test_oracle_quality`
- Source intents: `hgcc:61069:c00564d9_3711de72`
- Related cards: `HG-EXP-1D8647A26C2AFC7E`, `HG-EXP-224865EE44A1D3F1`, `HG-EXP-5B2C07E388685A99`, `HG-EXP-EF6B2F86D41BEB3D`

## `HG-EXP-AC32F6D02A62236F` - Encode Unsupported Runtime-Stride Loops as Negative Tests

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required`.
- Judgment: When a loop's runtime stride or termination facts are unavailable at the transformation's analysis point, test safe non-transformation rather than asserting successful transformation. A non-unit stride alone is not evidence that the loop is unsupported.
- Reviewer intent: Keep optimization tests aligned with the pass's demonstrated capability boundary instead of treating an unanalyzable loop as a successful transformation case.
- Desired quality: Positive and negative tests that faithfully distinguish analyzable loops from loop forms the pass intentionally declines to transform.
- Rationale: A positive oracle for a loop whose trip count cannot be proven misrepresents pass capability and may encourage unsafe transformation. A negative oracle preserves the unsupported boundary while still detecting accidental transformation. The no-exact-hit current-source record does not prove that current upstream GCC shares this limitation.
- Scope: Loop-parallelization tests whose stride is a runtime value hidden from the relevant analysis point. Current-source verification supplies no exact matching upstream API or behavior.
- Applies by paths: `plugin/testsuite/gcc.dg/hcc1/alp/auto-loop-parallelize-14.c`, `plugin/testsuite/gcc.dg/hcc1/alp/auto-loop-parallelize-*.c`
- Applies by languages: `c`
- Applies by ir: `LOOP`, `TESTSUITE`
- Applies by keywords: `scan-tree-dump`, `scan-tree-dump-not`
- Applies by change_kinds: `test`
- Checks:
  - Compile with the test's exact options and inspect the pass-input dump, tracing the stride's SSA definition and any available sign or range facts.
  - Use the pass diagnostic or loop-analysis dump to establish whether a finite trip count is provable at the actual analysis point; do not infer support from source syntax alone.
  - Run the individual test with a negative transformation oracle and confirm that non-transformation is expected while any runtime correctness oracle still passes.
- Counterexamples:
  - A known positive constant stride can remain a positive case even when it is greater than one, provided the trip count is demonstrably analyzable.
  - If current implementation evidence shows that runtime stride sign and termination are now handled safely, a positive test may be appropriate and this historical limitation should be re-evaluated.
- Taste dimensions: `test_oracle_quality`
- Source intents: `hgcc:60141:50187d04_813e1af9`
- Related cards: `HG-EXP-5E7028C1FAD9A509`, `HG-EXP-695A9F0E1B19E50D`, `HG-EXP-96CA37401F91C3C8`, `HG-EXP-A0325270B649958D`, `HG-EXP-AF03E27CC58760CB`, `HG-EXP-C4AC2E2B056A678A`

## `HG-EXP-AE904F2851ACE01C` - Isolate operand relationships from incidental register pressure

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required regression-suite adaptation with explanatory evidence`.
- Judgment: When unrelated register pressure obscures the operand relationship under test, separate the scenarios into minimal independent cases, but do not split away an interaction that is itself the regression trigger.
- Reviewer intent: Structure target tests so incidental pressure from neighboring computations does not mask the operand relationship whose transformation is being checked.
- Desired quality: Small independent cases that keep required operand relationships observable while preserving all meaningful behavioral variants.
- Rationale: Large combined test functions can make allocation pressure determine whether a transformation's precondition exists. Independent cases reduce that accidental coupling and make each oracle interpretable. The historical record does not include post-change execution, and the frozen source search does not verify the target behavior, so the isolation must be demonstrated by compiling and running the proposed cases.
- Scope: Target regression tests in which unrelated computations change allocation enough to hide or create the operand relationship being scanned. It does not prescribe generally splitting large tests.
- Applies by paths: `/PATCHSET_LEVEL`, `gcc/testsuite/**`
- Applies by languages: `c`, `c++`, `none`
- Applies by ir: `RTL`, `TARGET`, `TESTSUITE`
- Applies by keywords: `vperm`, `vxorps`
- Applies by change_kinds: `test`
- Checks:
  - Minimize each affected function while retaining its target options, data dependencies, and intended operand relationship.
  - Compile every proposed independent case and verify that it reaches one intended relationship without relying on pressure from neighboring cases.
  - Inventory positive, negative, and boundary scenarios before and after splitting to ensure none are lost or duplicated without purpose.
  - Run the isolated tests through the targeted DejaGNU configuration and compare their assembly or dump oracles with the intended conditions.
- Counterexamples:
  - If interaction-induced register pressure is itself the behavior being tested, splitting the function removes the trigger and weakens coverage.
  - If a case already produces the required operand relationship robustly, splitting it solely to reproduce former instruction text is unsupported.
- Taste dimensions: `test_oracle_quality`, `explicit_invariants`, `complete_migrations`
- Source intents: `hgcc:64081:56832f9b_a215a5fe`
- Related cards: `HG-EXP-507595F930D3C9BB`, `HG-EXP-6DC956A28FDD7806`, `HG-EXP-AF03E27CC58760CB`

## `HG-EXP-AF03E27CC58760CB` - Require tests to prove path activation

- Lifecycle: `active`; kind: `heuristic`; generality: `subsystem`; enforcement: `implemented test-scope decision`.
- Judgment: A transformation regression test should demonstrate that its claimed path is reached. If upstream optimizer behavior makes the trigger unreachable or heuristic-dependent, provide a stable forcing condition and activation oracle, recast the test's claim, or remove the case.
- Reviewer intent: Prevent regression cases from passing vacuously or failing noisily when an unstable optimizer heuristic no longer reaches the transformation they claim to cover.
- Desired quality: Dependable activation of the claimed compiler path and an oracle that fails when that path regresses.
- Rationale: A case that never reaches its claimed transformation can pass without coverage, while a fragile heuristic trigger can fail after unrelated optimizer changes. The frozen source search found no exact API hit, so this card does not claim that any current prologue case is unstable; the authoritative checklist supports the general requirement that options reach the changed pass and the oracle distinguish behavior.
- Scope: Loop-vectorization regression tests whose claimed prologue or related transformation path depends on optimizer-controlled activation conditions.
- Applies by paths: `gcc/testsuite/**/*.c`, `/PATCHSET_LEVEL`
- Applies by languages: `c`, `none`
- Applies by ir: `LOOP`, `TESTSUITE`
- Applies by keywords: `dg-options`, `scan-tree-dump`, `vect`
- Applies by change_kinds: `test`, `delete_file`
- Checks:
  - Compile or run the test with its declared options and inspect the relevant vectorizer dump for evidence that the claimed path executed.
  - Temporarily disable or prevent the claimed transformation and verify that the test oracle fails rather than continuing to pass.
  - Identify every heuristic or upstream transformation on which activation depends and determine whether the test controls those conditions.
  - If reliable activation cannot be demonstrated, verify that deletion or recasting does not remove the suite's remaining stable coverage.
- Counterexamples:
  - Retain the case when a stable forcing mechanism or explicit activation assertion makes the claimed path dependable.
  - A test intentionally measuring heuristic selection may vary, provided its oracle and maintenance expectations explicitly account for that variability.
- Taste dimensions: `test_oracle_quality`
- Source intents: `hgcc:62337:a05a301b_66091c9a`
- Related cards: `HG-EXP-0B4717A1B2B7A577`, `HG-EXP-19E3AB87509831F1`, `HG-EXP-1C9A9E5B8E06558A`, `HG-EXP-1D33E521BDE2B315`, `HG-EXP-28A8C062D2BBADE3`, `HG-EXP-3063744945BE3435`, `HG-EXP-4277C36793756A41`, `HG-EXP-4666415139899EF6`, `HG-EXP-507595F930D3C9BB`, `HG-EXP-5E7028C1FAD9A509`, `HG-EXP-656B0508161B74D3`, `HG-EXP-6DC956A28FDD7806`, `HG-EXP-71A62B5137CC7209`, `HG-EXP-77553C9D634EFAB0`, `HG-EXP-98808F46335EF859`, `HG-EXP-A0325270B649958D`, `HG-EXP-A0B643105EACD4BE`, `HG-EXP-AC32F6D02A62236F`, `HG-EXP-AE904F2851ACE01C`, `HG-EXP-BF639B09F80617D3`, `HG-EXP-EFE808397F7FA399`, `HG-EXP-F6D0BF5D67D075E6`, `HG-EXP-F9AF624670F29909`

## `HG-EXP-AFD404DDB5601160` - Request a test for a localized checking repair

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Substantive but case-specific request for test evidence; an identified existing or companion case may satisfy it, while the exact harness, oracle, and execution procedure remain unspecified.`.
- Judgment: When a localized SSA pointer-metadata edit is presented as a checking-error fix, ask for a test case associated with the reported error; do not infer a particular cause or oracle from the edit alone.
- Reviewer intent: Ask the author to supply a test case for a patch presented as fixing a checking error through an SSA pointer-metadata change.
- Desired quality: Concrete test evidence accompanying the claimed checking-error repair without inventing its failure mechanism.
- Rationale: The implementation edit alone does not show which input exposed the reported checking error. A test case supplies reviewable evidence for the fix, but the available request does not identify the exact assertion, metadata failure mechanism, test harness, or required oracle.
- Scope: Localized C++ SSA transformations that change pointer metadata in a patch explicitly presented as fixing a checking error.
- Applies by paths: `gcc/tree-*.cc`, `gcc/testsuite/**/*`
- Applies by languages: `c`, `c++`
- Applies by ir: `SSA`, `TESTSUITE`
- Applies by keywords: `SSA_NAME_PTR_INFO`, `-fchecking`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Inspect the change description and implementation to confirm that the test request concerns a claimed checking error and a localized SSA pointer-metadata edit.
  - Search submitted test changes and explicitly referenced existing tests for a case identified with the reported checking error.
  - If the case is absent or only reported as added in a companion file, request and inspect that test content before considering the request satisfied; do not impose a specific before-and-after oracle without further evidence.
- Counterexamples:
  - Do not demand another test file when a submitted or explicitly identified existing case already covers the reported checking error.
  - A pointer-metadata refactor that is not presented as fixing a checking error is outside this case-specific lesson.
  - A supplied case is not inadequate under this lesson merely because it lacks an ownership-specific oracle; that failure mechanism is not established by the source.
- Taste dimensions: `test_evidence`, `scope_discipline`
- Source intents: `hgcc:61226:2a4c9b6e_480ed049`
- Related cards: `HG-EXP-41B75A7113AD1362`, `HG-EXP-656B0508161B74D3`

## `HG-EXP-B0323118B1278E2F` - Cover each claimed target-specific execution path

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `low-severity coverage suggestion`.
- Judgment: When architecture selection can change available vector modes or tuning and a fix is claimed for multiple targets, add or parameterize a regression invocation for each claimed target using established target-test naming and placement conventions.
- Reviewer intent: Ensure that every target for which changed behavior is claimed has a regression invocation that actually selects and exercises that target-specific path.
- Desired quality: Explicit, conventionally placed target coverage with an oracle tied to the changed behavior.
- Rationale: Success under one architecture selector does not establish behavior under another when modes or tuning decisions differ. The frozen source search found no exact API hit, so this remains a narrow historical target-coverage lesson rather than evidence that a particular current target lacks coverage.
- Scope: Target-specific C vectorizer regressions where architecture selection changes available modes or tuning and the patch claims behavior for more than one target.
- Applies by paths: `gcc/testsuite/gcc.target/*/*.c`, `gcc/testsuite/gcc.target/i386/pr110310.c`
- Applies by languages: `c`
- Applies by ir: `TARGET`, `TESTSUITE`
- Applies by keywords: `dg-options`, `-march`
- Applies by change_kinds: `test`
- Checks:
  - List every target for which the patch claims the changed behavior and map each one to a test invocation.
  - Inspect each invocation's dg-options and effective-target guards to confirm that it selects the intended architecture rather than inheriting another target's settings.
  - Run the target-specific cases and inspect their dump, assembly, or runtime oracle to confirm that each reaches and distinguishes the changed vectorization path.
  - Check that any new counterpart follows the existing directory and naming convention for that target.
- Counterexamples:
  - Do not duplicate a target-independent regression for every architecture when the same invocation already covers the claimed behavior across a target matrix.
  - Coverage for one target is sufficient when the patch makes no claim about another target and no target-specific mode or tuning path is involved.
- Taste dimensions: `test_oracle_quality`, `local_consistency`
- Source intents: `hgcc:62337:7a25d17b_d38627c2`
- Related cards: `HG-EXP-3063744945BE3435`, `HG-EXP-351918EAF2F20199`, `HG-EXP-4B4462800B77C093`, `HG-EXP-91F3D0E083D5FC12`, `HG-EXP-A0B643105EACD4BE`, `HG-EXP-B81BA5C6540A52FF`

## `HG-EXP-B124AC09908CC679` - Keep regression-test names aligned with current feature ownership

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory_after_ownership_is_proven`.
- Judgment: When a regression test moves to a generalized feature, update its filename to the current owning feature label if the old label has become false; preserve historical bug identifiers and names that still describe actual coverage.
- Reviewer intent: Make a repurposed regression test discoverable under the feature it now exercises without erasing meaningful historical identifiers.
- Desired quality: Consistent test naming that communicates current feature ownership and remains discoverable to maintainers.
- Rationale: A stale feature label makes relevant tests harder to find and perpetuates obsolete ownership. Authoritative evidence supports feature-oriented test naming generally, but the frozen-source search found no exact hit for the historical labels, so it does not establish that a particular rename is currently needed.
- Scope: C++ vectorization regression tests repurposed for a generalized feature while retaining a superseded feature label. Current verification supports the naming principle but not the continued presence of the historical filename.
- Applies by paths: `gcc/testsuite/g++.dg/vect/simd-meloopslp-jira-1010-1.cc`, `gcc/testsuite/g++.dg/vect/*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `TESTSUITE`
- Applies by keywords: `meloopslp`, `ibslp`
- Applies by change_kinds: `rename`, `test`
- Checks:
  - Compare the filename's feature label with the pass, options, dump scans, and behavior that form the test's oracle.
  - Search the tree and patch for every reference to the old basename and update harness or documentation references needed for discovery.
  - Inspect rename metadata to confirm the change is represented as a rename rather than an unrelated delete-and-add when content identity permits.
  - Run the focused testsuite target under the new basename and confirm that the harness discovers and executes it.
- Counterexamples:
  - Keep a historical bug identifier when it provides useful traceability and does not falsely claim feature ownership.
  - Do not rename a test merely because a broader feature exists when its oracle still exclusively exercises the older feature.
  - A filename-only rename that leaves harness references stale is not a successful naming cleanup.
- Taste dimensions: `ownership_clarity`, `local_consistency`, `test_oracle_quality`
- Source intents: `hgcc:60290:e9d7e700_56b31dea`
- Related cards: `HG-EXP-F6B68A3DB73D6582`

## `HG-EXP-B44BE5C4EDDDB143` - Preserve distinct pass-gating states when simplifying tests

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `nit_level_simplification_suggestion`.
- Judgment: Do not replace a parameter that leaves a pass enabled but unable to consider a case with an option that disables the pass unless the test is indifferent to that internal state; otherwise retain or separately cover both mechanisms.
- Reviewer intent: Simplify test controls only after confirming that the replacement preserves the internal pass state the test is intended to exercise.
- Desired quality: Minimal directives with separate coverage for enabled-but-exhausted and fully disabled pass behavior.
- Rationale: The two controls may yield the same final transformation while exercising different fallback paths, so substitution can erase interaction coverage. The reported disabled-pass companion was not independently available, and the frozen upstream search found no exact matching API.
- Scope: Ivreduce tests where an ivopts consideration limit and complete ivopts disablement produce similar visible results through distinct internal states.
- Applies by paths: `gcc/testsuite/gcc.dg/tree-ssa/ivreduce-10.c`, `gcc/testsuite/gcc.dg/tree-ssa/ivreduce*.c`
- Applies by languages: `c`, `gcc-option`
- Applies by ir: `LOOP`, `SSA`, `TESTSUITE`
- Applies by keywords: `--param`, `-fno-ivopts`, `iv-max-considered-uses`, `ivopts`, `ivreduce`
- Applies by change_kinds: `option`, `test`
- Checks:
  - Map each proposed control to the internal state it selects: enabled with a consideration limit, or disabled before analysis.
  - Run the test under both controls and inspect the ivopts dump to verify the claimed state distinction.
  - Retain the parameter-controlled case when range exhaustion is the intended scenario, and verify that a separate disabled-pass case exists before relying on it for coverage.
  - Confirm that the oracle observes the intended gating mechanism or pass interaction, not merely an identical final result.
- Counterexamples:
  - The test intentionally checks only final behavior and the two controls are proven equivalent for every relevant internal observation.
  - The parameter no longer selects a distinct enabled-but-exhausted state in the implementation; retaining it for that obsolete distinction would be misleading.
- Taste dimensions: `test_oracle_quality`
- Source intents: `hgcc:60158:f9c674a8_aec3f683`
- Related cards: `HG-EXP-507990C5285C4C37`, `HG-EXP-65E89BA6F290D687`, `HG-EXP-80F22803BFDC5DD6`

## `HG-EXP-B73BA1F6173069D8` - Count every independently expected dump event

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required oracle correction when the per-event emission behavior and expected transformations are demonstrated.`.
- Judgment: For a dump message emitted once per successful transformation, set the scan count to the number of independently expected successes rather than merely checking that the message appears.
- Reviewer intent: Make a dump-based regression test fail whenever any independently expected transformation is absent.
- Desired quality: A precise oracle whose occurrence count covers the complete expected transformation.
- Rationale: An undercounted oracle can pass after only a partial transformation, hiding under-optimization. Current verification did not locate the historical pass or test upstream, so the expected count must be derived from the reviewed input and current emission semantics rather than copied as a universal constant.
- Scope: Dump-based loop-group tiling tests whose input is intentionally constructed to complete multiple independent fusions and whose diagnostic is emitted per fusion.
- Applies by paths: `gcc/testsuite/gcc.dg/tree-ssa/loop-group-tile-4.c`, `gcc/testsuite/gcc.dg/tree-ssa/loop-group-tile-*.c`
- Applies by languages: `c`
- Applies by ir: `GIMPLE`, `LOOP`, `LTO`, `SSA`, `TESTSUITE`
- Applies by keywords: `scan-ltrans-tree-dump-times`
- Applies by change_kinds: `test`
- Checks:
  - Enumerate the input's independently eligible fusion groups and document which pass precondition each one satisfies.
  - Compile the test with its existing options and count the event-specific diagnostic in the selected LTRANS dump.
  - Compare the observed and intended event count with the scan directive; demonstrate that removing either expected transformation makes the test fail.
  - Confirm that the diagnostic is emitted per successful fusion rather than once per pass invocation or compilation unit.
- Counterexamples:
  - Two syntactic fusion candidates justify a count of one when only one satisfies the pass preconditions.
  - A diagnostic emitted once per pass invocation cannot be counted as though it were emitted once per transformed group.
- Taste dimensions: `test_oracle_quality`
- Source intents: `hgcc:59627:0cc177eb_e15b6125`
- Related cards: `HG-EXP-1C60585CE6ABD98F`, `HG-EXP-24D0BD6E326BA25E`, `HG-EXP-695A9F0E1B19E50D`, `HG-EXP-945F51B2A74CA0FA`

## `HG-EXP-B81BA5C6540A52FF` - Make every claimed epilogue width observable in tests

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `A concrete coverage recommendation with flexibility in trip counts, variable-length inputs, and file organization; do not claim the recommendation is satisfied until the relevant tests and oracles are visible.`.
- Judgment: When a vectorizer change claims multiple epilogue widths, the reviewed tests should collectively exercise and check each claimed width; no single test or particular loop-length strategy is required.
- Reviewer intent: Prevent a fixed-length vectorizer test from exercising only part of the epilogue-width behavior claimed by a multi-level change while allowing coverage to be distributed across focused cases.
- Desired quality: Visible regression inputs and oracles for every epilogue vector width the reviewed change claims to support under its test configuration.
- Rationale: A fixed trip count can select the main vector mode and only one epilogue mode, leaving other claimed levels unobserved. Companion tests can close the gap, but their coverage must be present and inspectable in the reviewed diff rather than inferred from a report or filenames.
- Scope: Target-specific C vectorizer regression changes for multi-level epilogue behavior when a fixed-count case visibly checks fewer widths than the feature claims.
- Applies by paths: `gcc/testsuite/gcc.target/*/*.c`
- Applies by languages: `c`, `gcc-option`
- Applies by ir: `LOOP`, `TARGET`, `TESTSUITE`
- Applies by keywords: `dg-options`, `scan-tree-dump`
- Applies by change_kinds: `test`
- Checks:
  - Derive the epilogue-width set from the current change and its target options; do not import a width ladder from the historical case.
  - For every claimed width, identify a test input that can reach it and an oracle that distinguishes the corresponding vectorization result.
  - If coverage is split among files, inspect every companion case in the reviewed diff and map the visible inputs and oracles to the claimed widths; do not accept filenames or an unsupplied inventory as proof.
  - When a fixed-count input misses a claimed width, verify that the patch adjusts the input, adds a controlled variable-length case, or supplies another focused test with an explicit oracle.
- Counterexamples:
  - The change claims only one epilogue width, so requiring a multi-level width set would exceed its stated behavior.
  - Visible focused tests already exercise and check every claimed width, so forcing one test to cover the entire set adds no coverage.
  - A nominal width is not supported or enabled by the tested target configuration, so this lesson does not require an observation for it.
- Taste dimensions: `boundary_coverage`, `test_oracle_quality`, `implementation_flexibility`
- Source intents: `hgcc:62337:621cb437_d628b39e`
- Related cards: `HG-EXP-4B4462800B77C093`, `HG-EXP-A0B643105EACD4BE`, `HG-EXP-B0323118B1278E2F`, `HG-EXP-EE8EF059211082AF`

## `HG-EXP-B88201BFC0519318` - Justify floating-point oracle precision

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Request a tolerance only after rounding risk and an appropriate bound are demonstrated; otherwise preserve the exact oracle.`.
- Judgment: Before replacing exact floating-point equality with a tolerance, determine whether the tested operations and values can round; use a justified absolute or relative tolerance only when inexact results are possible.
- Reviewer intent: Choose an equality oracle that tolerates permitted rounding without weakening a test whose expected result is guaranteed exact.
- Desired quality: Floating-point runtime tests should distinguish semantic regressions from permitted numerical variation using the strongest justified comparison.
- Rationale: Exact equality can be brittle for computations that accumulate rounding error, but an arbitrary epsilon can hide real defects. The evidenced exact-representability example does not itself justify weakening the oracle, and no current implementation match establishes a broader pass-specific rule.
- Scope: Runtime assertions in C++ reference-argument-promotion tests whose floating-point computation may differ through permitted rounding. The frozen upstream search produced no exact API hit, and the available evidence does not establish that the captured arithmetic is inexact or what tolerance would be appropriate.
- Applies by paths: `plugin/testsuite/g++.dg/hcc1/tree-ssa/*reference-argument-promotion*.C`, `plugin/testsuite/g++.dg/hcc1/tree-ssa/tree-reference-argument-promotion-3.C`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `dg-do`
- Applies by change_kinds: `test`
- Checks:
  - Enumerate the floating-point operations, types, target modes, and intermediate values and determine whether every relevant value is exactly representable.
  - If rounding is possible, derive an absolute or relative tolerance from the expected error scale rather than choosing an unexplained constant.
  - Exercise the comparison at values inside and outside the permitted error bound to confirm that it accepts numerical noise but rejects a semantic error.
  - If exact representation is guaranteed for all required targets, retain exact equality and document that premise in the test review.
- Counterexamples:
  - The expression \`10.0f + 1.0f\` uses exactly representable operands and result in the usual binary format and does not alone demonstrate a need for epsilon comparison.
  - An unexplained tolerance large enough to admit an incorrect transformed result weakens the regression oracle.
  - NaN, infinity, signed zero, or relative-error behavior may require a purpose-specific oracle rather than a generic epsilon check.
- Taste dimensions: `focused_patches`, `test_oracle_quality`
- Source intents: `hgcc:60155:c33a87ff_c6741633`
- Related cards: `HG-EXP-5B2C07E388685A99`, `HG-EXP-7CCF6015FB43D936`

## `HG-EXP-B8C1E0BBF619EBC5` - Do not overfit hoist recognition to two written inputs

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `coverage requirement for a claimed supported pattern; all transformation-legality checks remain blocking`.
- Judgment: When exactly one reduction-dependent array is written in the analyzed nest and the other input is proven invariant outside it, do not require both inputs to be written merely to discover a hoist destination; retain every independent legality check.
- Reviewer intent: Avoid rejecting a supported reduction merely because its invariant input is not written inside the analyzed loop nest.
- Desired quality: Complete recognition of legal single-written-input patterns without weakening dependency, alias, control-flow, or dominance checks.
- Rationale: Using two in-loop writes as a structural prerequisite creates a false negative: absence of a write to the other input can make that input more invariant, not less eligible. The lesson establishes a narrow missing pattern, not a general license to hoist single-write cases. No exact current-source implementation hit was found.
- Scope: Tensor-style reduction hoisting with exactly one in-nest written input and another input proven invariant outside the nest. The no-hit evidence limits transfer to this specific recognition shape.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-tensor-hoist.cc`, `gcc/testsuite/gcc.dg/tree-ssa/**`
- Applies by languages: `c`, `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `tensor_hoist`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Build a recognition matrix covering both inputs written, only the first written, only the second written, and neither written in the analyzed nest.
  - For each single-written case, independently prove the other input is invariant and that dependency, alias, control-flow, and dominance legality checks pass.
  - Add a positive dump test showing the supported single-written form reaches the intended outer hoist destination.
  - Add negative tests where the other input varies, aliases the written array, or violates control-flow legality and confirm the transformation does not fire.
  - Verify the chosen destination dominates all transformed uses and preserves loop-carried dependencies.
- Counterexamples:
  - Only one array is written, but the other input changes within the nest or aliases the written storage.
  - The single-written shape passes a structural matcher but fails an independent dependency, dominance, or control-flow legality condition.
- Taste dimensions: `explicit_invariants`, `complete_supported_pattern_coverage`, `conservative_legality`
- Source intents: `hgcc:59832:804f848d_3ec440e4`
- Related cards: `HG-EXP-91989EB19325DD54`

## `HG-EXP-BD1A9988F6221015` - Make negative-test blockers attributable

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Recommend isolated or explicitly cited existing coverage; do not require decomposition of intentional integration cases with independently verified guard coverage.`.
- Judgment: When a negative optimization case contains multiple conditions that can independently block a transformation, isolate the guard under review or cite another case that isolates it.
- Reviewer intent: Ensure that a negative result genuinely exercises the rejection guard named by the test, either through a focused case or through an existing test that already isolates the guard.
- Desired quality: A regression oracle should identify which independent eligibility condition prevents the transformation.
- Rationale: A combined no-transformation result can remain green after one guard regresses because another blocker still prevents the optimization. Focused coverage makes the protected decision boundary observable without requiring every integration case to be decomposed.
- Scope: Negative C++ reference-argument-promotion tests that combine alias escape with an additional call or another independently plausible rejection condition. The frozen upstream implementation search produced no exact API hit, so the blocker set must be derived from the implementation under review.
- Applies by paths: `plugin/testsuite/g++.dg/hcc1/tree-ssa/*reference-argument-promotion*.C`, `plugin/testsuite/g++.dg/hcc1/tree-ssa/tree-reference-argument-promotion-neg-9.C`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `dg-final`, `scan-tree-dump-not`
- Applies by change_kinds: `test`
- Checks:
  - Enumerate the rejection predicates that the test's lowered IR satisfies and identify every predicate capable of independently blocking the transformation.
  - Locate or construct a case where the target guard remains present while the other independent blockers are absent, then run its negative oracle.
  - If relying on an existing companion test, inspect its lowered IR and assertion rather than relying on its name or a review reply.
  - Where a pass dump independently reports the rejecting guard, verify that the test asserts or otherwise checks that diagnostic signal.
- Counterexamples:
  - An integration test intentionally covering combined effects need not be decomposed when focused tests already protect each independent guard.
  - A separate isolating case is unnecessary when a stable pass diagnostic makes the responsible guard independently observable.
  - Two source-level conditions are not multiple blockers if lowered-IR analysis proves only one can reject the transformation.
- Taste dimensions: `explicit_invariants`, `focused_patches`, `reuse_existing_abstractions`, `test_oracle_quality`
- Source intents: `hgcc:60155:4b0a004a_a833e6e6`
- Related cards: `HG-EXP-02FDFA346271FD86`, `HG-EXP-154990E6BC592825`, `HG-EXP-30FE5190FA4456AD`, `HG-EXP-409FEC1EC4849C93`, `HG-EXP-4AA804DBD554C29D`, `HG-EXP-61E1FCEE09FA6CBC`, `HG-EXP-71A62B5137CC7209`, `HG-EXP-CE5AC33777347511`

## `HG-EXP-BE5B77BC61D71763` - Resolve asymmetric statement updates by lifecycle

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `investigatory`.
- Judgment: When sibling statement-generation paths differ only in whether they call update_stmt, determine which operation owns operand registration before making them textually consistent; the valid resolution may be removing redundant updates or adding missing ones.
- Reviewer intent: Turn inconsistent update_stmt use into an API-lifecycle investigation instead of normalizing calls mechanically.
- Desired quality: Equivalent generation paths whose metadata maintenance follows one verified ownership rule.
- Rationale: The historical asymmetry was resolved by removing special-case updates, while current builder-and-inserter examples also omit an immediate refresh. Those examples do not prove that every condition-generation path has the same lifecycle, so inconsistency is a question trigger rather than proof of either fix.
- Scope: Sibling GIMPLE condition-generation paths with inconsistent explicit statement-refresh calls.
- Applies by paths: `gcc/tree-*.cc`, `gcc/tree-loop-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `update_stmt`
- Applies by change_kinds: `implementation`
- Checks:
  - Place the sibling paths side by side and classify each statement as newly built, newly inserted, replaced, or mutated in place.
  - Identify the exact API that registers or refreshes operands on every path.
  - Check whether the apparently exceptional path performs an additional mutation that justifies its update.
  - Run the SSA verifier and tests that force every sibling path before choosing removal or addition.
- Counterexamples:
  - One path mutates an existing statement while another only builds and inserts a new statement.
  - Different insertion modes or APIs give the sibling paths different maintenance contracts.
- Taste dimensions: `local_consistency`, `test_oracle_quality`
- Source intents: `hgcc:63074:d4d1675d_c998a716`

## `HG-EXP-BEEA14F49F41669D` - Test reduction-aware loop-header reconstruction

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Expected regression coverage; blocking when no existing test reaches the new correctness-sensitive behavior, although the historical request itself was advisory.`.
- Judgment: When loop-header reconstruction begins accepting reduction-carrying loops, add a focused regression that reaches the new PHI and CFG path and verifies an observable reduction result.
- Reviewer intent: Make behavior-expanding loop CFG work reviewable with a focused case that reaches the new reduction path and detects wrong results rather than merely successful compilation.
- Desired quality: Regression-tested loop tiling with a sensitive correctness oracle for reduction PHIs and reconstructed control flow.
- Rationale: Reduction PHIs and surrounding CFG edges must be rebuilt coherently, so successful compilation alone cannot exclude a silent miscompile. No exact implementation API was found in the frozen upstream snapshot; the authoritative material establishes suitable testsuite mechanisms but does not prove that this particular extension exists or is already covered.
- Scope: Changes that allow loop tiling to construct a new header for loops carrying reduction PHIs.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-tile.cc`, `gcc/testsuite/gcc.dg/tree-ssa/*.c`
- Applies by languages: `c++`, `c`
- Applies by ir: `CFG`, `LOOP`, `PHI`, `SSA`, `TESTSUITE`
- Applies by keywords: `create_new_loop_header_with_reductions`, `reduction`, `PHI`, `dg-do`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Create an input that was previously rejected or bypassed but now reaches reduction-aware header reconstruction.
  - Use a runtime result or a stable dump assertion that fails when the new path is not reached or reconstructs the reduction incorrectly.
  - Confirm that the test options enable the changed tiling path and that the test is sensitive to reverting the behavior change.
  - Inspect checking-build or dump output for the expected PHI arguments and CFG edges, then run the focused test and relevant testsuite subset.
- Counterexamples:
  - A helper-only rename with unchanged accepted inputs and behavior does not independently require a new behavioral case.
  - A new test is redundant when an existing focused test demonstrably reaches the same reduction path and its oracle distinguishes the relevant miscompile.
  - A non-reduction loop that never reaches the new branch is not adequate coverage merely because it exercises loop tiling.
- Taste dimensions: `focused_patches`, `test_oracle_quality`
- Source intents: `hgcc:62809:b177f676_72df26cd`
- Related cards: `HG-EXP-1C60585CE6ABD98F`, `HG-EXP-291C3CD475456283`, `HG-EXP-4277C36793756A41`, `HG-EXP-84B6368D345AD709`, `HG-EXP-F9AF624670F29909`

## `HG-EXP-BF639B09F80617D3` - Preserve a reproduced wide-store split as a focused target test

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory regression-coverage suggestion, not a blocker without the reproduced case.`.
- Judgment: When a patch addresses the reproduced Chengdu case in which a 256-bit vector store becomes two operations, consider adding a reduced target test that selects the architecture and exposes that distinction.
- Reviewer intent: Turn a concrete architecture-selected store-lowering failure into focused regression coverage.
- Desired quality: A reduced test that reaches the affected target configuration and detects recurrence of the observed store split.
- Rationale: The review thread ties the suggestion to one previously observed lowering case and asks for a reduction using the relevant architecture selector. The supplied diff does not show the resulting test, and the current-source no-hit record does not confirm that the selector or behavior remains current. The included testsuite references support target-specific placement, explicit options, and observable test directives, not a broader trigger for other x86 work.
- Scope: A reduced GCC x86 target test for the concrete Chengdu-selected 256-bit store-splitting failure when that same behavior is reproduced. It excludes other x86 lowering, option, and testsuite changes.
- Applies by paths: `gcc/testsuite/gcc.target/i386/*.c`
- Applies by languages: `c`, `gcc-option`
- Applies by ir: `TARGET`, `TESTSUITE`
- Applies by keywords: `-march=chengdu`, `dg-options`
- Applies by change_kinds: `test`
- Checks:
  - Confirm that the patch evidence or reproducer shows the same architecture-selected failure shape: one wide vector store is lowered as two operations.
  - Reduce the reproducer without losing the observed store-width distinction.
  - Before using the historical selector, verify that the compiler under review accepts it and that the test options select the affected configuration.
  - Run the candidate test with a reproducing compiler and with the patch, and confirm that its chosen oracle distinguishes recurrence without assuming a particular scan directive.
  - Inspect existing x86 target tests for equivalent coverage before requesting another case.
- Counterexamples:
  - An x86 change unrelated to the reproduced Chengdu store split does not trigger this lesson.
  - An existing test that selects the same configuration and already detects the same split can make another test redundant.
  - If the selector is no longer supported or the behavior cannot be reproduced, the historical observation alone does not establish a current regression test requirement.
- Taste dimensions: `explicit_invariants`, `focused_patches`, `test_oracle_quality`
- Source intents: `hgcc:63698:2115a12a_67ce3b42`
- Related cards: `HG-EXP-1CB648D50FB7ACA5`, `HG-EXP-275B4237D29B9DF0`, `HG-EXP-4B4462800B77C093`, `HG-EXP-6DC956A28FDD7806`, `HG-EXP-77553C9D634EFAB0`, `HG-EXP-AF03E27CC58760CB`, `HG-EXP-EE8EF059211082AF`, `HG-EXP-EFE808397F7FA399`

## `HG-EXP-C4AC2E2B056A678A` - Make Loop-Bound Types Match the Tested Trip-Count Semantics

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required`.
- Judgment: When a loop test uses an integer induction variable and intends an integral upper bound derived from a floating parameter, make the conversion to the integral domain explicit before forming the bound.
- Reviewer intent: Protect the semantic identity of a loop-analysis test by ensuring its source types expose the intended integer trip-count problem to the optimizer.
- Desired quality: Type-explicit test inputs whose computed trip count and analysis IR represent the intended integer-bound scenario.
- Rationale: Mixed floating and integer arithmetic can change the iteration count for nonintegral values and produce different loop-analysis IR, causing the test to exercise conversion behavior instead of the intended integer-bound case. Current-source verification found no exact upstream API hit, so it does not establish equivalent current upstream behavior.
- Scope: C loop-parallelization tests with an integer induction variable and a floating operand where an integral bound is part of the claimed scenario. The no-exact-hit current-source record limits transfer to analogous test shapes rather than proving a current upstream rule.
- Applies by paths: `plugin/testsuite/gcc.dg/hcc1/alp/auto-loop-parallelize-16.c`, `plugin/testsuite/gcc.dg/hcc1/alp/auto-loop-parallelize-*.c`
- Applies by languages: `c`
- Applies by ir: `GIMPLE`, `LOOP`, `TESTSUITE`
- Applies by keywords: `float`
- Applies by change_kinds: `test`
- Checks:
  - Apply the C usual arithmetic conversions to the loop-bound expression and verify that the subtraction and comparison have the intended integral type.
  - Compile the test with its exact DejaGNU options and inspect the relevant pre-transformation GIMPLE or loop dump to confirm the bound presented to trip-count analysis.
  - If the floating parameter can be nonintegral, compare the loop's iteration count for a representative fractional value before and after the proposed conversion, then run the individual test oracle.
- Counterexamples:
  - Do not force an integral bound when floating-bound comparison or conversion behavior is the factor the test intentionally covers.
  - A mixed-precision test should retain the conversions needed to exercise that behavior and document them in its oracle.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:60141:3aca27ad_46102848`
- Related cards: `HG-EXP-19E3AB87509831F1`, `HG-EXP-5E7028C1FAD9A509`, `HG-EXP-AC32F6D02A62236F`, `HG-EXP-F809905E23201C20`

## `HG-EXP-CE5AC33777347511` - Test claimed scalar-conversion boundaries directly

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Request representative boundary cases when conversion support is claimed; limit the request to conversion classes evidenced by the implementation.`.
- Judgment: When an optimization is intended to preserve value flow through scalar conversions, cover representative supported conversion classes with focused positive tests; same-type assignments do not establish that boundary.
- Reviewer intent: Make supported conversion handling visible through representative positive cases instead of inferring it from same-type assignments.
- Desired quality: Regression coverage should expose the pass's evidenced scalar-conversion boundary without implying support for unrelated conversion classes.
- Rationale: Conversion nodes and changes in range or precision can affect recognition and semantics. Focused cases detect both missed matching and incorrect value preservation while avoiding unsupported generalization.
- Scope: C++ reference-argument-promotion tests for ordinary scalar conversions explicitly supported by the implementation under review. The reported companion cases were not present in the captured evidence, and the frozen upstream search produced no exact API hit.
- Applies by paths: `plugin/testsuite/g++.dg/hcc1/tree-ssa/*reference-argument-promotion*.C`, `plugin/testsuite/g++.dg/hcc1/tree-ssa/tree-reference-argument-promotion-neg-2.C`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `dg-final`, `scan-tree-dump`
- Applies by change_kinds: `test`
- Checks:
  - Inspect the implementation under review and lowered GIMPLE to identify the specific scalar conversion classes it claims to accept.
  - Run focused char-to-int and int-to-double cases when those classes are claimed supported, and verify with a positive pass-dump oracle that the transformation occurs.
  - Check the transformed program's value semantics in addition to pattern presence, especially where precision or range changes.
  - Keep unsupported narrowing, pointer, reinterpretation, and user-defined conversions outside the positive claim or cover them with separately justified negative cases.
- Counterexamples:
  - Same-type assignments cannot substitute for a conversion-boundary test.
  - Evidence for ordinary char-to-int or int-to-double conversion does not establish arbitrary narrowing, pointer conversion, reinterpretation, or user-defined conversion support.
  - A conversion not accepted by the implementation should not be forced into a positive test merely for symmetry.
- Taste dimensions: `focused_patches`, `test_oracle_quality`
- Source intents: `hgcc:60155:a1751d95_2c8b139f`
- Related cards: `HG-EXP-02FDFA346271FD86`, `HG-EXP-30FE5190FA4456AD`, `HG-EXP-4AA804DBD554C29D`, `HG-EXP-61E1FCEE09FA6CBC`, `HG-EXP-96CA37401F91C3C8`, `HG-EXP-BD1A9988F6221015`

## `HG-EXP-D4B9C20F5593D7A8` - Prefer warning-clean regression fixtures over blanket suppression

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory recommendation; require neither removal nor source cleanup when suppression is part of the oracle or when a narrowly justified exception preserves the only viable trigger.`.
- Judgment: Treat blanket -w in a C regression fixture as a smell when it only hides repairable declaration, signature, control-flow, or return-value warnings; remove it and repair the scaffolding without changing the tested trigger, while retaining narrowly justified diagnostic controls when warning behavior or malformed input is itself under test.
- Reviewer intent: Keep unexpected diagnostics visible by correcting incidental fixture defects instead of suppressing every warning, without weakening the regression trigger or oracle.
- Desired quality: Small regression fixtures that compile cleanly, preserve their intended optimization or runtime oracle, and remain sensitive to unrelated diagnostic regressions.
- Rationale: Blanket suppression can hide unrelated fixture defects and future diagnostic regressions. Warning-clean source is preferable only when the cleanup preserves the minimized trigger and original oracle; the evidence supports that conditional judgment rather than an unconditional ban on suppression.
- Scope: Small C compile-regression fixtures in compiler and plugin testsuites where -w masks only incidental scaffolding warnings; tests whose subject is diagnostics, malformed input, or suppression behavior are excluded.
- Applies by paths: `gcc/testsuite/**/*.c`, `gcc/testsuite/gcc.dg/tree-ssa/jira-1161.c`, `plugin/testsuite/**/*.c`, `plugin/testsuite/gcc.dg/hcc1/eunswitch-loop-jira-1148.c`
- Applies by languages: `c`, `gcc-option`
- Applies by ir: `DIAGNOSTICS`, `TESTSUITE`
- Applies by keywords: `-w`, `dg-error`, `dg-options`, `dg-warning`
- Applies by change_kinds: `option`, `test`
- Checks:
  - Inspect added or modified dg-options directives for -w and determine which diagnostics, if any, require it.
  - Remove -w temporarily while preserving effective optimization and target options, compile the focused fixture, and capture every diagnostic.
  - Classify each diagnostic as part of the intended oracle or as an incidental declaration, signature, control-flow, type, or return-value defect.
  - Repair incidental defects minimally, then rerun the original dump, runtime, scan, or optimization oracle and confirm that candidate behavior remains unchanged.
  - Verify that warning suppression is not itself the behavior under test.
  - When a diagnostic is intentional, use dg-warning, dg-error, or the narrowest justified warning option and verify that an unrelated warning would remain visible.
- Counterexamples:
  - A diagnostic testcase intentionally contains malformed input and asserts the resulting warning or error.
  - A documented, narrowly targeted warning control may be necessary for stable cross-configuration behavior when it does not conceal unrelated diagnostics.
  - If every warning-clean rewrite removes or materially changes the minimized failure trigger, a narrowly justified suppression can be preferable to expanding or weakening the testcase.
- Taste dimensions: `diagnostic_precision`, `focused_patches`, `test_oracle_quality`
- Source intents: `hgcc:59889:34d6dc79_55225662`, `hgcc:60741:532201b0_7aa4e553`
- Related cards: `HG-EXP-F51874AD72DD0B40`

## `HG-EXP-E08F3F92E6C6CAE3` - Keep nested-loop assertions within a one-level policy

- Lifecycle: `active`; kind: `invariant`; generality: `subsystem`; enforcement: `Direct deletion recommendation conditioned on the stated pass policy; acknowledgment alone does not verify the revised code.`.
- Judgment: If a pass can parallelize only one member of a loop nest and selects the outer loop first, a test for that nest must not also require inner-loop parallelization.
- Reviewer intent: Keep the dump oracle consistent with the stated one-level, outer-first behavior for a nested loop.
- Desired quality: Feasible assertions that reflect the established nesting capability and selection order of the pass.
- Rationale: Under the stated one-level, outer-first policy, assertions for both members of the same nest describe an incompatible expected result. No exact current-source record verifies that pass policy, so the invariant applies only when the policy is established in the review context.
- Scope: Auto-loop-parallelization dump tests for genuinely nested loops under an established one-level, outer-first policy.
- Applies by paths: `plugin/testsuite/gcc.dg/hcc1/alp/auto-loop-parallelize-*.c`, `plugin/testsuite/gcc.dg/hcc1/alp/auto-loop-parallelize-43.c`
- Applies by languages: `c`
- Applies by ir: `LOOP`, `TESTSUITE`
- Applies by keywords: `dg-final`, `scan-tree-dump-times`
- Applies by change_kinds: `test`
- Checks:
  - Determine whether the positive dump assertions refer to outer and inner members of the same loop nest rather than independent loops.
  - Establish from the relevant pass or configuration context that only one nesting level may be parallelized and that selection proceeds outer first.
  - When both preconditions hold, require an outer-loop assertion without an additional inner-loop assertion.
  - Inspect the submitted revision to verify that the incompatible assertion is actually absent before describing its removal as completed.
- Counterexamples:
  - The asserted loops are independent rather than members of the same nest.
  - The applicable configuration demonstrably supports nested parallelism or selects the inner loop instead of the outer loop.
- Taste dimensions: `deterministic_configuration`, `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:60141:2f3247be_68424bf7`
- Related cards: `HG-EXP-1D33E521BDE2B315`, `HG-EXP-28937444547CAB98`

## `HG-EXP-EC6F9263E2838900` - Reconcile upstream follow-up tests during a backport

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Required validation before acceptance; carrying the follow-up is conditional on demonstrated target-branch applicability.`.
- Judgment: When a later upstream change identifies a test correction associated with a backported change, determine target-branch applicability and either carry the correction or document why it is unnecessary.
- Reviewer intent: Keep imported behavior and regression coverage synchronized while excluding follow-up changes that do not apply to the target branch.
- Desired quality: A branch-appropriate and complete backport with reliable regression coverage and no unrelated test churn.
- Rationale: An applicable omitted correction can leave a stale or failing test or fail to exercise the imported behavior. The historical record does not identify the affected test or show the resolution, and the frozen upstream search found no exact match, so this card requires investigation rather than asserting that a correction is missing.
- Scope: GCC backports for which a later upstream change identifies an associated regression-test correction; applicability depends on target-branch behavior and test infrastructure.
- Applies by paths: `/COMMIT_MSG`, `gcc/testsuite/**`
- Applies by languages: `commit-message`, `c`, `c++`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `backport`, `upstream`
- Applies by change_kinds: `commit_message`, `test`
- Checks:
  - Inspect the cited upstream follow-up, identify each changed test hunk and its dependency on the imported behavior, and separate corrections from unrelated cleanup.
  - Compare the target branch's implementation, test file, directives, options, and effective-target requirements to determine whether the correction applies or is already present.
  - For an applicable correction, port the minimal test change and run the focused DejaGnu test; otherwise record a concrete non-applicability reason tied to target-branch behavior or infrastructure.
- Counterexamples:
  - The follow-up test covers a feature or target capability absent from the destination branch, so copying it would create an invalid or permanently unsupported test.
  - The target branch already contains an equivalent correction, or the upstream follow-up bundles unrelated test cleanup that is not required by the backported behavior.
- Taste dimensions: `complete_migrations`, `focused_patches`, `test_oracle_quality`
- Source intents: `hgcc:63153:9206006e_82e49ffc`
- Related cards: `HG-EXP-3063744945BE3435`

## `HG-EXP-EE8EF059211082AF` - Test newly enabled vector-width combinations directly

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Strong follow-up testing expectation for advertised support, with the exact matrix derived from the implementation rather than assumed from historical discussion.`.
- Judgment: When target code newly accepts 512-bit vector-library combinations, add tests that directly select the new width and distinguish the expected function, precision, lane count, and call count rather than relying on updated narrower-width cases.
- Reviewer intent: Require regression coverage that enters each materially new support branch and verifies the emitted vector-library call.
- Desired quality: Feature-complete target tests whose options and oracles prove new function, precision, and lane-count support.
- Rationale: Narrower-width tests can pass while width gating, symbol construction, or the new function mapping remains broken. GCC's testsuite guidance supports target-specific options and explicit scan oracles, but frozen source verification found no exact implementation or test hit and the historical discussion did not define a complete matrix, so the required coverage should follow the actual acceptance diff.
- Scope: Target tests for newly accepted 512-bit vector-library mappings, limited to function, precision, and lane-count distinctions introduced by the patch.
- Applies by paths: `gcc/testsuite/gcc.target/i386/*.c`, `gcc/testsuite/gcc.target/i386/hvml-sinh-4.c`
- Applies by languages: `c`
- Applies by ir: `TARGET`, `TESTSUITE`
- Applies by keywords: `AVX512`, `hvml`, `dg-options`
- Applies by change_kinds: `test`
- Checks:
  - Enumerate every newly accepted function, precision, and lane-count tuple from the implementation diff.
  - Map each materially distinct tuple or justified equivalence class to a target test whose dg-options select the new width.
  - Inspect each oracle to confirm that it distinguishes the exact library symbol and expected call count rather than merely finding an unrelated vector operation.
  - Run the affected DejaGnu target-test selection and confirm both the new positive cases and relevant unsupported boundaries.
- Counterexamples:
  - Do not duplicate narrower-width cases whose behavior is unchanged and unrelated to the new 512-bit gate.
  - Equivalent combinations may share a parameterized test when its options and oracle still distinguish every newly exercised mapping; one source file per tuple is not required.
- Taste dimensions: `explicit_invariants`, `focused_patches`, `test_oracle_quality`
- Source intents: `hgcc:62027:d4c28414_713f705a`
- Related cards: `HG-EXP-3063744945BE3435`, `HG-EXP-A0B643105EACD4BE`, `HG-EXP-B81BA5C6540A52FF`, `HG-EXP-BF639B09F80617D3`

## `HG-EXP-EF6B2F86D41BEB3D` - Test both sides of an IPA eligibility boundary

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `recommended — request the paired cases when the patch changes this positional eligibility boundary and existing coverage does not isolate it.`.
- Judgment: When an IPA transformation requires a relevant memory access before an inner conditional, pin the boundary with a positive case where the access occurs earlier but outside the outer predicate and a negative case where it occurs only inside the inner branch.
- Reviewer intent: Make the positional prerequisite for an IPA transformation observable so tests detect both overly restrictive and overly permissive eligibility decisions.
- Desired quality: Focused regression coverage that pins the exact prior-access boundary without confounding other eligibility conditions.
- Rationale: Testing only one placement cannot distinguish an implementation that incorrectly requires access in the outer predicate from one that transforms even when the required earlier access never occurred. A controlled pair exposes both errors.
- Scope: Plugin C++ tests for IPA if-combine eligibility when the changed decision specifically depends on whether a relevant memory access precedes an inner conditional.
- Applies by paths: `plugin/testsuite/g++.dg/hcc1/ipa/ipa-if-combine-*.C`, `plugin/testsuite/g++.dg/hcc1/ipa/ipa-if-combine-7.C`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `dg-do`, `dg-final`
- Applies by change_kinds: `test`
- Checks:
  - Derive the relevant access and its required ordering from the changed eligibility logic before constructing test cases.
  - Create a positive and negative case that differ only in placement of the same relevant access while holding other data flow and control conditions constant.
  - Run the targeted tests and inspect their pass-dump or harness oracle: the positive case must show the transformation and the negative case must show its absence.
  - Invert each expected dump result temporarily and confirm the corresponding test fails, then restore the intended expectation.
  - Search the affected test family for an existing pair that already isolates both placements before adding redundant coverage.
- Counterexamples:
  - The two cases change aliasing, volatility, side effects, or another eligibility condition as well as access placement, so their results cannot isolate the boundary.
  - The transformation's prerequisite is unrelated to whether the access precedes the inner conditional.
  - Existing focused tests already distinguish both placements with effective positive and negative oracles.
- Taste dimensions: `focused_patches`, `test_oracle_quality`
- Source intents: `hgcc:61069:04920bc7_5dd56e8d`
- Related cards: `HG-EXP-224865EE44A1D3F1`, `HG-EXP-7CCF6015FB43D936`, `HG-EXP-A636C5206611577F`

## `HG-EXP-EFE808397F7FA399` - Request Visible Regression Evidence for a Struct-Reorganization Fix

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Soft but actionable request for this evidenced missing-test patch shape; it is not a mandate for every optimizer fix, and test presence remains unverified in the supplied inventory.`.
- Judgment: For a behavior-changing struct-reorganization fix whose patch inventory contains no test artifact, request a focused regression case that reproduces the failure and distinguishes the repaired behavior; do not treat a reply claiming a test was added as verification of its presence.
- Reviewer intent: Obtain visible regression coverage for a behavior-changing struct-reorganization fix whose supplied patch inventory does not show a test.
- Desired quality: Reviewable regression evidence with a trigger and oracle that distinguish the repaired behavior.
- Rationale: The historical reply reports adding a test, but the supplied patch inventory shows only the commit message and implementation file, so the addition is not independently demonstrated. General test guidance supports checking the trigger and oracle, but it does not establish a concrete harness, language, or path for this project. The frozen no-exact-hit search covered upstream GCC and neither confirms nor denies the project-specific implementation or test.
- Scope: Patch sets that change executable behavior in a struct-reorganization implementation while the visible file inventory contains no test. This singleton does not establish a subsystem-wide rule or a particular project harness.
- Applies by paths: `/PATCHSET_LEVEL`, `plugin/hcc1/ipa-struct-reorg.cc`, `plugin/hcc1/*struct*reorg*.cc`
- Applies by languages: `c++`, `none`
- Applies by ir: `IPA`
- Applies by keywords: `struct-reorg`
- Applies by change_kinds: `implementation`, `test`
- Checks:
  - Inspect the reviewed patch-set inventory for an actual test artifact alongside the behavior-changing implementation; do not infer its presence from thread resolution or an author reply.
  - From the bug description and changed implementation, identify the smallest known trigger and an observable result that would distinguish the faulty and repaired behavior.
  - If a later revision supplies a test, inspect that file and verify that its configuration reaches the changed optimization and that its oracle is discriminating and stable.
  - Use only harness, language, path, and directive conventions demonstrated by the repository evidence available for the new diff.
- Counterexamples:
  - The change affects only comments or metadata and claims no repaired executable behavior.
  - A fix in a different optimizer shares only a generic bug-fix label; this singleton does not establish the same enforcement boundary.
  - Generic testsuite guidance without repository evidence does not justify prescribing a concrete private-project test path, language, or directive.
- Taste dimensions: `test_oracle_quality`
- Source intents: `hgcc:59507:e25c033c_2ba62274`
- Related cards: `HG-EXP-1D33E521BDE2B315`, `HG-EXP-275B4237D29B9DF0`, `HG-EXP-3063744945BE3435`, `HG-EXP-4277C36793756A41`, `HG-EXP-42B4024A56B002FF`, `HG-EXP-507595F930D3C9BB`, `HG-EXP-69D9DC5A404CBB9B`, `HG-EXP-77553C9D634EFAB0`, `HG-EXP-AF03E27CC58760CB`, `HG-EXP-BF639B09F80617D3`, `HG-EXP-D04F9425C620335C`, `HG-EXP-E01DD7A43767E587`, `HG-EXP-F9AF624670F29909`

## `HG-EXP-F51874AD72DD0B40` - Tie testsuite gates to the behavior under test

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Substantive test-validity concern: require a causal justification for the proxy or a revised gate before accepting this patch shape.`.
- Judgment: When a compiler test is enabled or skipped through vendor identity, compiler identity, or acceptance of a target option, require evidence that this condition represents the behavior's actual prerequisite rather than an incidental proxy.
- Reviewer intent: Challenge identity or option proxies and identify the actual configuration or capability required by the test oracle.
- Desired quality: Portable test selection whose gate is causally connected to the behavior being asserted.
- Rationale: Option acceptance and compiler branding do not by themselves establish the optimizer state needed by a test oracle, and their correlation can change as option support or pipeline configuration changes. The supplied thread supports investigating the underlying prerequisite, but the captured commit message does not show the final test guard and the no-exact-hit record establishes nothing about current usage.
- Scope: A GCC-family testsuite patch, or its commit-message rationale, that uses compiler or vendor identity or target-option acceptance to stand in for an optimization capability or configuration required by the test.
- Applies by paths: `/COMMIT_MSG`, `**/testsuite/**/*`
- Applies by languages: `c`, `c++`, `commit-message`, `text`
- Applies by ir: `TARGET`, `TESTSUITE`
- Applies by keywords: `dg-require-effective-target`, `dg-options`, `-march`
- Applies by change_kinds: `commit_message`, `option`, `test`
- Checks:
  - Read the changed guard and test oracle, then identify the precise capability, pass configuration, or target behavior required for the expected result.
  - Determine whether the proposed condition directly establishes that prerequisite or merely identifies a compiler, vendor, version, or accepted option.
  - If equivalence is not demonstrated, request focused evidence with the proxy bypassed and the suspected prerequisite varied, or request a guard that tests the prerequisite directly.
- Counterexamples:
  - An architecture option is an appropriate prerequisite when the oracle directly depends on an instruction set, ABI, or behavior selected by that option.
  - A predicate that directly probes the runtime, instruction-set, or compiler capability needed by the oracle is not an incidental identity proxy.
  - A test whose purpose is specifically to validate vendor-identity or option-recognition behavior may legitimately include that identity or option in its premise.
- Taste dimensions: `deterministic_configuration`, `test_oracle_quality`
- Source intents: `hgcc-plugin:63193:96f22256_49dbaf90`
- Related cards: `HG-EXP-3063744945BE3435`, `HG-EXP-327B6029C34CDD7C`, `HG-EXP-3B53F04873757F89`, `HG-EXP-5B2C07E388685A99`, `HG-EXP-700E6C41D68BF1D2`, `HG-EXP-A8B7AD7FE2BFA153`, `HG-EXP-D4B9C20F5593D7A8`, `HG-EXP-E404C46BA97BC0D5`, `HG-EXP-F9AF624670F29909`

## `HG-EXP-F6D0BF5D67D075E6` - Stage an unqualified optimization behind a documented option

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Acceptance-level for this rollout shape while the controlling configuration, default policy, or companion work is missing; the source records an acknowledgement of follow-up work but does not independently demonstrate it.`.
- Judgment: For a newly introduced optimization whose test-case and stress qualification are still incomplete, provide an explicit control, keep it disabled by default, document that control, and make companion test or configuration work discoverable in the same review topic.
- Reviewer intent: Keep a new optimization controllable and disabled by default while its test-case and stress qualification remain incomplete, with its option description and companion test work visible to reviewers.
- Desired quality: A staged, documented, and reviewable rollout whose default reflects the feature's demonstrated qualification.
- Rationale: Without a visible option or configuration change and linked test work, reviewers cannot determine how the new behavior is selected or assess the claimed rollout work. Keeping the feature disabled while its stated qualification is unfinished limits premature exposure, while topic linkage permits companion work to live in another repository. Frozen upstream verification found no exact signal for this feature, so it does not establish the reported final default or companion changes.
- Scope: New optimization introductions for which review identifies incomplete test-case or stress qualification and missing or external option-description and companion-test work.
- Applies by paths: `/PATCHSET_LEVEL`, `plugin/**/*.cc`, `plugin/**/CMakeLists.txt`, `**/*.xml`, `**/testsuite/**`
- Applies by languages: `c`, `c++`, `cmake`, `gcc-option`, `text`
- Applies by ir: `GIMPLE`, `LOOP`, `CONFIGURE`, `TESTSUITE`
- Applies by keywords: `dg-options`
- Applies by change_kinds: `implementation`, `build`, `option`, `documentation`, `test`
- Checks:
  - At patch-set level, identify the option controlling the newly added optimization and verify its default from the supplied implementation or configuration.
  - When the review states that test-case or stress qualification is unfinished, verify that the option remains disabled by default.
  - Confirm that the applicable configuration or documentation describes the option.
  - When test or configuration work is maintained elsewhere, confirm that the companion change is visibly linked under the same review topic.
- Counterexamples:
  - A feature whose qualification and default policy are already supported by evidence is not required by this lesson to remain disabled merely because it is new to one patch.
  - A visibly linked companion change in another repository can satisfy the reviewability concern without physical co-location.
  - A behavior-neutral internal refactor that adds no optimization or selectable behavior does not require a new option rollout.
- Taste dimensions: `complete_migrations`, `deterministic_configuration`
- Source intents: `hgcc:59381:2bb42758_20fcc0d1`
- Related cards: `HG-EXP-3063744945BE3435`, `HG-EXP-AF03E27CC58760CB`

## `HG-EXP-F809905E23201C20` - Keep Declared Float Tests at the Intended Precision

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required`.
- Judgment: In a test intended to isolate float arithmetic, verify the effective type of every operand and intermediate. Use appropriately typed literals or explicit conversions where necessary to avoid an unintended double intermediate followed by narrowing.
- Reviewer intent: Ensure that a numerical test advertised as covering float arithmetic actually presents float-precision operations to the optimizer.
- Desired quality: Type-faithful numerical tests whose expression precision, rounding behavior, and generated IR match the declared data-type factor.
- Rationale: An unsuffixed floating literal can promote an expression to double, changing rounding and the generated operation sequence before conversion back to float. The available current-source evidence is only a no-exact-hit limitation and does not establish the project-specific transformation upstream.
- Scope: C loop-reduction tests claiming float arithmetic while combining integer operands with an unsuffixed floating literal. No exact current upstream API or implementation behavior was verified.
- Applies by paths: `plugin/testsuite/gcc.dg/hcc1/alp/auto-loop-parallelize-2.c`, `plugin/testsuite/gcc.dg/hcc1/alp/auto-loop-parallelize-*.c`
- Applies by languages: `c`
- Applies by ir: `GIMPLE`, `LOOP`, `TESTSUITE`
- Applies by keywords: `float`
- Applies by change_kinds: `test`
- Checks:
  - Determine the effective C type at every operator in the reduction expression using the usual arithmetic conversions.
  - Compile with the test's exact options and inspect the front-end or GIMPLE dump for unintended double operations or float-to-double-to-float conversion sequences.
  - After correcting operand types, run the individual dump and runtime oracles and use a rounding-sensitive input only when it remains within the intended test factor.
- Counterexamples:
  - Preserve wider intermediates when mixed-precision evaluation or narrowing behavior is the explicit subject of the test.
  - A test declared to cover double arithmetic should not be rewritten to float merely to make its operands uniform.
- Taste dimensions: `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc:60141:9832c711_9f96f2ca`
- Related cards: `HG-EXP-5E7028C1FAD9A509`, `HG-EXP-C4AC2E2B056A678A`

## `HG-EXP-F9AF624670F29909` - Ask whether compiler-failure fixes have a compact reproducer

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory and feasibility-conditioned; the evidence supports asking and verifying, not a mandatory testcase rule or a presumption that a resolved discussion accepted the author's explanation.`.
- Judgment: For fixes described as source-triggered compiler failures, ask whether the trigger can be reduced to a compact reproducer or focused regression case. If none is present, ask for the attempted reproduction or reduction boundary and inspect any cited equivalent coverage; do not infer sufficiency from thread closure alone.
- Reviewer intent: Make source-triggered compiler failures concrete by asking for a compact reproducer or focused regression case when feasible, while distinguishing author reports and thread closure from verified artifacts and explicit reviewer judgment.
- Desired quality: A compiler-failure fix with inspectable failure evidence when feasible and an explicit evidence boundary otherwise, without overstating what the review thread proves.
- Rationale: Compact failure evidence makes the triggering configuration and failure oracle inspectable. A resolved thread or an author assertion does not by itself show that a reviewer accepted an explanation or that a testcase exists in the reviewed revision. The supplied no-exact-hit records are limitations only and do not establish whether equivalent current tests exist.
- Scope: Commit-message and regression-test diffs for fixes described as source-triggered compiler crashes or configuration-dependent failures, where a reviewer can inspect whether a compact trigger or equivalent focused coverage is provided.
- Applies by paths: `/COMMIT_MSG`, `gcc/testsuite/**/*.c`, `gcc/testsuite/**/*.C`, `gcc/testsuite/**/*.cc`
- Applies by languages: `c`, `c++`, `commit-message`
- Applies by ir: `LOOP`, `LTO`, `RTL`, `SSA`, `TESTSUITE`
- Applies by keywords: `ICE`, `-flto`, `-fchecking`, `dg-options`
- Applies by change_kinds: `commit_message`, `test`
- Checks:
  - Inspect the current commit message and changed tests for a compact source input, the exact triggering configuration or options, and an observable failure.
  - When a compact case is supplied and build access permits, run it with the relevant baseline and patched compilers and verify that its direct oracle distinguishes the reported failure from the repaired behavior.
  - When no case is supplied, ask whether the original failure was reproduced, what reduction was attempted, and what prevented a stable compact trigger.
  - Open any cited existing testcase and compare its trigger, configuration, and oracle before treating it as equivalent coverage.
  - Inspect the current revision for any testcase reported as added; neither an author reply nor a resolved-thread marker proves that the artifact is present.
- Counterexamples:
  - Do not request a duplicate example when an existing focused test already exercises the same trigger, configuration, and direct failure oracle.
  - When the original report cannot be reproduced with the available configuration, demanding an invented testcase would defeat the evidence goal; review the stated reproduction boundary and any claimed closest coverage instead.
  - Do not apply this question to a change that is unrelated to a reported source-triggered compiler failure.
- Taste dimensions: `reproducibility`, `review_proportionality`, `evidence_integrity`
- Source intents: `hgcc:60537:c3e14da7_84dd8c62`, `hgcc:60585:7e0f3e13_7fbc6363`, `hgcc:64863:07cb58bd_790a1702`
- Related cards: `HG-EXP-1D33E521BDE2B315`, `HG-EXP-291C3CD475456283`, `HG-EXP-2FD0B76AC530BE0C`, `HG-EXP-3063744945BE3435`, `HG-EXP-327B6029C34CDD7C`, `HG-EXP-41B75A7113AD1362`, `HG-EXP-42B4024A56B002FF`, `HG-EXP-5B2C07E388685A99`, `HG-EXP-656B0508161B74D3`, `HG-EXP-69D9DC5A404CBB9B`, `HG-EXP-89752330E473EE83`, `HG-EXP-8C4766F978E4A8CD`, `HG-EXP-9DBF99552A9622E7`, `HG-EXP-AF03E27CC58760CB`, `HG-EXP-BEEA14F49F41669D`, `HG-EXP-EFE808397F7FA399`, `HG-EXP-F51874AD72DD0B40`

## `HG-EXP-FD01C063D9E26569` - Require each new optimization test to add a boundary

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Direct deletion request conditional on semantic equivalence; explicit differentiation is an acceptable resolution.`.
- Judgment: A newly added optimization test that duplicates an existing test's options, stimulus, transformation conditions, and oracle should be removed or differentiated unless it protects a distinct behavioral boundary.
- Reviewer intent: Avoid maintaining and executing a new test that duplicates an existing case without adding distinct regression-detection value.
- Desired quality: A focused optimization suite in which each case exercises a materially distinct stimulus, legality boundary, configuration, or oracle.
- Rationale: Semantically duplicate cases increase maintenance and execution cost without improving regression detection, and later edits can make equivalent cases drift. The frozen upstream lookup did not establish whether the historical files remain present or equivalent, so deletion requires a current side-by-side comparison.
- Scope: New IPA branch-hoist C tests that appear to reproduce an existing case's configuration, stimulus, transformation conditions, and dump assertions.
- Applies by paths: `gcc/testsuite/gcc.dg/ipa/ipa-branch-hoist-*.c`, `gcc/testsuite/gcc.dg/ipa/ipa-branch-hoist-28.c`
- Applies by languages: `c`
- Applies by ir: `IPA`
- Applies by keywords: `dg-final`, `dg-options`, `scan-tree-dump`
- Applies by change_kinds: `new_file`, `test`
- Checks:
  - Compare the new test with neighboring cases across dg-options, program inputs, control-flow stimulus, transformation preconditions, and final directives.
  - Write down the unique failure mode or boundary that only the new case detects; treat a filename or cosmetic source variation as insufficient.
  - Run both cases with the relevant pass dump and compare whether their oracles exercise distinguishable outcomes.
  - If no distinct boundary remains, remove the new case; otherwise minimize it so the differentiating condition is explicit.
  - Rerun the focused testsuite group after removal or differentiation and compare it with the baseline.
- Counterexamples:
  - Tests may share a code skeleton when one changes a controlling value and therefore exercises a distinct legality outcome.
  - Two similar tests are not redundant when their configurations reach opposite sides of a cost threshold or use meaningfully different oracles.
- Taste dimensions: `focused_patches`, `local_consistency`, `test_oracle_quality`
- Source intents: `hgcc:61650:dc777ac7_77a95176`
- Related cards: `HG-EXP-633AD5162F5F33B8`, `HG-EXP-80F22803BFDC5DD6`, `HG-EXP-9F766EB76EA226DE`
