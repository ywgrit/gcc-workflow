# build_ownership

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-A0AEDAEE2772EB4D` - Delegate component builds to the component-owned entry point

- Lifecycle: `active`; kind: `case_lesson`; generality: `subsystem`; enforcement: `Direct architectural cleanup when duplication, a viable component-owned entry point, and compatible delegation are demonstrated; implementation must be verified from the diff.`.
- Judgment: When an integrated component provides a usable build entry point and the parent carries a functionally duplicate implementation, delete the parent copy and make the parent setup flow delegate to the component unless the parent wrapper has a distinct responsibility.
- Reviewer intent: Remove a parent repository's duplicate component-build script and redirect the parent setup flow to the build entry point owned by the integrated component.
- Desired quality: One authoritative implementation of component-build behavior, with the parent repository retaining only distinct integration orchestration.
- Rationale: The reviewer directly requested removal of the parent entry point and redirection of the setup flow to the integrated component, supporting the ownership-transfer lesson for this integration shape. The supplied revision only edits the parent script, while the acknowledgment provides no revised diff proving deletion, redirection, or interface compatibility. Those conditions and the requested implementation must therefore be verified in the reviewed tree.
- Scope: Parent and integrated-component shell build flows where the component supplies a callable build entry point and the parent contains functionally duplicate component-build behavior.
- Applies by paths: `build-script/*.sh`, `*/build-script/*.sh`, `build-script/build-plugin.sh`
- Applies by languages: `shell`
- Applies by ir: `CONFIGURE`
- Applies by keywords: `build-plugin.sh`, `build-setup.sh`
- Applies by change_kinds: `build`, `delete_file`, `interface`, `script`
- Checks:
  - Confirm in the reviewed tree that the integrated component exposes the build entry point proposed for delegation.
  - Compare the parent and component entry points, including arguments, environment, working directory, outputs, failure propagation, and side effects, to determine whether the parent implementation is actually duplicate behavior.
  - Trace callers of the parent entry point and verify that the diff redirects the setup flow and any other required callers without leaving stale references.
  - Inspect the actual revision for both deletion and call-site redirection; do not treat an acknowledgment or resolved thread as proof that either change occurred.
- Counterexamples:
  - Retain a parent wrapper that performs demonstrated parent-only orchestration such as multi-component setup or artifact handling.
  - Do not redirect callers when the component exposes no usable entry point or when delegation would change a required invocation contract.
  - A script move that leaves component-build behavior owned solely by the parent is not this duplicate-parent-and-component pattern.
- Taste dimensions: `ownership_clarity`, `single_source_of_truth`, `evidence_integrity`
- Source intents: `hgcc:62872:3787ddcc_4e9292d8`
- Related cards: `HG-EXP-1578C423D18CC735`, `HG-EXP-F0042FBB1AAE9A17`, `HG-EXP-FCDD7452FE8FA010`
