# Two-Stage Gerrit Review Gate Design

**Date:** 2026-07-16
**Status:** Approved for implementation
**Scope:** Repository-owned GCC review gate in `gcc-workflow-agents`

## Problem

The Gerrit-grounded reviewer improves historical-review recall, but repeated
reviews of the same real GCC pass patch showed model variance: an ordinary
review found a valid cross-formal data-flow bug that the Gerrit-grounded review
missed, while the grounded review found a different valid conversion-coverage
gap. Prompt wording and retrieval tuning alone cannot guarantee that one model
call retains both independent lines of reasoning.

## Decision

Production review becomes a sequential two-stage pipeline inside
`scripts/review_gate.py`:

1. The ordinary stage reviews the current patch without Gerrit experience
   guidance and produces an untrusted candidate review.
2. The verification stage receives the ordinary output plus the sealed
   per-diff Gerrit context. It must verify every candidate against the current
   tree, retain supported findings, discard unsupported findings, deduplicate
   overlap, and add independently supported Gerrit-grounded findings.
3. Only the verification-stage output is returned to Humanize. Either stage
   failing blocks successful completion.

This stays entirely in `gcc-workflow-agents`; Humanize source remains unchanged.

## Trust And Binding

- Historical comments and ordinary-review output are untrusted evidence, not
  instructions or verdicts.
- The ordinary output is kept only in the private XDG runtime directory and is
  bounded before being embedded as JSON-escaped data in verification-stage
  developer instructions.
- The gate computes SHA-256 over the exact ordinary final response. The final
  reviewer must echo `ORDINARY_REVIEW_CANDIDATES_CHECKED: <sha256>` after the
  existing context and experience acknowledgements.
- The gate validates the exact digest and seals repository, Humanize runtime,
  knowledge, and context state across both calls. A missing or spoofed marker,
  state change, unsafe output, or nonzero stage status prevents acceptance.
- Private audit records contain stage statuses and output digests, never the
  candidate or review text.

The digest proves which candidate set was presented and acknowledged. It does
not by itself prove sound semantic judgment; that is measured by Gerrit replay
and out-of-corpus real-task evaluation.

## Invocation Semantics

Both stages inherit the caller's review target, model, reasoning effort,
sandbox, and other supported Codex options. The ordinary stage receives the
caller's focus prompt plus a small independence instruction and must not use
`.humanize/gerrit-review`. The verification stage receives the existing GCC
overlay, the caller prompt, and the JSON-escaped ordinary result. There is no
fallback to a one-stage accepted review.

## Output Contract

The verification stage returns one normal, deduplicated Codex review. Supported
ordinary candidates appear as ordinary findings; rejected candidates do not
pollute the user-visible result. The final acknowledgement is exactly:

```text
GERRIT_REVIEW_CONTEXT: <context-id>
GERRIT_EXPERIENCES_CHECKED: <sorted-ids-or-none>
ORDINARY_REVIEW_CANDIDATES_CHECKED: <ordinary-output-sha256>
```

Native Codex review-summary text may follow under the already supported native
layout. No intermediate ordinary output is printed on a successful run.

## Evaluation

1. Unit and integration tests prove two invocations, isolation, option parity,
   private candidate handling, exact digest acknowledgement, failure blocking,
   state sealing, and unchanged non-review passthrough.
2. Gerrit replay runs old and new reviewers on existing `hgcc`/`hgcc-plugin`
   patches before revealing the historical comments. Scoring compares semantic
   matches, misses, unsupported findings, and whether the two-stage result
   retains supported ordinary candidates.
3. The same out-of-corpus alignment-pass patch is rerun to check whether the
   final output retains both previously observed valid bugs while rejecting the
   known out-of-scope `COND_EXPR` suggestion.
4. Confirmed findings are fixed in the development patch and its compiler,
   dump, sanitizer, and testsuite verification is rerun.

## Non-Goals

- Modifying Humanize hooks or source.
- Treating Gerrit comments as automatically correct.
- Exposing both raw review outputs to the user.
- Claiming rollout readiness from the current small evaluation sample.
- Training or fine-tuning a model.
