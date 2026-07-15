# container_choice

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-5A172EB2FAE98B72` - Ask what constrains a plugin vector choice

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Exploratory review question only; request replacement only when the changed code reveals a concrete incompatibility or relevant cost, not merely to standardize on a container family.`.
- Judgment: When a patch adds std::vector for plugin-local state, ask whether its uses cross a GCC vec interface and what concrete usability or relevant cost considerations favor the choice. A reasoned answer can resolve the question without requiring replacement.
- Reviewer intent: Make a choice between standard and GCC-native vector types deliberate by examining actual interoperability, performance, and usability considerations.
- Desired quality: An explainable container choice for plugin-local state, without assuming that either container family must replace the other.
- Rationale: The discussion was exploratory and ended after the author cited the absence of GCC vec interaction, an expected insignificant performance difference, and greater convenience; no replacement is shown. The supplied verification confirms uses of auto_vec and conditional RAII guidance, but it establishes no general preference for all C++ collections.
- Scope: New or changed vector-like collections used as local state in GCC plugin C++ implementation code where std::vector is being compared with vec or auto_vec.
- Applies by paths: `plugin/hcc1/**/*.cc`, `plugin/hcc1/ipa-heap-array-elimination.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `std::vector`, `auto_vec`, `vec`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the new vector-like collection through its changed uses and identify any boundary that requires vec or auto_vec.
  - Compare the required operations and lifetime with the facilities offered by the proposed standard and GCC-native types.
  - Ask for the concrete interoperability, usability, or relevant cost consideration behind the choice.
  - Check the diff and affected call sites for evidence contradicting the answer; absent such evidence, treat the design question as resolved rather than demanding replacement.
- Counterexamples:
  - A collection is passed directly to an API requiring a GCC vec, giving the native type a concrete interoperability advantage.
  - A standard vector has no GCC vec boundary and the diff demonstrates no relevant cost or lifetime problem; native-container availability alone does not justify replacement.
  - The changed collection is not vector-like, so this comparison does not address its semantics.
- Taste dimensions: `constraint_driven_design`, `local_usability`, `review_proportionality`
- Source intents: `hgcc:59997:174e175b_abef8cc4`
- Related cards: `HG-EXP-7C86A0CF71BD98F9`, `HG-EXP-8E3507ED309C13D8`, `HG-EXP-C71523A1F92AFBD9`, `HG-EXP-EEC2A53CB5A02691`, `HG-EXP-FEDEA885AB74D255`
