# duplication_maintainability

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-2E25AE714D1235A6` - Factor repeated specialized copy logic pragmatically

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory maintainability guidance framed as a minor suggestion, with explicit tolerance for deferral. Acceptance did not depend on generated-assembly inspection or benchmarking.`.
- Judgment: When width-specialized copy routines repeat the same control-flow skeleton, consider centralizing the shared structure while preserving necessary type-specific operations; choose or defer the abstraction based on costs visible in the proposed code.
- Reviewer intent: Reduce duplicated control flow among width-specialized copy routines while leaving genuinely type-specific operations separate when unifying them would add awkward branching or conversion.
- Desired quality: Less duplicated copy structure without obscuring width-specific operations or introducing unjustified work on the performance-sensitive path.
- Rationale: Parallel implementations can drift when the same alignment, prologue, main-loop, and epilogue logic must be maintained repeatedly. The discussion also recognizes that incompatible operation types can make a single generic interface introduce branches or conversions. A reported encapsulation revision was accepted, and explicit deferral was offered as an alternative; no assembly comparison, benchmark, or zero-cost acceptance gate was requested or recorded.
- Scope: Refactoring structurally similar, width-specialized non-temporal copy routines in C++ storage code.
- Applies by paths: `hrt/static/*store*.cc`, `hrt/static/nontemporal-store.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `memcpy`, `nontemporal`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare the specialized routines side by side and separate structurally identical control-flow regions from operations whose types or instructions genuinely differ by width.
  - Inspect a proposed common body for newly introduced per-copy branches, conversions, or indirect calls, and determine from the diff whether each is necessary rather than treating any particular abstraction mechanism as categorically forbidden.
  - Confirm that the refactoring removes meaningful duplication while keeping incompatible operations understandable; if consolidation is deferred, check that the remaining debt is identified concretely.
- Counterexamples:
  - Do not force routines into one body when their apparent similarity hides materially different control flow or operation types.
  - A function pointer, macro, template, or inline helper is not unacceptable merely because it is abstract; its suitability depends on how it is used in the proposed code.
  - Keeping width-specific load or store operations separate is reasonable when a generic representation would require extra dispatch or conversions.
- Taste dimensions: `duplication_control`, `performance_awareness`
- Source intents: `hgcc-plugin:63087:d78e6864_d0a1ff8b`
