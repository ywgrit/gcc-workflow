# comment_readability

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-66606DAA2FF54A37` - Proofread touched comments for basic grammar

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking prose nit; no implementation change or semantic investigation is implied.`.
- Judgment: When editing an English prose comment about a single data reference, correct evident article and subject-verb agreement errors in the touched sentence.
- Reviewer intent: Correct elementary article and subject-verb agreement errors in a touched explanatory comment.
- Desired quality: Readable, grammatically coherent maintenance comments.
- Rationale: Correct article and verb agreement makes maintenance prose read coherently. The evidence supports only a prose-quality nit; it does not establish ambiguity in the documented predicate or a defect in the implementation.
- Scope: Touched English prose comments in C++ loop-transformation helpers that describe a single data reference and its filtering condition.
- Applies by paths: `plugin/hcc1/tree-loop-strip-mining.cc`, `plugin/**/tree-loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `DR_BASE_ADDRESS`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the grammatical subject of each touched prose sentence and verify that its article and verb agree with that subject.
  - Read the corrected sentence in its surrounding comment block and confirm that the edit preserves the technical claim and referents already present.
  - Confirm that this finding changes prose only; treat any alleged disagreement between the comment and code as a separate review concern requiring its own evidence.
- Counterexamples:
  - Do not normalize grammar inside identifiers, generated text, or quoted material whose spelling is externally constrained.
  - A technically incorrect comment needs a separately supported semantic correction; fixing its grammar alone is insufficient.
  - A plural or compound subject may correctly require a plural verb and should not be rewritten as though it were singular.
- Taste dimensions: `comment_readability`, `local_consistency`
- Source intents: `hgcc:59381:22c24d08_6836c847`
- Related cards: `HG-EXP-66ED9948403B58AF`
