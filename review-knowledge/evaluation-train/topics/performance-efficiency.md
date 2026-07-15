# performance_efficiency

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-9DE07157C603CBC8` - Stop phase loops when their own work is exhausted

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `advisory performance improvement unless the extra entry has observable effects`.
- Judgment: For a loop implementing one phase of a larger operation, include the phase's remaining-work state in the guard when the body has no valid action after that state reaches zero.
- Reviewer intent: Avoid entering a phase loop after its phase-local work has reached zero, even when a broader operation bound has not yet been reached.
- Desired quality: A loop guard that represents both the enclosing operation boundary and the phase's remaining useful work.
- Rationale: An enclosing end pointer can remain unsatisfied after a phase-local counter reaches zero, permitting an extra iteration that evaluates branches but performs no useful work. The frozen-source search found no exact API hit, and the available authoritative material is generic performance guidance, so this remains a narrow performance lesson rather than a current-source claim.
- Scope: Prologue or setup loops in phased copy operations where a dedicated remaining-work counter can reach zero before the operation-wide destination bound.
- Applies by paths: `hrt/static/nontemporal-store.cc`, `hrt/static/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `prologue_size`, `dest`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the state immediately after the phase counter becomes zero while the enclosing destination bound is still false; determine whether the loop re-enters.
  - Enumerate every body branch at a zero phase counter and verify whether any branch can perform required work or side effects.
  - Run boundary cases with phase sizes zero, one unit, and an exact phase threshold, and count body entries.
  - Compare the guard with the variables decremented or advanced by the phase body and confirm that all termination dimensions are represented.
- Counterexamples:
  - Do not add a zero-counter guard when the same loop intentionally transitions to another required phase after the counter is exhausted.
  - A separate phase guard is redundant when the enclosing bound is mathematically equivalent to the remaining-work counter throughout the loop.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63087:dfd0f482_8aaa5f75`

## `HG-EXP-E3577AB02AF8E2B8` - Defer an ordered fallback probe until it is needed

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `advisory_nit`.
- Judgment: When selection returns immediately after a preferred probe succeeds, evaluate the fallback only on the preferred-failure path if the fallback has no required effects and cannot influence the preferred result.
- Reviewer intent: Avoid evaluating a fallback candidate when a preferred candidate has already determined the result.
- Desired quality: Ordered candidate selection that avoids irrelevant fallback analysis without changing selection semantics.
- Rationale: Precomputing an independent fallback performs work whose result is unused when the preferred probe succeeds. The supplied revision still shows eager evaluation, despite the suggested lazy sequence, and frozen upstream verification found no exact API match; therefore the opportunity and its safety must be established from the new diff rather than inferred from the historical acknowledgment.
- Scope: Preferred-then-fallback induction-variable probes in plugin loop implementations where the first successful result terminates selection.
- Applies by paths: `hcc1/*precunroll*.cc`, `hcc1/tree-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `simple_iv`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the candidate-selection order and determine whether the fallback result is read when the preferred probe succeeds.
  - Inspect the fallback probe for side effects, diagnostics, validation, shared-state updates, or output parameters whose evaluation is required independently of selection.
  - Verify that delaying the fallback preserves the selected result for preferred-success, fallback-success, and no-candidate paths.
- Counterexamples:
  - Both probe results contribute to ranking, validation, or comparison before selection.
  - The fallback performs required side effects or diagnostics even when the preferred candidate succeeds.
  - The probes share mutable state such that changing their evaluation order lacks a local equivalence argument.
- Taste dimensions: `avoid_needless_work`, `ordered_fallbacks`, `analysis_efficiency`
- Source intents: `hgcc-plugin:63219:6b651ba8_9bc5e714`
- Related cards: `HG-EXP-91606FC0AFEB14E9`, `HG-EXP-C6600435317136A5`, `HG-EXP-D3F2E5F5829DDC94`
