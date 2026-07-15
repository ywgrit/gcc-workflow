# build_configuration

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-01D9123D43D241BD` - Explain Special-Purpose Formatter Configurations

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `clarification required before acceptance; no particular file edit is implied`.
- Judgment: When a newly added formatter configuration bypasses normal naming or discovery conventions, identify its consumer and establish why a separate policy is needed before treating it as repository-wide style.
- Reviewer intent: Make a nonstandard formatter configuration's consumer and policy boundary clear before maintainers treat it as general repository configuration.
- Desired quality: Intentional, discoverable formatter policy whose special-purpose scope is understandable to future maintainers.
- Rationale: An unexplained custom style file can be mistaken for general project policy, applied to unrelated code, or become detached from the private or isolated source it was created to format.
- Scope: Applies only to newly added, specially named formatter configurations for an isolated consumer. The historical exchange established purpose but no mandatory edit, and the frozen upstream snapshot contains no exact project-specific artifact, so this remains a clarification question rather than a naming or documentation invariant.
- Applies by paths: `hclog/clang-format-hclog`, `**/clang-format-*`
- Applies by languages: `text`
- Applies by ir: `NONE`
- Applies by keywords: `clang-format`
- Applies by change_kinds: `build`, `new_file`
- Checks:
  - Search the patch and adjacent build or documentation files for a reference that selects the configuration and identify the files it is intended to format.
  - Compare its name and placement with formatter discovery conventions and nearby configuration files to determine whether its special scope is self-evident.
  - Ask for a durable scope explanation when the consumer is unavailable, private, or otherwise cannot make the relationship discoverable.
  - Verify that automation cannot accidentally select the special configuration for unrelated source trees.
- Counterexamples:
  - A conventionally named formatter configuration at a documented repository or subtree root already has an unambiguous discovery scope.
  - A test fixture intentionally contains a standalone formatter file and its enclosing test names the consumer and expected behavior.
  - A generated configuration is selected by a documented build rule and is not presented as maintained project policy.
- Taste dimensions: `deterministic_configuration`, `focused_patches`
- Source intents: `hgcc:62519:0b7d3ac6_04bf98c5`

## `HG-EXP-025A192B4F01832E` - Synchronize Duplicate Pass-Enablement Controls

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required`.
- Judgment: When pass availability is represented in both registration code and platform definitions, change both representations together so every supported target and build retains its intended enablement.
- Reviewer intent: Keep every representation of pass-availability policy coherent across target and build configurations.
- Desired quality: Deterministic pass enablement with no target-specific drift between registration code and central configuration.
- Rationale: If a registration guard and its companion platform definition disagree, a pass can be enabled or disabled for the wrong configuration. Either representation may be simplified, but the resulting source of truth and target matrix must remain coherent.
- Scope: Plugin pass availability represented in both registration code and a platform-definition file. The frozen upstream scan found none of the exact tokens, so this is a project-local synchronization lesson and does not establish current GCC target policy.
- Applies by paths: `hccx/*.cc`, `hccx/plugin-with-passes.cc`, `include/*.def`, `include/plugin_passes.def`
- Applies by languages: `c++`, `text`
- Applies by ir: `CONFIGURE`, `TARGET`
- Applies by keywords: `DISABLE_ELUNSWITCH`, `REGISTER_CHECK`, `plugin_passes`
- Applies by change_kinds: `build`, `implementation`
- Checks:
  - Search registration code, platform definitions, and the repository for every exact enablement token; enumerate all representations controlling the pass.
  - Build a target-by-build-mode table and evaluate the guard and definition conditions for each affected configuration.
  - Preprocess or build each affected configuration and inspect the registered pass set to confirm it matches the intended matrix.
- Counterexamples:
  - No cross-file synchronization is needed when one file is demonstrably authoritative and no generated, copied, or companion representation remains.
  - Removing a registration check is valid when the companion policy is removed or narrowed in the same change and configuration tests establish equivalent behavior.
- Taste dimensions: `complete_migrations`, `deterministic_configuration`, `local_consistency`, `ownership_clarity`
- Source intents: `hgcc-plugin:63272:7ba06357_a83bcfbb`
- Related cards: `HG-EXP-474F9348CD407A80`, `HG-EXP-63AD4DF3D0B940B3`, `HG-EXP-A4DE2EA3C17355AD`

## `HG-EXP-045FDEE1F96E1B82` - Make required lane signedness configuration-independent

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Conditional correctness review: block only when required signed semantics are established and plain-char mode can change them.`.
- Judgment: Ask whether generated 8-bit lanes have signed semantics; when they do, select an explicitly signed type rather than plain char and validate the transformation under both plain-char modes.
- Reviewer intent: Determine whether generated vector lanes require signed semantics and prevent plain-char options from silently changing those semantics.
- Desired quality: Explicit, stable element-type signedness backed by configuration-sensitive tests.
- Rationale: Using a plain-char type can couple generated type identity and signedness-sensitive behavior to compiler configuration. Current evidence demonstrates that GCC retains distinct signed and unsigned char type nodes, but it does not establish the generated vector's intended lane semantics or prove option-dependent behavior in the affected transformation. The conclusion therefore remains conditional.
- Scope: Compiler-generated 8-bit vector types used by transformations whose downstream behavior may distinguish signed, unsigned, and plain-char element types.
- Applies by paths: `gcc/tree-vpinsr.cc`, `gcc/tree-*.cc`
- Applies by languages: `c++`, `gcc-option`
- Applies by ir: `NONE`
- Applies by keywords: `char_type_node`, `signed_char_type_node`, `-fsigned-char`, `-funsigned-char`
- Applies by change_kinds: `implementation`, `option`, `test`
- Checks:
  - Trace all downstream comparisons, shifts, extensions, conversions, and type-identity checks involving the generated lanes to determine whether signedness is semantically observable.
  - Run paired tests with -fsigned-char and -funsigned-char and compare transformation acceptance, dumps, and observable results.
  - If signed semantics are required, verify that the generated element type is explicitly signed and remains identical across both configurations.
  - If signedness is claimed irrelevant, add or identify a test demonstrating equivalent behavior under both configurations.
- Counterexamples:
  - The operation is purely bitwise and every downstream use is proved insensitive to signedness.
  - Unsigned lane semantics are required, so an explicitly signed type would be wrong.
  - Plain-char identity is intentionally required for an ABI or language-semantic reason and the configuration dependence is part of the contract.
- Taste dimensions: `deterministic_configuration`, `explicit_invariants`
- Source intents: `hgcc:62758:c26acddf_83fe6f44`

## `HG-EXP-09F7D7C12B4EE23F` - Verify new header dependencies against complete translation-unit use

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory clarification; removal is conditional on a complete-use and build check.`.
- Judgment: For a newly added standard-library header, inspect the complete translation unit and relevant conditional builds before deciding whether to retain it; remove it only when no direct dependency is found.
- Reviewer intent: Determine whether a newly added header is a direct dependency and avoid retaining it without a demonstrated use.
- Desired quality: Minimal, intentional translation-unit dependencies whose purpose is evident from actual use.
- Rationale: An unused header adds coupling and compilation work, but a review hunk cannot reveal uses elsewhere or behind preprocessor conditions. The frozen current-source evidence contains only a no-exact-API-hit limitation and therefore does not establish whether the dependency exists in current upstream GCC.
- Scope: New header dependencies in hand-maintained C++ translation units within the plugin implementation; the available current-source search is a limitation, not proof of current presence or absence.
- Applies by paths: `plugin/hcc1/*.cc`, `plugin/hcc1/tree-ssa-loop-matrix-exp.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `stdexcept`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the complete translation unit for declarations, exception types, or traits supplied by the added header.
  - Evaluate supported preprocessor branches and build configurations that can expose uses outside the displayed diff.
  - If no direct use is found, remove the include and compile the affected targets and configurations; trace any resulting missing declaration before restoring it.
- Counterexamples:
  - A supported conditional branch uses a declaration supplied by the header even though the reviewed window does not.
  - An included implementation fragment or generated section has a documented direct dependency on the header.
- Taste dimensions: `dependency_minimality`, `evident_purpose`
- Source intents: `hgcc:61073:dbcf7844_b176f63e`

## `HG-EXP-0FC817905B6C585E` - Keep release identity aligned at its build source

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required correction`.
- Judgment: When preparing a release, compare the build system's consumed version source with the intended release identity before generating compiler or package artifacts.
- Reviewer intent: Ensure the authoritative version input consumed by build and packaging scripts matches the release being prepared.
- Desired quality: Consistent release identity across compiler metadata, package metadata, and distributed artifacts.
- Rationale: A stale authoritative value can propagate consistently but incorrectly into every downstream artifact. The historical correction was reported complete even though the captured context still showed the old value, and the frozen current-source search found no exact API, so neither the present version source nor its consumers are independently verified.
- Scope: Release-preparation patches that add or change a VERSION-style file consumed by shell-based compiler and package generation; excludes unrelated changes with no release transition.
- Applies by paths: `build-script/VERSION`, `**/VERSION`, `**/build-*.sh`
- Applies by languages: `text`, `shell`
- Applies by ir: `CONFIGURE`
- Applies by keywords: `VERSION`
- Applies by change_kinds: `build`, `new_file`
- Checks:
  - Identify the release value declared by the current release plan or patch and compare it byte-for-byte with every changed authoritative version file.
  - Search build and packaging scripts for reads of the version source and enumerate the compiler, package, archive, and manifest fields that receive it.
  - Perform a clean staged build and compare the reported compiler identity, package metadata, and artifact filenames with the intended release value.
  - Confirm that no second writable version source can override or diverge from the reviewed value.
- Counterexamples:
  - An unrelated development change does not require incrementing a version merely because it touches nearby build code.
  - If a verified build derives release identity solely from another authoritative source and never consumes a VERSION file, changing that dormant file is not an effective release fix.
- Taste dimensions: `local_consistency`, `explicit_invariants`
- Source intents: `hgcc:57561:00b0da20_6a75eac4`
- Related cards: `HG-EXP-5FCFCEE6CB0863CF`, `HG-EXP-65911DF37B5AD685`, `HG-EXP-BAA4111079D6E395`

## `HG-EXP-1946CB67F0DD2C71` - Isolate SIMD ISA requirements per implementation

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Actionable portability and build-correctness recommendation`.
- Judgment: When multiple x86 SIMD implementations with different intrinsic requirements coexist in one runtime component, associate each routine with the ISA it requires rather than raising the translation unit to the strongest ISA.
- Reviewer intent: Keep stronger SIMD routines compatible with baseline code by making each implementation's instruction-set requirement explicit and independently enforceable.
- Desired quality: Correct, maintainable ISA isolation for multiple SIMD implementations compiled into one runtime component.
- Rationale: Function-level targeting lets stronger implementations coexist with baseline code, avoids target-mismatch compilation failures, and preserves runtime dispatch across machines with different capabilities.
- Scope: C++ runtime code that compiles multiple x86 non-temporal SIMD implementations together. The frozen upstream search found no exact matching API and does not establish the precise attribute spelling or width-to-ISA mapping.
- Applies by paths: `**/*nontemporal*.cc`, `hrt/static/nontemporal-store.cc`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `target`
- Applies by change_kinds: `build`, `implementation`
- Checks:
  - Inventory the intrinsics and emitted instructions in each width-specific routine and map them to the minimum required ISA.
  - Compile the translation unit with baseline flags plus the proposed per-function targets and verify that no intrinsic reports a target mismatch and no stronger ISA becomes translation-unit-wide.
  - Trace runtime feature selection and verify that every stronger routine is called only after the corresponding ISA check.
  - Exercise each dispatch branch on a supported target or through the project's target-feature test mechanism and verify the selected implementation.
- Counterexamples:
  - Per-function isolation is unnecessary when the deployment contract guarantees one ISA for the entire component and that contract is enforced by its build flags.
  - Separate object files compiled with their own ISA flags and reached through validated runtime dispatch provide equivalent isolation.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63087:74793382_14f4e82b`
- Related cards: `HG-EXP-8A337026B4A39308`

## `HG-EXP-19F458E526B92E5E` - Keep platform selection caller-controlled in generic build scripts

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory portability correction for wrappers expected to serve multiple platform profiles; not applicable to explicit single-profile wrappers.`.
- Judgment: When a generic shell wrapper is expected to build more than one plugin platform, pass the platform choice into its CMake invocation instead of hardcoding one profile.
- Reviewer intent: Avoid fixing a generic plugin build wrapper to one platform when it must remain usable for another platform; obtain the platform choice from the caller.
- Desired quality: A build entry point that retains caller choice among the platform profiles it is expected to build.
- Rationale: A fixed platform selector removes caller choice from an otherwise generic build entry point and was reported to prevent another intended build from compiling. The evidence does not establish incompatible pass settings, wrong artifacts, or any required policy for missing or invalid selections.
- Scope: Generic plugin-build shell wrappers that forward a CMake platform-profile selector and are expected to build more than one profile.
- Applies by paths: `build-script/*.sh`, `build-script/build-plugin.sh`
- Applies by languages: `shell`
- Applies by ir: `CONFIGURE`, `TARGET`
- Applies by keywords: `PLUGIN_TARGET`
- Applies by change_kinds: `build`, `option`, `script`
- Checks:
  - Check whether the edited wrapper is generic or explicitly dedicated to one platform.
  - Inspect the CMake invocation for a fixed platform selector; when the wrapper must serve another platform, verify that the selector comes from a caller-controlled input.
  - Accept an argument, environment value, configuration input, or another clear selection mechanism; do not impose a particular default or invalid-input policy from this lesson.
- Counterexamples:
  - A wrapper explicitly named and documented for a single platform may hardcode that platform.
  - A wrapper generated separately for each platform may contain a fixed selector when the generation step already supplies the caller's choice unambiguously.
- Taste dimensions: `caller_controlled_configuration`, `portability`
- Source intents: `hgcc-plugin:62861:ff4f300e_b6273567`
- Related cards: `HG-EXP-1578C423D18CC735`, `HG-EXP-31C0C97BBB948D1F`, `HG-EXP-3F7745CBC372B10E`, `HG-EXP-52BABD0DEC3E292A`, `HG-EXP-B740C5229AC86BE4`, `HG-EXP-BA5B9FFA975471A4`, `HG-EXP-FBA418F0309209F0`

## `HG-EXP-1A200E1EEE6573BB` - Match versioned dependency pins to supported capabilities

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Compatibility-backed recommendation; require current support evidence before treating removal as blocking.`.
- Judgment: For a version-scoped requirements manifest, retain a feature-bearing package pin only when support evidence covers the represented build version; otherwise remove or conditionally gate the pin.
- Reviewer intent: Keep a version-specific environment manifest from installing or advertising a feature dependency that its represented build cannot support.
- Desired quality: Dependency metadata whose pins accurately describe the capabilities and compatibility of the selected build version.
- Rationale: An unsupported pin can break environment setup and falsely signal that the resulting build provides the associated capability. The available verification contains no exact source hit for the package/version claim, and the authoritative material is generic rather than a support matrix, so the compatibility premise must be re-established in each reviewed change.
- Scope: Version-specific requirements manifests whose matched dependency enables a capability with build-version-dependent support.
- Applies by paths: `build-script/requirements.txt`, `**/requirements.txt`
- Applies by languages: `text`
- Applies by ir: `CONFIGURE`, `TARGET`
- Applies by keywords: `hml`, `hml==1.3.1`
- Applies by change_kinds: `build`
- Checks:
  - Determine which build version the manifest represents from adjacent version metadata or build-selection logic.
  - Locate version-specific support documentation, configuration logic, or a setup test for the matched package pin.
  - Exercise dependency installation and the associated feature for the represented version; if unsupported, verify that the pin is removed or gated and the build no longer advertises the capability.
- Counterexamples:
  - The represented version demonstrably supports the pinned package and its associated feature.
  - A shared superset manifest is intentionally filtered by verified version-specific selection logic before installation.
  - The package is independent tooling and its presence does not claim that the build implements the feature under review.
- Taste dimensions: `configuration_truthfulness`
- Source intents: `hgcc:60368:e5848311_5bae55b5`

## `HG-EXP-239B2B8B8E402173` - Preflight ambient interpreter selection before installer mutation

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory operational-reliability check; escalate when a supported customized-PATH environment reproduces the failure or permits mutation before failure.`.
- Judgment: When a setup script runs a Python-dependent tool found through ambient \`PATH\`, ask whether it resolves and validates the actual Python 3 interpreter before the first mutating command; a pinned and already validated interpreter needs no duplicate check.
- Reviewer intent: Expose environment-dependent interpreter failures before an installer begins changing system or workspace state.
- Desired quality: Dependency installation is predictable and produces an actionable early diagnostic when PATH selects an unsupported interpreter.
- Rationale: PATH precedence can make a tool execute with a different interpreter than the script author expects, producing an opaque failure after installation has begun. No exact current GCC API evidence was found for this project-specific tool chain, so the card is a narrow review question rather than proof that every Python-dependent command requires a new check.
- Scope: Setup or installation shell scripts that invoke a Python-dependent tool through ambient PATH before performing mutating work.
- Applies by paths: `build-script/**/*install*.sh`, `build-script/install-requirments.sh`
- Applies by languages: `shell`
- Applies by ir: `NONE`
- Applies by keywords: `PATH`, `hip`, `python3`
- Applies by change_kinds: `build`, `script`
- Checks:
  - Trace how the script resolves the installer executable and how that executable selects its Python interpreter, including shebang and environment-based resolution.
  - In a shell with a controlled PATH, resolve the executable and interpreter and query the interpreter version before the first mutating installation command.
  - Test one supported PATH layout and one layout that selects an unsupported interpreter; verify that the latter exits nonzero before making changes and reports the resolved path or version.
  - Skip an additional preflight when an absolute interpreter, isolated environment, or previously executed validation already proves the same condition.
- Counterexamples:
  - A tool invoked through an absolute interpreter path that was already version-checked needs no duplicate ambient-PATH validation.
  - An installer running inside a locked, validated virtual environment is not subject to the same interpreter-selection ambiguity.
  - A command with no Python dependency does not trigger this review question merely because the surrounding script also uses Python.
- Taste dimensions: `explicit_invariants`, `fail_fast_diagnostics`
- Source intents: `hgcc:57907:99866492_13614e52`

## `HG-EXP-3125087BB03AD2C8` - Dormant build commands must follow the current component layout

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Require the correction before the stanza is enabled or relied upon; while it remains dormant, track it as latent build debt rather than an executing failure.`.
- Judgment: Before enabling a dormant component-build stanza, resolve its working directory from the repository's current submodule layout and verify that the invoked build script exists and produces the intended component there.
- Reviewer intent: Align an optional component-build command's working directory with the repository's actual submodule layout before the command becomes active.
- Desired quality: Reliable, repository-layout-aware build automation.
- Rationale: A stale directory name remains harmless while commented out but becomes an operational failure when enabled, potentially invoking the wrong tree or omitting the intended component from the build.
- Scope: Optional plugin or submodule build stanzas in shell setup scripts. Frozen upstream source has no exact match, and the available authoritative material does not establish this repository-specific directory layout; the captured completion claim is therefore not independently verified.
- Applies by paths: `build-script/*.sh`, `build-script/build-setup.sh`
- Applies by languages: `shell`
- Applies by ir: `NONE`
- Applies by keywords: `hgcc-plugin`
- Applies by change_kinds: `build`, `script`
- Checks:
  - Resolve every path component used by the stanza against the proposed repository and submodule layout.
  - Verify that the invoked build script exists under the resolved component directory.
  - In a clean checkout with required submodules initialized, enable the stanza and confirm that it enters the intended directory and produces the expected component artifact.
  - Determine whether the stanza is executable in the current patch; if it remains commented, record the issue as a pre-enable defect rather than a current runtime failure.
