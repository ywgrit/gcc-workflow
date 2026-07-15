# numeric_portability

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-8B22FB5ADB57B10F` - Question host floating point in optimization thresholds

- Lifecycle: `active`; kind: `heuristic`; generality: `gcc_domain`; enforcement: `Treat as a focused portability review question and request a representation change or justification when the gate is intended to be host-independent; this record does not establish a blanket blocking policy.`.
- Judgment: When native host floating-point arithmetic directly controls an internal optimization ratio or percentage threshold, determine whether the decision is intended to be host-independent. If it is, prefer controlled compiler arithmetic or an integer comparison whose intermediate range and boundary behavior have been checked.
- Reviewer intent: Keep an internal optimization threshold from unintentionally depending on the compiler host's floating-point representation or rounding.
- Desired quality: A host-independent threshold decision with explicit boundary and intermediate-range behavior.
- Rationale: In the supplied case, a host floating-point quotient directly controlled whether a loop transformation proceeded. The reviewer raised cross-platform variability and proposed either a controlled compiler representation or integer simulation; the author reported choosing integers, but the resulting expression is not supplied. The record therefore supports a portability review boundary for this decision shape, not a verified project-wide prohibition or proof that particular hosts produce different outcomes.
- Scope: Internal GCC or compiler-plugin optimization heuristics where a ratio or percentage directly decides whether a transformation runs, excluding calculations that intentionally model target-program floating-point semantics.
- Applies by paths: `**/*loop*.cc`, `gcc/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `sreal`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify whether the floating-point result directly gates an optimization and whether the intended semantics belong to the compiler host or model the target program.
  - Write down the exact threshold inequality and evaluate representative values immediately below, equal to, and above the boundary using the proposed representation.
  - For an integer replacement, bound every scaled or cross-multiplied intermediate and inspect its equality behavior; for a controlled representation, inspect the precision and rounding used by the comparison.
- Counterexamples:
  - Floating-point arithmetic that deliberately models the target program's defined format should follow those target semantics.
  - A value used only for diagnostics and unable to affect transformation or generated output does not present this decision-portability concern.
  - A threshold already expressed with controlled arithmetic and bounded intermediates should not be flagged merely because it represents a ratio.
- Taste dimensions: `portable_decision_making`, `explicit_invariants`
- Source intents: `hgcc-plugin:63087:219b7409_4fa1df5b`
- Related cards: `HG-EXP-61D56F0D8DC55290`
