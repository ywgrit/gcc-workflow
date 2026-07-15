# preprocessor_configuration

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-37F928490A1E5CC0` - Centralize repeated defaults in a selector matrix

- Lifecycle: `active`; kind: `heuristic`; generality: `case_specific`; enforcement: `Advisory maintainability refactor; request it only when the selector semantics are visible in the changed header.`.
- Judgment: When every branch of a mutually exclusive zero-or-one selector matrix repeats the same default definitions, consider defining the zero defaults once and changing only the selected member in each branch, provided consumers do not distinguish undefined from zero.
- Reviewer intent: Reduce the repeated edits needed when extending a hand-written family of mutually exclusive numeric selectors.
- Desired quality: A locally consistent selector matrix with minimal repeated zero-valued definitions.
- Rationale: The supplied header repeats every zero-valued selector in each selection branch, and the reviewer proposed a shared default block so that adding a selector would not require adding its zero definition to every existing branch. The evidence supports that maintenance benefit, but demonstrates no build failure, wrong selection, project-wide convention, or current upstream counterpart.
- Scope: Hand-written C++ profile-selection headers whose mutually exclusive branches each repeat a complete family of numeric zero-or-one macro definitions.
- Applies by paths: `include/*-profiles.h`, `include/community-profiles.h`
- Applies by languages: `c++`
- Applies by ir: `CONFIGURE`
- Applies by keywords: `defined`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the changed selector header and identify whether each mutually exclusive branch repeats zero definitions for the complete selector family.
  - Before suggesting shared defaults, check the changed conditionals and nearby macro uses to determine whether the selectors are numeric, only one may be active, and undefined is not intentionally distinct from zero.
  - If the refactor is made, verify in the diff that each branch changes only its selected member to one and preserves the existing no-selection behavior.
- Counterexamples:
  - Consumers intentionally use definedness to distinguish an unsupported selector from a supported selector whose value is zero.
  - The macros are independent feature flags that may validly be enabled together.
  - The repeated output is generated and mechanically checked, so a hand-written default-and-override layer would add another representation without reducing manual maintenance.
- Taste dimensions: `duplication_control`, `configuration_clarity`
- Source intents: `hgcc-plugin:62861:af727913_a02a8a80`
- Related cards: `HG-EXP-DD957DFF9EF8DF6F`