- Counterexamples:
  - A tested compatibility link or wrapper intentionally preserves the older directory name.
  - The stanza remains unreachable and the patch does not propose enabling it; treating it as an active build regression would overstate the present effect.
- Taste dimensions: `repository_layout_fidelity`
- Source intents: `hgcc:62947:23e9748b_f583d3bf`
- Related cards: `HG-EXP-FA4FB8332A5D7B1F`

## `HG-EXP-31C0C97BBB948D1F` - Model a sole architecture exception explicitly

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory — a low-strength simplification nit, conditional on proving the one-exception policy and the handling of unknown inputs.`.
- Judgment: When exactly one accepted architecture needs special options and every other accepted architecture needs none, initialize the empty default explicitly and isolate the sole special case instead of naming an arbitrary non-special target.
- Reviewer intent: Encode architecture options around the actual policy boundary—one special target versus an explicit empty default—without implying unsupported distinctions among the other accepted targets.
- Desired quality: Minimal, initialized architecture-selection logic that communicates which target is exceptional.
- Rationale: An explicit default prevents stale or unset option state and avoids maintaining conditions that do not represent real policy differences. The simplification is unsafe if unknown architectures reach the branch or another architecture needs distinct options.
- Scope: Architecture-option assignment in shell build wrappers where callers or prior validation establish a closed accepted set and one architecture is the only option-bearing exception.
- Applies by paths: `build-script/*.sh`, `build-script/build-gcc.sh`
- Applies by languages: `shell`
- Applies by ir: `CONFIGURE`
- Applies by keywords: `ARCH`, `x86_64`, `--with-arch`, `--with-tune`
- Applies by change_kinds: `build`, `script`, `implementation`
- Checks:
  - Enumerate every architecture value that can reach the option assignment and map each value to its required configure arguments.
  - Verify that exactly one accepted architecture needs the special options and that all other accepted values require an explicitly empty option set.
  - Invoke the wrapper for the special architecture and at least one accepted non-special architecture, capturing the resulting configure arguments and checking that no prior value leaks between paths.
  - Trace validation of unknown architecture values and confirm they are rejected elsewhere rather than silently absorbed by the default.
- Counterexamples:
  - Two or more architectures require different target or tuning options, so a single special-case branch cannot express the policy.
  - Unknown architectures are valid inputs to this location and must be rejected rather than treated as ordinary empty-option cases.
  - Unset and explicitly empty option variables have observably different behavior in later shell expansion.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:60902:bd0a5869_2d0c4579`
- Related cards: `HG-EXP-19F458E526B92E5E`, `HG-EXP-3F7745CBC372B10E`, `HG-EXP-52BABD0DEC3E292A`

## `HG-EXP-3F7745CBC372B10E` - Fail before building an unsupported configuration

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `recommended — request the failure path when fallthrough can reach later build work; retain advisory strength where earlier validation makes the path unreachable.`.
- Judgment: A build-script dispatch over a closed supported set should terminate with a direct diagnostic for every unmatched value before configuration or build steps can run, unless a generic fallback is explicitly supported and tested.
- Reviewer intent: Prevent an unmatched architecture from falling through to later build steps by making the unsupported-input path direct, diagnostic, and nonzero.
- Desired quality: Fail-fast, deterministic build behavior whose diagnostic identifies the actual configuration error.
- Rationale: Falling through after no configuration branch ran can build against an unconfigured or stale directory, producing misleading failures or unintended artifacts far from the invalid input.
- Scope: Closed architecture dispatches in shell build wrappers that select mutually exclusive configuration flows and have no valid generic path.
- Applies by paths: `build-script/*.sh`, `build-script/build-setup.sh`
- Applies by languages: `shell`
- Applies by ir: `CONFIGURE`
- Applies by keywords: `ARCH`, `configure`, `exit`
- Applies by change_kinds: `build`, `script`, `implementation`
- Checks:
  - Enumerate the supported architecture values and verify that each dispatch path either completes the intended configuration or exits nonzero.
  - Invoke the script with an unsupported value and, if unset input is possible, with no value; confirm it exits before configure or make and reports the rejected architecture.
  - Repeat the unsupported-input check in a directory containing stale build artifacts to prove that no downstream build command runs.
  - Determine whether a generic configuration path is documented and tested before requiring a rejecting fallback.
- Counterexamples:
  - A documented and tested generic configuration intentionally handles every architecture not matched by a specialized branch.
  - An outer parser makes unmatched values unreachable and the local dispatch cannot be invoked independently with unchecked input.
  - The dispatch is intentionally extensible and delegates unknown values to another component that performs authoritative validation.
- Taste dimensions: `deterministic_configuration`
- Source intents: `hgcc:60902:d290f892_bae5fb87`
- Related cards: `HG-EXP-19F458E526B92E5E`, `HG-EXP-31C0C97BBB948D1F`, `HG-EXP-4EB8D3C9FCF96D7B`, `HG-EXP-52BABD0DEC3E292A`

## `HG-EXP-408DAECB85C2C926` - Gate target-specific options by compiler capability

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required compatibility correction`.
- Judgment: Before adding a target-specific compiler option, require both the relevant target condition and evidence that the selected compiler accepts the option, unless the supported-version floor already guarantees support.
- Reviewer intent: Keep plugin builds portable by ensuring that a target-specific option is emitted only when both the target and selected compiler support it.
- Desired quality: Portable and deterministic builds across the supported compiler matrix.
- Rationale: An architecture check can succeed while an older compiler still rejects the option, turning an intended target optimization into a configuration or compilation failure.
- Scope: Plugin CMake changes that add a target-specific architecture option near a compiler-support boundary.
- Applies by paths: `plugin/hgfortran/CMakeLists.txt`, `plugin/**/CMakeLists.txt`
- Applies by languages: `cmake`
- Applies by ir: `CONFIGURE`, `TARGET`
- Applies by keywords: `-march=znver1`
- Applies by change_kinds: `build`, `option`
- Checks:
  - Find the project's minimum supported compiler version or an existing capability probe and determine whether it guarantees acceptance of the exact option.
  - Configure and compile with the oldest supported compiler on the matching architecture; verify that an unsupported option is omitted or rejected during configuration rather than during the build.
  - Configure with a supporting compiler on both matching and nonmatching targets and inspect the compile commands to verify that the option appears only in the supported combination.
- Counterexamples:
  - A documented minimum compiler version newer than the option's introduction makes a separate version guard redundant.
  - A successful capability probe for the exact option already establishes support, so adding a second numeric version test can create unnecessary or divergent logic.
- Taste dimensions: `deterministic_configuration`, `portable_builds`
- Source intents: `hgcc:60772:37555a1a_8f0d9e29`
- Related cards: `HG-EXP-45D3A9F3F706C633`, `HG-EXP-8A337026B4A39308`

## `HG-EXP-45D3A9F3F706C633` - Check compiler-tree completeness before adding C++ include directories

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `advisory review question: request confirmation of compiler-tree completeness and reproduction before treating the include-directory option as necessary; this evidence does not require a particular fix.`.
- Judgment: When a standalone plugin build reports missing C++ headers and CMAKE_CXX_STANDARD_INCLUDE_DIRECTORIES is proposed, compare the failure with the consumed compiler build tree intact and with required headers absent before attributing it to include discovery.
- Reviewer intent: Distinguish an incomplete compiler build tree from a possible CMake include-discovery problem before applying the proposed include-directory option.
- Desired quality: A CMake include-path change justified by reproduced behavior and the observed state of the compiler build tree.
- Rationale: An explicit include directory can conceal missing prerequisite headers, while a successful build with one intact tree does not rule out a separate environment-specific discovery problem. The reviewed exchange left those explanations unresolved and did not demonstrate a CMake change.
- Scope: Standalone plugin build changes that propose CMake standard include directories after missing-header reports while consuming headers from a compiler build tree.
- Applies by paths: `/PATCHSET_LEVEL`, `**/CMakeLists.txt`, `**/build*.sh`
- Applies by languages: `cmake`, `shell`
- Applies by ir: `CONFIGURE`
- Applies by keywords: `CMAKE_CXX_STANDARD_INCLUDE_DIRECTORIES`
- Applies by change_kinds: `build`, `option`
- Checks:
  - Inspect the build invocation and CMake changes for the proposed standard-include-directory option and identify which compiler build tree the plugin consumes.
  - Repeat the standalone build with that tree intact, keeping this result distinct from a build performed after its headers are removed.
  - If the available reproduction covers only a tree with missing headers, leave the include-discovery diagnosis open rather than treating the proposed option as necessary.
- Counterexamples:
  - The missing-header error occurs only after headers are removed from the compiler build tree; that result alone does not establish an include-discovery defect in an intact tree.
  - The failure is reproduced with the compiler tree intact; tree completeness no longer answers the question, so the proposed include discovery must be evaluated rather than dismissed.
  - A build change alters ordinary compiler flags without touching C++ include discovery or consuming compiler-build headers.
- Taste dimensions: `diagnose_before_workaround`, `evidence_proportionality`
- Source intents: `hgcc-plugin:62760:9666ec51_3e4d7b78`
- Related cards: `HG-EXP-408DAECB85C2C926`

## `HG-EXP-474F9348CD407A80` - Make operation gating match its configuration contract

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory design and configuration clarification; implementation change is required only if option-driven selection remains part of the intended interface.`.
- Judgment: If an option is advertised as selecting pass operations, the value reaching pass execution must determine the enabled set; a fixed mask is acceptable only as an explicit fixed policy with documented support or performance rationale, not as hidden option behavior.
- Reviewer intent: Make claimed pass configurability agree with the policy that actually selects operations while keeping performance exclusions deliberate.
- Desired quality: Operation gating is transparent, testable, and traceable either to user configuration or to an explicit performance-qualified fixed policy.
- Rationale: A local constant can silently override the apparent configuration interface, while blindly enabling poorly qualified operations can regress generated-code performance. The historical discussion supplied a performance explanation but demonstrated no code or contract change, and the frozen upstream snapshot found no exact API hit, so review must first determine which policy is intended.
- Scope: Plugin-pass operation selection implemented with a bitmask where a user-facing option and a performance-qualified fixed policy are both plausible designs.
- Applies by paths: `hccx/elunswitch.cc`, `**/*.cc`
- Applies by languages: `c++`, `gcc-option`
- Applies by ir: `CONFIGURE`
- Applies by keywords: `mask`
- Applies by change_kinds: `implementation`, `option`
- Checks:
  - Trace option parsing, storage, and use through pass execution and verify whether the resulting value actually determines the enabled operation set.
  - Decode every constant mask in the changed gating path and map each bit to a supported operation.
  - Exercise at least two materially different option values and inspect pass diagnostics or output to confirm that the enabled set changes as documented.
  - For deliberately excluded operations, locate benchmark, cost-model, target-support, or regression evidence and ensure the fixed policy is documented as such.
  - Compare option documentation and tests with execution behavior so neither promises configurability that the implementation ignores.
