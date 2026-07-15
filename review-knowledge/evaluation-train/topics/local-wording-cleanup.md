# local_wording_cleanup

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-8C6F9672D235F938` - Fix singular agreement in a local rejection message

- Lifecycle: `active`; kind: `taste`; generality: `case_specific`; enforcement: `Non-blocking local wording nit; no broader grammar, punctuation, or nearby-message mandate is supported.`.
- Judgment: When a changed rejection message has a singular third-person subject whose verb does not agree in number, correct that agreement. Do not treat this nit as evidence for contraction punctuation or broader wording normalization.
- Reviewer intent: Correct the verb number in a local rejection message whose subject is singular.
- Desired quality: A locally readable rejection message with the requested singular agreement and unchanged technical meaning.
- Rationale: The anchored comment requested only a singular-verb substitution and labeled it a nit; the author reported making the change. The source does not establish requirements for apostrophes, punctuation, surrounding wording, or adjacent diagnostics, while the cited dump-output record establishes only the diagnostic context.
- Scope: Local edits to English loop-optimization rejection strings in which a singular subject and its negative verb disagree in number.
- Applies by paths: `plugin/hcc1/*strip-mining*.cc`, `plugin/hcc1/tree-loop-strip-mining.cc`
- Applies by languages: `c++`
- Applies by ir: `DIAGNOSTICS`
- Applies by keywords: `dump_file`, `fprintf`
- Applies by change_kinds: `implementation`
- Checks:
  - Read the changed rejection string and identify its grammatical subject and number.
  - Verify that the associated verb agrees with that subject and that the edit preserves the rejection reason.
  - Limit the finding to subject-verb agreement unless the new diff supplies separate evidence for another wording defect.
- Counterexamples:
  - A message with a plural subject and a matching plural verb has no singular-agreement defect.
  - An apostrophe- or punctuation-only issue is a separate concern and is not supported by this agreement nit.
- Taste dimensions: `local_wording_clarity`, `review_proportionality`
- Source intents: `hgcc:59381:9d9d6cff_b2e1cbd5`
- Related cards: `HG-EXP-29D3936C66A67B49`, `HG-EXP-605F63D95B45EF56`, `HG-EXP-F3A29A0998D82A87`
