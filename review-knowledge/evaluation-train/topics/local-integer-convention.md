# local_integer_convention

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-75E399D5C085D147` - Use the local host-wide unit spelling consistently

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Required for directly analogous expressions when the local host-wide macro convention applies; advisory outside that patch shape because no broader correctness rule is established.`.
- Judgment: When touched compiler code constructs a host-wide sign bit from HOST_BITS_PER_WIDE_INT and the local convention uses HOST_WIDE_INT_1U, use that macro instead of a fixed 1ULL unit and review analogous touched expressions for the same cleanup.
- Reviewer intent: Apply the requested host-wide unit macro consistently to analogous host-bit shifts in the same class of compiler code.
- Desired quality: Consistent, intention-revealing spelling for host-wide bit expressions within a patch.
- Rationale: Using the same project abstraction across analogous expressions makes their intended host-wide domain visible. The evidence supports consistency with this local spelling, but not a claim that the fixed literal fails on any configuration or that every host-wide operation requires the macro.
- Scope: Added or modified C++ sign-bit and mask expressions in compiler-plugin IPA sources that combine a shifted unit with HOST_BITS_PER_WIDE_INT.
- Applies by paths: `hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `HOST_BITS_PER_WIDE_INT`, `HOST_WIDE_INT_1U`, `1ULL`
- Applies by change_kinds: `implementation`
- Checks:
  - For each changed shift whose count is derived from HOST_BITS_PER_WIDE_INT, identify the expression's intended domain from its operands and surrounding declarations.
  - Compare the shifted unit with analogous touched expressions and the local convention; flag 1ULL only when HOST_WIDE_INT_1U is the convention being applied.
  - Search the touched file or added block for the same HOST_BITS_PER_WIDE_INT and 1ULL shape so the requested cleanup is not applied to only one analogous occurrence.
- Counterexamples:
  - An expression intentionally defined in unsigned-long-long semantics and not governed by the local host-wide convention.
  - Code using a different established abstraction, or an unrelated literal with no analogous host-width role.
- Taste dimensions: `local_consistency`, `intent_clarity`
- Source intents: `hgcc-plugin:63228:6ef9024e_19b5da56`, `hgcc-plugin:63228:f28a8aef_7e08f2f4`
- Related cards: `HG-EXP-3BB27F89D9DC6BC8`, `HG-EXP-81742092ABCC32B4`