- Counterexamples:
  - A deployment intentionally exposes no operation-selection option and documents a fixed mask supported by current performance evidence.
  - The option controls a different pass property and never claims to select operations.
  - A target hook or cost model selects operations dynamically, and the apparent constant is only a validated fallback for an unsupported target.
- Taste dimensions: `deterministic_configuration`, `evidence_for_cost_decisions`
- Source intents: `hgcc-plugin:63272:ee951500_01d136c8`
- Related cards: `HG-EXP-025A192B4F01832E`, `HG-EXP-63AD4DF3D0B940B3`

## `HG-EXP-47B0FA87CC5BCA83` - Make generated helper linkage partition-safe

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required_when_multi_emission_is_possible`.
- Judgment: If an externally visible generated helper can be emitted with the same symbol from more than one compilation unit or LTO partition, establish coalescible linkage or otherwise guarantee unique or single emission before accepting it.
- Reviewer intent: Prevent duplicate strong definitions when equivalent compiler-generated helpers can be emitted independently.
- Desired quality: Externally visible generated symbols with an explicit single-emission, unique-identity, or coalescing contract.
- Rationale: Parallel LTO transformation partitions make repeated emission a credible boundary, but verification found no exact current-source API hit for the historical mechanism. The evidence therefore supports checking symbol identity and linkage, not universally prescribing COMDAT for every generated helper.
- Scope: Generated public helper functions whose emission can occur independently in multiple LTO or compilation partitions.
- Applies by paths: `**/*lto*.cc`, `hcc1/*.cc`, `hcc1/lsm-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `LTO`
- Applies by keywords: `COMDAT`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Enumerate every compilation or LTO stage and partition that can execute the helper generator.
  - Compare the emitted symbol names, visibility, linkage, and bodies across those emission sites.
  - Verify either that only one definition can be emitted, that names are unique, or that equivalent definitions are legally coalesced.
  - Link a test that exercises multiple emitting units or partitions and check for duplicate symbols and unintended body differences.
- Counterexamples:
  - The helper has internal linkage or a partition-unique name.
  - A globally serialized generation stage proves that exactly one definition is emitted.
  - Multiple same-named definitions are not equivalent and therefore must not be coalesced.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63087:064844c6_14d6abd2`
- Related cards: `HG-EXP-263C635A9C6DB101`

## `HG-EXP-4EB8D3C9FCF96D7B` - Exit at a Failed Compiler Build-Directory Check

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Must-fix when the absent-directory branch otherwise falls directly into commands that depend on that directory; otherwise first establish that the directory is mandatory.`.
- Judgment: When a shell build script detects that its compiler build directory is absent and subsequent commands depend on that directory, terminate nonzero at the failed check.
- Reviewer intent: Apply the script's local nonzero failure behavior to a missing compiler build-directory check before dependent commands run.
- Desired quality: An absent compiler build directory produces an immediate, reliable failure before directory-dependent lookups or commands execute.
- Rationale: In the supplied script, the negative branch emits a message and then falls through to operations derived from the missing directory, while neighboring invalid-input branches terminate nonzero. This supports fail-fast handling for that specific directory-dependent patch shape. The reported correction is not visible in the supplied revision, and the evidence does not establish a rule for arbitrary artifacts or all build scripts.
- Scope: Shell build scripts that test for a compiler build directory immediately before reading files or invoking tools derived from that directory.
- Applies by paths: `build-script/*.sh`, `build-script/build-plugin.sh`
- Applies by languages: `shell`
- Applies by ir: `NONE`
- Applies by keywords: `exit`
- Applies by change_kinds: `build`, `script`
- Checks:
  - Trace the missing-directory branch to the first directory-derived file lookup or command and verify that a nonzero exit occurs before it.
  - Invoke the script with the compiler build directory absent, capture the status, and confirm that no dependent lookup or build command runs.
  - Invoke the script with a valid compiler build directory and confirm that the normal build path remains reachable.
  - Compare the branch with neighboring invalid-input handling for local consistency without generalizing that convention beyond the reviewed script shape.
- Counterexamples:
  - The directory is optional and no command reached after the check requires it.
  - The script creates, fetches, or selects a fallback directory and verifies that recovery before continuing.
  - The check intentionally controls an optional feature whose disabled path remains valid without the directory.
- Taste dimensions: `causal_repair`, `local_consistency`
- Source intents: `hgcc-plugin:63087:708cbef0_3c147fa7`
- Related cards: `HG-EXP-3C8C8C36DF62AB2F`, `HG-EXP-3F7745CBC372B10E`, `HG-EXP-FA4FB8332A5D7B1F`

## `HG-EXP-52BABD0DEC3E292A` - Extract only semantically shared build options

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `advisory — suggest extraction when equivalence and drift risk are demonstrated; do not require it merely to eliminate textual repetition.`.
- Judgment: When option sequences are identical in meaning, value, order, and shell expansion across several build variants, define the shared sequence once and keep only genuine variant deltas in each branch.
- Reviewer intent: Make stable build policy visible by separating common configure arguments from architecture- or mode-specific deltas without changing the constructed command.
- Desired quality: Synchronized, reviewable build configuration with explicit variant differences and preserved shell semantics.
- Rationale: Duplicated option lists can drift independently and obscure the few differences reviewers need to inspect. Extraction is justified only after confirming that variable expansion, quoting, empty values, and argument order remain equivalent.
- Scope: Refactors of repeated configure argument lists in shell build wrappers across architecture or release/debug branches, limited to sequences whose command-line semantics are demonstrably equivalent.
- Applies by paths: `build-script/*.sh`, `build-script/build-setup.sh`
- Applies by languages: `shell`
- Applies by ir: `CONFIGURE`
- Applies by keywords: `configure`
- Applies by change_kinds: `build`, `script`, `implementation`
- Checks:
  - Capture the effective ordered configure arguments for every affected architecture and mode before the refactor, then diff the variants to identify genuinely common arguments.
  - Capture the same arguments after extraction and compare each branch with its pre-change form, including quoting, word splitting, empty values, and ordering.
  - Verify that every intended branch consumes the shared definition while each architecture- or mode-specific option remains local to its branch.
  - Run the interpreter's syntax-check mode on the modified script.
- Counterexamples:
  - Two option lists look similar but use different quoting, ordering, values, or expansion semantics; combining them could change the configure invocation.
  - An option is intentionally repeated because the branches represent independently evolving policies rather than one shared invariant.
  - A short one-off repetition has no demonstrated drift or reviewability cost and an abstraction would hide rather than clarify policy.
- Taste dimensions: `deterministic_configuration`, `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:60902:4675617b_d668ac7c`
- Related cards: `HG-EXP-19F458E526B92E5E`, `HG-EXP-31C0C97BBB948D1F`, `HG-EXP-3F7745CBC372B10E`

## `HG-EXP-5FCFCEE6CB0863CF` - Make compiler build identity traceable

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Corrective recommendation with flexibility to use any equivalent traceability mechanism.`.
- Judgment: When version metadata identifies compiler builds, include release or build identity plus abbreviated revision provenance, unless another immutable identifier provides equivalent traceability.
- Reviewer intent: Protect the ability to connect a compiler artifact to both its base release and the source revision that produced it.
- Desired quality: Compiler build identities that distinguish artifacts and resolve to reproducible source revisions.
- Rationale: Release-only or generic values can make distinct artifacts indistinguishable and prevent failures from being mapped to the correct source. The current-source record found no exact upstream counterpart and does not establish a universal GCC version format or confirm the user-visible surface of the metadata.
- Scope: Downstream compiler build metadata whose value participates in artifact or compiler identity. The no-exact-hit current-source result limits this to the evidenced build shape rather than an upstream GCC requirement.
- Applies by paths: `build-script/VERSION`, `**/VERSION`
- Applies by languages: `text`
- Applies by ir: `NONE`
- Applies by keywords: `VERSION`
- Applies by change_kinds: `build`
- Checks:
  - Trace each changed version value through the build scripts to every artifact name, diagnostic, or metadata field that consumes it.
  - Produce or calculate identities for two source revisions of the same base release and verify that the resulting identities differ.
  - Resolve the emitted identity back to a unique source revision using shipped metadata or build records; request additional provenance if that lookup is ambiguous.
- Counterexamples:
  - An immutable external build identifier is always shipped with the artifact and already maps uniquely to the source revision.
  - The value is a product-level semantic version with an independently documented contract and is not used to distinguish individual compiler builds.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:62357:47431aca_733973e1`
- Related cards: `HG-EXP-0FC817905B6C585E`, `HG-EXP-65911DF37B5AD685`, `HG-EXP-7B9210A2A9085937`

## `HG-EXP-63AD4DF3D0B940B3` - Keep Unapproved New Plugin Transformations Opt-In

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `A substantive rollout requirement only while documented policy is opt-in or default-on operation lacks explicit approval; an approved policy transition with appropriate evidence, tests, and documentation supersedes it.`.
- Judgment: While a new or experimental plugin transformation is governed by an opt-in rollout policy or lacks default-on approval, keep it disabled by default and require an explicit positive enable choice so omitting the option cannot execute it.
- Reviewer intent: Prevent a new or experimental compiler-plugin pass from silently changing existing builds before default-on behavior has been deliberately approved.
- Desired quality: Safe, explicit, deterministic, and discoverable rollout whose option name, polarity, default, documentation, and pass gate agree.
- Rationale: Implicit activation can unexpectedly affect correctness, generated code, compile time, runtime performance, or exposure to immature behavior. A positive option with a false default makes activation deliberate and avoids confusing negative polarity. Current evidence does not verify a project-wide option policy, so the requirement is conditional on the documented rollout policy or absence of explicit default-on approval.
- Scope: Registration and activation changes for new or experimental compiler-plugin passes when the subsystem documents opt-in rollout or default-on operation has not been explicitly approved. Established passes, reviewed policy transitions, mandatory fixes, and intentionally default-on configuration mechanisms are excluded.
- Applies by paths: `plugin/**/plugin-with-passes.cc`, `plugin/hcc1/plugin-with-passes.cc`
- Applies by languages: `c++`, `gcc-option`
- Applies by ir: `CONFIGURE`, `IPA`
- Applies by keywords: `disable-ipa-lu-data-layout`, `enable-ipa-lu-data-layout`, `tree-rap`
- Applies by change_kinds: `implementation`, `option`
- Checks:
  - Trace the configuration input from parsing or initialization through pass registration, its gate, and the execution path, recording whether omission executes the transformation.
  - Run the smallest detecting test with the option omitted and verify that the pass does not execute and baseline behavior is preserved.
  - Run the same test with the positive enable option and inspect pass dumps or output to confirm that the pass executes and produces its intended observable effect.
  - Inspect option documentation, help text, defaults, and precedence so every supported configuration path agrees on the default-off state.
  - Add or inspect tests for disabled and enabled modes, including an explicit disable when the configuration syntax supports one.
  - Check the option name and Boolean tests for double negation or a default whose behavior contradicts the rollout policy.
- Counterexamples:
  - An established pass already belongs to the supported default pipeline and the patch does not change its activation policy.
  - Maintainers may deliberately adopt default-on rollout with compatibility, correctness, and performance evidence plus updated tests and documentation.
  - A mandatory correctness or security fix that cannot safely remain optional requires a different activation decision.
  - A mature pass with an explicitly approved default-on policy may retain a disable option for rollback.
  - A configuration mechanism whose documented semantics are intentionally default-on need not be converted to an opt-in model.
- Taste dimensions: `deterministic_configuration`, `evidence_for_cost_decisions`, `explicit_invariants`
- Source intents: `hgcc:59504:fd0f633d_54b92756`, `hgcc:60135:0ed63545_0af90e8f`
- Related cards: `HG-EXP-025A192B4F01832E`, `HG-EXP-474F9348CD407A80`, `HG-EXP-DA2B27D9E0C3DFDB`, `HG-EXP-ECBAEBD959A4BEE8`

## `HG-EXP-65911DF37B5AD685` - Validate composite version metadata through its consumers

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `evidence-seeking verification request; no alternative format is required if operational support is demonstrated`.
- Judgment: Before accepting a composite version value containing release, build, revision, or whitespace-separated data, trace the exact bytes through every consumer and validate both the build and rendered compiler-version output. A support assertion without commands or observed output is insufficient evidence.
- Reviewer intent: Obtain reproducible evidence that composite compiler provenance metadata survives parsing, quoting, configuration, and version rendering exactly as intended.
- Desired quality: Operationally compatible, deterministic, and correctly rendered compiler identification.
- Rationale: Whitespace, tokenization, and quoting can change configuration arguments or produce malformed provenance. Current GCC evidence shows compiler_version being treated as truncated at the first space in one driver path, demonstrating that whitespace can be semantic, but it does not validate the historical version-file-to-pkgversion consumer chain end to end.
- Scope: Build-script version metadata whose complete first line is consumed as compiler_version and interpolated into compiler package-version reporting.
- Applies by paths: `build-script/*VERSION*`, `build-script/VERSION`
- Applies by languages: `text`
- Applies by ir: `CONFIGURE`
- Applies by keywords: `compiler_version`, `--with-pkgversion`
- Applies by change_kinds: `build`
- Checks:
  - Inspect each reader of the version file and determine whether it consumes the full line, the first token, or a transformed value.
  - Trace shell quoting and interpolation into --with-pkgversion or any equivalent configuration argument.
  - Configure and build with the exact proposed value, retaining the command or log that shows how the metadata was passed.
  - Capture the resulting compiler version output and compare the release, build, revision, whitespace, and ordering with the expected string.
  - Repeat parsing checks with shell tracing or an equivalent observable method when word splitting could alter argument boundaries.
- Counterexamples:
  - A version file with different consumers does not inherit this format concern merely because it has the same basename.
  - When an automated end-to-end test and captured output establish the exact intended rendering, the evidence request is satisfied and does not justify prescribing a different format.
- Taste dimensions: `deterministic_configuration`, `explicit_invariants`
- Source intents: `hgcc:62357:3571867e_e4668021`
- Related cards: `HG-EXP-0FC817905B6C585E`, `HG-EXP-5FCFCEE6CB0863CF`, `HG-EXP-75A89CA84FFC6781`, `HG-EXP-FB871E8870C16350`

