# maintainability_state_representation

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-4678A6CEF48AC7E6` - Expose the domain of integral state codes

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `advisory_maintainability_nit`.
- Judgment: When an integral member represents a finite set of modes or states, make its legal values and meanings explicit with a named enum or precise adjacent documentation; do not impose that representation on ordinary numeric quantities.
- Reviewer intent: Make a finite state domain and the meaning of each legal value visible at the declaration and use sites.
- Desired quality: Symbolic state is self-documenting, rejects or exposes invalid values, and can be interpreted without reverse-engineering numeric constants.
- Rationale: An unexplained integer used symbolically hides its valid domain and makes invalid assignments or incorrect comparisons easier. The appropriate remedy depends on whether the value is truly categorical and whether its representation is externally constrained.
- Scope: Integral data members in IPA plugin headers whose assignments or comparisons suggest a small symbolic domain. Only the declaration was captured historically; frozen upstream verification found no exact symbol hit, and available authoritative material establishes IPA context only, so neither the actual value set nor an enum requirement is currently verified.
- Applies by paths: `plugin/**/ipa-*.h`, `plugin/hcc1/ipa-alias-walker.h`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `analyse_info`
- Applies by change_kinds: `interface`, `implementation`
- Checks:
  - Find every read, write, comparison, and initialization of the member and enumerate the values that actually represent distinct states.
  - Check whether arithmetic, ranges, serialization, or ABI constraints make the value numeric rather than categorical.
  - If converting the type, compile every user and test invalid-value, default-state, and exhaustive-switch behavior; if documenting it, verify that each observed value is covered.
- Counterexamples:
  - The member is a count, size, offset, or measurement whose arithmetic operations already define its meaning.
  - The value is a documented bit mask using established named flag constants rather than one-of-N states.
- Taste dimensions: `explicit_invariants`, `self_documenting_state`
- Source intents: `hgcc:60121:b6794399_23a49c56`
