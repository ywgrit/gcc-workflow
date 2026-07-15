# idiomatic_cfg_api

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-3BFC3DB981C0BFB1` - Use the named single-successor predicate

- Lifecycle: `active`; kind: `taste`; generality: `gcc_domain`; enforcement: `Minor style preference at the boolean comparison; it does not require eliminating separate uses of the count or edge.`.
- Judgment: Use \`single_succ_p\` for a boolean test that a GCC basic block has exactly one successor. Independent uses that report the successor count or obtain the edge do not require the guard itself to use a raw count comparison.
- Reviewer intent: Express a boolean exactly-one-successor guard through GCC's named CFG predicate, even when nearby code separately uses the count or the sole edge.
- Desired quality: Self-explanatory CFG conditions that use the established abstraction for the structural question being asked.
- Rationale: The current declaration defines \`single_succ_p\` as the precisely-one-successor predicate. Both a current caller and the reviewed context show that this predicate can coexist with a later edge access, while the reviewed context also reports the numeric count separately. Those separate operations do not change the boolean guard's meaning.
- Scope: Boolean precisely-one-successor conditions on GCC basic blocks; separate numeric-count and edge operations remain outside the substitution.
- Applies by paths: `gcc/*.cc`, `gcc/**/*.cc`, `gcc/*.h`, `gcc/**/*.h`
- Applies by languages: `c++`
- Applies by ir: `CFG`
- Applies by keywords: `single_succ_p`, `EDGE_COUNT`
- Applies by change_kinds: `implementation`
- Checks:
  - Find added boolean conditions that compare \`EDGE_COUNT\` of a basic block's successors with one.
  - Confirm that the condition asks exactly whether there is one successor, rather than using the numeric count to distinguish several cases.
  - Replace only the boolean cardinality comparison with \`single_succ_p\`; retain independent count reporting or edge retrieval when those operations are needed.
  - Compile the affected translation unit and confirm that the branch polarity remains unchanged.
- Counterexamples:
  - Retain the count when code stores it, performs arithmetic with it, reports it, or distinguishes zero, one, and multiple successors within the same operation.
  - Do not substitute \`single_succ_p\` for a condition such as zero successors or at most one successor, because that would change the predicate.
  - Do not apply this API-specific preference to a graph representation that is not based on GCC basic blocks and their successor vectors.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`, `self_explanatory_code`
- Source intents: `hgcc:65009:8022681a_b7de266a`
- Related cards: `HG-EXP-2C092AA405A05275`, `HG-EXP-86436ABEA7F542E8`, `HG-EXP-B6F8C131561863E0`
