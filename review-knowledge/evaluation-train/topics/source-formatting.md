# source_formatting

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-95EDFFD1B06A6A11` - Keep wrapped inline field comments aligned

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory formatting nit, applicable only when nearby declarations establish the alignment pattern.`.
- Judgment: When trailing field comments form an aligned local table, align wrapped continuation text with the neighboring comment text it continues.
- Reviewer intent: Preserve the visual association between a structure field and its description when neighboring trailing comments form an aligned layout.
- Desired quality: Consistent, readily scannable structure declarations.
- Rationale: A misaligned continuation can look detached from its field and interrupts scanning of a compact declaration table. The frozen-source search found no exact API hit, so it does not establish the current layout or a repository-wide alignment rule; this judgment remains tied to declarations whose surrounding lines visibly establish the convention.
- Scope: Wrapped trailing comments in locally aligned structure-field declarations within tree-SSA loop C++ sources.
- Applies by paths: `gcc/tree-ssa-loop-prefetch.cc`, `gcc/tree-ssa-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `recursive_ref_p`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - View the edited declaration with adjacent fields and compare the starting columns of the first and continuation comment text.
  - Inspect a whitespace-visible diff to confirm that the adjustment changes indentation only and introduces neither tabs nor trailing whitespace.
  - Recheck the wrapped comment at the normal review width to ensure its continuation remains visually associated with the same field.
- Counterexamples:
  - Do not impose column alignment on prose comments or declarations whose neighboring fields do not use an aligned trailing-comment layout.
  - A continuation indentation that represents a real nested list or code fragment should preserve that semantic structure rather than align mechanically.
- Taste dimensions: `local_consistency`, `visual_scanability`
- Source intents: `hgcc:60706:6528d3cb_f8665e9b`
