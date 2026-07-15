# target_preconditions

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-F85785FEC3E926EA` - Verify Alignment on a Misaligned 64-Bit Store Path

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Blocking review question for this patch shape; require an alignment guard only when a current contract or reproducible target test establishes the requirement.`.
- Judgment: When a potentially misaligned prologue selects \`__builtin_ia32_movnti64\` because enough bytes remain, verify the current intrinsic's destination-alignment contract separately; if alignment is required, make a dominating guard explicit, and assess \`__builtin_ia32_movnti\` independently.
- Reviewer intent: Ensure that a misaligned-copy prologue checks the exact destination preconditions of its 64-bit non-temporal store without extrapolating them to a different-width intrinsic.
- Desired quality: An evidence-backed selection condition for the reviewed 64-bit target store, with remaining length and destination alignment treated as separate facts.
- Rationale: The supplied branch checks the remaining prologue length but does not check the destination residue before the 64-bit store. The thread reports a later experiment finding an eight-byte requirement and no analogous four-byte requirement for the 32-bit intrinsic, but it does not supply the test setup or failure mode, and the reported guard is absent from the supplied revision. The cited builtin guidance does not document either alignment contract, while the current-source excerpt merely aliases \`LONG_WIDTH\` and does not establish the units used by this helper. The transferable lesson is therefore a targeted verification question rather than a current API invariant.
- Scope: x86 C++ copy prologues that can enter a 64-bit non-temporal-store branch while the destination may still be misaligned.
- Applies by paths: `hrt/static/*.cc`, `hrt/static/nontemporal-store.cc`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `__builtin_ia32_movnti64`, `__builtin_ia32_movnti`, `LONG_WIDTH`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate the destination residues that can reach \`__builtin_ia32_movnti64\`, accounting for earlier prologue branches and all increments; determine whether the remaining-length condition admits potentially misaligned addresses.
  - Locate current documentation, declarations, or target lowering for the exact intrinsic, or run a reproducible target test, to establish its destination-alignment contract before requiring a guard.
  - If alignment is required, verify that a byte-based alignment condition dominates the call and test destination offsets around the required boundary alongside the remaining-length boundary.
  - Establish the 32-bit intrinsic's contract independently rather than copying a restriction from the 64-bit path or inferring one from width symmetry.
- Counterexamples:
  - A visible caller contract or dominating condition that already proves the required alignment can make another local modulus check redundant.
  - If current documentation or a reproducible target test establishes that unaligned destinations are supported, adding an alignment restriction would be unsupported.
  - Evidence about the 64-bit intrinsic alone does not justify imposing a four-byte destination restriction on the 32-bit intrinsic.
- Taste dimensions: `intrinsic_specificity`, `precondition_evidence`, `unit_clarity`
- Source intents: `hgcc-plugin:63087:c87acd1e_bfa96b32`
- Related cards: `HG-EXP-4E54B2ED850BC10B`, `HG-EXP-5262053B8E04C139`, `HG-EXP-81787B9344DDBE51`
