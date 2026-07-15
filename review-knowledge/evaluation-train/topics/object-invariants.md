# object_invariants

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-2CD20A17DA43271C` - Initialize default-constructed transformation state explicitly

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Should-level defensive-initialization request; make it correctness-blocking only when the diff demonstrates a read before assignment or otherwise relies on an uninitialized default value.`.
- Judgment: When a transformation state holder remains default-constructible and its raw handles or scalar or enum members have no in-class defaults, initialize them during construction unless the diff establishes assignment before every read.
- Reviewer intent: Ask for construction-time initialization of state-holder members so that the initial-state contract is explicit when default construction is allowed.
- Desired quality: An explicit and reviewable initial-state contract for a default-constructed transformation holder.
- Rationale: An explicit construction-time state avoids making callers infer an unwritten setter-before-getter protocol. The supplied review does not demonstrate an actual read before assignment or show the final defaults, and its verification records do not establish a matching current construction protocol, so the lesson remains a defensive should-level request.
- Scope: Default-constructible C++ state holders in tree-SSA transformation code whose raw IR handles or scalar or enum members otherwise lack explicit initializers.
- Applies by paths: `gcc/tree-ssa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `tree_code`
- Applies by change_kinds: `implementation`
- Checks:
  - For each added or modified default-constructible state holder, enumerate raw IR handles, pointers, scalar members, and enum members and locate their constructor or in-class initializers.
  - Trace default construction to the first read of each otherwise-uninitialized member to determine whether the code instead proves assignment before use.
  - When initialization is added, verify that each chosen empty or sentinel value is valid under the holder's getters and consumers.
- Counterexamples:
  - A type whose required constructor arguments initialize every member already has an explicit initial-state contract.
  - Additional defaults are unnecessary when the diff makes a short, mechanically provable assignment-before-read protocol explicit for every member and no meaningful default state exists.
- Taste dimensions: `construction_clarity`, `explicit_initial_state`
- Source intents: `hgcc:59832:5dc40a38_7a1a9876`
- Related cards: `HG-EXP-2E028B2355BB44B0`