## `HG-EXP-6774E0CEB7F51548` - Declare the Interpreter Contract for Directly Executed Scripts

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Nit-level consistency request with a concrete direct-execution failure mode.`.
- Judgment: A directly executed packaging script that depends on Bash syntax should declare Bash in its shebang, and companion scripts with the same invocation model should be checked together.
- Reviewer intent: Make the interpreter required by directly invoked packaging scripts explicit and keep that contract consistent across companion scripts.
- Desired quality: Predictable script execution under an interpreter compatible with the script's syntax and invocation model.
- Rationale: Without a shebang, direct process execution can fail or select an incompatible fallback shell, but sourced files and explicitly interpreted scripts have different contracts. The request was recorded as a nit and the supplied later snapshot did not demonstrate the shebang. The frozen upstream search found no exact API, while the cited checklist supports only general completeness and local consistency, so the lesson remains case-specific.
- Scope: Executable packaging shell scripts intended for direct invocation and using Bash-dependent syntax; excludes sourced fragments and deliberately POSIX-compatible scripts.
- Applies by paths: `build-script/pack-deb.sh`, `**/pack-*.sh`
- Applies by languages: `shell`
- Applies by ir: `NONE`
- Applies by keywords: `bash`
- Applies by change_kinds: `build`, `file_mode`, `new_file`, `script`
- Checks:
  - Inspect executable bits and call sites for every affected packaging script; classify each as directly executed, explicitly interpreted, or sourced.
  - For each directly executed Bash-dependent script, inspect the first line for a Bash shebang and run bash -n on the file.
  - Apply the same invocation and syntax check to companion packaging scripts changed or invoked together, and verify that the declared interpreter supports every construct used.
- Counterexamples:
  - A sourced-only shell fragment inherits its caller's interpreter and need not carry a shebang.
  - A deliberately POSIX-compatible directly executed script may correctly declare sh instead of Bash.
  - A non-executable script always invoked as bash script-name already receives an explicit interpreter, although local convention may still prefer a shebang.
- Taste dimensions: `complete_migrations`, `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:57561:a818373e_c43a5b8b`
- Related cards: `HG-EXP-E1B20CF03626A35B`

## `HG-EXP-6F38D2D61449E06B` - Remove unswitch tuning from branch-free parallelization tests

- Lifecycle: `active`; kind: `smell`; generality: `subsystem`; enforcement: `Recommended cleanup once source inspection confirms the branch-free loop shape; the broader sibling audit remains a review question applied case by case.`.
- Judgment: In an auto-loop-parallelization test whose loop body has no in-loop conditional, remove the unswitch-specific parameter and inspect sibling tests for the same branch-free shape.
- Reviewer intent: Keep auto-loop-parallelization test directives from implying an unswitching dependency when the tested loop has no in-loop conditional, and inspect sibling tests for the same copied setting.
- Desired quality: Focused auto-loop-parallelization tests do not carry an unswitch-specific parameter when their loop body contains no conditional for unswitching to act on.
- Rationale: The supplied tests place the same unswitching parameter on straight-line reduction loops, and the reviewer treated the absence of an in-loop conditional as sufficient reason to remove it. This evidence supports that narrow construct-based cleanup and a sibling audit, not a rule for every nonstandard option or a mandatory controlled comparison. The generic testsuite records do not establish project-specific unswitch behavior, and current-source verification found no exact match.
- Scope: Auto-loop-parallelization C tests whose directives contain an unswitch-specific parameter while the tested loop body has no in-loop conditional; the sibling audit is limited to that same patch shape.
- Applies by paths: `plugin/testsuite/gcc.dg/hcc1/alp/auto-loop-parallelize-*.c`
- Applies by languages: `c`, `gcc-option`
- Applies by ir: `LOOP`, `TESTSUITE`
- Applies by keywords: `dg-options`, `max-unswitch-insns`
- Applies by change_kinds: `option`, `test`
- Checks:
  - Locate the unswitch-specific parameter in the changed auto-loop-parallelization test directives.
  - Inspect the tested loop body for an in-loop conditional that could be unswitched.
  - When no such conditional exists, request removal based on that source shape without making a controlled comparison a prerequisite.
  - Search sibling tests in the same class for the parameter and inspect each loop for the same branch-free shape before requesting analogous cleanup.
  - Reopen the updated diff to verify removal; an acknowledgment alone does not demonstrate that the parameter changed.
- Counterexamples:
  - A test with an in-loop conditional that intentionally covers an unswitching interaction is outside this branch-free cleanup boundary.
  - A sibling test with a different loop shape must be inspected rather than included in a mechanical removal.
  - Another nonstandard option in the same directive is not covered by this lesson and requires its own evidenced relevance analysis.
- Taste dimensions: `deterministic_configuration`, `focused_patches`
- Source intents: `hgcc:60141:08b3d88b_32bd68fc`, `hgcc:60141:7ec79e4d_959d9ef2`
- Related cards: `HG-EXP-19E3AB87509831F1`, `HG-EXP-57847DF13DF08E0E`, `HG-EXP-E01DD7A43767E587`, `HG-EXP-ECEC045B6516A673`, `HG-EXP-FDD6036F6610EDA9`

## `HG-EXP-72DEB2636DB2021C` - Name a feature switch for its actual behavior boundary

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Requested naming cleanup before broader exposure, subject to evidence of public compatibility or genuinely broader semantics.`.
- Judgment: A feature switch should name the precise exception it controls rather than an adjacent or broader optimization concept.
- Reviewer intent: Give the control for a volatile-address exception a name that identifies exactly what behavior it enables.
- Desired quality: Configuration names that remain accurate, searchable, and difficult to confuse with broader optimization behavior.
- Rationale: A vague flag name makes configuration, documentation, and later maintenance error-prone because readers cannot infer which safety boundary it changes. The supplied current-source evidence found no exact historical flag hit, so this is a narrow naming judgment rather than a claim about an extant option.
- Scope: New or not-yet-established controls for volatile-address combination in a Tree-SSA replacement pass; not a general mandate to rename unrelated options.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-ter.cc`
- Applies by languages: `c++`, `gcc-option`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `flag_enhance_expand`
- Applies by change_kinds: `option`, `rename`
- Checks:
  - Trace the flag declaration and every reference, then summarize in one sentence the exact behavior enabled by the gate.
  - Compare that behavior summary with the option name, help text, documentation, and tests; require all four to describe the same boundary.
  - Search the patch for the old and proposed spellings and verify that no generated flag reference or documentation entry is left inconsistent.
- Counterexamples:
  - A broader name is appropriate when one option intentionally and demonstrably controls several related expansion behaviors.
  - Renaming an established public option may be unjustified when compatibility costs exceed the clarity gain and an alias or documentation correction resolves the ambiguity.
- Taste dimensions: `deterministic_configuration`, `ownership_clarity`
- Source intents: `hgcc:63352:69afa741_c05e2aee`
- Related cards: `HG-EXP-82DB6874D71A2196`, `HG-EXP-A5C2CE0B42E9A8B1`

## `HG-EXP-7B9210A2A9085937` - Namespace coexisting toolchain outputs by producer

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Request correction when planned or existing producers can resolve to the same output namespace; treat reserved future namespaces as advisory and do not require an extra token when isolation is already enforced.`.
- Judgment: When multiple compiler producers or variants can share an installation parent or workspace, derive their installation, build, log, cache, and staging namespaces from producer or variant identity as well as configuration; an additional token is unnecessary when a parent, enforced workspace root, or collision-safe key already provides unambiguous isolation.
- Reviewer intent: Prevent installation, build, artifact, and log paths for distinct compiler producers or variants from colliding or losing provenance when they coexist.
- Desired quality: Collision-resistant output namespaces whose paths identify their producer or variant and remain deterministic across build modes.
- Rationale: Paths keyed only by version or build mode can let distinct toolchains overwrite, mix, or misattribute artifacts and logs. Renaming without updating consumers can also cause stale outputs to be silently reused, while adding another namespace to an already isolated single-producer workflow creates churn without protecting this boundary.
- Scope: Shell build orchestration for GCC-family compiler producers or variants whose installations, build trees, artifacts, or logs may coexist under one parent or workspace.
- Applies by paths: `build-script/**/*.sh`, `build-script/*.sh`, `build-script/build-setup.sh`
- Applies by languages: `shell`
- Applies by ir: `CONFIGURE`, `NONE`
- Applies by keywords: `BUILD_TYPE`, `GCC_VERSION`, `build_type`
- Applies by change_kinds: `build`, `rename`, `script`
- Checks:
  - Enumerate every compiler producer or variant and every installation, build, log, cache, and staging path expression it can use for the same version and build mode.
  - Expand and normalize those expressions for at least two variants using the same configuration, then assert that their paths are distinct.
  - Inspect the complete parent-directory and workspace layout before requesting another token, recording whether an existing parent or enforced root already supplies the variant namespace.
  - Install, build, or dry-run two variants sequentially in one isolated workspace and verify that neither overwrites or mixes the other's artifacts and logs and that consumers select the intended toolchain.
  - Confirm that each resulting path identifies its producer or variant without requiring inspection of file contents.
  - Search cleanup, resume, log-collection, packaging, and other consumers for any renamed directory and verify that none still targets the old namespace.
  - Determine whether existing directories need an explicit migration or rejection path so stale artifacts cannot be silently reused.
- Counterexamples:
  - Each variant is installed below a distinct parent directory whose name already provides unambiguous provenance.
  - The build system creates only one compiler variant and its installation root cannot be shared with another producer.
  - A generic directory name is not a collision when the workflow genuinely contains only the generic upstream producer and the directory is documented as its output.
  - A shared content-addressed cache with explicit producer metadata and collision-safe keys does not require producer names in its top-level directory.
  - Variant-specific workspace roots that are enforced before directory naming already prevent collisions and do not require another variant token.
  - Renaming an already isolated single-variant build tree without a demonstrated collision adds churn without protecting this boundary.
- Taste dimensions: `deterministic_configuration`, `explicit_invariants`, `ownership_clarity`
- Source intents: `hgcc:57561:102c15a5_8d6a8fe4`, `hgcc:57907:d0e9ae00_038f0644`, `hgcc:62357:e0e063f4_28de0810`
- Related cards: `HG-EXP-5FCFCEE6CB0863CF`, `HG-EXP-E870A52B72000D7D`, `HG-EXP-F587250B8B35108F`

## `HG-EXP-8187B7040DDAC04F` - Make a Known Required Encoding Prefix Explicit

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required`.
- Judgment: When an x86 machine-description pattern's real encoding requires a prefix that is not reliably derived by an iterator, constraint, or established default, encode that prefix explicitly in the pattern's attributes.
- Reviewer intent: Keep instruction metadata aligned with the real encoding when a required prefix cannot safely be inferred.
- Desired quality: Each affected instruction form has complete machine-description attributes that reliably describe its encoding.
- Rationale: Relying on an unsuitable default can leave backend consumers with metadata inconsistent with the instruction actually emitted. Explicit metadata is warranted only after the required encoding and the absence of reliable derivation have both been established.
- Scope: Changed x86 machine-description instruction forms for which the required prefix is independently known and implicit selection is unsafe. The available review evidence does not identify the required value or show the resulting edit. The cited current-source match is an unrelated AArch64 define_insn occurrence and does not verify the x86 pattern, its defaults, or its prefix contract.
- Applies by paths: `gcc/config/i386/sse.md`, `gcc/config/i386/*.md`
- Applies by languages: `text`
- Applies by ir: `RTL`, `TARGET`
- Applies by keywords: `define_insn`, `prefix`, `mask_name`
- Applies by change_kinds: `implementation`
- Checks:
  - Derive the required prefix for every output alternative from the instruction encoding rather than from a neighboring pattern alone.
  - Trace iterator expansion, operand constraints, and attribute defaults and determine whether they select the correct prefix for every affected mode.
  - If derivation is incomplete or ambiguous, add an explicit prefix attribute to each affected form and inspect the resulting generated assembly.
  - Run the target tests that exercise the changed modes and verify that no alternative selects a different encoding unexpectedly.
- Counterexamples:
  - A shared iterator or established default that provably supplies the correct prefix for every alternative makes a duplicate explicit attribute unnecessary.
  - A lexically similar pattern with different operands or encoding alternatives is not sufficient evidence for copying its prefix value.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:60123:4fff5369_e1d4a6f6`
- Related cards: `HG-EXP-4EDB228AB70C9362`, `HG-EXP-932E05C13C4537E2`

## `HG-EXP-82DB6874D71A2196` - Ask whether an uncertain volatile substitution relaxation should be reversible

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Conditional review question: request upstream scrutiny or reversible exposure only when material uncertainty remains, not as an unconditional option requirement.`.
- Judgment: When an expression-substitution change newly admits selected volatile GIMPLE assignments, ask whether the evidence supports direct exposure or whether upstream scrutiny and a reversible gate, conservative default, or optimization-level boundary are warranted.
- Reviewer intent: Contain the exposure of a plausible but insufficiently characterized volatile expression-substitution relaxation while preserving conservative handling of other volatile operations.
- Desired quality: A precisely bounded transformation whose earlier eligibility behavior can be recovered while material semantic or deployment uncertainty remains.
- Rationale: The visible diff relaxes an existing volatile rejection for a subset of assignments. The review considered the idea plausible but raised possible unanticipated effects, sought upstream input, and discussed an option or optimization-level gate. The supplied evidence records only that discussion and an intention to add a control; it does not establish an implemented gate, its default, its enablement policy, or validation results. The transferable judgment is therefore a conditional rollout question, not an unconditional option requirement or a claim that reversibility was implemented.
- Scope: Tree-SSA expression-substitution changes that newly exempt a selected class of volatile assignments from an existing conservative rejection while their wider impact remains unresolved.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-ter.cc`
- Applies by languages: `c++`, `gcc-option`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `volatile`, `GIMPLE_ASSIGN`, `gimple_has_volatile_ops`, `mark_replaceable`
- Applies by change_kinds: `implementation`, `option`
- Checks:
  - Compare the old and new eligibility predicates and enumerate the volatile statement classes newly admitted by the diff.
  - Check targeted positive, negative, and boundary cases for the newly admitted assignments, including whether other volatile operations remain rejected as intended.
  - Inspect any supplied upstream disposition or semantic justification and distinguish unresolved discussion from authoritative support.
  - If a rollout control is proposed or claimed, trace its declaration, default, optimization-level enablement, documentation, and use in the eligibility decision.
  - When a control is present, verify that its conservative state restores the earlier eligibility boundary and that its permissive state admits only the intended cases.
- Counterexamples:
  - A refactor that changes no statement's substitution eligibility creates no new exposure requiring a rollout control.
  - Authoritative semantic support and adequate boundary testing may justify direct exposure without adding a new option.
  - A gate cannot make a semantically invalid transformation acceptable; unresolved legality must be addressed independently.
- Taste dimensions: `deterministic_configuration`
- Source intents: `hgcc:63352:4f594fae_f34b08e8`
- Related cards: `HG-EXP-34C69E7D8BE89C6E`, `HG-EXP-72DEB2636DB2021C`, `HG-EXP-A5C2CE0B42E9A8B1`

## `HG-EXP-8766C36BB218DA17` - Prove New Headers Are Necessary

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory cleanup question; request removal only after dependency and clean-build evidence establishes safety, and do not block on textual non-use alone.`.
- Judgment: When changed code appears not to use a newly added header, identify the dependency it supplies and remove it only after dependency-aware clean builds show that no direct, configuration-sensitive, or ordering-sensitive requirement remains.
- Reviewer intent: Keep C++ include lists minimal and truthful without removing direct, configuration-sensitive, or ordering-sensitive dependencies.
- Desired quality: A minimal include set that accurately reflects each translation unit's direct source and supported-build requirements.
- Rationale: Unnecessary headers increase coupling, preprocessing cost, and rebuild exposure, but textual non-use and compilation through incidental transitive includes do not prove redundancy. The available current-source records contain no exact hit for either reviewed include, so removal remains conditional on source-use and supported-build evidence.
- Scope: New headers in the reviewed plugin-implementation and vectorizer C++ translation-unit classes when the changed code appears not to use a facility supplied by the header.
- Applies by paths: `gcc/tree-vect-*.cc`, `gcc/tree-vect-stmts.cc`, `hcc1/**/*.cc`, `hcc1/ipa-linked-list-mempool-opt.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `#include`, `vec.h`, `vector`
- Applies by change_kinds: `build`, `implementation`
- Checks:
  - For every newly added include, map the translation unit's declarations, types, functions, macros, templates, and specializations to the headers that supply them.
  - Search the complete translation unit for actual uses of facilities supplied directly by the questioned header.
  - Remove the header in an isolated diff and perform clean builds of the affected target under the relevant generated-header, feature, and supported-configuration variants, recording any diagnostic difference.
  - Inspect include order and transitive dependencies so that one successful incremental build is not mistaken for proof of redundancy.
  - Retain a direct include when changed code uses its facilities; request removal only when both the dependency audit and clean builds establish that it has no required role.
