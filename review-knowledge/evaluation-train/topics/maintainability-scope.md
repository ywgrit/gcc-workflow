# maintainability_scope

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-A161863531E01D06` - Delay path-specific setup until it is needed

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `advisory_structure_change`.
- Judgment: For a derived local used only after validation and early exits, initialize it after those exits and near its first use when moving it preserves evaluation order and behavior.
- Reviewer intent: Keep setup aligned with the paths and lifetime that actually need it.
- Desired quality: Derived locals have narrow lifetimes and do not perform unused setup on paths that return before their value is needed.
- Rationale: Deferring path-specific setup makes the value's lifetime and purpose clearer while avoiding unnecessary work on failure paths. The move is justified only after ruling out earlier reads and observable initializer effects.
- Scope: Derived locals in IPA or CFG plugin routines when validation can return before a later traversal consumes the value. The reported historical edit is not visible in the captured follow-up, and frozen upstream verification found no exact API hit, so this does not establish current upstream placement practice.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-alias-walker.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `IPA`
- Applies by keywords: `bb_walk`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate paths from function entry to the first use and confirm that no validation, logging, cleanup, or early-return condition reads the value.
  - Inspect the initializer for side effects, assertions, exceptions, lazy state creation, or ordering dependencies before moving it.
  - Exercise both an early-return case and a successful traversal case, confirming unchanged results and diagnostics.
- Counterexamples:
  - An earlier validation condition or diagnostic needs the derived value.
  - The initializer deliberately establishes state that must exist before an early exit or has observable ordering requirements.
- Taste dimensions: `scope_locality`, `path_sensitive_setup`
- Source intents: `hgcc:60121:815248ab_a395d1bc`
