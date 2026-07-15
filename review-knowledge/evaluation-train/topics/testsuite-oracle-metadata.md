# testsuite_oracle_metadata

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-C9C7298B254994CF` - Keep test descriptions synchronized with active oracles

- Lifecycle: `active`; kind: `invariant`; generality: `subsystem`; enforcement: `Definite cleanup required when test metadata claims an assertion that is no longer active.`.
- Judgment: When a test comment enumerates assertions, update or remove the corresponding description item whenever an oracle is added, changed, or removed so the prose and active directives agree.
- Reviewer intent: Prevent tests from claiming coverage that their active directives no longer provide.
- Desired quality: Tests whose descriptive comments accurately enumerate the assertions they execute.
- Rationale: Stale assertion descriptions create false confidence about optimization coverage and misdirect later diagnosis. The frozen current-source record contains only a no-exact-API result, so it cannot confirm whether the historical comments or directives remain present.
- Scope: Loop-optimization DejaGnu tests whose descriptive comments enumerate dump scans or other active test oracles.
- Applies by paths: `gcc/testsuite/gcc.dg/tree-ssa/*.c`, `gcc/testsuite/g++.dg/tree-ssa/*.C`, `gcc/testsuite/g++.dg/tree-ssa/ltile-1.C`, `gcc/testsuite/gcc.dg/tree-ssa/ltile-37.c`
- Applies by languages: `c`, `c++`
- Applies by ir: `LOOP`, `SSA`, `TESTSUITE`
- Applies by keywords: `dg-final`, `scan-tree-dump`
- Applies by change_kinds: `test`
- Checks:
  - Enumerate the test's active dg-final and other oracle directives before and after the patch.
  - Map each assertion described in the introductory comment to an active directive and flag descriptions with no corresponding oracle.
  - For each changed or removed scan-tree-dump directive, verify that its dump name and expected pattern are no longer claimed by the prose.
  - Run the targeted DejaGnu test and inspect the referenced dump to confirm what the remaining directives actually assert.
- Counterexamples:
  - If a description and its oracle are removed together, this consistency check is satisfied; whether losing that coverage is acceptable is a separate review question.
  - A descriptive item should remain when its corresponding assertion is still active, even if a neighboring oracle was removed.
- Taste dimensions: `test_oracle_quality`, `documentation_accuracy`
- Source intents: `hgcc:59339:0c037498_a9272d37`, `hgcc:59339:f49dd336_a51d0f92`
- Related cards: `HG-EXP-0B4717A1B2B7A577`, `HG-EXP-5991426E7EE85E54`, `HG-EXP-71A62B5137CC7209`
