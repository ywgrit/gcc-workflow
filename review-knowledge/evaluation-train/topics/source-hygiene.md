# source_hygiene

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-2ECB9C40D913B72B` - Remove Inactive Experimental Code from Production Pass Changes

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory cleanup request, explicitly treated as a nit but expected to be addressed for the affected blocks.`.
- Judgment: When a production compiler-pass diff contains whole experimental implementation blocks commented out, remove those blocks unless they are maintained explanatory material rather than inactive code.
- Reviewer intent: Keep production pass changes free of disabled experimental implementation blocks that are not part of the active change.
- Desired quality: A reviewable active implementation without dormant, hard-coded experiment fragments.
- Rationale: Inactive implementation fragments obscure the active transformation and force reviewers to distinguish discarded experiments from maintained code. The evidence supports only this local source-hygiene cleanup, not requirements for active heuristics, options, performance evidence, or tests.
- Scope: C++ IPA-pass diffs that add or retain whole experimental implementation blocks disabled with comments beside the active transformation.
- Applies by paths: `hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `gimple_assign_set_nontemporal_move`
- Applies by change_kinds: `implementation`
- Checks:
  - Inspect added or retained comment blocks in the affected pass source and distinguish explanatory prose from syntactically disabled statements.
  - If a block contains a complete inactive experiment, request its deletion and verify that the revised diff removes the whole block without altering active statements.
  - Re-read the surrounding code after removal to ensure comments explaining the remaining active behavior were preserved.
- Counterexamples:
  - A concise comment explaining a non-obvious invariant of active code is not inactive implementation and should not be removed under this lesson.
  - Code selected by a supported compile-time configuration is compiled in some configuration and is not merely a commented-out experiment.
  - A short pseudocode sketch that explains an active algorithm is not equivalent to preserving a disabled implementation block.
- Taste dimensions: `source_hygiene`, `active_code_clarity`, `scope_discipline`
- Source intents: `hgcc-plugin:63087:c56fc379_58309142`
- Related cards: `HG-EXP-1BA4E3CEB2AE3499`, `HG-EXP-1DA1AE827D91605E`, `HG-EXP-6A126871B931B2E0`

## `HG-EXP-385637A611BA0930` - Remove an inactive declaration that no longer explains the live setting

- Lifecycle: `active`; kind: `smell`; generality: `case_specific`; enforcement: `Local cleanup suggestion; the evidence supports neither a repository-wide search nor a build requirement.`.
- Judgment: A commented-out declaration beside a newly added live form of the same setting is a local cleanup smell; remove it after confirming that it preserves no relevant constraint or explanation.
- Reviewer intent: Keep a local configuration block current by deleting a commented-out declaration after a live form of the setting is introduced.
- Desired quality: A local declaration block that exposes current configuration code without an unexplained inactive alternative.
- Rationale: The hunk introduces a live configuration declaration beside a TODO and an older commented-out declaration, and the reviewer suggests deleting both comment lines. The acknowledgment does not demonstrate their removal in the captured revision. This supports a conditional cleanup of the adjacent inactive declaration, but not claims about its type or default semantics, later removal, or a repository-wide cleanup rule.
- Scope: Plugin IPA implementation hunks where a live configuration declaration is introduced adjacent to a commented-out form of the same setting.
- Applies by paths: `hcc1/ipa-*.cc`
- Applies by languages: `c++`
- Applies by ir: `NONE`
- Applies by keywords: `semi_relayout`
- Applies by change_kinds: `implementation`
- Checks:
  - Compare the inactive declaration with the adjacent live declaration, including their names, types, defaults, conditional context, and nearby uses, to determine whether the inactive form has been superseded.
  - If the inactive form has no remaining explanatory purpose, request its deletion and verify the change in a later revision rather than relying on an acknowledgment.
  - If the old line records a relevant constraint or transition, replace the code fragment with prose that states that purpose.
- Counterexamples:
  - A declaration in an active conditional-compilation branch is live code, not commented-out residue.
  - A comment that explains a still-relevant compatibility constraint, deliberate default, or semantic distinction should be retained or clarified rather than deleted as obsolete.
- Taste dimensions: `comment_currency`, `local_clarity`
- Source intents: `hgcc-plugin:63210:f7b34921_4f96f3e5`
