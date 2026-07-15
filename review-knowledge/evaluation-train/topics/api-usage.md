# api_usage

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-A311B30644FB96BE` - Keep mixed type-width queries semantically consistent

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Local API-correction request when both operands are confirmed to represent type width; otherwise treat the mismatch as a review question requiring semantic justification.`.
- Judgment: When a touched comparison places TYPE_PRECISION against a value derived through TYPE_SIZE and tree_to_uhwi, determine what each operand is intended to measure. If both are type widths, query the corresponding types directly with TYPE_PRECISION; if storage extent is intended, retain the storage query and justify the mixed semantics.
- Reviewer intent: Prefer a direct TYPE_PRECISION query when a mixed GCC-tree width comparison is intended to compare corresponding type widths.
- Desired quality: Direct, locally consistent GCC tree queries whose operands represent the intended quantity.
- Rationale: The evidence establishes a local request to replace the converted TYPE_SIZE operand with TYPE_PRECISION, but not the asserted padding, variable-size, or correctness failure modes. The surrounding helper is memory-space-oriented, and the cited source records show the APIs only in separate contexts, so this is a narrow consistency lesson rather than a general prohibition on TYPE_SIZE.
- Scope: C++ GCC tree code in type-promotion-style passes where a touched comparison places TYPE_PRECISION against a TYPE_SIZE value converted by tree_to_uhwi; independently justified storage decisions are excluded.
- Applies by paths: `**/tree-*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `TYPE_PRECISION`, `TYPE_SIZE`, `tree_to_uhwi`
- Applies by change_kinds: `implementation`
- Checks:
  - For each touched comparison containing TYPE_PRECISION and TYPE_SIZE, trace the types supplied to both queries and identify whether the decision concerns type width or storage extent.
  - If both operands are intended as type widths, verify that each is queried directly with TYPE_PRECISION; flag a TYPE_SIZE and tree_to_uhwi operand for correction or explicit justification.
  - If storage extent is intended, verify that the comparison and its surrounding names or comments consistently express that meaning rather than requesting a mechanical API substitution.
- Counterexamples:
  - A storage-capacity or layout decision may intentionally require TYPE_SIZE; matching the query spelling to TYPE_PRECISION would change the measured quantity.
  - A TYPE_SIZE conversion that is not paired with TYPE_PRECISION is outside the evidenced mixed-comparison patch shape.
- Taste dimensions: `local_consistency`, `semantic_directness`
- Source intents: `hgcc-plugin:63331:20230153_60ac28f2`
- Related cards: `HG-EXP-15234A8EA9FA4008`, `HG-EXP-6C12A78271769EBD`, `HG-EXP-81742092ABCC32B4`
