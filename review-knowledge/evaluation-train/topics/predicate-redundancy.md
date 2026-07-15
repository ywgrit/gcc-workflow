# predicate_redundancy

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-8C70DE425BEC72C0` - Recheck a constantness clause beside an SSA-name guard

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory local cleanup after the implication and absence of an independent effect are demonstrated; the evidence does not justify blanket removal across GCC.`.
- Judgment: When a same-operand guard combines a nonconstant test with an SSA-name classification immediately before an SSA definition lookup, treat the nonconstant clause as a redundancy candidate. Remove it only when the reviewed code or an established local contract proves that the classification implies it and the clause has no separate effect.
- Reviewer intent: Keep paired operand guards minimal by removing the constantness conjunct the reviewer considered unnecessary beside the SSA-name test.
- Desired quality: Predicates whose retained clauses each change eligibility, with any simplification justified at the expression being reviewed.
- Rationale: The source contains the same cleanup request on two symmetric operand guards, followed by reports that both clauses were removed and the threads were closed. This establishes a local predicate-minimality concern. The supplied current-source hit shows a different tree-code guard and does not establish the SSA-name and constantness relationship, so the evidence does not support a GCC-wide rule.
- Scope: Patches with paired same-operand guards in loop-oriented Tree-SSA optimization code that combine constantness and SSA-name classification before an SSA definition lookup.
- Applies by paths: `gcc/tree-ssa-loop-precomp-*.cc`, `gcc/tree-ssa-loop-precomp-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `TREE_CODE`, `SSA_NAME`, `TREE_CONSTANT`, `SSA_NAME_DEF_STMT`
- Applies by change_kinds: `implementation`
- Checks:
  - Verify that the constantness test and SSA-name classification are conjoined on the same operand and guard the same definition lookup.
  - Consult the local type or API contract, or a nearby established invariant, to determine whether the SSA-name classification necessarily excludes the constant case.
  - Compare the guard's accepted inputs before and after the proposed removal, and trace whether constantness affects another branch, diagnostic, or behavior.
  - Review each mirrored operand guard independently; do not transfer the implication proof when its expression or control flow differs.
- Counterexamples:
  - The constantness test and classification inspect different operands.
  - The classification is part of an alternative that also admits other tree kinds.
  - The constantness result affects behavior independently of eligibility for the definition lookup.
  - The reviewed code and available contracts do not establish the required implication.
- Taste dimensions: `predicate_minimality`, `evidence_discipline`, `local_symmetry`
- Source intents: `hgcc:59832:af17bb0a_1863bb13`, `hgcc:59832:cf0b05b5_65162aef`
- Related cards: `HG-EXP-04AC32593E8FAC83`, `HG-EXP-144DDFD4B2B3D726`, `HG-EXP-283DA54377C6595C`, `HG-EXP-3C82E90AC2A62B3F`, `HG-EXP-6ED99B312B6819F3`, `HG-EXP-799A58107A6DD9DB`, `HG-EXP-8C7B0334E48556EF`, `HG-EXP-900FFED397435D63`, `HG-EXP-A15637855343F832`, `HG-EXP-B3E68FD6E296CC47`, `HG-EXP-BFA0597AE4205BA3`, `HG-EXP-E8A708E609F8EEB2`
