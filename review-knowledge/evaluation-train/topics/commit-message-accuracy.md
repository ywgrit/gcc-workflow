# commit_message_accuracy

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-F93D00FE19B180A2` - Keep alignment-filter descriptions synchronized with the retained design

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Request correction when the commit message presents a reported-removed calculation as active; this source establishes no broader removal, equivalence, or remeasurement mandate.`.
- Judgment: When a target-backend alignment patch reports that a profitability calculation was removed or replaced, update the change description so it does not present that calculation as part of the retained design. Treat an aggregate change in trigger frequency as that measurement only, not as validation of equivalent coverage, decision accuracy, or performance.
- Reviewer intent: Keep an alignment change description consistent with the reported removal and replacement of a backend dependency calculation, while limiting a trigger-count observation to what it actually measures.
- Desired quality: An alignment patch whose description accurately distinguishes removed and retained filtering without overstating an aggregate trigger count.
- Rationale: A change description that lists a calculation the patch no longer retains misstates the design. An aggregate trigger total records frequency, but without decision-level or outcome evidence it does not establish which decisions improved, whether the replacement covers the same boundary, or whether correctness or performance changed.
- Scope: Target-backend loop or label alignment patches where the change description names a profitability or dependency calculation reported as removed or replaced. The lesson is limited to description-to-diff consistency and the interpretation of aggregate trigger counts; the supplied evidence does not establish replacement equivalence or correctness, code-size, or performance effects.
- Applies by paths: `/COMMIT_MSG`, `gcc/config/**`
- Applies by languages: `c++`, `commit-message`
- Applies by ir: `RTL`, `TARGET`, `LOOP`
- Applies by keywords: `alignment`
- Applies by change_kinds: `implementation`, `commit_message`
- Checks:
  - For a matching alignment diff, inspect the touched decision logic and check whether the commit message still presents a reported-removed or replaced calculation as active.
  - If the removed calculation remains in the description, verify that it is clearly identified as prior behavior rather than part of the retained design.
  - For any before-and-after trigger count, verify that the wording describes only aggregate frequency and does not characterize the difference as false decisions, equivalent coverage, or a performance result without separate evidence.
- Counterexamples:
  - A commit message may name a removed calculation when it clearly presents it as prior behavior and accurately describes the retained design.
  - Do not request removal of a still-used independent constraint solely because omitting it lowers an aggregate trigger count; that observation alone does not establish inaccuracy or redundancy.
  - Stronger claims may be appropriate when a new diff supplies independent decision-level or outcome evidence; this lesson does not override that evidence.
- Taste dimensions: `change_description_fidelity`, `measurement_claim_precision`
- Source intents: `hgcc:62082:77ccbde7_35e62379`
- Related cards: `HG-EXP-442BF5C9F54FDE03`, `HG-EXP-9CB1335F21A6AA68`, `HG-EXP-CE4C34490321DAD6`, `HG-EXP-ED1740C4191B6A2C`
