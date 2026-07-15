# review_routing

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-8790EA5500856145` - Treat a Bare Participant Invitation as Review Routing Only

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `Advisory participation routing only; technical or approval consequences require separate evidence.`.
- Judgment: A patch-set comment that only invites another participant supports an advisory routing action, not a conclusion about missing expertise, integration risk, ownership, or required approval; any stronger interpretation needs separate evidence in the review.
- Reviewer intent: Invite an additional participant into patch-set review without assigning an unstated reason or authority to the invitation.
- Desired quality: Faithful handling of review-participation requests without inventing technical defects, expertise gaps, ownership rules, or approval gates.
- Rationale: The source comment identifies a participant but states no concern, specialty, or approval requirement. The patch's file breadth cannot supply that missing motive, and resolution without a reply does not establish that the invited review occurred. The transferable lesson is therefore limited to routing the invitation and preserving those evidence boundaries.
- Scope: Patch-set-level participant invitations associated with IPA-focused implementation changes when the invitation itself gives no technical rationale; excludes explicit findings and documented ownership or approval requirements.
- Applies by paths: `/PATCHSET_LEVEL`, `gcc/ipa-*.cc`
- Applies by languages: `c++`, `none`
- Applies by ir: `NONE`
- Applies by keywords: `Reviewers`
- Applies by change_kinds: `implementation`, `interface`
- Checks:
  - Read the surrounding patch-set thread and determine whether it states a technical concern, requested specialty, ownership basis, or approval requirement in addition to naming a participant.
  - When none is stated, record only the advisory invitation and do not derive a technical finding or expertise gap from the patch's breadth.
  - Look for an actual reply, review comment, or approval before recording that the requested participation occurred; resolution state alone is insufficient.
- Counterexamples:
  - A review request that explicitly identifies a technical concern or required specialty supports recording that stated rationale.
  - A documented ownership or approval rule can establish a review gate independently of a participant invitation.
  - An actual review response or approval can establish that participation occurred, unlike a bare resolved invitation.
- Taste dimensions: `evidence_discipline`
- Source intents: `hgcc:61737:0d9ba2cb_8954404f`
- Related cards: `HG-EXP-025EE33122B68A40`, `HG-EXP-2C4D0233DCF9291B`