- Counterexamples:
  - Keep a textually unused header when it supplies a required declaration, specialization, macro, feature definition, or ordering-sensitive configuration.
  - Do not remove a directly used header merely because another current header happens to include it transitively.
  - A successful incremental build that relies on an incidental transitive include is not sufficient evidence that the direct dependency is unnecessary.
- Taste dimensions: `minimal_dependencies`, `truthful_dependency_surface`
- Source intents: `hgcc-plugin:63925:634c0feb_7bc34882`, `hgcc:63226:98751f22_614e1e11`

## `HG-EXP-8A337026B4A39308` - Question library-wide optional-ISA flags when checks are local

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Raise as a compatibility review question and request justification or narrower scoping; this singleton does not support a blanket blocking rule.`.
- Judgment: When a CMake change adds an optional x86 ISA option to shared library compile flags but only selected functions are intended to check for or use that feature, ask whether the option should instead be scoped to those functions or their objects. A library-wide option needs an explicit library-wide CPU baseline.
- Reviewer intent: Align the scope of an optional x86 ISA compile option with the portion of a runtime library intended to depend on that feature.
- Desired quality: An explicit CPU-support contract and build-option scope no broader than the feature-dependent implementation.
- Rationale: The supplied diff applied an AVX-512 option through shared release and debug flags, while the review stated that feature checking was not uniform and suggested function-local treatment. The author reported removing the questioned option. This supports reviewing the mismatch between compile-option scope and intended feature use, but it does not establish emitted instruction behavior, a runtime failure, or the eventual implementation of localized dispatch.
- Scope: CMake changes that add an optional x86 ISA option to shared runtime-library flags where only selected implementations are intended to perform feature-specific work.
- Applies by paths: `**/CMakeLists.txt`
- Applies by languages: `cmake`
- Applies by ir: `CONFIGURE`, `TARGET`
- Applies by keywords: `-mavx512f`, `__builtin_cpu_supports`
- Applies by change_kinds: `build`, `option`
- Checks:
  - Trace the newly added ISA option through CMake variables and target properties, recording which targets, build modes, and source languages inherit it.
  - Compare that inheritance with the patch's stated minimum CPU baseline and any feature-selection logic included in the change.
  - If only selected implementations require the feature, verify that the diff scopes the option or attribute to those implementations and uses a matching selection condition; otherwise request a rationale for the library-wide baseline.
- Counterexamples:
  - A library-wide option is consistent when the documented deployment contract requires that ISA on every supported processor.
  - An ISA option already confined to a dedicated feature-specific object or target does not create the reviewed shared-option mismatch.
- Taste dimensions: `deterministic_configuration`, `explicit_invariants`
- Source intents: `hgcc-plugin:63087:9c0ea3f7_202b4e3b`
- Related cards: `HG-EXP-1946CB67F0DD2C71`, `HG-EXP-408DAECB85C2C926`

## `HG-EXP-911AC04FA98969EF` - Contain target-private dependencies in shared headers

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Requirement: request a change when a demonstrably multi-target header unconditionally exposes a target-private dependency.`.
- Judgment: When a plugin header is demonstrably compiled for multiple targets, an include owned by one target must either be moved into target-specific code or placed behind the same availability condition as every declaration and use that depends on it.
- Reviewer intent: Prevent a multi-target plugin header from exposing consumers to a dependency owned by only one target configuration.
- Desired quality: A shared plugin header whose dependencies remain available under every target configuration that compiles it.
- Rationale: An unconditional architecture-owned dependency can expose a shared header to paths, declarations, or macros unavailable in another target configuration. The source shows such a dependency and a concrete portability concern, but only a reply reports guarding it; neither the shown diff nor a non-owning-target build verifies that resolution.
- Scope: C++ plugin headers with demonstrated consumers in multiple target configurations when a patch adds a dependency owned by one target backend.
- Applies by paths: `**/include/**/*.h`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `i386`
- Applies by change_kinds: `build`, `implementation`, `interface`
- Checks:
  - Establish from build rules and include sites that the modified header is compiled by more than one target configuration before applying this as a requirement.
  - Inspect each added include to determine which target configuration owns it and under which conditions its declarations are available.
  - If the dependency is target-private, verify that it is moved to target-specific code or that the include, dependent declarations, and all uses share the same availability guard.
  - Preprocess or compile a representative consumer for the owning target and at least one supported non-owning target; if that evidence is absent, do not treat a reported guard as verified.
- Counterexamples:
  - A header compiled exclusively for one declared target may directly use that target's private interfaces.
  - A target-private include whose dependent declarations and uses are all enclosed by the correct target-availability condition does not expose other target builds to the dependency.
- Taste dimensions: `dependency_boundary_discipline`, `cross_target_portability`
- Source intents: `hgcc-plugin:63281:23016657_f7ce1be3`
- Related cards: `HG-EXP-C77AB1951904FDF9`

## `HG-EXP-934EF8F591516288` - Verify Apparently Unused Locals Before Removing Them

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `conditional_cleanup_after_full_scope_use_check`.
- Judgment: When a changed block introduces a local that appears neither read nor written, check its complete lexical scope and remove it only after confirming that it has no use or intentional lifetime effect.
- Reviewer intent: Turn an apparent unused-local warning into a bounded review question by inspecting the complete lexical scope before requesting removal.
- Desired quality: Warning-clean compilation and local data flow containing only variables with intentional uses or lifetime effects.
- Rationale: A genuinely unused local can fail warning-as-error builds and mislead readers into expecting a second value in the transformation. A partial diff window cannot prove non-use, and a C++ object's construction or destruction may itself be intentional.
- Scope: Changed C++ blocks in a plugin implementation where one of a small group of related locals appears unused. The frozen upstream search found no exact API hit and does not prove that the historical declaration is unused in current code.
- Applies by paths: `plugin/hcc1/*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `offset0`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate the declaration and search the exact identifier through the end of its lexical scope, including conditional branches, macro arguments, and conditional-compilation regions.
  - Determine whether initialization, construction, destruction, address-taking, or another lifetime effect is intentional even when there is no ordinary read.
  - Build the affected configuration with its normal warning policy; if the local is unused, remove it and rerun the relevant plugin tests.
- Counterexamples:
  - The local is used on a conditional or preprocessor-controlled path outside the supplied diff excerpt.
  - The declaration creates an intentional RAII guard or another object whose constructor or destructor supplies the required effect.
  - A macro or indirect reference consumes the local even though a narrow textual excerpt shows no use.
- Taste dimensions: `diagnostic_precision`, `minimal_local_state`
- Source intents: `hgcc:60174:1e605088_9339c5eb`

## `HG-EXP-98C27902B9534FBE` - Justify recursive ignore patterns with the generated tree shape

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Require an evidence-backed answer or path matrix, not a mechanical rewrite; accept recursive matching when the required descendant depth is demonstrated.`.
- Judgment: For a recursive ignore rule, establish the generated tree's required depth and use the least-broad pattern that still ignores every intended output.
- Reviewer intent: Prevent ignore rules from silently covering unrelated descendants while retaining recursive matching when the generated output really spans multiple levels.
- Desired quality: Evidence-based, least-broad ignore coverage for generated artifacts.
- Rationale: An unnecessarily recursive pattern can conceal unexpected files at deeper levels, but mechanically narrowing it can expose legitimate nested build artifacts. The correct boundary depends on the producer's actual output layout.
- Scope: Changes to ignore rules for generated package or build trees whose depth can be checked against the producing workflow.
- Applies by paths: `**/.gitignore`, `.gitignore`
- Applies by languages: `text`
- Applies by ir: `NONE`
- Applies by keywords: `package`
- Applies by change_kinds: `build`
- Checks:
  - Inspect the build or packaging producer and enumerate the intended output paths at each directory depth covered by the changed ignore rule.
  - Run git check-ignore -v on representative intended outputs at every required depth and on adjacent files that should remain visible.
  - Compare the recursive rule with the narrowest candidate pattern and confirm that the narrower form does not leave any documented generated descendant unignored.
- Counterexamples:
  - The producer demonstrably creates artifacts several levels below the ignored directory, so recursive matching is necessary.
  - The directory is an entirely generated disposable tree whose documented ownership intentionally includes every descendant.
  - A single-level wildcard fails representative generated paths even though it appears textually simpler.
- Taste dimensions: `focused_patches`
- Source intents: `hgcc:61074:b0ac46ee_72078d12`

## `HG-EXP-A4DE2EA3C17355AD` - Prove warning enforcement survives local flag removal

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Conditional invariant check: block only when a supported build path loses warning-as-error behavior; accept deletion when equivalent inheritance is demonstrated.`.
- Judgment: When deleting a component-local \`-Werror\`, accept the deletion only after proving that every supported build entry point still inherits equivalent warning-as-error behavior; retain or centralize enforcement where standalone builds would otherwise weaken.
- Reviewer intent: Avoid both silent weakening of warning enforcement and redundant component-local configuration by making the effective policy demonstrable for every supported build entry point.
- Desired quality: Consistent warning-as-error behavior without duplicated or divergent CMake declarations.
- Rationale: A duplicate local flag can drift from its parent configuration, but removing the only effective flag lets warning regressions pass unnoticed. The frozen upstream search found no exact signal and therefore does not establish that any parent configuration supplies the flag; inheritance must be demonstrated from the patch's actual build graph.
- Scope: Deletion of component-local warning-as-error flags from plugin CMake files when a parent or default build is claimed to provide equivalent behavior, including supported standalone entry points.
- Applies by paths: `plugin/hcc1/CMakeLists.txt`, `plugin/**/CMakeLists.txt`
- Applies by languages: `cmake`
- Applies by ir: `CONFIGURE`
- Applies by keywords: `-Werror`
- Applies by change_kinds: `build`
- Checks:
  - Trace each supported top-level and standalone configuration through its CMake include and subdirectory graph, recording where \`-Werror\` is introduced for the affected target.
  - Configure every supported entry point and inspect verbose compiler commands or generated compile commands to verify that warning-as-error behavior remains effective after the deletion.
  - Build the affected target before and after the change and confirm that no unresolved warnings are merely hidden by the flag removal.
  - Compile a minimal warning-producing probe with the affected target's effective flags for each supported configuration and verify that the command fails as intended.
- Counterexamples:
  - All supported entry points demonstrably inherit the same flag and standalone configuration is unsupported; retaining the local declaration would only duplicate policy.
  - The project intentionally relaxes warning policy through an explicit, separately reviewed configuration decision; this card does not convert the former policy into an immutable rule.
- Taste dimensions: `deterministic_configuration`, `diagnostic_precision`, `reuse_existing_abstractions`
- Source intents: `hgcc:59381:330b170f_e855f915`
- Related cards: `HG-EXP-025A192B4F01832E`

## `HG-EXP-A5C2CE0B42E9A8B1` - Require either a narrow proof or a compatibility control

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Conditional design concern, not an unconditional flag demand: obtain a narrow proof or supply a compatibility control.`.
- Judgment: When an optimization removes an established volatile eligibility guard, require either a convincing proof that the newly affected cases are narrowly bounded or an appropriate way to retain the previous behavior.
- Reviewer intent: Determine whether newly admitted volatile replacements are narrow enough to need no user control; otherwise keep the previous behavior selectable.
- Desired quality: Predictable, compatibility-conscious optimization behavior with an explicit decision boundary for user control.
- Rationale: Users can depend on established volatile-related behavior even when a broader transformation appears language-correct. An option is not automatically necessary, but an unbounded default change needs more than an assertion of equivalence. The frozen source contains no exact historical API hit.
- Scope: Tree-SSA transformations that deliberately remove or bypass a volatile-based eligibility restriction; excludes nonvolatile changes and refactors with an unchanged admitted set.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-ter.cc`
- Applies by languages: `c++`, `gcc-option`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `volatile`
- Applies by change_kinds: `implementation`, `option`
- Checks:
  - Diff the previous and proposed eligibility predicates and enumerate every newly affected statement shape.
  - For each new shape, verify observable volatile accesses, side effects, and generated behavior with focused positive and negative tests.
  - If the affected set cannot be proved narrow, inspect the proposed control's default, documentation, and disabled behavior to confirm that it restores the prior policy.
- Counterexamples:
  - An internal refactor that preserves the exact eligibility set does not require a new option.
  - A transformation with a complete narrow-case proof and adequate boundary coverage may reasonably avoid adding user-visible configuration.
- Taste dimensions: `deterministic_configuration`, `explicit_invariants`
- Source intents: `hgcc:63352:ec9f3f61_8d594295`
- Related cards: `HG-EXP-0F35F21F6806908E`, `HG-EXP-72DEB2636DB2021C`, `HG-EXP-82DB6874D71A2196`, `HG-EXP-B294CEF07B70AD3E`

## `HG-EXP-ADD5C3945F2D6441` - Trace activation of an apparently unconditional plugin pass

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Case-specific design question; request a gating change or missing companion context only when no existing activation control can be traced.`.
- Judgment: When a new plugin pass is presented as optional but its shown gate appears unconditional, trace activation through registration and option handling; request another control only if no existing setting reaches the pass.
- Reviewer intent: Challenge an apparently unconditional gate for a pass presented as optional and determine whether an existing setting controls activation elsewhere.
- Desired quality: Configuration behavior that matches the pass's stated optionality and can be traced in the reviewed changes.
- Rationale: A permissive gate does not reveal whether registration already controls activation. Tracing both paths distinguishes an effectively always-active pass from one that is already controlled without assuming that every pass needs a dedicated switch.
- Scope: New C++ plugin-pass changes in which the pass is presented as optional and the shown execution gate is constant or apparently permissive.
- Applies by paths: `hcc1/*.cc`, `hcc1/*.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `gate`, `optimize`
- Applies by change_kinds: `implementation`, `interface`, `option`
- Checks:
  - Inspect the pass gate, registration, and relevant option handling in the submitted changes; trace the value that determines whether the pass can execute.
  - Determine whether the gate can reject execution or whether registration or another existing setting already supplies the claimed control.
  - If the control is said to reside in an omitted companion file, request and inspect that context before treating the concern as resolved.
- Counterexamples:
  - An apparently permissive gate is not evidence of unconditional activation when registration is already conditioned by an existing setting that reaches the pass.
  - A gate whose condition is demonstrably restrictive in supported configurations does not justify an unconditional-activation finding without tracing those values.
- Taste dimensions: `configuration_traceability`, `explicit_invariants`
- Source intents: `hgcc-plugin:63281:606c664f_5091f69a`
- Related cards: `HG-EXP-A7112479B4670E71`, `HG-EXP-ECEC045B6516A673`

## `HG-EXP-B740C5229AC86BE4` - Explain Nonliteral Sentinel Defaults at the Option Declaration

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required documentation for a newly introduced user-facing option whose default effect is otherwise non-obvious`.
- Judgment: When a user-facing build option defaults to a sentinel whose effect is not literal, document the resolved behavior next to the declaration; no extra explanation is needed when the default value and help text already state the effect.
- Reviewer intent: Make default build behavior discoverable at the configuration interface instead of forcing users to trace a fallback branch.
- Desired quality: A self-explanatory build option whose default behavior users can predict from its declaration and help text.
- Rationale: Listing an unexplained sentinel does not tell users which definitions or mode will actually be selected, making configuration choices and diagnosis unnecessarily dependent on implementation tracing. The frozen upstream search found no exact project-specific API, so this remains a narrow lesson rather than a claim about current GCC options.
- Scope: User-facing CMake cache options with nonliteral sentinel defaults resolved by a fallback branch; excludes literal defaults, already explicit help text, and internal-only sentinels.
- Applies by paths: `CMakeLists.txt`, `**/CMakeLists.txt`
- Applies by languages: `cmake`
- Applies by ir: `NONE`
- Applies by keywords: `PLUGIN_TARGET`, `DEFAULT`
- Applies by change_kinds: `build`, `documentation`, `interface`, `option`
- Checks:
  - Identify user-facing options whose default token is resolved by a fallback branch and trace that branch to its resulting target or compile definitions.
  - Compare the declaration's help text with the resolved behavior and verify that a user can predict the default without reading control flow.
  - Run configuration with the option omitted, inspect the reported mode and resulting definitions, and compare them with at least one explicit option value.
