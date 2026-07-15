# style_consistency

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-025B292F5CA59BF3` - Follow Local Spacing After Block-Comment Openers

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory, non-blocking style nit.`.
- Judgment: When adding or editing an ordinary hand-written block comment, follow the surrounding convention for spacing between the opening delimiter and prose.
- Reviewer intent: Keep hand-written block comments visually distinct from their delimiters and consistent with surrounding source.
- Desired quality: Readily recognizable and scannable prose comments and file headers with intentional delimiter spacing.
- Rationale: Consistent opening-delimiter spacing separates prose from syntax and avoids localized style drift without affecting behavior. Current evidence does not establish a global punctuation rule, so the judgment is limited to touched comments whose local convention is visible.
- Scope: Opening delimiters of added or edited hand-written prose block comments and file headers in vectorizer and IPA compiler-pass C++ sources.
- Applies by paths: `gcc/tree-vect*.cc`, `gcc/tree-vect-loop-multi-exit-condition.cc`, `plugin/hcc1/ipa*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `/*`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Inspect added or modified block-comment openers and identify ordinary prose placed immediately beside the delimiter.
  - Compare the opening form with nearby hand-written prose comments and file headers before requesting a spacing change.
  - Inspect the whitespace-only portion of the diff and confirm that quoted, imported, generated, verbatim, or layout-sensitive text is not altered.
  - For a file header, also verify that indentation and closing-delimiter placement remain consistent.
- Counterexamples:
  - A layout-sensitive diagram or verbatim fragment intentionally begins immediately after the delimiter.
  - Generated, imported, or machine-defined marker text has an independently required literal form.
  - A file header already matches adjacent hand-written sources and needs no formatting-only edit.
  - A construct is not an ordinary prose comment.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:60290:38f94eeb_db91e66a`, `hgcc:60493:91c0d343_72c8a4a7`
- Related cards: `HG-EXP-4E3DDBB289C60F3B`, `HG-EXP-62CDEE3AFD37EE4E`, `HG-EXP-644C62DE6B069F4F`, `HG-EXP-81C9BB749FE37CAB`, `HG-EXP-84251E0DB1EC70F7`, `HG-EXP-924049770E1C8736`, `HG-EXP-B95948EF08FBE1B2`, `HG-EXP-C2232A635BDB8C02`, `HG-EXP-E21149B0D72AA601`

## `HG-EXP-04BA8F8C2B19A10F` - Space control and nested-call parentheses consistently

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking formatting correction limited to the changed condition and the locally established conventions for its syntax.`.
- Judgment: In a changed handwritten condition, apply the surrounding convention for spacing after control keywords and before opening parentheses in nested call-like expressions.
- Reviewer intent: Make dense handwritten conditions easier to read by applying local whitespace conventions to both control syntax and nested call-like expressions.
- Desired quality: Readable, locally consistent spacing throughout a dense handwritten C++ condition.
- Rationale: Missing spaces around both the control construct and nested calls make a dense condition harder to scan and visually inconsistent with nearby handwritten code. The evidence supports a local formatting correction, not a component-wide formatter or compilation requirement.
- Scope: Changed handwritten C++ conditions in plugin pass code whose dense nested expressions use spacing inconsistent with nearby control and call-like constructs.
- Applies by paths: `plugin/hcc1/**/*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `TYPE_CANONICAL`, `TREE_TYPE`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect each changed dense condition and compare spacing around its control keyword and nested call-like expressions with nearby handwritten C++ constructs of the same kinds.
  - After reformatting, verify from the diff that operands and operators are unchanged and that the edit is limited to presentation.
- Counterexamples:
  - Generated code is governed by its generator, so a local output-only spacing edit would be misplaced.
  - A macro, operator, template construct, or language form follows a distinct established spacing convention.
  - The changed condition already follows the surrounding convention; density alone belongs to a separate line-wrapping review.
- Taste dimensions: `local_consistency`, `readability`
- Source intents: `hgcc:61074:e191fb1b_909fad58`
- Related cards: `HG-EXP-B6F4F87D7CB9EC5F`

## `HG-EXP-056047615FE942E1` - Keep Blank Shell Lines Free of Padding

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `non-blocking formatting nit`.
- Judgment: In edited shell-script regions, a blank line should contain no spaces or tabs; preserve indentation on nonblank commands and whitespace that embedded data actually requires.
- Reviewer intent: Keep edited scripts mechanically clean so invisible whitespace does not create review noise or trip formatting checks.
- Desired quality: Clean shell source without whitespace-only blank lines.
- Rationale: Whitespace-only lines add diff noise and can fail formatting checks without contributing structure or behavior. The frozen upstream API search is not informative for this formatting case; the cited checklist supports only the general no-trailing-whitespace convention.
- Scope: Blank lines in edited shell-script regions; excludes nonblank command indentation and whitespace-sensitive embedded data.
- Applies by paths: `build-script/build-plugin.sh`, `**/*.sh`
- Applies by languages: `shell`
- Applies by ir: `NONE`
- Applies by keywords: `git-diff-check`
- Applies by change_kinds: `script`
- Checks:
  - Run \`git diff --check\` on the changed shell-script paths and inspect every whitespace error in an added or modified line.
  - Display changed lines with whitespace made visible and confirm that visually blank lines contain zero characters.
  - Before removing spaces, determine whether the line belongs to a heredoc or other whitespace-sensitive embedded payload.
- Counterexamples:
  - Indentation before a nonblank shell command is not a whitespace-only blank line.
  - Spaces inside a heredoc carrying fixed-width or otherwise whitespace-sensitive data may be intentional.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:62861:7dca81c7_47fa5568`
- Related cards: `HG-EXP-24EDC3FAC0EC2586`, `HG-EXP-9BA90D2FA8959412`

## `HG-EXP-05FCC5BCEAA5BED6` - Name set-bit helpers by the exact operation they return

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory; the source judgment was a tentative naming improvement rather than a correctness requirement.`.
- Judgment: For a newly introduced helper that finds the most-significant set bit or its position, use conventional terminology that states whether the result is a bit mask, an index, or a numeric value.
- Reviewer intent: Make a new bit helper immediately recognizable and distinguish a bit position from a mask or numeric maximum.
- Desired quality: Precise, conventional terminology aligned with the helper's actual return semantics and nearby naming practice.
- Rationale: Operation-specific terminology reduces interpretation cost and makes helpers easier to search for and distinguish. The captured outcome does not establish the final identifier, and the frozen source search found no exact API hit, so this card cannot prescribe one spelling or require renaming an established interface.
- Scope: New file-local bit helpers in plugin C++ code whose names must distinguish a most-significant-set-bit position from a mask or maximum.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `msb`, `highest_bit`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - Read the implementation and every changed caller to determine whether the return value is a mask, a zero-based position, or a numeric maximum.
  - Search neighboring code for established names for the same operation and prefer the locally recognizable terminology.
  - Check the name against boundary behavior, including the zero-input case, so it does not promise semantics the implementation lacks.
  - Identify external callers before requesting a rename and account for compatibility if the helper is already an established interface.
- Counterexamples:
  - Do not rename an established public API solely to impose a preferred abbreviation without weighing compatibility.
  - A helper returning a numeric maximum is not an MSB-position helper even if its implementation uses a highest-set-bit operation.
  - A subsystem-specific conventional term can be clearer than a globally familiar abbreviation within that subsystem.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`, `terminology_precision`
- Source intents: `hgcc:61074:3aab1aba_ff340d23`
- Related cards: `HG-EXP-6FBB9625C50C7C80`

## `HG-EXP-069F58991F0D826B` - Align label-producing macros with the labels they emit

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory, non-functional formatting nit after expansion and local convention are verified.`.
- Judgment: When a macro invocation expands directly to switch labels, indent the invocation at the surrounding label level rather than as a statement in a case body.
- Reviewer intent: Make macro-expanded control-flow structure visually legible by formatting the invocation according to the syntactic construct it emits.
- Desired quality: Switches remain scannable even when labels are introduced through macros.
- Rationale: Label-level indentation exposes the macro's control-flow role; body-level indentation misleadingly presents it as an executable statement. The frozen upstream search found no exact macro hit, and the authoritative evidence supports GNU indentation and consistency with surrounding code but not this specific macro pattern, so the judgment remains narrow.
- Scope: C++ plugin switch code where a changed macro is verified to emit labels and adjacent explicit labels establish the applicable indentation convention.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/tree-heap-array-elimination.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `CASE_IV`
- Applies by change_kinds: `implementation`
- Checks:
  - Read or preprocess each changed macro invocation inside a switch and verify whether its expansion consists of one or more case or default labels.
  - Compare the invocation's column with adjacent explicit labels and verify that statements belonging to the resulting case remain one indentation level deeper.
  - Confirm the surrounding file follows the same label-level convention before requesting a whitespace-only change.
- Counterexamples:
  - A macro that expands to an ordinary statement within a case body should remain at body indentation.
  - A source class governed by a different established indentation convention does not inherit this local formatting judgment.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:60675:2f3b49d9_b5e1d2f1`
- Related cards: `HG-EXP-693F7DBB1C2E4412`, `HG-EXP-97568C9E101B6716`

## `HG-EXP-06B4D4BE7A850CA3` - Do not create accidental section breaks with blank lines

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `explicitly non-functional whitespace nit`.
- Judgment: Keep blank-line spacing between adjacent top-level tuning definitions consistent with the surrounding header, removing surplus empty lines unless they delimit an intentional section.
- Reviewer intent: Keep adjacent tuning definitions compact and prevent surplus whitespace from implying structure that the file does not contain.
- Desired quality: Consistent source layout in which vertical spacing corresponds to real section boundaries.
- Rationale: An oversized blank-line run adds visual noise and can imply a conceptual boundary between definitions that remain part of the same group. The available coding-style evidence supports following surrounding layout but specifies no exact blank-line count, and the frozen source search found no exact hit, so this remains a narrow whitespace preference.
- Scope: Adjacent top-level tuning-cost definitions in x86 backend headers where added blank lines do not accompany a heading or intentional section boundary.
- Applies by paths: `gcc/config/i386/*cost*.h`, `gcc/config/i386/x86-tune-costs.h`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `processor_costs`
- Applies by change_kinds: `implementation`
- Checks:
  - Show whitespace in the diff and count the blank lines introduced between the closing initializer and the next top-level definition.
  - Compare that spacing with adjacent definition boundaries in the same logical section.
  - Look for a heading, comment, preprocessor boundary, or conceptual change that would make additional vertical separation intentional.
  - Reduce the whitespace and confirm that the resulting layout matches neighboring boundaries without joining tokens or comments.
  - Review the final hunk to ensure the cleanup is limited to spacing and does not create unrelated formatting churn.
- Counterexamples:
  - Extra vertical space is appropriate when it separates documented sections or distinct conceptual groups in the surrounding header.
  - A normal separator matching adjacent top-level definitions is not surplus whitespace.
  - Removing blank lines that keep a heading attached to its section would make the structure less clear.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:60130:42669aa3_30a3ec40`

## `HG-EXP-06BA5A7D8693FDE5` - Keep Touched Target Conditions Free of Trailing Whitespace

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `formatting nit`.
- Judgment: Newly touched source lines should not introduce trailing whitespace; correct the whitespace without changing the condition's tokens or control flow.
- Reviewer intent: Remove whitespace-only noise from the edited processor condition without expanding the finding into a semantic rewrite.
- Desired quality: A clean, locally consistent diff that passes whitespace checks and preserves the condition's meaning.
- Rationale: Trailing whitespace contributes no semantics, distracts review, and fails standard diff checks. A symbol-based current-source lookup cannot verify a historical whitespace-only repair, but authoritative style evidence independently requires source to contain no trailing whitespace.
- Scope: Whitespace on a newly edited processor-tuning condition in x86 target C++ source. The current-source evidence does not prove whether the historical line was repaired.
- Applies by paths: `gcc/config/i386/i386.cc`, `gcc/config/i386/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `PROCESSOR_C86_4G_M3`
- Applies by change_kinds: `implementation`
- Checks:
  - Run git diff --check on the patch and require no trailing-whitespace findings on added or modified lines.
  - Compare the corrected processor condition token-for-token with the prior version and verify that only whitespace changed.
  - Compare indentation and line wrapping with adjacent processor cases in the same conditional.
- Counterexamples:
  - Whitespace represented inside a string literal or test datum is semantic content, not trailing file whitespace.
  - Untouched legacy whitespace outside the patch is not evidence that a narrow formatting fix must include unrelated cleanup.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:64039:54b524cb_3eaf5e74`
- Related cards: `HG-EXP-644C62DE6B069F4F`, `HG-EXP-98BD2AD810559974`, `HG-EXP-D7BB9C508E94B560`

## `HG-EXP-0733F03A34ABB604` - Remove Accidental Repeated Spaces from Prose Comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor, non-blocking formatting correction with no behavioral implication.`.
- Judgment: Remove repeated interior spaces from prose comments when they are accidental, while preserving whitespace used for indentation, alignment, diagrams, examples, or an established local sentence-spacing convention.
- Reviewer intent: Remove accidental whitespace noise from explanatory prose without damaging layout or conventions that carry meaning.
- Desired quality: Polished, locally consistent comment prose with intentional whitespace and preserved structured layout.
- Rationale: Accidental repeated spaces create visual noise and later cleanup churn, but mechanical normalization can damage structured documentation. Current evidence does not validate the historical typography, so this remains a narrow, non-behavioral formatting preference.
- Scope: Interior whitespace in newly touched prose comments within C++ loop-transformation sources and plugin headers, excluding indentation and structured comment blocks.
- Applies by paths: `gcc/tree-ssa-loop*.cc`, `gcc/tree-ssa-loop-manip.cc`, `hcc1/include/*.h`, `hcc1/include/ipa-struct-reorg.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `epilog`, `safety`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Inspect added or modified comment lines with whitespace visible and flag interior runs of two or more spaces between prose words, excluding leading indentation.
  - Classify each run by comparing nearby comments and determine whether it serves alignment, a table, a diagram, a continuation, an annotated example, or an intentional sentence-spacing convention.
  - Apply the smallest whitespace-only correction to accidental prose spacing.
  - Review the diff and a monospace rendering to confirm that code, wrapping, indentation, columns, and other structured layout remain unchanged.
- Counterexamples:
  - Repeated spaces align a table, ASCII diagram, continuation block, field description, or annotated code fragment.
  - The surrounding project convention intentionally uses additional spacing at sentence boundaries.
  - Executable indentation and macro continuations are outside this comment-specific judgment.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:63210:5383aa6a_86d97e08`, `hgcc:62594:6fdcdbea_afed4112`
- Related cards: `HG-EXP-186ABED10D3DA7B0`, `HG-EXP-4E3DDBB289C60F3B`, `HG-EXP-536C549ABC4D26F3`, `HG-EXP-644C62DE6B069F4F`, `HG-EXP-C147F52236791B9B`, `HG-EXP-D5AE70EC5783E4B5`

## `HG-EXP-083D31DFB2C52CEB` - Align adjacent function-leading comments as one local run

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Direct nonfunctional style correction across the affected comment run.`.
- Judgment: When editing a run of comparable multiline comments before functions, align their text and continuation columns consistently with the surrounding local style.
- Reviewer intent: Preserve the visual association between adjacent functions and their documentation by applying one local alignment convention.
- Desired quality: Consistent, scannable formatting across comparable handwritten function comments.
- Rationale: Stable local columns make function boundaries easier to scan and prevent formatting drift. The exact target column was not established, verification found no exact upstream API hit, and the cited checklist supports formatting consistency only generally; the local run must therefore supply the convention.
- Scope: A contiguous run of handwritten function-leading comments in plugin C++ source; the evidence supports local consistency, not a repository-wide fixed comment column.
- Applies by paths: `hcc1/*.cc`, `hcc1/ipa-branch-reorder.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `ipa`
- Applies by change_kinds: `documentation`
- Checks:
  - Inspect the complete adjacent run, not only the commented line, and identify the prevailing first-line and continuation indentation.
  - Compare only comments with the same syntactic role and normalize inconsistent columns to the observed local pattern.
  - View the diff with whitespace visible and verify that comment text remains associated with the intended function declaration.
  - Exclude generated text and confirm that the formatting-only edit changes no program tokens.
- Counterexamples:
  - Generated comments or tool-formatted blocks should follow their generator rather than a handwritten neighboring column.
  - Doxygen tags, nested lists, examples, or deliberate visual diagrams can require indentation different from ordinary function-leading prose.
  - No stable local pattern exists; choosing an arbitrary new column would exceed the evidenced request.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:63087:60938462_dc4b916b`
- Related cards: `HG-EXP-1429033FD8DBF861`, `HG-EXP-5C7ED52A1F0456A9`

## `HG-EXP-09D7A3613C7A3E9B` - Keep direct truth tests visually direct

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `low-strength style nit`.
- Judgment: Omit inner parentheses around an if-condition that is only a direct scalar or pointer truth test when they do not protect precedence, macro expansion, or useful disambiguation.
- Reviewer intent: Keep trivial control-flow predicates immediately readable.
- Desired quality: Concise, idiomatic C++ conditions without meaningless grouping.
- Rationale: Redundant grouping makes a trivial predicate appear more complex without changing its parse. Verification found no exact current-source API hit and no authoritative source establishing this precise style preference, so it remains a low-strength local taste judgment.
- Scope: C++ if-statements whose entire condition is a direct scalar or pointer truth test.
- Applies by paths: `hcc1/*.cc`, `hcc1/tree-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `if`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm that the entire condition is one direct scalar or pointer truth test rather than a compound expression.
  - Apply C++ precedence rules and inspect macro boundaries to verify that removing the inner parentheses cannot change grouping or expansion safety.
  - Remove only the redundant grouping and compile the affected target to confirm that parsing and behavior are unchanged.
- Counterexamples:
  - Parentheses protect the grouping of operators in a compound condition.
  - The expression crosses a macro boundary or the grouping usefully disambiguates a nontrivial predicate.
- Taste dimensions: `syntactic_economy`, `local_consistency`
- Source intents: `hgcc-plugin:63219:9196ee96_189c95c5`
- Related cards: `HG-EXP-C4029D6F7F0076D5`, `HG-EXP-D216F88C7A40E35C`, `HG-EXP-F5F98B32BC16BED5`

## `HG-EXP-0A0D8CFA4C3761DC` - Keep Equivalent Comments Consistent Within New Source Files

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor formatting nit confined to the new implementation; apply only after confirming the governing guidance and a clear permitted local convention.`.
- Judgment: In a newly added plugin C++ file, use one permitted local comment form consistently for role-equivalent ordinary comments; preserve distinct forms that communicate different roles, and do not infer a repository-wide syntax mandate.
- Reviewer intent: Establish a coherent comment convention in a new implementation without changing semantically distinct comment roles or expanding the patch into legacy cleanup.
- Desired quality: Project-conforming formatting with a clear local convention, preserved comment meaning, and focused patch scope.
- Rationale: Consistent treatment of equivalent comments improves scanning and gives later maintainers a clear local model. Different forms can legitimately distinguish licenses, documentation, directives, or multiline explanations, and the available verification does not establish a universal preference between comment syntaxes.
- Scope: Newly added plugin C++ implementations that visibly mix permitted comment forms for equivalent ordinary comments. Excludes semantic distinctions between comment roles, legacy-wide cleanup, and any claim that one syntax is universally preferred.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/tree-reference-argument-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `comment`
- Applies by change_kinds: `implementation`, `new_file`
- Checks:
  - Inventory both comment forms in added lines and classify each occurrence as an ordinary comment, license header, documentation block, directive, or multiline explanation.
  - Compare role-equivalent comments within the new file and consult the applicable project or subsystem guidance to confirm that the proposed local form is permitted.
  - When equivalent ordinary comments mix forms without a functional reason, normalize only the in-scope comments and inspect the diff for unrelated legacy conversions or churn.
  - Verify that edited comments preserve directive text, examples, explanatory content, and balanced delimiters.
  - Build the touched plugin target after normalization to catch an accidentally unbalanced comment delimiter.
- Counterexamples:
  - Different forms intentionally distinguish a license or documentation block from short implementation notes.
  - A naturally multiline explanation uses block-comment syntax while ordinary comments use line-comment syntax.
  - An established legacy file consistently follows another permitted convention and is receiving only a focused functional edit.
  - Uniformity would require widespread unrelated cleanup outside the new implementation.
  - The project explicitly disallows the locally selected syntax.
- Taste dimensions: `focused_patches`, `local_consistency`
- Source intents: `hgcc:59504:e4014239_d8f21a30`, `hgcc:59504:ffc57d50_1859a91c`
- Related cards: `HG-EXP-156508E8D71692B9`, `HG-EXP-62688669326BA953`

## `HG-EXP-0A3D5D943267B2B8` - Keep generated enum families visually coherent

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking naming suggestion unless inconsistent generation causes a collision or consumer mismatch.`.
- Judgment: Identifiers generated as one enum family should follow a coherent casing convention unless a differently cased segment has documented semantics or a compatibility constraint.
- Reviewer intent: Make related generated identifiers recognizable as one family while preserving casing differences that carry real semantics or compatibility obligations.
- Desired quality: Predictable and semantically meaningful casing across generated enum values.
- Rationale: Unexplained mixed casing makes a prefix look as though it belongs to a different identifier category and obscures the relationship among generated values.
- Scope: New or modified internal enum identifiers generated from escape-reason names in the struct-reorganization plugin.
- Applies by paths: `plugin/hcc1/**/*.h`, `plugin/hcc1/include/ipa-struct-reorg.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `NUM`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Preprocess the changed header or inspect the generating macro expansion to enumerate every emitted enum identifier in the family.
  - Compare prefix and suffix casing across the complete family and identify any segment whose different casing conveys documented semantics.
  - Search consumers and exported artifacts for compatibility dependencies before renaming generated identifiers, then build all affected call sites.
- Counterexamples:
  - An externally fixed or serialized identifier spelling cannot be changed without a compatibility migration.
  - An all-uppercase token is an established macro constant rather than a member of the generated enum family.
  - Different casing deliberately separates distinct semantic categories and that distinction is documented.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:61074:c1cacfa8_35a54d64`
- Related cards: `HG-EXP-50CD19C8933EEE6A`, `HG-EXP-9CA20101BE0746BA`, `HG-EXP-C5FF2B8FC5F83BF4`

## `HG-EXP-0B151A60B85C1780` - Normalize touched control-flow blocks without semantic churn

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Formatting nit only; request cleanup but do not present it as a redesign or correctness objection.`.
- Judgment: For added or materially edited C++ control flow, match surrounding spacing, brace placement, and indentation, remove trailing whitespace, and keep formatting cleanup behavior-neutral.
- Reviewer intent: Make nested control flow easy to parse and keep whitespace noise out of the patch.
- Desired quality: Readable nesting, locally consistent C++ layout, and whitespace-clean diffs.
- Rationale: Irregular conditional spacing and indentation obscure nesting, while trailing spaces add meaningless diff noise. Keeping cleanup local and behavior-neutral preserves review focus on the actual control-flow logic.
- Scope: Newly modified nested conditionals and loops in plugin utility C++ sources. The frozen API search found no exact hit and offers no evidence about local formatting; the judgment depends on the touched diff and surrounding style.
- Applies by paths: `plugin/hcc1/plugin-utils.cc`, `plugin/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `if`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare each touched conditional, loop, and brace with adjacent code for spacing, brace placement, and indentation of nested bodies and continuation lines.
  - Run \`git diff --check\` and remove every trailing-whitespace error in the touched block.
  - Compare the normal diff with \`git diff -w\`; investigate any token, condition, or brace change that is not explained solely by whitespace.
  - Re-read the reformatted nesting from outer loop to inner condition and confirm that statement ownership and control flow are unchanged.
- Counterexamples:
  - Generated or imported code may be required to preserve an external layout and should not be normalized opportunistically.
  - A patch that changes a condition, moves a brace across a statement boundary, or alters loop nesting needs semantic review and cannot be accepted as formatting-only.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:60584:7ad8dfa4_73234442`
- Related cards: `HG-EXP-10D6A6278E848BC4`, `HG-EXP-32A5CB23B0D1598E`, `HG-EXP-50A09A510A46873E`, `HG-EXP-7061C996D6C6B9C4`, `HG-EXP-98BD2AD810559974`, `HG-EXP-9E55C46616C6C775`, `HG-EXP-C4029D6F7F0076D5`, `HG-EXP-CFDA099F56EF5272`, `HG-EXP-D216F88C7A40E35C`, `HG-EXP-F5F98B32BC16BED5`

## `HG-EXP-0B7810B726F62287` - Correct local spacing in compact inline predicates

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Explicit minor formatting correction; the evidence does not support mandating a multiline definition.`.
- Judgment: Apply the surrounding header's established spacing to a new compact inline predicate. A formatting nit alone does not establish that its body must be expanded onto multiple lines.
- Reviewer intent: Make a newly added inline predicate follow the surrounding header's basic spacing conventions without changing its semantics.
- Desired quality: Readable, locally consistent formatting for a small inline helper.
- Rationale: The added definition omitted spacing visible in nearby compact helpers, while the same declaration block contained both compact and expanded definitions. The evidence therefore supports a local formatting correction but not the claim that one-line layout is an isolated or forbidden form.
- Scope: Hand-written C++ plugin headers adding or editing a short inline predicate in a declaration block with nearby formatting precedents.
- Applies by paths: `hcc1/include/*.h`, `hcc1/include/ipa-struct-reorg.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `only_escape_return`, `does_not_escape`, `escape_return`
- Applies by change_kinds: `interface`
- Checks:
  - Compare spacing around the changed helper's declarator, braces, operators, and return expression with nearby compact inline definitions in the same declaration block.
  - Apply only the whitespace or line-layout corrections supported by those local precedents.
  - Inspect the whitespace-ignored diff and confirm that the predicate's comparison and return semantics are unchanged.
- Counterexamples:
  - Do not expand a compact helper solely because multiline layout is possible when neighboring helpers also use a compact form.
  - Treat parameterizing or otherwise redesigning the predicate as a separate semantic review question, not as part of the formatting correction.
  - A generated or formatter-controlled header should follow its generator or formatter rather than a hand-applied preference.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:64107:e80e6428_f534da2b`
- Related cards: `HG-EXP-5337C1C31E47FC27`, `HG-EXP-F5953C9D9FC84B37`

## `HG-EXP-0C28B3741F0B406F` - Name related resources by unit and role

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory naming recommendation`.
- Judgment: Use a common naming stem for related resource quantities that share a unit, and distinguish their roles with consistent qualifiers.
- Reviewer intent: Make relationships among resource-accounting variables visible through consistent vocabulary.
- Desired quality: Accounting code whose names reveal shared units while preserving distinctions between roles.
- Rationale: Consistent vocabulary makes capacity, demand, and remainder quantities easier to compare during review. The frozen current-source search found no exact implementation hit, so the recommendation is limited to the evidenced estimator shape.
- Scope: Related signed immediate-capacity variables in one x86 operation-cache estimator where roles and units are shared.
- Applies by paths: `gcc/config/i386/*.cc`, `gcc/config/i386/i386-features.cc`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `immediate`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - List the changed accounting variables with their units and roles, then compare their stems and qualifiers.
  - Search all uses of each renamed variable and verify that declarations, calculations, comments, and dumps use the same vocabulary.
  - Build the affected target code after the rename to catch missed references.
- Counterexamples:
  - Do not force matching stems onto quantities with different units or semantics merely because they participate in the same calculation.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:62082:a2b80b84_5f2437c3`
- Related cards: `HG-EXP-1E15013E1DFF9DAE`, `HG-EXP-A5DE6AC10184E71F`

## `HG-EXP-0CC533E6B4790069` - Prefer concise, pass-aligned LTO section names

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `minor_recommendation`.
- Judgment: When adding a pass-related LTO section name, prefer a short, recognizable abbreviation when that matches the surrounding table and the pass name used by the same patch.
- Reviewer intent: Keep a newly introduced pass-related section name brief and aligned with the pass terminology used by the patch.
- Desired quality: Concise, locally consistent LTO section names that remain recognizable from the associated pass.
- Rationale: A compact spelling can fit nearby section-name style while retaining a recognizable link to the pass. The evidence supports a local naming preference for a new entry, not a producer-consumer, serialization, or compatibility invariant.
- Scope: New pass-related entries in an LTO section-name table where a concise abbreviation can express the same current pass terminology; established-tag compatibility is outside this lesson.
- Applies by paths: `gcc/lto-section-in.cc`, `gcc/lto-section*.cc`
- Applies by languages: `c++`
- Applies by ir: `LTO`, `IPA`
- Applies by keywords: `lto_section_name`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - For each newly added or renamed pass-related entry, compare the label with the pass name used by the same patch and identify any stale terminology.
  - Compare the label's length and abbreviation pattern with neighboring entries in the same table, and confirm that the shortened form remains recognizable in context.
  - Determine whether the entry is newly introduced; if it is established, require separate evidence before applying this style preference to a rename.
- Counterexamples:
  - An established section name with external or compatibility constraints should not be changed solely to satisfy this local brevity preference.
  - A longer spelling is preferable when the proposed abbreviation is ambiguous or departs from the surrounding table's style.
- Taste dimensions: `local_consistency`, `concise_naming`
- Source intents: `hgcc:59464:f4cec634_4beaee6a`
- Related cards: `HG-EXP-8B268D3A5C174643`

## `HG-EXP-0D26520A1E124F7E` - Make Indentation Reveal Control-Flow Depth

- Lifecycle: `active`; kind: `taste`; generality: `gcc_domain`; enforcement: `minor formatting follow-up`.
- Judgment: For newly added or substantially reformatted multi-line control flow in GCC C++ sources, indent continuation and body lines according to their syntactic depth and the established surrounding GNU style.
- Reviewer intent: Protect the visual correspondence between syntactic nesting and indentation whenever a control block is expanded or newly braced.
- Desired quality: GNU two-space indentation in which continuations and body statements expose the actual control-flow hierarchy.
- Rationale: Misleading visual depth slows parsing, can conceal brace-alignment errors, and creates avoidable style-only review churn. The frozen current-source search produced no exact implementation hit and therefore does not establish the state of any present block; verified coding-style guidance supplies the transferable basis.
- Scope: New or substantially reformatted multi-line control blocks in GCC C++ sources; excludes semantic changes and intentionally aligned constructs that follow an established local convention.
- Applies by paths: `gcc/**/*.cc`, `gcc/varasm.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `if`
- Applies by change_kinds: `implementation`
- Checks:
  - Parse each changed condition and mark every syntactic nesting level; compare the leading column of each changed continuation and body line with that map.
  - Compare the changed block with adjacent control blocks and verify two-space GNU indentation unless an established local continuation alignment applies.
  - Compare the non-whitespace tokens before and after reindentation to confirm that the formatting correction does not alter control flow or logging behavior.
- Counterexamples:
  - A continuation deliberately aligned with an opening delimiter under an established local convention is not evidence that its syntactic depth is obscured.
  - Changing or simplifying the condition is outside this formatting-only judgment even if it would reduce nesting.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:63642:419e4f05_556e03b2`
- Related cards: `HG-EXP-32A5CB23B0D1598E`, `HG-EXP-50A09A510A46873E`, `HG-EXP-8AB16DFBBFACD949`, `HG-EXP-8E777C203A544A97`

## `HG-EXP-0ED49CB6566DFC4C` - Match platform qualifiers to the API contract

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `recommendation`.
- Judgment: When a shared utility's contract is platform-independent, name it for its semantic operation rather than the backend associated with its current implementation; retain a platform qualifier when the contract itself is target-specific.
- Reviewer intent: Avoid making a shared utility interface appear tied to one backend when its intended operation is platform-independent.
- Desired quality: Shared utility names whose advertised platform scope matches the abstraction they expose.
- Rationale: A backend name in a shared declaration communicates an architecture dependency even when the intended abstraction is an operation. This lesson supports reviewing that signal but does not establish cross-target implementations, prescribe a final spelling, or require an ownership prefix.
- Scope: New or renamed declarations in shared plugin utility headers where a backend-qualified name is proposed for an operation-level abstraction; actual multi-target support must be established separately.
- Applies by paths: `hcc1/include/plugin-utils.h`, `hcc1/include/*.h`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `x86`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - For each new or renamed shared utility declaration with a backend token in its name, inspect its signature and API comment to determine whether backend dependence is part of the contract or only an implementation detail.
  - When the contract is operation-level, compare platform-neutral candidate names with neighboring shared utility names and choose one that describes the operation without promising unsupported target coverage.
  - Verify that any claim of platform independence follows from the interface abstraction shown by the diff; do not infer multi-target implementation support from the rename alone.
- Counterexamples:
  - Keep a platform qualifier when the exposed contract directly depends on a backend-specific builtin, register, mode, or calling convention.
  - A file-local backend implementation helper may legitimately carry a platform name even when a separate shared wrapper has a platform-neutral contract.
- Taste dimensions: `naming_clarity`, `abstraction_alignment`
- Source intents: `hgcc-plugin:63281:269657f7_83cec127`
- Related cards: `HG-EXP-AF9227B9A12233F7`, `HG-EXP-D9F07FA35496141F`

## `HG-EXP-10D6A6278E848BC4` - Match local formatting without semantic churn

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor formatting nit; expect a local token-preserving fix and no behavioral rewrite.`.
- Judgment: Format newly added declarations and nested calls like same-level neighboring code, and keep the correction token-preserving unless a separate semantic defect is demonstrated.
- Reviewer intent: Make an added declaration and nested calls scan like their surrounding block without changing the computation.
- Desired quality: Consistent local indentation and call spacing that minimize review noise in transformation code.
- Rationale: Irregular indentation and compressed nested calls obscure structure and create avoidable review noise, but they do not by themselves establish a transformation defect. The requested exact edit and corrected line are unavailable, the frozen source search found no exact hit, and the authoritative checklist supports only the general expectation of GCC-style formatting.
- Scope: New declarations and nested call expressions in plugin C++ loop-transformation code when their layout visibly disagrees with same-level neighbors. It does not diagnose current upstream source or justify wholesale reformatting.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/tree-ssa-loop-eliminate-condition-branch.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `build_int_cst`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare the added declaration's leading indentation with adjacent declarations and statements at the same brace depth.
  - Compare spacing in each nested function call with nearby calls governed by the same local style.
  - Render whitespace visibly, then compare the pre- and post-fix token sequence to confirm that only formatting changed.
  - Limit the final diff to the touched line or directly dependent continuation lines unless broader formatting is separately justified.
- Counterexamples:
  - A line that already follows local continuation rules does not need reformatting merely because another valid layout exists.
  - Do not infer a semantic loop-transformation defect from spacing alone or combine a formatting nit with unrelated cleanup.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:61210:1fa6ebb6_6da35ec5`
- Related cards: `HG-EXP-0B151A60B85C1780`, `HG-EXP-5337C1C31E47FC27`, `HG-EXP-97568C9E101B6716`, `HG-EXP-D0F45EC4A9C9FECF`, `HG-EXP-EEE9F4A8E26A9E35`

## `HG-EXP-1429033FD8DBF861` - Preserve local sentence spacing in edited comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory formatting consistency across analogous touched comments`.
- Judgment: When surrounding GCC-style prose consistently uses two spaces after sentence-ending punctuation, apply that spacing to analogous edited comments, including before continued prose or a comment terminator.
- Reviewer intent: Keep edited source prose visually consistent with the established local typography.
- Desired quality: Predictable sentence boundaries and low-churn comment formatting.
- Rationale: Uniform sentence spacing makes prose boundaries predictable without affecting compiled behavior. The current-source match only locates the relevant token in code and does not verify sentence spacing; the cited style guide establishes general formatting discipline, not a universal two-space mandate.
- Scope: New or edited English prose comments in plugin C++ sources and headers that demonstrably follow the two-space sentence convention.
- Applies by paths: `hcc1/include/plugin-utils.h`, `hcc1/include/*.h`, `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `MEM_REF`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Search added or edited prose comments for sentence-ending punctuation followed by one space or an immediate terminator, then compare each occurrence with nearby comments.
  - Classify periods inside identifiers, abbreviations, URLs, and directive syntax before proposing a spacing change.
  - Re-scan analogous comments in the touched files so the cited occurrence is not corrected in isolation.
- Counterexamples:
  - A period inside an identifier, abbreviation, URL, or directive is not a sentence boundary.
  - Do not impose two-space typography on a file that consistently follows another convention or on generated text and string literals.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:63925:35f69851_bb7e10a4`
- Related cards: `HG-EXP-083D31DFB2C52CEB`, `HG-EXP-4638750BFDFA25F6`, `HG-EXP-8F2D3BA376912D46`

## `HG-EXP-1442F4582B22E599` - Resolve prerequisites before dependent loop lookup

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `non_blocking_nit`.
- Judgment: When guard or skip construction depends on a required loop exit edge, retrieve and validate that edge before performing guard-block lookup or other dependent work.
- Reviewer intent: Make the transformation's dependency order visible and avoid downstream work before a required CFG prerequisite is known.
- Desired quality: Prerequisite-first transformation logic with clear and economical failure paths.
- Rationale: Prerequisite-first ordering exposes the routine's dependency structure and avoids work that cannot be used when the prerequisite is absent. The current-source record is a no-exact-hit limitation and does not establish the present ordering of any current implementation.
- Scope: Epilog-loop transformation routines that derive guard or skip state from a latch exit edge.
- Applies by paths: `gcc/tree-ssa-loop-manip.cc`, `gcc/tree-ssa-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`
- Applies by keywords: `exit_edge`
- Applies by change_kinds: `implementation`
- Checks:
  - Build a dependency map for the routine and identify every operation whose result is usable only when the required exit edge exists.
  - Move edge retrieval ahead of dependent lookup and verify that no required side effect or diagnostic is skipped on the early-failure path.
  - Confirm that the reordered edge and guard queries observe the same CFG state and that no intervening mutation previously affected their results.
  - Exercise both successful construction and every supported missing-prerequisite path, confirming that dependent work is not performed after failure.
- Counterexamples:
  - Do not reorder the edge query ahead of an operation that is required to determine which exit edge is relevant.
  - A lookup with an independent required side effect or diagnostic is not merely disposable dependent work.
  - If the prerequisite can never be absent by contract, its handling must also make that invariant explicit rather than silently treating it as routine failure.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:62594:9be7684d_cf4c4ac9`
- Related cards: `HG-EXP-17C4784F8FE78CB2`

## `HG-EXP-155AF815DF7E0064` - Avoid Redundant Rebinding Around STRIP_NOPS

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking idiom and clarity recommendation; remove the intermediate only after use analysis proves that it has no independent meaning, with stronger concern only when misleading rebinding obscures ownership-sensitive behavior.`.
- Judgment: When STRIP_NOPS produces the only form of a mutable local needed afterward, normalize that local directly rather than introducing a second binding solely to assign the result back.
- Reviewer intent: Make destructive expression normalization visually direct and avoid temporary local state that carries no distinct meaning.
- Desired quality: Clear, idiomatic tree normalization with minimal local state and unambiguous data flow.
- Rationale: A one-use temporary followed by reassignment adds noise, can imply an independent semantic or ownership role, and creates an opportunity to use old and normalized forms inconsistently. Current exact hits show both direct-lvalue and separate-result forms, so the judgment rejects only a redundant round trip, not every separate normalized binding.
- Scope: GCC C++ tree-expression normalization using STRIP_NOPS where a mutable local is completely replaced by its normalized form and the intermediate binding has no independent role.
- Applies by paths: `gcc/tree-*.cc`, `gcc/tree-loop-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `STRIP_NOPS`
- Applies by change_kinds: `implementation`
- Checks:
  - List every use of the original local and the normalization temporary and determine whether the pre-normalized binding is needed after normalization.
  - Verify that the macro argument is a mutable local suitable for direct rebinding before removing a separate result binding.
  - When the temporary only receives STRIP_NOPS and is immediately assigned back while the original form has no remaining use, replace the sequence with direct normalization of the original local.
  - After simplification, verify that no branch, diagnostic, or later operation requires the pre-normalized expression.
  - Confirm that the removed local carried no distinct type, lifetime, ownership, semantic, or explanatory role.
  - Compile the affected component and compare relevant dumps or tests for unchanged behavior.
  - Search the changed hunk for a normalization temporary followed by reassignment to the source local and require a distinct use or role to justify retaining both.
- Counterexamples:
  - Both the original and normalized bindings are used later, so a distinct result preserves meaningful data flow.
  - A named normalized value has a distinct semantic, explanatory, ownership, or lifetime role.
  - The result-returning form intentionally initializes a separate binding while leaving the source binding available.
  - A STRIP_NOPS result used to initialize a genuinely separate value is not redundant merely because direct in-place syntax exists.
- Taste dimensions: `gcc_idiom_clarity`, `local_consistency`, `minimal_code`
- Source intents: `hgcc:63074:2bcd0c3a_1121561a`, `hgcc:63074:f955601f_0b88f0a4`
- Related cards: `HG-EXP-5A63DE81CB3FE38E`

## `HG-EXP-156508E8D71692B9` - Match multiline comments to the local handwritten style

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory style correction, expected only when the local convention is unambiguous.`.
- Judgment: When surrounding handwritten C++ consistently uses one form for multiline explanatory comments, format a newly edited explanation the same way.
- Reviewer intent: Protect scanability and avoid style-only churn by making newly edited multiline explanations follow a clearly established nearby comment form.
- Desired quality: Handwritten explanatory comments whose delimiters, continuation indentation, and terminators are locally consistent.
- Rationale: A stable local form makes explanations easier to scan and avoids repeated formatting review. The frozen current-source search returned only a no-exact-hit limitation and supplies no current style example; no supplied authoritative evidence establishes a repository-wide comment-form rule, so this remains a limited local judgment.
- Scope: Newly edited multiline explanatory comments in handwritten GCC-style C++ plugin implementation files with an unambiguous local convention.
- Applies by paths: `hcc1/ipa-linked-list-mempool-opt.cc`, `hcc1/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `comment`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - For each edited multiline comment, compare its delimiters, continuation indentation, and terminator with at least two nearby multiline explanatory comments in the same file.
  - Verify that the file is handwritten and that no generator, template, or file-specific rule controls the comment form.
  - Reinspect the formatted diff to confirm that continuation text aligns and that reformatting did not alter the explanation's meaning.
- Counterexamples:
  - A file whose nearby multiline explanations consistently use consecutive line comments; converting one to a block comment would reduce local consistency.
  - Generated source or embedded copied text whose generator or external format controls comment syntax.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:63925:a17c6f00_6fb1c35e`
- Related cards: `HG-EXP-0A0D8CFA4C3761DC`, `HG-EXP-644C62DE6B069F4F`

## `HG-EXP-15A002A316B879E2` - Match local style in simple C++ branches

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `non-functional formatting nit`.
- Judgment: For an edited single-statement branch, follow the surrounding GCC C++ form: indent so the \`else\` binding is visually clear, omit a scope only when it serves no declaration, lifetime, or grouping need and local code does the same, and format adjacent comments like their peers.
- Reviewer intent: Keep simple control flow visually direct and unambiguous while avoiding formatting-only noise.
- Desired quality: Consistent, low-noise branch layout that makes control-flow binding and scope immediately apparent.
- Rationale: Misindentation can obscure which conditional owns an \`else\`, while locally redundant braces and inconsistent comment layout add noise without clarifying a simple assignment. No follow-up code or exact current-source hit verifies the historical correction, so this remains a narrowly scoped taste judgment rather than a blanket brace rule.
- Scope: Edited single-statement branches in top-level GCC C++ generator implementations, including adjacent explanatory comments; excludes branches needing a real scope or grouping.
- Applies by paths: `gcc/gen*.cc`, `gcc/genautomata.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `else`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect enough surrounding control flow to pair each \`else\` with its owning \`if\`, then compare its indentation with sibling branches.
  - Count the statements in the branch and identify declarations, scoped lifetimes, macros, or planned grouping that make braces semantically or structurally useful.
  - Compare brace usage with adjacent one-statement branches before requesting removal or addition.
  - Compare the indentation, delimiter form, capitalization, and wrapping of an adjacent comment with nearby comments serving the same role.
  - Review the final diff to confirm that the formatting correction did not alter the condition, assignment, or substantive comment meaning.
- Counterexamples:
  - A branch containing a declaration, scoped lifetime, multiple statements, or a macro requiring grouping should retain braces.
  - If surrounding branches consistently use braces, removing one pair merely for brevity would reduce local consistency.
  - A comment that records a non-obvious invariant should not be deleted or substantively shortened as a formatting cleanup.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:60130:1bb57491_a31dedae`
- Related cards: `HG-EXP-7061C996D6C6B9C4`, `HG-EXP-B3960030D7A8BBF8`, `HG-EXP-D216F88C7A40E35C`

## `HG-EXP-170F5D4626022765` - Remove accidental end-of-line whitespace in edited C++ source

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `minor concrete cleanup request`.
- Judgment: Remove unintended spaces or tabs immediately before the newline on edited C++ source and comment lines; do not confuse them with indentation or meaningful interior alignment.
- Reviewer intent: Keep edited source and comment lines free of meaningless horizontal whitespace after their final visible character.
- Desired quality: Whitespace-clean source whose diffs contain no accidental formatting residue.
- Rationale: End-of-line whitespace conveys no source or comment structure and creates avoidable diff noise. A source API search cannot establish a whitespace instance, and the candidate-specific authoritative pages do not directly establish this formatting rule, so it remains a narrow historical taste to validate from the actual changed lines.
- Scope: Unintended horizontal whitespace at the ends of edited C++ source or comment lines. It excludes indentation, meaningful interior spacing, generated artifacts, and byte-exact fixtures.
- Applies by paths: `gcc/**/*.cc`, `gcc/ipa-inline.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `trailing-whitespace`
- Applies by change_kinds: `implementation`
- Checks:
  - Run \`git diff --check\` on the patch and investigate every whitespace error on an added or modified line.
  - Scan added and modified source lines for spaces or tabs immediately before the newline.
  - Inspect each match to distinguish accidental residue from byte-exact fixture data or generated content.
  - Re-run the check after cleanup and confirm that no unrelated line formatting changed.
- Counterexamples:
  - Spaces used for indentation or alignment before non-whitespace text are not end-of-line residue.
  - A generated or byte-exact fixture whose trailing bytes are part of its oracle requires a fixture-specific decision rather than automatic cleanup.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:64095:060a3e0a_2a0ba469`
- Related cards: `HG-EXP-24EDC3FAC0EC2586`, `HG-EXP-32A5CB23B0D1598E`

## `HG-EXP-17359ED80EEB9ED6` - Normalize formatting across the touched region

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor nit requesting a formatting refresh before finalization.`.
- Judgment: Apply the project's local formatting conventions consistently across changed blocks before final review, while leaving unrelated legacy code outside the update untouched.
- Reviewer intent: Make a revised source update internally consistent and easy to review without expanding formatting churn beyond the affected region.
- Desired quality: Readable, locally consistent source whose formatting does not obscure semantic changes.
- Rationale: Formatting drift across a broad revision makes semantic changes harder to isolate and increases maintenance friction. The historical request did not identify a formatter or enumerate violations, and frozen upstream verification found no exact counterpart, so this is a local-consistency taste judgment rather than a global reformatting mandate.
- Scope: Formatting cleanup within touched blocks of a revised GIMPLE loop-pass patch, particularly newly braced diagnostic code.
- Applies by paths: `hcc1/tree-ssa-loop-*.cc`, `hcc1/tree-ssa-loop-array-widen-compare.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `HCLOG`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare every changed block with adjacent unchanged code for indentation, brace placement, line wrapping, spacing, and continuation alignment.
  - Run the repository-prescribed formatter or whitespace checker when available, then inspect the resulting diff and retain only changes within the affected update.
  - Review the diff with whitespace ignored to confirm that the formatting refresh neither changes behavior nor reformats unrelated regions.
- Counterexamples:
  - Generated source, mechanically aligned tables, or syntax with an explicit local exception should not be normalized solely to resemble ordinary statement blocks.
  - Pre-existing style inconsistencies outside the touched region do not justify file-wide churn in a focused semantic patch.
- Taste dimensions: `local_consistency`, `focused_patches`
- Source intents: `hgcc-plugin:63292:9794c047_4989734c`
- Related cards: `HG-EXP-47954082FDCD54CF`, `HG-EXP-4F838B3FD749DA80`, `HG-EXP-50A09A510A46873E`, `HG-EXP-520A26341AE2969B`

## `HG-EXP-17C4784F8FE78CB2` - Use the loop object for a header-only dependency

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor readability nit.`.
- Judgment: When an operation needs only a loop's header block, obtain the header from the loop object rather than reconstructing it through the preheader edge; retain edge navigation when the edge or path contributes information.
- Reviewer intent: Make structural intent visible by avoiding edge navigation when code needs only a loop property already represented directly.
- Desired quality: Direct expression of loop structure with no incidental dependency on preheader-edge representation.
- Rationale: Indirect navigation makes readers re-establish a structural invariant and can imply that edge properties matter. Current-source evidence shows a legitimate preheader reference where the path itself is being described, which supports the boundary but does not independently verify the direct-header pattern.
- Scope: Loop-transformation code that derives a header basic block from a valid preheader edge without otherwise using the edge.
- Applies by paths: `gcc/tree-ssa-loop-manip.cc`, `gcc/tree-ssa-loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `LOOP`
- Applies by keywords: `epilog_loop`, `header`, `preheader`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace how the result of the edge expression is used and determine whether anything beyond its destination block is consumed.
  - Verify that the loop object and its header are valid at that program point before replacing indirect navigation with direct access.
  - When retaining the edge expression, identify the needed edge source, flags, existence check, or path relationship in the surrounding logic.
- Counterexamples:
  - The code examines preheader existence, edge flags, the edge source, or a path from the loop exit, so replacing the edge with the header would discard required information.
  - Loop construction is incomplete at that point and the header field is not yet a valid representation of the desired block.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:62594:59b99017_d82c0578`
- Related cards: `HG-EXP-1442F4582B22E599`

## `HG-EXP-186ABED10D3DA7B0` - Correct repeated misspellings in source prose

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `non_blocking`.
- Judgment: Correct repeated misspellings in natural-language source comments within the touched area, while preserving compatibility-sensitive identifiers and externally fixed text.
- Reviewer intent: Keep technical prose credible and searchable by correcting recurring spelling errors within the touched documentation.
- Desired quality: Natural-language source comments use correctly spelled technical terms consistently without destabilizing externally visible tokens.
- Rationale: Repeated misspellings distract readers and make searches for the correct technical term incomplete. No exact upstream API hit was found, which neither confirms the historical occurrence nor establishes a GCC-wide spelling rule; this card therefore remains a narrow source-prose judgment.
- Scope: Natural-language comments in the touched plugin loop-transformation implementation.
- Applies by paths: `plugin/hcc1/tree-loop-strip-mining.cc`, `plugin/hcc1/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `infomation`
- Applies by change_kinds: `documentation`
- Checks:
  - Search changed natural-language lines for the reported misspelling and its repeated occurrences in the touched comment block or function documentation.
  - Verify each replacement is ordinary prose rather than an identifier, option, protocol token, or quoted expected output.
  - Search the touched file for both the incorrect and corrected spelling to detect locally inconsistent remnants.
  - Review the resulting sentences for technical meaning instead of relying only on a mechanical replacement.
- Counterexamples:
  - A compatibility-sensitive identifier whose spelling is part of an existing interface.
  - A quoted diagnostic or protocol string that a test must reproduce exactly.
  - An unrelated misspelling outside the touched documentation when expanding the patch would create disproportionate churn.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:59381:b07b9fdd_e636c613`
- Related cards: `HG-EXP-0733F03A34ABB604`, `HG-EXP-5B357D3FDCAB6AA4`, `HG-EXP-84251E0DB1EC70F7`

## `HG-EXP-1997589C1274BB42` - Capitalize complete sentences in commit prose

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `minor non-blocking style correction`.
- Judgment: Begin a complete English sentence in commit-message prose with a capital letter unless its first token is intentionally case-sensitive.
- Reviewer intent: Keep permanent change history readable by applying normal English sentence capitalization to explanatory prose.
- Desired quality: Clear, conventional, professionally edited commit-message prose.
- Rationale: Normal sentence capitalization reduces presentation friction in permanent history. The patch-format evidence establishes a structured explanatory body but does not state this grammatical rule, and the frozen source search has no exact hit. The judgment therefore remains a narrow, limited taste card.
- Scope: New or edited complete English sentences in explanatory commit-message bodies; excludes subjects, code tokens, quotations, deliberate fragments, and non-English prose.
- Applies by paths: `/COMMIT_MSG`, `**/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `body`
- Applies by change_kinds: `commit_message`
- Checks:
  - Inspect each new or edited body sentence and identify its first alphabetic token.
  - For each lowercase sentence-initial token, classify it as ordinary English, a case-sensitive identifier or option, quoted text, or a deliberate fragment.
  - Require capitalization only when the token begins a complete English prose sentence.
- Counterexamples:
  - Do not capitalize a case-sensitive code token, command-line option, or identifier merely because it appears first.
  - Do not apply this judgment to quoted text, deliberate fragments, or prose in a language without the same capitalization convention.
- Taste dimensions: `polished_project_prose`
- Source intents: `hgcc:63226:7e5b59b0_74965999`

## `HG-EXP-19CFC2BED1FDE5CF` - Keep vertical whitespace proportional to code structure

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Request the low-risk whitespace cleanup in the touched hunk; do not expand it into unrelated whole-file reformatting.`.
- Judgment: Collapse newly introduced consecutive blank or whitespace-only lines to the single separator used locally unless additional spacing marks a deliberate structural boundary.
- Reviewer intent: Remove newly introduced vertical noise while preserving meaningful separation between logical sections.
- Desired quality: Touched production code uses compact, locally consistent blank-line structure without whitespace-only defects.
- Rationale: Repeated empty lines enlarge diffs, weaken the visual correspondence between spacing and structure, and can conceal trailing whitespace without changing behavior. The current-source search provides no exact site confirmation, so the judgment remains limited to the evidenced patch shape.
- Scope: Newly introduced repeated blank or whitespace-only lines in touched IPA production code; excludes ordinary single separators, generated layouts, and evidenced structural conventions.
- Applies by paths: `hcc1/ipa-struct-reorg.cc`, `hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `IPA_PASS`
- Applies by change_kinds: `implementation`
- Checks:
  - View the touched diff with whitespace visible and identify runs containing multiple blank or whitespace-only lines.
  - Compare each run with adjacent functions and logical sections to determine the locally normal separator count.
  - Run the repository's whitespace check or an equivalent diff check to detect spaces or tabs on otherwise blank lines.
  - After cleanup, verify that distinct functions, declarations, or conceptual sections remain visibly separated.
- Counterexamples:
  - A single blank line separating logical sections is not superfluous.
  - Generated files or table-like source layouts may intentionally use spacing governed by their generator or format.
  - Multiple blank lines that implement an explicit, consistently used section convention require evidence before removal.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:64107:1c21a867_9b092a1c`
- Related cards: `HG-EXP-32A5CB23B0D1598E`, `HG-EXP-5353A433DAA863A9`, `HG-EXP-5C7ED52A1F0456A9`

## `HG-EXP-1E15013E1DFF9DAE` - State Safe Nonnegative Deficits with the Established Clamp Idiom

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory expression recommendation only after equivalence, range, type, and evaluation-safety checks pass.`.
- Judgment: For side-effect-free signed quantities, prefer \`MAX (need - left, 0)\` over an equivalent conditional only after proving subtraction safety, type compatibility, and unchanged evaluation behavior.
- Reviewer intent: Expose a nonnegative resource deficit directly through the established maximum operation when it preserves the original arithmetic, type, and evaluation semantics.
- Desired quality: Concise resource arithmetic whose zero-bounded deficit invariant is immediately apparent without hiding semantic differences.
- Rationale: The bounded-difference form makes the resource-deficit invariant visible and can improve local consistency. It is unsafe when subtraction can wrap or overflow, operands can be evaluated repeatedly, or branches encode more than selection. Frozen verification found no exact implementation hit and supports helper reuse only generally, so this remains local advisory taste.
- Scope: Side-effect-free signed immediate-capacity or resource-deficit arithmetic in i386 target code where a conditional is exactly equivalent to bounding a safe subtraction at zero.
- Applies by paths: `gcc/config/i386/*.cc`, `gcc/config/i386/i386-features.cc`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `MAX`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect operand types and reachable ranges, proving that subtraction cannot wrap or overflow.
  - Evaluate the conditional and proposed bounded difference for demand below, equal to, and above remaining capacity, including negative, zero, and positive intermediate results.
  - Inspect both operands for calls, increments, volatile reads, or other side effects and evaluation-order dependencies before using a macro-style utility.
  - Compare implicit conversions, signedness, width, and overload behavior to ensure the replacement preserves the original result type and semantics.
  - Confirm that the conditional branches perform no distinct work or saturation behavior, then search nearby resource-accounting code for the established clamp idiom.
- Counterexamples:
  - Do not use a macro-style \`MAX\` replacement when repeated operand evaluation is unsafe or observably different.
  - Unsigned underflow, signed overflow, or distinct saturation semantics make subtraction followed by \`MAX\` non-equivalent.
  - Keep a conditional when its branches perform different work, preserve intentionally different types, or encode semantics beyond returning the larger operand.
  - Do not adopt the idiom when conversions or overload selection change the result's signedness, width, or behavior.
- Taste dimensions: `explicit_invariants`, `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:62082:01c565a7_6908af1d`, `hgcc:62082:a2b80b84_5f2437c3`
- Related cards: `HG-EXP-06EAEF9F3A1B68EA`, `HG-EXP-0C28B3741F0B406F`, `HG-EXP-71B27D32ADA13A67`, `HG-EXP-C6A00CD6B901FB5E`

## `HG-EXP-22565A9FB4E198AE` - Choose loop-index types from the index domain

- Lifecycle: `active`; kind: `taste`; generality: `gcc_domain`; enforcement: `advisory`.
- Judgment: For nonnegative tree-operand indices, choose an explicit type compatible with the bound and comparisons; do not let a zero literal's deduced signed type or an unrelated API call choose the type accidentally.
- Reviewer intent: Make index signedness and range intentional rather than an accidental consequence of literal-based deduction or an unrelated computation.
- Desired quality: Loop-index types compatible with their bounds, comparisons, and valid value domain.
- Rationale: Explicit typing makes the nonnegative index domain visible and avoids using dead work for deduction. Current source uses both signed and unsigned indices with TREE_OPERAND_LENGTH, so the evidence supports a context-sensitive compatibility check rather than universally requiring unsigned.
- Scope: Index declarations used for nonnegative traversal of GCC tree operands or comparable bounded collections.
- Applies by paths: `gcc/**/*.cc`, `hcc1/*.cc`, `hcc1/aremap-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `TREE_OPERAND_LENGTH`, `auto`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the bound's type and the indexed API's accepted range before selecting the counter type.
  - Search the counter's uses for negative sentinels, reverse iteration, or arithmetic that requires signed values.
  - Check comparison diagnostics and conversions at the maximum representable operand count.
  - Audit analogous counters in the changed block only when they have the same value domain and bound type.
- Counterexamples:
  - Negative values or a signed sentinel are meaningful for the counter.
  - Preserving a specific signed API type is necessary to prevent truncation or conversion errors.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:63087:04792d89_b813e24c`, `hgcc-plugin:63087:a7edc047_c3991be8`, `hgcc-plugin:64799:4954e9e9_5f24ead2`
- Related cards: `HG-EXP-2D48E6D535A22AEB`, `HG-EXP-39991412AB00EB1C`, `HG-EXP-800CF6BAFC014ABE`

## `HG-EXP-2297FDFCB42B7795` - Synchronize boundary comments with renamed declarations

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `nit; request the local consistency fix without implying a runtime defect`.
- Judgment: When a copied or renamed declaration has an adjacent identifier-bearing closing comment, make the comment name the declaration it actually closes.
- Reviewer intent: Keep identifier-bearing boundary comments aligned with the declaration they label after copying or renaming code.
- Desired quality: Locally accurate comments and complete renames.
- Rationale: A stale boundary label makes the surrounding declaration ambiguous and makes a rename appear incomplete even though runtime behavior is unchanged. Current-source evidence confirms only that one referenced pass identifier still exists; it does not verify the historical header or comment, so this remains a narrow consistency judgment.
- Scope: Copied or renamed C++ declarations in headers with adjacent comments that explicitly label declaration boundaries.
- Applies by paths: `hccx/include/elunswitch.h`, `hccx/include/*.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `class`
- Applies by change_kinds: `rename`, `implementation`
- Checks:
  - Inspect every copied or renamed declaration and compare its identifier with adjacent opening, closing, and end-of-class labels.
  - Search the affected header for the old and new identifiers and classify each remaining occurrence before changing it.
  - Confirm that a differing identifier in a comment is not intentionally referring to a nested or external declaration.
- Counterexamples:
  - Unrelated explanatory prose does not need an identifier added merely because a nearby declaration was renamed.
  - A comment that intentionally and unambiguously refers to a different nested or external entity is not stale.
  - An unlabeled closing brace does not create an identifier mismatch.
- Taste dimensions: `local_consistency`, `focused_patches`
- Source intents: `hgcc-plugin:63272:3595b384_fe5f8c18`
- Related cards: `HG-EXP-5B357D3FDCAB6AA4`, `HG-EXP-703C20CA03A45423`

## `HG-EXP-22C7C8E49AD6F718` - Separate Purpose and Legal Sections in New Plugin Headers

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory, non-blocking formatting nit governed by local header conventions and any controlling template.`.
- Judgment: When a new or substantially rewritten plugin source-file header contains standalone purpose prose followed by separate ownership, license, or code material, use a blank comment line or equivalent local convention to mark the boundary.
- Reviewer intent: Make standalone file-purpose prose visually distinct from adjacent ownership, license, and implementation material.
- Desired quality: Readable leading comments whose logical sections are apparent, locally consistent, and compatible with governing boilerplate templates.
- Rationale: Running unrelated header units together can make a description appear unfinished or part of legal boilerplate. The available convention evidence is general and no exact current-source counterpart verifies this layout, so the judgment remains an advisory taste limited to this header shape.
- Scope: New or substantially rewritten leading comments in C++ source and header files within one plugin subsystem when standalone purpose prose abuts a distinct legal, ownership, or code unit.
- Applies by paths: `plugin/hcc1/**/*.h`, `plugin/hcc1/*.cc`, `plugin/hcc1/include/tree-reference-argument-promotion.h`, `plugin/hcc1/tree-reference-argument-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `Copyright`
- Applies by change_kinds: `documentation`, `implementation`, `new_file`
- Checks:
  - Inspect the leading comment and identify the boundaries among file-purpose prose, ownership or license text, and the following declaration or implementation.
  - When adjacent units serve distinct roles, verify that a blank comment line or equivalent conventional boundary separates them while preserving the intended header structure.
  - Compare companion and adjacent files owned by the same subsystem and flag inconsistent separation between equivalent units.
  - After adding separation, verify that no continuous wrapped sentence, Doxygen tag group, compact declaration annotation, or prescribed boilerplate block was split internally.
- Counterexamples:
  - A header containing only one continuous prose section, including a sentence wrapped across physical lines, has no distinct boundary requiring another blank line.
  - A compact annotation attached directly to one declaration is not standalone file-purpose prose.
  - A generated, externally templated, or prescribed license header should retain its governing template rather than be reformatted solely to satisfy this taste.
- Taste dimensions: `header_structure`, `local_consistency`, `readability`, `section_separation`, `visual_structure`
- Source intents: `hgcc:59504:7a28a649_f886be97`, `hgcc:59504:b58007e0_40226246`
- Related cards: `HG-EXP-0BB5776EC85853A6`, `HG-EXP-9A6D495874E5F9DD`, `HG-EXP-AA5E0561FBBC3117`

## `HG-EXP-23D084BD01C0046A` - Correct internal identifier spelling atomically

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory naming correction unless the typo creates an actual reference mismatch.`.
- Judgment: Correct a misspelled internal identifier and all of its references together when no external contract depends on the old spelling.
- Reviewer intent: Keep internal helper names searchable and consistent with established terminology across declarations and call sites.
- Desired quality: Correctly spelled, self-explanatory internal identifiers with no split terminology.
- Rationale: A misspelling impairs code search and encourages competing spellings to propagate. Verification found no exact current-source API hit, but that absence does not prove the identifier or issue is absent from current code; the judgment remains limited to an evidenced internal rename shape.
- Scope: Internal helper identifiers and their references within a tree-SSA implementation cluster.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-abortinsert.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `have_dereferece_p`, `have_dereference_p`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Search the repository for both spellings and identify every declaration, definition, call site, comment, and test reference in scope.
  - Inspect linkage, generated interfaces, diagnostic text, dump labels, serialized data, and tooling references to prove the old spelling is not an external contract.
  - Apply the internal rename atomically and repeat the search to ensure no stale references remain.
  - Compile the affected translation unit and run tests exercising the renamed helper.
- Counterexamples:
  - The misspelled name is a stable public symbol, externally consumed string, option, or serialized key requiring compatibility handling.
  - The identifier is generated from an authoritative external specification and local spelling changes would be overwritten or incompatible.
  - The apparent spelling is intentional domain terminology rather than a typographical error.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:62896:9084272b_ed1ee1b3`
- Related cards: `HG-EXP-6FBB9625C50C7C80`

## `HG-EXP-24EDC3FAC0EC2586` - Reject Unintended Trailing Whitespace in Changed Text

- Lifecycle: `active`; kind: `invariant`; generality: `cross_cutting`; enforcement: `Required, change-wide, automatable cleanup when raw bytes confirm unintended trailing spaces or tabs; semantic exceptions must be explicit and narrowly contained, and the rule does not authorize unrelated reformatting.`.
- Judgment: Added or modified textual lines must not end in spaces or tabs unless those exact bytes are deliberately required by the file format or a byte-sensitive test fixture; remove confirmed violations across the complete review diff without performing unrelated reformatting.
- Reviewer intent: Remove semantically inert end-of-line spaces and tabs across the complete review diff without altering meaningful or deliberately tested whitespace.
- Desired quality: Whitespace-clean textual changes with consistent formatting, clean automated checks, and narrowly documented exceptions for byte-sensitive content.
- Rationale: Trailing horizontal whitespace creates invisible diff noise and is explicitly rejected by the available coding guidance. Automated implementation-tree searches do not inspect this lexical property, so their lack of an exact hit is a limitation rather than evidence. A terse whitespace concern supports raw-byte inspection and cleanup, not broader declaration or indentation changes.
- Scope: Added or modified lines in textual repository files; excludes binary content, leading or interior whitespace, and explicitly justified trailing bytes whose format or test semantics require preservation.
- Applies by paths: `**/*`, `build-script/install-requirments.sh`, `gcc/testsuite/gcc.dg/tree-ssa/loop-group-tile-2.c`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c`, `c++`, `cmake`, `commit-message`, `gcc-option`, `make`, `markdown`, `none`, `python`, `shell`, `text`
- Applies by ir: `NONE`
- Applies by keywords: `trailing-whitespace`, `whitespace-error`
- Applies by change_kinds: `build`, `commit_message`, `documentation`, `implementation`, `interface`, `new_file`, `option`, `rename`, `script`, `test`
- Checks:
  - Run git diff --check against the exact review range and inspect every reported whitespace error across the complete patch.
  - Scan every added or modified text line for the regular expression \[ \\t\]+$, including files other than the initially annotated file.
  - Inspect each reported line's raw ending, remove only spaces or tabs after the final meaningful byte, and repeat the checks until no unexplained match remains.
  - For every retained match, require an explicit format or fixture rationale, verify that the test oracle depends on the exact bytes, and keep any tooling exclusion narrowly confined to that content.
  - Verify that cleanup did not alter declaration tokens, leading indentation, Make recipe tabs, permitted Markdown hard breaks, interior string data, or other meaningful whitespace.
- Counterexamples:
  - Leading indentation, including a required Make recipe tab, is not trailing whitespace and must not be removed by this rule.
  - Two terminal spaces used as an intentional Markdown hard line break are a semantic exception when repository policy permits that syntax.
  - A byte-exact parser or golden-output fixture may preserve trailing bytes when its test oracle explicitly validates them and the exception is narrowly contained.
  - Spaces inside a string literal or textual fixture are data rather than end-of-line formatting.
  - A declaration line with no trailing bytes does not justify unrelated layout or line-wrapping changes.
- Taste dimensions: `diff_hygiene`, `explicit_invariants`, `local_consistency`
- Source intents: `hgcc-plugin:63210:6d29a66b_db7f2412`, `hgcc:57561:814bee3c_da312dcc`, `hgcc:57907:3c96a5ce_074916b3`, `hgcc:59627:d63c55cb_7947736f`
- Related cards: `HG-EXP-056047615FE942E1`, `HG-EXP-170F5D4626022765`, `HG-EXP-32A5CB23B0D1598E`, `HG-EXP-342BF45E172927EA`, `HG-EXP-86832D675981C57B`, `HG-EXP-9BA90D2FA8959412`, `HG-EXP-EB48C2DB76A42556`

## `HG-EXP-2667AE0235507138` - Align wrapped machine-description predicates by structure

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `explicitly non-functional indentation nit`.
- Judgment: Align continuation lines in wrapped machine-description predicates with the surrounding construct's established nesting pattern, changing semantics only when a separate correctness issue requires it.
- Reviewer intent: Make the nesting of long machine-description predicates visible through consistent continuation alignment.
- Desired quality: Structurally legible machine-description expressions whose indentation exposes rather than obscures nesting.
- Rationale: Long value lists and nested predicates are already difficult to scan; inconsistent continuation alignment obscures their S-expression structure and makes later edits error-prone. Frozen upstream examples show several \`eq_attr\` nesting layouts, which supports comparison with local peers but does not establish one universal column rule.
- Scope: Wrapped predicates and value lists in GCC target machine-description files where indentation communicates nested structure.
- Applies by paths: `gcc/config/*/*.md`, `gcc/config/i386/chengdu.md`
- Applies by languages: `text`
- Applies by ir: `RTL`, `TARGET`
- Applies by keywords: `eq_attr`
- Applies by change_kinds: `implementation`
- Checks:
  - Display tabs and spaces explicitly and identify the opening construct that owns each wrapped continuation line.
  - Compare the continuation column with adjacent \`eq_attr\`, \`and\`, \`ior\`, or value-list forms at the same nesting depth.
  - Inspect the corrected diff after normalizing whitespace mentally or mechanically and confirm that tokens, list membership, and parentheses are unchanged.
  - Run \`git diff --check\` for incidental whitespace damage, then manually verify alignment because that command does not enforce nesting style.
  - Prefer the convention used by the surrounding construct when examples from other targets use a different deliberate layout.
- Counterexamples:
  - A continuation already aligned according to a deliberate local pattern should not be changed to imitate a different target's layout.
  - A one-line predicate has no continuation alignment issue.
  - Misplaced parentheses or values are semantic defects and should not be treated as indentation-only cleanup.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:60130:3014432d_f71bd12d`
- Related cards: `HG-EXP-85063D3240064703`

## `HG-EXP-27EC0B872653CDA6` - Keep provenance markers correctly spelled

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Required metadata cleanup in the reviewed full-backport case, with no independent code-correctness implication.`.
- Judgment: Correct misspellings in recurring backport provenance markers before they enter permanent history, and assess full-versus-partial scope separately.
- Reviewer intent: Keep recurring backport provenance phrases readable and searchable without conflating spelling cleanup with the separate question of import scope.
- Desired quality: Professionally maintained commit metadata with stable, correctly spelled provenance terms.
- Rationale: A misspelled marker impedes scanning and exact history searches and can propagate when commit messages are copied. The no-exact-hit current-source record does not verify project-specific provenance text, so this remains a narrow historical taste judgment rather than a claim about current source code.
- Scope: Backport provenance tokens in commit messages; only orthographic correction is covered unless separate evidence establishes import scope.
- Applies by paths: `/COMMIT_MSG`, `gcc/**`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `Paritial`, `Partial`
- Applies by change_kinds: `commit_message`
- Checks:
  - Search the commit message for the exact token Paritial and other misspellings of the standard provenance marker.
  - Correct the spelling, then separately compare the referenced upstream change before altering whether the message says full or partial.
  - Repeat an exact-token history search after correction to confirm that the standard marker is discoverable.
- Counterexamples:
  - Partial is already spelled correctly and accurately describes a deliberate subset; no spelling or scope correction is needed.
  - A nonstandard token is a verbatim quoted identifier or upstream title whose exact spelling must be preserved and clearly marked as a quotation.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:63153:78233fb7_feac3de7`
- Related cards: `HG-EXP-7AFB264FDB630847`

## `HG-EXP-2B4F680991B9D0E9` - Use inferred type for unambiguous local iterators

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `recommendation`.
- Judgment: For a loop-local iterator whose initializer makes its type unambiguous, prefer \`auto\` so the declaration does not duplicate a verbose traversal type.
- Reviewer intent: Avoid duplicating a traversal iterator's type when its initializer makes the intended type unambiguous.
- Desired quality: Concise local declarations that remain correct when verbose iterator types evolve.
- Rationale: Type inference reduces repetition and keeps the declaration coupled to the producing API. The frozen source search found no exact match, and the available authoritative evidence does not establish a GCC-wide preference for \`auto\`, so the judgment is limited to the evidenced local-iterator shape.
- Scope: C++ iterators local to one loop whose initializer directly exposes a single non-contractual iterator type.
- Applies by paths: `gcc/tree-ssa-loop*.cc`, `gcc/tree-ssa-loop-manip.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `PHI`, `SSA`
- Applies by keywords: `auto`
- Applies by change_kinds: `implementation`
- Checks:
  - Verify that the initializer has one unambiguous iterator type and that inference preserves the intended value, reference, and const qualifications.
  - Inspect adjacent traversal code for a consistent local convention before treating explicit spelling as a style defect.
  - Compile the affected translation unit and confirm that iterator operations and overload resolution are unchanged after inference.
- Counterexamples:
  - Keep an explicit type when it communicates an ownership, abstraction, or conversion contract that the initializer alone does not reveal.
  - Do not replace a reference or cv-qualified declaration with plain \`auto\` when inference would drop required qualifiers or copy a proxy value.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:62594:530f41aa_4fc5ada3`
- Related cards: `HG-EXP-39991412AB00EB1C`, `HG-EXP-92FBFEF45E4B2AF0`

## `HG-EXP-2D48E6D535A22AEB` - State HOST_WIDE_INT directly for zero-initialized counters

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: When a zero initializer would make auto infer int but a counter or accumulator requires HOST_WIDE_INT range, declare the required type directly instead of forcing deduction with a cast.
- Reviewer intent: Make a semantically significant GCC integer type visible at its declaration instead of hiding it in a cast used only for deduction.
- Desired quality: Clear declarations that communicate required range and signedness without cast-assisted auto deduction.
- Rationale: The explicit declaration exposes the range contract and removes a cast that contributes no conversion beyond steering deduction. Current source contains explicit HOST_WIDE_INT declarations but does not establish a blanket prohibition on auto, and the available patch snapshot did not show the reported edit.
- Scope: Zero-initialized counters or accumulators in GCC-related array-remap code where host-wide range is semantically required; current evidence shows usage patterns rather than a categorical style rule.
- Applies by paths: `hcc1/ipa-array-remap.cc`, `**/*array*remap*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `HOST_WIDE_INT`
- Applies by change_kinds: `implementation`
- Checks:
  - Derive the required signedness and maximum range from all updates and consumers of the variable.
  - Determine the type that the initializer would infer without its cast and compare it with the required domain type.
  - Compile the explicit declaration with the normal warning set and exercise values beyond int range to detect narrowing or signedness changes.
  - Check whether the initializer already naturally returns the intended type; if it does, assess whether auto remains equally clear.
- Counterexamples:
  - The initializer naturally has the exact required domain type, so auto preserves both semantics and readability without a steering cast.
  - Generic or templated code intentionally abstracts over the concrete integer type.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc-plugin:64799:f1ea2ed4_b1877544`
- Related cards: `HG-EXP-22565A9FB4E198AE`, `HG-EXP-39991412AB00EB1C`, `HG-EXP-3BB27F89D9DC6BC8`

## `HG-EXP-2EA1D56F27B2E80B` - Align file-scope function braces with file scope

- Lifecycle: `active`; kind: `taste`; generality: `subsystem`; enforcement: `Expected style correction once syntax confirms that the brace closes a file-scope function.`.
- Judgment: In handwritten C++ governed by GCC/GNU formatting, place a brace closing a file-scope function at file-scope indentation rather than indenting it as though it closed a nested block.
- Reviewer intent: Make indentation represent the true lexical boundary of a file-scope function and prevent later edits from being guided by a false visual nesting cue.
- Desired quality: Handwritten C++ whose function boundaries are visually accurate and consistent with GNU-style surrounding code.
- Rationale: A displaced top-level brace miscommunicates structure and increases maintenance risk. Authoritative evidence supports GNU indentation and column-one function definitions, but the no-exact-hit current-source record does not establish the historical file's present state; the card is therefore limited to the plugin source class where that style visibly governs.
- Scope: Braces closing file-scope functions in handwritten C++ plugin implementation files that follow GCC/GNU indentation.
- Applies by paths: `hcc1/plugin-utils.cc`, `hcc1/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `function`
- Applies by change_kinds: `implementation`
- Checks:
  - Use a syntax-aware brace match to identify the function opened by the closing brace and confirm that both function boundaries are at file-scope indentation.
  - Compare the brace with the preceding and following file-scope function definitions in the same file.
  - Run \`git diff --check\` and inspect leading whitespace to reject a tab or spaces that visually nest the file-scope brace.
- Counterexamples:
  - A brace that closes a nested block, lambda, namespace, or initializer rather than a file-scope function.
  - Generated source or a file governed by an explicitly different formatting convention.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:63925:e1dea19b_3c88263e`
- Related cards: `HG-EXP-EFA781ADEBBA4B3D`

## `HG-EXP-32A5CB23B0D1598E` - Keep touched GCC C and C++ source free of trailing whitespace

- Lifecycle: `active`; kind: `invariant`; generality: `gcc_domain`; enforcement: `Direct, low-severity formatting cleanup on affected touched lines; it does not imply a functional defect or justify unrelated cleanup.`.
- Judgment: Added or modified hand-maintained C and C++ source and header lines must not contain spaces or tabs after their last meaningful character; a touched line intended to be blank must contain no characters before its newline.
- Reviewer intent: Keep non-semantic end-of-line spaces and tabs out of touched hand-maintained source without disturbing indentation, token separation, or whitespace-bearing data.
- Desired quality: Touched C and C++ source, headers, comments, and blank separators end cleanly at their last meaningful character.
- Rationale: The supplied review threads repeatedly flag invisible end-of-line characters and whitespace-only separator lines for removal, and the supplied review checklist explicitly rejects trailing whitespace. Removing only that padding keeps the visible source unchanged while eliminating unintended formatting content from the patch.
- Scope: Added or modified lines in hand-maintained GCC and related plugin C and C++ implementation files and headers, including source comments and blank separators. Whitespace-sensitive data, generated or externally synchronized content, and untouched lines are excluded.
- Applies by paths: `**/*.c`, `**/*.cc`, `**/*.h`
- Applies by languages: `c`, `c++`
- Applies by ir: `NONE`
- Applies by keywords: `trailing-whitespace`
- Applies by change_kinds: `documentation`, `implementation`, `interface`, `new_file`
- Checks:
  - Inspect every added or modified in-scope line with spaces and tabs made visible, including lines that appear blank.
  - For each touched line, check whether spaces or tabs occur between the last meaningful source character and the newline; a blank separator should contain no indentation characters.
  - Before removing whitespace, determine whether the bytes belong to whitespace-sensitive literal data or an exact-byte fixture rather than ordinary source layout.
  - Remove only the end-of-line padding, then compare the hunk to confirm that indentation, internal spacing, comments, literals, line breaks, and program tokens are unchanged.
  - Reinspect the affected hunk and ensure the cleanup has not expanded to untouched pre-existing lines.
- Counterexamples:
  - Leading indentation and spaces separating source tokens are not trailing whitespace and are outside this judgment.
  - Spaces at a physical line ending can be intentional data inside a multiline raw literal or an exact-byte fixture; do not remove them mechanically.
  - Generated or externally synchronized content, and untouched pre-existing lines, should not be normalized solely because a nearby line is being edited.
- Taste dimensions: `diff_hygiene`, `focused_patches`, `local_consistency`
- Source intents: `hgcc-plugin:63210:8394d66f_b59cddc1`, `hgcc-plugin:63210:988ee219_23083e15`, `hgcc-plugin:63228:4afa5922_f3772cbb`, `hgcc-plugin:63331:7b465e7b_6a533dee`, `hgcc-plugin:64107:b2f9a15d_de722652`, `hgcc-plugin:64107:d36ab67a_91bc4997`, `hgcc-plugin:64107:f6257b40_35a1838d`, `hgcc:60188:17297ce0_448c9f98`, `hgcc:60493:59c938fa_85a73c3f`, `hgcc:60493:fe6a008a_7585091b`, `hgcc:60706:ee83633b_5a57a5da`, `hgcc:61073:f63d1ec4_a6007061`
- Related cards: `HG-EXP-0B151A60B85C1780`, `HG-EXP-0D26520A1E124F7E`, `HG-EXP-170F5D4626022765`, `HG-EXP-19CFC2BED1FDE5CF`, `HG-EXP-24EDC3FAC0EC2586`, `HG-EXP-50A09A510A46873E`, `HG-EXP-5CEA344265ADEB25`, `HG-EXP-7061C996D6C6B9C4`, `HG-EXP-86832D675981C57B`, `HG-EXP-8AB16DFBBFACD949`, `HG-EXP-8E777C203A544A97`, `HG-EXP-B3960030D7A8BBF8`, `HG-EXP-DAC3981C817F6698`, `HG-EXP-EA80E3369CD6CAE0`

## `HG-EXP-33C3EF181DB8B628` - Normalize analogous multiline comments together

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory_nit`.
- Judgment: For multiline prose comments touched by the same patch, derive the block layout from nearby analogous comments and apply that layout consistently to every affected block, including delimiter placement, continuation indentation, leading markers, and sentence spacing.
- Reviewer intent: Prevent a newly added or heavily edited loop-pass file from introducing a competing prose-comment layout.
- Desired quality: Readable multiline prose comments that consistently follow the surrounding source convention across the whole affected patch.
- Rationale: Correcting only one cited block leaves competing styles and recurring review noise. Current authoritative guidance supports following surrounding formatting, but frozen upstream verification found no exact matching source and does not establish a universal leading-marker or sentence-spacing rule, so local evidence must determine the exact layout.
- Scope: Multiline prose comments added or edited across a plugin loop-pass source patch.
- Applies by paths: `hcc1/*precunroll*.cc`, `hcc1/tree-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `/*`, `*/`
- Applies by change_kinds: `implementation`, `new_file`
- Checks:
  - Sample nearby multiline prose comments of the same kind and record their delimiter, continuation, leading-marker, and sentence-spacing pattern.
  - Enumerate every multiline prose block added or edited by the patch and compare each one with the selected local pattern.
  - Check the normalized comments for line-length regressions, damaged delimiters, and accidental prose changes.
  - Exclude diagrams, tables, generated text, and literal examples whose internal alignment carries meaning.
- Counterexamples:
  - Do not reflow an ASCII diagram or table merely to match prose-comment indentation.
  - A single-line comment or a file with a demonstrably different established local convention is outside this judgment.
- Taste dimensions: `local_consistency`, `comment_readability`, `patch_wide_consistency`
- Source intents: `hgcc-plugin:63219:73eee4d6_5985661e`
- Related cards: `HG-EXP-4E3DDBB289C60F3B`, `HG-EXP-644C62DE6B069F4F`, `HG-EXP-84251E0DB1EC70F7`, `HG-EXP-8B1F39E297BB3003`, `HG-EXP-E21149B0D72AA601`

## `HG-EXP-340FA2391DAEC048` - Make iteration-macro body ownership visible

- Lifecycle: `active`; kind: `taste`; generality: `subsystem`; enforcement: `formatting_nit`.
- Judgment: Indent the syntactic body of an iteration macro beneath its invocation, whether the body is a single statement or a compound statement, and indent nested contents consistently with the surrounding file.
- Reviewer intent: Use indentation to expose which statements an iteration macro controls and to preserve the surrounding file's visual hierarchy.
- Desired quality: GCC-style macro loops have mechanically consistent formatting and visually unambiguous control flow.
- Rationale: Iteration macros rely on ordinary statement ownership that can be obscured by misleading alignment. Consistent nesting reduces misreads and makes later extensions less likely to change control flow accidentally.
- Scope: GCC-style IPA plugin C++ sources using FOR_EACH_SSA_NAME with either single-statement or compound bodies. Frozen upstream snippets demonstrate visibly nested examples but do not prescribe a fixed number of spaces; surrounding-file style remains authoritative. Historical replies do not independently show the final formatting.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-alias-walker.cc`, `plugin/hcc1/ipa-heap-array-elimination.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `FOR_EACH_SSA_NAME`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify the exact statement controlled by the macro using syntax and brace matching rather than indentation alone.
  - Compare the macro invocation, controlled body, braces, and nested statements with adjacent control constructs in the same file, displaying tabs and spaces when necessary.
  - For a body containing multiple statements, verify that braces preserve the intended grouping; confirm that a formatting-only patch does not alter tokens.
- Counterexamples:
  - The following statement is genuinely outside the macro's controlled body.
  - The file is governed by a different formatter or established indentation convention that still makes statement ownership unambiguous.
- Taste dimensions: `local_consistency`, `control_flow_legibility`
- Source intents: `hgcc:60121:a711aea1_65fcbe02`, `hgcc:60884:7bf07bae_8a6395b7`
- Related cards: `HG-EXP-C1C21F83EFF13959`

## `HG-EXP-341D6B7103FEC1F3` - Expose expression structure through local formatting

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Routine advisory style correction with no independently established behavioral defect.`.
- Judgment: Format newly added complex assignments so indentation and line breaks make their operator structure and alternatives visible, following surrounding style without rewriting semantics.
- Reviewer intent: Review newly added multi-part expressions against surrounding indentation and wrapping, requesting a semantics-preserving reflow when one-line layout hides their structure.
- Desired quality: Readable expressions whose indentation and line breaks expose operators and alternatives while remaining consistent with nearby GCC C++ code.
- Rationale: A long, misaligned conditional expression makes its alternatives harder to compare and its allocation logic harder to review. Current exact hits only show unrelated uses of the same identifier, so they do not verify the historical ternary or establish a universal layout.
- Scope: New or edited complex conditional assignments in C++ implementation files for an IPA transformation when layout alone can expose their alternatives.
- Applies by paths: `**/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `size_arg`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate added conditional or compound assignments and compare their base and continuation indentation with adjacent declarations and expressions.
  - Render whitespace visibly and verify that line breaks group the condition, true operand, and false operand consistently.
  - After reflow, compare the whitespace-stripped token sequence before and after the edit to confirm that no operator, operand, or evaluation order changed.
- Counterexamples:
  - A short expression already matching the surrounding layout does not need reflow merely because it contains a conditional operator.
  - A proposed cleanup that extracts temporaries or otherwise changes evaluation order is a semantic rewrite, not this formatting judgment.
- Taste dimensions: `local_consistency`, `structural_readability`
- Source intents: `hgcc-plugin:63210:b47ab169_b464f78b`
- Related cards: `HG-EXP-87CE5E0111770BFD`, `HG-EXP-D64A90B14C0701D8`

## `HG-EXP-342BF45E172927EA` - Remove redundant EOF blank lines from in-scope tests

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory minor style cleanup confined to files and lines already in scope.`.
- Judgment: When an in-scope test change adds empty physical lines after the file's final construct, remove those lines while preserving the single terminating newline and any intentional blank lines within the file.
- Reviewer intent: Keep test diffs deliberate by removing empty physical lines after final content without deleting the required terminating newline or meaningful internal separation.
- Desired quality: Focused test changes with a clean end-of-file layout and no meaningless terminal whitespace churn.
- Rationale: An extra empty physical line after final content adds no test meaning and creates avoidable diff noise. The evidence supports this as a local testsuite preference, not a universal formatting rule, and the available current-source searches do not verify testsuite EOF state.
- Scope: Directly supported for newly added C tests in a tree-SSA test family and, as a local testsuite preference, for touched C or C++ tests whose patch adds empty physical lines after final content.
- Applies by paths: `gcc/testsuite/**/*.C`, `gcc/testsuite/**/*.c`
- Applies by languages: `c`, `c++`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `EOF`
- Applies by change_kinds: `new_file`, `test`
- Checks:
  - Run \`git diff --check\` for the changed test and inspect any report or added blank line at EOF.
  - Inspect the final diff hunk or byte structure and distinguish the required line terminator after final content from a second empty physical line.
  - Remove only empty physical lines following the final construct and retain blank lines that separate directives, declarations, functions, or other logical sections.
  - Limit cleanup to the new or otherwise touched test unless broader formatting work is independently in scope.
- Counterexamples:
  - The normal newline terminating the final source line is required and is not an extra blank line.
  - Blank lines between logical sections, harness directives, declarations, or functions are outside this judgment.
  - An untouched pre-existing EOF layout does not justify mechanically restyling unrelated tests.
- Taste dimensions: `focused_patches`, `local_consistency`
- Source intents: `hgcc:63074:03ee4a99_89c7e31b`, `hgcc:63074:070f85e2_984f7a04`, `hgcc:63074:3d1cf8dc_377d73eb`, `hgcc:63074:5cbc1e38_cc185ea9`
- Related cards: `HG-EXP-24EDC3FAC0EC2586`

## `HG-EXP-39991412AB00EB1C` - Expose semantically important compiler types

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `non_blocking`.
- Judgment: Prefer an explicit declared type when the type carries material compiler semantics that are not obvious from the variable name and initializer; retain type inference for template-derived, unwieldy, or already unmistakable types.
- Reviewer intent: Keep representation-bearing compiler types locally visible when inference would make readers reconstruct important semantics.
- Desired quality: Declarations that reveal the range, representation, and API expectations relevant to the surrounding transformation.
- Rationale: Compiler representations that appear conceptually similar can have different ranges, conversions, and APIs. Showing a material type at its declaration reduces reconstruction cost, while a blanket prohibition on type inference would add noise and duplicate information.
- Scope: Limited to compiler-code declarations where a representation-bearing type materially aids comprehension. Current source shows explicit HOST_WIDE_INT declarations, but neither it nor the cited guidance establishes a blanket rule against auto or resolves every declaration-placement constraint.
- Applies by paths: `hcc1/*-utils.cc`, `hcc1/aremap-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `HOST_WIDE_INT`, `auto`
- Applies by change_kinds: `implementation`
- Checks:
  - Determine the inferred type of each changed declaration and identify whether its signedness, width, representation, or API contract affects the nearby operation.
  - Check whether the variable name and initializer already make that type unambiguous to a compiler-code reader.
  - Compile the focused change with the explicit type and inspect diagnostics or conversions for narrowing, qualification, or overload changes.
  - Check local declaration-placement constraints, including jumps that could cross initialization; do not turn the review into an unrelated bulk relocation or retrofit.
- Counterexamples:
  - The inferred type is a long template iterator or lambda type whose spelling would obscure the operation.
  - The initializer and established local idiom already make the type unmistakable.
  - Moving or introducing a declaration at the preferred point would violate control-flow or initialization constraints.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc-plugin:63087:7dd82784_0093eead`
- Related cards: `HG-EXP-1E8B4BCE24FA0709`, `HG-EXP-22565A9FB4E198AE`, `HG-EXP-2B4F680991B9D0E9`, `HG-EXP-2D48E6D535A22AEB`

## `HG-EXP-3CDCC4A6CBE562DC` - Follow local block-comment closing spacing

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking formatting nit.`.
- Judgment: For an edited GCC-style block comment, follow the demonstrated local spacing before the closing delimiter, including two spaces after a sentence-ending period where surrounding comments use that form.
- Reviewer intent: Maintain local GCC block-comment spacing conventions and avoid recurring formatting churn.
- Desired quality: Consistent source comments whose closing whitespace matches the surrounding code convention.
- Rationale: Small comment-spacing inconsistencies create repeated review churn and visual noise. Authoritative evidence supports GCC formatting consistency generally but does not state this exact two-space rule, and the current-source search found no exact matching location; the judgment therefore remains local and non-blocking.
- Scope: Newly edited block comments in tree-SSA C++ source where neighboring comments demonstrate the two-space closing convention. It is not established here as a repository-wide invariant.
- Applies by paths: `gcc/tree-ssa-poev.cc`, `gcc/tree-ssa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `tree-ssa-poev`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect every added or edited block comment whose final sentence ends immediately before the closing delimiter.
  - Count the literal spaces between the terminal period and closing delimiter and compare them with nearby comments in the same file.
  - Confirm that the formatting edit changes only comment whitespace and does not alter string literals, generated text, or executable code.
- Counterexamples:
  - A string literal, Markdown document, generated file, or another prose format follows a different spacing contract.
  - The comment does not end with a prose sentence, or surrounding comments consistently demonstrate a different local convention.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:62443:2925db8d_7c743308`
- Related cards: `HG-EXP-4621B21096465949`, `HG-EXP-C0226FD6028325D0`

## `HG-EXP-41D32F2B84071E60` - Match local GCC multiline comment layout

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-priority advisory formatting nit with no correctness implication.`.
- Judgment: In target implementation and hook documentation, follow the surrounding GCC block-comment layout and avoid decorative leading asterisks on continuation lines when nearby prose comments omit them.
- Reviewer intent: Keep newly added target documentation visually consistent with nearby GCC prose comments.
- Desired quality: Multiline comments that follow the established local block-comment layout without decorative continuation markers.
- Rationale: Consistent layout reduces style-only review churn but has no runtime effect. The frozen verification found no exact API hit and offers only generic coding-standard support, so it does not prove a repository-wide prohibition on starred comment layouts.
- Scope: Ordinary multiline prose comments changed with a target-hook implementation and its related documentation; local established formats take precedence.
- Applies by paths: `gcc/config/i386/i386.cc`, `gcc/config/*/*.cc`, `gcc/targhooks.cc`, `gcc/target.def`
- Applies by languages: `c++`, `text`
- Applies by ir: `TARGET`
- Applies by keywords: `preferred_truth_type`
- Applies by change_kinds: `documentation`, `implementation`, `interface`
- Checks:
  - Inspect several adjacent multiline prose comments in each touched file and identify the local continuation-line layout.
  - Check every added continuation line for decorative leading asterisks that conflict with that local layout.
  - Reflow the comment without altering wording, code examples, markup, or meaningful literal asterisks.
  - Confirm that the text is an ordinary prose comment rather than a documentation format with its own required markers.
- Counterexamples:
  - A Doxygen-style block or another file region that consistently requires leading asterisks should retain its established format.
  - Literal code, bullet syntax, or generated documentation containing meaningful asterisks is outside this layout preference.
- Taste dimensions: `local_consistency`, `source_style`, `review_churn_reduction`
- Source intents: `hgcc:60596:093ad4b0_6b737656`
- Related cards: `HG-EXP-45888A21B3ECF896`, `HG-EXP-644C62DE6B069F4F`, `HG-EXP-9E2BCD3F8B2C1C50`, `HG-EXP-A8259E45B97DCF57`, `HG-EXP-B125229C2B0DD915`, `HG-EXP-C0226FD6028325D0`, `HG-EXP-E526A9E4D48E956D`

## `HG-EXP-45888A21B3ECF896` - Punctuate complete-sentence function summaries consistently

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Formatting-only correction when the sentence shape and local convention are both clear; no behavioral or project-wide invariant is asserted.`.
- Judgment: Add terminal punctuation to a function-summary comment when it is a complete sentence and neighboring comments of the same form follow that convention.
- Reviewer intent: Make the boundary of a complete-sentence function summary explicit and keep it consistent with nearby summaries.
- Desired quality: Complete-sentence function-summary comments follow the locally demonstrated terminal-punctuation style without imposing sentence punctuation on fragments.
- Rationale: The supplied comment is a prose function summary without a terminal period, while nearby complete-sentence comments demonstrate the local style. This is a formatting concern with no asserted behavioral effect. The cited coding-style evidence does not state a general terminal-period rule, and the no-exact-hit record does not verify the current source or the acknowledged follow-up.
- Scope: Complete-sentence block comments immediately summarizing functions in C++ IPA implementation files where comparable nearby summaries use terminal periods.
- Applies by paths: `hcc1/*ipa*.cc`, `hcc1/ipa-array-remap.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `remap_innermost_loop_drs`
- Applies by change_kinds: `documentation`
- Checks:
  - Classify the function-summary comment as a complete sentence, heading, label, fragment, or mechanically constrained text.
  - Compare nearby function-summary comments of the same form to establish whether terminal periods are the local convention.
  - If the sentence lacks its period, place it before the closing comment delimiter and verify that the edit changes comment text only.
- Counterexamples:
  - Do not append a period to a heading, label, parameter annotation, or intentional fragment.
  - Do not alter generated text, an exact token, or quoted text whose punctuation is mechanically significant.
  - Do not infer a project-wide punctuation rule when comparable nearby comments do not establish a consistent convention.
- Taste dimensions: `local_consistency`, `documentation_polish`
- Source intents: `hgcc-plugin:63087:c06c4202_04cc4765`
- Related cards: `HG-EXP-41D32F2B84071E60`, `HG-EXP-C0226FD6028325D0`, `HG-EXP-C147F52236791B9B`

## `HG-EXP-460BB0BB5F83AA6A` - Prefer established loop-count vocabulary over private abbreviations

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory naming cleanup with no runtime-correctness priority.`.
- Judgment: Prefer the surrounding subsystem's established iteration-count vocabulary over a private abbreviation, but rename only after confirming that the values have the same semantics.
- Reviewer intent: Reduce semantic translation and improve searchability when naming values that represent loop iteration counts.
- Desired quality: Loop-analysis identifiers that are recognizable, semantically precise, and consistent with surrounding code.
- Rationale: Recognizable terminology lets readers find related analyses and distinguish counts from indices, bounds, and estimates. The available evidence supports local consistency, not a universal mandate for one spelling.
- Scope: Identifiers representing loop iteration counts in GCC-related loop analysis code. A no-exact-API search result does not prove that the historical abbreviation is absent or that a particular replacement is the current upstream convention.
- Applies by paths: `hcc1/tree-small-loop-precunroll.cc`, `**/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `ite_num`, `niter`, `niters`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Search current neighboring loop analyses and public APIs for iteration-count names.
  - Compare the candidate value's units, off-by-one convention, exactness, and runtime meaning with the established term.
  - Rename the declaration and every reference atomically, then compile the affected pass.
  - Check comments and tests for stale uses of the former abbreviation.
- Counterexamples:
  - An induction variable, upper bound, or estimated trip count must not be renamed as though it were an exact iteration count.
  - A stable external field or serialized name may require compatibility even when local terminology differs.
  - If surrounding code uses several terms with different meanings, request semantic clarification rather than enforcing the most frequent spelling.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:63219:bd61d702_ce41d98b`

## `HG-EXP-4621B21096465949` - Keep deliberately mirrored code formatting aligned

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking formatting nit for an evidenced mirrored-source relationship.`.
- Judgment: When plugin and core source are deliberately maintained as counterparts, align formatting in corresponding regions unless the divergence is intentional and documented.
- Reviewer intent: Minimize formatting-only drift between deliberately corresponding implementations so substantive divergence remains visible.
- Desired quality: Mirrored source that remains easy to compare and maintain.
- Rationale: Whitespace-only drift adds noise to comparisons and can conceal meaningful differences. General verification evidence supports following GCC formatting and surrounding conventions, but the current-source search found no exact counterpart and does not independently establish that a given pair remains mirrored.
- Scope: Corresponding core and plugin headers in the tree-SSA source family where a mirrored-maintenance relationship can be demonstrated. The judgment does not require unrelated files to be textually identical.
- Applies by paths: `plugin/hcc1/tree-ssa-poev.h`, `gcc/tree-ssa-poev.h`, `plugin/**/tree-ssa-*.h`, `gcc/tree-ssa-*.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `tree-ssa-poev`
- Applies by change_kinds: `implementation`
- Checks:
  - Establish that the files are intended counterparts by locating synchronization comments, shared origin, or structurally corresponding declarations.
  - Run a whitespace-aware diff over the corresponding regions and classify every difference as semantic, required adaptation, or formatting-only drift.
  - After aligning formatting, compare the regions again and confirm that the edit introduced no semantic change.
- Counterexamples:
  - The files merely resemble one another but are independently maintained under different formatting conventions.
  - One counterpart is generated; the correct fix belongs in the generator or template rather than a hand-edited generated file.
- Taste dimensions: `local_consistency`, `focused_patches`
- Source intents: `hgcc:62443:03ce6843_c08f0bff`
- Related cards: `HG-EXP-3CDCC4A6CBE562DC`

## `HG-EXP-4638750BFDFA25F6` - Remove objective punctuation defects from newly edited comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor, nonbehavioral style correction explicitly requested in review.`.
- Judgment: Fix objectively accidental punctuation in newly added or edited source comments when the surrounding local convention makes the intended form clear.
- Reviewer intent: Keep newly touched inline documentation polished without expanding a typo fix into unrelated rewriting.
- Desired quality: Clean, locally consistent comments without accidental punctuation artifacts.
- Rationale: A visible punctuation defect makes new explanatory text look unfinished and distracts from the code it documents. Verification found no exact upstream API hit, and the cited checklist establishes only general formatting discipline rather than the actual corrected text, so the judgment remains narrowly tied to unambiguous comment defects.
- Scope: Newly edited inline comments in plugin C++ source where local context makes a punctuation defect objective; no repository-wide punctuation audit is implied.
- Applies by paths: `hcc1/*.cc`, `hcc1/lblock-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `comment`
- Applies by change_kinds: `documentation`
- Checks:
  - Inspect newly added and edited comment lines with punctuation and whitespace visible.
  - Compare sentence endings with adjacent comments and confirm that the repeated or missing mark is objectively accidental.
  - Apply only the punctuation correction, then reread the full sentence to ensure its meaning and any embedded code remain intact.
  - Confirm from the diff that no executable token changed and avoid sweeping unrelated legacy comments into the patch.
- Counterexamples:
  - Repeated punctuation is an intentional ellipsis, range notation, literal diagnostic output, or code example.
  - The wording is ambiguous and punctuation alone cannot establish the intended meaning; request clarification instead.
  - An unrelated legacy typo lies outside the touched context and fixing it would unnecessarily broaden a focused patch.
- Taste dimensions: `focused_patches`, `local_consistency`
- Source intents: `hgcc-plugin:63087:69205cfb_74f783ca`
- Related cards: `HG-EXP-05831747330B05AD`, `HG-EXP-1429033FD8DBF861`, `HG-EXP-4C3D62E7DCC23BED`, `HG-EXP-C653566D43180637`

## `HG-EXP-47954082FDCD54CF` - Keep Touched Logging Macro Calls Consistent with Local Call Spacing

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor formatting nit limited to the cited and analogous newly touched invocations; do not expand it into unrelated reformatting.`.
- Judgment: Within a touched block, format newly added function-like logging macro invocations with the same space-before-parenthesis convention as analogous nearby GCC-style calls.
- Reviewer intent: Keep newly touched logging macro invocations consistent with the surrounding GCC call-spacing convention while avoiding unrelated churn.
- Desired quality: Locally consistent, readable function-like logging syntax in the patch's affected block.
- Rationale: The spacing does not affect behavior, but inconsistent invocation syntax makes repeated logging code harder to scan and creates avoidable follow-up style churn.
- Scope: New or edited function-like logging macro invocations in a touched tree-pass block with an established nearby call-spacing convention.
- Applies by paths: `hcc1/tree-mod-elimination.cc`, `hcc1/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`
- Applies by keywords: `HCLOG`
- Applies by change_kinds: `implementation`
- Checks:
  - Search added and modified lines for function-like logging macro names immediately followed by \`(\` and compare them with analogous calls in the surrounding block.
  - Inspect all analogous newly added calls in the same block so the correction is applied consistently rather than only at one cited occurrence.
  - Verify that adding the space is the only token-level change and does not alter arguments, evaluation order, or macro selection.
  - Run \`git diff --check\` after the spacing correction.
- Counterexamples:
  - A function-like macro definition requires the macro name to touch its parameter list, as in \`\#define NAME(...)\`; invocation spacing must not be copied into the definition.
  - A non-function-like macro or unrelated language construct is not governed by call-spacing syntax.
  - Untouched calls outside the patch's local block do not justify broad style-only churn.
- Taste dimensions: `focused_patches`, `local_consistency`
- Source intents: `hgcc-plugin:64144:1382b950_9a28c11a`
- Related cards: `HG-EXP-17359ED80EEB9ED6`, `HG-EXP-4F838B3FD749DA80`, `HG-EXP-50A09A510A46873E`

## `HG-EXP-48C38652440C89F4` - Follow the local predicate naming convention for Boolean queries

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Convention-level suggestion framed as a review question.`.
- Judgment: Where surrounding Boolean query helpers consistently use the \`_p\` predicate suffix, a new or renamed pure query should follow that convention; an unused wrapper should be removed rather than renamed solely to preserve it.
- Reviewer intent: Make pure Boolean query helpers immediately recognizable and locally consistent while avoiding unnecessary wrappers.
- Desired quality: Consistent predicate naming that distinguishes queries from actions and status-returning operations.
- Rationale: A stable local predicate convention lets readers identify Boolean queries at call sites and separates them from operations whose Boolean result reports success or status.
- Scope: Pure Boolean query helpers in loop-analysis C++ code where nearby predicates consistently use \`_p\`. Status-returning actions and subsystems with another stable convention are excluded. Frozen upstream verification found no exact helper hit, so this card records a local historical taste rather than a verified global GCC suffix rule.
- Applies by paths: `gcc/tree-loop-group-tile.cc`, `gcc/tree-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `has_same_base_address`, `_p`
- Applies by change_kinds: `interface`, `rename`, `implementation`
- Checks:
  - Classify the changed function as a pure predicate, an action returning status, or a value-producing operation by inspecting its effects, return contract, and callers.
  - Search neighboring declarations and call sites for the established naming form used by functions in the same category.
  - If the function is a pure predicate, update its declaration, definition, comments, and callers consistently or document the local exception.
  - Check whether the helper has callers or adds semantic value; remove a redundant unused wrapper instead of performing a cosmetic rename.
- Counterexamples:
  - An operation that mutates state and returns success or failure is not automatically a predicate and need not acquire \`_p\`.
  - A subsystem with a different stable and unambiguous predicate convention need not be converted by an unrelated patch.
  - Removing an unused one-off query is preferable to retaining it merely to demonstrate naming consistency.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`
- Source intents: `hgcc:59470:b83dfb7f_864b2eb3`
- Related cards: `HG-EXP-CF98DD6B5F3859B0`, `HG-EXP-EBF9A103C9761622`

## `HG-EXP-48DEB36D6F2BCD9E` - Ask whether scheduling-category names are semantically traceable

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `clarification question; no blanket rename requirement`.
- Judgment: Before accepting terse scheduling-category alternatives, ask whether each name can be traced to an instruction template or to a documented representative for templates with intentionally identical execution-unit and latency behavior.
- Reviewer intent: Expose the naming invariant behind terse scheduling categories without demanding one-to-one names when multiple templates intentionally share a model.
- Desired quality: Backend scheduling names that can be traced to instruction templates or to a documented shared-behavior representative.
- Rationale: Arbitrary or unexplained abbreviations make it difficult to associate instruction patterns with the intended scheduling class and increase the risk of future misclassification. The historical discussion supplied a possible naming rationale but no verified code or documentation change, and the frozen source has no exact attribute hit, so this is not evidence of a current upstream naming rule.
- Scope: New or edited x86 scheduling attributes whose alternatives abbreviate instruction-template groups or shared execution-unit and latency behavior.
- Applies by paths: `gcc/config/i386/*.md`, `gcc/config/i386/hygon.md`
- Applies by languages: `text`
- Applies by ir: `RTL`, `TARGET`
- Applies by keywords: `define_attr`, `hygon_sse_attr`
- Applies by change_kinds: `implementation`
- Checks:
  - List every new or changed scheduling-category alternative and locate the instruction template or template group it represents.
  - Expand each abbreviation and verify that the expansion is unambiguous to a maintainer who has not read the review discussion.
  - For a representative name shared by several templates, compare their execution-unit and latency properties and confirm that the equivalence is intentional.
  - Verify that the representative relationship or abbreviation rule is documented close enough to the declaration to survive future edits.
  - Search every consumer for misspellings or categories whose actual scheduling behavior contradicts the proposed naming rule.
- Counterexamples:
  - Several templates with intentionally identical execution-unit and latency behavior may share one documented representative name instead of receiving artificial one-to-one categories.
  - A well-established local abbreviation used consistently by neighboring attributes does not require expansion solely for verbosity.
  - Templates that differ materially in scheduling behavior should not be grouped merely because their names are similar.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:60130:25eeaa66_04b074bc`
- Related cards: `HG-EXP-25A9B58F46B14EB7`, `HG-EXP-45B475FC9F47DF31`, `HG-EXP-AEF1ED3B0EB9AA67`, `HG-EXP-FE7DE6934037E90E`

## `HG-EXP-4B32BDF1577B9405` - Format duplicated complex conditions consistently

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `nit`.
- Judgment: When a patch touches duplicated long conditions, apply the project's wrapping and parenthesis-spacing conventions consistently to every equivalent touched copy.
- Reviewer intent: Review all touched copies of a complex condition for consistent wrapping and parenthesis spacing without importing unrelated nearby concerns.
- Desired quality: Width-bounded, consistently spaced conditions whose nested type operations remain easy to parse across repeated touched occurrences.
- Rationale: Dense nested conditions slow review, and fixing only one touched copy leaves identical logic represented inconsistently. Current source confirms that TYPE_CANONICAL remains in use, but the available exact hits are from a different compiler frontend and do not verify the historical duplicate or its formatting. Current review guidance supports formatting consistency, so the card remains limited to the evidenced patch shape.
- Scope: Duplicated, deeply nested TYPE_CANONICAL conditions added or modified in analogous plugin C++ patches; unrelated formatting concerns and untouched copies are excluded.
- Applies by paths: `plugin/hcc1/ipa-struct-reorg.cc`, `plugin/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `TYPE_CANONICAL`
- Applies by change_kinds: `implementation`
- Checks:
  - Measure each added or modified copy of the condition against the project's source-line limit and flag overlong expressions.
  - Compare spacing around nested calls and parentheses with surrounding GCC-style code, then verify equivalent touched copies use a consistent layout.
  - Search the patch for repeated TYPE_CANONICAL conditions and confirm that the correction covers each equivalent touched occurrence without absorbing unrelated brace-placement changes.
- Counterexamples:
  - Semantically identical conditions need not be textually identical when their surrounding indentation differs and both layouts satisfy the project style.
  - An untouched duplicate elsewhere in the file is not automatically part of a narrowly scoped formatting correction.
- Taste dimensions: `local_consistency`, `focused_patches`
- Source intents: `hgcc:61074:a12b44e6_cf84a4c7`
- Related cards: `HG-EXP-53CEF529E44E1D9F`, `HG-EXP-6CFC6B0B324066CB`, `HG-EXP-97568C9E101B6716`, `HG-EXP-CE1801A4ED754009`

## `HG-EXP-4B35CFDBF00955CB` - Keep genuinely short diagnostic calls compact

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory_nit`.
- Judgment: Keep a short diagnostic or dump-output call on one line when its complete form fits the applicable line-length limit and its arguments remain easy to parse.
- Reviewer intent: Protect scanability by keeping simple diagnostic statements compact while deferring to line-length and local-layout constraints.
- Desired quality: Low-noise diagnostic code whose layout matches nearby code and remains easy to scan.
- Rationale: Needless wrapping consumes vertical space and visually exaggerates a simple operation, while forced single-line formatting can obscure complex arguments. Frozen upstream verification found general dump-output idioms and formatting guidance but no exact matching API, so this preference remains limited to the evidenced patch shape.
- Scope: Short, low-complexity diagnostic or dump-output calls added to a plugin loop pass.
- Applies by paths: `hcc1/*precunroll*.cc`, `hcc1/tree-small-loop-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`
- Applies by keywords: `dump_file`
- Applies by change_kinds: `implementation`
- Checks:
  - Render each changed diagnostic call without wrapping and verify its final column against the applicable line-length limit.
  - Compare the call with nearby diagnostic calls of similar argument count and expression complexity before choosing the layout.
  - Confirm that a formatting-only rewrite preserves the guard, callee, format string, argument order, and argument expressions.
- Counterexamples:
  - Keep wrapping when the unwrapped call exceeds the line-length limit or contains nested expressions that are clearer one per line.
  - Do not collapse a call when nearby analogous diagnostics consistently use multiline layout for the same shape.
- Taste dimensions: `local_consistency`, `visual_economy`, `diagnostic_precision`
- Source intents: `hgcc-plugin:63219:64b7d38c_11e3ad5b`
- Related cards: `HG-EXP-9A642D18B64C6F56`, `HG-EXP-D216F88C7A40E35C`

## `HG-EXP-4C3D62E7DCC23BED` - Keep Paired Section Markers Visually Coherent

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory formatting nit; require coherence but not one unevidenced banner shape.`.
- Judgment: When a change introduces paired decorative section markers, keep each marker self-contained or balance its label and separator lines symmetrically; do not turn ordinary explanatory comments into banners.
- Reviewer intent: Make decorative section boundaries immediately scannable without imposing banner formatting on ordinary explanatory comments.
- Desired quality: Compact or balanced section markers that agree with surrounding source style and clearly delimit the intended section.
- Rationale: An asymmetric marker can obscure rather than clarify a section boundary. The historical record does not reveal whether a compact or multiline form was accepted, and current verification found no exact source hit, so the judgment permits either form and defers details to the surrounding convention.
- Scope: Paired decorative comments delimiting a generated-function or similarly named section in C++ source.
- Applies by paths: `hcc1/lsm-utils.cc`, `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `section`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Locate every added or modified opening and closing marker for the same section and compare the number and order of label and separator lines.
  - Inspect nearby section markers in the same file and select either a compact one-line form or a balanced multiline form consistent with that code.
  - Read both markers in context and verify that neither label is stranded and that the intended section boundary remains clear.
- Counterexamples:
  - An ordinary explanatory comment does not need decorative separator lines.
  - A file with an established compact single-marker convention need not gain a paired multiline banner.
  - Generated output should normally be corrected through its generator rather than reformatted independently.
- Taste dimensions: `local_consistency`, `scanability`, `formatting_restraint`
- Source intents: `hgcc-plugin:63087:c4be4b77_08efdb4a`
- Related cards: `HG-EXP-4638750BFDFA25F6`, `HG-EXP-B95948EF08FBE1B2`

## `HG-EXP-4E3DDBB289C60F3B` - Format sentence-like block comments as prose

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `nit`.
- Judgment: For sentence-like block comments next to C++ declarations, put a space after the opening delimiter and capitalize the first prose word; do not impose sentence casing on identifiers or code fragments.
- Reviewer intent: Make prose comments visually distinct from comment syntax and consistent with nearby sentence-style documentation.
- Desired quality: Readable prose-comment formatting with consistent delimiter spacing and capitalization.
- Rationale: Delimiter spacing and sentence capitalization make prose easier to distinguish and scan. Later historical context demonstrated the requested form, but frozen upstream verification found no exact project API hit and the general coding checklist does not establish this precise convention, so the judgment remains narrow local taste.
- Scope: Sentence-like block comments adjacent to declarations in plugin C++ headers.
- Applies by paths: `hcc1/include/*.h`, `hcc1/include/ipa-struct-reorg.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `/*`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Scan added or modified block-comment openings for a delimiter immediately followed by a non-whitespace character.
  - Classify each match as prose, an identifier, or a code fragment; for prose, verify separating whitespace and sentence-style capitalization against surrounding comments.
  - Inspect the resulting diff to confirm that only comment text changed and no identifier or executable token was altered.
- Counterexamples:
  - The comment consists only of an identifier, code fragment, marker, or deliberately case-sensitive technical spelling.
  - A different documented comment syntax, such as a structured documentation marker, governs the location.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:63210:e9c5019d_467305af`
- Related cards: `HG-EXP-025B292F5CA59BF3`, `HG-EXP-0733F03A34ABB604`, `HG-EXP-33C3EF181DB8B628`, `HG-EXP-536C549ABC4D26F3`, `HG-EXP-644C62DE6B069F4F`, `HG-EXP-81C9BB749FE37CAB`, `HG-EXP-84251E0DB1EC70F7`, `HG-EXP-A21CA21A4AD89276`, `HG-EXP-A613894AD2F58E10`

## `HG-EXP-4F838B3FD749DA80` - Wrap touched diagnostic calls to the applicable source-width convention

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory and localized until the applicable width convention is established; then request semantics-preserving wrapping only for the affected and explicitly analogous changed calls, without repository-wide reformatting.`.
- Judgment: When a newly added or edited diagnostic call exceeds the applicable source-width convention, wrap it at stable expression or argument boundaries using the surrounding multiline style without changing invocation tokens or diagnostic text.
- Reviewer intent: Keep newly edited diagnostic code readable and locally consistent through semantics-preserving wrapping.
- Desired quality: Touched diagnostic invocations comply with the evidenced project or file width convention while preserving every argument and the emitted message.
- Rationale: Overlong touched calls increase horizontal scanning and introduce local layout drift. GCC guidance supports coding-style conformity, including an 80-column convention where it governs, but the available verification does not prove that every plugin context uses that exact limit; the applicable boundary must therefore be established from project or local evidence.
- Scope: Newly added or edited diagnostic invocations in plugin tree-pass source where project or surrounding-file evidence establishes a source-width convention, including explicitly analogous calls in the same touched block.
- Applies by paths: `hcc1/tree-*.cc`, `hcc1/tree-mod-elimination.cc`, `hcc1/tree-reference-argument-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`
- Applies by keywords: `HCLOG`
- Applies by change_kinds: `implementation`
- Checks:
  - Establish the applicable source-width convention from project guidance and surrounding code; where the GCC 80-column rule governs, measure changed lines after tab expansion and flag those exceeding 80 columns.
  - Inspect nearby multiline diagnostic calls and follow their established argument placement and continuation indentation.
  - Wrap long calls at commas or other stable expression boundaries without obscuring expression grouping or crossing macro argument boundaries.
  - Compare all non-whitespace tokens and string-literal contents before and after reflow; verify argument order, expressions, format tokens, and emitted text are unchanged.
  - Inspect explicitly analogous changed calls later in the same touched block for the same width defect.
  - Run the applicable diff whitespace check after reflowing the calls.
- Counterexamples:
  - An untouched pre-existing overlong line outside the edited hunk does not justify unrelated reformatting.
  - Do not impose an 80-column limit when current local guidance establishes a different limit or permits an unbreakable token.
  - Inserting whitespace inside a string literal changes user-visible output and is not a valid style-only wrap.
  - Mechanical wrapping that obscures expression grouping or changes macro argument boundaries is worse than a deliberate semantics-preserving layout.
- Taste dimensions: `diagnostic_precision`, `local_consistency`
- Source intents: `hgcc-plugin:64144:3899cb59_0e7240de`, `hgcc-plugin:64145:d691992e_73f07a93`
- Related cards: `HG-EXP-17359ED80EEB9ED6`, `HG-EXP-47954082FDCD54CF`, `HG-EXP-50A09A510A46873E`

## `HG-EXP-50A09A510A46873E` - Make statement indentation reflect lexical nesting

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Direct whitespace-only correction limited to touched statements and explicitly analogous changed lines; it does not authorize a control-flow change or broad reformatting.`.
- Judgment: Indent each new or modified statement to the level of its actual containing block and its sibling statements; leading whitespace must not imply a deeper or shallower branch.
- Reviewer intent: Keep leading whitespace synchronized with actual control-flow ownership so reviewers can read nesting reliably.
- Desired quality: Touched C++ control-flow code uses consistent indentation that reveals its true lexical structure without changing behavior.
- Rationale: Misindentation can make a diagnostic, conditional, or return appear controlled by another branch, creating review noise and encouraging later edits based on a mistaken reading even though whitespace itself does not change C++ semantics.
- Scope: New or modified C++ control-flow statements in GCC and plugin pass implementation classes when their leading indentation disagrees with lexical block membership and local sibling layout.
- Applies by paths: `gcc/**/*.cc`, `gcc/tree-ssa-abortinsert.cc`, `gcc/tree-vect-isomorphic-branches-slp.cc`, `hcc1/ipa-*.cc`, `hcc1/ipa-struct-field-merge.cc`, `hcc1/tree-*.cc`, `hcc1/tree-mod-elimination.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `HCLOG`, `if`, `return`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace enclosing braces and conditions for each changed statement, then compare its leading indentation with sibling statements in the same lexical block.
  - Display leading whitespace visibly and inspect changed lines for tabs, mixed indentation, and trailing whitespace.
  - Distinguish ordinary block-statement indentation from continuation alignment used for multiline expressions or argument lists.
  - Inspect explicitly analogous changed statements or diagnostic calls later in the same touched block for the same nesting mismatch.
  - Compare non-whitespace tokens before and after correction and confirm that no statement, call, brace, condition, or return moved between blocks.
  - Re-read the branch from its outer condition through its guarded statements and verify that visual nesting matches syntactic control flow.
  - Run the applicable diff whitespace check after the localized correction.
- Counterexamples:
  - Continuation lines for a multiline expression or argument list follow continuation alignment rather than ordinary block indentation.
  - If a statement is semantically attached to the wrong branch, whitespace-only reindentation would conceal rather than repair the defect.
  - Macro continuations, generated tables, labels, and deliberately aligned expressions may follow a distinct established layout.
  - Untouched pre-existing indentation outside the affected region is not grounds for unrelated reformatting.
- Taste dimensions: `diagnostic_precision`, `local_consistency`, `structural_legibility`
- Source intents: `hgcc-plugin:64142:65da75dd_5ba29e08`, `hgcc-plugin:64144:3899cb59_0e7240de`, `hgcc:61991:20b2af24_d70f036e`, `hgcc:61991:f1e0baac_4f376c46`, `hgcc:63443:ddb6927c_13ce8206`
- Related cards: `HG-EXP-0B151A60B85C1780`, `HG-EXP-0D26520A1E124F7E`, `HG-EXP-17359ED80EEB9ED6`, `HG-EXP-32A5CB23B0D1598E`, `HG-EXP-47954082FDCD54CF`, `HG-EXP-4F838B3FD749DA80`, `HG-EXP-5CEA344265ADEB25`, `HG-EXP-70C7F9CD2E6D5011`, `HG-EXP-83CFE74321FE81C3`, `HG-EXP-8AB16DFBBFACD949`, `HG-EXP-8E777C203A544A97`, `HG-EXP-D216F88C7A40E35C`, `HG-EXP-DAC3981C817F6698`, `HG-EXP-F5F98B32BC16BED5`

## `HG-EXP-50CD19C8933EEE6A` - Keep paired serialization helper names structurally consistent

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `non_blocking_suggestion`.
- Judgment: Paired read and write helpers within one pass should use a consistent component-and-action ordering unless differing names communicate a real semantic distinction.
- Reviewer intent: Make related summary serialization and deserialization helpers recognizable as one operation family without implying nonexistent semantic differences.
- Desired quality: Locally consistent, searchable names for paired IPA and LTO helper operations.
- Rationale: Inconsistent word order makes counterparts harder to discover and can falsely suggest that similarly purposed helpers belong to different abstractions. The exact helper family was not found in the frozen upstream source, so this remains a narrow naming judgment grounded in the reviewed pass and the documented IPA summary stages.
- Scope: Paired transformation-summary read and write helpers within a single IPA pass, especially helpers participating in LTO summary stages.
- Applies by paths: `gcc/ipa-*.cc`, `gcc/ipa-branch-outline.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `LTO`
- Applies by keywords: `ipbo_write_transformation_summaries`, `write_ipbo_transformation_info`
- Applies by change_kinds: `rename`, `interface`
- Checks:
  - List the read and write declarations, definitions, and call sites for the summary family; compare the order of component, action, and object terms.
  - Search the patch and surrounding subsystem for every old and proposed helper name to verify that a rename is complete.
  - Confirm that any retained naming difference corresponds to a documented difference in operation, stage, or data rather than accidental drift.
- Counterexamples:
  - Do not reorder unrelated helpers whose surrounding subsystem consistently uses another naming convention.
  - Do not normalize two names when their different ordering deliberately distinguishes different data, stages, or ownership.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:59464:9e7a70ba_32dbbf36`
- Related cards: `HG-EXP-0A3D5D943267B2B8`, `HG-EXP-5B357D3FDCAB6AA4`, `HG-EXP-8B268D3A5C174643`, `HG-EXP-9CA20101BE0746BA`, `HG-EXP-CC08F82E875A9FCA`

## `HG-EXP-51AC8F0018B73E06` - Make comment layout mirror logical structure

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Formatting-only nit.`.
- Judgment: Format numbered or multiline explanatory comments so item boundaries and continuation indentation visibly mirror their logical structure.
- Reviewer intent: Keep numbered requirements and continuation lines visually aligned with the logic they explain.
- Desired quality: Readable explanatory comments whose item boundaries are immediately apparent.
- Rationale: Visible grouping reduces the chance that a maintainer misreads or omits a condition while changing corresponding logic. The only current-source record is a no-exact-API-hit limitation, and the candidate's retrieved pages do not directly establish a mandatory wrapping convention, so this remains a narrow formatting preference.
- Scope: Hand-written numbered or multiline block comments documenting multi-condition logic in compiler-pass sources.
- Applies by paths: `plugin/hcc1/ipa*.cc`, `plugin/hcc1/ipa-ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `1.`, `2.`
- Applies by change_kinds: `documentation`
- Checks:
  - Map each numbered item and continuation line in the comment to its logical requirement.
  - Verify that continuation lines align consistently within their item and remain visually distinct from the next item.
  - Compare the revised wrapping with nearby hand-written comments and the repository's line-length convention.
  - Re-read the corresponding executable conditions after reflowing to confirm that no requirement was dropped, merged, or reordered.
- Counterexamples:
  - A short comment without continuation structure does not need enumeration-style alignment.
  - Executable-code indentation is governed by code-formatting rules rather than this comment-layout judgment.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:60493:a7b72ce1_d8fdf296`
- Related cards: `HG-EXP-62CDEE3AFD37EE4E`, `HG-EXP-644C62DE6B069F4F`

## `HG-EXP-520A26341AE2969B` - Reflow all touched lines made overlong by a rename

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory_nit`.
- Judgment: When a rename makes touched declarations overlong, reflow analogous affected lines across the changed sources and headers, but leave unrelated formatting outside the patch.
- Reviewer intent: Review every analogous occurrence affected by a mechanical identifier replacement and restore the local line-length convention without expanding into unrelated formatting.
- Desired quality: Readable, consistently formatted touched code that respects the established column limit and remains a focused patch.
- Rationale: Mechanical replacements can create scattered overlong lines that are easy to miss and harder to scan. Verification found no exact current-source API hit, and the available authoritative material establishes only the IPA source context, not the historical 80-column judgment; the lesson therefore remains tied to the evidenced rename shape.
- Scope: Mechanical identifier replacements in touched plugin C++ declarations where the replacement itself crosses the established 80-column boundary.
- Applies by paths: `plugin/hcc1/**/*.cc`, `plugin/hcc1/**/*.h`, `plugin/hcc1/ipa-branch-reorder.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `rename`
- Applies by change_kinds: `rename`, `implementation`, `interface`
- Checks:
  - Enumerate every changed occurrence of the renamed identifier in affected C++ sources and headers.
  - Measure each resulting touched line using the project's display-column convention and reflow every newly overlong occurrence.
  - Inspect the formatting-only portion of the diff and remove changes to lines unaffected by the rename unless separately justified.
- Counterexamples:
  - Do not reformat pre-existing overlong lines that the rename did not touch.
  - Do not override a documented formatting exception or mechanically wrap generated source.
  - A shorter replacement that leaves all touched lines within the established limit needs no reflow.
- Taste dimensions: `focused_patches`, `local_consistency`
- Source intents: `hgcc:61656:71b31f04_31135d2a`
- Related cards: `HG-EXP-17359ED80EEB9ED6`, `HG-EXP-6CFC6B0B324066CB`, `HG-EXP-D64A90B14C0701D8`

## `HG-EXP-5337C1C31E47FC27` - Follow local continuation alignment in multiline signatures

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking, localized formatting request; require a minimal whitespace-only correction only when a visible local outlier is established, with no semantic implication.`.
- Judgment: A touched multiline function declaration, or the signature portion of a definition, should follow the continuation indentation established by nearby signatures of the same shape; when default formatting leaves an outlier, make only the smallest whitespace correction needed.
- Reviewer intent: Keep multiline function signatures visually comparable through a minimal, behavior-neutral correction to isolated continuation-layout outliers.
- Desired quality: Readable, locally consistent parameter grouping without semantic changes or unrelated formatting churn.
- Rationale: Irregular continuation columns obscure parameter grouping and create distracting style drift. Available current-source records do not establish the historical declarations or their present local layout, so neighboring source and applicable formatter output remain the decisive evidence.
- Scope: Multiline C++ function declarations and definition signatures in plugin headers and implementation source where nearby analogous signatures establish an unambiguous continuation style.
- Applies by paths: `hcc1/*.cc`, `hcc1/ipa-struct-reorg.cc`, `plugin/**/*.cc`, `plugin/**/include/*.h`, `plugin/hcc1/include/passes-plugin-utils.h`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `decompose_candidate_fields`, `format`, `get_hygon_pass_dump_flags`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Identify each changed multiline declaration or definition signature and compare its continuation column with the nearest signatures having the same nesting and parameter shape.
  - Where a repository formatter applies, run its default mode and determine whether the signature remains a local outlier.
  - If correction is warranted, adjust leading whitespace only and confirm that parameter types, order, names, qualifiers, declaration tokens, and function type are unchanged.
  - Compare the resulting continuation columns with the dominant local convention and recheck adjacent signatures so the correction does not create a new inconsistent pattern.
  - Run the applicable whitespace or style check and inspect the diff to ensure no unrelated lines were reformatted.
- Counterexamples:
  - A macro-generated or macro-controlled declaration may require layout dictated by preprocessing boundaries rather than neighboring prototypes.
  - Attributes, generated code, or syntax governed by a distinct documented local convention should not be aligned merely for visual symmetry.
  - No manual correction is warranted when formatter output already matches the surrounding project style.
  - A change to parameter types, order, qualifiers, or function type requires semantic interface review; matching indentation is insufficient.
  - Do not expand a one-signature continuation correction into unrelated file-wide reformatting.
- Taste dimensions: `focused_patches`, `local_consistency`, `minimal_diff`
- Source intents: `hgcc-plugin:63228:dfe3e2c7_ec17248b`, `hgcc:60493:4c972af2_5fe5bb24`, `hgcc:61250:d26b0e4f_9a1fe316`
- Related cards: `HG-EXP-0B7810B726F62287`, `HG-EXP-10D6A6278E848BC4`, `HG-EXP-644C62DE6B069F4F`, `HG-EXP-CBF4934BC5479AD7`, `HG-EXP-CFDA099F56EF5272`, `HG-EXP-D1CBFF47732683C2`, `HG-EXP-D64A90B14C0701D8`

## `HG-EXP-5353A433DAA863A9` - Use blank-line runs only for real structure

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor explicit cleanup, applied only when the extra line has no structural purpose.`.
- Judgment: Inside a hand-written function body, collapse consecutive blank lines that do not mark a meaningful section boundary, while preserving intentional separation between distinct phases.
- Reviewer intent: Keep vertical spacing proportional to the actual processing phases inside a function.
- Desired quality: Compact function bodies in which blank lines communicate genuine logical boundaries.
- Rationale: Unexplained vertical gaps interrupt the connection between related statements and imply structure that is not present. No current implementation match or relevant authoritative style page verifies this preference, so it remains a narrow historical taste judgment rather than a general GCC rule.
- Scope: Consecutive blank lines introduced inside hand-written C++ IPA plugin function bodies.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `function`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect added or modified function bodies for runs of two or more empty lines.
  - For each run, identify the distinct logical phases it is meant to separate; collapse the run when no boundary can be named.
  - Compare vertical spacing with adjacent functions in the same file.
  - Confirm that removing an empty line does not alter a preprocessor construct, comment association, or generated-text fixture.
- Counterexamples:
  - A single intentional blank line between distinct processing phases can improve readability.
  - Top-level separation between declarations or generated code governed by a formatter is outside this function-body preference.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:64107:e8fee8b4_1cd5b92a`
- Related cards: `HG-EXP-19CFC2BED1FDE5CF`

## `HG-EXP-536C549ABC4D26F3` - Keep structured block-comment prefixes locally uniform

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `non_blocking_style_nit`.
- Judgment: Within an added or modified structured block-comment diagram, use the same per-line prefix as surrounding entries when that prefix carries the diagram's visual structure.
- Reviewer intent: Preserve the visual hierarchy of a structured documentation diagram by keeping its per-line comment form consistent.
- Desired quality: A coherent diagram whose entries remain visibly attached to the surrounding documentation block.
- Rationale: Dropping an established prefix from selected diagram lines misaligns the hierarchy and makes those entries appear detached from the containing comment.
- Scope: Applies to the same patch shape as a newly added structured relationship diagram in a C++ header. The frozen search found no exact current-source match, and the available documentation pages do not establish this presentation rule, so it remains a narrow local taste judgment.
- Applies by paths: `**/*.h`, `hcc1/include/ipa-struct-reorg.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `block-comment-diagram`
- Applies by change_kinds: `documentation`, `interface`
- Checks:
  - Inspect every line added to a structured block comment and compare its prefix column with adjacent diagram entries.
  - Render the changed comment in a monospaced view and verify that tree branches, labels, and continuation lines remain aligned.
  - Limit any prefix repair to the affected comment unless another edited block independently uses the same structure.
- Counterexamples:
  - A prose block comment that intentionally omits leading asterisks is not required to adopt them.
  - ASCII art whose content deliberately begins in the prefix column may require a different local form.
  - Unrelated pre-existing comments are not cleanup targets for this judgment.
- Taste dimensions: `focused_patches`, `local_consistency`
- Source intents: `hgcc-plugin:63210:91f2cbba_f697b5f8`
- Related cards: `HG-EXP-0733F03A34ABB604`, `HG-EXP-4E3DDBB289C60F3B`

## `HG-EXP-5373C0B1FB34CB0C` - Keep Nested Control-Flow Cleanup Semantics-Neutral

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `explicit formatting-only request`.
- Judgment: When a patch expands a nested guard, align indentation and brace layout with surrounding GCC C++ style so each else and fallback return has clear ownership, and verify that the cleanup changes no condition, branch association, or return behavior.
- Reviewer intent: Make newly rewritten nested guards visually auditable while keeping a formatting request separate from changes to conditions or fallback behavior.
- Desired quality: Convention-consistent indentation and braces that make if/else ownership and return paths unambiguous.
- Rationale: Inconsistent layout in deeply nested conditionals makes branch ownership harder to audit and increases maintenance risk. A formatting-only request must not conceal a semantic rewrite.
- Scope: Newly rewritten nested vector-type guards and closely similar changed control-flow blocks in GCC C++. Current-source evidence confirms BOOLEAN_TYPE usage only in unrelated code and does not verify the historical layout or identify one exact preferred brace rewrite.
- Applies by paths: `gcc/tree-vect-*.cc`, `gcc/tree-vect-stmts.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `BOOLEAN_TYPE`, `vectype`
- Applies by change_kinds: `implementation`
- Checks:
  - Mark the controlling if for every else and the guard for every return before and after the formatting change.
  - Compare indentation and brace placement with adjacent multi-line conditional blocks in the same file.
  - Compare the old and new block while ignoring whitespace and braces; report any changed condition, operator, statement order, or return value.
  - Inspect the final diff for unrelated reformatting outside the rewritten guard.
- Counterexamples:
  - A needed change to a guard condition or fallback result is a semantic edit and requires separate justification and testing.
  - A compact conditional that is already unambiguous and follows surrounding style does not need restructuring merely to reduce nesting.
- Taste dimensions: `local_consistency`, `ownership_clarity`
- Source intents: `hgcc:59959:233c5f81_4264c56f`
- Related cards: `HG-EXP-7061C996D6C6B9C4`, `HG-EXP-8E777C203A544A97`, `HG-EXP-E41ED1220C637714`

## `HG-EXP-53CEF529E44E1D9F` - Wrap compound conditions at logical boundaries

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking formatting nit; request wrapping when it materially exposes the condition's logical structure.`.
- Judgment: When a compound condition no longer fits the local readable layout, break it before a logical operator or between complete subexpressions and align continuation lines so the decision structure remains visible.
- Reviewer intent: Expose the decision structure of a compound condition instead of forcing readers to parse a long sequence of nested operations on one line.
- Desired quality: Readable conditional expressions with continuation lines aligned to meaningful subexpressions.
- Rationale: Logical-boundary wrapping makes nested type operations easier to review without changing semantics. The available later revision visibly adopted wrapping, and frozen upstream examples wrap \`types_compatible_p\` calls and conjunctions similarly. Those examples come from other components, however, and do not establish a universal column threshold or the plugin's complete local convention.
- Scope: New compound \`types_compatible_p\` conditions in plugin IPA C++ control flow.
- Applies by paths: `plugin/hcc1/ipa-*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `types_compatible_p`
- Applies by change_kinds: `implementation`
- Checks:
  - Measure each added compound condition against the surrounding file's readable line layout and identify its top-level conjunctions, disjunctions, or complete call expressions.
  - Place continuation breaks at those logical boundaries and verify indentation makes the operator and nested calls easy to associate.
  - Compile the affected source and run the focused plugin tests to confirm the formatting-only edit did not alter expression grouping.
- Counterexamples:
  - A short condition that is clearer on one line should not be wrapped mechanically.
  - A macro definition with required continuation syntax may need a different layout.
  - Breaking inside a tightly coupled token sequence or simple argument can make the condition harder, rather than easier, to parse.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:59977:a9411113_e7cd79c5`
- Related cards: `HG-EXP-4B32BDF1577B9405`, `HG-EXP-9BDACA83FC4D728F`, `HG-EXP-9E55C46616C6C775`, `HG-EXP-FF248CE864EA5B3F`

## `HG-EXP-55BAF46422802067` - Audit the complete touched control-flow region for formatting

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-severity style request with patch-local breadth.`.
- Judgment: When a formatting defect in a newly edited nested region is likely repeated, inspect and reformat the complete touched construct for indentation, trailing whitespace, and call spacing while leaving unrelated untouched code out of scope.
- Reviewer intent: Keep nested compiler logic auditable by correcting repeated formatting defects across the modified construct, not only at the annotated line.
- Desired quality: Readable, convention-compliant source whose indentation and spacing expose control-flow structure.
- Rationale: A single annotated defect can indicate a mechanical pattern across the same edit, and inconsistent indentation obscures nested control flow. Current \`safe_splice (\` hits confirm that call spelling in present GCC source, but they do not verify the historical region or establish how broadly it needed reformatting.
- Scope: Formatting audits of newly modified nested Tree SSA C++ constructs, with breadth limited to the touched logical region.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-abortinsert.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `safe_splice`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect every added or modified line in the enclosing control-flow construct and compare indentation with brace and nesting depth.
  - Run \`git diff --check\` on the patch and resolve trailing whitespace in the touched region.
  - Search added lines for \`safe_splice(\` and analogous call spellings, then compare them with nearby GCC-formatted calls.
  - Reinspect the final diff and remove formatting churn outside the modified construct unless separately justified.
- Counterexamples:
  - A pre-existing whitespace defect in an unrelated untouched function does not justify widening the patch.
  - An isolated corrected line with no repeated defect in the surrounding touched construct does not require wholesale file reformatting.
- Taste dimensions: `local_consistency`, `focused_patches`, `control_flow_legibility`
- Source intents: `hgcc:62896:578c4420_ac3082f5`
- Related cards: `HG-EXP-703C20CA03A45423`, `HG-EXP-EFA781ADEBBA4B3D`, `HG-EXP-FE257D925B82D725`

## `HG-EXP-560E8A58AB304E96` - Space ordinary initialized declarators consistently

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking formatting nit; request local consistency without treating the spacing as a semantic defect.`.
- Judgment: In an ordinary initialized declarator, put spaces around \`=\` when that is the surrounding GCC C++ convention, including every initializer in a multi-declarator statement.
- Reviewer intent: Keep initialization edits visually consistent with surrounding GCC C++ declarations so formatting does not distract from semantics.
- Desired quality: Readable ordinary declarators with locally conventional spacing around the initializer operator.
- Rationale: Consistent spacing separates names, operators, and initializers and makes multi-declarator statements easier to scan. Frozen upstream examples contain spaced \`NULL_TREE\` initializers, but they come from a different front end and do not establish a universal rule or demonstrate the final state of the reviewed edit.
- Scope: Ordinary initialized declarators in tree-SSA C++ implementation edits, especially multi-declarator statements; excludes macro- or syntax-constrained forms.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-poev.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `NULL_TREE`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect every added or modified initialized declarator containing \`NULL_TREE\` and compare spacing around \`=\` with adjacent ordinary declarations in the same file.
  - When one statement declares multiple initialized names, verify that every initializer uses the same operator spacing.
  - Exclude macro definitions, line-continuation constructs, and other token-sensitive syntax before reporting inconsistent spacing.
- Counterexamples:
  - A macro definition or other syntax-constrained construct may require a layout different from ordinary declarations.
  - An untouched declaration outside the patch scope is not, by itself, a reason to expand a formatting-only change.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:59959:c57be96a_458e1b67`
- Related cards: `HG-EXP-5A63DE81CB3FE38E`

## `HG-EXP-5A63DE81CB3FE38E` - Remove redundant unused locals without deleting required evaluation

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Required cleanup in the evidenced review after the declaration was determined to be unused; do not delete until effects and uses are checked.`.
- Judgment: Treat a local as removable when it duplicates an already available value, has no reads, and has a side-effect-free initializer; nearby reuse of the same name strengthens the clarity concern but is not sufficient by itself.
- Reviewer intent: Make reviewers distinguish genuinely dead local state from expressions whose evaluation, diagnostics, or lifetime effects remain necessary.
- Desired quality: Minimal SSA-processing code whose local variables have clear, non-duplicative roles.
- Rationale: A dead duplicate local can imply missing logic and make a distinct same-named inner value harder to follow. Frozen current-source verification found no exact API match, so it does not establish that the historical declaration or pattern exists in current GCC.
- Scope: SSA-analysis C++ code where a newly introduced local duplicates an existing value, has no uses, and sits near a distinct same-named inner declaration.
- Applies by paths: `hcc1/**/*.cc`, `hcc1/aremap-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `oldest_base`
- Applies by change_kinds: `implementation`
- Checks:
  - Build a use-def list for the declaration and confirm that it has no reads on any path.
  - Inspect the initializer for calls, volatile access, diagnostics, resource acquisition, or other required effects.
  - Compare the local's value with the already available value it appears to duplicate.
  - Identify same-named declarations in nested scopes and verify that any retained declaration is the one actually consumed.
  - Remove only the proven-dead declaration and compile with the project's normal warnings enabled.
- Counterexamples:
  - Evaluating the initializer performs a required side effect even though the resulting value is unused.
  - The value is consumed by later logic, diagnostic output, cleanup, or lifetime management.
  - A nested declaration has a distinct necessary role and is not redundant with the outer value.
- Taste dimensions: `focused_patches`, `local_consistency`, `ownership_clarity`
- Source intents: `hgcc-plugin:64799:506dc396_35cc29f9`
- Related cards: `HG-EXP-155AF815DF7E0064`, `HG-EXP-560E8A58AB304E96`

## `HG-EXP-5B357D3FDCAB6AA4` - Correct local spelling consistently without widening scope

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-severity naming nit`.
- Judgment: When a local identifier contains a spelling error, rename the identifier and its nearby references and prose consistently while leaving unrelated names outside the patch.
- Reviewer intent: Keep local terminology clear and searchable while preserving a focused patch boundary.
- Desired quality: Consistently spelled local identifiers and prose that remain easy to read and search.
- Rationale: A misspelled identifier is easy to propagate and makes reading and exact code search less reliable even when runtime behavior is unchanged.
- Scope: A local misspelled fallback-size macro and its references in IPA plugin C++ code. The frozen upstream search found no exact matching API, so the card does not claim the identifier exists in current GCC.
- Applies by paths: `**/ipa-*.cc`, `hcc1/ipa-array-remap.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `UNKOWN`
- Applies by change_kinds: `documentation`, `implementation`, `rename`
- Checks:
  - Search the modified subtree for the exact misspelled token and verify that every local definition, reference, comment, and nearby diagnostic is updated.
  - Compile the affected target and confirm that no macro or identifier reference retains the old spelling.
  - Determine whether the name is externally visible or serialized; if it is, require a compatibility-aware migration instead of an isolated rename.
  - Inspect the diff and move unrelated terminology cleanup to a separate change.
- Counterexamples:
  - An externally stable API, option, or serialized name requires a compatibility plan and should not be silently renamed as a local cleanup.
  - Unrelated spelling or naming improvements elsewhere are not required to complete the focused correction.
- Taste dimensions: `complete_migrations`, `focused_patches`, `local_consistency`
- Source intents: `hgcc-plugin:63087:7c038f0d_2ee16c7e`
- Related cards: `HG-EXP-186ABED10D3DA7B0`, `HG-EXP-2297FDFCB42B7795`, `HG-EXP-50CD19C8933EEE6A`, `HG-EXP-8B268D3A5C174643`, `HG-EXP-A46BCB065018AA5E`, `HG-EXP-CC08F82E875A9FCA`

## `HG-EXP-5B425B889201C62E` - Keep complete-sentence comments consistently capitalized

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking style nit, including comparable complete-sentence comments in the same change.`.
- Judgment: For added comments written as complete sentences, follow the surrounding sentence-opening capitalization; exclude identifiers, quoted tokens, and deliberate fragments.
- Reviewer intent: Preserve the local sentence-style comment convention so added documentation remains polished and easy to scan.
- Desired quality: Locally consistent, deliberate presentation of prose comments.
- Rationale: Uniform sentence casing reduces visual noise and makes documentation appear deliberately maintained without affecting program behavior. No exact current implementation was found, and the cited checklist supplies only general coding-standards context, so this remains a local style taste.
- Scope: New or edited complete-sentence prose comments in loop-optimization C++ code where surrounding comments use sentence capitalization. No exact current implementation was found, so this is a local style taste rather than a global grammar rule.
- Applies by paths: `**/tree-loop-*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `comment`
- Applies by change_kinds: `documentation`
- Checks:
  - List the prose comments added or edited by the diff and classify each as a complete sentence, deliberate fragment, identifier-led text, or quoted text.
  - For complete sentences, compare the first prose token and punctuation with nearby comments serving the same purpose.
  - Normalize inconsistent sentence openings in the changed region, then re-scan comparable comments in the same change for equivalent occurrences.
- Counterexamples:
  - A deliberate label, short fragment, identifier-led note, or case-sensitive token should not be capitalized merely to resemble a sentence.
  - Quoted diagnostics and code snippets retain their required spelling and casing.
  - A subsystem whose established nearby convention uses lowercase fragments does not support imposing sentence capitalization.
- Taste dimensions: `local_consistency`, `comment_polish`
- Source intents: `hgcc-plugin:63331:903737d2_4c805c97`

## `HG-EXP-5C7ED52A1F0456A9` - Align repeated multiline-comment continuations

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory low-priority formatting nit, not a correctness or merge blocker on the supplied evidence.`.
- Judgment: When a patch edits a family of structurally identical multiline comments, align continuation lines consistently across the touched local pattern.
- Reviewer intent: Keep a locally repeated comment structure visually uniform so readers can recognize its hierarchy without re-parsing inconsistent indentation.
- Desired quality: Consistent, easily scanned multiline comments within the touched local pattern.
- Rationale: Inconsistent continuation indentation obscures comment boundaries and creates avoidable local style drift without affecting program behavior. No exact current-source API hit exists for this formatting judgment; the available checklist supports surrounding-style consistency but not a unique alignment rule.
- Scope: Repeated multiline comments in the same modified region that share one structural role. This does not define comment content, unrelated layout, or a repository-wide reformatting mandate.
- Applies by paths: `hcc1/ipa-branch-reorder.cc`, `hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `/*`, `*/`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Inspect every edited multiline comment and compare the starting column of continuation lines that occupy the same structural level.
  - Search the surrounding modified region for repetitions of the same comment form and apply one local pattern consistently.
  - Run git diff --check after the alignment edit to catch introduced whitespace damage.
- Counterexamples:
  - Do not flatten indentation that intentionally represents nested examples, lists, or quoted code inside a comment.
  - A differently structured or untouched comment elsewhere in the file does not justify expanding a narrow formatting patch.
- Taste dimensions: `local_consistency`, `focused_patches`
- Source intents: `hgcc-plugin:63087:d0928d5f_9abb8203`
- Related cards: `HG-EXP-083D31DFB2C52CEB`, `HG-EXP-19CFC2BED1FDE5CF`, `HG-EXP-644C62DE6B069F4F`, `HG-EXP-703C20CA03A45423`, `HG-EXP-84251E0DB1EC70F7`, `HG-EXP-C147F52236791B9B`, `HG-EXP-FA7ED2080CBB9651`

## `HG-EXP-5C87AF70DF512565` - Match local indentation across repeated diagnostic branches

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `non_blocking_nit`.
- Judgment: When touching repeated diagnostic control-flow blocks, match brace and continuation indentation to adjacent GCC code and inspect every nearby copy introduced or modified by the same patch.
- Reviewer intent: Make nesting in touched diagnostic branches visually consistent and correct repeated instances introduced by the same edit.
- Desired quality: Locally consistent GNU formatting that keeps nested diagnostic control flow easy to audit.
- Rationale: Misaligned braces and continuations obscure actual nesting, and a copied formatting defect is likely to recur in analogous blocks. The frozen current-source search found no exact corresponding API or final cleanup, so this is a narrow style lesson and does not authorize unrelated reformatting.
- Scope: New or modified diagnostic control-flow blocks in x86 target implementation code, including nearby copies introduced by the same patch.
- Applies by paths: `gcc/config/i386/i386-features.cc`, `gcc/config/i386/*.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `TARGET`
- Applies by keywords: `dump_printf`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare each touched diagnostic branch with adjacent unchanged control flow at the same nesting depth and verify GNU two-space indentation and brace placement.
  - Inspect every repeated diagnostic block added or modified in the same function or hunk rather than correcting only the first occurrence.
  - Confirm that the cleanup changes whitespace only, preserves the token stream and control flow, and does not expand into unrelated code.
- Counterexamples:
  - A preprocessor construct, generated fragment, or subsystem-specific convention requires a different layout.
  - An untouched, unrelated block elsewhere in the file is merely similar and falls outside the patch's formatting scope.
- Taste dimensions: `local_consistency`, `focused_patches`, `diagnostic_precision`
- Source intents: `hgcc:62082:6859063b_d14d43a2`
- Related cards: `HG-EXP-8EE492C2A3957DC9`, `HG-EXP-9A642D18B64C6F56`, `HG-EXP-D7BB9C508E94B560`

## `HG-EXP-5CBB1DFB74220967` - Preserve scanability in pass metadata formatting

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory formatting nit; request a local exception only when the proposed formatting visibly harms readability.`.
- Judgment: When automated formatting turns an existing pass_data initializer into an alignment-heavy layout that is harder to scan, allow a local hand-formatted exception chosen from the before-and-after diff rather than prescribing a universal initializer template.
- Reviewer intent: Protect the scanability of a positional pass metadata initializer when automated formatting produces an awkward, heavily padded layout.
- Desired quality: A locally coherent initializer layout in which the metadata sequence is easy to scan.
- Rationale: The reviewed formatting change replaced a simple vertical sequence with a compact, deeply aligned presentation, and the reviewer raised only a manual-formatting nit. Current-source evidence contains both expanded and compact pass_data forms, so it does not establish one mandatory layout or any correctness risk; the supported value is local readability.
- Scope: C++ plugin-pass diffs that reformat a positional pass_data aggregate into a compact or alignment-heavy presentation.
- Applies by paths: `plugin/hcc1/tree-ssa-loop-matrix-exp.cc`, `plugin/hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `pass_data`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare the parent and proposed layouts of every pass_data initializer touched by the diff, first confirming that values and their order are unchanged.
  - Assess whether the proposed line breaks and alignment make the positional sequence harder to scan than the previous layout.
  - When requesting a manual-formatting exception, inspect the revised diff for an intentional readable layout without imposing unsupported requirements such as field comments or one value per line.
- Counterexamples:
  - A compact pass_data initializer that remains easy to scan does not require expansion merely because another initializer uses a vertical layout.
  - An unrelated aggregate initializer does not inherit this local formatting preference.
  - A change to initializer values or order requires semantic review; manual formatting does not resolve that concern.
- Taste dimensions: `readability`, `local_consistency`
- Source intents: `hgcc:62443:8fb8c91f_17c5c447`
- Related cards: `HG-EXP-CFDA099F56EF5272`

## `HG-EXP-5CEA344265ADEB25` - Apply GCC house style throughout new maintained modules

- Lifecycle: `active`; kind: `taste`; generality: `gcc_domain`; enforcement: `Expected project-convention compliance during review, but a style and maintainability requirement rather than a correctness blocker.`.
- Judgment: Treat newly added, manually maintained GCC C and C++ modules as GCC-owned code: apply established project formatting consistently across the edited unit even when the module began with a separate local style.
- Reviewer intent: Make newly added GCC-owned code feel native to the project by applying one house style throughout adjacent helpers, not only at individually cited lines.
- Desired quality: Uniform, maintainable GCC-style C and C++ across newly introduced modules.
- Rationale: A new module's separate formatting convention increases review friction and makes adjacent project code inconsistent. Authoritative checklist evidence supports project-wide GCC formatting, but the historical wording did not identify every token and current verification found no exact source hit, so the card does not infer a specific unobserved edit.
- Scope: New or substantially revised manually maintained C and C++ modules owned by the GCC project.
- Applies by paths: `**/*.c`, `**/*.cc`, `**/*.h`, `hclog/hygon-logger.h`
- Applies by languages: `c`, `c++`
- Applies by ir: `NONE`
- Applies by keywords: `return`
- Applies by change_kinds: `implementation`, `new_file`
- Checks:
  - Classify the changed source as manually maintained GCC-owned code rather than generated, vendored, or externally synchronized content.
  - Compare function definitions, calls, control-block braces, indentation, and nearby helpers against documented GCC formatting and surrounding maintained sources.
  - Scan the entire added or substantially revised helper or module for repeated instances of each identified mismatch instead of fixing only one cited line.
  - Run configured formatting or style checks and review the resulting diff to ensure formatting changes do not alter behavior.
- Counterexamples:
  - Generated or externally synchronized code may need to preserve its producer's formatting.
  - A language construct for which a cited GCC spacing or brace rule is syntactically inapplicable should not be mechanically rewritten.
  - A pre-existing unrelated file is not automatically in scope merely because a new module exposes a local inconsistency.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:62519:d191189c_6701e8a8`
- Related cards: `HG-EXP-32A5CB23B0D1598E`, `HG-EXP-50A09A510A46873E`, `HG-EXP-70C7F9CD2E6D5011`, `HG-EXP-D216F88C7A40E35C`, `HG-EXP-FE257D925B82D725`

## `HG-EXP-62688669326BA953` - Treat sentence-style block comments as prose

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking formatting nit.`.
- Judgment: Format a complete-sentence block comment with normal delimiter spacing and terminal punctuation; do not apply the same requirement mechanically to headings, identifiers, or fragments.
- Reviewer intent: Make complete-sentence block comments follow conventional prose punctuation and delimiter spacing without mechanically rewriting fragments.
- Desired quality: Polished source comments whose formatting clearly distinguishes sentences from terse labels.
- Rationale: Consistent prose formatting improves readability and signals whether text is a sentence or a terse annotation without affecting runtime behavior. The current-source record has no exact hit, and the supplied coding-style material does not explicitly state this punctuation rule, so the judgment remains a limited local taste.
- Scope: Complete-sentence block comments in C++ plugin implementation files.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/tree-reference-argument-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `Print`
- Applies by change_kinds: `implementation`
- Checks:
  - Review each changed block comment and classify it as a complete sentence, heading, code fragment, or terse annotation.
  - For complete sentences, verify capitalization, terminal punctuation, and spacing before the closing delimiter against nearby source style.
  - Confirm that any punctuation edit leaves quoted identifiers, code fragments, and generated text unchanged.
- Counterexamples:
  - A short section heading is not a sentence and need not acquire a period.
  - An identifier or code fragment inside a block comment should preserve its syntax.
  - A compact annotation whose established local style omits punctuation is not made clearer by mechanical sentence formatting.
- Taste dimensions: `source_readability`, `local_consistency`
- Source intents: `hgcc:59504:d4501126_fa3b422f`
- Related cards: `HG-EXP-0A0D8CFA4C3761DC`, `HG-EXP-84251E0DB1EC70F7`, `HG-EXP-D5AE70EC5783E4B5`

## `HG-EXP-62CDEE3AFD37EE4E` - Use the Local Ordinary Block-Comment Continuation Style

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `non-blocking formatting nit.`.
- Judgment: Format ordinary multiline block comments with the subsystem's continuation-line and inter-sentence spacing convention; do not import documentation-comment markers into ordinary prose unless the local format requires them.
- Reviewer intent: Keep ordinary multiline comments visually distinct from documentation comments and consistent with local sentence spacing.
- Desired quality: Ordinary prose comments with the established continuation prefix and inter-sentence spacing.
- Rationale: A stray leading marker can make an ordinary comment resemble a different documentation style, while inconsistent sentence spacing disrupts otherwise uniform prose. Both are non-functional local-style concerns.
- Scope: Ordinary multiline prose block comments in GCC-style C++ tree-SSA transformation sources.
- Applies by paths: `plugin/hcc1/tree-ssa-*.cc`, `plugin/hcc1/tree-ssa-enhancement-loop-unswitch.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `/*`, `*/`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Classify each changed comment as an ordinary block comment or a documentation comment by comparing nearby established examples.
  - For ordinary comments, compare continuation prefixes line by line and flag an added leading asterisk when neighboring ordinary comments omit it.
  - Where two sentences share a line, count spaces after the sentence-ending period and match the local convention.
  - Confirm that the correction changes only comment formatting and not the described behavior.
- Counterexamples:
  - Documentation comments that require leading asterisks are outside this ordinary-comment convention.
  - Do not impose two-space sentence separation where the file or required documentation format consistently establishes a different rule.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:60686:22056adb_69fb5162`
- Related cards: `HG-EXP-025B292F5CA59BF3`, `HG-EXP-51AC8F0018B73E06`, `HG-EXP-644C62DE6B069F4F`, `HG-EXP-6A4ECFA414BBB52A`, `HG-EXP-81C9BB749FE37CAB`, `HG-EXP-C147F52236791B9B`

## `HG-EXP-63FD80C4CAC3A09B` - Inline behavior-free return temporaries

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: Inline a local that is assigned once from a call and immediately returned unchanged when it provides neither an ownership or cleanup boundary nor meaningful explanation.
- Reviewer intent: Remove incidental local state when a direct return communicates the same behavior without hiding useful meaning or changing lifetime semantics.
- Desired quality: Lean, semantically transparent control flow with locals retained only when they serve a real explanatory or lifetime purpose.
- Rationale: A pass-through local adds state and lines without changing the result. No exact current upstream symbol hit was found, so the evidence supports only this narrow code shape, not a claim that direct returns are universally preferable.
- Scope: C++ functions containing an unchanged single-use local between one call and an immediate return.
- Applies by paths: `**/*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `trace_offset_use_chain`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm that the local has exactly one assignment and one use, and that the use is the immediately following return.
  - Compare implicit conversions, value category, copy or move behavior, and returned type between the local-return and direct-return forms.
  - Inspect automatic-object destruction order and ensure the local does not intentionally establish a cleanup or debugging boundary.
  - Run the focused test or compare generated GIMPLE when return-value semantics are not obvious from the types.
- Counterexamples:
  - Retain a local that is logged, inspected, transformed, reused, or named to explain an otherwise opaque expression.
  - Retain a local when its lifetime or destruction order affects observable behavior or resource cleanup.
  - A local participating in error handling or conditional returns is not a pass-through temporary.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63228:73cba520_f4246b5c`
- Related cards: `HG-EXP-747F1DA58D6BBF89`

## `HG-EXP-644C62DE6B069F4F` - Keep changed multiline prose comments locally coherent

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory, non-blocking style correction limited to demonstrable local inconsistency; do not allege a semantic defect or expand the patch into unrelated reformatting.`.
- Judgment: For a new or edited handwritten multiline prose comment, align continuation text and markers with the clear convention established by comparable nearby comments, while preserving intentional structure and limiting the correction to touched content.
- Reviewer intent: Preserve the local visual structure that makes continuation text recognizable as part of one readable comment without changing its meaning.
- Desired quality: Locally consistent, scannable multiline prose formatting with minimal and semantics-preserving diff churn.
- Rationale: An isolated continuation column or marker can visually detach prose, obscure paragraph or list structure, and create maintenance noise. The available evidence supports a bounded local-consistency preference, not a universal comment layout, and current-source verification does not establish an exact repository-wide rule.
- Scope: New or modified handwritten multiline prose comments in the evidenced compiler C and C++ source and header classes, when comparable nearby comments establish an unambiguous local layout.
- Applies by paths: `gcc/**/*.c`, `gcc/**/*.cc`, `hcc1/*.cc`, `plugin/**/*.cc`, `plugin/hcc1/**/*.h`
- Applies by languages: `c`, `c++`
- Applies by ir: `NONE`
- Applies by keywords: `*/`, `/*`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Classify every added or edited multiline comment as ordinary prose, structured documentation, a list, a diagram, a table, embedded code, quoted or verbatim material, generated text, or another layout-bearing form.
  - For ordinary prose, compare the opening prose column, continuation columns, leading markers, closing delimiter, and declaration boundary with comparable nearby comments serving the same role and nesting level.
  - For wrapped sentences, paragraphs, and list continuations, verify that indentation keeps related text visually grouped and does not make it appear associated with another statement or scope.
  - Apply a requested normalization consistently to comparable occurrences touched by the patch, without reflowing unrelated pre-existing comments.
  - After adjustment, compare comment text and surrounding source tokens to confirm unchanged technical meaning, balanced delimiters, acceptable line length, and whitespace-only presentation changes where intended.
  - Run the applicable formatter or style checker and \`git diff --check\`, then manually inspect comment layout that automated checks do not govern.
- Counterexamples:
  - ASCII diagrams, tables, formulas, embedded code, quotations, and nested lists may require semantic alignment different from ordinary prose wrapping.
  - Structured documentation may intentionally use leading asterisks, tags, or paragraph layouts defined by its documentation format.
  - Generated, imported, mechanically synchronized, or deliberately preformatted text should retain the layout required by its producer or source format.
  - An established local leading-star or hanging-indent convention is not inconsistent merely because it differs from another file's convention.
  - A flush-left heading, delimiter, separate paragraph, file banner, or top-level comment may intentionally use a different column from continued prose.
  - A one-line comment has no continuation alignment to normalize.
  - When comparable nearby comments do not establish a clear convention, the whitespace preference is too weak to enforce.
  - Unchanged neighboring comments outside the affected hunk should not be reformatted solely to impose broader uniformity.
  - Executable-code indentation is governed by syntax and coding conventions, not this comment-prose judgment.
- Taste dimensions: `comment_readability`, `comment_structure`, `documentation_scanability`, `focused_patches`, `local_consistency`, `scanability`
- Source intents: `hgcc-plugin:63087:a090c2c7_e79dd8cc`, `hgcc-plugin:63210:850a8134_8fe7f496`, `hgcc-plugin:63210:b0d26f59_6c08ba7b`, `hgcc:60290:6f08502e_2d98c65d`, `hgcc:60324:80a0ba77_35d65c22`, `hgcc:60493:0c19a0dd_c21edfcb`, `hgcc:60584:7632136b_41eb3a08`, `hgcc:60706:58257e4a_c3527fcc`, `hgcc:61074:d2544277_0a5627b0`, `hgcc:61611:cd3f4860_dbb9c92a`, `hgcc:62082:3d6005ed_41b5f63e`, `hgcc:63943:29471795_5e64466c`
- Related cards: `HG-EXP-025B292F5CA59BF3`, `HG-EXP-06BA5A7D8693FDE5`, `HG-EXP-0733F03A34ABB604`, `HG-EXP-156508E8D71692B9`, `HG-EXP-33C3EF181DB8B628`, `HG-EXP-41D32F2B84071E60`, `HG-EXP-4E3DDBB289C60F3B`, `HG-EXP-51AC8F0018B73E06`, `HG-EXP-5337C1C31E47FC27`, `HG-EXP-5C7ED52A1F0456A9`, `HG-EXP-62CDEE3AFD37EE4E`, `HG-EXP-703C20CA03A45423`, `HG-EXP-81C9BB749FE37CAB`, `HG-EXP-84251E0DB1EC70F7`, `HG-EXP-B95948EF08FBE1B2`, `HG-EXP-C147F52236791B9B`, `HG-EXP-C2232A635BDB8C02`, `HG-EXP-D5AE70EC5783E4B5`, `HG-EXP-D7BB9C508E94B560`

## `HG-EXP-64F92E0029A44C3B` - Wrap overlong calls at natural argument boundaries

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory formatting nit`.
- Judgment: For newly written GCC C++ code, wrap a call that exceeds the local 80-column convention at natural argument boundaries when the resulting layout remains readable.
- Reviewer intent: Preserve locally consistent, horizontally scannable call formatting without disturbing semantics.
- Desired quality: Readable GCC C++ layout consistent with the local line-length convention.
- Rationale: Argument boundaries provide stable breakpoints that reduce horizontal scanning and make later edits easier to review. Current verification found no exact API hit, and the authoritative evidence confirms general GCC formatting rather than the numeric threshold, so the 80-column judgment remains narrowly grounded in the historical case.
- Scope: New or modified GCC C++ call expressions with natural argument boundaries and a line longer than the local limit.
- Applies by paths: `gcc/**/*.cc`, `gcc/tree-ssa-loop-manip.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `find_guard_arg`
- Applies by change_kinds: `implementation`
- Checks:
  - Measure the display width of each newly added call line and identify lines exceeding 80 columns.
  - Compare nearby multiline calls and wrap at argument boundaries using the established indentation style.
  - Verify that reflow changes no token, argument grouping, evaluation order, or source-level behavior.
  - Recheck the result for trailing whitespace and avoid creating a sequence of less readable one-token lines.
- Counterexamples:
  - Do not split an indivisible token, generated line, required literal, or preprocessor construct merely to satisfy the column count.
  - A locally documented exception or surrounding convention may justify a longer line when wrapping would materially reduce readability.
  - A line already within the limit does not need reflow solely to resemble the historical call shape.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:62594:bf2f308c_33f47d07`
- Related cards: `HG-EXP-C84DA03BE8E7A194`, `HG-EXP-FE257D925B82D725`

## `HG-EXP-66ED9948403B58AF` - Match Explanatory Comments to Their Local Presentation Style

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory_non_blocking`.
- Judgment: A newly added explanatory comment should follow the presentation convention of nearby comments when only its syntax, capitalization, spacing, or layout is at issue.
- Reviewer intent: Keep documentation of a non-obvious optimization condition polished and easy to read without changing the condition itself.
- Desired quality: Explanatory comments whose syntax, capitalization, spacing, and layout fit the surrounding source.
- Rationale: Inconsistent presentation distracts from the semantic condition being documented and creates avoidable maintenance noise. The historical concern did not identify one precise defect, while current verification supplies only a no-exact-hit limitation; the evidence therefore supports local comparison and cleanup, not a mandatory universal comment form.
- Scope: New explanatory comments for non-obvious optimization conditions in modified tree-pass C++ code. The judgment is limited to visible divergence from surrounding presentation; the current-source no-hit neither verifies the historical defect nor establishes a tree-wide form.
- Applies by paths: `gcc/tree-iv-reduce.cc`, `gcc/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `base_address`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Compare the new comment with several nearby explanatory comments for delimiter form, capitalization, sentence punctuation, indentation, and wrapping.
  - Separate presentational differences from semantic inaccuracies and confirm that the requested edit changes only the former.
  - Re-read the comment with the associated condition to ensure formatting cleanup has not weakened or altered its explanation.
  - Inspect the final diff for unrelated comment reformatting outside the touched region.
- Counterexamples:
  - A comment whose explanation is semantically wrong needs a content correction, not merely presentational normalization.
  - A documentation block, code example, or generated comment may intentionally use a different established format from nearby short comments.
  - The evidence does not support imposing one comment form across unrelated components solely because it was preferred in this local region.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:59933:789d6f9f_b494de58`
- Related cards: `HG-EXP-66606DAA2FF54A37`, `HG-EXP-A6B5BB5FC11AB3F0`, `HG-EXP-D0F45EC4A9C9FECF`, `HG-EXP-E21149B0D72AA601`

## `HG-EXP-670F7A3FDCCDAA6A` - Name internal phases with the local action grammar

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking naming nit unless the name materially misstates the helper contract.`.
- Judgment: New internal phase helpers should use the same action-oriented verb form as adjacent helpers so call sites reveal whether a phase analyzes, creates, or transforms state.
- Reviewer intent: Make newly introduced phase helpers communicate their action consistently at declarations and call sites.
- Desired quality: Readable, predictable helper names aligned with the surrounding transformation vocabulary.
- Rationale: Consistent grammatical forms reduce the effort needed to distinguish transformation phases. Current-source verification found no exact API match, while the available coding guidance establishes general identifier style and local consistency rather than a universal verb choice; the judgment therefore remains local.
- Scope: New internal phase helpers in loop-transformation implementations with an established neighboring naming pattern.
- Applies by paths: `hcc1/tree-loop-*.cc`, `hcc1/tree-loop-type-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `analyzing_vect`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - List adjacent phase-helper declarations and call sites and classify their established verb and grammatical forms.
  - Search for all references to the new helper and confirm it is internal rather than an externally constrained interface.
  - Verify that the proposed verb describes the helper's observable action rather than merely matching a prefix.
  - After renaming, build the affected target and search for stale declarations, call sites, and comments.
- Counterexamples:
  - An established external API name must remain stable for source or binary compatibility.
  - The surrounding subsystem intentionally uses noun-oriented phase objects rather than action-oriented helper functions.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:63331:9cdce361_b7057a05`
- Related cards: `HG-EXP-6FBB9625C50C7C80`

## `HG-EXP-693F7DBB1C2E4412` - Honor local whitespace conventions without overriding governing style

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory formatting nit`.
- Judgment: When editing macro continuations, preserve the surrounding file's established indentation representation for complete indentation stops, but defer to an explicit repository style rule and leave alignment-only spacing unchanged.
- Reviewer intent: Keep touched macro continuations consistent with their surrounding file while avoiding gratuitous reformatting.
- Desired quality: Review-stable formatting that minimizes local inconsistency and whitespace churn.
- Rationale: Visually equivalent tabs and space runs can still create noisy diffs and inconsistent raw layout. The historical preference for tabs is not a GCC-wide rule: current-source verification found no exact upstream match, and the available checklist evidence instead rejects tabs, so the lesson transfers only as local-consistency taste.
- Scope: Macro-continuation whitespace in C++ plugin source where nearby unchanged lines establish a consistent representation.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/ipa-heap-array-elimination.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `CASE_IV`
- Applies by change_kinds: `implementation`
- Checks:
  - View the diff with whitespace made visible and compare changed macro continuations with adjacent unchanged continuations.
  - Convert only complete indentation-stop space runs needed to match the local convention; retain residual spaces used for column alignment.
  - Check repository formatting rules or formatter output before requesting preservation of a legacy local convention.
  - Reinspect the token-level diff and confirm the whitespace adjustment changes no source tokens.
- Counterexamples:
  - A governing style rule or formatter forbids tabs; compliant spaces should be used even if nearby legacy lines contain tabs.
  - The spaces provide partial-column alignment rather than complete indentation stops; converting them to tabs could alter layout.
- Taste dimensions: `local_consistency`, `minimal_diff_churn`
- Source intents: `hgcc:59997:88aa04b2_2665dd83`
- Related cards: `HG-EXP-069F58991F0D826B`, `HG-EXP-CFDA099F56EF5272`

## `HG-EXP-6A4ECFA414BBB52A` - Terminate complete block-comment sentences consistently

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Explicit nit-level comment-style correction with no functional change requested.`.
- Judgment: When a block comment is a complete sentence and surrounding GCC source uses sentence-style termination, end it with a period and the local spacing before \`\*/\`; do not force sentence punctuation onto labels or fragments.
- Reviewer intent: Keep complete-sentence comments grammatically and visually consistent with nearby GCC source comments.
- Desired quality: Polished, locally consistent comments whose grammatical role is clear.
- Rationale: Consistent termination prevents small style drift and makes prose comments easier to scan. Current-source excerpts demonstrate comments ending with a period and two spaces before \`\*/\`, but those examples do not prove that every comment form requires that treatment.
- Scope: Complete-sentence block comments added to root-level GCC C++ sources where adjacent comments demonstrate \`. \*/\`; current hits are examples rather than a universal comment rule.
- Applies by paths: `gcc/genautomata.cc`, `gcc/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `*/`
- Applies by change_kinds: `implementation`
- Checks:
  - Classify each added or modified block comment as a complete sentence, a terse label, a structured annotation, or a fragment before changing punctuation.
  - Compare complete-sentence comment endings with adjacent source comments; where the demonstrated form is \`. \*/\`, verify the period and both spaces exactly.
  - Inspect a whitespace-visible diff and confirm that the correction changes only comment punctuation or spacing, not executable source.
- Counterexamples:
  - A terse structural label, generated fragment, or specially formatted annotation need not be rewritten as a complete sentence merely to add a period.
- Taste dimensions: `comment_clarity`, `local_consistency`, `source_polish`
- Source intents: `hgcc:60130:ab055ee8_f04b4b9e`
- Related cards: `HG-EXP-62CDEE3AFD37EE4E`, `HG-EXP-B0A04718F2231C37`, `HG-EXP-C147F52236791B9B`, `HG-EXP-D5AE70EC5783E4B5`

## `HG-EXP-6B4CC4AE38F95A4D` - Name truth-valued locals as recognizable predicates

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Explicit nit-level naming correction with no behavioral defect alleged.`.
- Judgment: When a local stores a predicate result and surrounding GCC code uses \`_p\` names for that role, give it a descriptive \`_p\` suffix; do not infer the convention from the \`bool\` type alone.
- Reviewer intent: Make the semantic role of a truth-valued local immediately recognizable while following the naming pattern of surrounding GCC predicates.
- Desired quality: Locally consistent predicate names that distinguish conditions from ordinary stored values.
- Rationale: A recognizable predicate name reduces ambiguity at declarations and uses without changing behavior. Current source contains analogous \`_p\` predicate functions and uses, but it does not establish a universal rule for every boolean local.
- Scope: New truth-valued locals in root-level GCC C++ sources where surrounding names demonstrate the predicate suffix; current evidence is analogous function naming rather than a blanket local-variable convention.
- Applies by paths: `gcc/genautomata.cc`, `gcc/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `has_undefined_value_p`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm that the declaration is truth-valued and that every use treats it as a condition rather than as a count, mask, mode, or stored payload.
  - Inspect nearby predicate declarations and uses in the same source area; require \`_p\` only when that local naming pattern is demonstrated.
  - After renaming, search the touched scope for the previous identifier, verify every reference was updated, and build the affected generator or component.
- Counterexamples:
  - Do not add \`_p\` to a nonboolean value, a bit mask, or a boolean whose established local or public naming convention intentionally uses another form.
- Taste dimensions: `semantic_naming`, `local_consistency`
- Source intents: `hgcc:60130:ab055ee8_f04b4b9e`
- Related cards: `HG-EXP-B5EA340E462116F9`

## `HG-EXP-6CFC6B0B324066CB` - Complete the flagged 80-column reflow

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Required style cleanup for the flagged condition in this file class; no whole-function or GCC-domain scan is inferred.`.
- Judgment: When a changed Boolean condition in this structure-reorganization file class is flagged for exceeding 80 columns, reflow that expression and recheck its changed lines before resolving the review.
- Reviewer intent: Make the requested reflow of a changed Boolean condition complete, including any line still over the limit after an initial completion claim.
- Desired quality: A locally compliant, scannable changed condition and a completion claim that matches the visible diff.
- Rationale: The reviewer found that an over-limit line remained after the cleanup was first reported complete. This supports follow-through on the specific changed condition, while the supplied snapshot does not demonstrate the later layout or establish an 80-column rule for unrelated source families.
- Scope: Changed multi-clause Boolean conditions in C++ structure-reorganization source files when the local review explicitly applies an 80-column limit; excludes unrelated lines and other source families.
- Applies by paths: `**/*struct-reorg*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `BIT_IOR_EXPR`
- Applies by change_kinds: `implementation`
- Checks:
  - Measure the changed lines composing the flagged Boolean condition against the 80-column limit applied in the review.
  - After reflowing that condition, inspect the same changed expression in the latest visible patch set and keep the thread open if an over-limit line remains.
- Counterexamples:
  - Untouched pre-existing lines elsewhere in the function are outside this local cleanup.
  - This singleton does not establish an 80-column rule for unrelated C++ file families; apply their independently evidenced local convention.
- Taste dimensions: `local_consistency`, `review_follow_through`
- Source intents: `hgcc:60493:814dda50_a2fc5a2d`
- Related cards: `HG-EXP-4B32BDF1577B9405`, `HG-EXP-520A26341AE2969B`, `HG-EXP-94C8D45B19C253FB`, `HG-EXP-CE1801A4ED754009`

## `HG-EXP-6D5C7D0C7FDC7917` - Avoid numbering a sole unsequenced commit-message item

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `non-blocking formatting nit`.
- Judgment: Write a commit body's sole explanatory item as prose unless its number conveys sequencing, hierarchy, or cross-reference information; retain list structure for multiple parallel items.
- Reviewer intent: Keep a solitary commit explanation concise without visual structure that implies missing peers, while preserving numbering that conveys a real sequence, hierarchy, or cross-reference.
- Desired quality: Concise, unambiguous commit-message structure proportional to the number and relationship of the explained changes.
- Rationale: A meaningless number adds visual noise and can suggest an incomplete list without improving comprehension.
- Scope: Commit bodies containing exactly one numbered explanatory item with no sequencing, hierarchy, or cross-reference semantics.
- Applies by paths: `*COMMIT_MSG`, `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `hgfortran`, `minloc`
- Applies by change_kinds: `commit_message`
- Checks:
  - Count the top-level ordered-list items and determine whether a sole number participates in a sequence, hierarchy, or cross-reference.
  - Remove the marker and verify that the resulting paragraph preserves the item's meaning.
  - Verify that removing the marker preserves separation from testsuite summaries and metadata blocks.
  - Retain or restore list structure when multiple parallel changes should remain independently scannable.
- Counterexamples:
  - Two or more genuinely parallel behavioral changes may be clearer as a numbered list.
  - A single visible item should retain its number when it is an externally defined step or is explicitly referenced elsewhere.
- Taste dimensions: `concise_prose`, `visual_structure`
- Source intents: `hgcc:60772:896bb358_c7afc1ff`, `hgcc:60893:2120ed12_545aaaac`

## `HG-EXP-6D5DE9D5918EBF99` - Match Local Formatting in Touched Initializers and Wrapped Calls

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `minor_style_nit`.
- Judgment: In touched aggregate initializers and adjacent multiline calls, prefer the surrounding file's established brace spacing and continuation indentation, and remove mixed tabs and spaces when that pattern is unambiguous.
- Reviewer intent: Protect local readability and stable rendering by keeping touched aggregate and wrapped-call formatting consistent with the immediate C++ context.
- Desired quality: Mechanically readable source formatting without mixed whitespace or unexplained local variation.
- Rationale: Consistent continuation whitespace exposes argument grouping, renders predictably across tools, and avoids recurring style-only review churn. Frozen upstream evidence only finds an unrelated same-spelled C++ front-end label and does not verify the historical helper or its formatting; no candidate-scoped authoritative source establishes a broader indentation rule, so this remains a narrow taste judgment.
- Scope: Touched aggregate initializers and wrapped calls in C++ IPA pass code where the surrounding file supplies an unambiguous formatting pattern.
- Applies by paths: `plugin/hcc1/ipa-*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `alias_context`, `check_alias`
- Applies by change_kinds: `implementation`
- Checks:
  - Render the diff with whitespace visible and compare every touched initializer and continuation line with at least two nearby examples in the same file.
  - Run \`git diff --check\` and reject whitespace errors on touched lines.
  - Verify that reformatting changes neither initializer elements nor call arguments, their ordering, or their expression grouping.
- Counterexamples:
  - Do not force this layout when nearby code consistently uses another permitted layout or when generated code controls the whitespace.
- Taste dimensions: `local_consistency`, `mechanical_readability`
- Source intents: `hgcc:60174:7c12775e_cf9abdb5`
- Related cards: `HG-EXP-97568C9E101B6716`, `HG-EXP-CE1801A4ED754009`, `HG-EXP-FF248CE864EA5B3F`

## `HG-EXP-6FB9AD9A592ECC9B` - Match explicit-inline style for tiny file-local helpers

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Optional nit; request it only after demonstrating the local convention.`.
- Judgment: For a newly added trivial file-local helper, consider explicit \`inline\` only when nearby helpers with the same role consistently use it; do not present the qualifier as guaranteeing inline expansion.
- Reviewer intent: Keep declaration style for tiny file-local helpers consistent with neighboring helpers while treating inline as an expression of intended use, not an optimization guarantee.
- Desired quality: Locally consistent helper declarations that communicate lightweight use without overstating compiler behavior.
- Rationale: Explicit \`inline\` can make a tiny accessor-like helper match its immediate neighbors, while the compiler remains responsible for the actual optimization decision. Frozen upstream verification found no exact API hit, and the available authoritative guidance supports local consistency and file-local linkage but not a general explicit-inline requirement, so this remains a narrow taste judgment.
- Scope: New or modified tiny accessor-like helpers in the plugin's structure-reorganization implementation where neighboring declarations establish an explicit-inline convention.
- Applies by paths: `hcc1/*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `get_bitsize`, `inline`, `static`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect adjacent file-local helpers with the same role and record whether they consistently use \`static inline\` or only \`static\`.
  - Confirm the helper is trivial, defined only in the implementation translation unit, and not part of a shared interface.
  - Compile the affected translation unit before and after the qualifier change and confirm that diagnostics, linkage, and behavior are unchanged.
- Counterexamples:
  - A nontrivial helper, a header-visible function, or a file whose neighboring helpers consistently omit explicit \`inline\` does not establish this local preference.
  - A performance claim based solely on the presence of \`inline\` is unsupported because the compiler may still decline expansion.
- Taste dimensions: `local_consistency`, `explicit_invariants`
- Source intents: `hgcc-plugin:63210:1ac2da83_9cc50844`
- Related cards: `HG-EXP-87CE5E0111770BFD`

## `HG-EXP-6FBB9625C50C7C80` - Correct obvious misspellings in new internal identifiers

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `minor naming nit with an explicit replacement, conditional on compatibility and ownership checks`.
- Judgment: Correct a plainly accidental misspelling in a newly introduced internal identifier and every in-scope use, or remove the symbol if it is obsolete, after confirming that the spelling is not intentional, generated, external, or compatibility-sensitive.
- Reviewer intent: Keep newly introduced internal helpers accurate and searchable while respecting external, generated, and compatibility-sensitive names.
- Desired quality: Readable, discoverable internal identifiers whose spelling is consistent across definitions and uses.
- Rationale: A definition and its callers can compile while sharing the same typo, but the misspelling still impairs recognition, search, and future maintenance. The available current-source searches found no exact identifier analogue and do not authorize cleanup of established interfaces.
- Scope: Newly introduced internal C++ helper identifiers in plugin-analysis implementation code where definitions and uses can be changed together; established, external, intentional, and generated names are excluded.
- Applies by paths: `hcc1/*.cc`, `plugin/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `biuld_new_param`, `build_new_param`, `check_bad_dara_reference`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Compare the apparent misspelling with established spelling of the same technical term in nearby declarations, APIs, and documentation.
  - Search declarations, definitions, callers, tests, and documentation for both the existing and proposed spellings.
  - Inspect linkage, exported symbols, plugin hooks, serialized names, command-line contracts, generated inputs, and compatibility requirements before renaming.
  - If the symbol is unused or obsolete, verify that deletion removes every declaration and caller; otherwise rename all in-scope references consistently.
  - Repeat both spelling searches after the change to confirm that no accidental occurrence remains.
  - Compile the affected target and run its focused tests after a rename or deletion.
- Counterexamples:
  - An established external ABI, serialized name, command-line contract, or third-party callback may require a compatibility alias or staged migration.
  - A domain-specific term that merely resembles a typo should not be changed without evidence of the intended spelling.
  - A generated identifier should be corrected at its generator or schema source rather than only in generated output.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:63331:4ecd9b9d_00c4e7c9`, `hgcc:59504:f4b2a109_5d6dfc7e`
- Related cards: `HG-EXP-05FCC5BCEAA5BED6`, `HG-EXP-23D084BD01C0046A`, `HG-EXP-670F7A3FDCCDAA6A`, `HG-EXP-8AC2C24A3B6EAB60`, `HG-EXP-DE5E05FEF50D3230`, `HG-EXP-EBF9A103C9761622`

## `HG-EXP-703C20CA03A45423` - Let comment indentation reflect block structure

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-priority advisory style cleanup with no implied correctness defect.`.
- Judgment: A standalone block comment should use the same indentation as adjacent statements at its structural level unless it is deliberately aligned as part of a multiline expression or specially formatted comment block.
- Reviewer intent: Make the structural association of standalone comments immediately legible and avoid formatting that implies a false nesting level.
- Desired quality: Locally consistent indentation in which comments and sibling statements visually occupy the same block level.
- Rationale: Even a one-column discrepancy can imply different nesting and distract readers despite leaving behavior unchanged. Current convention evidence supports GCC formatting consistency only at a general level, and the frozen source search does not verify the historical line or establish a broader indentation rule.
- Scope: Newly changed standalone comments inside tree-SSA C++ function bodies where adjacent code establishes an unambiguous block indentation.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-abortinsert.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `/*`, `//`
- Applies by change_kinds: `implementation`
- Checks:
  - View the changed region with whitespace visible and identify the comment's actual syntactic block.
  - Compare the comment's leading indentation with neighboring standalone statements and comments at that block level.
  - Check braces and control-flow nesting to ensure the proposed alignment represents structure rather than mere column similarity.
  - Exclude comments participating in continuation alignment, documentation layout, tables, diagrams, or other deliberate formatting.
- Counterexamples:
  - A comment is aligned with a continued expression rather than standing alone at block level.
  - A documentation block, table, or diagram deliberately preserves internal formatting.
  - A comment describes a nested construct and is correctly indented with that construct rather than with outer statements.
- Taste dimensions: `local_consistency`, `structural_readability`
- Source intents: `hgcc:63740:f7886179_614836dd`
- Related cards: `HG-EXP-2297FDFCB42B7795`, `HG-EXP-55BAF46422802067`, `HG-EXP-5C7ED52A1F0456A9`, `HG-EXP-644C62DE6B069F4F`, `HG-EXP-B95948EF08FBE1B2`, `HG-EXP-EA80E3369CD6CAE0`, `HG-EXP-EFA781ADEBBA4B3D`

## `HG-EXP-7061C996D6C6B9C4` - Keep touched control-flow formatting locally consistent

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Formatting nit: when comparison with adjacent code demonstrates a mismatch in a touched block, request a confined correction without requiring semantic changes or unrelated reformatting.`.
- Judgment: When a diff adds or modifies nested C++ control flow in the matched source classes, follow the surrounding file's spacing, brace, indentation, and trailing-whitespace conventions so visible nesting agrees with syntactic ownership; keep the correction formatting-only unless a distinct semantic defect is demonstrated.
- Reviewer intent: Make each touched branch and loop body easy to associate with its controlling statement without changing control-flow semantics.
- Desired quality: Locally consistent control-keyword spacing, brace placement, indentation, and whitespace that clearly represent syntactic nesting.
- Rationale: Inconsistent layout can obscure how branches and loops are nested and make correctness review harder. A confined formatting correction improves legibility without introducing semantic changes or unrelated churn.
- Scope: Newly added or modified nested control-flow blocks in hand-written C++ IPA-oriented and loop-vectorizer implementation files; excludes semantic restructuring, generated or macro-controlled layouts, and broad reformatting.
- Applies by paths: `hcc1/ipa-*.cc`, `gcc/tree-vect-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `if`, `else`, `while`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace the braces and syntactic nesting of each added or modified if, else, and while, then confirm that indentation represents the same associations.
  - Compare control-keyword spacing, brace placement, indentation depth, and trailing whitespace with adjacent unchanged blocks at the same nesting level.
  - Compare the ordinary and whitespace-ignored diffs and verify that conditions, operators, calls, assignments, and branch actions remain unchanged.
  - Confirm that the formatting edit is confined to the affected control-flow block and does not introduce unrelated reformatting.
- Counterexamples:
  - A touched block that already matches adjacent formatting and has clear nesting does not warrant additional cleanup.
  - Macro bodies, generated fragments, and preprocessor-controlled layouts may follow a different local convention and are not violations merely because they differ from ordinary C++ blocks.
  - A wrong predicate, branch association, or branch action requires separate semantic review and suitable tests rather than a formatting-only correction.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:64107:67168916_e96711ee`, `hgcc-plugin:64107:b2f9a15d_de722652`, `hgcc:62337:77eda889_4e1b1894`
- Related cards: `HG-EXP-0B151A60B85C1780`, `HG-EXP-15A002A316B879E2`, `HG-EXP-32A5CB23B0D1598E`, `HG-EXP-5373C0B1FB34CB0C`, `HG-EXP-83CFE74321FE81C3`, `HG-EXP-8E777C203A544A97`, `HG-EXP-98BD2AD810559974`, `HG-EXP-A46BCB065018AA5E`, `HG-EXP-A5BFF1EDABCAC5D5`, `HG-EXP-B3960030D7A8BBF8`, `HG-EXP-D216F88C7A40E35C`, `HG-EXP-E41ED1220C637714`

## `HG-EXP-70C7F9CD2E6D5011` - Carry established formatting corrections through analogous helpers

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Expected project-convention cleanup, but a style and maintainability requirement rather than a correctness blocker.`.
- Judgment: When review has already established a specific GCC-formatting correction in a new manually maintained module, check analogous helpers for the same deviation and apply that correction consistently; do not infer unrelated edits from a bare continuation comment.
- Reviewer intent: Carry a specifically established GCC-formatting correction through analogous manually maintained functions in the same new C or C++ module without guessing beyond the evidenced pattern.
- Desired quality: Consistent host-project formatting with review requests bounded by an identifiable convention and nearby precedent.
- Rationale: Consistent application avoids a local formatting dialect and repeated line-by-line cleanup. The exact final historical edits are unobserved, and current-source verification found no exact API tied to the old module, so the lesson is limited to corrections recoverable from the same patch or review context.
- Scope: Same-patch continuation reviews of manually maintained C or C++ in a newly integrated GCC module. The precise historical correction and final edit are not currently observable.
- Applies by paths: `hclog/hygon-logger.h`, `**/*.c`, `**/*.cc`, `**/*.h`
- Applies by languages: `c`, `c++`
- Applies by ir: `NONE`
- Applies by keywords: `return`
- Applies by change_kinds: `implementation`, `interface`, `new_file`
- Checks:
  - Locate the preceding review comment or corrected hunk and enumerate the exact spacing, function-layout, and brace-layout rules it establishes.
  - Compare every analogous added or modified helper in the same module against that enumerated pattern.
  - Classify each affected file as manually maintained, generated, or externally maintained before requesting project-style changes.
  - If the antecedent correction is unavailable or does not cover the construct, request clarification instead of expanding the cleanup by inference.
- Counterexamples:
  - Generated or externally maintained code that deliberately preserves another source's formatting is outside this judgment.
  - An adjacent helper that already satisfies the established formatting rule does not need unrelated stylistic rewriting merely because it is nearby.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:62519:f0c2dfa7_18c49e3d`
- Related cards: `HG-EXP-50A09A510A46873E`, `HG-EXP-5CEA344265ADEB25`, `HG-EXP-D216F88C7A40E35C`, `HG-EXP-DAC3981C817F6698`

## `HG-EXP-7163CAD068ED0D9F` - Let Formatter Evidence Set the Wrapping Boundary

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Clarifying style question; close without an edit when width and formatter evidence demonstrate compliance.`.
- Judgment: Do not request a formatting-only line split when the line is within the configured limit and the authoritative formatter leaves it unchanged; require wrapping when either test fails.
- Reviewer intent: Distinguish genuine line-length violations from formatting-only churn by checking the configured width and authoritative formatter before requesting a split.
- Desired quality: Consistent source formatting without unnecessary wrapping or readability-neutral churn.
- Rationale: Wrapping can improve an overlong condition, but splitting an already compliant, formatter-stable line adds churn without demonstrated benefit. The frozen current-source search found no exact API hit, which does not establish the current formatter policy; every review must recheck the touched file's active convention.
- Scope: Formatting-only review of long conditional lines near the configured width in IPA C++ implementation files.
- Applies by paths: `gcc/ipa-inline.cc`, `gcc/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `else`
- Applies by change_kinds: `implementation`
- Checks:
  - Measure the resulting line using the width and tab rules configured for the touched source class and compare it with the accepted limit.
  - Run the authoritative formatter for the touched file and diff its output against the proposed line.
  - If the line is compliant and formatter-stable, identify a separate readability defect before requesting a manual split.
- Counterexamples:
  - The condition exceeds the configured limit or the formatter rewrites it; requesting the formatter's wrapping is supported.
  - A separate convention requires multiline operands, or the expression is demonstrably difficult to read despite fitting the width; formatter stability alone does not settle that concern.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:64095:3e9074ff_8df3aa42`

## `HG-EXP-71B27D32ADA13A67` - Make simple upper clamps explicit

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory style recommendation`.
- Judgment: For compatible, side-effect-free scalar operands, prefer a direct \`MIN\` expression when a branch does nothing except replace a value that exceeds an upper bound.
- Reviewer intent: Make a scalar bound immediately recognizable through an established selection idiom when semantics are unchanged.
- Desired quality: Concise target code that exposes its bounded-value invariant without incidental control flow.
- Rationale: A direct minimum expression communicates the bound more clearly and reduces the surface for inconsistent edits. Current source confirms the bound identifier and a nearby conditional, but it does not establish that the historical branch is currently present or equivalent to this rewrite.
- Scope: A side-effect-free scalar upper clamp in x86 target C++ code with compatible operand types.
- Applies by paths: `gcc/config/i386/*.cc`, `gcc/config/i386/i386-features.cc`
- Applies by languages: `c++`
- Applies by ir: `TARGET`
- Applies by keywords: `MIN`, `prefetch_block`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm that the branch body performs only the bounded assignment and has no logging, state updates, or control transfers.
  - Check operand types, conversions, evaluation count, and side effects before comparing the branch with \`MIN\`.
  - Exercise values below, equal to, and above the bound and compare the old and proposed results.
- Counterexamples:
  - Retain explicit control flow when the branch performs additional work, operand evaluation has relevant side effects, or type conversion changes the selected value.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:62082:975e4a41_b0b8929b`
- Related cards: `HG-EXP-1E15013E1DFF9DAE`

## `HG-EXP-747F1DA58D6BBF89` - Return an unchanged boolean predicate directly

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `non_blocking_nit`.
- Judgment: When a conditional merely returns true when a side-effect-free boolean predicate is true and false when it is false, return that predicate directly.
- Reviewer intent: Make small predicate helpers expose their actual logic without ceremonial branching.
- Desired quality: Concise and transparent boolean helper implementations.
- Rationale: The redundant branch adds no behavior and makes readers verify an unnecessary equivalence. The current-source record is a no-exact-hit limitation and does not show that this shape remains in current code, so the judgment stays local and non-blocking.
- Scope: Small dominance-related predicate helpers in tree-SSA loop code whose branches only reproduce an existing boolean result.
- Applies by paths: `gcc/tree-ssa-loop-manip.cc`, `gcc/tree-ssa-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`
- Applies by keywords: `bool`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare both branches and verify that they perform no work other than returning the predicate's unchanged truth value.
  - Confirm that the expression is boolean, evaluated exactly once, and has no conversion behavior that the branch currently changes.
  - Check for diagnostics, logging, cleanup, instrumentation, or assertions attached to either branch before simplifying it.
  - Build the affected code and run its focused tests after replacing the branch with a direct return.
- Counterexamples:
  - Branches that emit diagnostics, update state, perform cleanup, or deliberately transform the result should remain explicit.
  - A conditional that normalizes a non-boolean value under a materially different conversion contract is not necessarily equivalent to returning the expression directly.
  - An inverted mapping requires an explicit negation rather than returning the original predicate unchanged.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc:62594:7d343c9b_ad6a9c3c`
- Related cards: `HG-EXP-63FD80C4CAC3A09B`, `HG-EXP-FA65AD2E2A0F89FF`

## `HG-EXP-751DC141B7CF1023` - Use identifier casing that exposes runtime roles

- Lifecycle: `active`; kind: `invariant`; generality: `gcc_domain`; enforcement: `Treat a clear mismatch as a direct style correction and verify mechanically that the rename covers the declaration and all uses.`.
- Judgment: Use ordinary lower-case identifier style for runtime parameters and locals; do not give them all-capital macro-style names unless the governing subsystem convention explicitly requires it.
- Reviewer intent: Make ordinary parameters and locals visually distinct from macros and identifiers governed by constant-style conventions.
- Desired quality: Naming that communicates identifier category and lets readers recognize runtime values immediately.
- Rationale: Consistent casing carries identifier-category expectations during reading, searching, and review. Macro-style casing on a runtime parameter or local creates avoidable ambiguity about its role.
- Scope: Ordinary C++ parameters and locals governed by GCC-style identifier casing.
- Applies by paths: `hcc1/specialize-mem.cc`, `**/*.cc`, `**/*.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `VEC_SIZE`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Inspect each all-capital identifier's declaration to determine whether it is a macro, a conventionally defined constant, a parameter, or a local.
  - Compare the identifier with the governing project and subsystem naming conventions rather than judging spelling alone.
  - When renaming an ordinary parameter or local, update its declaration and every use, search the affected scope for the stale spelling, and compile the affected unit when available.
- Counterexamples:
  - An actual preprocessor macro should retain the project's macro casing.
  - An identifier category governed by an explicit subsystem convention is not defective merely because it differs from the general rule.
- Taste dimensions: `naming_consistency`, `role_legibility`, `explicit_invariants`
- Source intents: `hgcc-plugin:63281:7730b6ac_838fb088`

## `HG-EXP-78B1AC399B5B6222` - New subsystems inherit GCC coding conventions

- Lifecycle: `active`; kind: `taste`; generality: `gcc_domain`; enforcement: `Strong project-conformance expectation treated as a required review cleanup, though not a correctness invariant.`.
- Judgment: Manually maintained C and C++ added to GCC should follow GCC coding conventions and established surrounding naming and comment style; being a new subsystem is not itself a style exemption.
- Reviewer intent: Prevent newly integrated modules from creating a private naming, formatting, and comment dialect inside the GCC codebase.
- Desired quality: Manually maintained code that GCC maintainers can read and modify using familiar project-wide conventions.
- Rationale: A new module becomes long-lived project code, so divergent conventions increase review friction and maintenance cost. Current-source search did not validate the historical module itself, but the verified coding-style sources independently establish the transferable project convention.
- Scope: Manually maintained C and C++ integrated into GCC, excluding generated or externally maintained code and documented convention exceptions.
- Applies by paths: `hclog/hygon-logger.h`, `**/*.c`, `**/*.cc`, `**/*.h`
- Applies by languages: `c`, `c++`
- Applies by ir: `NONE`
- Applies by keywords: `gcc_assert`, `gcc_unreachable`
- Applies by change_kinds: `implementation`, `interface`, `new_file`
- Checks:
  - Determine whether each changed file is manually maintained GCC code rather than generated, vendored, or externally maintained material.
  - Compare changed function definitions, calls, control blocks, casts, names, comments, indentation, and line lengths with the current GCC coding-style guide.
  - Compare subsystem-specific names and comments with adjacent maintained files and require any deliberate exception to be documented.
  - Run a diff whitespace check and inspect every reported trailing-space or tab issue.
- Counterexamples:
  - Generated files and imported code maintained by an external upstream may preserve their source conventions.
  - A documented language or subsystem convention may override a general naming preference; local consistency with that established convention is not a violation.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:62519:fcbf8f66_e3874206`
- Related cards: `HG-EXP-97568C9E101B6716`, `HG-EXP-CE1801A4ED754009`, `HG-EXP-D64A90B14C0701D8`

## `HG-EXP-79D6E99C5D30A649` - Express any-of flag assertions as one mask test

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `nit`.
- Judgment: For an assertion that requires at least one member of a bitmask family, prefer one intersection with the combined allowed mask; do not use that form for exactly-one or forbidden-combination invariants.
- Reviewer intent: Make an assertion's syntax directly communicate that any member of one flag family is sufficient.
- Desired quality: A concise, idiomatic assertion whose bitmask expression matches the intended any-of invariant.
- Rationale: A combined mask makes the accepted flag family visible in one expression and avoids duplicated field access. Its equivalence depends on the invariant being any-of rather than exactly-one.
- Scope: Assertions over CFG edge-flag families in GIMPLE loop code. The historical final expression and an exact current implementation were not found, so equivalence must be demonstrated at the changed assertion.
- Applies by paths: `gcc/tree-ssa-loop-*.cc`, `gcc/tree-ssa-loop-prefetch.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`
- Applies by keywords: `gcc_assert`, `EDGE_TRUE_VALUE`, `EDGE_FALSE_VALUE`
- Applies by change_kinds: `implementation`
- Checks:
  - Write the truth table for no flags, each individual flag, and all allowed flags together; verify the combined-mask test matches the original expression.
  - Check whether extra or simultaneous flags are permitted; use an equality, population-count, or explicit exclusion when the invariant is stronger than any-of.
  - Verify the tested operands are side-effect-free and that integer conversions and operator precedence preserve the intended mask.
  - Compile with checking enabled and exercise both accepted and rejected edge-flag combinations where tests can reach them.
- Counterexamples:
  - Exactly one flag must be present, so a nonzero intersection would incorrectly accept multiple flags.
  - Allowed flags may coexist with a forbidden flag that must be rejected explicitly.
  - Repeated operand evaluation has observable effects, so a mechanical boolean-to-mask rewrite is not equivalent.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:65161:6727c201_003569fa`
- Related cards: `HG-EXP-8D8605389FB8B5BB`

## `HG-EXP-79E288B6F3F7C47B` - Follow an established prose convention for operator names

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory formatting nit after the local prose convention is demonstrated.`.
- Judgment: When surrounding prose consistently separates the word \`operator\` from a symbolic overloaded-operator name, use the same notation in new subjects or documentation; do not rewrite literal C++ identifiers or expressions to satisfy a prose convention.
- Reviewer intent: Keep overloaded-operator names readable and locally consistent in permanent prose without confusing prose presentation with literal C++ spelling.
- Desired quality: Polished, consistently tokenized commit subjects and technical prose.
- Rationale: Consistent prose notation can expose token boundaries in frequently scanned history, but the evidence supports only a local presentation preference for one highlighted spelling. It does not establish a language-wide rule or prove that analogous operator names require the same edit. The frozen source search cannot confirm the prose convention.
- Scope: Commit subjects and nearby technical prose that name C++ overloaded operators under an already established local presentation convention.
- Applies by paths: `/COMMIT_MSG`, `**/*.md`
- Applies by languages: `commit-message`, `markdown`
- Applies by ir: `NONE`
- Applies by keywords: `operator*`, `operator/`
- Applies by change_kinds: `commit_message`, `documentation`
- Checks:
  - Classify each occurrence as prose, a literal identifier, a code span, a declaration, or an expression before proposing a spacing change.
  - Inspect nearby subjects or documentation in the same context and flag a new operator-name spelling only when they demonstrate a consistent prose convention.
  - Check each operator spelling independently; do not infer that an analogous symbol needs alteration solely because one highlighted occurrence did.
  - Verify that the edit changes presentation only and leaves literal source syntax, URLs, and quoted identifiers intact.
- Counterexamples:
  - A code span or quoted identifier intentionally preserves the literal C++ spelling \`operator\*\`.
  - Surrounding project prose consistently uses the unseparated spelling, so one historical preference does not establish the opposite convention.
  - An analogous operator name was not part of the evidenced judgment and local usage is mixed.
- Taste dimensions: `local_consistency`, `prose_readability`, `source_prose_distinction`
- Source intents: `hgcc:60751:e8cfe3e1_b55ac6f5`
- Related cards: `HG-EXP-9EBB7CD1A92ED957`

## `HG-EXP-7C12C6310005AC37` - Match local control-flow formatting in plugin additions

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory formatting nit; it must not substitute for correctness review of guard placement.`.
- Judgment: New single-statement conditionals in plugin C++ should follow the surrounding GCC spacing, indentation, and brace convention without changing control flow.
- Reviewer intent: Keep small control-flow additions visually consistent so reviewers can scan their behavior without isolated formatting noise.
- Desired quality: Readable C++ formatting consistent with the surrounding plugin source.
- Rationale: Uniform presentation makes a guard and its controlled statement easier to recognize and prevents a small addition from introducing a competing local style. The current-source search found no exact helper hit, so it does not confirm the current plugin file or the logical placement of the historical guard.
- Scope: Formatting-only review of newly added null-guard conditionals with a lone \`continue\` in C++ plugin implementation files.
- Applies by paths: `plugin/hcc1/*.cc`, `plugin/hcc1/adr-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `strip_op`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect at least three nearby conditionals in the same file and compare spacing after the control keyword, indentation, and treatment of a lone controlled statement.
  - Verify that the new guard has a visible separation between the control keyword and opening parenthesis and that its controlled statement is indented at the local level.
  - If braces are removed or moved, compare the parsed control-flow structure before and after the formatting edit to ensure the same statement remains guarded.
- Counterexamples:
  - The branch contains multiple statements, a declaration, or a comment whose association is clearer with braces.
  - The surrounding file deliberately and consistently uses braces for every single-statement branch.
  - The disputed issue is whether the guard occurs before a mutation; formatting review alone cannot establish that ordering.
- Taste dimensions: `local_consistency`, `control_flow_scanability`, `minimal_diff_noise`
- Source intents: `hgcc:60743:7a502c1a_3aeaf430`
- Related cards: `HG-EXP-DCBDCFBC503357B3`, `HG-EXP-EEE9F4A8E26A9E35`, `HG-EXP-F5F98B32BC16BED5`, `HG-EXP-FF248CE864EA5B3F`

## `HG-EXP-7E7B46230A7AA3FD` - Use the dedicated zero predicate in a guarded step test

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory API-idiom preference from a single review; the evidence supports only the localized predicate substitution, not a blocking null-safety rule or behavioral claim.`.
- Judgment: When a changed GIMPLE loop condition already guards \`DR_STEP\` and then uses \`tree_int_cst_compare\` with \`size_zero_node\` solely to recognize zero, prefer replacing only that comparison with \`integer_zerop\`.
- Reviewer intent: Express the changed guarded data-reference step zero test with \`integer_zerop\` while leaving its existing short-circuit guard and surrounding logic intact.
- Desired quality: A recognizable GCC zero-test idiom applied without expanding the requested edit beyond the zero-test expression.
- Rationale: The inline review directly proposes \`integer_zerop\` for the shown guarded zero comparison. The supplied current-source excerpts show unrelated uses of \`integer_zerop\` and \`size_zero_node\`; they do not establish the reviewed final expression, a null-input contract, or a behavioral defect. The transferable lesson is therefore the localized idiom preference, not a separate null-safety rule.
- Scope: The patch shape of a guarded data-reference step zero test in C++ GIMPLE loop implementation code.
- Applies by paths: `gcc/tree-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `LOOP`
- Applies by keywords: `DR_STEP`, `tree_int_cst_compare`, `size_zero_node`, `integer_zerop`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate an added or modified loop condition that guards \`DR_STEP\` and then compares the same value with \`size_zero_node\` through \`tree_int_cst_compare\`.
  - Confirm that the comparison is used only as an equality-to-zero test, rather than to construct, assign, or return a zero tree value.
  - Review the proposed edit as a substitution of only the zero-test expression with \`integer_zerop\`.
  - Compare the complete condition before and after the edit and verify that its existing conjuncts and short-circuit order are unchanged.
- Counterexamples:
  - The change constructs, assigns, or returns \`size_zero_node\` instead of testing a value for zero.
  - The condition has no existing \`DR_STEP\` guard; the supplied evidence does not establish whether \`integer_zerop\` accepts a null operand.
  - The proposed edit removes or reorders surrounding guards in addition to replacing the zero comparison.
  - The comparison tests ordering or another relation rather than equality with zero.
- Taste dimensions: `canonical_api_use`, `minimal_change`
- Source intents: `hgcc:62809:ba5bd90a_43b4745e`
- Related cards: `HG-EXP-19D427126D3F3A1C`, `HG-EXP-954387891102E0C4`, `HG-EXP-F5AB0358EDA8B7C7`

## `HG-EXP-81C9BB749FE37CAB` - Use the Established Sentence Form for Prose Block Comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-severity formatting nit governed by the established local form.`.
- Judgment: When a new or revised block comment is intended as prose, express it in the surrounding established form with complete wording, conventional interior spacing, capitalization, and terminal punctuation.
- Reviewer intent: Make plugin implementation prose scan like surrounding comments while preserving its technical content.
- Desired quality: Complete, mechanically consistent sentence-style comments whose meaning remains aligned with the guarded, registered, or documented code.
- Rationale: Fragmentary or mechanically inconsistent prose increases scanning friction and can obscure whether a comment actually describes the associated operation or contract. Local convention, rather than a universal sentence form, determines the exact mechanics.
- Scope: New or revised hand-authored prose block comments in plugin pass-registration, feature-gating, and loop or SSA helper implementation files; directives, generated text, code fragments, labels, and established headings are excluded.
- Applies by paths: `plugin/**/plugin-with-passes.cc`, `plugin/**/tree-ssa-loop-*.cc`, `plugin/hcc1/plugin-with-passes.cc`, `plugin/hcc1/tree-ssa-loop-matrix-exp.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `*/`, `/*`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Classify the block comment as prose, a directive, code-shaped text, generated content, a label, or a heading; apply sentence mechanics only to prose.
  - Compare its opening and closing interior spacing with immediately adjacent established prose comments.
  - Check that the prose uses the locally conventional completeness, initial capitalization, and terminal punctuation.
  - For leading helper documentation, confirm that the revised text retains the operation summary and any non-obvious contract information.
  - Reread the formatted comment against the guarded, registered, or implemented code and verify that its technical meaning is unchanged.
- Counterexamples:
  - A directive, code fragment, generated token, or intentionally non-sentence label need not be rewritten as prose.
  - A short heading is acceptable when the surrounding file consistently treats headings as a distinct documented form.
  - A file with a different established comment form is not evidence for importing the mechanics used in another file.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:61073:5505835f_4f8bb394`, `hgcc:61073:67d322a2_09f3d79e`
- Related cards: `HG-EXP-025B292F5CA59BF3`, `HG-EXP-4E3DDBB289C60F3B`, `HG-EXP-62CDEE3AFD37EE4E`, `HG-EXP-644C62DE6B069F4F`, `HG-EXP-84251E0DB1EC70F7`

## `HG-EXP-83CFE74321FE81C3` - Let Shell Indentation Reflect Structural Nesting

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Direct localized style correction demonstrated in a later historical snapshot.`.
- Judgment: At shell-script top level, comments and statements should begin at the left margin; indent only content that is structurally nested or continued.
- Reviewer intent: Keep shell layout honest about control-flow scope so top-level sections cannot be mistaken for nested content.
- Desired quality: Readable shell scripts whose indentation consistently communicates actual structural nesting.
- Rationale: Unwarranted indentation visually attaches a top-level section to a neighboring block and obscures the script's structure. A later historical snapshot demonstrated the localized correction, but the frozen upstream search found no exact API and the cited checklist supplies only a general formatting expectation, so broader shell-style authority is not claimed.
- Scope: Top-level comments and statements in packaging shell scripts; excludes structurally nested blocks, continuations, and here-document contents.
- Applies by paths: `build-script/pack-deb.sh`, `**/pack-*.sh`
- Applies by languages: `shell`
- Applies by ir: `NONE`
- Applies by keywords: `if`, `for`, `while`
- Applies by change_kinds: `build`, `script`
- Checks:
  - Run the repository-configured shell formatter, if present, and inspect any indentation diff against the intended shell dialect.
  - Map each changed comment or statement to its enclosing conditional, loop, function, subshell, or grouped command; flag indentation deeper than that structural level.
  - Check apparent exceptions for line continuation or here-document content before changing their indentation, then run the shell syntax checker.
- Counterexamples:
  - A comment genuinely inside a conditional or loop should remain indented with that block.
  - Continuation lines and here-document bodies may be aligned independently of shell control-flow indentation.
  - Indentation inside a function body is structural even when the function is declared at top level.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:57561:b368e6c7_7fcfa30f`
- Related cards: `HG-EXP-50A09A510A46873E`, `HG-EXP-7061C996D6C6B9C4`, `HG-EXP-8AB16DFBBFACD949`, `HG-EXP-8E777C203A544A97`, `HG-EXP-FA797E4F621B7FFD`

## `HG-EXP-83FD048C59670C07` - Request local formatting without inventing a commit-message layout

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Required commit-documentation correction in the evidenced patch; specific layout requirements for a new diff must be backed by current local convention.`.
- Judgment: For a terse commit message accompanying an added build parameter, require the applicable local formatting to be followed, but do not infer a particular subject-and-body layout from this case.
- Reviewer intent: Have a terse commit message rewritten in the expected local format while treating explanation of the added parameter as a separate content concern.
- Desired quality: A consistently formatted commit record whose required layout comes from the repository rather than from this singleton.
- Rationale: The reviewer explicitly requested both a formatting correction and an explanation of the added parameter. The supplied thread does not state the expected format, and the verification records do not establish one, so this card preserves only the local-consistency judgment and leaves the technical explanation as a separate concern.
- Scope: Commit-message formatting for changes described as adding a build parameter or build branch; excludes implementation mechanics and the separate question of whether the parameter's effect is explained accurately.
- Applies by paths: `/COMMIT_MSG`, `**/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `branch`
- Applies by change_kinds: `build`, `commit_message`
- Checks:
  - Read the complete commit message and identify a formatting deviation only by comparing it with a current repository rule or accepted local example available to the review.
  - Request only formatting edits supported by that evidence; this case alone does not establish a separator, component prefix, subject shape, or wrapping width.
  - Evaluate whether the parameter's purpose is explained as a separate content check; do not treat missing technical explanation as proof of a formatting defect.
- Counterexamples:
  - The message follows the evidenced local format but omits the parameter's purpose; that is a content concern rather than this formatting lesson.
  - No current local rule or example establishes the claimed layout, so this source does not justify prescribing one.
  - The change adds no analogous build parameter or branch and its commit message is not terse in the demonstrated way.
- Taste dimensions: `local_consistency`, `evidence_bounded_review`
- Source intents: `hgcc:63096:1dd09680_d3a03262`
- Related cards: `HG-EXP-1B82C4498C42A03B`, `HG-EXP-9EBB7CD1A92ED957`

## `HG-EXP-84251E0DB1EC70F7` - Match explanatory comments to their established local form

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory, low-severity formatting nit; request normalization only after confirming a clear convention and no functional or semantic reason for the difference.`.
- Judgment: A new or rewritten ordinary explanatory comment should follow the form established by comparable nearby comments when a clear local convention exists; preserve a different form when its role, tooling, or content requires it.
- Reviewer intent: Keep comments serving the same local explanatory role visually coherent without erasing distinctions required by semantics, tooling, or specialized comment roles.
- Desired quality: Readable, convention-aligned source presentation with low formatting churn and unambiguous comment semantics.
- Rationale: A one-off delimiter or layout among equivalent prose creates visual noise, can falsely imply a documentation distinction, and invites later cleanup. The evidence does not establish a universal delimiter rule, so normalization is justified only by a stable local or repository convention and must not alter content or behavior.
- Scope: New or rewritten ordinary explanatory comments in hand-authored C++ plugin source where comparable comments in the immediate function, declaration group, or file establish a stable form; excludes specialized roles, generated or imported content, and regions without a clear convention.
- Applies by paths: `hcc1/*.cc`, `hcc1/ipa-linked-list-mempool-opt.cc`, `hcc1/tree-loop-type-promotion.cc`, `plugin/hcc1/*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`, `plugin/hcc1/tree-reference-argument-promotion.cc`, `plugin/hcc1/tree-split-function-arg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `/*`, `/**`, `//`
- Applies by change_kinds: `documentation`, `implementation`, `new_file`
- Checks:
  - Classify each changed comment as ordinary explanatory prose, a short annotation, documentation syntax, generated or imported text, a tooling directive, a syntax example, or comment-like data before comparing forms.
  - Inspect comparable comments in the same function, declaration group, and file, including the nearest unchanged examples above and below, and determine whether they establish a clear prevailing form.
  - Check whether documentation tooling, an interface-versus-implementation distinction, or an applicable coding standard gives the differing form a functional or semantic purpose.
  - Enumerate all analogous comments added or rewritten by the patch and flag unexplained mixing rather than repairing only the first reported occurrence.
  - Normalize only comments serving the same role; then inspect the diff to confirm that comment text, code, declarations, generated strings, and behavior are unchanged apart from necessary delimiters and whitespace.
  - If neither the repository rules nor the surrounding source establishes a clear preference, do not block the patch on comment syntax alone.
- Counterexamples:
  - A public API or documentation annotation intentionally consumed by tooling should not be converted to match ordinary implementation comments.
  - Different forms are justified when they consistently distinguish interface contracts from local implementation notes.
  - A region or declaration group that consistently uses line comments for the same role should retain that form.
  - A file or region with no established local convention does not support requiring a delimiter solely from historical preference.
  - Generated or imported content, fixtures, string literals, commented syntax examples, and other payloads whose delimiters are data are outside this preference.
  - End-of-line notes, namespace-closing or guard annotations, documentation comments, and tooling directives may legitimately use forms distinct from standalone explanatory prose.
- Taste dimensions: `local_consistency`, `low_churn_formatting`, `visual_coherence`
- Source intents: `hgcc-plugin:63331:59fbf516_24ad87da`, `hgcc-plugin:63331:da8a4476_5f5e24db`, `hgcc-plugin:63925:3e91975a_b1e2b2f9`, `hgcc:59504:792255f1_9f8dfd18`, `hgcc:60135:bd40f881_f2d286c1`, `hgcc:60599:a8245771_0ba6e52b`
- Related cards: `HG-EXP-025B292F5CA59BF3`, `HG-EXP-186ABED10D3DA7B0`, `HG-EXP-33C3EF181DB8B628`, `HG-EXP-3EE6AF865CB242E0`, `HG-EXP-4E3DDBB289C60F3B`, `HG-EXP-5C7ED52A1F0456A9`, `HG-EXP-62688669326BA953`, `HG-EXP-644C62DE6B069F4F`, `HG-EXP-81C9BB749FE37CAB`, `HG-EXP-8B1F39E297BB3003`, `HG-EXP-924049770E1C8736`, `HG-EXP-A5BFF1EDABCAC5D5`, `HG-EXP-B95948EF08FBE1B2`, `HG-EXP-C2232A635BDB8C02`, `HG-EXP-E21149B0D72AA601`

## `HG-EXP-849451C5DA64CB66` - Issue-style test names must identify the issue they claim

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Request a rename or corrected issue reference when the prefix has an established incompatible meaning; otherwise treat the concern as a convention question pending local evidence.`.
- Judgment: When a regression-test filename uses an issue-reserved prefix, its identifier should belong to the tracker denoted by that prefix; otherwise use a descriptive name and place the actual issue reference in supported metadata or comments.
- Reviewer intent: Keep regression-test names traceable without assigning an established issue prefix to an unrelated identifier.
- Desired quality: Test names communicate durable and unambiguous provenance according to the local testsuite convention.
- Rationale: Overloading a familiar issue prefix with another numbering system falsely implies a corresponding bug record and makes later investigation harder. The correction depends on an established local convention, not on a universal preference for numbered filenames.
- Scope: New or renamed C regression tests in a plugin DejaGnu subtree whose basename combines an issue-reserved prefix with a numeric identifier.
- Applies by paths: `plugin/testsuite/gcc.dg/hcc1/**/*.c`, `plugin/testsuite/gcc.dg/hcc1/struct/pr59977.c`
- Applies by languages: `c`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `PR`
- Applies by change_kinds: `new_file`, `rename`, `test`
- Checks:
  - Inspect neighboring test filenames and the testsuite naming documentation to determine what the proposed prefix denotes.
  - Verify that the numeric identifier belongs to the tracker represented by that prefix; otherwise rename the test or record the actual issue through supported metadata or comments.
  - Run the affected DejaGnu subset after a rename and confirm that test discovery, result names, and references are updated consistently.
- Counterexamples:
  - A test named with a genuine project issue number according to the established convention needs no descriptive replacement.
  - An ordinary descriptive filename that uses no issue-reserved prefix does not need an issue identifier merely for uniformity.
- Taste dimensions: `diagnostic_precision`, `explicit_invariants`
- Source intents: `hgcc:59977:cc7b7520_c00f0ac7`
- Related cards: `HG-EXP-C1562A981A2A4F1B`

## `HG-EXP-85063D3240064703` - Use direct truth tests only for pointer presence

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Direct style simplification requested across analogous occurrences, with no functional defect claimed.`.
- Judgment: For pointer-like RTX operands in embedded machine-description predicates, prefer direct truth or negation tests over explicit null comparisons when presence is the condition's only meaning.
- Reviewer intent: Reduce syntactic noise in embedded machine-description predicates while preserving the exact meaning and polarity of pointer-presence tests.
- Desired quality: Concise, symmetric, and locally consistent conditions whose null-versus-present branch is immediately visible.
- Rationale: Direct tests can make nested predicates easier to read, but the simplification is valid only after confirming pointer-like semantics and unchanged grouping. Current-source verification found no exact upstream hit, so this is not evidence of a current subsystem-wide convention.
- Scope: Null and non-null tests of pointer-like RTX operands in embedded C expressions within an x86 machine-description patch shape; current upstream evidence does not confirm analogous occurrences.
- Applies by paths: `gcc/config/i386/chengdu.md`, `gcc/config/i386/*.md`
- Applies by languages: `text`
- Applies by ir: `RTL`, `TARGET`
- Applies by keywords: `operands`
- Applies by change_kinds: `implementation`
- Checks:
  - Establish from the predicate context that the operand expression is pointer-like and that the comparison is solely against the null value, not an integer value or another sentinel.
  - Map each null comparison to its proposed direct form and verify polarity explicitly: null becomes negation and non-null becomes the unnegated expression.
  - Inspect parentheses, operator precedence, short-circuit order, and evaluation count in the rewritten condition to confirm that predicate semantics are unchanged.
  - Search the analogous predicate block for matching null and non-null forms and normalize only occurrences with the same type and meaning; then build the affected target description.
- Counterexamples:
  - Keep an explicit comparison when zero is a meaningful integer or mode value, when the expression is compared with a non-null sentinel, or when pointer-presence semantics have not been established.
- Taste dimensions: `expression_clarity`, `local_consistency`, `semantic_preservation`
- Source intents: `hgcc:60130:fe554b45_b4be7564`
- Related cards: `HG-EXP-2667AE0235507138`

## `HG-EXP-86832D675981C57B` - Keep option-file separator lines genuinely empty

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor formatting correction; request cleanup when the diff introduces or retains the whitespace, without treating it as a correctness blocker.`.
- Judgment: In option-definition source, a line used only as a separator should contain no spaces or tabs; retain whitespace only where the grammar or nonblank content requires it.
- Reviewer intent: Keep semantically empty separators free of invisible content so they do not create review noise or checker failures.
- Desired quality: Whitespace-clean option definitions with stable, reviewable formatting.
- Rationale: Whitespace-only separators convey no information and can trigger style checks or noisy diffs. The current-source record is a no-exact-hit limitation, while authoritative checklist evidence supports the broader no-trailing-whitespace expectation, so this judgment remains limited to the evidenced option-file shape.
- Scope: Whitespace-only separator lines introduced or touched in manually maintained GCC option-definition files.
- Applies by paths: `gcc/*.opt`, `gcc/common.opt`
- Applies by languages: `gcc-option`
- Applies by ir: `NONE`
- Applies by keywords: `Enum`
- Applies by change_kinds: `option`
- Checks:
  - Render the diff with whitespace visible and inspect every added or modified blank-looking line in option-definition files for spaces or tabs.
  - Run the repository whitespace checker, if present, or search changed lines for whitespace-only content and require zero matches.
  - For each match, verify from adjacent records that the line is only a separator rather than grammar-required indentation before removing it.
- Counterexamples:
  - An indented nonblank continuation or field whose leading whitespace is required by the option-file grammar is not an empty separator.
  - Generated option text should be corrected at its generator when direct edits would be overwritten.
- Taste dimensions: `local_consistency`, `diff_hygiene`
- Source intents: `hgcc:62519:75628876_22fd257a`
- Related cards: `HG-EXP-24EDC3FAC0EC2586`, `HG-EXP-32A5CB23B0D1598E`

## `HG-EXP-87239812B7598E42` - Normalize test indentation only against a verified local convention

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory manual review until the applicable local convention is verified; once verified, request the same low-severity correction at all analogous touched locations.`.
- Judgment: When a test change introduces a complete indentation level encoded differently from the repository-local convention, normalize every analogous full-level run in the touched file, but leave sub-level alignment and text literals unchanged.
- Reviewer intent: Protect locally canonical whitespace across analogous additions without changing nesting, alignment, or literal text.
- Desired quality: A touched test uses one verified indentation encoding for complete indentation levels while preserving intentional alignment and embedded text.
- Rationale: Consistent indentation reduces noisy follow-up diffs and style-check failures. The historical review supports consistency within one added C++ test, but it does not establish a current upstream tab policy; the supplied upstream checklist instead rejects tab characters, so a tab-specific rule would overgeneralize.
- Scope: New or modified C++ tests exhibiting repeated full-level indentation inconsistencies under a verified repository-local convention; excludes continuation alignment, embedded text, generated data, and repositories governed by a different current convention.
- Applies by paths: `testsuite/g++.dg/hcc1/ipa/ipa-llmp-66.C`, `testsuite/g++.dg/**/*.C`
- Applies by languages: `c++`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `dg-do`
- Applies by change_kinds: `test`
- Checks:
  - Determine the applicable indentation policy from a current formatter, style configuration, or canonical neighboring tests before proposing a replacement.
  - Inspect every added or modified full-level indentation run in the touched test and compare analogous statements for inconsistent encoding.
  - Run the available whitespace or style check and inspect the resulting diff to confirm that nesting, continuation alignment, and literal text are unchanged.
- Counterexamples:
  - Spaces used for continuation-column alignment are not evidence of an incorrectly encoded full indentation level.
  - Whitespace inside a string, expected-output fragment, or directive must not be normalized as source indentation.
  - Where the current applicable rule forbids tabs, replacing a full level of spaces with a tab would violate rather than enforce the convention.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:63925:fa50abd0_ad5f11e9`
- Related cards: `HG-EXP-D386CD0A75E188A5`, `HG-EXP-FA797E4F621B7FFD`

## `HG-EXP-8775E23403B10556` - Use canonical pass-kind terminology in report labels

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Direct terminology correction for a new or internal report; require compatibility review for an established output format.`.
- Judgment: When output directly stringifies a pass kind, label GIMPLE_PASS as GIMPLE rather than TREE unless the interface intentionally defines and documents a different taxonomy.
- Reviewer intent: Make a user-facing pass-kind label correspond directly to the compiler's canonical category unless a documented compatibility taxonomy requires another name.
- Desired quality: Accurate, unambiguous, and filterable pass-timing output.
- Rationale: A mismatched label obscures the relationship between the reported category and the compiler pass kind and can mislead readers or filters. Current evidence confirms GIMPLE_PASS as a current pass-manager category, but it does not contain the target report helper or prove its present output, so the judgment remains limited to the evidenced stringification shape.
- Scope: User-facing stringification of GIMPLE_PASS in plugin pass-timing reports, excluding unrelated tree terminology and enum renames.
- Applies by paths: `hcc1/passes-plugin-utils.cc`, `hcc1/*plugin*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `GIMPLE_PASS`
- Applies by change_kinds: `implementation`, `interface`, `test`
- Checks:
  - Locate the changed mapping from GIMPLE_PASS to its emitted label and confirm the output is intended to name the pass kind directly.
  - Compare every emitted pass-kind label with the current enum and pass-manager terminology, not only the changed case.
  - Capture timing-report output for a known GIMPLE pass and assert the expected label and any filter behavior.
  - Search scripts, parsers, tests, and documentation for the old label; if the output is a stable interface, provide an explicit compatibility or migration decision.
  - Keep the patch focused on the report mapping and avoid renaming unrelated tree concepts or the underlying enum.
- Counterexamples:
  - Retain TREE when the interface deliberately groups several concepts under a documented Tree category rather than stringifying the enum.
  - Do not silently rename an established machine-readable field when external consumers require compatibility; version or migrate the interface instead.
- Taste dimensions: `local_consistency`, `focused_patches`, `test_oracle_quality`
- Source intents: `hgcc-plugin:64139:bc0e0a89_4d4aa64b`

## `HG-EXP-87CE5E0111770BFD` - Keep policy-helper definitions readable and locally consistent

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `required for the evidenced formatting defect, but only as a presentation correction with semantic tokens held constant`.
- Judgment: When adding or modifying a boolean policy helper, follow the surrounding GNU C++ function-definition layout and split dense signature, body, or compound-return layouts when needed for legibility; do not alter the predicate as part of this presentation-only correction.
- Reviewer intent: Protect semantic reviewability by making a newly touched boolean helper conform to surrounding function-definition layout while holding its predicate constant.
- Desired quality: Policy-bearing helpers whose signatures, bodies, and compound predicates are immediately legible and consistent with nearby code.
- Rationale: Dense one-line policy definitions obscure operand grouping and make semantic diffs harder to audit. This is a narrow presentation judgment: the historical evidence does not prescribe one unique final layout, and the frozen current-source search found no exact upstream API counterpart.
- Scope: New or modified boolean policy-helper definitions in plugin IPA C++ implementation files, limited to presentation-only changes analogous to a compressed compound-return helper.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `propagate_return_p`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate every added or modified helper definition under the matched paths and compare function-name placement, brace placement, indentation, call spacing, and line length with adjacent definitions.
  - For each formatting change, compare the ordered operators, operands, calls, and return value before and after; reject the change if anything beyond whitespace or line breaks alters the predicate.
  - Inspect the resulting diff and reject unrelated reformatting outside the touched helper.
- Counterexamples:
  - A change to predicate operands, polarity, or return behavior is a semantic correction and is not justified by this formatting judgment.
  - A compact construct that is not a function definition, or a definition whose established local form already satisfies the applicable style, does not justify forced multiline churn.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:64107:33132ef4_18424aa4`
- Related cards: `HG-EXP-341D6B7103FEC1F3`, `HG-EXP-6FB9AD9A592ECC9B`, `HG-EXP-DAC3981C817F6698`

## `HG-EXP-89B7CA32077BDFBD` - Group independent guard stages consistently

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Offer as an optional formatting suggestion and do not treat it as a semantic blocker.`.
- Judgment: In a sequence of adjacent guard clauses, use the surrounding style to separate conceptually independent validation stages; do not insert blank lines between clauses that jointly express one requirement.
- Reviewer intent: Make staged validation code easy to scan by letting its visual grouping reflect distinct requirements and match nearby formatting.
- Desired quality: Consistent visual separation of independent validation stages.
- Rationale: Consistent spacing helps readers recognize stage boundaries without changing semantics. Current-source verification found no exact helper hit, so this is a local formatting judgment rather than a general GCC whitespace mandate.
- Scope: Guard-heavy loop-pattern validation helpers in plugin IPA code where local formatting already distinguishes independent stages.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-lu-data-layout.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `validate_inner_loop_pattern`
- Applies by change_kinds: `implementation`
- Checks:
  - Label each adjacent guard by the requirement it validates and determine whether neighboring guards belong to the same or different stage.
  - Compare spacing around equivalent validation-stage transitions in the same helper and nearby helpers.
  - Inspect the resulting diff to ensure the added separation exposes a stable conceptual boundary rather than producing sparse or inconsistent formatting.
- Counterexamples:
  - Two adjacent clauses jointly validate one pointer-bound condition, so separating them would fragment a single requirement.
  - The surrounding helper consistently groups a compact matrix of closely related checks without blank lines.
- Taste dimensions: `local_consistency`, `visual_grouping`
- Source intents: `hgcc:60135:ad4b3239_264e4859`
- Related cards: `HG-EXP-9E55C46616C6C775`, `HG-EXP-C1C21F83EFF13959`

## `HG-EXP-8AB16DFBBFACD949` - Indent Opening Braces as Controlled Compound Statements

- Lifecycle: `active`; kind: `taste`; generality: `gcc_domain`; enforcement: `explicit low-severity formatting nit`.
- Judgment: For a multi-line braced control statement in GCC C++ source, put the opening brace on the following line at the GNU indentation level for the controlled compound statement.
- Reviewer intent: Make the opening brace visually belong to the control statement whose body it begins.
- Desired quality: GNU-style brace indentation that communicates block ownership without changing behavior.
- Rationale: Correct brace indentation makes ownership and nesting immediately visible, reduces misreads during later edits, and avoids repeated style-only review. The frozen source search yielded no exact implementation hit and cannot establish current file conformance; verified coding-style guidance supplies the current convention.
- Scope: New or changed multi-line braced control bodies in GCC C++ sources; excludes function definitions, non-control braces, macros with required layout, and semantic edits.
- Applies by paths: `gcc/**/*.cc`, `gcc/varasm.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `if`
- Applies by change_kinds: `implementation`
- Checks:
  - For each changed multi-line control statement, identify the controlled compound statement and verify its opening brace is on the next line and indented one GNU level from the control statement.
  - Verify the body and closing brace align consistently with the opening brace and adjacent control blocks.
  - Compare non-whitespace tokens before and after the correction to ensure the brace edit is formatting-only.
- Counterexamples:
  - A function-definition opening brace follows the separate column-one convention and is not governed by this control-body judgment.
  - Initializer, namespace, lambda, and macro braces may follow different established layouts.
  - This GCC-specific style judgment does not establish a requirement for a project using another brace convention.
- Taste dimensions: `local_consistency`, `ownership_clarity`
- Source intents: `hgcc:63642:e921f0f9_1de19172`
- Related cards: `HG-EXP-0D26520A1E124F7E`, `HG-EXP-32A5CB23B0D1598E`, `HG-EXP-50A09A510A46873E`, `HG-EXP-83CFE74321FE81C3`, `HG-EXP-8E777C203A544A97`

## `HG-EXP-8AC2C24A3B6EAB60` - Reserve macro-style capitalization for macro roles

- Lifecycle: `active`; kind: `taste`; generality: `gcc_domain`; enforcement: `Explicit but non-blocking style correction, applied only after classifying the identifier's role and local convention.`.
- Judgment: In hand-written GCC-style C and C++ code, spell ordinary variables and parameters with lower-case words separated by underscores. Reserve upper-case-with-underscores for macros, documentation metavariables, or an explicitly documented local convention.
- Reviewer intent: Keep capitalization role-revealing by distinguishing ordinary runtime variables and parameters from macros and documentation placeholders.
- Desired quality: Locally consistent identifier names whose capitalization communicates whether a token is an ordinary runtime identifier or a macro-like construct.
- Rationale: Both source comments objected to uppercase spelling on ordinary runtime names, and one explicitly distinguished such parameters from macros and placeholders used in comments. The cited coding-style guidance independently assigns lower-case spelling to identifiers and upper-case spelling to macros. The current-source hits show an uppercase token as a comment metavariable, supporting that exception rather than demonstrating widespread misuse in declarations.
- Scope: Hand-written GCC-style C and C++ declarations of ordinary variables and formal parameters, excluding macros, documentation metavariables, generated code, and explicit local naming conventions.
- Applies by paths: `**/*.c`, `**/*.cc`, `**/*.h`
- Applies by languages: `c`, `c++`
- Applies by ir: `NONE`
- Applies by keywords: `lower_case_with_underscores`, `UPPER_CASE_WITH_UNDERSCORES`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - Classify each added or renamed identifier with macro-style capitalization as an ordinary variable or parameter, a macro, a documentation metavariable, generated text, or a documented local exception.
  - Compare ordinary variable and parameter spellings with the applicable coding guide and neighboring hand-written declarations.
  - For a rename, inspect the diff for corresponding declaration and reference updates and search the touched files for stale uses of the previous spelling.
- Counterexamples:
  - An uppercase macro should not be lowercased merely because it appears near ordinary variables.
  - An uppercase placeholder in a comment or documentation describes a metavariable rather than a runtime identifier.
  - Generated code or a language or subsystem with an explicit alternate convention is outside this judgment.
- Taste dimensions: `local_consistency`, `visual_role_signaling`
- Source intents: `hgcc-plugin:63281:42365b65_dd0a2210`, `hgcc-plugin:63281:cd444ee3_ca219879`
- Related cards: `HG-EXP-6FBB9625C50C7C80`, `HG-EXP-C5FF2B8FC5F83BF4`

## `HG-EXP-8B1F39E297BB3003` - Normalize Touched Multiline Prose Comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `required_style`.
- Judgment: For ordinary multiline prose comments in a file following the reviewed GCC form, use one block-comment opener, continuation lines without decorative leading asterisks, and a punctuated final sentence followed by two spaces before the closer.
- Reviewer intent: Apply one recognizable GCC-oriented layout to ordinary multiline prose comments touched by a patch.
- Desired quality: Uniform comment delimiters, continuation layout, punctuation, and closing spacing.
- Rationale: Consistent multiline layout makes prose easier to scan and prevents repeated formatting corrections during review. The current-source search found no exact match, and the available checklist establishes only a general obligation to follow GCC formatting; it does not independently prove every detailed delimiter rule, so this card remains narrow.
- Scope: Touched ordinary multiline prose comments in C++ plugin sources that already follow the reviewed GCC-oriented block-comment layout.
- Applies by paths: `plugin/hcc1/*.cc`, `plugin/hcc1/tree-reference-argument-promotion.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `/*`, `*/`
- Applies by change_kinds: `documentation`
- Checks:
  - Inspect every touched ordinary multiline prose comment and verify that it has a single opener rather than a decorated opener on every line.
  - Verify continuation lines do not gain decorative leading asterisks when the surrounding file uses undecorated continuations.
  - Verify the final prose sentence is punctuated and has two spaces before the closing delimiter.
  - Classify Doxygen, generated, tabular, and code-example comments separately before applying this layout.
- Counterexamples:
  - Doxygen documentation or generated comments governed by another parser or template should retain their required syntax.
  - A one-line comment or a block containing a deliberately formatted table or code example need not be reshaped as ordinary multiline prose.
- Taste dimensions: `comment_convention`, `format_consistency`, `review_stability`
- Source intents: `hgcc:59504:7a84d69f_56a48770`
- Related cards: `HG-EXP-33C3EF181DB8B628`, `HG-EXP-84251E0DB1EC70F7`, `HG-EXP-C147F52236791B9B`, `HG-EXP-D5AE70EC5783E4B5`

## `HG-EXP-8B268D3A5C174643` - Use recognizable names for new LTO section tags

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `minor_actionable`.
- Judgment: A newly introduced internal LTO section tag should be short, recognizable, and aligned with the pass's current name and neighboring tag conventions.
- Reviewer intent: Keep a newly introduced serialized section identifier concise and recognizable within the pass's naming conventions.
- Desired quality: Compact, internally consistent LTO metadata names that readers can associate with their owning pass.
- Rationale: A long tag built from superseded terminology spreads inconsistency and makes related references harder to recognize. Authoritative material confirms that IPA summaries cross multiple LTO stages, but the exact reviewed tag was not found in the frozen upstream snapshot.
- Scope: Naming a newly introduced internal section identifier for one IPA summary channel; established serialized identifiers are outside the ordinary cleanup boundary.
- Applies by paths: `gcc/lto-section-in.cc`, `gcc/lto-section*.cc`, `gcc/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `LTO`, `IPA`
- Applies by keywords: `ipa_branch_outline`
- Applies by change_kinds: `interface`, `implementation`, `rename`
- Checks:
  - List neighboring LTO section identifiers and compare abbreviation length, separators, and pass-name conventions with the proposed tag.
  - Search the tree for the proposed abbreviation and reject collisions or meanings that would be ambiguous to subsystem maintainers.
  - Verify that the tag uses the pass's current terminology rather than a superseded feature name.
  - After selecting a name, search for every old and new spelling so the naming edit does not leave mixed terminology.
- Counterexamples:
  - Do not rename an established serialized tag solely for brevity without first addressing compatibility and migration.
  - Do not choose a short abbreviation that collides with another pass or is unrecognizable in surrounding section tables.
- Taste dimensions: `local_consistency`, `concise_internal_names`
- Source intents: `hgcc:59464:f4cec634_4beaee6a`
- Related cards: `HG-EXP-0CC533E6B4790069`, `HG-EXP-50CD19C8933EEE6A`, `HG-EXP-5B357D3FDCAB6AA4`, `HG-EXP-9CA20101BE0746BA`, `HG-EXP-CC08F82E875A9FCA`

## `HG-EXP-8E777C203A544A97` - Make Indentation Reflect Parsed Nesting

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory, non-blocking formatting correction; do not present it as a runtime defect unless whitespace changes tokenization or preprocessing, and justify any semantic restructuring separately.`.
- Judgment: Indent changed statements, control constructs, braces, and bodies according to their actual syntactic nesting and neighboring code at the same depth, while preserving deliberate continuation and special-form alignment.
- Reviewer intent: Keep edited C++ control flow visually aligned with actual block ownership while avoiding unrelated formatting churn or semantic restructuring disguised as whitespace cleanup.
- Desired quality: Readable source whose indentation communicates the same nesting as the parser and whose formatting fixes remain behavior-neutral and focused.
- Rationale: Misleading indentation can visually invent or hide a block, obscure branch ownership, and make later edits easier to place at the wrong perceived scope even when execution is unchanged. Most current-source records contain no exact hit, and the exact vectorizer hit does not verify the historical correction, so this remains a focused style judgment rather than a claim of a current semantic defect.
- Scope: Changed hand-maintained C++ statements and conditional blocks in the reviewed plugin and vectorizer source classes where leading whitespace disagrees with parsed nesting or sibling depth.
- Applies by paths: `gcc/tree-vect-*.cc`, `gcc/tree-vect-slp.cc`, `gcc/tree-vect-stmts.cc`, `hcc1/*.cc`, `hcc1/ipa-struct-reorg.cc`, `hcc1/plugin-with-passes.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `for`, `gcond`, `has_two_operators_perm`, `if`, `rhs1`, `while`
- Applies by change_kinds: `implementation`
- Checks:
  - Follow enclosing braces and control statements to determine the actual owner and nesting depth of every changed statement or block, then compare its leading columns with sibling code at the same depth.
  - Distinguish ordinary block indentation from continuation alignment, macro continuations, labels, access specifiers, preprocessor directives, switch cases, and table-like initializers.
  - Display tabs and spaces visibly and run the repository's whitespace checks to detect trailing whitespace or tab damage.
  - Compare the corrected diff while ignoring whitespace and confirm that no token, condition, brace pairing, statement ownership, or control-flow structure changed.
  - If the statement was intentionally moved or is actually attached to the wrong branch, review the semantic move separately instead of treating it as an indentation-only correction.
  - Use the configured formatter when applicable, inspect the resulting diff, and keep unrelated legacy formatting outside the patch unless needed to make the touched block coherent.
  - Exclude generated source before requesting manual formatting changes.
- Counterexamples:
  - Wrapped expressions, conditions, calls, and macro continuations may use additional continuation indentation without representing another block.
  - Labels, access specifiers, preprocessor directives, switch cases, and deliberately aligned initializers may follow special indentation rules.
  - Generated source is outside the ordinary manual-formatting judgment.
  - A statement inside a genuinely nested branch must remain more deeply indented than statements in its enclosing block.
  - Whitespace-only correction cannot repair braces or control flow that place a statement in the wrong semantic scope.
  - A statement intentionally moved to a different nesting level should match its new structure rather than its former siblings.
  - Untouched nearby formatting debt is not sufficient reason to widen a focused patch.
- Taste dimensions: `focused_patches`, `local_consistency`, `minimal_edits`, `structural_readability`
- Source intents: `hgcc-plugin:62861:03120cdd_b4d38d54`, `hgcc-plugin:63228:66eb73d9_da3be91b`, `hgcc-plugin:63228:c9972b0b_a68b152f`, `hgcc:60290:bef81f06_9e65aaa5`, `hgcc:60548:3719a390_6b26b0b6`
- Related cards: `HG-EXP-0D26520A1E124F7E`, `HG-EXP-32A5CB23B0D1598E`, `HG-EXP-50A09A510A46873E`, `HG-EXP-5373C0B1FB34CB0C`, `HG-EXP-7061C996D6C6B9C4`, `HG-EXP-83CFE74321FE81C3`, `HG-EXP-8AB16DFBBFACD949`, `HG-EXP-97568C9E101B6716`, `HG-EXP-A5BFF1EDABCAC5D5`, `HG-EXP-E41ED1220C637714`, `HG-EXP-F5F98B32BC16BED5`, `HG-EXP-FA797E4F621B7FFD`, `HG-EXP-FE061D08A0848905`

## `HG-EXP-8EE492C2A3957DC9` - Match local bracing for simple dump guards

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Formatting nit; request the change only after confirming structural equivalence and the local convention.`.
- Judgment: For a touched target-backend dump guard whose body is exactly one ordinary call, prefer the local unbraced form when analogous guards use it; retain braces whenever they delimit compound control flow or protect scope, lifetime, or parsing.
- Reviewer intent: Keep repeated diagnostic control flow visually simple and locally consistent without removing structurally useful scope.
- Desired quality: Straightforward GCC-style formatting with minimal unnecessary nesting.
- Rationale: Unnecessary braces can obscure a repeated one-call pattern, but braces remain useful for compound bodies. Frozen current source contains unbraced simple calls and braced nested bodies, while general dump guidance also shows braced examples; the defensible judgment is patch-local consistency, not a universal prohibition.
- Scope: A patch-local family of target-backend \`dump_enabled_p\` guards whose bodies are single diagnostic calls.
- Applies by paths: `gcc/config/i386/i386-features.cc`, `gcc/config/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`, `TARGET`
- Applies by keywords: `dump_enabled_p`, `dump_printf`
- Applies by change_kinds: `implementation`
- Checks:
  - Count syntactic statements in each touched guard body; a call split across physical lines is still one statement.
  - Compare the guard with analogous dump guards in the touched code and current target-backend examples before selecting the bracing form.
  - Before removing braces, check for declarations, nested control flow, lifetime boundaries, macro hazards, and dangling-\`else\` ambiguity.
  - Review all equivalent guards introduced or edited by the patch so the chosen local form is consistent, then build the affected target compiler.
- Counterexamples:
  - A guarded body contains a loop, nested conditional, or more than one statement.
  - Braces delimit a declaration or an object's intended lifetime.
  - Removing braces would create dangling-\`else\` ambiguity or conflict with a consistently braced local block.
  - A project's applicable local convention explicitly requires braces for every conditional body.
- Taste dimensions: `diagnostic_precision`, `local_consistency`
- Source intents: `hgcc:60757:332ff19b_2a956cd2`
- Related cards: `HG-EXP-5C87AF70DF512565`, `HG-EXP-9A642D18B64C6F56`

## `HG-EXP-8F2D3BA376912D46` - Prefer // for one-line branch comments as a nonblocking taste

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Nonblocking style suggestion; the resolved disagreement does not establish a mandatory or project-wide delimiter rule.`.
- Judgment: For newly added one-line branch comments in plugin IPA C++ transformations, suggest \`//\` as the evidenced reviewer preference; do not convert that preference into a local-majority or project-wide rule.
- Reviewer intent: Encourage \`//\` syntax for newly added one-line branch comments in the narrow plugin IPA C++ patch shape.
- Desired quality: Consistent visual treatment of brief branch comments without treating a disputed delimiter choice as a correctness issue.
- Rationale: The review explicitly requested \`//\` for the added one-line comments, while the author retained block syntax and the thread was resolved after discussion. The evidence therefore supports a narrow, nonblocking syntax preference; it demonstrates neither a prevailing local delimiter nor a project-wide rule. The available authoritative checklist calls for GCC formatting generally but does not select a delimiter for one-line comments.
- Scope: Delimiter selection for new or rewritten one-line branch comments in plugin IPA C++ transformation code.
- Applies by paths: `plugin/hcc1/ipa-*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `MEM_REF`
- Applies by change_kinds: `documentation`
- Checks:
  - Identify added or rewritten comments attached to branch choices and determine whether each comment is confined to one source line.
  - For a qualifying one-line comment, check whether it uses \`//\`; if it uses block syntax, record the delimiter change only as a style suggestion.
  - Exclude function documentation, multiline explanations, licenses, generated comments, and comments outside the changed lines before applying the preference.
  - Do not claim a mandatory or broader convention unless the new review has separate, explicit evidence for one.
- Counterexamples:
  - A multiline explanation or function documentation block is not a one-line branch comment and need not use \`//\`.
  - An explicit applicable formatting rule in a new review should control instead of this historical preference.
  - An unchanged block comment is outside this patch shape, and valid block syntax alone does not justify a correctness finding or blocking objection.
- Taste dimensions: `comment_delimiter`, `style_proportionality`
- Source intents: `hgcc:59977:3edf892c_ae17c73f`
- Related cards: `HG-EXP-1429033FD8DBF861`, `HG-EXP-EE70F1F92250F792`

## `HG-EXP-924049770E1C8736` - Match local capitalization in touched sentence comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking local-style nit, applicable only when nearby complete-sentence comments make the convention clear.`.
- Judgment: A newly written or materially edited complete-sentence comment should follow the surrounding sentence-capitalization convention when that convention is clear; fixed-spelling identifiers, literals, commands, and code fragments must retain their exact case.
- Reviewer intent: Keep newly written or materially edited explanatory comments consistent with nearby sentence prose while preserving exact technical spellings and avoiding unrelated churn.
- Desired quality: Readable, consistently styled explanatory prose that preserves identifiers and literals exactly and limits cleanup to touched text.
- Rationale: Consistent sentence casing reduces reading friction and makes prose look complete, but mechanical capitalization can corrupt meaningful technical spellings. The evidence supports a local convention for touched prose, not a universal normalization policy.
- Scope: New or materially edited complete-sentence comments in hand-written C++ plugin code where adjacent comments of the same form establish a capitalization convention; generated text, non-sentence forms, fixed-spelling first tokens, and untouched comments are excluded.
- Applies by paths: `plugin/hcc1/*.cc`, `plugin/hcc1/ipa_ifcombine.cc`, `plugin/hcc1/tree-ssa-loop-matrix-exp.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `FIELD_DECL`, `Gimple`, `POEV`, `field_decl`, `gimple`, `poev`
- Applies by change_kinds: `documentation`
- Checks:
  - Classify each touched comment as a complete sentence, fragment, continuation, label, directive, or code quotation.
  - Classify the first lexical token of each complete sentence as ordinary prose, an identifier, a literal, a command, or another fixed-spelling technical term.
  - Compare initial capitalization and terminal punctuation with adjacent comments of the same grammatical class, and request capitalization only when they establish a clear local pattern.
  - Limit the adjustment to newly written or materially edited prose rather than normalizing unrelated untouched comments.
  - Inspect the resulting diff and rendered comment to confirm that only prose casing changed and every identifier, literal, and code fragment retained its exact spelling.
- Counterexamples:
  - A sentence starts with a lowercase identifier, command, literal, or deliberately case-sensitive project term whose spelling must not change.
  - A fragment, continuation, label, directive, or code example is not governed by complete-sentence capitalization.
  - Different casing in an unrelated untouched comment does not justify broad normalization in the same patch.
- Taste dimensions: `documentation_polish`, `local_consistency`, `technical_spelling_fidelity`
- Source intents: `hgcc:60493:f0784daf_0a99ead2`, `hgcc:61073:ad74919f_f38784a0`
- Related cards: `HG-EXP-025B292F5CA59BF3`, `HG-EXP-436E7AD34C4DA7D3`, `HG-EXP-84251E0DB1EC70F7`, `HG-EXP-C2232A635BDB8C02`

## `HG-EXP-92FBFEF45E4B2AF0` - Prefer direct element iteration when indices carry no meaning

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory code-style simplification communicated through a replacement form.`.
- Judgment: For adjacent container traversals whose iterator indices are unused, prefer direct element iteration when copying elements preserves the body's intended local reordering and does not alter container semantics.
- Reviewer intent: Remove iterator bookkeeping that conveys no algorithmic information while preserving pairwise dependence processing and local value semantics.
- Desired quality: Concise, idiomatic C++ traversal whose syntax exposes the elements actually used by the algorithm.
- Rationale: Unused iterator state obscures the pairwise operation and increases local bookkeeping. Current source confirms that the accessor and explicit iterate forms still exist, so the evidence does not support a repository-wide ban on indexed iteration; this remains a local readability preference.
- Scope: Nested data-reference traversals in loop-distribution code where the explicit element indices are unused and local element copies are semantically appropriate.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `RDG_DATAREFS`
- Applies by change_kinds: `implementation`
- Checks:
  - For each matched traversal, verify whether the iterator index is read in the body, after the loop, or by mutation logic.
  - Confirm that range iteration is supported and decide whether elements must be copied, referenced, or kept behind a stable iterator.
  - Apply the direct traversal locally, compile the changed unit, and run the dependence-processing test while confirming the same vertex pairs are visited.
- Counterexamples:
  - The index selects a parallel structure, records stable position, controls pair ordering, or is used after the loop.
  - The body mutates or erases container elements, requires reference identity, or depends on iterator stability unavailable to a range loop.
- Taste dimensions: `explicit_invariants`
- Source intents: `hgcc:62809:8b668d86_475df909`
- Related cards: `HG-EXP-14EAC891D3F41DCD`, `HG-EXP-2B4F680991B9D0E9`

## `HG-EXP-94C8D45B19C253FB` - Avoid braces that add no clarity to a lone conditional

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Required formatting cleanup in the historical review, subject to the stated safety and clarity boundaries.`.
- Judgment: Where surrounding GCC C++ code consistently omits braces for simple single-statement conditionals, an if body containing only an unconditional return should follow that style; retain braces when multiple statements, nesting, preprocessing, or another concrete hazard makes them useful.
- Reviewer intent: Keep simple conditionals visually lean while retaining braces wherever they protect clarity or correctness.
- Desired quality: Locally consistent control-flow formatting without unnecessary vertical structure or unsafe brace removal.
- Rationale: Braces around a lone return can add vertical noise without clarifying control flow, but brace removal is a style judgment rather than a semantic rule. Current exact-token hits do not establish a brace policy, and authoritative evidence only requires conformance with GCC formatting conventions, so local context must decide.
- Scope: Simple changed if statements in GCC or plugin C++ code whose entire body is one unconditional return and whose surrounding code establishes brace-free style.
- Applies by paths: `plugin/**/*.cc`, `gcc/**/*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `BIT_IOR_EXPR`
- Applies by change_kinds: `implementation`
- Checks:
  - For each changed if statement, count the top-level statements in its body and verify that any proposed brace removal applies to exactly one unconditional return.
  - Inspect adjacent conditionals in the same function or file to establish the local brace convention.
  - Check for an else arm, nested unbraced conditional, preprocessor directive, macro expansion, declaration, or likely edit hazard before removing braces.
  - Compile or run the affected formatting check after changing braces to catch structural mistakes.
- Counterexamples:
  - A conditional with multiple statements must retain braces.
  - Braces should remain around a lone statement when nested conditionals, preprocessor directives, macros, or an established local convention make the structure safer or clearer.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:60493:814dda50_a2fc5a2d`
- Related cards: `HG-EXP-6CFC6B0B324066CB`, `HG-EXP-9BDACA83FC4D728F`, `HG-EXP-D216F88C7A40E35C`

## `HG-EXP-9721ED1B5CBCE407` - Use precise terms in data-flow comments

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking editorial correction with no implied behavioral requirement.`.
- Judgment: Correct misspelled technical verbs in comments that describe how allocated memory flows to structure-pointer fields.
- Reviewer intent: Keep comments around transformation data flow immediately understandable and professionally maintained.
- Desired quality: Clear documentation that accurately names allocation and assignment operations.
- Rationale: Precise terminology lets readers follow nearby data-flow logic without reconstructing the intended word. The general review checklist supports coding standards but does not establish this exact wording, and the frozen upstream search found no exact hit, so the judgment remains narrowly editorial.
- Scope: Comments in C++ transformation code that describe allocation results being assigned to structure-pointer fields.
- Applies by paths: `hcc1/ipa-struct-reorg.cc`, `hcc1/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `allocte`, `allocate`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Run a spell checker over changed comment lines and manually validate allocation terminology.
  - Compare the corrected comment with the adjacent assignments and pointer flow to ensure it describes the code accurately.
  - Verify that a comment-only correction does not substitute for testing a suspected data-flow defect.
- Counterexamples:
  - Do not change a deliberately quoted identifier or diagnostic merely because its spelling is unusual.
  - A functional allocation or assignment error requires a code fix and tests, not only a corrected comment.
- Taste dimensions: `documentation_precision`, `local_consistency`
- Source intents: `hgcc-plugin:63210:51d6f038_f40763b2`
- Related cards: `HG-EXP-A21CA21A4AD89276`

## `HG-EXP-97568C9E101B6716` - Make touched indentation reflect lexical scope

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking style nit limited to the touched malformed block; do not expand it into unrelated reformatting or a correctness claim.`.
- Judgment: In a touched C++ block, indent conditionals, controlled statements, and assertions according to their actual brace nesting and same-level local style; correct misleading indentation without reformatting unrelated code.
- Reviewer intent: Ensure that indentation in a touched conditional block communicates the same nesting as the parsed control flow while confining correction to the malformed region.
- Desired quality: Readable C++ whose visual structure makes statement ownership apparent without semantic claims or unrelated formatting churn.
- Rationale: Misleading indentation can make reviewers and maintainers assign a statement to the wrong condition even when parsing is unaffected. It is a presentation defect unless tokens or lexical scope also change, and its correction should remain focused on touched code.
- Scope: Added or modified conditional, controlled-statement, and assertion blocks in plugin C++ implementation files where indentation conflicts with brace nesting or immediate same-level style; semantic changes, intentional continuation layout, and untouched formatting are excluded.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `gcc_assert`
- Applies by change_kinds: `implementation`
- Checks:
  - Match each added or modified conditional and controlled statement to its enclosing braces, then compare its leading indentation with immediate siblings at the same lexical depth.
  - Confirm that each touched assertion is indented at the level of its owning block rather than aligned with the controlling condition or an outer statement.
  - Render tabs and spaces visibly and distinguish statement indentation from intentional continuation alignment beneath an opening delimiter.
  - Compare the hunk while ignoring whitespace, or compare token sequences, to confirm that an indentation-only correction changes no C++ tokens or lexical scope.
  - Inspect the correction diff and verify that it fixes only the malformed touched block without reformatting unrelated legacy code.
- Counterexamples:
  - A continuation line aligned according to the surrounding expression-layout convention is not misindented merely because it differs from the statement column.
  - Untouched legacy indentation outside the changed block is not part of this narrowly scoped correction.
  - A whitespace-only indentation mismatch should not be described as a behavioral defect when tokens and lexical scope are unchanged.
- Taste dimensions: `focused_patches`, `local_consistency`
- Source intents: `hgcc:61074:49cda9f9_1064165f`, `hgcc:61074:fcb85cc0_d42a32c6`
- Related cards: `HG-EXP-069F58991F0D826B`, `HG-EXP-10D6A6278E848BC4`, `HG-EXP-4B32BDF1577B9405`, `HG-EXP-6D5DE9D5918EBF99`, `HG-EXP-78B1AC399B5B6222`, `HG-EXP-8E777C203A544A97`, `HG-EXP-CE1801A4ED754009`, `HG-EXP-D64A90B14C0701D8`, `HG-EXP-E138BB5975198A68`

## `HG-EXP-98BD2AD810559974` - Treat clustered style deviations as a bounded hunk cleanup

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Advisory bounded cleanup; do not allege changed behavior, and do not expand the request into unrelated source reformatting.`.
- Judgment: When a newly added target C++ block contains repeated deviations in call spacing, conditions, indentation, and brace placement, review and normalize the bounded added block as a unit.
- Reviewer intent: Keep a substantive target-code change reviewable by normalizing repeated mechanical deviations across the newly added block rather than fixing one conspicuous line in isolation.
- Desired quality: Uniform, readily comparable formatting around substantive cost-model changes without unrelated churn.
- Rationale: A cluster of mechanical deviations obscures the logic, makes a backport harder to compare, and suggests that an isolated correction will leave similar defects nearby. No exact current-source hit was found, so the extent of the historical cleanup is not confirmed.
- Scope: Newly added x86 target C++ blocks in a backport or focused cost-model change where multiple mechanical style deviations recur within the same hunk.
- Applies by paths: `gcc/config/i386/*.cc`, `gcc/config/i386/i386-features.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `if`, `else`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate function-like calls, control conditions, indentation transitions, and braces on every added line in the bounded block, then compare each construct with the nearest unchanged analogue.
  - After correcting an initial style finding, inspect the remainder of the same added block for repetitions of that deviation instead of stopping at the commented line.
  - Run \`git diff --check\` and then perform a syntax-aware visual review for spacing and brace conventions that the command cannot detect.
  - Inspect the final diff to ensure the cleanup remains within the added block and nearby expressions already touched by the patch.
- Counterexamples:
  - A single intentional alignment used for a table or long expression does not establish a cluster requiring wholesale reformatting.
  - Unchanged surrounding legacy code is not part of the bounded cleanup merely because it follows a different style.
- Taste dimensions: `local_consistency`, `bounded_cleanup`, `reviewability`
- Source intents: `hgcc:63944:04e530db_0631817a`
- Related cards: `HG-EXP-06BA5A7D8693FDE5`, `HG-EXP-0B151A60B85C1780`, `HG-EXP-7061C996D6C6B9C4`, `HG-EXP-C4029D6F7F0076D5`, `HG-EXP-F5F98B32BC16BED5`

## `HG-EXP-9A642D18B64C6F56` - Flatten guard-only diagnostic conditions when semantics match

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: Combine adjacent guard-only nested conditions around one optional diagnostic when the outer body contains only the inner condition, neither level has an else branch, and the same short-circuit evaluation order is preserved.
- Reviewer intent: Make the complete condition for an optional diagnostic visible without unnecessary nesting.
- Desired quality: Concise diagnostic control flow that preserves evaluation order and behavior.
- Rationale: Flattening this exact shape removes indentation and exposes the diagnostic gate as one predicate. It is unsupported when either level represents a distinct decision or performs work. The frozen upstream snapshot found no exact API hit, so the card records a local readability judgment rather than asserting a current GCC pattern.
- Scope: Adjacent guard-only conditions controlling one optional diagnostic in x86 implementation code.
- Applies by paths: `gcc/config/i386/*.cc`, `gcc/config/i386/i386-features.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`
- Applies by keywords: `dump_file`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect both conditions and confirm that the outer body contains only the inner conditional, with no else branch, declaration, cleanup, or intervening action.
  - Enumerate all four truth-value combinations and verify that the diagnostic executes exactly when both predicates are true.
  - Compare operand order and check both predicates for assignments, volatile reads, calls, or other side effects before forming a short-circuit conjunction.
  - Run the relevant target test with diagnostic dumping enabled and disabled and compare emitted missed-optimization diagnostics before and after the rewrite.
- Counterexamples:
  - Keep nesting when the outer level has an else branch, performs setup or cleanup, or intentionally represents a separate decision boundary.
  - Do not reorder or combine predicates when evaluation has side effects or the original short-circuit order is significant.
- Taste dimensions: `diagnostic_precision`, `local_consistency`, `control_flow_clarity`
- Source intents: `hgcc:62082:305b2bc3_1b8c0da8`
- Related cards: `HG-EXP-4B35CFDBF00955CB`, `HG-EXP-5C87AF70DF512565`, `HG-EXP-8EE492C2A3957DC9`, `HG-EXP-D216F88C7A40E35C`

## `HG-EXP-9A6D495874E5F9DD` - Keep standard legal prologues at the visible start of maintained headers

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `nonblocking nit`.
- Judgment: When a hand-maintained header uses the project's standard copyright and license template, keep the complete prologue before the include guard if that is the established neighboring-file layout.
- Reviewer intent: Preserve a uniform header layout in which the standard legal material remains immediately visible and is not displaced by an include guard.
- Desired quality: Consistent, easily audited header prologues that follow the local maintained template.
- Rationale: Uniform ordering makes legal text easy to locate and avoids gratuitous variation among related headers. Verification found no exact current-source API evidence, and the available coding-style material supports following local conventions without specifying legal-prologue order. This is therefore a limited local taste judgment, not a universal GCC header rule.
- Scope: Hand-maintained C++ headers in the same include subtree that share a standard copyright and license prologue.
- Applies by paths: `hcc1/include/aremap-utils.h`, `hcc1/include/**/*.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `Copyright`
- Applies by change_kinds: `documentation`, `interface`, `new_file`
- Checks:
  - Inspect the first nonblank sections of every added or modified hand-maintained header.
  - Compare their prologue and include-guard order with multiple neighboring maintained headers using the same legal template.
  - Verify that the complete copyright and license text remains contiguous when moving the guard.
  - Check all related headers touched by the same feature so the patch does not introduce mixed ordering.
- Counterexamples:
  - Generated headers should follow their generator and generated-file template rather than a hand-maintained layout rule.
  - A file without the standard legal prologue is outside this judgment.
  - A subsystem with an established maintained template that intentionally places the guard first should retain that local template until the convention is deliberately changed.
- Taste dimensions: `local_consistency`, `legal_prologue_visibility`, `template_fidelity`
- Source intents: `hgcc-plugin:63087:ab57a975_eabb6ca9`
- Related cards: `HG-EXP-0BB5776EC85853A6`, `HG-EXP-22C7C8E49AD6F718`, `HG-EXP-AA988084DB774752`

## `HG-EXP-9BA90D2FA8959412` - Remove Padding from Blank Source-Header Lines

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `non-blocking formatting nit`.
- Judgment: In a newly added or edited source header, visually blank separator lines should contain no padding; retain spaces only where a format intentionally gives them semantic or fixed-width value.
- Reviewer intent: Keep newly added source headers mechanically clean so invisible padding does not add review noise or fail whitespace checks.
- Desired quality: Clean source-header formatting without whitespace-only separator lines.
- Rationale: Invisible padding contributes no formatting value, obscures otherwise substantive diffs, and can fail whitespace checks. The frozen upstream API search is not informative for this formatting case; the cited checklist supports only the general no-trailing-whitespace convention.
- Scope: Blank separator lines in header blocks of new or edited definition fragments; excludes syntactically nonblank comment leaders and whitespace-sensitive fixed-width or generated data.
- Applies by paths: `include/plugin_passes.def`, `**/*.def`
- Applies by languages: `text`
- Applies by ir: `NONE`
- Applies by keywords: `git-diff-check`
- Applies by change_kinds: `new_file`
- Checks:
  - Run \`git diff --check\` on changed definition fragments and inspect each whitespace error in newly added header lines.
  - Render the changed header with whitespace visible and confirm that blank separators contain zero characters.
  - Distinguish a truly blank line from a syntactically nonblank comment leader, fixed-width record, or generated data line before removing spaces.
- Counterexamples:
  - A blank-looking comment line that contains the file format's required comment leader is not a whitespace-only line.
  - Fixed-width data or generated content may intentionally retain padding when its producer or consumer requires it.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:62861:985052be_7914f6a8`
- Related cards: `HG-EXP-056047615FE942E1`, `HG-EXP-24EDC3FAC0EC2586`, `HG-EXP-EB48C2DB76A42556`

## `HG-EXP-9BDACA83FC4D728F` - Omit single-arm braces only when structure stays clear

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking local-style suggestion; do not require brace removal without verified simplicity, safe association, and a clear surrounding convention.`.
- Judgment: Apply a local brace-omission convention to a one-statement \`if\` arm only after confirming the complete \`if\`/\`else\` remains unambiguous and consistent; retained braces are valid when they protect structure or match nearby code.
- Reviewer intent: Apply a local minimal-brace convention without making an \`if\`/\`else\` structure ambiguous or inconsistent.
- Desired quality: Simple control flow with no unnecessary structural noise and no loss of visual or syntactic safety.
- Rationale: Removing braces can expose a genuinely simple action, but it can also obscure nesting or create maintenance hazards. The available later revision retained the braces without explaining whether that was intentional. Frozen upstream \`types_compatible_p\` examples show varied control-flow shapes rather than a universal no-brace rule, so only immediate local evidence can support this taste.
- Scope: Brace choice for genuinely simple arms of \`if\`/\`else\` statements containing type-compatibility decisions in plugin IPA C++ code.
- Applies by paths: `plugin/hcc1/ipa-*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `types_compatible_p`
- Applies by change_kinds: `implementation`
- Checks:
  - Count the top-level statements in the candidate arm and inspect nested conditionals, declarations, comments, and macro expansions before classifying it as a simple one-statement body.
  - Verify the \`else\` binding remains unmistakable and compare both arms with equivalent conditionals in the enclosing function.
  - Check the immediate file for a consistent single-statement brace convention; if braces are removed, compile the source and run the focused plugin tests.
- Counterexamples:
  - Multi-statement bodies, nested \`if\` statements, declaration-lifetime scopes, and macro bodies require or benefit from braces.
  - A locally consistent braced \`if\`/\`else\` pair need not be made asymmetric merely because one arm currently contains one statement.
  - Where available revisions retain braces and no authoritative local rule is established, omission should not be treated as mandatory.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:59977:a9411113_e7cd79c5`
- Related cards: `HG-EXP-53CEF529E44E1D9F`, `HG-EXP-94C8D45B19C253FB`, `HG-EXP-9E55C46616C6C775`, `HG-EXP-FF248CE864EA5B3F`

## `HG-EXP-9CA20101BE0746BA` - Use one spelling for one temporary-array concept

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `required local naming consistency once semantic identity is established`.
- Judgment: Within one loop-distribution implementation, use a single spelling across changed fields and helpers that denote the same temporary-array concept, after confirming that they are semantically the same.
- Reviewer intent: Make fields and helpers that denote the same temporary-array concept recognizable as one local identifier family.
- Desired quality: Coherent local naming that communicates conceptual identity without erasing genuine distinctions.
- Rationale: The reviewer identified competing full and abbreviated spellings for one concept and requested consistent terminology. Such variation makes related identifiers harder to find and can imply an unintended distinction. The current-source excerpt confirms only the containing class, so a new diff must itself demonstrate the competing spellings and shared meaning.
- Scope: Identifier naming for the temporary-array family within one loop-distribution implementation; this naming lesson makes no claim about where the state should live or how long it lives.
- Applies by paths: `gcc/tree-loop-distribution*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `loop_distribution`, `tmp_array_vars`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Search the changed loop-distribution implementation for the full and abbreviated forms used in temporary-array identifiers, and list the declarations and uses each names.
  - Trace those identifiers through their uses to confirm that they denote the same concept before requesting a rename.
  - Choose one spelling for that local family and inspect the diff to ensure its affected declarations and references change together.
  - Where a different spelling remains, verify that it marks a distinct concept rather than accidental variation.
- Counterexamples:
  - Identifiers for different temporary collections or transformation roles need not share a spelling merely because both describe temporary data.
  - If the changed implementation shows only one spelling for the concept, this lesson does not establish a naming defect.
- Taste dimensions: `local_consistency`, `identifier_clarity`
- Source intents: `hgcc:62809:4ad156b6_bfa8c7d6`
- Related cards: `HG-EXP-0A3D5D943267B2B8`, `HG-EXP-50CD19C8933EEE6A`, `HG-EXP-8B268D3A5C174643`, `HG-EXP-B5EA340E462116F9`

## `HG-EXP-9E2BCD3F8B2C1C50` - Normalize equivalent peer headings locally

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory style cleanup; do not block when the wording encodes a real distinction.`.
- Judgment: Within one target scheduling model, equivalent peer section headings should use one concise taxonomy; remove a repeated qualifier only when it adds no distinction.
- Reviewer intent: Protect the scanability and searchability of a large scheduling model by giving equivalent peer sections one local naming taxonomy.
- Desired quality: Concise, semantically consistent section headings without changes to meaningful explanatory prose.
- Rationale: Vocabulary-only variation among peer headings makes a long model harder to scan and encourages further drift. Current-source verification found no exact convention, while authoritative guidance supports local consistency rather than a universal heading vocabulary.
- Scope: Peer comment headings identifying instruction classes within one target scheduling model; explanatory prose and semantically distinct headings are outside the judgment.
- Applies by paths: `gcc/config/**/*.md`, `gcc/config/i386/chengdu.md`
- Applies by languages: `text`
- Applies by ir: `TARGET`
- Applies by keywords: `instruction`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Collect every changed and neighboring section-heading comment at the same structural level and compare their normalized label text.
  - Group headings that denote the same instruction class and flag differences that carry no semantic distinction.
  - Choose the dominant or clearest local form and verify that all equivalent headings in the touched model use it.
  - Re-scan explanatory comments separately and confirm that meaningful uses of the removed qualifier were not changed.
- Counterexamples:
  - Explanatory prose in which the word identifies the subject of a sentence is not a peer heading and should remain intact.
  - Two headings that distinguish different scheduling classes should not be normalized merely because their wording is similar.
- Taste dimensions: `local_consistency`, `scanability`
- Source intents: `hgcc:60130:60952cd7_49758c6d`
- Related cards: `HG-EXP-41D32F2B84071E60`

## `HG-EXP-9E55C46616C6C775` - Use blank lines only for real phase boundaries

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Explicit non-blocking formatting nit; require removal only when the blank line lacks a defensible semantic boundary.`.
- Judgment: Within a same-level sequence of tightly related guarded transformations, a blank line should denote a real semantic phase; remove isolated whitespace that falsely splits peer operations.
- Reviewer intent: Keep tightly related transformations visually grouped so whitespace does not invent a semantic boundary.
- Desired quality: Compact local formatting whose visual groups correspond to actual phases or independently understandable operations.
- Rationale: Readers interpret blank lines as boundaries. Separating peer operations in one per-element sequence can overstate independence and interrupt scanning. The frozen current-source search found no exact match and no later revision demonstrates the formatting change, while authoritative evidence supplies only general coding-convention guidance.
- Scope: Isolated blank lines between adjacent guarded operations in per-element plugin IPA transformation loops.
- Applies by paths: `plugin/hcc1/ipa-*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`, `LOOP`
- Applies by keywords: `for`, `if`
- Applies by change_kinds: `implementation`
- Checks:
  - Classify the statements on both sides of an added blank line by indentation level, loop iteration, transformed object, and operation phase.
  - Verify that the whitespace separates declarations, setup, mutation, cleanup, or another independently nameable phase; otherwise compare with adjacent peer operations and remove the false boundary.
  - Inspect repeated per-element transformations nearby and confirm equivalent peers use consistent grouping.
- Counterexamples:
  - Whitespace appropriately separates declarations from executable work or setup from mutation and cleanup.
  - Two same-level blocks may still deserve separation when they are independently understandable phases with different invariants.
  - Generated code or formatting required by another syntactic construct is outside this local grouping taste.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:59977:42a01512_0554f8b0`
- Related cards: `HG-EXP-0B151A60B85C1780`, `HG-EXP-53CEF529E44E1D9F`, `HG-EXP-89B7CA32077BDFBD`, `HG-EXP-9BDACA83FC4D728F`, `HG-EXP-C4029D6F7F0076D5`, `HG-EXP-D216F88C7A40E35C`, `HG-EXP-E138BB5975198A68`, `HG-EXP-FF248CE864EA5B3F`

## `HG-EXP-9EBB7CD1A92ED957` - Apply local sentence-style capitalization to subject prose

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory nit unless an explicit repository convention makes the capitalization required.`.
- Judgment: When local commit style treats the summary as sentence-style prose, its first prose word should follow that capitalization style, excluding identifiers and tokens whose case is meaningful.
- Reviewer intent: Keep the prose portion of commit subjects visually consistent without altering technical tokens.
- Desired quality: Polished and uniform commit-history presentation.
- Rationale: Consistent capitalization improves scanability, but mechanically capitalizing technical tokens can change meaning or produce incorrect spelling.
- Scope: The first prose word of tagged or similarly formatted commit subjects under an established sentence-style convention. The frozen source has no exact hit, and the cited patch-format page supplies a subject structure but does not explicitly mandate capitalization.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `unify`
- Applies by change_kinds: `commit_message`
- Checks:
  - Identify the first prose token after any component tag or prefix.
  - Compare its capitalization with the repository's submission template and neighboring accepted subjects.
  - Classify the token as prose, an identifier, an option, a quoted literal, or another case-sensitive technical term before changing it.
  - Verify that the proposed capitalization changes presentation only and not technical meaning.
- Counterexamples:
  - Do not capitalize a lowercase identifier, command-line option, architecture name, or quoted literal whose spelling is case-sensitive.
  - Do not enforce sentence-style capitalization when the repository consistently uses another subject style.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:59319:1d251aaf_4d760096`
- Related cards: `HG-EXP-79E288B6F3F7C47B`, `HG-EXP-83FD048C59670C07`

## `HG-EXP-A21CA21A4AD89276` - Capitalize sentence-like source comments consistently

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Explicitly advisory, low-priority local style guidance.`.
- Judgment: When a newly edited source comment is an ordinary prose sentence, capitalize its opening word consistently with adjacent comments; do not rewrite identifiers, quoted code, or symbol-led text.
- Reviewer intent: Check newly edited sentence-like comments for opening capitalization that differs from adjacent prose, changing only the prose when no identifier or quoted token is involved.
- Desired quality: Polished source comments that follow the local prose convention without altering code or technical spelling.
- Rationale: Uniform capitalization makes adjacent comments easier to scan and avoids localized style noise. The available checklist supports following project coding conventions but does not establish a universal capitalization mandate, and the no-exact-API record cannot verify the historical correction.
- Scope: New or edited sentence-like prose comments in IPA C++ implementation files, particularly comments adjacent to declarations; not identifiers, code quotations, or symbol-led fragments.
- Applies by paths: `**/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `map`
- Applies by change_kinds: `implementation`
- Checks:
  - For each added or edited comment, remove comment delimiters and markup and identify whether the first token begins an ordinary prose sentence.
  - Compare the opening capitalization with adjacent sentence-like comments in the same file and flag only a clear local inconsistency.
  - Verify that the proposed edit changes letter case only and does not alter an identifier, quoted code, command, or mathematical symbol.
- Counterexamples:
  - A comment intentionally beginning with a lowercase identifier, quoted token, command, or symbol should preserve that spelling.
  - A fragment or label that is not treated as a sentence by surrounding comments does not need sentence capitalization.
- Taste dimensions: `local_consistency`, `comment_polish`
- Source intents: `hgcc-plugin:63210:d41959e0_fc4d8e14`
- Related cards: `HG-EXP-4E3DDBB289C60F3B`, `HG-EXP-9721ED1B5CBCE407`

## `HG-EXP-A227C871C50B5B6F` - Name arithmetic temporaries by mathematical role and units

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking clarity suggestion; request a rename when the existing name contradicts the value's definition and uses, but do not block a correct formula on terminology alone.`.
- Judgment: A value formed by multiplying an induction value by an element or data-reference stride and then adding it to a base is an offset or displacement, not a step; reserve step and stride names for per-iteration increments.
- Reviewer intent: Make pointer-arithmetic formulas auditable by distinguishing an accumulated displacement from an induction increment or data-reference stride.
- Desired quality: Names that reveal the mathematical role and units of intermediate address values.
- Rationale: Conflating displacement with increment hides the address formula's units and makes later reuse or modification error-prone. Current-source evidence confirms that iv_step is used for actual induction steps elsewhere, but does not independently reproduce the disputed offset expression.
- Scope: Intermediate values in loop-pass pointer arithmetic where an induction value is scaled by a stride and used as an address displacement. It does not apply to actual induction increments or data-reference strides.
- Applies by paths: `hcc1/tree-loop-type-promotion.cc`, `hcc1/*loop*.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `iv_step`, `iv_offset`
- Applies by change_kinds: `implementation`
- Checks:
  - Rewrite the definition as a dimensional relation and identify whether the value is an induction increment, a stride, or an accumulated offset.
  - Trace every use: a value added to a base address is evidence of an offset role, while a value supplied as an induction increment is evidence of a step role.
  - Compare terminology with nearby loop and data-reference code, then update all uses and explanatory comments consistently.
  - For a naming-only change, compare compiler output or pass dumps to confirm that no executable expression changed.
- Counterexamples:
  - A variable that directly holds iv-\>step or is supplied as the increment to create_iv is correctly named as a step.
  - A data-reference stride remains a stride even when another expression later multiplies it to form an offset.
- Taste dimensions: `semantic_naming`, `reuse_existing_abstractions`
- Source intents: `hgcc-plugin:63331:0d733b5e_538a480c`
- Related cards: `HG-EXP-B6244CC0DA9FB380`

## `HG-EXP-A46BCB065018AA5E` - Format newly touched constructor initializers consistently

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking formatting nit limited to the added or modified initializer.`.
- Judgment: Format each added or modified C++ constructor initializer consistently with conforming nearby entries. An inherited or backported spacing defect is not a reason to repeat it, but this lesson does not require editing untouched neighboring initializers.
- Reviewer intent: Correct initializer spacing in newly touched code instead of repeating an inherited formatting defect.
- Desired quality: New constructor initializer entries follow the surrounding conforming style without expanding a formatting nit into unrelated cleanup.
- Rationale: Repeating a known spacing defect in a new initializer extends the inconsistency into newly maintained code. The evidence supports a formatting correction on the touched initializer and an acknowledgment, but it neither shows the corrected revision nor establishes a request to repair the adjacent preexisting initializer.
- Scope: Added or modified constructor initializer entries in C++ vectorizer headers, specifically spacing between a member name and its parenthesized initializer; untouched legacy entries are outside the lesson.
- Applies by paths: `gcc/tree-vect*.h`, `gcc/tree-vectorizer.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `VOIDmode`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify each added or modified constructor initializer in the hunk and compare its spacing with nearby conforming initializers.
  - Request correction when a touched initializer copies the inherited missing-space form instead of the conforming local form.
  - Verify that the formatting-only change does not alter initializer order, the initialized member, or the argument expression.
  - Keep the request on the touched initializer unless cleanup of preexisting entries is independently included in the patch scope.
- Counterexamples:
  - An untouched neighboring initializer with the same legacy spacing defect is not automatically part of this review request.
  - A separately scoped formatting-cleanup patch may edit preexisting initializers; its scope must be reviewed independently rather than inferred from this lesson.
- Taste dimensions: `local_consistency`, `focused_patches`
- Source intents: `hgcc:62337:dd90d27f_7d420b84`
- Related cards: `HG-EXP-5B357D3FDCAB6AA4`, `HG-EXP-7061C996D6C6B9C4`, `HG-EXP-CE1801A4ED754009`

## `HG-EXP-A4BE293A798BF648` - Keep simple control-flow bodies locally compact

- Lifecycle: `active`; kind: `taste`; generality: `subsystem`; enforcement: `non_blocking_style_nit`.
- Judgment: In the matched plugin C++ sources, when a changed conditional or loop body contains one simple action and nearby comparable bodies use the unbraced form, treat unnecessary braces as a non-blocking consistency nit.
- Reviewer intent: Keep simple control-flow bodies consistent with the compact form used nearby, without removing braces that carry structural meaning.
- Desired quality: Locally consistent, readily scannable C++ control flow with no unnecessary block structure.
- Rationale: The repeated review comments treat a brace-only block around a sole call, assignment, return, insertion, or continue as avoidable visual structure. Matching the nearby compact form makes the controlled action easier to scan, while retaining braces where they convey real structure avoids turning a local preference into a universal rule.
- Scope: Applies to matched hand-written plugin C++ sources when a changed control body has one simple action and nearby comparable bodies establish the unbraced form. It does not establish a project-wide brace rule or apply when a block conveys grouping, scope, or control-flow association.
- Applies by paths: `hcc1/*.cc`, `plugin/hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `if`, `else`, `for`
- Applies by change_kinds: `implementation`, `new_file`
- Checks:
  - Inspect each added or modified conditional or loop body in the matched paths and determine whether it contains one simple action or a compound sequence.
  - For a single-action body, compare nearby conditional and loop bodies; raise the nit only when comparable bodies use the unbraced form.
  - Before suggesting removal, verify that the braces are not needed to group multiple statements, delimit intentional block scope, or preserve the association of nested control flow.
  - Inspect the proposed formatting diff to confirm that the controlled statement remains attached to the same condition or loop and that no behavior-bearing text changes.
- Counterexamples:
  - A body contains multiple statements, so braces identify the compound body.
  - The apparent single action is nested control flow whose association would become ambiguous or change without braces.
  - Nearby comparable bodies are consistently braced, so local consistency does not support removing one pair.
  - A block provides intentional lexical scope beyond merely enclosing one simple action.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:63210:a07b8729_035dfe02`, `hgcc-plugin:63219:4163e560_ad1ffd7a`, `hgcc-plugin:63219:4c3a7771_5b10e332`, `hgcc-plugin:63219:c0e9ed82_7e6c0803`, `hgcc-plugin:63219:f3bf4d66_3d561186`, `hgcc:59977:95f7cf85_3407f5a7`, `hgcc:60121:51245637_b79ec317`, `hgcc:60467:44084ab0_dadc0b2c`, `hgcc:60493:fece3457_cde83145`, `hgcc:60584:a6f9e357_37b79553`, `hgcc:60584:e0cddeaa_125010da`, `hgcc:61073:1f560beb_87542381`
- Related cards: `HG-EXP-D216F88C7A40E35C`, `HG-EXP-FF248CE864EA5B3F`

## `HG-EXP-A5BFF1EDABCAC5D5` - Match touched block-comment spacing to nearby code

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Direct style correction for the matched touched-comment shape; do not require unrelated cleanup.`.
- Judgment: When a patch adds or edits an ordinary block comment beside IPA control flow, match its delimiter spacing and indentation to adjacent explanatory comments while preserving its text.
- Reviewer intent: Correct the interior spacing of a newly touched explanatory block comment while preserving its wording and keeping the edit local.
- Desired quality: New or edited explanatory comments that follow nearby formatting without changing meaning or expanding patch scope.
- Rationale: The evidence supports a direct local spacing correction. It does not establish a broader boolean-policy rule, a later implementation outcome, or a reason to reformat untouched comments.
- Scope: New or edited ordinary block comments beside IPA control flow in plugin C++ implementation files; excludes untouched comments and delimiter-sensitive formats.
- Applies by paths: `hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `STRUCT_SPLIT`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect every added or modified ordinary block comment in the matched control-flow block.
  - Compare spacing immediately inside the comment delimiters and the comment's indentation with adjacent explanatory comments.
  - Verify that a spacing-only correction leaves the comment's words and described condition unchanged.
  - Keep the requested edit within the touched block rather than reformatting unrelated comments.
- Counterexamples:
  - A touched comment already matches the surrounding delimiter spacing and indentation, so no formatting correction is needed.
  - An untouched comment elsewhere in the file is not grounds for expanding a focused patch into general cleanup.
  - A delimiter-sensitive or machine-consumed comment should not be reformatted solely to resemble ordinary explanatory prose.
- Taste dimensions: `local_consistency`, `focused_diff`
- Source intents: `hgcc-plugin:64107:5bb02a64_bb859b76`
- Related cards: `HG-EXP-7061C996D6C6B9C4`, `HG-EXP-84251E0DB1EC70F7`, `HG-EXP-8E777C203A544A97`, `HG-EXP-C147F52236791B9B`

## `HG-EXP-A5DE6AC10184E71F` - Separate implementation naming from mathematical notation

- Lifecycle: `active`; kind: `taste`; generality: `gcc_domain`; enforcement: `Style correction for implementation identifiers, with explicit exceptions for mathematical notation and established naming conventions.`.
- Judgment: When a local implementation variable duplicates an uppercase mathematical symbol used in nearby prose or formulas, use GCC's lowercase identifier style in code while retaining the conventional uppercase symbol in the explanation.
- Reviewer intent: Use GCC-style lowercase implementation identifiers while preserving conventional uppercase mathematical notation in nearby explanatory material.
- Desired quality: Implementation names that follow GCC conventions without weakening the clarity of the mathematical derivation they implement.
- Rationale: The source exchange directly distinguishes an implementation identifier from the mathematical set symbol, and the supplied coding-style evidence supports lowercase identifiers except where another convention applies. The supplied revision does not verify that the requested rename was completed.
- Scope: GCC C and C++ local variables named after uppercase mathematical symbols in adjacent derivations or explanatory comments; excludes notation in prose and conventionally uppercase program constructs.
- Applies by paths: `gcc/**/*.c`, `gcc/**/*.cc`
- Applies by languages: `c`, `c++`
- Applies by ir: `NONE`
- Applies by keywords: `U`
- Applies by change_kinds: `rename`, `implementation`
- Checks:
  - Classify each affected uppercase token as a local implementation identifier, mathematical notation, or a program construct governed by another naming convention.
  - Compare local identifiers with GCC naming guidance and the surrounding subsystem before requesting a rename.
  - When the diff renames a local variable, inspect all references in its changed scope for consistent use of the new name.
  - Verify separately that nearby formulas and explanatory comments retain the intended mathematical capitalization.
- Counterexamples:
  - An uppercase token is a macro or another construct governed by an established uppercase convention.
  - An uppercase symbol appears only in a mathematical formula or explanatory comment and is not an implementation identifier.
  - A documented language or subsystem convention justifies the implementation identifier's capitalization.
- Taste dimensions: `local_consistency`, `notation_clarity`
- Source intents: `hgcc:62082:e7e57ab9_93c2dcae`
- Related cards: `HG-EXP-0C28B3741F0B406F`

## `HG-EXP-A613894AD2F58E10` - Correct unambiguous prose typos without renaming code

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `nit`.
- Judgment: Correct an unambiguous misspelling in a prose comment when the intended technical term is clear, but do not extend the edit to identifiers or established terminology without separate evidence.
- Reviewer intent: Correct clear spelling errors in source prose while preserving identifiers and established technical terminology.
- Desired quality: Accurate, polished, and searchable terminology in source comments.
- Rationale: A clear prose typo distracts readers and impairs searches for the corresponding technical concept. The historical snapshot did not demonstrate the correction, and frozen upstream verification found no exact project API hit; the general coding checklist supports source quality but does not prove the specific spelling issue remains current.
- Scope: Unambiguous spelling errors in prose comments within plugin C++ headers.
- Applies by paths: `hcc1/include/*.h`, `hcc1/include/ipa-struct-reorg.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `fild`
- Applies by change_kinds: `implementation`, `documentation`
- Checks:
  - Run a spelling check over added or modified prose-comment tokens, then compare each suspect word with nearby declarations and established project terminology.
  - Search for both spellings to determine whether the token is also an identifier, API name, proper noun, or deliberate domain term.
  - Inspect the final diff to verify that only prose was corrected and the comment's technical meaning did not change.
- Counterexamples:
  - The spelling is part of an identifier, API, proper name, quoted input, or established technical term.
  - The intended replacement is ambiguous or would alter the comment's technical claim.
- Taste dimensions: `terminology_precision`
- Source intents: `hgcc-plugin:63210:f77ac37d_7bc934e7`
- Related cards: `HG-EXP-4E3DDBB289C60F3B`

## `HG-EXP-A7E20F132A96307F` - Verify multiline macro layout against nearby convention

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Non-blocking nit; the reviewer must identify the exact mismatch.`.
- Judgment: When a multiline macro is added or edited, compare its continuation indentation and closing region with nearby macros, and request a formatting-only correction only when a concrete mismatch can be identified.
- Reviewer intent: Make macro boundaries and continuation structure easy to inspect without turning a formatting request into a semantic change.
- Desired quality: Consistent, reviewable continuation and closing layout with an unchanged replacement-token sequence.
- Rationale: Consistent physical layout reduces visual ambiguity in macro definitions, but the historical remark did not identify the precise defect or show the resulting edit. Frozen upstream verification also found no exact API hit, so the evidence supports a focused comparison question rather than a prescribed universal layout.
- Scope: New or modified multiline preprocessor definitions in the plugin's public headers, limited to continuation and closing-region presentation.
- Applies by paths: `hcc1/include/*.h`, `hcc1/include/ipa-struct-reorg.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `CONCAT_THREE_STRINGS`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Inspect every physical line of the changed macro and verify that each nonfinal replacement line retains its continuation marker.
  - Compare indentation, delimiter placement, and the closing region with at least one adjacent multiline macro in the same header, identifying the exact mismatch in the review finding.
  - Run a whitespace-error check on the changed header.
  - Preprocess a minimal includer before and after any formatting-only revision and diff the relevant expansion to confirm that the replacement-token sequence is unchanged.
- Counterexamples:
  - If no nearby convention or concrete formatting defect can be identified, prescribing a particular layout from the historical remark alone is unsupported.
  - Moving a continuation marker or delimiter in a way that changes the replacement tokens is a semantic macro edit, not a formatting-only correction.
- Taste dimensions: `local_consistency`, `focused_patches`
- Source intents: `hgcc-plugin:63210:1b4295b1_0107b9e2`

## `HG-EXP-A8259E45B97DCF57` - Preserve target-comment sentence spacing

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-priority advisory style correction with no runtime implication.`.
- Judgment: When nearby target implementation and hook comments use two spaces after sentence-ending periods, preserve that spacing in newly added prose, including before a closing comment delimiter.
- Reviewer intent: Keep sentence boundaries in related target comments consistent and avoid repeated spacing-only review corrections.
- Desired quality: Locally convention-conformant prose spacing across a target implementation, companion function, and hook documentation.
- Rationale: The preference affects readability and consistency rather than behavior. Frozen verification found no exact API hit and the authoritative evidence states only a generic formatting obligation, so this card records a narrow local taste rather than proving a universal rule.
- Scope: Sentence boundaries in target-related prose comments touched by one coordinated hook change; excludes non-prose punctuation and contrary local formats.
- Applies by paths: `gcc/config/i386/i386.cc`, `gcc/config/*/*.cc`, `gcc/targhooks.cc`, `gcc/target.def`
- Applies by languages: `c++`, `text`
- Applies by ir: `TARGET`
- Applies by keywords: `preferred_truth_type`
- Applies by change_kinds: `documentation`, `implementation`, `interface`
- Checks:
  - Review only added or materially changed prose and identify periods that end complete sentences.
  - Count spacing between each sentence-ending period and the next sentence or closing delimiter, comparing it with neighboring comments.
  - Exclude decimal points, abbreviations, identifiers, URLs, and code fragments from the sentence-boundary check.
  - Apply the same spacing decision across all related comments touched by the change.
- Counterexamples:
  - A period inside a decimal, abbreviation, identifier, URL, or code sample is not a sentence boundary.
  - A file or documentation format with a contrary established spacing convention should not be mechanically rewritten under this narrow lesson.
- Taste dimensions: `local_consistency`, `source_style`, `complete_migrations`
- Source intents: `hgcc:60596:093ad4b0_6b737656`
- Related cards: `HG-EXP-41D32F2B84071E60`, `HG-EXP-B125229C2B0DD915`, `HG-EXP-C0226FD6028325D0`, `HG-EXP-E526A9E4D48E956D`

## `HG-EXP-AA988084DB774752` - Do not infer an unseen legal-header correction

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Conditional consistency request with historically unstated severity; do not prescribe replacement text until its basis is identified.`.
- Judgment: A repeated legal-header request with an unavailable antecedent is a prompt to locate the actual mismatch, not authority to invent a year or formatting rule; request only the correction demonstrated by a current template, sibling change, or visible antecedent.
- Reviewer intent: Protect legal-header accuracy and consistency without turning an incomplete repeated request into an invented format or year rule.
- Desired quality: Observable and consistently applied legal-metadata corrections whose exact basis is available to the reviewer.
- Rationale: Inconsistent legal metadata creates release and compliance maintenance, but an absent antecedent leaves the defective field and intended replacement unknown. The frozen upstream search found no exact signal, and the available broad coding guidance does not establish copyright syntax, so no project-wide format can be inferred from this record.
- Scope: Parallel copyright-line edits on newly added plugin implementation files when a repeated request refers to an unavailable earlier correction; excludes other header fields and cases governed by a visible policy.
- Applies by paths: `plugin/hcc1/lsm-utils.cc`, `plugin/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `Copyright`
- Applies by change_kinds: `new_file`
- Checks:
  - Enumerate newly added peer source files and compare their complete copyright lines, recording the exact observable differences.
  - Locate the referenced antecedent, current project template, or an authoritative sibling example before identifying a particular field as defective or proposing replacement text.
  - Check file provenance independently so that consistency does not erase a legitimate earlier year or different ownership statement.
  - Inspect the final patch to verify that the evidenced correction was applied consistently and that unrelated header fields were not changed by analogy.
- Counterexamples:
  - Two headers legitimately differ because one file derives from earlier copyrightable work with documented provenance; forcing identical years would reduce accuracy.
  - Neither an antecedent nor a current convention identifies the intended correction; prescribing a specific range, punctuation, or field remains unsupported.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:59381:3869eb8d_a7aff1a0`
- Related cards: `HG-EXP-0BB5776EC85853A6`, `HG-EXP-9A6D495874E5F9DD`

## `HG-EXP-B0A04718F2231C37` - Match the surrounding comment form in small core-source additions

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Formatting nit based on clear file-local consistency; do not generalize it into a repository-wide prohibition.`.
- Judgment: For a small explanatory comment in hand-maintained core source, use the comment form dominant in the immediately surrounding code unless semantics or tooling require another form.
- Reviewer intent: Keep a small explanatory addition visually consistent with the comments that frame the surrounding code.
- Desired quality: File-local comment consistency without imposing one comment syntax on unrelated files.
- Rationale: An isolated change in comment syntax makes otherwise simple code stand out without adding meaning. This is a file-local taste judgment: the available coding-style evidence supports following surrounding code but does not establish a universal ban on C++ line comments.
- Scope: Small explanatory comments accompanying additions to a hand-maintained core GCC C++ implementation file; the current-source no-hit evidence does not confirm the historical comment form or cleanup.
- Applies by paths: `gcc/*.cc`, `gcc/dumpfile.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `setvbuf`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect comments immediately before and after the addition and identify the form used for comparable explanatory comments.
  - Convert the new comment only when the surrounding convention is clear, preserving its wording and attachment to the code it explains.
  - Run the applicable style check and inspect the diff for accidental reflow or unrelated comment churn.
- Counterexamples:
  - The surrounding region consistently uses line comments for the same purpose.
  - A documentation tool, directive, annotation, or generated section requires a particular comment syntax.
- Taste dimensions: `native_style`, `local_consistency`
- Source intents: `hgcc:61074:21b7290f_aafa6adb`
- Related cards: `HG-EXP-6A4ECFA414BBB52A`

## `HG-EXP-B3960030D7A8BBF8` - Confirm Current Indentation Before Applying Legacy Tab Rules

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Do not apply automatic space-to-tab substitution; require reviewer resolution of the evidence conflict while still removing trailing whitespace.`.
- Judgment: When edited GCC source disagrees with nearby indentation, follow verified current project guidance and the surrounding syntactic structure; do not introduce tabs solely to reproduce an unverified historical convention.
- Reviewer intent: Resolve a locally inconsistent block using current project authority and surrounding structure without fossilizing an unverified tab-specific instruction.
- Desired quality: Readable block structure aligned with current GCC formatting, with conflicting whitespace guidance surfaced explicitly.
- Rationale: The historical judgment requested tabs for eight-column indentation, while the supplied current authoritative checklist says source should contain no tab characters. The current-source search supplies no evidence that resolves the local convention. This material disagreement prevents encoding either whitespace form as an unconditional reusable rule and makes current inspection necessary.
- Scope: New or modified conditional blocks in legacy loop-pass C++ code where adjacent indentation and supplied current guidance do not clearly support the same whitespace form.
- Applies by paths: `gcc/tree-loop-tile.cc`, `gcc/tree-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `if`, `else`
- Applies by change_kinds: `implementation`
- Checks:
  - Render the changed block with tabs and spaces visible and compare each nesting level with adjacent blocks of the same syntactic shape.
  - Consult the current formatting authority applicable to the patch; if it forbids tabs, do not apply a tab-based historical request without explicit reconciliation.
  - After normalization, verify brace nesting and statement alignment visually and run git diff --check for independent whitespace defects.
- Counterexamples:
  - Generated code, string contents, and macro payloads may preserve spacing that is not source indentation.
  - When authoritative guidance and surrounding code already agree, ordinary indentation cleanup does not require a separate policy discussion.
- Taste dimensions: `local_consistency`, `evidence_over_precedent`
- Source intents: `hgcc:60188:17297ce0_448c9f98`
- Related cards: `HG-EXP-15A002A316B879E2`, `HG-EXP-32A5CB23B0D1598E`, `HG-EXP-7061C996D6C6B9C4`, `HG-EXP-C4029D6F7F0076D5`, `HG-EXP-D216F88C7A40E35C`, `HG-EXP-EA6339D6A231C56D`

## `HG-EXP-B3BBF97A2390E5B3` - Wrap maintainable expressions within the source-width limit

- Lifecycle: `active`; kind: `invariant`; generality: `gcc_domain`; enforcement: `Direct but low-severity style correction supported by the coding convention.`.
- Judgment: Keep manually maintained C and C++ source lines at or below 80 columns when their expressions can be wrapped without obscuring grouping or changing semantics.
- Reviewer intent: Keep long expressions scannable and convention-compliant without altering their evaluation semantics.
- Desired quality: Readable C and C++ layout that respects the GCC source-width convention and preserves expression behavior.
- Rationale: Logical wrapping exposes an expression's structure and reduces review friction. The authoritative coding-style evidence establishes the 80-column boundary across GCC source; the no-exact-API scan is not evidence about formatting and does not show the historical follow-up layout.
- Scope: Manually maintained GCC C and C++ source, including implementation and tests, where long expressions have sensible wrap points.
- Applies by paths: `**/*.c`, `**/*.cc`, `plugin/hcc1/tree-split-function-arg.cc`
- Applies by languages: `c`, `c++`
- Applies by ir: `NONE`
- Applies by keywords: `&&`, `||`
- Applies by change_kinds: `implementation`, `interface`, `new_file`, `test`
- Checks:
  - Measure every added or modified physical C or C++ line and identify lines exceeding 80 columns.
  - For a long boolean expression, wrap at logical operators while preserving parentheses, precedence, operand order, and short-circuit behavior.
  - Compare the token-level expression before and after reformatting, then run the existing targeted compile or runtime test when the edit could have affected parsing.
- Counterexamples:
  - An indivisible identifier, literal, generated fragment, or required diagnostic text cannot be wrapped without changing its contents.
  - A proposed width-only rewrite changes operand order, short-circuiting, precedence, or program behavior.
- Taste dimensions: `readable_layout`, `semantic_preservation`
- Source intents: `hgcc:60599:c707ba95_11bcd17e`
- Related cards: `HG-EXP-C84DA03BE8E7A194`, `HG-EXP-D1CBFF47732683C2`

## `HG-EXP-B5EA340E462116F9` - Keep adjacent predicate fields locally consistent

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Explicitly non-blocking style guidance; request a consistent spelling only when semantic equivalence and internal ownership are clear.`.
- Judgment: Within a local structure, apply one established predicate-field naming convention to semantically equivalent boolean members; do not force non-predicates or externally constrained names into superficial uniformity.
- Reviewer intent: Reduce cognitive load by making semantically equivalent boolean members recognizable through one established local naming convention.
- Desired quality: Predicate state within an internal transformation structure is named coherently without erasing genuine semantic distinctions or external constraints.
- Rationale: Inconsistent predicate suffixes among adjacent boolean members can imply a semantic distinction that does not exist and slow review of state transitions. Frozen current source shows \`_p\` usage in IPA boolean parameters and locals, but it does not show the historical member layout or establish a universal naming mandate.
- Scope: New or renamed adjacent boolean members in internal IPA transformation structures governed by a visible local naming convention.
- Applies by paths: `gcc/ipa-*.h`, `gcc/ipa-branch-outline.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `clone_p`, `remove_p`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - List adjacent boolean members added or renamed in the changed internal structure and classify whether each represents a predicate.
  - Inspect surrounding fields and uses to identify the established local predicate naming convention.
  - Rename only semantically equivalent internal predicates, update all references atomically, and build the affected compiler component.
  - Check that any differently named member has a real semantic or compatibility reason rather than accidental inconsistency.
- Counterexamples:
  - A boolean-looking field is externally named by an ABI, serialization format, generated interface, or shared public contract.
  - Adjacent fields have different roles, such as a predicate and a non-predicate status value, so matching suffixes would hide rather than clarify meaning.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:59464:3b669610_c05be5b5`
- Related cards: `HG-EXP-6B4CC4AE38F95A4D`, `HG-EXP-9CA20101BE0746BA`

## `HG-EXP-B6244CC0DA9FB380` - Name Parallel Collections by Their CFG Roles

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory naming nit.`.
- Judgment: When multiple same-typed statement collections or SSA-remapping maps serve different CFG locations, name them by those locations or roles rather than with ordinal suffixes.
- Reviewer intent: Make parallel same-typed transformation state difficult to interchange by naming each collection for its control-flow role.
- Desired quality: Role-revealing identifiers that connect statement collections and SSA maps to their intended insertion regions.
- Rationale: Ordinal suffixes identify only that objects differ, not why. Region-based names let reviewers match each statement vector to its remapping map, insertion site, and consumers before a type-correct but semantically wrong interchange reaches execution.
- Scope: Loop transformations carrying parallel same-typed statement vectors and SSA maps for distinct CFG locations.
- Applies by paths: `plugin/hcc1/tree-loop-*.cc`, `plugin/hcc1/tree-loop-distribute-math-patterns.cc`
- Applies by languages: `c++`
- Applies by ir: `CFG`, `GIMPLE`, `LOOP`, `SSA`
- Applies by keywords: `iv_exit_map`, `iv_exit_stmts`, `iv_preheader_map`, `iv_preheader_stmts`
- Applies by change_kinds: `implementation`, `interface`, `rename`
- Checks:
  - Enumerate the parallel containers and assign each a concrete CFG insertion role from its writes and consumers.
  - Verify that each statement collection and its corresponding SSA map use the same role term.
  - Trace the renamed variables through helper arguments and insertion code and confirm that their names agree with actual destinations.
  - Search the changed scope for stale ordinal or generic names and inspect each occurrence for a missed rename.
- Counterexamples:
  - A single collection with one obvious role does not need a location prefix.
  - Homogeneous partitions whose ordinal order is itself the documented semantic contract may legitimately use ordinal names; do not relabel them as CFG regions they do not represent.
- Taste dimensions: `reuse_existing_abstractions`
- Source intents: `hgcc:60584:b7eaf166_318a6282`
- Related cards: `HG-EXP-0DB507B7A41D7E47`, `HG-EXP-700FA0FD8CA386DD`, `HG-EXP-95169585C1ACF06C`, `HG-EXP-A227C871C50B5B6F`, `HG-EXP-F567F942EB8DE874`

## `HG-EXP-B95948EF08FBE1B2` - Space ordinary block-comment delimiters consistently

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `low-severity formatting preference`.
- Judgment: For ordinary compact block comments in the matched implementation class, use spaces immediately inside the opening and closing delimiters consistently across equivalent occurrences in the touched file.
- Reviewer intent: Make repeated ordinary block-comment forms visually consistent across the whole touched implementation rather than fixing only an annotated occurrence.
- Desired quality: Consistent, readily scannable local comment formatting.
- Rationale: Consistent delimiter spacing reduces visual noise and prevents a narrowly edited line from leaving the same local formatting defect at repeated occurrences.
- Scope: Ordinary compact block comments repeated within the same touched C++ implementation file. The cited style material supports local formatting consistency but does not prescribe this exact delimiter form. The frozen upstream record is only a no-exact-API result, and the historical acknowledgement does not expose the resulting edit.
- Applies by paths: `hcc1/*.cc`, `hcc1/specialize-mem.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `/*`, `*/`
- Applies by change_kinds: `implementation`
- Checks:
  - Search every matched changed file for ordinary block comments lacking a space after the opening delimiter or before the closing delimiter.
  - Classify documentation comments, banners, license text, empty markers, and generated text separately before proposing normalization.
  - Verify every equivalent ordinary block-comment occurrence in the touched file uses the \`/\* text \*/\` form and that the resulting diff changes only intended whitespace.
- Counterexamples:
  - License banners, structured markers, documentation-comment syntax, empty comments, and generated text may intentionally use other delimiter forms.
  - A file with an explicit, consistently applied local convention is not grounds for mechanical normalization to this historical preference.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:63281:4b08661b_2ccb83f8`
- Related cards: `HG-EXP-025B292F5CA59BF3`, `HG-EXP-4C3D62E7DCC23BED`, `HG-EXP-644C62DE6B069F4F`, `HG-EXP-703C20CA03A45423`, `HG-EXP-84251E0DB1EC70F7`, `HG-EXP-C147F52236791B9B`, `HG-EXP-D5AE70EC5783E4B5`

## `HG-EXP-BAA4111079D6E395` - Keep scalar version files to one value record

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Direct but minor file-format cleanup.`.
- Judgment: For a VERSION file whose consumer contract is one scalar, keep exactly one nonempty value record and one terminating newline; do not add a second empty record.
- Reviewer intent: Avoid representation variance that can surprise line-oriented consumers of scalar version metadata.
- Desired quality: A canonical scalar version file containing one value record and its normal terminating newline.
- Rationale: A second blank record can change line counts or parser results even though it looks visually harmless. It is distinct from the normal newline terminating the value. The historical context did not demonstrate the acknowledged cleanup, and the frozen-source record has no exact hit establishing a current consumer contract, so reviewers must verify that contract before applying the judgment.
- Scope: Scalar version metadata files whose documented consumer contract is exactly one value record.
- Applies by paths: `build-script/VERSION`, `**/VERSION`
- Applies by languages: `text`
- Applies by ir: `CONFIGURE`
- Applies by keywords: `VERSION`
- Applies by change_kinds: `build`
- Checks:
  - Confirm from the reader or format documentation that the file is a single scalar record rather than a multiline format.
  - Inspect raw bytes or a line-ending-aware diff: accept \`VALUE\\n\` and flag \`VALUE\\n\\n\` or another second empty record.
  - Run the consuming parser or validation step and verify that it observes exactly one nonempty record with no additional empty record.
- Counterexamples:
  - The file contains one value followed by the single newline conventionally terminating that line.
  - The format intentionally contains multiple records or uses blank lines as separators.
  - A generated consumer explicitly discards empty records and the repository's canonical generated form includes them.
- Taste dimensions: `canonical_representation`, `test_oracle_quality`
- Source intents: `hgcc:60368:f892cf08_a96c0ab6`
- Related cards: `HG-EXP-0FC817905B6C585E`

## `HG-EXP-BD9C369A5763C4B0` - Keep persistent traversal markers inside the typed state model

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Maintainability recommendation; elevate to a correctness blocker only when an unhandled value can change traversal results.`.
- Judgment: A raw numeric value stored and consumed as persistent loop-processing state is a hidden-state smell; if the state remains necessary, represent it explicitly in the state type.
- Reviewer intent: Make every meaningful loop-processing state visible in the declared state model so transitions cannot silently bypass typed handling.
- Desired quality: A coherent typed state machine with named values, reviewable transitions, and no unexplained out-of-domain marker.
- Rationale: An out-of-domain sentinel can evade exhaustive handling and conceal why a loop receives special treatment. The frozen upstream search found no exact state API, so it does not establish that such a marker exists in current GCC; the lesson is limited to matching persistent-state patterns found in a diff.
- Scope: Persistent state fields used while traversing or mutating loops in a loop transformation.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `loop_state`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every write and read of the state field and list values that are not declared by its state type.
  - For each retained marker, add or identify a named state value and verify that every switch, comparison, initialization, and transition handles it.
  - Search for raw literal comparisons that still bypass the typed state after conversion.
  - Exercise the traversal path that creates or consumes the special state and verify that loops are neither duplicated nor skipped.
- Counterexamples:
  - A short-lived arithmetic result or error code that is never stored or consumed as traversal state need not become an enum member.
  - An obsolete marker should be removed with its associated logic rather than added to the state type.
- Taste dimensions: `explicit_invariants`, `reuse_existing_abstractions`
- Source intents: `hgcc:63074:d651edd2_7cbfa7ff`
- Related cards: `HG-EXP-ADACCEAB0453637D`

## `HG-EXP-C0226FD6028325D0` - Match local spacing before a closing comment delimiter

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-priority advisory formatting nit with no runtime-correctness implication.`.
- Judgment: When adding or editing a one-line prose block comment in the same target-hook area, use two spaces between its final sentence-ending period and the closing delimiter when adjacent comments consistently use that form.
- Reviewer intent: Keep a newly added prose comment consistent with adjacent comment endings.
- Desired quality: Locally consistent sentence-ending spacing in newly added or materially edited prose comments.
- Rationale: The added one-line comment uses one space before its closing delimiter, while several nearby prose comments use two. This supports a local formatting preference only; one review thread and its surrounding window do not establish a project-wide sentence-spacing convention.
- Scope: New or materially edited one-line prose block comments in the same target-hook implementation area when adjacent comments consistently use two spaces before the closing delimiter. It is not a project-wide C or C++ rule.
- Applies by paths: `gcc/targhooks*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `default_preferred_truth_type`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect newly added or materially edited one-line prose block comments in the matching target-hook area.
  - Compare the comment ending with nearby comments of the same form before requesting a spacing change.
  - Apply the two-space preference only when the period ends the final sentence and neighboring comments consistently use two spaces before the closing delimiter.
  - Keep the review request limited to changed prose rather than mechanically normalizing unrelated existing comments.
- Counterexamples:
  - A source region whose neighboring comments use another format does not support imposing this local preference.
  - A period inside an abbreviation, decimal, identifier, URL, or code fragment is not a final sentence boundary.
  - An untouched pre-existing comment outside the patch should not be reformatted solely under this lesson.
- Taste dimensions: `local_consistency`, `source_style`
- Source intents: `hgcc:60596:1ab732cc_3c4450f4`
- Related cards: `HG-EXP-3CDCC4A6CBE562DC`, `HG-EXP-41D32F2B84071E60`, `HG-EXP-45888A21B3ECF896`, `HG-EXP-A8259E45B97DCF57`, `HG-EXP-D5AE70EC5783E4B5`

## `HG-EXP-C147F52236791B9B` - Match Same-Line Block-Comment Closings to Local Style

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory, non-blocking formatting nit; defer the exact delimiter gap to demonstrated local style.`.
- Judgment: When an added or edited ordinary prose block comment closes on its final text line, keep terminal punctuation attached to the prose and space \`\*/\` according to nearby comments of the same form; exclude documentation formats and generated, verbatim, or layout-sensitive content.
- Reviewer intent: Preserve the readability of newly touched ordinary block comments by correcting accidental punctuation and delimiter spacing without changing prose meaning or executable behavior.
- Desired quality: Readable ordinary prose comments whose terminal punctuation belongs to the sentence and whose same-line closing delimiter follows the demonstrated local convention.
- Rationale: Stray whitespace around sentence punctuation or an inconsistently placed closing delimiter creates scan friction, but the available evidence establishes no universal delimiter gap. The exact form must therefore come from comparable surrounding comments, and the correction remains presentational and focused.
- Scope: Added or edited ordinary prose block comments with same-line terminators in C++ IPA, loop-transformation, and vectorizer implementation sources.
- Applies by paths: `gcc/tree-vect*.cc`, `gcc/tree-vect-loop-multi-exit-condition.cc`, `hcc1/ipa-*.cc`, `hcc1/ipa-array-remap.cc`, `plugin/hcc1/tree-loop-*.cc`, `plugin/hcc1/tree-loop-distribute-math-patterns.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `*/`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Inspect every added or modified ordinary block comment whose closing delimiter shares its final prose line, checking both whitespace before terminal punctuation and spacing before \`\*/\`.
  - Compare the ending with the nearest hand-written ordinary comments of the same form in the file and require only a concrete mismatch with that local convention.
  - Exclude documentation-comment formats, generated text, verbatim fragments, fixtures, diagrams, ASCII art, and tabular layouts before requesting normalization.
  - Review the final diff and confirm that only comment typography or whitespace changed, without altering prose meaning or adjacent executable tokens.
- Counterexamples:
  - A block comment whose closing delimiter already appears on its own conventionally formatted line does not require a same-line spacing edit.
  - Doxygen syntax or another documented comment format may mandate a different closing layout.
  - Generated, verbatim, fixture, diagram, ASCII-art, or tabular content may intentionally preserve delimiter-adjacent spacing.
  - Text resembling a comment terminator inside a string literal is executable data and is outside this judgment.
  - An untouched nearby comment does not justify expanding a focused patch into unrelated cleanup.
- Taste dimensions: `comment_readability`, `focused_changes`, `local_consistency`
- Source intents: `hgcc-plugin:63087:c8d78480_f2521814`, `hgcc:60290:29e9d9fc_0715cff2`, `hgcc:60584:b35b0f39_92659b64`
- Related cards: `HG-EXP-0733F03A34ABB604`, `HG-EXP-45888A21B3ECF896`, `HG-EXP-5C7ED52A1F0456A9`, `HG-EXP-62CDEE3AFD37EE4E`, `HG-EXP-644C62DE6B069F4F`, `HG-EXP-6A4ECFA414BBB52A`, `HG-EXP-8B1F39E297BB3003`, `HG-EXP-A5BFF1EDABCAC5D5`, `HG-EXP-B95948EF08FBE1B2`, `HG-EXP-D5AE70EC5783E4B5`, `HG-EXP-E21149B0D72AA601`

## `HG-EXP-C1562A981A2A4F1B` - Follow neighboring directive placement in new tests

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory_local_consistency`.
- Judgment: For a new test, inspect the closest tests in the same family and group its harness directives according to that local convention; do not infer a repository-wide placement rule or restyle unrelated existing tests.
- Reviewer intent: Make test-harness controls easy to locate by following the established layout of the relevant neighboring tests.
- Desired quality: A predictable local test layout without mechanical restyling of unrelated files.
- Rationale: Consistent placement makes test controls easier to find, but the authoritative testsuite material documents directive kinds without prescribing where they belong. The current-source search excludes testsuite files, and the supplied historical revision does not show the reported reordering. The preference therefore remains a narrow local taste that must be re-established from neighboring files.
- Scope: New C tree-SSA tests whose harness directives differ from a demonstrable layout used by the closest related tests.
- Applies by paths: `gcc/testsuite/gcc.dg/tree-ssa/*.c`, `gcc/testsuite/gcc.dg/tree-ssa/ltile-38.c`
- Applies by languages: `c`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `dg-do`, `dg-options`, `dg-final`
- Applies by change_kinds: `new_file`, `test`
- Checks:
  - Inspect several neighboring tests with the same directory and naming family and record their prevailing placement of \`dg-do\`, \`dg-options\`, and \`dg-final\` directives.
  - Compare the new file with that local layout and move only its directives when the convention is clear.
  - Run the targeted DejaGnu test after reordering to confirm that every harness directive is still recognized.
  - Leave neighboring existing tests unchanged unless their restyling is separately in scope.
- Counterexamples:
  - If neighboring tests consistently place final scan directives after the source, moving them to the file head would contradict rather than follow local convention.
  - A directive deliberately placed beside the code or output pattern it controls may be clearer where it is.
  - A mixed or undocumented neighborhood supports a review question, not a mandatory reordering.
- Taste dimensions: `local_consistency`, `reuse_existing_abstractions`, `test_oracle_quality`
- Source intents: `hgcc:63074:070f85e2_984f7a04`
- Related cards: `HG-EXP-2D468AD2D6315393`, `HG-EXP-849451C5DA64CB66`

## `HG-EXP-C1C21F83EFF13959` - Omit control-body braces only when locally safe

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory — a low-strength formatting preference, never grounds for changing ambiguous or macro-sensitive control flow.`.
- Judgment: Follow surrounding GCC style for a control body containing exactly one simple statement: omit braces only when doing so remains unambiguous and macro-safe, and retain them for every structurally sensitive case.
- Reviewer intent: Reduce syntactic noise in a simple traversal while retaining braces wherever they prevent ambiguity or protect semantics.
- Desired quality: Concise, locally consistent C++ control-flow formatting with unchanged control structure.
- Rationale: Redundant delimiters can add visual noise to a simple loop, but mechanical brace removal can create dangling-else ambiguity, interact badly with macros or conditional compilation, or conceal a multi-statement body.
- Scope: Formatting-only changes to simple single-statement control bodies in tree-SSA C++ traversal code, governed by surrounding source style.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-abortinsert.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`, `SSA`
- Applies by keywords: `get_origin_ssa`
- Applies by change_kinds: `implementation`
- Checks:
  - Count the semantic statements in the affected control body and verify that exactly one simple statement remains after accounting for macros and conditional compilation.
  - Compare adjacent control statements in the same source area to establish the local formatting convention.
  - Inspect for a nested unmatched if, labels, declarations, multi-statement macros, or preprocessor boundaries that make braces protective.
  - Compile the affected unit or run its normal syntax check and confirm that the diff changes delimiters only, not control flow.
- Counterexamples:
  - The body contains multiple statements or is expected to gain a second statement in the same patch.
  - Removing braces would introduce dangling-else ambiguity or cross a preprocessor boundary.
  - The sole apparent statement is a macro whose expansion is not guaranteed to behave as one braced statement.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:61030:68189edd_859156f2`
- Related cards: `HG-EXP-340FA2391DAEC048`, `HG-EXP-89B7CA32077BDFBD`

## `HG-EXP-C2232A635BDB8C02` - Complete an explicitly requested parameter-casing edit

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking documentation nit; after the casing edit is requested, recheck all affected prose occurrences and follow up when the visible replacement is incomplete.`.
- Judgment: When review explicitly requests uppercase rendering of formal-parameter names in a function comment, apply that spelling to every prose occurrence in the affected comment and recheck the complete edit while leaving declarations and literal code unchanged.
- Reviewer intent: Apply the requested uppercase rendering to formal-parameter mentions and catch incomplete replacements within the affected comments.
- Desired quality: Internally consistent function comments that fully implement an explicit casing edit without changing source identifiers or literal code.
- Rationale: Two inline threads in one patch explicitly request uppercase parameter references, and one thread records a follow-up after a claimed replacement left relevant text unrefreshed. This supports complete application within the affected comments. The supplied neighborhood does not demonstrate a pre-existing subsystem convention; the cited checklist establishes only generic consistency, and the frozen current-source search found no exact corroboration. The lesson therefore remains conditional and case-specific.
- Scope: Documentation edits to C++ function-header comments in a compiler-plugin patch after uppercase rendering of particular parameter mentions has been explicitly requested. The evidence does not establish the style outside that review boundary.
- Applies by paths: `plugin/**/ipa_*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `trap_tree`, `trap_stmt`, `TRAP_TREE`, `TRAP_STMT`
- Applies by change_kinds: `documentation`
- Checks:
  - Read the explicit review request and the corresponding function signature, then list each formal parameter whose prose spelling is in scope.
  - Search every affected comment case-insensitively for those parameter names and classify each occurrence as prose, a declaration, or literal code.
  - Verify that all in-scope prose occurrences use the requested casing and that mechanical replacement did not alter source identifiers, examples, or unrelated words.
  - Reopen each affected hunk after replacement and confirm the visible comment changed completely rather than relying only on a completion claim.
- Counterexamples:
  - Do not infer a project-wide uppercase convention when no explicit request or independently established local convention is present.
  - Do not uppercase parameter declarations, executable expressions, quoted identifiers, or literal code merely to match prose styling.
- Taste dimensions: `edit_completeness`, `local_consistency`
- Source intents: `hgcc:60493:1e3c3edd_7f6afcaf`, `hgcc:60493:6e57807e_9b9c7983`
- Related cards: `HG-EXP-025B292F5CA59BF3`, `HG-EXP-644C62DE6B069F4F`, `HG-EXP-84251E0DB1EC70F7`, `HG-EXP-924049770E1C8736`

## `HG-EXP-C4029D6F7F0076D5` - Resolve Ambiguous Control-Flow Formatting Locally

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory minor formatting nit, enforceable only after the applicable convention and behavior-neutrality are established.`.
- Judgment: For a single-statement conditional, change braces or indentation only when an applicable local, project, formatter, or style-checker convention is demonstrable; if the disputed rule remains unclear, ask for it rather than normalizing by inference.
- Reviewer intent: Resolve mechanical control-flow formatting consistently without converting an unspecified style remark into an unsupported brace, indentation, or project-wide rule.
- Desired quality: Mechanically checkable, locally consistent C++ control flow whose statement grouping and behavior remain unchanged.
- Rationale: Consistent control-flow formatting reduces visual noise, but the preserved evidence does not identify the precise defect and does not support a blanket rule requiring or forbidding braces. Contextual source use provides possible analogues without resolving the intended layout, so any edit must be convention-backed and behavior-neutral.
- Scope: Formatting-only changes to single-statement conditionals in C++ loop-unrolling pass sources where an applicable convention can be demonstrated.
- Applies by paths: `hcc1/tree-*precunroll.cc`, `hcc1/tree-precunroll.cc`, `hcc1/tree-small-loop-precunroll.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `if`, `iv_list`, `simple_iv`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare the conditional with adjacent single-statement and multi-statement blocks of the same shape and with any configured formatter, style checker, or documented project rule.
  - Inspect indentation, brace placement, and dangling-else association separately so the exact local convention being applied is identified.
  - Confirm that the body is exactly one statement and that braces are not required for declaration scope, macro safety, dangling-else control, or an intended multi-statement body.
  - Review the token-level diff or parsed structure to ensure the edit changes only braces and whitespace, not statement grouping or control flow.
  - Run \`git diff --check\` and compile the affected translation unit after the mechanical edit.
  - If nearby code is inconsistent and no authoritative rule resolves the detail, request clarification instead of choosing a form by inference.
- Counterexamples:
  - A multi-statement body or a declaration requiring lexical scope needs braces for structure.
  - A demonstrated project convention that mandates braces for all control-flow bodies governs the edit.
  - Removing braces would create dangling-else ambiguity or make a multi-statement macro unsafe.
  - Nearby code is inconsistent and no formatter, checker, or documented convention resolves the disputed detail.
  - A brace or indentation change that alters statement grouping or control flow is not a formatting-only correction.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:63219:32d574b5_cfb2829d`, `hgcc-plugin:63219:def177ee_bec780f4`
- Related cards: `HG-EXP-09D7A3613C7A3E9B`, `HG-EXP-0B151A60B85C1780`, `HG-EXP-98BD2AD810559974`, `HG-EXP-9E55C46616C6C775`, `HG-EXP-B3960030D7A8BBF8`, `HG-EXP-D216F88C7A40E35C`

## `HG-EXP-C5FF2B8FC5F83BF4` - Match a new enumerator to its enum's established casing

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Tentative style correction; request a rename only after the same enum demonstrates a clear local convention.`.
- Judgment: For a new enumerator, follow the dominant casing of neighboring members in the same enum unless an external, generated, or compatibility naming contract requires otherwise.
- Reviewer intent: Keep enum constants visually recognizable and avoid a lone member being mistaken for a variable, method, or instance name.
- Desired quality: Locally consistent enumerator naming that communicates identifier role immediately.
- Rationale: A lone casing deviation weakens the enum's visual vocabulary and can obscure the identifier's role, while blindly applying the convention outside the enum can rename unrelated identifier classes.
- Scope: Enumerator additions in C++ compiler-plugin driver code. The frozen upstream search found no exact enum hit, and available IPA references do not establish the asserted casing convention.
- Applies by paths: `plugin/**/*-driver.cc`, `plugin/hcc1/ipa-plugin-driver.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `ipa_plugin_names`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Inspect the complete enum and classify the casing used by existing members, giving greatest weight to analogous neighboring members.
  - Verify that the new identifier is an enumerator rather than an associated class, method, field, or instance before applying the convention.
  - If renaming is warranted, search all references and rebuild the affected plugin to detect stale uses.
- Counterexamples:
  - Preserve a spelling fixed by an external ABI, generated source, or compatibility contract even when it differs from nearby internal enumerators.
  - Do not uppercase associated class, method, field, or variable names merely because they relate to an uppercase enum member.
  - A deliberately mixed enum whose member groups follow documented distinct conventions does not establish one dominant casing.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:60493:436fcc98_293697d8`
- Related cards: `HG-EXP-0A3D5D943267B2B8`, `HG-EXP-8AC2C24A3B6EAB60`

## `HG-EXP-C653566D43180637` - Remove Accidental Duplicate Comment Terminators

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory minor formatting correction; request a comment-only fix.`.
- Judgment: When editing an explanatory source comment, remove an accidental duplicated terminal period while preserving intentional ellipses, quotations, and executable text.
- Reviewer intent: Protect edited source documentation from accidental typography that makes maintained code look unfinished while leaving intentional punctuation and behavior untouched.
- Desired quality: Clean, locally consistent explanatory comments with deliberate terminal punctuation.
- Rationale: Duplicated terminal punctuation adds visual noise and weakens confidence in nearby documentation without changing execution. Current verification found no exact upstream source hit, and the available authoritative checklist supports formatting only generally, so this remains a narrow comment-hygiene judgment.
- Scope: Edited explanatory comments in C++ optimization code, especially comments adjacent to control-flow checks.
- Applies by paths: `hcc1/ipa-branch-reorder.cc`, `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `..`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - Inspect added and modified comment lines and flag a sentence-ending period immediately preceded by another period.
  - Read the complete sentence and adjacent comment lines to distinguish an accidental duplicate from an intentional ellipsis or quoted text.
  - Compare the corrected diff and confirm that only comment text changed; string literals and executable tokens must remain unchanged.
- Counterexamples:
  - An intentional ellipsis denoting continuation or omitted text is not a duplicated-period defect.
  - Repeated punctuation inside a string literal or test input is executable data rather than source-comment typography.
  - For generated source, correct the generator when direct output edits would be overwritten.
- Taste dimensions: `local_consistency`, `documentation_polish`, `focused_changes`
- Source intents: `hgcc-plugin:63087:c23e0eae_352d747d`
- Related cards: `HG-EXP-4638750BFDFA25F6`

## `HG-EXP-C84DA03BE8E7A194` - Lead continued boolean clauses with conjunctions

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `requested`.
- Judgment: When surrounding GCC C++ code uses the leading-conjunction convention, begin each continued boolean clause with \`&&\` rather than leaving the conjunction at the end of the preceding line.
- Reviewer intent: Make clause boundaries in long boolean conditions immediately visible and consistent with nearby GCC C++ code.
- Desired quality: Multiline boolean expressions that are easy to scan without altering their evaluation structure.
- Rationale: Leading conjunctions expose the continuation structure and make individual clauses easier to scan. This is a local style judgment, not a universal reflow rule. The current-source search produced no exact API signal and therefore cannot establish the prevailing formatting of a changed neighborhood; reviewers must inspect nearby code directly.
- Scope: Multiline boolean conditions in GCC C++ loop-transformation code where nearby expressions establish a leading-\`&&\` convention.
- Applies by paths: `gcc/tree-ssa-loop-*.cc`, `gcc/tree-ssa-loop-manip.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `&&`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect each changed multiline boolean condition and several nearby conditions to establish whether the local convention places conjunctions at the start of continuation lines.
  - If that convention applies, reflow every continued clause consistently while preserving operand order, parentheses, indentation, and short-circuit behavior.
  - Review the resulting diff for a mixture of leading and trailing conjunctions; if the expression was deleted or made single-line, confirm that no formatting issue remains.
- Counterexamples:
  - A boolean expression that fits clearly on one line does not need to be expanded merely to use leading conjunctions.
  - Deleting the affected expression resolves the formatting concern without a replacement reflow, and code governed by a demonstrably different local convention is outside this narrow lesson.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:63979:aa1494c4_a8d391c0`
- Related cards: `HG-EXP-64F92E0029A44C3B`, `HG-EXP-B3BBF97A2390E5B3`, `HG-EXP-D1CBFF47732683C2`

## `HG-EXP-CBF4934BC5479AD7` - Avoid Redundant Linkage Spelling in Function Prototypes

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `local style-consistency correction, conditional on implicit external linkage and absence of ABI semantics`.
- Judgment: Within a group of ordinary namespace- or global-scope C++ function prototypes, prefer the same minimal spelling and omit explicit \`extern\` when external linkage is already implicit unless it communicates a real interface distinction.
- Reviewer intent: Keep adjacent function prototypes semantically minimal and avoid implying a linkage distinction that ordinary namespace-scope functions do not have.
- Desired quality: A consistent header interface whose declaration spelling reflects real linkage, visibility, and ABI distinctions.
- Rationale: Mixing \`extern void\` and \`void\` for otherwise equivalent functions suggests a semantic difference that is not present and makes the interface harder to scan, while applying the preference to variables or language-linkage constructs would be incorrect.
- Scope: Limited to ordinary C++ function prototypes in the plugin utility-header class. The frozen upstream snapshot has no exact project-specific hit, and the available coding-style evidence does not establish a universal ban on \`extern\`, so this remains a local semantic-consistency preference.
- Applies by paths: `plugin/hcc1/include/passes-plugin-utils.h`, `plugin/hcc1/include/*.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `extern`
- Applies by change_kinds: `interface`
- Checks:
  - Classify each adjacent declaration as a function, variable, language-linkage declaration, or macro-generated interface before normalizing spelling.
  - Verify that the functions are ordinary namespace- or global-scope C++ prototypes and that no visibility, ABI, or linkage macro gives \`extern\` an additional role.
  - Inspect the established style of the local prototype group and normalize the group consistently rather than changing only the newly added declaration.
  - Compile representative header users and, when ABI-sensitive, compare emitted linkage and visibility after the cleanup.
- Counterexamples:
  - A namespace- or global-scope variable declaration uses \`extern\` to declare storage defined elsewhere.
  - An \`extern "C"\` declaration or block specifies language linkage rather than redundant storage-class spelling.
  - A required portability, visibility, or ABI macro expands through \`extern\` and must remain intact.
  - Generated declarations intentionally follow an external specification whose spelling must be preserved.
- Taste dimensions: `local_consistency`, `explicit_invariants`
- Source intents: `hgcc:62519:42f830f3_6a8dd4ab`
- Related cards: `HG-EXP-5337C1C31E47FC27`

## `HG-EXP-CC08F82E875A9FCA` - Use recognizable local abbreviations for internal pass names

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `optional_suggestion`.
- Judgment: An internal pass identifier may be shortened to match nearby established abbreviations when the shortened form remains recognizable and cannot be confused with another pass.
- Reviewer intent: Keep internal pass registration lists concise and scannable by following established local abbreviation patterns without sacrificing meaning.
- Desired quality: Internal identifiers that are locally conventional, compact, and unambiguous wherever the pass is registered or referenced.
- Rationale: An unusually long identifier adds repeated visual noise and makes a homogeneous registration list harder to scan, while an opaque abbreviation imposes a larger comprehension cost. The frozen upstream search did not identify the exact historical identifier, so the local convention must be assessed from the current registration neighborhood.
- Scope: Internal IPA pass identifiers appearing in registration lists with an established neighboring abbreviation style.
- Applies by paths: `gcc/*.def`, `gcc/passes.def`
- Applies by languages: `text`
- Applies by ir: `IPA`
- Applies by keywords: `NEXT_PASS`
- Applies by change_kinds: `implementation`, `rename`
- Checks:
  - Inspect neighboring NEXT_PASS entries and list abbreviations already established for the same pass family.
  - Compare the proposed short name with all registered pass identifiers and dump names; reject it if it is ambiguous or introduces a new abbreviation scheme.
  - Search declarations, definitions, registrations, and references for the old identifier to ensure an accepted rename is complete.
- Counterexamples:
  - Do not shorten a public option name merely because internal pass identifiers are abbreviated.
  - Do not adopt an abbreviation that is absent from the surrounding subsystem or ambiguous with another registered pass.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:59464:b5f95cd3_7c4fa7d1`
- Related cards: `HG-EXP-50CD19C8933EEE6A`, `HG-EXP-5B357D3FDCAB6AA4`, `HG-EXP-8B268D3A5C174643`

## `HG-EXP-CE1801A4ED754009` - Apply formatting fixes across the touched change

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `nit`.
- Judgment: When a formatting defect recurs in code added or modified by the same patch, correct every equivalent touched occurrence while leaving unrelated legacy formatting unchanged.
- Reviewer intent: Audit all related touched regions for the same formatting defect while keeping unrelated legacy cleanup outside the patch.
- Desired quality: A locally consistent patch whose layout is easy to scan and whose formatting cleanup is complete but focused.
- Rationale: Fixing only the commented line leaves equivalent defects nearby, creates visual inconsistency, and causes repeated review cycles. GCC's current coding-style material supports consistent indentation and surrounding style, but the frozen source search does not verify the historical occurrences, so enforcement remains limited to analogous touched code.
- Scope: Repeated formatting defects within the affected regions of an analogous plugin C++ patch; file-wide modernization and unrelated cleanup are excluded.
- Applies by paths: `plugin/hcc1/ipa-struct-reorg.cc`, `plugin/**/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `gcc_assert`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate the added and modified C++ regions associated with the same helper or logic and compare indentation, brace placement, and call spacing with the surrounding code.
  - Search the patch for the same malformed layout pattern and verify that each equivalent occurrence introduced or modified by the patch is corrected.
  - Inspect the resulting diff and confirm that formatting-only changes do not extend into unrelated untouched regions.
- Counterexamples:
  - Reformatting untouched legacy code solely to make the file globally uniform is unrelated cleanup for this lesson.
  - A differing layout required by a distinct construct or an established local convention is not an equivalent occurrence merely because nearby tokens are similar.
- Taste dimensions: `local_consistency`, `focused_patches`
- Source intents: `hgcc:61074:6d87e390_09279c79`
- Related cards: `HG-EXP-4B32BDF1577B9405`, `HG-EXP-6CFC6B0B324066CB`, `HG-EXP-6D5DE9D5918EBF99`, `HG-EXP-78B1AC399B5B6222`, `HG-EXP-97568C9E101B6716`, `HG-EXP-A46BCB065018AA5E`, `HG-EXP-CFDA099F56EF5272`, `HG-EXP-D64A90B14C0701D8`, `HG-EXP-E138BB5975198A68`, `HG-EXP-FE257D925B82D725`

## `HG-EXP-CEF05CCCFDF19807` - Balance readable index declarations with container type coupling

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `nonblocking advisory`.
- Judgment: For simple vector-length loops with a settled unsigned length contract, prefer the same immediately readable index declaration used by neighboring loops. Accept a derived type when it intentionally tracks the container's length type and remains warning-free.
- Reviewer intent: Keep repeated vector-index loops easy to scan without forcing an explicit type when a derived type deliberately prevents drift from the container contract.
- Desired quality: Readable, locally consistent, and warning-free index declarations.
- Rationale: An explicit type can communicate a counter's role more directly, while deriving the type can avoid stale assumptions if the container API changes. The historical reviewer accepted the latter rationale, so the preference was not established as mandatory. Verification found no exact current-source hit and the authoritative checklist supports only general local consistency, leaving this as limited case-specific taste.
- Scope: Repeated vector-length index loops in a branch-reordering implementation where the counter type has no semantic role beyond indexing.
- Applies by paths: `hcc1/ipa-branch-reorder.cc`, `**/*branch-reorder*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `reorder_chain`, `length`
- Applies by change_kinds: `implementation`
- Checks:
  - Enumerate modified loops over the same vector and compare their index declarations with nearby established loops.
  - Inspect the current return type of the vector length operation and verify that the chosen index type represents its full range.
  - Build the affected translation unit with the project's warning configuration and reject new signedness or narrowing diagnostics.
  - If a derived type is used, verify that it derives from the intended length value and does not introduce a reference, const-qualified counter, or unrelated type.
  - If an explicit type is used, verify that no signed sentinel, reverse-iteration behavior, or wider size domain requires a different type.
- Counterexamples:
  - A container whose size type is wider than unsigned should not be forced into an unsigned counter for visual consistency.
  - A derived type is reasonable when tracking an evolving API type is an explicit maintenance goal and the expression remains clear.
  - Reverse loops or algorithms using negative sentinels require separate signedness analysis.
- Taste dimensions: `local_consistency`, `explicit_types`, `api_coupling`
- Source intents: `hgcc-plugin:63087:acd69755_36e20612`
- Related cards: `HG-EXP-4F2C9F0DC174AB7A`, `HG-EXP-F1CBCF30494F26E4`

## `HG-EXP-CFDA099F56EF5272` - Manually normalize formatter-exempt pass metadata

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory formatting and maintainability nit.`.
- Judgment: When an edited pass_data initializer is not normalized by the repository formatter, manually match its brace, field, comment, and indentation layout to surrounding pass definitions.
- Reviewer intent: Prevent persistent layout drift in pass metadata that normal formatting automation may leave untouched.
- Desired quality: Stable, locally consistent, readable pass metadata without semantic churn.
- Rationale: Automation gaps make layout defects persistent and create recurring review work. The current-source examples show multiple pass_data layouts but do not establish one mandatory template or verify formatter behavior, so local comparison is the defensible standard.
- Scope: Edited C++ pass_data definitions in GCC or plugin pass implementations where formatting automation demonstrably leaves the construct unchanged. Supplied current-source examples confirm that the construct exists, but not the historical formatter gap or a unique canonical layout.
- Applies by paths: `plugin/**/*.cc`, `gcc/**/*.cc`, `plugin/hcc1/tree-loop-strip-mining.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `pass_data`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate every added or modified pass_data initializer and compare its brace placement, field indentation, and inline comments with adjacent definitions in the same subsystem.
  - Run the configured formatter on the touched region, inspect whether it changes the initializer, and manually resolve remaining layout drift.
  - Review the final diff to confirm that formatting did not move, omit, or alter metadata fields.
- Counterexamples:
  - Generated pass metadata should be corrected in its generator or template rather than hand-aligned in generated output.
  - If the configured formatter deterministically normalizes the construct to the surrounding style, an additional manual layout rule is redundant.
- Taste dimensions: `local_consistency`, `explicit_invariants`
- Source intents: `hgcc:59381:f00bb50c_160d10c9`
- Related cards: `HG-EXP-0B151A60B85C1780`, `HG-EXP-5337C1C31E47FC27`, `HG-EXP-5CBB1DFB74220967`, `HG-EXP-693F7DBB1C2E4412`, `HG-EXP-CE1801A4ED754009`

## `HG-EXP-D0F45EC4A9C9FECF` - Format Newly Modified Code to Its Local Convention

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory_non_blocking`.
- Judgment: Newly added or modified C++ expressions should follow the surrounding GCC spacing and layout conventions, with formatting cleanup limited to the touched region unless broader churn is separately justified.
- Reviewer intent: Keep newly edited compiler code mechanically consistent and easy to scan without expanding the patch into unrelated cleanup.
- Desired quality: Review-ready source whose spacing and layout match the surrounding code while preserving patch focus and semantics.
- Rationale: Mechanical inconsistencies interrupt control-flow scanning and create avoidable review iterations even when behavior is unchanged. The authoritative evidence supports GCC coding-convention consistency generally, while the current-source no-hit does not verify the historical region or establish a more specific current formatting rule.
- Scope: New or changed C++ expressions in a tree-optimization pass that visibly diverge from adjacent call-spacing or layout conventions. Apply it from the visible diff and local context; the no-exact-hit record does not prove the current tree has the same defect.
- Applies by paths: `gcc/tree-iv-reduce.cc`, `gcc/tree-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `SSA_NAME_DEF_STMT`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect every added or modified expression in the affected region for call spacing, indentation, line breaking, and operator layout against adjacent code.
  - Scan added lines for identifiers immediately followed by an opening parenthesis and verify each occurrence against the local GCC convention and any applicable syntactic exception.
  - Review a whitespace-insensitive diff or token comparison to confirm that the formatting cleanup introduces no semantic change.
  - Confirm that unchanged neighboring regions are not mechanically reformatted without a separate reason.
- Counterexamples:
  - A semantic rewrite is not justified merely to resolve a spacing or layout nit.
  - A deliberately different layout required for a macro, generated fragment, or unusually long expression is not inconsistent when it follows the applicable local pattern.
  - Formatting unrelated code throughout the file is unnecessary when the review concern is confined to newly modified expressions.
- Taste dimensions: `local_consistency`, `focused_patches`
- Source intents: `hgcc:59933:4dbe1880_7ad940e6`
- Related cards: `HG-EXP-10D6A6278E848BC4`, `HG-EXP-66ED9948403B58AF`, `HG-EXP-FE257D925B82D725`

## `HG-EXP-D1CBFF47732683C2` - Lead continued logical conditions with the operator in this local style

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `advisory`.
- Judgment: For a multiline logical-OR condition in the same local formatting context, place the continuation operator at the start of the continued line when that is the surrounding convention.
- Reviewer intent: Make the relationship between lines of a wrapped Boolean condition immediately visible.
- Desired quality: Locally consistent, easily scanned multiline conditions without semantic change.
- Rationale: A leading continuation operator visually binds the new line to the preceding operand. The frozen upstream snapshot contains no exact API hit, and the authoritative checklist supports local formatting consistency without establishing this operator placement as a project-wide rule; the judgment is therefore deliberately narrow and advisory.
- Scope: Wrapped logical-OR conditions in the same IPA source-file class and local convention; not a universal C or C++ formatting rule.
- Applies by paths: `**/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `||`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect multiline logical conditions in the touched file and immediate subsystem to determine the prevailing operator placement.
  - Change only the line break and operator position, then compile the affected source to confirm no token or macro-continuation change.
  - Exclude single-line conditions and unrelated Boolean rewrites from the formatting edit.
- Counterexamples:
  - Do not rewrap a single-line condition merely to apply this preference.
  - Retain a different placement where a macro continuation or a clearly dominant local convention requires it.
- Taste dimensions: `local_consistency`, `readable_wrapping`
- Source intents: `hgcc-plugin:63228:16682741_a372d8a1`
- Related cards: `HG-EXP-5337C1C31E47FC27`, `HG-EXP-B3BBF97A2390E5B3`, `HG-EXP-C84DA03BE8E7A194`, `HG-EXP-DAC3981C817F6698`

## `HG-EXP-D386CD0A75E188A5` - Normalize Repeated Test Comment Structure Consistently

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `A low-priority nit, but once accepted the cleanup should cover every analogous occurrence in the patch.`.
- Judgment: When a testsuite patch repeats structured explanatory comments, normalize continuation indentation across all analogous new or modified cases rather than correcting only the first reported line.
- Reviewer intent: Apply an observed structured-comment indentation correction across every analogous test modified by the same patch.
- Desired quality: Readable test documentation with a consistent visual hierarchy and no partial formatting cleanup.
- Rationale: Misaligned continuation text obscures comment hierarchy, and repeated inconsistencies create avoidable review noise. The current checklist supports adherence to GCC formatting conventions, but the frozen source search found no exact hit and does not verify the historical test files or establish one universal layout for all test text.
- Scope: Structured explanatory comments repeated across the new or modified tests in one testsuite change; not arbitrary testsuite text.
- Applies by paths: `plugin/testsuite/gcc.dg/hcc1/struct/struct_copyout-21.c`, `plugin/testsuite/gcc.dg/hcc1/struct/*.c`
- Applies by languages: `c`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `dg-do`, `dg-options`
- Applies by change_kinds: `test`
- Checks:
  - Render every modified structured comment with whitespace visible and compare continuation columns within each repeated comment form.
  - Inspect all analogous new or modified tests in the patch, not only the file containing the first observed defect.
  - Run git diff --check, then confirm that formatting edits did not alter directives, string literals, expected output, or other whitespace-sensitive test data.
- Counterexamples:
  - ASCII diagrams, exact expected-output blocks, and directive syntax may intentionally use different spacing.
  - Independent comment forms with different nesting do not need identical continuation columns merely because they occur in the same patch.
- Taste dimensions: `local_consistency`, `patch_completeness`
- Source intents: `hgcc:60182:088745ed_dee18849`
- Related cards: `HG-EXP-2D468AD2D6315393`, `HG-EXP-87239812B7598E42`

## `HG-EXP-D5AE70EC5783E4B5` - Apply local sentence-closing block-comment spacing consistently

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-priority advisory formatting nit across analogous touched comments; do not extend it to unrelated legacy text or override another documented local format.`.
- Judgment: Where nearby manually maintained C or C++ comments establish the convention, place two spaces between sentence-ending punctuation and the closing block-comment delimiter, and apply that correction across analogous added or modified full-sentence comments.
- Reviewer intent: Avoid repeated formatting churn by applying the locally established spacing of full-sentence block comments across analogous touched comments.
- Desired quality: Mechanically consistent prose-comment formatting with minimal review noise and no unrelated cleanup.
- Rationale: Consistent delimiter spacing makes prose comments visually uniform, but it has no correctness effect. The available authority establishes only general formatting consistency, not this exact two-space rule, so local maintained examples must establish the convention.
- Scope: Added or modified full-sentence block comments in manually maintained plugin C or C++ implementations and headers where nearby comments demonstrate a two-space closing-delimiter convention.
- Applies by paths: `hcc1/include/**/*.h`, `hcc1/include/ipa-struct-reorg.h`, `plugin/**/*.cc`, `plugin/hcc1/passes-plugin-utils.cc`
- Applies by languages: `c`, `c++`
- Applies by ir: `NONE`
- Applies by keywords: `*/`
- Applies by change_kinds: `documentation`, `implementation`, `interface`
- Checks:
  - Inspect added or modified sentence-style block comments whose terminal punctuation is immediately followed by the closing delimiter.
  - Confirm that the punctuation ends a complete sentence rather than a label or fragment, then count the spaces before the delimiter.
  - Compare several nearby manually maintained comments before requesting two spaces instead of inferring a convention from one isolated line.
  - Search the full diff for analogous newly changed sentence endings so the correction is not limited to the annotated occurrence.
  - Exclude generated, vendored, Doxygen, imported, or tool-governed text that follows a different required format.
  - Run any configured whitespace or style checker and confirm that the correction changes only comment layout.
- Counterexamples:
  - A fragment or label without sentence-ending punctuation is outside the sentence-delimiter convention.
  - Line comments are not governed by block-comment delimiter spacing.
  - Doxygen, generated, vendored, imported, or machine-governed comments may require a different format.
  - Untouched legacy comments do not justify unrelated cleanup in a focused patch.
  - A maintained source area whose nearby comments consistently establish another layout should follow that local rule.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:63210:0187ddb2_ab223ce6`, `hgcc:62519:b9f795ac_7fd2c508`
- Related cards: `HG-EXP-0733F03A34ABB604`, `HG-EXP-62688669326BA953`, `HG-EXP-644C62DE6B069F4F`, `HG-EXP-6A4ECFA414BBB52A`, `HG-EXP-8B1F39E297BB3003`, `HG-EXP-B95948EF08FBE1B2`, `HG-EXP-C0226FD6028325D0`, `HG-EXP-C147F52236791B9B`, `HG-EXP-FA7ED2080CBB9651`

## `HG-EXP-D64A90B14C0701D8` - Wrap avoidably overlong additions under the local width convention

- Lifecycle: `active`; kind: `taste`; generality: `subsystem`; enforcement: `Low-priority advisory style correction for added or modified lines after confirming the local convention; waive it for concrete generated, indivisible, exact-content, or readability exceptions.`.
- Judgment: In plugin C++ source areas where current guidance or surrounding maintained code establishes an 80-column convention, wrap added or modified declarations, expressions, calls, comments, and macro invocations that avoidably exceed it at clear syntactic or word boundaries; leave compliant, generated, untouched, or indivisible text alone.
- Reviewer intent: Keep newly touched, hand-written C++ source readable by applying a locally confirmed 80-column convention where a semantics-preserving wrap is practical.
- Desired quality: Readable, consistently wrapped plugin source whose continuation layout exposes structure without changing code, literals, or prose meaning.
- Rationale: Wrapping ordinary expressions and prose improves scanability in terminals, diffs, and side-by-side review and avoids later formatting churn. The evidence supports the numeric limit only in the evidenced plugin source classes, not as a universal GCC rule, and current-source searches did not confirm the historical instances.
- Scope: Added or modified hand-written C++ implementations in evidenced plugin source classes where an 80-column convention is independently confirmed and the affected code or prose can be split without semantic change.
- Applies by paths: `hcc1/*.cc`, `hcc1/ipa-*.cc`, `hcc1/ipa-struct-field-merge.cc`, `hcc1/ipa-struct-reorg.cc`, `hcc1/plugin-with-passes.cc`, `plugin/hcc1/*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `80`, `gcc_assert`, `gcc_unreachable`
- Applies by change_kinds: `implementation`
- Checks:
  - Confirm the applicable numeric width rule from current repository guidance and several nearby hand-written statements before treating 80 columns as the limit.
  - Expand tabs according to the project convention and measure every added or modified hand-written physical line, excluding unchanged context.
  - Classify each overlong result as wrappable prose, a declaration or initializer, a splittable argument list or expression, a macro invocation, generated text, an indivisible token, or exact literal content.
  - For wrappable code, break at a declaration, comma, operator, argument, or other clean syntactic boundary without changing tokens or evaluation order.
  - For wrappable prose, break at a word boundary without changing its words or meaning.
  - Match surrounding continuation indentation and ensure that the layout exposes nested structure instead of merely moving the width violation.
  - Reinspect the diff and compile the affected component to confirm that wrapping changed no string contents, macro arguments, code tokens, or behavior and introduced no unrelated whitespace churn.
- Counterexamples:
  - An unchanged pre-existing overlong line lies outside the focused patch's formatting scope.
  - Generated text, an indivisible identifier or token, a URL, a fixed external string, or exact diagnostic text may justify exceeding the normal width.
  - A macro whose safe layout follows a documented exception should not be mechanically reflowed.
  - A line already within the confirmed limit should not be split for visual symmetry or personal preference.
  - A proposed wrap that obscures structure or changes literal contents is worse than the original width exception.
- Taste dimensions: `local_consistency`, `review_readability`
- Source intents: `hgcc-plugin:63210:cdef9b66_f28bfd9b`, `hgcc-plugin:63210:e44659f5_515b17a8`, `hgcc-plugin:63228:8d03b26e_051a20c3`, `hgcc-plugin:63228:f6714c79_18fb9ca8`, `hgcc-plugin:64142:30908fd8_97ccb43b`, `hgcc:60493:63419dc7_b5e36e82`
- Related cards: `HG-EXP-341D6B7103FEC1F3`, `HG-EXP-520A26341AE2969B`, `HG-EXP-5337C1C31E47FC27`, `HG-EXP-78B1AC399B5B6222`, `HG-EXP-97568C9E101B6716`, `HG-EXP-CE1801A4ED754009`, `HG-EXP-FE257D925B82D725`

## `HG-EXP-D65E2E09BA921069` - Verify apparent deletions before alleging logic loss

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `inquiry only — require evidence before escalating; do not request restoration after confirming a whitespace-only change.`.
- Judgment: When a functional SSA edit appears to delete adjacent reconstruction content, inspect the base hunk with whitespace visible and ask whether any token-bearing statement was lost; a confirmed whitespace-only deletion is not a defect.
- Reviewer intent: Resolve ambiguity about an incidental-looking deletion by comparing token-level changes with the base before treating it as a semantic defect.
- Desired quality: An intentional, reviewable SSA diff with no overlooked loss of reference-chain logic and no false finding about harmless whitespace.
- Rationale: Dense data-flow edits make accidental statement loss consequential and hard to spot, but an ambiguous hunk is not evidence of a defect. The review must distinguish semantic deletion from formatting before prescribing restoration.
- Scope: Incidental-looking deletions adjacent to POINTER_PLUS_EXPR reference-chain edits in tree-SSA C++ code; the evidence supports a clarification question, not a general blank-line rule.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-abortinsert.cc`
- Applies by languages: `c++`
- Applies by ir: `SSA`
- Applies by keywords: `POINTER_PLUS_EXPR`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare the patch with its base using a whitespace-visible or word-level diff and classify every removed line as code, comment, or whitespace.
  - If tokens were removed, trace the affected definition-use or reference chain before and after the change and run the narrow tests that exercise it.
  - If only whitespace changed, compare surrounding formatting and resolve the question without claiming semantic loss.
  - When the base context is unavailable or truncated, ask for the complete hunk rather than inferring the missing token.
- Counterexamples:
  - The removed statement is an intentional part of the functional change and its replacement, rationale, and tests are visible in the same patch.
  - The only deletion is a blank separator and surrounding formatting supports its removal.
  - Generated or mechanically reformatted code has an independently reviewable transformation that accounts for the deletion.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:61030:b62857a4_2fe88f26`
- Related cards: `HG-EXP-EA80E3369CD6CAE0`

## `HG-EXP-D7BB9C508E94B560` - Preserve local array-subscript spelling in touched target code

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory formatting correction on touched lines; do not characterize it as a functional defect or require unrelated cleanup.`.
- Judgment: When a patch touches an array-subscript expression in x86 target C++, preserve the local \`name\[index\]\` spelling even if the line originated in an imported or backported patch.
- Reviewer intent: Keep imported or backported expressions visually consistent with the surrounding target C++ code when those expressions are already being modified.
- Desired quality: Locally consistent GCC C++ formatting without carrying avoidable style defects into maintained code.
- Rationale: Inconsistent whitespace makes equivalent indexing expressions look different and adds noise to review without changing behavior. Frozen current-source hits show the same cost fields written without whitespace before the subscript, but they do not show the amended historical hunk.
- Scope: Touched array-subscript expressions in x86 target C++ cost calculations, especially lines imported or backported from another patch.
- Applies by paths: `gcc/config/i386/*.cc`, `gcc/config/i386/i386.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `int_store`, `sse_store`
- Applies by change_kinds: `implementation`
- Checks:
  - For every added or modified array subscript in the matched files, compare the token sequence around \`\[\` with the nearest unchanged subscript and flag a space between the identifier and \`\[\` when nearby code uses \`name\[index\]\`.
  - Run \`rg -n '\\b(int_store|sse_store)\\s+\\\['\` over the touched x86 C++ files and inspect matches introduced by the diff.
  - Run \`git diff --check\` to catch accompanying whitespace defects, while recognizing that it does not enforce subscript style.
- Counterexamples:
  - Do not expand a focused patch to normalize unchanged legacy expressions outside the touched hunk solely because their spacing differs.
  - Whitespace used to align a table or structured comment is not an array-subscript formatting violation.
- Taste dimensions: `local_consistency`, `backport_hygiene`
- Source intents: `hgcc:63942:004c723e_24364e23`
- Related cards: `HG-EXP-06BA5A7D8693FDE5`, `HG-EXP-5C87AF70DF512565`, `HG-EXP-644C62DE6B069F4F`

## `HG-EXP-D8D97A6F0D618670` - Prefer the surrounding Bash conditional idiom

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Offer as a local-consistency nit after confirming semantic equivalence; do not require double brackets for portable shell code or when the syntax difference is intentional.`.
- Judgment: In Bash-only code, a new conditional should normally use the same test construct as surrounding equivalent checks unless the differing parsing semantics are intentional and useful.
- Reviewer intent: Reduce unnecessary local syntax variation while preserving the intended shell parsing semantics.
- Desired quality: Readable Bash that uses one nearby conditional idiom unless a semantic or portability boundary justifies a difference.
- Rationale: Mixing single- and double-bracket tests for equivalent nearby conditions adds cognitive overhead and can obscure differences in quoting, globbing, and pattern behavior, although neither form is inherently wrong in every context.
- Scope: Hand-written Bash scripts adding a conditional beside equivalent double-bracket checks when POSIX-shell portability is not required.
- Applies by paths: `build-script/build-plugin.sh`, `**/*.sh`
- Applies by languages: `shell`
- Applies by ir: `NONE`
- Applies by keywords: `BASH_SOURCE`
- Applies by change_kinds: `implementation`, `script`
- Checks:
  - Confirm from the shebang and invocation contract that the script requires Bash rather than POSIX sh.
  - Compare the new condition with nearby checks and identify whether they test equivalent kinds of values.
  - Before changing syntax, evaluate quoting, word splitting, globbing, pattern matching, and operator differences for the actual operands.
  - Run Bash syntax validation and the relevant argument cases after making a consistency-only change.
- Counterexamples:
  - The script must remain portable to POSIX sh, where double-bracket syntax is unavailable.
  - The conditional deliberately relies on single-bracket or double-bracket parsing behavior that nearby checks do not need.
  - The file is generated and its source template, rather than the generated shell, controls the style.
- Taste dimensions: `local_consistency`, `minimal_style_variation`, `semantic_caution`
- Source intents: `hgcc-plugin:62861:23e7806b_7f36e301`

## `HG-EXP-DAC3981C817F6698` - Make multiline boolean continuations visibly subordinate

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor explicit style correction.`.
- Judgment: For a multiline boolean return expression, indent continuation operands beyond the \`return\` line and place operators according to the surrounding file's established continuation layout.
- Reviewer intent: Make the grouping of a multiline predicate immediately readable without changing its logic.
- Desired quality: Continuation operands are indented and aligned consistently with neighboring GCC-style expressions.
- Rationale: Continuation lines aligned as if they were new statements obscure grouping and invite later style-only churn. The verified checklist supports local formatting consistency; the no-exact-API current-source record supplies no matching implementation and is not evidence about predicate semantics.
- Scope: New multiline boolean return predicates in hand-written C++ IPA plugin implementation files; excludes predicate restructuring and semantic changes.
- Applies by paths: `hcc1/ipa-*.cc`, `hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `return`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate added multiline boolean return expressions and verify that continuation operands are indented beyond the \`return\` statement.
  - Compare operator placement and continuation alignment with nearby multiline predicates in the same file.
  - Review the whitespace-ignored diff and confirm that operands, operators, parentheses, and short-circuit order remain unchanged.
- Counterexamples:
  - A predicate that fits on one readable line does not require multiline continuation formatting.
  - A different continuation layout consistently used by the surrounding file should be followed rather than replaced with an unrelated preferred style.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:64107:f15094ad_e49c0cac`
- Related cards: `HG-EXP-32A5CB23B0D1598E`, `HG-EXP-50A09A510A46873E`, `HG-EXP-70C7F9CD2E6D5011`, `HG-EXP-87CE5E0111770BFD`, `HG-EXP-D1CBFF47732683C2`

## `HG-EXP-DCBDCFBC503357B3` - Match neighboring switch-case layout

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Formatting nit with no requested semantic change.`.
- Judgment: A new hand-written switch case should match the surrounding indentation and brace-placement pattern when that pattern is consistent and no semantic difference requires another layout.
- Reviewer intent: Keep newly added switch cases visually consistent with the established local control-flow layout without changing behavior.
- Desired quality: Hand-written C++ switch code that is locally consistent and readily scannable.
- Rationale: Local layout consistency makes control flow easier to scan and avoids later style-only churn. Current upstream hits confirm that TARGET_MEM_REF appears in switch cases, but an unrelated occurrence cannot establish the exact brace convention for this plugin; the surrounding file remains decisive.
- Scope: New TARGET_MEM_REF switch-case additions in hand-written C++ plugin code where neighboring cases establish a consistent layout.
- Applies by paths: `plugin/hcc1/tree-ssa-loop-matrix-exp.cc`, `plugin/hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `TARGET_MEM_REF`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect at least the neighboring switch cases and identify their indentation, brace placement, declaration scoping, and break or return pattern.
  - Reformat the new case to the established pattern and review the whitespace-visible diff for unintended changes.
  - If braces move across declarations or labels, compile the affected translation unit and verify that scope and fallthrough behavior remain unchanged.
- Counterexamples:
  - A case that needs a distinct compound scope for local declarations may require braces even when adjacent fallthrough labels do not.
  - Generated or externally maintained code should not be normalized solely to match hand-written neighboring style.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:61073:d0e72130_319469a8`
- Related cards: `HG-EXP-7C12C6310005AC37`, `HG-EXP-FF248CE864EA5B3F`

## `HG-EXP-DE5E05FEF50D3230` - Follow the local separator convention for compound source filenames

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `repository-convention correction raised as a review question`.
- Judgment: Name a new compound source file with the word separator used by analogous sibling source files, and carry any corrective rename through every repository reference.
- Reviewer intent: Keep new source filenames predictable and discoverable by matching the convention used by analogous neighboring files.
- Desired quality: Consistent source-file naming within a GCC-oriented subsystem.
- Rationale: An isolated filename spelling creates a convention exception that maintainers must remember and makes related files less predictable to locate. Current verification found no exact source hit for a filename-separator policy. The coding-style evidence addresses identifiers rather than compound filenames, and the checklist supports local naming consistency only generally, so this card does not assert a universal underscore-or-hyphen rule.
- Scope: New or renamed compound C++ source files in a GCC-oriented plugin directory where analogous sibling filenames establish a separator convention.
- Applies by paths: `plugin/**/*.cc`, `plugin/hcc1/ipa_ifcombine.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `ipa_ifcombine`
- Applies by change_kinds: `new_file`, `rename`
- Checks:
  - List analogous compound source filenames in the destination directory and its immediate subsystem, then identify the separator used by the relevant majority or documented convention.
  - Compare the proposed basename with those analogues rather than applying identifier-naming rules to filenames.
  - For a rename, search the patch for both old and new basenames and verify that build manifests, includes, documentation, and change records use the new path consistently.
  - Verify that the destination path does not collide with an existing file and that the patch records the operation as a coherent rename where history preservation is available.
- Counterexamples:
  - A subsystem with an established underscore-based filename convention should retain that convention.
  - C++ identifiers governed by underscore naming rules are not evidence that source filenames must use the same separator.
- Taste dimensions: `local_consistency`, `repository_conventions`
- Source intents: `hgcc:60493:12c3560c_116c61fd`
- Related cards: `HG-EXP-6FBB9625C50C7C80`

## `HG-EXP-E138BB5975198A68` - Use blank lines only for real initializer groupings

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor non-functional style nit; request removal only when the separator lacks a defensible structural meaning.`.
- Judgment: An isolated blank line inside an otherwise continuous constructor initializer list should be removed unless it separates a meaningful and locally recognizable group.
- Reviewer intent: Keep visual separators in constructor initializer lists aligned with genuine structural groupings rather than accidental editing artifacts.
- Desired quality: Initializer formatting whose visual groups accurately communicate the constructor's organization.
- Rationale: A separator implies a semantic or structural boundary; when no such boundary exists, readers waste time looking for a distinction and may misread reordered initializers as accidental.
- Scope: Constructor initializer-list edits in C++ plugin implementation files where an isolated blank line is the only indication of grouping. The frozen upstream search found no exact plugin hit, so this remains a local historical taste judgment rather than a current GCC-wide layout rule.
- Applies by paths: `plugin/hcc1/*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `srtype`
- Applies by change_kinds: `implementation`
- Checks:
  - List the initializers on each side of an added or retained blank line and identify the grouping rule it represents.
  - Compare other constructors in the same file for a consistent grouping convention.
  - Review the whitespace-only diff after removing the separator and confirm that initializer order and expressions are unchanged.
- Counterexamples:
  - A blank line consistently separates base-class initializers from member initializers or divides documented member groups.
  - A comment or established local layout makes the structural boundary explicit rather than leaving the blank line unexplained.
- Taste dimensions: `local_consistency`, `semantic_whitespace`
- Source intents: `hgcc:61815:7f84a35f_539f5ed9`
- Related cards: `HG-EXP-97568C9E101B6716`, `HG-EXP-9E55C46616C6C775`, `HG-EXP-CE1801A4ED754009`

## `HG-EXP-E163D6DB9CA17704` - Prefer direct boolean polarity

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory naming nit; request it only when a behavior-preserving rename is demonstrable.`.
- Judgment: When a boolean directly represents an inability or excluded state, prefer a concise adjective that states that state over an awkward \`not_...\` compound, provided the replacement preserves the same polarity at every use.
- Reviewer intent: Make boolean state readable at each use by choosing a name whose truth value can be understood without mental negation.
- Desired quality: Locally consistent, unambiguous boolean polarity in loop-optimization code.
- Rationale: Direct state names reduce mental inversion and make double-negative conditions less likely. This is a naming preference rather than a semantic rule. Current-source verification found no exact symbol, so it does not establish the rename or a repository-wide polarity convention.
- Scope: Boolean fields in loop-optimization implementations whose value denotes that a loop cannot undergo a transformation.
- Applies by paths: `gcc/tree-loop-*.cc`, `gcc/tree-loop-distribution.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `not_loop_vectorizable`, `unvectorizable`
- Applies by change_kinds: `rename`
- Checks:
  - Search the declaration and every read and write of the boolean; record what \`true\` and \`false\` mean before approving a rename.
  - Inspect every negated and compound condition after the rename and reject any use whose polarity becomes reversed or more ambiguous.
  - Build the affected loop-optimization sources and verify that the diff changes only identifiers and associated comments, not control flow or initialized values.
- Counterexamples:
  - Keep a negative name when it denotes a distinct negative property rather than the logical inverse of a positive state.
  - Do not apply a local readability preference when renaming an externally visible or serialized name would create compatibility costs.
- Taste dimensions: `readable_boolean_polarity`, `local_naming_consistency`
- Source intents: `hgcc:62809:a3fcf5e4_cbadc592`

## `HG-EXP-E21149B0D72AA601` - Match edited block comments to local source style

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor advisory nit with no behavioral severity.`.
- Judgment: New or edited block comments should match the delimiter placement, indentation, and spacing used by comparable nearby comments unless a documented project convention requires another form.
- Reviewer intent: Keep newly edited comments visually consistent with comparable surrounding comments without implying a semantic defect.
- Desired quality: Readable source presentation with minimal local formatting noise.
- Rationale: Small local inconsistencies accumulate as maintenance noise and can make routine code appear unfinished. The coding-style evidence supports following surrounding code, but neither the final historical edit nor an exact current upstream source match is available, so no unique replacement spelling is asserted.
- Scope: Edited block comments in utility implementation code where nearby comments provide a clear local convention. The post-edit source is unavailable and current-source verification is a no-exact-hit limitation.
- Applies by paths: `plugin/hcc1/awc-utils.cc`, `plugin/hcc1/*-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `/*`, `*/`
- Applies by change_kinds: `documentation`, `implementation`
- Checks:
  - List the nearest comparable block comments and compare opening delimiter placement, per-line indentation, and closing delimiter spacing with the edited comment.
  - Inspect the patch after reformatting to verify that only comment text or whitespace changed and executable tokens are unchanged.
  - If nearby examples disagree, apply the documented project convention and record why that example is controlling.
- Counterexamples:
  - Generated comments whose layout is controlled by a generator rather than local source style.
  - A structured documentation comment deliberately follows an established documentation syntax different from ordinary block comments.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:59381:6efa8adc_00475659`
- Related cards: `HG-EXP-025B292F5CA59BF3`, `HG-EXP-33C3EF181DB8B628`, `HG-EXP-66ED9948403B58AF`, `HG-EXP-84251E0DB1EC70F7`, `HG-EXP-C147F52236791B9B`, `HG-EXP-FA7ED2080CBB9651`

## `HG-EXP-E41ED1220C637714` - Recheck Readability After Adding Casts to Compound Conditions

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Minor formatting request; the exact preferred reformatting is ambiguous.`.
- Judgment: When explicit casts make a changed multi-clause condition dense, verify whether conventional cast spacing and line wrapping are needed to expose its clause structure while preserving the logic.
- Reviewer intent: Ensure that newly cast operands do not leave a changed boolean condition dense or misleading, while preserving its comparison logic.
- Desired quality: A style-consistent condition whose cast syntax and boolean clauses are easy to scan without semantic changes.
- Rationale: Tightly attached casts and multiple comparisons on one long line can obscure boolean structure and make subtle review errors harder to detect. The historical request is ambiguous about whether spacing, wrapping, or both were primary, so this remains a review question rather than a fixed layout prescription. The current exact hit confirms that \`poly_uint64\` remains in source but does not verify the reviewed condition or its preferred formatting.
- Scope: Formatting-only review of an edited multi-clause vectorization condition after explicit poly-integer casts are introduced.
- Applies by paths: `gcc/tree-vect-*.cc`, `gcc/tree-vect-loop-multi-exit-condition.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `poly_uint64`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify every cast added to the changed condition and compare its spacing with current GCC conventions and nearby analogous expressions.
  - Measure each changed condition line against the current line-length rule and split at boolean operators when the limit is exceeded or clause boundaries remain difficult to distinguish.
  - For a formatting-only revision, compare the operators and operands before and after reformatting and require identical boolean structure.
  - Run the existing tests covering the condition after reformatting and require no behavioral change.
- Counterexamples:
  - A short condition whose casts and clauses are already readily distinguishable does not require wrapping.
  - The formatting concern does not support removing semantically required casts or changing comparison operators.
- Taste dimensions: `explicit_invariants`, `local_consistency`
- Source intents: `hgcc:59959:a2bd8061_cf55f5f0`
- Related cards: `HG-EXP-5373C0B1FB34CB0C`, `HG-EXP-7061C996D6C6B9C4`, `HG-EXP-7AA8AA858013045B`, `HG-EXP-8E777C203A544A97`

## `HG-EXP-EA6339D6A231C56D` - Separate control keywords from conditions

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor formatting correction confined to edited control statements.`.
- Judgment: In GCC-style C++ control statements, place a space between a control keyword and its condition; do not infer the same treatment for generated text or independently governed macro syntax.
- Reviewer intent: Keep edited control flow visually distinct from calls and macros by following the surrounding GCC control-statement convention.
- Desired quality: Visually unambiguous, locally consistent control-flow syntax.
- Rationale: Consistent keyword spacing makes control flow easier to parse and prevents repeated style cleanup. The retrieved current-source matches are macro expressions containing the relevant API rather than control statements, so they provide only indirect corroboration and the judgment remains narrowly scoped.
- Scope: Edited GCC C++ control statements in sources using GNU-style keyword spacing. Current retrieval did not independently reproduce the historical control-statement shape.
- Applies by paths: `gcc/*.cc`, `gcc/tree-loop-tile.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `TREE_CODE`
- Applies by change_kinds: `implementation`
- Checks:
  - Filter added or modified lines for control keywords immediately followed by an opening parenthesis, including \`if(\`, \`for(\`, \`while(\`, and \`switch(\`.
  - Classify each match as a C++ control statement rather than generated text or macro syntax.
  - Compare each confirmed control statement with surrounding control flow and require the locally established \`keyword (\` form.
- Counterexamples:
  - A function-like macro definition containing \`TREE_CODE\` is not itself evidence of a malformed control statement.
  - Generated source governed by a separate formatter is outside this case-specific judgment.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:60188:aa94918e_71439858`
- Related cards: `HG-EXP-B3960030D7A8BBF8`, `HG-EXP-FE257D925B82D725`

## `HG-EXP-EA80E3369CD6CAE0` - Remove whitespace-only remnants after source deletions

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Require changed lines to be free of trailing whitespace; treat surrounding blank-line grouping as a minor local-formatting judgment and preserve purposeful separators.`.
- Judgment: After deleting a declaration or statement, remove its vacated spaces or tabs completely; retain a truly empty line only when it continues to separate distinct logical sections.
- Reviewer intent: Make declaration and statement removals complete at every analogous changed site without erasing genuinely useful separation between logical groups.
- Desired quality: Whitespace-clean C++ deletion hunks with no indentation-only artifacts, redundant blank-looking lines, or loss of purposeful grouping.
- Rationale: An indentation-only changed line adds no structure, creates diff churn, and can fail trailing-whitespace checks. Blank-line structure still carries meaning, so the cleanup must distinguish whitespace artifacts from intentional separators and remain scoped to changed lines.
- Scope: Declaration or statement removals in Tree-SSA and vectorization C++ blocks, including repeated sites, block beginnings, and deletions adjacent to existing separators.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-abortinsert.cc`, `gcc/tree-ssa-poev.cc`, `gcc/tree-vect-*.cc`, `gcc/tree-vect-loop.cc`, `gcc/tree-vect-slp.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `POINTER_PLUS_EXPR`, `gphi_iterator`, `tree`
- Applies by change_kinds: `implementation`
- Checks:
  - Run git diff --check and require zero trailing-whitespace findings on the changed source lines.
  - Render every added blank-looking line with whitespace visible and reject lines whose payload consists only of spaces or tabs left by a deletion.
  - Inspect every analogous deletion hunk, including removals at the beginning of a block and immediately beside an existing separator, and remove all vacated indentation consistently.
  - Count consecutive blank and blank-looking lines, compare the remaining declaration and executable-statement groups, and retain each truly empty separator only when it has a distinct structural purpose.
  - When the first item in a block is removed, let the next remaining item follow the opening brace unless an intentional logical boundary justifies an empty line; do not expand the finding into unchanged context.
- Counterexamples:
  - A genuinely empty line separating declaration and executable-statement groups or two other distinct logical sections is not a whitespace artifact.
  - Whitespace found only in unchanged context does not establish that the patch introduced the defect.
  - If deleting the item also removes its entire logical group, no separator must be preserved merely because one existed before the deletion.
- Taste dimensions: `focused_patches`, `local_consistency`
- Source intents: `hgcc:59959:3a33d704_2a305d61`, `hgcc:59959:613325f4_fae6ff4a`, `hgcc:59959:7215e591_f94922ee`, `hgcc:59959:99ef6931_4c88e610`, `hgcc:59959:cd882e0e_a64ae346`
- Related cards: `HG-EXP-32A5CB23B0D1598E`, `HG-EXP-703C20CA03A45423`, `HG-EXP-D65E2E09BA921069`

## `HG-EXP-EB48C2DB76A42556` - Remove purposeless terminal blank records from short lists

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Optional advisory cleanup, subordinate to local grouping conventions and documented tooling requirements.`.
- Judgment: At the end of a short, flat hand-maintained list, retain the required newline terminating the final record but remove additional empty logical lines unless they provide intentional grouping or satisfy a documented tool requirement.
- Reviewer intent: Keep small hand-maintained list diffs free of EOF whitespace records that convey no grouping information while preserving normal file termination and tool-required structure.
- Desired quality: Compact, locally consistent manifests and definition lists whose final record has one normal terminator and no meaningless trailing empty records.
- Rationale: A redundant empty record obscures a small list edit and invites no-op formatting churn. A line terminator is not itself an empty logical record, and the available evidence supports only a local advisory preference rather than a universal EOF blank-line count.
- Scope: Short, hand-maintained flat requirements manifests and definition lists whose edited EOF contains an additional empty logical record.
- Applies by paths: `**/requirements.txt`, `build-script/requirements.txt`, `include/*.def`, `include/plugin_passes.def`
- Applies by languages: `text`
- Applies by ir: `NONE`
- Applies by keywords: `PLUGIN_PASS`, `hml`
- Applies by change_kinds: `build`, `implementation`
- Checks:
  - Inspect the final hunk or file bytes and distinguish the required terminator of the last nonempty record from a subsequent empty logical record.
  - Compare internal grouping and EOF formatting with the same file, neighboring hand-maintained lists, and any documented parser, generator, or formatter requirements.
  - Remove only purposeless terminal empty records and verify that the final item and exactly one normal terminating newline remain intact.
  - Re-read the diff with whitespace visible and confirm that only the intended record edit and necessary EOF cleanup remain.
- Counterexamples:
  - The single newline terminating the final record is required file termination, not a blank logical record.
  - Blank lines that consistently separate documented dependency or definition groups inside a longer list can improve readability and are not redundant EOF spacing.
  - An empty terminal record required as a documented parser or generator sentinel must be preserved.
- Taste dimensions: `diff_hygiene`, `local_consistency`
- Source intents: `hgcc-plugin:62861:ea2937a0_37599994`, `hgcc:62027:847841e9_e79f3166`
- Related cards: `HG-EXP-24EDC3FAC0EC2586`, `HG-EXP-9BA90D2FA8959412`

## `HG-EXP-EE3B547974F82F0B` - Reject semantically inert trailing whitespace in tests

- Lifecycle: `active`; kind: `invariant`; generality: `subsystem`; enforcement: `Must be fixed unless test semantics require the bytes; suitable for automated diff checking.`.
- Judgment: Remove unintended trailing spaces and tabs from hand-authored testsuite lines, including otherwise blank and comment lines, unless the bytes are deliberate test data.
- Reviewer intent: Keep hand-authored tests and their diffs free of invisible bytes that add no test meaning.
- Desired quality: Style-clean testsuite source with focused diffs and no accidental line-end whitespace.
- Rationale: Line-end whitespace obscures meaningful changes and is detectable by standard diff checks. Two independent reviews applied the same boundary, and the authoritative checklist explicitly rejects trailing whitespace. The frozen scan does not verify either historical cleanup because it found no exact candidate API.
- Scope: Hand-authored C testsuite files, especially new or modified blank lines and comments.
- Applies by paths: `gcc/testsuite/**/*.c`, `gcc/testsuite/gcc.dg/hcc1/tree-ssa/awiden-compare-run-97.c`, `gcc/testsuite/gcc.dg/tree-ssa/ltile-38.c`
- Applies by languages: `c`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `dg-do`, `dg-options`, `dg-final`
- Applies by change_kinds: `new_file`, `test`
- Checks:
  - Run git diff --check on the patch and inspect every reported whitespace error.
  - Scan added and modified test lines for the line-end pattern \[ \]+$ and classify every match as accidental formatting or intentional test data.
  - For an intentional match, verify that removing the bytes changes the test input or oracle; otherwise remove them and rerun the relevant test.
- Counterexamples:
  - Whitespace embedded inside a literal, directive payload, or constructed input is semantically significant to the test.
  - A generated fixture intentionally preserves exact bytes and has a documented regeneration or comparison contract.
- Taste dimensions: `clean_diffs`, `test_oracle_quality`
- Source intents: `hgcc:60670:2daea931_7e2de2f9`, `hgcc:63074:cc6805b9_a6994032`

## `HG-EXP-EEE9F4A8E26A9E35` - Format compound predicates for structural scanability

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory formatting nit, with behavior preservation required.`.
- Judgment: For newly added plugin C++ conditionals that combine GIMPLE predicate calls, follow GCC call spacing and continuation indentation and use the local convention for braces around a lone \`return\`.
- Reviewer intent: Expose the structure of compound conditions by applying established call spacing, operator spacing, continuation indentation, and local brace conventions.
- Desired quality: Consistent and easily scanned C++ source formatting without semantic changes.
- Rationale: Consistent token spacing and layout make short-circuit structure visible during maintenance. Current upstream occurrences corroborate spaced predicate calls and structured multiline conditions, but they do not establish the historical plugin's local preference for braces around a lone return.
- Scope: Formatting of newly added compound GIMPLE predicate conditionals with a single return in C++ plugin implementation files.
- Applies by paths: `plugin/hcc1/*.cc`, `plugin/hcc1/ipa-array-data-relayout.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `gimple_assign_load_p`, `gimple_store_p`
- Applies by change_kinds: `implementation`
- Checks:
  - Parse each added compound condition and verify spacing after the control keyword, before predicate-call parentheses, and around short-circuit operators.
  - If the condition exceeds the local line length or neighboring style, align continuation lines with comparable nearby predicates.
  - Inspect neighboring lone-return branches before changing braces, then verify that formatting edits preserve operand order, short-circuit grouping, and the controlled return.
- Counterexamples:
  - A branch contains more than one statement or an explanatory comment that benefits from an explicit block.
  - Parentheses or line breaks encode necessary grouping rather than presentation alone.
  - The surrounding subsystem consistently retains braces around every lone return.
- Taste dimensions: `local_consistency`, `predicate_scanability`, `behavior_preservation`
- Source intents: `hgcc:60743:f3a591b9_dc411286`
- Related cards: `HG-EXP-10D6A6278E848BC4`, `HG-EXP-7C12C6310005AC37`, `HG-EXP-FF248CE864EA5B3F`

## `HG-EXP-EFA781ADEBBA4B3D` - Indent a controlled block's brace at the body level

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor, non-functional formatting nit based on verified surrounding style.`.
- Judgment: For a braced control body in GCC-style C++, put the opening brace on the following line at the controlled body's indentation, matching surrounding blocks.
- Reviewer intent: Make conditional nesting visually unambiguous by following the local GNU brace indentation.
- Desired quality: Consistent block formatting whose indentation accurately communicates control-flow nesting.
- Rationale: A brace aligned at the wrong structural level makes a nested body harder to scan. The frozen current-source hits are same-named locals in unrelated target code and do not verify the reviewed block; the authoritative evidence supports GCC formatting generally but not this exact historical site, so the judgment remains case-specific.
- Scope: Braced control-flow bodies changed in tree-SSA C++ source where neighboring blocks demonstrate the indented GNU brace convention.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-loop-prefetch.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `new_base`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify every changed braced if, for, while, or switch body and compare the opening brace's column with the controlled body and sibling blocks.
  - Use a whitespace-visible diff to verify that the brace is on the following line at the local GNU indentation level and that the body and closing brace remain consistently nested.
  - Confirm the file is not generated and does not demonstrate a different intentional brace convention.
- Counterexamples:
  - A braceless single-statement body has no opening brace to align.
  - Source governed by a convention that deliberately aligns braces with controlling keywords is outside this local judgment.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:60706:46864988_0ef60087`
- Related cards: `HG-EXP-2EA1D56F27B2E80B`, `HG-EXP-55BAF46422802067`, `HG-EXP-703C20CA03A45423`, `HG-EXP-FE061D08A0848905`, `HG-EXP-FE257D925B82D725`

## `HG-EXP-F1CBCF30494F26E4` - Use element iteration when indices carry no meaning

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory maintainability recommendation, not a correctness requirement without an actual bounds or index defect.`.
- Judgment: Prefer element iteration when a loop processes every container element in order and neither numeric position nor index-based mutation contributes to its semantics.
- Reviewer intent: Make complete container traversal express element-level intent without unused positional bookkeeping.
- Desired quality: Direct, idiomatic iteration with fewer bounds, index-type, and representation-sensitive details.
- Rationale: Removing an unused index and cached length reduces boilerplate and opportunities for bounds mistakes while decoupling traversal from random-access representation. Frozen upstream verification found no exact container API hit, so this remains a narrow historical style preference.
- Scope: C++ container traversals in optimization-pass code where each element is consumed once and positional semantics are absent.
- Applies by paths: `hcc1/*.cc`, `hcc1/ipa-branch-reorder.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `reorder_chain`, `length`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect every use of the loop index and confirm that it only fetches the current element.
  - Verify that the traversal covers the complete container in order and does not rely on a deliberate length snapshot.
  - Check whether the body mutates the container in a way that would invalidate element iterators or references.
  - After conversion, compile and run the affected pass tests and confirm that element order and mutation behavior are unchanged.
- Counterexamples:
  - Retain index-based traversal for partial ranges, neighboring-element access, random access, or logic that uses the numeric position.
  - A deliberate pre-mutation length snapshot or container mutation that invalidates range iteration can justify the indexed form.
- Taste dimensions: `directness`, `local_consistency`
- Source intents: `hgcc-plugin:63087:4eb8ae76_b2ee0d41`
- Related cards: `HG-EXP-4F2C9F0DC174AB7A`, `HG-EXP-9CE719FF1CCE6B52`, `HG-EXP-CEF05CCCFDF19807`

## `HG-EXP-F32A4B07F01599D8` - Use operation-accurate verbs for conversion helpers

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking, tentative naming correction; request the rename when body and local vocabulary confirm that the existing verb is misleading.`.
- Judgment: Name type-conversion helpers with a verb that accurately denotes conversion, and reserve coverage-oriented verbs for helpers whose domain purpose is genuinely coverage.
- Reviewer intent: Prevent a likely naming typo from obscuring the helper's conversion behavior and related identifiers.
- Desired quality: Precise, searchable, and self-explanatory helper naming.
- Rationale: A verb that does not match conversion operations misleads readers and makes related helpers harder to find by concept. The correction should preserve the helper's actual conversion boundary rather than merely replacing text mechanically.
- Scope: Helper identifiers in plugin loop-transformation code whose bodies construct or recognize type-conversion expressions. Current source hits confirm the operation-code tokens but do not verify the historical helper or establish its preferred name.
- Applies by paths: `plugin/hcc1/tree-loop-distribute-math-patterns.cc`, `plugin/**/tree-loop-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`
- Applies by keywords: `cover_type_to_double`, `CONVERT_EXPR`, `FLOAT_EXPR`
- Applies by change_kinds: `rename`, `implementation`
- Checks:
  - Inspect the helper body and all return paths to determine whether its operation is conversion, coverage analysis, or another concept before selecting the verb.
  - Compare the proposed name with neighboring conversion helpers and update the declaration, definition, callers, comments, and tests consistently.
  - Verify that the replacement name does not claim a wider set of source types or conversion semantics than the implementation supports.
  - Search the touched scope for the old identifier after the rename and reject stale callers or documentation.
- Counterexamples:
  - Keep a coverage-oriented verb when the helper actually computes representational, test, or domain coverage rather than converting a value or type.
  - Do not rename an established term solely because it resembles a typo when local APIs consistently use that term with a documented meaning.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:60584:5594fd55_0cda5aed`
- Related cards: `HG-EXP-1B4B49412CAC44A9`, `HG-EXP-EBF9A103C9761622`

## `HG-EXP-F5AB0358EDA8B7C7` - Use semantic predicates for semantic type categories

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Advisory: prefer the semantic predicate only after confirming the intended accepted set.`.
- Judgment: When a condition means scalar floating-point type, prefer SCALAR_FLOAT_TYPE_P over manually spelling that category as a REAL_TYPE comparison; retain REAL_TYPE when the operation deliberately depends on that exact tree code.
- Reviewer intent: Express a semantic type category through the established GCC predicate while retaining raw tree codes for representation-specific operations.
- Desired quality: Intention-revealing and definition-consistent GCC tree-type classification.
- Rationale: Current source uses SCALAR_FLOAT_TYPE_P for category tests while also using REAL_TYPE for node construction and switch cases, demonstrating that the two idioms serve different purposes. The cited current uses are in front-end code rather than the affected optimization class, so they establish API availability and project idiom, not interchangeability at every site.
- Scope: Tree-type guards in GCC optimization code that are intended to recognize the scalar floating-point category.
- Applies by paths: `gcc/tree-ssa-tensor-hoist.cc`, `gcc/tree-ssa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `GIMPLE`, `SSA`
- Applies by keywords: `REAL_TYPE`, `SCALAR_FLOAT_TYPE_P`
- Applies by change_kinds: `implementation`
- Checks:
  - Resolve the current definition of SCALAR_FLOAT_TYPE_P and compare its accepted tree codes with the condition being changed.
  - State whether the condition needs a semantic scalar-floating category or the exact REAL_TYPE representation before replacing it.
  - Exercise scalar floating, vector, and complex type cases and confirm that the replacement changes no case outside the intended category.
- Counterexamples:
  - A make_node call, switch label, or representation-specific dispatch that requires exactly REAL_TYPE should continue to use the raw tree code.
  - Do not use the scalar predicate for a condition intended to include vector or complex floating types.
- Taste dimensions: `local_consistency`, `explicit_invariants`
- Source intents: `hgcc:59832:2be2ce76_994b2158`
- Related cards: `HG-EXP-7E7B46230A7AA3FD`

## `HG-EXP-F5F98B32BC16BED5` - Match local spacing after control keywords

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Low-severity formatting nit limited to changed lines and their immediate context.`.
- Judgment: In a newly added GCC C++ conditional, preserve the local space between the control keyword and the opening parenthesis when neighboring control statements use it.
- Reviewer intent: Keep newly added conditionals visually consistent with neighboring GCC C++ control-flow syntax.
- Desired quality: Low-friction local formatting in which control keywords and conditions follow the established spacing pattern.
- Rationale: Irregular keyword spacing makes a new line stand out for the wrong reason and adds avoidable review and maintenance friction.
- Scope: Newly added conditionals in tree-SSA C++ implementation files with a clear neighboring spacing convention. Current-source verification found no exact API hit and does not prove every existing line conforms, so this card does not authorize unrelated cleanup.
- Applies by paths: `gcc/tree-ssa-*.cc`, `gcc/tree-ssa-abortinsert.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `if`
- Applies by change_kinds: `implementation`
- Checks:
  - Search added C++ control-flow lines for the token sequence if( and compare each occurrence with neighboring conditionals.
  - Confirm that the occurrence is executable control syntax rather than text in a comment, string, or generated fragment.
  - Apply the local spacing correction and verify that the diff changes no tokens other than whitespace.
- Counterexamples:
  - The same character sequence appears inside a string, comment, test expectation, or generated text rather than as a C++ control statement.
  - An unrelated pre-existing formatting defect lies outside the patch and correcting it would create unnecessary scope expansion.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc:61991:f1e0baac_4f376c46`
- Related cards: `HG-EXP-09D7A3613C7A3E9B`, `HG-EXP-0B151A60B85C1780`, `HG-EXP-50A09A510A46873E`, `HG-EXP-7C12C6310005AC37`, `HG-EXP-8E777C203A544A97`, `HG-EXP-98BD2AD810559974`, `HG-EXP-FE257D925B82D725`

## `HG-EXP-F835CC1AE11590B1` - Remove accidental null statements after declarations

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Localized non-blocking style nit with no inferred runtime defect.`.
- Judgment: Remove a standalone semicolon following an already complete C++ declaration when it creates no deliberate null statement.
- Reviewer intent: Keep declaration sequences free of syntactically valid but unintended empty statements that look significant.
- Desired quality: Clean C++ syntax without redundant statement terminators or visual artifacts.
- Rationale: An extra standalone semicolon has no intended behavior in this patch shape, interrupts the declaration sequence, and can make an editing remnant appear meaningful. No exact current-source occurrence was verified, so this remains a localized cleanup judgment rather than evidence of a repository-wide recurring problem.
- Scope: Adjacent C++ declarations followed by redundant standalone semicolons in plugin implementation files.
- Applies by paths: `hcc1/*.cc`, `hcc1/plugin-utils.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `;`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the parse context and confirm that the preceding declaration is already complete and that the additional semicolon forms a separate null statement.
  - Remove only the redundant standalone token, then compile the affected translation unit to verify that declaration syntax is unchanged.
  - Check immediately adjacent declarations for the same editing artifact without broadening the review into unrelated formatting churn.
- Counterexamples:
  - Do not remove the semicolon that terminates a class, struct, variable, do-while statement, or other construct that grammatically requires it.
  - Do not flag a deliberate empty loop body or another intentional null statement whose purpose is clear from structure or a local explanation.
- Taste dimensions: `syntactic_cleanliness`
- Source intents: `hgcc-plugin:63281:40fd9ccb_7bddc9dd`

## `HG-EXP-FA65AD2E2A0F89FF` - Make literal boolean returns type-expressive

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Style or manual review at nit severity; never treat numeric spelling alone as a functional defect.`.
- Judgment: Use boolean literals for literal success and failure returns from a bool-returning function.
- Reviewer intent: Distinguish a truth-valued function contract from a numeric status protocol at each literal return site.
- Desired quality: Type-expressive and internally consistent boolean control flow.
- Rationale: Boolean literals let readers recognize the contract without deciding whether numeric values represent truth, error codes, or quantities. This is a style judgment, not a request to rewrite computed boolean expressions.
- Scope: Literal return statements in bool-returning plugin helpers.
- Applies by paths: `hcc1/specialize-mem.cc`, `hcc1/*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `bool`, `false`, `true`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect the function declaration and its callers to confirm that the return contract is boolean rather than a numeric status convention.
  - Enumerate literal return sites and replace truth-valued zero or one literals with false or true while leaving computed boolean expressions intact.
  - Compile the affected code and run tests that exercise both success and failure paths.
- Counterexamples:
  - An integer-returning API in which zero means success and nonzero values are error codes should retain its numeric protocol.
  - A return statement that already yields a computed boolean expression does not need comparison or conversion solely to spell a literal.
- Taste dimensions: `type_expressiveness`, `local_consistency`, `explicit_invariants`
- Source intents: `hgcc-plugin:63281:6300b207_9a9b393f`
- Related cards: `HG-EXP-747F1DA58D6BBF89`

## `HG-EXP-FA797E4F621B7FFD` - Make nested test blocks visually match lexical nesting

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Minor cleanup expected before submission; not a behavioral finding.`.
- Judgment: In handwritten C++ tests following GNU formatting, indent newly added nested control blocks and their closing braces to match nearby blocks at the same lexical depth.
- Reviewer intent: Keep newly added test control flow visually parseable by making indentation communicate the same nesting as the language syntax.
- Desired quality: Nested test code whose braces and bodies make lexical depth immediately legible.
- Rationale: Misaligned braces make a test's control structure harder to review and maintain even when runtime behavior is unchanged. The current-source record is only a no-exact-hit limitation, and the supplied checklist supports GCC formatting only generally; transfer therefore depends on a visible local pattern rather than an assumed universal layout.
- Scope: New nested control blocks in handwritten C++ IPA tests under a directory with an established GNU-style indentation pattern.
- Applies by paths: `testsuite/g++.dg/hcc1/ipa/ipa-llmp-61.C`, `testsuite/g++.dg/hcc1/ipa/**/*.C`
- Applies by languages: `c++`
- Applies by ir: `TESTSUITE`
- Applies by keywords: `for`
- Applies by change_kinds: `test`
- Checks:
  - Map each added opening and closing brace to its lexical depth and verify its column and body indentation against a nearby control block at the same depth.
  - Run \`git diff --check\` and inspect the corrected patch for tabs, trailing whitespace, and visually displaced braces.
  - Compile or run the focused test after formatting to confirm that the cleanup did not accidentally change tokens or behavior.
- Counterexamples:
  - Generated tests or imported snippets whose generator or external source controls indentation.
  - A test file with a deliberate and internally consistent convention different from the surrounding GNU-style tests.
  - A brace belonging to an initializer, lambda, or other construct rather than the nested control block under review.
- Taste dimensions: `local_consistency`
- Source intents: `hgcc-plugin:63925:cfc772cb_73fbfd91`
- Related cards: `HG-EXP-83CFE74321FE81C3`, `HG-EXP-87239812B7598E42`, `HG-EXP-8E777C203A544A97`

## `HG-EXP-FE061D08A0848905` - Keep scoped switch arms consistent with local brace layout

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking local formatting correction for touched braced arms after the surrounding pattern is established; do not add scopes or restyle unrelated code.`.
- Judgment: When a case or default label intentionally introduces a compound block, place and indent its opening brace according to the surrounding switch's established scoped-arm layout; do not introduce a scope solely to apply this formatting preference.
- Reviewer intent: Make explicit scopes within switch statements visually recognizable while preserving the surrounding switch's established layout.
- Desired quality: Consistent, readily scannable switch structure with clear label and compound-block boundaries.
- Rationale: A one-off brace position obscures the boundary between a label and its nested scope, while matching neighboring scoped arms improves scanability without changing control flow. The available evidence does not establish one universal layout, so the surrounding switch remains authoritative.
- Scope: New or modified explicit compound scopes following case or default labels in hand-maintained C++ switch statements within the same GCC-style plugin codebase.
- Applies by paths: `hcc1/*.cc`, `hcc1/tree-ssa-enhancement-loop-unswitch.cc`, `plugin/hcc1/**/*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `COMPONENT_REF`, `case`, `default`
- Applies by change_kinds: `implementation`
- Checks:
  - Identify each added or modified case or default label that introduces an explicit compound block and inspect at least two neighboring scoped arms when available.
  - Establish the local pattern for opening-brace position, indentation, and closing-brace alignment before requesting a change.
  - Distinguish a switch-arm compound block from an initializer, lambda, or other construct whose brace follows a different syntax.
  - Verify that an explicit scope is already intended or required; do not add a compound block merely to satisfy the layout preference.
  - When correcting the layout, move only the block brace and inspect the token diff to confirm that labels, statements, scope, and control flow are unchanged.
  - Run the configured C++ formatting check when available and confirm that it agrees with the established local pattern without introducing semantic changes.
- Counterexamples:
  - An ordinary case arm with no explicit compound block does not need a block added for this preference.
  - If neighboring scoped arms consistently keep the opening brace on the label line, moving only one brace below its label would create inconsistency.
  - A brace beginning an initializer, lambda, or another non-arm construct is outside this judgment.
  - Generated, imported, or separately styled source may follow its own established formatting contract.
  - Do not use this local correction as a reason to restyle unrelated switch arms.
- Taste dimensions: `control_flow_scanability`, `explicit_invariants`, `local_consistency`
- Source intents: `hgcc-plugin:63097:8c4ac620_759da7af`, `hgcc:61074:aeff25f2_65d13e9f`
- Related cards: `HG-EXP-8E777C203A544A97`, `HG-EXP-CC89875B50070AEE`, `HG-EXP-D216F88C7A40E35C`, `HG-EXP-EFA781ADEBBA4B3D`, `HG-EXP-FF248CE864EA5B3F`

## `HG-EXP-FE257D925B82D725` - Preserve GCC spacing for touched call expressions

- Lifecycle: `active`; kind: `taste`; generality: `gcc_domain`; enforcement: `Low-priority, non-blocking formatting correction; apply it consistently to analogous touched sites and mechanically where formatter coverage is established, without widening the patch.`.
- Judgment: In hand-maintained GCC-governed C and C++ source, put a space before the opening parenthesis of ordinary function calls and call-like GCC accessors when that is the governing convention, and correct every analogous touched occurrence without reformatting unrelated code.
- Reviewer intent: Keep newly touched GCC-governed C and C++ call syntax mechanically consistent without confusing calls with other parenthesized constructs or expanding the patch into unrelated cleanup.
- Desired quality: Uniform, readily scannable call expressions with formatting changes confined to the affected code.
- Rationale: Authoritative coding-style evidence and exact current-source examples support the spaced-call form, while consistent treatment across a touched block prevents recurring review churn. Several no-exact-hit records do not establish individual historical corrections, and parenthesized declarations, macro definitions, control syntax, generated code, or differently governed files require separate classification.
- Scope: Ordinary function calls and call-like GCC accessor invocations in hand-maintained GCC and GCC-style plugin C or C++ source; excludes macro definitions, non-call syntax, generated or externally governed code, and unrelated untouched formatting.
- Applies by paths: `gcc/**/*.c`, `gcc/**/*.cc`, `gcc/**/*.h`, `gcc/*.cc`, `gcc/dumpfile.cc`, `gcc/tree-iv-reduce.cc`, `gcc/tree-loop-tile.cc`, `gcc/tree-ssa-abortinsert.cc`, `gcc/tree-ssa-loop-prefetch.cc`, `gcc/tree-vect-slp.cc`, `hcc1/*.cc`, `hcc1/tree-small-loop-precunroll.cc`, `hcc1/tree-ssa-loop-eliminate-condition-branch.cc`, `hclog/*.h`, `hclog/hygon-logger-gcc.h`
- Applies by languages: `c`, `c++`
- Applies by ir: `NONE`
- Applies by keywords: `DECL_SOURCE_LOCATION`, `TYPE_MODE`, `abs`, `get_origin_ssa`, `gimple_bb`, `safe_push`, `setvbuf`, `single_pred`, `ssa_name_used_in_p`
- Applies by change_kinds: `implementation`
- Checks:
  - Scan added and modified C or C++ lines for identifiers immediately followed by an opening parenthesis.
  - Classify every match as an ordinary call, call-like accessor, declaration, definition, control construct, cast, grouped expression, macro definition, macro invocation, or other language form before applying the rule.
  - Establish the governing convention from the project style authority and nearby source; for locally conditioned code, inspect several adjacent ordinary calls rather than inferring style from control syntax or macro definitions.
  - For each ordinary call or covered accessor, verify that a space separates the callee from the opening parenthesis.
  - Enumerate all analogous call sites added or modified by the patch and correct the repeated defect at every touched occurrence or throughout the affected block, not only at the annotated site.
  - Keep the correction confined to touched expressions unless the patch explicitly includes a broader formatting cleanup.
  - Run the applicable formatter or style check when it covers the file, and review any produced changes rather than assuming they are semantic-free.
  - Inspect the final diff to confirm that only whitespace changed and that arguments, overload selection, macro behavior, evaluation order, and surrounding tokens are unchanged.
- Counterexamples:
  - A function-like macro definition must retain adjacency between its name and parameter list because inserting a space changes preprocessing semantics.
  - Declarations, definitions, control conditions, casts, grouped expressions, and C++ forms whose grammar treats the parenthesis differently are not ordinary call-site matches.
  - A macro invocation or other call-like form governed by a distinct local convention should not be rewritten mechanically.
  - Generated, vendored, imported, or externally synchronized source follows its authoritative formatter or generator.
  - Do not flag a hand-maintained file whose established governing convention intentionally omits the space.
  - An unrelated pre-existing spacing defect outside the touched region is not sufficient reason to broaden a semantic patch.
  - A call already using the required space needs no further formatting change.
- Taste dimensions: `explicit_invariants`, `focused_patches`, `local_consistency`, `native_style`, `review_signal_to_noise`
- Source intents: `hgcc-plugin:63193:b3e30429_8c4465f6`, `hgcc-plugin:63219:55f1f092_9f50e3e7`, `hgcc-plugin:63219:a124d6f8_00ea61e9`, `hgcc:59933:a95913ac_7a3cb8df`, `hgcc:60188:3b270491_49899937`, `hgcc:60706:291621e3_f10677c3`, `hgcc:60706:43b7ad1c_6af6fc9e`, `hgcc:60895:ccd5c9b4_a3de5bbf`, `hgcc:61074:21b7290f_aafa6adb`, `hgcc:62519:e40fea81_6e5eaa61`, `hgcc:62896:1747142c_0af29f86`
- Related cards: `HG-EXP-55BAF46422802067`, `HG-EXP-5CEA344265ADEB25`, `HG-EXP-64F92E0029A44C3B`, `HG-EXP-CE1801A4ED754009`, `HG-EXP-D0F45EC4A9C9FECF`, `HG-EXP-D64A90B14C0701D8`, `HG-EXP-EA6339D6A231C56D`, `HG-EXP-EFA781ADEBBA4B3D`, `HG-EXP-F5F98B32BC16BED5`

## `HG-EXP-FF248CE864EA5B3F` - Make added control-flow nesting match its immediate surroundings

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Actionable but non-behavioral formatting correction.`.
- Judgment: Indent newly added nested control-flow blocks consistently with sibling blocks at the same depth, without inferring a universal tab rule from a single file.
- Reviewer intent: Keep the structure of newly added nested code immediately legible through file-local indentation consistency.
- Desired quality: Readable, mechanically consistent indentation in touched C++ control-flow blocks.
- Rationale: Indentation communicates control structure to reviewers and maintainers, so a local mismatch creates avoidable ambiguity even when behavior is unchanged. The available current-source excerpt only confirms RESULT_DECL usage elsewhere and does not verify the affected plugin's indentation or the reported cleanup.
- Scope: New nested RESULT_DECL-handling control flow in plugin IPA C++ implementation code; current-source evidence does not establish the local formatting convention.
- Applies by paths: `plugin/hcc1/*.cc`, `plugin/hcc1/ipa-struct-reorg.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `RESULT_DECL`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare the added block's braces, body indentation, and continuations with adjacent sibling blocks at the same nesting depth.
  - Display tabs and spaces explicitly to distinguish visual alignment from actual indentation characters.
  - Run the applicable formatting or whitespace check and review the resulting diff for formatting-only churn outside the added block.
- Counterexamples:
  - Generated or formatter-owned source must follow its generator or formatter instead of a manually inferred local pattern.
  - Macro continuations or deliberate table alignment can require indentation different from an ordinary nested control-flow block.
- Taste dimensions: `local_consistency`, `control_flow_legibility`
- Source intents: `hgcc:61074:0fb63971_dca3ed01`
- Related cards: `HG-EXP-53CEF529E44E1D9F`, `HG-EXP-6D5DE9D5918EBF99`, `HG-EXP-7C12C6310005AC37`, `HG-EXP-9BDACA83FC4D728F`, `HG-EXP-9E55C46616C6C775`, `HG-EXP-A4BE293A798BF648`, `HG-EXP-DCBDCFBC503357B3`, `HG-EXP-EEE9F4A8E26A9E35`, `HG-EXP-FE061D08A0848905`
