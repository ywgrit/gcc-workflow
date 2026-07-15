# header_structure

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-210FF2781CF60A8E` - Guard the complete ordinary header

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `advisory_style_and_robustness_change`.
- Judgment: In an ordinary macro-guarded header, place the guard before includes and declarations so its protected region covers all substantive header content.
- Reviewer intent: Make an ordinary macro-guarded header's protection boundary complete, conventional, and obvious.
- Desired quality: Repeated inclusion is idempotent, and future declarations or includes are not accidentally placed outside the protected region.
- Rationale: Material before the guard is processed on every inclusion and makes the protection boundary easy to misunderstand. Although repeated includes or declarations may currently be harmless, the partial guard leaves future additions exposed to duplicate effects.
- Scope: Ordinary macro-guarded C++ plugin headers with substantive content before the guard. The final historical placement is not shown, frozen upstream verification found no exact candidate API, and the available pass-architecture page does not establish a header-guard convention, so this remains a narrow historical lesson.
- Applies by paths: `plugin/**/*.h`, `plugin/hcc1/ipa-alias-walker.h`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `ifndef`, `define`, `endif`
- Applies by change_kinds: `interface`, `implementation`, `new_file`
- Checks:
  - Locate the first non-comment preprocessor directive or declaration and verify that no include or declaration precedes the guard opening.
  - Preprocess a minimal translation unit that includes the header twice and inspect diagnostics and repeated declarations or expansion effects.
  - Check for pragma once, an intentional multiple-inclusion protocol, generated-header constraints, or paired macro setup before moving the guard.
- Counterexamples:
  - License text and comments may appear before the guard because they have no preprocessing effect.
  - A pragma-once header or an intentionally multiply included X-macro file follows a different inclusion contract.
- Taste dimensions: `header_idempotence`, `conventional_structure`
- Source intents: `hgcc:60121:be41a936_7177bd38`
