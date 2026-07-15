# algorithm_contract

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-6A80DF27E56086EE` - Make discovery-loop termination match its contract

- Lifecycle: `active`; kind: `review_question`; generality: `case_specific`; enforcement: `clarifying_review_question`.
- Judgment: Before adding or removing an early exit in a discovery loop, establish whether the loop's contract is existence testing or complete collection; stopping after the first match is supported only for the former.
- Reviewer intent: Determine whether a scan seeks any match or must accumulate every match before changing its termination behavior.
- Desired quality: Loop termination avoids redundant work without making discovery incomplete.
- Rationale: A match that contributes an item to later processing does not necessarily complete discovery. Ending the scan early can silently omit additional items, while retaining a full scan in an existence-only predicate can waste work.
- Scope: Alias-discovery scans in IPA plugin implementations that populate a worklist or accumulated state. No exact upstream API hit was found, and available authoritative material describes general semantic preservation rather than this scan's contract, so the card requires proof instead of prescribing a break.
- Applies by paths: `plugin/**/ipa-*.cc`, `plugin/hcc1/ipa-alias-walker.cc`
- Applies by languages: `c++`
- Applies by ir: `IPA`
- Applies by keywords: `break`
- Applies by change_kinds: `implementation`
- Checks:
  - Trace every mutation performed for a match and identify all later consumers of the accumulated state or worklist.
  - Construct a focused case with at least two matches and verify whether every match must appear in the resulting worklist or output.
  - Compare behavior with and without the proposed early exit, checking both completeness and repeated-work cost.
- Counterexamples:
  - An existence predicate returns a boolean and no later operation consumes individual matches.
  - A proven invariant permits at most one match, or later matches are demonstrably duplicate state with no observable effect.
- Taste dimensions: `algorithm_contract_clarity`, `completeness_before_micro_optimization`
- Source intents: `hgcc:60121:87be0a35_c6a91009`