- Counterexamples:
  - A literal boolean default or explicitly named target needs no additional comment when its help text already describes the resulting behavior.
  - An internal-only sentinel that cannot be selected or observed through the configuration interface is outside this user-facing documentation check.
- Taste dimensions: `deterministic_configuration`
- Source intents: `hgcc-plugin:62861:918c7d14_220a2b0b`
- Related cards: `HG-EXP-19F458E526B92E5E`, `HG-EXP-BA5B9FFA975471A4`, `HG-EXP-CFC5661DFF0511F6`, `HG-EXP-FBA418F0309209F0`

## `HG-EXP-BA5B9FFA975471A4` - Keep closed build-option tokens consistent end to end

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Correctness-blocking when an accepted value cannot reach its intended branch, a documented value is rejected, or an unsupported value silently falls through; accept explicit, tested aliases.`.
- Judgment: For a closed-set CMake option, help text, validation, normalization, dispatch, emitted definitions, and tests must use the same canonical value set; aliases are valid only through an explicit tested mapping, and unknown inputs must fail during configuration.
- Reviewer intent: Prevent a target selector from accepting, rejecting, or dispatching the same enum-like value inconsistently.
- Desired quality: A deterministic closed-set configuration interface with one canonical mapping from documented inputs to build behavior.
- Rationale: A one-character or set mismatch can reject a legitimate value, accept a misspelling, make a branch unreachable, or silently select an unintended fallback. Explicit canonicalization keeps the interface truthful and makes every accepted input's behavior deterministic.
- Scope: Closed-set CMake target-selection options whose values are repeated in user help, validation, normalization, conditional dispatch, or emitted build definitions.
- Applies by paths: `**/CMakeLists.txt`, `CMakeLists.txt`
- Applies by languages: `cmake`
- Applies by ir: `CONFIGURE`
- Applies by keywords: `GNU`, `GUN`, `PLUGIN_TARGET`
- Applies by change_kinds: `build`, `option`
- Checks:
  - Extract literal values from option help, allowed-value validation, normalization, dispatch comparisons, emitted definitions, and focused tests; compare the sets exactly after only intentional normalization.
  - Configure a clean build once with every advertised or accepted value and inspect the selected source, target, and compile definitions.
  - Configure with an unknown or nearby misspelled value and require a nonzero failure identifying the invalid value and supported choices.
  - Trace every alias through an explicit canonicalization step before validation and dispatch.
  - Verify that downstream conditionals compare only canonical values and that aliases exercise the same behavior as their canonical target.
- Counterexamples:
  - Multiple public spellings are valid when they are explicitly normalized to one documented canonical value and tested.
  - A documented compatibility alias with an explicit mapping need not be removed merely because its raw spelling differs.
  - An intentionally open-ended option backed by a separate extensible registry is outside this closed literal-set judgment.
- Taste dimensions: `closed_configuration_sets`, `deterministic_configuration`, `diagnostic_precision`, `explicit_invariants`, `local_consistency`, `test_oracle_quality`
- Source intents: `hgcc-plugin:62861:04dd2d22_37ab8306`, `hgcc-plugin:62861:98928306_b9617f63`
- Related cards: `HG-EXP-19F458E526B92E5E`, `HG-EXP-B740C5229AC86BE4`, `HG-EXP-C508E089DE7D335B`, `HG-EXP-F9649A177FF394BC`, `HG-EXP-FBA418F0309209F0`

## `HG-EXP-BABE7295455A8DBD` - Recheck unused declarations after refactoring

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `cleanup required once supported configurations prove the declarations unused`.
- Judgment: After a refactor, remove file-local variables and private helpers that have no references in any supported build configuration.
- Reviewer intent: Ensure refactors leave declarations aligned with live data flow and preserve warning-clean builds.
- Desired quality: Warning-clean code containing only declarations used by supported configurations.
- Rationale: Stale declarations obscure the algorithm's live inputs, create warning or static-analysis noise, and often signal incomplete cleanup. The authoritative checklist supports auditing purposeless interfaces and wrappers, but the frozen source search found no exact API hit; actual liveness must therefore be established in the reviewed configuration set.
- Scope: C++ loop-pass refactors that remove or replace analysis logic and may leave file-local variables or private helpers without references.
- Applies by paths: `hcc1/*.cc`, `hcc1/tree-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `unused`
- Applies by change_kinds: `implementation`
- Checks:
  - Search for every reference to each suspect variable or private helper, including uses inside supported preprocessor branches and registration macros.
  - Build the supported configurations with unused-variable and unused-function diagnostics enabled and record whether each declaration is reported.
  - Remove only declarations proven unused, then rebuild and rerun affected tests to detect missed conditional or indirect uses.
  - Inspect nearby data flow for assignments, parameters, or cleanup code that became dead when the declaration lost its final use.
- Counterexamples:
  - The declaration is used only in a supported conditional configuration that was absent from the initial build.
  - A private helper is referenced indirectly through a registration macro or generated table that ordinary textual reference checking does not reveal.
- Taste dimensions: `warning_cleanliness`, `live_data_flow_clarity`
- Source intents: `hgcc-plugin:63219:9fdab563_041ba6e1`

## `HG-EXP-BCC6424CB243C37C` - Match shell path predicates to directory use

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `advisory; the historical request was a tentative predicate-choice suggestion`.
- Judgment: When a build shell script tests a path that is subsequently used as a directory, prefer a directory predicate to a generic existence predicate; retain an existence predicate when any existing object type is acceptable.
- Reviewer intent: Make a shell path test distinguish a required directory from other existing filesystem objects.
- Desired quality: A build-script condition whose predicate reflects the directory-only use of the configured path.
- Rationale: The path in this patch shape becomes the base for child paths, so existence alone does not distinguish a usable directory from another existing object. The evidence supports only choosing the better-matched predicate; it does not establish that the condition must terminate the script or enforce a particular exit status.
- Scope: Build-oriented shell scripts that add or revise an existence check for a configured path later used as a directory; limited to predicate selection, not failure-control policy.
- Applies by paths: `**/build*.sh`, `build-script/build-plugin.sh`
- Applies by languages: `shell`
- Applies by ir: `NONE`
- Applies by keywords: `-e`, `-d`
- Applies by change_kinds: `build`, `script`
- Checks:
  - Trace the tested path through the changed script and determine whether later operations require a directory, a regular file, or merely an existing object.
  - If later operations construct child paths or change into the value, compare the condition's predicate with that directory requirement.
  - Inspect the condition's control flow separately from its predicate, and record whether failure only emits a diagnostic or also returns or exits before claiming rejection behavior.
- Counterexamples:
  - A generic existence predicate is appropriate when both regular files and directories satisfy the script's contract.
  - A diagnostics-only probe may intentionally continue; choosing a directory predicate does not by itself justify adding or requiring termination.
- Taste dimensions: `semantic_precision`, `explicit_invariants`
- Source intents: `hgcc-plugin:63087:e395e83e_dfdacdab`

## `HG-EXP-BDA5ECB255532B13` - Trace Packaged Helpers to Their Installed Destination

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Conditional verification request; corrective change is required only when package inspection proves the helper is absent.`.
- Judgment: When a user-facing helper is maintained as a packaging template, trace package assembly through its final installed destination; add an install or copy step only if that trace shows the helper is absent.
- Reviewer intent: Establish end-to-end delivery of user-facing helpers through package assembly before deciding that installation logic is missing.
- Desired quality: Complete distributions that place support helpers at their documented installed locations without redundant copy rules.
- Rationale: Repository presence does not establish distribution presence, while an additional copy rule may duplicate assembly behavior that already works. The historical resolution relied on an explanation and exposed no corrective snapshot. The frozen upstream search returned no exact API hit, which neither confirms nor refutes this packaging flow, and the cited checklist supplies only general evidence discipline; this therefore remains a narrow verification question.
- Scope: Package-oriented shell changes in which a user-facing environment helper is stored as a template and is expected in an installed compiler layout; excludes developer-only helpers and already-proven assembly paths.
- Applies by paths: `build-script/pkg-config/env/set_hgcc_env.sh`, `**/pkg-config/env/*.sh`
- Applies by languages: `shell`
- Applies by ir: `NONE`
- Applies by keywords: `install`, `cp`
- Applies by change_kinds: `build`, `script`, `new_file`
- Checks:
  - Inspect the package manifest and every install or copy rule that consumes the helper; record its staging destination and final package path.
  - Build the package in a clean staging root, list or extract its contents, and assert that the helper exists at the intended path with the required execution mode.
  - Before adding a new rule, verify that no existing assembly step already delivers the same file.
- Counterexamples:
  - An existing package-assembly rule already copies the template to the required destination; a second rule would be redundant.
  - A repository-only developer helper that is not part of the supported distribution does not require an installed copy.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc:57561:7c83ddfd_45f92797`

## `HG-EXP-C4FD4B2BC32C9A7F` - Compile-check container substitutions across build modes

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Blocking review question until supported-build evidence is supplied; it does not mandate a particular container.`.
- Judgment: Can the proposed container declaration, including any removal of sentinel initialization, compile in every supported build mode and preserve every used operation? Examples elsewhere establish availability, not equivalence.
- Reviewer intent: Require build evidence before accepting a container substitution or removal of explicit vector initialization.
- Desired quality: Container changes that are legal in every supported configuration and preserve initialization semantics.
- Rationale: The historical record reports a release-build failure when initialization was omitted and does not establish whether auto_vec was ultimately adopted. Current source proves that auto_vec exists, but not that it is compatible with this declaration's operations or configurations.
- Scope: Tree-SSA C++ changes replacing an explicitly initialized raw vector with a self-initializing container or deleting its initializer.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-loop-precomp-hoist.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `auto_vec`, `vNULL`
- Applies by change_kinds: `implementation`
- Checks:
  - Compile the affected translation unit in release and checking-enabled configurations using the proposed declaration exactly as patched.
  - Confirm that construction produces the required empty state without separately deleting initialization from an unchanged raw vec.
  - Exercise every operation used by the collection and compare overload resolution, capacity behavior, and destruction with the prior representation.
  - Inspect the final patch or build log rather than inferring adoption from a resolved review thread.
- Counterexamples:
  - A raw vec declaration with only its vNULL initializer removed does not demonstrate a valid auto_vec substitution.
  - An unrelated auto_vec use does not prove compatible element, capacity, ownership, or build-mode behavior.
  - No review question is triggered when the representation and initialization are unchanged.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:59832:4123683e_4d43be0d`
- Related cards: `HG-EXP-EEC2A53CB5A02691`

## `HG-EXP-C77AB1951904FDF9` - Verify Search-Path Support Before Removing Include Traversal

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Require build-resolution evidence before approving or requesting the canonical basename; do not require it when the dependency is absent or ambiguous.`.
- Judgment: Before replacing sibling-directory traversal with a canonical basename include, verify that every applicable build target declares a search directory that resolves that basename unambiguously; use the canonical spelling once that evidence exists, but do not require it merely for aesthetics.
- Reviewer intent: Remove repository-layout coupling from a header include only when every affected build target already exposes an unambiguous canonical spelling.
- Desired quality: A portable, maintainable include whose resolution follows declared build dependencies and is demonstrated across supported configurations.
- Rationale: A traversal include embeds source-tree topology in a translation unit, while an unverified basename can instead cause a build failure or select the wrong header. Keeping location knowledge in build configuration improves portability only when the dependency is declared and resolution remains unambiguous in each supported source-tree and build-tree layout.
- Scope: GCC C++ translation units replacing sibling-directory traversal for \`hygon-logger-gcc.h\` with a basename supplied through configured include paths.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-multi-exit-liim.cc`, `gcc/tree-vect-*.cc`, `gcc/tree-vect-isomorphic-branches-slp.cc`
- Applies by languages: `c++`
- Applies by ir: `CONFIGURE`, `NONE`
- Applies by keywords: `hygon-logger-gcc.h`
- Applies by change_kinds: `build`, `implementation`
- Checks:
  - Inspect include-directory declarations for every target that compiles the affected translation unit and identify the directory expected to provide the header under the proposed canonical name.
  - Preprocess or compile the translation unit through every supported target and configuration, including an out-of-tree build when that mode is supported.
  - Search all active include directories for duplicate basenames and verify that include ordering cannot select an unintended header.
  - Compare neighboring consumers of the same header and confirm that their spelling reflects the declared dependency boundary.
  - Confirm whether a generated header requires an intentionally build-tree-relative spelling rather than the proposed basename.
- Counterexamples:
  - A private header absent from every applicable declared search path cannot safely be shortened to its basename.
  - Multiple active include directories containing the same basename make a basename-only include ambiguous.
  - A generated header may intentionally require a spelling relative to a configured build directory.
- Taste dimensions: `deterministic_configuration`, `focused_patches`
- Source intents: `hgcc:64108:53ccb8b1_74563b94`, `hgcc:64212:662f2f38_ebfa6597`
- Related cards: `HG-EXP-911AC04FA98969EF`

