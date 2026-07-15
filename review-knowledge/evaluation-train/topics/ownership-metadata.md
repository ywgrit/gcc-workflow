# ownership_metadata

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-0BB5776EC85853A6` - Check Added Files for a Missing Copyright Notice

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `Advisory local-consistency finding; the record supports asking for correction when the local expectation is shown, but not a universal blocking rule.`.
- Judgment: When a patch adds a compiler-plugin C++ source, header, or definition fragment, inspect its opening for the locally expected copyright notice; if it is missing, raise a local-consistency correction and verify the revised diff.
- Reviewer intent: Keep newly added project files consistent in visible copyright attribution without inferring an unsupported licensing policy, template, or completed correction.
- Desired quality: New files include the copyright notice expected in their immediate project context, without unsupported claims about license terms or exact wording.
- Rationale: An added file that omits a copyright notice expected by its immediate peers is inconsistent and lacks the attribution the reviewers were protecting. The evidence supports only that narrow concern: it does not define license text, an exact template, exemptions, a repository-wide rule, or prove that acknowledged requests were implemented.
- Scope: New C++ sources, C++ headers, and definition fragments in the evidenced compiler-plugin directories when the immediate project context establishes a copyright-header expectation. Existing files, other file classes, license-text questions, and repository-wide mandates are outside this lesson.
- Applies by paths: `include/*.def`, `hcc1/include/*.h`, `hcc1/*.cc`, `hccx/*.cc`, `hrt/static/*.cc`, `plugin/hcc1/*.cc`, `plugin/hcc1/*.h`, `include/plugin_passes.def`, `hcc1/include/lblock-utils.h`, `hcc1/include/tree-loop-type-promotion.h`, `hcc1/specialize-mem.cc`, `hccx/elunswitch.cc`, `hrt/static/nontemporal-store.cc`, `plugin/hcc1/ipa-alias-walker.cc`, `plugin/hcc1/ipa-alias-walker.h`
- Applies by languages: `c++`, `text`
- Applies by ir: `NONE`
- Applies by keywords: `Copyright`
- Applies by change_kinds: `new_file`
- Checks:
  - Inspect the first substantive lines of each newly added matching file and determine whether a copyright notice is present, absent, or incomplete.
  - Before filing the finding, confirm that the current patch context or a directly analogous project file establishes a local copyright-header expectation.
  - Limit the requested correction to the missing copyright notice unless the current review independently supplies exact wording; do not infer a holder, year, license text, or complete template from historical comments.
  - After an author responds, inspect the revised file before treating the finding as corrected.
- Counterexamples:
  - A newly added matching file already has a copyright notice; differing license boilerplate alone does not trigger this lesson.
  - A patch only edits an existing file; the supplied evidence establishes a new-file check, not a mandate to retrofit existing headers.
  - Neither the patch nor directly analogous local evidence shows that the file class uses per-file copyright notices; historical requests alone do not establish that requirement.
- Taste dimensions: `local_consistency`, `ownership_clarity`
- Source intents: `hgcc-plugin:62861:84e58f05_5c433636`, `hgcc-plugin:63087:072381ca_b12848b2`, `hgcc-plugin:63087:1104b469_48e9a6fe`, `hgcc-plugin:63272:9c852409_7d1aa054`, `hgcc-plugin:63281:db179c54_51bab9e7`, `hgcc-plugin:63331:5c7973c2_8fb87065`, `hgcc:60121:c64efcbc_e90c3811`, `hgcc:60121:e99037aa_c379a234`
- Related cards: `HG-EXP-22C7C8E49AD6F718`, `HG-EXP-32FDD1183EBA533D`, `HG-EXP-6CB809020FA93A9D`, `HG-EXP-9A6D495874E5F9DD`, `HG-EXP-AA5E0561FBBC3117`, `HG-EXP-AA988084DB774752`, `HG-EXP-E86BD32BC8E18A1B`
