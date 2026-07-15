# build_layout_consistency

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-8805BD4CCC3CC64C` - Name Default Install Trees by Compiler Version and Build Type

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Concrete project-taste recommendation accepted by the author; the exact spelling follows local maintained-branch convention, and implementation is not demonstrated by the supplied snapshot.`.
- Judgment: When a compiler build script synthesizes its installation directory, include the precise compiler version and selected build type in the default name.
- Reviewer intent: Keep automatically chosen compiler installation directories distinguishable across maintained compiler versions and release or debug builds.
- Desired quality: A default installation-directory name that identifies the precise compiler version and selected build type consistently with maintained branch conventions.
- Rationale: The reviewed script used a coarse version label while selecting between release and debug builds, and the reviewer cited a maintained branch convention with a more precise version and variant-specific name. That supports a narrow local-consistency judgment for synthesized defaults. The author acknowledged the recommendation, but the supplied revision still shows the original assignment and does not demonstrate the resulting name.
- Scope: Default installation-directory construction in shell build scripts for versioned compiler branches with release and debug variants.
- Applies by paths: `build-script/build-setup.sh`, `**/build-setup.sh`
- Applies by languages: `shell`
- Applies by ir: `NONE`
- Applies by keywords: `hgcc_install_dir`, `compiler_version`, `build_type`
- Applies by change_kinds: `build`, `script`
- Checks:
  - Inspect the assignment that synthesizes the installation directory and verify that its version component identifies the precise compiler line rather than only a coarse product version.
  - Evaluate the synthesized name for each supported build type and verify that release and debug destinations remain distinguishable.
  - Compare the name's spelling and component order with nearby maintained compiler-branch scripts, and inspect the revised assignment rather than relying on an acknowledgement.
- Counterexamples:
  - A script that does not synthesize a default installation destination does not trigger this naming judgment.
  - A build work directory or package filename is not the installation directory targeted by this lesson.
  - If the actual default installation tree already encodes the precise compiler version and build type unambiguously in its enclosing layout, duplicating both in a leaf component requires separate justification.
- Taste dimensions: `artifact_disambiguation`, `local_consistency`
- Source intents: `hgcc:57561:848bd93f_d1836d9f`
- Related cards: `HG-EXP-F587250B8B35108F`
