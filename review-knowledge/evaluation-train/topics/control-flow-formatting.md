# control_flow_formatting

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-CC89875B50070AEE` - Make shared switch arms visually explicit

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory formatting nit when local switch layout establishes the expected grouping style.`.
- Judgment: When multiple switch labels share one compound arm, keep peer labels at the same indentation and place the compound body according to the surrounding switch style.
- Reviewer intent: Keep peer case labels and their shared compound body visually distinguishable from nested control flow.
- Desired quality: Style-consistent control-flow structure whose grouping is apparent during review and maintenance.
- Rationale: Indenting one peer label as if nested, or attaching its brace differently from neighboring arms, obscures which labels share the body and raises maintenance risk. Current-source hits only show VAR_DECL and COMPONENT_REF in unrelated Ada contexts; they do not establish a switch-label convention or verify the historical layout.
- Scope: Multi-label switch arms with compound bodies in tree-SSA loop C++ sources.
- Applies by paths: `gcc/tree-ssa-loop-prefetch.cc`, `gcc/tree-ssa-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `VAR_DECL`, `COMPONENT_REF`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the complete switch arm and identify every case label that reaches the same statement or compound body.
  - Compare label indentation and brace placement with neighboring multi-label arms in the same file.
  - After reformatting, verify that no scope, declaration lifetime, fallthrough behavior, or statement ownership changed.
- Counterexamples:
  - Different indentation is justified when a real nested scope or nested switch exists rather than peer labels sharing one arm.
  - A case with no compound body should not acquire braces solely to imitate an unrelated multi-statement arm.
- Taste dimensions: `local_consistency`, `visual_structure`
- Source intents: `hgcc:60706:de0127a8_c955881c`
- Related cards: `HG-EXP-FE061D08A0848905`

## `HG-EXP-D216F88C7A40E35C` - Treat one-statement brace removal as a formatting nit

- Lifecycle: `active`; kind: `taste`; generality: `gcc_domain`; enforcement: `Advisory, non-blocking formatting nit; do not treat brace retention as a correctness defect or expand the request beyond the evidenced one-statement shape.`.
- Judgment: Prefer omitting optional braces from a touched C++ \`if\` or \`else\` body that controls exactly one straightforward statement. Treat this as a formatting taste, not as a local-consistency prerequisite or a requirement to rewrite other conditionals.
- Reviewer intent: Keep one-statement conditional bodies visually compact by requesting removal of their optional brace blocks as a nonfunctional formatting nit.
- Desired quality: Low-noise, easily scanned control flow, with the formatting request confined to the one-statement body under review.
- Rationale: Independent reviews repeatedly requested the same low-priority cleanup for a sole return, assignment, or diagnostic call. Several supplied windows contain both braced and unbraced conditionals, so nearby unbraced prevalence is not a supported prerequisite. The current-source examples likewise show both forms, while the authoritative references address formatting generally without establishing a mandatory no-braces rule.
- Scope: Touched C++ \`if\` and \`else\` bodies in GCC tree-optimization and plugin implementation file classes when the body is one return, assignment, call, or comparable straightforward statement. Mixed nearby brace usage does not disqualify the nit; multi-statement bodies and unrelated untouched conditionals are outside it.
- Applies by paths: `gcc/tree-*.cc`, `hcc1/*.cc`, `plugin/hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `if`, `else`
- Applies by change_kinds: `implementation`
- Checks:
  - At the added or modified \`if\` or \`else\`, count the controlled top-level statements; apply this taste only when there is exactly one straightforward statement.
  - Preview the brace removal and verify that the same statement remains controlled by the same condition or else arm and that indentation still makes the association clear.
  - If suggesting the same cleanup elsewhere in the patch, cite each added or modified one-statement body explicitly; do not infer a file-wide cleanup from the commented occurrence.
- Counterexamples:
  - A diagnostic guard containing several output operations is a multi-statement block, so this taste does not support removing its braces.
  - A controlled body whose sole syntactic statement is itself a nested conditional is not the straightforward return, assignment, or call shape established by the evidence.
  - A braced conditional outside the patch's touched hunks is not a justified follow-on cleanup merely because a nearby touched body received the nit.
- Taste dimensions: `low_visual_noise`, `visual_clarity`
- Source intents: `hgcc-plugin:63219:776c47b5_ee9c4be0`, `hgcc-plugin:63219:866512db_6f4febea`, `hgcc-plugin:63281:a94bb268_a008c5b7`, `hgcc:59933:50e259ac_63a861ae`, `hgcc:60118:e6c94eae_f61490b7`, `hgcc:60121:2b5c24c6_6386c79b`, `hgcc:60121:f54d7887_6df261da`, `hgcc:61074:3b66a88f_e98419bf`, `hgcc:63443:60da5118_5f073727`
- Related cards: `HG-EXP-09D7A3613C7A3E9B`, `HG-EXP-0B151A60B85C1780`, `HG-EXP-15A002A316B879E2`, `HG-EXP-4B35CFDBF00955CB`, `HG-EXP-50A09A510A46873E`, `HG-EXP-5CEA344265ADEB25`, `HG-EXP-6F7D8AB5160493A8`, `HG-EXP-7061C996D6C6B9C4`, `HG-EXP-70C7F9CD2E6D5011`, `HG-EXP-94C8D45B19C253FB`, `HG-EXP-9A642D18B64C6F56`, `HG-EXP-9E55C46616C6C775`, `HG-EXP-A4BE293A798BF648`, `HG-EXP-B3960030D7A8BBF8`, `HG-EXP-C4029D6F7F0076D5`, `HG-EXP-FE061D08A0848905`
