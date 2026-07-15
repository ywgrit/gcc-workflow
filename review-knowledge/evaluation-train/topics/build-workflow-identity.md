# build_workflow_identity

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-CEE53D75067CB2EB` - Distinguish co-located incompatible build workflows

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Require a naming or placement decision before co-locating incompatible wrappers; the exact rename is negotiable, and branch separation satisfies the evidenced concern.`.
- Judgment: A generic build-wrapper name warrants clarification when a variant-specific wrapper and a planned incompatible public-source wrapper would coexist in the same branch. Assigning the public wrapper to a separate branch removes the observed co-location pressure and does not, by itself, require renaming the existing wrapper.
- Reviewer intent: Avoid giving variant-specific and public-source build wrappers the same generic identity when both would occupy one branch, while accepting branch separation as a resolution.
- Desired quality: Unambiguous naming or placement for incompatible build workflows that would otherwise share a repository namespace.
- Rationale: The added wrapper identifies a variant-specific purpose, and the discussion reports that the planned public workflow is incompatible with it. Co-locating both under the generic identity creates the naming conflict at issue; the accepted branch-placement decision removed that premise. The evidence does not establish broader obligations concerning callers, documentation, environments, patches, or artifact layouts.
- Scope: Naming of shell build wrappers when incompatible variant-specific and public-source workflows are proposed for the same branch and script namespace.
- Applies by paths: `build-script/**/build-*.sh`, `build-script/build-gcc.sh`
- Applies by languages: `shell`
- Applies by ir: `NONE`
- Applies by keywords: `build-gcc`
- Applies by change_kinds: `new_file`, `rename`, `script`
- Checks:
  - Read the wrapper's filename, own description, and variant options to determine whether it represents the variant-specific or public-source workflow discussed by the patch.
  - Determine whether the incompatible wrappers are proposed for the same branch and naming namespace; request a distinction only if they would coexist there.
- Counterexamples:
  - A public-source wrapper assigned to a separate branch does not create the same-branch naming conflict that motivated the rename request.
  - When no second incompatible workflow is proposed in the same namespace, a generic filename alone does not establish this concern.
- Taste dimensions: `ownership_clarity`, `local_consistency`
- Source intents: `hgcc:57561:f6d01c30_11120a21`
