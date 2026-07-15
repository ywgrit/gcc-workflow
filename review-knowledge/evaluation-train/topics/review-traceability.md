# review_traceability

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-4B4462800B77C093` - Resolve referenced test feedback before carrying it over

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Referenced evidence or clarification is required before unspecified edits can be enforced; apply located recommendations only where their preconditions match.`.
- Judgment: When a comment asks for the same changes as another test, locate the referenced findings and check their preconditions against the current fixture before enforcing them; the cross-reference alone does not establish fixture equivalence or a parity rule.
- Reviewer intent: Apply recommendations from a referenced test review to the current test when those recommendations can be located and shown relevant.
- Desired quality: Traceable review follow-up that carries over only identified, applicable recommendations.
- Rationale: The supplied record contains the current new target test and a bare cross-reference to recommendations on another test, followed by an acknowledgment. It contains neither the referenced review nor a companion diff, so the requested edits, their rationale, and the relationship between the fixtures remain unknown.
- Scope: C target-test review comments that delegate unspecified edits by reference to an unavailable test review.
- Applies by paths: `gcc/testsuite/gcc.target/*/*.c`, `gcc/testsuite/gcc.target/i386/pr110310.c`
- Applies by languages: `c`
- Applies by ir: `TARGET`, `TESTSUITE`
- Applies by keywords: `dg-options`, `-march`
- Applies by change_kinds: `test`
- Checks:
  - Locate the referenced test, review thread, and relevant revision, then enumerate the recommendations being carried over.
  - For each located recommendation, compare its factual preconditions with the current test and record whether and why it applies.
  - Inspect the resulting revision to verify each claimed edit rather than treating an acknowledgment as proof of its contents.
  - If the reference cannot be recovered, request a link or summary and avoid substituting an inferred fixture-parity contract.
- Counterexamples:
  - Do not copy a recommendation whose precondition is specific to the referenced target or oracle and is absent from the current test.
  - Similar filenames, target directories, or test shapes alone do not prove that two fixtures must match.
  - When the referenced findings and companion diff explicitly establish a shared contract, more specific consistency checks may be justified by that additional evidence.
- Taste dimensions: `review_traceability`, `evidence_boundedness`
- Source intents: `hgcc:62337:ef72cca4_8208b7fa`
- Related cards: `HG-EXP-A0B643105EACD4BE`, `HG-EXP-B0323118B1278E2F`, `HG-EXP-B81BA5C6540A52FF`, `HG-EXP-BF639B09F80617D3`

## `HG-EXP-BDD0EB39795D3050` - Surface an existing test plan in patch-level context

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Informational coordination aid, not a correctness finding or a requirement to create a plan.`.
- Judgment: For a many-file loop-tests addition that already has a test plan, has the plan reference been shared at patch level as review context?
- Reviewer intent: Make an existing design reference visible alongside a large planned test addition.
- Desired quality: Patch-level context that identifies the existing plan behind a many-file test collection without implying unobserved details.
- Rationale: The source shows an external plan reference posted beside a large C and Fortran testsuite addition. This supports the coordination value of surfacing an existing artifact, but the plan contents are absent and establish nothing about accessibility, durability, coverage, individual cases, options, or expected results.
- Scope: Patch-level coordination for many-file C and Fortran loop-optimization test additions when an external test plan already exists. It does not require link permanence, duplication of the plan, case-by-case mapping, or any code-level test rule.
- Applies by paths: `/PATCHSET_LEVEL`, `testsuite/gcc.dg/**/*.c`, `testsuite/gfortran.dg/**/*.f90`
- Applies by languages: `none`
- Applies by ir: `LOOP`, `TESTSUITE`
- Applies by keywords: `PATCHSET_LEVEL`
- Applies by change_kinds: `test`
- Checks:
  - Read the patch description and changed-file set to determine whether the change is a many-file loop-test collection for which an existing plan is identified.
  - When an existing plan is identified, check that its reference appears in patch-level context and pertains to the test change.
  - Treat the reference only as context; do not infer individual cases, options, expected results, or coverage that are not present in the review evidence.
- Counterexamples:
  - A small self-contained test change with no existing plan does not require creating or linking one under this lesson.
  - A plan whose relevant substance is already present in patch-level context does not require a second external reference.
  - The existence of a link alone does not prove that any particular case or coverage objective is satisfied.
- Taste dimensions: `review_traceability`
- Source intents: `hgcc-plugin:64412:972a1b14_616f0edd`
