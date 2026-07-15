# build_tooling_history

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-432D5BCF44D693B6` - Ask how older versions locate their build scripts

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Question-level design concern; request a discoverability answer without prescribing an archival mechanism or rebuild-validation protocol.`.
- Judgment: When build scripts may differ by compiler version and older versions may need to be rebuilt, ask how a maintainer can locate the script associated with the version being rebuilt.
- Reviewer intent: Make the build script associated with an older compiler version discoverable when historical rebuilds are contemplated.
- Desired quality: A clear lookup method from an older compiler version to the build script intended for it.
- Rationale: The source raises a discoverability concern and records a temporary separate-repository workaround. It does not demonstrate script incompatibility, build failure, artifact differences, mutability, a formal support policy, or a reproducibility guarantee.
- Scope: Compiler-repository layout changes involving potentially version-dependent build scripts when the discussion contemplates rebuilding older versions. This does not establish a supported-release policy or a reproducibility guarantee.
- Applies by paths: `/PATCHSET_LEVEL`, `**/build-*.sh`, `**/VERSION`
- Applies by languages: `none`, `shell`, `text`
- Applies by ir: `NONE`
- Applies by keywords: `VERSION`
- Applies by change_kinds: `build`, `delete_file`, `new_file`, `rename`, `script`
- Checks:
  - Inspect the diff for added, removed, moved, or centralized build scripts and version markers.
  - If the discussion contemplates rebuilding older versions and scripts may vary, ask the author to identify the lookup method for the corresponding older script.
  - Check whether the stated lookup method distinguishes the compiler versions at issue; describe an external location only as the workaround actually evidenced.
  - Do not infer a compatibility guarantee or require clean rebuilds, artifact comparisons, immutable references, or a version matrix from this concern alone.
- Counterexamples:
  - No version-specific lookup is needed when the same script location is explicitly used for all versions under discussion.
  - The question is already answered when each compiler revision directly contains the build script associated with it.
  - A change that neither affects build-tool location or versioning nor raises historical rebuilds is outside this lesson.
- Taste dimensions: `build_tooling_discoverability`, `history_traceability`
- Source intents: `hgcc:57561:cc916404_34662a74`