## `HG-EXP-D73C3F9A9A7DF676` - Use debug-build checking as an early-detection aid

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory early-detection lesson; it neither mandates a checking mode for other presets nor establishes ICE causality.`.
- Judgment: When a compiler debug-build script is changed specifically to add validity checking, enabling --enable-checking can be justified as an earlier-detection aid; it does not by itself explain or fix a particular ICE.
- Reviewer intent: Use additional GCC checking in routine debug builds to expose basic consistency failures sooner while keeping any proposed connection to an observed ICE tentative.
- Desired quality: Routine debug builds that expose basic consistency failures early without overstating what caused a prior failure.
- Rationale: The source offers a speculative explanation that disabled checking might have allowed a problem to remain latent. The file summary confirms a build-script edit but omits the changed line, so it establishes neither the selected checking mode nor defaults, overhead, or causal effect. The generic guidance supports checking builds as a way to validate structural assumptions, while the current-source record supplies no configuration details.
- Scope: Changes to --enable-checking in shell presets expressly intended for routine compiler debug builds when the stated purpose is earlier exposure of consistency failures.
- Applies by paths: `/PATCHSET_LEVEL`, `build-script/*.sh`, `build-script/build-setup.sh`
- Applies by languages: `shell`, `none`
- Applies by ir: `CONFIGURE`
- Applies by keywords: `--enable-checking`
- Applies by change_kinds: `build`, `option`, `script`
- Checks:
  - Confirm that the changed configure invocation belongs to a preset explicitly described as a routine developer or debug build and that the diff actually adds or changes --enable-checking.
  - Inspect the script line itself rather than inferring the selected mode from the patch subject or review discussion.
  - Distinguish an earlier-detection motivation from diagnosis, and flag any claim that the setting explains or fixes a specific ICE unless separate evidence supports that claim.
- Counterexamples:
  - A checking-option change in a preset not described as a routine developer or debug build requires its own rationale and is outside this lesson.
  - Enabling additional checks may expose an invariant sooner, but that fact alone cannot establish the cause or correction of a particular compiler failure.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:63634:7b87ccc7_4590fede`
- Related cards: `HG-EXP-9DF84C1A15A476CB`

## `HG-EXP-DA2B27D9E0C3DFDB` - Disambiguate pass-owned configuration keys

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory nit: request a disambiguating rename only after demonstrating the collision.`.
- Judgment: When an abbreviated pass name in a configuration key collides with another pass name in the same interface, expand the owner portion enough to identify the controlling pass unambiguously.
- Reviewer intent: Detect configuration keys whose abbreviated owner token can be confused with another pass, and request enough owner identity to remove the collision.
- Desired quality: Unambiguous, self-identifying pass configuration names.
- Rationale: An owner abbreviation that is also a pass name can misdirect users, documentation, and tooling. The frozen upstream search produced only a no-exact-hit record, so it neither confirms that this plugin key exists today nor establishes a general GCC naming rule; the judgment remains local and advisory.
- Scope: Pass-owned configuration keys in a C++ compiler plugin when an abbreviated owner token collides with another pass name.
- Applies by paths: `plugin/hcc1/*.cc`, `plugin/hcc1/plugin-with-passes.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `combine-cost-model-unlimited`
- Applies by change_kinds: `option`, `rename`
- Checks:
  - Enumerate the pass names and configuration keys exposed by the changed interface, then identify any key whose owner abbreviation exactly matches a different pass name.
  - Trace the key to the pass that consumes it and verify that the proposed spelling uniquely identifies that owner.
  - Search code, documentation, tests, and tooling for the old key and verify that every required reference is handled by the rename or an explicit compatibility mechanism.
- Counterexamples:
  - A short owner name that is already unique within the interface does not need expansion.
  - A stable externally consumed key may require a compatibility alias or migration plan rather than an unqualified rename.
- Taste dimensions: `deterministic_configuration`
- Source intents: `hgcc:60493:8baf08d6_cec8f538`
- Related cards: `HG-EXP-63AD4DF3D0B940B3`, `HG-EXP-ECBAEBD959A4BEE8`

## `HG-EXP-E01DD7A43767E587` - Make non-default test modes earn their coverage cost

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `clarification_request`.
- Judgment: Retain link or LTO directives in a regression test only when they deliberately select an IR path the test is meant to cover, and demonstrate that distinction instead of treating the modes as incidental configuration.
- Reviewer intent: Verify that link and LTO directives deliberately select a distinct compiler path before retaining them in a focused regression test.
- Desired quality: Explainable test configuration that preserves intentional SSA-path coverage without incidental harness dependencies.
- Rationale: Unnecessary modes increase runtime and brittleness, while removing a mode that changes propagation from declarations to SSA names loses meaningful coverage. Current-source matches show only generic VAR_DECL occurrences and do not verify the mode-dependent propagation behavior described by the historical review.
- Scope: Reference-argument-promotion tests where link or LTO processing is claimed to change propagation from a declaration node to an SSA name.
- Applies by paths: `plugin/testsuite/gfortran.dg/hcc1/tree-ssa/tree-reference-argument-promotion-3.f90`, `plugin/testsuite/gfortran.dg/hcc1/tree-ssa/tree-reference-argument-promotion*.f90`
- Applies by languages: `gcc-option`, `none`
- Applies by ir: `LTO`, `SSA`, `TESTSUITE`
- Applies by keywords: `-flto`, `SSA_NAME`, `VAR_DECL`, `dg-do`, `link`
- Applies by change_kinds: `build`, `option`, `test`
- Checks:
  - Run the test with its original directives and again without LTO and link mode, collecting the same target-pass dump in each configuration.
  - Compare whether the propagated operand is represented as SSA_NAME or VAR_DECL and whether the existing oracle observes the intended later path.
  - Remove each non-default directive independently to identify which one creates the coverage distinction.
  - Add a concise test comment when the retained mode's IR purpose is not evident from the oracle.
- Counterexamples:
  - A regression whose explicit subject is link-time or cross-unit behavior already makes link or LTO the tested feature; an additional declaration-versus-SSA justification is unnecessary.
  - A harness mode required solely for language runtime setup falls outside this SSA-propagation decision boundary.
- Taste dimensions: `deterministic_configuration`, `focused_patches`, `test_oracle_quality`
- Source intents: `hgcc:60155:f6bf46f8_4bdef127`
- Related cards: `HG-EXP-57847DF13DF08E0E`, `HG-EXP-6F38D2D61449E06B`, `HG-EXP-EFE808397F7FA399`

## `HG-EXP-E11385B2550C2E53` - Verify target-hook availability across supported compiler variants

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Supported-variant build matrix or equivalent compile checks; blocking when claimed variants cannot build or interface availability remains unproven.`.
- Judgment: Before portable plugin code calls a target hook, verify that every supported compiler variant provides a compatible interface; otherwise isolate the divergence in a compatibility adapter.
- Reviewer intent: Challenge direct use of a target hook until its availability and contract are confirmed for every compiler variant the plugin claims to support.
- Desired quality: Explicit compatibility boundaries and reliable builds across the supported compiler matrix.
- Rationale: Compiler and fork interfaces can differ even when they expose similar target behavior. Assuming a hook exists can turn an architectural cleanup into a build break, while localized adaptation keeps version conditionals out of generic logic.
- Scope: Plugin code built against supported compiler variants whose target-hook interfaces may differ.
- Applies by paths: `hcc1/plugin-utils.cc`, `hcc1/*.cc`, `hcc1/*.h`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `targetm`
- Applies by change_kinds: `build`, `implementation`, `interface`
- Checks:
  - Enumerate the compiler versions or forks claimed by the build configuration and record whether each exposes the proposed hook with compatible semantics.
  - Compile the target-facing code against every supported interface variant, or provide an equivalent compile-time compatibility check for unavailable builders.
  - Verify that version or fork conditionals are confined to the compatibility boundary and that generic callers use one stable contract.
  - Test both the native-hook path and every fallback path, including failure behavior when no implementation is available.
- Counterexamples:
  - A plugin explicitly restricted to one compiler version may call a hook guaranteed by that version's declared interface without adding a multi-version adapter.
  - Do not retain a compatibility wrapper after the minimum supported compiler version provides one stable interface unless the wrapper still owns meaningful policy.
- Taste dimensions: `compatibility`, `portability`, `explicit_support_boundaries`
- Source intents: `hgcc-plugin:63281:744dda39_cd050594`
- Related cards: `HG-EXP-CAB5E43D3774EBB3`

## `HG-EXP-E1B20CF03626A35B` - Match direct script invocation with executable mode

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Request a functional mode correction before approval when direct invocation is part of the patch contract; otherwise clarify the intended invocation before requiring a mode change.`.
- Judgment: When a shell script is added as a command that callers run by pathname, its tracked mode should be executable; interpreter-only and sourced files need not be.
- Reviewer intent: Prevent a repository-provided build command from failing at its advertised invocation boundary.
- Desired quality: Tracked permissions and the advertised invocation method form one usable script interface.
- Rationale: Valid script contents do not make direct pathname invocation work when a checkout lacks execute permission. The correct mode follows the invocation contract, not the filename suffix alone.
- Scope: Added or mode-changed shell build entry points that documentation, callers, or automation execute directly by pathname.
- Applies by paths: `**/*.sh`, `build-script/build-plugin.sh`
- Applies by languages: `shell`
- Applies by ir: `NONE`
- Applies by keywords: `100755`
- Applies by change_kinds: `new_file`, `file_mode`, `script`
- Checks:
  - Inspect the old and new file modes for each added or mode-changed shell entry point.
  - Search changed documentation, build rules, and callers for direct pathname invocation versus explicit interpreter invocation or sourcing.
  - From a clean checkout, run the documented direct command and confirm execution reaches the script rather than failing with a permission error.
- Counterexamples:
  - A helper is only sourced or always passed explicitly to an interpreter.
  - An installed artifact receives executable mode during a documented packaging step and the repository copy is never a direct entry point.
- Taste dimensions: `explicit_invariants`, `invocation_contracts`
- Source intents: `hgcc-plugin:62760:2be3ca50_9e8b61ba`
- Related cards: `HG-EXP-6774E0CEB7F51548`

## `HG-EXP-E867C3370BA8EE57` - Question empty attribute-domain members

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Expected correction after an empty member is shown to be unintended; otherwise require clarification before changing syntax.`.
- Judgment: A consecutive delimiter in a changed comma-separated machine-description attribute domain is a review smell: enumerate the resulting members and remove the extra delimiter only when the current grammar gives no meaning to an empty member.
- Reviewer intent: Prevent an accidental empty scheduling category from changing parsing or concealing the intended attribute domain.
- Desired quality: A machine-description attribute domain containing only deliberate, grammar-valid members.
- Rationale: An accidental empty field can alter parsing or obscure category boundaries. Frozen-source verification found no exact API match, and the available authoritative material does not define empty-field semantics, so the evidence supports a focused smell and grammar check rather than a broad prohibition.
- Scope: A changed comma-separated value domain in a target machine-description attribute where a doubled delimiter produces an apparently empty member.
- Applies by paths: `gcc/config/**/*.md`, `gcc/config/i386/hygon.md`
- Applies by languages: `text`
- Applies by ir: `RTL`, `TARGET`
- Applies by keywords: `define_attr`, `hygon_sse_attr`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Extract each changed comma-separated attribute-domain string, split it on commas, and report the index of every zero-length member.
  - Consult the current machine-description grammar or generator behavior and compare neighboring definitions to determine whether an empty member has defined semantics.
  - If the member is unintended, remove the duplicate delimiter and rerun the existing machine-description generation or relevant target build.
  - Verify after correction that the resulting ordered member list contains every intended scheduling category exactly where expected.
- Counterexamples:
  - A grammar that explicitly assigns sentinel or wildcard meaning to an empty field would require preserving and documenting it.
  - Consecutive punctuation in assembly text or explanatory prose is not an attribute-domain member list.
- Taste dimensions: `explicit_invariants`, `parser_safety`, `syntactic_precision`
- Source intents: `hgcc:60130:749b9e8c_8e83417a`
- Related cards: `HG-EXP-AB8664102E75ABD9`

## `HG-EXP-E870A52B72000D7D` - Encode coexisting build variants in installation paths

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory naming recommendation; require a change only when collision or artifact-selection risk is demonstrated.`.
- Judgment: An installation directory assembled from build-mode variables should encode enough stable identity to distinguish product, version, profile, and mode when those variants can coexist.
- Reviewer intent: Make build artifacts self-identifying so maintainers do not confuse, mix, or select the wrong compiler installation.
- Desired quality: Installation paths distinguish every product, version, profile, and build-mode dimension that can coexist.
- Rationale: A path that omits a material variant can collide with another installation or make later build and test selection ambiguous. The frozen source hits only show unrelated C and C++ front-end uses of the generic \`build_type\` identifier; they do not establish a shell artifact-naming convention, so this remains a narrow taste judgment.
- Scope: Shell build setups that synthesize installation destinations for coexisting product, version, profile, or mode variants.
- Applies by paths: `build-script/**/*setup*.sh`, `build-script/build-setup.sh`
- Applies by languages: `shell`
- Applies by ir: `NONE`
- Applies by keywords: `build_type`, `hgcc_install_dir`
- Applies by change_kinds: `build`, `script`
- Checks:
  - Enumerate every supported value used to construct the installation path and expand the template for each value.
  - Build a matrix of product, version, profile, and mode combinations that may coexist, then flag duplicate or indistinguishable resulting paths.
  - If the path changes, enumerate consumers, cleanup logic, packaging steps, and test scripts and verify that each reference is updated.
  - Do not add redundant labels when an immutable parent directory already distinguishes the omitted dimension.
- Counterexamples:
  - An isolated CI workspace that holds only one installation and is discarded after the job may not need every identity component in its child directory.
  - A stable parent directory that already encodes product, version, and profile can leave those labels out of the mode-specific child name.
  - An externally consumed path may favor compatibility when no collision or selection ambiguity is demonstrated.
- Taste dimensions: `artifact_identity`, `test_oracle_quality`
- Source intents: `hgcc:57907:81a9b51f_4ef13518`
- Related cards: `HG-EXP-7B9210A2A9085937`

## `HG-EXP-ECBAEBD959A4BEE8` - Keep mirrored option configuration aligned

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Substantive integration requirement only when configuration is an established mirror of plugin options.`.
- Judgment: When deployment configuration mirrors plugin arguments, add each new option to every authoritative configuration surface with the same name, default, and polarity.
- Reviewer intent: Ensure that deployment configuration exposes the same activation choice as plugin option registration without changing its spelling, polarity, or default.
- Desired quality: Deterministic, discoverable configuration across plugin registration and deployment surfaces.
- Rationale: A missing or mismatched configuration entry can make environments activate different behavior despite appearing equivalent. No exact current-source option was found, and the authoritative material does not identify the historical configuration surface, so the rule applies only where mirroring is an established integration contract.
- Scope: Plugin options whose activation policy is mirrored into deployment or build configuration.
- Applies by paths: `plugin/hcc1/plugin-with-passes.cc`, `plugin/**/plugin-with-passes.cc`, `plugin/**/*config*`
- Applies by languages: `c++`, `gcc-option`, `text`
- Applies by ir: `IPA`
- Applies by keywords: `disable-ipa-lu-data-layout`, `enable-ipa-lu-data-layout`
- Applies by change_kinds: `build`, `option`
- Checks:
  - Enumerate the plugin option registry and every configuration source that emits plugin arguments; compare keys, defaults, and polarity.
  - Generate or inspect the deployed invocation with the option omitted and enabled, confirming that configuration preserves the registration default and spelling.
  - Add an integration test that parses the configuration and verifies the resulting plugin argument in both states.
- Counterexamples:
  - Deployment arguments are generated automatically from a single authoritative option registry, so a duplicate manual entry would create a second source of truth.
  - The configuration surface intentionally does not expose this class of developer-only option and that boundary is documented and tested.
- Taste dimensions: `deterministic_configuration`, `local_consistency`
- Source intents: `hgcc:60135:0ed63545_0af90e8f`
- Related cards: `HG-EXP-63AD4DF3D0B940B3`, `HG-EXP-DA2B27D9E0C3DFDB`

