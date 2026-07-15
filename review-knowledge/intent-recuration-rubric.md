# Final Intent Recuration Rubric

This rubric governs repair of intent records that failed an independent audit.
It produces final snapshot records, not another pending work queue.

## Evidence Boundary

- Treat the complete `batch.json` source object as the available evidence for
  each record. Read its exact thread, code context, related review roots, and
  review-event roots before deciding the disposition.
- State only retrieval or inspection work directly represented in that source
  object. Do not claim that all reviews, all change roots, a fixed number of
  requests, or a remote endpoint were inspected unless the source contains
  explicit structured proof for that exact claim.
- Preserve every source locator field verbatim. Produce exactly one intent for
  every source in the batch and do not combine unrelated roots.

## Final Disposition

- Use `mapped` only when the supplied evidence supports a concrete reviewer
  concern and transferable engineering purpose at a bounded scope.
- Use `unresolvable_context` when an opaque token or shorthand has no unique
  semantic antecedent in the supplied frozen context and therefore cannot
  support a review rule. Record the exact context artifact as the endpoint,
  list only the context comparisons actually supported by the source object,
  and state precisely why no faithful intent can be recovered.
- Do not emit `ambiguous_pending_context`. This is a final recuration pass and
  the immutable evidence snapshot has already been gathered. Unsupported
  semantic guesses must end as `unresolvable_context`, not as pending work.

For an unresolvable record, leave experience and conflict references empty and
do not invent a concern, rationale, outcome, strength, or applicability. For a
mapped record, infer the concern, reviewer intent, desired quality, rationale,
applicability boundary, strength, and observed outcome at the narrowest scope
supported by the evidence. A singleton still carries its engineering purpose;
it is not permission to broaden a one-off comment into a universal rule.
