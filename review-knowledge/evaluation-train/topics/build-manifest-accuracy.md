# build_manifest_accuracy

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-D24FEA015C69BB42` - Keep the allocator-token correction local

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Direct local correction when the current review context establishes it; otherwise this record is only a non-blocking historical lead and supplies no cross-manifest naming authority.`.
- Judgment: For a matching new build-script requirements manifest, replace jemalloc with libjemalloc only when the current change context independently establishes that local correction; this singleton does not establish a package-name rule for other manifests.
- Reviewer intent: Apply the explicitly requested local replacement from jemalloc to libjemalloc in the new requirements manifest without inventing why that spelling is required.
- Desired quality: A local manifest revision that visibly applies the exact allocator-token edit established for that manifest.
- Rationale: The visible manifest contains the original allocator token, and the review directly requests its replacement. An acknowledgment is supplied, but no later diff shows the resulting line and no rationale, consumer behavior, or catalog rule is provided. The transferable lesson is therefore limited to verifying the exact local correction without assigning it broader semantics.
- Scope: New plain-text requirements manifests in the build-script subtree that contain jemalloc and have an independently established local instruction to use libjemalloc.
- Applies by paths: `build-script/requirements*.txt`
- Applies by languages: `text`
- Applies by ir: `NONE`
- Applies by keywords: `jemalloc`, `libjemalloc`
- Applies by change_kinds: `build`, `new_file`
- Checks:
  - Inspect the current diff for a new build-script requirements manifest containing the jemalloc token.
  - Confirm that the current patch context independently establishes the same local replacement before applying this historical correction.
  - When applicable, inspect a visible revised manifest and verify that the allocator entry uses libjemalloc rather than relying on an acknowledgment.
  - Do not infer package-resolution behavior, catalog authority, artifact identity, or applicability to another manifest from the spelling change.
- Counterexamples:
  - An unrelated requirements manifest uses jemalloc and supplies no current local basis for replacing it.
  - The current project context explicitly requires a different allocator token; this history does not override that requirement.
  - A reply reports completion but the revised manifest line is unavailable for review.
- Taste dimensions: `traceability`, `local_consistency`
- Source intents: `hgcc:62357:e7ff10f1_2b775156`