## `HG-EXP-F587250B8B35108F` - Place Script-Chosen Install Trees Beside the Checkout

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory layout recommendation supported by one review; request a concrete reason for an in-checkout script-chosen install tree rather than treating sibling placement as a universal requirement.`.
- Judgment: When a version-specific compiler build script derives its installation prefix from the checkout location, prefer a sibling directory over a directory nested inside the checkout.
- Reviewer intent: Keep a compiler build script's chosen installation output separate from the maintained source checkout.
- Desired quality: A script-chosen installation layout with a clear boundary between maintained source and generated installation output.
- Rationale: The reviewed script derived its installation directory from the script and source location and placed it below the source tree. The reviewer requested sibling placement and cited the layout of another maintained compiler branch. The response only acknowledged the request, and the supplied patch context did not show the revised assignment. The generic checklist and no-exact-hit record do not establish a project-wide layout rule or a demonstrated cleanliness outcome, so this remains a narrow layout preference.
- Scope: Version-specific compiler shell scripts that compute a configure installation prefix relative to the source checkout.
- Applies by paths: `build-script/build-setup.sh`, `**/build-*.sh`
- Applies by languages: `shell`
- Applies by ir: `NONE`
- Applies by keywords: `hgcc_install_dir`, `--prefix`
- Applies by change_kinds: `build`, `script`
- Checks:
  - Locate the value passed to the configure installation-prefix option and resolve it relative to the script directory and source root.
  - Normalize the script-chosen installation path and determine whether it is inside the maintained checkout or beside it.
  - After changing the placement, trace every use of the installation-directory variable through configure, install, packaging, and post-install steps to ensure the consumers still agree.
  - When sibling placement is justified by another maintained branch, inspect that branch's script and compare the actual directory relationship rather than relying only on its name.
- Counterexamples:
  - The changed variable selects an out-of-tree build directory and is never used as the installation prefix.
  - Normalizing the path shows that the installation directory is already a sibling of the checkout even though its expression contains source-relative segments.
- Taste dimensions: `source_tree_hygiene`, `layout_consistency`
- Source intents: `hgcc:57561:848bd93f_d1836d9f`
- Related cards: `HG-EXP-7B9210A2A9085937`, `HG-EXP-8805BD4CCC3CC64C`

## `HG-EXP-F9649A177FF394BC` - Name new configuration keys with current local terminology

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Tentative naming preference; compatibility evidence overrides the rename.`.
- Judgment: Before a newly introduced configuration key acquires compatibility obligations, align its feature stem and count suffix with current local terminology. Retain qualifiers that distinguish genuinely separate settings.
- Reviewer intent: Keep newly introduced configuration keys concise, searchable, and aligned with the feature and count terminology used by neighboring settings.
- Desired quality: Consistent and discoverable configuration naming without unnecessary compatibility churn.
- Rationale: Stale feature qualifiers and inconsistent count abbreviations make related options harder to recognize and search for. Early naming cleanup is inexpensive, whereas renaming an established external key can impose avoidable migration costs.
- Scope: New, unshipped plugin configuration keys during a feature rename. Established external keys and qualifiers needed to distinguish separate settings are excluded. The frozen upstream search found no exact implementation match or current spelling to validate.
- Applies by paths: `hcc1/*plugin*.cc`, `hcc1/plugin-with-passes.cc`
- Applies by languages: `c++`, `gcc-option`
- Applies by ir: `CONFIGURE`
- Applies by keywords: `tree-small-loop-precunroll-ite-num`, `tree-precunroll-niters`
- Applies by change_kinds: `option`, `rename`
- Checks:
  - Enumerate neighboring configuration keys in the same registry and compare their feature stems, qualifier structure, and iteration-count suffixes.
  - Search the repository for both the proposed and obsolete spellings, including documentation, scripts, tests, and external-facing examples.
  - Determine whether the key has shipped or is otherwise consumed externally; if so, require an alias, deprecation, or migration plan before renaming it.
  - Update the parser, documentation, and tests atomically, then verify that the obsolete spelling remains only where compatibility handling intentionally references it.
- Counterexamples:
  - An already published key has users or scripts depending on its spelling, so a bare rename would break compatibility.
  - A qualifier distinguishes two independently configurable settings; removing it for brevity would make the names ambiguous.
- Taste dimensions: `deterministic_configuration`, `local_consistency`
- Source intents: `hgcc-plugin:63219:257cf913_da313946`
- Related cards: `HG-EXP-BA5B9FFA975471A4`

## `HG-EXP-FA4FB8332A5D7B1F` - Match build and Jenkins paths to the checked-out submodule name

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Firm correction for changed build and Jenkins path values that identify the same checkout; no broader rename or documentation requirement is established.`.
- Judgment: For a build change that locates a checked-out submodule, use the configured submodule directory name in both the shell path and the coupled Jenkins path.
- Reviewer intent: Keep the directory name used for one checked-out submodule consistent between the shell build step and the Jenkins configuration that invokes it.
- Desired quality: Build and Jenkins path values identify the same checkout using the directory name configured for that submodule.
- Rationale: Both automation layers must locate the same checkout. A different directory segment can leave one layer referring to a location that the checkout did not create. The evidence supports this narrow path comparison, not a broader rename workflow.
- Scope: Changes to shell build steps and coupled Jenkins configuration that locate the same checked-out submodule by directory.
- Applies by paths: `build-script/*.sh`, `**/Jenkinsfile*`
- Applies by languages: `shell`, `text`
- Applies by ir: `NONE`
- Applies by keywords: `submodule`
- Applies by change_kinds: `build`, `script`
- Checks:
  - Identify the checkout directory name configured for the submodule used by the changed build step.
  - Compare that name with the directory segment in the changed shell command that enters the submodule.
  - When Jenkins invokes the same build entry point, compare its path value with the submodule directory used by the shell command.
- Counterexamples:
  - A generic component label in a status message does not locate the checkout and is outside this path-specific lesson.
  - A path for a different checked-out component should be compared with that component's own configured directory name.
- Taste dimensions: `deterministic_configuration`, `local_consistency`
- Source intents: `hgcc:62872:64976348_68b254a8`
- Related cards: `HG-EXP-1578C423D18CC735`, `HG-EXP-3125087BB03AD2C8`, `HG-EXP-4CEB71F0EE764CB9`, `HG-EXP-4EB8D3C9FCF96D7B`

## `HG-EXP-FB871E8870C16350` - Verify generated configuration through the packaged artifact

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `verification request, not a prescribed installation mechanism`.
- Judgment: When adding a runtime-facing packaging template, trace it through substitution and archive assembly to the installed file; source-tree presence and raw-template installation are not sufficient evidence of completeness.
- Reviewer intent: Prove that a runtime-facing configuration template is resolved with the installed paths and included as a usable file in the final package.
- Desired quality: A complete installation whose generated environment configuration references actual packaged executables, libraries, headers, and documentation.
- Rationale: A template can be omitted, shipped with unresolved placeholders, or resolved against a build-tree path even when its source file looks correct. The historical reply asserted substitution and inclusion but supplied no packaged artifact, and the frozen current-source no-hit does not prove either behavior. This remains a verification question rather than a mandate to install the raw template.
- Scope: Packaging changes involving templates or generated environment-configuration assets whose contents depend on the final installation location.
- Applies by paths: `build-script/pkg-config/env/hgcc_module`, `**/pkg-config/**/*`
- Applies by languages: `text`, `shell`
- Applies by ir: `CONFIGURE`
- Applies by keywords: `PATH`
- Applies by change_kinds: `build`, `new_file`
- Checks:
  - Locate the build or packaging rule that reads the changed template and enumerate every placeholder together with the value source used during staging.
  - Build the package with a distinctive temporary installation prefix, list the archive manifest, and locate the generated configuration at its intended installed path.
  - Scan the packaged file for unresolved substitution markers and transient source or build roots; verify that its executable, library, include, and documentation references exist in the staged package.
  - Exercise the installed environment configuration in the staging area and confirm that it selects the packaged compiler and resolves its runtime resources.
- Counterexamples:
  - If packaging intentionally materializes and installs a resolved copy, requiring the raw source template in the package would be redundant or harmful.
  - A documentation-only example that is never consumed as runtime configuration does not need this end-to-end installation check.
  - A package variant that deliberately excludes environment-module support need not contain the file if that exclusion is explicit and tested.
- Taste dimensions: `deterministic_configuration`, `complete_migrations`, `test_oracle_quality`
- Source intents: `hgcc:57561:41f4a6a2_01949813`
- Related cards: `HG-EXP-65911DF37B5AD685`

## `HG-EXP-FBA418F0309209F0` - Align Accepted Build Targets with Supported Dispatch

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `requirement-scoped correction when a branch is unsupported or unreachable; otherwise require support and test evidence before expanding the interface`.
- Judgment: For a target-selection option, every accepted value should reach an intentional, tested dispatch path, and every target-specific branch should correspond to a mode the interface intentionally supports. Do not add a distinct target merely because an existing generic path can consume a compiler with that provenance.
- Reviewer intent: Keep build-target interfaces from advertising unsupported modes by requiring accepted values, dispatch branches, and tested support scope to describe the same set.
- Desired quality: A coherent target-selection interface whose accepted values and implementation match demonstrated support.
- Rationale: An unreachable branch is misleading and becomes untested maintenance surface, while exposing an unnecessary value broadens the apparent support contract. The frozen upstream search found no exact project-specific API, so this remains a narrow lesson rather than evidence about current GCC support.
- Scope: CMake target options changed together with validation or target dispatch; excludes explicitly documented shared fallbacks and provenance differences already handled by an existing supported mode.
- Applies by paths: `CMakeLists.txt`, `**/CMakeLists.txt`
- Applies by languages: `cmake`
- Applies by ir: `NONE`
- Applies by keywords: `PLUGIN_TARGET`, `EULER`
- Applies by change_kinds: `build`, `interface`, `option`
- Checks:
  - Enumerate the values accepted by option validation and help text, then enumerate target dispatch branches and compare the two sets.
  - Configure or test every newly accepted value and verify that it reaches the intended branch, definitions, and validation coverage.
  - Trace the stated support requirement and determine whether an existing generic or operating-system target already handles the compiler without a new public mode.
- Counterexamples:
  - Several documented values may intentionally share one fallback branch when their mapping is explicit and tested.
  - A compiler's vendor or community provenance alone does not require a distinct public target when an existing supported mode already handles it.
- Taste dimensions: `deterministic_configuration`, `explicit_invariants`, `test_oracle_quality`
- Source intents: `hgcc-plugin:62861:51532c85_24f32007`
- Related cards: `HG-EXP-19F458E526B92E5E`, `HG-EXP-76193B1B2BB8CD4F`, `HG-EXP-B740C5229AC86BE4`, `HG-EXP-BA5B9FFA975471A4`

## `HG-EXP-FDD6036F6610EDA9` - Keep optimizer-test options aligned with the active interface

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `required compatibility correction`.
- Judgment: When an optimizer control is replaced, resolve each legacy test option against the active option definition; remove obsolete controls, and add the replacement only when its default would not already select the intended mode.
- Reviewer intent: Protect optimizer-test meaning during option migrations by removing controls the active interface no longer accepts and relying on defaults only when they select the intended mode.
- Desired quality: Test directives that are supported, minimal, and unambiguous about the optimizer configuration being exercised.
- Rationale: An unsupported option can fail the harness, be ignored, or misstate coverage. A redundant replacement can likewise suggest that a mode is being forced when the default is doing the work.
- Scope: C++ plugin IPA tests affected by a boolean-to-numeric cost-control migration when the numeric default is effectively unlimited. It does not establish the name or behavior of any current upstream option: the supplied current-source record is a no-exact-hit limitation, and the follow-up edit is absent.
- Applies by paths: `plugin/testsuite/g++.dg/hcc1/ipa/ipa-if-combine-*.C`, `plugin/testsuite/g++.dg/hcc1/ipa/ipa-if-combine-1.C`
- Applies by languages: `c++`, `gcc-option`
- Applies by ir: `IPA`
- Applies by keywords: `dg-options`
- Applies by change_kinds: `test`, `option`
- Checks:
  - Extract every token from changed \`dg-options\` directives and resolve it to an option definition or compatibility alias at the review base; flag every unresolved token.
  - Trace the replacement control's initialized default and comparison logic to determine whether omitting it selects the intended cost-model mode.
  - Run the affected test after removing the legacy option and inspect both harness diagnostics and the pass oracle to confirm that the intended optimizer mode is unchanged.
  - Check neighboring finite-threshold tests and retain an explicit setting wherever the nondefault value is itself under test.
- Counterexamples:
  - A test intentionally setting a finite nondefault threshold to exercise filtering needs the explicit replacement control.
  - A diagnostic test whose stated purpose is rejection of a removed option may retain that token when it has a matching diagnostic oracle.
- Taste dimensions: `deterministic_configuration`, `diagnostic_precision`, `test_oracle_quality`
- Source intents: `hgcc:61069:5b70009b_55b632f6`
- Related cards: `HG-EXP-1D8647A26C2AFC7E`, `HG-EXP-6F38D2D61449E06B`, `HG-EXP-ECEC045B6516A673`

## `HG-EXP-FFD8EE99109496CD` - Question configurable widths used to build vector types

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Require a concrete explanation tied to visible constraints for the matching path. Do not impose exhaustive option tests, mandatory pre-query rejection, or a blanket all-target blocker from this evidence alone.`.
- Judgment: When a command-line-adjustable specialization size changes the vector element count used by an x86 capability helper, ask whether the values reaching that helper are normalized or bounded so the constructed type is suitable for the specific query.
- Reviewer intent: Check that the configurable specialization sizes reaching a target helper yield vector types suitable for that helper's capability query.
- Desired quality: The admitted size range and normalization make the helper's vector-type assumption reviewable.
- Rationale: The shown helper can increase its vector size from the configurable threshold and then constructs a vector type for a target query. The thread resolved the concern through an explanation about power-of-two normalization and a lower-bound gate, but those conditions are not shown in the supplied context; the evidence does not establish arbitrary-input behavior, all-target obligations, or unsafe failure behavior.
- Scope: Memory-specialization helpers in which a user-adjustable threshold directly changes the element count of a vector type passed to an x86 capability query.
- Applies by paths: `hcc1/specialize-mem.cc`, `hcc1/*mem*.cc`
- Applies by languages: `c++`, `gcc-option`
- Applies by ir: `TARGET`
- Applies by keywords: `mem_special_size`, `build_vector_type`, `target_supports_movmask_p`
- Applies by change_kinds: `implementation`, `option`
- Checks:
  - Trace the configurable size from parsing and normalization to every call of the target-capability helper in the changed path.
  - Verify that the claimed normalization and minimum gate are present on each relevant call path rather than relying only on a review assertion.
  - Derive the vector element counts produced by the visible constraints and inspect whether the specific type-construction and capability-query APIs accept those types.
  - If the necessary constraints or API behavior are not visible, keep the finding as an unresolved suitability question rather than asserting a downstream failure or an all-target rule.
- Counterexamples:
  - The vector width is fixed independently of the configurable threshold.
  - The configurable value affects only the transformation threshold and is not used to construct the queried vector type.
  - Visible normalization and gating constrain the helper to a demonstrated set of types accepted by the same capability query.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63281:07202021_9eee568f`
- Related cards: `HG-EXP-03874197EC05EA5E`
